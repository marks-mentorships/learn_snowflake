-- Catch-up for the end of Stage 12. Runs after stage0.sql to stage11.sql (catch-up 12 runs all thirteen). Safe to run more than once.
-- Creates the Iceberg table ORDERS_ICEBERG on Snowflake storage only if it is missing, then copies RAW_ORDERS into it only while the
-- table is empty, so a second run keeps 99 rows. The docs list IF NOT EXISTS for CREATE ICEBERG TABLE with columns, not for CTAS.
-- RAW is only read. Needs the RAW_ORDERS rows from stage3.sql.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

CREATE ICEBERG TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG (
  ID INTEGER, USER_ID INTEGER, ORDER_DATE DATE, STATUS VARCHAR
)
  CATALOG = 'SNOWFLAKE'
  EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED';

INSERT INTO LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG
  SELECT ID, USER_ID, ORDER_DATE, STATUS
  FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  WHERE NOT EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG);
