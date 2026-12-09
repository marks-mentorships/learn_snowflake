# Deploys with the snow CLI

Everything so far ran from Snowsight or from `snowflake-learn`. The **Snowflake CLI**, the `snow` command, does the same work from a terminal or a CI job, so a deploy becomes one line you can put in a script. Stage 14 has no exercises and no checks, and this course never calls `snow`. The commands below are read-along, and every example comes from the CLI docs.

## Run a SQL file: `snow sql -f`

```bash
snow sql -f setup/catch_up/stage12.sql
snow sql -q "SELECT 1"
```

`-f` runs the file at that path, and `-q` runs the query you give it. `snowflake-learn catch-up 12` does the same job in Python, for a whole range: it sends `stage0.sql` to `stage12.sql` to Snowflake, one file after the other.

A file can hold variables that the CLI fills in on your machine, before it sends the SQL. The default syntax is `<% name %>`, and `-D` sets the value:

```bash
snow sql -q "GRANT USAGE ON DATABASE <% database %> TO ROLE <% role %>" \
  -D "database=dev" -D "role=eng_rl"
```

The older SnowSQL form `&name` also works by default. The Jinja form `{{ name }}` is off unless you turn it on with `--enable-templating JINJA`.

## Deploy a Streamlit app: `snow streamlit deploy`

The Streamlit app from Stage 11 lives in `exercises/stage11/orders_app/`. To deploy it with the CLI, the folder needs a `snowflake.yml` that names the app:

```yaml
definition_version: 2
entities:
  orders_app:
    type: streamlit
    identifier: ORDERS_APP
    query_warehouse: LEARN_WH
    runtime_name: SYSTEM$WAREHOUSE_RUNTIME
    main_file: streamlit_app.py
    artifacts:
      - streamlit_app.py
      - environment.yml
```

Then, from that folder:

```bash
snow streamlit deploy orders_app --replace
```

The command uploads the files and creates the app in the database and schema of your connection. `--replace` is how you update an app that already exists: the docs say to re-run with it. `--prune` also removes files from the stage that are gone locally.

The `runtime_name` line matters. The course rule is that every `CREATE STREAMLIT` sets `RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'`, as the Stage 11 exercise does, because an app without it can land on the container runtime, which needs a compute pool that a trial lacks. The Snowflake CLI release notes say that since version 3.27.0, `snow streamlit deploy` copies `runtime_name` from `snowflake.yml` into the `CREATE STREAMLIT` it generates, and that the supported values are `SYSTEM$ST_CONTAINER_RUNTIME_PY3_11` and `SYSTEM$WAREHOUSE_RUNTIME`. Use CLI 3.27.0 or later. The `snowflake.yml` reference page does not list the key yet, so the release notes are the source. After a deploy, run `DESCRIBE STREAMLIT` to check the runtime.

![the snow CLI runs a SQL file, deploys the Streamlit app ORDERS_APP and deploys the dbt project LEARN_DBT in one command each, and snowflake.yml must carry runtime_name SYSTEM$WAREHOUSE_RUNTIME, which needs CLI 3.27.0 or later.](../../images/stage14/snow_cli_deploys/snow_deploys.png)

## Deploy a dbt project: `snow dbt deploy`

Stage 7 made the dbt project object `LEARN_SNOWFLAKE.WORK.LEARN_DBT` with `PUT` and `CREATE DBT PROJECT`. The CLI does it in one command:

```bash
snow dbt deploy LEARN_DBT --source exercises/stage7/learn_dbt \
  --database LEARN_SNOWFLAKE --schema WORK
```

The docs: it "uploads local files to a temporary stage and either creates a new object or replaces the existing object's live version in a single operation." The folder must hold `dbt_project.yml` and a profile file, `dbt_projects_profiles.yml` or `profiles.yml`. If both are there, Snowflake uses `dbt_projects_profiles.yml`. The course project has both files: `dbt_projects_profiles.yml`, with a `prod` target, which Snowflake uses, and `profiles.yml`, with `dev` as its default target, which it ignores.

Be careful with `--force`. The docs warn: "Don't use `--force` unless you intentionally want to recreate the dbt project object. In `snow dbt deploy`, `--force` runs `CREATE OR REPLACE DBT PROJECT`, which may remove run history." When the deploy runs in GitHub Actions the CLI records the commit and branch on its own. On other CI runners, pass `--git-commit` and `--git-branch`.

## Why a CLI at all

| | Snowsight | `snowflake-learn` | `snow` CLI |
|---|---|---|---|
| Who runs it | you, by clicking | you, from the course folder | you or a CI job |
| Repeatable | by hand | yes, for the course's files | yes, for any file or project |
| Fits a pipeline | no | no | yes |

A CI job that runs on every merge calls `snow dbt deploy` and `snow streamlit deploy --replace` with a service user, which is the pattern behind the key-pair user from Stage 7.

## Common mistakes

- **Re-running `snow streamlit deploy` without `--replace`.** The docs say an existing app is updated with `--replace`.
- **Using `--force` to "fix" a deploy.** It recreates the dbt project object and may lose its run history.
- **Putting a secret in a `-D` value.** It shows up in the shell history. The docs point to `snowflake.yml` for values you do not want on the command line.
- **Leaving `runtime_name` out of `snowflake.yml`.** The app can then land on the container runtime. Check `DESCRIBE STREAMLIT`.

## Further reading

- Executing SQL statements: https://docs.snowflake.com/en/developer-guide/snowflake-cli/sql/execute-sql
- Snowflake CLI release notes (2026), for `runtime_name`: https://docs.snowflake.com/en/release-notes/clients-drivers/snowflake-cli-2026
- Creating a Streamlit app: https://docs.snowflake.com/en/developer-guide/snowflake-cli/streamlit-apps/manage-apps/initialize-app
- snow streamlit deploy: https://docs.snowflake.com/en/developer-guide/snowflake-cli/command-reference/streamlit-commands/deploy
- snow dbt deploy: https://docs.snowflake.com/en/developer-guide/snowflake-cli/command-reference/dbt-commands/deploy
