# COPY INTO

`COPY INTO` reads staged files and loads their rows into a table. It is Snowflake's bulk loader: you run it on a warehouse, when you choose, for a set of files.

The course loads on `LEARN_WH_LOAD`, the loading warehouse from Stage 1. Every loading exercise starts with `USE WAREHOUSE LEARN_WH_LOAD;`, so loads do not compete with queries on `LEARN_WH`.

## The raw tables

The three tables match the dbt course seeds, column for column:

| Table | Columns | Rows |
|---|---|---|
| `LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS` | `id INTEGER, first_name VARCHAR, last_name VARCHAR` | 100 |
| `LEARN_SNOWFLAKE.RAW.RAW_ORDERS` | `id INTEGER, user_id INTEGER, order_date DATE, status VARCHAR` | 99 |
| `LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS` | `id INTEGER, order_id INTEGER, payment_method VARCHAR, amount INTEGER` | 113 |

`amount` is in cents, as in the dbt course. `1000` means 10.00. The dbt staging model divides it by 100. The raw table keeps the file as it is.

## Load one file

```sql
COPY INTO LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.CSV_FMT);
```

- `FROM` names a stage and a path. The path is a prefix, so `raw_orders.csv` also matches the staged `raw_orders.csv.gz`. A `FROM` with only the stage name would read every file in it.
- `FILE_FORMAT` points at the named format from the last lesson.
- Columns are matched by position: the first field goes into the first column. Keep the table's columns in the same order as the file.

The result has one row per file, with `status` `LOADED`, `rows_parsed` and `rows_loaded`.

## Load metadata

Each table keeps load metadata: a record of which files were loaded into it, kept for 64 days. A second `COPY` of an unchanged file into the same table skips it and loads 0 rows. This is what stops a re-run from doubling the data.

![The first COPY of raw_orders.csv.gz loads 99 rows into RAW_ORDERS, and the second COPY skips the file and loads 0 rows because the load metadata already lists it.](../../images/stage3/copy_into/load_metadata.png)

To load the same file again on purpose:

| Way | Effect |
|---|---|
| `CREATE OR REPLACE TABLE`, then `COPY` | A new table has no load metadata. The exercise does this, because the tables are its own output |
| `TRUNCATE TABLE`, then `COPY` | `TRUNCATE` deletes the rows and the load metadata. The catch-up file does this |
| `COPY ... FORCE = TRUE` | Loads every file again, whatever the metadata says. On a full table this duplicates rows |

`CREATE OR REPLACE TABLE` makes a new table, so the Stage 2 future grant gives `LEARN_READER` `SELECT` on it again.

## Errors

By default a bulk `COPY` stops at the first bad row and loads nothing from the statement: `ON_ERROR = ABORT_STATEMENT`. Two tools help before and after a load.

**Before: `VALIDATION_MODE`.** It reads the files and reports, without loading anything:

```sql
COPY INTO LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/bad_orders.csv
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.CSV_FMT)
  VALIDATION_MODE = RETURN_ERRORS;
```

`RETURN_ERRORS` returns one row per error, with the columns `ERROR`, `FILE`, `LINE`, `CHARACTER`, `BYTE_OFFSET`, `CATEGORY`, `CODE`, `SQL_STATE`, `COLUMN_NAME`, `ROW_NUMBER` and `ROW_START_LINE`. `RETURN_10_ROWS` instead returns the first 10 rows as they would load, or fails on the first error.

`data/bad_orders.csv` has five orders. Two have an `order_date` that is not a date, `not-a-date` and `unknown`, so `RETURN_ERRORS` returns two rows.

**Skip the bad rows: `ON_ERROR = CONTINUE`.** The load keeps the good rows and drops the bad ones. On `bad_orders.csv` that would load three rows. The exercise does not do this, because `RAW_ORDERS` must stay at 99 rows.

**After: `VALIDATE` and `COPY_HISTORY`.** These look back at loads that already ran:

- `SELECT * FROM TABLE(VALIDATE(LEARN_SNOWFLAKE.RAW.RAW_ORDERS, JOB_ID => '_last'));` returns every error from the last `COPY` in your session. It returns nothing for a load that used the default `ON_ERROR = ABORT_STATEMENT`, so it is for loads run with `CONTINUE`.
- `LEARN_SNOWFLAKE.INFORMATION_SCHEMA.COPY_HISTORY(TABLE_NAME => 'LEARN_SNOWFLAKE.RAW.RAW_ORDERS', START_TIME => DATEADD(hour, -1, CURRENT_TIMESTAMP()))` lists each file loaded into a table in the last 14 days, with its status, row counts and first error. It covers Snowpipe loads too.

