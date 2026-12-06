-- Exercise: filter orders by role
--
-- Goal: copy the orders, then let LEARN_READER see only completed orders
-- while every other role sees all of them. A mapping table says which role
-- sees which status; a row access policy reads it.
--
-- Before you start: finish "Load the raw tables", so
-- LEARN_SNOWFLAKE.RAW.RAW_ORDERS holds 99 rows, and "Create a read-only role",
-- so the role LEARN_READER exists. If they do not, run:
-- snowflake-learn catch-up 3
--
-- Task:
--   1. Create LEARN_SNOWFLAKE.WORK.ORDERS_GOV as a copy of
--      LEARN_SNOWFLAKE.RAW.RAW_ORDERS, only if it does not exist yet.
--   2. Create the mapping table LEARN_SNOWFLAKE.WORK.STATUS_ACCESS with the
--      columns ROLE_NAME and STATUS (both STRING), and give it one row:
--      ('LEARN_READER', 'completed'). Add the row only if it is missing.
--   3. Create the row access policy LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS.
--      It returns TRUE when the current role is not LEARN_READER, or when
--      STATUS_ACCESS has a row for the current role and the order's status.
--   4. Add the policy to ORDERS_GOV on the STATUS column, only if it is not
--      on the table yet.
--   5. Let LEARN_READER read the table: USAGE on the schema
--      LEARN_SNOWFLAKE.WORK and SELECT on ORDERS_GOV.
--
-- Tips:
--   Name the policy's argument something other than STATUS, for example
--   order_status. Inside the subquery, a bare STATUS means the mapping
--   table's column, so STATUS = status compares the column with itself.
--   ALTER TABLE ... ADD ROW ACCESS POLICY fails when the policy is already
--   on the table, and it has no IF NOT EXISTS or FORCE. Look the policy up
--   in INFORMATION_SCHEMA.POLICY_REFERENCES first, inside a Snowflake
--   Scripting block passed to EXECUTE IMMEDIATE $$ ... $$.
--   The policy runs with its owner's rights, so LEARN_READER needs no
--   grant on STATUS_ACCESS.
--
-- Check it: press v in snowflake-learn. It checks that ORDERS_BY_STATUS is
-- on ORDERS_GOV, counts 67 orders as LEARN_READER and 99 as ACCOUNTADMIN.
-- Look at the result:
--   SELECT STATUS, COUNT(*) FROM LEARN_SNOWFLAKE.WORK.ORDERS_GOV GROUP BY STATUS;
--   USE ROLE LEARN_READER;
--   USE SECONDARY ROLES NONE;
--   SELECT STATUS, COUNT(*) FROM LEARN_SNOWFLAKE.WORK.ORDERS_GOV GROUP BY STATUS;
--   USE ROLE ACCOUNTADMIN;
--   USE SECONDARY ROLES ALL;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. copy RAW_ORDERS into WORK.ORDERS_GOV

-- TODO: 2. create STATUS_ACCESS and add ('LEARN_READER', 'completed')

-- TODO: 3. create the row access policy ORDERS_BY_STATUS

-- TODO: 4. add ORDERS_BY_STATUS to ORDERS_GOV on STATUS, if missing

-- TODO: 5. grant LEARN_READER USAGE on WORK and SELECT on ORDERS_GOV
