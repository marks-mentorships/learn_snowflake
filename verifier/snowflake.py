"""SnowflakeVerifier: runs checks against the learner's own Snowflake trial account.

Each exercise declares its rules in curriculum.yaml under `snowflake_checks`.
This verifier opens one connection (from ~/.snowflake/connections.toml), then
dispatches each rule by `type` to a `_check_*` helper. Add new rule types by
writing a new helper and registering it in RULE_HANDLERS.

Rule types:
  - connection_ok: `SELECT 1` returns.
  - run_file: run every statement in `path` (default: the item's `exercise`)
    from the course root, so `PUT file://<relative path>` resolves. The last
    statement's columns and rows are kept for `last_result`.
  - object_exists: `SHOW {show} LIKE '{name}' [IN {in}]` returns a row.
  - object_property: same SHOW, then `column` equals `expected`
    (case-insensitive, whitespace-trimmed; numbers by value, so `10.00` = `10`).
  - query_value: run `sql` (may be several statements); the first column of
    the first row of the last statement equals `expected`.
  - last_result: the last `run_file` result has every name in `columns`
    (case-insensitive) and at least `min_rows` rows.
  - workspace_file_exists: `LIST 'snow://workspace/{workspace}/versions/head/'`
    has a row whose name ends with `path`.
"""

from __future__ import annotations

import contextlib
import math
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

import yaml

from .base import BaseVerifier, TestResult, VerifyResult

ROOT = Path(os.environ.get("COURSE_ROOT", Path(__file__).parent.parent))
DEFAULT_CONNECTION = "learn"


def connection_name() -> str:
    return os.environ.get("SNOWFLAKE_CONNECTION", DEFAULT_CONNECTION)


_connection_name = connection_name


def connect():
    """Open a connection using the named entry in ~/.snowflake/connections.toml."""
    import snowflake.connector

    return snowflake.connector.connect(connection_name=_connection_name())


def drop_course_objects(conn) -> None:
    conn.execute_string(
        "DROP DATABASE IF EXISTS LEARN_SNOWFLAKE;"
        " DROP WAREHOUSE IF EXISTS LEARN_WH;"
        " DROP WAREHOUSE IF EXISTS LEARN_WH_LOAD;"
    )


# ---------------------------------------------------------------------------
# Curriculum lookup
# ---------------------------------------------------------------------------

def _find_item(item_path: str, root: Path) -> dict | None:
    resolved = Path(item_path).resolve()
    with open(root / "curriculum.yaml") as f:
        curriculum = yaml.safe_load(f)
    for stage in curriculum.get("stages", []):
        for item in stage.get("items", []):
            candidate = item.get("exercise") or item.get("file")
            if candidate and (root / candidate).resolve() == resolved:
                return item
    return None


def _find_snowflake_checks(item_path: str, root: Path = ROOT) -> dict | None:
    """Return the `snowflake_checks` block for the curriculum item matching this path."""
    item = _find_item(item_path, root)
    return item.get("snowflake_checks") if item else None


# ---------------------------------------------------------------------------
# Query helpers
# ---------------------------------------------------------------------------

@dataclass
class CheckContext:
    conn: Any
    root: Path
    last_columns: list[str] = field(default_factory=list)
    last_rows: list[tuple] = field(default_factory=list)
    exercise: str = ""


def _result_of(cursor) -> tuple[list[str], list[tuple]]:
    if cursor is None or not cursor.description:
        return [], []
    return [d[0] for d in cursor.description], list(cursor.fetchall())


def _run(conn, sql: str) -> tuple[list[str], list[tuple]]:
    """Run one or more statements; return the last statement's columns and rows."""
    cursors = list(conn.execute_string(sql, remove_comments=True))
    return _result_of(cursors[-1] if cursors else None)


def _number(value) -> float | None:
    try:
        n = float(str(value).strip())
    except ValueError:
        return None
    return n if math.isfinite(n) else None


def _same(actual, expected) -> bool:
    """Numbers compare by value, so `10.00` equals `10`. Anything else compares as trimmed, case-insensitive text."""
    a, b = _number(actual), _number(expected)
    if a is not None and b is not None:
        return a == b
    return str(actual).strip().lower() == str(expected).strip().lower()


def _show_sql(rule: dict) -> str:
    sql = f"SHOW {rule['show']} LIKE '{rule['name']}'"
    if rule.get("in"):
        sql += f" IN {rule['in']}"
    return sql


def _missing(rule: dict, *fields: str) -> list[TestResult] | None:
    absent = [f for f in fields if rule.get(f) in (None, "")]
    if not absent:
        return None
    return [TestResult(
        name=rule.get("type", "rule"),
        passed=False,
        message=f"rule is missing required field(s): {', '.join(absent)}",
    )]


def _not_found(rule: dict) -> str:
    where = f" in {rule['in']}" if rule.get("in") else ""
    return f"{rule['name']} not found{where}"


# ---------------------------------------------------------------------------
# Rule handlers
# ---------------------------------------------------------------------------

def _check_connection_ok(ctx: CheckContext, rule: dict) -> list[TestResult]:
    _run(ctx.conn, "SELECT 1")
    return [TestResult(name="connection works", passed=True, message=f"connected as [{_connection_name()}]")]


def _check_run_file(ctx: CheckContext, rule: dict) -> list[TestResult]:
    path = rule.get("path") or ctx.exercise
    if not path:
        return _missing(rule, "path")
    target = ctx.root / path
    if not target.exists():
        return [TestResult(name=f"run {path}", passed=False, message=f"file `{path}` does not exist")]
    with contextlib.chdir(ctx.root):
        cursors = list(ctx.conn.execute_string(target.read_text(), remove_comments=True))
    if not cursors:
        return [TestResult(name=f"run {path}", passed=False, message=f"`{path}` has no SQL statements yet")]
    ctx.last_columns, ctx.last_rows = _result_of(cursors[-1])
    return [TestResult(name=f"run {path}", passed=True, message=f"{len(cursors)} statement(s) ran")]


