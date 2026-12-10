## Hint 1

Four statements after the `USE` lines, in this order:

1. `CREATE TABLE IF NOT EXISTS` for `ALERT_LOG`.
2. `CREATE ALERT IF NOT EXISTS` for `ORDERS_ALERT`.
3. `EXECUTE ALERT` on it.
4. `ALTER ALERT ... SUSPEND`.

An alert has three parts: a schedule and warehouse, a condition (`IF (EXISTS (...))`) and an action (`THEN ...`). The condition is a query, and the alert fires when the query returns at least one row. The action is one SQL statement.

A new alert starts suspended and `EXECUTE ALERT` leaves it suspended, so the course never uses `RESUME`.

## Hint 2

The shape of the alert:

```sql
CREATE ALERT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ALERT
  WAREHOUSE = LEARN_WH
  SCHEDULE = '60 MINUTE'
  IF (EXISTS (SELECT 1 FROM ... HAVING COUNT(*) > 50))
  THEN INSERT INTO ... SELECT ...;
```

`HAVING` with no `GROUP BY` works on the whole table: the query returns one row when `RAW_ORDERS` has more than 50 rows, and no row when it has fewer. `RAW_ORDERS` has 99 rows, so the alert fires.

The action inserts the current time and the row count: `SELECT CURRENT_TIMESTAMP(), COUNT(*) FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS`. The `SCHEDULE` takes a number of minutes (`'60 MINUTE'`) or a cron expression.

`EXECUTE ALERT` takes the alert name and nothing else. `ALTER ALERT <name> SUSPEND` is the last statement.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ALERT_LOG (FIRED_AT TIMESTAMP_LTZ, ORDERS NUMBER);

CREATE ALERT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ALERT
  WAREHOUSE = LEARN_WH
  SCHEDULE = '60 MINUTE'
  IF (EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS HAVING COUNT(*) > 50))
  THEN INSERT INTO LEARN_SNOWFLAKE.WORK.ALERT_LOG
       SELECT CURRENT_TIMESTAMP(), COUNT(*) FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

EXECUTE ALERT LEARN_SNOWFLAKE.WORK.ORDERS_ALERT;

ALTER ALERT LEARN_SNOWFLAKE.WORK.ORDERS_ALERT SUSPEND;
```

To see the alert and its state:

```
SHOW ALERTS LIKE 'ORDERS_ALERT' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The `state` column must say `suspended`. To see what ran, read `ALERT_LOG`, or query the history (only `ACCOUNTADMIN` and the alert owner see rows, and the docs do not say whether a manual run is listed):

```
SELECT * FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.ALERT_HISTORY(ALERT_NAME => 'ORDERS_ALERT', RESULT_LIMIT => 20));
```

If the check says `ALERT_LOG` has no row, the action may not have run yet or may have failed. Wait a minute and press v again. If it still fails, read the `STATE` and `SQL_ERROR_MESSAGE` columns of `ALERT_HISTORY`: `CREATE ALERT` does not check names, so a typo in the condition or action shows up only there. If you changed the alert after it was created, drop it with `DROP ALERT LEARN_SNOWFLAKE.WORK.ORDERS_ALERT` and run the file again, because `IF NOT EXISTS` keeps the old one.

If Snowflake says you lack the privilege to execute an alert, run the file as `ACCOUNTADMIN`, as the first line does. Another role needs `EXECUTE ALERT` on the account, which only `ACCOUNTADMIN` can grant.
