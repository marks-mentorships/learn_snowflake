# Micro-partitions and clustering

Snowflake has no indexes to create and no partitions to declare. It splits every table into **micro-partitions** as data arrives, and it reads only the ones a query can need. How well that works depends on the order the rows were loaded in. A **clustering key** tells Snowflake to keep that order for you, at a price.

## Micro-partitions

- Each micro-partition holds 50 MB to 500 MB of uncompressed data, stored compressed and by column.
- Snowflake creates them automatically, in the order rows are inserted or loaded.
- For each micro-partition it keeps metadata: the range of values of every column, the number of distinct values, and more.
- A query reads only the columns it names, and only in the micro-partitions it cannot rule out.

## Pruning

A filter such as `WHERE O_ORDERDATE BETWEEN '1995-01-01' AND '1995-01-31'` lets Snowflake skip every micro-partition whose date range does not overlap January 1995. This is **pruning**. In the Query Profile, compare `partitions_scanned` with `partitions_total` on the `TableScan`.

Pruning works best when the values of the filter column are grouped: each micro-partition then covers a narrow range, and most fall outside the filter. Data loaded day by day is naturally grouped by date. Data that arrives in random order, or a table that has seen many updates, spreads each date over many micro-partitions, and pruning skips little.

Some predicates cannot prune at all, for example a filter with a subquery, even when the subquery returns a constant.

![Without a clustering key every micro-partition covers 1992 to 1998 and a January 1995 filter scans all six; clustered by O_ORDERDATE each covers a narrow range and the filter scans one.](../../images/stage9/clustering/pruning.png)

## Clustering depth

Snowflake measures how well a table is grouped by some columns:

- **Overlap**: how many other micro-partitions share part of a micro-partition's value range.
- **Depth**: how many micro-partitions overlap at a point. The smallest possible average depth is 1; an empty table has 0.
- **Constant** micro-partitions hold one value for the columns and cannot get better.

`SYSTEM$CLUSTERING_INFORMATION` returns these as JSON. For a table with a clustering key, the table name is enough; for any other columns, name them:

```sql
SELECT SYSTEM$CLUSTERING_INFORMATION('LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE');
SELECT SYSTEM$CLUSTERING_INFORMATION('LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE', '(O_CUSTKEY)');
```

The JSON holds `cluster_by_keys`, `total_partition_count`, `average_overlaps`, `average_depth`, `notes` with suggestions, `clustering_errors`, and `version`. A high `average_depth` means a poorly grouped table. Depth is a guide, not a verdict: if queries are fast enough, the table is clustered well enough.

## Clustering keys

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE CLUSTER BY (O_ORDERDATE);
```

With a key set, **Automatic Clustering** reclusters the table in the background: it rewrites micro-partitions so rows with close key values sit together. It needs no warehouse of yours; Snowflake runs it on serverless compute and bills it separately. It reclusters only when the table would benefit, so a new key does not mean immediate work.

A key is worth it when most of these hold:

- The table is very large, typically several terabytes, so it has many micro-partitions.
- Queries are slow, and the profile shows poor pruning.
- Most queries filter or sort on the same few columns.
- The table is queried often and changes rarely. Every change has to be reclustered, so a table that churns is expensive to keep clustered.

Choosing the columns:

- Start with the columns used in selective filters; a date column is the usual first choice for fact tables.
- Mind the cardinality. A Boolean prunes almost nothing; a nanosecond timestamp has too many values to cluster cheaply. Use an expression that keeps the order but reduces the values, such as `TO_DATE(ts)`.
- Use at most 3 or 4 columns, from lowest to highest cardinality.

`ORDERS_SAMPLE` is 1,500,000 rows, far from the size where a key pays off. The exercise sets one to practise the commands and read the JSON, and suspends the service at once.

## Optima Clustering and Clustering Classic

Automatic Clustering has two versions. Tables clustered for the first time from September 1, 2026 use **Optima Clustering**; tables clustered before stay on **Clustering Classic**. `SYSTEM$CLUSTERING_INFORMATION` names the version in `version`.

- Clustering Classic bills serverless compute time to cluster the table the first time and to keep it clustered as data changes.
- Optima Clustering bills per uncompressed GB ingested, times an overlap factor near 0 for data that arrives already well grouped. Setting or changing a key adds a one-time cost based on the table's size at that moment.
- `CLUSTER BY AUTO` lets Snowflake pick the key itself, with Optima Clustering. This course sets the key by hand.
- For Optima tables, `SYSTEM$CLUSTERING_INFORMATION` leaves out `total_constant_partition_count` and `partition_depth_histogram`.

## Suspending Automatic Clustering

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE SUSPEND RECLUSTER;
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE RESUME RECLUSTER;
```

