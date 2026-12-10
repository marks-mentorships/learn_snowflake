"""SnowflakeVerifier: runs checks against the learner's own Snowflake trial account.

Each exercise declares its rules in curriculum.yaml under `snowflake_checks`.
This verifier opens one connection (from ~/.snowflake/connections.toml), then
dispatches each rule by `type` to a `_check_*` helper. Add new rule types by
writing a new helper and registering it in RULE_HANDLERS.

Rule types:
  - connection_ok: `SELECT 1` returns.
  - run_file: run every statement in `path` (default: the item's `exercise`)
    from the course root, so `PUT file://<relative path>` resolves. Records the
    server time first, for task_history. The last
    statement's columns and rows are kept for `last_result`.
  - object_exists: `SHOW {show} LIKE '{name}' [IN {in}]` returns a row.
  - object_property: same SHOW, then `column` equals `expected`
    (case-insensitive, whitespace-trimmed; numbers by value, so `10.00` = `10`).
  - query_value: run `sql` (may be several statements); the first column of
    the first row of the last statement equals `expected`. With `as_role`, the
    session first switches to that role (`USE ROLE`, then `USE SECONDARY ROLES
    NONE`, so only that role applies) and afterwards, even if the query fails,
    goes back to the primary and secondary roles it started with. With
    `wait_seconds` (default 0, one run) the query is repeated every
    `poll_seconds` (default 5) until it matches or the time is up, for data that
    arrives late, such as event-table rows.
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
  - task_history: poll `{db}.INFORMATION_SCHEMA.TASK_HISTORY` for the latest run
    of `task` (`db.schema.name`) every `poll_seconds` (default 5) until its state
    is terminal (SUCCEEDED, FAILED, FAILED_AND_AUTO_SUSPENDED, CANCELLED, SKIPPED)
    or `wait_seconds` (default 90) pass; the state must equal `expected`
    (default SUCCEEDED). SCHEDULED rows are ignored, and after a `run_file` so are
    runs scheduled before the file started (server time, passed as
    SCHEDULED_TIME_RANGE_START). No run yet and
    EXECUTING keep polling.
  - object_text: same SHOW as object_property; `column` contains `contains`
    (case-insensitive, runs of whitespace collapsed on both sides).
  - dbt_command: run the venv's `dbt {args} --project-dir {DBT_PROJECT}
    --profiles-dir {DBT_PROJECT} [--target {target}]` from the course root;
    passes on exit code 0.
  - policy_attached: `POLICY_REFERENCES` for `table` (database.schema.table) has a
    row for `policy` (bare or qualified, case-insensitive) and, when given, the
    same `column` and `kind` (`MASKING_POLICY`, `ROW_ACCESS_POLICY`, ...). The
    failure lists the policies found on the table.
  - python_script: run `python {script} [{args}]` with the venv's Python from the
    course root (`script` defaults to the item's `exercise`); passes on exit
    code 0. A failure shows the last 20 lines and the command to re-run by hand.
    With `isolated: true`, run `uv run --script {script} [{args}]` instead, so a
    script with PEP 723 inline metadata (`# /// script`) gets its own environment
    and dependencies, apart from the course venv; needs `uv` on PATH.
  - dash_valid: download the `.dash` file at `path` from `workspace` with `GET`
    (into a temp folder that is always removed), then check in order, stopping at
    the first failure of the first three: the file is there, it is valid JSON,
    and its shape is right (`spec_version` 2, `tabs`, `layout` and `datasources`,
    at least `min_tiles` tiles (default 1), and every datasource id a tile lists
    exists). Then each `type: sql` datasource runs as `SELECT * FROM (\n{sql}\n)
    LIMIT 1` (newlines so a trailing `--` comment cannot swallow the `)`; a trailing `;` is dropped) and must return a row; a failure does not stop the others. SQL with
    `{{` (a filter placeholder) is not run and counts as passed.
  - streamlit_exists: `SHOW STREAMLITS LIKE` finds `name` (`db.schema.name`), then
    `DESCRIBE STREAMLIT` is compared, case-insensitively, with each field given:
    `main_file`, `runtime` (column `runtime_name`), `query_warehouse`, and
    `live_version: true` (column `live_version_location_uri` is not null). One
    test per field; with none, one test that the app exists.
"""

