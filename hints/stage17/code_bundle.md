## Hint 1

Fix the two files first, then write the SQL.

- `exercises/stage17/order_report/main.py`: `run()` already reads `RAW_ORDERS` and counts the orders per status into `by_status`. It stops at a `raise`. Save `by_status` as `LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT` with `save_as_table(..., mode="overwrite")` and delete the `raise` line.
- `exercises/stage17/order_report/code_bundle.yml`: `compute_type` is empty. The docs value for a bundle that runs on a warehouse is `warehouse`.

The SQL file has four steps after the `USE` lines: create the stage `BUNDLES`, `PUT` both files into its folder `order_report/`, create the bundle from that folder, and run it. The bundle keeps a snapshot of the staged files, so the `PUT` statements come before `CREATE`.

## Hint 2

The `PUT` form, with a stage folder as the target:

```sql
PUT file://exercises/stage17/order_report/main.py @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
```

`AUTO_COMPRESS = FALSE` keeps the name `main.py`; compressed it would be `main.py.gz`, and the bundle would find no entrypoint.

`CREATE OR REPLACE CODE BUNDLE <name> FROM '<stage path>'`: the path has no trailing slash and points at the folder that holds `code_bundle.yml`. `EXECUTE CODE BUNDLE <name> ENTRYPOINT = 'main.py:run'` runs the function `run` in `main.py` on the current warehouse. Without `:run` the file runs as a script and `RETURN_VALUE` is `NULL`.

## Hint 3

`order_report/main.py`, the full file:

```python
from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import count


def run() -> str:
    session = get_active_session()
    orders = session.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")
    total = orders.count()
    by_status = orders.group_by("STATUS").agg(count("*").alias("ORDERS"))
    by_status.write.save_as_table("LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT", mode="overwrite")
    return f"{total} orders"
```

`order_report/code_bundle.yml`, the full file:

```yaml
bundle:
  type: custom
  compute_type: warehouse
  language: python
  compute_options:
    runtime_version: '3.11'
```

`code_bundle.sql`, after the `USE` lines:

```sql
CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.BUNDLES;

PUT file://exercises/stage17/order_report/main.py @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage17/order_report/code_bundle.yml @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

CREATE OR REPLACE CODE BUNDLE LEARN_SNOWFLAKE.WORK.ORDER_REPORT FROM '@LEARN_SNOWFLAKE.WORK.BUNDLES/order_report';

EXECUTE CODE BUNDLE LEARN_SNOWFLAKE.WORK.ORDER_REPORT ENTRYPOINT = 'main.py:run';
```

To see what you made:

```
LIST @LEARN_SNOWFLAKE.WORK.BUNDLES;
SHOW CODE BUNDLES IN SCHEMA LEARN_SNOWFLAKE.WORK;
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT;
```

The `RETURN_VALUE` of the run should read `99 orders`.

If a `PUT` says the file does not exist, you ran from another folder. Change to the course folder and verify again. If the run fails with `NotImplementedError`, the `raise` line is still in `main.py`: fix it, then run the whole SQL file again. Running the file again re-uploads the file and replaces the bundle, so the fix takes effect. If the create fails on `compute_type`, check the YAML file. If the grant on `CREATE CODE BUNDLE` is named in an error, you are not running as `ACCOUNTADMIN`: the file starts with `USE ROLE ACCOUNTADMIN`, so run the whole file, not one statement.
