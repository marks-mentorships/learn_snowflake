-- Catch-up for the end of Stage 10. Runs after stage0.sql to stage9.sql (catch-up 10 runs all eleven). Safe to run more than once.
-- The function ORDER_SIZE is created only if missing (CREATE FUNCTION IF NOT EXISTS). CREATE PROCEDURE has no IF NOT EXISTS, and
-- CREATE OR ALTER cannot change a handler name, so BUILD_PAYMENT_TOTALS is replaced like a view: a procedure holds no data.
-- The CALL rebuilds WORK.PAYMENT_TOTALS. CUSTOMER_LTV, which the Snowpark script builds from your laptop, is built here with SQL.
-- RAW is only read. The notebook push goes last, so a workspace error cannot block the objects above. If it stops between
-- ADD LIVE VERSION and COMMIT, run ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT (or ABORT), then run catch-up again.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

CREATE FUNCTION IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDER_SIZE(amount NUMBER)
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  HANDLER = 'size'
AS $$
def size(amount):
    if amount is None:
        return None
    if amount < 1000:
        return 'small'
    if amount < 3000:
        return 'medium'
    return 'large'
$$;

CREATE OR REPLACE PROCEDURE LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS()
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  PACKAGES = ('snowflake-snowpark-python')
  HANDLER = 'run'
AS $$
from snowflake.snowpark.functions import sum as sum_

def run(session):
    payments = session.table("LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS")
    totals = payments.group_by("PAYMENT_METHOD").agg(sum_("AMOUNT").alias("TOTAL"))
    totals.write.save_as_table("LEARN_SNOWFLAKE.WORK.PAYMENT_TOTALS", mode="overwrite")
    rows = session.table("LEARN_SNOWFLAKE.WORK.PAYMENT_TOTALS").count()
    return f"PAYMENT_TOTALS has {rows} rows"
$$;

CALL LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS();

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV (
  CUSTOMER_ID NUMBER, LIFETIME_VALUE NUMBER
);
INSERT OVERWRITE INTO LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV (CUSTOMER_ID, LIFETIME_VALUE)
SELECT o.USER_ID, SUM(p.AMOUNT)
FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS o
JOIN LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS p ON p.ORDER_ID = o.ID
GROUP BY o.USER_ID;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;
PUT file://exercises/stage10/explore_orders.ipynb 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/notebooks/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
