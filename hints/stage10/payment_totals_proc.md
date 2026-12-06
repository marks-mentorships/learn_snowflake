## Hint 1

Two statements after the `USE` lines: a `CREATE OR REPLACE PROCEDURE` with a Python handler between `$$` and `$$`, then `CALL LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS();`.

A procedure differs from the UDF in two clauses: `PACKAGES = ('snowflake-snowpark-python')`, because the handler uses Snowpark, and a handler whose first argument is the Snowpark `Session` Snowflake passes in.

Inside the handler, three DataFrame steps: `session.table(...)`, `.group_by(...).agg(...)`, and `.write.save_as_table(...)`.

## Hint 2

The shape of the procedure:

```sql
CREATE OR REPLACE PROCEDURE LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS()
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  PACKAGES = ('snowflake-snowpark-python')
  HANDLER = 'run'
AS $$
from snowflake.snowpark.functions import sum as sum_

def run(session):
    payments = session.table(...)
    totals = payments.group_by(...).agg(sum_(...).alias(...))
    totals.write.save_as_table(..., mode="overwrite")
    return ...
$$;
```

Column names in Snowpark are strings: `"PAYMENT_METHOD"`, `"AMOUNT"`. `.alias("TOTAL")` names the sum. Nothing runs until `save_as_table`: that is the action that sends the SQL.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE PROCEDURE LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS()
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  PACKAGES = ('snowflake-snowpark-python')
  HANDLER = 'run'
AS $$
from snowflake.snowpark.functions import sum as sum_

def run(session):
    payments = session.table("LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS")
    totals = payments.group_by("PAYMENT_METHOD").agg(sum_("AMOUNT").alias("TOTAL"))
    totals.write.save_as_table("LEARN_SNOWFLAKE.WORK.PAYMENT_TOTALS", mode="overwrite")
    rows = session.table("LEARN_SNOWFLAKE.WORK.PAYMENT_TOTALS").count()
    return f"PAYMENT_TOTALS has {rows} rows"
$$;

CALL LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS();
```

The call returns `PAYMENT_TOTALS has 4 rows`. The table holds `bank_transfer` 41100, `coupon` 18500, `credit_card` 87100 and `gift_card` 20500.

The procedure runs with owner's rights, the default, so it writes `PAYMENT_TOTALS` with the privileges of `ACCOUNTADMIN`, which owns it, whoever calls it.

If Snowflake says it cannot find the package, check the spelling in `PACKAGES`: `snowflake-snowpark-python`, with dashes. If the handler fails with `NameError: sum_`, the import line is missing from the body. Open Query History in Snowsight and select the `CALL` to read the full Python traceback.
