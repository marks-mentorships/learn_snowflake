## Hint 1

Two statements after the `USE` lines: a `CREATE OR REPLACE FILE FORMAT` with `PARSE_HEADER = TRUE`, then a `SELECT * FROM TABLE(INFER_SCHEMA(...))` as the last statement.

`INFER_SCHEMA` reads staged files and returns one row per column it finds, with a name and a type. For CSV it takes the names from the header line only when the format sets `PARSE_HEADER = TRUE`.

This exercise needs `raw_orders.csv` in the stage. If `INFER_SCHEMA` returns no rows, finish "Upload the raw files" first.

## Hint 2

The shape of the query:

```sql
SELECT *
  FROM TABLE(INFER_SCHEMA(
    LOCATION => '@LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv',
    FILE_FORMAT => '...'
  ));
```

`LOCATION` and `FILE_FORMAT` are both strings. `LOCATION` is a path prefix, so `raw_orders.csv` also matches the staged `raw_orders.csv.gz`. Do not add `SKIP_HEADER` to the new format: it cannot be combined with `PARSE_HEADER`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_HEADER_FMT
  TYPE = CSV
  PARSE_HEADER = TRUE
  FIELD_OPTIONALLY_ENCLOSED_BY = '"';

SELECT *
  FROM TABLE(INFER_SCHEMA(
    LOCATION => '@LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv',
    FILE_FORMAT => 'LEARN_SNOWFLAKE.RAW.CSV_HEADER_FMT'
  ));
```

The result has the columns `COLUMN_NAME`, `TYPE`, `NULLABLE`, `EXPRESSION`, `FILENAMES` and `ORDER_ID`, and four rows: `id`, `user_id`, `order_date` and `status`. If the names come back as `c1`, `c2`, the format does not parse the header.
