-- Exercise: push the dashboard to the course workspace (complete, run it as it is)
--
-- Goal: put exercises/stage11/orders.dash into the folder dashboards/ of the
-- shared workspace COURSE_WS, where Snowsight opens it as a dashboard.
--
-- This file is finished: the work in this exercise is the datasources in
-- orders.dash. The three steps are the same as the Stage 0 and Stage 10
-- workspace uploads: a live version, the PUT, the COMMIT.
--
-- Tips:
--   Run snowflake-learn from the course folder. The PUT path is relative to it.
--   If a run stopped between ADD LIVE VERSION and COMMIT, the next ADD fails.
--   Run ALTER WORKSPACE ... COMMIT (or ABORT) once, then verify again.
--
-- Check it: press v in snowflake-learn. It runs this file, downloads
-- dashboards/orders.dash from the workspace and runs each datasource's SQL.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage11/orders.dash 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/dashboards/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
