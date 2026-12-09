# Snowflake course, phase 5, implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Finish the Snowflake course: Stages 11 to 14 (dashboards, sharing and open formats, Cortex AI, Snowflake as code), with the checker rules they need and drawings.

**Architecture:** Same engines as phases 1 to 4. The Snowflake checker gains `dash_valid` (downloads a `.dash` file from the course workspace with `GET`, checks its JSON shape and runs each datasource's SQL) and `streamlit_exists` (reads `SHOW STREAMLITS` and `DESCRIBE STREAMLIT`). Snowflake 13 and 14 are lessons only (spec decision 13).

**Tech Stack:** phase 4 stack. No new Python dependencies in the course venv. The Streamlit app runs inside Snowflake on the warehouse runtime, with packages from `environment.yml`.

**Spec:** `docs/superpowers/specs/2026-12-05-snowflake-and-ai-agents-courses-design.md`. Amendments in this phase (committed with this plan): decision 21 records that phase 5 is built as one phase before any smoke test; new decision 23 records the phase 5 findings (Streamlit warehouse runtime, `.dash` shape, Snowflake-managed Iceberg storage, AI agents Stages 7 and 8 on `RAW` only, `at_least`).

Note: the AI agents half of this phase (Stages 6 to 8) lives in the `learn_ai_agents` repo. This plan keeps only the Snowflake tasks, with paths rebased to this repo's root.

## Global Constraints

- Everything in the phase 1 to 4 plans' Global Constraints still holds: no Unicode category `So` characters; no co-author trailer (commit with `git commit-tree`); draw-like-me drawings; Markdown lessons built to HTML; `exercises/` and `originals/` byte-identical; three hint levels with hint 3 a complete solution that passes the check on its own; one quiz file per stage with correct answers spread across letters; catch-up files are idempotent and never use `OR REPLACE` except on views and procedures; every serverless feature an exercise turns on is left suspended or off.
- `LEARN_SNOWFLAKE.RAW` is never changed (100 / 99 / 113 rows; `credit_card` totals 87100). Phase 5 adds no users or roles and no grants to `LEARN_READER`.
- New Snowflake objects (all in `LEARN_SNOWFLAKE.WORK`): internal stage `APPS`; Streamlit `ORDERS_APP` (warehouse runtime, `QUERY_WAREHOUSE = LEARN_WH`, main file `streamlit_app.py`); Iceberg table `ORDERS_ICEBERG` (`CATALOG = 'SNOWFLAKE'`, `EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED'`, copy of `RAW.RAW_ORDERS`, 99 rows); workspace file `dashboards/orders.dash` in `COURSE_WS`. The database drop in `reset` removes all of them.
- Every `CREATE STREAMLIT` sets `RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'` (spec decision 23). App folders ship `environment.yml` with packages from the `snowflake` channel and never a `pyproject.toml`.
- Dashboards read only `LEARN_SNOWFLAKE.DBT_PROD.ORDERS` and `LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS` (built in Stage 7). The course `.dash` has no filters, so every datasource's SQL runs as written.
- Lessons-only stages (Snowflake 13 and 14) have lessons and a quiz, no exercises and no checks. Their lessons say the feature needs a card on a trial where the docs say so, and show the SQL or API calls as read-only examples.
- Facts about Snowflake features are checked against docs.snowflake.com; URLs go in each task report. Where the docs contradict this plan, follow the docs and report it.

## Review Focus

- A `.dash` file that is not valid JSON (a trailing comma after the learner's edit): one failed test that names the line and column, not a checker crash, and no SQL run. Test: `test_dash_valid_reports_bad_json_line` (Task 1).
- A tile that lists a datasource id missing from `datasources` (a typo): a failed test naming the tile and the missing id, before any SQL runs. Test: `test_dash_valid_names_tile_with_missing_datasource` (Task 1).
- A datasource whose SQL fails in Snowflake (wrong column): that datasource's test fails with the Snowflake error and the other datasources are still run and reported. Test: `test_dash_valid_runs_every_datasource_after_one_fails` (Task 1).
- The `GET` temp folder must be removed even when the download or parsing fails, and a file absent from the workspace gives the same message as `workspace_file_exists`. Test: `test_dash_valid_missing_file_message_and_cleanup` (Task 1).

---

### Task 1: Snowflake engine: dash_valid, streamlit_exists

**Files:**
- Modify: `verifier/snowflake.py` (handlers, `RULE_HANDLERS`, module docstring)
- Test: `tests/engine/test_snowflake_verifier.py` (and `fakes.py` if the fake connection needs `GET` support)

**Interfaces:**
- Produces `dash_valid`: fields `workspace` (`db.schema.name`), `path` (inside the workspace, e.g. `dashboards/orders.dash`), optional `min_tiles` (default 1). Steps, in order, each one a `TestResult`, stopping at the first failure of steps 1 to 3:
  1. Download with `GET 'snow://workspace/{workspace}/versions/head/{path}' 'file://{tmpdir}/'` through a module-level seam `_fetch_workspace_file(conn, workspace: str, path: str, dest: Path) -> Path | None` (returns the local file, or `None` when the workspace has no such file). `tmpdir` from `tempfile.TemporaryDirectory()`. Missing file message: the same text as `workspace_file_exists`.
  2. `json.loads`; a `JSONDecodeError` fails with `not valid JSON: line {lineno} column {colno}: {msg}`.
  3. Shape: `spec_version == 2`; `tabs` (list), `layout` (dict) and `datasources` (dict) present; total tiles across tabs `>= min_tiles`; every id in every tile's `datasources` list is a key of `datasources`. The failure names the first bad tile (`tile_id`) and the missing id, or the missing key.
  4. For each datasource with `type == "sql"`: run `SELECT * FROM ({sql}) LIMIT 1`; pass when it returns a row. A failure carries the Snowflake error or `returned no rows`; the loop goes on. A datasource whose SQL contains `{{` is reported as passed with the name suffix `(not run: uses filters)`.
- Produces `streamlit_exists`: fields `name` (`db.schema.name`), optional `main_file`, optional `runtime`, optional `query_warehouse`, optional `live_version: true`. Runs `SHOW STREAMLITS LIKE '{name}' IN SCHEMA {db.schema}` (miss: `_not_found` style message), then `DESCRIBE STREAMLIT {name}` and compares each given field case-insensitively with its column (check the column names in the docs: e.g. `main_file`, `runtime_name`, `query_warehouse`, and the live version column); `live_version: true` passes when that column is non-null. One `TestResult` per given field.
- [ ] **Step 1: Failing tests:** `test_dash_valid_passes_on_good_file`, `test_dash_valid_reports_bad_json_line`, `test_dash_valid_names_tile_with_missing_datasource`, `test_dash_valid_runs_every_datasource_after_one_fails`, `test_dash_valid_missing_file_message_and_cleanup`, `test_dash_valid_skips_templated_sql`, `test_dash_valid_min_tiles`, `test_streamlit_exists_matches_fields`, `test_streamlit_exists_missing_app`, `test_streamlit_exists_wrong_runtime_names_both_values`. Tests replace `_fetch_workspace_file` with `monkeypatch`.
- [ ] **Step 2:** `uv run pytest tests/engine/test_snowflake_verifier.py`. Expected: the new tests FAIL.
- [ ] **Step 3:** Implement; read the `GET` and workspace docs (`docs.snowflake.com/en/user-guide/ui-snowsight/workspaces-sql`) for the exact path quoting and the downloaded file name.
- [ ] **Step 4:** `uv run pytest`. Expected: PASS. Commit `"Add dashboard and Streamlit rules to the Snowflake checker"`.

### Task 2: Snowflake Stage 11, Dashboards

**Files:**
- Create: `lessons/stage11/{snowflake_dashboards,streamlit_in_snowflake,choosing_a_dashboard}.md` and `.html`; `exercises/stage11/{orders.dash,push_dash.sql,orders_app.sql}` and `exercises/stage11/orders_app/{streamlit_app.py,environment.yml}`, all mirrored in `originals/`; hints; `quiz/stage11.yaml`; `setup/catch_up/stage11.sql`
- Modify: `curriculum.yaml`, quiz-count test

Stage id `stage_11_dashboards`, title `Stage 11 — Dashboards`. SQL files start `USE ROLE ACCOUNTADMIN;` and `USE WAREHOUSE LEARN_WH;`.

| Exercise | Exercise file | Lesson | What the learner writes | Checks |
|---|---|---|---|---|
| `orders_dash` | `orders.dash` | snowflake_dashboards | The scaffold follows `revenue_pulse.dash` (`spec_version: 2`, `spec_revision: 5`, `version: 2`) and ships the tabs, tiles, layout and chart specs complete: a text header, `kpi-orders` (scorecard), `orders-by-month` (line chart), `orders-by-status` (table). The learner writes the three `datasources` entries (`ds-kpi-orders`: order count from `DBT_PROD.ORDERS`; `ds-orders-by-month`: `DATE_TRUNC('month', ORDER_DATE)` and count; `ds-orders-by-status`: status and count, plus number of customers from `DBT_PROD.CUSTOMER_ORDERS` joined on `CUSTOMER_ID`), each with `type: sql`, `columns` and `sql`. `push_dash.sql` ships complete: the live-version sequence from `stage0.sql`, `PUT file://exercises/stage11/orders.dash` into `dashboards/` of `COURSE_WS`, `COMMIT` | `run_file` `path: exercises/stage11/push_dash.sql`; `workspace_file_exists` `dashboards/orders.dash`; `dash_valid` workspace `LEARN_SNOWFLAKE.WORK.COURSE_WS` path `dashboards/orders.dash` `min_tiles: 4` |
| `orders_app` | `orders_app.sql` | streamlit_in_snowflake | `streamlit_app.py` (ships complete: `get_active_session()`, `st.metric` for orders, `st.bar_chart` by status over `DBT_PROD.ORDERS`) and `environment.yml` (ships complete). The learner writes `orders_app.sql`: `CREATE STAGE IF NOT EXISTS WORK.APPS`; `PUT` both files into `@WORK.APPS/orders_app/` (`AUTO_COMPRESS = FALSE OVERWRITE = TRUE`); `CREATE STREAMLIT IF NOT EXISTS WORK.ORDERS_APP FROM '@LEARN_SNOWFLAKE.WORK.APPS/orders_app' MAIN_FILE = 'streamlit_app.py' QUERY_WAREHOUSE = LEARN_WH RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'`; `ALTER STREAMLIT WORK.ORDERS_APP ADD LIVE VERSION FROM LAST` (re-runnable: check the docs for what happens when a live version exists, and guard or reorder so a second run passes) | `run_file`; `stage_file_exists` `@LEARN_SNOWFLAKE.WORK.APPS` `orders_app/streamlit_app.py` and `orders_app/environment.yml`; `streamlit_exists` name `LEARN_SNOWFLAKE.WORK.ORDERS_APP` main_file `streamlit_app.py` runtime `SYSTEM$WAREHOUSE_RUNTIME` query_warehouse `LEARN_WH` live_version `true` |

- Before writing, read the docs and record: the `environment.yml` format and the Streamlit version the warehouse runtime supports; whether `CREATE STREAMLIT` accepts `IF NOT EXISTS` with `FROM`; whether a Streamlit can be created from a workspace folder instead of a stage (lesson mention only; the exercise uses the stage).
- Lessons cover: what a `.dash` file holds (tiles, datasources, layout, tabs, filters, hierarchies), building by hand vs with Cortex Code, creating and sharing an artifact (manual, ungraded, caller's rights), Streamlit in Snowflake runtimes (warehouse vs container, the 2026_06 default change, why trials use the warehouse runtime), owner's rights in Streamlit apps, `ADD LIVE VERSION`, credits (the app's warehouse runs while a viewer has it open), and when to pick a dashboard vs a Streamlit app vs an outside BI tool.
- `stage11.sql`: header says it needs the Stage 7 `DBT_PROD` marts (run `EXECUTE DBT PROJECT` or the scheduled task from Stage 7 first, the way `stage7.sql` tells the learner to run dbt); creates `APPS`, pushes the app files and creates `ORDERS_APP` as in hint 3; pushes the solved dashboard from a copy at `setup/catch_up/files/orders.dash` (not the learner's file) last.
- [ ] **Step 1:** Add items; `uv run pytest`. Expected: curriculum-file tests FAIL.
- [ ] **Step 2:** Write content, `stage11.sql` and the solved dashboard copy. Build HTML.
- [ ] **Step 3:** `uv run pytest`, `uv run snowflake-learn list`. Expected: PASS, Stage 11 listed. Commit `"Add Snowflake Stage 11: dashboards"`.

### Task 3: Snowflake Stage 12, Sharing and open formats

**Files:**
- Create: `lessons/stage12/{secure_sharing,marketplace,iceberg_tables}.md` and `.html`; `exercises/stage12/iceberg_orders.sql` and `originals/`; hints; `quiz/stage12.yaml`; `setup/catch_up/stage12.sql`
- Modify: `curriculum.yaml`, quiz-count test

Stage id `stage_12_sharing`, title `Stage 12 — Sharing and open formats`.

| Exercise | Lesson | What the learner writes | Checks |
|---|---|---|---|
| `iceberg_orders` | iceberg_tables | `CREATE ICEBERG TABLE IF NOT EXISTS WORK.ORDERS_ICEBERG CATALOG = 'SNOWFLAKE' EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED' AS SELECT * FROM RAW.RAW_ORDERS` (if CTAS is not supported for this storage per the docs, create with columns then `INSERT ... SELECT` guarded so a re-run keeps 99 rows); last statement `SELECT COUNT(*) AS N FROM WORK.ORDERS_ICEBERG` | `run_file`; `object_exists` `ICEBERG TABLES` `ORDERS_ICEBERG` in `LEARN_SNOWFLAKE.WORK`; `object_property` on `SHOW ICEBERG TABLES` the column that names the external volume (check its name in the docs) = `SNOWFLAKE_MANAGED`; `query_value` count = `99` |

- Lessons cover: secure shares (providers, consumers, reader accounts, secure views, no data copied), what a trial can and cannot share (check the docs), listings and the Marketplace (get a free listing by hand, ungraded), Apache Iceberg (open table format, metadata and data files, catalogs), Snowflake storage vs external volumes, reading the table from another engine through Horizon Catalog (lesson only), storage costs.
- `stage12.sql`: builds `ORDERS_ICEBERG` with 99 rows, without `OR REPLACE`.
- [ ] **Step 1:** Add items; `uv run pytest`. Expected: FAIL.
- [ ] **Step 2:** Write content and `stage12.sql`. Build HTML.
- [ ] **Step 3:** `uv run pytest`. Expected: PASS. Commit `"Add Snowflake Stage 12: sharing and open formats"`.

### Task 4: Snowflake Stages 13 and 14, lessons only

**Files:**
- Create: `lessons/stage13/{ai_sql_functions,cortex_search,semantic_views_analyst}.md` and `.html`; `lessons/stage14/{git_workspaces,snow_cli_deploys,dcm_projects}.md` and `.html`; `quiz/stage13.yaml`, `quiz/stage14.yaml`; `setup/catch_up/stage13.sql`, `setup/catch_up/stage14.sql`
- Modify: `curriculum.yaml`, quiz-count test, `tests/engine/test_reset_and_catch_up.py` if it requires exercises per catch-up stage

Stage ids `stage_13_cortex_ai` (`Stage 13 — Cortex AI`) and `stage_14_as_code` (`Stage 14 — Snowflake as code`). Every lesson item carries `quiz:` like AI agents Stage 0. The site has no tag field, so each Stage 13 lesson says near the top that the feature needs a card on a trial and that the course only reads along.

- Stage 13 lessons cover: `AI_COMPLETE`, `AI_CLASSIFY`, `AI_EXTRACT` and their cost per token; Cortex Search services; semantic views over `DBT_PROD` marts and Cortex Analyst; the card requirement on trials. Example SQL uses course tables and is marked "read along, do not run on a trial without a card".
- Stage 14 lessons cover: Git-synced workspaces (connect `COURSE_WS`'s content to a Git repository), `snow` CLI deploys (`snow sql -f`, `snow streamlit deploy`, `snow dbt deploy`), DCM Projects (plan and deploy of declared objects); how the course's catch-up files are a hand-made version of the same idea.
- `stage13.sql` and `stage14.sql`: header comment saying the stage creates nothing, then `SELECT 1;`, because `catch-up N` needs a file per stage.
- [ ] **Step 1:** Add items; `uv run pytest`. Expected: FAIL.
- [ ] **Step 2:** Write content. Build HTML.
- [ ] **Step 3:** `uv run pytest`, `uv run snowflake-learn catch-up --help` unchanged. Expected: PASS. Commit `"Add Snowflake Stages 13 and 14: Cortex AI and Snowflake as code"`.

### Task 5: Snowflake Stage 11 to 14 drawings and README

Same as phase 4 Task 5: one drawing per lesson (12) plus `orders_dash` (the `.dash` JSON: tiles pointing at datasources, datasources running SQL on `DBT_PROD`) and `iceberg_orders` (Snowflake catalog, metadata files, data files in Snowflake storage, another engine reading through Horizon Catalog). Real names and numbers only. Open every PNG and fix before committing. README: stage rows for 11 to 14, the Streamlit warehouse runtime and why, the manual publishing steps, the `DBT_PROD` prerequisite for Stage 11, which stages are lessons only and why, `catch-up 12`. Commit `"Add Snowflake Stage 11-14 drawings"`.

### Task 6: Live smoke test (manual, for the user)

Phase 1 to 4 smoke tests, plus: `catch-up 12` on a fresh trial (after running dbt for `DBT_PROD`); every Stage 11 and 12 exercise from hint 3, each run twice; open `ORDERS_APP` and the dashboard in Snowsight and publish the dashboard by hand. Record fixes in commits naming the exercise.
