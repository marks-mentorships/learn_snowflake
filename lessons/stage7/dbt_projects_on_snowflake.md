# dbt Projects on Snowflake

So far dbt has run on your machine: the `dbt` in the course's Python environment signs in as `LEARN_DBT` with its key and sends SQL to Snowflake. dbt Projects on Snowflake moves dbt itself into Snowflake. You copy the project files into a Snowflake object, and Snowflake runs dbt Core next to the data, from a SQL statement or a task. Nothing to install, no key on a server, and the runs show up in Snowsight.

The project stays the same. The same `dbt_project.yml` and models build in both places; only where dbt runs, and how it signs in, change.

## Local dbt and dbt on Snowflake

| | Local dbt | dbt Projects on Snowflake |
|---|---|---|
| Where dbt runs | Your machine, from the course venv | A managed dbt runtime inside Snowflake |
| dbt version | What `uv sync` installed (1.12) | Pinned per project, `DBT_VERSION = '1.12.3'` |
| Sign-in | `profiles.yml`: account, user `LEARN_DBT`, key pair | Your session or the task owner; no account, user or key |
| Profile file | `profiles.yml` | `dbt_projects_profiles.yml` if present, else `profiles.yml` |
| Start a run | `dbt build ...` in a terminal | `EXECUTE DBT PROJECT ... ARGS = 'build ...'` |
| Scheduling | Something outside Snowflake (cron, CI, Airflow) | A Snowflake task |
| Logs and artifacts | `target/` and `logs/` on your machine | The project's run history in Snowsight, and the statement's output |

Both are useful. Local dbt is quick for editing and for CI on a laptop or a runner. The project object is the production copy: it runs on a schedule with nobody's laptop involved.

## The workspace and the project object

There are two places the files live in Snowflake:

1. **The workspace.** `LEARN_SNOWFLAKE.WORK.COURSE_WS` from Stage 0 holds files you edit. You push the project into its folder `learn_dbt/` with the same `PUT` sequence as `hello.sql`.
2. **The dbt project object.** `LEARN_SNOWFLAKE.WORK.LEARN_DBT` is a schema object with its own copy of the files. `CREATE DBT PROJECT` makes that copy; `EXECUTE DBT PROJECT` runs dbt on it. Editing the workspace afterwards does not change what the object runs until you deploy again.

In Snowsight, open **Workspaces > Workspaces**, pick `COURSE_WS` and open the `learn_dbt` folder: Snowsight recognises a dbt project and shows a dbt toolbar where you can pick a profile and run `compile`, `run` or `build` from the browser. The object is under the `WORK` schema in the object explorer, with its run history.

![PUT copies learn_dbt into the workspace COURSE_WS, DEPLOY copies it into the dbt project object WORK.LEARN_DBT, and EXECUTE DBT PROJECT runs dbt 1.12.3 inside Snowflake to build DBT_PROD, by hand or from the suspended task DBT_NIGHTLY.](../../images/stage7/dbt_projects_on_snowflake/project_object.png)

## Pushing the project

