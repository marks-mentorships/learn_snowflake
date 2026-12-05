-- Exercise: create and size a loading warehouse
--
-- Goal: make a second warehouse, LEARN_WH_LOAD, sized for loading data.
-- Later stages load files with it. LEARN_WH stays small and cheap for queries.
--
-- Task:
--   1. Create the warehouse LEARN_WH_LOAD, suspended at creation.
--   2. Set its properties:
--        size          SMALL
--        AUTO_SUSPEND  60 seconds
--        AUTO_RESUME   on
--
-- Tips:
--   Use CREATE ... IF NOT EXISTS so the file is safe to run twice.
--   Then use ALTER ... SET so the end state is the same on every run.
--   Do not use OR REPLACE. It would wipe settings you add in later exercises.
--
-- Check it: press v in snowflake-learn.
-- Look at the result: SHOW WAREHOUSES LIKE 'LEARN_WH_LOAD';

USE ROLE ACCOUNTADMIN;

-- TODO: 1. create the warehouse

-- TODO: 2. set size, auto-suspend and auto-resume
