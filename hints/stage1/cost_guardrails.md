## Hint 1

One `ALTER WAREHOUSE LEARN_WH_LOAD SET ...` statement is enough. It takes two properties. One attaches the resource monitor you made in Stage 0. The other is a timeout in seconds for a single statement.

## Hint 2

The property names are the words in the header:

```sql
ALTER WAREHOUSE LEARN_WH_LOAD SET
  RESOURCE_MONITOR = ...
  STATEMENT_TIMEOUT_IN_SECONDS = ...;
```

Ten minutes is 600 seconds. The monitor is a name, not a string, so do not put quotes around it.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
ALTER WAREHOUSE LEARN_WH_LOAD SET
  RESOURCE_MONITOR = LEARN_MONITOR
  STATEMENT_TIMEOUT_IN_SECONDS = 600;
```

If the monitor is not found, run `snowflake-learn catch-up 0` to rebuild the Stage 0 objects. To see what the checker reads, run `SHOW WAREHOUSES LIKE 'LEARN_WH_LOAD';` (the `resource_monitor` column) and `SHOW PARAMETERS LIKE 'STATEMENT_TIMEOUT_IN_SECONDS' IN WAREHOUSE LEARN_WH_LOAD;` (the `value` column, which should be `600`). Neither `SHOW` needs a running warehouse.
