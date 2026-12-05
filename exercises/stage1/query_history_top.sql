-- Exercise: find the slowest recent queries
--
-- Goal: read your own query history and see which statements took longest.
--
-- Task: write one SELECT over the QUERY_HISTORY table function that returns
-- the 10 slowest recent queries that ran on a warehouse. Return these columns:
--   QUERY_ID
--   WAREHOUSE_NAME
--   TOTAL_ELAPSED_TIME   in milliseconds
--
-- Tips:
--   The function is in the INFORMATION_SCHEMA of your course database:
--   TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY(...)).
--   It shows the last 7 days and has no delay. Do not use ACCOUNT_USAGE.
--   Queries that did not use a warehouse have a NULL WAREHOUSE_SIZE
--   (WAREHOUSE_NAME can still show the session's warehouse).
--   The SELECT must be the last statement in this file.
--
-- Check it: press v in snowflake-learn.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: write the SELECT here
