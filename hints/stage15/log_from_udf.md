## Hint 1

Five steps after the `USE` lines:

1. A `CREATE OR REPLACE FUNCTION` with a Python handler between `$$` and `$$`.
2. In the handler: get a logger, log one line, add one trace event, return the size.
3. Two `ALTER FUNCTION` statements, one for `LOG_LEVEL` and one for `TRACE_LEVEL`.
4. A `SELECT` that calls the function on five payments.
5. A `SELECT` on `SNOWFLAKE.TELEMETRY.EVENTS`.

`LOG_LEVEL` is `OFF` until you set it, so with no `ALTER` the function logs nothing. `INFO` stores `INFO` and everything above it. `TRACE_LEVEL = ON_EVENT` stores only the trace events your own code adds.

## Hint 2

The shape of the handler:

```python
import logging
from snowflake import telemetry

logger = logging.getLogger("order_logger")

def size(amount):
    telemetry.add_event("sized_order", {"amount": str(amount)})
    logger.info(f"sizing amount {amount}")
    return 'large' if amount >= 3000 else 'small'
```

The logger name `order_logger` is stored in the event table column `SCOPE`, so you can find your rows by it. Event attributes are text, so convert the amount with `str`.

`ALTER FUNCTION` needs the argument types: `ALTER FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(NUMBER) SET LOG_LEVEL = INFO;`. Put both `ALTER` statements after the `CREATE`, because a replaced function can lose its levels.

To read the log rows, filter `RECORD_TYPE = 'LOG'` and `SCOPE['name'] = 'order_logger'`. The message is in `VALUE`. The column `TIMESTAMP` is in UTC, so a time filter uses `SYSDATE()`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(amount NUMBER)
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  HANDLER = 'size'
AS $$
import logging
from snowflake import telemetry

logger = logging.getLogger("order_logger")

def size(amount):
    telemetry.add_event("sized_order", {"amount": str(amount)})
    logger.info(f"sizing amount {amount}")
    return 'large' if amount >= 3000 else 'small'
$$;

ALTER FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(NUMBER) SET LOG_LEVEL = INFO;
ALTER FUNCTION LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(NUMBER) SET TRACE_LEVEL = ON_EVENT;

SELECT LEARN_SNOWFLAKE.WORK.LOG_ORDER_SIZE(AMOUNT) AS PAYMENT_SIZE
FROM LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS
LIMIT 5;

SELECT TIMESTAMP, VALUE AS MESSAGE, RECORD['severity_text'] AS SEVERITY
FROM SNOWFLAKE.TELEMETRY.EVENTS
WHERE RECORD_TYPE = 'LOG'
  AND SCOPE['name'] = 'order_logger'
  AND TIMESTAMP > DATEADD('hour', -1, SYSDATE())
ORDER BY TIMESTAMP DESC;
```

The last `SELECT` can return no rows right after the call. Snowflake writes the rows to the event table a few seconds later, and the docs give no upper limit for logs. Wait a minute and run it again. The check waits up to 90 seconds on its own. If you press v and it fails, wait and press v again.

To see the trace events instead, filter `RECORD_TYPE = 'SPAN_EVENT'` and add `RESOURCE_ATTRIBUTES['snow.executable.name'] LIKE 'LOG_ORDER_SIZE%'`.

If the `ALTER` says you lack the privilege to modify the log level, the docs list `MODIFY LOG LEVEL` and `MODIFY TRACE LEVEL` on the account, plus `MODIFY` on the function. Run the file as `ACCOUNTADMIN`. If the event table is not readable, the view `SNOWFLAKE.TELEMETRY.EVENTS_VIEW` has the same columns. If Snowflake says the handler is not found, `HANDLER` must match the Python function name exactly: `size`.
