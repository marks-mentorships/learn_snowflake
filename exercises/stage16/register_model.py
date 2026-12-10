# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#     "snowflake-ml-python>=2.12",
#     "scikit-learn>=1.6,<1.10",
#     "pandas",
# ]
# ///
"""Exercise: register a model and log an experiment run.

Goal: fit a small scikit-learn model on your laptop, store it in the Snowflake
Model Registry, and record one run of it in an experiment.

Task (write it in train_and_register below):
  1. Read the daily totals from SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS with
     session.sql(...).to_pandas(): one row per O_ORDERDATE, with ORDERS (the
     number of orders), DAY_NUM (days since 1992-01-01, DATEDIFF) and TOTAL
     (the sum of O_TOTALPRICE, cast to FLOAT).
  2. Split it with train_test_split (test_size=0.2, random_state=0). The
     features are ORDERS and DAY_NUM, the target is TOTAL.
  3. Fit a LinearRegression on the training rows and score it with r2_score
     and mean_squared_error on the test rows.
  4. Log the model with Registry(...).log_model: model_name "ORDER_MODEL" in
     LEARN_SNOWFLAKE.WORK, a version name that is new on every run, the first
     10 training rows as sample_input_data, and target_platforms=["WAREHOUSE"].
  5. With ExperimentTracking, set the experiment "ORDER_EXPERIMENT", start a run
     named run_<the same stamp as the version>, log the param "model" and the
     metrics "r2" and "mse".
  6. Return the r2 score.

Tips:
  A version name must be new in the model, and the docs do not say what a
  repeat does. Build one from the clock, for example
  V + time.strftime("%Y%m%d_%H%M%S"), and reuse the stamp for the run name.
  ExperimentTracking works in the session's current database and schema, which
  main() sets to LEARN_SNOWFLAKE.WORK. Registry takes the names directly.
  Use `with exp.start_run(name):` so the run ends as FINISHED.
  Do not pass conda_dependencies: for a scikit-learn model the library
  versions are taken from your environment.

Run it from the course folder:  uv run --script exercises/stage16/register_model.py
The first run downloads snowflake-ml-python and scikit-learn into uv's cache, so it needs the network.
A second run adds a new model version and a new run. That is expected.

Check it: press v in snowflake-learn. It runs this script the same way, then
looks for ORDER_MODEL with SHOW MODELS and for ORDER_EXPERIMENT with SHOW
EXPERIMENTS, and reads the experiment's runs.
"""
import os
import time

from snowflake.snowpark import Session


def train_and_register(session: Session) -> float:
    # TODO: steps 1 to 6
    raise NotImplementedError("write train_and_register")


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
