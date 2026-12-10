# Reading a query profile

A slow query is slow somewhere. Snowflake splits every query into **operators**, such as a scan of a table, a join, an aggregate or a sort, and records how many rows each one read and produced, how much it read from storage, and how much of the time it took. The **Query Profile** in Snowsight draws those operators as a tree. `GET_QUERY_OPERATOR_STATS` returns the same numbers as rows you can query.

This stage reads the TPC-H sample data in `SNOWFLAKE_SAMPLE_DATA.TPCH_SF1`: 1,500,000 orders, 150,000 customers and 6,001,215 line items. The database is read-only and shared with every account. Newer accounts have it already; if `SHOW DATABASES LIKE 'SNOWFLAKE_SAMPLE_DATA'` returns nothing, create it as `ACCOUNTADMIN`:

```sql
CREATE DATABASE SNOWFLAKE_SAMPLE_DATA FROM SHARE SFC_SAMPLES.SAMPLE_DATA;
GRANT IMPORTED PRIVILEGES ON DATABASE SNOWFLAKE_SAMPLE_DATA TO ROLE PUBLIC;
```

## Operators

Each operator has a type. The ones you meet most:

- `TableScan` reads one table. Its statistics include `pruning`: `partitions_scanned` out of `partitions_total`.
- `Filter` drops rows that fail a condition.
- `Join` combines two inputs on a condition. `JoinFilter` removes rows early that cannot match the join further up.
- `Aggregate` groups rows and computes `COUNT`, `SUM` and so on.
- `Sort` and `SortWithLimit` order rows, the second for `ORDER BY ... LIMIT`.
- `Result` returns the rows to you.

In Snowsight, open **Monitoring > Query history**, pick a query and select **Query Profile**. The **Most Expensive Nodes** pane lists the operators that took the largest share of the time.

## GET_QUERY_OPERATOR_STATS

```sql
SELECT C.C_MKTSEGMENT, COUNT(*) AS ORDER_COUNT, SUM(O.O_TOTALPRICE) AS REVENUE
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS AS O
JOIN SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.CUSTOMER AS C ON C.C_CUSTKEY = O.O_CUSTKEY
GROUP BY C.C_MKTSEGMENT
ORDER BY REVENUE DESC;

SET qid = LAST_QUERY_ID();

SELECT * FROM TABLE(GET_QUERY_OPERATOR_STATS($qid));
```

- `LAST_QUERY_ID()` returns the ID of the statement that ran just before it in the session, so the `SET` must come right after the query. `$qid` reads the session variable.
- The function is a table function, so it goes in `FROM TABLE(...)`. It reports on finished queries from the last 14 days, and needs `MONITOR` or `OPERATE` on the warehouse the query ran on.
- Each row is one operator: `OPERATOR_ID`, `PARENT_OPERATORS`, `OPERATOR_TYPE`, and three objects. `OPERATOR_STATISTICS` holds `input_rows`, `output_rows`, `io`, `pruning` and `spilling`. `EXECUTION_TIME_BREAKDOWN` holds `overall_percentage`, the share of the query's time. `OPERATOR_ATTRIBUTES` holds details such as the join condition or the scanned table.

![The market segment query as a tree: TableScans on ORDERS (1,500,000 rows) and CUSTOMER (150,000) feed a Join that puts out 1,500,000 rows, an Aggregate cuts them to 5, then Sort and Result; GET_QUERY_OPERATOR_STATS returns one row per operator.](../../images/stage9/query_profile/operator_tree.png)

You read the objects with the colon path syntax from Stage 4:

```sql
SELECT OPERATOR_ID, OPERATOR_TYPE,
       OPERATOR_STATISTICS:output_rows / OPERATOR_STATISTICS:input_rows AS ROW_MULTIPLE
FROM TABLE(GET_QUERY_OPERATOR_STATS($qid))
WHERE OPERATOR_TYPE = 'Join';
```

The statistics of one query ID never change. Running the same query text again gives a new ID and can give different numbers, for example when part of the data now comes from the warehouse cache.

## Three problems the profile shows

**Exploding joins.** A `Join` that puts out many times the rows it reads usually has a missing or too loose condition, so each row matches many rows of the other side, or every row matches every row, a Cartesian product. A `ROW_MULTIPLE` far above 1 is the sign. Check the `equality_join_condition` in `OPERATOR_ATTRIBUTES`.

**Spilling.** When an operator's intermediate data does not fit in memory, Snowflake spills it to the warehouse's local disk, and when that is full, to remote storage. `bytes_spilled_local_storage` and `bytes_spilled_remote_storage` under `spilling` show it. Remote spilling slows a query badly. A larger warehouse, which has more memory and local disk, or processing the data in smaller batches fixes it.

**Inefficient pruning.** Snowflake keeps the minimum and maximum of each column for each micro-partition and skips the partitions a filter cannot match. Compare `partitions_scanned` with `partitions_total` in each `TableScan`: a small fraction is good pruning. When a scan reads nearly every partition and a `Filter` above it throws most rows away, the data is not stored in an order that matches the filter. The clustering lesson picks this up.

## The result cache gets in the way

Run the same query twice and the second run is usually answered from the **result cache**: Snowflake returns the stored result and does not run the plan, so its profile has no join or scan to look at. The exercise turns reuse off for its session while the query runs, then puts the default back:

```sql
ALTER SESSION SET USE_CACHED_RESULT = FALSE;
-- the query, then SET qid = LAST_QUERY_ID();
ALTER SESSION UNSET USE_CACHED_RESULT;
```

`UNSET` returns the parameter to its default, `TRUE`. The next lesson covers the cache itself.

## Common pitfalls

- **A `SET` that is not right after the query.** `LAST_QUERY_ID()` then holds the wrong statement, often the `ALTER SESSION`, which has one operator.
- **Profiling a cached run.** The result came from the cache, so the plan you wanted is not there.
- **Reading `overall_percentage` alone.** A `TableScan` that takes most of the time is normal for a scan-heavy query. Look at rows and partitions too.
- **Comparing `bytes_scanned` across sources.** Query history, the profile and `GET_QUERY_OPERATOR_STATS` can count scanned bytes differently. Compare within one source.

## Walkthrough

1. Open `exercises/stage9/query_profile.sql`. Write the five statements after the `USE` lines.
2. Run the file and read the result: find the `Join`, compare its `input_rows` and `output_rows`, and read `pruning` on both `TableScan`s.
3. Open the same query in Snowsight's Query history and compare the Query Profile with the rows.
4. Press `v`.

## Further reading

- `GET_QUERY_OPERATOR_STATS`: https://docs.snowflake.com/en/sql-reference/functions/get_query_operator_stats
- Query Profile and common problems it shows: https://docs.snowflake.com/en/user-guide/ui-snowsight-activity
- `LAST_QUERY_ID`: https://docs.snowflake.com/en/sql-reference/functions/last_query_id
- The sample database: https://docs.snowflake.com/en/user-guide/sample-data-using
- `USE_CACHED_RESULT`: https://docs.snowflake.com/en/sql-reference/parameters
