import glob
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from verifier.snowflake import RULE_HANDLERS

ROOT = Path(__file__).resolve().parents[2]
PATH_KEYS = ("file", "lesson", "exercise", "original", "hints", "quiz")


def _items():
    data = yaml.safe_load((ROOT / "curriculum.yaml").read_text())
    return [item for stage in data["stages"] for item in stage["items"]]


def _exercises():
    return [item for item in _items() if item["type"] == "exercise"]


def test_every_path_in_the_curriculum_exists():
    missing = [
        (item["id"], key, item[key])
        for item in _items()
        for key in PATH_KEYS
        if key in item and not (ROOT / item[key]).exists()
    ]
    assert not missing, f"missing files: {missing}"


def test_every_exercise_uses_the_snowflake_verifier_with_known_rules():
    for item in _exercises():
        assert item.get("verifier") == "snowflake", item["id"]
        rules = item.get("snowflake_checks", {}).get("rules")
        assert rules, f"{item['id']} has no snowflake_checks.rules"
        unknown = [r.get("type") for r in rules if r.get("type") not in RULE_HANDLERS]
        assert not unknown, f"{item['id']} uses unknown rule types: {unknown}"


def test_every_exercise_has_the_course_fields():
    for item in _exercises():
        for key in ("lesson", "exercise", "original", "hints", "quiz"):
            assert item.get(key), f"{item['id']} is missing `{key}`"


def test_exercise_files_match_their_originals():
    for item in _exercises():
        exercise = (ROOT / item["exercise"]).read_bytes()
        original = (ROOT / item["original"]).read_bytes()
        assert exercise == original, f"{item['exercise']} differs from {item['original']}"


DBT_PROJECT = ROOT / "exercises" / "stage7" / "learn_dbt"
DBT_OUTPUT = {"target", "logs", "dbt_packages"}
DBT_OUTPUT_FILES = {".user.yml"}


def _is_dbt_output(path: Path) -> bool:
    """Files dbt writes into the course project when it runs, which have no original."""
    if not path.is_relative_to(DBT_PROJECT):
        return False
    rel = path.relative_to(DBT_PROJECT)
    return rel.parts[0] in DBT_OUTPUT or rel.name in DBT_OUTPUT_FILES


def test_every_file_under_exercises_has_an_identical_original():
    for path in (ROOT / "exercises").rglob("*"):
        if not path.is_file() or _is_dbt_output(path):
            continue
        copy = ROOT / "originals" / path.relative_to(ROOT / "exercises")
        assert copy.exists(), f"{path} has no copy in originals/"
        assert path.read_bytes() == copy.read_bytes(), f"{path} differs from {copy}"


def test_stage_quiz_questions_point_at_real_items():
    items = {item["id"] for item in _items()}
    for item in _exercises():
        data = yaml.safe_load((ROOT / item["quiz"]).read_text())
        assert len(data["questions"]) >= 4, item["quiz"]
        for q in data["questions"]:
            assert q["related_item"] in items, f"{q['id']} points at {q['related_item']}"
            assert q["answer"] in q["options"], q["id"]


def test_every_lesson_page_has_a_title_and_no_chat_include():
    lessons = {item["file"] for item in _items() if item["type"] == "lesson"}
    lessons |= {item["lesson"] for item in _exercises()}
    for rel in sorted(lessons):
        html = (ROOT / rel).read_text()
        assert "<title>" in html, f"{rel} has no <title>"
        assert "assets/ask" not in html, f"{rel} has a chat include"


def test_every_lesson_markdown_source_is_built():
    for md in (ROOT / "lessons").rglob("*.md"):
        assert md.with_suffix(".html").exists(), f"{md} has no built .html"


def test_every_lesson_html_has_a_markdown_source():
    for html in (ROOT / "lessons").rglob("*.html"):
        assert html.with_suffix(".md").exists(), f"{html} has no Markdown source"


def test_every_exercise_has_three_hints():
    for item in _exercises():
        text = (ROOT / item["hints"]).read_text()
        assert [f"## Hint {n}" in text for n in (1, 2, 3)] == [True] * 3, item["hints"]


def test_a_quiz_shared_by_several_items_is_loaded_once():
    from learn_engine import Course
    from learn_engine.quiz import load_topics

    with_quiz = [it for it in Course(ROOT, name="snowflake-learn").items if it.quiz_path]
    assert len(with_quiz) == 65
    topics = load_topics(with_quiz)
    assert len(topics) == 18
    assert [len(t.questions) for t in topics] == [6, 6, 6, 6, 6, 6, 6, 8, 8, 8, 8, 6, 10, 8, 6, 8, 8, 8]


def _hint3_sql(item_id: str) -> str:
    item = next(it for it in _exercises() if it["id"] == item_id)
    hint3 = (ROOT / item["hints"]).read_text().split("## Hint 3", 1)[1]
    blocks = hint3.split("```sql")[1:]
    return " ".join(" ".join(b.split("```", 1)[0] for b in blocks).split()).upper()


def test_rerunnable_hints_guard_their_ddl():
    sql = _hint3_sql("undrop")
    table = "LEARN_SNOWFLAKE.WORK.ORDERS_TT"
    create = sql.index(f"CREATE TABLE IF NOT EXISTS {table}")
    drop = re.search(rf"(?<!UN)DROP TABLE {re.escape(table)}", sql).start()
    undrop = sql.index(f"UNDROP TABLE {table}")
    assert create < drop < undrop
    assert "OR REPLACE" not in sql

    sql = _hint3_sql("stream_changes")
    src, stream = "LEARN_SNOWFLAKE.WORK.ORDERS_SRC", "LEARN_SNOWFLAKE.WORK.ORDERS_STREAM"
    table = sql.index(f"CREATE OR REPLACE TABLE {src}")
    replace_stream = sql.index(f"CREATE OR REPLACE STREAM {stream} ON TABLE {src}")
    insert = sql.index(f"INSERT INTO {src}")
    update = sql.index(f"UPDATE {src}")
    assert table < replace_stream < min(insert, update)


def test_stage6_hints_leave_tasks_and_dynamic_tables_suspended():
    for item_id, root in (("task_merge", "APPLY_ORDERS"), ("task_graph", "GRAPH_ROOT")):
        sql = _hint3_sql(item_id)
        assert f"EXECUTE TASK LEARN_SNOWFLAKE.WORK.{root}" in sql, item_id
        assert f"ALTER TASK LEARN_SNOWFLAKE.WORK.{root} RESUME" not in sql, item_id
    graph = _hint3_sql("task_graph")
    root = graph.index("CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_ROOT")
    assert root < graph.index("CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD")
    resume = graph.index("ALTER TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD RESUME")
    assert resume < graph.index("EXECUTE TASK LEARN_SNOWFLAKE.WORK.GRAPH_ROOT")
    assert "SCHEDULE" not in graph.split("CREATE OR REPLACE TASK LEARN_SNOWFLAKE.WORK.GRAPH_CHILD")[1]
    for item_id, table in (("dynamic_table", "CUSTOMER_ORDER_COUNTS"), ("scd2_dynamic", "CUSTOMER_SCD2")):
        sql = _hint3_sql(item_id)
        create = sql.index(f"CREATE OR REPLACE DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.{table}")
        suspend = sql.index(f"ALTER DYNAMIC TABLE LEARN_SNOWFLAKE.WORK.{table} SUSPEND")
        assert create < suspend, item_id



DBT_EXERCISES = ("staging_models", "permanent_mart", "dynamic_mart", "incremental_merge")


def _item(item_id: str) -> dict:
    return next(it for it in _exercises() if it["id"] == item_id)


def _hint3_block(item_id: str) -> str:
    """The first fenced code block in hint 3, exactly as written."""
    hint3 = (ROOT / _item(item_id)["hints"]).read_text().split("## Hint 3", 1)[1]
    return hint3.split("```", 2)[1].split("\n", 1)[1]


def test_dbt_exercises_each_point_at_one_file_in_the_course_project():
    for item_id in DBT_EXERCISES:
        item = _item(item_id)
        assert (ROOT / item["exercise"]).is_relative_to(DBT_PROJECT), item_id
        assert item["original"] == item["exercise"].replace("exercises/", "originals/", 1), item_id
        assert item["snowflake_checks"]["rules"][0]["type"] == "dbt_command", item_id


def test_dbt_rebuild_rules_use_full_refresh_where_dbt_would_keep_old_state():
    def dbt_args(item_id):
        return [r["args"] for r in _item(item_id)["snowflake_checks"]["rules"] if r["type"] == "dbt_command"]

    assert dbt_args("dynamic_mart") == [["build", "--select", "customer_order_counts_dt", "--full-refresh"]]
    assert dbt_args("incremental_merge") == [["build", "--select", "orders", "--full-refresh"],
                                             ["build", "--select", "orders"]]


def test_dbt_profile_has_three_targets_and_no_secrets():
    profile = yaml.safe_load((DBT_PROJECT / "profiles.yml").read_text())["learn_snowflake"]
    assert profile["target"] == "dev"
    outputs = profile["outputs"]
    assert {name: o["schema"] for name, o in outputs.items()} == {"dev": "DBT_DEV", "ci": "DBT_CI", "prod": "DBT_PROD"}
    for name, o in outputs.items():
        assert o["type"] == "snowflake", name
        assert (o["database"], o["role"], o["warehouse"], o["user"]) == (
            "LEARN_SNOWFLAKE", "LEARN_TRANSFORMER", "LEARN_WH", "LEARN_DBT"), name
        assert o["authenticator"] == "snowflake_jwt", name
        assert o["account"] == "{{ env_var('SNOWFLAKE_ACCOUNT') }}", name
        assert "env_var('LEARN_DBT_KEY'" in o["private_key_path"], name
        assert o["private_key_path"].rstrip("') }").endswith("/.snowflake/keys/learn_dbt.p8"), name
        assert o["threads"] == 4, name
        assert not {"password", "private_key", "private_key_passphrase", "token"} & set(o), name


