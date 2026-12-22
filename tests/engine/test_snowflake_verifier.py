import json
import re
import shlex
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml

from fakes import FakeConnection, FakeCursor
from verifier import snowflake as sf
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
        "grant_exists", "describe_property", "stage_file_exists",
        "task_history", "object_text", "dbt_command",
        "policy_attached", "python_script", "dash_valid", "streamlit_exists",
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
    assert [Path(c) for c in conn.cwds] == [course.resolve()] * 2
    assert conn.executed[0] == "SELECT CURRENT_TIMESTAMP()"
    assert conn.executed[1].startswith("PUT file://data/orders.csv")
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


class QueryValueSequence(FakeConnection):
    """Answers the query containing `EVENTS` with the next value in `values`, repeating the last one."""

    def __init__(self, values: list):
        super().__init__()
        self.values = list(values)

    def execute_string(self, sql_text: str, remove_comments: bool = False):
        if "EVENTS" not in sql_text:
            return super().execute_string(sql_text, remove_comments)
        self.executed.append(sql_text.strip())
        value = self.values.pop(0) if len(self.values) > 1 else self.values[0]
        return [FakeCursor(["N"], [(value,)])]


def test_query_value_wait_seconds_polls_until_value_matches(tmp_path, clock):
    conn = QueryValueSequence([0, 0, 3])
    rule = {"type": "query_value", "sql": "SELECT COUNT(*) FROM EVENTS", "expected": 3,
            "wait_seconds": 30, "poll_seconds": 5}
    result = run(tmp_path, [rule], conn)
    assert result.passed, result.tests
    assert len([s for s in conn.executed if "EVENTS" in s]) == 3
    assert clock.sleeps == [5, 5]


def test_query_value_wait_seconds_timeout_names_last_value(tmp_path, clock):
    conn = QueryValueSequence([0])
    rule = {"type": "query_value", "sql": "SELECT COUNT(*) FROM EVENTS", "expected": 3,
            "wait_seconds": 12, "poll_seconds": 5}
    result = run(tmp_path, [rule], conn)
    assert not result.passed
    message = result.failed_tests[0].message
    assert "expected 3" in message and "got 0" in message
    assert "press v again" in message.lower()
    assert sum(clock.sleeps) == 12


def test_query_value_without_wait_seconds_runs_once(tmp_path, clock):
    conn = QueryValueSequence([0])
    rule = {"type": "query_value", "sql": "SELECT COUNT(*) FROM EVENTS", "expected": 3}
    result = run(tmp_path, [rule], conn)
    assert not result.passed
    assert len([s for s in conn.executed if "EVENTS" in s]) == 1
    assert clock.sleeps == []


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
        "DROP USER IF EXISTS LEARN_SVC",
        "DROP USER IF EXISTS LEARN_DBT",
        "DROP ROLE IF EXISTS LEARN_READER",
        "DROP ROLE IF EXISTS LEARN_TRANSFORMER",
        "DROP DATABASE IF EXISTS LEARN_SNOWFLAKE",
        "DROP WAREHOUSE IF EXISTS LEARN_WH",
        "DROP WAREHOUSE IF EXISTS LEARN_WH_LOAD",
    ]


def test_drop_course_objects_drops_service_user_and_reader_role():
    conn = FakeConnection()
    drop_course_objects(conn)
    assert "DROP USER IF EXISTS LEARN_SVC" in conn.executed
    assert "DROP ROLE IF EXISTS LEARN_READER" in conn.executed
    assert conn.executed.index("DROP USER IF EXISTS LEARN_SVC") < conn.executed.index(
        "DROP ROLE IF EXISTS LEARN_READER"
    ) < conn.executed.index("DROP DATABASE IF EXISTS LEARN_SNOWFLAKE")


GRANT_COLUMNS = ["created_on", "privilege", "granted_on", "name", "granted_to", "grantee_name", "grant_option"]
FUTURE_COLUMNS = ["created_on", "privilege", "grant_on", "name", "grant_to", "grantee_name", "grant_option"]


def test_grant_exists_matches_role_grant(tmp_path):
    conn = FakeConnection({"SHOW GRANTS TO ROLE LEARN_ROLE": (GRANT_COLUMNS, [
        ("t", "USAGE", "DATABASE", "LEARN_SNOWFLAKE", "ROLE", "LEARN_ROLE", "false"),
        ("t", "USAGE", "SCHEMA", 'LEARN_SNOWFLAKE."RAW"', "ROLE", "LEARN_ROLE", "false"),
        ("t", "USAGE", "ROLE", "LEARN_READER", "ROLE", "LEARN_ROLE", "false"),
    ])})
    rules = [
        {"type": "grant_exists", "role": "LEARN_ROLE", "privilege": "usage", "on": "DATABASE", "name": "learn_snowflake"},
        {"type": "grant_exists", "role": "LEARN_ROLE", "privilege": "USAGE", "on": "SCHEMA", "name": "RAW"},
        {"type": "grant_exists", "role": "LEARN_ROLE", "privilege": "USAGE", "on": "ROLE", "name": "LEARN_READER"},
    ]
    result = run(tmp_path, rules, conn)
    assert result.passed, [t.message for t in result.failed_tests]
    assert conn.executed == ["SHOW GRANTS TO ROLE LEARN_ROLE"] * 3


def test_grant_exists_name_match_is_whole_segment(tmp_path):
    conn = FakeConnection({"SHOW GRANTS TO ROLE LEARN_ROLE": (GRANT_COLUMNS, [
        ("t", "USAGE", "SCHEMA", "LEARN_SNOWFLAKE.MYRAW", "ROLE", "LEARN_ROLE", "false"),
    ])})
    rule = {"type": "grant_exists", "role": "LEARN_ROLE", "privilege": "USAGE", "on": "SCHEMA", "name": "RAW"}
    assert not run(tmp_path, [rule], conn).passed


