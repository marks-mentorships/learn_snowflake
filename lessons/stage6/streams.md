# Streams

A nightly job that rebuilds a whole table from scratch works until the table gets big. Then you want to process only the rows that changed since the last run. Snowflake tracks those changes for you with a **stream**: an object you query like a table that returns only what changed.

## A stream is a bookmark

A stream stores one thing: an **offset**, a point between two versions of its source table. Querying the stream returns every row that changed after the offset, up to now. The stream holds no table data of its own. It reads the table's version history, the same history that Time Travel uses in Stage 5.

```sql
CREATE OR REPLACE STREAM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM
  ON TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SRC;
```

A new stream's offset is the table's current version, so it starts empty. The first stream on a table adds a few hidden change-tracking columns to the table. They take a little storage and do not change the rows.

## What a stream returns

A stream has the same columns as its table, plus three:

| Column | Meaning |
|---|---|
| `METADATA$ACTION` | `INSERT` or `DELETE` |
| `METADATA$ISUPDATE` | `TRUE` when the row is half of an `UPDATE` |
| `METADATA$ROW_ID` | a stable ID for the row in the source table |

There is no `UPDATE` action. An update shows as a pair: a `DELETE` of the old version and an `INSERT` of the new one, both with `METADATA$ISUPDATE = TRUE`.

The exercise changes four rows after creating the stream:

```sql
INSERT INTO LEARN_SNOWFLAKE.WORK.ORDERS_SRC (ID, USER_ID, ORDER_DATE, STATUS) VALUES
  (1001, 1,  '2018-04-10', 'placed'),
  (1002, 3,  '2018-04-10', 'placed'),
  (1003, 50, '2018-04-11', 'placed');

UPDATE LEARN_SNOWFLAKE.WORK.ORDERS_SRC SET STATUS = 'completed' WHERE ID = 1;
```

and the stream returns 5 rows:

| ID | STATUS | METADATA$ACTION | METADATA$ISUPDATE |
|---|---|---|---|
| 1 | returned | DELETE | TRUE |
| 1 | completed | INSERT | TRUE |
| 1001 | placed | INSERT | FALSE |
| 1002 | placed | INSERT | FALSE |
| 1003 | placed | INSERT | FALSE |

![ORDERS_STREAM keeps only an offset after the copy of 99 rows; the 3 inserts and the update of order 1 after it come back as 5 rows, with the update as a DELETE and INSERT pair marked ISUPDATE.](../../images/stage6/streams/stream_rows.png)

A stream shows the net change between its offset and now, not every statement. If you insert a row and then update it, the stream shows one plain insert with the new values. If you insert a row and delete it again, the stream shows nothing for it.

## When a stream is consumed

Reading a stream with `SELECT` does not move the offset. You can query it as often as you like, and the checker does. The offset moves only when the stream is read inside a DML statement that commits: `INSERT ... SELECT FROM stream`, `MERGE ... USING stream`, a `CREATE TABLE ... AS SELECT` from the stream, or `COPY INTO` a location. After that commit, the offset jumps to the version the transaction started at, and the stream is empty until the table changes again.

Two consequences:

- **One stream per consumer.** If two jobs read the same stream, the first one to commit takes all the rows. Give each job its own stream. Streams are cheap, since they only store an offset.
- **Several statements, one set of changes.** If you need the same changes in two DML statements, wrap them in `BEGIN ... COMMIT`. Inside the transaction both see the same rows, and the offset moves once at the commit.

In this stage, the `MERGE` in "Apply the stream with a task" consumes `ORDERS_STREAM`. After that, the check of "Capture changes with a stream" finds 0 rows. Run that exercise again to refill the stream.

## Stale streams

A stream relies on the table's history. If the offset falls outside the table's retention period, the changes it points to are gone and the stream becomes **stale**: you cannot read it and must recreate it. To give you time, Snowflake extends the table's retention for an unconsumed stream, up to 14 days by default (`MAX_DATA_EXTENSION_TIME_IN_DAYS`). `SHOW STREAMS` has a `stale_after` column with the predicted time.

Replacing the source table also makes its streams stale. `CREATE OR REPLACE TABLE` drops the old table and its history, and a stream is linked to the table, not its name. That is why the exercise replaces the table first and the stream right after it.

## Append-only streams

A standard stream tracks inserts, updates and deletes. An `APPEND_ONLY = TRUE` stream tracks only inserts, which is cheaper to compute. It fits raw tables that only ever grow, such as a landing table filled by Snowpipe.

## Making the exercise re-runnable

A stream keeps every change since its offset. Run the inserts twice into the same table and stream and you have 6 inserted rows, and the second run of `INSERT` adds duplicate IDs to the table. So the exercise starts over each time:

1. `CREATE OR REPLACE TABLE ORDERS_SRC AS SELECT * FROM RAW.RAW_ORDERS`: back to 99 rows.
2. `CREATE OR REPLACE STREAM ORDERS_STREAM ON TABLE ORDERS_SRC`: offset after the copy, no changes.
3. The `INSERT` and the `UPDATE`: 3 inserts and one update pair, every run.

## Common pitfalls

- **Stream before the copy.** If the stream is created before `CREATE OR REPLACE TABLE`, it points at the dropped table and goes stale.
- **Expecting `SELECT` to consume.** It never does. Only DML that commits does.
- **Updating the new rows.** An insert followed by an update since the offset is one insert. Update an old order to see an update pair.
- **Sharing a stream between jobs.** Whichever job commits first takes all the changes. The other sees none.

## Walkthrough

1. Open `exercises/stage6/stream_changes.sql`. Copy the table, create the stream, insert three orders and update order 1. Press `v`: 3 inserts and 2 update rows.
2. Run `SELECT ID, STATUS, METADATA$ACTION, METADATA$ISUPDATE FROM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM ORDER BY ID;` twice. The rows are still there: a `SELECT` does not consume them.
3. Run `SHOW STREAMS IN SCHEMA LEARN_SNOWFLAKE.WORK;` and find `stale_after`.
