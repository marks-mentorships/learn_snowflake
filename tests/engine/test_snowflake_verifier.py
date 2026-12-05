from pathlib import Path

import pytest
import yaml

from fakes import FakeConnection
from verifier.snowflake import RULE_HANDLERS, SnowflakeVerifier, drop_course_objects

EXERCISE = "exercises/stage0/ex.sql"


def make_course(root: Path, rules: list[dict] | None, sql: str = "SELECT 1;") -> str:
    item = {"id": "ex", "type": "exercise", "exercise": EXERCISE, "verifier": "snowflake"}
    if rules is not None:
        item["snowflake_checks"] = {"rules": rules}
    curriculum = {"stages": [{"id": "s0", "title": "S0", "items": [item]}]}
    (root / "curriculum.yaml").write_text(yaml.safe_dump(curriculum))
    exercise = root / EXERCISE
    exercise.parent.mkdir(parents=True, exist_ok=True)
    exercise.write_text(sql)
    return str(exercise)


def run(root: Path, rules, conn: FakeConnection, sql: str = "SELECT 1;"):
    path = make_course(root, rules, sql)
    return SnowflakeVerifier(connect_fn=lambda: conn, root=root).verify(path)


def test_rule_handler_keys():
    assert set(RULE_HANDLERS) == {
        "connection_ok", "run_file", "object_exists", "object_property",
        "query_value", "last_result", "workspace_file_exists",
    }


def test_connect_failure_is_one_clear_test(tmp_path, monkeypatch):
    monkeypatch.delenv("SNOWFLAKE_CONNECTION", raising=False)
    path = make_course(tmp_path, [{"type": "connection_ok"}, {"type": "run_file"}])

    def boom():
        raise RuntimeError("bad credentials")

    result = SnowflakeVerifier(connect_fn=boom, root=tmp_path).verify(path)
    assert len(result.tests) == 1
    test = result.tests[0]
    assert test.name == "connect to Snowflake"
    assert not test.passed
    assert "~/.snowflake/connections.toml" in test.message
    assert "[learn]" in test.message


def test_connect_failure_names_custom_connection(tmp_path, monkeypatch):
    monkeypatch.setenv("SNOWFLAKE_CONNECTION", "trial")
    path = make_course(tmp_path, [{"type": "connection_ok"}])

    def boom():
        raise RuntimeError("nope")

    result = SnowflakeVerifier(connect_fn=boom, root=tmp_path).verify(path)
    assert "[trial]" in result.tests[0].message


def test_connection_ok_and_connection_closed(tmp_path):
    conn = FakeConnection({"SELECT 1": (["1"], [(1,)])})
    result = run(tmp_path, [{"type": "connection_ok"}], conn)
    assert result.passed
    assert conn.closed


def test_run_file_runs_from_course_root(tmp_path, monkeypatch):
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    course = tmp_path / "course"
    course.mkdir()
    conn = FakeConnection()
    sql = "PUT file://data/orders.csv @LEARN_SNOWFLAKE.WORK.RAW;\nSELECT 1;"
    result = run(course, [{"type": "run_file"}], conn, sql)
    assert result.passed, result.tests
    assert [Path(c) for c in conn.cwds] == [course.resolve()]
    assert conn.executed[0].startswith("PUT file://data/orders.csv")
    assert Path.cwd() == elsewhere.resolve()


def test_run_file_missing_file_fails(tmp_path):
    conn = FakeConnection()
    result = run(tmp_path, [{"type": "run_file", "path": "exercises/nope.sql"}], conn)
    assert not result.passed
    assert "exercises/nope.sql" in result.tests[0].message


def test_object_exists_passes_and_fails(tmp_path):
    rule = {"type": "object_exists", "show": "WAREHOUSES", "name": "LEARN_WH"}
    conn = FakeConnection({"SHOW WAREHOUSES LIKE 'LEARN_WH'": (["name"], [("LEARN_WH",)])})
    assert run(tmp_path, [rule], conn).passed
    assert "SHOW WAREHOUSES LIKE 'LEARN_WH'" in conn.executed

    conn = FakeConnection({"SHOW WAREHOUSES LIKE 'LEARN_WH'": (["name"], [])})
    result = run(tmp_path, [rule], conn)
    assert not result.passed
    assert result.tests[0].message == "LEARN_WH not found"


def test_object_exists_with_in_clause(tmp_path):
    rule = {"type": "object_exists", "show": "WORKSPACES", "name": "COURSE_WS",
            "in": "SCHEMA LEARN_SNOWFLAKE.WORK"}
    conn = FakeConnection({"SHOW WORKSPACES": (["name"], [("COURSE_WS",)])})
    assert run(tmp_path, [rule], conn).passed
    assert conn.executed == ["SHOW WORKSPACES LIKE 'COURSE_WS' IN SCHEMA LEARN_SNOWFLAKE.WORK"]


def test_object_property_is_case_insensitive(tmp_path):
    conn = FakeConnection({
        "SHOW WAREHOUSES LIKE 'LEARN_WH'": (
            ["name", "size", "auto_suspend"], [("LEARN_WH", "X-Small", 60)],
        ),
    })
    rules = [
        {"type": "object_property", "show": "WAREHOUSES", "name": "LEARN_WH",
         "column": "size", "expected": "x-small"},
        {"type": "object_property", "show": "WAREHOUSES", "name": "LEARN_WH",
         "column": "auto_suspend", "expected": "60"},
    ]
    result = run(tmp_path, rules, conn)
    assert result.passed, result.tests
    assert len(result.tests) == 2


