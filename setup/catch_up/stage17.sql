-- Catch-up for the end of Stage 17. Runs after stage0.sql to stage16.sql (catch-up 17 runs all eighteen). Safe to run more than once.
-- Run from the course root, so the PUT paths resolve: snowflake-learn catch-up 17
-- Makes the two result tables with SQL, because a catch-up file cannot run Python. ORDERS_BY_STATUS is what the Spark exercise writes and
-- ORDER_REPORT_RESULT is what the code bundle writes; both hold one row per order status (5 rows, 99 orders in all). Needs the RAW_ORDERS rows from stage3.sql.
-- Then it makes the stage BUNDLES, uploads the two bundle files from setup/catch_up/files/order_report/ (finished copies, not your exercise files)
-- and creates the code bundle ORDER_REPORT only if it is missing. The bundle is not executed here.
-- The Spark exercise is not rebuilt as a script: to run it again, use uv run --script exercises/stage17/spark_on_snowflake.py.
-- The three lessons-only items (Postgres, ingestion, apps and containers) create nothing. RAW is only read.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS AS
  SELECT STATUS, COUNT(*) AS ORDERS FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS GROUP BY STATUS;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT AS
  SELECT STATUS, COUNT(*) AS ORDERS FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS GROUP BY STATUS;

CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.BUNDLES;

PUT file://setup/catch_up/files/order_report/main.py @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://setup/catch_up/files/order_report/code_bundle.yml @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

CREATE CODE BUNDLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDER_REPORT FROM '@LEARN_SNOWFLAKE.WORK.BUNDLES/order_report';