from __future__ import annotations

import contextlib
import json
import math
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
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
        " DROP USER IF EXISTS LEARN_DBT;"
        " DROP ROLE IF EXISTS LEARN_READER;"
        " DROP ROLE IF EXISTS LEARN_TRANSFORMER;"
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
    file_started_at: str | None = None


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
        _, now = _run(ctx.conn, "SELECT CURRENT_TIMESTAMP()")
        if now and now[0][0] is not None:
            stamp = now[0][0]
            ctx.file_started_at = stamp.isoformat(timespec="microseconds") if hasattr(stamp, "isoformat") else str(stamp)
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


def _show_column(ctx: CheckContext, rule: dict, label: str) -> tuple[Any, list[TestResult] | None]:
    """Run the rule's SHOW; return the first row's `column` value, or a failed test saying what was missing."""
    column = rule["column"]
    columns, rows = _run(ctx.conn, _show_sql(rule))
    if not rows:
        return None, [TestResult(name=label, passed=False, message=_not_found(rule))]
    lowered = [c.lower() for c in columns]
    if column.lower() not in lowered:
        return None, [TestResult(
            name=label, passed=False,
            message=f"SHOW {rule['show']} has no column `{column}` (columns: {', '.join(columns)})",
        )]
    return rows[0][lowered.index(column.lower())], None


def _check_object_property(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "show", "name", "column", "expected"):
        return missing
    column, expected = rule["column"], rule["expected"]
    label = f"{rule['name']} {column} = {expected}"
    actual, failed = _show_column(ctx, rule, label)
    if failed:
        return failed
    if _same(actual, expected):
        return [TestResult(name=label, passed=True)]
    return [TestResult(name=label, passed=False, message=f"expected {expected!r}, got {str(actual).strip()!r}")]


def _squash(value) -> str:
    """Lower-case text with every run of whitespace turned into one space."""
    return " ".join(str(value or "").split()).lower()


def _check_object_text(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "show", "name", "column", "contains"):
        return missing
    column, wanted = rule["column"], rule["contains"]
    label = f"{rule['name']} {column} contains {wanted!r}"
    actual, failed = _show_column(ctx, rule, label)
    if failed:
        return failed
    if _squash(wanted) in _squash(actual):
        return [TestResult(name=label, passed=True)]
    shown = " ".join(str(actual or "").split())
    found = f"it is: {shown[:300]}{'...' if len(shown) > 300 else ''}" if shown else "it is empty"
    return [TestResult(name=label, passed=False, message=f"{column} of {rule['name']} does not contain {wanted!r}; {found}")]


def _parse_secondary_roles(raw) -> list[str]:
    """Active secondary roles from CURRENT_SECONDARY_ROLES(), e.g. {"roles":"A,B","value":"ALL"}; none on anything else."""
    try:
        parsed = json.loads(raw) if isinstance(raw, str) else raw
    except ValueError:
        return []
    roles = parsed.get("roles") if isinstance(parsed, dict) else None
    if isinstance(roles, str):
        roles = roles.split(",")
    return [str(r).strip() for r in roles or [] if str(r).strip()]


def _quoted(name) -> str:
    return '"' + str(name).replace('"', '""') + '"'


@contextlib.contextmanager
def _acting_as(conn, role: str):
    """Run the body as `role` alone (no secondary roles), then put the session's own roles back, even on failure."""
    _, rows = _run(conn, "SELECT CURRENT_ROLE(), CURRENT_SECONDARY_ROLES()")
    original = rows[0][0] if rows else None
    secondary = _parse_secondary_roles(rows[0][1]) if rows else []
    try:
        _run(conn, f"USE ROLE {role}")
        _run(conn, "USE SECONDARY ROLES NONE")
        yield
    finally:
        try:
            if original:
                _run(conn, f"USE ROLE {_quoted(original)}")
        finally:
            _run(conn, f"USE SECONDARY ROLES {'ALL' if secondary else 'NONE'}")


