## Hint 1

Four statements after the `USE` lines: a copy of `RAW_ORDERS`, a stream on the copy, an `INSERT` and an `UPDATE`.

A stream is a bookmark on a table. It stores an offset, the table version it was created at, and returns every row that changed after that point. Each row comes with three extra columns: `METADATA$ACTION` (`INSERT` or `DELETE`), `METADATA$ISUPDATE` and `METADATA$ROW_ID`.

This exercise needs `RAW_ORDERS` with 99 rows. If it is missing, run `snowflake-learn catch-up 3`.

## Hint 2

The shape of the file:

```sql
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SRC AS
SELECT * FROM ...;

CREATE OR REPLACE STREAM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM
  ON TABLE ...;

INSERT INTO LEARN_SNOWFLAKE.WORK.ORDERS_SRC (ID, USER_ID, ORDER_DATE, STATUS) VALUES
  (1001, ...), (1002, ...), (1003, ...);

UPDATE LEARN_SNOWFLAKE.WORK.ORDERS_SRC SET STATUS = ... WHERE ID = 1;
```

The order matters. The stream only sees changes made after it was created, so the `INSERT` and `UPDATE` come last. Replacing the table first matters too: a stream keeps every change since its offset, so without a fresh table and a fresh stream, a second run would show 6 inserts instead of 3.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SRC AS
SELECT * FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

CREATE OR REPLACE STREAM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM
  ON TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SRC;

INSERT INTO LEARN_SNOWFLAKE.WORK.ORDERS_SRC (ID, USER_ID, ORDER_DATE, STATUS) VALUES
  (1001, 1,  '2018-04-10', 'placed'),
  (1002, 3,  '2018-04-10', 'placed'),
  (1003, 50, '2018-04-11', 'placed');

UPDATE LEARN_SNOWFLAKE.WORK.ORDERS_SRC SET STATUS = 'completed' WHERE ID = 1;
```

The stream then holds 5 rows: 3 inserts with `METADATA$ISUPDATE = FALSE`, and the update of order 1 as a pair, a `DELETE` of the old `returned` row and an `INSERT` of the new `completed` row, both with `METADATA$ISUPDATE = TRUE`.

The file is safe to run again. Replacing `ORDERS_SRC` starts from 99 rows, and replacing the stream puts its offset after the copy, so it always ends with the same 5 rows.

If the checker finds 0 rows, something consumed the stream after this file ran: the `MERGE` in "Apply the stream with a task" does exactly that. Selecting from the stream does not. Run this file again to refill it. If you see 6 inserts, the stream was created before the copy, or the file was run twice without replacing the stream.
