## Hint 1

Two statements after the `USE` lines: an `ALTER TABLE` and a `CREATE TRANSIENT TABLE`.

`DATA_RETENTION_TIME_IN_DAYS` sets how long Time Travel keeps old versions of a table. `TRANSIENT` makes a table with no Fail-safe, so dropped or changed data costs nothing once Time Travel is over.

This exercise needs `ORDERS_RESTORED`. If it is missing, finish "Restore deleted rows" first.

## Hint 2

The shape of the file:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED SET DATA_RETENTION_TIME_IN_DAYS = ...;

CREATE TRANSIENT TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.SCRATCH (ID INT)
  DATA_RETENTION_TIME_IN_DAYS = ...;
```

A permanent table on Enterprise edition takes 0 to 90 days. A transient table takes only 0 or 1.

## Hint 3

The full file after the `USE` lines:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED SET DATA_RETENTION_TIME_IN_DAYS = 7;

CREATE TRANSIENT TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.SCRATCH (ID INT)
  DATA_RETENTION_TIME_IN_DAYS = 0;
```

Both statements are safe to run again. If `retention_time` on `ORDERS_RESTORED` is back to 1, you re-ran "Restore deleted rows", which replaces the table: run this file again. If the `ALTER` fails with an error about Enterprise edition, your account is on Standard, which allows at most 1 day.

If `SCRATCH` shows `kind` `TABLE` or `retention_time` 1, an earlier run created it without `TRANSIENT` or without the retention, and `IF NOT EXISTS` kept that table. Run `DROP TABLE LEARN_SNOWFLAKE.WORK.SCRATCH;` and run the file again. A table cannot be changed between permanent and transient after it is created.