def _check_query_value(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "sql", "expected"):
        return missing
    expected = rule["expected"]
    label = rule.get("name") or f"query returns {expected}"
    role = rule.get("as_role")
    as_role = f" as {role}" if role else ""
    wait, poll = float(rule.get("wait_seconds", 0)), float(rule.get("poll_seconds", 5))
    deadline = _clock() + wait
    while True:
        try:
            if role:
                with _acting_as(ctx.conn, role):
                    _, rows = _run(ctx.conn, rule["sql"])
            else:
                _, rows = _run(ctx.conn, rule["sql"])
        except Exception as e:
            if not role:
                raise
            return [TestResult(name=label, passed=False, message=f"the query failed as {role}: {e}")]
        if rows and _same(rows[0][0], expected):
            return [TestResult(name=label, passed=True)]
        remaining = deadline - _clock()
        if remaining <= 0:
            break
        _sleep(min(poll, remaining))
    waited = f" after {wait:g} s. Give it a minute, then press v again" if wait else ""
    if not rows:
        return [TestResult(name=label, passed=False, message=f"expected {expected!r} but the query returned no rows{as_role}{waited}")]
    return [TestResult(name=label, passed=False, message=f"expected {expected!r}, got {rows[0][0]!r}{as_role}{waited}")]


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


def _workspace_has_file(conn, workspace: str, path: str) -> bool:
    columns, rows = _run(conn, f"LIST 'snow://workspace/{workspace}/versions/head/'")
    lowered = [c.lower() for c in columns]
    idx = lowered.index("name") if "name" in lowered else 0
    return any(str(row[idx]).endswith(path) for row in rows)


def _workspace_missing(workspace: str, path: str) -> str:
    return f"`{path}` not found in workspace {workspace}"


def _check_workspace_file_exists(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "workspace", "path"):
        return missing
    workspace, path = rule["workspace"], rule["path"]
    label = f"workspace file {path}"
    if _workspace_has_file(ctx.conn, workspace, path):
        return [TestResult(name=label, passed=True)]
    return [TestResult(name=label, passed=False, message=_workspace_missing(workspace, path))]


def _fetch_workspace_file(conn, workspace: str, path: str, dest: Path) -> Path | None:
    """Download a workspace file into `dest`; return the local file, or None when the workspace has no such file."""
    if not _workspace_has_file(conn, workspace, path):
        return None
    _run(conn, f"GET 'snow://workspace/{workspace}/versions/head/{path}' 'file://{dest}/'")
    # the docs do not say what GET names the file: try the workspace name, then accept a lone download
    local = dest / Path(path).name
    if local.exists():
        return local
    downloaded = [f for f in dest.rglob("*") if f.is_file()]
    return downloaded[0] if len(downloaded) == 1 else None


def _dash_shape_problem(dash: Any, min_tiles: int) -> str | None:
    """Say what is wrong with a parsed `.dash` file, or return None."""
    if not isinstance(dash, dict):
        return "the top level of the file is not a JSON object"
    if dash.get("spec_version") != 2:
        return f"spec_version should be 2, got {dash.get('spec_version')!r}"
    for key, kind in (("tabs", list), ("layout", dict), ("datasources", dict)):
        if not isinstance(dash.get(key), kind):
            return f"missing top-level key `{key}` (a {kind.__name__})"
    tiles = [t for tab in dash["tabs"] if isinstance(tab, dict) for t in tab.get("tiles") or [] if isinstance(t, dict)]
    if len(tiles) < min_tiles:
        return f"needs at least {min_tiles} tile(s), found {len(tiles)}"
    for tile in tiles:
        for ds_id in tile.get("datasources") or []:
            if ds_id not in dash["datasources"]:
                return f"tile `{tile.get('tile_id')}` lists datasource `{ds_id}`, which is not in datasources"
    return None


