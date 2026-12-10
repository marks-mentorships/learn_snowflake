-- Exercise: detect anomalies in daily order totals
--
-- Goal: train a Snowflake ML anomaly detection model on the order totals
-- before 1998, then ask it which days from 1998 on look unusual.
--
-- Task:
--   1. Create the view LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS, as in the
--      forecast exercise (this file does not need that exercise to be done):
--      TS is O_ORDERDATE of SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS as
--      TIMESTAMP_NTZ, TOTAL is the sum of O_TOTALPRICE per date.
--      Use CREATE OR REPLACE VIEW.
--   2. Create the view ORDER_TOTALS_TRAIN in LEARN_SNOWFLAKE.WORK: the rows of
--      DAILY_ORDER_TOTALS with TS before 1998-01-01.
--   3. Create the view ORDER_TOTALS_TEST: the rows with TS on or after 1998-01-01.
--   4. Train LEARN_SNOWFLAKE.WORK.ORDERS_ANOMALY with
--      CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION on the training view.
--      You have no labeled anomalies, so pass an empty string as LABEL_COLNAME.
--   5. Create the table LEARN_SNOWFLAKE.WORK.ORDER_ANOMALIES from the model's
--      DETECT_ANOMALIES method on the test view. Use CREATE OR REPLACE TABLE.
--
-- Tips:
--   The model needs the arguments INPUT_DATA => TABLE(<view>),
--   TIMESTAMP_COLNAME, TARGET_COLNAME and LABEL_COLNAME. Column names go in
--   single quotes, as text.
--   You call the trained model with <model>!DETECT_ANOMALIES(INPUT_DATA =>
--   TABLE(<view>), TIMESTAMP_COLNAME => '<col>', TARGET_COLNAME => '<col>'),
--   inside TABLE(...) in the FROM clause.
--   The test days must all come after the training days, which is why the
--   series is split by date. The result has the columns SERIES, TS, Y,
--   FORECAST, LOWER_BOUND, UPPER_BOUND, IS_ANOMALY, PERCENTILE and DISTANCE.
--   This command has no documented IF NOT EXISTS, so a second run trains the
--   model again. That is cheap on 2,200 rows.
--   SNOWFLAKE_SAMPLE_DATA is only read. Do not touch RAW.
--
-- Check it: press v in snowflake-learn. It looks for ORDERS_ANOMALY with SHOW
-- SNOWFLAKE.ML.ANOMALY_DETECTION, looks for the IS_ANOMALY column in
-- ORDER_ANOMALIES and counts at least 100 rows in it.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the view of daily order totals

-- TODO: 2. create the training view (before 1998-01-01)

-- TODO: 3. create the test view (1998-01-01 and later)

-- TODO: 4. train the anomaly detection model on the training view

-- TODO: 5. save the anomalies found in the test view in a table
