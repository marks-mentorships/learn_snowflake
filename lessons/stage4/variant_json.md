# VARIANT and JSON

Not every source sends tidy CSV. Apps and event streams send JSON, and the keys change over time. Snowflake loads JSON as it is into a `VARIANT` column, then lets you read any key with SQL. You do not have to design the table before the data arrives.

This stage uses `data/order_events.json`: 117 events for the 40 orders with `id` 1 to 40 in `RAW_ORDERS`. Each line is one event:

```json
{"order_id": 1, "event": "placed", "at": "2018-11-24T04:03:12+00:00", "items": [{"sku": "SKU-229", "qty": 2, "price": 88.9}]}
{"order_id": 1, "event": "shipped", "at": "2018-11-28T00:50:12+00:00", "items": []}
```

Every order is `placed`, then `shipped`, and some go on to `completed` or `returned`. Only the `placed` event lists the items.

The file is written by `data/make_order_events.py` with a fixed random seed, so it is the same on every machine.

## VARIANT

`VARIANT` is a column type that holds any JSON value: an object, an array, a string, a number, `true`, `false` or `null`. One `VARIANT` value can be up to 128 MB uncompressed. For regular data that uses plain strings and numbers, like this file, queries on a `VARIANT` column run about as fast as on ordinary columns.

Two related types appear in the docs. `OBJECT` holds key-value pairs and `ARRAY` holds a list. A `VARIANT` can hold either one, which is how a whole JSON object fits in one column.

## Loading JSON

A JSON load needs a file format with `TYPE = JSON` and a table with one `VARIANT` column:

```sql
CREATE OR REPLACE FILE FORMAT LEARN_SNOWFLAKE.RAW.JSON_FMT TYPE = JSON;

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.RAW.ORDER_EVENTS (v VARIANT);

COPY INTO LEARN_SNOWFLAKE.RAW.ORDER_EVENTS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/order_events.json
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.JSON_FMT);
```

Snowflake reads JSON files in two layouts:

| Layout | What the file looks like | Rows loaded |
|---|---|---|
| Newline-delimited (NDJSON) | One object per line | One row per line |
| One outer array | `[{...}, {...}, ...]` | One row for the whole array, unless the format sets `STRIP_OUTER_ARRAY = TRUE` |

`order_events.json` is newline-delimited, so `TYPE = JSON` alone gives one row per event. `STRIP_OUTER_ARRAY` defaults to `FALSE` and stays that way.

## Reading a key: `:`

A colon after a `VARIANT` column reads a key. A dot goes one level deeper, and `[n]` reads an array element, counting from 0:

```sql
SELECT v:event, v:items[0].sku
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS;
```

Key names are case-sensitive. The column name is not. So `v:event` and `V:event` are the same path, but `v:Event` is a different key. A key that does not exist returns `NULL`, not an error, so a typo shows up as an empty column.

A key with a space or a character that is not allowed in an identifier goes in double quotes: `v:"order id"`. Bracket notation, `v['event']`, works too.

## Casting: `::`

A path returns a `VARIANT`. Strings come back with their JSON double quotes, `"placed"`. Cast with `::` to get a plain SQL value:

```sql
SELECT v:order_id::INTEGER     AS ORDER_ID,
       v:event::STRING         AS EVENT,
       v:at::TIMESTAMP_NTZ     AS AT
  FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS;
```

`at` is an ISO 8601 string with a `+00:00` offset, a format Snowflake reads by default. `TIMESTAMP_NTZ` keeps the wall-clock time and drops the offset, which is fine here because every event is in UTC.

![From one order event in the VARIANT column V, v:event returns "placed" with quotes, v:event::STRING returns placed, v:at::TIMESTAMP_NTZ returns 2018-11-24 04:03:12, and v:Event returns NULL.](../../images/stage4/variant_json/colon_path.png)

`TRY_CAST` and the `TRY_TO_*` functions return `NULL` instead of failing when a value does not fit the type.

## Common pitfalls

- **Wrong case in a path.** `v:Order_Id` is `NULL` on every row. Copy the key names from the file.
- **Forgetting the cast.** `v:event` shows `"placed"` with quotes and sorts as a `VARIANT`.
- **STRIP_OUTER_ARRAY on NDJSON.** There is no outer array to strip. It only matters for a file that is one big array.
- **Loading the whole stage.** The stage also holds the CSV files. Name `order_events.json` in the `COPY`.

## Walkthrough

1. Open `exercises/stage4/load_json.sql`. Create `JSON_FMT`, `PUT` the file, create the table and `COPY`. Press `v`: 117 rows.
2. Open `exercises/stage4/query_variant.sql`. Select the three typed columns. Press `v`: 117 rows.
3. Try `SELECT v:Event FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS LIMIT 3;` to see the `NULL`s a wrong-case key gives.
