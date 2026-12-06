-- Exercise: capture changes with a stream
--
-- Goal: put a stream on a table, change some rows, and read the changes.
--
-- Before you start: finish "Load the raw tables", so
-- LEARN_SNOWFLAKE.RAW.RAW_ORDERS holds 99 rows. If it does not, run:
-- snowflake-learn catch-up 3
--
-- Task:
--   1. Create the table LEARN_SNOWFLAKE.WORK.ORDERS_SRC as a copy of
--      LEARN_SNOWFLAKE.RAW.RAW_ORDERS.
--   2. Create the stream LEARN_SNOWFLAKE.WORK.ORDERS_STREAM on ORDERS_SRC.
--   3. Insert 3 new orders into ORDERS_SRC, with IDs 1001, 1002 and 1003
--      (any USER_ID, ORDER_DATE and STATUS you like).
--   4. Update order 1 in ORDERS_SRC: set its STATUS to 'completed'.
--
-- Tips:
--   Use CREATE OR REPLACE for both the table and the stream, in that order,
--   and only then change rows. A fresh table and a fresh stream start from
--   zero changes, so the counts are the same every time you run the file.
--   Do not update the new orders 1001 to 1003: a row inserted and then
--   updated since the stream's offset shows up as a single insert.
--   Selecting from a stream does not use up its rows. Only a DML statement
--   that reads the stream does, like the MERGE in the next exercise. After
--   "Apply the stream with a task", run this file again to refill it.
--
-- Check it: press v in snowflake-learn. Expect 3 inserted rows and 2 update
-- rows (the old and the new version of order 1).
-- Look at the result:
--   SELECT ID, STATUS, METADATA$ACTION, METADATA$ISUPDATE
--     FROM LEARN_SNOWFLAKE.WORK.ORDERS_STREAM ORDER BY ID;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. copy RAW_ORDERS into WORK.ORDERS_SRC

-- TODO: 2. create ORDERS_STREAM on ORDERS_SRC

-- TODO: 3. insert orders 1001, 1002 and 1003

-- TODO: 4. set order 1 to 'completed'
