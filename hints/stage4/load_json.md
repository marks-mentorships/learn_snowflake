## Hint 1

Four statements after the `USE` lines: a file format, a `PUT`, a table and a `COPY INTO`.

A JSON file loads into a table with a single `VARIANT` column. Each JSON object in the file becomes one row, and the whole object goes into that column. `data/order_events.json` has one object per line, 117 lines, so the table gets 117 rows.

This exercise needs the stage `LEARN_SNOWFLAKE.RAW.LANDING` from Stage 3. If it is missing, run `snowflake-learn catch-up 3`.

## Hint 2

The shape of the file:

```sql
CREATE OR REPLACE FILE FORMAT LEARN_SNOWFLAKE.RAW.JSON_FMT TYPE = ...;

PUT file://data/order_events.json @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.RAW.ORDER_EVENTS (v VARIANT);

COPY INTO LEARN_SNOWFLAKE.RAW.ORDER_EVENTS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/...
  FILE_FORMAT = (FORMAT_NAME = ...);
```

`STRIP_OUTER_ARRAY = TRUE` is for a file that is one big JSON array, `[{...}, {...}]`. Without it the whole array would load as one row. This file has no outer array, so leave the option at its default, `FALSE`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE FILE FORMAT LEARN_SNOWFLAKE.RAW.JSON_FMT TYPE = JSON;

PUT file://data/order_events.json @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.RAW.ORDER_EVENTS (v VARIANT);

COPY INTO LEARN_SNOWFLAKE.RAW.ORDER_EVENTS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/order_events.json
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.JSON_FMT);
```

If the count is 0, the file was not in the stage: run `LIST @LEARN_SNOWFLAKE.RAW.LANDING;` and look for `landing/order_events.json.gz`. If the `COPY` fails on a CSV file, it read the whole stage: name the file after `LANDING/`.
