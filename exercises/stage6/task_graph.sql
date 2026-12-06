-- Exercise: run a small task graph
--
-- Goal: a root task and one child task that runs after it, started by hand.
--
-- Task:
--   1. Create the task LEARN_SNOWFLAKE.WORK.GRAPH_ROOT with
--      WAREHOUSE = LEARN_WH and no SCHEDULE. Its body can be SELECT 1.
--   2. Create the table LEARN_SNOWFLAKE.WORK.GRAPH_RUNS (RAN_AT TIMESTAMP_LTZ),
--      but only if it does not exist yet.
--   3. Create the task LEARN_SNOWFLAKE.WORK.GRAPH_CHILD with
--      WAREHOUSE = LEARN_WH and AFTER LEARN_SNOWFLAKE.WORK.GRAPH_ROOT. Its body:
--        INSERT INTO LEARN_SNOWFLAKE.WORK.GRAPH_RUNS SELECT CURRENT_TIMESTAMP()
--   4. Resume GRAPH_CHILD.
--   5. Run GRAPH_ROOT once with EXECUTE TASK.
--
-- Tips:
--   Create the root before the child: AFTER needs the root to exist.
--   EXECUTE TASK runs a suspended root without resuming it, but it skips
--   child tasks that are suspended. That is why step 4 resumes the child.
--   A resumed child with a suspended, unscheduled root costs nothing: it
--   only runs when you start the root by hand.
--   Child tasks cannot have a SCHEDULE. Do not resume GRAPH_ROOT.
--   CREATE OR REPLACE TASK is fine for both tasks. A recreated task starts
--   suspended, so the file resumes the child again on every run.
--
-- Check it: press v in snowflake-learn. Expect GRAPH_CHILD's last run to be
-- SUCCEEDED. It starts only after the root finishes, so give it a minute.
-- Look at the result:
--   SELECT * FROM LEARN_SNOWFLAKE.WORK.GRAPH_RUNS ORDER BY RAN_AT DESC;
--   SHOW TASKS IN SCHEMA LEARN_SNOWFLAKE.WORK;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the root task GRAPH_ROOT (no schedule)

-- TODO: 2. create GRAPH_RUNS if it does not exist

-- TODO: 3. create the child task GRAPH_CHILD after the root

-- TODO: 4. resume the child

-- TODO: 5. run the root once
