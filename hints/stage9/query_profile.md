## Hint 1

Five statements after the `USE` lines: an `ALTER SESSION` that turns the result cache off, the join and aggregate, a `SET` that keeps the query ID, an `ALTER SESSION` that turns the cache back on, and a `SELECT` from `GET_QUERY_OPERATOR_STATS`.

`LAST_QUERY_ID()` returns the ID of the statement that ran just before it in your session. `GET_QUERY_OPERATOR_STATS` takes that ID and returns one row per operator in the query's plan: `TableScan`, `Join`, `Aggregate`, `Sort`, `Result` and so on.

The cache matters on the second run. With `USE_CACHED_RESULT` on, Snowflake returns the stored result of the identical query, and the plan has no join or scan to report.

## Hint 2

The shape of the file:

```sql
ALTER SESSION SET USE_CACHED_RESULT = ...;

SELECT C.C_MKTSEGMENT, COUNT(*) AS ORDER_COUNT, SUM(O.O_TOTALPRICE) AS REVENUE
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS AS O
JOIN SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.CUSTOMER AS C ON ...
GROUP BY ...
ORDER BY REVENUE DESC;

SET qid = ...;

ALTER SESSION UNSET ...;

SELECT * FROM TABLE(GET_QUERY_OPERATOR_STATS(...));
```

The join key is the customer key: `C_CUSTKEY` in `CUSTOMER`, `O_CUSTKEY` in `ORDERS`. A session variable is read with a `$` in front: `$qid`.

## Hint 3

The full file after the `USE` lines:

```sql
ALTER SESSION SET USE_CACHED_RESULT = FALSE;

SELECT C.C_MKTSEGMENT, COUNT(*) AS ORDER_COUNT, SUM(O.O_TOTALPRICE) AS REVENUE
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS AS O
JOIN SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.CUSTOMER AS C ON C.C_CUSTKEY = O.O_CUSTKEY
GROUP BY C.C_MKTSEGMENT
ORDER BY REVENUE DESC;

SET qid = LAST_QUERY_ID();

ALTER SESSION UNSET USE_CACHED_RESULT;

SELECT * FROM TABLE(GET_QUERY_OPERATOR_STATS($qid));
```

The query returns 5 market segments. The statistics list one row per operator, typically a `Result`, a `Sort`, an `Aggregate`, the `Join` and two `TableScan`s, sometimes with a `JoinFilter`. The `Join` puts out no more rows than the 1,500,000 orders it reads: every order has one customer in the 150,000-row `CUSTOMER` table, so the join does not explode.

The file is safe to run again: the cache is off while the query runs, so each run executes on the warehouse and has its own plan. `UNSET` puts `USE_CACHED_RESULT` back to its default, `TRUE`.

If the result has only one or two rows, the query was served from the cache: check that the `ALTER SESSION SET` runs before the query. If `GET_QUERY_OPERATOR_STATS` fails with a missing variable, check that the `SET` uses the name `qid` and comes right after the query.
