## Hint 1

Six statements after the `USE` lines: three `CREATE OR REPLACE TABLE` and three `COPY INTO`, one pair per file.

The tables must exist before `COPY` can fill them. `COPY` matches the file's columns to the table's columns by position, so list the columns in the same order as the CSV header.

This exercise needs the three files in `@LEARN_SNOWFLAKE.RAW.LANDING` and the format `CSV_FMT`. If `COPY` finds no files, finish "Upload the raw files" first. If the format is missing, finish "Create a file format and a stage".

## Hint 2

The shape of one table and its load:

```sql
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.RAW.RAW_ORDERS (
  id INTEGER, user_id INTEGER, order_date DATE, status VARCHAR
);
COPY INTO LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.CSV_FMT);
```

Why `OR REPLACE`: each table keeps load metadata, a record of the files it loaded in the last 64 days. A second `COPY` of an unchanged file into the same table is skipped and loads 0 rows. A fresh table has no load metadata, so re-running this file loads the data again instead of skipping it or doubling it.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS (
  id INTEGER, first_name VARCHAR, last_name VARCHAR
);
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.RAW.RAW_ORDERS (
  id INTEGER, user_id INTEGER, order_date DATE, status VARCHAR
);
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS (
  id INTEGER, order_id INTEGER, payment_method VARCHAR, amount INTEGER
);

COPY INTO LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/raw_customers.csv
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.CSV_FMT);
COPY INTO LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.CSV_FMT);
COPY INTO LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/raw_payments.csv
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.CSV_FMT);
```

If a count is 0, the file was not in the stage: run `LIST @LEARN_SNOWFLAKE.RAW.LANDING;`. If a count is too high, a `COPY` read more than one file: name the file after `LANDING/`. The tables are new, so the future grant from Stage 2 gives `LEARN_READER` `SELECT` on each one.
