-- Exercise: load the raw tables
--
-- Goal: create the three raw tables and load each one from its staged file.
--
-- Before you start: finish "Upload the raw files", so the three files are in
-- @LEARN_SNOWFLAKE.RAW.LANDING.
--
-- Task:
--   1. Create the tables:
--        LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS (id INTEGER, first_name VARCHAR, last_name VARCHAR)
--        LEARN_SNOWFLAKE.RAW.RAW_ORDERS    (id INTEGER, user_id INTEGER, order_date DATE, status VARCHAR)
--        LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS  (id INTEGER, order_id INTEGER, payment_method VARCHAR, amount INTEGER)
--   2. COPY INTO each table from its own file in the stage, for example
--      @LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv, with the file format
--      LEARN_SNOWFLAKE.RAW.CSV_FMT.
--
-- Tips:
--   CREATE OR REPLACE TABLE is fine here: these tables are this exercise's
--   own output, and a fresh table lets the COPY load again on a second run.
--   A COPY into the same table skips files it already loaded (load metadata).
--   Name one file per COPY. A COPY from the whole stage would also try
--   bad_orders.csv, which the next exercise uploads.
--   amount is in cents, as in the dbt course: 1000 means 10.00.
--
-- Check it: press v in snowflake-learn. Expect 100, 99 and 113 rows.
-- Look at the result: SELECT COUNT(*) FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH_LOAD;

-- TODO: 1. create the three tables

-- TODO: 2. load each table with COPY INTO
