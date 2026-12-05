-- Exercise: find bad rows before loading
--
-- Goal: upload a file with two broken dates and list its errors without
-- loading a single row.
--
-- Before you start: finish "Load the raw tables", so RAW_ORDERS exists and
-- holds 99 rows.
--
-- Task:
--   1. PUT data/bad_orders.csv to @LEARN_SNOWFLAKE.RAW.LANDING, compressed and
--      overwriting any earlier copy.
--   2. As the last statement, run COPY INTO LEARN_SNOWFLAKE.RAW.RAW_ORDERS
--      from @LEARN_SNOWFLAKE.RAW.LANDING/bad_orders.csv with the file format
--      LEARN_SNOWFLAKE.RAW.CSV_FMT and VALIDATION_MODE = RETURN_ERRORS.
--
-- Tips:
--   VALIDATION_MODE checks the file and returns one row per error. It loads
--   nothing.
--   Do not load the bad rows into RAW_ORDERS. No ON_ERROR = CONTINUE here:
--   it would add the three good rows, and RAW_ORDERS must stay at 99 rows.
--   The checker reads the columns ERROR and LINE of the last result.
--
-- Check it: press v in snowflake-learn. Expect two error rows.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH_LOAD;

-- TODO: 1. PUT bad_orders.csv

-- TODO: 2. validate the file with COPY INTO ... VALIDATION_MODE = RETURN_ERRORS
