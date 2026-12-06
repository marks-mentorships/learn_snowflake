-- Exercise: deploy and run the project inside Snowflake
--
-- Goal: push the course dbt project into the course workspace, turn it into
-- the dbt project object LEARN_SNOWFLAKE.WORK.LEARN_DBT, and run
-- dbt build --target prod inside Snowflake, so DBT_PROD gets every model.
--
-- Before you start: finish the dbt exercises above, so the models in
-- exercises/stage7/learn_dbt are your working solutions. The project object
-- runs exactly the files you push.
--
-- Task:
--   1. Add a live version to LEARN_SNOWFLAKE.WORK.COURSE_WS.
--   2. PUT the project into the workspace folder learn_dbt/, one PUT per
--      local folder, each with AUTO_COMPRESS = FALSE OVERWRITE = TRUE:
--        exercises/stage7/learn_dbt/*.yml            -> .../versions/head/learn_dbt/
--        exercises/stage7/learn_dbt/models/staging/* -> .../versions/head/learn_dbt/models/staging/
--        exercises/stage7/learn_dbt/models/marts/*   -> .../versions/head/learn_dbt/models/marts/
--      Never push target/ or logs/: they are dbt output from your machine.
--   3. Create the dbt project object if it does not exist, from
--        'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/learn_dbt'
--      with DBT_VERSION = '1.12.3', DEFAULT_TARGET = 'prod' and
--      AUTO_COMPILE = FALSE.
--   4. Deploy the same folder to it with ALTER DBT PROJECT ... DEPLOY FROM,
--      so a second run picks up your latest files.
--   5. Commit the workspace.
--   6. Run the project: EXECUTE DBT PROJECT ... ARGS = 'build --target prod'.
--
-- Tips:
--   The workspace's live version is your working copy. Deploy from it before
--   the COMMIT: the commit ends the live version.
--   The *.yml PUT carries dbt_projects_profiles.yml, the profile Snowflake
--   reads. It has no account, user or key: the run uses your session.
--   EXECUTE DBT PROJECT waits for dbt to finish. If dbt fails, the statement
--   fails with dbt's error, and the run is listed in Snowsight under the
--   project's run history.
--   If a run stops between ADD LIVE VERSION and COMMIT, the next run says the
--   workspace already has a live version. Run
--     ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ABORT;
--   then run this file again.
--
-- Check it: press v in snowflake-learn. Expect the project LEARN_DBT in
-- LEARN_SNOWFLAKE.WORK and 99 rows in LEARN_SNOWFLAKE.DBT_PROD.ORDERS.
-- Look at the result:
--   SHOW DBT PROJECTS IN SCHEMA LEARN_SNOWFLAKE.WORK;
--   SHOW OBJECTS IN SCHEMA LEARN_SNOWFLAKE.DBT_PROD;
--   LIST 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/';

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. add a live version to the workspace

-- TODO: 2. three PUTs into learn_dbt/

-- TODO: 3. create the dbt project object

-- TODO: 4. deploy the live folder to it

-- TODO: 5. commit the workspace

-- TODO: 6. dbt build --target prod inside Snowflake
