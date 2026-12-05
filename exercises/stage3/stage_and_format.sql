-- Exercise: create a file format and a stage
--
-- Goal: tell Snowflake how to read the course CSV files, and make an
-- internal stage, LANDING, to upload them to.
--
-- Before you start: finish "Grant read access to a schema", so the schema
-- LEARN_SNOWFLAKE.RAW exists. If it does not, run: snowflake-learn catch-up 2
--
-- Task:
--   1. Create the file format LEARN_SNOWFLAKE.RAW.CSV_FMT:
--        TYPE                          CSV
--        SKIP_HEADER                   1, so the header line is not loaded
--        FIELD_OPTIONALLY_ENCLOSED_BY  '"'
--   2. Create the internal stage LEARN_SNOWFLAKE.RAW.LANDING if it does not
--      exist.
--
-- Tips:
--   CREATE OR REPLACE is fine for the file format: it holds no data.
--   Do not use OR REPLACE on the stage. Replacing a stage deletes every file
--   in it, so use CREATE STAGE IF NOT EXISTS.
--   An internal stage needs no URL. Snowflake stores the files for you.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   DESC FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT;
--   SHOW STAGES IN SCHEMA LEARN_SNOWFLAKE.RAW;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the file format

-- TODO: 2. create the stage
