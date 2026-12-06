## Hint 1

Five statements after the `USE` lines: an `ALTER SESSION` that turns the result cache off, the scan of `LINEITEM`, a `SET` that keeps the query ID, an `ALTER SESSION` that turns the cache back on, and a `SELECT` that reads the estimate.

`SYSTEM$ESTIMATE_QUERY_ACCELERATION('<query_id>')` looks at a query that already ran and returns a JSON string: a `status`, the reason when the query is not eligible, and, when it is, estimated run times for several scale factors. It changes nothing on the warehouse.

## Hint 2

The shape of the last statement:

```sql
SELECT
  est:status::STRING AS STATUS,
  est:ineligibleReason::STRING AS INELIGIBLE_REASON,
  est:upperLimitScaleFactor::INTEGER AS UPPER_LIMIT_SCALE_FACTOR
FROM (SELECT PARSE_JSON(SYSTEM$ESTIMATE_QUERY_ACCELERATION(...)) AS est);
```

The keys are case-sensitive: `ineligibleReason`, not `INELIGIBLEREASON`. The scan filters on two columns no micro-partition is sorted by, so it reads the whole table and keeps a small share of the rows.

## Hint 3

The full file after the `USE` lines:

```sql
ALTER SESSION SET USE_CACHED_RESULT = FALSE;

SELECT COUNT(*) AS LINE_COUNT, SUM(L_EXTENDEDPRICE) AS REVENUE
FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.LINEITEM
WHERE L_QUANTITY = 50 AND L_DISCOUNT = 0.10;

SET qid = LAST_QUERY_ID();

ALTER SESSION UNSET USE_CACHED_RESULT;

SELECT
  est:status::STRING AS STATUS,
  est:ineligibleReason::STRING AS INELIGIBLE_REASON,
  est:upperLimitScaleFactor::INTEGER AS UPPER_LIMIT_SCALE_FACTOR
FROM (SELECT PARSE_JSON(SYSTEM$ESTIMATE_QUERY_ACCELERATION($qid)) AS est);
```

The result is one row. On an X-Small warehouse a 6-million-row table is often too small to gain from extra compute, so `STATUS` is `ineligible` with a reason such as `NO_LARGE_ENOUGH_SCAN` and `UPPER_LIMIT_SCALE_FACTOR` = 0. An `eligible` status comes with a scale factor above 0. Both pass.

The file is safe to run again: the cache is off while the scan runs, so each run has a real scan to estimate, and nothing on `LEARN_WH` changes.

If `STATUS` is `invalid`, the function did not find the query: check that the `SET` comes right after the scan and that the last statement reads `$qid`. If `STATUS` is empty, check the spelling and case of `status` in `est:status`.
