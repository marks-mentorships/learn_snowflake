## Hint 1

One `SELECT` after the `USE` lines, joining `ORDER_EVENTS` to `LATERAL FLATTEN(input => v:items)`.

`FLATTEN` is a table function: it takes one array and returns one row per element. `LATERAL` lets it read `v` from the row on its left, so each event is joined to its own items. Each placed event has 1 to 3 items, 82 in all. The other events have an empty list and add no rows.

This exercise needs `ORDER_EVENTS` with 117 rows. If it is empty or missing, finish "Load the order events" first.

## Hint 2

The shape of the query:

```sql
SELECT e.v:order_id::INTEGER AS ORDER_ID,
       f.value:sku::STRING   AS SKU,
       ...
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS e,
       LATERAL FLATTEN(input => e.v:items) f;
```

`FLATTEN` returns the columns `SEQ`, `KEY`, `PATH`, `INDEX`, `VALUE` and `THIS`. `VALUE` is the array element, one item object, so its keys are read with `f.value:<key>`.

## Hint 3

The full file after the `USE` lines:

```sql
SELECT e.v:order_id::INTEGER        AS ORDER_ID,
       f.value:sku::STRING          AS SKU,
       f.value:qty::INTEGER         AS QTY,
       f.value:price::NUMBER(10,2)  AS PRICE
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS e,
       LATERAL FLATTEN(input => e.v:items) f;
```

The result has 82 rows. If you get 159, you added `OUTER => TRUE`, which also keeps one row with `NULL` items for each of the 77 events that have none. If you get 0, check the key name: `items`, lower case.
