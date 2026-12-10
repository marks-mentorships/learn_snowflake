# Event tables, logging and tracing

A function that fails in production leaves you a SQL error and little else. **Logging** and **tracing** let your Python (or Java, Scala, JavaScript) code write what it did while it ran. Snowflake collects those records in an **event table**, an ordinary table you read with SQL.

| Term | What it records |
|---|---|
| Log | A message from your code at a level: `logger.info("...")`. |
| Trace event | A named point inside a span, with attributes: `telemetry.add_event("sized_order", {...})`. |
| Span | One run of a handler, with a start, an end and attributes. |
| Metric | Resource figures such as CPU and memory use. |

## The default event table

Every account has one active event table, `SNOWFLAKE.TELEMETRY.EVENTS`. The docs say it exists after installation and is used until you set another event table. There is also a view over it, `SNOWFLAKE.TELEMETRY.EVENTS_VIEW`. The docs do not say whether a brand-new trial account already has the table, so the course reads it as `ACCOUNTADMIN`, and the exercise hint names the view to try if the table cannot be read.

By default only `ACCOUNTADMIN` can read it. To let another role read it, grant an application role to the role, not to a user:

```sql
GRANT APPLICATION ROLE SNOWFLAKE.EVENTS_VIEWER TO ROLE <role>;   -- SELECT on EVENTS_VIEW
GRANT APPLICATION ROLE SNOWFLAKE.EVENTS_ADMIN  TO ROLE <role>;   -- SELECT, TRUNCATE, DELETE on the table
```

These are examples to read. The course adds no grants.

You can also make your own event table and point the account at it with `ALTER ACCOUNT SET EVENT_TABLE`. The course uses the default one.

## Two levels, both off by default

Nothing is stored until you ask. Two parameters decide it, and each can be set on the account, a database, a schema, or one object.

| Parameter | Values | What it keeps |
|---|---|---|
| `LOG_LEVEL` | `TRACE`, `DEBUG`, `INFO`, `WARN`, `ERROR`, `FATAL`, `OFF` | Log messages at that level and above. `INFO` keeps `INFO`, `WARN`, `ERROR` and `FATAL`. Default `OFF`. |
| `TRACE_LEVEL` | `ALWAYS`, `ON_EVENT`, `OFF` | `ON_EVENT` keeps only the trace events your code adds. `ALWAYS` keeps every span. |

```sql
ALTER FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(NUMBER) SET LOG_LEVEL = INFO;
ALTER FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(NUMBER) SET TRACE_LEVEL = ON_EVENT;
```

A setting on a lower level wins over a higher one: account, then database, then schema, then object. The docs show the `ALTER FUNCTION` form for a function. A procedure uses the same `ALTER <object>` form. For a session, `ALTER SESSION SET LOG_LEVEL` applies to what that session runs, and when a session and an object both set a level, the more verbose one applies.

To set a level you need `MODIFY LOG LEVEL` (or `MODIFY TRACE LEVEL`) on the account, `MODIFY` on the object, and `USAGE` on its database and schema. The docs do not say whether `ACCOUNTADMIN` already holds `MODIFY LOG LEVEL`. The exercise runs as `ACCOUNTADMIN` and the course does not grant it.

Turn logging up only as far as you need. An `INFO` function called a million times writes a million rows, and an event table is storage you pay for.

## Writing from a Python handler

```python
import logging
from snowflake import telemetry

logger = logging.getLogger("order_logger")

def size(amount):
    telemetry.add_event("sized_order", {"amount": str(amount)})
    logger.info(f"sizing amount {amount}")
    return 'large' if amount >= 3000 else 'small'
```

- `logging` is the standard library. The function needs no `PACKAGES` clause for it. The logger name, `order_logger` here, lands in the column `SCOPE`.
- `snowflake.telemetry` is part of the handler environment by default. Add the package `snowflake-telemetry-python` only when a package policy restricts packages.
- `add_event(name, attributes)` adds a point to the current span. `set_span_attribute(key, value)` adds a key to the span itself. Attributes are text.
- A scalar function runs its handler once per row, so a call on 1,000 rows writes 1,000 log lines and 1,000 trace events.

