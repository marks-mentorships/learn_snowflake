## Hint 1

Three statements after the ready-made `UPDATE`: a target table, a task and an `EXECUTE TASK`.

A task wraps one SQL statement with a schedule and an optional `WHEN` condition. `SYSTEM$STREAM_HAS_DATA` is checked in the cloud services layer, without a warehouse, so a scheduled task with this condition only wakes `LEARN_WH` when the stream has rows.

This exercise needs `ORDERS_SRC` and `ORDERS_STREAM` from "Capture changes with a stream". If the `UPDATE` fails because `ORDERS_SRC` does not exist, do that exercise first.

## Hint 2

The shape of the task:

```sql
CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.APPLY_ORDERS
  WAREHOUSE = LEARN_WH
  SCHEDULE = '60 MINUTES'
  WHEN SYSTEM$STREAM_HAS_DATA('LEARN_SNOWFLAKE.WORK.ORDERS_STREAM')
AS
MERGE INTO LEARN_SNOWFLAKE.WORK.ORDERS_CURRENT t
USING (
  SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM
   WHERE NOT (METADATA$ACTION = 'DELETE' AND METADATA$ISUPDATE)
) s
ON t.ID = s.ID
WHEN MATCHED AND s.METADATA$ACTION = 'DELETE' THEN DELETE
WHEN MATCHED THEN UPDATE SET ...
WHEN NOT MATCHED AND s.METADATA$ACTION = 'INSERT' THEN INSERT ...;
```

The `WHERE` drops the `DELETE` half of each update, so every ID appears once in the source. The remaining `DELETE` rows are real deletes. Create `ORDERS_CURRENT` before the task, with `CREATE TABLE IF NOT EXISTS ... LIKE`, so a second run keeps the rows it already has.

## Hint 3

The full file after the `USE` lines and the ready-made `UPDATE`:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_CURRENT
  LIKE LEARN_SNOWFLAKE.WORK.ORDERS_SRC;

CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.APPLY_ORDERS
  WAREHOUSE = LEARN_WH
  SCHEDULE = '60 MINUTES'
  WHEN SYSTEM$STREAM_HAS_DATA('LEARN_SNOWFLAKE.WORK.ORDERS_STREAM')
AS
MERGE INTO LEARN_SNOWFLAKE.WORK.ORDERS_CURRENT t
USING (
  SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM
   WHERE NOT (METADATA$ACTION = 'DELETE' AND METADATA$ISUPDATE)
) s
ON t.ID = s.ID
WHEN MATCHED AND s.METADATA$ACTION = 'DELETE' THEN DELETE
WHEN MATCHED THEN UPDATE SET
  t.USER_ID = s.USER_ID, t.ORDER_DATE = s.ORDER_DATE, t.STATUS = s.STATUS
WHEN NOT MATCHED AND s.METADATA$ACTION = 'INSERT' THEN
  INSERT (ID, USER_ID, ORDER_DATE, STATUS)
  VALUES (s.ID, s.USER_ID, s.ORDER_DATE, s.STATUS);

EXECUTE TASK LEARN_SNOWFLAKE.WORK.APPLY_ORDERS;
```

The first run copies orders 1, 1001, 1002 and 1003 into `ORDERS_CURRENT` and empties the stream. The task stays suspended: `CREATE TASK` makes it suspended and `EXECUTE TASK` runs it once without resuming it.

Why it passes when you run it again: the ready-made `UPDATE` flips order 1 between `completed` and `shipped` on every run, so the stream always has a change and the `WHEN` condition is true. Without it, a second run would find an empty stream and the run would be skipped, not succeeded. The `MERGE` updates rows it already has instead of inserting them twice, so the count of orders 1001 to 1003 stays 3.

After this exercise the stream is empty, so the check of "Capture changes with a stream" would fail. Running that file again resets the stream, and this file still passes after it.

If the last run `FAILED`, the checker shows the error. "Duplicate row detected during DML action" means the `WHERE` that drops the `DELETE` half is missing. If the checker says the run is still going, press `v` again in a minute.
