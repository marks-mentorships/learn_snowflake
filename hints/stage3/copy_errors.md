## Hint 1

Two statements after the `USE` lines: a `PUT` for `data/bad_orders.csv`, then a `COPY INTO` with `VALIDATION_MODE = RETURN_ERRORS` as the last statement.

`VALIDATION_MODE` makes `COPY` read the file and report what would fail, without loading anything. `bad_orders.csv` has five rows. Two have an `order_date` that is not a date, so the result has two rows.

This exercise needs `RAW_ORDERS`, because validation checks each value against the table's column types. If the table is missing, finish "Load the raw tables" first.

## Hint 2

The shape of the file:

```sql
PUT file://data/bad_orders.csv @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;

COPY INTO LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/bad_orders.csv
  FILE_FORMAT = (FORMAT_NAME = ...)
  VALIDATION_MODE = ...;
```

Leave out `ON_ERROR`. `VALIDATION_MODE` does not load, but `ON_ERROR = CONTINUE` without it would load the three good rows, and `RAW_ORDERS` must stay at 99.

## Hint 3

The full file after the `USE` lines:

```sql
PUT file://data/bad_orders.csv @LEARN_SNOWFLAKE.RAW.LANDING AUTO_COMPRESS = TRUE OVERWRITE = TRUE;

COPY INTO LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  FROM @LEARN_SNOWFLAKE.RAW.LANDING/bad_orders.csv
  FILE_FORMAT = (FORMAT_NAME = LEARN_SNOWFLAKE.RAW.CSV_FMT)
  VALIDATION_MODE = RETURN_ERRORS;
```

The result has the columns `ERROR`, `FILE`, `LINE`, `CHARACTER`, `BYTE_OFFSET`, `CATEGORY`, `CODE`, `SQL_STATE`, `COLUMN_NAME`, `ROW_NUMBER` and `ROW_START_LINE`. `ERROR` says which value failed and `LINE` says where it is in the file. If you loaded the bad rows by mistake, run "Load the raw tables" again: it recreates `RAW_ORDERS` with 99 rows.
