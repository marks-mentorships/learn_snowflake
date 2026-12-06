-- Exercise: estimate query acceleration
--
-- Goal: ask Snowflake whether the query acceleration service would speed up
-- a large scan, without turning the service on.
--
-- Task:
--   1. Turn the result cache off for this session, so the scan really runs.
--   2. Scan SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.LINEITEM (6,001,215 rows) with a
--      selective filter: count the lines and sum L_EXTENDEDPRICE where
--      L_QUANTITY = 50 and L_DISCOUNT = 0.10.
--   3. Right after it, keep its query ID in the session variable qid.
--   4. Turn the result cache back on with ALTER SESSION UNSET.
--   5. As the last statement, parse SYSTEM$ESTIMATE_QUERY_ACCELERATION($qid)
--      as JSON and select its status as STATUS. Add its ineligibleReason and
--      upperLimitScaleFactor too.
--
-- Tips:
--   The function returns a JSON string; PARSE_JSON turns it into a VARIANT
--   you can read with :status::STRING. JSON keys are case-sensitive.
--   Do not set ENABLE_QUERY_ACCELERATION on LEARN_WH. The estimate needs no
--   change to the warehouse, and the service bills serverless credits.
--
-- Check it: press v in snowflake-learn. It runs this file and expects a
-- STATUS column with one row. Any status passes: on an X-Small warehouse
-- this scan is often ineligible, with a reason such as
-- NO_LARGE_ENOUGH_SCAN. The lesson explains each status.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. turn the result cache off for this session

-- TODO: 2. the large scan with a selective filter

-- TODO: 3. keep the query ID in qid

-- TODO: 4. turn the result cache back on

-- TODO: 5. STATUS, INELIGIBLE_REASON and UPPER_LIMIT_SCALE_FACTOR from the estimate
