@AGENTS.md

Everything below is the authoring guide: it applies only when a maintainer asks you to change the course itself, not when you help a learner.

# learn_snowflake: authoring guide

An interactive, rustlings-style CLI course for Snowflake (`snowflake-learn`). Learners write SQL (and a few Python, dbt and dashboard files), and the checker reads their own Snowflake trial account. Learners already know SQL and a terminal, so do not teach those here. Words are defined in [GLOSSARY.md](GLOSSARY.md). Why the checks use a real account: [docs/adr/0001](docs/adr/0001-snowflake-checker-uses-learner-account.md).

## The engine

The CLI (sessions, progress, quizzes, `list`, `reset`, `lint`, `doctor`, `certificate`) comes from [learn_engine](https://github.com/marks-mentorships/learn_engine), a git dependency pinned to a tag. Do not copy engine code into this repo. This repo holds only:

- `cli/main.py`: the course settings, the `reset` step that drops the Snowflake objects, and `catch-up`.
- `verifier/snowflake.py`: the `snowflake` verifier.
- the content.

To bump the engine, change the tag in `pyproject.toml` (`learn_engine@v0.1.2`), then run:

```bash
uv lock && uv sync
uv run pytest -q
uv run snowflake-learn lint
```

Commit `pyproject.toml` and `uv.lock` together. Fix an engine bug in the learn_engine repo and release a new tag; do not patch around it here.

## Files for one item

| What | Path |
|---|---|
| Lesson page | `lessons/stageN/<name>.md` and its built `.html`. One page may serve several exercises. |
| Exercise file | `exercises/stageN/<id>.sql` (or `.py`, `.dash`, or a file of the dbt project): the task in comments, then the scaffold |
| Original | the same path under `originals/`: byte for byte the same as the exercise file; `reset` restores it |
| Hints | `hints/stageN/<id>.md`: exactly 3 `## Hint N` sections. Hint 3 holds the full solution. |
| Check rules | `snowflake_checks.rules` on the item in `curriculum.yaml` |
| Catch-up | `setup/catch_up/stageN.sql`: rebuilds what the stage's exercises create |
| Quiz | `quiz/stageN.yaml`, named by `quiz:` on the stage's items |
| Drawings | `drawings/src/stageN/<name>.js`, rendered to `images/stageN/<lesson>/<name>.png` |

Every item is listed in `curriculum.yaml`. An `id` never changes: `progress.txt` stores it.

After writing Markdown, build the HTML: `uv run python build_lessons.py lessons/stageN/<name>.md`. Never edit `.html` by hand.

## Writing style

- Short, plain sentences. Active voice. One idea per sentence. No hype and no em dashes.
- Show the statement, then say what each part does. Use the course's real objects and row counts.
- Check every Snowflake claim against the docs, and say when a feature needs Enterprise, a credit card or a paid account.
- Say what each step costs, and leave nothing running: suspend tasks, alerts and dynamic tables.
- Learner files, progress and errors contain no icons or emoji.

**Exercise file:** title, `Goal`, `Before you start`, `Task`, `Tips` and `Check it`, all in comments, then the scaffold with `TODO` lines.

## Course objects

- Everything lives in database `LEARN_SNOWFLAKE` (`RAW`, `WORK` and the dbt schemas), on warehouses `LEARN_WH` and `LEARN_WH_LOAD`. Account-level names start with `LEARN_`.
- Never change the rows in `RAW` after Stage 4. Copy them to `WORK` first.
- A new user, role or warehouse must also be added to `drop_course_objects` in `verifier/snowflake.py`, to the question in `cli/main.py` and to the README.
- Exercise files run on every `v`, so they must be safe to run twice. Catch-up files too: use `IF NOT EXISTS`, not `OR REPLACE` (except for views, and the Stage 10 procedure).
- Paths in `PUT` are relative to the course folder.
- Never put an account name, password or key in this repo.

## Checks

The docstring of `verifier/snowflake.py` lists every rule type and its fields. A new rule type is a `_check_*` function, an entry in `RULE_HANDLERS`, a line in the docstring and tests in `tests/engine/test_snowflake_verifier.py`.

- Every exercise must fail on its untouched scaffold and pass with Hint 3.
- Check the end state (objects, properties, row counts), not how the SQL is written.
- A failure message says what was found and what to do.

## Quizzes

`multiple_choice` questions with options `a` to `d`, an `explanation`, and a `related_item` that names an item id.

- The correct option must not be the longest one by habit. Spread the correct answers across a, b, c and d.
- The engine shuffles the options. In an explanation write "option b"; never "(b)", "the first option" or "all of the above".

## Drawings

See [drawings/README.md](drawings/README.md) for the format and the style. Open every PNG after rendering and check for cut-off text, overlaps and wrong data. The alt text says what the picture shows.

## Tests

```bash
uv run pytest -q              # no account needed
uv run snowflake-learn lint   # curriculum and files agree
```

- `tests/test_engine_smoke.py` loads the course through the engine and sends every exercise to its verifier without a connection.
- `tests/engine/` tests the rules, scaffolds, hints and catch-up files against a fake connection.
- No test may use a real account. Solutions are tried by hand on a trial, so say in your report when you did not do that.
