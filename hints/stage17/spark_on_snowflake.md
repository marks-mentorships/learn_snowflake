## Hint 1

The Spark session is already built for you in `main()`: `snowpark_connect.init_spark_session` reads your `[learn]` connection from `~/.snowflake/connections.toml`, and `spark.stop()` runs at the end. You only write `build_orders_by_status(spark)`.

Four steps: read `RAW_ORDERS`, count rows per status, save the result with a three-part name, return the row count. The code looks like PySpark you may know from the `learn_spark` course. The difference is where it runs: each step becomes SQL in your warehouse, and `saveAsTable` creates a Snowflake table.

Run the script by hand first: `uv run --script exercises/stage17/spark_on_snowflake.py` from the course folder. The first run downloads about 80 packages and a JDK, and it can take longer than the 5 minutes that pressing `v` allows. A second run uses the cache.

## Hint 2

Read the table with its full name, group, and name the count column in capitals:

```python
orders = spark.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")
by_status = orders.groupBy("STATUS").agg(F.count("*").alias("ORDERS"))
```

Write it with the overwrite mode, so a second run replaces the table instead of failing:

```python
by_status.write.mode("overwrite").saveAsTable("LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS")
```

`by_status.count()` is the number of rows. `RAW_ORDERS` has 99 rows and 5 statuses, so the new table has 5 rows and its `ORDERS` column adds up to 99.

## Hint 3

The full file, without the task text at the top:

```python
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#     "snowpark-connect[jdk]",
#     "pyspark==3.5.6",
# ]
# ///
import os

from snowflake import snowpark_connect  # must come before pyspark

from pyspark.sql import functions as F


def build_orders_by_status(spark) -> int:
    orders = spark.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")
    by_status = orders.groupBy("STATUS").agg(F.count("*").alias("ORDERS"))
    by_status.write.mode("overwrite").saveAsTable("LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS")
    return by_status.count()


def main() -> None:
    connection_name = os.environ.get("SNOWFLAKE_CONNECTION", "learn")
    spark = snowpark_connect.init_spark_session(connection_parameters={"connection_name": connection_name})
    try:
        groups = build_orders_by_status(spark)
        print(f"ORDERS_BY_STATUS has {groups} rows")
    finally:
        spark.stop()


if __name__ == "__main__":
    main()
```

To see the result, run in a worksheet:

```
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS ORDER BY ORDERS DESC;
```

In Snowsight, open **Monitoring > Spark**. The **Spark Sessions** tab lists the session your laptop opened, with the queries it sent.

If the script stops at `NotImplementedError`, the `raise` line is still in `build_orders_by_status`. If it fails with `ModuleNotFoundError: No module named 'snowflake.snowpark_connect'`, you ran it with `python` or `uv run python`: use `uv run --script`. If uv says no Python in the range `>=3.11,<3.13` is installed, let it download one, or run `uv python install 3.12`. Python 3.13 and later do not work with this package. If it fails with `Invalid connection_name 'learn'`, the `[learn]` block is missing from `~/.snowflake/connections.toml`, or `SNOWFLAKE_CONNECTION` names another block. If the check says it did not finish within 300 s, run the script by hand once so the download is cached, then press `v` again.

The first run may ask for an MFA approval again. This script's connector is not the course's version 5 and the two do not promise to share a cached MFA token. Approve it once.
