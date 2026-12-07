-- Exercise: deploy a Streamlit app
--
-- Goal: create the Streamlit app LEARN_SNOWFLAKE.WORK.ORDERS_APP from the two
-- finished files in exercises/stage11/orders_app/: streamlit_app.py and
-- environment.yml. You write only this file.
--
-- Task:
--   1. Create the internal stage LEARN_SNOWFLAKE.WORK.APPS, only if missing.
--   2. PUT both files into @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ with
--      AUTO_COMPRESS = FALSE and OVERWRITE = TRUE.
--   3. Create the Streamlit LEARN_SNOWFLAKE.WORK.ORDERS_APP, only if missing:
--        FROM '@LEARN_SNOWFLAKE.WORK.APPS/orders_app'
--        MAIN_FILE = 'streamlit_app.py'
--        QUERY_WAREHOUSE = LEARN_WH
--        RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'
--   4. Give the app a live version with ALTER STREAMLIT ... ADD LIVE VERSION
--      FROM LAST, but only when it has none, so a second run passes.
--
-- Tips:
--   RUNTIME_NAME matters: a CREATE STREAMLIT without it can create a
--   container-runtime app, which needs a compute pool that a trial lacks.
--   Run snowflake-learn from the course folder. The PUT paths are relative to it.
--   The docs do not say what ADD LIVE VERSION does when a live version exists,
--   so guard it. DESCRIBE STREAMLIT returns the column live_version_location_uri,
--   with no value until the app has a live version. Stage 9 read SHOW output with
--   RESULT_SCAN inside EXECUTE IMMEDIATE $$ ... $$; do the same here.
--   CREATE STREAMLIT copies the files once. A later PUT does not change a
--   live app; to ship new code, DROP STREAMLIT and run this file again.
--
-- Check it: press v in snowflake-learn. It lists the stage for both files and
-- reads DESCRIBE STREAMLIT for the main file, runtime, warehouse and live version.
-- This stage reads the Stage 7 DBT_PROD marts: run dbt for DBT_PROD first.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the stage APPS

-- TODO: 2. PUT streamlit_app.py and environment.yml

-- TODO: 3. create the Streamlit ORDERS_APP

-- TODO: 4. add a live version, only if there is none
