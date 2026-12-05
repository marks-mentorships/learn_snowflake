from pathlib import Path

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


def test_every_file_under_exercises_has_an_identical_original():
    for path in (ROOT / "exercises").rglob("*"):
        if not path.is_file():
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
    assert len(with_quiz) == 15
    topics = load_topics_for_items(with_quiz)
    assert len(topics) == 4
    assert [len(t.questions) for t in topics] == [4, 6, 6, 6]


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