def _check_dash_valid(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "workspace", "path"):
        return missing
    workspace, path = rule["workspace"], rule["path"]
    label = f"workspace file {path}"
    with tempfile.TemporaryDirectory() as tmp:
        local = _fetch_workspace_file(ctx.conn, workspace, path, Path(tmp))
        text = local.read_text() if local else None
    if text is None:
        return [TestResult(name=label, passed=False, message=_workspace_missing(workspace, path))]
    tests = [TestResult(name=label, passed=True)]
    try:
        dash = json.loads(text)
    except json.JSONDecodeError as e:
        return tests + [TestResult(
            name=f"{path} is valid JSON", passed=False,
            message=f"not valid JSON: line {e.lineno} column {e.colno}: {e.msg}",
        )]
    tests.append(TestResult(name=f"{path} is valid JSON", passed=True))
    problem = _dash_shape_problem(dash, int(rule.get("min_tiles", 1)))
    if problem:
        return tests + [TestResult(name=f"{path} has the right shape", passed=False, message=problem)]
    tests.append(TestResult(name=f"{path} has the right shape", passed=True))
    for ds_id, ds in dash["datasources"].items():
        if not isinstance(ds, dict) or ds.get("type") != "sql":
            continue
        name = f"datasource {ds_id} returns a row"
        sql = str(ds.get("sql", "")).strip().rstrip(";").strip()
        if "{{" in sql:
            tests.append(TestResult(name=f"{name} (not run: uses filters)", passed=True))
            continue
        try:
            _, rows = _run(ctx.conn, f"SELECT * FROM (\n{sql}\n) LIMIT 1")
        except Exception as e:
            tests.append(TestResult(name=name, passed=False, message=str(e)))
            continue
        tests.append(TestResult(name=name, passed=bool(rows), message="" if rows else "returned no rows"))
    return tests


STREAMLIT_FIELDS = {"main_file": "main_file", "runtime": "runtime_name", "query_warehouse": "query_warehouse"}


def _check_streamlit_exists(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "name"):
        return missing
    name = rule["name"]
    schema, _, short = name.rpartition(".")
    if not schema.count(".") == 1:
        return [TestResult(name="streamlit_exists", passed=False, message=f"name must be db.schema.name, got {name!r}")]
    label = f"{short} exists"
    _, rows = _run(ctx.conn, f"SHOW STREAMLITS LIKE '{short}' IN SCHEMA {schema}")
    if not rows:
        return [TestResult(name=label, passed=False, message=_not_found({"name": name, "in": schema}))]
    columns, rows = _run(ctx.conn, f"DESCRIBE STREAMLIT {name}")
    wanted = [(f, rule[f]) for f in STREAMLIT_FIELDS if rule.get(f) not in (None, "")]
    if rule.get("live_version"):
        wanted.append(("live_version", True))
    if not wanted:
        return [TestResult(name=label, passed=True)]
    tests = []
    for field, expected in wanted:
        column = "live_version_location_uri" if field == "live_version" else STREAMLIT_FIELDS[field]
        test_name = f"{short} has a live version" if field == "live_version" else f"{short} {field} = {expected}"
        idx = _column_index(columns, column)
        if not rows or idx is None:
            tests.append(TestResult(
                name=test_name, passed=False,
                message=f"DESCRIBE STREAMLIT did not return the column `{column}` (columns: {', '.join(columns) or 'none'})",
            ))
            continue
        actual = rows[0][idx]
        shown = "no value" if _is_null(actual) else repr(str(actual).strip())
        if field == "live_version":
            ok, message = not _is_null(actual), "no live version yet"
        else:
            ok, message = _same(actual, expected), f"expected {expected!r}, got {shown}"
        tests.append(TestResult(name=test_name, passed=ok, message="" if ok else message))
    return tests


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


TERMINAL_TASK_STATES = {"SUCCEEDED", "FAILED", "FAILED_AND_AUTO_SUSPENDED", "CANCELLED", "SKIPPED"}

ISO_TIMESTAMP_FORMAT = 'YYYY-MM-DD"T"HH24:MI:SS.FFTZH:TZM'

_sleep: Callable[[float], None] = time.sleep
_clock: Callable[[], float] = time.monotonic


def _task_history_sql(db: str, schema: str, name: str, since: str | None) -> str:
    """Newest run of the task that has been picked up; SCHEDULED rows are future or queued runs, not results."""
    start = f"SCHEDULED_TIME_RANGE_START => TO_TIMESTAMP_LTZ('{since}', '{ISO_TIMESTAMP_FORMAT}'), " if since else ""
    return (
        f"SELECT STATE, ERROR_MESSAGE FROM TABLE({db}.INFORMATION_SCHEMA.TASK_HISTORY("
        f"{start}TASK_NAME => '{name}', DATABASE_NAME => '{db}', SCHEMA_NAME => '{schema}', RESULT_LIMIT => 10))"
        " WHERE STATE <> 'SCHEDULED' ORDER BY SCHEDULED_TIME DESC LIMIT 1"
    )


