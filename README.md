# Learn Snowflake

An interactive, rustlings-style CLI for learning Snowflake. You write SQL exercises, and the checker reads your own Snowflake trial account to confirm each one.

## Before you start

The course runs against a real Snowflake account, not a local copy. You sign up for a free trial in Stage 0. You should already be comfortable with:

- **SQL.** `SELECT`, `JOIN`, `GROUP BY` and CTEs. The course teaches Snowflake, not SQL basics.
- **A terminal.** You run one command to start the course, and a few more to set up the connection.

Sign-up choices that matter:

- Choose **Enterprise** edition. Multi-cluster warehouses (Stage 1), masking policies, row access policies, tag-based masking, classification and access history (Stage 8), and search optimization and query acceleration (Stage 9) need it. Data metric functions need Enterprise too, but trial accounts do not support them at all, so Stage 8 explains them without an exercise.
- Choose **AWS** as the cloud. The course is written and tested on AWS. Pick the region closest to you.
- You cannot change the edition or the cloud later.
- Add a credit card before you reach Stage 13 (Cortex AI). AI features on a trial need a card on file. Adding a card does not charge it by itself. Your trial credits are used first.
- The Stage 16 ML functions, Model Registry and Experiments are not AI features, and the docs list no card requirement for them. They have not been tried on a trial yet. If a Stage 16 statement fails with a message about a card or about disabled features, add a card and press `v` again.

## Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Python 3.11 or later
- A Snowflake trial account (Enterprise, AWS)
- [VSCode](https://code.visualstudio.com/) (recommended editor)

## Setup

**1. Clone the repo and open the course folder:**

```bash
git clone https://github.com/marks-mentorships/learn_snowflake.git
cd learn_snowflake
code .
```

**2. Install the course:**

```bash
uv sync
```

This installs the shared course engine [learn_engine](https://github.com/marks-mentorships/learn_engine) from GitHub, the Snowflake Python connector, the `snowflake-learn` command, and `dbt-core` and `dbt-snowflake` 1.12 for Stage 7. `uv run dbt --version` shows the exact patch release. dbt Projects on Snowflake runs dbt Core 1.12.3, so your local patch release may differ from it; models that build locally build there too. dbt may print a banner about dbt v2 when it starts; the course uses dbt Core 1.12 and you can ignore it.

Snowpark is not part of this install. Every current Snowpark release needs version 4 of the Snowflake Python connector, and the course pins version 5. Step 6 explains how the one Snowpark exercise gets its own environment.

**3. Write the connection file.**

Create `~/.snowflake/connections.toml` with a block named `learn`:

```toml
[learn]
account = "myorg-myaccount"
user = "YOUR_USER_NAME"
password = "YOUR_PASSWORD"
authenticator = "username_password_mfa"
warehouse = "COMPUTE_WH"
```

Then make the file private:

```bash
chmod 600 ~/.snowflake/connections.toml
```

The file lives in your home folder. Never copy it into the course folder and never commit it. The lesson "Sign up and connect" explains each line, how to find your account identifier, and how to turn on MFA token caching.

To use a different connection name, set `SNOWFLAKE_CONNECTION=othername`. The default is `learn`.

**4. Add the service user connection (Stage 2).**

The lesson "Service users and key pairs" creates the service user `LEARN_SVC`, which signs in with a key pair instead of a password. After that exercise passes, add a second block to `~/.snowflake/connections.toml`, under your `[learn]` block:

```toml
[learn_svc]
account = "myorg-myaccount"
user = "LEARN_SVC"
authenticator = "SNOWFLAKE_JWT"
private_key_file = "/Users/YOUR_NAME/.snowflake/keys/learn_svc.p8"
role = "LEARN_READER"
warehouse = "LEARN_WH"
```

Use the same `account` as `[learn]` and the full path to your key. The private key (`*.p8`) lives in `~/.snowflake/keys/`, never in the course folder or the repo. The course `.gitignore` ignores `*.p8` as a backstop. `snowflake-learn` keeps using `[learn]` for its checks.

**5. Set up dbt (Stage 7).**

Stage 7 runs dbt as the service user `LEARN_DBT`, which signs in with its own key pair, like `LEARN_SVC` in Stage 2. Make the key before the exercise "Create the dbt role and service user":

```bash
mkdir -p ~/.snowflake/keys && chmod 700 ~/.snowflake/keys
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out ~/.snowflake/keys/learn_dbt.p8 -nocrypt
chmod 600 ~/.snowflake/keys/learn_dbt.p8
openssl rsa -in ~/.snowflake/keys/learn_dbt.p8 -pubout | grep -v -- '-----' | tr -d '\n'
```

The last command prints the public key on one line. Paste it into the exercise's `ALTER USER LEARN_DBT SET RSA_PUBLIC_KEY = '...'`. The private key stays in `~/.snowflake/keys/`.

The dbt profile, `exercises/stage7/learn_dbt/profiles.yml`, holds no secrets. It reads your account identifier from the `SNOWFLAKE_ACCOUNT` environment variable. Use the `account` from your `[learn]` block. To look it up, open the account menu at the bottom left of Snowsight and choose **Account details**, or run `SELECT CURRENT_ORGANIZATION_NAME() || '-' || CURRENT_ACCOUNT_NAME();`. Before you start `snowflake-learn` for Stage 7, run this in the same terminal:

```bash
export SNOWFLAKE_ACCOUNT=myorg-myaccount
```

The checker passes that terminal's environment to dbt. The profile reads the key from `~/.snowflake/keys/learn_dbt.p8`. If you keep it somewhere else, also set `LEARN_DBT_KEY` to the full path (dbt does not expand `~`).

You need no extra setup for dbt Projects on Snowflake. dbt runs inside Snowflake as you, or as the task owner, with `LEARN_TRANSFORMER`'s privileges, so it needs no account, user or key. It reads `exercises/stage7/learn_dbt/dbt_projects_profiles.yml`, which Snowflake uses in place of `profiles.yml`. Local dbt never reads that file.

**6. Snowpark (Stage 10).**

The exercise "Run Snowpark from your laptop" is a Python script, `exercises/stage10/customer_ltv.py`, that lists its own dependencies at the top in a `# /// script` block (inline script metadata). Run it from the course folder with:

```bash
uv run --script exercises/stage10/customer_ltv.py
```

`uv` builds a separate environment for the script, with Snowpark and connector 4.x, and ignores the course's `pyproject.toml`. The first run downloads Snowpark and its dependencies into uv's cache, so it needs the network and takes a little longer; later runs reuse the cache. `uv run python exercises/stage10/customer_ltv.py` uses the course environment instead and fails with `ModuleNotFoundError: snowflake.snowpark`. The script signs in with your `[learn]` block, so you change nothing in `connections.toml`. Because connector 4 caches the MFA token separately from connector 5, expect one extra MFA approval on the first run.

**7. Isolated scripts (Stages 16 and 17).**

Two more exercises are Python scripts that run in their own uv environment, the same way as Stage 10, because their packages need connector 4 and the course pins connector 5:

```bash
uv run --script exercises/stage16/register_model.py        # snowflake-ml-python, scikit-learn, pandas
uv run --script exercises/stage17/spark_on_snowflake.py    # snowpark-connect, pyspark
```

`register_model` needs Python 3.11 or 3.12. `snowpark-connect` supports Python 3.10 to 3.12 only, so the script asks for 3.11 to 3.12, and uv downloads a matching Python if you have none. Always start them with `uv run --script`, never `python`. The first run of each downloads its packages, and the Spark one also a JDK (about 80 packages in all), so it needs the network and takes minutes. Run `spark_on_snowflake.py` by hand once before you press `v`, because the check gives up after 5 minutes. Both scripts sign in with your `[learn]` block, and each adds an extra MFA approval on the first run.

## Running

```bash
uv run snowflake-learn
```

The checker connects to your account with the `learn` connection. Progress is saved to `progress.txt` in the course folder.

## Interactive session

Inside the session, you use single-key commands.

**Lessons:**

| Key | Action |
| --- | --- |
| `l` | Open the lesson in your browser |
| `n` | Go to the next item |
| `p` | Go back to the previous item |
| `c` | Open the full curriculum in your browser |
| `r` | Reset progress only (start again from item 1) |
| `q` | Quit |

**Exercises:**

| Key | Action |
| --- | --- |
| `l` | Open the lesson for this exercise |
| `v` | Verify your solution against your account |
| `h` | Show hints |
| `n` | Go to the next item (the exercise must pass first) |
| `s` | Skip this exercise if you already know it. `list` marks it skipped until it passes |
| `p` | Go back to the previous item |
| `c` | Open the full curriculum in your browser |
| `x` | Restore the exercise file to its starting scaffold |
| `r` | Reset progress only (start again from item 1) |
| `q` | Quit |

## CLI commands

```bash
uv run snowflake-learn                 # start the interactive session
uv run snowflake-learn --go 5          # jump to an item by position or id, then start
uv run snowflake-learn list            # list every item and its status
uv run snowflake-learn curriculum      # open the full curriculum in your browser
uv run snowflake-learn quiz            # run the quiz for every stage
uv run snowflake-learn reset-progress  # reset progress only
uv run snowflake-learn reset           # reset progress and restore every exercise file,
                                       # then offer to drop LEARN_SNOWFLAKE, the LEARN_SVC
                                       # and LEARN_DBT users, the LEARN_READER and
                                       # LEARN_TRANSFORMER roles, LEARN_WH and
                                       # LEARN_WH_LOAD in your account
uv run snowflake-learn catch-up N      # run every stage file from 0 to N to rebuild
                                       # the course objects up to the end of stage N
uv run snowflake-learn doctor          # check that Python and uv are ready
uv run snowflake-learn certificate     # make your certificate once every exercise passes
                                       # (--preview shows it earlier)
uv run snowflake-learn lint            # check the course files for mistakes (for authors)
```

`reset` asks two questions. The first is whether to reset the course: your progress and your work in the exercise files are lost. If you answer no, nothing changes. The second is whether to drop the course objects in Snowflake. `reset --yes` answers yes to both, so it also drops the objects in your account without asking.

The quiz shows its options in a shuffled order. `curriculum` and `certificate` write `curriculum.html` and `certificate.html` in the course folder. Git ignores both.

`catch-up` is for a new account. If your trial ends, sign up again with a different email, update `connections.toml`, and run `catch-up` with the last stage you finished. `catch-up N` runs `setup/catch_up/stage0.sql` up to `stageN.sql`, in order, from the course folder so the `PUT` paths in Stages 3, 4, 10 and 11 resolve. If one file fails, it prints the error and keeps going with the next file, then exits with an error at the end. It is safe to run twice. Your progress file stays on your machine, so you continue where you were.

On a new account, `catch-up 2` creates `LEARN_SVC` without a public key. Set the key with the `ALTER USER` from the lesson "Service users and key pairs" before you use `[learn_svc]`.

`catch-up 7` creates the role `LEARN_TRANSFORMER` and the service user `LEARN_DBT`, also without a public key. It runs no dbt, so it builds no dbt schemas, no dbt project object and no `DBT_NIGHTLY` task. Run the exercise "Create the dbt role and service user" (`dbt_user`) again to set the key, then rebuild the dbt schemas from the course folder:

```bash
export SNOWFLAKE_ACCOUNT=myorg-myaccount
uv run dbt build --project-dir exercises/stage7/learn_dbt --profiles-dir exercises/stage7/learn_dbt
```

That rebuilds `DBT_DEV`. Run "Run dbt against a cloned CI schema" again for `DBT_CI`, and the two dbt Projects on Snowflake exercises again for `DBT_PROD`, the project object and the task.

`catch-up 8` rebuilds the Stage 8 tables, policies and tag, and runs `SYSTEM$CLASSIFY`. `catch-up 9` reads `SNOWFLAKE_SAMPLE_DATA`, so create that database first if your account lacks it (the lesson "Reading a query profile" shows how). It copies `ORDERS_SAMPLE`, sets the clustering key with Automatic Clustering suspended, and adds search optimization, whose first build bills serverless credits once. `catch-up 10` creates `ORDER_SIZE` and `BUILD_PAYMENT_TOTALS`, calls the procedure, and builds `CUSTOMER_LTV` (62 rows) with plain SQL, so it needs neither uv nor Snowpark. It then pushes `explore_orders.ipynb` to `COURSE_WS`, last, so a workspace error cannot block the rest. If it stops between `ADD LIVE VERSION` and `COMMIT`, run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` once, then run `catch-up 10` again. Nothing in the catch-up files runs the notebook.

`catch-up 11` creates the stage `APPS`, uploads the Streamlit files and creates `ORDERS_APP` on the warehouse runtime, adds its live version only if it has none, and pushes the solved dashboard from `setup/catch_up/files/orders.dash` (not your exercise file) to `COURSE_WS` as `dashboards/orders.dash`, last. It builds no dbt schemas, so the app and the dashboard show errors until `DBT_PROD` exists: after `catch-up 7`, run the two dbt Projects on Snowflake exercises again first, as above. If it stops between `ADD LIVE VERSION` and `COMMIT`, run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` and run it again. `catch-up 12` creates the Iceberg table `ORDERS_ICEBERG` on Snowflake storage and copies `RAW_ORDERS` into it only while it is empty, so a second run keeps 99 rows; it only reads `RAW`. Stages 13 and 14 create nothing, so `catch-up 13` and `catch-up 14` add only a `SELECT 1` after `catch-up 12`.

`catch-up 15` creates `ALERT_LOG`, the alert `ORDERS_ALERT` and the function `LOG_ORDER_SIZE` with its log and trace levels, each only if missing. The alert stays suspended and is never executed, and the function is never called, so the event table gets no rows. `catch-up 16` replaces the three order-total views, then trains the forecast model `ORDERS_FORECAST` and the anomaly model `ORDERS_ANOMALY` on `LEARN_WH` and saves `ORDERS_FORECAST_RESULT` (14 rows) and `ORDER_ANOMALIES`. Training takes a few minutes in all, and a second run trains nothing. It reads `SNOWFLAKE_SAMPLE_DATA`, so create that database first if your account lacks it. It cannot run Python, so run `register_model.py` again to get `ORDER_MODEL` and `ORDER_EXPERIMENT` back. `catch-up 17` builds `ORDERS_BY_STATUS` and `ORDER_REPORT_RESULT` (5 rows each, 99 orders in all) with SQL, `PUT`s the two finished bundle files into the stage `BUNDLES` and creates the code bundle `ORDER_REPORT` if it is missing, without running it. Run it from the course folder so the `PUT` paths resolve. It cannot run Spark, so use `uv run --script exercises/stage17/spark_on_snowflake.py` to run that exercise again. Postgres, ingestion and apps and containers are lessons only and create nothing.

## How exercises work

Each item is a lesson or an exercise. For a lesson, press `l` to read it, then `n` to move on. For an exercise, read the lesson, then edit the SQL file the CLI points you at, such as `exercises/stage0/course_setup.sql`. Press `v`. The checker runs your file against your account, then reads the objects it made and compares each setting. Fix any failure and press `v` again. Press `n` once every check passes.

The course keeps what it creates in a few named objects: database `LEARN_SNOWFLAKE` with schema `WORK`, warehouses `LEARN_WH` and `LEARN_WH_LOAD`, role `LEARN_ROLE`, resource monitor `LEARN_MONITOR`, and the shared workspace `LEARN_SNOWFLAKE.WORK.COURSE_WS`. Stage 2 adds the read-only role `LEARN_READER`, the service user `LEARN_SVC` and the schema `LEARN_SNOWFLAKE.RAW`. Stage 3 adds the file format `CSV_FMT`, the stage `LANDING` and the tables `RAW_CUSTOMERS` (100 rows), `RAW_ORDERS` (99) and `RAW_PAYMENTS` (113) in `RAW`. Stage 4 adds `RAW.ORDER_EVENTS` (117 events in one `VARIANT` column) and the view `WORK.LATEST_ORDER_STATUS`. Stage 5 adds `WORK.ORDERS_TT` (95 rows), `WORK.ORDERS_RESTORED` (99, retention 7 days), the transient table `WORK.SCRATCH` and the schema `RAW_DEV`, a clone of `RAW` with 89 orders. Stage 6 adds `ORDERS_SRC`, the stream `ORDERS_STREAM`, `ORDERS_CURRENT`, the tasks `APPLY_ORDERS`, `GRAPH_ROOT` and `GRAPH_CHILD`, and the dynamic tables `CUSTOMER_ORDER_COUNTS` (62 rows) and `CUSTOMER_SCD2` (8 rows, 5 current) in `WORK`. Stage 7 adds the role `LEARN_TRANSFORMER`, the service user `LEARN_DBT`, the dbt schemas `DBT_DEV`, `DBT_CI` and `DBT_PROD`, the dbt project object `WORK.LEARN_DBT` and the task `WORK.DBT_NIGHTLY`. Stage 8 adds `CUSTOMERS_PII` (100 rows), `ORDERS_GOV` (99) and the mapping table `STATUS_ACCESS` in `WORK`, the masking policies `EMAIL_MASK` and `PII_TAG_MASK`, the row access policy `ORDERS_BY_STATUS` and the tag `PII`, and gives `LEARN_READER` `USAGE` on `WORK` and `SELECT` on those two tables. Stage 9 copies the TPC-H orders from `SNOWFLAKE_SAMPLE_DATA` into `WORK.ORDERS_SAMPLE` (1,500,000 rows), clusters it by `O_ORDERDATE` with Automatic Clustering suspended, and adds search optimization on `O_CUSTKEY`; query acceleration is only estimated. Stage 10 adds the Python function `WORK.ORDER_SIZE`, the Python procedure `WORK.BUILD_PAYMENT_TOTALS` and the tables `WORK.PAYMENT_TOTALS` (4 rows) and `WORK.CUSTOMER_LTV` (62 rows), and puts `notebooks/explore_orders.ipynb` in `COURSE_WS`. Its Snowpark script runs in its own environment with `uv run --script exercises/stage10/customer_ltv.py`, because Snowpark needs connector 4 and the course uses connector 5. Stage 11 adds the internal stage `WORK.APPS`, the Streamlit app `WORK.ORDERS_APP` and `dashboards/orders.dash` in `COURSE_WS`. Stage 12 adds the Iceberg table `WORK.ORDERS_ICEBERG` (99 rows). Stages 13 and 14 add nothing. Stage 15 adds `WORK.ALERT_LOG`, the alert `WORK.ORDERS_ALERT` (left suspended) and the Python function `WORK.LOG_ORDER_SIZE`, which has `LOG_LEVEL = INFO` and `TRACE_LEVEL = ON_EVENT`. Stage 16 adds the views `WORK.DAILY_ORDER_TOTALS`, `WORK.ORDER_TOTALS_TRAIN` and `WORK.ORDER_TOTALS_TEST`, the forecast model `WORK.ORDERS_FORECAST` with `WORK.ORDERS_FORECAST_RESULT` (14 rows), the anomaly model `WORK.ORDERS_ANOMALY` with `WORK.ORDER_ANOMALIES`, and, from the Python script, the model `WORK.ORDER_MODEL` and the experiment `WORK.ORDER_EXPERIMENT`. Stage 17 adds the stage `WORK.BUNDLES`, the code bundle `WORK.ORDER_REPORT` and the tables `WORK.ORDER_REPORT_RESULT` and `WORK.ORDERS_BY_STATUS` (5 rows each, written by the Spark script). The Stage 15 to 17 SQL exercises and `register_model.py` run as `ACCOUNTADMIN`. The Spark script `spark_on_snowflake.py` uses the default role and warehouse of your `learn` connection. The database drop in `reset` removes all of these, and no stage after 8 adds a user, a role or a grant to `LEARN_READER`.

### Checks that run dbt

Seven Stage 7 exercises run dbt when you press `v`:

- **On your machine**: "Declare the sources and build staging", "A permanent table on its own warehouse", "A dynamic table built by dbt" and "Run dbt against a cloned CI schema" each run one `dbt build`, and "An incremental model with merge" runs two. A `dbt build` here takes roughly 20 to 60 seconds: dbt starts, signs in as `LEARN_DBT`, then builds on an X-Small warehouse that may have to resume first.
- **Inside Snowflake**: "Deploy and run the project inside Snowflake" pushes the project and runs `EXECUTE DBT PROJECT`, which builds every model into `DBT_PROD`. Allow a minute or two. "Schedule the project with a task" runs the task once and waits up to 5 minutes for the run to finish.

### Checks that run Python on your machine

One check runs Python on your machine: "Run Snowpark from your laptop" runs `uv run --script exercises/stage10/customer_ltv.py`, in the script's own environment, then counts `CUSTOMER_LTV` (62 rows, largest `LIFETIME_VALUE` 9900). It needs `uv` on your `PATH`. The first time, uv downloads Snowpark before the script starts, so allow a minute or two; the check gives up after 5 minutes. If the script fails, the check shows its last lines and the command to run by hand.

The other Stage 10 checks run SQL. `ORDER_SIZE` and `BUILD_PAYMENT_TOTALS` run their Python inside your warehouse, and "Push a notebook to the course workspace" only checks that `notebooks/explore_orders.ipynb` is in `COURSE_WS`. Running the notebook is optional: it needs a notebook service on Snowflake's container runtime, which may not be available on a trial account.

Every other check runs plain SQL and takes a few seconds, except the Stage 11 dashboard check, which downloads `dashboards/orders.dash` from `COURSE_WS` and runs each datasource's SQL with `LIMIT 1`, reporting each one on its own. "Run a small task graph" in Stage 6 waits up to 2 minutes for the child task.

### Stages 11 to 14

**Stage 11 needs `DBT_PROD`.** The dashboard and the Streamlit app read only the Stage 7 marts `LEARN_SNOWFLAKE.DBT_PROD.ORDERS` (99 rows) and `LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS` (100 rows). Finish Stage 7 first. If `DBT_PROD` is empty, run `EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'build --target prod';` as Stage 7 did. `DBT_DEV` is not the same schema.

**The Streamlit app uses the warehouse runtime.** Every `CREATE STREAMLIT` in the course sets `RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'`, and the app folder ships an `environment.yml` (the `snowflake` channel) and never a `pyproject.toml`. Why: the release 2026_06 behavior change bundle (BCR-2342) made the container runtime the default for a `CREATE STREAMLIT` without `RUNTIME_NAME`, and a container-runtime app needs a compute pool, and Snowpark Container Services, which runs compute pools, does not support trial accounts. The warehouse runtime needs only a warehouse, so the app stays on `LEARN_WH`. Billing: the app's code warehouse is billed while it is active, and Snowflake keeps it active until the connection expires, about 15 minutes after the last activity, so close the tab when you finish. For this runtime the code warehouse is the app's `QUERY_WAREHOUSE`, which is `LEARN_WH`, so `LEARN_WH` stays running for about 15 minutes after the last activity instead of suspending after 60 seconds, and `LEARN_MONITOR` caps it.

**Two manual steps are not graded.**

- *Publish the dashboard.* In **Workspaces > Workspaces**, open `COURSE_WS` and `dashboards/orders.dash`, check each tile shows a number or a chart, then choose **Publish artifact** and **Create**. To let someone else see it, choose **Share** and add a role or user as **Can view**; that needs the privilege `MANAGE ACCESS ON DASHBOARD ARTIFACTS`. A dashboard runs with the viewer's own privileges, so a role that cannot read `DBT_PROD` sees an error in the tile. The course adds no grants to `LEARN_READER`.
- *Open the app.* In **Workspaces > Streamlit**, open `ORDERS_APP`. The first load starts the warehouse.

**Stages 13 and 14 are lessons only.** They have no exercises and no checks, and a quiz at the end.

- *Stage 13 (Cortex AI)*: the docs say AI features are disabled by default on self-service trial accounts. They turn on when you add a credit card, which does not charge it or end the trial by itself. Add a card before Stage 13 if you want to try the SQL, which every lesson shows as a read-along example on the course tables. Nothing is graded, because the functions bill per token and a Cortex Search service bills while it stands.
- *Stage 14 (Snowflake as code)*: Git workspaces, the `snow` CLI and DCM Projects need things the course does not set up: a Git repository with an API integration, the CLI, and a DCM project object. The lessons show each command as a read-only example, and the course never calls `snow`. If you deploy `ORDERS_APP` with the CLI, use Snowflake CLI 3.27.0 or later and put `runtime_name: SYSTEM$WAREHOUSE_RUNTIME` in `snowflake.yml`.

Stage 12 has one exercise, the Iceberg table, because a share needs a second account in the same region and a trial account cannot publish on the Marketplace. Those two lessons are read-along. `catch-up 12` rebuilds the course up to the end of Stage 12. The Horizon Catalog lesson in Stage 12 and the Snowsight map in Stage 0 are read-along too.

### Stages 15 to 17

**Stage 15 (Observability).** Two exercises: an alert on `RAW_ORDERS` that you run once with `EXECUTE ALERT` and leave suspended, and a Python function that logs and traces into the default event table `SNOWFLAKE.TELEMETRY.EVENTS`. Event-table rows take a few seconds to appear, so the check waits and asks again. Performance explorer and the Trust Center are read along.

**Stage 16 (Machine learning).** Three exercises: a forecast and an anomaly detector on the daily order totals from `SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS`, both trained on `LEARN_WH`, and the script `register_model.py`, which runs in its own environment (step 7). The Feature Store, Classification and Top Insights are read along.

**Stage 17 (Beyond SQL).** Two exercises: a PySpark job through Snowpark Connect (`spark_on_snowflake.py`, its own environment, step 7) and a code bundle that you `PUT` and run with `EXECUTE CODE BUNDLE`, whose `PUT` paths need the course folder as the working directory.

**Lessons only.** Some Stage 17 features have no exercise because a trial cannot run them or the course has nothing to run them on:

- *Not available on a trial, per the docs:* Openflow, Snowpark Container Services, App Runtime, and the Zero-Copy connector for SAP. The data connectivity proxy needs an external access integration, which a trial lacks.
- *Needs something the course does not have:* the Zero-Copy connectors for Salesforce and Workday need that vendor's system. SnowConvert AI needs a source warehouse to convert. Native Apps need a consumer account.
- *Postgres* is lessons only because an instance bills per hour for its compute and allocated storage while it runs, which would spend your trial credits while you read.

Each of these lessons shows its SQL as a read-only example. `catch-up 15`, `catch-up 16` and `catch-up 17` rebuild the course up to the end of each stage.

## Study with an AI tutor

If you use an AI coding agent (Claude Code, Codex, Copilot, Cursor or Gemini CLI), the course has a tutor for it. Open the agent in the course folder and type:

```
tutor me
```

- The tutor asks a few questions to see what you already know. Then it teaches with one question at a time.
- Say `I'm stuck` when an exercise does not pass. The tutor reads your file and the output of `v` that you paste, and helps you find the mistake. It does not hand you the solution.
- Say `resume` next time. The tutor keeps your skill map in `tutor-state.md`, a private file that git ignores.
- Say `just tell me` if you want the answer to one question anyway.

You do not need an agent for the course. Everything works without one.

## Stages

| Stage | Topic | You build |
| --- | --- | --- |
| 0 | Orientation | The trial account, the `learn` connection and the course objects, and a map of the Snowsight menu |
| 1 | Compute and cost | `LEARN_WH_LOAD`, multi-cluster settings, cost guardrails |
| 2 | Access control | `LEARN_READER`, read grants on `RAW`, the service user `LEARN_SVC` |
| 3 | Loading data | `CSV_FMT`, the `LANDING` stage, three raw tables loaded with `COPY INTO` |
| 4 | Snowflake SQL | `ORDER_EVENTS` from JSON, `FLATTEN`, the `LATEST_ORDER_STATUS` view with `QUALIFY` |
| 5 | Data protection | Deleted rows restored with Time Travel, `UNDROP`, retention and a transient table, the `RAW_DEV` clone |
| 6 | Pipelines inside Snowflake | `ORDERS_STREAM`, the `APPLY_ORDERS` task and a task graph, two dynamic tables, all left suspended |
| 7 | dbt on Snowflake | `LEARN_TRANSFORMER` and `LEARN_DBT`, dbt models in `DBT_DEV`, a CI clone in `DBT_CI`, the `LEARN_DBT` project object and its task |
| 8 | Governance | `CUSTOMERS_PII` with `EMAIL_MASK`, `ORDERS_GOV` filtered by `ORDERS_BY_STATUS`, the tag `PII` with `PII_TAG_MASK`, classification with `SYSTEM$CLASSIFY` |
| 9 | Performance | Query profiles and the result cache on TPC-H data, `ORDERS_SAMPLE` clustered by `O_ORDERDATE` with reclustering suspended, search optimization, a query acceleration estimate |
| 10 | Python in Snowflake | The Python UDF `ORDER_SIZE`, the procedure `BUILD_PAYMENT_TOTALS`, `CUSTOMER_LTV` built with Snowpark from your laptop, a notebook in `COURSE_WS` |
| 11 | Dashboards | `dashboards/orders.dash` in `COURSE_WS` with its datasources written over `DBT_PROD`, the stage `APPS` and the Streamlit app `ORDERS_APP` on the warehouse runtime |
| 12 | Sharing and open formats | Lessons on secure sharing, the Marketplace and Horizon Catalog, and the Snowflake-managed Iceberg table `ORDERS_ICEBERG` (99 rows) |
| 13 | Cortex AI | Lessons only: AI SQL functions, Cortex Search and semantic views, read along (a card is needed on a trial) |
| 14 | Snowflake as code | Lessons only: Git workspaces, the `snow` CLI and DCM Projects, read along |
| 15 | Observability | The alert `ORDERS_ALERT` run once and left suspended, the function `LOG_ORDER_SIZE` writing logs and traces to the event table; Performance explorer and the Trust Center, read along |
| 16 | Machine learning | The forecast `ORDERS_FORECAST` and the anomaly detector `ORDERS_ANOMALY` on daily order totals, a model `ORDER_MODEL` and an experiment `ORDER_EXPERIMENT` from a Python script; the Feature Store, Classification and Top Insights, read along |
| 17 | Beyond SQL | A PySpark job through Snowpark Connect that writes `ORDERS_BY_STATUS`, and the code bundle `ORDER_REPORT`; Openflow and other ingestion tools, Postgres, and apps and containers, read along |

## Cost

The trial gives you 30 days or $400 of credits, whichever comes first. The course is built to use a small part of that:

- `LEARN_WH` is X-Small, which uses 1 credit per hour while it runs.
- Billing is per second, with a 60 second minimum each time a warehouse resumes.
- Every course warehouse has `AUTO_SUSPEND = 60`, so an idle warehouse stops billing after one minute.
- The resource monitor `LEARN_MONITOR` has a quota of 10 credits. It notifies you at 80 percent and suspends its warehouses at 100 percent.

Check what you spend in Snowsight, or with the query in the lesson "Snowflake architecture".

### Tasks and dynamic tables

Stages 6 and 7 create objects that can spend credits on their own, with nobody watching:

- **Tasks.** A task runs on its warehouse, here `LEARN_WH`, and each run bills at least 60 seconds of it. Checking a `WHEN` condition that turns out false runs in cloud services, not on the warehouse, but still adds a small charge. A resumed task with a 60-minute schedule could wake `LEARN_WH` up to 24 times a day, and a resumed `DBT_NIGHTLY` would wake it every night of your trial.
- **Dynamic tables.** A running dynamic table refreshes whenever its base tables change, and each refresh resumes its warehouse.

So every exercise leaves its tasks suspended and runs them once with `EXECUTE TASK`, and every dynamic table ends suspended: in SQL with `ALTER DYNAMIC TABLE ... SUSPEND`, in dbt with a post-hook. A suspended dynamic table still answers queries with the rows from its last refresh. Clones of dynamic tables, such as the copy in `DBT_CI`, start suspended. The `catch-up` files create tasks and dynamic tables suspended too. If you resume one to try it, suspend it again afterwards. dbt Projects on Snowflake costs nothing beyond the warehouse time of its runs.

### Serverless features in Stage 9

Automatic Clustering, search optimization and query acceleration run on serverless compute, not on `LEARN_WH`. They bill their own credits, and `LEARN_MONITOR` does not cover them. Each exercise keeps them to a one-off cost or none:

- **Automatic Clustering.** Setting or changing a clustering key turns it on, and adding `LINEAR` counts as a change even with the same column, so suspend after every key statement. The exercise sets `O_ORDERDATE` only when the key is missing and runs `SUSPEND RECLUSTER` right after it, on every run, so `automatic_clustering` ends `OFF`. A suspended table incurs no clustering charges.
- **Search optimization.** The exercise adds it on `ORDERS_SAMPLE` only when `search_optimization` is `OFF`, because each `ADD` extends the configuration. The first build bills serverless credits once. `ORDERS_SAMPLE` never changes afterwards, so there is no maintenance, only the storage of the search access path. Search optimization cannot be suspended. To stop paying for the storage, drop it: `ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE DROP SEARCH OPTIMIZATION ON EQUALITY(O_CUSTKEY);`. Adding it back costs a full build again.
- **Query acceleration.** The exercise only calls `SYSTEM$ESTIMATE_QUERY_ACCELERATION`. It never sets `ENABLE_QUERY_ACCELERATION` on a warehouse, so there is nothing to switch off.

Stage 10's notebook, if you run it, starts a notebook service that bills compute pool credits until you suspend it or it reaches its idle timeout. Suspend it when you finish, as the lesson "Notebooks in Workspaces" shows.

### Stages 11 to 13

- **Dashboards** run each tile's SQL live on the viewer's warehouse, so every viewer uses warehouse credits.
- **The Streamlit app** keeps its code warehouse, `LEARN_WH`, active (and billed) for about 15 minutes past the last activity, not 60 seconds. Close the tab.
- **`ORDERS_ICEBERG`** holds 99 rows on Snowflake storage, which Snowflake bills, and costs almost nothing.
- **Stage 13** creates nothing. Cortex AI functions bill per token and a Cortex Search service bills for serving and storage while it exists, so run none of it without a reason.

### Stages 15 to 17

- **The alert** `ORDERS_ALERT` is created suspended and `EXECUTE ALERT` leaves it suspended. A started alert would run its condition on `LEARN_WH` every 60 minutes, so the course never resumes it. If you resume it to try it, suspend it again.
- **Event table rows** are storage you pay for. `LOG_ORDER_SIZE` writes a few rows per call, so call it on a few rows.
- **ML functions** train on `LEARN_WH`, and a trained model is stored in your schema, so unused models add storage cost. The forecast is trained once and the anomaly model retrains on each run of its exercise, on about 2,200 rows. Drop what you do not need, for example `DROP SNOWFLAKE.ML.FORECAST LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST;`.
- **Code bundles** run on `LEARN_WH`. The Spark job runs on your `learn` connection's default warehouse. Both cost warehouse credits while they run.
- **A Feature Store feature view** is a dynamic table that refreshes on a warehouse. The lesson is read along: create none unless you mean to.
- **Compute pools and Postgres instances** bill while they exist, and the course creates neither.

## Next course

[learn_ai_agents](https://github.com/marks-mentorships/learn_ai_agents): working with AI agents. It reuses this course's Snowflake account and `learn` connection.

## License

- Code (CLIs, verifiers, exercises, tests): [MIT](LICENSE)
- Lessons, hints, quizzes and drawings: [CC BY 4.0](docs/CONTENT-LICENSE.md)

## Credits

Written by [Mark Pham](https://github.com/MarkPhamm). The shared course engine, now [learn_engine](https://github.com/marks-mentorships/learn_engine), was co-written with Vu Trinh. The course moved here from the learn-data repo.
