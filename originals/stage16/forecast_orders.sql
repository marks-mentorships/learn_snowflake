-- Exercise: forecast daily order totals
--
-- Goal: train a Snowflake ML forecast model on the daily order totals in the
-- sample TPCH data, then save the next 14 days of forecast in a table.
--
-- Task:
--   1. Create the view LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS from
--      SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS, one row per order date:
--        TS     the order date O_ORDERDATE as TIMESTAMP_NTZ
--        TOTAL  the sum of O_TOTALPRICE for that date
--      Use CREATE OR REPLACE VIEW.
--   2. Create the forecast model LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST, only
--      if missing, with CREATE SNOWFLAKE.ML.FORECAST. Train it on the view,
--      with the timestamp column TS and the target column TOTAL.
--   3. Create the table LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST_RESULT from the
--      model's FORECAST method for 14 periods. Use CREATE OR REPLACE TABLE.
--
-- Tips:
--   The timestamp column must be TIMESTAMP_NTZ, so cast the date with ::TIMESTAMP_NTZ.
--   The model call looks like CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS <name>(
--     INPUT_DATA => TABLE(<view>), TIMESTAMP_COLNAME => '<col>', TARGET_COLNAME => '<col>');
--   Column names go in single quotes, as text.
--   You call a trained model with <model>!FORECAST(FORECASTING_PERIODS => n),
--   inside TABLE(...) in the FROM clause. The result has the columns SERIES,
--   TS, FORECAST, LOWER_BOUND and UPPER_BOUND.
--   A model cannot be changed after it is trained. IF NOT EXISTS keeps the
--   model from an earlier run, so a second run does not train again.
--   Training runs on LEARN_WH and takes a minute or two. SNOWFLAKE_SAMPLE_DATA
--   is only read. Do not touch RAW.
--
-- Check it: press v in snowflake-learn. It looks for ORDERS_FORECAST with SHOW
-- SNOWFLAKE.ML.FORECAST, counts the rows of ORDERS_FORECAST_RESULT (14) and
-- looks for its four columns.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the view of daily order totals

-- TODO: 2. create the forecast model, only if missing

-- TODO: 3. save a 14-period forecast in a table
