## Hint 1

Five statements after the `USE` lines: the root task, the table, the child task, an `ALTER TASK ... RESUME` and an `EXECUTE TASK`.

A task graph starts at one root task. Every other task names its predecessors with `AFTER` and runs when they finish. Only the root can have a schedule, and only the root can be started with `EXECUTE TASK`.

## Hint 2

The shape of the file:

```sql
CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_ROOT
  WAREHOUSE = LEARN_WH
AS
SELECT 1;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.GRAPH_RUNS (RAN_AT TIMESTAMP_LTZ);

CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD
  WAREHOUSE = LEARN_WH
  AFTER ...
AS
INSERT INTO ...;

ALTER TASK ... RESUME;

EXECUTE TASK ...;
```

`EXECUTE TASK` runs a suspended root once, but it skips child tasks that are suspended. Resume the child, not the root.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_ROOT
  WAREHOUSE = LEARN_WH
AS
SELECT 1;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.GRAPH_RUNS (RAN_AT TIMESTAMP_LTZ);

CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD
  WAREHOUSE = LEARN_WH
  AFTER LEARN_SNOWFLAKE.WORK.GRAPH_ROOT
AS
INSERT INTO LEARN_SNOWFLAKE.WORK.GRAPH_RUNS SELECT CURRENT_TIMESTAMP();

ALTER TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD RESUME;

EXECUTE TASK LEARN_SNOWFLAKE.WORK.GRAPH_ROOT;
```

The root has no schedule, so it never runs on its own. The child is resumed but has no schedule either: it runs only after the root, and the root only runs when you start it. Each run adds one row to `GRAPH_RUNS`.

The file is safe to run again. The root is never resumed, which Snowflake requires before a task in the graph is recreated. Recreating the child links it to the new root and leaves it suspended, and the `ALTER TASK ... RESUME` after it starts it again.

If the checker says GRAPH_CHILD "has not started yet", the child was suspended when the root ran, and Snowflake skipped it. Check `SHOW TASKS LIKE 'GRAPH_CHILD' IN SCHEMA LEARN_SNOWFLAKE.WORK;`: `state` should be `started` and `predecessors` should list `LEARN_SNOWFLAKE.WORK.GRAPH_ROOT`. The child waits for the root to finish, so press `v` again after a minute if it is still running.
