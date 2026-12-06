# Search optimization and query acceleration

Clustering helps queries that filter on a range of the key, such as a month of orders. Two more services cover other shapes of slow query. **Search optimization** finds a few rows in a large table, such as the orders of one customer. **Query acceleration** lends a warehouse extra compute for the large scan inside a query. Both need Enterprise Edition or higher; the course's trial is Enterprise. Both bill serverless credits, apart from the warehouse.

## Search optimization

A point lookup returns one or a few rows: `WHERE O_CUSTKEY = 60001`. Pruning by value ranges helps little here, because customer keys are spread over every micro-partition. Search optimization builds a **search access path**, a structure that records which values may be in which micro-partition, so the lookup can skip the rest.

It helps:

- Selective point lookups with `=` and `IN`: the `EQUALITY` method.
- Substring and regular expression searches, `LIKE`, `ILIKE`, `RLIKE`: `SUBSTRING`.
- Text searches with `SEARCH` and `SEARCH_IP`: `FULL_TEXT`.
- Geospatial predicates on `GEOGRAPHY` columns: `GEO`.
- Equality and other predicates on fields inside `VARIANT`, `OBJECT` and `ARRAY` columns.

### Adding it

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE ADD SEARCH OPTIMIZATION ON EQUALITY(O_CUSTKEY);
```

- `ON EQUALITY(O_CUSTKEY)` limits it to one column and one method. Without `ON`, Snowflake adds `EQUALITY` for every supported column, and builds paths for columns nobody searches. Naming the columns is the recommended practice.
- You need `OWNERSHIP` of the table and the `ADD SEARCH OPTIMIZATION` privilege on its schema. Querying the table needs only `SELECT`; the optimizer decides when to use the path.
- Each further `ADD SEARCH OPTIMIZATION ON ...` adds to the table's configuration. Running `ON EQUALITY(c1, c2)` and then `ON EQUALITY(c3, c4)` is the same as one statement with all four columns.

That last rule is why the exercise looks before it adds. `SHOW TABLES` has a `search_optimization` column, `ON` or `OFF`, and the block adds the path only when it reads `OFF`:

```sql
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
```

### Checking it

```sql
DESCRIBE SEARCH OPTIMIZATION ON LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE;
SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

- `DESCRIBE` lists one row per method and target: `expression_id`, `method`, `target`, `target_data_type`, and `active`, which turns `true` when the first build of that path is done.
- `SHOW TABLES` shows `search_optimization` = `ON` at once, `search_optimization_progress` from 0 to 100 as the build runs, and `search_optimization_bytes`, the extra storage.

The build runs in the background and blocks nothing. Queries are not faster until it is complete; wait for 100 before you measure. Then run a lookup and open its profile: a **Search Optimization Access** node means the path was used, and the `TableScan`'s `search_optimization` statistics count the partitions it pruned.

```sql
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE WHERE O_CUSTKEY = 60001;
```

### What it costs

- **Build**: serverless compute when you add it, billed per second. On a multi-terabyte table the build can spend many credits in a short time.
- **Storage**: the search access path, typically about a quarter of the table's size, and up to its full size when every value is unique.
- **Maintenance**: serverless compute each time rows are added, changed or deleted, roughly in proportion to the data that changes. Reclustering adds to it.

`ORDERS_SAMPLE` never changes after the copy, so after the first build it costs only the storage of the path. Search optimization cannot be suspended. To stop paying, remove it:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE DROP SEARCH OPTIMIZATION ON EQUALITY(O_CUSTKEY);
```

Adding it back later costs a full build again. `SYSTEM$ESTIMATE_SEARCH_OPTIMIZATION_COSTS` estimates build, storage and maintenance before you add it; actual costs can differ from the estimate by up to 50%, and in rare cases by several times.

## Query acceleration

Some queries spend most of their time in one large scan with a selective filter or an aggregate. The **query acceleration service** hands parts of that work to shared compute outside the warehouse, so the query finishes sooner on the same warehouse size. It is a warehouse setting, `ENABLE_QUERY_ACCELERATION`, and it is billed by the second only while the service works, separately from the warehouse.

Eligible queries usually match one of two patterns: a large scan with an aggregation or a selective filter, or a large scan that inserts or copies many new rows. Common reasons a query is not eligible:

- Not enough partitions in the scan, so the time to get extra compute would cost more than it saves.
- A filter that is not selective enough, or a `GROUP BY` with too many distinct values.
- A `LIMIT` that prevents it, or nondeterministic functions such as `RANDOM` or `SEQ`.

### Estimating before you enable

`SYSTEM$ESTIMATE_QUERY_ACCELERATION` looks at a query from the last 14 days and returns JSON:

```sql
SELECT
  est:status::STRING AS STATUS,
  est:ineligibleReason::STRING AS INELIGIBLE_REASON,
  est:upperLimitScaleFactor::INTEGER AS UPPER_LIMIT_SCALE_FACTOR
