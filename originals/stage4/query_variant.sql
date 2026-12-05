-- Exercise: query a VARIANT column
--
-- Goal: turn each JSON event into typed columns.
--
-- Before you start: finish "Load the order events", so
-- LEARN_SNOWFLAKE.RAW.ORDER_EVENTS holds 117 rows.
--
-- Task:
--   As the last statement, select from LEARN_SNOWFLAKE.RAW.ORDER_EVENTS:
--     v:order_id cast to INTEGER        AS ORDER_ID
--     v:event    cast to STRING         AS EVENT
--     v:at       cast to TIMESTAMP_NTZ  AS AT
--
-- Tips:
--   A colon reads a key from a VARIANT: v:order_id. Two colons cast the
--   value: v:order_id::INTEGER.
--   Key names are case-sensitive. v:Order_Id returns NULL, because the key in
--   the file is order_id. The column name v is not case-sensitive.
--   Without a cast, v:event comes back as a VARIANT and shows "placed" with
--   its double quotes.
--
-- Check it: press v in snowflake-learn. Expect 117 rows.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: SELECT the three typed columns
