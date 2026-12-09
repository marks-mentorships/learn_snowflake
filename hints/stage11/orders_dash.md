## Hint 1

Only the `datasources` object at the bottom of `orders.dash` is empty (`"datasources": {}`), and nothing else needs to change. Until you fill it, the check fails and names the first tile, `kpi-orders`, and its missing datasource `ds-kpi-orders`. The tiles above already name the three datasources they read:

- `kpi-orders` reads `ds-kpi-orders`.
- `orders-by-month` reads `ds-orders-by-month`.
- `orders-by-status` reads `ds-orders-by-status`.

Each entry has three keys: `"type": "sql"`, `"columns"` (a list of `{"name": ..., "type": ...}`, one per column the SQL returns) and `"sql"` (one string, with `\n` for a new line). The column names in `columns` must match the names the tile specs read: `ORDERS`; `ORDER_MONTH` and `ORDERS`; `STATUS`, `ORDERS` and `CUSTOMERS`.

All three queries read `LEARN_SNOWFLAKE.DBT_PROD.ORDERS`; the third also joins `LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS` on `CUSTOMER_ID`. The `ORDERS` mart has `ORDER_ID`, `CUSTOMER_ID`, `ORDER_DATE` and `STATUS`.

## Hint 2

One finished entry, for the scorecard. The other two follow the same shape:

```json
{
  "type": "sql",
  "columns": [
    {
      "name": "ORDERS",
      "type": "NUMBER"
    }
  ],
  "sql": "SELECT COUNT(*) AS ORDERS\nFROM LEARN_SNOWFLAKE.DBT_PROD.ORDERS"
}
```

- `ds-orders-by-month`: columns `ORDER_MONTH` (type `DATE`) and `ORDERS` (type `NUMBER`). The SQL groups `DATE_TRUNC('month', ORDER_DATE)` and counts rows.
- `ds-orders-by-status`: columns `STATUS` (`VARCHAR`), `ORDERS` and `CUSTOMERS` (`NUMBER`). The SQL counts orders per `STATUS` and `COUNT(DISTINCT CUSTOMER_ID)` from `CUSTOMER_ORDERS`, joined to `ORDERS` on `CUSTOMER_ID`.

A JSON file has no comments and no trailing commas. A comma after the last entry makes the file invalid, and the check names the line and column where it stopped reading.

## Hint 3

At the bottom of `orders.dash`, keep the key and replace only the empty `{}` after `"datasources":` with this object, so the line reads `"datasources": { ... }`:

```json
{
  "ds-kpi-orders": {
    "type": "sql",
    "columns": [
      {
        "name": "ORDERS",
        "type": "NUMBER"
      }
    ],
    "sql": "SELECT COUNT(*) AS ORDERS\nFROM LEARN_SNOWFLAKE.DBT_PROD.ORDERS"
  },
  "ds-orders-by-month": {
    "type": "sql",
    "columns": [
      {
        "name": "ORDER_MONTH",
        "type": "DATE"
      },
      {
        "name": "ORDERS",
        "type": "NUMBER"
      }
    ],
    "sql": "SELECT DATE_TRUNC('month', ORDER_DATE) AS ORDER_MONTH, COUNT(*) AS ORDERS\nFROM LEARN_SNOWFLAKE.DBT_PROD.ORDERS\nGROUP BY ORDER_MONTH\nORDER BY ORDER_MONTH"
  },
  "ds-orders-by-status": {
    "type": "sql",
    "columns": [
      {
        "name": "STATUS",
        "type": "VARCHAR"
      },
      {
        "name": "ORDERS",
        "type": "NUMBER"
      },
      {
        "name": "CUSTOMERS",
        "type": "NUMBER"
      }
    ],
    "sql": "SELECT o.STATUS, COUNT(*) AS ORDERS, COUNT(DISTINCT c.CUSTOMER_ID) AS CUSTOMERS\nFROM LEARN_SNOWFLAKE.DBT_PROD.ORDERS o\nJOIN LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS c ON c.CUSTOMER_ID = o.CUSTOMER_ID\nGROUP BY o.STATUS\nORDER BY ORDERS DESC"
  }
}
```

Press `v`. If a datasource fails, its test shows the Snowflake error: a wrong column name usually reads `invalid identifier`. If every datasource fails with `does not exist or not authorized`, run dbt for `DBT_PROD` first (Stage 7: `EXECUTE DBT PROJECT` or the scheduled task), then verify again.

If the workspace already has a live version, an earlier run stopped between `ADD LIVE VERSION` and `COMMIT`. Run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` (or `ABORT;`), then verify again.
