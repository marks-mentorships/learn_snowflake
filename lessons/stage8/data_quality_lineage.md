# Data quality and lineage

Governance is also knowing whether the data is right and where it came from. Snowflake measures quality with **data metric functions** and records lineage in two `ACCOUNT_USAGE` views: who read and wrote what, and which object depends on which.

## Data metric functions

A data metric function (DMF) takes a table's column, or several, and returns one number. Snowflake ships **system DMFs** in `SNOWFLAKE.CORE`:

| DMF | Returns |
| --- | --- |
| `NULL_COUNT` | NULL values in the column |
| `DUPLICATE_COUNT` | Distinct values that occur more than once, NULL counted as a value |
| `UNIQUE_COUNT` | Distinct non-NULL values |
| `ROW_COUNT` | Rows in the table (takes no column: `ON ()`) |
| `FRESHNESS` | How old the data is, from a timestamp column or the last DML on the table |

You can call one directly, with a query that projects one column:

```sql
SELECT SNOWFLAKE.CORE.DUPLICATE_COUNT(SELECT EMAIL FROM LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII);
```

Every email holds the customer ID, so the result is 0. You can also write your own with `CREATE DATA METRIC FUNCTION`.

## Schedules

The real use is to attach DMFs to a table and let Snowflake run them:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  SET DATA_METRIC_SCHEDULE = 'TRIGGER_ON_CHANGES';

ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  ADD DATA METRIC FUNCTION SNOWFLAKE.CORE.NULL_COUNT ON (EMAIL);
```

The schedule belongs to the table, and every DMF on the table follows it:

- `'60 MINUTE'` runs every hour, the default. The allowed intervals are 5, 15, 30, 60, 720 and 1440 minutes.
- `'USING CRON 0 8 * * * UTC'` runs on a cron line, at least 5 minutes apart.
- `'TRIGGER_ON_CHANGES'` runs after a DML statement such as `INSERT` or `DELETE` changes the table. Reclustering does not count. It works on regular, transient, temporary, dynamic, external and Iceberg tables, not on views.
- `''`, an empty string, suspends every DMF on the table.

DMFs run on serverless compute, billed under "Data Quality Monitoring". The cost depends mostly on how often they run, so Snowflake suggests the least frequent schedule you can live with, or a trigger. `TRIGGER_ON_CHANGES` is the cheapest choice for a table that rarely changes, and `CUSTOMERS_PII` never changes after the course creates it.

`ADD DATA METRIC FUNCTION` has no `IF NOT EXISTS`, and adding a DMF that is already on the column fails. The exercise checks `INFORMATION_SCHEMA.DATA_METRIC_FUNCTION_REFERENCES` first, in an `EXECUTE IMMEDIATE` block like the row access exercise. That function lists every DMF on a table, with its arguments, schedule and status. `DROP DATA METRIC FUNCTION ... ON (EMAIL)` removes one.

Scheduled DMFs run as the table owner's role unless the association names another with `EXECUTE AS ROLE`. That matters with masking: as `ACCOUNTADMIN`, the owner here, the DMF reads the real emails. A DMF running as a role that sees `'***MASKED***'` would count 1 duplicate value.

## Results and the event table

Each scheduled run writes a row to the event table `SNOWFLAKE.LOCAL.DATA_QUALITY_MONITORING_RESULTS_RAW`. Most people read the flattened view on it instead:

```sql
SELECT MEASUREMENT_TIME, METRIC_NAME, ARGUMENT_NAMES, VALUE
  FROM SNOWFLAKE.LOCAL.DATA_QUALITY_MONITORING_RESULTS
 WHERE TABLE_NAME = 'CUSTOMERS_PII'
 ORDER BY MEASUREMENT_TIME DESC;
