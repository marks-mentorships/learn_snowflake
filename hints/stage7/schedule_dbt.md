## Hint 1

Two statements after the `USE` lines: a `CREATE OR REPLACE TASK` whose body is one `EXECUTE DBT PROJECT`, and an `EXECUTE TASK`.

A task body is one SQL statement, and `EXECUTE DBT PROJECT` is a SQL statement like any other. The task needs a warehouse: Snowflake does not run dbt projects from serverless tasks.

## Hint 2

The shape of the task:

```sql
CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY
  WAREHOUSE = LEARN_WH
  SCHEDULE = 'USING CRON 0 6 * * * UTC'
AS
EXECUTE DBT PROJECT ... ARGS = '...';
```

`USING CRON 0 6 * * * UTC` means minute 0 of hour 6, every day, in UTC. The `ARGS` are the same dbt command you ran by hand in the previous exercise.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY
  WAREHOUSE = LEARN_WH
  SCHEDULE = 'USING CRON 0 6 * * * UTC'
AS
EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'build --target prod';

EXECUTE TASK LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY;
```

The task is created suspended, and `EXECUTE TASK` runs it once without resuming it. The checker reads `TASK_HISTORY` until the run ends, for up to five minutes. A run builds every model in `DBT_PROD`: the staging views and `CUSTOMER_ORDERS` are replaced, `ORDERS` merges, and `CUSTOMER_ORDER_COUNTS_DT` has no config change, so dbt leaves it and its hook suspends it again.

The file is safe to run again: `CREATE OR REPLACE TASK` replaces the task, and each `EXECUTE TASK` adds one run. If the run ends `FAILED`, the checker shows the error; most often the project object is missing, or the last deploy has a model that does not build. Run "Deploy and run the project inside Snowflake" again first.
