import re
from pathlib import Path

import learn_engine.app
import pytest
import yaml
from learn_engine import Course
from learn_engine.exercises import reset_exercise
from typer.testing import CliRunner

from cli import main as cli_main
from tests.engine.fakes import FakeConnection

ROOT = Path(__file__).resolve().parents[2]
runner = CliRunner()


@pytest.fixture(autouse=True)
def restored(monkeypatch, tmp_path):
    """`reset` writes to a temp progress.txt and restores no real exercise file; it only counts the calls."""
    calls = []
    monkeypatch.setenv("STATE_DIR", str(tmp_path / "state"))
    monkeypatch.setattr(learn_engine.app, "reset_all_exercises", lambda course: calls.append(course) or [])
    return calls


def _patch(monkeypatch, conn=None, fail=False):
    def fake_connect():
        if fail:
            raise RuntimeError("no connection")
        return conn

    monkeypatch.setattr(cli_main, "connect", fake_connect)


def test_reset_drops_course_objects(monkeypatch):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["reset", "--yes"])
    assert result.exit_code == 0, result.output
    drops = [s for s in conn.executed if s.startswith("DROP")]
    assert drops == [
        "DROP USER IF EXISTS LEARN_SVC",
        "DROP USER IF EXISTS LEARN_DBT",
        "DROP ROLE IF EXISTS LEARN_READER",
        "DROP ROLE IF EXISTS LEARN_TRANSFORMER",
        "DROP DATABASE IF EXISTS LEARN_SNOWFLAKE",
        "DROP WAREHOUSE IF EXISTS LEARN_WH",
        "DROP WAREHOUSE IF EXISTS LEARN_WH_LOAD",
    ]
    assert conn.closed


def test_reset_asks_twice_and_skips_drop_when_the_second_answer_is_no(monkeypatch, restored):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["reset"], input="y\nn\n")
    assert result.exit_code == 0, result.output
    assert len(restored) == 1
    assert conn.executed == []
    assert "not dropped" in result.output.lower()
    assert "COURSE_WS" in result.output
    assert "LEARN_SVC" in result.output and "LEARN_READER" in result.output
    assert "LEARN_DBT" in result.output and "LEARN_TRANSFORMER" in result.output


def test_reset_drops_course_objects_when_both_answers_are_yes(monkeypatch):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["reset"], input="y\ny\n")
    assert result.exit_code == 0, result.output
    assert "DROP DATABASE IF EXISTS LEARN_SNOWFLAKE" in conn.executed
    assert conn.closed


def test_reset_declined_changes_nothing(monkeypatch, restored, tmp_path):
    _patch(monkeypatch, fail=True)
    result = runner.invoke(cli_main.app, ["reset"], input="n\n")
    assert result.exit_code == 0, result.output
    assert "Nothing was reset." in result.output
    assert restored == [] and not (tmp_path / "state").exists()
    assert "Drop LEARN_SNOWFLAKE" not in result.output


def test_catch_up_live_version_error_names_commit_and_abort(monkeypatch):
    conn = FakeConnection(errors={"ADD LIVE VERSION": RuntimeError("Workspace already has a live version")})
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["catch-up", "0"])
    assert result.exit_code != 0
    assert "COMMIT" in result.output and "ABORT" in result.output
    assert "Traceback" not in result.output


def test_reset_survives_connection_failure(monkeypatch):
    _patch(monkeypatch, fail=True)
    result = runner.invoke(cli_main.app, ["reset", "--yes"])
    assert result.exit_code == 0, result.output
    assert "not dropped" in result.output.lower()
    assert "Traceback" not in result.output


def test_catch_up_runs_stage_file(monkeypatch):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["catch-up", "1"])
    assert result.exit_code == 0, result.output
    joined = "\n".join(conn.executed)
    assert "LEARN_WH_LOAD" in joined and "LEARN_MONITOR" in joined
    assert conn.executed[0] == "USE ROLE ACCOUNTADMIN"
    assert conn.cwds == [str(ROOT), str(ROOT)]
    assert "Caught up to the end of stage 1." in result.output
    assert conn.closed


