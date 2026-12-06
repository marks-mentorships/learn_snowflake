# Tasks and task graphs

A stream tells you what changed. Something still has to read it on a schedule and apply the changes. In Snowflake that is a **task**: one SQL statement (or a stored procedure call) with a schedule, run by Snowflake without any outside scheduler.

## A task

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
WHEN MATCHED THEN UPDATE SET
  t.USER_ID = s.USER_ID, t.ORDER_DATE = s.ORDER_DATE, t.STATUS = s.STATUS
WHEN NOT MATCHED AND s.METADATA$ACTION = 'INSERT' THEN
  INSERT (ID, USER_ID, ORDER_DATE, STATUS)
  VALUES (s.ID, s.USER_ID, s.ORDER_DATE, s.STATUS);
```

- `SCHEDULE` is an interval (`'60 MINUTES'`, `'10 SECONDS'`) or a cron line (`'USING CRON 0 6 * * * UTC'`).
- `WHEN` is checked before each run. If it is false, the run is skipped and the warehouse stays asleep.
- The body is the `MERGE`. It reads the stream inside DML, so a successful run consumes the stream.

The `WHERE` in the `USING` subquery drops the `DELETE` half of each update. Without it, order 1 appears twice in the source, once as `DELETE` and once as `INSERT`, and the `MERGE` fails with "Duplicate row detected during DML action".

![EXECUTE TASK runs the suspended task APPLY_ORDERS once; it checks SYSTEM$STREAM_HAS_DATA, and its MERGE reads ORDERS_STREAM and writes orders 1001 to 1003 and order 1 into ORDERS_CURRENT, which empties the stream.](../../images/stage6/task_merge/stream_task_merge.png)

## WHEN SYSTEM$STREAM_HAS_DATA

`SYSTEM$STREAM_HAS_DATA` returns `TRUE` when the stream has rows. Snowflake evaluates `WHEN` in the cloud services layer, not on the warehouse, so a skipped run never resumes `LEARN_WH`. It is not quite free: each skipped check adds a small cloud services charge. Still, a task that checks every 5 minutes and runs twice a day costs two warehouse runs, not 288. Match the schedule to how often data arrives.

Checking an empty stream with `SYSTEM$STREAM_HAS_DATA` also keeps it from going stale.

## Suspended, resumed, run once

Every new task is created **suspended**. A suspended task never runs on its schedule.

- `ALTER TASK ... RESUME` starts the schedule.
- `ALTER TASK ... SUSPEND` stops it.
- `EXECUTE TASK ...` runs a standalone or root task once, now, without resuming it.

`EXECUTE TASK` returns as soon as the run is scheduled, not when it finishes. To see the result, query task history:

```sql
SELECT NAME, STATE, SCHEDULED_TIME, ERROR_MESSAGE
  FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.TASK_HISTORY(TASK_NAME => 'APPLY_ORDERS'))
 ORDER BY SCHEDULED_TIME DESC;
```

`STATE` goes from `SCHEDULED` to `EXECUTING` to `SUCCEEDED`, `FAILED`, `SKIPPED` or `CANCELLED`. The checker polls this until the run ends. `EXECUTE TASK ... AWAIT` waits for the run inside the statement instead.

Every exercise in this course leaves its tasks suspended and runs them with `EXECUTE TASK`. A resumed task with a 60-minute schedule wakes the warehouse up to 24 times a day, and a trial account's credits go on runs nobody looks at. When you build a real pipeline, test it the same way: run it by hand while it is suspended, then resume it.

`SHOW TASKS` has a `state` column with `started` or `suspended`, a `schedule` column, a `condition` column with the `WHEN` text and a `definition` column with the body.

## Warehouse or serverless

A task with `WAREHOUSE = ...` runs on that warehouse, and you pay for the warehouse while it runs, with the 60-second minimum each time it resumes. Leave out `WAREHOUSE` and the task is **serverless**: Snowflake picks and sizes the compute and bills for what the run uses.

- **Serverless** suits short, regular tasks, where a warehouse would resume for a few seconds of work and bill a full minute. The owner role needs the `EXECUTE MANAGED TASK` privilege.
- **Warehouse** suits tasks that share a warehouse that is running anyway, or that must not be interrupted. Serverless runs can occasionally fail on shared compute and should be safe to re-run.

The exercises use `LEARN_WH`, so all compute for the course shows up on one warehouse.

## Who can run tasks

A task runs with the privileges of the role that owns it. That role needs `CREATE TASK` on the schema to create it, `USAGE` on the warehouse, the account-level `EXECUTE TASK` privilege to run it (on a schedule or by hand), and the privileges for the SQL in the body. The exercises use `ACCOUNTADMIN`, which has all of them.

## Task graphs

A task can name other tasks with `AFTER`. It then runs when they finish. Together they form a **task graph** with one root:

```sql
CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_ROOT
  WAREHOUSE = LEARN_WH
AS
SELECT 1;

CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD
  WAREHOUSE = LEARN_WH
  AFTER LEARN_SNOWFLAKE.WORK.GRAPH_ROOT
AS
INSERT INTO LEARN_SNOWFLAKE.WORK.GRAPH_RUNS SELECT CURRENT_TIMESTAMP();

ALTER TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD RESUME;

EXECUTE TASK LEARN_SNOWFLAKE.WORK.GRAPH_ROOT;
```

The rules:

- Only the root has a schedule. Child tasks cannot have one. A root without a schedule runs only when started with `EXECUTE TASK`.
- `EXECUTE TASK` works only on the root. It runs a suspended root without resuming it, but it **skips child tasks that are suspended**. So the child is resumed and the root is not.
- The root must be suspended before you recreate any task in the graph or add or remove a child.
- A child with several predecessors waits for all of them.
- `SHOW TASKS` lists each child's `predecessors` as a JSON array of fully qualified names.

![EXECUTE TASK starts the suspended root GRAPH_ROOT once, and GRAPH_CHILD runs after it and inserts a row into GRAPH_RUNS only because it was resumed.](../../images/stage6/tasks/task_graph.png)

A graph can also have one **finalizer** task, created with `FINALIZE = <root>`. It runs after every other task in the graph has run to completion. Use it to release resources, clean up and send notifications.

In the exercise, the child is resumed and the root is suspended with no schedule. The child costs nothing between runs, because nothing starts the root except you.

## Common pitfalls

- **Resuming the task to test it.** Use `EXECUTE TASK`. A resumed task keeps running after you have moved on.
- **A suspended child.** `EXECUTE TASK` on the root skips it, and task history shows no run for it.
- **Running a child directly.** `EXECUTE TASK` on a child is an error. Start the root.
- **Reading the result too early.** `EXECUTE TASK` returns before the run ends. Check task history, or use `AWAIT`.
- **An empty stream.** With `WHEN SYSTEM$STREAM_HAS_DATA`, a run with nothing to do is `SKIPPED`. That is why "Apply the stream with a task" changes order 1 before it runs the task.

## Walkthrough

1. Open `exercises/stage6/task_merge.sql`. Create `ORDERS_CURRENT`, the task and run it once. Press `v`. The checker waits for the run.
2. Run `SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM;`. It is empty: the `MERGE` consumed it.
3. Open `exercises/stage6/task_graph.sql`. Create the two tasks, resume the child, run the root. Press `v`.
4. In Snowsight, open Transformation, then Tasks, find `GRAPH_ROOT` and look at the graph and its run history.