def _check_task_history(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "task"):
        return missing
    task = rule["task"]
    expected = str(rule.get("expected") or "SUCCEEDED").strip().upper()
    wait, poll = float(rule.get("wait_seconds", 90)), float(rule.get("poll_seconds", 5))
    label = f"last run of {task} {expected}"
    parts = [_bare(p) for p in str(task).split(".")]
    if len(parts) != 3 or not all(parts):
        return [TestResult(name=label, passed=False, message=f"task must be database.schema.task, got {task!r}")]
    sql = _task_history_sql(*parts, ctx.file_started_at)

    deadline = _clock() + wait
    state, error = None, None
    while True:
        _, rows = _run(ctx.conn, sql)
        if rows:
            state, error = str(rows[0][0]).strip().upper(), rows[0][1]
            if state in TERMINAL_TASK_STATES:
                break
        remaining = deadline - _clock()
        if remaining <= 0:
            status = f"is still going ({state})" if state else "has not started yet"
            return [TestResult(
                name=label, passed=False,
                message=f"the last run of {task} {status} after {wait:g} s. "
                        "Give it a minute, then press v again to check once it finishes.",
            )]
        _sleep(min(poll, remaining))

    if state == expected:
        return [TestResult(name=label, passed=True)]
    detail = f": {str(error).strip()}" if not _is_null(error) else ""
    return [TestResult(name=label, passed=False, message=f"the last run of {task} ended {state}, expected {expected}{detail}")]


DBT_PROJECT = "exercises/stage7/learn_dbt"
DBT_TIMEOUT_SECONDS = 600
DBT_TAIL_LINES = 20


def _find_dbt() -> str | None:
    """The dbt installed next to this Python, so the course venv's dbt runs even when the venv is not activated."""
    return shutil.which("dbt", path=str(Path(sys.executable).parent))


def _run_process(argv: list[str], cwd: Path, env: dict[str, str], timeout: float) -> tuple[int, str]:
    """Run `argv`; return its exit code and stdout and stderr combined."""
    done = subprocess.run(
        argv, cwd=cwd, env=env, timeout=timeout,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8", errors="replace",
    )
    return done.returncode, done.stdout or ""


