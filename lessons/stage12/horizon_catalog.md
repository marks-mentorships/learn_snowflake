# Horizon Catalog

> **Read along.** This lesson has no exercise and no check. The SQL here only reads. Most of what the lesson describes needs an organization, an external catalog or a preview feature that a trial account may not have. Nothing here changes your account.

**Horizon Catalog** is Snowflake's name for the catalog and governance layer. In Snowsight it is a group in the left menu. Its **Catalog** page has four tabs, and this lesson takes them in turn. The other pages of the group are taught elsewhere: **Data sharing** in the lessons before this one, **Governance & security** in Stage 8, and **AI Gateway** in the AI agents course.

| Tab | What it is for |
|---|---|
| Explorer | Browse the databases, schemas and objects you can see |
| Connections | Bring in metadata from outside Snowflake |
| Business Ontology (`PREVIEW`) | Agreed business terms |
| Internal Marketplace | Find data products that your own organization published |

![the Catalog page of Horizon Catalog has four tabs, only Explorer is something you can use on a trial with read-only SQL, and the other three need an external catalog, a preview feature or an ORGADMIN.](../../images/stage12/horizon_catalog/catalog_tabs.png)

## Explorer

**Catalog > Explorer** is where you browse objects: databases, schemas, tables, views and the rest. The docs call it the Horizon Catalog Explorer. It is in public preview and, since 2026-09-15, it replaces Database Explorer as the default way to browse. If you open a table in it you get the columns, descriptions, tags and contacts in one layout, and you can preview data, review access and check copy history without leaving the page.

Two rules are the same as in the old explorer:

- You see only objects on which your active role has at least `USAGE`. Switch to `LEARN_READER` and the list gets shorter.
- Seeing an object is not the same as reading its rows. Reading rows needs `SELECT`, as it always did.

While the preview runs, you can go back to the old explorer for the rest of your session. Select the info icon next to Horizon Catalog and turn off **Show new catalog UI**. The release note says the first release has no external metadata integrations for Horizon Catalog.

The same list in SQL, read-only:

```sql
SHOW DATABASES;
SHOW SCHEMAS IN DATABASE LEARN_SNOWFLAKE;
```

## Connections

The docs describe two different things that a "connection" to the outside can mean. Keep them apart.

**Metadata connectors.** The docs page on metadata access control says you configure, sync and remove a connector in **Catalog > Connections**. A connector brings external objects, such as a Power BI dashboard or a Tableau workbook, into Horizon Catalog with their lineage. A connector is a schema-level object. The external objects it brings have no grants of their own and take access from the connector. To create one, a role needs the account privilege `MANAGE METADATA CONNECTORS`, `CREATE METADATA CONNECTOR` on the schema and `USAGE` on the database and a warehouse. The docs mark the page as a preview feature. You can list the connectors in your account:

```sql
SHOW METADATA CONNECTORS;
```

**Catalog-linked databases.** In Stage 12 you made an Iceberg table whose catalog is Snowflake. A catalog-linked database goes the other way. It is a database connected to an external Iceberg REST catalog, or to the AWS Glue Data Catalog. Snowflake syncs it with the catalog, finds the namespaces and Iceberg tables, and registers them, so you do not create each table by hand. It needs a **catalog integration**, an account object that holds how to reach the catalog, and a way to read the files: vended credentials from the catalog, or an external volume. The create statement looks like this. It is shown for reading, and the course does not run it:

```sql
CREATE DATABASE my_linked_db
  LINKED_CATALOG = (CATALOG = 'my_catalog_int');
```

Read-only checks on what you have:

```sql
SHOW CATALOG INTEGRATIONS;

SELECT SYSTEM$CATALOG_LINK_STATUS('my_linked_db');
```

The second statement needs a catalog-linked database that exists. It tells you whether the link to the remote catalog worked and lists the tables that failed to sync. A catalog-linked database shows a link icon in Snowsight. A Snowflake engineering blog says Snowsight has a guided setup for the catalog integration, the volume and the database. The reference docs checked for this lesson document the SQL path, not that page, so treat the guided setup as unconfirmed.

## Business Ontology

Business Ontology is a layer of agreed business terms, such as "net revenue", for the catalog and for agents. It is in private preview: you need Snowflake to enable it for your account. The course does not use it.

## Internal Marketplace

The Snowflake Marketplace is public. The **Internal Marketplace** is the same idea inside one organization: a curated place where teams find data products that other teams in the organization published. A product is an **organizational listing**. Its provider chooses which accounts and roles can find and use it.

