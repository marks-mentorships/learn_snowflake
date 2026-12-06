# Snowpark DataFrames and stored procedures

A UDF adds Python to one expression inside a query. **Snowpark** goes further: it is a Python library for building whole queries as DataFrames, and it runs in two places. On your laptop, it connects like the Python connector and sends each DataFrame to Snowflake as SQL. Inside Snowflake, it is the API a Python **stored procedure** uses to read and write tables.

## DataFrames are lazy

```python
from snowflake.snowpark.functions import sum as sum_

payments = session.table("LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS")
totals = payments.group_by("PAYMENT_METHOD").agg(sum_("AMOUNT").alias("TOTAL"))
totals.write.save_as_table("LEARN_SNOWFLAKE.WORK.PAYMENT_TOTALS", mode="overwrite")
```

The first two lines run nothing. A Snowpark DataFrame is evaluated lazily: `table`, `select`, `filter`, `join`, `group_by` and `agg` only describe a query. An **action** turns the description into one SQL statement and runs it in the warehouse:

- `collect()` returns the rows as a list of `Row` objects; `to_pandas()` as a pandas DataFrame.
- `count()` returns the number of rows; `show()` prints the first ten.
- `write.save_as_table(name, mode=...)` saves the result as a table. `mode="overwrite"` replaces the table; `"append"` adds rows; `"errorifexists"`, the default, fails if the table exists.

Because the work is pushed down as SQL, the rows stay in Snowflake. `totals.queries` shows the SQL a DataFrame will send, and every action appears in Query History like any other query. Only `collect` and `to_pandas` bring rows to the client, so call them on small results.

Two habits keep DataFrame code readable:

- Import `sum` as `sum_` (and `min`, `max` likewise): `from snowflake.snowpark.functions import sum` would hide Python's built-in `sum`.
- Select and rename the columns you need before a join. `RAW_ORDERS` and `RAW_PAYMENTS` both have an `ID`; after `select(col("ID").alias("ORDER_ID"), ...)` the two sides share only `ORDER_ID`, and `orders.join(payments, "ORDER_ID")` keeps it once.

## Stored procedures

A stored procedure is called on its own with `CALL` and can run statements: create tables, load data, call other procedures. That is the difference from a UDF, which only computes a value inside a query. Tasks call procedures to schedule work.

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

- `PACKAGES = ('snowflake-snowpark-python')` is required for a Python procedure: Snowflake passes a Snowpark `Session` as the handler's first argument. Any procedure arguments follow it.
- The return value is what `CALL` shows. Here: `PAYMENT_TOTALS has 4 rows`, with `credit_card` totalling 87100.
- A failing handler shows the Python traceback in the error. In Snowsight, Query History holds it with the `CALL`.

![Inside BUILD_PAYMENT_TOTALS, session.table and group_by().agg() send no SQL; save_as_table is the action that sends one statement to LEARN_WH, which writes PAYMENT_TOTALS with 4 rows, credit_card 87100.](../../images/stage10/snowpark/lazy_dataframe.png)

|                     | UDF                                   | Stored procedure                         |
|---------------------|---------------------------------------|------------------------------------------|
| Called with         | an expression in a query              | `CALL`                                   |
| Returns             | a value per row (UDTF: rows)          | one value, or a table                    |
| Runs SQL, DDL, DML  | no                                    | yes, through the `Session`               |
| Typical use         | a calculation reused in queries       | a pipeline step, often run by a task     |

### Owner's rights and caller's rights

A procedure runs with one of two sets of privileges, chosen when it is created:

- **Owner's rights**, the default, or `EXECUTE AS OWNER`: the procedure runs with the privileges of the role that owns it. `BUILD_PAYMENT_TOTALS` is owned by `ACCOUNTADMIN`, so a role you grant `USAGE` on the procedure can rebuild `PAYMENT_TOTALS` without any privilege on `RAW` or `WORK`. This is how you delegate one task without handing over the privileges behind it. An owner's rights procedure cannot read or set the caller's session variables or change the caller's session parameters.
- **Caller's rights**, `EXECUTE AS CALLER`: the procedure runs with the privileges of the role that calls it. Anything the caller could not do outside the procedure fails inside it. It can read the caller's session variables, and changes it makes to the session persist after the `CALL`.

`EXECUTE AS RESTRICTED CALLER`, in preview, runs with only the caller grants an administrator allowed. `ALTER PROCEDURE ... EXECUTE AS ...` switches an existing procedure.

The exercise's `CREATE OR REPLACE PROCEDURE` replaces your procedure each time the file runs, so you can fix the handler and run it again. The catch-up file does the same: `CREATE PROCEDURE` has no `IF NOT EXISTS`, and a procedure holds no data.

## Snowpark on your laptop

The same DataFrame code runs from a Python script. Only the session changes: inside a procedure, Snowflake hands you one; on your laptop, you build it from your connection file:

