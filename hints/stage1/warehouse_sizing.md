## Hint 1

Two steps after `USE ROLE ACCOUNTADMIN;`. First a `CREATE WAREHOUSE IF NOT EXISTS` so the warehouse exists. Then an `ALTER WAREHOUSE ... SET` that states the size, the auto-suspend time and auto-resume. The `ALTER` makes the end state the same every time you run the file.

Size names have no space or dash in SQL: `SMALL`, `XSMALL`, `MEDIUM`.

## Hint 2

The shape of the file:

```sql
CREATE WAREHOUSE IF NOT EXISTS LEARN_WH_LOAD
  WAREHOUSE_SIZE = SMALL
  ...;
ALTER WAREHOUSE LEARN_WH_LOAD SET
  ...;
```

`AUTO_SUSPEND` is in seconds. `AUTO_RESUME` takes `TRUE` or `FALSE`. Add `INITIALLY_SUSPENDED = TRUE` to the `CREATE` so a new warehouse does not start billing at once.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
CREATE WAREHOUSE IF NOT EXISTS LEARN_WH_LOAD
  WAREHOUSE_SIZE = SMALL
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;
ALTER WAREHOUSE LEARN_WH_LOAD SET
  WAREHOUSE_SIZE = SMALL
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE;
```

If a check fails, run `SHOW WAREHOUSES LIKE 'LEARN_WH_LOAD';`. The `size`, `auto_suspend` and `auto_resume` columns are the values the checker reads.
