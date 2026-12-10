-- Exercise: create an alert and run it once
--
-- Goal: make an alert that checks RAW_ORDERS and writes a row to a log table
-- when it fires, run it once by hand, and leave it suspended. The file must
-- run a second time without an error.
--
-- Task:
--   1. Create the table LEARN_SNOWFLAKE.WORK.ALERT_LOG, only if missing, with
--      two columns: FIRED_AT TIMESTAMP_LTZ and ORDERS NUMBER.
--   2. Create the alert LEARN_SNOWFLAKE.WORK.ORDERS_ALERT, only if missing:
--        WAREHOUSE = LEARN_WH
--        SCHEDULE = '60 MINUTE'
--        condition: a SELECT 1 on LEARN_SNOWFLAKE.RAW.RAW_ORDERS that returns
--                   a row only when the table holds more than 50 rows
--        action:    INSERT into ALERT_LOG the current time and the number of
--                   rows in RAW_ORDERS
--   3. Run the alert once with EXECUTE ALERT.
--   4. Suspend the alert with ALTER ALERT ... SUSPEND.
--
-- Tips:
--   The condition is IF (EXISTS (<query>)). The alert fires when the query
--   returns at least one row. SELECT 1 ... HAVING COUNT(*) > 50 returns one
--   row when the count is above 50 and none when it is not.
--   The action is one SQL statement after THEN.
--   A new alert is created suspended, and EXECUTE ALERT does not resume it.
--   The last statement makes sure it is suspended even if you resumed it.
--   Never RESUME this alert: a started alert runs every 60 minutes and uses
--   warehouse credits each time.
--   CREATE ALERT does not check the names in the condition or the action. A
--   typo shows up only when the alert runs, in
--   INFORMATION_SCHEMA.ALERT_HISTORY.
--   Do not touch RAW_ORDERS: the alert only reads it.
--
-- Check it: press v in snowflake-learn. It looks for ORDERS_ALERT with SHOW
-- ALERTS, reads its state, and waits up to a minute for a row in ALERT_LOG.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the log table, only if missing

-- TODO: 2. create the alert, only if missing

-- TODO: 3. run the alert once

-- TODO: 4. suspend the alert