def _parse_dbt_project(tmp_path: Path, solved: tuple[str, ...]) -> dict:
    """Copy the course dbt project, put hint 3 into the files of `solved`, run `dbt parse`, return the manifest."""
    dbt = shutil.which("dbt", path=str(Path(sys.executable).parent))
    if dbt is None:
        pytest.skip("dbt is not installed in this environment")
    project = tmp_path / "learn_dbt"
    shutil.copytree(DBT_PROJECT, project, ignore=shutil.ignore_patterns(*DBT_OUTPUT, *DBT_OUTPUT_FILES))
    for item_id in solved:
        rel = Path(_item(item_id)["exercise"]).relative_to("exercises/stage7/learn_dbt")
        (project / rel).write_text(_hint3_block(item_id))
    env = {**os.environ, "SNOWFLAKE_ACCOUNT": "dummy", "DBT_SEND_ANONYMOUS_USAGE_STATS": "false"}
    done = subprocess.run(
        [dbt, "parse", "--project-dir", str(project), "--profiles-dir", str(project)],
        env=env, capture_output=True, text=True, timeout=300,
    )
    assert done.returncode == 0, (done.stdout + done.stderr)[-3000:]
    return json.loads((project / "target" / "manifest.json").read_text())


def _model_config(manifest: dict, name: str) -> dict:
    return manifest["nodes"][f"model.learn_snowflake.{name}"]["config"]


def test_dbt_hint_solutions_parse_with_the_snowflake_configs(tmp_path):
    manifest = _parse_dbt_project(tmp_path, DBT_EXERCISES)
    sources = {s["name"]: s for s in manifest["sources"].values() if s["source_name"] == "raw"}
    assert sorted(sources) == ["raw_customers", "raw_orders", "raw_payments"]
    assert {(s["database"], s["schema"]) for s in sources.values()} == {("LEARN_SNOWFLAKE", "RAW")}

    for name in ("stg_customers", "stg_orders", "stg_payments"):
        assert _model_config(manifest, name)["materialized"] == "view", name

    mart = _model_config(manifest, "customer_orders")
    assert (mart["materialized"], mart["transient"], mart["snowflake_warehouse"]) == ("table", False, "LEARN_WH_LOAD")

    dt = _model_config(manifest, "customer_order_counts_dt")
    assert dt["materialized"] == "dynamic_table"
    assert (dt["target_lag"], dt["snowflake_warehouse"]) == ("1 hour", "LEARN_WH")
    hooks = " ".join(h["sql"] for h in dt["post-hook"]).lower()
    assert "alter dynamic table {{ this }} suspend" in " ".join(hooks.split())

    orders = _model_config(manifest, "orders")
    assert (orders["materialized"], orders["incremental_strategy"], orders["unique_key"]) == ("incremental", "merge", "order_id")
    assert "is_incremental()" in manifest["nodes"]["model.learn_snowflake.orders"]["raw_code"]


def test_dbt_mart_scaffolds_parse_and_build_nothing_the_checks_accept(tmp_path):
    manifest = _parse_dbt_project(tmp_path, ("staging_models",))
    for name in ("customer_orders", "customer_order_counts_dt", "orders"):
        config = _model_config(manifest, name)
        assert config["materialized"] == "view", name
        assert "TODO" in manifest["nodes"][f"model.learn_snowflake.{name}"]["raw_code"], name


def test_stage7_sql_hints_create_the_dbt_user_and_clone_for_ci():
    sql = _hint3_sql("dbt_user")
    assert sql.index("CREATE ROLE IF NOT EXISTS LEARN_TRANSFORMER") < sql.index("GRANT ROLE LEARN_TRANSFORMER TO ROLE LEARN_ROLE")
    for grant in ("GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER",
                  "GRANT CREATE SCHEMA ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER",
                  "GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER",
                  "GRANT SELECT ON ALL TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER",
                  "GRANT SELECT ON FUTURE TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER",
                  "GRANT USAGE ON WAREHOUSE LEARN_WH TO ROLE LEARN_TRANSFORMER",
                  "GRANT USAGE ON WAREHOUSE LEARN_WH_LOAD TO ROLE LEARN_TRANSFORMER",
                  "GRANT ROLE LEARN_TRANSFORMER TO USER LEARN_DBT"):
        assert grant in sql, grant
    create = sql.index("CREATE USER IF NOT EXISTS LEARN_DBT TYPE = SERVICE DEFAULT_ROLE = LEARN_TRANSFORMER DEFAULT_WAREHOUSE = LEARN_WH")
    alter = sql.index("ALTER USER LEARN_DBT SET")
    assert create < alter < sql.index("RSA_PUBLIC_KEY =")
    assert "OR REPLACE" not in sql

    sql = _hint3_sql("ci_clone")
    clone = sql.index("CREATE OR REPLACE SCHEMA LEARN_SNOWFLAKE.DBT_CI CLONE LEARN_SNOWFLAKE.DBT_DEV")
    owner = sql.index("GRANT OWNERSHIP ON SCHEMA LEARN_SNOWFLAKE.DBT_CI TO ROLE LEARN_TRANSFORMER COPY CURRENT GRANTS")
    assert clone < owner


def test_snowflake_profile_names_the_prod_target_and_no_connection_details():
    project = yaml.safe_load((DBT_PROJECT / "dbt_project.yml").read_text())
    profiles = yaml.safe_load((DBT_PROJECT / "dbt_projects_profiles.yml").read_text())
    profile = profiles[project["profile"]]
    assert profile["target"] == "prod"
    assert list(profile["outputs"]) == ["prod"]
    prod = profile["outputs"]["prod"]
    assert (prod["type"], prod["database"], prod["schema"], prod["role"], prod["warehouse"]) == (
        "snowflake", "LEARN_SNOWFLAKE", "DBT_PROD", "LEARN_TRANSFORMER", "LEARN_WH")
    assert "env_var" not in (DBT_PROJECT / "dbt_projects_profiles.yml").read_text()
    assert not {"authenticator", "private_key_path", "password", "token"} & set(prod)


WORKSPACE = "snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS"


def test_dbt_project_hint_pushes_source_files_then_deploys_and_runs_prod():
    sql = _hint3_sql("dbt_project_object")
    ws, project = "ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS", "LEARN_SNOWFLAKE.WORK.LEARN_DBT"
    live = f"'{WORKSPACE.upper()}/VERSIONS/LIVE/LEARN_DBT'"
    add = sql.index(f"{ws} ADD LIVE VERSION FROM LAST")
    puts = [m.start() for m in re.finditer(r"\bPUT FILE://", sql)]
    create = sql.index(f"CREATE DBT PROJECT IF NOT EXISTS {project} FROM {live}")
    deploy = sql.index(f"ALTER DBT PROJECT {project} DEPLOY FROM {live}")
    commit = sql.index(f"{ws} COMMIT")
    execute = sql.index(f"EXECUTE DBT PROJECT {project} ARGS = 'BUILD --TARGET PROD'")
    assert len(puts) == 3
    assert add < min(puts) and max(puts) < create < deploy < commit < execute
    assert sql.count("AUTO_COMPRESS = FALSE OVERWRITE = TRUE") == 3
    assert "OR REPLACE" not in sql

    block = (ROOT / _item("dbt_project_object")["hints"]).read_text().split("## Hint 3", 1)[1]
    pushed = set()
    for local, dest in re.findall(r"PUT file://(\S+)\s+'([^']+)'", block):
        files = [Path(p) for p in glob.glob(str(ROOT / local)) if Path(p).is_file()]
        assert files, local
        for path in files:
            assert not _is_dbt_output(path), path
            rel = path.relative_to(DBT_PROJECT)
            assert dest == f"{WORKSPACE}/versions/head/learn_dbt/{rel.parent.as_posix()}/".replace("/./", "/"), (local, dest)
            pushed.add(rel.as_posix())
    sources = {p.relative_to(DBT_PROJECT).as_posix() for p in DBT_PROJECT.rglob("*") if p.is_file() and not _is_dbt_output(p)}
    assert pushed == sources


def test_schedule_hint_runs_the_nightly_task_once_and_leaves_it_suspended():
    sql = _hint3_sql("schedule_dbt")
    task = "LEARN_SNOWFLAKE.WORK.DBT_NIGHTLY"
    create = sql.index(f"CREATE OR REPLACE TASK {task} WAREHOUSE = LEARN_WH SCHEDULE = 'USING CRON 0 6 * * * UTC' AS "
                       "EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'BUILD --TARGET PROD'")
    assert create < sql.index(f"EXECUTE TASK {task}")
    assert "RESUME" not in sql


def test_bad_orders_has_three_good_rows_and_two_bad_dates():
    import datetime

    lines = (ROOT / "data" / "bad_orders.csv").read_text().splitlines()
    assert lines[0] == "id,user_id,order_date,status"
    rows = [ln.split(",") for ln in lines[1:]]
    assert len(rows) == 5

    def is_date(value):
        try:
            datetime.date.fromisoformat(value)
            return True
        except ValueError:
            return False

    assert sum(is_date(r[2]) for r in rows) == 3


def test_order_events_generator_is_deterministic_and_matches_the_curriculum(tmp_path):
    import json
    import subprocess
    import sys

    out = tmp_path / "order_events.json"
    subprocess.run([sys.executable, str(ROOT / "data" / "make_order_events.py"), str(out)], check=True, capture_output=True)
    committed = ROOT / "data" / "order_events.json"
    assert out.read_bytes() == committed.read_bytes()

    rows = [json.loads(line) for line in committed.read_text().splitlines()]
    assert len(rows) == 117
    assert sum(len(r["items"]) for r in rows) == 82
    latest = {}
    for r in rows:
        latest[r["order_id"]] = r["event"]
    assert sorted(latest) == list(range(1, 41))
    assert sum(e == "completed" for e in latest.values()) == 17

    for order_id in range(1, 41):
        events = [r for r in rows if r["order_id"] == order_id]
        names = [r["event"] for r in events]
        assert 2 <= len(names) <= 4, order_id
        assert names[:2] == ["placed", "shipped"], order_id
        assert "returned" not in names[:-1], order_id
        stamps = [r["at"] for r in events]
        assert stamps == sorted(stamps) and len(set(stamps)) == len(stamps), order_id
        assert all(s.startswith("2018-") for s in stamps), order_id
        assert 1 <= len(events[0]["items"]) <= 3, order_id
        assert all(not r["items"] for r in events[1:]), order_id


def _rules(item_id: str) -> list[dict]:
    return next(it for it in _exercises() if it["id"] == item_id)["snowflake_checks"]["rules"]


def _counts(item_id: str) -> dict:
    return {r.get("as_role"): r["expected"] for r in _rules(item_id) if r["type"] == "query_value"}