## INFER_SCHEMA

`INFER_SCHEMA` reads staged files and guesses their columns. It returns one row per column, with `COLUMN_NAME`, `TYPE`, `NULLABLE`, `EXPRESSION`, `FILENAMES` and `ORDER_ID`.

For CSV, the column names come from the header only if the file format sets `PARSE_HEADER = TRUE`. Otherwise they are `c1`, `c2` and so on. `PARSE_HEADER` cannot be combined with `SKIP_HEADER`, so the exercise makes a second format:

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

`CREATE TABLE ... USING TEMPLATE` turns that output into a table, so you do not type the columns:

```sql
CREATE TABLE my_orders USING TEMPLATE (
  SELECT ARRAY_AGG(OBJECT_CONSTRUCT(*)) WITHIN GROUP (ORDER BY order_id)
    FROM TABLE(INFER_SCHEMA(
      LOCATION => '@LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv',
      FILE_FORMAT => 'LEARN_SNOWFLAKE.RAW.CSV_HEADER_FMT'
    ))
);
```

The guess comes from the data it reads, so check the types before you rely on them. The course types the raw tables by hand.

## Add data and Copy history in Snowsight

The course loads with SQL, but Snowsight has two pages for the same job.

**Ingestion > Add data.** The docs path is **Ingestion > Add Data**, then **Load data into a Table**. You can upload files from your computer, or add files from an existing stage. One upload takes up to 250 files, each up to 250 MB. For more or larger files, use the Snowflake CLI. For a new table the role needs `USAGE` on the database, `CREATE TABLE` on the schema, `USAGE` on the stage and `OWNERSHIP` of the table. For an existing table it needs `INSERT` on the table. The docs do not say that this page runs `COPY INTO`. It points to `COPY INTO <table>` for its format and error options. Use it for a one-off file. Use SQL for anything you repeat, because SQL goes in a file.

**Ingestion > Copy history.** This page lists data loading for every table in the account: `COPY INTO` loads, Snowpipe loads and loads from the web interface. It covers 365 days. It needs a role with access to the `SNOWFLAKE` database, and its data can be up to 2 hours late.

The SQL side is shorter. The `INFORMATION_SCHEMA.COPY_HISTORY` table function covers only 14 days and needs a table name and a start time. The per-table Copy History tab in **Catalog > Explorer** covers the same 14 days, with very low delay.

| | Window |
|---|---|
| **Ingestion > Copy history** (whole account) | 365 days, up to 2 hours late |
| Copy History tab on one table | 14 days |
| `INFORMATION_SCHEMA.COPY_HISTORY(...)` | 14 days |
| `SNOWFLAKE.ACCOUNT_USAGE.COPY_HISTORY` view | 365 days |

A read-only example, which shows what loaded into `RAW_ORDERS` in the last 7 days:

```sql
SELECT file_name, row_count, row_parsed, status
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.COPY_HISTORY(
  TABLE_NAME => 'LEARN_SNOWFLAKE.RAW.RAW_ORDERS',
  START_TIME => DATEADD('day', -7, CURRENT_TIMESTAMP())));
```

Stage 17 (Ingestion beyond COPY) covers the other pages of the **Ingestion** group.

## Common pitfalls

- **Loading the whole stage.** `FROM @LEARN_SNOWFLAKE.RAW.LANDING` reads every file, including `bad_orders.csv`. Name the file.
- **Expecting a re-run to reload.** Load metadata skips files already loaded. Recreate or truncate the table first.
- **Using FORCE on a full table.** It duplicates every row.
- **Loading bad rows to see the errors.** Use `VALIDATION_MODE` first. It loads nothing.
- **INFER_SCHEMA with the loading format.** `CSV_FMT` skips the header, so the names come back as `c1`, `c2`.

## Walkthrough

1. Open `exercises/stage3/copy_raw.sql`. Create the three tables and `COPY` each file. Press `v`: 100, 99 and 113 rows.
2. Open `exercises/stage3/copy_errors.sql`. `PUT` `bad_orders.csv` and validate it. Press `v`: two errors.
3. Open `exercises/stage3/infer_schema.sql`. Create `CSV_HEADER_FMT` and run `INFER_SCHEMA`. Press `v`: four columns.

## Further reading

- Load data using the web interface: https://docs.snowflake.com/en/user-guide/data-load-web-ui
- Monitor data loading activity by using Copy History: https://docs.snowflake.com/en/user-guide/data-load-monitor
- COPY_HISTORY table function: https://docs.snowflake.com/en/sql-reference/functions/copy_history
- COPY_HISTORY view (Account Usage): https://docs.snowflake.com/en/sql-reference/account-usage/copy_history
