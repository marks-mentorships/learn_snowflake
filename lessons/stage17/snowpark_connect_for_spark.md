# Snowpark Connect: Spark code on Snowflake

You know SQL, and you know Snowpark. Plenty of teams also have **PySpark** code: DataFrame jobs written against Apache Spark. **Snowpark Connect for Spark** lets that code run on Snowflake instead. You keep the PySpark API, and Snowflake runs the work in your warehouse. There is no Spark cluster to size, start or pay for.

If you want to learn Spark itself, the sibling course **learn_spark** does that: https://github.com/marks-mentorships/learn_spark. This lesson assumes you can read a PySpark DataFrame and shows only the Snowflake side.

## How it works

Snowpark Connect uses Spark Connect, the client-server design of Spark 3.4 and later. Your code is the **client**. Each DataFrame step is sent to a **server** that translates it to Snowflake SQL, and your warehouse runs that SQL. Tables you read and write are ordinary Snowflake tables.

| Spark | On Snowflake |
|---|---|
| `spark.table("DB.SCHEMA.T")` | Reads the Snowflake table |
| `spark.sql("SELECT ...")` | Runs the SQL in Snowflake |
| `df.write.saveAsTable("DB.SCHEMA.T")` | Creates a Snowflake table |
| The cluster | Your warehouse |

The docs give no cost line for Snowpark Connect and no trial limit. The compute is your warehouse, so the cost is the warehouse's credits while the queries run.

![PySpark code on your laptop is the client, Snowpark Connect turns each DataFrame step into SQL, your warehouse runs it, and the result is the table ORDERS_BY_STATUS with 5 rows that add up to 99 orders, with no Spark cluster.](../../images/stage17/snowpark_connect_for_spark/spark_client_server.png)

## Run it from your laptop

The package is `snowpark-connect`. The docs install it with `pip install 'snowpark-connect[jdk]'` and `pip install pyspark==3.5.6`.

```python
from snowflake import snowpark_connect  # import this before pyspark

spark = snowpark_connect.init_spark_session(
    connection_parameters={"connection_name": "learn"}
)
orders = spark.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")
orders.groupBy("STATUS").count().show()
spark.stop()
```

- With no arguments, `init_spark_session()` uses the default connection in `~/.snowflake/connections.toml`. The `connection_name` form picks a named block, here your `[learn]` block.
- The warehouse, database and schema come from the connection entry. Your `[learn]` block may not point at `LEARN_SNOWFLAKE.WORK`, so use three-part table names.
- Import `snowpark_connect` before any `pyspark` import.

### Python and Java

The server needs a JVM. The `[jdk]` extra installs a bundled JDK, so you install no Java yourself. The docs say only that Java and Python must have the same CPU architecture.

The package supports **Python 3.10 to 3.12**. It does not work with 3.13 or later.

### Why the exercise is a separate script

`snowpark-connect` needs a version of `snowflake-connector-python` older than 5, and the course environment pins version 5. So the package is not in `pyproject.toml`. The exercise is a script with its own dependencies in inline metadata at the top of the file:

```python
# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#     "snowpark-connect[jdk]",
#     "pyspark==3.5.6",
# ]
# ///
```

`uv run --script exercises/stage17/spark_on_snowflake.py` builds a separate environment from that block. The line `requires-python` makes uv pick Python 3.11 or 3.12 for this script, and uv downloads one if you have none. This is the same way the Stage 10 Snowpark exercise and the Stage 16 model exercise run.

**The first run is slow.** uv downloads about 80 packages and a JDK. Pressing `v` runs the script with a 5 minute limit, and the first run may not fit in it. So run the script by hand once, then press `v`:

```bash
uv run --script exercises/stage17/spark_on_snowflake.py
```

Later runs use uv's cache. The script signs in with your `[learn]` block. Expect one extra MFA approval, as in Stage 10.

## Watch it: Monitoring > Spark

In Snowsight, go to **Monitoring > Spark**. The page has two tabs:

| Tab | What it lists |
|---|---|
| Batch Jobs | Runs of `snowpark-submit` and runs of `EXECUTE CODE BUNDLE` (next lesson). Each shows duration, submitter and status. A run's details show the command, its queries, logs and a trace. |
| Spark Sessions | Client sessions: your laptop, a Snowflake Notebook, a workspace. Each shows its start time, owner and session ID, and the queries the session sent, with a link to the Query Profile for each. |

The docs call this the Spark Monitoring UI. It lists queries and their SQL. It is not the open-source Spark UI with jobs and stages. Logs appear only when `LOG_LEVEL` is not `OFF` for the account or database that matches your event table (Stage 15). The page reads the table function `GET_SPARK_APPLICATION_HISTORY`, which you can also query. The docs do not say if the page is in preview.

After the exercise, open **Spark Sessions** and find your laptop's session. Each `spark.table`, `groupBy` and `saveAsTable` step shows up as a query you can open in Query Profile.

## The exercise

Open `exercises/stage17/spark_on_snowflake.py`. Read `RAW_ORDERS`, count the orders per status, and save the result as `LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS` with the columns `STATUS` and `ORDERS`. `RAW` is only read. Run the script by hand, then press `v`: 5 rows that add up to 99 orders.

`catch-up 17` rebuilds `ORDERS_BY_STATUS` with SQL. It cannot run Spark. To run the script again, use `uv run --script`.

## Common mistakes

- **Running the script with `python`.** The package lives only in the script's own environment. Use `uv run --script`.
- **Python 3.13 or later.** The package does not support it. Keep the `requires-python` line as it is.
- **Importing `pyspark` first.** Import `snowpark_connect` before any `pyspark` import.
- **Using a short table name.** Your connection's schema may not be `LEARN_SNOWFLAKE.WORK`. Write all three parts.
- **Pressing `v` before the first run.** The download may take longer than the check allows. Run the script by hand once first.
- **Expecting a Spark cluster.** There is none. Your warehouse runs the SQL, and you pay its credits.

## Further reading

- Snowpark Connect for Spark overview: https://docs.snowflake.com/en/developer-guide/snowpark-connect/snowpark-connect-overview
- Run from a local IDE: https://docs.snowflake.com/en/developer-guide/snowpark-connect/snowpark-connect-local-ide
- Snowpark Connect reference: https://docs.snowflake.com/en/developer-guide/snowpark-connect/snowpark-connect-reference
- Snowpark Connect tutorial: https://docs.snowflake.com/en/developer-guide/snowpark-connect/snowpark-connect-tutorial
- Spark Monitoring UI: https://docs.snowflake.com/en/developer-guide/snowpark-connect/spark-monitoring-ui
- The `snowpark-connect` package on PyPI: https://pypi.org/project/snowpark-connect/
- The learn_spark course: https://github.com/marks-mentorships/learn_spark
