-- Exercise: create the course workspace and upload a file
--
-- Goal: make the shared workspace that later stages reuse, and put your
-- hello.sql file in it.
--
-- Before you start, open exercises/stage0/hello.sql and write a short SELECT.
--
-- Task:
--   1. Create the shared workspace LEARN_SNOWFLAKE.WORK.COURSE_WS
--      (safe to run twice).
--   2. Add a live version to the workspace (ADD LIVE VERSION FROM LAST).
--      A workspace only takes uploads while it has a live version.
--   3. Upload exercises/stage0/hello.sql into it with PUT.
--      The path is snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/
--      Use AUTO_COMPRESS = FALSE and OVERWRITE = TRUE.
--   4. Commit the workspace to publish the upload and end the live version.
--
-- Run snowflake-learn from the course folder. The PUT path is relative to it.
--
-- Check it: press v in snowflake-learn.
-- Look at the result: in Snowsight, open Workspaces and find COURSE_WS.

USE ROLE ACCOUNTADMIN;

-- TODO: 1. create the workspace

-- TODO: 2. add a live version

-- TODO: 3. PUT hello.sql into the workspace

-- TODO: 4. commit the workspace