def test_grant_exists_reads_future_grant_columns(tmp_path):
    conn = FakeConnection({"SHOW FUTURE GRANTS IN SCHEMA LEARN_SNOWFLAKE.RAW": (FUTURE_COLUMNS, [
        ("t", "SELECT", "TABLE", 'LEARN_SNOWFLAKE.RAW."<TABLE>"', "ROLE", "LEARN_READER", "false"),
        ("t", "SELECT", "VIEW", "LEARN_SNOWFLAKE.RAW.<VIEW>", "ROLE", "LEARN_READER", "false"),
        ("t", "INSERT", "TABLE", "LEARN_SNOWFLAKE.RAW.<TABLE>", "ROLE", "OTHER_ROLE", "false"),
    ])})
    ok = {"type": "grant_exists", "role": "LEARN_READER", "privilege": "SELECT", "on": "TABLE",
          "future": True, "schema": "LEARN_SNOWFLAKE.RAW"}
    view = {**ok, "on": "VIEW"}
    result = run(tmp_path, [ok, view], conn)
    assert result.passed, [t.message for t in result.failed_tests]
    assert conn.executed == ["SHOW FUTURE GRANTS IN SCHEMA LEARN_SNOWFLAKE.RAW"] * 2

    wrong_role = {**ok, "role": "OTHER_ROLE"}
    wrong_schema = {**ok, "schema": "LEARN_SNOWFLAKE.WORK"}
    for rule in (wrong_role, wrong_schema):
        conn = FakeConnection({"SHOW FUTURE GRANTS IN SCHEMA": (FUTURE_COLUMNS, [
            ("t", "SELECT", "TABLE", "LEARN_SNOWFLAKE.RAW.<TABLE>", "ROLE", "LEARN_READER", "false"),
        ])})
        assert not run(tmp_path, [rule], conn).passed


def test_grant_exists_reports_missing_grant(tmp_path):
    conn = FakeConnection({"SHOW GRANTS TO ROLE LEARN_READER": (GRANT_COLUMNS, [
        ("t", "USAGE", "DATABASE", "LEARN_SNOWFLAKE", "ROLE", "LEARN_READER", "false"),
    ])})
    rule = {"type": "grant_exists", "role": "LEARN_READER", "privilege": "SELECT", "on": "TABLE", "name": "RAW_ORDERS"}
    result = run(tmp_path, [rule], conn)
    assert not result.passed
    message = result.failed_tests[0].message
    assert "LEARN_READER" in message and "SELECT" in message and "RAW_ORDERS" in message
    assert "USAGE on DATABASE LEARN_SNOWFLAKE" in message

    empty = FakeConnection({"SHOW GRANTS TO ROLE": (GRANT_COLUMNS, [])})
    result = run(tmp_path, [rule], empty)
    assert not result.passed
    assert "no grants" in result.failed_tests[0].message


def test_grant_exists_requires_its_fields(tmp_path):
    result = run(tmp_path, [{"type": "grant_exists", "role": "LEARN_ROLE"}], FakeConnection())
    assert not result.passed
    assert "privilege" in result.tests[0].message
    future_without_schema = {"type": "grant_exists", "role": "R", "privilege": "SELECT", "on": "TABLE", "future": True}
    result = run(tmp_path, [future_without_schema], FakeConnection())
    assert "schema" in result.tests[0].message


DESC_USER = (["property", "value", "default", "description"], [
    ("NAME", "LEARN_SVC", "null", "Name"),
    ("TYPE", "SERVICE", "null", "Type"),
    ("DEFAULT_ROLE", "LEARN_READER", "null", "Default role"),
    ("RSA_PUBLIC_KEY_FP", "SHA256:abc123", "null", "Fingerprint"),
    ("RSA_PUBLIC_KEY_2_FP", "null", "null", "Fingerprint 2"),
])
DESC_FORMAT = (["property", "property_type", "property_value", "property_default"], [
    ("TYPE", "String", "CSV", "CSV"),
    ("SKIP_HEADER", "Integer", "1", "0"),
])


def test_describe_property_expected_startswith_not_null(tmp_path):
    conn = FakeConnection({
        "DESC USER LEARN_SVC": DESC_USER,
        "DESC FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT": DESC_FORMAT,
    })
    rules = [
        {"type": "describe_property", "describe": "USER LEARN_SVC", "property": "type", "expected": "service"},
        {"type": "describe_property", "describe": "USER LEARN_SVC", "property": "DEFAULT_ROLE", "expected": "LEARN_READER"},
        {"type": "describe_property", "describe": "USER LEARN_SVC", "property": "RSA_PUBLIC_KEY_FP", "startswith": "sha256:"},
        {"type": "describe_property", "describe": "USER LEARN_SVC", "property": "RSA_PUBLIC_KEY_FP", "not_null": True},
        {"type": "describe_property", "describe": "FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT",
         "property": "SKIP_HEADER", "expected": "1"},
    ]
    result = run(tmp_path, rules, conn)
    assert result.passed, [t.message for t in result.failed_tests]
    assert conn.executed[0] == "DESC USER LEARN_SVC"
    assert conn.executed[-1] == "DESC FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT"


def test_describe_property_failures_say_what_was_found(tmp_path):
    conn = FakeConnection({"DESC USER LEARN_SVC": DESC_USER})
    base = {"type": "describe_property", "describe": "USER LEARN_SVC"}
    wrong = run(tmp_path, [{**base, "property": "TYPE", "expected": "PERSON"}], conn)
    assert not wrong.passed
    assert "PERSON" in wrong.failed_tests[0].message and "SERVICE" in wrong.failed_tests[0].message

    prefix = run(tmp_path, [{**base, "property": "RSA_PUBLIC_KEY_FP", "startswith": "MD5:"}], conn)
    assert not prefix.passed and "SHA256:abc123" in prefix.failed_tests[0].message

    unset = run(tmp_path, [{**base, "property": "RSA_PUBLIC_KEY_2_FP", "not_null": True}], conn)
    assert not unset.passed and "no value" in unset.failed_tests[0].message

    absent = run(tmp_path, [{**base, "property": "NO_SUCH", "expected": "x"}], conn)
    assert not absent.passed
    assert "NO_SUCH" in absent.failed_tests[0].message and "DEFAULT_ROLE" in absent.failed_tests[0].message

    no_mode = run(tmp_path, [{**base, "property": "TYPE"}], conn)
    assert not no_mode.passed
    assert "expected" in no_mode.tests[0].message and "startswith" in no_mode.tests[0].message


