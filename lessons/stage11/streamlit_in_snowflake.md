# Streamlit in Snowflake

A dashboard shows what you decided to show. A **Streamlit** app is Python: a script that draws a page with `st.title`, `st.metric` and `st.bar_chart`, and reruns top to bottom each time a viewer changes something. **Streamlit in Snowflake** hosts that script next to the data, so the app queries tables with no connection details and no server of yours to run. It is a `STREAMLIT` object in a schema, like a table or a function.

## Two runtimes

An app runs on one of two runtimes, chosen when it is created with `RUNTIME_NAME`:

| | Warehouse runtime | Container runtime |
|---|---|---|
| `RUNTIME_NAME` | `SYSTEM$WAREHOUSE_RUNTIME` | `SYSTEM$ST_CONTAINER_RUNTIME_PY3_11` |
| Runs on | the app's query warehouse | a compute pool (Snowpark Container Services) |
| Packages | `environment.yml`, from the Snowflake channel | `pyproject.toml` or `requirements.txt`, from PyPI |
| Streamlit version | 1.22 and later, from a limited list | 1.50 and later, any version |
| Python | 3.9, 3.10 or 3.11 | 3.11 |

The release 2026_06 behavior change bundle changed the default. Before it, a `CREATE STREAMLIT` without `RUNTIME_NAME` made a warehouse-runtime app. With the bundle enabled, the same statement makes a container-runtime app, which needs a compute pool. Both runtimes stay supported, existing apps are not touched, and Snowflake's own advice for keeping the old behavior is to set `RUNTIME_NAME` yourself. The `CREATE STREAMLIT` reference page still says the runtime defaults to the warehouse runtime, so read the bundle page for what your account does. The course never relies on the default: every `CREATE STREAMLIT` in it sets `RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'`.

Why the warehouse runtime: a container-runtime app needs a compute pool, and Snowpark Container Services, which runs compute pools, does not support trial accounts. The Stage 10 notebook has the same limit. The warehouse runtime needs only a warehouse, and `LEARN_WH` exists.

![a Streamlit app runs on the warehouse runtime (LEARN_WH, environment.yml) or the container runtime (a compute pool a trial lacks), and since the 2026_06 bundle a CREATE STREAMLIT without RUNTIME_NAME makes the container one, so the course always sets SYSTEM$WAREHOUSE_RUNTIME.](../../images/stage11/streamlit_in_snowflake/two_runtimes.png)

## The app folder

`exercises/stage11/orders_app/` holds two finished files.

`streamlit_app.py` is the main file:

```python
import streamlit as st
from snowflake.snowpark.context import get_active_session

st.title("Orders")

session = get_active_session()
orders = session.table("LEARN_SNOWFLAKE.DBT_PROD.ORDERS")

st.metric("Orders", orders.count())

by_status = orders.group_by("STATUS").count().to_pandas()
st.bar_chart(by_status, x="STATUS", y="COUNT")
```

`get_active_session()` is the same call as in the Stage 10 notebook: inside Snowflake there is already a session, so there is nothing to sign in to. The metric shows 99 and the bars are the five statuses, `completed` at 67.

`environment.yml` lists the packages:

```yaml
name: orders_app
channels:
  - snowflake
dependencies:
  - python=3.11
  - streamlit=1.50.0
  - snowflake-snowpark-python
```

Only the `snowflake` channel is allowed, and `pip` packages are not. A version is pinned with `=` (`streamlit=1.50.0`) and a range uses `*` (`pandas=2.*`). Pin Streamlit, so a new release in the channel does not change your app by surprise. A warehouse-runtime app folder never has a `pyproject.toml`: that file is for the container runtime.

## Deploying it with SQL

The exercise is `orders_app.sql`, which you write. The order matters:

```sql
CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.APPS;

PUT file://exercises/stage11/orders_app/streamlit_app.py @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage11/orders_app/environment.yml @LEARN_SNOWFLAKE.WORK.APPS/orders_app/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

CREATE STREAMLIT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_APP
  FROM '@LEARN_SNOWFLAKE.WORK.APPS/orders_app'
  MAIN_FILE = 'streamlit_app.py'
  QUERY_WAREHOUSE = LEARN_WH
  RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME';
