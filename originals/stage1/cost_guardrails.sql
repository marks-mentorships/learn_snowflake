-- Exercise: add cost guardrails to the loading warehouse
--
-- Goal: make sure LEARN_WH_LOAD can never spend more than the course budget,
-- and that one runaway query cannot run for days.
--
-- Before you start: finish "Size a warehouse", so LEARN_WH_LOAD exists.
-- The monitor LEARN_MONITOR comes from Stage 0 (10 credits).
--
-- Task: alter LEARN_WH_LOAD to:
--   RESOURCE_MONITOR              LEARN_MONITOR
--   STATEMENT_TIMEOUT_IN_SECONDS  600
--
-- Tips:
--   One ALTER WAREHOUSE ... SET statement is enough.
--   The default timeout is 172800 seconds (2 days). That is far too long.
--   Attaching a resource monitor needs the ACCOUNTADMIN role.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   SHOW WAREHOUSES LIKE 'LEARN_WH_LOAD';
--   SHOW PARAMETERS LIKE 'STATEMENT_TIMEOUT_IN_SECONDS' IN WAREHOUSE LEARN_WH_LOAD;

USE ROLE ACCOUNTADMIN;

-- TODO: alter the warehouse
