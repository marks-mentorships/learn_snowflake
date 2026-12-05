-- Exercise: infer a schema from a file
--
-- Goal: ask Snowflake which columns and types it sees in raw_orders.csv.
--
-- Before you start: finish "Upload the raw files", so raw_orders.csv is in
-- @LEARN_SNOWFLAKE.RAW.LANDING.
--
-- Task:
--   1. Create the file format LEARN_SNOWFLAKE.RAW.CSV_HEADER_FMT:
--        TYPE          CSV
--        PARSE_HEADER  TRUE, so the header line gives the column names
--   2. As the last statement, select every column from
--      TABLE(INFER_SCHEMA(...)) with
--        LOCATION    => '@LEARN_SNOWFLAKE.RAW.LANDING/raw_orders.csv'
--        FILE_FORMAT => 'LEARN_SNOWFLAKE.RAW.CSV_HEADER_FMT'
--
-- Tips:
--   CSV_FMT will not do: it skips the header line, so INFER_SCHEMA would name
--   the columns c1, c2, ... PARSE_HEADER and SKIP_HEADER cannot be combined.
--   FILE_FORMAT takes the format name as a string, in single quotes.
--
-- Check it: press v in snowflake-learn. Expect four rows, one per column.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the header-parsing file format

-- TODO: 2. SELECT * FROM TABLE(INFER_SCHEMA(...))
