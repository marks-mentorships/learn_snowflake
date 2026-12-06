## Hint 1

Six statements after the `USE` lines: an `ALTER SESSION` that turns result reuse on, the query, a `SET`, the same query again, another `SET`, and a `SELECT` from `QUERY_HISTORY_BY_SESSION`.

Snowflake reuses a result when the new query text matches an earlier one exactly, the data has not changed, and the earlier result is still stored (24 hours, longer each time it is reused). The sample data never changes, so the second run is answered from the result cache. It does not run on the warehouse, so it scans no bytes.

## Hint 2

The shape of the file:

```sql
ALTER SESSION SET USE_CACHED_RESULT = ...;

SELECT O_ORDERPRIORITY, COUNT(*) AS ORDER_COUNT, SUM(O_TOTALPRICE) AS REVENUE
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
GROUP BY O_ORDERPRIORITY
ORDER BY O_ORDERPRIORITY;

SET first_qid = LAST_QUERY_ID();

-- the same SELECT, copied exactly

SET second_qid = ...;

SELECT QUERY_ID, QUERY_TEXT, BYTES_SCANNED, TOTAL_ELAPSED_TIME
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY_BY_SESSION())
WHERE QUERY_ID = ...;
```

`QUERY_HISTORY_BY_SESSION()` lists the recent queries of your current session, the one `snowflake-learn` opened to run this file.

## Hint 3

The full file after the `USE` lines:

```sql
ALTER SESSION SET USE_CACHED_RESULT = TRUE;

SELECT O_ORDERPRIORITY, COUNT(*) AS ORDER_COUNT, SUM(O_TOTALPRICE) AS REVENUE
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
GROUP BY O_ORDERPRIORITY
ORDER BY O_ORDERPRIORITY;

SET first_qid = LAST_QUERY_ID();

SELECT O_ORDERPRIORITY, COUNT(*) AS ORDER_COUNT, SUM(O_TOTALPRICE) AS REVENUE
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
GROUP BY O_ORDERPRIORITY
ORDER BY O_ORDERPRIORITY;

SET second_qid = LAST_QUERY_ID();

SELECT QUERY_ID, QUERY_TEXT, BYTES_SCANNED, TOTAL_ELAPSED_TIME
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY_BY_SESSION())
WHERE QUERY_ID = $second_qid;
```

The query returns 5 priorities. The last statement returns one row with `BYTES_SCANNED` = 0 and a much smaller `TOTAL_ELAPSED_TIME` than the first run. In Snowsight, the second query's profile shows a single operator, Query Result Reuse.

The file is safe to run again. On a second run both queries are usually served from the cache, because the first one matches the run before it; the check reads only the second.

If `BYTES_SCANNED` is not 0, compare the two `SELECT`s character by character. If they match, run the file again: Snowflake does not promise to reuse every result, even when all the conditions hold. If the last statement returns no row, check that it reads `$second_qid` and that the `SET` comes right after the second query.