def test_stage_file_exists_accepts_gz_suffix(tmp_path):
    listing = "LIST @LEARN_SNOWFLAKE.RAW.LANDING"
    conn = FakeConnection({listing: (["name", "size", "md5", "last_modified"], [
        ("landing/raw_customers.csv.gz", 1, "m", "t"),
        ("landing/order_events.json", 1, "m", "t"),
    ])})
    stage = "@LEARN_SNOWFLAKE.RAW.LANDING"
    rules = [
        {"type": "stage_file_exists", "stage": stage, "path": "raw_customers.csv"},
        {"type": "stage_file_exists", "stage": stage, "path": "raw_customers.csv.gz"},
        {"type": "stage_file_exists", "stage": stage, "path": "order_events.json"},
    ]
    assert run(tmp_path, rules, conn).passed
    assert conn.executed == [listing] * 3

    missing = run(tmp_path, [{"type": "stage_file_exists", "stage": stage, "path": "raw_orders.csv"}], conn)
    assert not missing.passed
    message = missing.failed_tests[0].message
    assert "raw_orders.csv" in message and stage in message and "raw_customers.csv.gz" in message

    empty = FakeConnection({listing: (["name", "size"], [])})
    result = run(tmp_path, [{"type": "stage_file_exists", "stage": stage, "path": "raw_orders.csv"}], empty)
    assert not result.passed and "no files" in result.failed_tests[0].message


def test_drop_course_objects_drops_dbt_user_and_transformer_role():
    conn = FakeConnection()
    drop_course_objects(conn)
    order = conn.executed.index
    assert order("DROP USER IF EXISTS LEARN_SVC") < order("DROP ROLE IF EXISTS LEARN_READER")
    assert order("DROP USER IF EXISTS LEARN_DBT") < order("DROP ROLE IF EXISTS LEARN_TRANSFORMER")
    assert max(order("DROP USER IF EXISTS LEARN_SVC"), order("DROP USER IF EXISTS LEARN_DBT")) < min(
        order("DROP ROLE IF EXISTS LEARN_READER"), order("DROP ROLE IF EXISTS LEARN_TRANSFORMER")
    )


class SequenceConnection(FakeConnection):
    """Answers TASK_HISTORY queries with the next response in `history`, repeating the last one."""

    def __init__(self, history: list[tuple[list[str], list[tuple]]], responses=None):
        super().__init__(responses)
        self.history = list(history)

    def execute_string(self, sql_text: str, remove_comments: bool = False):
        if "TASK_HISTORY" not in sql_text:
            return super().execute_string(sql_text, remove_comments)
        self.executed.append(sql_text.strip())
        columns, rows = self.history.pop(0) if len(self.history) > 1 else self.history[0]
        return [FakeCursor(columns, rows)]


class FakeClock:
    def __init__(self):
        self.now = 0.0
        self.sleeps: list[float] = []

    def __call__(self) -> float:
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.now += seconds


@pytest.fixture
def clock(monkeypatch):
    fake = FakeClock()
    monkeypatch.setattr(sf, "_clock", fake)
    monkeypatch.setattr(sf, "_sleep", fake.sleep)
    return fake


HISTORY_COLUMNS = ["STATE", "ERROR_MESSAGE"]
TASK = "LEARN_SNOWFLAKE.WORK.APPLY_ORDERS"


def test_task_history_polls_until_terminal_state(tmp_path, clock):
    conn = SequenceConnection([
        (HISTORY_COLUMNS, []),
        (HISTORY_COLUMNS, [("SCHEDULED", None)]),
        (HISTORY_COLUMNS, [("EXECUTING", None)]),
        (HISTORY_COLUMNS, [("SUCCEEDED", None)]),
    ])
    rule = {"type": "task_history", "task": TASK, "poll_seconds": 5}
    result = run(tmp_path, [rule], conn)
    assert result.passed, result.tests
    queries = [s for s in conn.executed if "TASK_HISTORY" in s]
    assert len(queries) == 4
    assert clock.sleeps == [5, 5, 5]
    sql = queries[0]
    assert "LEARN_SNOWFLAKE.INFORMATION_SCHEMA.TASK_HISTORY(" in sql
    assert "TASK_NAME => 'APPLY_ORDERS'" in sql
    assert "DATABASE_NAME => 'LEARN_SNOWFLAKE'" in sql and "SCHEMA_NAME => 'WORK'" in sql
    assert "ORDER BY SCHEDULED_TIME DESC LIMIT 1" in sql


def test_task_history_timeout_says_still_running(tmp_path, clock):
    conn = SequenceConnection([(HISTORY_COLUMNS, [("EXECUTING", None)])])
    rule = {"type": "task_history", "task": TASK, "wait_seconds": 12, "poll_seconds": 5}
    result = run(tmp_path, [rule], conn)
    assert not result.passed
    message = result.failed_tests[0].message
    assert "still" in message and "EXECUTING" in message
    assert "press v again" in message.lower()
    assert "failed" not in message.lower()
    assert clock.now <= 12
    assert sum(clock.sleeps) == 12

    never = run(tmp_path, [rule], SequenceConnection([(HISTORY_COLUMNS, [])]))
    assert not never.passed
    assert "press v again" in never.failed_tests[0].message.lower()


def test_task_history_failed_shows_error_message(tmp_path, clock):
    conn = SequenceConnection([(HISTORY_COLUMNS, [("FAILED", "Object 'WORK.ORDERS_CURRENT' does not exist")])])
    result = run(tmp_path, [{"type": "task_history", "task": TASK}], conn)
    assert not result.passed
    message = result.failed_tests[0].message
    assert "FAILED" in message and "SUCCEEDED" in message
    assert "Object 'WORK.ORDERS_CURRENT' does not exist" in message
    assert clock.sleeps == []

    skipped = SequenceConnection([(HISTORY_COLUMNS, [("SKIPPED", None)])])
    assert run(tmp_path, [{"type": "task_history", "task": TASK, "expected": "skipped"}], skipped).passed

    short = run(tmp_path, [{"type": "task_history", "task": "WORK.APPLY_ORDERS"}], conn)
    assert not short.passed and "database.schema.task" in short.failed_tests[0].message


