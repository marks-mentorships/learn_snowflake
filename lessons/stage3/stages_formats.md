# Stages and file formats

Data reaches Snowflake as files. Before a table can hold the rows, the files need a place to sit and a description of how to read them. That place is a stage, and that description is a file format.

This stage loads the same three CSV files the dbt course seeds: `raw_customers.csv`, `raw_orders.csv` and `raw_payments.csv`. They are copied into the course folder under `data/`.

## Stages

A stage is a location that holds files for loading. There are two kinds:

| Kind | Where the files live | Example |
|---|---|---|
| Internal | In storage that Snowflake manages for you | `@LEARN_SNOWFLAKE.RAW.LANDING` |
| External | In your own cloud storage: Amazon S3, Google Cloud Storage or Azure | A stage with a `URL` such as `s3://...` |

Internal stages come in three forms:

| Form | Name | Notes |
|---|---|---|
| User stage | `@~` | One per user. Only that user can use it |
| Table stage | `@%RAW_ORDERS` | One per table. Loads only into that table |
| Named stage | `@LEARN_SNOWFLAKE.RAW.LANDING` | A schema object you create, with its own grants |

The course uses a named internal stage. It needs no cloud account, and any role you grant can use it:

```sql
CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.RAW.LANDING;
```

`@` marks a stage name in SQL. `LIST @LEARN_SNOWFLAKE.RAW.LANDING` shows its files with their `name`, `size`, `md5` and `last_modified`.

## File formats

A file format is a named object that says how to read a file. For CSV the main options are:

| Option | What it does | Course value |
|---|---|---|
| `TYPE` | CSV, JSON, Parquet, Avro, ORC or XML | `CSV` |
| `SKIP_HEADER` | Number of lines to skip at the top | `1` |
| `FIELD_OPTIONALLY_ENCLOSED_BY` | The quote character around a field | `'"'` |
| `PARSE_HEADER` | Read column names from the first line | Used in the next lesson |

```sql
CREATE OR REPLACE FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT
  TYPE = CSV
  SKIP_HEADER = 1
  FIELD_OPTIONALLY_ENCLOSED_BY = '"';
```

`DESC FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT` lists every option and its value. The defaults handle the rest. For example, a new line means `\n` or `\r\n`, so a file saved on Windows loads the same way. `raw_orders.csv` happens to be one of those.

`OR REPLACE` is fine on a file format, because it holds no data. It is not fine on a stage: replacing a stage drops it, and its files with it.

![The three internal stage forms are the user stage, the table stage and the named stage LEARN_SNOWFLAKE.RAW.LANDING that the course uses, and CSV_FMT skips the header line of raw_orders.csv.](../../images/stage3/stages_formats/stage_kinds.png)

## PUT: upload a file

`PUT` copies a local file to an internal stage:

```sql
PUT file://data/raw_orders.csv @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;
```

- `AUTO_COMPRESS = TRUE` gzips the file on the way up, so the stage holds `raw_orders.csv.gz`. This is the default. `COPY INTO` detects the compression when it reads the file.
- `OVERWRITE = TRUE` replaces a staged file of the same name. The default, `FALSE`, leaves the staged file as it is.
- `PUT` runs from a client: the Python connector that `snowflake-learn` uses, `snow sql`, or a driver. It does not run in a Snowsight worksheet. Snowsight has its own upload screen for small files.

The Snowflake docs write the path as an absolute one, like `file:///Users/you/learn-data/snowflake/data/raw_orders.csv`. The course writes `file://data/raw_orders.csv` instead. That path is relative, so it is read from the folder the client runs in. `snowflake-learn` runs every exercise from the course folder, where `data/` is. Run it from the same folder if you use `snow sql -f`.

![PUT copies raw_customers.csv, raw_orders.csv and raw_payments.csv into LEARN_SNOWFLAKE.RAW.LANDING as gzip files, and COPY INTO then loads them into the RAW tables as 100, 99 and 113 rows.](../../images/stage3/put_files/local_to_table.png)

## Common pitfalls

- **Running PUT from another folder.** The relative path then points nowhere. Run it from the course folder.
- **Replacing the stage.** `CREATE OR REPLACE STAGE` deletes the files you uploaded.
- **Forgetting the header.** Without `SKIP_HEADER = 1`, `COPY` tries to load `id,user_id,order_date,status` as a row and fails on the types.
- **Short names.** Write `LEARN_SNOWFLAKE.RAW.LANDING`, not `LANDING`. A short name depends on the session's current schema.

## Walkthrough

1. Open `exercises/stage3/stage_and_format.sql`. Create `CSV_FMT` and the `LANDING` stage. Press `v`.
2. Open `exercises/stage3/put_files.sql`. `PUT` the three files. Press `v`.
3. Run `LIST @LEARN_SNOWFLAKE.RAW.LANDING;` to see the three `.csv.gz` files.