def test_stage8_reader_counts_match_the_seed_data():
    import csv

    orders = list(csv.DictReader((ROOT / "data" / "raw_orders.csv").open()))
    customers = list(csv.DictReader((ROOT / "data" / "raw_customers.csv").open()))
    completed = sum(r["status"] == "completed" for r in orders)
    assert _counts("row_access") == {"LEARN_READER": str(completed), None: str(len(orders))}
    assert _counts("mask_email") == {"LEARN_READER": str(len(customers)), None: "0"}
    assert _counts("tag_masking")["LEARN_READER"] == str(len(customers))
    emails = [f"{c['first_name'].lower()}.{c['id']}@example.com" for c in customers]
    assert len(set(emails)) == len(emails)


STAGE8 = ("mask_email", "row_access", "tag_masking", "classify")


def test_stage8_hints_rerun_without_replacing_anything():
    sqls = {item_id: _hint3_sql(item_id) for item_id in STAGE8}
    for item_id, sql in sqls.items():
        assert "OR REPLACE" not in sql, item_id
    assert "MODIFY COLUMN EMAIL SET MASKING POLICY LEARN_SNOWFLAKE.WORK.EMAIL_MASK FORCE" in sqls["mask_email"]
    assert "ALTER TAG LEARN_SNOWFLAKE.WORK.PII SET MASKING POLICY LEARN_SNOWFLAKE.WORK.PII_TAG_MASK FORCE" in sqls["tag_masking"]
    assert "CALL SYSTEM$CLASSIFY('LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', {'AUTO_TAG': TRUE})" in sqls["classify"]

    row = sqls["row_access"]
    assert "AS (ORDER_STATUS STRING) RETURNS BOOLEAN" in row and "STATUS = ORDER_STATUS" in row
    block = row.index("EXECUTE IMMEDIATE $$")
    guard = row.index("IF (ATTACHED = 0) THEN ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_GOV ADD ROW ACCESS POLICY")
    assert block < row.index("POLICY_REFERENCES(") < guard
    assert "WHEN NOT MATCHED THEN INSERT" in row
    assert "GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE LEARN_READER" in row


def test_stage8_grants_learn_reader_only_select_on_the_governed_tables():
    grants = {
        " ".join(m.split())
        for item_id in STAGE8
        for m in re.findall(r"GRANT [^;]+ TO ROLE LEARN_READER", _hint3_sql(item_id))
    }
    assert grants == {
        "GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE LEARN_READER",
        "GRANT SELECT ON TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII TO ROLE LEARN_READER",
        "GRANT SELECT ON TABLE LEARN_SNOWFLAKE.WORK.ORDERS_GOV TO ROLE LEARN_READER",
    }


def test_stage8_catch_up_runs_every_hint_solution():
    text = (ROOT / "setup/catch_up/stage8.sql").read_text()
    body = " ".join(" ".join(ln for ln in text.splitlines() if not ln.strip().startswith("--")).split()).upper()
    for item_id in STAGE8:
        assert _hint3_sql(item_id) in body, item_id


STAGE9 = ("query_profile", "result_cache", "clustering", "search_optimization", "acceleration_estimate")
SAMPLE = "LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE"


def test_performance_hints_switch_off_serverless():
    sqls = {item_id: _hint3_sql(item_id) for item_id in STAGE9}
    for item_id, sql in sqls.items():
        assert "OR REPLACE" not in sql, item_id
        assert "RESUME RECLUSTER" not in sql, item_id
        assert "ENABLE_QUERY_ACCELERATION" not in sql, item_id
        written = re.findall(r"(?:CREATE TABLE IF NOT EXISTS|ALTER TABLE) (\S+)", sql)
        assert set(written) <= {SAMPLE}, (item_id, written)

    clustering = sqls["clustering"]
    create = clustering.index(f"CREATE TABLE IF NOT EXISTS {SAMPLE} AS SELECT * FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS")
    block = clustering.index("EXECUTE IMMEDIATE $$")
    guard = clustering.index(f"IF (CLUSTERED = 0) THEN ALTER TABLE {SAMPLE} CLUSTER BY (O_ORDERDATE)")
    block_end = clustering.index("$$;", guard)
    suspend = clustering.index(f"ALTER TABLE {SAMPLE} SUSPEND RECLUSTER")
    assert create < block < clustering.index("SHOW TABLES LIKE 'ORDERS_SAMPLE'") < guard < block_end < suspend
    assert clustering.count("CLUSTER BY") == 1

    search = sqls["search_optimization"]
    block = search.index("EXECUTE IMMEDIATE $$")
    show = search.index("SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK")
    guard = search.index(f"IF (OPTIMIZED = 0) THEN ALTER TABLE {SAMPLE} ADD SEARCH OPTIMIZATION ON EQUALITY(O_CUSTKEY)")
    assert block < show < search.index("\"SEARCH_OPTIMIZATION\" = 'ON'") < guard
    assert search.count("ADD SEARCH OPTIMIZATION") == 1
    assert search.rstrip(" ;").endswith(f"DESCRIBE SEARCH OPTIMIZATION ON {SAMPLE}")


def test_performance_hints_capture_query_ids_in_session_variables():
    for item_id in ("query_profile", "acceleration_estimate"):
        sql = _hint3_sql(item_id)
        off = sql.index("ALTER SESSION SET USE_CACHED_RESULT = FALSE")
        saved = sql.index("SET QID = LAST_QUERY_ID()")
        assert off < sql.index("SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.") < saved < sql.index("ALTER SESSION UNSET USE_CACHED_RESULT")
    assert _hint3_sql("query_profile").rstrip(" ;").endswith("SELECT * FROM TABLE(GET_QUERY_OPERATOR_STATS($QID))")
    assert "SYSTEM$ESTIMATE_QUERY_ACCELERATION($QID)" in _hint3_sql("acceleration_estimate")
    assert "TPCH_SF1.LINEITEM" in _hint3_sql("acceleration_estimate")

    cache = _hint3_sql("result_cache")
    on = cache.index("ALTER SESSION SET USE_CACHED_RESULT = TRUE")
    first = cache.index("SET FIRST_QID = LAST_QUERY_ID()")
    second = cache.index("SET SECOND_QID = LAST_QUERY_ID()")
    assert on < first < second
    query = cache[on:first].split(";")[1].strip()
    assert query.startswith("SELECT") and cache[first:second].split(";")[1].strip() == query
    assert "WHERE QUERY_ID = $SECOND_QID" in cache[second:]
    rule = next(r for r in _rules("result_cache") if r["type"] == "query_value")
    assert "$second_qid" in rule["sql"]


def test_stage9_catch_up_builds_the_sample_table_like_the_hints():
    text = (ROOT / "setup/catch_up/stage9.sql").read_text()
    body = " ".join(" ".join(ln for ln in text.splitlines() if not ln.strip().startswith("--")).split()).upper()
    for item_id in ("clustering", "search_optimization"):
        solution = _hint3_sql(item_id)
        setup = solution[:solution.rindex("; ") + 1]
        assert setup in body, item_id
    assert body.index("SUSPEND RECLUSTER") < body.index("ADD SEARCH OPTIMIZATION")


STAGE10_RUNTIMES = {"3.10", "3.11", "3.12", "3.13", "3.14"}
NOTEBOOK = ROOT / "exercises" / "stage10" / "explore_orders.ipynb"


def _hint3_blocks(item_id: str, lang: str) -> list[str]:
    hint3 = (ROOT / _item(item_id)["hints"]).read_text().split("## Hint 3", 1)[1]
    return [b.split("```", 1)[0] for b in hint3.split(f"```{lang}\n")[1:]]


def _dollar_body(sql: str) -> str:
    return sql.split("$$", 2)[1]


def _csv(name: str) -> list[dict]:
    import csv

    with (ROOT / "data" / f"{name}.csv").open() as f:
        return list(csv.DictReader(f))


def _expected(item_id: str, needle: str) -> str:
    return next(r for r in _rules(item_id) if r["type"] == "query_value" and needle in r["sql"])["expected"]


def _script_metadata(text: str) -> dict:
    import tomllib

    block = text.split("# /// script\n", 1)[1].split("# ///\n", 1)[0]
    return tomllib.loads("\n".join(ln.removeprefix("#").removeprefix(" ") for ln in block.splitlines()))


def test_order_size_udf_hint_sizes_amounts_in_cents():
    sql = _hint3_sql("order_size_udf")
    assert sql.startswith("CREATE OR REPLACE FUNCTION LEARN_SNOWFLAKE.WORK.ORDER_SIZE(AMOUNT NUMBER) "
                          "RETURNS STRING LANGUAGE PYTHON RUNTIME_VERSION = '")
    assert re.search(r"RUNTIME_VERSION = '([\d.]+)'", sql).group(1) in STAGE10_RUNTIMES
    assert "HANDLER = 'SIZE'" in sql and "PACKAGES" not in sql

    namespace: dict = {}
    exec(_dollar_body(_hint3_blocks("order_size_udf", "sql")[0]), namespace)
    size = namespace["size"]
    assert [size(a) for a in (0, 500, 999, 1000, 2999, 3000, None)] == [
        "small", "small", "small", "medium", "medium", "large", None]
    assert _expected("order_size_udf", "ORDER_SIZE(500)") == size(500)
    assert _expected("order_size_udf", "ORDER_SIZE(1000)") == size(1000)
    large = sum(size(int(p["amount"])) == "large" for p in _csv("raw_payments"))
    assert _expected("order_size_udf", "= 'large'") == str(large) == "3"


def test_payment_totals_hint_uses_snowpark_and_matches_the_csv():
    sql = _hint3_sql("payment_totals_proc")
    create = sql.index("CREATE OR REPLACE PROCEDURE LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS() "
                       "RETURNS STRING LANGUAGE PYTHON RUNTIME_VERSION = '")
    assert re.search(r"RUNTIME_VERSION = '([\d.]+)'", sql).group(1) in STAGE10_RUNTIMES
    assert "PACKAGES = ('SNOWFLAKE-SNOWPARK-PYTHON') HANDLER = 'RUN'" in sql
    assert "EXTERNAL_ACCESS_INTEGRATIONS" not in sql and "EXECUTE AS CALLER" not in sql
    assert sql.rstrip(" ;").endswith("CALL LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS()")
    assert create < sql.index("CALL ")

    body = _dollar_body(_hint3_blocks("payment_totals_proc", "sql")[0])
    compile(body, "build_payment_totals", "exec")
    for piece in ('session.table("LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS")', '.group_by("PAYMENT_METHOD")',
                  '.alias("TOTAL")', 'save_as_table("LEARN_SNOWFLAKE.WORK.PAYMENT_TOTALS", mode="overwrite")'):
        assert piece in body, piece

    payments = _csv("raw_payments")
    methods = {p["payment_method"] for p in payments}
    credit = sum(int(p["amount"]) for p in payments if p["payment_method"] == "credit_card")
    assert _expected("payment_totals_proc", "COUNT(*)") == str(len(methods)) == "4"
    assert _expected("payment_totals_proc", "'credit_card'") == str(credit) == "87100"


