-- Exercise: push a notebook to the course workspace
--
-- Goal: put the finished notebook exercises/stage10/explore_orders.ipynb
-- into the folder notebooks/ of the shared workspace COURSE_WS, so you can
-- open it in Snowsight. The notebook is complete: you write only this file.
--
-- Task:
--   1. Add a live version to LEARN_SNOWFLAKE.WORK.COURSE_WS
--      (ADD LIVE VERSION FROM LAST). A workspace only takes uploads while it
--      has a live version.
--   2. Upload exercises/stage10/explore_orders.ipynb with PUT into the
--      folder notebooks/ of the workspace. The folder path is
--      snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/notebooks/
--      Use AUTO_COMPRESS = FALSE and OVERWRITE = TRUE.
--   3. Commit the workspace to publish the upload and end the live version.
--
-- Tips:
--   The workspace already exists: Stage 0 created it. Do not create it again.
--   Run snowflake-learn from the course folder. The PUT path is relative to it.
--   If a run stopped between ADD LIVE VERSION and COMMIT, the next ADD fails.
--   Run ALTER WORKSPACE ... COMMIT (or ABORT) once, then verify again.
--
-- Check it: press v in snowflake-learn. It lists the workspace and looks for
-- notebooks/explore_orders.ipynb. Running the notebook is a separate,
-- ungraded step in the lesson.

USE ROLE ACCOUNTADMIN;

-- TODO: 1. add a live version

-- TODO: 2. upload the notebook into notebooks/

-- TODO: 3. commit
