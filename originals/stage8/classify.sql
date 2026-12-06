-- Exercise: classify the customer table
--
-- Goal: let Snowflake find the personal data in CUSTOMERS_PII and tag each
-- column it recognises with the system tags SNOWFLAKE.CORE.SEMANTIC_CATEGORY
-- and SNOWFLAKE.CORE.PRIVACY_CATEGORY.
--
-- Before you start: finish "Mask the email column", so
-- LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII exists.
--
-- Task:
--   1. Classify LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII with SYSTEM$CLASSIFY and
--      let it set the recommended system tags on the columns.
--
-- Tips:
--   SYSTEM$CLASSIFY is a stored procedure, so you CALL it. The second
--   argument is an options object; one option makes it set the tags.
--   Setting the tags needs a role that owns the schema. ACCOUNTADMIN owns
--   LEARN_SNOWFLAKE.WORK.
--   The procedure returns one JSON value with a recommendation per column.
--   Running it again classifies the table again and sets the same tags.
--
-- Check it: press v in snowflake-learn. It runs this file and expects the
-- SEMANTIC_CATEGORY tag on EMAIL to be EMAIL.
-- Look at the result:
--   SELECT COLUMN_NAME, TAG_NAME, TAG_VALUE
--     FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.TAG_REFERENCES_ALL_COLUMNS(
--       'LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', 'table'));

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. classify CUSTOMERS_PII and set the system tags