FROM (SELECT PARSE_JSON(SYSTEM$ESTIMATE_QUERY_ACCELERATION($qid)) AS est);
```

| `status` | Meaning |
|---|---|
| `eligible` | The query would benefit. `estimatedQueryTimes` gives the estimated run time per scale factor, and `upperLimitScaleFactor` the highest useful one. |
| `ineligible` | It would not. `ineligibleReason` says why, for example `NO_LARGE_ENOUGH_SCAN`; `upperLimitScaleFactor` is 0. |
| `accelerated` | The query already ran with acceleration. |
| `invalid` | No query with that ID was found, or it is older than 14 days. |

The estimate assumes the service gets all the compute the scale factor allows, and it ignores concurrency, so treat it as a guide. A 6-million-row `LINEITEM` on an X-Small warehouse is often `ineligible`; Snowflake marks a query eligible only when it is confident acceleration would help. To find candidates across the account, query `SNOWFLAKE.ACCOUNT_USAGE.QUERY_ACCELERATION_ELIGIBLE`.

### The scale factor

`QUERY_ACCELERATION_MAX_SCALE_FACTOR` caps the compute the service may lease, as a multiple of the warehouse's size. A Medium warehouse costs 4 credits an hour; with a scale factor of 5 the service may add up to 20 credits an hour on top. The default is 8, and 0 removes the cap. The cap applies to the whole warehouse, however many queries use the service at once.

This course only estimates. Turning it on would look like this, and it is not part of any exercise:

```sql
ALTER WAREHOUSE <name> SET ENABLE_QUERY_ACCELERATION = TRUE QUERY_ACCELERATION_MAX_SCALE_FACTOR = 2;
```

## Choosing a tool

| Query shape | First thing to try |
|---|---|
| Range filters on a date, on a very large table | A clustering key |
| A few rows by key, `IN` lists, substrings, `VARIANT` fields | Search optimization |
| One large scan with a selective filter or aggregate that takes most of the time | Query acceleration |
| Memory-bound operators that spill | A larger warehouse |

Search optimization and query acceleration work together: search optimization prunes the partitions first, and acceleration takes on part of the rest.

![Search optimization on O_CUSTKEY lets WHERE O_CUSTKEY = 60001 skip most micro-partitions and, on a table that never changes, costs only storage after the build; query acceleration is only estimated on a LINEITEM scan, often ineligible, and never enabled.](../../images/stage9/search_and_acceleration/search_vs_acceleration.png)

## Common pitfalls

- **Adding search optimization without `ON`.** It builds paths for every column.
- **Running `ADD SEARCH OPTIMIZATION ON ...` blindly in a re-run script.** Each run adds to the configuration. Look first.
- **Measuring before the build is done.** Wait for `search_optimization_progress` = 100.
- **Turning on acceleration to fix a spilling join.** Spilling needs memory: a larger warehouse, or smaller batches.
- **Estimating a cached query.** A reused result never scanned anything. Turn `USE_CACHED_RESULT` off for the query you estimate.

## Walkthrough

1. Open `exercises/stage9/search_optimization.sql`. Write the block and the `DESCRIBE`, run the file, then run it again: the second run adds nothing.
2. Follow `search_optimization_progress` in `SHOW TABLES` until it reaches 100, then run the lookup on customer 60001 and open its profile.
3. Press `v`.
4. Open `exercises/stage9/acceleration_estimate.sql`. Turn the cache off, run the scan, keep its ID, turn the cache back on and read the estimate.
5. Press `v`, whatever the status.

## Further reading

- Search optimization service: https://docs.snowflake.com/en/user-guide/search-optimization-service
- Enabling and disabling search optimization: https://docs.snowflake.com/en/user-guide/search-optimization/enabling
- Search optimization costs: https://docs.snowflake.com/en/user-guide/search-optimization/cost-estimation
- `DESCRIBE SEARCH OPTIMIZATION`: https://docs.snowflake.com/en/sql-reference/sql/desc-search-optimization
- `ALTER TABLE` search optimization actions: https://docs.snowflake.com/en/sql-reference/sql/alter-table
- Query acceleration service: https://docs.snowflake.com/en/user-guide/query-acceleration-service
- `SYSTEM$ESTIMATE_QUERY_ACCELERATION`: https://docs.snowflake.com/en/sql-reference/functions/system_estimate_query_acceleration
