-- Exercise: create a service user
--
-- Goal: make LEARN_SVC, a user for programs, not people. It signs in with a
-- key pair, starts in the read-only role, and has no password.
--
-- Before you start:
--   Finish "Grant read access to a schema", so LEARN_READER can use LEARN_WH.
--   Make the key pair outside the course folder, as the lesson shows.
--   Print the public key body on one line:
--     openssl rsa -in ~/.snowflake/keys/learn_svc.p8 -pubout | grep -v -- '-----' | tr -d '\n'
--   Paste only that line, never the private key, where the statement says
--     RSA_PUBLIC_KEY = '<paste the public key body here>'
--
-- Task:
--   1. Create the user LEARN_SVC if it does not exist, with
--        TYPE              SERVICE
--        DEFAULT_ROLE      LEARN_READER
--        DEFAULT_WAREHOUSE LEARN_WH
--   2. Alter LEARN_SVC to set the same properties and RSA_PUBLIC_KEY.
--   3. Grant the role LEARN_READER to the user LEARN_SVC.
--
-- Tips:
--   DEFAULT_ROLE does not grant the role. Step 3 is still needed.
--   A SERVICE user cannot have a PASSWORD. Do not set one.
--   The checker reads SHOW GRANTS TO USER through RESULT_SCAN, which needs
--   a warehouse, so keep the USE WAREHOUSE line.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   DESC USER LEARN_SVC;
--   SHOW GRANTS TO USER LEARN_SVC;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: create the user

-- TODO: set its properties and the public key

-- TODO: grant it LEARN_READER