| | Marketplace listing | Organizational listing |
|---|---|---|
| Audience | Any Snowflake account, or accounts you name | Accounts and roles in your own organization |
| Consumer finds it in | **Marketplace > Snowflake Marketplace** | **Catalog > Internal Marketplace** |
| Provider creates it in | **Marketplace > Provider Studio** | **Data sharing > Internal sharing** |
| Needs | A provider profile and review (see the listings lesson) | An `ORGADMIN` role in the organization |

An `ORGADMIN` is the organization administrator, a role that exists above your accounts. The course uses one account and has no second account in the organization to share with, so it does not publish or get an organizational listing. The reference docs state no edition requirement. A Snowflake quickstart says Standard Edition does not support the Internal Marketplace and recommends Enterprise or higher. Plan for Enterprise.

A role that creates an organizational listing needs `CREATE ORGANIZATION LISTING` or `CREATE LISTING` on the account, and the privileges to create the share. A consumer role that mounts a listing needs `IMPORT ORGANIZATION LISTING` and `CREATE DATABASE`.

### Query it without mounting it

A consumer can query an organizational listing without creating a database from it. The listing has a **Uniform Listing Locator**, or ULL, with three parts:

```
ORGDATACLOUD$<organization_profile_name>$<listing_name>
```

A ULL takes the place of a database name in a query. In Snowsight, open the listing in **Catalog > Internal Marketplace** and select **Copy ULL**. Copy it. Do not type it by hand.

```sql
SELECT * FROM ORGDATACLOUD$INTERNAL$MY_LISTING.my_schema.my_table;
```

The `INTERNAL` and `MY_LISTING` names above are the docs' placeholders.

### Find organizational listings with SQL

`SHOW LISTINGS` lists the listings your role has `USAGE`, `MODIFY` or `OWNERSHIP` on. It has no filter for organizational listings. The `distribution` column says `EXTERNAL` or `ORGANIZATION`, so filter the result:

```sql
SHOW LISTINGS;

SELECT "name", "distribution", "uniform_listing_locator"
FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
WHERE "distribution" = 'ORGANIZATION';
```

On a trial account the result is probably empty. That is fine.

## Which page do I open?

| You want to | Open |
|---|---|
| Look at a table's columns and tags | Catalog > Explorer |
| See metadata from Tableau or Power BI | Catalog > Connections |
| Read Iceberg tables that live in another catalog | A catalog-linked database, made with SQL |
| Use a dataset another team in your company published | Catalog > Internal Marketplace |
| Publish a dataset to the rest of your company | Data sharing > Internal sharing |
| Get a dataset from outside your company | Marketplace > Snowflake Marketplace |

## Common mistakes

- **Looking for Database Explorer.** In the preview it is **Catalog > Explorer**. The old explorer is behind the **Show new catalog UI** switch.
- **Reading an empty Explorer as "no data".** The explorer shows only what your active role can see.
- **Looking for organizational listings in Provider Studio.** Since January 2026 they are under **Data sharing > Internal sharing**.
- **Typing a ULL by hand.** Copy it from the listing.
- **Expecting to try it with one account.** An organizational listing needs a provider and a consumer account in the same organization, and an `ORGADMIN`.

## Further reading

- Horizon Catalog Explorer: https://docs.snowflake.com/en/user-guide/ui-snowsight-data
- Horizon Catalog Explorer UI (preview), 2026-09-15: https://docs.snowflake.com/en/release-notes/2026/other/2026-09-15-horizon-catalog-explorer-ui
- Metadata access control (Catalog > Connections): https://docs.snowflake.com/en/user-guide/snowflake-horizon/connectors/access-control
- Use a catalog-linked database for Apache Iceberg tables: https://docs.snowflake.com/en/user-guide/tables-iceberg-catalog-linked-database
- SHOW CATALOG INTEGRATIONS: https://docs.snowflake.com/en/sql-reference/sql/show-catalog-integrations
- About organizational listings: https://docs.snowflake.com/en/user-guide/collaboration/listings/organizational/org-listing-about
- Create an organizational listing: https://docs.snowflake.com/en/user-guide/collaboration/listings/organizational/org-listing-create
- Reference organizational listings in queries: https://docs.snowflake.com/en/user-guide/collaboration/listings/organizational/org-listing-query
- SHOW LISTINGS: https://docs.snowflake.com/en/sql-reference/sql/show-listings
- Reorganized UI for listings, 2026-01-07: https://docs.snowflake.com/en/release-notes/2026/other/2026-01-07-listings-ui-reorganization
- Intra-company data sharing with the Internal Marketplace (Snowflake quickstart): https://www.snowflake.com/en/developers/guides/internal-marketplace-intra-org-sharing/
