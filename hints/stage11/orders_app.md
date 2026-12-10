## Hint 1

Four steps after the `USE` lines, in this order:

1. `CREATE STAGE IF NOT EXISTS` for `LEARN_SNOWFLAKE.WORK.APPS`.
2. Two `PUT` statements, one per file, into the folder `orders_app/` of that stage.
3. `CREATE STREAMLIT IF NOT EXISTS` with a `FROM` clause that points at the staged folder.
4. A live version, guarded so the file can run twice.

`CREATE STREAMLIT` copies the staged folder once, so the `PUT` statements come before it. A viewer with only `USAGE` cannot open the app until it has a live version.

## Hint 2

The `PUT` form, with a stage folder as the target:

```sql
PUT file://exercises/stage11/orders_app/streamlit_app.py @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
```

`AUTO_COMPRESS = FALSE` keeps the name `streamlit_app.py`; compressed it would be `streamlit_app.py.gz`, and the app would find no main file.

The `CREATE STREAMLIT` clauses, in the order the docs list them: the name, `FROM '<stage path>'` (no trailing slash), `MAIN_FILE`, `QUERY_WAREHOUSE`, `RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'`. Leave out `COMPUTE_POOL`: a warehouse-runtime app ignores it.

The live version guard has the same shape as the Stage 9 blocks: run a `DESCRIBE`, read its result with `RESULT_SCAN(LAST_QUERY_ID())`, and run the `ALTER` only when no row has a `"live_version_location_uri"`. The column name is lowercase, so it needs double quotes.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.APPS;

PUT file://exercises/stage11/orders_app/streamlit_app.py @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage11/orders_app/environment.yml @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

CREATE STREAMLIT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_APP
  FROM '@LEARN_SNOWFLAKE.WORK.APPS/orders_app'
  MAIN_FILE = 'streamlit_app.py'
  QUERY_WAREHOUSE = LEARN_WH
  RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME';

EXECUTE IMMEDIATE $$
DECLARE
  live INTEGER;
BEGIN
  DESCRIBE STREAMLIT LEARN_SNOWFLAKE.WORK.ORDERS_APP;
  SELECT COUNT(*) INTO :live
    FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
    WHERE "live_version_location_uri" IS NOT NULL AND "live_version_location_uri" <> '';
  IF (live = 0) THEN
    ALTER STREAMLIT LEARN_SNOWFLAKE.WORK.ORDERS_APP ADD LIVE VERSION FROM LAST;
  END IF;
END;
$$;
```

To see what the stage holds:

```
LIST @LEARN_SNOWFLAKE.WORK.APPS;
```

If a `PUT` says the file does not exist, you ran from another folder. Change to the course folder and verify again.

If the check says the app has no live version, open Snowsight, go to **Workspaces > Streamlit**, and open `ORDERS_APP` with `ACCOUNTADMIN`: the owner opening an app without a live version adds one. Then verify again.

If the run fails on the `FROM` path or `RUNTIME_NAME`, check the spelling of `SYSTEM$WAREHOUSE_RUNTIME`; the course app uses the warehouse runtime.
