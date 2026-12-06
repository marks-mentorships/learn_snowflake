-- Exercise: clone a schema
--
-- Goal: make a development copy of RAW in seconds, change it, and show that
-- RAW is untouched.
--
-- Before you start: finish "Load the raw tables", so
-- LEARN_SNOWFLAKE.RAW.RAW_ORDERS holds 99 rows.
--
-- Task:
--   1. Create the schema LEARN_SNOWFLAKE.RAW_DEV as a clone of
--      LEARN_SNOWFLAKE.RAW, if it does not exist yet.
--   2. Delete the orders with ID <= 10 from LEARN_SNOWFLAKE.RAW_DEV.RAW_ORDERS.
--
-- Tips:
--   The clone copies no data. Both schemas point at the same storage until
--   one of them changes. The DELETE writes new storage for RAW_DEV only.
--   Use CREATE SCHEMA IF NOT EXISTS, not CREATE OR REPLACE, so a second run
--   keeps the clone. The DELETE then finds no rows with ID <= 10, and the
--   count stays at 89.
--   The clone does not copy the LANDING stage. The lesson says why.
--
-- Check it: press v in snowflake-learn. Expect RAW_DEV.RAW_ORDERS to have
-- 89 rows and RAW.RAW_ORDERS 99.
-- Look at the result:
--   SHOW TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW_DEV;
--   SHOW STAGES IN SCHEMA LEARN_SNOWFLAKE.RAW_DEV;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. clone RAW to RAW_DEV

-- TODO: 2. delete orders 1 to 10 from the clone