def test_object_text_contains_ignores_case_and_whitespace(tmp_path):
    condition = "SYSTEM$STREAM_HAS_DATA(\n    'LEARN_SNOWFLAKE.WORK.ORDERS_STREAM')"
    conn = FakeConnection({"SHOW TASKS LIKE 'APPLY_ORDERS'": (
        ["name", "condition", "definition"],
        [("APPLY_ORDERS", condition, "MERGE INTO WORK.ORDERS_CURRENT t\n  USING   WORK.ORDERS_STREAM s ON t.id = s.id")],
    )})
    base = {"type": "object_text", "show": "TASKS", "name": "APPLY_ORDERS", "in": "SCHEMA LEARN_SNOWFLAKE.WORK"}
    rules = [
        {**base, "column": "condition", "contains": "system$stream_has_data( 'learn_snowflake.work.orders_stream')"},
        {**base, "column": "definition", "contains": "using work.orders_stream"},
    ]
    result = run(tmp_path, rules, conn)
    assert result.passed, result.tests
    assert conn.executed[0] == "SHOW TASKS LIKE 'APPLY_ORDERS' IN SCHEMA LEARN_SNOWFLAKE.WORK"

    miss = run(tmp_path, [{**base, "column": "definition", "contains": "DELETE FROM"}], conn)
    assert not miss.passed
    message = miss.failed_tests[0].message
    assert "DELETE FROM" in message and "definition" in message

    absent = FakeConnection({"SHOW TASKS": (["name", "definition"], [])})
    gone = run(tmp_path, [{**base, "column": "definition", "contains": "MERGE"}], absent)
    assert not gone.passed and "APPLY_ORDERS not found" in gone.failed_tests[0].message


class FakeRunner:
    def __init__(self, returncode: int = 0, output: str = ""):
        self.returncode, self.output = returncode, output
        self.calls: list[dict] = []

    def __call__(self, argv, cwd, env, timeout):
        self.calls.append({"argv": argv, "cwd": cwd, "env": env, "timeout": timeout})
        return self.returncode, self.output


DBT = "/venv/bin/dbt"
PROJECT = "exercises/stage7/learn_dbt"


def test_dbt_command_passes_on_exit_zero(tmp_path, monkeypatch):
    runner = FakeRunner(0, "Running with dbt=1.12.3\nDone. PASS=4 WARN=0 ERROR=0 SKIP=0 TOTAL=4\n")
    monkeypatch.setattr(sf, "_run_process", runner)
    monkeypatch.setattr(sf, "_find_dbt", lambda: DBT)
    monkeypatch.setenv("SNOWFLAKE_PRIVATE_KEY_PASSPHRASE", "secret")
    rule = {"type": "dbt_command", "args": ["build", "--select", "staging"], "target": "ci"}
    result = run(tmp_path, [rule], FakeConnection())
    assert result.passed, result.tests
    call = runner.calls[0]
    assert call["argv"] == [DBT, "build", "--select", "staging", "--project-dir", PROJECT,
                            "--profiles-dir", PROJECT, "--target", "ci"]
    assert call["cwd"] == tmp_path
    assert call["env"]["SNOWFLAKE_PRIVATE_KEY_PASSPHRASE"] == "secret"
    assert call["env"]["DBT_USE_COLORS"] == "false"
    assert call["timeout"] == 600
    assert "PASS=4" in result.tests[0].message


def test_dbt_command_failure_shows_tail_and_command(tmp_path, monkeypatch):
    lines = [f"line {i}" for i in range(1, 31)]
    runner = FakeRunner(1, "\n".join(lines) + "\n")
    monkeypatch.setattr(sf, "_run_process", runner)
    monkeypatch.setattr(sf, "_find_dbt", lambda: DBT)
    rule = {"type": "dbt_command", "args": ["build", "--select", "staging"]}
    result = run(tmp_path, [rule], FakeConnection())
    assert not result.passed
    assert len(result.tests) == 1
    message = result.tests[0].message
    assert "line 11" in message and "line 30" in message
    assert "line 10\n" not in message and "line 1\n" not in message
    assert f"{DBT} build --select staging --project-dir {PROJECT} --profiles-dir {PROJECT}" in message
    assert str(tmp_path) in message
    assert "Traceback" not in message


def test_dbt_command_missing_dbt_says_uv_sync(tmp_path, monkeypatch):
    runner = FakeRunner()
    monkeypatch.setattr(sf, "_run_process", runner)
    monkeypatch.setattr(sf, "_find_dbt", lambda: None)
    result = run(tmp_path, [{"type": "dbt_command", "args": ["debug"]}], FakeConnection())
    assert not result.passed
    assert len(result.tests) == 1
    assert "uv sync" in result.tests[0].message
    assert runner.calls == []


def test_task_history_ignores_runs_before_the_file_ran(tmp_path, clock):
    started = datetime(2026, 12, 6, 5, 0, 0, 123456, tzinfo=timezone(timedelta(hours=-8)))
    conn = SequenceConnection(
        [(HISTORY_COLUMNS, [("SUCCEEDED", None)])],
        responses={"SELECT CURRENT_TIMESTAMP()": (["CURRENT_TIMESTAMP()"], [(started,)])},
    )
    rules = [{"type": "run_file"}, {"type": "task_history", "task": TASK}]
    assert run(tmp_path, rules, conn, "EXECUTE TASK WORK.APPLY_ORDERS;").passed
    assert conn.executed[:2] == ["SELECT CURRENT_TIMESTAMP()", "EXECUTE TASK WORK.APPLY_ORDERS"]
    sql = next(s for s in conn.executed if "TASK_HISTORY" in s)
    assert ("SCHEDULED_TIME_RANGE_START => TO_TIMESTAMP_LTZ('2026-12-06T05:00:00.123456-08:00', "
            "'YYYY-MM-DD\"T\"HH24:MI:SS.FFTZH:TZM')") in sql

    whole_second = SequenceConnection(
        [(HISTORY_COLUMNS, [("SUCCEEDED", None)])],
        responses={"SELECT CURRENT_TIMESTAMP()": (["CURRENT_TIMESTAMP()"], [(started.replace(microsecond=0),)])},
    )
    assert run(tmp_path, rules, whole_second, "EXECUTE TASK WORK.APPLY_ORDERS;").passed
    assert "'2026-12-06T05:00:00.000000-08:00'" in next(s for s in whole_second.executed if "TASK_HISTORY" in s)

    alone = SequenceConnection([(HISTORY_COLUMNS, [("SUCCEEDED", None)])])
    assert run(tmp_path, [{"type": "task_history", "task": TASK}], alone).passed
    assert "SCHEDULED_TIME_RANGE_START" not in next(s for s in alone.executed if "TASK_HISTORY" in s)


