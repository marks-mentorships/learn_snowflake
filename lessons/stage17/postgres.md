# Snowflake Postgres

> **Read along.** This lesson has no exercise and no check. The SQL below is an example to read. Nothing here is run by the course.

Everything in the course so far is an analytical database: it is built to scan many rows and aggregate them. An application that serves users does the opposite. It reads and writes a few rows at a time, many times a second, and each call must be fast. That workload is **OLTP**, and the usual database for it is Postgres.

**Snowflake Postgres** lets you create and run Postgres instances from Snowflake. The docs say each instance runs a Postgres server on a dedicated, Snowflake-managed virtual machine, and you connect with any standard Postgres client. The docs position it as a transactional database for operational applications with high-concurrency reads and writes and low latency. Pooling is built in with PgBouncer. Existing Postgres tools, ORMs and SQL clients should work without code changes. Major versions 16, 17 and 18 are available, on AWS and Microsoft Azure in many regions (not Google Cloud).

In Snowsight the page is **Manage > Postgres**.

## What you gain

Your application's database and your analytics sit in one platform: one account, one set of roles and one bill. The Postgres tables stay Postgres tables. They are not Snowflake tables, so you still load their data into Snowflake to analyze it with the tools from the earlier stages.

![an application that reads and writes single rows all day uses a Snowflake Postgres instance, analytics over many rows uses a Snowflake table and a warehouse, the Postgres data must be loaded into Snowflake to analyze it, and an instance bills per hour even when idle, so the course has no exercise for it.](../../images/stage17/postgres/oltp_vs_analytics.png)

## What it costs

An instance is billed per instance, in credits per hour of compute plus allocated storage, not per query. That is the reason this stage has no Postgres exercise. A trial account has a fixed credit balance, and an always-on instance spends it while you read.

| Part | How it is billed, from the docs |
|---|---|
| Compute | Credits per hour, by the instance size (`COMPUTE_FAMILY`). The sizes come in three tiers: burstable, standard and memory-optimized. |
| Storage | On the storage you **allocate** (`STORAGE_SIZE_GB`, from 10 to 65,535 GB), at a flat monthly rate per TB. Storage is billed apart from compute. |
| Data transfer | Billed as well. |

The credit and storage rates are in the Service Consumption Table, and the docs pages do not repeat the numbers. The pages also do not say what is billed while an instance is stopped, and they do not say if a trial can create an instance. So the rule for you: do not create one to try it out. If you do, look up the rates first and drop the instance when you finish.

Usage shows up in two views: `POSTGRES_COMPUTE_USAGE_HISTORY` and `POSTGRES_STORAGE_USAGE_HISTORY`.

## What creating one looks like

Read this, do not run it:

```sql
CREATE POSTGRES INSTANCE my_postgres
  COMPUTE_FAMILY = 'STANDARD_S'
  STORAGE_SIZE_GB = 50
  AUTHENTICATION_AUTHORITY = POSTGRES;
```

- A role needs the account privilege `CREATE POSTGRES INSTANCE`. By default only `ACCOUNTADMIN` has it.
- The statement returns credentials for the instance's access roles. They cannot be fetched again, so you save them when you get them.
- A new instance accepts no connections until you attach a network policy with `ALTER POSTGRES INSTANCE`.
- Then you connect with `psql` or any Postgres client, as you would to any Postgres server.

## When to choose it

| You need | Use |
|---|---|
| Aggregate millions of rows, join large tables | A Snowflake table and a warehouse |
| A web app that updates single rows all day | Snowflake Postgres, or your own Postgres |
| A Streamlit or reporting app on Snowflake data | Snowflake tables, as in Stage 11 |

## Further reading

- Snowflake Postgres: https://docs.snowflake.com/en/user-guide/snowflake-postgres/about
- Postgres cost: https://docs.snowflake.com/en/user-guide/snowflake-postgres/postgres-cost
- CREATE POSTGRES INSTANCE: https://docs.snowflake.com/en/sql-reference/sql/create-postgres-instance
