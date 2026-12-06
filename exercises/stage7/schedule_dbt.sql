-- Exercise: schedule the project with a task
--
-- Goal: a task that runs dbt build --target prod every night inside
-- Snowflake, run once by hand and left suspended.
--
-- Before you start: finish "Deploy and run the project inside Snowflake", so
-- the dbt project object LEARN_SNOWFLAKE.WORK.LEARN_DBT exists.
--
-- Task:
--   1. Create the task LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY:
--        WAREHOUSE = LEARN_WH
--        SCHEDULE = 'USING CRON 0 6 * * * UTC'
--      Its body is one statement:
--        EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'build --target prod'
--   2. Run the task once with EXECUTE TASK. Do not resume it.
--
-- Tips:
--   A task that runs a dbt project needs a warehouse of its own: serverless
--   tasks cannot run EXECUTE DBT PROJECT. Use LEARN_WH, the warehouse of the
--   prod target, so one run wakes one warehouse.
--   The task runs with the privileges of its owner, here ACCOUNTADMIN, and
--   dbt uses the role in dbt_projects_profiles.yml, LEARN_TRANSFORMER. The
--   run can do only what both roles can do.
--   EXECUTE TASK returns before the run finishes. The checker waits for it,
--   up to five minutes, because dbt builds every model.
--   A new task is created suspended. Leave it that way: a resumed task wakes
--   LEARN_WH every night.
--
-- Check it: press v in snowflake-learn. Expect the task's definition to run
-- EXECUTE DBT PROJECT, the task to be suspended and its last run SUCCEEDED.
-- Look at the result:
--   SHOW TASKS LIKE 'DBT_NIGHTLY' IN SCHEMA LEARN_SNOWFLAKE.WORK;
--   SELECT STATE, ERROR_MESSAGE, SCHEDULED_TIME
--     FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.TASK_HISTORY(TASK_NAME => 'DBT_NIGHTLY'))
--    ORDER BY SCHEDULED_TIME DESC;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the task DBT_NIGHTLY

-- TODO: 2. run it once