def test_task_history_skips_scheduled_rows(tmp_path, clock):
    conn = SequenceConnection([(HISTORY_COLUMNS, [("SUCCEEDED", None)])])
    assert run(tmp_path, [{"type": "task_history", "task": TASK}], conn).passed
    sql = next(s for s in conn.executed if "TASK_HISTORY" in s)
    where = sql.index("WHERE STATE <> 'SCHEDULED'")
    assert sql.index("RESULT_LIMIT") < where < sql.index("ORDER BY SCHEDULED_TIME DESC LIMIT 1")


def test_dbt_command_timeout_says_did_not_finish(tmp_path, monkeypatch):
    def slow(argv, cwd, env, timeout):
        raise subprocess.TimeoutExpired(argv, timeout)

    monkeypatch.setattr(sf, "_run_process", slow)
    monkeypatch.setattr(sf, "_find_dbt", lambda: DBT)
    result = run(tmp_path, [{"type": "dbt_command", "args": ["build"]}], FakeConnection())
    assert not result.passed
    assert len(result.tests) == 1
    message = result.tests[0].message
    assert "did not finish within 600 s" in message
    assert f"{DBT} build --project-dir {PROJECT} --profiles-dir {PROJECT}" in message


ROLE_STATE = "SELECT CURRENT_ROLE(), CURRENT_SECONDARY_ROLES()"
ROLE_STATE_COLUMNS = ["CURRENT_ROLE()", "CURRENT_SECONDARY_ROLES()"]
SECONDARY_ALL = '{"roles":"LEARN_ANALYST,LEARN_TRANSFORMER","value":"ALL"}'
SECONDARY_NONE = '{"roles":"","value":""}'


def role_conn(secondary: str = SECONDARY_ALL, **kwargs) -> FakeConnection:
    responses = {
        ROLE_STATE: (ROLE_STATE_COLUMNS, [("ACCOUNTADMIN", secondary)]),
        "SELECT email FROM": (["EMAIL"], [("***MASKED***",)]),
    }
    return FakeConnection(responses, **kwargs)


MASKED_RULE = {"type": "query_value", "as_role": "LEARN_READER",
               "sql": "SELECT email FROM LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII LIMIT 1",
               "expected": "***MASKED***"}


def test_query_value_as_role_switches_and_restores(tmp_path):
    conn = role_conn()
    result = run(tmp_path, [MASKED_RULE], conn)
    assert result.passed, result.tests
    assert conn.executed == [
        ROLE_STATE,
        "USE ROLE LEARN_READER",
        "USE SECONDARY ROLES NONE",
        MASKED_RULE["sql"],
        'USE ROLE "ACCOUNTADMIN"',
        "USE SECONDARY ROLES ALL",
    ]


def test_query_value_as_role_restores_role_after_failure(tmp_path):
    conn = role_conn(errors={"SELECT email FROM": RuntimeError("insufficient privileges")})
    result = run(tmp_path, [MASKED_RULE], conn)
    assert not result.passed
    assert len(result.tests) == 1
    message = result.tests[0].message
    assert "LEARN_READER" in message and "insufficient privileges" in message
    assert conn.executed[-2:] == ['USE ROLE "ACCOUNTADMIN"', "USE SECONDARY ROLES ALL"]

    wrong = role_conn()
    miss = run(tmp_path, [{**MASKED_RULE, "expected": "x@example.com"}], wrong)
    assert not miss.passed
    assert "LEARN_READER" in miss.tests[0].message and "***MASKED***" in miss.tests[0].message
    assert wrong.executed[-2:] == ['USE ROLE "ACCOUNTADMIN"', "USE SECONDARY ROLES ALL"]


def test_query_value_as_role_turns_off_secondary_roles(tmp_path):
    conn = role_conn()
    assert run(tmp_path, [MASKED_RULE], conn).passed
    assert conn.executed.index("USE SECONDARY ROLES NONE") < conn.executed.index(MASKED_RULE["sql"])
    assert conn.executed.index("USE ROLE LEARN_READER") < conn.executed.index("USE SECONDARY ROLES NONE")

    off = role_conn(SECONDARY_NONE)
    assert run(tmp_path, [MASKED_RULE], off).passed
    assert off.executed[-1] == "USE SECONDARY ROLES NONE"

    plain = FakeConnection({"SELECT 1": (["1"], [(1,)])})
    assert run(tmp_path, [{"type": "query_value", "sql": "SELECT 1", "expected": 1}], plain).passed
    assert plain.executed == ["SELECT 1"]


POLICY_COLUMNS = ["POLICY_NAME", "POLICY_KIND", "REF_COLUMN_NAME"]
POLICY_TABLE = "LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII"


def test_policy_attached_matches_column_policy(tmp_path):
    conn = FakeConnection({"POLICY_REFERENCES": (POLICY_COLUMNS, [
        ("ORDERS_BY_STATUS", "ROW_ACCESS_POLICY", None),
        ("EMAIL_MASK", "MASKING_POLICY", "EMAIL"),
    ])})
    rule = {"type": "policy_attached", "table": POLICY_TABLE, "policy": "email_mask",
            "column": "email", "kind": "masking_policy"}
    assert run(tmp_path, [rule], conn).passed
    assert conn.executed == [
        "SELECT POLICY_NAME, POLICY_KIND, REF_COLUMN_NAME FROM TABLE("
        "LEARN_SNOWFLAKE.INFORMATION_SCHEMA.POLICY_REFERENCES("
        f"REF_ENTITY_NAME => '{POLICY_TABLE}', REF_ENTITY_DOMAIN => 'table'))"
    ]

    qualified = {**rule, "policy": "LEARN_SNOWFLAKE.WORK.EMAIL_MASK"}
    assert run(tmp_path, [qualified], conn).passed
    table_level = {"type": "policy_attached", "table": POLICY_TABLE, "policy": "ORDERS_BY_STATUS"}
    assert run(tmp_path, [table_level], conn).passed


