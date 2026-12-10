-- Exercise: package Python as a code bundle and run it
--
-- Goal: create the code bundle LEARN_SNOWFLAKE.WORK.ORDER_REPORT from the two
-- files in exercises/stage17/order_report/, run it on LEARN_WH, and get one
-- result table from it. A code bundle runs Python (here main.py), not SQL.
-- This file is the SQL that ships and runs it.
--
-- Task:
--   0. Finish the two files first: the gap in order_report/main.py and the
--      gap in order_report/code_bundle.yml. Each has a TODO.
--   1. Create the internal stage LEARN_SNOWFLAKE.WORK.BUNDLES, only if missing.
--   2. PUT both files into @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ with
--      AUTO_COMPRESS = FALSE and OVERWRITE = TRUE.
--   3. Create the code bundle LEARN_SNOWFLAKE.WORK.ORDER_REPORT from the
--      staged folder '@LEARN_SNOWFLAKE.WORK.BUNDLES/order_report'. Use
--      CREATE OR REPLACE.
--   4. Run it with EXECUTE CODE BUNDLE, with ENTRYPOINT = 'main.py:run'.
--      Make this the last statement of the file.
--
-- Tips:
--   A bundle keeps a snapshot of the files it was created from. A later PUT
--   does not change it. That is why step 3 replaces the bundle: fix a file,
--   run this file again, and the new code runs. CREATE OR REPLACE also drops
--   grants on the bundle, and the course gives it none.
--   EXECUTE CODE BUNDLE runs on the session's warehouse, here LEARN_WH.
--   Since 2026-11-19 it returns one row with one VARCHAR column,
--   RETURN_VALUE: the text main.py:run returns. A script entrypoint
--   (main.py without :run) returns NULL. A failed run returns no row.
--   Run snowflake-learn from the course folder. The PUT paths are relative to it.
--   RAW is only read. Do not touch it.
--
-- Check it: press v in snowflake-learn. It runs this file, checks that the last
-- statement returned a RETURN_VALUE column, looks for ORDER_REPORT with SHOW CODE
-- BUNDLES and counts the rows of ORDER_REPORT_RESULT.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the stage BUNDLES

-- TODO: 2. PUT main.py and code_bundle.yml

-- TODO: 3. create the code bundle ORDER_REPORT

-- TODO: 4. run it