One `PUT` per local folder, into the matching workspace folder:

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage7/learn_dbt/*.yml
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage7/learn_dbt/models/staging/*
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/models/staging/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage7/learn_dbt/models/marts/*
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/models/marts/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
```

`PUT` does not walk into folders, so each folder needs its own statement. That also keeps out `target/` and `logs/`, which are what dbt wrote on your machine. The `*.yml` pattern may also match the hidden `.user.yml` that local dbt writes; uploading it does no harm.

## Creating the project object

```sql
CREATE DBT PROJECT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.LEARN_DBT
  FROM 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/learn_dbt'
  DBT_VERSION = '1.12.3'
  DEFAULT_TARGET = 'prod'
  AUTO_COMPILE = FALSE;

ALTER DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT
  DEPLOY FROM 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/learn_dbt';

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
```

- **`FROM`** must point at a folder with one `dbt_project.yml` at its top. A workspace source uses `versions/live`, the live version you are editing, so the deploy comes before the commit that ends it. A named internal stage or a Git repository stage works too.
- **`IF NOT EXISTS` then `DEPLOY`.** `CREATE DBT PROJECT IF NOT EXISTS` makes the object once. `ALTER DBT PROJECT ... DEPLOY FROM` replaces its files with the current ones on every run. `CREATE OR REPLACE DBT PROJECT` would also update the files, but it recreates the object and can lose its run history.
- **`DBT_VERSION`** pins the dbt Core version. Without it the project uses the account's `DEFAULT_DBT_VERSION`. `SELECT SYSTEM$SUPPORTED_DBT_VERSIONS();` lists what your account offers; 1.12.3 matches the 1.12 the course installs locally.
- **`DEFAULT_TARGET`** is the target used when `ARGS` has no `--target`.
- **`AUTO_COMPILE = FALSE`** makes the deploy a plain copy. By default Snowflake runs `dbt compile` during the deploy. Skipping it means a broken model fails in `EXECUTE DBT PROJECT`, after the commit, instead of stopping the file with the workspace's live version still open.

`SHOW DBT PROJECTS IN SCHEMA LEARN_SNOWFLAKE.WORK;` lists the object, with its `dbt_version` and `default_target`.

## Running it

```sql
EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'build --target prod';
```

`ARGS` is the dbt command line without `dbt` in front. The statement waits for dbt to finish. On success it returns one row whose `STDOUT` column is dbt's console output; on failure the statement fails with dbt's error. Either way the run is in the project's run history in Snowsight, with its output and artifacts such as `manifest.json`. `SELECT SYSTEM$GET_DBT_LOG('<query_id>');` returns the end of the run's `dbt.log` (1,000 lines by default).

## profiles.yml inside Snowflake

Inside Snowflake, dbt does not sign in. It runs as you, or as the task owner, with `LEARN_TRANSFORMER`'s privileges, so the `account`, `user`, `authenticator` and key in `profiles.yml` mean nothing there. Snowflake needs a profile that names `type: snowflake`, the `database`, `schema`, `role` and `warehouse`, and dbt still wants `account` and `user` keys, which can hold any string.

The course `profiles.yml` reads `env_var('SNOWFLAKE_ACCOUNT')`, which has no value inside Snowflake: environment variables there come from an `env.yml` file and must start with `DBT_`. Rather than weaken the local profile, the course project carries a second file that only Snowflake reads:

```yaml
learn_snowflake:
  target: prod
  outputs:
    prod:
      type: snowflake
      account: not-used-in-snowflake
      user: not-used-in-snowflake
      role: LEARN_TRANSFORMER
      warehouse: LEARN_WH
      database: LEARN_SNOWFLAKE
      schema: DBT_PROD
      threads: 4
```

That is `exercises/stage7/learn_dbt/dbt_projects_profiles.yml`. When both files are present, Snowflake uses `dbt_projects_profiles.yml` and ignores `profiles.yml`. Local dbt only ever reads `profiles.yml`, so your local runs still need `SNOWFLAKE_ACCOUNT` and the key, as before.

## Which role builds DBT_PROD

Every `EXECUTE DBT PROJECT` involves two roles:

- **The calling role**: your session's role, or the task owner's role when a task runs it. It needs `USAGE` on the project object and on the warehouse, and it must be able to use the profile role.
- **The profile role**: the `role` in the target, here `LEARN_TRANSFORMER`. dbt runs its SQL with this role.

A run can do only what both roles can do. You run the exercise as `ACCOUNTADMIN`, which owns the project object and inherits `LEARN_TRANSFORMER` through `LEARN_ROLE` and `SYSADMIN`, so in practice dbt has exactly `LEARN_TRANSFORMER`'s privileges: the same ones as `LEARN_DBT` on your machine. `LEARN_TRANSFORMER` creates `DBT_PROD` with its `CREATE SCHEMA` grant and owns every model in it, as it owns `DBT_DEV`.

## Scheduling with a task

A task runs one statement, and `EXECUTE DBT PROJECT` is one statement:

```sql
CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY
  WAREHOUSE = LEARN_WH
  SCHEDULE = 'USING CRON 0 6 * * * UTC'
AS
EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'build --target prod';

EXECUTE TASK LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY;
```

- **A warehouse is required.** Serverless tasks cannot run dbt projects. Give the task the warehouse of the target, so a run wakes one warehouse.
- **No user.** A task runs as a system service with the task owner's privileges. The owner is the calling role, so the two-role rule above still holds.
- **Same schema.** Keep the task next to the project object. Snowsight then lists the task as a schedule on the project's page.
- **Left suspended.** As in Stage 6, the exercise runs the task once with `EXECUTE TASK` and does not resume it. A resumed task would wake `LEARN_WH` every night of your trial.

To run dbt commands in sequence, for example `build` and then `docs generate`, make a task graph: a second task with `AFTER LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY` and its own `EXECUTE DBT PROJECT`.

### The dynamic table in a nightly build

A plain `build` does not refresh `CUSTOMER_ORDER_COUNTS_DT`. dbt compares the dynamic table's config, not its SQL, finds no change, leaves it, and the post-hook suspends it again. That is cheap, and it is what you want from a suspended table. When you change the model's query, deploy and run it once by hand with `--full-refresh`:

```sql
EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT
  ARGS = 'build --target prod --select customer_order_counts_dt --full-refresh';
```

Do not put `--full-refresh` on the nightly build: it would also rebuild `ORDERS` from scratch every night and throw away the point of an incremental model.

## Packages and network access

The course project has no `packages.yml`, so it never needs `dbt deps`. A project with packages needs them downloaded: either commit `dbt_packages/` into the files you deploy, or give the project an external access integration so Snowflake can run `dbt deps`. Trial accounts cannot use external network access, so on a trial, ship the packages with the files.

## Cost

Snowflake charges nothing extra for dbt Projects. A run uses the warehouses in the profile and in model configs, here `LEARN_WH` and `LEARN_WH_LOAD` for `CUSTOMER_ORDERS`, billed like any other query.

## Common pitfalls

- **Deploying after the commit.** The commit ends the live version you added, so deploy first, then commit.
- **"Already has a live version".** An earlier run stopped between `ADD LIVE VERSION` and `COMMIT`. Run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ABORT;` and run the file again.
- **Pushing `target/` or `logs/`.** They are local output and can be large. Push the source folders only.
- **Editing the workspace and expecting the object to change.** The object has its own copy. Run the deploy again.
- **Deleting or renaming a model locally.** `PUT` only adds and overwrites, so the old file stays in the workspace and keeps deploying. Remove it from the workspace, as below, then deploy again.
- **`env_var` without a default in the profile Snowflake reads.** dbt fails to render the profile. Use `dbt_projects_profiles.yml`, or an `env.yml` with `DBT_` variables.
- **A serverless task.** Give the task a warehouse.

To remove a file from the workspace:

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;
REMOVE 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/models/<folder>/<file>';
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
```

`REMOVE` needs a live version and publishes the removal at once; the commit ends the live version so the exercise file can add one again. You can also delete the file in Snowsight's workspace editor.

## Walkthrough

1. Open `exercises/stage7/learn_dbt/dbt_projects_profiles.yml` and compare it with `profiles.yml`.
2. Open `exercises/stage7/dbt_project_object.sql`. Push the project, create and deploy the object, commit, and run `build --target prod`. Press `v`.
3. In Snowsight, open **Workspaces > Workspaces > COURSE_WS > learn_dbt**, then open `LEARN_DBT` in the object explorer and look at its run history.
4. Run `SHOW OBJECTS IN SCHEMA LEARN_SNOWFLAKE.DBT_PROD;` and read the `owner` column.
5. Open `exercises/stage7/schedule_dbt.sql`. Create the task, run it once, press `v`. The checker waits for the run to finish.

## Further reading

- dbt Projects on Snowflake: https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake
- `CREATE DBT PROJECT`: https://docs.snowflake.com/en/sql-reference/sql/create-dbt-project
- `ALTER DBT PROJECT`: https://docs.snowflake.com/en/sql-reference/sql/alter-dbt-project
- `EXECUTE DBT PROJECT`: https://docs.snowflake.com/en/sql-reference/sql/execute-dbt-project
- `SHOW DBT PROJECTS`: https://docs.snowflake.com/en/sql-reference/sql/show-dbt-projects
- Deploying from a workspace, a stage or Git: https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake-deploy
- Workspace files in SQL (`PUT`, `REMOVE`, `COMMIT`): https://docs.snowflake.com/en/user-guide/ui-snowsight/workspaces-sql
- `SYSTEM$GET_DBT_LOG`: https://docs.snowflake.com/en/sql-reference/functions/system_get_dbt_log
- Roles for deploy and execution: https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake-access-control
- The two-role model and warehouse alignment: https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake-best-practices
- Scheduling with tasks: https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake-schedule-project-execution
- `dbt_projects_profiles.yml` for local and Snowflake runs side by side: https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake-migrate-from-dbt-core
- Supported dbt versions: https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake-dbt-core-versions
- Limitations (profile fields, serverless tasks): https://docs.snowflake.com/en/user-guide/data-engineering/dbt-projects-on-snowflake-limitations
- Trial account limitations: https://docs.snowflake.com/en/user-guide/admin-trial-account
