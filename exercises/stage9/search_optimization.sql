-- Exercise: add search optimization
--
-- Goal: let Snowflake find the orders of one customer in ORDERS_SAMPLE
-- without scanning every micro-partition, by adding search optimization for
-- equality lookups on O_CUSTKEY.
--
-- Before you start: finish "Cluster a copy of the orders", which creates
-- LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE. Search optimization needs Enterprise
-- Edition or higher; the course's trial is Enterprise.
--
-- Task:
--   1. Add search optimization ON EQUALITY(O_CUSTKEY) to ORDERS_SAMPLE, only
--      if the table does not have search optimization yet.
--   2. As the last statement, describe the search optimization of
--      ORDERS_SAMPLE.
--
-- Tips:
--   Each ALTER TABLE ... ADD SEARCH OPTIMIZATION ON ... adds to the table's
--   configuration. Look first: SHOW TABLES has a search_optimization column
--   that is ON or OFF. Read it with RESULT_SCAN(LAST_QUERY_ID()) in a
--   Snowflake Scripting block, as in the clustering exercise.
--   The first build runs in the background on serverless compute and is
--   billed. ORDERS_SAMPLE never changes afterwards, so there is no
--   maintenance to pay for.
--
-- Check it: press v in snowflake-learn. It reads SHOW TABLES, expects
-- search_optimization = ON, and expects DESCRIBE SEARCH OPTIMIZATION to list
-- at least one expression. Look at the result: active turns true once the
-- build is done. Follow the build with
--   SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;
-- and its search_optimization_progress column.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. add search optimization on EQUALITY(O_CUSTKEY), if missing

-- TODO: 2. describe the search optimization of ORDERS_SAMPLE
