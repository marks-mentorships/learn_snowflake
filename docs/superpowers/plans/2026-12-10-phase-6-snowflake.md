# Snowflake course, phase 6, implementation plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Teach every item in the current Snowsight menu. Add Stage 15 (Observability), Stage 16 (Machine learning) and Stage 17 (Beyond SQL), and refresh existing lessons (adaptive warehouses, Add data and Copy history, Artifacts, Horizon Catalog, the Snowsight map).

**Architecture:** Same engines as phases 1 to 5. The Snowflake checker gains one option on an existing rule: `query_value` accepts `wait_seconds` and `poll_seconds`, for data that arrives late (event-table rows). No new rule type. `snowflake-ml-python` and `snowpark-connect` need `snowflake-connector-python<5`, so they stay out of `pyproject.toml` and their exercises are isolated PEP 723 scripts (spec decisions 22 and 24).

**Tech Stack:** phase 5 stack. No new dependencies in the course venv. `uv run --script` builds the environments for the Python exercises.

**Spec:** `docs/superpowers/specs/2026-12-05-snowflake-and-ai-agents-courses-design.md`. Amendments in this phase (committed with this plan): decision 24 records the phase 6 findings; the outline gains Stages 15 to 17; Snowpark Connect for Spark and Snowflake Postgres leave "Out of scope".

Findings behind this plan (docs URLs, exact SQL, grants, checks per exercise) are in `.superpowers/sdd/iterative-cooking-breeze/phase6-findings.md` (not committed). Read it before Tasks 2 to 4.

Note: the AI agents half (Stage 0 CoCo lesson, Stage 6 Agent Studio, MCP and AI Gateway) lives in the `learn_ai_agents` repo as its Tasks 8 and 9 (branch `phase-6`); this plan lists them as a pointer only.

## Global Constraints

