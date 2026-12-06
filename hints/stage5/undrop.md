## Hint 1

Three statements after the `USE` lines: create the table if it is missing, drop it, undrop it.

A dropped table is not deleted straight away. It stays in Time Travel for its retention period, and `UNDROP TABLE` puts it back with its rows. `SHOW TABLES HISTORY` lists dropped tables with a `dropped_on` time.

## Hint 2

The shape of the file:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_TT AS
SELECT * FROM ...;

DROP TABLE ...;

UNDROP TABLE ...;
```

Why `IF NOT EXISTS`: `UNDROP` fails when a table with the same name exists. `CREATE OR REPLACE` would drop the old table and make a new one, and that is fine for one run. Here the file must pass twice in a row. After the first run `ORDERS_TT` exists again, so the second run must not create a second version before it drops.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_TT AS
SELECT * FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

DROP TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT;

UNDROP TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT;
```

On a second run `CREATE TABLE IF NOT EXISTS` does nothing, `DROP` drops the table you restored last time, and `UNDROP` brings it back. The table keeps whatever rows it had: 95 if you did "Restore deleted rows" first, 99 if not.

If `UNDROP` fails with "already exists", something created a new `ORDERS_TT` between the `DROP` and the `UNDROP`. If the file stopped after the `DROP`, the table is gone for now: run `UNDROP TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT;` on its own, or run the file again and `IF NOT EXISTS` makes a fresh copy. Run `SHOW TABLES HISTORY LIKE 'ORDERS_TT' IN SCHEMA LEARN_SNOWFLAKE.WORK;` to see every version and its `dropped_on`. The restored version shows `dropped_on` as `NULL` again.
