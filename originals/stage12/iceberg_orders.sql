-- Exercise: create a Snowflake-managed Iceberg table
--
-- Goal: copy the 99 orders of LEARN_SNOWFLAKE.RAW.RAW_ORDERS into an Apache
-- Iceberg table that Snowflake manages, on Snowflake storage. The file must
-- give 99 rows when you run it a second time, and it must not use OR REPLACE.
--
-- Task:
--   1. Create the Iceberg table LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG, only if
--      missing, with the same four columns as RAW_ORDERS:
--        ID INTEGER, USER_ID INTEGER, ORDER_DATE DATE, STATUS VARCHAR
--      and the two Iceberg clauses
--        CATALOG = 'SNOWFLAKE'
--        EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED'
--   2. Insert every row of RAW_ORDERS into it, but only while the table is
--      empty, so a second run adds nothing.
--   3. As the last statement, count the rows: SELECT COUNT(*) AS N from
--      LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG.
--
-- Tips:
--   The docs list IF NOT EXISTS in the plain CREATE ICEBERG TABLE syntax, not in
--   the CREATE ... AS SELECT (CTAS) syntax. That is why the table and the rows
--   are two statements here.
--   SNOWFLAKE_MANAGED is a reserved value, not an object: you run no
--   CREATE EXTERNAL VOLUME. It is also the default when the catalog is Snowflake.
--   For the guard, INSERT ... SELECT ... WHERE NOT EXISTS (SELECT 1 FROM <the table>)
--   inserts nothing when the table already has a row.
--   Do not touch RAW_ORDERS: this exercise only reads it.
--
-- Check it: press v in snowflake-learn. It looks for ORDERS_ICEBERG with
-- SHOW ICEBERG TABLES, reads which external volume it uses, and counts 99 rows.

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- TODO: 1. create the Iceberg table, only if missing

-- TODO: 2. fill it from RAW_ORDERS, only while it is empty

-- TODO: 3. count the rows
