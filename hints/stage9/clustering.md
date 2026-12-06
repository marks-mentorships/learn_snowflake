## Hint 1

Four statements after the `USE` lines: a `CREATE TABLE IF NOT EXISTS ... AS SELECT`, an `EXECUTE IMMEDIATE` block that sets the key only when it is missing, an `ALTER TABLE ... SUSPEND RECLUSTER`, and a `SELECT` of `SYSTEM$CLUSTERING_INFORMATION`.

Order matters. Changing a clustering key turns Automatic Clustering on, and adding `LINEAR` counts as a change even with the same column. Suspend it after every key statement, on every run, so the table is never reclustered and costs no clustering credits.

## Hint 2

The shape of the block:

```sql
EXECUTE IMMEDIATE $$
DECLARE
  clustered INTEGER;
BEGIN
  SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;
  SELECT COUNT(*) INTO :clustered
    FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
    WHERE "cluster_by" = 'LINEAR(O_ORDERDATE)';
  IF (clustered = 0) THEN
    ALTER TABLE ... CLUSTER BY (...);
  END IF;
END;
$$;
```

`SHOW TABLES` writes the key as `LINEAR(O_ORDERDATE)`. `RESULT_SCAN(LAST_QUERY_ID())` reads the output of the `SHOW` like a table; its column names are lower case, so they need double quotes.

`SYSTEM$CLUSTERING_INFORMATION` takes the table name as a string. With a key on the table, that is the only argument it needs.

## Hint 3

The full file after the `USE` lines:

```sql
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

SELECT SYSTEM$CLUSTERING_INFORMATION('LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE');
```

`ORDERS_SAMPLE` holds 1,500,000 rows. `SHOW TABLES` shows `cluster_by` = `LINEAR(O_ORDERDATE)` and `automatic_clustering` = `OFF`. The JSON names `"cluster_by_keys" : "LINEAR(O_ORDERDATE)"`, the `total_partition_count`, the `average_depth` and a `version`: tables clustered for the first time since September 2026 use `OPTIMA`. `total_constant_partition_count` and `partition_depth_histogram` appear only on `CLASSIC` tables.

The file is safe to run again: the table is created only if missing, the block sets the key only when `SHOW TABLES` does not list it, and the `SUSPEND RECLUSTER` runs every time.

If `automatic_clustering` is `ON`, the `SUSPEND` did not run after the key: check the order. If `cluster_by` names another column from an earlier try, the block does not match `LINEAR(O_ORDERDATE)`, so it sets the right key and the `SUSPEND` follows. If the count is not 1,500,000, an earlier run copied another table: drop `ORDERS_SAMPLE` and run the file again.
