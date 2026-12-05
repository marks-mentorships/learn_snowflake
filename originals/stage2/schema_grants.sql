-- Exercise: grant read access to a schema
--
-- Goal: create the RAW schema, where Stage 3 loads the raw data, and let
-- LEARN_READER read every table that will ever be created in it.
--
-- Before you start: finish "Create a read-only role", so LEARN_READER exists.
--
-- Task:
--   1. Create the schema LEARN_SNOWFLAKE.RAW if it does not exist.
--   2. Grant LEARN_READER the USAGE chain it needs to reach a table:
--        USAGE on the database  LEARN_SNOWFLAKE
--        USAGE on the schema    LEARN_SNOWFLAKE.RAW
--        USAGE on the warehouse LEARN_WH, so it can run a query
--   3. Grant LEARN_READER SELECT on future tables in LEARN_SNOWFLAKE.RAW.
--
-- Tips:
--   Use fully qualified names: LEARN_SNOWFLAKE.RAW, not RAW.
--   RAW has no tables yet. A future grant applies to each table created
--   in the schema from now on.
--   Grant only USAGE and SELECT. A read-only role needs nothing else.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   SHOW GRANTS TO ROLE LEARN_READER;
--   SHOW FUTURE GRANTS IN SCHEMA LEARN_SNOWFLAKE.RAW;

USE ROLE ACCOUNTADMIN;

-- TODO: create the schema

-- TODO: grant the USAGE chain

-- TODO: grant SELECT on future tables