def test_customer_ltv_runs_in_its_own_uv_environment():
    item = _item("customer_ltv")
    rule = next(r for r in _rules("customer_ltv") if r["type"] == "python_script")
    assert rule.get("isolated") is True and "script" not in rule

    scaffold = (ROOT / item["exercise"]).read_text()
    meta = _script_metadata(scaffold)
    assert meta["requires-python"]
    assert any(d.startswith("snowflake-snowpark-python") for d in meta["dependencies"])
    assert 'os.environ.get("SNOWFLAKE_CONNECTION", "learn")' in scaffold
    assert "raise NotImplementedError" in scaffold

    solution = _hint3_blocks("customer_ltv", "python")
    assert len(solution) == 1
    solution = solution[0]
    assert _script_metadata(solution) == meta
    compile(solution, "customer_ltv.py", "exec")
    for piece in ('os.environ.get("SNOWFLAKE_CONNECTION", "learn")', '.config("connection_name", connection_name)',
                  '"LEARN_SNOWFLAKE.RAW.RAW_ORDERS"', '"LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS"', '.join(',
                  'save_as_table("LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV", mode="overwrite")', "session.close()"):
        assert piece in solution, piece
    assert "NotImplementedError" not in solution


def test_customer_ltv_expected_values_come_from_the_csvs():
    users = {o["id"]: o["user_id"] for o in _csv("raw_orders")}
    ltv: dict[str, int] = {}
    for p in _csv("raw_payments"):
        customer = users[p["order_id"]]
        ltv[customer] = ltv.get(customer, 0) + int(p["amount"])
    assert _expected("customer_ltv", "COUNT(*)") == str(len(ltv)) == "62"
    assert _expected("customer_ltv", "MAX(LIFETIME_VALUE)") == str(max(ltv.values())) == "9900"


def test_explore_orders_notebook_ships_three_python_cells():
    nb = json.loads(NOTEBOOK.read_text())
    assert nb["nbformat"] == 4
    cells = nb["cells"]
    assert [c["cell_type"] for c in cells] == ["code"] * 3
    sources = ["".join(c["source"]) for c in cells]
    for source in sources:
        compile(source, "cell", "exec")
    assert "get_active_session()" in sources[0]
    assert 'session.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")' in sources[1]
    assert ".plot" in sources[2]
    assert all(c["outputs"] == [] and c["execution_count"] is None for c in cells)


def test_push_notebook_hint_puts_the_notebook_into_a_live_version():
    sql = _hint3_sql("push_notebook")
    ws = "ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS"
    add = sql.index(f"{ws} ADD LIVE VERSION FROM LAST")
    put = sql.index("PUT FILE://EXERCISES/STAGE10/EXPLORE_ORDERS.IPYNB "
                    f"'{WORKSPACE.upper()}/VERSIONS/HEAD/NOTEBOOKS/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE")
    commit = sql.index(f"{ws} COMMIT")
    assert add < put < commit
    assert "CREATE WORKSPACE" not in sql and "OR REPLACE" not in sql
    rule = next(r for r in _rules("push_notebook") if r["type"] == "workspace_file_exists")
    assert rule["path"] == "notebooks/explore_orders.ipynb"


def test_stage10_python_bodies_survive_comment_removal():
    import io

    from snowflake.connector.util_text import split_statements

    for item_id in ("order_size_udf", "payment_totals_proc"):
        sql = "\n".join(_hint3_blocks(item_id, "sql"))
        body = _dollar_body(sql)
        stmts = [s for s, _ in split_statements(io.StringIO(sql), remove_comments=True)]
        create = next(s for s in stmts if s.startswith("CREATE OR REPLACE"))
        assert _dollar_body(create) == body, item_id


# ---------------------------------------------------------------------------
# Stage 11: dashboards
# ---------------------------------------------------------------------------

STAGE11 = ROOT / "exercises" / "stage11"
DASH_WORKSPACE = "LEARN_SNOWFLAKE.WORK.COURSE_WS"


def _hint3_json(item_id: str) -> dict:
    return json.loads(_hint3_blocks(item_id, "json")[0])


def _dash_with(datasources: dict) -> str:
    """The shipped scaffold with its datasources replaced, as a learner would leave the file."""
    dash = json.loads((STAGE11 / "orders.dash").read_text())
    dash["datasources"] = datasources
    return json.dumps(dash)


def _dash_after_hint3() -> str:
    """The scaffold text after doing literally what hint 3 says: replace the `{}` after the key with its block."""
    hint3 = (ROOT / _item("orders_dash")["hints"]).read_text().split("## Hint 3", 1)[1]
    assert '`"datasources":`' in hint3 and "keep the key" in hint3
    scaffold = (STAGE11 / "orders.dash").read_text()
    assert scaffold.count('"datasources": {}') == 1
    return scaffold.replace('"datasources": {}', '"datasources": ' + _hint3_blocks("orders_dash", "json")[0].strip())


def _run_dash_valid(tmp_path, monkeypatch, content: str, conn):
    from verifier import snowflake as sf

    def fake_fetch(conn_, workspace, path, dest):
        local = dest / Path(path).name
        local.write_text(content)
        return local

    monkeypatch.setattr(sf, "_fetch_workspace_file", fake_fetch)
    rule = next(r for r in _rules("orders_dash") if r["type"] == "dash_valid")
    return sf._check_dash_valid(sf.CheckContext(conn=conn, root=tmp_path), rule)


def test_orders_dash_scaffold_follows_revenue_pulse_and_ships_no_datasources():
    dash = json.loads((STAGE11 / "orders.dash").read_text())
    assert (dash["spec_version"], dash["spec_revision"], dash["version"]) == (2, 5, 2)
    assert dash["datasources"] == {} and "_todo" not in dash
    assert set(dash) == set(json.loads((ROOT / "setup/catch_up/files/orders.dash").read_text()))
    tiles = {t["tile_id"]: t for tab in dash["tabs"] for t in tab["tiles"]}
    assert {k: v["type"] for k, v in tiles.items()} == {
        "header": "text", "kpi-orders": "chart", "orders-by-month": "chart", "orders-by-status": "table"}
    assert tiles["kpi-orders"]["spec"]["usermeta"]["snowflake"]["chartType"] == "scorecard"
    assert tiles["orders-by-month"]["spec"]["mark"]["type"] == "line"
    assert [t["datasources"] for t in tiles.values() if "datasources" in t] == [
        ["ds-kpi-orders"], ["ds-orders-by-month"], ["ds-orders-by-status"]]
    positions = dash["layout"]["default"]["positions"]
    assert set(positions) == set(tiles)
    assert all(p["x"] + p["w"] <= 12 for p in positions.values())
    assert not (STAGE11 / "orders_app" / "pyproject.toml").exists()


def test_orders_dash_scaffold_fails_dash_valid_until_datasources_are_written(tmp_path, monkeypatch):
    from fakes import FakeConnection

    conn = FakeConnection()
    tests = _run_dash_valid(tmp_path, monkeypatch, (STAGE11 / "orders.dash").read_text(), conn)
    failed = [t for t in tests if not t.passed]
    assert len(failed) == 1 and failed[0].name.endswith("has the right shape")
    assert failed[0].message == "tile `kpi-orders` lists datasource `ds-kpi-orders`, which is not in datasources"
    assert conn.executed == []


def test_orders_dash_hint3_datasources_pass_dash_valid_and_match_the_catch_up_copy(tmp_path, monkeypatch):
    from fakes import FakeConnection

    datasources = _hint3_json("orders_dash")
    conn = FakeConnection({"SELECT * FROM (": (["N"], [(1,)])})
    tests = _run_dash_valid(tmp_path, monkeypatch, _dash_with(datasources), conn)
    assert all(t.passed for t in tests), [(t.name, t.message) for t in tests if not t.passed]
    assert [t.name for t in tests[1:4]] == [
        "dashboards/orders.dash is valid JSON", "dashboards/orders.dash has the right shape",
        "datasource ds-kpi-orders returns a row"]
    assert len(conn.executed) == 3
    solved = json.loads((ROOT / "setup/catch_up/files/orders.dash").read_text())
    assert solved == json.loads(_dash_with(datasources))


def test_orders_dash_hint3_applied_to_the_scaffold_text_is_valid_json():
    datasources = _hint3_json("orders_dash")
    assert json.loads(_dash_after_hint3())["datasources"] == datasources
    solved = json.loads((ROOT / "setup/catch_up/files/orders.dash").read_text())
    assert json.loads(_dash_after_hint3()) == solved


def test_orders_dash_datasources_read_only_the_dbt_marts_with_real_columns():
    datasources = _hint3_json("orders_dash")
    assert set(datasources) == {"ds-kpi-orders", "ds-orders-by-month", "ds-orders-by-status"}
    assert all(ds["type"] == "sql" and ds["columns"] for ds in datasources.values())
    tables = {t for ds in datasources.values() for t in re.findall(r"LEARN_SNOWFLAKE\.\w+\.\w+", ds["sql"])}
    assert tables == {"LEARN_SNOWFLAKE.DBT_PROD.ORDERS", "LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS"}
    assert "DATE_TRUNC('month', ORDER_DATE)" in datasources["ds-orders-by-month"]["sql"]
    status = " ".join(datasources["ds-orders-by-status"]["sql"].split())
    assert "ON c.CUSTOMER_ID = o.CUSTOMER_ID" in status
    # every column a datasource declares is the name its tile reads
    dash = json.loads((STAGE11 / "orders.dash").read_text())
    tiles = {t["tile_id"]: t for tab in dash["tabs"] for t in tab["tiles"]}
    assert [c["field"] for c in tiles["orders-by-status"]["spec"]["columns"]] == [
        c["name"] for c in datasources["ds-orders-by-status"]["columns"]]
    assert [c["name"] for c in datasources["ds-orders-by-month"]["columns"]] == ["ORDER_MONTH", "ORDERS"]