def test_catch_up_runs_every_stage_and_continues_after_a_failure(monkeypatch):
    conn = FakeConnection(errors={"CREATE ROLE IF NOT EXISTS LEARN_ROLE": RuntimeError("Insufficient privileges")})
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["catch-up", "1"])
    assert result.exit_code == 1
    assert "stage 0" in result.output.lower() and "Insufficient privileges" in result.output
    assert any("LEARN_WH_LOAD" in s for s in conn.executed), "stage 1 should still run after stage 0 failed"
    assert conn.cwds == [str(ROOT), str(ROOT)]
    assert "Caught up" not in result.output
    assert "Traceback" not in result.output
    assert conn.closed


def test_catch_up_runs_stage_files_in_order(monkeypatch):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["catch-up", "1"])
    assert result.exit_code == 0, result.output
    first_stage0 = next(i for i, s in enumerate(conn.executed) if "COURSE_WS COMMIT" in s)
    first_stage1 = next(i for i, s in enumerate(conn.executed) if "CREATE WAREHOUSE IF NOT EXISTS LEARN_WH_LOAD" in s)
    assert first_stage0 < first_stage1


def test_catch_up_zero_runs_only_stage_zero(monkeypatch):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["catch-up", "0"])
    assert result.exit_code == 0, result.output
    assert not any("LEARN_WH_LOAD" in s for s in conn.executed)
    assert "Caught up to the end of stage 0." in result.output


def test_catch_up_missing_stage_lists_available(monkeypatch):
    _patch(monkeypatch, FakeConnection())
    result = runner.invoke(cli_main.app, ["catch-up", "99"])
    assert result.exit_code != 0
    assert "0" in result.output and "1" in result.output


def test_catch_up_missing_stage_file_lists_available(monkeypatch, tmp_path):
    catch_dir = tmp_path / "setup" / "catch_up"
    catch_dir.mkdir(parents=True)
    (catch_dir / "stage0.sql").write_text("SELECT 0;")
    (catch_dir / "stage2.sql").write_text("SELECT 2;")
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    monkeypatch.setattr(cli_main, "ROOT", tmp_path)
    result = runner.invoke(cli_main.app, ["catch-up", "2"])
    assert result.exit_code == 1
    assert "stage 1" in result.output.lower()
    assert "0, 2" in result.output
    assert conn.executed == [], "nothing may run when a stage file is missing"


def test_catch_up_missing_stage_file_fails_before_connecting(monkeypatch, tmp_path):
    (tmp_path / "setup" / "catch_up").mkdir(parents=True)
    _patch(monkeypatch, fail=True)
    monkeypatch.setattr(cli_main, "ROOT", tmp_path)
    result = runner.invoke(cli_main.app, ["catch-up", "0"])
    assert result.exit_code == 1
    assert "connections.toml" not in result.output
    assert "none" in result.output.lower()


def test_catch_up_connection_failure_is_plain(monkeypatch):
    _patch(monkeypatch, fail=True)
    result = runner.invoke(cli_main.app, ["catch-up", "0"])
    assert result.exit_code != 0
    assert "connections.toml" in result.output
    assert "Traceback" not in result.output


def _statements(name):
    text = (ROOT / f"setup/catch_up/{name}.sql").read_text()
    body = "\n".join(ln for ln in text.splitlines() if not ln.strip().startswith("--"))
    return [" ".join(s.split()) for s in body.split(";") if s.strip()]


