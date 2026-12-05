-- Exercise: make the loading warehouse multi-cluster
--
-- Goal: let LEARN_WH_LOAD add clusters when many queries arrive at once,
-- and keep them busy so you do not pay for idle ones.
--
-- Before you start: multi-cluster warehouses need Enterprise edition.
-- Finish the exercise "Size a warehouse" first, so LEARN_WH_LOAD exists.
--
-- Task: alter LEARN_WH_LOAD to:
--   MIN_CLUSTER_COUNT  1
--   MAX_CLUSTER_COUNT  3
--   SCALING_POLICY     ECONOMY
--
-- Tips:
--   One ALTER WAREHOUSE ... SET statement is enough.
--   If the ALTER fails with an error about multi-cluster warehouses or
--   Enterprise edition, your account is on Standard edition. The lesson
--   shows how to check, and what to do about it.
--
-- Check it: press v in snowflake-learn.
-- Look at the result: SHOW WAREHOUSES LIKE 'LEARN_WH_LOAD';

USE ROLE ACCOUNTADMIN;

-- TODO: alter the warehouse
