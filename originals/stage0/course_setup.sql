-- Exercise: create the course objects
--
-- Goal: build the small set of objects every later exercise works inside.
--
-- Create these, in this order:
--   1. Role              LEARN_ROLE, granted to SYSADMIN
--   2. Resource monitor  LEARN_MONITOR, credit quota 10,
--                        notify at 80 percent, suspend at 100 percent
--   3. Warehouse         LEARN_WH: size XSMALL, AUTO_SUSPEND 60 seconds,
--                        AUTO_RESUME on, attached to LEARN_MONITOR
--   4. Database          LEARN_SNOWFLAKE
--   5. Schema            LEARN_SNOWFLAKE.WORK
--   6. Grants            LEARN_ROLE gets USAGE on the warehouse and database,
--                        and ALL on the schema
--
-- Tips:
--   Use CREATE ... IF NOT EXISTS so the file is safe to run twice.
--   Set the resource monitor and warehouse properties with ALTER,
--   so the end state is the same on every run.
--   A resource monitor needs the ACCOUNTADMIN role.
--
-- Check it: press v in snowflake-learn.

USE ROLE ACCOUNTADMIN;

-- TODO: 1. role

-- TODO: 2. resource monitor

-- TODO: 3. warehouse

-- TODO: 4. database and 5. schema

-- TODO: 6. grants
