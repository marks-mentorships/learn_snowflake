# Code bundles: run Python from a bundle

A **code bundle** packages code that is not SQL, such as Python, Java or Scala, as one object in a schema. You run it with `EXECUTE CODE BUNDLE`, and it runs on a warehouse or on a compute pool. It is a way to ship a small program and run it on Snowflake without a stored procedure or a container of your own.

In Snowsight the page is **Transformation > Code bundles**. The feature has been generally available since 2026-11-19. The docs list no trial limit.

## A bundle is Python, not SQL

For a custom bundle on a warehouse, the entrypoint is a Python file or a Python function. The docs do not document a `.sql` entrypoint. So the SQL you write is the packaging and the call, and the work is in Python.

The source of a bundle is a **directory** with a spec file named `code_bundle.yml` at its root. The course bundle has two files:

```
exercises/stage17/order_report/
  code_bundle.yml
  main.py
```

The smallest spec for Python on a warehouse:

```yaml
bundle:
  type: custom
  compute_type: warehouse
  language: python
  compute_options:
    runtime_version: '3.11'
```

The entrypoint `main.py:run` is a function. Snowflake injects a Snowpark session when the code runs, so the code does not log in:

```python
from snowflake.snowpark.context import get_active_session

def run() -> str:
    session = get_active_session()
    ...
    return "99 orders"
```

## Create it from a stage

```sql
CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.BUNDLES;
PUT file://exercises/stage17/order_report/main.py @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage17/order_report/code_bundle.yml @LEARN_SNOWFLAKE.WORK.BUNDLES/order_report/ AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

CREATE OR REPLACE CODE BUNDLE LEARN_SNOWFLAKE.WORK.ORDER_REPORT
  FROM '@LEARN_SNOWFLAKE.WORK.BUNDLES/order_report';
```

The `FROM` clause takes a stage path (an internal or temporary stage, not an external one) or a workspace path such as `'snow://workspace/"USER$"."PUBLIC"."my_private_workspace"/versions/live'`. The docs show whole workspaces as the workspace source and ask for a directory, so the course uses the stage form.

`CREATE CODE BUNDLE` also takes `IF NOT EXISTS` and `COMMENT`. A bundle is a snapshot: it keeps the files it was created from. If you fix `main.py` and `PUT` it again, the bundle still holds the old file. The exercise therefore uses `CREATE OR REPLACE`, so a re-run picks up your fix. `CREATE OR REPLACE` drops the grants on the bundle, and `COPY GRANTS` is not supported. The course grants nothing on the bundle, so nothing is lost. The catch-up file, which must not replace anything, uses `IF NOT EXISTS`.

![the folder order_report with code_bundle.yml and main.py is uploaded with PUT to the stage BUNDLES, CREATE CODE BUNDLE snapshots it as ORDER_REPORT, and EXECUTE CODE BUNDLE with ENTRYPOINT main.py:run returns a RETURN_VALUE and fills ORDER_REPORT_RESULT with 5 rows.](../../images/stage17/code_bundles/bundle_flow.png)

## Run it

```sql
EXECUTE CODE BUNDLE LEARN_SNOWFLAKE.WORK.ORDER_REPORT ENTRYPOINT = 'main.py:run';
```

The run is synchronous. It needs a current warehouse, and a role with `USAGE` on that warehouse. Other options: `ARGUMENTS = (...)`, `EXECUTION_NAME = '...'`, `WITH SPECIFICATION $$ yaml $$` and `INTO :var`. The docs say a bundle cannot run from a notebook cell.

### What comes back: RETURN_VALUE

On 2026-11-19 the output changed. The statement now returns one row with one VARCHAR column, `RETURN_VALUE`. Before the change it returned a `status` and a `result` message, so code that read those columns breaks. The new value follows the entrypoint:

| Entrypoint | `RETURN_VALUE` |
|---|---|
| `main.py:run`, returns a string | The string as it is |
| `main.py:run`, returns anything else | JSON text |
| `main.py` (a script, no `:run`) | `NULL` |
| A run that fails | An error, and no row |

On a warehouse, the return-value limits of stored procedures apply. The exercise returns a string such as `99 orders`, and checks that the result has a `RETURN_VALUE` column. It also checks the table the code wrote.

## Look at what exists

```sql
SHOW CODE BUNDLES IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The columns are `created_on`, `name`, `database_name`, `schema_name`, `owner` and `comment`. The page for SHOW CODE BUNDLES documents no `LIKE` filter. So the exercise reads the result with `RESULT_SCAN` and filters on `"name"` itself. The table function `CODE_BUNDLE_HISTORY` (arguments `BUNDLE_NAME` and `RESULT_LIMIT`) lists past runs, and **Monitoring > Spark** lists runs of `EXECUTE CODE BUNDLE` on its Batch Jobs tab (last lesson).

## Privileges

The course runs as `ACCOUNTADMIN`, which owns the `WORK` schema. A role of your own needs, from the docs:

```sql
GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE <role>;
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
GRANT CREATE CODE BUNDLE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
GRANT USAGE ON WAREHOUSE LEARN_WH TO ROLE <role>;
GRANT USAGE ON CODE BUNDLE LEARN_SNOWFLAKE.WORK.ORDER_REPORT TO ROLE <role>;
```

`MONITOR` on a bundle lets a role read its history. The code-bundle pages list `CREATE CODE BUNDLE` as a schema privilege. The GRANT reference page did not list it when this lesson was checked, so if a grant fails with an unknown privilege, read the error and the current docs. These statements are examples to read: the course adds no grants.

## The exercise

Open `exercises/stage17/order_report/main.py` and `code_bundle.yml`. Each has one gap with a `TODO`. Fix both. Then open `exercises/stage17/code_bundle.sql`: create the stage, `PUT` the two files, create the bundle and run it, with `EXECUTE CODE BUNDLE` as the last statement. Press `v`: the run returns `RETURN_VALUE`, `ORDER_REPORT` is in `SHOW CODE BUNDLES`, and `ORDER_REPORT_RESULT` has 5 rows, one per order status.

`catch-up 17` builds the result table with SQL and creates the bundle from finished copies of the two files. It does not run the bundle.

## Common mistakes

- **Reading `status` and `result`.** The output is `RETURN_VALUE` since 2026-11-19.
- **Running `main.py` as a script.** Without `:run` the file runs but returns `NULL`. Use `ENTRYPOINT = 'main.py:run'`.
- **Fixing a file and not replacing the bundle.** The bundle keeps its snapshot. Run the whole SQL file again: it does `PUT` and `CREATE OR REPLACE`.
- **Compressing the upload.** Without `AUTO_COMPRESS = FALSE` the stage holds `main.py.gz`, and the bundle finds no entrypoint.
- **A spec file in a sub-folder.** `code_bundle.yml` must be at the root of the directory you create the bundle from.

## Further reading

- Code bundles: https://docs.snowflake.com/en/developer-guide/code-bundles/code-bundles
- CREATE CODE BUNDLE: https://docs.snowflake.com/en/sql-reference/sql/create-code-bundle
- EXECUTE CODE BUNDLE: https://docs.snowflake.com/en/sql-reference/sql/execute-code-bundle
- SHOW CODE BUNDLES: https://docs.snowflake.com/en/sql-reference/sql/show-code-bundles
- The 2026-11-19 RETURN_VALUE change: https://docs.snowflake.com/en/release-notes/bcr-bundles/un-bundled/bcr-code-bundles-return-value
- Spark Monitoring UI: https://docs.snowflake.com/en/developer-guide/snowpark-connect/spark-monitoring-ui
