# What is Snowflake?

Snowflake is a cloud data warehouse sold as a service. You do not install it. You do not patch it or size disks. You open an account on AWS, Azure or GCP, write SQL, and pay for storage and compute separately.

This course teaches Snowflake in the order a data team meets it: set up, pay attention to cost, lock down access, load data, write SQL, protect data, build pipelines, connect dbt, and add AI.

## Why teams pick it

- **Storage and compute are separate.** Many teams query the same data at the same time without slowing each other down.
- **You pay per second.** Compute stops when nobody is querying.
- **Semi-structured data.** JSON, Parquet and Avro load into a `VARIANT` column. You query them with plain SQL.
- **Sharing.** You can share live tables with another account without copying files.
- **One place for many jobs.** SQL, Python, dashboards, dbt projects and AI functions all run inside the same account.

![Three warehouses read one copy of the tables in storage, and the suspended one uses 0 credits.](../../images/stage0/what_is_snowflake/storage_compute.png)

## A minimal example

Every trial account comes with a sample database called `SNOWFLAKE_SAMPLE_DATA`. This query counts customers by market segment:

```sql
USE WAREHOUSE COMPUTE_WH;

SELECT c_mktsegment, COUNT(*) AS customers
FROM snowflake_sample_data.tpch_sf1.customer
GROUP BY 1
ORDER BY 2 DESC;
```

`COMPUTE_WH` is the warehouse a new trial starts with. A warehouse is the compute that runs your query. The next lesson explains it.

To see who and where you are, run:

```sql
SELECT CURRENT_ACCOUNT(), CURRENT_ROLE(), CURRENT_WAREHOUSE();
```

You will run a query like this from your own machine in the `connect` exercise.

## Common pitfalls

- **Thinking Snowflake is a database server you own.** You rent compute by the second. A warehouse you forget to suspend keeps billing.
- **Mixing up storage and compute costs.** Storing a table costs a little. Running queries against it costs credits.
- **Expecting an index.** Snowflake has no indexes on normal tables. It prunes data using metadata instead. The next lesson shows how.
- **Copying habits from Postgres or MySQL.** Many tuning tricks from those systems do not apply here.

## Walkthrough

You do not need an account yet. Read the next lesson, then sign up in the lesson after it.

1. Read this page.
2. Press `n` to move to the architecture lesson.
