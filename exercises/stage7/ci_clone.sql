-- Exercise: run dbt against a cloned CI schema
--
-- Goal: copy DBT_DEV to DBT_CI with a zero-copy clone, hand the copy to
-- LEARN_TRANSFORMER, then let dbt build one model there with --target ci.
--
-- Before you start: finish "An incremental model with merge", so DBT_DEV
-- holds the staging views, the marts and the ORDERS table.
--
-- Task:
--   1. Replace the schema LEARN_SNOWFLAKE.DBT_CI with a clone of
--      LEARN_SNOWFLAKE.DBT_DEV.
--   2. Transfer ownership of the schema LEARN_SNOWFLAKE.DBT_CI to
--      LEARN_TRANSFORMER, copying the current grants.
--
-- Tips:
--   The role that runs the CLONE owns the new schema, here ACCOUNTADMIN.
--   The tables and views inside keep their grants, ownership included, so
--   LEARN_TRANSFORMER still owns them. It needs the schema too, to create
--   the temporary view dbt merges from.
--   CREATE OR REPLACE is fine here: DBT_CI is a throwaway copy, and every
--   run starts from a fresh clone of DBT_DEV.
--   Cloned dynamic tables start suspended, so the clone costs no refreshes.
--
-- Check it: press v in snowflake-learn. It runs this file, then
--   dbt build --select orders --target ci
-- and expects 99 rows in DBT_CI.ORDERS and a MERGE into DBT_CI.ORDERS.
-- Look at the result:
--   SHOW SCHEMAS LIKE 'DBT_CI' IN DATABASE LEARN_SNOWFLAKE;
--   SHOW OBJECTS IN SCHEMA LEARN_SNOWFLAKE.DBT_CI;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. clone DBT_DEV to DBT_CI

-- TODO: 2. give DBT_CI to LEARN_TRANSFORMER