```

- `FROM` copies the staged folder into the app **once**, when `CREATE STREAMLIT` runs. A later `PUT` changes the stage and does not change the app. For a warehouse runtime, `MAIN_FILE` is a file name, never a path.
- `QUERY_WAREHOUSE` is the warehouse the app's queries use. The app does not run without one.
- `COMPUTE_POOL` is for the container runtime only, and a warehouse-runtime app ignores it.
- The reference page lists `IF NOT EXISTS` and `FROM` in one statement and does not say more about combining them. The course uses them together so the file runs twice.
- You could also create the app from Snowsight: in **Workspaces**, add a Streamlit app, choose its runtime, and edit the files there. The exercise uses a stage so the files are the ones in your course folder.

## The live version

An app has a **live version**, the copy a viewer with only `USAGE` on the app opens. Until the app has one, only its owner can open it: the owner opening it in Snowsight adds one, and for other users Snowflake returns an error.

```sql
ALTER STREAMLIT LEARN_SNOWFLAKE.WORK.ORDERS_APP ADD LIVE VERSION FROM LAST;
```

`ADD LIVE VERSION FROM LAST` makes a live version from the last committed version. The docs do not say what it does when a live version already exists. A workspace refuses a second `ADD LIVE VERSION`, so the exercise does not find out: it reads `DESCRIBE STREAMLIT`, whose column `live_version_location_uri` holds no value until the app has a live version, and runs the `ALTER` only then. The same trick as Stage 9: `DESCRIBE`, then `RESULT_SCAN(LAST_QUERY_ID())` in an `EXECUTE IMMEDIATE` block.

```sql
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

`ALTER STREAMLIT ... ABORT` removes the live version with its uncommitted edits, and `COMMIT` saves edits made in Snowsight into a new last version. To ship new code from the stage, drop the app with `DROP STREAMLIT`, and run the file again.

## Owner's rights

By default a Streamlit app runs with **owner's rights**: every session runs with the privileges of the app owner's role, on the owner's query warehouse, not the viewer's. A viewer needs only `USAGE` on the app. This is the opposite of a dashboard, which uses the viewer's rights. `ORDERS_APP` is owned by `ACCOUNTADMIN`, so anyone who can open it would read `DBT_PROD.ORDERS` through that role. In a real account, create apps with a dedicated role that can read only what the app shows, and treat granting write access on an app as handing over its code.

## Credits

A warehouse-runtime app bills for its **code warehouse**, the warehouse that runs the app's Python. For this runtime it is the app's `QUERY_WAREHOUSE`, so for `ORDERS_APP` the code warehouse is `LEARN_WH`. Snowflake resumes it when someone visits the app, and a WebSocket connection keeps it active. The connection expires approximately 15 minutes after the viewer's last activity, which browser settings can change; mouse movement over the app counts as activity. The code warehouse is billed for the time it is active, so a tab left open and untouched keeps billing for about 15 minutes. Close the tab when you finish.

The SQL the app's code runs, such as the count of `LEARN_SNOWFLAKE.DBT_PROD.ORDERS`, runs on the same warehouse unless the app code activates a different one. The open connection keeps `LEARN_WH` running, so its `AUTO_SUSPEND = 60` does not apply until the connection expires, about 15 minutes after the last activity. The resource monitor `LEARN_MONITOR` from Stage 0 caps `LEARN_WH`, so it caps the app too. A container-runtime app is billed for the compute pool it runs on instead.

## Common mistakes

- **No `RUNTIME_NAME`.** On an account with the 2026_06 bundle, you get a container-runtime app and an error about a compute pool.
- **`AUTO_COMPRESS` left on.** The stage holds `streamlit_app.py.gz`, and there is no main file.
- **Editing the stage and expecting the app to change.** The app copied the files at creation.
- **A `pyproject.toml` in a warehouse-runtime folder.** The warehouse runtime reads `environment.yml`.
- **Running before dbt.** `DBT_PROD.ORDERS` must exist, or the app shows an error when it opens.

## Walkthrough

1. Open `exercises/stage11/orders_app.sql`. Write the four steps.
2. Press `v`. The check lists `@LEARN_SNOWFLAKE.WORK.APPS`, then reads `DESCRIBE STREAMLIT` for the main file, runtime, warehouse and live version. Run the file twice to see the guard work.
3. Optional, ungraded: in Snowsight, open **Workspaces > Streamlit** and `ORDERS_APP`. The first load starts the warehouse. Close the tab afterwards.

## Further reading

- `CREATE STREAMLIT`: https://docs.snowflake.com/en/sql-reference/sql/create-streamlit
- `ALTER STREAMLIT`: https://docs.snowflake.com/en/sql-reference/sql/alter-streamlit
- Runtime environments for Streamlit apps: https://docs.snowflake.com/en/developer-guide/streamlit/app-development/runtime-environments
- Dependency management and `environment.yml`: https://docs.snowflake.com/en/developer-guide/streamlit/app-development/dependency-management
- Create your Streamlit app: https://docs.snowflake.com/en/developer-guide/streamlit/app-development/creating-your-app
- New Streamlits default to container runtime (2026_06): https://docs.snowflake.com/en/release-notes/bcr-bundles/2026_06/bcr-2342
- Billing considerations for Streamlit in Snowflake: https://docs.snowflake.com/en/developer-guide/streamlit/object-management/billing
- Owner's rights in Streamlit in Snowflake: https://docs.snowflake.com/en/developer-guide/streamlit/owners-rights
