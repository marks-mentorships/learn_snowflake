## Hint 1

Two statements after the `USE` lines. A `CREATE FILE FORMAT` that describes the CSV files, and a `CREATE STAGE IF NOT EXISTS` for the place they are uploaded to.

The file format says how to read a file: its type, how many header lines to skip, and which quote character wraps a field. The stage only holds files. It does not need to know their format, because each `COPY` names the format it uses.

This exercise needs the schema `LEARN_SNOWFLAKE.RAW` from Stage 2. If it is missing, finish "Grant read access to a schema" or run `snowflake-learn catch-up 2`.

## Hint 2

The shape of the file:

```sql
CREATE OR REPLACE FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT
  TYPE = ...
  SKIP_HEADER = ...
  FIELD_OPTIONALLY_ENCLOSED_BY = ...;

CREATE STAGE IF NOT EXISTS ...;
```

`SKIP_HEADER = 1` skips the `id,first_name,last_name` line, which is not data. `OR REPLACE` is safe on the format but not on the stage: replacing a stage deletes the files in it.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT
  TYPE = CSV
  SKIP_HEADER = 1
  FIELD_OPTIONALLY_ENCLOSED_BY = '"';

CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.RAW.LANDING;
```

To see what the checker reads, run `DESC FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT;` (the `SKIP_HEADER` row has the value `1`) and `SHOW STAGES IN SCHEMA LEARN_SNOWFLAKE.RAW;` (a row named `LANDING` of type `INTERNAL`).