@pytest.mark.parametrize("actual, expected, same", [
    ("10.00", "10", True),
    ("10", 10, True),
    ("600", "600.0", True),
    (" 1e1 ", "10", True),
    ("10.5", "10", False),
    ("X-Small", "10", False),
    ("nan", "nan", True),
])
def test_values_compare_numerically_when_both_are_numbers(actual, expected, same):
    from verifier.snowflake import _same

    assert _same(actual, expected) is same


def test_parameter_value_check_needs_no_warehouse(tmp_path):
    show = "SHOW PARAMETERS LIKE 'STATEMENT_TIMEOUT_IN_SECONDS' IN WAREHOUSE LEARN_WH_LOAD"
    conn = FakeConnection({show: (["key", "value", "default"], [("STATEMENT_TIMEOUT_IN_SECONDS", "600", "172800")])})
    rule = {"type": "object_property", "show": "PARAMETERS", "name": "STATEMENT_TIMEOUT_IN_SECONDS",
            "in": "WAREHOUSE LEARN_WH_LOAD", "column": "value", "expected": "600"}
    result = run(tmp_path, [rule], conn)
    assert result.passed, result.tests
    assert conn.executed == [show]


def test_cost_guardrails_checks_the_timeout_with_show_parameters():
    root = Path(__file__).resolve().parents[2]
    items = [i for s in yaml.safe_load((root / "curriculum.yaml").read_text())["stages"] for i in s["items"]]
    rules = next(i for i in items if i["id"] == "cost_guardrails")["snowflake_checks"]["rules"]
    assert not any("RESULT_SCAN" in str(r) for r in rules)
    assert {"type": "object_property", "show": "PARAMETERS", "name": "STATEMENT_TIMEOUT_IN_SECONDS",
            "in": "WAREHOUSE LEARN_WH_LOAD", "column": "value", "expected": "600"} in rules


def test_object_property_mismatch_fails(tmp_path):
    conn = FakeConnection({
        "SHOW WAREHOUSES": (["name", "size"], [("LEARN_WH", "Medium")]),
    })
    rule = {"type": "object_property", "show": "WAREHOUSES", "name": "LEARN_WH",
            "column": "size", "expected": "X-Small"}
    result = run(tmp_path, [rule], conn)
    assert not result.passed
    assert "Medium" in result.tests[0].message


def test_query_value_uses_last_statement(tmp_path):
    conn = FakeConnection({
        "USE DATABASE": (["status"], [("Statement executed successfully.",)]),
        "SELECT COUNT(*)": (["COUNT(*)"], [(42,)]),
    })
    rule = {"type": "query_value",
            "sql": "USE DATABASE LEARN_SNOWFLAKE; SELECT COUNT(*) FROM WORK.ORDERS;",
            "expected": 42}
    result = run(tmp_path, [rule], conn)
    assert result.passed, result.tests

    rule["expected"] = 41
    result = run(tmp_path, [rule], conn)
    assert not result.passed
    assert "42" in result.tests[0].message


def test_last_result_checks_columns_and_rows(tmp_path):
    sql = "SELECT region, total FROM WORK.SALES;"
    conn = FakeConnection({"FROM WORK.SALES": (["REGION", "TOTAL"], [("EU", 1), ("US", 2)])})
    ok = [{"type": "run_file"}, {"type": "last_result", "columns": ["region", "total"], "min_rows": 2}]
    assert run(tmp_path, ok, conn, sql).passed

    bad_cols = [{"type": "run_file"}, {"type": "last_result", "columns": ["region", "month"], "min_rows": 1}]
    result = run(tmp_path, bad_cols, conn, sql)
    assert not result.passed
    assert any("month" in t.message for t in result.failed_tests)

    bad_rows = [{"type": "run_file"}, {"type": "last_result", "columns": ["region"], "min_rows": 3}]
    assert not run(tmp_path, bad_rows, conn, sql).passed


def test_workspace_file_exists(tmp_path):
    rule = {"type": "workspace_file_exists", "workspace": "LEARN_SNOWFLAKE.WORK.COURSE_WS",
            "path": "queries/first.sql"}
    listing = "LIST 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/'"
    conn = FakeConnection({listing: (
        ["name", "size"],
        [("snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/queries/first.sql", 10)],
    )})
    assert run(tmp_path, [rule], conn).passed
    assert conn.executed == [listing]

    conn = FakeConnection({listing: (["name", "size"], [])})
    assert not run(tmp_path, [rule], conn).passed


def test_unknown_rule_fails(tmp_path):
    result = run(tmp_path, [{"type": "no_such_rule"}], FakeConnection())
    assert not result.passed
    assert "no_such_rule" in result.tests[0].name


def test_snowflake_error_becomes_failed_test(tmp_path):
    conn = FakeConnection(errors={"SHOW WAREHOUSES": RuntimeError("002003: Object does not exist")})
    rule = {"type": "object_exists", "show": "WAREHOUSES", "name": "LEARN_WH"}
    result = run(tmp_path, [rule, {"type": "connection_ok"}], conn)
    assert not result.tests[0].passed
    assert "Object does not exist" in result.tests[0].message
    assert result.tests[1].passed
    assert conn.closed


def test_missing_checks_reports_syntax_error(tmp_path):
    result = run(tmp_path, None, FakeConnection())
    assert not result.passed
    assert "snowflake_checks" in result.syntax_error


def test_drop_course_objects():
    conn = FakeConnection()
    drop_course_objects(conn)
    assert conn.executed == [
        "DROP DATABASE IF EXISTS LEARN_SNOWFLAKE",
        "DROP WAREHOUSE IF EXISTS LEARN_WH",
        "DROP WAREHOUSE IF EXISTS LEARN_WH_LOAD",
    ]
