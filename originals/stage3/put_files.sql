-- Exercise: upload the raw files
--
-- Goal: upload the three course CSV files from your machine to the LANDING
-- stage, ready for COPY INTO.
--
-- Before you start: finish "Create a file format and a stage", so the stage
-- LEARN_SNOWFLAKE.RAW.LANDING exists.
--
-- Task:
--   Upload each file with PUT, compressed, and overwriting any earlier copy:
--     data/raw_customers.csv
--     data/raw_orders.csv
--     data/raw_payments.csv
--
-- Tips:
--   The path after file:// is relative to the course folder. snowflake-learn
--   runs this file from there, so write file://data/raw_orders.csv.
--   AUTO_COMPRESS = TRUE gzips each file on the way up. LIST then shows
--   landing/raw_orders.csv.gz.
--   OVERWRITE = TRUE makes the file safe to run twice.
--   PUT does not run in a Snowsight worksheet. Use snowflake-learn or snow sql.
--
-- Check it: press v in snowflake-learn.
-- Look at the result: LIST @LEARN_SNOWFLAKE.RAW.LANDING;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: PUT the three files