```python
import os

from snowflake.snowpark import Session

connection_name = os.environ.get("SNOWFLAKE_CONNECTION", "learn")
session = Session.builder.config("connection_name", connection_name).create()
try:
    ...
finally:
    session.close()
```

`Session.builder.config("connection_name", ...)` reads the named block from `~/.snowflake/connections.toml`, the same `[learn]` block the course uses. `close()` ends the session; the `finally` runs it even after an error.

Local or in Snowflake, the DataFrame work runs in the warehouse. What differs is where the Python between the actions runs, and so what it can reach: a local script can read your files and talk to other systems, and needs your credentials; a procedure needs none, runs where a task can schedule it, and reaches no network without an external access integration.

### Running the exercise script

Snowpark is not in the course environment. Every current Snowpark release needs version 4 of the Snowflake Python connector, and the course pins version 5. So `exercises/stage10/customer_ltv.py` carries its own dependency list at the top, in a `# /// script` block, the inline script metadata format that `uv` reads:

```python
# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "snowflake-snowpark-python[secure-local-storage]>=1.59",
# ]
# ///
```

Run it from the course folder with either command:

```bash
uv run --script exercises/stage10/customer_ltv.py
uv run exercises/stage10/customer_ltv.py
```

`uv` builds a separate environment for the script from that block and ignores the course's `pyproject.toml`. The first run downloads Snowpark and its dependencies into uv's cache, so it needs the network; later runs reuse the cache. `uv run python exercises/stage10/customer_ltv.py` uses the course environment instead and fails with `ModuleNotFoundError: snowflake.snowpark`. The checker runs `uv run --script` for you when you press `v`.

![customer_ltv.py runs on your laptop in its own uv environment with Snowpark and connector 4.x; its DataFrames go to LEARN_WH as SQL, which builds CUSTOMER_LTV with 62 rows and a largest value of 9900, and only the count comes back.](../../images/stage10/customer_ltv/customer_ltv.png)

### MFA in the script's environment

The script's environment has connector 4, and connector 4 caches the MFA token differently from the connector 5 the rest of the course uses:

- **Connector 5**, the course: `client_store_temporary_credential` is `True` by default, so `authenticator = "username_password_mfa"` caches the token with no extra setting or package.
- **Connector 4**, the script: the setting was `client_request_mfa_token`, `False` by default. On Linux, that default means no caching. On macOS and Windows, the connector stores the token in the system keychain through the `keyring` package, which it does not install by itself; Snowflake's docs list the `secure-local-storage` extra, which adds `keyring`, as a Linux requirement before version 5.

The script covers both: the `[secure-local-storage]` extra installs `keyring`, and `main()` passes `client_request_mfa_token=True` with the connection name, which connector 4 adds to your `[learn]` settings. You change nothing in `connections.toml`. `ALLOW_CLIENT_MFA_CACHING = TRUE` from Stage 0 must still be set on the account. Expect one MFA approval on the first run, since the two connectors do not promise to share a cached token; later runs reuse it.

## Common mistakes

- **Calling `collect()` or `to_pandas()` on a big DataFrame.** Every row crosses the network. Aggregate first, or `save_as_table`.
- **Forgetting the action.** A DataFrame that is never saved, counted or collected sends no SQL; the script succeeds and the table is not there.
- **A missing `PACKAGES` clause in a procedure.** The handler cannot import Snowpark without `snowflake-snowpark-python`.
- **Running the script with `python`.** Use `uv run --script` so the script gets its own environment.
- **Expecting a caller's session variable in an owner's rights procedure.** Pass the value as an argument instead.

## Walkthrough

1. Open `exercises/stage10/payment_totals_proc.sql`. Write the procedure and the `CALL`, and run it. The call returns `PAYMENT_TOTALS has 4 rows`.
2. Press `v`.
3. Open `exercises/stage10/customer_ltv.py`. Write `build_customer_ltv`: read both tables, join, group by customer, sum, save, count.
4. Run `uv run --script exercises/stage10/customer_ltv.py` from the course folder. Approve the MFA prompt. It prints `CUSTOMER_LTV has 62 rows`: 62 of the 100 customers have a payment, and the largest lifetime value is 9900 cents.
5. Press `v`.

## Further reading

- Snowpark DataFrames: https://docs.snowflake.com/en/developer-guide/snowpark/python/working-with-dataframes
- Creating a session for Snowpark Python: https://docs.snowflake.com/en/developer-guide/snowpark/python/creating-session
- Writing stored procedures with SQL and Python: https://docs.snowflake.com/en/developer-guide/stored-procedure/python/procedure-python-overview
- `CREATE PROCEDURE`: https://docs.snowflake.com/en/sql-reference/sql/create-procedure
- Caller's rights and owner's rights: https://docs.snowflake.com/en/developer-guide/stored-procedure/stored-procedures-rights
- Connecting with the Python connector (MFA token caching): https://docs.snowflake.com/en/developer-guide/python-connector/python-connector-connect
- Running scripts with uv: https://docs.astral.sh/uv/guides/scripts/
