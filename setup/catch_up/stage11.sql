-- Catch-up for the end of Stage 11. Runs after stage0.sql to stage10.sql (catch-up 11 runs all twelve). Safe to run more than once.
-- Needs the Stage 7 DBT_PROD marts, which no catch-up file builds. After catch-up 7, run the Stage 7 exercises "Deploy and run the project inside Snowflake"
-- (it builds every model into DBT_PROD) and "Schedule the project with a task" again, as README.md says. Nothing here reads RAW or changes it.
-- Creates the stage APPS, uploads the Streamlit files and creates ORDERS_APP on the warehouse runtime only if it is missing. The
-- EXECUTE IMMEDIATE block adds the live version only when DESCRIBE STREAMLIT shows none. The solved dashboard is pushed from
-- setup/catch_up/files/orders.dash, not from your exercise file, and goes last so a workspace error cannot block the objects above.
-- If it stops between ADD LIVE VERSION and COMMIT, run ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT (or ABORT), then run catch-up again.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.APPS;

PUT file://exercises/stage11/orders_app/streamlit_app.py @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage11/orders_app/environment.yml @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

CREATE STREAMLIT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_APP
  FROM '@LEARN_SNOWFLAKE.WORK.APPS/orders_app'
  MAIN_FILE = 'streamlit_app.py'
  QUERY_WAREHOUSE = LEARN_WH
  RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME';

EXECUTE IMMEDIATE $$
DECLARE
  live INTEGER;
BEGIN
  DESCRIBE STREAMLIT LEARN_SNOWFLAKE.WORK.ORDERS_APP;
  SELECT COUNT(*) INTO :live
    FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
    WHERE "live_version_location_uri" IS NOT NULL AND "live_version_location_uri" <> '';
  IF (live = 0) THEN
    ALTER STREAMLIT LEARN_SNOWFLAKE.WORK.ORDERS_APP ADD LIVE VERSION FROM LAST;
  END IF;
END;
$$;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;
PUT file://setup/catch_up/files/orders.dash 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/dashboards/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