```

Reading the view needs the application role `SNOWFLAKE.DATA_QUALITY_MONITORING_VIEWER` or `SNOWFLAKE.DATA_QUALITY_MONITORING_ADMIN` on your role. Use `MEASUREMENT_TIME`, not `SCHEDULED_TIME`, to judge a result: it is when the DMF actually read the table. For a trigger, `CHANGE_COMMIT_TIME` is when the change that set it off happened. With `TRIGGER_ON_CHANGES` and a table that never changes, the view stays empty. Insert a row into a scratch copy with DMFs on it to see one appear.

An **expectation** turns a number into a pass or fail: `ADD DATA METRIC FUNCTION SNOWFLAKE.CORE.NULL_COUNT ON (EMAIL) EXPECTATION no_nulls (VALUE = 0)`. The left side is always the keyword `VALUE`.

## Access history

`SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY` has one row per query that read or wrote data, for the last 365 days:

- `DIRECT_OBJECTS_ACCESSED`: the tables, views and columns the query named.
- `BASE_OBJECTS_ACCESSED`: the tables underneath, after views are expanded.
- `OBJECTS_MODIFIED`: what it wrote, with the source columns of each written column. This is column lineage.
- `POLICIES_REFERENCED`: the masking and row access policies that applied.

```sql
SELECT QUERY_START_TIME, USER_NAME, f.value:"objectName"::STRING AS object_name
  FROM SNOWFLAKE.ACCOUNT_USAGE.ACCESS_HISTORY,
       LATERAL FLATTEN(BASE_OBJECTS_ACCESSED) f
 WHERE f.value:"objectName"::STRING = 'LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII'
 ORDER BY QUERY_START_TIME DESC;
```

Access history needs Enterprise edition. Like most `ACCOUNT_USAGE` views it lags: a query can take up to 3 hours to appear. Run it the day after the exercises.

## Object dependencies

`SNOWFLAKE.ACCOUNT_USAGE.OBJECT_DEPENDENCIES` has one row for each pair of objects where one references the other without copying its data, such as a view on a table. Copying data is not a dependency: `ORDERS_GOV`, made with `CREATE TABLE ... AS SELECT` from `RAW_ORDERS`, does not appear; that lineage is in `ACCESS_HISTORY`. Ask it what breaks before you drop or change something:

```sql
SELECT REFERENCING_OBJECT_DOMAIN, REFERENCING_OBJECT_NAME, DEPENDENCY_TYPE
  FROM SNOWFLAKE.ACCOUNT_USAGE.OBJECT_DEPENDENCIES
 WHERE REFERENCED_DATABASE = 'LEARN_SNOWFLAKE'
   AND REFERENCED_SCHEMA = 'RAW'
   AND REFERENCED_OBJECT_NAME = 'RAW_ORDERS';
```

It has the same latency of up to 3 hours. If you built the dbt models in Stage 7, it lists the staging view `STG_ORDERS` in each dbt schema as depending on `RAW_ORDERS`.

## Common pitfalls

- **A short schedule on a big account.** Every run of every DMF costs serverless credits. Start with a trigger or a daily cron.
- **Adding a DMF twice.** The second `ADD` fails. Look it up in `DATA_METRIC_FUNCTION_REFERENCES` first.
- **Reading the results too soon.** Results appear after the next scheduled run, not when you add the DMF.
- **Expecting today's queries in `ACCOUNT_USAGE`.** They lag by up to 3 hours. `INFORMATION_SCHEMA.QUERY_HISTORY` is the place for the last few minutes.
- **A DMF that reads masked values.** It measures what its role sees. Leave it on the owner's role, or pick the `EXECUTE AS ROLE` on purpose.

## Walkthrough

1. Open `exercises/stage8/data_metrics.sql`. Set the schedule and add the two DMFs with the block. Run it twice. Press `v`.
2. Run the `DATA_METRIC_FUNCTION_REFERENCES` query from the file: two rows, schedule `TRIGGER_ON_CHANGES`.
3. Call `SNOWFLAKE.CORE.NULL_COUNT(SELECT EMAIL FROM LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII)` yourself. It returns 0.
4. The next day, run the access history and object dependency queries above. Find your Stage 8 queries on `CUSTOMERS_PII` and the objects that depend on `RAW_ORDERS`.

## Further reading

- Introduction to data quality and its cost: https://docs.snowflake.com/en/user-guide/data-quality-intro
- Set up DMFs and schedules: https://docs.snowflake.com/en/user-guide/data-quality-working
- `ALTER TABLE ... SET DATA_METRIC_SCHEDULE`: https://docs.snowflake.com/en/sql-reference/sql/alter-table
- `DATA_METRIC_FUNCTION_REFERENCES`: https://docs.snowflake.com/en/sql-reference/functions/data_metric_function_references
- `DUPLICATE_COUNT`: https://docs.snowflake.com/en/sql-reference/functions/dmf_duplicate_count
- Access control for data quality: https://docs.snowflake.com/en/user-guide/data-quality-access-control
- Results and the event table: https://docs.snowflake.com/en/user-guide/data-quality-results
- `ACCESS_HISTORY`: https://docs.snowflake.com/en/sql-reference/account-usage/access_history
- `OBJECT_DEPENDENCIES`: https://docs.snowflake.com/en/sql-reference/account-usage/object_dependencies
