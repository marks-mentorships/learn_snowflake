# Cortex Search services

> **Read along. Do not run this on a trial without a card.** The trial docs say AI features are disabled by default on self-service trial accounts until you add a credit card. Stage 13 has no exercises and no checks.

A **Cortex Search service** is a search engine over a column of text in a table or view. It mixes keyword matching with matching by meaning, so a search for "late delivery" can find "arrived two days after the date we were promised". The docs say "the two primary use cases for Cortex Search are retrieval augmented generation (RAG) and enterprise search": a chatbot that answers from your documents, and a search bar over your data. Cortex Agents can also use a service as a source of text.

The service builds and refreshes its own index. You do not write the index code.

## Create one

The course tables hold no free text, so this example searches customer names, which is the fuzzy lookup a name search needs ("Micheal" should still find "Michael"):

```sql
CREATE CORTEX SEARCH SERVICE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.CUSTOMER_SEARCH
  ON full_name
  ATTRIBUTES customer_id
  WAREHOUSE = LEARN_WH
  TARGET_LAG = '1 day'
  AS (
    SELECT customer_id, first_name || ' ' || last_name AS full_name
    FROM LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS
  );
```

Each clause, from the `CREATE CORTEX SEARCH SERVICE` reference:

- `ON` names the text column that gets searched.
- `ATTRIBUTES` lists the columns you can filter on and return with results. They must appear in the source query.
- `WAREHOUSE` runs the source query, builds the index and does the refreshes. The docs recommend a size no larger than `MEDIUM` and a warehouse of its own.
- `TARGET_LAG` is how far the service may trail the source table. The docs say to keep it shorter than the source table's data retention period.
- `AS` is the source query.
- `EMBEDDING_MODEL` is optional. It has a default, and it cannot be changed after you create the service.

`OR REPLACE` and `IF NOT EXISTS` cannot be used together. The service keeps itself current by tracking changes in the source tables, so change tracking must be on, and Snowflake tries to turn it on for you.

## Query it

For a test from SQL, call `SNOWFLAKE.CORTEX.SEARCH_PREVIEW` with a JSON request:

```sql
SELECT PARSE_JSON(
  SNOWFLAKE.CORTEX.SEARCH_PREVIEW(
    'LEARN_SNOWFLAKE.WORK.CUSTOMER_SEARCH',
    '{ "query": "Micheal", "columns": ["customer_id", "full_name"], "limit": 5 }'
  )
)['results'] AS results;
```

The request takes a `query`, the `columns` to return, an optional `filter` on the attribute columns, and a `limit` (default 10, maximum 1000). The docs say `SEARCH_PREVIEW` is for testing, not for serving an app: it takes only string literals, has higher latency than the other two routes, and limits the response to 300 KB. An app uses the REST API or the Python API (`snowflake.core`).

![a Cortex Search service builds and refreshes its own index over full_name from DBT_PROD.CUSTOMER_ORDERS on LEARN_WH, a SEARCH_PREVIEW call for "Micheal" returns matching rows, and the service bills for serving and storage even when nobody searches.](../../images/stage13/cortex_search/search_service.png)

## What it costs

The docs list four parts. None of them is billed per search. Refreshes and embedding follow changes to the source table, and serving and storage continue while nobody searches:

- **Warehouse credits** for each refresh. A refresh that finds no changes uses none.
- **Embedding credits**, "a credit cost per token embedded", for rows that are added or changed.
- **Serving compute**, billed "per GB per month of uncompressed indexed data", while the service is available, queries or not.
- **Storage** for the table and the index structures, at a flat rate per terabyte.

To create a service, your role needs the `CREATE CORTEX SEARCH SERVICE` privilege on the schema, `SELECT` on the source, `USAGE` on the warehouse and the `CORTEX_USER` or `CORTEX_EMBED_USER` database role. To query it, a role needs `USAGE` on the service, its database and its schema. To stop serving compute, suspend serving with `ALTER CORTEX SEARCH SERVICE ... SUSPEND SERVING` (the `OPERATE` privilege covers that), or set `AUTO_SUSPEND`, which the docs give as the way to reduce serving cost when a service isn't in use. To stop every charge, drop the service.

## Common mistakes

- **Putting `SEARCH_PREVIEW` behind an app.** Use the REST or Python API.
- **Forgetting the service bills at rest.** Serving compute runs while the service is available.
- **Listing a column in `ATTRIBUTES` that the source query does not select.** The create fails.
- **Building a service on a table that something rebuilds.** The docs say a service needs the tables it reads not to be modified or dropped, and that a recreated base object needs change tracking turned on again. `DBT_PROD.CUSTOMER_ORDERS` is rebuilt by every prod dbt run, so the example is for reading only. Stop the service before you rebuild its source.
- **A `TARGET_LAG` longer than the table's retention.** The service may lose track of changes and need recreating.

## Further reading

- ALTER CORTEX SEARCH SERVICE: https://docs.snowflake.com/en/sql-reference/sql/alter-cortex-search
- Cortex Search overview: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/cortex-search-overview
- CREATE CORTEX SEARCH SERVICE: https://docs.snowflake.com/en/sql-reference/sql/create-cortex-search
- Querying a service: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/query-cortex-search-service
