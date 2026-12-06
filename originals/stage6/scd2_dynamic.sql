-- Exercise: slowly changing dimension with a dynamic table
--
-- Goal: turn a log of email changes into a type 2 history table, where each
-- row says from when to when a value was valid.
--
-- The file starts with ready-made SQL that builds
-- LEARN_SNOWFLAKE.WORK.CUSTOMER_CHANGES: 8 email changes for 5 customers.
--
-- Task:
--   1. Create the dynamic table LEARN_SNOWFLAKE.WORK.CUSTOMER_SCD2:
--        TARGET_LAG = '1 hour'
--        WAREHOUSE = LEARN_WH
--      with one row per row of CUSTOMER_CHANGES and the columns:
--        CUSTOMER_ID, EMAIL
--        VALID_FROM  the row's CHANGED_AT
--        VALID_TO    the customer's next CHANGED_AT, NULL for the latest:
--                    LEAD(CHANGED_AT) OVER (PARTITION BY CUSTOMER_ID ORDER BY CHANGED_AT)
--        IS_CURRENT  TRUE when VALID_TO is NULL
--   2. Suspend it with ALTER DYNAMIC TABLE ... SUSPEND.
--
-- Tips:
--   Repeat the LEAD(...) expression for IS_CURRENT: LEAD(...) IS NULL.
--   The ready-made part replaces CUSTOMER_CHANGES, so the file gives the same
--   8 rows every run. Replacing a base table breaks the dynamic table on
--   top of it, which is one more reason the dynamic table is created after
--   the seed with CREATE OR REPLACE.
--
-- Check it: press v in snowflake-learn. Expect 8 rows, 5 of them current,
-- and no current row with a VALID_TO.
-- Look at the result:
--   SELECT * FROM LEARN_SNOWFLAKE.WORK.CUSTOMER_SCD2 ORDER BY CUSTOMER_ID, VALID_FROM;

USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

-- Ready-made: the change log.
CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.CUSTOMER_CHANGES (
  CUSTOMER_ID INTEGER,
  EMAIL VARCHAR,
  CHANGED_AT TIMESTAMP_NTZ
);
INSERT INTO LEARN_SNOWFLAKE.WORK.CUSTOMER_CHANGES (CUSTOMER_ID, EMAIL, CHANGED_AT) VALUES
  (1, 'michael@old.example.com',  '2018-01-01 09:00:00'),
  (1, 'michael@work.example.com', '2018-02-10 09:00:00'),
  (1, 'michael@new.example.com',  '2018-03-20 09:00:00'),
  (2, 'shawn@old.example.com',    '2018-01-03 10:30:00'),
  (2, 'shawn@new.example.com',    '2018-03-01 10:30:00'),
  (3, 'kathleen@example.com',     '2018-01-05 08:15:00'),
  (4, 'jimmy@example.com',        '2018-01-07 14:00:00'),
  (5, 'katherine@example.com',    '2018-01-09 16:45:00');

-- TODO: 1. create the dynamic table CUSTOMER_SCD2

-- TODO: 2. suspend it
