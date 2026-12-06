# Dynamic tables

A stream and a task give you full control: you write the `MERGE`, pick the schedule and decide what happens to deletes. For many pipelines that is more than you need. You know what the result should look like as a `SELECT`, and you want it kept up to date. That is a **dynamic table**.

## A query and a target lag

```sql
CREATE OR REPLACE DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_ORDER_COUNTS
  TARGET_LAG = '1 hour'
  WAREHOUSE = LEARN_WH
AS
SELECT USER_ID, COUNT(*) AS ORDER_COUNT
  FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS
 GROUP BY USER_ID;
```

You never insert into a dynamic table. Snowflake reads the query, finds its base tables (`RAW_ORDERS` here) and refreshes the table when they change, so that its contents are never more than the **target lag** behind them. The warehouse runs each refresh.

For the course data the table has 62 rows: 99 orders placed by 62 different customers.

## The first refresh

By default a dynamic table is created with `INITIALIZE = ON_CREATE`: the first refresh runs inside the `CREATE` statement, synchronously. If it fails, the `CREATE` fails with the error. So when the statement returns, the rows are there. With `INITIALIZE = ON_SCHEDULE` the table starts empty and fills at the first scheduled refresh.

`CREATE OR REPLACE` builds the new table hidden, refreshes it, then swaps it in for the old one. Readers never see an empty table.

## Target lag

- A duration from 60 seconds up: `'1 minute'`, `'20 minutes'`, `'1 hour'`, `'1 day'`. Shorter lag means more refreshes and more warehouse time.
- `DOWNSTREAM`: refresh only when a dynamic table that reads this one needs fresh data. Use it for the middle steps of a chain, and give a duration only to the tables people query.

Target lag is a goal, not a schedule. Snowflake decides when to refresh. If nothing changed in the base tables, a refresh does almost nothing. `INFORMATION_SCHEMA.DYNAMIC_TABLES()` reports the lag in seconds as `TARGET_LAG_SEC`, which is what the checker reads.

## Refresh modes

- `INCREMENTAL` processes only the rows that changed since the last refresh.
- `FULL` recomputes the whole query every time.
- `AUTO`, the default, picks at creation: incremental (as `ADAPTIVE`) when the query supports it, full otherwise. `SHOW DYNAMIC TABLES` shows the result in `refresh_mode` and the reason in `refresh_mode_reason`.

Most joins, aggregates and window functions can refresh incrementally. For small tables like the course's, full refresh is just as cheap.

## Change tracking

Dynamic tables find changes the same way streams do, through change tracking on the base tables. Change tracking has to be on for every base table. Snowflake turns it on when the dynamic table's owner can (`ACCOUNTADMIN` owns `RAW_ORDERS` here), or you run `ALTER TABLE ... SET CHANGE_TRACKING = TRUE`. It adds hidden columns and leaves the rows as they are, so `RAW` still has its 100 customers, 99 orders and 113 payments.

## Dynamic tables or streams and tasks

| | Dynamic table | Stream and task |
|---|---|---|
| You write | a `SELECT` | the `MERGE`, the schedule, the condition |
| Freshness | target lag, chosen by Snowflake | your schedule |
| Deletes and updates | handled by the refresh | you handle them in the `MERGE` |
| Chains | inferred from the queries | `AFTER` between tasks |
| Good for | transformations you can state as a query | procedures, external calls, custom logic, exact timing |

dbt models, which Stage 7 covers, are also `SELECT`s. dbt runs them when you tell it to. A dynamic table runs them when the data changes.

## Type 2 history with LEAD

A slowly changing dimension of type 2 keeps every version of a value with the time range it was valid for. The exercise builds one from a log of email changes:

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
```

`LEAD` takes `CHANGED_AT` from the customer's next change. The latest change has no next row, so its `VALID_TO` is `NULL` and it is the current version. The 8 changes for 5 customers give 8 rows, 5 of them current. When a new change lands in `CUSTOMER_CHANGES`, the next refresh closes the old current row and adds the new one, with no `MERGE` to write.

![CUSTOMER_ORDER_COUNTS is a SELECT over the 99 rows of RAW_ORDERS with a target lag of 1 hour and holds 62 rows, and CUSTOMER_SCD2 turns customer 1's three emails into versions where only the last one has no VALID_TO.](../../images/stage6/dynamic_tables/dt_lag.png)

## Why every exercise suspends

```sql
ALTER DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_ORDER_COUNTS SUSPEND;
```

A running dynamic table keeps watching its base tables, and each refresh resumes the warehouse, with its 60-second minimum. On a course account nobody needs those refreshes, so both exercises end with `SUSPEND`. A suspended dynamic table still answers queries with the rows from its last refresh. `ALTER DYNAMIC TABLE ... RESUME` turns refreshes back on, and `ALTER DYNAMIC TABLE ... REFRESH` runs one refresh by hand. Suspending a dynamic table also suspends the dynamic tables that read from it.

`SHOW DYNAMIC TABLES` shows `scheduling_state` as `RUNNING` or `SUSPENDED`.

## Common pitfalls

- **A short target lag on a test table.** `'1 minute'` can resume the warehouse many times an hour while data changes. Suspend what you are not using.
- **Replacing a base table.** `CREATE OR REPLACE TABLE` on a base table breaks the dynamic table on top of it until you recreate it. The exercise recreates `CUSTOMER_SCD2` after the seed for that reason.
- **Expecting an exact refresh time.** Target lag is an upper bound Snowflake aims for. For exact timing, use a task.
- **Missing `PARTITION BY`.** Without it, `LEAD` crosses from one customer to the next and only one row in the table is current.

## Walkthrough

1. Open `exercises/stage6/dynamic_table.sql`. Create `CUSTOMER_ORDER_COUNTS` and suspend it. Press `v`: 62 rows, 1 hour, suspended.
2. Run `SHOW DYNAMIC TABLES IN SCHEMA LEARN_SNOWFLAKE.WORK;` and read `target_lag`, `refresh_mode` and `scheduling_state`.
3. Open `exercises/stage6/scd2_dynamic.sql`. Build `CUSTOMER_SCD2` and suspend it. Press `v`.
4. Run `SELECT * FROM LEARN_SNOWFLAKE.WORK.CUSTOMER_SCD2 ORDER BY CUSTOMER_ID, VALID_FROM;` and follow customer 1 through three emails.