def test_dbt_mart_columns_used_by_stage11_exist_in_the_models():
    orders = (DBT_PROJECT / "models/staging/stg_orders.sql").read_text()
    for column in ("order_id", "customer_id", "order_date", "status"):
        assert column in orders, column
    assert "customer_id" in (DBT_PROJECT / "models/marts/customer_orders.sql").read_text()


def test_stage11_status_counts_in_the_lesson_match_the_seed_data():
    from collections import defaultdict

    orders = _csv("raw_orders")
    customers: dict[str, set] = defaultdict(set)
    for o in orders:
        customers[o["status"]].add(o["user_id"])
    counts = {s: (sum(o["status"] == s for o in orders), len(c)) for s, c in customers.items()}
    assert len(orders) == 99
    assert counts == {"completed": (67, 48), "shipped": (13, 13), "placed": (13, 13),
                      "returned": (4, 4), "return_pending": (2, 2)}
    months = [sum(o["order_date"].startswith(m) for o in orders) for m in ("2018-01", "2018-02", "2018-03", "2018-04")]
    assert months == [29, 27, 35, 8]
    lesson = (ROOT / "lessons/stage11/snowflake_dashboards.md").read_text()
    assert "29, 27, 35 and 8" in lesson and "`completed` has 67 orders from 48 customers" in lesson


def test_push_dash_ships_complete_and_uses_the_workspace_sequence():
    sql = " ".join((STAGE11 / "push_dash.sql").read_text().upper().split())
    ws = f"ALTER WORKSPACE {DASH_WORKSPACE}"
    add = sql.index(f"{ws} ADD LIVE VERSION FROM LAST")
    put = sql.index(f"PUT FILE://EXERCISES/STAGE11/ORDERS.DASH '{WORKSPACE.upper()}/VERSIONS/HEAD/DASHBOARDS/' "
                    "AUTO_COMPRESS = FALSE OVERWRITE = TRUE")
    commit = sql.index(f"{ws} COMMIT")
    assert add < put < commit
    assert "TODO" not in sql
    assert sql.index("USE ROLE ACCOUNTADMIN;") < sql.index("USE WAREHOUSE LEARN_WH;") < add
    rules = _rules("orders_dash")
    assert rules[0] == {"type": "run_file", "path": "exercises/stage11/push_dash.sql"}
    assert rules[1]["path"] == "dashboards/orders.dash"
    assert rules[2] == {"type": "dash_valid", "workspace": DASH_WORKSPACE, "path": "dashboards/orders.dash",
                        "min_tiles": 4}


def test_orders_app_files_ship_complete_for_the_warehouse_runtime():
    import ast

    app = (STAGE11 / "orders_app" / "streamlit_app.py").read_text()
    ast.parse(app)
    for piece in ("get_active_session()", "LEARN_SNOWFLAKE.DBT_PROD.ORDERS", "st.metric(", "st.bar_chart("):
        assert piece in app, piece
    env = yaml.safe_load((STAGE11 / "orders_app" / "environment.yml").read_text())
    assert env["channels"] == ["snowflake"]
    assert any(d.startswith("streamlit=") for d in env["dependencies"])
    assert not any(isinstance(d, dict) or d.startswith("pip") for d in env["dependencies"])
    assert sorted(p.name for p in (STAGE11 / "orders_app").iterdir()) == ["environment.yml", "streamlit_app.py"]


def test_orders_app_hint3_creates_the_app_and_guards_the_live_version():
    sql = "\n".join(_hint3_blocks("orders_app", "sql"))
    flat = " ".join(sql.split()).upper()
    stage = flat.index("CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.APPS")
    puts = [m.start() for m in re.finditer(r"\bPUT FILE://EXERCISES/STAGE11/ORDERS_APP/", flat)]
    create = flat.index("CREATE STREAMLIT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_APP "
                        "FROM '@LEARN_SNOWFLAKE.WORK.APPS/ORDERS_APP' MAIN_FILE = 'STREAMLIT_APP.PY' "
                        "QUERY_WAREHOUSE = LEARN_WH RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME'".upper())
    guard = flat.index("EXECUTE IMMEDIATE $$")
    add = flat.index("ALTER STREAMLIT LEARN_SNOWFLAKE.WORK.ORDERS_APP ADD LIVE VERSION FROM LAST")
    assert stage < min(puts) and len(puts) == 2 < create < guard < add
    assert 'DESCRIBE STREAMLIT LEARN_SNOWFLAKE.WORK.ORDERS_APP' in flat
    assert 'RESULT_SCAN(LAST_QUERY_ID())' in flat and "IF (LIVE = 0) THEN" in flat
    assert flat.count("AUTO_COMPRESS = FALSE OVERWRITE = TRUE;") == 2
    assert "OR REPLACE" not in flat and "COMPUTE_POOL" not in flat and "PYPROJECT" not in flat
    rules = _rules("orders_app")
    assert rules[0] == {"type": "run_file"}
    assert {r["path"] for r in rules if r["type"] == "stage_file_exists"} == {
        "orders_app/streamlit_app.py", "orders_app/environment.yml"}
    assert rules[-1] == {"type": "streamlit_exists", "name": "LEARN_SNOWFLAKE.WORK.ORDERS_APP",
                         "main_file": "streamlit_app.py", "runtime": "SYSTEM$WAREHOUSE_RUNTIME",
                         "query_warehouse": "LEARN_WH", "live_version": True}


def test_stage11_sql_files_start_as_accountadmin_on_learn_wh():
    for name in ("push_dash.sql", "orders_app.sql"):
        lines = [ln for ln in (STAGE11 / name).read_text().splitlines() if not ln.startswith("--") and ln.strip()]
        assert lines[:2] == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"], name


# ---------------------------------------------------------------------------
# Stage 12: sharing and open formats
# ---------------------------------------------------------------------------

STAGE12 = ROOT / "exercises" / "stage12"
ICEBERG = "LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG"


def test_iceberg_orders_rules_check_the_table_its_catalog_and_99_rows():
    rules = _rules("iceberg_orders")
    where = "SCHEMA LEARN_SNOWFLAKE.WORK"
    assert rules[0] == {"type": "run_file"}
    assert rules[1] == {"type": "object_exists", "show": "ICEBERG TABLES", "name": "ORDERS_ICEBERG", "in": where}
    assert rules[2] == {"type": "object_property", "show": "ICEBERG TABLES", "name": "ORDERS_ICEBERG", "in": where,
                        "column": "catalog_name", "expected": "SNOWFLAKE"}
    assert rules[3]["type"] == "query_value" and rules[3]["expected"] == "99" and ICEBERG in rules[3]["sql"]
    assert len(rules) == 4


def test_iceberg_rules_run_against_show_iceberg_tables_with_the_catalog_column():
    from fakes import FakeConnection
    from verifier import snowflake as sf

    show = "SHOW ICEBERG TABLES LIKE 'ORDERS_ICEBERG' IN SCHEMA LEARN_SNOWFLAKE.WORK"
    conn = FakeConnection({show: (["name", "external_volume_name", "catalog_name"],
                                  [("ORDERS_ICEBERG", "SNOWFLAKE_MANAGED", "SNOWFLAKE")])})
    ctx = sf.CheckContext(conn=conn, root=ROOT)
    tests = [t for r in _rules("iceberg_orders")[1:3] for t in sf.RULE_HANDLERS[r["type"]](ctx, r)]
    assert [t.passed for t in tests] == [True, True], [(t.name, t.message) for t in tests]
    assert conn.executed == [show, show]
    wrong = FakeConnection({show: (["name", "catalog_name"], [("ORDERS_ICEBERG", "MY_CATALOG")])})
    rule = _rules("iceberg_orders")[2]
    bad = sf.RULE_HANDLERS["object_property"](sf.CheckContext(conn=wrong, root=ROOT), rule)
    assert not bad[0].passed and "MY_CATALOG" in bad[0].message


def test_iceberg_orders_hint3_creates_with_columns_and_guards_the_insert():
    sql = _hint3_sql("iceberg_orders")
    create = sql.index(f"CREATE ICEBERG TABLE IF NOT EXISTS {ICEBERG} ( ID INTEGER, USER_ID INTEGER, ORDER_DATE DATE, STATUS VARCHAR )")
    clauses = sql.index("CATALOG = 'SNOWFLAKE' EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED';")
    insert = sql.index(f"INSERT INTO {ICEBERG} SELECT ID, USER_ID, ORDER_DATE, STATUS FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS "
                       f"WHERE NOT EXISTS (SELECT 1 FROM {ICEBERG});")
    count = sql.index(f"SELECT COUNT(*) AS N FROM {ICEBERG};")
    assert create < clauses < insert < count
    assert "OR REPLACE" not in sql and "AS SELECT" not in sql
    assert sql.rstrip().endswith(f"SELECT COUNT(*) AS N FROM {ICEBERG};")


def test_iceberg_orders_exercise_scaffold_and_catch_up_match_hint3():
    text = (STAGE12 / "iceberg_orders.sql").read_text()
    lines = [ln for ln in text.splitlines() if not ln.startswith("--") and ln.strip()]
    assert lines == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    assert text.count("-- TODO:") == 3
    catch_up = " ".join((ROOT / "setup/catch_up/stage12.sql").read_text().split())
    hint = " ".join((ROOT / "hints/stage12/iceberg_orders.md").read_text().split("## Hint 3", 1)[1].split())
    for stmt in catch_up.split("USE WAREHOUSE LEARN_WH;", 1)[1].split(";")[:2]:
        assert stmt.strip() + ";" in hint


def test_stage12_quiz_does_not_make_the_correct_option_the_longest_every_time():
    data = yaml.safe_load((ROOT / "quiz/stage12.yaml").read_text())
    qs = data["questions"]
    longest = sum(max(q["options"], key=lambda k: len(q["options"][k])) == q["answer"] for q in qs)
    shortest = sum(min(q["options"], key=lambda k: len(q["options"][k])) == q["answer"] for q in qs)
    assert len(qs) == 10 and longest <= 2 and shortest <= 2
    assert {q["answer"] for q in qs} == {"a", "b", "c", "d"}


