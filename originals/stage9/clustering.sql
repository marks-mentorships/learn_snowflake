-- Exercise: cluster a copy of the orders
--
-- Goal: copy the 1,500,000 TPC-H orders into WORK, give the copy the
-- clustering key O_ORDERDATE, keep Automatic Clustering suspended so it
-- spends no credits, and read the table's clustering information.
--
-- Task:
--   1. Create LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE as a copy of
--      SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS, only if it does not exist yet.
--   2. Set the clustering key (O_ORDERDATE) on ORDERS_SAMPLE, only if the
--      table does not have that key yet.
--   3. Suspend Automatic Clustering on ORDERS_SAMPLE.
--   4. As the last statement, select SYSTEM$CLUSTERING_INFORMATION for
--      ORDERS_SAMPLE.
--
-- Tips:
--   Changing the clustering key resumes Automatic Clustering, which runs on
--   serverless compute and is billed. Adding LINEAR counts as a change even
--   with the same column, so suspend after every key statement. Look the key
--   up first: SHOW TABLES has a cluster_by column, which you can read with
--   RESULT_SCAN(LAST_QUERY_ID()) inside a Snowflake Scripting block passed to
--   EXECUTE IMMEDIATE $$ ... $$. Output columns of SHOW are lower case, so
--   quote them: "cluster_by".
--   Suspend after the block, every time the file runs.
--   With a clustering key on the table, SYSTEM$CLUSTERING_INFORMATION needs
--   only the table name.
--
-- Check it: press v in snowflake-learn. It counts 1,500,000 rows and reads
-- SHOW TABLES: cluster_by must contain O_ORDERDATE and automatic_clustering
-- must be OFF. Look at the result: read total_partition_count,
-- average_depth and version in the JSON.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. copy TPCH_SF1.ORDERS into WORK.ORDERS_SAMPLE

-- TODO: 2. set the clustering key O_ORDERDATE, if it is not set yet

-- TODO: 3. suspend Automatic Clustering

-- TODO: 4. the clustering information of ORDERS_SAMPLE