![the Python function LOG_ORDER_SIZE writes a log line and a trace event only because LOG_LEVEL and TRACE_LEVEL are set, the rows land in SNOWFLAKE.TELEMETRY.EVENTS after a short delay, and you filter them by SCOPE name and a UTC time.](../../images/stage15/event_tables_and_logging/udf_to_events.png)

## Reading the rows

```sql
SELECT TIMESTAMP, VALUE AS MESSAGE, RECORD['severity_text'] AS SEVERITY
FROM SNOWFLAKE.TELEMETRY.EVENTS
WHERE RECORD_TYPE = 'LOG'
  AND SCOPE['name'] = 'order_logger'
  AND TIMESTAMP > DATEADD('hour', -1, SYSDATE())
ORDER BY TIMESTAMP DESC;
```

| Column | What is in it |
|---|---|
| `RECORD_TYPE` | `LOG`, `SPAN`, `SPAN_EVENT` or `METRIC` |
| `VALUE` | the log message |
| `RECORD` | an object: `RECORD['severity_text']` is `INFO`, `WARN` and so on |
| `SCOPE` | the logger: `SCOPE['name']` is `order_logger` |
| `RESOURCE_ATTRIBUTES` | the object that wrote the row: `RESOURCE_ATTRIBUTES['snow.executable.name']` |
| `TIMESTAMP` | when it was written, in UTC |

Three details that catch people:

- **The function name is upper case and carries the signature**, such as `LOG_ORDER_SIZE(NUMBER):VARCHAR(16777216)`. Match it with `LIKE 'LOG_ORDER_SIZE%'`, not with `=`.
- **`TIMESTAMP` is `TIMESTAMP_NTZ` holding UTC.** `CURRENT_TIMESTAMP()` uses your session time zone, so a filter on it can be hours off. Use `SYSDATE()`, which is UTC and has no time zone.
- **One call can write several spans**, so do not count rows and expect your row count. Ask for "at least one".

## It takes a moment

Rows do not appear the instant the function returns. The Snowflake tutorial says it "can take several seconds" for log or trace data from handler code to be recorded in the event table, and tells you to retry. The troubleshooting page gives a limit of up to 5 minutes for metrics only. The docs give no figure for logs.

So a query run right after the call often finds no rows, and that is not an error. In the exercise, the check waits and asks again every 5 seconds, up to 90 seconds. If it still fails, wait a minute and press v again.

## In Snowsight

Go to **Monitoring > Traces & logs**. It shows the traces and log lines from the event table for your account without SQL, and lets you filter them. It reads the same table, so the same levels apply and the same lag.

## Common mistakes

- **Forgetting `LOG_LEVEL`.** It is `OFF` by default, so the function runs, logs nothing, and the event table stays empty.
- **Setting the level, then `CREATE OR REPLACE`.** A replaced function can lose its parameters. Set the levels after the create, in the same file.
- **Comparing with `CURRENT_TIMESTAMP()`.** Use `SYSDATE()` for event-table times.
- **Reading the table right after the call and giving up.** Wait and run it again.
- **Setting `LOG_LEVEL` on the whole account to `DEBUG`.** Every function in the account writes rows, and you pay to store them.

## Further reading

- Setting up an event table: https://docs.snowflake.com/en/developer-guide/logging-tracing/event-table-setting-up
- Setting the log level: https://docs.snowflake.com/en/developer-guide/logging-tracing/logging-log-level
- Setting the trace level: https://docs.snowflake.com/en/developer-guide/logging-tracing/tracing-trace-level
- Accessing log messages: https://docs.snowflake.com/en/developer-guide/logging-tracing/logging-accessing-messages
- Logging in Python: https://docs.snowflake.com/en/developer-guide/logging-tracing/logging-python
- Tracing in Python: https://docs.snowflake.com/en/developer-guide/logging-tracing/tracing-python
- Event table columns: https://docs.snowflake.com/en/developer-guide/logging-tracing/event-table-columns
- Getting started tutorial: https://docs.snowflake.com/en/developer-guide/logging-tracing/tutorials/logging-tracing-getting-started
- Troubleshooting: https://docs.snowflake.com/en/developer-guide/logging-tracing/logging-tracing-troubleshooting
