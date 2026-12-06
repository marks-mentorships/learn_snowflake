-- Exercise: write a Python UDF
--
-- Goal: label every payment small, medium or large with a scalar Python
-- function, and call it from SQL like any built-in function.
--
-- Task:
--   1. Create the function LEARN_SNOWFLAKE.WORK.ORDER_SIZE(amount NUMBER)
--      RETURNS STRING, written in Python:
--        LANGUAGE PYTHON
--        RUNTIME_VERSION = '3.12'
--        HANDLER = 'size'
--      The handler body goes between $$ and $$.
--   2. The handler returns:
--        'small'   when amount is under 1000
--        'medium'  when amount is under 3000
--        'large'   otherwise
--      and None (SQL NULL) when amount is NULL.
--   3. As the last statement, count the payments in
--      LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS per size: ORDER_SIZE(AMOUNT) and
--      COUNT(*), grouped by the size.
--
-- Tips:
--   RAW_PAYMENTS.AMOUNT is in cents: 1000 is $10.00.
--   Use CREATE OR REPLACE FUNCTION: the file replaces your function each time
--   it runs, so you can fix the handler and run it again.
--   The function needs no PACKAGES clause: it imports nothing.
--   Snowflake passes a NUMBER with scale 0 to Python as an int.
--   Inside $$ ... $$, write Python only, indented the way Python expects.
--
-- Check it: press v in snowflake-learn. It calls ORDER_SIZE(500) and
-- ORDER_SIZE(1000) and counts the large payments in RAW_PAYMENTS.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. and 2. create the function ORDER_SIZE

-- TODO: 3. count the payments per size