def test_policy_attached_lists_found_policies_on_miss(tmp_path):
    conn = FakeConnection({"POLICY_REFERENCES": (POLICY_COLUMNS, [("EMAIL_MASK", "MASKING_POLICY", "EMAIL")])})
    base = {"type": "policy_attached", "table": POLICY_TABLE, "policy": "EMAIL_MASK"}
    wrong_column = run(tmp_path, [{**base, "column": "LAST_NAME"}], conn)
    assert not wrong_column.passed
    message = wrong_column.tests[0].message
    assert "EMAIL_MASK" in message and "MASKING_POLICY" in message and "EMAIL" in message

    wrong_kind = run(tmp_path, [{**base, "kind": "ROW_ACCESS_POLICY"}], conn)
    assert not wrong_kind.passed

    other = run(tmp_path, [{**base, "policy": "PII_TAG_MASK"}], conn)
    assert not other.passed and "EMAIL_MASK" in other.tests[0].message

    none = FakeConnection({"POLICY_REFERENCES": (POLICY_COLUMNS, [])})
    result = run(tmp_path, [base], none)
    assert not result.passed and "no policies" in result.tests[0].message

    bad = run(tmp_path, [{"type": "policy_attached", "table": "CUSTOMERS_PII", "policy": "X"}], conn)
    assert not bad.passed and "database.schema.table" in bad.tests[0].message


def test_python_script_passes_on_exit_zero(tmp_path, monkeypatch):
    runner = FakeRunner(0, "loading\nall 3 checks ok\n")
    monkeypatch.setattr(sf, "_run_process", runner)
    monkeypatch.setenv("SNOWFLAKE_CONNECTION", "learn")
    script = tmp_path / "exercises/stage10/udf.py"
    script.parent.mkdir(parents=True)
    script.write_text("print('ok')")
    rule = {"type": "python_script", "script": "exercises/stage10/udf.py", "args": ["--rows", "5"]}
    result = run(tmp_path, [rule], FakeConnection())
    assert result.passed, result.tests
    call = runner.calls[0]
    assert call["argv"] == [sf.sys.executable, "exercises/stage10/udf.py", "--rows", "5"]
    assert call["cwd"] == tmp_path
    assert call["env"]["SNOWFLAKE_CONNECTION"] == "learn"
    assert call["timeout"] == 300
    assert "all 3 checks ok" in result.tests[0].message

    default = FakeRunner(0, "done\n")
    monkeypatch.setattr(sf, "_run_process", default)
    assert run(tmp_path, [{"type": "python_script"}], FakeConnection()).passed
    assert default.calls[0]["argv"] == [sf.sys.executable, EXERCISE]


def test_python_script_failure_shows_tail_and_command(tmp_path, monkeypatch):
    lines = [f"line {i}" for i in range(1, 31)] + ["Traceback (most recent call last):", "ValueError: boom"]
    runner = FakeRunner(1, "\n".join(lines) + "\n")
    monkeypatch.setattr(sf, "_run_process", runner)
    rule = {"type": "python_script", "args": "--rows 5"}
    result = run(tmp_path, [rule], FakeConnection())
    assert not result.passed
    assert len(result.tests) == 1
    message = result.tests[0].message
    assert "exited with code 1" in message
    assert "ValueError: boom" in message and "line 13" in message
    assert "line 12\n" not in message and "line 1\n" not in message
    assert f"{shlex.quote(sf.sys.executable)} {EXERCISE} --rows 5" in message
    assert str(tmp_path) in message


def test_python_script_timeout_says_did_not_finish(tmp_path, monkeypatch):
    def slow(argv, cwd, env, timeout):
        raise subprocess.TimeoutExpired(argv, timeout)

    monkeypatch.setattr(sf, "_run_process", slow)
    result = run(tmp_path, [{"type": "python_script"}], FakeConnection())
    assert not result.passed
    assert len(result.tests) == 1
    message = result.tests[0].message
    assert "did not finish within 300 s" in message
    assert f"{shlex.quote(sf.sys.executable)} {EXERCISE}" in message


def test_python_script_missing_file_fails(tmp_path, monkeypatch):
    runner = FakeRunner()
    monkeypatch.setattr(sf, "_run_process", runner)
    result = run(tmp_path, [{"type": "python_script", "script": "exercises/nope.py"}], FakeConnection())
    assert not result.passed
    assert "exercises/nope.py" in result.tests[0].message
    assert runner.calls == []


def test_python_script_isolated_runs_uv_script(tmp_path, monkeypatch):
    runner = FakeRunner(1, "Traceback (most recent call last):\nImportError: boom\n")
    monkeypatch.setattr(sf, "_run_process", runner)
    monkeypatch.setattr(sf, "_find_uv", lambda: "/usr/local/bin/uv")
    monkeypatch.setenv("SNOWFLAKE_CONNECTION", "learn")
    script = tmp_path / "exercises/stage10/snowpark.py"
    script.parent.mkdir(parents=True)
    script.write_text("print('ok')")
    rule = {"type": "python_script", "script": "exercises/stage10/snowpark.py",
            "args": ["--rows", "5"], "isolated": True}
    result = run(tmp_path, [rule], FakeConnection())
    argv = ["uv", "run", "--script", "exercises/stage10/snowpark.py", "--rows", "5"]
    call = runner.calls[0]
    assert call["argv"] == argv
    assert call["cwd"] == tmp_path
    assert call["env"]["SNOWFLAKE_CONNECTION"] == "learn"
    assert call["timeout"] == 300
    assert not result.passed and len(result.tests) == 1
    message = result.tests[0].message
    assert "exited with code 1" in message and "ImportError: boom" in message
    assert "uv run --script exercises/stage10/snowpark.py --rows 5" in message
    assert sf.sys.executable not in message

    ok = FakeRunner(0, "snowpark 1.59.0\n")
    monkeypatch.setattr(sf, "_run_process", ok)
    passed = run(tmp_path, [{**rule, "isolated": True}], FakeConnection())
    assert passed.passed, passed.tests
    assert "snowpark 1.59.0" in passed.tests[0].message

    plain = FakeRunner(0, "ok\n")
    monkeypatch.setattr(sf, "_run_process", plain)
    assert run(tmp_path, [{**rule, "isolated": False}], FakeConnection()).passed
    assert plain.calls[0]["argv"][0] == sf.sys.executable


