-- Exercise: log and trace from a Python UDF
--
-- Goal: write a Python function that writes a log line and a trace event
-- each time it runs, turn both on for that function, call it, and find
-- its rows in the event table.
--
-- Task:
--   1. Create the function LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(amount NUMBER)
--      RETURNS STRING, written in Python:
--        LANGUAGE PYTHON
--        RUNTIME_VERSION = '3.12'
--        HANDLER = 'size'
--   2. The handler size(amount):
--        - gets the logger named "order_logger" with logging.getLogger
--          and logs the line  sizing amount <amount>  at INFO level
--        - adds a trace event named "sized_order" with
--          snowflake.telemetry.add_event, carrying the amount as text
--        - returns 'large' when amount is 3000 or more, else 'small'
--   3. Set LOG_LEVEL = INFO on the function with ALTER FUNCTION, then set
--      TRACE_LEVEL = ON_EVENT on it. Do this after the CREATE, in this file.
--   4. Call the function on five payments: SELECT LOG_ORDER_SIZE(AMOUNT) from
--      LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS with LIMIT 5.
--   5. As the last statement, read the log rows of your function from the
--      default event table SNOWFLAKE.TELEMETRY.EVENTS. Keep only
--      RECORD_TYPE = 'LOG' rows with SCOPE['name'] = 'order_logger'.
--
-- Tips:
--   import logging and from snowflake import telemetry go at the top of the
--   handler code. The function needs no PACKAGES clause.
--   LOG_LEVEL is OFF by default, so with no ALTER the function logs nothing.
--   ALTER FUNCTION needs the argument types: LOG_ORDER_SIZE(NUMBER).
--   CREATE OR REPLACE FUNCTION is fine here, but a replaced function can lose
--   its levels, so the ALTER statements come after it in the same file.
--   Rows reach the event table a few seconds after the call, sometimes more.
--   If step 5 shows nothing, wait a little and run it again.
--   The event-table column TIMESTAMP is in UTC. Compare it with SYSDATE(),
--   never with CURRENT_TIMESTAMP().
--   The function name in RESOURCE_ATTRIBUTES['snow.executable.name'] is
--   upper case and carries the signature, so match it with LIKE
--   'LOG_ORDER_SIZE%'.
--
-- Check it: press v in snowflake-learn. It waits up to 90 seconds for a log
-- row and for a trace event from LOG_ORDER_SIZE in the last hour.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. and 2. create the function LOG_ORDER_SIZE

-- TODO: 3. turn on logging and tracing for it

-- TODO: 4. call it on five payments

-- TODO: 5. read its log rows from the event table
