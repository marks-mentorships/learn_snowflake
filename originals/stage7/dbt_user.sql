-- Exercise: create the dbt role and service user
--
-- Goal: a role, LEARN_TRANSFORMER, that can read RAW and build its own schemas,
-- and a service user, LEARN_DBT, that dbt signs in as with a key pair.
--
-- Before you start:
--   Finish Stage 3, so LEARN_SNOWFLAKE.RAW holds the three raw tables.
--   Make a key pair for LEARN_DBT outside the course folder, as in Stage 2:
--     mkdir -p ~/.snowflake/keys && chmod 700 ~/.snowflake/keys
--     openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out ~/.snowflake/keys/learn_dbt.p8 -nocrypt
--     chmod 600 ~/.snowflake/keys/learn_dbt.p8
--   Print the public key body on one line:
--     openssl rsa -in ~/.snowflake/keys/learn_dbt.p8 -pubout | grep -v -- '-----' | tr -d '\n'
--   Paste only that line, never the private key, where the statement says
--     RSA_PUBLIC_KEY = '<paste the public key body here>'
--
-- Task:
--   1. Create the role LEARN_TRANSFORMER if it does not exist and grant it
--      to LEARN_ROLE.
--   2. Grant LEARN_TRANSFORMER:
--        USAGE         on the database  LEARN_SNOWFLAKE
--        CREATE SCHEMA on the database  LEARN_SNOWFLAKE, so dbt can make DBT_DEV
--        USAGE         on the schema    LEARN_SNOWFLAKE.RAW
--        SELECT        on future tables in LEARN_SNOWFLAKE.RAW
--        USAGE         on the warehouses LEARN_WH and LEARN_WH_LOAD
--   3. Create the user LEARN_DBT if it does not exist, with
--        TYPE              SERVICE
--        DEFAULT_ROLE      LEARN_TRANSFORMER
--        DEFAULT_WAREHOUSE LEARN_WH
--      then alter it to set the same properties and RSA_PUBLIC_KEY.
--   4. Grant the role LEARN_TRANSFORMER to the user LEARN_DBT.
--
-- Tips:
--   The last block is already written. A future grant covers only tables
--   created from now on, so the RAW tables that exist get their own
--   SELECT grant. Change tracking lets a dynamic table that LEARN_TRANSFORMER
--   owns read RAW_ORDERS: only the table owner (ACCOUNTADMIN) can turn it on.
--   It adds hidden columns and changes no rows.
--
-- Check it: press v in snowflake-learn.
-- Look at the result:
--   SHOW GRANTS TO ROLE LEARN_TRANSFORMER;
--   SHOW FUTURE GRANTS IN SCHEMA LEARN_SNOWFLAKE.RAW;
--   DESC USER LEARN_DBT;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the role and grant it to LEARN_ROLE

-- TODO: 2. grant the database, schema, future table and warehouse privileges

-- TODO: 3. create the user and set its properties and public key

-- TODO: 4. grant the role to the user

-- Already written: the tables that exist now, and change tracking on them.
GRANT SELECT ON ALL TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER;
ALTER TABLE LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS SET CHANGE_TRACKING = TRUE;
ALTER TABLE LEARN_SNOWFLAKE.RAW.RAW_ORDERS SET CHANGE_TRACKING = TRUE;
ALTER TABLE LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS SET CHANGE_TRACKING = TRUE;
