## Hint 1

One `SELECT` after the `USE` lines, with three columns read out of `v`.

`v:order_id` reads the key `order_id` from the `VARIANT` column `v`. The result is still a `VARIANT`. A cast with `::` turns it into a plain SQL type, so the column sorts, compares and displays as a number, a string or a timestamp.

This exercise needs `ORDER_EVENTS` with 117 rows. If it is empty or missing, finish "Load the order events" first.

## Hint 2

The shape of one column:

```sql
SELECT v:order_id::INTEGER AS ORDER_ID,
       ...
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS;
```

Write the keys exactly as they are in the file: `order_id`, `event`, `at`, all lower case. A path with the wrong case, such as `v:Event`, does not fail. It returns `NULL` on every row.

## Hint 3

The full file after the `USE` lines:

```sql
SELECT v:order_id::INTEGER     AS ORDER_ID,
       v:event::STRING         AS EVENT,
       v:at::TIMESTAMP_NTZ     AS AT
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS;
```

The result has 117 rows. If `EVENT` shows `"placed"` with double quotes, the `::STRING` cast is missing. If a column is all `NULL`, check the case of the key name.
