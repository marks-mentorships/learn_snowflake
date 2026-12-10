# Ingestion beyond COPY

> **Read along.** This lesson has no exercise and no check. Nothing here is run by the course. For each tool, the lesson says what it is, when you would use it, and why you cannot try it on the trial account you use here.

In Stage 3 you loaded files with `PUT` and `COPY INTO`, and you saw the **Ingestion > Add data** and **Ingestion > Copy history** pages. That covers files. Most company data is not in files: it sits in SaaS tools, in databases, on private networks, or in another vendor's platform. The **Ingestion** menu has four more pages for those cases.

| Menu page | What it is for |
|---|---|
| Ingestion > Openflow | Connectors that move data from many sources into Snowflake |
| Ingestion > Data connectivity proxy | A safe route from Snowflake to a private network |
| Ingestion > Zero-Copy | Query another platform's data in place, with no copy |
| Ingestion > Migrations | Convert code from another warehouse to Snowflake SQL |

## Openflow

**Openflow** is a managed integration service built on Apache NiFi. The docs describe it as a service that connects any data source and any destination, for structured and unstructured data, in batch and streaming modes, with change data capture (CDC) replication and near real-time ingestion.

- **Where it runs.** Two ways. In **BYOC** (bring your own cloud) the data plane runs in your own cloud account, and Snowflake manages the control plane (AWS commercial regions). In the **Snowflake deployment** it runs on Snowpark Container Services inside Snowflake, so it needs a compute pool (AWS, Azure and GCP commercial regions, with some exceptions).
- **Connectors.** The docs list, among others: Google Drive, Google BigQuery, HubSpot, Jira Cloud, Kafka, Kinesis Data Streams, MongoDB, MySQL, Oracle, PostgreSQL, Salesforce Bulk API, SharePoint, Shopify, Slack, SQL Server and Workday.
- **Cost.** In BYOC you pay your cloud for compute, infrastructure and storage. In the Snowflake deployment you pay for uptime and compute through the compute pool.
- **When to use it.** A source has a connector and you want a managed pipeline: a database replicated by CDC, a SaaS tool on a schedule, a Kafka topic.
- **Why not on your trial.** The trial page lists Snowflake Openflow as not available for trial accounts. The Openflow docs say to contact your Snowflake account team to enable it.

## Data connectivity proxy

Some data sits on a private network: on premises, or in a VPC with no public address. The **data connectivity proxy** lets Snowflake reach it without opening inbound firewall ports. You run a lightweight agent next to the data. The agent makes one outbound connection on port 443.

- **What you need.** A Linux host (kernel 5.x or later) with Docker or another OCI-compatible container runtime, at least 1 vCPU and 512 MB of memory, outbound access on port 443, and network access to the data source. Kubernetes is not required. The role needs `CREATE DATA CONNECTIVITY PROXY`, which `ACCOUNTADMIN` has.
- **How it connects.** You create the proxy object, generate a bootstrap token, deploy the agent, and check with `DESCRIBE`. A network rule in `DATA_CONNECTIVITY_PROXY_EGRESS` mode names the host and port that must go through the proxy.
- **Where it works.** The docs say it is available on AWS, Azure and Google Cloud in Standard, Enterprise and Business Critical editions, and it is currently for use with Openflow.
- **When to use it.** An Openflow connector must read from a private database, and your security team will not open a port.
- **Why not on your trial.** Routing needs an external access integration (EAI). The trial page lists external network access as not available on trial accounts, so a trial cannot create one. The proxy also exists for Openflow, which a trial lacks, and it needs a Linux host with a private data source behind it, which this course does not have.

## Zero-Copy connectors

A zero-copy connector lets you query another platform's data from Snowflake without copying it. The data stays where it is. There is no pipeline to build and no second copy to pay for or to keep in step. The docs say Snowflake contacts the source on each `SELECT` for the Workday connector, so queries return fresh data. Access is governed in Snowflake like other data.

