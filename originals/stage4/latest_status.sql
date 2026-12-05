-- Exercise: latest status per order
--
-- Goal: build a view with each order's most recent event.
--
-- Before you start: finish "Load the order events", so
-- LEARN_SNOWFLAKE.RAW.ORDER_EVENTS holds 117 rows.
--
-- Task:
--   Create the view LEARN_SNOWFLAKE.WORK.LATEST_ORDER_STATUS with the columns
--   ORDER_ID, EVENT and AT (typed as in "Query a VARIANT column"), keeping
--   only the latest event of each order:
--     QUALIFY ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY at DESC) = 1
--
-- Tips:
--   CREATE OR REPLACE VIEW is fine: a view holds no data, only its query.
--   QUALIFY filters on a window function the way HAVING filters on an
--   aggregate. Without it you would wrap the query in a subquery.
--   QUALIFY can use the column aliases from the SELECT list.
--
-- Check it: press v in snowflake-learn. Expect 40 rows, 17 of them completed.
-- Look at the result:
--   SELECT EVENT, COUNT(*) FROM LEARN_SNOWFLAKE.WORK.LATEST_ORDER_STATUS GROUP BY EVENT;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: CREATE OR REPLACE VIEW ... QUALIFY ...
