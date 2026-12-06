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


def test_every_lesson_page_has_a_title_and_the_chat_include():
    lessons = {item["file"] for item in _items() if item["type"] == "lesson"}
    lessons |= {item["lesson"] for item in _exercises()}
    for rel in sorted(lessons):
        html = (ROOT / rel).read_text()
        assert "<title>" in html, f"{rel} has no <title>"
        assert "assets/ask.js" in html, f"{rel} has no chat include"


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
    from cli.curriculum import CURRICULUM
    from quiz.loader import load_topics_for_items

    with_quiz = [it for it in CURRICULUM if it.quiz_path]
    assert len(with_quiz) == 46
    topics = load_topics_for_items(with_quiz)
    assert len(topics) == 10
    assert [len(t.questions) for t in topics] == [4, 6, 6, 6, 6, 6, 6, 8, 8, 8]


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


def test_raw_data_files_are_copies_of_the_dbt_seeds():
    for name in ("raw_customers", "raw_orders", "raw_payments"):
        copy = ROOT / "data" / f"{name}.csv"
        seed = ROOT.parent / "dbt" / "data" / f"{name}.csv"
        assert copy.read_bytes() == seed.read_bytes(), name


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


STAGE8 = ("mask_email", "row_access", "tag_masking", "classify", "data_metrics")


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

    dmf = sqls["data_metrics"]
    assert dmf.index("SET DATA_METRIC_SCHEDULE = 'TRIGGER_ON_CHANGES'") < dmf.index("EXECUTE IMMEDIATE $$")
    for name, var in (("NULL_COUNT", "NULLS"), ("DUPLICATE_COUNT", "DUPES")):
        assert f"IF ({var} = 0) THEN ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII " \
               f"ADD DATA METRIC FUNCTION SNOWFLAKE.CORE.{name} ON (EMAIL)" in dmf, name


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