def test_refresh_lessons_sit_in_stages_0_and_12_and_add_no_exercise():
    stages = {s["id"]: s for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"]}
    for stage_id, lesson, exercises in (("stage_0_orientation", "snowsight_map", 3), ("stage_12_sharing", "horizon_catalog", 1)):
        items = stages[stage_id]["items"]
        assert lesson in [it["id"] for it in items], lesson
        assert sum(it["type"] == "exercise" for it in items) == exercises, stage_id
    qs = yaml.safe_load((ROOT / "quiz/stage0.yaml").read_text())["questions"]
    assert len(qs) == 6 and {q["answer"] for q in qs} == {"a", "b", "c", "d"}
    for stage_id, lesson in (("stage_0_orientation", "snowsight_map"), ("stage_12_sharing", "horizon_catalog")):
        quiz = "quiz/stage0.yaml" if stage_id.startswith("stage_0") else "quiz/stage12.yaml"
        assert sum(q["related_item"] == lesson for q in yaml.safe_load((ROOT / quiz).read_text())["questions"]) == 2


def test_lesson_only_stages_13_and_14_have_no_exercises_and_a_balanced_quiz():
    stages = {s["id"]: s for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"]}
    for stage_id, quiz, count in (("stage_13_cortex_ai", "quiz/stage13.yaml", 8), ("stage_14_as_code", "quiz/stage14.yaml", 6)):
        items = stages[stage_id]["items"]
        assert [it["type"] for it in items] == ["lesson"] * 3, stage_id
        assert {it["quiz"] for it in items} == {quiz}, stage_id
        qs = yaml.safe_load((ROOT / quiz).read_text())["questions"]
        assert len(qs) == count, quiz
        assert {q["answer"] for q in qs} == {"a", "b", "c", "d"}, quiz
        for q in qs:
            sizes = {k: len(v) for k, v in q["options"].items()}
            assert sorted(q["options"]) == ["a", "b", "c", "d"], q["id"]
            assert min(sizes.values()) < sizes[q["answer"]] < max(sizes.values()), q["id"]
            assert q["related_item"] in {it["id"] for it in items}, q["id"]
    for it in stages["stage_13_cortex_ai"]["items"]:
        text = (ROOT / it["file"].replace(".html", ".md")).read_text()
        assert "Do not run this on a trial without a card" in text, it["id"]


# ---------------------------------------------------------------------------
# Stage 15: observability
# ---------------------------------------------------------------------------

STAGE15 = ROOT / "exercises" / "stage15"
WORK = "LEARN_SNOWFLAKE.WORK"


def test_stage15_has_three_lessons_and_two_exercises_in_order():
    stage = next(s for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] if s["id"] == "stage_15_observability")
    assert stage["title"] == "Stage 15 \u2014 Observability"
    assert [(it["id"], it["type"]) for it in stage["items"]] == [
        ("alerts", "lesson"), ("alert_on_orders", "exercise"),
        ("event_tables_and_logging", "lesson"), ("log_from_udf", "exercise"),
        ("performance_and_trust", "lesson")]
    assert {it["quiz"] for it in stage["items"] if it["type"] == "exercise"} == {"quiz/stage15.yaml"}


def test_alert_on_orders_rules_check_the_alert_its_state_and_the_logged_row():
    rules = _rules("alert_on_orders")
    where = f"SCHEMA {WORK}"
    assert rules[0] == {"type": "run_file"}
    assert rules[1] == {"type": "object_exists", "show": "ALERTS", "name": "ORDERS_ALERT", "in": where}
    assert rules[2] == {"type": "object_property", "show": "ALERTS", "name": "ORDERS_ALERT", "in": where,
                        "column": "state", "expected": "suspended"}
    assert rules[3]["type"] == "query_value" and rules[3]["expected"] == "yes"
    assert f"{WORK}.ALERT_LOG" in rules[3]["sql"] and rules[3]["wait_seconds"] > 0 and rules[3]["poll_seconds"] > 0
    assert len(rules) == 4


def test_log_from_udf_rules_wait_for_event_table_rows_and_compare_with_sysdate():
    rules = _rules("log_from_udf")
    assert rules[0] == {"type": "run_file"}
    assert [r["type"] for r in rules[1:]] == ["query_value", "query_value"]
    for rule, record_type in zip(rules[1:], ("LOG", "SPAN_EVENT")):
        assert rule["expected"] == "yes" and rule["wait_seconds"] >= 90 and rule["poll_seconds"] > 0
        sql = " ".join(rule["sql"].split())
        assert "FROM SNOWFLAKE.TELEMETRY.EVENTS" in sql and f"RECORD_TYPE = '{record_type}'" in sql
        assert "LIKE 'LOG_ORDER_SIZE%'" in sql and "SYSDATE()" in sql and "CURRENT_TIMESTAMP" not in sql
        assert "COUNT(*) >= 1" in sql
    assert "SCOPE['name'] = 'order_logger'" in rules[1]["sql"]


def test_stage15_exercises_are_todo_scaffolds_that_start_as_accountadmin_on_learn_wh():
    for name, todos in (("alert_on_orders", 4), ("log_from_udf", 4)):
        text = (STAGE15 / f"{name}.sql").read_text()
        lines = [ln for ln in text.splitlines() if not ln.startswith("--") and ln.strip()]
        assert lines == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"], name
        assert text.count("-- TODO:") == todos, name


def test_alert_on_orders_hint3_creates_runs_once_and_suspends_without_resuming():
    sql = _hint3_sql("alert_on_orders")
    table = sql.index(f"CREATE TABLE IF NOT EXISTS {WORK}.ALERT_LOG")
    create = sql.index(f"CREATE ALERT IF NOT EXISTS {WORK}.ORDERS_ALERT WAREHOUSE = LEARN_WH SCHEDULE = '60 MINUTE'")
    run = sql.index(f"EXECUTE ALERT {WORK}.ORDERS_ALERT;")
    suspend = sql.index(f"ALTER ALERT {WORK}.ORDERS_ALERT SUSPEND;")
    assert table < create < run < suspend
    assert "RESUME" not in sql and "OR REPLACE" not in sql
    assert "HAVING COUNT(*) > 50" in sql and "LEARN_SNOWFLAKE.RAW.RAW_ORDERS" in sql


def test_log_from_udf_hint3_sets_the_levels_after_the_create_then_calls_and_reads():
    sql = _hint3_sql("log_from_udf")
    create = sql.index(f"CREATE OR REPLACE FUNCTION {WORK}.LOG_ORDER_SIZE(AMOUNT NUMBER)")
    log_level = sql.index(f"ALTER FUNCTION {WORK}.LOG_ORDER_SIZE(NUMBER) SET LOG_LEVEL = INFO;")
    trace_level = sql.index(f"ALTER FUNCTION {WORK}.LOG_ORDER_SIZE(NUMBER) SET TRACE_LEVEL = ON_EVENT;")
    call = sql.index(f"SELECT {WORK}.LOG_ORDER_SIZE(AMOUNT)")
    read = sql.index("FROM SNOWFLAKE.TELEMETRY.EVENTS")
    assert create < log_level < trace_level < call < read
    assert "LIMIT 5;" in sql[call:read] and "SYSDATE()" in sql and "CURRENT_TIMESTAMP" not in sql
    assert 'LOGGING.GETLOGGER("ORDER_LOGGER")' in sql and 'TELEMETRY.ADD_EVENT("SIZED_ORDER"' in sql


def test_stage15_catch_up_matches_the_hints_and_leaves_the_alert_suspended():
    text = (ROOT / "setup/catch_up/stage15.sql").read_text()
    flat = " ".join(text.split())
    header = text.splitlines()[0]
    assert header.startswith("--") and "stage14.sql" in header
    assert "OR REPLACE" not in flat.upper()
    assert f"CREATE ALERT IF NOT EXISTS {WORK}.ORDERS_ALERT" in flat
    assert flat.index(f"CREATE ALERT IF NOT EXISTS {WORK}.ORDERS_ALERT") < flat.index(f"ALTER ALERT {WORK}.ORDERS_ALERT SUSPEND;")
    code = "\n".join(ln for ln in text.splitlines() if not ln.startswith("--")).upper()
    assert "RESUME" not in code and "EXECUTE ALERT" not in code
    assert f"CREATE FUNCTION IF NOT EXISTS {WORK}.LOG_ORDER_SIZE(amount NUMBER)" in flat
    for stmt in (f"ALTER FUNCTION {WORK}.LOG_ORDER_SIZE(NUMBER) SET LOG_LEVEL = INFO;",
                 f"ALTER FUNCTION {WORK}.LOG_ORDER_SIZE(NUMBER) SET TRACE_LEVEL = ON_EVENT;"):
        assert stmt in flat
    hint_alert = " ".join((ROOT / "hints/stage15/alert_on_orders.md").read_text().split("## Hint 3", 1)[1].split())
    hint_udf = " ".join((ROOT / "hints/stage15/log_from_udf.md").read_text().split("## Hint 3", 1)[1].split())
    for stmt in (f"CREATE TABLE IF NOT EXISTS {WORK}.ALERT_LOG (FIRED_AT TIMESTAMP_LTZ, ORDERS NUMBER);",
                 "SCHEDULE = '60 MINUTE' IF (EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS HAVING COUNT(*) > 50))"):
        assert stmt in flat and stmt in hint_alert
    handler = flat.split("AS $$", 1)[1].split("$$;", 1)[0].strip()
    assert handler in hint_udf


def test_stage15_quiz_has_eight_balanced_questions():
    qs = yaml.safe_load((ROOT / "quiz/stage15.yaml").read_text())["questions"]
    items = {it["id"] for it in _items()}
    assert [q["id"] for q in qs] == [f"stage15_0{n}" for n in range(1, 9)]
    assert sorted(q["answer"] for q in qs) == list("aabbccdd")
    for q in qs:
        sizes = {k: len(v) for k, v in q["options"].items()}
        assert sorted(q["options"]) == ["a", "b", "c", "d"], q["id"]
        assert min(sizes.values()) < sizes[q["answer"]] < max(sizes.values()), q["id"]
        assert q["related_item"] in items, q["id"]


def test_stage15_lessons_end_with_docs_links():
    for name in ("alerts", "event_tables_and_logging", "performance_and_trust"):
        text = (ROOT / f"lessons/stage15/{name}.md").read_text()
        assert "## Further reading" in text and "https://docs.snowflake.com/" in text.split("## Further reading", 1)[1], name


# ---------------------------------------------------------------------------
# Stage 16: machine learning
# ---------------------------------------------------------------------------

STAGE16 = ROOT / "exercises" / "stage16"


def _flat(text: str) -> str:
    return " ".join(text.split())


def test_stage16_has_three_lessons_and_three_exercises_in_order():
    stage = next(s for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] if s["id"] == "stage_16_machine_learning")
    assert stage["title"] == "Stage 16 \u2014 Machine learning"
    assert [(it["id"], it["type"]) for it in stage["items"]] == [
        ("ml_functions", "lesson"), ("forecast_orders", "exercise"), ("detect_anomalies", "exercise"),
        ("model_registry_and_experiments", "lesson"), ("register_model", "exercise"),
        ("features_and_insights", "lesson")]
    assert {it["quiz"] for it in stage["items"] if it["type"] == "exercise"} == {"quiz/stage16.yaml"}