def _check_dbt_command(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "args"):
        return missing
    args = rule["args"]
    args = shlex.split(args) if isinstance(args, str) else [str(a) for a in args]
    target = rule.get("target")
    label = "dbt " + " ".join(args) + (f" --target {target}" if target else "")
    dbt = _find_dbt()
    if dbt is None:
        return [TestResult(
            name=label, passed=False,
            message="dbt is not installed in the course environment. Run `uv sync` in the course folder, then press v again.",
        )]
    argv = [dbt, *args, "--project-dir", DBT_PROJECT, "--profiles-dir", DBT_PROJECT]
    if target:
        argv += ["--target", str(target)]
    by_hand = f"To see the full output, run this from {ctx.root}:\n  {shlex.join(argv)}"
    try:
        code, output = _run_process(argv, ctx.root, {**os.environ, "DBT_USE_COLORS": "false"}, DBT_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return [TestResult(
            name=label, passed=False,
            message=f"dbt did not finish within {DBT_TIMEOUT_SECONDS} s.\n{by_hand}",
        )]
    lines = [ln for ln in output.splitlines() if ln.strip()]
    if code == 0:
        return [TestResult(name=label, passed=True, message=lines[-1] if lines else "")]
    tail = "\n".join(lines[-DBT_TAIL_LINES:]) or "(dbt printed nothing)"
    return [TestResult(
        name=label, passed=False,
        message=f"dbt exited with code {code}. Last {DBT_TAIL_LINES} lines:\n{tail}\n{by_hand}",
    )]


def _check_policy_attached(ctx: CheckContext, rule: dict) -> list[TestResult]:
    if missing := _missing(rule, "table", "policy"):
        return missing
    table, policy, column, kind = rule["table"], rule["policy"], rule.get("column"), rule.get("kind")
    parts = str(table).split(".")
    wanted = f"{policy}" + (f" on {column}" if column else "") + (f" ({kind})" if kind else "")
    label = f"{wanted} is attached to {table}"
    if len(parts) != 3 or not all(parts):
        return [TestResult(name=label, passed=False, message=f"table must be database.schema.table, got {table!r}")]
    entity = str(table).replace("'", "''")
    sql = (
        "SELECT POLICY_NAME, POLICY_KIND, REF_COLUMN_NAME FROM TABLE("
        f"{_bare(parts[0])}.INFORMATION_SCHEMA.POLICY_REFERENCES("
        f"REF_ENTITY_NAME => '{entity}', REF_ENTITY_DOMAIN => 'table'))"
    )
    columns, rows = _run(ctx.conn, sql)
    n_i, k_i, c_i = (_column_index(columns, n) for n in ("policy_name", "policy_kind", "ref_column_name"))
    if None in (n_i, k_i, c_i):
        return [TestResult(
            name=label, passed=False,
            message=f"POLICY_REFERENCES did not return the columns policy_name, policy_kind, ref_column_name "
                    f"(columns: {', '.join(columns) or 'none'})",
        )]

    def matches(row) -> bool:
        if _bare(row[n_i]) != _bare(str(policy).split(".")[-1]):
            return False
        if column and _bare(row[c_i] or "") != _bare(column):
            return False
        return not kind or _bare(row[k_i]).replace(" ", "_") == _bare(kind).replace(" ", "_")

    if any(matches(r) for r in rows):
        return [TestResult(name=label, passed=True)]
    found = [
        f"{_bare(r[n_i])} ({_bare(r[k_i])})" + (f" on {_bare(r[c_i])}" if not _is_null(r[c_i]) else "")
        for r in rows
    ]
    held = f"Found: {_short(found)}" if found else f"{table} has no policies attached"
    return [TestResult(name=label, passed=False, message=f"{wanted} is not attached to {table}. {held}")]


PYTHON_TIMEOUT_SECONDS = 300


def _find_uv() -> str | None:
    return shutil.which("uv")


def _check_python_script(ctx: CheckContext, rule: dict) -> list[TestResult]:
    script = rule.get("script") or ctx.exercise
    if not script:
        return _missing(rule, "script")
    args = rule.get("args") or []
    args = shlex.split(args) if isinstance(args, str) else [str(a) for a in args]
    isolated = bool(rule.get("isolated"))
    argv = ["uv", "run", "--script", str(script), *args] if isolated else [sys.executable, str(script), *args]
    label = ("uv run --script " if isolated else "python ") + " ".join([str(script), *args])
    if isolated and _find_uv() is None:
        return [TestResult(
            name=label, passed=False,
            message="uv is not installed or not on your PATH, and this script needs it to build its own environment. "
                    "Install it from https://docs.astral.sh/uv/getting-started/installation/, open a new terminal, "
                    "then press v again.",
        )]
    if not (ctx.root / script).exists():
        return [TestResult(name=label, passed=False, message=f"file `{script}` does not exist")]
    by_hand = f"To see the full output, run this from {ctx.root}:\n  {shlex.join(argv)}"
    try:
        code, output = _run_process(argv, ctx.root, dict(os.environ), PYTHON_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return [TestResult(
            name=label, passed=False,
            message=f"`{script}` did not finish within {PYTHON_TIMEOUT_SECONDS} s.\n{by_hand}",
        )]
    lines = [ln for ln in output.splitlines() if ln.strip()]
    if code == 0:
        return [TestResult(name=label, passed=True, message=lines[-1] if lines else "")]
    tail = "\n".join(lines[-DBT_TAIL_LINES:]) or "(the script printed nothing)"
    return [TestResult(
        name=label, passed=False,
        message=f"`{script}` exited with code {code}. Last {DBT_TAIL_LINES} lines:\n{tail}\n{by_hand}",
    )]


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
    "task_history":           _check_task_history,
    "object_text":            _check_object_text,
    "dbt_command":            _check_dbt_command,
    "policy_attached":        _check_policy_attached,
    "python_script":          _check_python_script,
    "dash_valid":             _check_dash_valid,
    "streamlit_exists":       _check_streamlit_exists,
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
