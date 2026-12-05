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
  - grant_exists: `role` holds `privilege` on an object of type `on` whose name
    ends with `name` (quotes and qualifiers ignored, case-insensitive), read from
    `SHOW GRANTS TO ROLE {role}`. With `future: true` and `schema`, read
    `SHOW FUTURE GRANTS IN SCHEMA {schema}` instead and match `on` against the
    `grant_on` column for rows whose `grantee_name` is `role` (`name` is not used).
  - describe_property: `DESC {describe}` (for example `USER LEARN_SVC` or
    `FILE FORMAT LEARN_SNOWFLAKE.RAW.CSV_FMT`) has a row whose `property` is
    `property` and whose value (column `value` or `property_value`) passes one of
    `expected` (as in object_property), `startswith` (case-insensitive) or
    `not_null: true`.
  - stage_file_exists: `LIST {stage}` has a file whose name ends with `path`,
    or with `path` plus `.gz`.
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
        "DROP USER IF EXISTS LEARN_SVC;"
        " DROP ROLE IF EXISTS LEARN_READER;"
        " DROP DATABASE IF EXISTS LEARN_SNOWFLAKE;"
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


def _bare(value) -> str:
    """Upper-case text with double quotes removed, for comparing object names."""
    return str(value).replace('"', "").strip().upper()


def _name_matches(actual, wanted) -> bool:
    """Equal, or `wanted` is the part of `actual` after a dot (`DB.SCHEMA.T` matches `T` and `SCHEMA.T`)."""
    a, w = _bare(actual), _bare(wanted)
    return a == w or a.endswith("." + w)


def _short(items: list[str], limit: int = 5) -> str:
    shown = ", ".join(items[:limit])
    return shown + (f" and {len(items) - limit} more" if len(items) > limit else "")


def _column_index(columns: list[str], *names: str) -> int | None:
    lowered = [c.lower() for c in columns]
    return next((lowered.index(n) for n in names if n in lowered), None)


def _check_grant_exists(ctx: CheckContext, rule: dict) -> list[TestResult]:
    future = bool(rule.get("future"))
    required = ("role", "privilege", "on", "schema") if future else ("role", "privilege", "on", "name")
    if missing := _missing(rule, *required):
        return missing
    role, privilege, on = rule["role"], rule["privilege"], rule["on"]
    if future:
        target = f"future {on} objects in {rule['schema']}"
        sql = f"SHOW FUTURE GRANTS IN SCHEMA {rule['schema']}"
    else:
        target = f"{on} {rule['name']}"
        sql = f"SHOW GRANTS TO ROLE {role}"
    label = f"{role} has {privilege} on {target}"
    columns, rows = _run(ctx.conn, sql)
    p_i = _column_index(columns, "privilege")
    on_i = _column_index(columns, "grant_on", "granted_on")
    name_i = _column_index(columns, "name")
    grantee_i = _column_index(columns, "grantee_name")
    if None in (p_i, on_i, name_i) or (future and grantee_i is None):
        return [TestResult(
            name=label, passed=False,
            message=f"{sql} did not return the columns privilege, granted_on, name"
                    f"{', grantee_name' if future else ''} (columns: {', '.join(columns) or 'none'})",
        )]

    if future:
        own = [r for r in rows if _bare(r[grantee_i]) == _bare(role)]
    else:
        own = list(rows)

    def matches(row) -> bool:
        if _bare(row[p_i]) != _bare(privilege) or _bare(row[on_i]) != _bare(on):
            return False
        if not future:
            return _name_matches(row[name_i], rule["name"])
        # Future grant names look like DB.SCHEMA.<TABLE>: the schema, then the object type in angle brackets.
        qualifier, _, kind = _bare(row[name_i]).rpartition(".")
        schema = _bare(rule["schema"])
        return kind.strip("<>") == _bare(on) and (qualifier == schema or qualifier.endswith("." + schema))

    if any(matches(r) for r in own):
        return [TestResult(name=label, passed=True)]
    found = [f"{r[p_i]} on {r[on_i]} {r[name_i]}".replace('"', "") for r in own]
    held = f"Found: {_short(found)}" if found else f"{role} has no grants" + (" here" if future else "")
    return [TestResult(
        name=label, passed=False,
        message=f"{role} is missing {privilege} on {target}. {held}",
    )]


def _is_null(value) -> bool:
    return value is None or str(value).strip().lower() in ("", "null")


def _check_describe_property(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "describe", "property"):
        return missing
    modes = [m for m in ("expected", "startswith") if rule.get(m) not in (None, "")]
    if rule.get("not_null"):
        modes.append("not_null")
    if not modes:
        return [TestResult(
            name="describe_property",
            passed=False,
            message="rule is missing one of: expected, startswith, not_null",
        )]
    describe, prop = rule["describe"], rule["property"]
    label = f"DESC {describe}: {prop}"
    columns, rows = _run(ctx.conn, f"DESC {describe}")
    p_i = _column_index(columns, "property")
    v_i = _column_index(columns, "value", "property_value")
    if p_i is None or v_i is None:
        return [TestResult(
            name=label, passed=False,
            message=f"DESC {describe} did not return the columns property and value (columns: {', '.join(columns) or 'none'})",
        )]
    row = next((r for r in rows if str(r[p_i]).strip().lower() == prop.lower()), None)
    if row is None:
        found = [str(r[p_i]) for r in rows]
        return [TestResult(
            name=label, passed=False,
            message=f"property {prop} not found in DESC {describe}. Found: {_short(found, 8) or 'no properties'}",
        )]
    actual = row[v_i]
    shown = "no value" if _is_null(actual) else repr(str(actual).strip())
    if rule.get("expected") not in (None, ""):
        if _same(actual, rule["expected"]):
            return [TestResult(name=label, passed=True)]
        return [TestResult(name=label, passed=False, message=f"expected {rule['expected']!r}, got {shown}")]
    if rule.get("startswith") not in (None, ""):
        if not _is_null(actual) and str(actual).strip().lower().startswith(str(rule["startswith"]).lower()):
            return [TestResult(name=label, passed=True)]
        return [TestResult(name=label, passed=False, message=f"expected a value starting with {rule['startswith']!r}, got {shown}")]
    if not _is_null(actual):
        return [TestResult(name=label, passed=True)]
    return [TestResult(name=label, passed=False, message=f"{prop} has no value yet")]


def _check_stage_file_exists(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "stage", "path"):
        return missing
    stage, path = rule["stage"], rule["path"]
    label = f"{path} is in {stage}"
    columns, rows = _run(ctx.conn, f"LIST {stage}")
    idx = _column_index(columns, "name") or 0
    names = [str(r[idx]) for r in rows]
    wanted = path.lower()
    if any(n.lower().endswith((wanted, wanted + ".gz")) for n in names):
        return [TestResult(name=label, passed=True)]
    found = f"Found: {_short(names)}" if names else "the stage has no files"
    return [TestResult(name=label, passed=False, message=f"`{path}` not found in {stage}. {found}")]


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
    "grant_exists":           _check_grant_exists,
    "describe_property":      _check_describe_property,
    "stage_file_exists":      _check_stage_file_exists,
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
