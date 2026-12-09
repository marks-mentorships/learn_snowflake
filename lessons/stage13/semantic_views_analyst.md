# Semantic views and Cortex Analyst

> **Read along. Do not run this on a trial without a card.** The trial docs say AI features are disabled by default on self-service trial accounts until you add a credit card. The Cortex Analyst docs do not mention trials, so this stage treats it as card-gated like the rest. Stage 13 has no exercises and no checks.

Ask a person "how many orders were completed last month?" and they know that "completed" is a `status` value, that "last month" means `order_date`, and that an order is one row of `ORDERS`. An LLM that sees only table names has to guess all three. A **semantic view** writes those facts down once, in the database, so people and tools get the same answer.

A semantic view is a schema-level object. The docs call it metadata: it holds no rows. It defines:

- **Logical tables**, usually one per business entity such as customers or orders, joined through **relationships** on shared keys.
- **Facts**, row-level values that act as building blocks.
- **Dimensions**, categories you group and filter by: who, what, where, when.
- **Metrics**, aggregated measures such as an order count or total revenue.

## Over the Stage 7 marts

This statement follows the shape of the example in the `CREATE SEMANTIC VIEW` reference, over the two marts the dashboards also read:

```sql
CREATE SEMANTIC VIEW IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_SV
  TABLES (
    orders AS LEARN_SNOWFLAKE.DBT_PROD.ORDERS
      PRIMARY KEY (order_id)
      COMMENT = 'One row per order',
    customers AS LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS
      PRIMARY KEY (customer_id)
      COMMENT = 'One row per customer, with order counts'
  )
  RELATIONSHIPS (
    orders_to_customers AS
      orders (customer_id) REFERENCES customers
  )
  DIMENSIONS (
    orders.order_date AS order_date
      COMMENT = 'Date the order was placed',
    orders.order_status AS status
      WITH SYNONYMS = ('state', 'stage')
      COMMENT = 'placed, shipped, completed, return_pending or returned',
    customers.last_name AS last_name
  )
  METRICS (
    orders.order_count AS COUNT(order_id)
      COMMENT = 'Number of orders'
  )
  COMMENT = 'Orders and customers for natural-language questions';
```

The clauses go in a fixed order: `TABLES`, `RELATIONSHIPS`, `FACTS`, `DIMENSIONS`, `METRICS`. A semantic view needs at least a `DIMENSIONS` or a `METRICS` clause. You need the `CREATE SEMANTIC VIEW` privilege on the schema and `SELECT` on every table the definition uses. Synonyms are information for the model, and you cannot use them to refer to an object. Snowsight also has a wizard, Semantic View Autopilot, that drafts a view for you.

## Cortex Analyst

**Cortex Analyst** turns a question in plain English into a SQL statement over a semantic view. The docs call semantic views "the recommended approach"; older YAML model files on a stage still work. You reach it through a REST API:

```text
POST /api/v2/cortex/analyst/message
```

The body holds the question and the view name:

```json
{
  "messages": [
    { "role": "user", "content": [ { "type": "text", "text": "How many orders were completed in 2018?" } ] }
  ],
  "semantic_view": "LEARN_SNOWFLAKE.WORK.ORDERS_SV"
}
```

The response has content blocks of type `text`, `suggestions` or `sql`. The `sql` block holds the generated statement. The API returns it, and running it is a separate step on a warehouse of yours. Your role needs the `SNOWFLAKE.CORTEX_USER` or `SNOWFLAKE.CORTEX_ANALYST_USER` database role and `SELECT` on the tables.

![ORDERS_SV holds only definitions over the DBT_PROD marts, Cortex Analyst turns a plain-English question into a SQL statement using them and returns that SQL, and you run it on a warehouse, so the rows never come from the API.](../../images/stage13/semantic_views_analyst/semantic_view.png)

The docs now recommend moving to Cortex Agents, which support everything Analyst does with better answers, and an agent can take a semantic view as a tool. **Snowflake CoWork**, the conversational application that business users open in Snowsight, is built on that: it uses Cortex Analyst for questions over structured data, Cortex Search for documents, and an agent to pick between them. You may still see it under its earlier name, Snowflake Intelligence. The CoWork page states no price of its own.

## What it costs

Cortex Analyst does not bill by token. The docs: "The credit rate usage for Cortex Analyst is based on the number of messages processed", and "only successful responses (HTTP 200) are counted." Tokens affect the cost only when Analyst runs through Cortex Agents. A separate cost is the warehouse that executes the SQL Analyst wrote: "Additional warehouse costs apply."

## Why bother

Compare two ways to answer the same question. In the first, someone writes SQL against `ORDERS` and has to decide which statuses count as completed. In the second, the metric is defined once in `ORDERS_SV`, and every question that uses it gets the same definition. That is the point of a semantic layer. It is also why the marts from dbt are the right base: they are already clean, named and tested.

## Common mistakes

- **Expecting the semantic view to hold data.** It is metadata. The rows stay in the marts.
- **Skipping comments and synonyms.** The model reads them. A column called `status` with no comment is a guess.
- **Expecting the API to return rows.** It returns SQL, and the caller runs it.
- **Wrong clause order.** `DIMENSIONS` before `FACTS` fails.

## Further reading

- Semantic views overview: https://docs.snowflake.com/en/user-guide/views-semantic/overview
- CREATE SEMANTIC VIEW: https://docs.snowflake.com/en/sql-reference/sql/create-semantic-view
- Cortex Analyst: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst
- Cortex Analyst REST API: https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst/rest-api
- Snowflake CoWork: https://docs.snowflake.com/en/user-guide/snowflake-cortex/snowflake-cowork
