"""Load the course through learn_engine: every item resolves and every exercise reaches its verifier.

No exercise can be solved offline, because each check reads the learner's own Snowflake account
(docs/adr/0001). tests/engine/ tests the check rules, scaffolds and hints against a fake connection.
"""

import pytest
import snowflake.connector
from learn_engine import Course
from typer.testing import CliRunner

from cli import main

COURSE = Course(main.ROOT, name="snowflake-learn")
EXERCISES = [item for item in COURSE.items if item.type == "exercise"]
by_id = pytest.mark.parametrize("item", EXERCISES, ids=lambda item: item.id)


@pytest.mark.parametrize("item", COURSE.items, ids=lambda item: item.id)
def test_item_resolves(item):
    assert item.lesson_path.is_file()
    if item.type == "exercise":
        assert item.exercise_path.is_file()
        assert (COURSE.root / item.original).is_file()
        assert len(item.hints) == 3 and all(item.hints)
        assert item.quiz_path


def test_lint_is_clean_and_knows_the_snowflake_verifier():
    result = CliRunner().invoke(main.app, ["lint"])
    assert result.exit_code == 0, result.output
    assert "0 errors" in result.output and "not checked" not in result.output


@by_id
def test_check_without_a_connection_fails_in_plain_words(item, monkeypatch, tmp_path):
    def refuse(**kwargs):
        raise RuntimeError("no account in tests")

    monkeypatch.setattr(snowflake.connector, "connect", refuse)
    monkeypatch.setenv("STATE_DIR", str(tmp_path))
    (tmp_path / "progress.txt").write_text(f"{item.id}\n")
    result = CliRunner().invoke(main.app, ["verify"], env={"COLUMNS": "300"})
    assert result.exit_code == 0, result.output
    assert "could not connect with [" in result.output and "no account in tests" in result.output
    assert "Exercise passed" not in result.output
    assert "verified:" not in (tmp_path / "progress.txt").read_text()


@pytest.mark.skip(reason="needs a live Snowflake account: the check runs against the learner's own trial")
@by_id
def test_solution_passes_and_untouched_scaffold_fails(item):
    """Done by hand on a trial account; see docs/adr/0001."""