| Source | What the docs describe |
|---|---|
| SAP Business Data Cloud (BDC) | Two offerings. **SAP Snowflake** is for new customers: Snowflake runs inside SAP BDC as a certified solution extension. **BDC Connect for Snowflake** is for existing Snowflake customers: it shares SAP BDC data products into their account without duplicating the data. Generally available in AWS, Azure and GCP commercial regions, and not in VPS, government regions or China. |
| Salesforce Data Cloud | You create a Zero-Copy connector in Snowflake and get an Enrollment ID. A Salesforce admin uses it to create a Data Share Target, links data shares to it, and you query the data in Snowflake. The docs still use the name Data Cloud. |
| Workday Data Cloud | An account admin creates a Zero-Copy connector and signs in to the Workday tenant. The data appears in a catalog-linked database, and each Workday namespace is a schema. A release note dated 2026-10-07 announces general availability. |

- **When to use it.** The data belongs to a system you license, and a copy would be stale, large or hard to govern.
- **Why not on your trial.** SAP BDC Connect for Snowflake is not available for trial accounts (SAP setup page). For Salesforce and Workday the pages checked state no trial limit, but each needs the partner system: a Salesforce Data Cloud org or a Workday tenant, with that vendor's license and an admin on that side. The course has none of them.

## Migrations and SnowConvert AI

**SnowConvert AI** helps you move code from another data platform to Snowflake. It analyzes your existing SQL code and converts it to Snowflake SQL. The docs list as sources: Teradata, Oracle, SQL Server, Sybase IQ, Redshift, Azure Synapse, Spark SQL, Databricks SQL, BigQuery, PostgreSQL, Vertica, Hive and IBM DB2. The Snowsight page is **Ingestion > Migrations**.

- **When to use it.** You have a warehouse full of stored procedures and views written in another dialect, and you do not want to rewrite them by hand.
- **Why not on your trial.** The course has no source warehouse to convert. The overview page does not say how to obtain the tool or what it costs, so this lesson does not say either. It does say that Snowflake recommends the Snowflake AIM Agent for Data Warehouses for migration projects.

![files use COPY INTO and run on a trial, while SaaS and database sources, private networks, SAP, Salesforce or Workday, and other warehouses' SQL each have their own tool that a trial account cannot run.](../../images/stage17/ingestion_beyond_copy/which_tool.png)

## Choosing

| Your data | Reach for |
|---|---|
| Files in a stage or a bucket | `COPY INTO` (Stage 3), or Snowpipe |
| A SaaS tool, a database, a stream | An Openflow connector |
| A database on a private network | Openflow with the data connectivity proxy |
| Data in SAP, Salesforce or Workday | A Zero-Copy connector |
| SQL code written for another warehouse | SnowConvert AI under Migrations |

## Further reading

- Openflow: https://docs.snowflake.com/en/user-guide/data-integration/openflow/about
- Openflow with the data connectivity proxy: https://docs.snowflake.com/en/user-guide/data-integration/openflow/setup-openflow-spcs-dcp
- Data connectivity proxy: https://docs.snowflake.com/en/user-guide/data-connectivity-proxy
- SAP zero-copy integration: https://docs.snowflake.com/en/user-guide/data-integration/zero-copy/about-sap-snowflake
- SAP setup (trial accounts are not supported): https://docs.snowflake.com/en/user-guide/data-integration/zero-copy/sap-sql/setup
- Salesforce Data Cloud zero-copy integration: https://docs.snowflake.com/en/user-guide/data-integration/zero-copy/about-salesforce-datacloud
- Workday Data Cloud zero-copy integration: https://docs.snowflake.com/en/user-guide/data-integration/zero-copy/about-workday-datacloud
- Workday Data Cloud release note: https://docs.snowflake.com/en/release-notes/2026/other/2026-10-07-workday-data-cloud-zerocopy-ga
- SnowConvert AI: https://docs.snowflake.com/en/migrations/snowconvert-docs/overview
- Trial accounts: https://docs.snowflake.com/en/user-guide/admin-trial-account
