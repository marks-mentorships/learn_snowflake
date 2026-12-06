-- Exercise: mask the email column
--
-- Goal: copy the customers into a table with an EMAIL column, then hide the
-- emails from every role except ACCOUNTADMIN with a masking policy.
--
-- Before you start: finish "Load the raw tables", so
-- LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS holds 100 rows, and "Create a read-only
-- role", so the role LEARN_READER exists. If they do not, run:
-- snowflake-learn catch-up 3
--
-- Task:
--   1. The first statement below is done for you: it creates
--      LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII with a made-up EMAIL per customer.
--   2. Create the masking policy LEARN_SNOWFLAKE.WORK.EMAIL_MASK for STRING
--      values. ACCOUNTADMIN sees the value, every other role sees
--      '***MASKED***'. Decide with CURRENT_ROLE().
--   3. Set EMAIL_MASK on the EMAIL column of CUSTOMERS_PII.
--   4. Let LEARN_READER read the table: USAGE on the schema
--      LEARN_SNOWFLAKE.WORK and SELECT on CUSTOMERS_PII. Nothing else.
--
-- Tips:
--   The file must run twice without errors. CREATE ... IF NOT EXISTS keeps
--   an object that is already there. Setting a masking policy on a column
--   that already has one fails, unless you add FORCE.
--   IF NOT EXISTS also keeps a wrong policy body. To change the body, use
--   ALTER MASKING POLICY ... SET BODY -> ...
--
-- Check it: press v in snowflake-learn. It runs this file, checks that
-- EMAIL_MASK is on EMAIL, counts 100 masked emails as LEARN_READER and none
-- as ACCOUNTADMIN.
-- Look at the result:
--   SELECT * FROM LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII LIMIT 5;
--   USE ROLE LEARN_READER;
--   USE SECONDARY ROLES NONE;
--   SELECT * FROM LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII LIMIT 5;
--   USE ROLE ACCOUNTADMIN;
--   USE SECONDARY ROLES ALL;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII AS
SELECT
  ID,
  FIRST_NAME,
  LAST_NAME,
  LOWER(FIRST_NAME) || '.' || ID || '@example.com' AS EMAIL
FROM LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS;

-- TODO: 2. create the masking policy EMAIL_MASK

-- TODO: 3. set EMAIL_MASK on CUSTOMERS_PII.EMAIL

-- TODO: 4. grant LEARN_READER USAGE on WORK and SELECT on CUSTOMERS_PII
