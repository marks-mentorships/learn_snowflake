-- Exercise: set retention and use a transient table
--
-- Goal: keep a week of history on a table that matters, and none on a
-- scratch table that does not.
--
-- Before you start: finish "Restore deleted rows", so
-- LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED exists.
--
-- Task:
--   1. Set DATA_RETENTION_TIME_IN_DAYS = 7 on
--      LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED.
--   2. Create the transient table LEARN_SNOWFLAKE.WORK.SCRATCH (ID INT) with
--      DATA_RETENTION_TIME_IN_DAYS = 0, if it does not exist yet.
--
-- Tips:
--   Retention above 1 day needs Enterprise edition. The course trial is
--   Enterprise, which allows up to 90 days on permanent tables.
--   A transient table has no Fail-safe, and its retention can only be 0 or 1.
--   Re-running "Restore deleted rows" replaces ORDERS_RESTORED and resets its
--   retention to the default. Run this file again after it.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   SHOW TABLES LIKE '%' IN SCHEMA LEARN_SNOWFLAKE.WORK;
--   (read the kind and retention_time columns)

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. set 7 days of retention on ORDERS_RESTORED

-- TODO: 2. create the transient table SCRATCH with no retention