def _check_object_exists(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "show", "name"):
        return missing
    _, rows = _run(ctx.conn, _show_sql(rule))
    name = f"{rule['name']} exists"
    if rows:
        return [TestResult(name=name, passed=True)]
    return [TestResult(name=name, passed=False, message=_not_found(rule))]


def _check_object_property(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "show", "name", "column", "expected"):
        return missing
    column, expected = rule["column"], rule["expected"]
    label = f"{rule['name']} {column} = {expected}"
    columns, rows = _run(ctx.conn, _show_sql(rule))
    if not rows:
        return [TestResult(name=label, passed=False, message=_not_found(rule))]
    lowered = [c.lower() for c in columns]
    if column.lower() not in lowered:
        return [TestResult(
            name=label, passed=False,
            message=f"SHOW {rule['show']} has no column `{column}` (columns: {', '.join(columns)})",
        )]
    actual = rows[0][lowered.index(column.lower())]
    if _same(actual, expected):
        return [TestResult(name=label, passed=True)]
    return [TestResult(name=label, passed=False, message=f"expected {expected!r}, got {str(actual).strip()!r}")]


def _check_query_value(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "sql", "expected"):
        return missing
    expected = rule["expected"]
    label = rule.get("name") or f"query returns {expected}"
    _, rows = _run(ctx.conn, rule["sql"])
    if not rows:
        return [TestResult(name=label, passed=False, message=f"expected {expected!r} but the query returned no rows")]
    actual = rows[0][0]
    if _same(actual, expected):
        return [TestResult(name=label, passed=True)]
    return [TestResult(name=label, passed=False, message=f"expected {expected!r}, got {actual!r}")]


def _check_last_result(ctx: CheckContext, rule: dict) -> list[TestResult]:
    wanted = rule.get("columns") or []
    min_rows = rule.get("min_rows", 1)
    have = {c.lower() for c in ctx.last_columns}
    absent = [c for c in wanted if c.lower() not in have]
    found = ", ".join(ctx.last_columns) or "(none)"
    rows = len(ctx.last_rows)
    return [
        TestResult(
            name="result columns",
            passed=not absent,
            message="" if not absent else f"missing column(s): {', '.join(absent)}. Found: {found}",
        ),
        TestResult(
            name=f"result has at least {min_rows} row(s)",
            passed=rows >= min_rows,
            message="" if rows >= min_rows else f"got {rows} row(s)",
        ),
    ]


def _check_workspace_file_exists(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "workspace", "path"):
        return missing
    workspace, path = rule["workspace"], rule["path"]
    label = f"workspace file {path}"
    columns, rows = _run(ctx.conn, f"LIST 'snow://workspace/{workspace}/versions/head/'")
    lowered = [c.lower() for c in columns]
    idx = lowered.index("name") if "name" in lowered else 0
    if any(str(row[idx]).endswith(path) for row in rows):
        return [TestResult(name=label, passed=True)]
    return [TestResult(name=label, passed=False, message=f"`{path}` not found in workspace {workspace}")]


# ---------------------------------------------------------------------------
# Dispatch table
# ---------------------------------------------------------------------------

RuleHandler = Callable[[CheckContext, dict], list[TestResult]]

RULE_HANDLERS: dict[str, RuleHandler] = {
    "connection_ok":          _check_connection_ok,
    "run_file":               _check_run_file,
    "object_exists":          _check_object_exists,
    "object_property":        _check_object_property,
    "query_value":            _check_query_value,
    "last_result":            _check_last_result,
    "workspace_file_exists":  _check_workspace_file_exists,
}


# ---------------------------------------------------------------------------
# Verifier
# ---------------------------------------------------------------------------

class SnowflakeVerifier(BaseVerifier):
    """Connect to the learner's Snowflake account and dispatch curriculum rules."""

    def __init__(self, connect_fn: Callable[[], Any] = connect, root: Path | None = None):
        self.connect_fn = connect_fn
        self.root = root or ROOT

    def verify(self, exercise_path: str) -> VerifyResult:
        item = _find_item(exercise_path, self.root)
        checks = item.get("snowflake_checks") if item else None
        if checks is None:
            return VerifyResult(
                exercise_path=exercise_path,
                syntax_ok=False,
                syntax_error="No snowflake_checks defined for this exercise in curriculum.yaml",
            )

        try:
            conn = self.connect_fn()
        except Exception as e:
            return VerifyResult(exercise_path=exercise_path, syntax_ok=True, tests=[TestResult(
                name="connect to Snowflake",
                passed=False,
                message=(
                    f"could not connect with [{_connection_name()}] from "
                    f"~/.snowflake/connections.toml: {e}"
                ),
            )])

        ctx = CheckContext(conn=conn, root=self.root, exercise=item.get("exercise", ""))
        tests: list[TestResult] = []
        try:
            for rule in checks.get("rules", []):
                rule_type = rule.get("type")
                handler = RULE_HANDLERS.get(rule_type)
                if handler is None:
                    tests.append(TestResult(
                        name=f"unknown rule: {rule_type}",
                        passed=False,
                        message=f"No handler registered for rule type {rule_type!r}",
                    ))
                    continue
                try:
                    tests.extend(handler(ctx, rule))
                except Exception as e:
                    tests.append(TestResult(name=str(rule_type), passed=False, message=str(e)))
        finally:
            conn.close()

        return VerifyResult(exercise_path=exercise_path, syntax_ok=True, tests=tests)
