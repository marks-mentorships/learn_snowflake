-- Exercise: restore deleted rows
--
-- Goal: delete rows by mistake, then get them back with Time Travel.
--
-- Before you start: finish "Load the raw tables", so
-- LEARN_SNOWFLAKE.RAW.RAW_ORDERS holds 99 rows. If it does not, run:
-- snowflake-learn catch-up 3
--
-- Task:
--   1. Create the table LEARN_SNOWFLAKE.WORK.ORDERS_TT as a copy of
--      LEARN_SNOWFLAKE.RAW.RAW_ORDERS.
--   2. Delete the orders with STATUS = 'returned' from ORDERS_TT.
--   3. Save the query ID of that DELETE in a session variable:
--        SET del_qid = LAST_QUERY_ID();
--   4. Create the table LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED from ORDERS_TT
--      as it was just before the DELETE:
--        ... FROM LEARN_SNOWFLAKE.WORK.ORDERS_TT BEFORE(STATEMENT => $del_qid)
--
-- Tips:
--   CREATE OR REPLACE TABLE is fine here: both tables are this exercise's
--   own copies, and a fresh ORDERS_TT gives the same counts on every run.
--   Work on copies in WORK. Never delete from RAW: later stages and the
--   AI agents course read it.
--   SET must come right after the DELETE. LAST_QUERY_ID() returns the ID of
--   the previous statement in this session.
--   Re-running this file replaces ORDERS_RESTORED, which resets the
--   retention you set in "Set retention and use a transient table".
--
-- Check it: press v in snowflake-learn. Expect ORDERS_RESTORED to have 99
-- rows and ORDERS_TT 95 (99 minus the 4 returned orders).
-- Look at the result:
--   SELECT STATUS, COUNT(*) FROM LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED GROUP BY STATUS;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. copy RAW_ORDERS into WORK.ORDERS_TT

-- TODO: 2. delete the returned orders

-- TODO: 3. save the DELETE's query ID

-- TODO: 4. restore the table as it was before the DELETE
