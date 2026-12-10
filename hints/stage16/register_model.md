## Hint 1

The session is already built for you in `main()`: it reads your `[learn]` connection from `~/.snowflake/connections.toml`, switches to `ACCOUNTADMIN` and `LEARN_WH`, sets the database and schema to `LEARN_SNOWFLAKE.WORK`, and closes the session at the end. You only write `train_and_register(session)`.

Three parts: pull the data into pandas, fit and score a scikit-learn model, then record it in two places. The Model Registry (`Registry`) stores the model object. Experiment tracking (`ExperimentTracking`) stores a run with a parameter and metrics. They are separate: logging a run does not register a model.

Run the script with `uv run --script exercises/stage16/register_model.py` from the course folder. The plain course command `uv run python ...` cannot import `snowflake.ml`: it lives only in the script's own environment.

## Hint 2

Read the data with SQL and `to_pandas()`. Cast the sum to `FLOAT` so pandas gets a plain float column:

```python
df = session.sql("""
    SELECT COUNT(*) AS ORDERS,
           DATEDIFF('day', '1992-01-01', O_ORDERDATE) AS DAY_NUM,
           SUM(O_TOTALPRICE)::FLOAT AS TOTAL
    FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
    GROUP BY O_ORDERDATE
""").to_pandas()
```

Fit with `LinearRegression().fit(X_train, y_train)`, and score on the test rows with `r2_score(y_test, predictions)` and `mean_squared_error(...)`.

The two logging calls have this shape:

```python
Registry(session=session, database_name="LEARN_SNOWFLAKE", schema_name="WORK").log_model(
    model, model_name="ORDER_MODEL", version_name=..., sample_input_data=X_train.head(10),
    target_platforms=["WAREHOUSE"])

exp = ExperimentTracking(session=session)
exp.set_experiment("ORDER_EXPERIMENT")
with exp.start_run(...):
    exp.log_param(...)
    exp.log_metric(...)
```

Take one `stamp = time.strftime("%Y%m%d_%H%M%S")` and build the version name `"V" + stamp` and the run name `"run_" + stamp` from it.

## Hint 3

The full file, without the task text at the top:

```python
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#     "snowflake-ml-python>=2.12",
#     "scikit-learn>=1.6,<1.10",
#     "pandas",
# ]
# ///
import os
import time

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from snowflake.ml.experiment import ExperimentTracking
from snowflake.ml.registry import Registry
from snowflake.snowpark import Session


def train_and_register(session: Session) -> float:
    df = session.sql("""
        SELECT COUNT(*) AS ORDERS,
               DATEDIFF('day', '1992-01-01', O_ORDERDATE) AS DAY_NUM,
               SUM(O_TOTALPRICE)::FLOAT AS TOTAL
        FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
        GROUP BY O_ORDERDATE
    """).to_pandas()
    X_train, X_test, y_train, y_test = train_test_split(
        df[["ORDERS", "DAY_NUM"]], df["TOTAL"], test_size=0.2, random_state=0)
    model = LinearRegression().fit(X_train, y_train)
    predictions = model.predict(X_test)
    r2 = r2_score(y_test, predictions)
    mse = mean_squared_error(y_test, predictions)

    stamp = time.strftime("%Y%m%d_%H%M%S")
    registry = Registry(session=session, database_name="LEARN_SNOWFLAKE", schema_name="WORK")
    registry.log_model(
        model, model_name="ORDER_MODEL", version_name="V" + stamp,
        sample_input_data=X_train.head(10), target_platforms=["WAREHOUSE"])

    exp = ExperimentTracking(session=session)
    exp.set_experiment("ORDER_EXPERIMENT")
    with exp.start_run("run_" + stamp):
        exp.log_param("model", "LinearRegression")
        exp.log_metric("r2", float(r2))
        exp.log_metric("mse", float(mse))
    return float(r2)


def main() -> None:
    connection_name = os.environ.get("SNOWFLAKE_CONNECTION", "learn")
    session = (
        Session.builder
        .config("connection_name", connection_name)
        # Connector 4.x, which snowflake-ml-python needs, caches the MFA token on Linux only when asked.
        .config("client_request_mfa_token", True)
        .create()
    )
    try:
        session.use_role("ACCOUNTADMIN")
        session.use_warehouse("LEARN_WH")
        session.use_database("LEARN_SNOWFLAKE")
        session.use_schema("WORK")
        r2 = train_and_register(session)
        print(f"ORDER_MODEL logged, r2 = {r2:.3f}")
    finally:
        session.close()


if __name__ == "__main__":
    main()
```

To see the results, run in a worksheet:

```
SHOW MODELS LIKE 'ORDER_MODEL' IN SCHEMA LEARN_SNOWFLAKE.WORK;
SHOW EXPERIMENTS LIKE 'ORDER_EXPERIMENT' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The `versions` column of the model lists a version for every run, and the `runs` column of the experiment lists the run names. Each run of the script adds one model version and one run, so the lists grow. In Snowsight, open **Machine learning > Models** and **Machine learning > Experiments**.

If the script stops at `NotImplementedError`, the `raise` line is still in `train_and_register`. If it fails with `ModuleNotFoundError: No module named 'snowflake.ml'`, you ran it with `python` or `uv run python`: use `uv run --script`. If it fails with `Invalid connection_name 'learn'`, the `[learn]` block is missing from `~/.snowflake/connections.toml`, or `SNOWFLAKE_CONNECTION` names another block. If `log_model` fails on `WAREHOUSE`, the docs say it fails when the model cannot run in a warehouse (dependencies or size); this model is small, so read the full error and check that the script's `scikit-learn` range is one the Snowflake conda channel carries. Do not pass `SNOWPARK_CONTAINER_SERVICES`: a trial cannot use it.

The first run may ask for an MFA approval again. Its connector is version 4, not the course's version 5, and the two do not promise to share a cached MFA token. Approve it once; later runs within the cache lifetime reuse it.
