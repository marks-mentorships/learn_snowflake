# Model Registry and Experiments

An ML function trains a model for you. Often you train the model yourself, with scikit-learn or another library, and you still want Snowflake to keep it: stored, versioned, and callable from SQL. The **Model Registry** does that. **Experiments** keep a record of each training run, with the parameters you tried and the scores you got.

Both come from one Python package, `snowflake-ml-python`. In Snowsight they are **Machine learning > Models** and **Machine learning > Experiments**. The docs list the Registry as generally available from version 1.5.0 of the package, and Experiments need version 1.19.0 or later. As with the ML functions, the docs do not list a card requirement for either.

## The package stays out of the course environment

`snowflake-ml-python` needs a version of `snowflake-connector-python` older than 5, and the course environment pins version 5. So the package is not in `pyproject.toml`. The exercise is a script with its own dependencies, written at the top of the file as inline metadata:

```python
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#     "snowflake-ml-python>=2.12",
#     "scikit-learn>=1.6,<1.10",
#     "pandas",
# ]
# ///
```

`uv run --script exercises/stage16/register_model.py` reads that block, builds a separate environment, and runs the script in it. This is the same way the Stage 10 Snowpark exercise runs. The first run downloads the packages, so it needs the network.

## Log a model in the Registry

```python
from snowflake.ml.registry import Registry

registry = Registry(session=session, database_name="LEARN_SNOWFLAKE", schema_name="WORK")
registry.log_model(
    model,
    model_name="ORDER_MODEL",
    version_name="V20261210_101500",
    sample_input_data=X_train.head(10),
    target_platforms=["WAREHOUSE"],
)
```

| Argument | What it does |
|---|---|
| `model_name`, `version_name` | A model has many versions. The docs say the combination of name and version must be unique in the schema. |
| `sample_input_data` | A few rows of input. Snowflake reads the column names and types from them (the signature), and needs them for most model types. |
| `target_platforms` | Where the model may run: `WAREHOUSE`, `SNOWPARK_CONTAINER_SERVICES`, or both. Outside Container Runtime the default is both. |
| `conda_dependencies` | Package names the model needs. For built-in model types such as scikit-learn the docs say the versions are picked up from your environment, so the exercise leaves it out. |

The exercise passes `target_platforms=["WAREHOUSE"]`. Containers run on a compute pool, which a trial cannot use (Stage 17 covers compute pools), and the docs say `log_model` fails when `WAREHOUSE` is listed and the model cannot run in a warehouse.

The docs do not say what `log_model` does with a version name that exists already. So the exercise builds a new name from the clock on every run, `V` plus the date and time. A second run adds a second version, and `SHOW MODELS` lists them in `versions`.

A model in the Registry is a schema object, like a table:

```sql
SHOW MODELS LIKE 'ORDER_MODEL' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The columns are `created_on`, `name`, `model_type`, `database_name`, `schema_name`, `owner`, `comment`, `versions`, `default_version_name` and `aliases`. To create one, a role needs `CREATE MODEL` on the schema, or owns the schema.

The docs say model methods run on the session's warehouse. The exercise does not call the model: logging is the lesson.

## Experiments

An experiment groups **runs**. A run is one attempt: the parameters you set, the metrics you measured, and optionally the model you made.

```python
from snowflake.ml.experiment import ExperimentTracking

exp = ExperimentTracking(session=session)
exp.set_experiment("ORDER_EXPERIMENT")
with exp.start_run("run_20261210_101500"):
    exp.log_param("model", "LinearRegression")
    exp.log_metric("r2", 0.97)
```

- `set_experiment` opens the experiment, and creates it if it is missing. It works in the session's current database and schema, which is why the script runs `USE DATABASE` and `USE SCHEMA` first.
- `ExperimentTracking` is a singleton and has one active run at a time.
- The `with` block ends the run as `FINISHED`, or as `FAILED` if the code inside raises. The docs say a run in a final state cannot be changed or resumed, so every attempt gets a new run name.
- `log_param` and `log_metric` take a name and a value. A metric can also take a `step`.

Experiments are schema objects too. SQL shows them:

```sql
SHOW EXPERIMENTS LIKE 'ORDER_EXPERIMENT' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The columns are `created_on`, `name`, `database_name`, `schema_name`, `owner` and `runs`. `runs` lists the run names as a JSON array. The exercise reads it to find its run. You can also create one in SQL with `CREATE EXPERIMENT IF NOT EXISTS <name>`. A role needs `CREATE EXPERIMENT` on the schema. In Snowsight, **Machine learning > Experiments** compares runs side by side.

To clean up, `exp.delete_run("<name>")` and `exp.delete_experiment("<name>")` remove one run or the whole experiment.

![register_model.py runs in its own uv environment, fits a scikit-learn model on the daily totals, stores it as ORDER_MODEL in the Registry with a new version each run, and records one run with its parameter and metrics in ORDER_EXPERIMENT.](../../images/stage16/model_registry_and_experiments/script_to_registry.png)

## Privileges

The course runs as `ACCOUNTADMIN`. A role of your own needs, from the docs:

```sql
GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE <role>;
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
GRANT CREATE MODEL ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
GRANT CREATE EXPERIMENT ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
```

It also needs `USAGE` on the warehouse. These statements are examples to read: the course adds no grants.

## A note on catch-up

`catch-up 16` rebuilds the SQL half of this stage. It cannot run Python, so it does not recreate `ORDER_MODEL` or `ORDER_EXPERIMENT`. If you used `catch-up` on a new account, run `register_model.py` again.

## Common mistakes

- **Running the script with `python`.** The package lives only in the script's own environment. Use `uv run --script`.
- **Logging the same version name twice.** The name must be unique. Use a new one.
- **Not setting a database and schema before `set_experiment`.** It needs them to know where to create the experiment.
- **Expecting `log_param` to record the model.** A run records parameters and metrics. The model goes into the Registry with `log_model`.
- **Targeting containers on a trial.** Use `target_platforms=["WAREHOUSE"]`.

## Further reading

- Model Registry: https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/overview
- Experiments: https://docs.snowflake.com/en/developer-guide/snowflake-ml/experiments
- SHOW MODELS: https://docs.snowflake.com/en/sql-reference/sql/show-models
- SHOW EXPERIMENTS: https://docs.snowflake.com/en/sql-reference/sql/show-experiments
- CREATE EXPERIMENT: https://docs.snowflake.com/en/sql-reference/sql/create-experiment
- GRANT privilege: https://docs.snowflake.com/en/sql-reference/sql/grant-privilege
