## Hint 1

Two statements after the ready-made seed: a `CREATE DYNAMIC TABLE` and an `ALTER DYNAMIC TABLE ... SUSPEND`.

In a type 2 history table, every version of a value gets its own row with the time it became true (`VALID_FROM`) and the time the next version replaced it (`VALID_TO`). The current version has no `VALID_TO` yet. `LEAD` reads a column from the next row in a window, so the next change's `CHANGED_AT` is this row's `VALID_TO`.

## Hint 2

The shape of the query:

```sql
SELECT CUSTOMER_ID,
       EMAIL,
       CHANGED_AT AS VALID_FROM,
       LEAD(CHANGED_AT) OVER (PARTITION BY CUSTOMER_ID ORDER BY CHANGED_AT) AS VALID_TO,
       LEAD(...) OVER (...) IS NULL AS IS_CURRENT
  FROM LEARN_SNOWFLAKE.WORK.CUSTOMER_CHANGES
```

`PARTITION BY CUSTOMER_ID` keeps each customer's history separate: the last change of customer 1 must not get customer 2's first change as its `VALID_TO`.

## Hint 3

The full file after the `USE` lines and the ready-made seed:

```sql
CREATE OR REPLACE DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_SCD2
  TARGET_LAG = '1 hour'
  WAREHOUSE = LEARN_WH
AS
SELECT CUSTOMER_ID,
       EMAIL,
       CHANGED_AT AS VALID_FROM,
       LEAD(CHANGED_AT) OVER (PARTITION BY CUSTOMER_ID ORDER BY CHANGED_AT) AS VALID_TO,
       LEAD(CHANGED_AT) OVER (PARTITION BY CUSTOMER_ID ORDER BY CHANGED_AT) IS NULL AS IS_CURRENT
  FROM LEARN_SNOWFLAKE.WORK.CUSTOMER_CHANGES;

ALTER DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_SCD2 SUSPEND;
```

8 rows, one per change. Customer 1 has 3 versions, customer 2 has 2, customers 3 to 5 have 1 each, so 5 rows are current and 3 have a `VALID_TO`.

The file is safe to run again. The seed replaces `CUSTOMER_CHANGES` with the same 8 rows, and `CREATE OR REPLACE` builds the dynamic table again on top of the new table and refreshes it before the `SUSPEND`.

If more than 5 rows are current, the `PARTITION BY` or the `ORDER BY` inside `OVER` is missing. If 0 rows are current, `IS_CURRENT` tests something other than the `LEAD` being `NULL`.
