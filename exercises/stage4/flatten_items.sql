-- Exercise: flatten the order items
--
-- Goal: turn the items array on each placed event into one row per item.
--
-- Before you start: finish "Load the order events", so
-- LEARN_SNOWFLAKE.RAW.ORDER_EVENTS holds 117 rows.
--
-- Task:
--   As the last statement, select from LEARN_SNOWFLAKE.RAW.ORDER_EVENTS with
--   LATERAL FLATTEN(input => v:items):
--     v:order_id     cast to INTEGER        AS ORDER_ID
--     the item sku   cast to STRING         AS SKU
--     the item qty   cast to INTEGER        AS QTY
--     the item price cast to NUMBER(10,2)   AS PRICE
--
-- Tips:
--   FLATTEN returns one row per array element. Its VALUE column holds the
--   element, so the item's sku is f.value:sku when you alias FLATTEN as f.
--   Only placed events have items. The other events have an empty list and
--   produce no rows, which is what you want here.
--
-- Check it: press v in snowflake-learn. Expect 82 rows.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: SELECT one row per item with LATERAL FLATTEN
