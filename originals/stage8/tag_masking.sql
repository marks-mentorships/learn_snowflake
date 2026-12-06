-- Exercise: mask a column through a tag
--
-- Goal: create a tag for personal data, set it on LAST_NAME, and put a
-- masking policy on the tag, so every column with the tag is masked without
-- a policy of its own.
--
-- Before you start: finish "Mask the email column", so
-- LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII exists and LEARN_READER can read it.
--
-- Task:
--   1. Create the tag LEARN_SNOWFLAKE.WORK.PII whose only allowed values
--      are 'email' and 'name'.
--   2. Set PII = 'name' on the LAST_NAME column of CUSTOMERS_PII.
--   3. Create the masking policy LEARN_SNOWFLAKE.WORK.PII_TAG_MASK for STRING
--      values, with the same rule as EMAIL_MASK: ACCOUNTADMIN sees the value,
--      every other role sees '***MASKED***'.
--   4. Set PII_TAG_MASK on the tag PII.
--
-- Tips:
--   Setting a tag that is already on a column just sets its value again.
--   ALTER TAG ... SET MASKING POLICY fails on a second run unless you add
--   FORCE, which replaces the tag's policy for that data type.
--   Do not put PII on EMAIL: EMAIL already has EMAIL_MASK, and a policy set
--   directly on a column wins over a tag's policy.
--
-- Check it: press v in snowflake-learn. It reads the tag on LAST_NAME, checks
-- that PII_TAG_MASK protects LAST_NAME and counts 100 masked last names as
-- LEARN_READER.
-- Look at the result:
--   SELECT * FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.POLICY_REFERENCES(
--     REF_ENTITY_NAME => 'LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', REF_ENTITY_DOMAIN => 'table'));

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the tag PII with its allowed values

-- TODO: 2. set PII = 'name' on CUSTOMERS_PII.LAST_NAME

-- TODO: 3. create the masking policy PII_TAG_MASK

-- TODO: 4. set PII_TAG_MASK on the tag PII