def test_forecast_orders_rules_check_the_model_its_14_rows_and_its_columns():
    rules = _rules("forecast_orders")
    assert rules[0] == {"type": "run_file"}
    assert rules[1] == {"type": "object_exists", "show": "SNOWFLAKE.ML.FORECAST", "name": "ORDERS_FORECAST",
                        "in": f"SCHEMA {WORK}"}
    assert [r["type"] for r in rules] == ["run_file", "object_exists", "query_value", "query_value"]
    assert f"FROM {WORK}.ORDERS_FORECAST_RESULT" in rules[2]["sql"] and rules[2]["expected"] == "14"
    cols = _flat(rules[3]["sql"])
    assert "COLUMN_NAME IN ('TS', 'FORECAST', 'LOWER_BOUND', 'UPPER_BOUND')" in cols and rules[3]["expected"] == "4"


def test_detect_anomalies_rules_check_the_model_the_column_and_the_rows():
    rules = _rules("detect_anomalies")
    assert rules[0] == {"type": "run_file"}
    assert rules[1] == {"type": "object_exists", "show": "SNOWFLAKE.ML.ANOMALY_DETECTION", "name": "ORDERS_ANOMALY",
                        "in": f"SCHEMA {WORK}"}
    assert [r["type"] for r in rules] == ["run_file", "object_exists", "query_value", "query_value"]
    assert "TABLE_NAME = 'ORDER_ANOMALIES'" in _flat(rules[2]["sql"]) and "COLUMN_NAME = 'IS_ANOMALY'" in _flat(rules[2]["sql"])
    assert rules[2]["expected"] == "1"
    assert "COUNT(*) >= 100" in rules[3]["sql"] and rules[3]["expected"] == "yes"


def test_register_model_rules_run_the_script_isolated_and_check_model_experiment_and_run():
    rules = _rules("register_model")
    assert rules[0] == {"type": "python_script", "isolated": True}
    where = f"SCHEMA {WORK}"
    assert rules[1] == {"type": "object_exists", "show": "MODELS", "name": "ORDER_MODEL", "in": where}
    assert rules[2] == {"type": "object_exists", "show": "EXPERIMENTS", "name": "ORDER_EXPERIMENT", "in": where}
    assert rules[3] == {"type": "object_text", "show": "EXPERIMENTS", "name": "ORDER_EXPERIMENT", "in": where,
                        "column": "runs", "contains": "run_"}
    assert len(rules) == 4


def test_stage16_sql_exercises_are_todo_scaffolds_that_start_as_accountadmin_on_learn_wh():
    for name, todos in (("forecast_orders", 3), ("detect_anomalies", 5)):
        text = (STAGE16 / f"{name}.sql").read_text()
        lines = [ln for ln in text.splitlines() if not ln.startswith("--") and ln.strip()]
        assert lines == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"], name
        assert text.count("-- TODO:") == todos, name


def test_forecast_orders_hint3_makes_the_view_then_the_model_then_the_14_row_table():
    sql = _flat(_hint3_sql("forecast_orders"))
    view = sql.index(f"CREATE OR REPLACE VIEW {WORK}.DAILY_ORDER_TOTALS AS")
    model = sql.index(f"CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS {WORK}.ORDERS_FORECAST(")
    table = sql.index(f"CREATE OR REPLACE TABLE {WORK}.ORDERS_FORECAST_RESULT AS")
    assert view < model < table
    assert "O_ORDERDATE::TIMESTAMP_NTZ AS TS, SUM(O_TOTALPRICE) AS TOTAL" in sql
    assert "FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS GROUP BY O_ORDERDATE;" in sql
    assert f"INPUT_DATA => TABLE({WORK}.DAILY_ORDER_TOTALS), TIMESTAMP_COLNAME => 'TS', TARGET_COLNAME => 'TOTAL');" in sql
    assert f"TABLE({WORK}.ORDERS_FORECAST!FORECAST(FORECASTING_PERIODS => 14))" in sql
    assert "LEARN_SNOWFLAKE.RAW" not in sql


def test_detect_anomalies_hint3_splits_by_date_trains_unlabeled_and_detects_on_the_later_days():
    sql = _flat(_hint3_sql("detect_anomalies"))
    order = [sql.index(s) for s in (
        f"CREATE OR REPLACE VIEW {WORK}.DAILY_ORDER_TOTALS AS", f"CREATE OR REPLACE VIEW {WORK}.ORDER_TOTALS_TRAIN AS",
        f"CREATE OR REPLACE VIEW {WORK}.ORDER_TOTALS_TEST AS",
        f"CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION {WORK}.ORDERS_ANOMALY(",
        f"CREATE OR REPLACE TABLE {WORK}.ORDER_ANOMALIES AS")]
    assert order == sorted(order)
    assert "WHERE TS < '1998-01-01'::TIMESTAMP_NTZ;" in sql and "WHERE TS >= '1998-01-01'::TIMESTAMP_NTZ;" in sql
    assert f"INPUT_DATA => TABLE({WORK}.ORDER_TOTALS_TRAIN), TIMESTAMP_COLNAME => 'TS', TARGET_COLNAME => 'TOTAL', LABEL_COLNAME => '');" in sql
    assert f"{WORK}.ORDERS_ANOMALY!DETECT_ANOMALIES( INPUT_DATA => TABLE({WORK}.ORDER_TOTALS_TEST)" in sql


def test_register_model_is_an_isolated_pep723_script_and_the_course_env_stays_without_the_package():
    scaffold = (STAGE16 / "register_model.py").read_text()
    meta = _script_metadata(scaffold)
    assert meta["requires-python"] == ">=3.11,<3.13"
    assert any(d.startswith("snowflake-ml-python") for d in meta["dependencies"])
    assert any(d.startswith("scikit-learn") for d in meta["dependencies"])
    assert 'os.environ.get("SNOWFLAKE_CONNECTION", "learn")' in scaffold and "raise NotImplementedError" in scaffold
    assert scaffold.count("# TODO:") == 1
    compile(scaffold, "register_model.py", "exec")
    for name in ("pyproject.toml", "uv.lock"):
        assert "snowflake-ml-python" not in (ROOT / name).read_text(), name

    solution = _hint3_blocks("register_model", "python")[0]
    assert _script_metadata(solution) == meta
    compile(solution, "register_model.py", "exec")
    for piece in ('Registry(session=session, database_name="LEARN_SNOWFLAKE", schema_name="WORK")',
                  'model_name="ORDER_MODEL"', 'version_name="V" + stamp', 'target_platforms=["WAREHOUSE"]',
                  'exp.set_experiment("ORDER_EXPERIMENT")', 'exp.start_run("run_" + stamp)', "exp.log_param(", "exp.log_metric(",
                  'session.use_database("LEARN_SNOWFLAKE")', 'session.use_schema("WORK")', "session.close()"):
        assert piece in solution, piece
    assert "NotImplementedError" not in solution and "conda_dependencies" not in solution


def test_stage16_catch_up_matches_the_hints_and_trains_each_model_once():
    text = (ROOT / "setup/catch_up/stage16.sql").read_text()
    flat = _flat(text)
    header = text.splitlines()[0]
    assert header.startswith("--") and "stage15.sql" in header
    code = _flat("\n".join(ln for ln in text.splitlines() if not ln.startswith("--")))
    assert "register_model.py" in text
    # Only views are replaced; the models and tables are created once.
    assert re.sub(r"CREATE OR REPLACE VIEW", "", code.upper()).count("OR REPLACE") == 0
    assert f"CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS {WORK}.ORDERS_FORECAST(" in flat
    assert f"CREATE TABLE IF NOT EXISTS {WORK}.ORDERS_FORECAST_RESULT AS" in flat
    assert f"SHOW SNOWFLAKE.ML.ANOMALY_DETECTION LIKE 'ORDERS_ANOMALY' IN SCHEMA {WORK};" in flat
    assert flat.index("SHOW SNOWFLAKE.ML.ANOMALY_DETECTION") < flat.index("IF (found = 0) THEN CREATE SNOWFLAKE.ML.ANOMALY_DETECTION")
    assert f"CREATE TABLE IF NOT EXISTS {WORK}.ORDER_ANOMALIES AS" in flat
    for name in ("forecast_orders", "detect_anomalies"):
        hint = _flat(_hint3_sql(name))
        for stmt in re.findall(r"CREATE OR REPLACE VIEW [^;]+;", hint):
            assert stmt in flat, stmt
    forecast_hint = _flat(_hint3_sql("forecast_orders"))
    anomaly_hint = _flat(_hint3_sql("detect_anomalies"))
    assert forecast_hint.split("CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS", 1)[1].split(";", 1)[0] in flat
    assert anomaly_hint.split("CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION", 1)[1].split(";", 1)[0] in flat
    assert anomaly_hint.split("CREATE OR REPLACE TABLE", 1)[1].split(" AS ", 1)[1] in flat


def test_stage16_quiz_has_eight_balanced_questions():
    qs = yaml.safe_load((ROOT / "quiz/stage16.yaml").read_text())["questions"]
    items = {it["id"] for it in _items()}
    assert [q["id"] for q in qs] == [f"stage16_0{n}" for n in range(1, 9)]
    assert sorted(q["answer"] for q in qs) == list("aabbccdd")
    for q in qs:
        sizes = {k: len(v) for k, v in q["options"].items()}
        assert sorted(q["options"]) == ["a", "b", "c", "d"], q["id"]
        assert min(sizes.values()) < sizes[q["answer"]] < max(sizes.values()), q["id"]
        assert q["related_item"] in items, q["id"]


def test_stage16_lessons_end_with_docs_links_and_carry_drawings():
    for name in ("ml_functions", "model_registry_and_experiments", "features_and_insights"):
        text = (ROOT / f"lessons/stage16/{name}.md").read_text()
        assert "## Further reading" in text and "https://docs.snowflake.com/" in text.split("## Further reading", 1)[1], name
        assert "![" in text, name
        assert "Machine learning >" in text, name


