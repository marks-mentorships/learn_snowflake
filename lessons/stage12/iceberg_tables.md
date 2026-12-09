# Apache Iceberg tables

Apache Iceberg is an open table format. A table in this format is files in object storage that any engine can read: **Parquet data files** that hold the rows, and **metadata files** that describe the schema, the snapshots and which data files belong to each snapshot. Because the format is public, Snowflake, Spark, Trino and DuckDB can read the same table without exporting it. Sharing, in this lesson, means that: the same files, many engines.

An Iceberg table in Snowflake keeps the performance and query behavior of a Snowflake table while its files stay in open Parquet format.

## The catalog

An Iceberg table needs a **catalog**: the service that knows where the table's current metadata file is. Two kinds matter here:

- **Snowflake as the catalog** (`CATALOG = 'SNOWFLAKE'`). Snowflake manages the pointer to the current metadata file and gives full platform support: reads and writes, and lifecycle work such as compaction, which you can turn off. These are Snowflake-managed Iceberg tables, and the exercise builds one.
- **An external catalog**, such as AWS Glue or Snowflake Open Catalog, through a catalog integration. Snowflake reads the table, platform support is limited, and Snowflake does not manage its lifecycle.

## Where the files live

The files need storage. There are two options, and you pick one with `EXTERNAL_VOLUME`:

| | Snowflake storage | External volume |
|---|---|---|
| Clause | `EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED'` | `EXTERNAL_VOLUME = '<your volume>'` |
| Where | storage Snowflake provides | your own S3, GCS or Azure storage |
| Setup | none | create the volume, with a role and a bucket |
| Fail-safe | yes for permanent tables; transient tables are also supported | not provided: you protect the files |

`SNOWFLAKE_MANAGED` is a reserved value. The docs: it "is not a user-created external volume object; you don't run `CREATE EXTERNAL VOLUME` for it." When the catalog is Snowflake, it is also the default external volume, unless a different default is set at the schema, database or account level. Transient Iceberg tables work only on Snowflake storage. The trial page's list of features not available on trial accounts does not name Iceberg tables or Snowflake storage, which is why this stage can create one.

![EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED' keeps the Iceberg files in storage Snowflake provides, with no volume to create, fail-safe for permanent tables and the storage billed by Snowflake, while your own volume on S3, GCS or Azure needs setup, has no fail-safe and is billed by your cloud.](../../images/stage12/iceberg_tables/files_live.png)

## Create one

The docs' own example:

```sql
CREATE ICEBERG TABLE my_iceberg_table (col1 int)
  CATALOG = 'SNOWFLAKE'
  EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED';
```

`CREATE ICEBERG TABLE ... AS SELECT` (CTAS) also works and fills the table from a query. The CTAS syntax in the docs does not list `IF NOT EXISTS`, and the plain syntax with a column list does. The exercise must run twice, keep 99 rows and use no `OR REPLACE`, so it uses the plain form plus a guarded insert:

```sql
CREATE ICEBERG TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG (
  ID INTEGER, USER_ID INTEGER, ORDER_DATE DATE, STATUS VARCHAR
)
  CATALOG = 'SNOWFLAKE'
  EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED';
```

Then it inserts from `RAW_ORDERS` only `WHERE NOT EXISTS` a row in `ORDERS_ICEBERG`. Do not use `OR REPLACE` with `IF NOT EXISTS`: the docs say the two are mutually exclusive.

To see what you built:

```sql
SHOW ICEBERG TABLES LIKE 'ORDERS_ICEBERG' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The output has the column `external_volume_name`, which names the volume that holds the table's data and metadata, and `catalog_name`, which is `SNOWFLAKE` for a table Snowflake manages. The check reads `external_volume_name`. `base_location` is the path, relative to the volume, of the table's files, and it cannot be changed after creation.

## Reading it from another engine (lesson only)

Snowflake-managed Iceberg tables can be read by external engines through **Horizon Catalog**, which serves the Iceberg REST catalog API. The course runs no outside engine and grades none of this, but the shape is worth knowing:

- The endpoint is `https://<account_identifier>.snowflakecomputing.com/polaris/api/catalog`, with the account identifier in the form `<organization_name>-<account_name>`.
- The engine signs in as a Snowflake role, with external OAuth, a key pair, a programmatic access token (PAT) or workload identity. The role needs `SELECT` on the table and `USAGE` on its database and schema.
- With the header `X-Iceberg-Access-Delegation: vended-credentials`, Snowflake hands the engine short-lived credentials for the storage.
- In Spark, the catalog setting `warehouse` is your Snowflake database name, not a virtual warehouse.

![ORDERS_ICEBERG uses Snowflake as its catalog, which points to a metadata file, which lists the Parquet data files holding the 99 copied orders in Snowflake storage, and another engine such as Spark, Trino or DuckDB reads the same files by signing in through Horizon Catalog.](../../images/stage12/iceberg_tables/iceberg_orders.png)

The docs list limits. Only Snowflake-managed Iceberg tables work. From an external engine you cannot run `CREATE TABLE AS SELECT`, use equality deletes, roll back to an earlier snapshot or register a table.

## What it costs

The docs, by item:

- **Storage.** With Snowflake storage, Snowflake bills you for the storage. With an external volume, your cloud provider bills it, and Snowflake does not bill for the storage or the active bytes.
- **Fail-safe.** Permanent tables on Snowflake storage are protected. Customer-managed external volumes get none.
- **Cloud API requests.** On Snowflake storage: "No charges when you use the Snowflake engine. Billed when you use an external engine."
- **Compaction.** On Snowflake storage: "Handled automatically and free when Snowflake writes to the table."
- **Orphan files.** On Snowflake storage: "You don't pay for orphan files."
- **Compute.** Snowflake bills virtual warehouse compute and cloud services, plus automated refresh and external engine access through Horizon.
- **Egress.** With Snowflake storage, Snowflake bills all cross-cloud and cross-region egress, including reads by external engines.
- **Horizon API calls.** The docs give a rate of 0.5 credit per million API calls, scheduled to start in the second half of 2026. Check the page for the current state.

`ORDERS_ICEBERG` holds 99 rows, so it costs almost nothing. The cost to watch is a large table read often by another engine.

## Common mistakes

- **Using `OR REPLACE` to rerun a file.** It drops and rebuilds the table, and the course keeps its exercises free of it. Use `IF NOT EXISTS` and a guard.
- **Running the insert twice without a guard.** The table then holds 198 rows, and a second `INSERT` is not an error.
- **Assuming a CTAS accepts `IF NOT EXISTS`.** The docs list it for the plain syntax only.
- **Thinking Snowflake storage is not billed.** It is: Snowflake bills it.

## Further reading

- CREATE ICEBERG TABLE (Snowflake as the catalog): https://docs.snowflake.com/en/sql-reference/sql/create-iceberg-table-snowflake
- SHOW ICEBERG TABLES: https://docs.snowflake.com/en/sql-reference/sql/show-iceberg-tables
- Apache Iceberg tables: https://docs.snowflake.com/en/user-guide/tables-iceberg
- Storage for Apache Iceberg tables: https://docs.snowflake.com/en/user-guide/tables-iceberg-storage
- Query Iceberg tables with an external engine through Horizon Catalog: https://docs.snowflake.com/en/user-guide/tables-iceberg-query-using-external-query-engine-snowflake-horizon