def test_python_script_isolated_without_uv_says_so(tmp_path, monkeypatch):
    runner = FakeRunner()
    monkeypatch.setattr(sf, "_run_process", runner)
    monkeypatch.setattr(sf, "_find_uv", lambda: None)
    result = run(tmp_path, [{"type": "python_script", "isolated": True}], FakeConnection())
    assert not result.passed
    assert len(result.tests) == 1
    assert "uv is not installed" in result.tests[0].message
    assert "PATH" in result.tests[0].message
    assert runner.calls == []


# ---------------------------------------------------------------------------
# dash_valid, streamlit_exists
# ---------------------------------------------------------------------------

WS = "LEARN_SNOWFLAKE.WORK.COURSE_WS"
DASH_RULE = {"type": "dash_valid", "workspace": WS, "path": "dashboards/orders.dash"}


def good_dash(**changes) -> dict:
    dash = {
        "spec_version": 2,
        "tabs": [{"tab_id": "default", "tiles": [
            {"tile_id": "header", "type": "text"},
            {"tile_id": "kpi", "datasources": ["ds-kpi"]},
            {"tile_id": "by-month", "datasources": ["ds-month"]},
        ]}],
        "layout": {"default": {}},
        "datasources": {
            "ds-kpi": {"type": "sql", "sql": "SELECT COUNT(*) AS n FROM DBT_PROD.ORDERS"},
            "ds-month": {"type": "sql", "sql": "SELECT 1 AS m"},
        },
    }
    return {**dash, **changes}


def serve_dash(monkeypatch, content, seen: list | None = None):
    """Replace the workspace download: write `content` (None = file missing) into dest."""
    def fake(conn, workspace, path, dest):
        if seen is not None:
            seen.append((workspace, path, dest))
        if content is None:
            return None
        local = dest / Path(path).name
        local.write_text(content if isinstance(content, str) else json.dumps(content))
        return local
    monkeypatch.setattr(sf, "_fetch_workspace_file", fake)


ROW = (["N"], [(1,)])


def test_dash_valid_passes_on_good_file(tmp_path, monkeypatch):
    serve_dash(monkeypatch, good_dash())
    conn = FakeConnection({"SELECT * FROM (": ROW})
    result = run(tmp_path, [DASH_RULE], conn)
    assert result.passed, [t.message for t in result.failed_tests]
    assert conn.executed == [
        "SELECT * FROM (\nSELECT COUNT(*) AS n FROM DBT_PROD.ORDERS\n) LIMIT 1",
        "SELECT * FROM (\nSELECT 1 AS m\n) LIMIT 1",
    ]


def test_dash_valid_reports_bad_json_line(tmp_path, monkeypatch):
    serve_dash(monkeypatch, '{\n  "spec_version": 2,\n}\n')
    conn = FakeConnection()
    result = run(tmp_path, [DASH_RULE], conn)
    assert [t.passed for t in result.tests] == [True, False]
    # the line number differs between Python versions, so only check the pattern
    assert re.fullmatch(r"not valid JSON: line \d+ column \d+: .+", result.tests[1].message)
    assert conn.executed == []


def test_dash_valid_names_tile_with_missing_datasource(tmp_path, monkeypatch):
    dash = good_dash()
    dash["tabs"][0]["tiles"][2]["datasources"] = ["ds-mnoth"]
    serve_dash(monkeypatch, dash)
    conn = FakeConnection({"SELECT * FROM (": ROW})
    result = run(tmp_path, [DASH_RULE], conn)
    assert len(result.failed_tests) == 1
    assert "by-month" in result.failed_tests[0].message
    assert "ds-mnoth" in result.failed_tests[0].message
    assert conn.executed == []


def test_dash_valid_missing_top_level_key_and_version(tmp_path, monkeypatch):
    dash = good_dash()
    del dash["layout"]
    serve_dash(monkeypatch, dash)
    assert "layout" in run(tmp_path, [DASH_RULE], FakeConnection()).failed_tests[0].message
    serve_dash(monkeypatch, good_dash(spec_version=1))
    assert "spec_version" in run(tmp_path, [DASH_RULE], FakeConnection()).failed_tests[0].message


def test_dash_valid_runs_every_datasource_after_one_fails(tmp_path, monkeypatch):
    serve_dash(monkeypatch, good_dash())
    conn = FakeConnection(
        {"SELECT * FROM (": ROW},
        errors={"COUNT(*)": RuntimeError("000904: invalid identifier 'ORDER_IDD'")},
    )
    result = run(tmp_path, [DASH_RULE], conn)
    assert len(conn.executed) == 2
    ds = [t for t in result.tests if "datasource" in t.name]
    assert [t.passed for t in ds] == [False, True]
    assert "ORDER_IDD" in ds[0].message
    assert "ds-kpi" in ds[0].name


def test_dash_valid_reports_datasource_with_no_rows(tmp_path, monkeypatch):
    serve_dash(monkeypatch, good_dash())
    conn = FakeConnection({"COUNT(*)": (["N"], []), "SELECT 1 AS m": ROW})
    failed = run(tmp_path, [DASH_RULE], conn).failed_tests
    assert len(failed) == 1 and "returned no rows" in failed[0].message


def test_dash_valid_missing_file_message_and_cleanup(tmp_path, monkeypatch):
    seen: list = []
    serve_dash(monkeypatch, None, seen)
    conn = FakeConnection()
    result = run(tmp_path, [DASH_RULE], conn)
    assert len(result.tests) == 1 and not result.tests[0].passed
    assert result.tests[0].message == f"`dashboards/orders.dash` not found in workspace {WS}"
    assert conn.executed == []
    assert not seen[0][2].exists()

    # the folder also goes when parsing fails
    seen.clear()
    serve_dash(monkeypatch, "{", seen)
    run(tmp_path, [DASH_RULE], FakeConnection())
    assert not seen[0][2].exists()


def test_dash_valid_probe_survives_trailing_comment_and_semicolon(tmp_path, monkeypatch):
    dash = good_dash()
    dash["datasources"]["ds-kpi"]["sql"] = "SELECT 1 AS n -- the count\n"
    dash["datasources"]["ds-month"]["sql"] = "SELECT 1 AS m;  \n"
    serve_dash(monkeypatch, dash)
    conn = FakeConnection({"SELECT * FROM (": ROW})
    assert run(tmp_path, [DASH_RULE], conn).passed
    assert conn.executed == [
        "SELECT * FROM (\nSELECT 1 AS n -- the count\n) LIMIT 1",
        "SELECT * FROM (\nSELECT 1 AS m\n) LIMIT 1",
    ]


