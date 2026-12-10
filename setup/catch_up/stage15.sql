-- Catch-up for the end of Stage 15. Runs after stage0.sql to stage14.sql (catch-up 15 runs all sixteen). Safe to run more than once.
-- Makes ALERT_LOG, the alert ORDERS_ALERT and the Python function LOG_ORDER_SIZE with its log and trace levels. Everything is created only if missing.
-- The alert is never resumed and never executed here: it stays suspended, so it uses no credits. Run "Create an alert and run it once" to fill ALERT_LOG.
-- The function is not called, so the event table gets no rows. Run "Log and trace from a Python UDF" to write some. RAW is only read.
-- ALTER FUNCTION sets LOG_LEVEL and TRACE_LEVEL again on every run, which changes nothing the second time.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ALERT_LOG (FIRED_AT TIMESTAMP_LTZ, ORDERS NUMBER);

CREATE ALERT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ALERT
  WAREHOUSE = LEARN_WH
  SCHEDULE = '60 MINUTE'
  IF (EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS HAVING COUNT(*) > 50))
  THEN INSERT INTO LEARN_SNOWFLAKE.WORK.ALERT_LOG
       SELECT CURRENT_TIMESTAMP(), COUNT(*) FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;
ALTER ALERT LEARN_SNOWFLAKE.WORK.ORDERS_ALERT SUSPEND;

CREATE FUNCTION IF NOT EXISTS LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(amount NUMBER)
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  HANDLER = 'size'
AS $$
import logging
from snowflake import telemetry

logger = logging.getLogger("order_logger")

def size(amount):
    telemetry.add_event("sized_order", {"amount": str(amount)})
    logger.info(f"sizing amount {amount}")
    return 'large' if amount >= 3000 else 'small'
$$;
ALTER FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(NUMBER) SET LOG_LEVEL = INFO;
ALTER FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(NUMBER) SET TRACE_LEVEL = ON_EVENT;
