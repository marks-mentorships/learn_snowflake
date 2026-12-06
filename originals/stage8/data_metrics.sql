-- Exercise: add data metric functions
--
-- Goal: have Snowflake measure the EMAIL column of CUSTOMERS_PII every time
-- the table changes: how many emails are NULL and how many are duplicates.
--
-- Before you start: finish "Mask the email column", so
-- LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII exists.
--
-- Task:
--   1. Set the data metric schedule of CUSTOMERS_PII to 'TRIGGER_ON_CHANGES'.
--   2. Add the system data metric functions SNOWFLAKE.CORE.NULL_COUNT and
--      SNOWFLAKE.CORE.DUPLICATE_COUNT on EMAIL, each only if it is not on the
--      table yet.
--
-- Tips:
--   The schedule belongs to the table: every data metric function on it
--   follows the same one. TRIGGER_ON_CHANGES runs them only after a DML
--   statement such as INSERT or DELETE changes the table, and nothing in the
--   course changes CUSTOMERS_PII, so they cost nothing here.
--   ALTER TABLE ... ADD DATA METRIC FUNCTION fails when that function is
--   already on that column, and it has no IF NOT EXISTS. Look it up in
--   INFORMATION_SCHEMA.DATA_METRIC_FUNCTION_REFERENCES first, the way you
--   looked up the row access policy in "Filter orders by role".
--   You can call a data metric function yourself at any time:
--   SELECT SNOWFLAKE.CORE.NULL_COUNT(SELECT EMAIL FROM ...);
--
-- Check it: press v in snowflake-learn. It counts 2 data metric functions on
-- CUSTOMERS_PII and calls DUPLICATE_COUNT on EMAIL, which returns 0.
-- Look at the result:
--   SELECT METRIC_NAME, REF_ARGUMENTS, SCHEDULE, SCHEDULE_STATUS
--     FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.DATA_METRIC_FUNCTION_REFERENCES(
--       REF_ENTITY_NAME => 'LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', REF_ENTITY_DOMAIN => 'TABLE'));

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. set the data metric schedule to TRIGGER_ON_CHANGES

-- TODO: 2. add NULL_COUNT and DUPLICATE_COUNT on EMAIL, if missing
