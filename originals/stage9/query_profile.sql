-- Exercise: read a query's operator statistics
--
-- Goal: run a join and an aggregate over the TPC-H sample data, then read
-- the statistics of each operator in its plan with GET_QUERY_OPERATOR_STATS,
-- the same numbers the Query Profile in Snowsight draws.
--
-- Before you start: check that SNOWFLAKE_SAMPLE_DATA exists:
--   SHOW DATABASES LIKE 'SNOWFLAKE_SAMPLE_DATA';
-- The lesson shows how to create it from the share if it is missing.
--
-- Task:
--   1. Turn the result cache off for this session, so the query below runs
--      on the warehouse even when you run the file a second time.
--   2. Join SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS to TPCH_SF1.CUSTOMER on
--      the customer key and, for each market segment (C_MKTSEGMENT), count
--      the orders and sum O_TOTALPRICE.
--   3. Right after it, keep its query ID in the session variable qid.
--   4. Turn the result cache back on with ALTER SESSION UNSET.
--   5. As the last statement, select every column of
--      GET_QUERY_OPERATOR_STATS for $qid.
--
-- Tips:
--   SET qid = LAST_QUERY_ID(); must be the statement right after the
--   query: LAST_QUERY_ID() returns the ID of the statement before it.
--   GET_QUERY_OPERATOR_STATS is a table function, so it goes in
--   FROM TABLE(...). It only reports on queries that have finished.
--   With the result cache on, a second run of the same query is served from
--   the cache and has no join or scan operators to report.
--
-- Check it: press v in snowflake-learn. It runs this file and expects the
-- columns OPERATOR_ID, OPERATOR_TYPE and OPERATOR_STATISTICS with at least
-- 3 operators. Look at the result: find the Join, compare its input_rows and
-- output_rows, and read pruning on each TableScan.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. turn the result cache off for this session

-- TODO: 2. orders and revenue per market segment

-- TODO: 3. keep the query ID in qid

-- TODO: 4. turn the result cache back on

-- TODO: 5. the operator statistics of $qid