While suspended, the table is never reclustered and incurs no clustering charges. `SHOW TABLES` shows the state in `automatic_clustering` (`ON` or `OFF`) and the key in `cluster_by`, written `LINEAR(O_ORDERDATE)`. The `INFORMATION_SCHEMA.TABLES` view has the same as `AUTO_CLUSTERING_ON` and `CLUSTERING_KEY`.

Two rules shape the exercise:

- **Changing the key resumes Automatic Clustering.** Adding the word `LINEAR`, as in `CLUSTER BY LINEAR(O_ORDERDATE)`, counts as a change even when the column stays the same. So `SUSPEND RECLUSTER` comes after every key statement, on every run.
- **Set the key only when it is missing.** A changed key can start a one-time clustering cost, so the exercise reads `cluster_by` first, inside a Snowflake Scripting block:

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
    ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE CLUSTER BY (O_ORDERDATE);
  END IF;
END;
$$;
```

`RESULT_SCAN(LAST_QUERY_ID())` reads the `SHOW` output as a table. The `SHOW` columns are lower case, so they need double quotes.

![The exercise sets CLUSTER BY (O_ORDERDATE) only when cluster_by is missing, which turns Automatic Clustering on, then runs SUSPEND RECLUSTER on every run, so automatic_clustering ends OFF.](../../images/stage9/clustering/suspend_recluster.png)

Under Optima Clustering, suspending stops billing for newly ingested data, and resuming charges a catch-up for what arrived in between. To stop clustering for good, `ALTER TABLE ... DROP CLUSTERING KEY` is the cleaner way. A table cloned from a clustered table starts with Automatic Clustering suspended.

## Watching the cost

Automatic Clustering has no warehouse, so resource monitors do not cover it. Watch it instead:

```sql
SELECT TO_DATE(START_TIME) AS DAY, TABLE_NAME, SUM(CREDITS_USED) AS CREDITS
FROM SNOWFLAKE.ACCOUNT_USAGE.AUTOMATIC_CLUSTERING_HISTORY
WHERE START_TIME >= DATEADD(MONTH, -1, CURRENT_TIMESTAMP())
GROUP BY 1, 2
ORDER BY 1, 2;
```

`SYSTEM$ESTIMATE_AUTOMATIC_CLUSTERING_COSTS` estimates the cost of a key before you set it.

## Common pitfalls

- **Clustering a small table.** A few micro-partitions prune fine already; the key only adds cost.
- **Changing the key and forgetting to suspend.** Automatic Clustering is on again.
- **A key on a column nobody filters on.** Pruning only helps queries that filter or sort on the key.
- **A high-cardinality key.** Expensive to maintain; cluster on an expression such as a date instead.

## Walkthrough

1. Open `exercises/stage9/clustering.sql`. Copy the orders, add the block that sets the key, suspend reclustering, and select the clustering information.
2. Run the file twice. The second run skips the `ALTER TABLE ... CLUSTER BY` and suspends again.
3. Run `SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;` and read `cluster_by` and `automatic_clustering`.
4. Compare the JSON for the key with `SYSTEM$CLUSTERING_INFORMATION('LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE', '(O_CUSTKEY)')`.
5. Press `v`.

## Further reading

- Micro-partitions and data clustering: https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions
- Clustering keys and clustered tables: https://docs.snowflake.com/en/user-guide/tables-clustering-keys
- Automatic Clustering, costs and suspending: https://docs.snowflake.com/en/user-guide/tables-auto-reclustering
- `SYSTEM$CLUSTERING_INFORMATION`: https://docs.snowflake.com/en/sql-reference/functions/system_clustering_information
- `ALTER TABLE` clustering actions: https://docs.snowflake.com/en/sql-reference/sql/alter-table
- `SHOW TABLES` output columns: https://docs.snowflake.com/en/sql-reference/sql/show-tables
