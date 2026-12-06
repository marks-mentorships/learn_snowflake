-- Exercise: a Python stored procedure with Snowpark
--
-- Goal: write a procedure whose Python handler uses the Snowpark DataFrame
-- API to total the payments per method, saves the result as a table, and
-- runs where the data lives.
--
-- Task:
--   1. Create the procedure LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS()
--      RETURNS STRING, written in Python:
--        LANGUAGE PYTHON
--        RUNTIME_VERSION = '3.12'
--        PACKAGES = ('snowflake-snowpark-python')
--        HANDLER = 'run'
--   2. The handler run(session):
--        - reads LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS with session.table(...)
--        - groups by PAYMENT_METHOD and sums AMOUNT as TOTAL
--        - saves the result as LEARN_SNOWFLAKE.WORK.PAYMENT_TOTALS with
--          save_as_table(..., mode="overwrite")
--        - returns a short message, for example the row count
--   3. As the last statement, call the procedure.
--
-- Tips:
--   Snowflake passes a Snowpark Session as the handler's first argument.
--   Import sum from snowflake.snowpark.functions under another name, such as
--   sum_, so it does not hide Python's built-in sum.
--   Use CREATE OR REPLACE PROCEDURE: the file replaces your procedure each
--   time it runs. mode="overwrite" replaces PAYMENT_TOTALS on every call.
--   Inside $$ ... $$, write Python only, indented the way Python expects.
--
-- Check it: press v in snowflake-learn. It looks for the procedure, counts
-- the rows of PAYMENT_TOTALS and reads the credit_card total.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. and 2. create the procedure BUILD_PAYMENT_TOTALS

-- TODO: 3. call it
