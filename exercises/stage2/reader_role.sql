-- Exercise: create a read-only role
--
-- Goal: make a small role, LEARN_READER, that will only ever read data, and
-- put it under the course role so LEARN_ROLE can do everything it can.
--
-- Before you start: LEARN_ROLE comes from Stage 0. If it is missing, run
-- snowflake-learn catch-up 0.
--
-- Task:
--   1. Create the role LEARN_READER if it does not exist.
--   2. Grant LEARN_READER to the role LEARN_ROLE.
--
-- Tips:
--   A role is granted to a role with GRANT ROLE ... TO ROLE ...
--   The role that receives the grant is the parent. It inherits every
--   privilege of the role it received.
--   Running a GRANT twice is safe. The second run changes nothing.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   SHOW ROLES LIKE 'LEARN_READER';
--   SHOW GRANTS TO ROLE LEARN_ROLE;

USE ROLE ACCOUNTADMIN;

-- TODO: create the role

-- TODO: grant it to LEARN_ROLE