def test_stage1_holds_only_the_load_warehouse_delta():
    stage0 = _statements("stage0")
    stage1 = _statements("stage1")
    assert stage1[0] == "USE ROLE ACCOUNTADMIN"
    shared = [s for s in stage1 if s in stage0 and s != "USE ROLE ACCOUNTADMIN"]
    assert not shared, shared
    assert [s.split(" ")[0] for s in stage1[1:]] == ["CREATE", "ALTER"]
    assert all("LEARN_WH_LOAD" in s for s in stage1[1:])
    assert not any("WORKSPACE" in s for s in stage1)
    header = (ROOT / "setup/catch_up/stage1.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage0.sql" in header


def test_stage2_creates_the_access_objects_without_a_key():
    stage2 = _statements("stage2")
    assert stage2[0] == "USE ROLE ACCOUNTADMIN"
    for created in ("CREATE ROLE IF NOT EXISTS LEARN_READER",
                    "CREATE SCHEMA IF NOT EXISTS LEARN_SNOWFLAKE.RAW",
                    "CREATE USER IF NOT EXISTS LEARN_SVC"):
        assert any(s.startswith(created) for s in stage2), created
    text = (ROOT / "setup/catch_up/stage2.sql").read_text().upper()
    assert "RSA_PUBLIC_KEY" not in text
    assert "OR REPLACE" not in text
    assert not any("LEARN_WH_LOAD" in s or "WORKSPACE" in s for s in stage2)


def test_stage3_reloads_the_raw_tables_without_or_replace():
    stage3 = _statements("stage3")
    assert stage3[0] == "USE ROLE ACCOUNTADMIN"
    assert "USE WAREHOUSE LEARN_WH_LOAD" in stage3
    for created in ("CREATE FILE FORMAT IF NOT EXISTS LEARN_SNOWFLAKE.RAW.CSV_FMT",
                    "CREATE FILE FORMAT IF NOT EXISTS LEARN_SNOWFLAKE.RAW.CSV_HEADER_FMT",
                    "CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.RAW.LANDING"):
        assert any(s.startswith(created) for s in stage3), created
    for name in ("raw_customers", "raw_orders", "raw_payments", "bad_orders"):
        assert any(s.startswith(f"PUT file://data/{name}.csv @LEARN_SNOWFLAKE.RAW.LANDING") for s in stage3), name
    for table in ("RAW_CUSTOMERS", "RAW_ORDERS", "RAW_PAYMENTS"):
        full = f"LEARN_SNOWFLAKE.RAW.{table}"
        create = next(i for i, s in enumerate(stage3) if s.startswith(f"CREATE TABLE IF NOT EXISTS {full}"))
        truncate = stage3.index(f"TRUNCATE TABLE {full}")
        copy = next(i for i, s in enumerate(stage3) if s.startswith(f"COPY INTO {full} "))
        assert create < truncate < copy, table
    assert not any(s.startswith("COPY") and "bad_orders" in s for s in stage3)
    text = (ROOT / "setup/catch_up/stage3.sql").read_text().upper()
    assert "OR REPLACE" not in text
    header = (ROOT / "setup/catch_up/stage3.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage2.sql" in header


def test_catch_up_workspace_upload_has_live_version_and_commit():
    ws = "ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS"
    stmts = _statements("stage0")
    tail = stmts[-4:]
    assert tail[0].startswith("CREATE WORKSPACE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.COURSE_WS")
    assert tail[1] == f"{ws} ADD LIVE VERSION FROM LAST"
    assert tail[2].startswith("PUT file://exercises/stage0/hello.sql")
    assert tail[3] == f"{ws} COMMIT"
    assert sum("WORKSPACE" in s for s in stmts) == 3


def test_catch_up_sql_is_idempotent():
    for name in ("stage0", "stage1", "stage2", "stage3", "stage4", "stage5", "stage6", "stage7", "stage8", "stage9",
                 "stage10", "stage11", "stage12", "stage13", "stage14", "stage15", "stage16", "stage17"):
        text = (ROOT / f"setup/catch_up/{name}.sql").read_text().upper()
        exempt = "VIEW|PROCEDURE" if name == "stage10" else "VIEW"
        without_views = re.sub(rf"CREATE\s+OR\s+REPLACE\s+({exempt})\b", "", text)
        assert not re.search(r"OR\s+REPLACE", without_views), name


def test_stage4_reloads_order_events_and_rebuilds_the_view():
    stage4 = _statements("stage4")
    assert stage4[0] == "USE ROLE ACCOUNTADMIN"
    assert "USE WAREHOUSE LEARN_WH_LOAD" in stage4
    fmt = "LEARN_SNOWFLAKE.RAW.JSON_FMT"
    assert any(s.startswith(f"CREATE FILE FORMAT IF NOT EXISTS {fmt}") for s in stage4)
    assert any(s.startswith(f"ALTER FILE FORMAT {fmt} SET") for s in stage4)
    put = next(i for i, s in enumerate(stage4)
               if s.startswith("PUT file://data/order_events.json @LEARN_SNOWFLAKE.RAW.LANDING"))
    full = "LEARN_SNOWFLAKE.RAW.ORDER_EVENTS"
    create = next(i for i, s in enumerate(stage4) if s.startswith(f"CREATE TABLE IF NOT EXISTS {full}"))
    truncate = stage4.index(f"TRUNCATE TABLE {full}")
    copy = next(i for i, s in enumerate(stage4) if s.startswith(f"COPY INTO {full} "))
    view = next(i for i, s in enumerate(stage4)
                if s.startswith("CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.LATEST_ORDER_STATUS"))
    assert put < copy and create < truncate < copy < view
    assert "order_events.json" in stage4[copy] and fmt in stage4[copy]
    assert "QUALIFY" in stage4[view]
    assert sum("OR REPLACE" in s for s in stage4) == 1
    header = (ROOT / "setup/catch_up/stage4.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage3.sql" in header


def test_stage5_builds_the_data_protection_end_state_without_or_replace():
    stage5 = _statements("stage5")
    assert stage5[0] == "USE ROLE ACCOUNTADMIN"
    assert "USE WAREHOUSE LEARN_WH" in stage5
    work = "LEARN_SNOWFLAKE.WORK"
    for table in ("ORDERS_TT", "ORDERS_RESTORED"):
        create = next(i for i, s in enumerate(stage5)
                      if s.startswith(f"CREATE TABLE IF NOT EXISTS {work}.{table} AS SELECT"))
        fill = next(i for i, s in enumerate(stage5)
                    if s.startswith(f"INSERT INTO {work}.{table} ") and "NOT EXISTS" in s)
        assert create < fill, table
    assert f"DELETE FROM {work}.ORDERS_TT WHERE STATUS = 'returned'" in stage5
    assert f"ALTER TABLE {work}.ORDERS_RESTORED SET DATA_RETENTION_TIME_IN_DAYS = 7" in stage5
    assert any(s.startswith(f"CREATE TRANSIENT TABLE IF NOT EXISTS {work}.SCRATCH")
               and "DATA_RETENTION_TIME_IN_DAYS = 0" in s for s in stage5)
    clone = stage5.index("CREATE SCHEMA IF NOT EXISTS LEARN_SNOWFLAKE.RAW_DEV CLONE LEARN_SNOWFLAKE.RAW")
    delete = stage5.index("DELETE FROM LEARN_SNOWFLAKE.RAW_DEV.RAW_ORDERS WHERE ID <= 10")
    assert clone < delete
    assert not any(s.startswith(("DROP", "UNDROP", "TRUNCATE")) for s in stage5)
    raw = "LEARN_SNOWFLAKE.RAW."
    assert not any(s.startswith((f"DELETE FROM {raw}", f"INSERT INTO {raw}", f"UPDATE {raw}")) for s in stage5)
    text = (ROOT / "setup/catch_up/stage5.sql").read_text().upper()
    assert "OR REPLACE" not in text
    header = (ROOT / "setup/catch_up/stage5.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage4.sql" in header


def test_stage6_builds_the_pipeline_objects_suspended_without_running_them():
    stage6 = _statements("stage6")
    assert stage6[0] == "USE ROLE ACCOUNTADMIN"
    assert "USE WAREHOUSE LEARN_WH" in stage6
    work = "LEARN_SNOWFLAKE.WORK"

    def first(prefix):
        return next(i for i, s in enumerate(stage6) if s.startswith(prefix))

    src = first(f"CREATE TABLE IF NOT EXISTS {work}.ORDERS_SRC AS SELECT")
    stream = first(f"CREATE STREAM IF NOT EXISTS {work}.ORDERS_STREAM ON TABLE {work}.ORDERS_SRC")
    current = first(f"CREATE TABLE IF NOT EXISTS {work}.ORDERS_CURRENT LIKE {work}.ORDERS_SRC")
    assert src < stream and src < current
    for task in ("APPLY_ORDERS", "GRAPH_ROOT", "GRAPH_CHILD"):
        first(f"CREATE TASK IF NOT EXISTS {work}.{task}")
    assert first(f"CREATE TASK IF NOT EXISTS {work}.GRAPH_ROOT") < first(f"CREATE TASK IF NOT EXISTS {work}.GRAPH_CHILD")
    assert "AFTER" in stage6[first(f"CREATE TASK IF NOT EXISTS {work}.GRAPH_CHILD")]
    first(f"CREATE TABLE IF NOT EXISTS {work}.GRAPH_RUNS")
    first(f"CREATE TABLE IF NOT EXISTS {work}.CUSTOMER_CHANGES")
    for table in ("CUSTOMER_ORDER_COUNTS", "CUSTOMER_SCD2"):
        create = first(f"CREATE DYNAMIC TABLE IF NOT EXISTS {work}.{table}")
        suspend = stage6.index(f"ALTER DYNAMIC TABLE {work}.{table} SUSPEND")
        assert create < suspend, table
    assert first(f"CREATE TABLE IF NOT EXISTS {work}.CUSTOMER_CHANGES") < first(
        f"CREATE DYNAMIC TABLE IF NOT EXISTS {work}.CUSTOMER_SCD2")
    assert not any(s.startswith(("EXECUTE TASK", "DROP", "TRUNCATE")) for s in stage6)
    assert not any(s.startswith("ALTER TASK") and s.endswith("RESUME") for s in stage6)
    raw = "LEARN_SNOWFLAKE.RAW."
    assert not any(s.startswith((f"DELETE FROM {raw}", f"INSERT INTO {raw}", f"UPDATE {raw}")) for s in stage6)
    text = (ROOT / "setup/catch_up/stage6.sql").read_text().upper()
    assert "OR REPLACE" not in text
    header = (ROOT / "setup/catch_up/stage6.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage5.sql" in header



def test_stage7_creates_the_dbt_role_and_user_without_a_key_or_dbt_objects():
    stage7 = _statements("stage7")
    assert stage7[0] == "USE ROLE ACCOUNTADMIN"
    role = stage7.index("CREATE ROLE IF NOT EXISTS LEARN_TRANSFORMER")
    assert role < stage7.index("GRANT ROLE LEARN_TRANSFORMER TO ROLE LEARN_ROLE")
    for grant in ("GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER",
                  "GRANT CREATE SCHEMA ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER",
                  "GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER",
                  "GRANT SELECT ON ALL TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER",
                  "GRANT SELECT ON FUTURE TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER",
                  "GRANT USAGE ON WAREHOUSE LEARN_WH TO ROLE LEARN_TRANSFORMER",
                  "GRANT USAGE ON WAREHOUSE LEARN_WH_LOAD TO ROLE LEARN_TRANSFORMER"):
        assert role < stage7.index(grant), grant
    user = next(i for i, s in enumerate(stage7) if s.startswith("CREATE USER IF NOT EXISTS LEARN_DBT"))
    assert "TYPE = SERVICE" in stage7[user] and "DEFAULT_ROLE = LEARN_TRANSFORMER" in stage7[user]
    assert user < stage7.index("GRANT ROLE LEARN_TRANSFORMER TO USER LEARN_DBT")
    text = (ROOT / "setup/catch_up/stage7.sql").read_text().upper()
    body = "\n".join(stage7).upper()
    assert "RSA_PUBLIC_KEY" not in body
    assert "OR REPLACE" not in text
    for built in ("DBT_DEV", "DBT_CI", "DBT_PROD", "CLONE"):
        assert built not in body, built
    header = (ROOT / "setup/catch_up/stage7.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage6.sql" in header


def test_reset_exercise_restores_a_nested_dbt_file_and_leaves_dbt_output(tmp_path):
    rel = "stage7/learn_dbt/models/marts/orders.sql"
    (tmp_path / "originals" / rel).parent.mkdir(parents=True)
    (tmp_path / "originals" / rel).write_text("-- TODO\n")
    exercise = tmp_path / "exercises" / rel
    exercise.parent.mkdir(parents=True)
    exercise.write_text("select 2 as edited\n")
    target = tmp_path / "exercises" / "stage7" / "learn_dbt" / "target" / "manifest.json"
    target.parent.mkdir(parents=True)
    target.write_text("{}")
    item = {"id": "incremental_merge", "type": "exercise", "exercise": f"exercises/{rel}", "original": f"originals/{rel}"}
    (tmp_path / "curriculum.yaml").write_text(
        yaml.safe_dump({"stages": [{"id": "stage_7_dbt", "title": "Stage 7", "items": [item]}]}))
    course = Course(tmp_path, name="snowflake-learn")
    ok, message = reset_exercise(course, course.items[0])
    assert ok, message
    assert exercise.read_text() == "-- TODO\n"
    assert target.read_text() == "{}"


def test_catch_up_error_names_connection(monkeypatch):
    monkeypatch.setenv("SNOWFLAKE_CONNECTION", "other")
    _patch(monkeypatch, fail=True)
    result = runner.invoke(cli_main.app, ["catch-up", "0"])
    assert "'other'" in result.output


def test_every_stage_with_exercises_has_catch_up():
    cur = yaml.safe_load((ROOT / "curriculum.yaml").read_text())
    for stage in cur["stages"]:
        if any(i.get("type") == "exercise" for i in stage["items"]):
            n = re.search(r"stage_(\d+)", stage["id"]).group(1)
            assert (ROOT / f"setup/catch_up/stage{n}.sql").exists(), stage["id"]


def test_stage8_starts_as_accountadmin_and_never_changes_raw():
    stage8 = _statements("stage8")
    assert stage8[:2] == ["USE ROLE ACCOUNTADMIN", "USE WAREHOUSE LEARN_WH"]
    body = "\n".join(stage8).upper()
    for change in ("INTO LEARN_SNOWFLAKE.RAW.", "TABLE LEARN_SNOWFLAKE.RAW.", "UPDATE LEARN_SNOWFLAKE.RAW.",
                   "DELETE FROM LEARN_SNOWFLAKE.RAW.", "ON SCHEMA LEARN_SNOWFLAKE.RAW"):
        assert change not in body, change
    header = (ROOT / "setup/catch_up/stage8.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage7.sql" in header


def test_stage8_scripting_blocks_reach_snowflake_whole():
    import io

    from snowflake.connector.util_text import split_statements

    text = (ROOT / "setup/catch_up/stage8.sql").read_text()
    stmts = [s for s, _ in split_statements(io.StringIO(text), remove_comments=True)]
    blocks = [s for s in stmts if s.startswith("EXECUTE IMMEDIATE $$")]
    assert len(blocks) == 1
    assert all(b.rstrip().endswith("$$;") for b in blocks)
    assert all("BEGIN" in b and "END IF;" in b for b in blocks)
    assert "DATA METRIC" not in text.upper()


def test_stage9_starts_as_accountadmin_and_writes_only_orders_sample():
    stage9 = _statements("stage9")
    assert stage9[:2] == ["USE ROLE ACCOUNTADMIN", "USE WAREHOUSE LEARN_WH"]
    body = "\n".join(stage9).upper()
    assert set(re.findall(r"(?:CREATE TABLE IF NOT EXISTS|ALTER TABLE) (\S+)", body)) == {"LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE"}
    assert "RESUME RECLUSTER" not in body and "QUERY_ACCELERATION" not in body
    header = (ROOT / "setup/catch_up/stage9.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage8.sql" in header


def test_stage9_scripting_blocks_reach_snowflake_whole():
    import io

    from snowflake.connector.util_text import split_statements

    text = (ROOT / "setup/catch_up/stage9.sql").read_text()
    stmts = [s for s, _ in split_statements(io.StringIO(text), remove_comments=True)]
    blocks = [s for s in stmts if s.startswith("EXECUTE IMMEDIATE $$")]
    assert len(blocks) == 2
    assert all(b.rstrip().endswith("$$;") for b in blocks)
    assert all("RESULT_SCAN(LAST_QUERY_ID())" in b and "END IF;" in b for b in blocks)
    after = stmts[stmts.index(blocks[0]) + 1]
    assert after.startswith("ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE SUSPEND RECLUSTER")


def _split(name):
    import io

    from snowflake.connector.util_text import split_statements

    text = (ROOT / f"setup/catch_up/{name}.sql").read_text()
    return [s for s, _ in split_statements(io.StringIO(text), remove_comments=True)]


def _hint_body(item_id):
    items = [it for st in yaml.safe_load((ROOT / "curriculum.yaml").read_text())["stages"] for it in st["items"]]
    hints = next(it for it in items if it["id"] == item_id)["hints"]
    hint3 = (ROOT / hints).read_text().split("## Hint 3", 1)[1]
    return hint3.split("$$", 2)[1]


def test_stage10_builds_the_python_objects_then_pushes_the_notebook_last():
    stmts = _split("stage10")
    flat = [" ".join(s.split()) for s in stmts]
    assert flat[:2] == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    header = (ROOT / "setup/catch_up/stage10.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage9.sql" in header

    def at(prefix):
        return next(i for i, s in enumerate(flat) if s.upper().startswith(prefix))

    function = at("CREATE FUNCTION IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDER_SIZE(AMOUNT NUMBER) RETURNS STRING")
    procedure = at("CREATE OR REPLACE PROCEDURE LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS() RETURNS STRING")
    call = flat.index("CALL LEARN_SNOWFLAKE.WORK.BUILD_PAYMENT_TOTALS();")
    table = at("CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV")
    fill = at("INSERT OVERWRITE INTO LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV")
    assert function < procedure < call < table < fill
    assert "JOIN LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS" in flat[fill] and "GROUP BY" in flat[fill]

    ws = "ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS"
    assert flat[-3] == f"{ws} ADD LIVE VERSION FROM LAST;"
    assert flat[-2].startswith("PUT file://exercises/stage10/explore_orders.ipynb "
                               "'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/notebooks/'")
    assert flat[-1] == f"{ws} COMMIT;"

    assert stmts[function].split("$$", 2)[1] == _hint_body("order_size_udf")
    assert stmts[procedure].split("$$", 2)[1] == _hint_body("payment_totals_proc")
    body = "\n".join(flat).upper()
    targets = re.findall(r"(?:CREATE (?:OR REPLACE )?(?:FUNCTION|PROCEDURE|TABLE)(?: IF NOT EXISTS)?|"
                         r"INSERT (?:OVERWRITE )?INTO|ALTER TABLE|TRUNCATE TABLE|DELETE FROM|UPDATE|MERGE INTO) "
                         r"([\w.]+)", body)
    assert targets and all(t.startswith("LEARN_SNOWFLAKE.WORK.") for t in targets), targets
    assert "CREATE WORKSPACE" not in body
    assert len(re.findall(r"OR\s+REPLACE", body)) == 1


def test_stage11_creates_the_app_then_pushes_the_solved_dashboard_last():
    stmts = _split("stage11")
    flat = [" ".join(s.split()) for s in stmts]
    assert flat[:2] == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    header = (ROOT / "setup/catch_up/stage11.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage10.sql" in header
    top = "\n".join((ROOT / "setup/catch_up/stage11.sql").read_text().splitlines()[:3])
    # only steps that exist after catch-up 7: the Stage 7 exercise, not objects no catch-up file creates
    assert "DBT_PROD" in top and '"Deploy and run the project inside Snowflake"' in top
    assert "EXECUTE DBT PROJECT" not in top and "DBT_NIGHTLY" not in top

    def at(prefix):
        return next(i for i, s in enumerate(flat) if s.upper().startswith(prefix))

    stage = at("CREATE STAGE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.APPS")
    puts = [i for i, s in enumerate(flat) if s.startswith("PUT file://exercises/stage11/orders_app/")]
    create = at("CREATE STREAMLIT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_APP")
    guard = at("EXECUTE IMMEDIATE $$")
    assert stage < min(puts) and len(puts) == 2 and max(puts) < create < guard
    assert flat[create].endswith("RUNTIME_NAME = 'SYSTEM$WAREHOUSE_RUNTIME';")
    assert "ADD LIVE VERSION FROM LAST" in flat[guard] and "IF (live = 0) THEN" in flat[guard]
    assert stmts[guard].rstrip().endswith("$$;")

    ws = "ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS"
    assert flat[-3] == f"{ws} ADD LIVE VERSION FROM LAST;"
    assert flat[-2].startswith("PUT file://setup/catch_up/files/orders.dash "
                               "'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/dashboards/'")
    assert flat[-1] == f"{ws} COMMIT;"
    assert "exercises/stage11/orders.dash" not in "\n".join(flat)
    body = "\n".join(flat).upper()
    assert "OR REPLACE" not in body and "CREATE WORKSPACE" not in body and "RAW_" not in body
    # the guard in the catch-up file is the one hint 3 teaches
    hint = (ROOT / "hints/stage11/orders_app.md").read_text().split("## Hint 3", 1)[1]
    assert " ".join(stmts[guard].split()) in " ".join(hint.split())


def test_stage12_builds_the_iceberg_table_then_fills_it_only_while_empty():
    stmts = _split("stage12")
    flat = [" ".join(s.split()) for s in stmts]
    assert flat[:2] == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    assert len(flat) == 4
    assert flat[2] == ("CREATE ICEBERG TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG ( ID INTEGER, USER_ID INTEGER, "
                       "ORDER_DATE DATE, STATUS VARCHAR ) CATALOG = 'SNOWFLAKE' EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED';")
    assert flat[3] == ("INSERT INTO LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG SELECT ID, USER_ID, ORDER_DATE, STATUS "
                       "FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS WHERE NOT EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG);")
    header = (ROOT / "setup/catch_up/stage12.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage11.sql" in header
    assert "OR REPLACE" not in "\n".join(flat).upper()


def test_lesson_only_stages_13_and_14_create_nothing():
    for name, prev in (("stage13", "stage12"), ("stage14", "stage13")):
        text = (ROOT / f"setup/catch_up/{name}.sql").read_text()
        assert text.splitlines()[0].startswith("--") and f"{prev}.sql" in text.splitlines()[0], name
        assert "creates nothing" in text, name
        assert [" ".join(s.split()) for s in _split(name)] == ["SELECT 1;"], name


def test_stage15_makes_the_log_table_alert_and_function_then_never_runs_or_resumes_them():
    flat = [" ".join(s.split()) for s in _split("stage15")]
    assert flat[:2] == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    work = "LEARN_SNOWFLAKE.WORK"
    starts = [f"CREATE TABLE IF NOT EXISTS {work}.ALERT_LOG ", f"CREATE ALERT IF NOT EXISTS {work}.ORDERS_ALERT ",
              f"ALTER ALERT {work}.ORDERS_ALERT SUSPEND;", f"CREATE FUNCTION IF NOT EXISTS {work}.LOG_ORDER_SIZE(",
              f"ALTER FUNCTION {work}.LOG_ORDER_SIZE(NUMBER) SET LOG_LEVEL = INFO;",
              f"ALTER FUNCTION {work}.LOG_ORDER_SIZE(NUMBER) SET TRACE_LEVEL = ON_EVENT;"]
    assert len(flat) == 2 + len(starts)
    assert all(s.startswith(p) for s, p in zip(flat[2:], starts))
    assert not any("EXECUTE ALERT" in s.upper() or "RESUME" in s.upper() or "OR REPLACE" in s.upper() for s in flat)
    header = (ROOT / "setup/catch_up/stage15.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage14.sql" in header


def test_stage16_makes_views_models_and_tables_then_leaves_python_alone():
    flat = [" ".join(s.split()) for s in _split("stage16")]
    assert flat[:2] == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    work = "LEARN_SNOWFLAKE.WORK"
    starts = [f"CREATE OR REPLACE VIEW {work}.DAILY_ORDER_TOTALS AS ",
              f"CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS {work}.ORDERS_FORECAST(",
              f"CREATE TABLE IF NOT EXISTS {work}.ORDERS_FORECAST_RESULT AS ",
              f"CREATE OR REPLACE VIEW {work}.ORDER_TOTALS_TRAIN AS ",
              f"CREATE OR REPLACE VIEW {work}.ORDER_TOTALS_TEST AS ",
              "EXECUTE IMMEDIATE $$ DECLARE found NUMBER; BEGIN SHOW SNOWFLAKE.ML.ANOMALY_DETECTION ",
              f"CREATE TABLE IF NOT EXISTS {work}.ORDER_ANOMALIES AS "]
    assert len(flat) == 2 + len(starts)
    assert all(s.startswith(p) for s, p in zip(flat[2:], starts))
    block = flat[7]
    assert "CREATE SNOWFLAKE.ML.ANOMALY_DETECTION " in block and "OR REPLACE" not in block.upper()
    assert "snowflake-ml-python" not in (ROOT / "setup/catch_up/stage16.sql").read_text().split("USE ROLE", 1)[1]
    header = (ROOT / "setup/catch_up/stage16.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage15.sql" in header


def test_stage17_makes_two_tables_a_stage_and_a_bundle_and_never_runs_the_bundle():
    flat = [" ".join(s.split()) for s in _split("stage17")]
    assert flat[:2] == ["USE ROLE ACCOUNTADMIN;", "USE WAREHOUSE LEARN_WH;"]
    work = "LEARN_SNOWFLAKE.WORK"
    starts = [f"CREATE TABLE IF NOT EXISTS {work}.ORDERS_BY_STATUS AS ", f"CREATE TABLE IF NOT EXISTS {work}.ORDER_REPORT_RESULT AS ",
              f"CREATE STAGE IF NOT EXISTS {work}.BUNDLES;",
              "PUT file://setup/catch_up/files/order_report/main.py ", "PUT file://setup/catch_up/files/order_report/code_bundle.yml ",
              f"CREATE CODE BUNDLE IF NOT EXISTS {work}.ORDER_REPORT FROM "]
    assert len(flat) == 2 + len(starts)
    assert all(s.startswith(p) for s, p in zip(flat[2:], starts))
    assert not any("EXECUTE" in s.upper() or "OR REPLACE" in s.upper() for s in flat)
    header = (ROOT / "setup/catch_up/stage17.sql").read_text().splitlines()[0]
    assert header.startswith("--") and "stage16.sql" in header
