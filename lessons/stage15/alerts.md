# Alerts

A **task** runs a statement on a schedule. An **alert** runs a check on a schedule, and runs an action only when the check finds something. You use one to be told, or to react, when the data crosses a line: no new orders for a day, an error count above a limit, a table that grew too fast. An alert is an object in a schema, like a table or a task.

## The three parts

```sql
CREATE ALERT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ALERT
  WAREHOUSE = LEARN_WH
  SCHEDULE = '60 MINUTE'
  IF (EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS HAVING COUNT(*) > 50))
  THEN INSERT INTO LEARN_SNOWFLAKE.WORK.ALERT_LOG
       SELECT CURRENT_TIMESTAMP(), COUNT(*) FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;
```

| Part | What it is |
|---|---|
| Compute and schedule | `WAREHOUSE` and `SCHEDULE`. The schedule is a number of minutes (`'60 MINUTE'`) or a cron expression. |
| Condition | `IF (EXISTS (<query>))`. The query can be a `SELECT`, a `SHOW` or a `CALL`. The alert fires when it returns at least one row. |
| Action | `THEN <one SQL statement>`. It runs only when the condition fired. |

`HAVING COUNT(*) > 50` with no `GROUP BY` returns one row when the table has more than 50 rows and none when it has fewer. That is the usual way to turn a number into "a row or no row". `RAW_ORDERS` has 99 rows, so this alert fires every time.

The action is often an `INSERT` into a log table, as here, or a `CALL` to a procedure that sends an email through a notification integration. The course writes to a table, because an email needs an integration the trial does not have set up.

`CREATE ALERT` does not check the names inside the condition or the action. A typo in a table name is an error at run time, and you find it in the alert history. The course relies on `IF NOT EXISTS`: the docs allow it on `CREATE ALERT`, but not together with `OR REPLACE`.

![ORDERS_ALERT checks RAW_ORDERS every 60 minutes on LEARN_WH and inserts a row into ALERT_LOG only when the condition returns a row, and EXECUTE ALERT runs it once while it stays suspended.](../../images/stage15/alerts/alert_parts.png)

## Warehouse or serverless

An alert needs compute for its condition. You choose one of two ways:

- **Warehouse alert.** You name a `WAREHOUSE`. The condition and the action run on it and use its credits while it runs. The course uses `LEARN_WH`.
- **Serverless alert.** You leave out `WAREHOUSE`. Snowflake runs it on serverless compute, billed like a serverless task. A role needs the `EXECUTE MANAGED ALERT` privilege on the account for it.

A suspended alert costs nothing. A started alert costs credits at each scheduled run, even when the condition is false, because the condition itself is a query.

## Created suspended, run once

A new alert is **suspended**: the docs say "newly created or cloned alerts are suspended upon creation". It does not run on its schedule until you `ALTER ALERT ... RESUME`.

```sql
EXECUTE ALERT LEARN_SNOWFLAKE.WORK.ORDERS_ALERT;
```

`EXECUTE ALERT` runs the alert once, outside its schedule. The docs say it "runs once but stays suspended" and does not resume it. That makes it the safe way to test an alert: you see the condition and the action work, and nothing keeps running afterward. It runs with the privileges of the alert's owner. It cannot be used on an alert that triggers on new data, one without a `SCHEDULE`.

The docs do not say whether `EXECUTE ALERT` waits for the run to finish. So the exercise checks the log table, which the action fills, and the check waits up to a minute for the row.

The exercise ends with `ALTER ALERT ... SUSPEND`. It changes nothing for a new alert and makes sure a re-run leaves the alert suspended even if you resumed it by hand. The course never resumes an alert.

## Reading what happened

Three places show an alert:

- **Snowsight.** Go to **Monitoring > Alerts**. It lists the alerts in the account and their state.
- **`SHOW ALERTS`.** One row per alert, with the columns `name`, `schedule`, `warehouse`, `state` (`started` or `suspended`), `condition` and `action`. The exercise reads `state` with it.
- **`INFORMATION_SCHEMA.ALERT_HISTORY`.** A table function, one row per run, for the last 7 days:

```sql
SELECT NAME, STATE, SCHEDULED_TIME, SQL_ERROR_MESSAGE
FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.ALERT_HISTORY(ALERT_NAME => 'ORDERS_ALERT', RESULT_LIMIT => 20))
ORDER BY SCHEDULED_TIME DESC;
```

`STATE` is one of `SCHEDULED`, `EXECUTING`, `FAILED`, `CANCELLED`, `CONDITION_FALSE`, `CONDITION_FAILED`, `ACTION_FAILED` or `TRIGGERED`. `CONDITION_FALSE` is a healthy run where nothing was wrong. `TRIGGERED` means the condition was true and the action ran. `CONDITION_FAILED` and `ACTION_FAILED` carry an error in `SQL_ERROR_CODE` and `SQL_ERROR_MESSAGE`. `ALERT_NAME` is the short name, with no database or schema. Only `ACCOUNTADMIN` and the alert owner see rows. The docs do not say whether a run started with `EXECUTE ALERT` is listed, so the course does not check the history.

## Privileges

The course runs as `ACCOUNTADMIN`. A role of your own needs, from the docs:

```sql
GRANT EXECUTE ALERT ON ACCOUNT TO ROLE <role>;          -- only ACCOUNTADMIN can grant it
GRANT USAGE ON WAREHOUSE <warehouse> TO ROLE <role>;
GRANT USAGE ON DATABASE <db> TO ROLE <role>;
GRANT USAGE, CREATE ALERT ON SCHEMA <db>.<schema> TO ROLE <role>;
-- a serverless alert uses this instead of the warehouse grant:
GRANT EXECUTE MANAGED ALERT ON ACCOUNT TO ROLE <role>;
```

It also needs `SELECT` on every table the condition reads. To resume or suspend an alert it does not own, a role needs `OPERATE` on the alert. These statements are examples to read: the course adds no grants.

## Common mistakes

- **Resuming a test alert.** A started alert runs every 60 minutes and uses warehouse credits each time. Test with `EXECUTE ALERT` and suspend.
- **Expecting `CREATE ALERT` to catch a typo.** It does not check names. Run the alert once and read `ALERT_HISTORY`.
- **Using `IF NOT EXISTS` and expecting a changed alert.** `IF NOT EXISTS` keeps the old alert. Drop it, or use `CREATE OR REPLACE` without `IF NOT EXISTS`.
- **Expecting one row in the log table.** Every `EXECUTE ALERT` adds a row to `ALERT_LOG`, so a second run of the exercise leaves two. The check asks for at least one.

## Further reading

- Alerts: https://docs.snowflake.com/en/user-guide/alerts
- CREATE ALERT: https://docs.snowflake.com/en/sql-reference/sql/create-alert
- EXECUTE ALERT: https://docs.snowflake.com/en/sql-reference/sql/execute-alert
- ALERT_HISTORY: https://docs.snowflake.com/en/sql-reference/functions/alert_history
- SHOW ALERTS: https://docs.snowflake.com/en/sql-reference/sql/show-alerts
