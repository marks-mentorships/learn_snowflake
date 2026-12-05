## Hint 1

One `CREATE OR REPLACE VIEW` after the `USE` lines. Its query is the `SELECT` from "Query a VARIANT column" with a `QUALIFY` clause at the end.

`ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY at DESC)` numbers each order's events from newest to oldest. The newest gets 1. `QUALIFY ... = 1` keeps that row and drops the rest, so the view has one row per order: 40 rows.

This exercise needs `ORDER_EVENTS` with 117 rows. If it is empty or missing, finish "Load the order events" first.

## Hint 2

The shape of the view:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.LATEST_ORDER_STATUS AS
SELECT v:order_id::INTEGER AS ORDER_ID,
       ...
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS
QUALIFY ROW_NUMBER() OVER (PARTITION BY ... ORDER BY ... DESC) = 1;
```

`QUALIFY` runs after the window functions, the way `HAVING` runs after `GROUP BY`. It can use the aliases `ORDER_ID` and `AT` from the `SELECT` list. Order by the typed `AT`, a timestamp, so the newest event comes first.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.LATEST_ORDER_STATUS AS
SELECT v:order_id::INTEGER     AS ORDER_ID,
       v:event::STRING         AS EVENT,
       v:at::TIMESTAMP_NTZ     AS AT
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS
QUALIFY ROW_NUMBER() OVER (PARTITION BY ORDER_ID ORDER BY AT DESC) = 1;
```

The view has 40 rows: 17 `completed`, 12 `shipped` and 11 `returned`. If the count is 117, `QUALIFY` is missing. If it is 40 but `completed` is not 17, check `DESC`: without it you keep the oldest event, `placed`, for every order.
