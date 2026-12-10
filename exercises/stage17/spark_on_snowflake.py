# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#     "snowpark-connect[jdk]",
#     "pyspark==3.5.6",
# ]
# ///
"""Exercise: run a PySpark job on Snowflake.

Goal: write ordinary PySpark code on your laptop. Snowpark Connect turns each
DataFrame step into SQL that runs in your warehouse, and the result lands in a
Snowflake table. No Spark cluster is involved.

Task (write it in build_orders_by_status below):
  1. Read LEARN_SNOWFLAKE.RAW.RAW_ORDERS with spark.table(...). RAW is only
     read, never changed.
  2. Count the orders per status. The result has exactly the columns STATUS
     and ORDERS (the count, in capital letters).
  3. Save it as LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS with
     .write.mode("overwrite").saveAsTable(...).
  4. Return the number of rows in the result.

Tips:
  Use the full three-part names. The database and schema of your [learn]
  connection may not be LEARN_SNOWFLAKE.WORK.
  F.count("*") counts rows. Name the count column with .alias("ORDERS").
  The snowpark_connect import comes before every pyspark import. Keep it there.

Python: this package supports Python 3.10 to 3.12 only. The line
requires-python at the top makes uv pick 3.11 or 3.12 for this script, and uv
downloads one if you have none. The [jdk] extra brings its own Java, so you
install no Java yourself.

Run it by hand first, from the course folder:
  uv run --script exercises/stage17/spark_on_snowflake.py
The first run downloads about 80 packages and a JDK, so it needs the network
and can take several minutes. Pressing v does the same run with a 5 minute limit,
and the first run may not fit. Run it by hand once, then press v.

Check it: press v in snowflake-learn. It runs this script the same way, then
counts the rows of ORDERS_BY_STATUS and adds up the ORDERS column.
"""
import os

from snowflake import snowpark_connect  # must come before pyspark

from pyspark.sql import functions as F


def build_orders_by_status(spark) -> int:
    # TODO: steps 1 to 4
    raise NotImplementedError("write build_orders_by_status")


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