# ---------------------------------------------------------------------------
# Stage 17: beyond SQL
# ---------------------------------------------------------------------------

STAGE17 = ROOT / "exercises" / "stage17"


def test_stage17_has_five_lessons_and_two_exercises_in_order():
    stage = next(s for s in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] if s["id"] == "stage_17_beyond_sql")
    assert stage["title"] == "Stage 17 \u2014 Beyond SQL"
    assert [(it["id"], it["type"]) for it in stage["items"]] == [
        ("snowpark_connect_for_spark", "lesson"), ("spark_on_snowflake", "exercise"),
        ("code_bundles", "lesson"), ("code_bundle", "exercise"),
        ("postgres", "lesson"), ("ingestion_beyond_copy", "lesson"), ("apps_and_containers", "lesson")]
    assert {it["quiz"] for it in stage["items"] if it["type"] == "exercise"} == {"quiz/stage17.yaml"}


def test_spark_and_code_bundle_checks_use_the_group_count_from_the_seed_data():
    statuses = {r["status"] for r in _csv("raw_orders")}
    total = len(_csv("raw_orders"))
    assert (len(statuses), total) == (5, 99)
    spark = _rules("spark_on_snowflake")
    assert spark[0] == {"type": "python_script", "isolated": True}
    assert [r["type"] for r in spark] == ["python_script", "query_value", "query_value"]
    assert f"FROM {WORK}.ORDERS_BY_STATUS" in spark[1]["sql"] and spark[1]["expected"] == str(len(statuses))
    assert "SUM(ORDERS)" in spark[2]["sql"] and spark[2]["expected"] == str(total)
    bundle = _rules("code_bundle")
    assert [r["type"] for r in bundle] == ["run_file", "last_result", "query_value", "query_value"]
    assert bundle[1] == {"type": "last_result", "columns": ["RETURN_VALUE"], "min_rows": 1}
    shown = _flat(bundle[2]["sql"])
    assert f"SHOW CODE BUNDLES IN SCHEMA {WORK};" in shown and "\"name\" = 'ORDER_REPORT'" in shown
    assert bundle[2]["expected"] == "yes"
    assert f"FROM {WORK}.ORDER_REPORT_RESULT" in bundle[3]["sql"] and bundle[3]["expected"] == str(len(statuses))


def test_spark_exercise_is_an_isolated_pep723_script_and_the_course_env_stays_without_the_package():
    scaffold = (STAGE17 / "spark_on_snowflake.py").read_text()
    meta = _script_metadata(scaffold)
    assert meta["requires-python"] == ">=3.11,<3.13"
    assert meta["dependencies"] == ["snowpark-connect[jdk]", "pyspark==3.5.6"]
    assert 'os.environ.get("SNOWFLAKE_CONNECTION", "learn")' in scaffold and "raise NotImplementedError" in scaffold
    assert scaffold.count("# TODO:") == 1
    compile(scaffold, "spark_on_snowflake.py", "exec")
    for name in ("pyproject.toml", "uv.lock"):
        assert "snowpark-connect" not in (ROOT / name).read_text(), name

    solution = _hint3_blocks("spark_on_snowflake", "python")[0]
    assert _script_metadata(solution) == meta
    compile(solution, "spark_on_snowflake.py", "exec")
    assert solution.index("from snowflake import snowpark_connect") < solution.index("from pyspark")
    for piece in ('spark.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")', 'F.count("*").alias("ORDERS")',
                  '.write.mode("overwrite").saveAsTable("LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS")', "spark.stop()"):
        assert piece in solution, piece
    assert "NotImplementedError" not in solution


def test_code_bundle_scaffold_ships_two_files_with_one_gap_each_and_a_sql_todo_file():
    sql = (STAGE17 / "code_bundle.sql").read_text()
    lines = [ln for ln in sql.splitlines() if not ln.startswith("--") and ln.strip()]
    assert lines == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    assert sql.count("-- TODO:") == 4
    main_py = (STAGE17 / "order_report" / "main.py").read_text()
    compile(main_py, "main.py", "exec")
    assert main_py.count("# TODO:") == 1 and "raise NotImplementedError" in main_py
    spec = yaml.safe_load((STAGE17 / "order_report" / "code_bundle.yml").read_text())
    assert spec["bundle"]["compute_type"] is None
    assert {k: v for k, v in spec["bundle"].items() if k != "compute_type"} == {
        "type": "custom", "language": "python", "compute_options": {"runtime_version": "3.11"}}


def test_code_bundle_hint3_puts_both_files_then_replaces_the_bundle_and_runs_it_last():
    sql = _flat(_hint3_sql("code_bundle"))
    stage = sql.index(f"CREATE STAGE IF NOT EXISTS {WORK}.BUNDLES;")
    puts = [m.start() for m in re.finditer(r"\bPUT FILE://", sql)]
    create = sql.index(f"CREATE OR REPLACE CODE BUNDLE {WORK}.ORDER_REPORT FROM '@{WORK}.BUNDLES/ORDER_REPORT'")
    run = sql.index(f"EXECUTE CODE BUNDLE {WORK}.ORDER_REPORT ENTRYPOINT = 'MAIN.PY:RUN'")
    assert len(puts) == 2 and stage < min(puts) and max(puts) < create < run
    assert sql.count("AUTO_COMPRESS = FALSE OVERWRITE = TRUE") == 2
    assert sql.endswith("ENTRYPOINT = 'MAIN.PY:RUN';")
    assert "LEARN_SNOWFLAKE.RAW" not in sql

    main_py = _hint3_blocks("code_bundle", "python")[0]
    compile(main_py, "main.py", "exec")
    assert 'save_as_table("LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT", mode="overwrite")' in main_py
    assert "NotImplementedError" not in main_py and "get_active_session()" in main_py
    spec = yaml.safe_load(_hint3_blocks("code_bundle", "yaml")[0])
    assert spec == {"bundle": {"type": "custom", "compute_type": "warehouse", "language": "python",
                               "compute_options": {"runtime_version": "3.11"}}}
    assert (ROOT / "setup/catch_up/files/order_report/main.py").read_text().rstrip().endswith('return f"{total} orders"')


def test_stage17_catch_up_matches_the_hints_and_creates_the_bundle_only_if_missing():
    text = (ROOT / "setup/catch_up/stage17.sql").read_text()
    code = _flat("\n".join(ln for ln in text.splitlines() if not ln.startswith("--")))
    assert text.splitlines()[0].startswith("--") and "stage16.sql" in text.splitlines()[0]
    assert "OR REPLACE" not in code.upper()
    for table in ("ORDERS_BY_STATUS", "ORDER_REPORT_RESULT"):
        assert (f"CREATE TABLE IF NOT EXISTS {WORK}.{table} AS SELECT STATUS, COUNT(*) AS ORDERS "
                "FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS GROUP BY STATUS;") in code
    assert f"CREATE CODE BUNDLE IF NOT EXISTS {WORK}.ORDER_REPORT FROM '@{WORK}.BUNDLES/order_report';" in code
    assert "EXECUTE CODE BUNDLE" not in code
    # The catch-up uploads finished copies, not the exercise scaffold with its gaps.
    assert "PUT file://setup/catch_up/files/order_report/main.py" in code and "exercises/stage17" not in code
    spec = yaml.safe_load((ROOT / "setup/catch_up/files/order_report/code_bundle.yml").read_text())
    assert spec == yaml.safe_load(_hint3_blocks("code_bundle", "yaml")[0])
    hint_main = _hint3_blocks("code_bundle", "python")[0]
    assert (ROOT / "setup/catch_up/files/order_report/main.py").read_text().split('"""', 2)[2].strip() == hint_main.strip()


def test_stage17_quiz_has_eight_balanced_questions():
    qs = yaml.safe_load((ROOT / "quiz/stage17.yaml").read_text())["questions"]
    items = {it["id"] for it in _items()}
    assert [q["id"] for q in qs] == [f"stage17_0{n}" for n in range(1, 9)]
    assert sorted(q["answer"] for q in qs) == list("aabbccdd")
    for q in qs:
        sizes = {k: len(v) for k, v in q["options"].items()}
        assert sorted(q["options"]) == ["a", "b", "c", "d"], q["id"]
        assert min(sizes.values()) < sizes[q["answer"]] < max(sizes.values()), q["id"]
        assert q["related_item"] in items, q["id"]


def test_stage17_lessons_end_with_docs_links_carry_drawings_and_use_live_menu_labels():
    labels = {"snowpark_connect_for_spark": "Monitoring > Spark", "code_bundles": "Transformation > Code bundles",
              "postgres": "Manage > Postgres", "ingestion_beyond_copy": "Ingestion > Openflow",
              "apps_and_containers": "Monitoring > Services & jobs"}
    for name, label in labels.items():
        text = (ROOT / f"lessons/stage17/{name}.md").read_text()
        assert "## Further reading" in text and "https://docs.snowflake.com/" in text.split("## Further reading", 1)[1], name
        assert "![" in text, name
        assert label in text, name
    spark = (ROOT / "lessons/stage17/snowpark_connect_for_spark.md").read_text()
    assert "https://github.com/marks-mentorships/learn_spark" in spark and "3.10 to 3.12" in spark
    assert "RETURN_VALUE" in (ROOT / "lessons/stage17/code_bundles.md").read_text()


def test_phase6_lessons_each_show_existing_drawings_with_alt_text():
    lessons = ["stage0/snowsight_map", "stage12/horizon_catalog", "stage15/alerts", "stage15/event_tables_and_logging",
               "stage15/performance_and_trust", "stage16/ml_functions", "stage16/model_registry_and_experiments",
               "stage16/features_and_insights", "stage17/snowpark_connect_for_spark", "stage17/code_bundles",
               "stage17/ingestion_beyond_copy", "stage17/postgres", "stage17/apps_and_containers"]
    for lesson in lessons:
        text = (ROOT / f"lessons/{lesson}.md").read_text()
        found = re.findall(r"!\[([^\]]+)\]\(\.\./\.\./(images/[^)]+\.png)\)", text)
        assert found, lesson
        for alt, path in found:
            assert (ROOT / path).is_file(), path
            assert path.startswith(f"images/{lesson}/"), path
            assert len(alt.split()) >= 8, path