- Everything in the phase 1 to 5 plans' Global Constraints still holds: no Unicode category `So` characters (`tests/engine/test_no_icons.py`); no co-author trailer and no AI attribution in any commit; draw-like-me drawings (`drawings/src/stageN/*.js`, rendered by `drawings/render.mjs` into `images/stageN/<lesson_slug>/<name>.png`); Markdown lessons in `lessons/stageN/<slug>.md` built with `python3 build_lessons.py <paths>` (never hand-edit `.html`); `exercises/` and `originals/` byte-identical; three hint levels per exercise in `hints/stageN/<exercise_id>.md` with hint 3 a complete solution that passes the check on its own; one quiz file per stage with correct answers spread across letters and a `related_item` on every question; catch-up files idempotent and never `OR REPLACE` except on views and procedures (a lessons-only stage uses `SELECT 1`).
- Every serverless feature or scheduled object an exercise turns on (alerts, tasks) is left suspended or off.
- `LEARN_SNOWFLAKE.RAW` is never changed (100 / 99 / 113 rows; `credit_card` totals 87100). No new users or roles, and no grants to `LEARN_READER`.
- Stages 0 to 3 gain NO new objects or grants (`learn_ai_agents`' `setup/snowflake.sql` must stay in step with them). Exercises run as `USE ROLE ACCOUNTADMIN; USE WAREHOUSE LEARN_WH;` (the pattern of `setup/catch_up/stage6.sql` and `stage8.sql`). Grants a non-ACCOUNTADMIN role would need are taught in lessons as read-only SQL, not applied. Account-level grants, if Task 7 shows ACCOUNTADMIN needs any, go only in Stage 15 to 17 exercise and catch-up files.
- New objects live in `LEARN_SNOWFLAKE.WORK`. `snowflake-learn reset` drops `LEARN_SNOWFLAKE` whole, so no reset change is needed.
- Time-series data for ML comes from `SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS` (spec decision 12).
- Lessons-only items show SQL and API as read-only examples and say where a feature needs a card, Enterprise, or cannot run on a trial. Overview lessons for items a trial cannot run (Openflow, Zero-Copy connectors, data connectivity proxy, Snowpark Container Services, App Runtime, Native Apps, Business Ontology) say why.
- Every fact about a Snowflake feature is checked against docs.snowflake.com; URLs go in the task report and in a "Further reading" list at the end of each lesson (match existing lessons). Where the docs contradict this plan, follow the docs and report it.
- Writing style: match existing lessons: short plain sentences, second person, tables where helpful, no marketing language. The Snowflake renames hold: Snowflake Intelligence is now CoWork and Cortex Code is now CoCo; SQL names are unchanged.
- Python exercises (`register_model`, `spark_on_snowflake`) carry PEP 723 inline metadata and use `python_script` with `isolated: true`, as `exercises/stage10/customer_ltv.py` does. Do not add either package to `pyproject.toml`.
- Rule types in `RULE_HANDLERS`: `connection_ok, run_file, object_exists, object_property, query_value, last_result, workspace_file_exists, grant_exists, describe_property, stage_file_exists, task_history, object_text, dbt_command, policy_attached, python_script, dash_valid, streamlit_exists`. Reuse them. Poll-worthy `query_value` rules set `wait_seconds` and say "press v again" in the failure.
- Run `uv run pytest 2>&1 | tail -30` before each commit; it must pass.
- Do NOT run anything against a live Snowflake account until Task 7. The only configured connection on a developer machine may be a company account, not the course trial.

## Review Focus

- `query_value` without `wait_seconds` behaves as before: one query, no sleep. Test: `test_query_value_without_wait_seconds_runs_once` (Task 1).
- `query_value` with `wait_seconds` repeats until the value matches, and on timeout fails with the last value and "press v again" without sleeping past the deadline. Tests: `test_query_value_wait_seconds_polls_until_value_matches`, `test_query_value_wait_seconds_timeout_names_last_value` (Task 1).
- Event-table and alert-history checks read rows that arrive late: no exercise may use an exact row count (a UDF call can write several spans); each uses `IFF(COUNT(*) >= 1, 'yes', 'no')` with `wait_seconds`.
- The alert stays suspended after the exercise and after a re-run (`ALTER ALERT ... SUSPEND` last); the check reads `state`.
- A code bundle runs Python from a directory with `code_bundle.yml` at its root; `RETURN_VALUE` is NULL for a script entrypoint and the value for `main.py:run`.
- Idempotence: every re-run of an exercise file and every catch-up file leaves counts unchanged (`ORDER_REPORT_RESULT`, `ALERT_LOG` rows grow only if the file inserts; the checks use "at least").
- No lesson says a card is needed (or not needed) for ML functions, the Registry or Experiments before Task 7 confirms it on a trial.
- `RAW` counts unchanged; `git status` clean after `python3 build_lessons.py`.

---

### Task 1: Docs check, spec decision 24, this plan, `query_value` wait option

**Files:**
- Create: `docs/superpowers/plans/2026-12-10-phase-6-snowflake.md` (this file), `.superpowers/sdd/iterative-cooking-breeze/phase6-findings.md` (not committed)
- Modify: `docs/superpowers/specs/2026-12-05-snowflake-and-ai-agents-courses-design.md`, `verifier/snowflake.py` (`_check_query_value`, module docstring), `tests/engine/test_snowflake_verifier.py`

- [x] **Step 1:** Read the docs for alerts, event tables, ML functions, the Registry and Experiments, Snowpark Connect, code bundles, adaptive warehouses, Artifacts, Postgres and Templates; record facts and URLs in the findings file.
- [x] **Step 2:** Test-resolve `snowflake-ml-python` and `snowpark-connect` against `uv.lock` in a scratch copy. Both conflict on `snowflake-connector-python<5`; both resolve as isolated PEP 723 scripts. `pyproject.toml` and `uv.lock` unchanged.
- [x] **Step 3:** Failing tests for `query_value` `wait_seconds` / `poll_seconds`, then implement (shares the `_clock` and `_sleep` seams with `task_history`).
- [x] **Step 4:** Spec decision 24, outline rows 15 to 17, "Out of scope" updated. This plan.
- [x] **Step 5:** `uv run pytest`. Commit `"Add phase 6 plan, spec decision 24 and checker prep"`.

### Task 2: Snowflake Stage 15, Observability

**Files:**
- Create: `lessons/stage15/{alerts,event_tables_and_logging,performance_and_trust}.md` and `.html`; `exercises/stage15/{alert_on_orders.sql,log_from_udf.sql}` mirrored in `originals/`; `hints/stage15/{alert_on_orders,log_from_udf}.md`; `quiz/stage15.yaml`; `setup/catch_up/stage15.sql`; drawings in Task 6
- Modify: `curriculum.yaml`, the quiz-count test, `tests/engine/test_reset_and_catch_up.py`

Stage id `stage_15_observability`, title `Stage 15 — Observability`. SQL files start `USE ROLE ACCOUNTADMIN;` and `USE WAREHOUSE LEARN_WH;`. Read the findings file (Alerts and Event tables sections) and re-check the docs before writing.

| Exercise | Lesson | What the learner writes | Checks |
|---|---|---|---|
| `alert_on_orders` | alerts | `ALERT_LOG` table; `CREATE ALERT IF NOT EXISTS WORK.ORDERS_ALERT WAREHOUSE = LEARN_WH SCHEDULE = '60 MINUTE' IF (EXISTS (...RAW_ORDERS HAVING COUNT(*) > 50)) THEN INSERT INTO WORK.ALERT_LOG ...`; `EXECUTE ALERT`; `ALTER ALERT ... SUSPEND` | `run_file`; `object_exists` `ALERTS` `ORDERS_ALERT` in `LEARN_SNOWFLAKE.WORK`; `object_property` `state` = `suspended`; `query_value` (wait 60) `ALERT_LOG` has a row; `ALERT_HISTORY` check only if the live run shows manual runs appear there |
| `log_from_udf` | event_tables_and_logging | a Python UDF `WORK.LOG_ORDER_SIZE` that logs (`order_logger`) and emits a trace event, `ALTER FUNCTION ... SET LOG_LEVEL = INFO` and `SET TRACE_LEVEL = ON_EVENT`, a `SELECT` that calls it on `RAW_PAYMENTS` | `run_file`; `query_value` (wait 90, poll 5) `IFF(COUNT(*) >= 1, ...)` on `SNOWFLAKE.TELEMETRY.EVENTS` for `RECORD_TYPE = 'LOG'`, `SCOPE['name'] = 'order_logger'`, function name `LIKE 'LOG_ORDER_SIZE%'`, `TIMESTAMP > DATEADD('hour', -1, SYSDATE())` (the column is UTC `TIMESTAMP_NTZ`, so never `CURRENT_TIMESTAMP()`) |

- Lessons cover: what an alert is (condition, action, schedule, warehouse vs serverless), the privileges a non-ACCOUNTADMIN role needs (read-only SQL from the docs), `EXECUTE ALERT` leaves the alert suspended, `ALERT_HISTORY` states, cost; event tables (the default `SNOWFLAKE.TELEMETRY.EVENTS`, `EVENTS_VIEWER`, `LOG_LEVEL` and `TRACE_LEVEL`, the privileges to set them, why logs lag by seconds, uppercase function names in `RESOURCE_ATTRIBUTES`); Performance explorer and the Trust Center with its scanners (lesson only, read along).
- `stage15.sql`: header says what it makes and that the alert stays suspended; `CREATE TABLE IF NOT EXISTS ALERT_LOG`, `CREATE ALERT IF NOT EXISTS` (suspended by default, then `ALTER ALERT ... SUSPEND`), the UDF with `CREATE FUNCTION IF NOT EXISTS`, then the two `ALTER FUNCTION` statements. Never `RESUME`.
- [ ] **Step 1:** Add items; `uv run pytest`. Expected: curriculum-file tests FAIL.
- [ ] **Step 2:** Write content, hints, quiz and `stage15.sql`. Build HTML.
- [ ] **Step 3:** `uv run pytest`, `uv run snowflake-learn list`. Expected: PASS, Stage 15 listed. Commit `"Add Snowflake Stage 15: observability"`.

### Task 3: Snowflake Stage 16, Machine learning

**Files:**
- Create: `lessons/stage16/{ml_functions,model_registry_and_experiments,features_and_insights}.md` and `.html`; `exercises/stage16/{forecast_orders.sql,detect_anomalies.sql,register_model.py}` mirrored in `originals/`; hints; `quiz/stage16.yaml`; `setup/catch_up/stage16.sql`
- Modify: `curriculum.yaml`, the quiz-count test, `tests/engine/test_reset_and_catch_up.py`

Stage id `stage_16_machine_learning`, title `Stage 16 — Machine learning`. Read the findings file (ML functions, Registry and Experiments sections).

| Exercise | Lesson | What the learner writes | Checks |
|---|---|---|---|
| `forecast_orders` | ml_functions | view `WORK.DAILY_ORDER_TOTALS` (TPCH daily `O_TOTALPRICE`, `TS` as `TIMESTAMP_NTZ`); `CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS WORK.ORDERS_FORECAST`; a table `WORK.ORDERS_FORECAST_RESULT` of 14 forecast periods | `run_file`; `object_exists` `SNOWFLAKE.ML.FORECAST` `ORDERS_FORECAST` in `LEARN_SNOWFLAKE.WORK`; `query_value` row count = `14`; `query_value` the four output columns exist |
| `detect_anomalies` | ml_functions | training view (before 1998-01-01) and test view (from 1998-01-01); `CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION WORK.ORDERS_ANOMALY ... LABEL_COLNAME => ''`; table `WORK.ORDER_ANOMALIES` from `DETECT_ANOMALIES` | `run_file`; `object_exists` `SNOWFLAKE.ML.ANOMALY_DETECTION` `ORDERS_ANOMALY` (or `query_value` on `SHOW ... IN SCHEMA` + `RESULT_SCAN` if `LIKE` is rejected); `query_value` the table has an `IS_ANOMALY` column; at least 100 rows |
| `register_model` | model_registry_and_experiments | `register_model.py` (PEP 723, `requires-python = ">=3.11,<3.13"`: `snowflake-ml-python`, `scikit-learn`, `pandas`): fit a small scikit-learn model on the daily totals, `Registry.log_model` (`target_platforms=["WAREHOUSE"]`), one run in `ExperimentTracking` with a param and a metric | `python_script` `isolated: true`; `object_exists` `MODELS` `ORDER_MODEL`; `object_exists` `EXPERIMENTS` `ORDER_EXPERIMENT`; `object_text` `runs` contains the run name |

- Lessons cover: ML functions (what they are, immutable models, the 12-row minimum, hidden storage cost, `DROP SNOWFLAKE.ML.FORECAST`), grants for a non-ACCOUNTADMIN role (read-only), the Registry (`log_model`, versions, `SHOW MODELS`), Experiments (`SHOW EXPERIMENTS`), Feature Store (entities, feature views; Enterprise; read along), Classification and Top Insights (read along). Card wording: "the docs do not list a card requirement for these; ML functions are not AI features" until Task 7 confirms.
- Decide in this task, from the docs: re-run behaviour of `log_model` with an existing version name (time-stamped version names or a guard), the scikit-learn pin, and a guard for `ANOMALY_DETECTION` in `stage16.sql` (no documented `IF NOT EXISTS`).
- `stage16.sql`: creates the view, the forecast (`IF NOT EXISTS`) and its result table, the anomaly views, model and table (guarded or accepted retrain), and does nothing for the Python exercise except say so in a comment (a catch-up file cannot run Python); the Stage 16 lessons say `register_model` needs its own re-run after a catch-up.
- [ ] **Step 1:** Add items; `uv run pytest`. Expected: FAIL.
- [ ] **Step 2:** Write content, hints, quiz and `stage16.sql`. Build HTML.
- [ ] **Step 3:** `uv run pytest`. Expected: PASS. Commit `"Add Snowflake Stage 16: machine learning"`.

### Task 4: Snowflake Stage 17, Beyond SQL

**Files:**
- Create: `lessons/stage17/{snowpark_connect_for_spark,code_bundles,postgres,ingestion_beyond_copy,apps_and_containers}.md` and `.html`; `exercises/stage17/{spark_on_snowflake.py,code_bundle.sql,order_report/main.py,order_report/code_bundle.yml}` mirrored in `originals/`; hints; `quiz/stage17.yaml`; `setup/catch_up/stage17.sql`
- Modify: `curriculum.yaml`, the quiz-count test, `tests/engine/test_reset_and_catch_up.py`

Stage id `stage_17_beyond_sql`, title `Stage 17 — Beyond SQL`. Read the findings file (Snowpark Connect and Code bundles sections).

| Exercise | Lesson | What the learner writes | Checks |
|---|---|---|---|
| `spark_on_snowflake` | snowpark_connect_for_spark | `spark_on_snowflake.py` (PEP 723: `snowpark-connect[jdk]`, `pyspark==3.5.6`, `requires-python = ">=3.11,<3.13"`; the first run downloads a JDK and about 80 packages, so the lesson has the learner run it once by hand before pressing v): `init_spark_session(connection_parameters={"connection_name": ...})`, read `RAW_ORDERS`, count per status, `saveAsTable("LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS")` | `python_script` `isolated: true`; `query_value` group count; `query_value` order total = 99 |
| `code_bundle` | code_bundles | `order_report/main.py` (`run()` uses `get_active_session()`, writes `WORK.ORDER_REPORT_RESULT`, returns a string) and `code_bundle.yml` (custom, warehouse, python 3.11) ship in the scaffold with one gap each; `code_bundle.sql`: stage `WORK.BUNDLES`, `PUT` both files, `CREATE OR REPLACE CODE BUNDLE WORK.ORDER_REPORT FROM '@LEARN_SNOWFLAKE.WORK.BUNDLES/order_report'` (replace, so a fixed and re-`PUT` `main.py` is picked up), `EXECUTE CODE BUNDLE ... ENTRYPOINT = 'main.py:run'` | `run_file`; `query_value` on `SHOW CODE BUNDLES IN SCHEMA` + `RESULT_SCAN` for `ORDER_REPORT` (the SHOW page documents no `LIKE`, which `object_exists` always sends); `last_result` column `RETURN_VALUE`; `query_value` rows in `ORDER_REPORT_RESULT` |

- Lessons cover: Snowpark Connect (client and server, Python 3.10 to 3.12, the `[jdk]` extra so no Java install, the first-run download, link to `learn_spark`, the Spark UI under Monitoring > Spark read along); code bundles (Python not SQL, `code_bundle.yml`, `RETURN_VALUE` and the 2026-11-19 change, history with `CODE_BUNDLE_HISTORY`, privileges); Snowflake Postgres (what it is, per-instance-hour compute plus allocated storage, rates in the consumption table, why no exercise); ingestion beyond COPY (Openflow, Zero-Copy connectors, data connectivity proxy, SnowConvert AI: each says why a trial cannot run it); apps and containers (SPCS services, jobs and compute pools, App Runtime, app packages and Native Apps, App gallery, Services and jobs monitoring: same note).
- Compute the group counts and totals for the checks from `RAW_ORDERS` (99 rows) before writing them.
- `stage17.sql`: builds `ORDERS_BY_STATUS` and `ORDER_REPORT_RESULT` with SQL (Spark cannot run in a catch-up), creates the stage `BUNDLES` and the bundle with `IF NOT EXISTS` (only here; the exercise file uses `OR REPLACE`), does not execute Python.
- [ ] **Step 1:** Add items; `uv run pytest`. Expected: FAIL.
- [ ] **Step 2:** Write content, hints, quiz and `stage17.sql`. Build HTML.
- [ ] **Step 3:** `uv run pytest`. Expected: PASS. Commit `"Add Snowflake Stage 17: beyond SQL"`.

### Task 5: Lesson refreshes

**Files:**
- Create: `lessons/stage0/snowsight_map.md` and `.html`; `lessons/stage12/horizon_catalog.md` and `.html`
- Modify: lesson `.md` files (and rebuilt `.html`) for Stage 1 (adaptive warehouses), Stage 3 (Add data and Copy history), Stage 10 and 11 (legacy Notebooks and Dashboards deprecation notes), Stage 11 dashboards lesson (Artifacts), Stage 12 listings lesson (Provider Studio, Consumer Hub); `curriculum.yaml`, the quiz files of the touched stages

- Stage 0 "A map of Snowsight": Create, Search, Automations (depth is in AI agents Stage 0), Templates (`SNOWFLAKE_LEARNING_ROLE`, `SNOWFLAKE_LEARNING_WH`, `SNOWFLAKE_LEARNING_DB`), Legacy Notebooks and Dashboards deprecation dates, More tools, Business Ontology (private preview, one line), Admin. Adding a lesson item to Stage 0 adds no object or grant.
- Stage 1: adaptive warehouses (`CREATE ADAPTIVE WAREHOUSE`, `MAX_QUERY_PERFORMANCE_LEVEL`, `QUERY_THROUGHPUT_MULTIPLIER`, per-query billing, Enterprise, regions); compute pools are in the Stage 17 apps lesson.
- Stage 3: the Add data UI and the Copy history page (365 days).
- Stage 11: Artifacts (`SHOW ARTIFACTS`, `GRANT READ, WRITE ON ARTIFACT "<uuid>"`, no `SHOW GRANTS ON ARTIFACT`, `SYSTEM$SHOW_ARTIFACT_GRANTS`, `MANAGE ACCESS ON DASHBOARD ARTIFACTS`).
- Stage 12: Horizon Catalog (Catalog Explorer, Connections, Internal Marketplace) as a new lesson; Provider Studio and Consumer Hub as a section of the listings lesson.
- [ ] **Step 1:** Add the two items; `uv run pytest`. Expected: FAIL (curriculum-file tests).
- [ ] **Step 2:** Write the lessons and sections; add quiz questions with `related_item`. Build HTML.
- [ ] **Step 3:** `uv run pytest`, `git status` clean after rebuild. Commit `"Refresh Snowflake lessons for the current Snowsight menu"`.

### Task 6: Drawings and README

One drawing per new lesson (Stage 15: 3, Stage 16: 3, Stage 17: 5, Task 5: 2) plus one for each new exercise that benefits (`alert_on_orders`, `log_from_udf`, `forecast_orders`, `register_model`, `code_bundle`), in `drawings/src/stageN/*.js` rendered with `drawings/render.mjs` into `images/stageN/<lesson_slug>/<name>.png`. Real names and numbers only. Open every PNG and fix before committing. README: stage rows for 15 to 17, the trial notes (card, Enterprise, what a trial cannot run), `catch-up 17`, the isolated-script note for the two Python exercises. Commit `"Add Snowflake Stage 15-17 drawings and README"`.

### Task 7: Live smoke test (manual, for the user, on the trial)

Phase 1 to 5 smoke tests, plus: `catch-up 17` on a fresh trial; each new exercise as the current one: `uv run snowflake-learn verify` fails on the untouched scaffold and passes on the hint 3 solution, run twice. Settle the unverified items in the findings file and record them in commits that name the exercise: whether ACCOUNTADMIN needs the alert, `MODIFY LOG LEVEL` and `MODIFY TRACE LEVEL` grants; whether `SNOWFLAKE.TELEMETRY.EVENTS` exists on a new trial and how long rows take; whether manual alert runs appear in `ALERT_HISTORY`; whether ML functions, the Registry and Experiments need a card; the scikit-learn pin; `connection_name` and a three-part `saveAsTable` in Snowpark Connect; the code-bundle `CREATE` privilege and stage sub-path form; no gaps in the TPCH daily series. Then update the lesson wording on cards and reset.

### Tasks 8 and 9 (pointer only)

`learn_ai_agents`, branch `phase-6`: Task 8 adds Automations, Skills and plugins and CoCo Admin to the Stage 0 CoCo lesson; Task 9 adds Agent Studio, the "MCP & tools and AI Gateway" lesson and the CoWork name to Stage 6. They are planned and run in that repo.
