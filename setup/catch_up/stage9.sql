-- Catch-up for the end of Stage 9. Runs after stage0.sql to stage8.sql (catch-up 9 runs all ten). Safe to run more than once.
-- Copies the TPC-H orders into WORK.ORDERS_SAMPLE only if it is missing, never replaced. The two EXECUTE IMMEDIATE blocks set the
-- clustering key and add search optimization only when SHOW TABLES does not list them yet, and Automatic Clustering is suspended
-- on every run. The first search optimization build is billed as serverless compute; the table never changes afterwards.
-- Query acceleration is only estimated in this stage, never turned on. SNOWFLAKE_SAMPLE_DATA is only read.
USE ROLE ACCOUNTADMIN;
USE WAREHOUSE LEARN_WH;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE AS
SELECT * FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS;

EXECUTE IMMEDIATE $$
DECLARE
  clustered INTEGER;
BEGIN
  SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;
  SELECT COUNT(*) INTO :clustered
    FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
    WHERE "cluster_by" = 'LINEAR(O_ORDERDATE)';
  IF (clustered = 0) THEN
    ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE CLUSTER BY (O_ORDERDATE);
  END IF;
END;
$$;

ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE SUSPEND RECLUSTER;

EXECUTE IMMEDIATE $$
DECLARE
  optimized INTEGER;
BEGIN
  SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;
  SELECT COUNT(*) INTO :optimized
    FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
    WHERE "search_optimization" = 'ON';
  IF (optimized = 0) THEN
    ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE ADD SEARCH OPTIMIZATION ON EQUALITY(O_CUSTKEY);
  END IF;
END;
$$;
