-- Exercise: load the order events
--
-- Goal: load a newline-delimited JSON file into a table with one VARIANT
-- column, one row per event.
--
-- Before you start: finish "Create a file format and a stage", so the stage
-- LEARN_SNOWFLAKE.RAW.LANDING exists. If it does not, run:
-- snowflake-learn catch-up 3
--
-- Task:
--   1. Create the file format LEARN_SNOWFLAKE.RAW.JSON_FMT with TYPE = JSON.
--   2. PUT data/order_events.json to @LEARN_SNOWFLAKE.RAW.LANDING, compressed
--      and overwriting any earlier copy.
--   3. Create the table LEARN_SNOWFLAKE.RAW.ORDER_EVENTS (v VARIANT).
--   4. COPY INTO LEARN_SNOWFLAKE.RAW.ORDER_EVENTS from
--      @LEARN_SNOWFLAKE.RAW.LANDING/order_events.json with the file format
--      LEARN_SNOWFLAKE.RAW.JSON_FMT.
--
-- Tips:
--   The file has one JSON object per line. Each line becomes one row, so
--   STRIP_OUTER_ARRAY is not needed: there is no outer [ ] to strip.
--   CREATE OR REPLACE TABLE is fine here: the table is this exercise's own
--   output, and a fresh table lets the COPY load again on a second run.
--   Name the file in the COPY. The stage also holds the CSV files.
--
-- Check it: press v in snowflake-learn. Expect 117 rows.
-- Look at the result: SELECT * FROM LEARN_SNOWFLAKE.RAW.ORDER_EVENTS LIMIT 5;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH_LOAD;

-- TODO: 1. create the JSON file format

-- TODO: 2. PUT order_events.json

-- TODO: 3. create the table

-- TODO: 4. load it with COPY INTO
