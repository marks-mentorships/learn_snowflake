# Result cache, warehouse cache and metadata

Snowflake can answer a query without doing all the work three ways: it returns a result it already has, it reads table data a running warehouse already holds, or it answers from the statistics it keeps about every micro-partition. Each one has its own rules, and knowing them explains why the same query is fast one minute and slow the next.

## The result cache

When a query runs, Snowflake keeps its result. If you repeat the query and nothing has changed, Snowflake returns the stored result instead of running it again. Snowflake calls this result reuse. Typically a result is reused when all of these hold:

- The new query text matches the earlier one exactly. `SELECT DISTINCT(severity) FROM weather_events` and `select distinct(severity) from weather_events` are different queries, and so is the same query with a table alias.
- The query has no functions that return something new each time, such as `RANDOM`, `UUID_STRING` or `RANDSTR`, and no external functions, and it does not read hybrid tables.
- The data behind the result has not changed, and the table's micro-partitions have not been rewritten, for example by reclustering.
- The role running it has the privileges the query needs: `SELECT` on every table for a `SELECT`; for a `SHOW`, the same role that ran it first.
- The stored result is still there. A result is kept for 24 hours. Each reuse starts the 24 hours again, up to 31 days after the query first ran.

Even then, Snowflake does not promise to reuse a result. The session parameter `USE_CACHED_RESULT`, `TRUE` by default, turns reuse on or off for an account, a user or a session:

```sql
ALTER SESSION SET USE_CACHED_RESULT = FALSE;   -- every query runs
ALTER SESSION UNSET USE_CACHED_RESULT;         -- back to the default, TRUE
```

Turn it off when you measure a query: a reused result tells you nothing about the plan. The previous exercise did exactly that.

### Seeing that a result was reused

A reused result never reaches the warehouse. The Query Profile in Snowsight shows a single operator, **Query Result Reuse**. In `QUERY_HISTORY_BY_SESSION`, which lists the recent queries of your session, the reused query scanned no bytes:

```sql
SELECT QUERY_ID, QUERY_TEXT, BYTES_SCANNED, TOTAL_ELAPSED_TIME
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY_BY_SESSION())
WHERE QUERY_ID = $second_qid;
```

The Information Schema table functions need the database in front of `INFORMATION_SCHEMA` unless the session uses that database. The query history has no column that says "reused"; a scan of 0 bytes for a query that reads a table is the sign. A query answered from metadata also scans 0 bytes, so test the cache with a query that needs real work, such as a `GROUP BY`.

### The result cache and RESULT_SCAN

The stored result is also what `RESULT_SCAN` reads. The clustering and search optimization exercises use `SELECT ... FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))` to read the output of a `SHOW` like a table. That works for the same 24 hours.

## The warehouse cache

A running warehouse keeps the table data its queries read on its local disks. A later query on the same warehouse that needs the same micro-partitions reads them from there instead of from remote storage. The query does not have to be the same text: any query on the same columns benefits.

- The cache belongs to the warehouse. Another warehouse does not see it.
- It is dropped when the warehouse suspends. `LEARN_WH` suspends after 60 seconds idle, so a query run five minutes later starts cold.
- `percentage_scanned_from_cache` in a `TableScan`'s `io` statistics, and in the Account Usage query history, shows how much came from it.

That is the trade-off behind auto-suspend from Stage 1. Snowflake suggests suspending task warehouses at once, about 5 minutes for ad hoc and data science work, and at least 10 minutes for BI warehouses that serve the same dashboards all day. A warehouse that waits burns credits while idle, so a longer suspend only pays when queries actually reuse the cache.

## Metadata

Snowflake keeps statistics for every micro-partition: the row count and, for each column, the range of values and the number of distinct values. Some queries are answered from those alone, without a warehouse reading any data. The Query Profile calls this a **Metadata-based Result**. `SELECT COUNT(*) FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS` is one. The same statistics drive pruning in the clustering lesson.

## Which one answered?

| What you see | What happened |
|---|---|
| Profile shows Query Result Reuse, 0 bytes scanned | The result cache |
| Profile shows Metadata-based Result | Metadata, no warehouse |
| A normal plan with a high percentage scanned from cache | The warehouse cache |
| A normal plan with 0% from cache | A cold read from remote storage |

![A repeated query is answered from the result cache with 0 bytes scanned, COUNT(*) from micro-partition metadata without a warehouse, and other reads come from LEARN_WH's local disk until it suspends, otherwise from remote storage.](../../images/stage9/caching/three_caches.png)

## Common pitfalls

- **Benchmarking with the cache on.** The second run looks instant, and you learn nothing. Turn `USE_CACHED_RESULT` off while you measure.
- **Expecting reuse after an edit.** One changed character, an alias or lower-case keywords make it a new query.
- **Expecting the warehouse cache after a suspend.** It is gone. Stored results are kept for 24 hours whether the warehouse runs or not.
- **Testing reuse with `COUNT(*)`.** Metadata answers it, and it scans no bytes even the first time.

## Walkthrough

1. Open `exercises/stage9/result_cache.sql`. Turn reuse on, run the `GROUP BY` query twice with a `SET` after each, and select the second run from `QUERY_HISTORY_BY_SESSION`.
2. Run the file. The second run scanned 0 bytes.
3. Run the comparison query in the file's comments to see both runs side by side, then open the second query's profile in Snowsight.
4. Press `v`.

## Further reading

- Using persisted query results: https://docs.snowflake.com/en/user-guide/querying-persisted-results
- `USE_CACHED_RESULT`: https://docs.snowflake.com/en/sql-reference/parameters
- `QUERY_HISTORY_BY_SESSION`: https://docs.snowflake.com/en/sql-reference/functions/query_history
- Optimizing the warehouse cache: https://docs.snowflake.com/en/user-guide/performance-query-warehouse-cache
- Query Profile operators, including Query Result Reuse and Metadata-based Result: https://docs.snowflake.com/en/user-guide/ui-snowsight-activity
- `RESULT_SCAN`: https://docs.snowflake.com/en/sql-reference/functions/result_scan
