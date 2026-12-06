-- Exercise: undrop a table
--
-- Goal: drop a table, then bring it back with UNDROP.
--
-- Before you start: finish "Load the raw tables", so
-- LEARN_SNOWFLAKE.RAW.RAW_ORDERS holds 99 rows.
--
-- Task:
--   1. Create LEARN_SNOWFLAKE.WORK.ORDERS_TT as a copy of
--      LEARN_SNOWFLAKE.RAW.RAW_ORDERS, but only if it does not exist yet.
--   2. Drop LEARN_SNOWFLAKE.WORK.ORDERS_TT.
--   3. Undrop LEARN_SNOWFLAKE.WORK.ORDERS_TT.
--
-- Tips:
--   Use CREATE TABLE IF NOT EXISTS, not CREATE OR REPLACE. UNDROP fails if
--   a table with the same name exists, and the file has to work when you
--   run it twice: after the first run the table exists again.
--   UNDROP restores the most recent dropped version of the table, with the
--   rows it had when it was dropped.
--   The checker looks for a successful UNDROP TABLE in the query history
--   of its own session, so press v rather than running the file by hand.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   SHOW TABLES HISTORY LIKE 'ORDERS_TT' IN SCHEMA LEARN_SNOWFLAKE.WORK;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create ORDERS_TT if it does not exist

-- TODO: 2. drop it

-- TODO: 3. undrop it