def test_dash_valid_skips_templated_sql(tmp_path, monkeypatch):
    dash = good_dash()
    dash["datasources"]["ds-month"]["sql"] = "SELECT * FROM t WHERE m = {{month}}"
    serve_dash(monkeypatch, dash)
    conn = FakeConnection({"SELECT * FROM (": ROW})
    result = run(tmp_path, [DASH_RULE], conn)
    assert result.passed
    assert len(conn.executed) == 1
    assert any(t.name.endswith("(not run: uses filters)") for t in result.tests)


def test_dash_valid_min_tiles(tmp_path, monkeypatch):
    serve_dash(monkeypatch, good_dash())
    conn = FakeConnection({"SELECT * FROM (": ROW})
    assert run(tmp_path, [{**DASH_RULE, "min_tiles": 3}], conn).passed
    result = run(tmp_path, [{**DASH_RULE, "min_tiles": 4}], conn)
    assert not result.passed and "3" in result.failed_tests[0].message


def test_fetch_workspace_file_gets_into_dest(tmp_path):
    listing = ["name"], [(f"snow://workspace/{WS}/versions/head/dashboards/orders.dash",)]
    conn = FakeConnection({"LIST": listing})
    (tmp_path / "orders.dash").write_text("{}")
    got = sf._fetch_workspace_file(conn, WS, "dashboards/orders.dash", tmp_path)
    assert got == tmp_path / "orders.dash"
    assert conn.executed[-1] == (
        f"GET 'snow://workspace/{WS}/versions/head/dashboards/orders.dash' 'file://{tmp_path}/'"
    )
    conn = FakeConnection({"LIST": (["name"], [])})
    assert sf._fetch_workspace_file(conn, WS, "dashboards/orders.dash", tmp_path) is None
    assert len(conn.executed) == 1


class GetWrites(FakeConnection):
    """A fake whose GET drops `files` (relative names) into the target folder."""

    def __init__(self, files: list[str], **kwargs):
        super().__init__(**kwargs)
        self.files = files

    def execute_string(self, sql_text, remove_comments=False):
        if sql_text.startswith("GET "):
            dest = Path(sql_text.rsplit("file://", 1)[1].rstrip("'/"))
            for name in self.files:
                (dest / name).parent.mkdir(parents=True, exist_ok=True)
                (dest / name).write_text("{}")
        return super().execute_string(sql_text, remove_comments)


def test_fetch_workspace_file_falls_back_to_the_only_downloaded_file(tmp_path):
    listing = {"LIST": (["name"], [(f"snow://workspace/{WS}/versions/head/dashboards/orders.dash",)])}
    path = "dashboards/orders.dash"
    one = GetWrites(["nested/renamed.dash"], responses=listing)
    assert sf._fetch_workspace_file(one, WS, path, tmp_path) == tmp_path / "nested" / "renamed.dash"
    for sub, files in (("two", ["a.dash", "b.dash"]), ("none", [])):
        dest = tmp_path / sub
        dest.mkdir()
        assert sf._fetch_workspace_file(GetWrites(files, responses=listing), WS, path, dest) is None


STREAMLIT = "LEARN_SNOWFLAKE.WORK.ORDERS_APP"
SHOW_APP = (["name", "database_name", "schema_name"], [("ORDERS_APP", "LEARN_SNOWFLAKE", "WORK")])
DESC_APP = (
    ["name", "main_file", "query_warehouse", "runtime_name", "live_version_location_uri"],
    [("ORDERS_APP", "streamlit_app.py", "LEARN_WH", "SYSTEM$WAREHOUSE_RUNTIME", "snow://streamlit/x/live")],
)


def test_streamlit_exists_matches_fields(tmp_path):
    rule = {"type": "streamlit_exists", "name": STREAMLIT, "main_file": "STREAMLIT_APP.PY",
            "runtime": "system$warehouse_runtime", "query_warehouse": "learn_wh", "live_version": True}
    conn = FakeConnection({"SHOW STREAMLITS": SHOW_APP, "DESCRIBE STREAMLIT": DESC_APP})
    result = run(tmp_path, [rule], conn)
    assert result.passed, [t.message for t in result.failed_tests]
    assert len(result.tests) == 4
    assert conn.executed == [
        "SHOW STREAMLITS LIKE 'ORDERS_APP' IN SCHEMA LEARN_SNOWFLAKE.WORK",
        f"DESCRIBE STREAMLIT {STREAMLIT}",
    ]
    no_live = (DESC_APP[0], [DESC_APP[1][0][:-1] + (None,)])
    conn = FakeConnection({"SHOW STREAMLITS": SHOW_APP, "DESCRIBE STREAMLIT": no_live})
    assert not run(tmp_path, [{"type": "streamlit_exists", "name": STREAMLIT, "live_version": True}], conn).passed


def test_streamlit_exists_missing_app(tmp_path):
    conn = FakeConnection({"SHOW STREAMLITS": (SHOW_APP[0], [])})
    result = run(tmp_path, [{"type": "streamlit_exists", "name": STREAMLIT, "runtime": "x"}], conn)
    assert [t.passed for t in result.tests] == [False]
    assert result.tests[0].message == f"{STREAMLIT} not found in LEARN_SNOWFLAKE.WORK"
    assert len(conn.executed) == 1


def test_streamlit_exists_wrong_runtime_names_both_values(tmp_path):
    desc = (DESC_APP[0], [DESC_APP[1][0][:3] + ("SYSTEM$ST_CONTAINER_RUNTIME_PY3_11",) + DESC_APP[1][0][4:]])
    conn = FakeConnection({"SHOW STREAMLITS": SHOW_APP, "DESCRIBE STREAMLIT": desc})
    rule = {"type": "streamlit_exists", "name": STREAMLIT, "runtime": "SYSTEM$WAREHOUSE_RUNTIME"}
    failed = run(tmp_path, [rule], conn).failed_tests
    assert len(failed) == 1
    assert "SYSTEM$WAREHOUSE_RUNTIME" in failed[0].message
    assert "SYSTEM$ST_CONTAINER_RUNTIME_PY3_11" in failed[0].message
