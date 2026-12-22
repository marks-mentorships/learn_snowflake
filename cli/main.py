#!/usr/bin/env python3
"""snowflake-learn: learn Snowflake with SQL exercises checked against your own trial account."""

import contextlib
import re
from pathlib import Path

import typer
from learn_engine import Course, Hooks, run

from verifier.snowflake import SnowflakeVerifier, connect, connection_name, drop_course_objects

ROOT = Path(__file__).resolve().parent.parent


def drop_snowflake_objects(course: Course, yes: bool) -> None:
    """Reset step: offer to drop the course objects. A failure prints why and does not stop the reset."""
    if not yes and not typer.confirm(
        "Drop LEARN_SNOWFLAKE (with the COURSE_WS workspace in it), the LEARN_SVC and LEARN_DBT users,"
        " the LEARN_READER and LEARN_TRANSFORMER roles, LEARN_WH and LEARN_WH_LOAD in your Snowflake account?",
        default=False,
    ):
        typer.echo("Snowflake objects were not dropped.")
        return
    try:
        conn = connect()
    except Exception as e:
        typer.echo(f"Snowflake objects were not dropped: could not connect ({e}).")
        return
    try:
        drop_course_objects(conn)
        typer.secho("Dropped the course objects in Snowflake.", dim=True)
    except Exception as e:
        typer.echo(f"Snowflake objects were not dropped: {e}")
    finally:
        conn.close()


app = run(
    ROOT,
    name="snowflake-learn",
    verifiers={"snowflake": SnowflakeVerifier},
    hooks=Hooks(reset_steps=[drop_snowflake_objects]),
    reset_warning="After that, it asks whether to drop the course objects in your Snowflake account too.",
    skip_note="Later exercises may need the objects this one creates. uv run snowflake-learn catch-up N builds everything up to the end of stage N.",
)


@app.command(name="catch-up")
def catch_up(stage: int = typer.Argument(..., help="Stage number to rebuild the account state for.")) -> None:
    """Rebuild in Snowflake every object the course expects by the end of STAGE (runs stage0.sql up to STAGE)."""
    catch_dir = ROOT / "setup" / "catch_up"
    paths = [(n, catch_dir / f"stage{n}.sql") for n in range(stage + 1)]
    absent = [n for n, path in paths if not path.exists()]
    if absent:
        available = sorted(
            int(m.group(1)) for p in catch_dir.glob("stage*.sql") if (m := re.fullmatch(r"stage(\d+)\.sql", p.name))
        )
        listing = ", ".join(str(n) for n in available) or "none"
        missing = ", ".join(str(n) for n in absent)
        typer.echo(
            f"No catch-up file for stage {missing}. Catch-up for stage {stage} needs stage files 0 to {stage}. "
            f"Available stages: {listing}.",
        )
        raise typer.Exit(1)

    try:
        conn = connect()
    except Exception as e:
        typer.echo(
            f"Could not connect to Snowflake using connection '{connection_name()}' "
            f"from ~/.snowflake/connections.toml: {e}",
        )
        raise typer.Exit(1)
    failed = False
    try:
        for n, path in paths:
            try:
                with contextlib.chdir(ROOT):
                    conn.execute_string(path.read_text(), remove_comments=True)
            except Exception as e:
                failed = True
                typer.echo(f"Catch-up for stage {n} failed: {e}")
                if "live version" in str(e).lower():
                    typer.echo(
                        "An earlier run stopped before COMMIT. In Snowsight run "
                        "ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT; (or ABORT;), then run catch-up again.",
                    )
    finally:
        conn.close()
    if failed:
        raise typer.Exit(1)
    typer.secho(f"Caught up to the end of stage {stage}.", fg="green")


if __name__ == "__main__":
    app()
