import re
from pathlib import Path

import yaml
from typer.testing import CliRunner

from cli import main as cli_main
from tests.engine.fakes import FakeConnection

ROOT = Path(__file__).resolve().parents[2]
runner = CliRunner()


def _patch(monkeypatch, conn=None, fail=False):
    def fake_connect():
        if fail:
            raise RuntimeError("no connection")
        return conn

    monkeypatch.setattr(cli_main, "connect", fake_connect)
    monkeypatch.setattr(cli_main, "save_state", lambda s: None)


def test_reset_drops_course_objects(monkeypatch):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["reset", "--yes"])
    assert result.exit_code == 0, result.output
    drops = [s for s in conn.executed if s.startswith("DROP")]
    assert len(drops) == 3
    assert any(s.startswith("DROP DATABASE") and s.endswith("LEARN_SNOWFLAKE") for s in drops)
    assert any(s.startswith("DROP WAREHOUSE") and s.endswith("LEARN_WH") for s in drops)
    assert any(s.startswith("DROP WAREHOUSE") and s.endswith("LEARN_WH_LOAD") for s in drops)
    assert conn.closed


def test_reset_asks_confirmation_and_skips_drop_when_declined(monkeypatch):
    conn = FakeConnection()
    _patch(monkeypatch, conn)
    result = runner.invoke(cli_main.app, ["reset"], input="n\n")
    assert result.exit_code == 0, result.output
    assert conn.executed == []
    assert "not dropped" in result.output.lower()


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
    assert conn.cwds == [str(ROOT)]
    assert conn.closed


def test_catch_up_missing_stage_lists_available(monkeypatch):
    _patch(monkeypatch, FakeConnection())
    result = runner.invoke(cli_main.app, ["catch-up", "9"])
    assert result.exit_code != 0
    assert "0" in result.output and "1" in result.output


def test_catch_up_connection_failure_is_plain(monkeypatch):
    _patch(monkeypatch, fail=True)
    result = runner.invoke(cli_main.app, ["catch-up", "0"])
    assert result.exit_code != 0
    assert "connections.toml" in result.output
    assert "Traceback" not in result.output


def test_stage1_includes_stage0():
    def sql(name):
        text = (ROOT / f"setup/catch_up/{name}.sql").read_text()
        return "\n".join(ln for ln in text.splitlines() if not ln.strip().startswith("--")).strip()

    assert sql("stage0") in sql("stage1")


def test_catch_up_sql_is_idempotent():
    for name in ("stage0", "stage1"):
        text = (ROOT / f"setup/catch_up/{name}.sql").read_text()
        assert "OR REPLACE" not in text.upper(), name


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
