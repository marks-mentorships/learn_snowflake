-- Exercise: reuse a cached result
--
-- Goal: run the same query twice and see that Snowflake answers the second
-- run from the result cache, without scanning the table again.
--
-- Task:
--   1. Make sure result reuse is on for this session (USE_CACHED_RESULT).
--   2. Count the orders and sum O_TOTALPRICE per O_ORDERPRIORITY in
--      SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS, ordered by O_ORDERPRIORITY.
--      Keep its query ID in the session variable first_qid.
--   3. Run exactly the same query again and keep its query ID in
--      second_qid.
--   4. As the last statement, select QUERY_ID, QUERY_TEXT, BYTES_SCANNED and
--      TOTAL_ELAPSED_TIME of the second run from
--      LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY_BY_SESSION().
--
-- Tips:
--   Copy the query character for character. A different alias, an extra
--   space in a different place or lower-case keywords make it a different
--   query, and the cache is not used.
--   Do not use COUNT(*) alone: Snowflake answers that from metadata, which
--   also scans no bytes, and you would not see the cache at work.
--   Information Schema table functions need the database in front of
--   INFORMATION_SCHEMA unless your session uses that database.
--
-- Check it: press v in snowflake-learn. It runs this file, expects the
-- columns QUERY_ID, QUERY_TEXT and BYTES_SCANNED, and checks that the query
-- in $second_qid scanned 0 bytes. Look at the result: compare both runs with
--   SELECT QUERY_ID, BYTES_SCANNED, TOTAL_ELAPSED_TIME
--     FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY_BY_SESSION())
--     WHERE QUERY_ID IN ($first_qid, $second_qid);
-- and open the second query's profile in Snowsight: it shows one operator,
-- Query Result Reuse.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. turn result reuse on

-- TODO: 2. the query, then keep its ID in first_qid

-- TODO: 3. the same query again, then keep its ID in second_qid

-- TODO: 4. the second run's row from QUERY_HISTORY_BY_SESSION
