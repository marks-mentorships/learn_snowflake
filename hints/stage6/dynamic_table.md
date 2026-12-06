## Hint 1

Two statements after the `USE` lines: a `CREATE DYNAMIC TABLE` and an `ALTER DYNAMIC TABLE ... SUSPEND`.

A dynamic table is a query plus a target lag. You write the `SELECT`, and Snowflake refreshes the table so it is never more than the target lag behind its base tables. You never insert into it yourself.

This exercise needs `RAW_ORDERS` with 99 rows. If it is missing, run `snowflake-learn catch-up 3`.

## Hint 2

The shape of the file:

```sql
CREATE OR REPLACE DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_ORDER_COUNTS
  TARGET_LAG = '1 hour'
  WAREHOUSE = LEARN_WH
AS
SELECT USER_ID, COUNT(*) AS ORDER_COUNT
  FROM ...
 GROUP BY ...;

ALTER DYNAMIC TABLE ... SUSPEND;
```

`TARGET_LAG` and `WAREHOUSE` come before `AS`. The warehouse runs every refresh, including the first one inside the `CREATE`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_ORDER_COUNTS
  TARGET_LAG = '1 hour'
  WAREHOUSE = LEARN_WH
AS
SELECT USER_ID, COUNT(*) AS ORDER_COUNT
  FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS
 GROUP BY USER_ID;

ALTER DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_ORDER_COUNTS SUSPEND;
```

The table has 62 rows: the 99 orders were placed by 62 different customers. The first refresh runs inside the `CREATE`, so the rows are there before the `SUSPEND`. The checker reads the target lag in seconds from `INFORMATION_SCHEMA.DYNAMIC_TABLES` (3600) and expects `scheduling_state` `SUSPENDED` in `SHOW DYNAMIC TABLES`.

The file is safe to run again: `CREATE OR REPLACE` builds a new table from the query, refreshes it and swaps it in, and the `SUSPEND` stops it again.

If you see 99 rows, the `GROUP BY` is missing. If `scheduling_state` is `RUNNING`, the `ALTER ... SUSPEND` did not run: run it on its own.
