-- Exercise: create a dynamic table
--
-- Goal: a table that Snowflake keeps up to date from a query.
--
-- Before you start: finish "Load the raw tables", so
-- LEARN_SNOWFLAKE.RAW.RAW_ORDERS holds 99 rows. If it does not, run:
-- snowflake-learn catch-up 3
--
-- Task:
--   1. Create the dynamic table LEARN_SNOWFLAKE.WORK.CUSTOMER_ORDER_COUNTS:
--        TARGET_LAG = '1 hour'
--        WAREHOUSE = LEARN_WH
--      with one row per USER_ID in RAW_ORDERS and its number of orders in a
--      column ORDER_COUNT.
--   2. Suspend it with ALTER DYNAMIC TABLE ... SUSPEND.
--
-- Tips:
--   CREATE OR REPLACE DYNAMIC TABLE is fine: the table's contents come from
--   its query, so replacing it loses nothing.
--   The first refresh runs inside the CREATE (INITIALIZE = ON_CREATE is the
--   default), so the rows are there as soon as the statement returns.
--   Suspend it so it stops checking RAW_ORDERS for changes and never wakes
--   LEARN_WH again. A suspended dynamic table still answers queries with
--   the rows from its last refresh.
--
-- Check it: press v in snowflake-learn. Expect 62 rows (one per customer
-- who placed an order), a target lag of 1 hour and the table suspended.
-- Look at the result:
--   SELECT * FROM LEARN_SNOWFLAKE.WORK.CUSTOMER_ORDER_COUNTS ORDER BY ORDER_COUNT DESC;
--   SHOW DYNAMIC TABLES IN SCHEMA LEARN_SNOWFLAKE.WORK;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the dynamic table CUSTOMER_ORDER_COUNTS

-- TODO: 2. suspend it
