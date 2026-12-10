# Query history

Every statement you run is recorded. Query history tells you what ran, on which warehouse, and how long it took. It is the first place to look when something is slow or expensive.

## Where to find it

You can see query history in Snowsight, under Monitoring and then Query history. You can also read it with SQL. There are two sources.

| Source | Delay | History | Needs |
|---|---|---|---|
| `INFORMATION_SCHEMA.QUERY_HISTORY` table function | None | 7 days | A database to read from |
| `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY` view | Up to 45 minutes | 1 year | Extra grants on the `SNOWFLAKE` database |

The course uses the table function. You see your own work at once, and you need no extra grants.

## The table function

`QUERY_HISTORY` returns the most recent queries. You call it inside `TABLE(...)`:

```sql
SELECT query_id, warehouse_name, total_elapsed_time
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.QUERY_HISTORY(RESULT_LIMIT => 1000))
ORDER BY total_elapsed_time DESC
LIMIT 10;
```

Useful arguments:

- `RESULT_LIMIT` is how many queries to read. The default is 100.
- `END_TIME_RANGE_START` and `END_TIME_RANGE_END` set a time window. It must be inside the last 7 days.

The function shows queries your current role is allowed to see. Run as `ACCOUNTADMIN` to see everything on the account.

## Useful columns

| Column | Meaning |
|---|---|
| `QUERY_ID` | The statement's unique id |
| `QUERY_TEXT` | The SQL |
| `WAREHOUSE_NAME` | The warehouse set in the session when it ran. It can be set even if the statement used no warehouse |
| `WAREHOUSE_SIZE` | The size at that time, or NULL if the statement used no warehouse |
| `EXECUTION_STATUS` | `SUCCESS`, `FAILED_WITH_ERROR`, `RUNNING` and others |
| `TOTAL_ELAPSED_TIME` | Time from start to finish, in milliseconds |
| `BYTES_SCANNED` | How much data it read |

![Sorted by elapsed time, the slowest query comes first at 48210 milliseconds, which is 48.2 seconds.](../../images/stage1/query_history/slowest_queries.png)

`TOTAL_ELAPSED_TIME` is in milliseconds. Divide by 1000 for seconds.

## Reading the result

- A query with a high `TOTAL_ELAPSED_TIME` and a high `BYTES_SCANNED` probably scans too much. Add a filter.
- A high elapsed time with a low scan can mean queueing, or a slow resume of a suspended warehouse.
- Statements that ran with no warehouse, like `CREATE` and `ALTER`, have a NULL `WAREHOUSE_SIZE`. Their `WAREHOUSE_NAME` can still show the session's warehouse, so filter on `WAREHOUSE_SIZE IS NOT NULL` when you look for slow queries.

## Common pitfalls

- **Reading ACCOUNT_USAGE right after you run something.** It can be 45 minutes behind. The view will look empty.
- **Calling the function without a warehouse.** A table function needs a running warehouse. Run `USE WAREHOUSE LEARN_WH;` first.
- **Forgetting the unit.** The time is in milliseconds, not seconds.

## Walkthrough

1. Open `exercises/stage1/query_history_top.sql`.
2. Write one `SELECT` that returns the 10 slowest queries with their id, warehouse and elapsed time. It must be the last statement in the file.
3. Press `v` to verify.
