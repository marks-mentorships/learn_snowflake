-- Exercise: apply the stream with a task
--
-- Goal: a task that merges the stream's changes into a target table, run
-- once by hand and left suspended.
--
-- Before you start: finish "Capture changes with a stream", so
-- LEARN_SNOWFLAKE.WORK.ORDERS_SRC and LEARN_SNOWFLAKE.WORK.ORDERS_STREAM exist.
--
-- Task:
--   1. Create the table LEARN_SNOWFLAKE.WORK.ORDERS_CURRENT with the same
--      columns as ORDERS_SRC, but only if it does not exist yet:
--        CREATE TABLE IF NOT EXISTS ... LIKE LEARN_SNOWFLAKE.WORK.ORDERS_SRC
--   2. Create the task LEARN_SNOWFLAKE.WORK.APPLY_ORDERS:
--        WAREHOUSE = LEARN_WH
--        SCHEDULE = '60 MINUTES'
--        WHEN SYSTEM$STREAM_HAS_DATA('LEARN_SNOWFLAKE.WORK.ORDERS_STREAM')
--      Its body is one MERGE INTO ORDERS_CURRENT USING the stream, matched
--      on ID: insert new IDs, update IDs that are already there, delete
--      IDs the stream says were deleted.
--   3. Run the task once with EXECUTE TASK. Do not resume it.
--
-- Tips:
--   An UPDATE shows in the stream as two rows with METADATA$ISUPDATE = TRUE:
--   a DELETE of the old version and an INSERT of the new one. Leave the
--   DELETE half out of the MERGE's source, or the MERGE sees two source rows
--   for one target row and fails.
--   The MERGE reads the stream inside a DML statement, so it uses up the
--   stream's rows. The ready-made UPDATE below changes order 1 on every run,
--   so the stream always has a change and the WHEN condition lets the run
--   go ahead. Without it, a second run would find an empty stream and skip.
--   EXECUTE TASK returns before the run finishes. The checker waits for it.
--   A new task is created suspended. Leave it that way: a resumed task runs
--   every hour and wakes LEARN_WH each time the stream has data.
--
-- Check it: press v in snowflake-learn. Expect the task's last run to be
-- SUCCEEDED and ORDERS_CURRENT to hold orders 1001, 1002 and 1003.
-- Look at the result:
--   SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_CURRENT ORDER BY ID;
--   SHOW TASKS LIKE 'APPLY_ORDERS' IN SCHEMA LEARN_SNOWFLAKE.WORK;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- Ready-made: give the stream a change on every run (order 1 flips
-- between 'completed' and 'shipped').
UPDATE LEARN_SNOWFLAKE.WORK.ORDERS_SRC
   SET STATUS = IFF(STATUS = 'completed', 'shipped', 'completed')
 WHERE ID = 1;

-- TODO: 1. create ORDERS_CURRENT if it does not exist

-- TODO: 2. create the task APPLY_ORDERS with its WHEN and MERGE

-- TODO: 3. run it once
