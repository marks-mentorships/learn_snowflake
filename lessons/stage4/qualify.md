# QUALIFY

A common question about an event table is "what is the latest state of each thing?" Each order has 2 to 4 events. The answer keeps the newest one per order and drops the rest.

## Window functions first

`ROW_NUMBER()` is a window function. It numbers rows inside groups without collapsing them:

```sql
SELECT v:order_id::INTEGER     AS ORDER_ID,
       v:event::STRING         AS EVENT,
       v:at::TIMESTAMP_NTZ     AS AT,
       ROW_NUMBER() OVER (PARTITION BY ORDER_ID ORDER BY AT DESC) AS RN
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS;
```

`PARTITION BY ORDER_ID` starts the count again for each order. `ORDER BY AT DESC` puts the newest event first, so it gets `RN = 1`.

## Filtering on a window function

`WHERE RN = 1` does not work. `WHERE` runs before window functions are computed, so `RN` does not exist yet. Standard SQL wraps the query in a subquery:

```sql
SELECT ORDER_ID, EVENT, AT
  FROM (SELECT ..., ROW_NUMBER() OVER (...) AS RN FROM ...)
 WHERE RN = 1;
```

Snowflake has a shorter way. `QUALIFY` filters on window functions the way `HAVING` filters on aggregates:

```sql
SELECT v:order_id::INTEGER     AS ORDER_ID,
       v:event::STRING         AS EVENT,
       v:at::TIMESTAMP_NTZ     AS AT
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS
QUALIFY ROW_NUMBER() OVER (PARTITION BY ORDER_ID ORDER BY AT DESC) = 1;
```

The result has 40 rows, one per order. The window function can sit in the `QUALIFY` clause itself, as here, or in the `SELECT` list with `QUALIFY RN = 1`. Either way, the query needs at least one window function.

## Where QUALIFY runs

Snowflake evaluates the clauses of a `SELECT` in this order:

1. `FROM`
2. `WHERE`
3. `GROUP BY`
4. `HAVING`
5. `WINDOW`
6. `QUALIFY`
7. `DISTINCT`
8. `ORDER BY`
9. `LIMIT`

`QUALIFY` comes after the window functions, so it can use them. It can also use the column aliases from the `SELECT` list, which is why `ORDER_ID` and `AT` work above. `QUALIFY` is a Snowflake extension, not part of the ANSI standard, and `QUALIFY` is a reserved word.

![Snowflake runs FROM, WHERE, GROUP BY, HAVING, WINDOW, QUALIFY, DISTINCT, ORDER BY and LIMIT in that order, so WHERE cannot filter on RN but QUALIFY can.](../../images/stage4/qualify/clause_order.png)

## ROW_NUMBER, RANK and ties

If two events of one order had the same `at`, `ROW_NUMBER` would still pick exactly one of them, but not always the same one. `RANK() = 1` would keep both. The course data has no ties, but in real data add a second `ORDER BY` column so the choice is stable.

## A view over the result

A view saves the query under a name. It holds no data. Each `SELECT` from it runs the query again, so it always reflects the current `ORDER_EVENTS`:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.LATEST_ORDER_STATUS AS
SELECT ...
QUALIFY ROW_NUMBER() OVER (PARTITION BY ORDER_ID ORDER BY AT DESC) = 1;
```

`OR REPLACE` is safe on a view for the same reason it is safe on a file format: there is nothing in it to lose.

Of the 40 orders, 17 end `completed`, 12 end `shipped` and 11 end `returned`.

![ROW_NUMBER numbers the events of orders 1 and 7 from newest to oldest, and QUALIFY RN = 1 keeps completed for order 1 and shipped for order 7, giving 40 rows: 17 completed, 12 shipped and 11 returned.](../../images/stage4/latest_status/latest_status.png)

## Common pitfalls

- **Filtering with WHERE.** The window function has not run yet. Use `QUALIFY`.
- **Forgetting DESC.** `ORDER BY AT` keeps the oldest event, `placed`, for every order.
- **Ordering by the raw string.** Order by the typed `AT`, a timestamp, not by `v:at`, a `VARIANT`.
- **Missing PARTITION BY.** Without it the whole table is one group, and you get one row in total.

## Walkthrough

1. Open `exercises/stage4/latest_status.sql`. Create the view with `QUALIFY`. Press `v`: 40 rows, 17 completed.
2. Run `SELECT EVENT, COUNT(*) FROM LEARN_SNOWFLAKE.WORK.LATEST_ORDER_STATUS GROUP BY EVENT;` to see all three statuses.
