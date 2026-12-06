# Time Travel

Someone runs a `DELETE` with the wrong `WHERE`, or drops the wrong table. In most databases the fix is a restore from last night's backup. In Snowflake you can read the table as it was a minute ago and copy the old rows back, with plain SQL.

## How it works

Snowflake never changes a micro-partition in place. A `DELETE`, `UPDATE` or `INSERT` writes new micro-partitions and marks the old ones as replaced. Each DML statement makes a new version of the table, and Snowflake keeps the replaced micro-partitions for the table's **retention period**. During that period you can:

- query the table as it was at any earlier point, with `AT` or `BEFORE`
- clone a table, schema or database as it was at an earlier point
- restore a dropped table, schema or database with `UNDROP`

The default retention is 1 day, on every edition. You do not turn Time Travel on. It is already on for every table.

## AT and BEFORE

`AT` and `BEFORE` go straight after the table name in a `FROM` clause. Each takes one of three ways to name a point in time:

```sql
-- 5 minutes ago (OFFSET is in seconds, and negative)
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT AT(OFFSET => -60*5);

-- at a timestamp
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT
  AT(TIMESTAMP => '2026-12-06 09:00:00'::TIMESTAMP_LTZ);

-- just before a statement ran
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT
  BEFORE(STATEMENT => '01b2c3d4-0000-1234-0000-000000000001');
```

`AT` includes the changes made at that point. `BEFORE` stops just short of them. With `STATEMENT`, the difference matters: `AT(STATEMENT => id)` includes what the statement did, and `BEFORE(STATEMENT => id)` is the table just before it ran. To undo a bad `DELETE`, use `BEFORE` with the `DELETE`'s query ID.

`STATEMENT` is the most precise of the three. A timestamp or an offset can land a second too early or too late. A query ID names exactly one change. You find it in Query History in Snowsight, or right after the statement with `LAST_QUERY_ID()`.

If the point you name is older than the retention period, or older than the table itself, the query fails with an error instead of returning partial data.

## Getting deleted rows back

The exercise copies `RAW_ORDERS` into a scratch table, deletes the 4 `returned` orders, and rebuilds the table from the version before the `DELETE`:

```sql
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT AS
SELECT * FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;              -- 99 rows

DELETE FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT WHERE STATUS = 'returned';   -- 95 left

SET del_qid = LAST_QUERY_ID();

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED AS
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT BEFORE(STATEMENT => $del_qid);   -- 99 rows
```

`SET` stores a value in a session variable, and `$del_qid` reads it back. `LAST_QUERY_ID()` returns the ID of the previous statement in the same session, so the `SET` must come right after the `DELETE`.

![The DELETE of the 4 returned orders leaves ORDERS_TT with 95 rows, and BEFORE(STATEMENT => $del_qid) reads the version just before it, so ORDERS_RESTORED gets all 99 rows back.](../../images/stage5/time_travel/restore_timeline.png)

In real life you would usually put only the missing rows back instead of making a second table:

```sql
INSERT INTO LEARN_SNOWFLAKE.WORK.ORDERS_TT
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT BEFORE(STATEMENT => $del_qid)
 WHERE STATUS = 'returned';
```

The exercise writes a separate `ORDERS_RESTORED` so the checker can count both tables: 95 in `ORDERS_TT` and 99 in `ORDERS_RESTORED`. It also works on copies in `WORK`. `RAW` stays exactly as Stage 3 loaded it, because later stages and the AI agents course read it.

## Dropping and undropping

`DROP TABLE` does not delete the data. The table moves into Time Travel for its retention period, and `UNDROP TABLE` restores it with all its rows:

```sql
DROP TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT;
UNDROP TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT;
```

![DROP TABLE moves ORDERS_TT and its 95 rows into Time Travel for the retention period, and UNDROP TABLE brings it back to the live schema.](../../images/stage5/time_travel_undrop/drop_undrop.png)

`SHOW TABLES HISTORY` lists dropped tables next to live ones. It adds a `dropped_on` column, which is `NULL` for a live table:

```sql
SHOW TABLES HISTORY LIKE 'ORDERS_TT' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

A few rules:

- **UNDROP fails if the name is taken.** If you drop `ORDERS_TT` and then create a new `ORDERS_TT`, the old one is still in Time Travel, but `UNDROP` refuses to restore it. Rename the new table first.
- **CREATE OR REPLACE is a drop.** It moves the old table into Time Travel and creates a new one. Each replace adds a dropped version to `SHOW TABLES HISTORY`.
- **The most recent version comes back.** If a name was dropped several times, `UNDROP` restores the latest dropped version. Run it again, after renaming, to reach older ones.
- **It goes back where it was.** A table is restored to the schema it was dropped from, even if your current schema is different.
- **Schemas and databases too.** `UNDROP SCHEMA` and `UNDROP DATABASE` work the same way. Dropping a database drops everything in it, and the children keep the database's retention, not their own, unless you dropped them first.

## Writing a file you can run twice

The checker runs your whole file every time you press `v`, so exercises must pass when run twice in a row.

`time_travel` uses `CREATE OR REPLACE`, which starts `ORDERS_TT` from 99 rows on every run, so the counts are always 95 and 99. Each run also replaces `ORDERS_RESTORED`, which resets its retention to the default: if you have already done "Set retention and use a transient table", run it again afterwards.

`undrop` cannot use `CREATE OR REPLACE`. It guards the create instead:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_TT AS
SELECT * FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;
DROP TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT;
UNDROP TABLE LEARN_SNOWFLAKE.WORK.ORDERS_TT;
```

On the first run the table may not exist, so `IF NOT EXISTS` creates it. On every later run it already exists, the create does nothing, and `DROP` then `UNDROP` act on the same table. The checker then looks in its own session's query history for a successful `UNDROP TABLE ... ORDERS_TT`.

## Common pitfalls

- **Using AT instead of BEFORE with a statement ID.** `AT(STATEMENT => $del_qid)` includes the `DELETE`, so you get 95 rows back, not 99.
- **A statement between the DELETE and the SET.** `LAST_QUERY_ID()` then returns that statement's ID.
- **Forgetting the $.** `del_qid` without `$` is read as a column name.
- **Deleting from RAW.** Exercises change copies in `WORK`. If `RAW_ORDERS` is not 99 rows, run `snowflake-learn catch-up 3`.
- **Waiting too long.** With the default 1-day retention, yesterday's mistake may already be out of Time Travel.

## Walkthrough

1. Open `exercises/stage5/time_travel.sql`. Copy, delete, save the query ID, restore. Press `v`: 99 and 95.
2. Run `SELECT COUNT(*) FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT AT(OFFSET => -60);` a minute or two after the exercise, and see the count from a minute ago.
3. Open `exercises/stage5/undrop.sql`. Create if missing, drop, undrop. Press `v`, then press `v` again to see it pass a second time.
4. Run `SHOW TABLES HISTORY LIKE 'ORDERS_TT' IN SCHEMA LEARN_SNOWFLAKE.WORK;` and read the `dropped_on` column.
