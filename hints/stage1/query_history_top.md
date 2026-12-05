## Hint 1

The source is a table function, so it goes inside `TABLE(...)` in the `FROM` clause. It is called `QUERY_HISTORY` and lives in the `INFORMATION_SCHEMA` of your course database. Three parts of the query matter: skip rows that used no warehouse (their `WAREHOUSE_SIZE` is NULL), sort by elapsed time from largest to smallest, and keep 10 rows.

Every statement you ran in earlier exercises is in the history, so there is always something to show.

## Hint 2

The shape of the query:

```sql
SELECT query_id, warehouse_name, total_elapsed_time
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY(RESULT_LIMIT => 1000))
WHERE ...
ORDER BY ...
LIMIT ...;
```

`RESULT_LIMIT` is how many recent queries the function reads. The default is 100. `TOTAL_ELAPSED_TIME` is in milliseconds.

## Hint 3

The full file after the `USE WAREHOUSE LEARN_WH;` line:

```sql
SELECT query_id, warehouse_name, total_elapsed_time
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY(RESULT_LIMIT => 1000))
WHERE warehouse_size IS NOT NULL
ORDER BY total_elapsed_time DESC
LIMIT 10;
```

The `SELECT` must be the last statement in the file. If the checker says a column is missing, check the names in your `SELECT` list. If it says 0 rows, remove the `WHERE` line and run it again.
