# Snowflake Dashboards

A dashboard shows a few numbers and charts that answer one question, and reads live from the tables. In Snowflake a dashboard is a single file with the extension `.dash`. You open it in Snowsight, in a **Workspace**, the same place as `COURSE_WS` from Stage 0. Snowflake Dashboards are a Preview Feature, available to all accounts, and you can build one by hand without Cortex Code.

This stage reads the Stage 7 dbt marts `LEARN_SNOWFLAKE.DBT_PROD.ORDERS` (99 rows) and `LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS` (100 rows). If `DBT_PROD` is empty, run `EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'build --target prod';` first, the way Stage 7 did.

## What a `.dash` file holds

A `.dash` file is JSON. The course file follows the example Snowflake Labs publishes with its dashboards guide, `revenue_pulse.dash`: `spec_version: 2`, `spec_revision: 5`, `version: 2`. Its top-level keys:

- **`tabs`**: a list of named views. Each tab has a `tab_id`, a `title` and a list of `tiles`.
- **Tiles**: one block on the page. A tile has a `tile_id`, a `type` (`text`, `chart` or `table`) and a `spec`. A `chart` tile's spec is a Vega-Lite chart; a `table` tile's spec lists columns. A chart or table tile names the datasources it reads in `datasources`; a text tile reads none.
- **`datasources`**: a map from an id to `{ "type": "sql", "columns": [...], "sql": "..." }`. The SQL runs live when the dashboard opens, and `columns` names and types what it returns. Several tiles can share one datasource.
- **`layout`**: for each tab, where every tile sits on a 12-column grid: `x`, `y`, `w` (width in columns) and `h`.
- **`filters`**: dashboard-level filters that viewers set. A datasource uses one with a `{{ filter('NAME') }}` placeholder in its SQL. The course file has none, so every query runs exactly as written.
- **`hierarchies`**: ordered levels, such as region, segment and account, that a viewer drills through.

Tabs, filters and hierarchies are in the format and in `revenue_pulse.dash`. This course uses one tab and no filters.

## The course dashboard

`exercises/stage11/orders.dash` has one tab, **Overview**, with four tiles:

| Tile | Type | Datasource |
|---|---|---|
| `header` | text | none |
| `kpi-orders` | chart, a scorecard | `ds-kpi-orders` |
| `orders-by-month` | chart, a line | `ds-orders-by-month` |
| `orders-by-status` | table | `ds-orders-by-status` |

The tabs, tiles, layout and chart specs are finished. The `datasources` object is empty (`"datasources": {}`), and you write its three entries: `ds-kpi-orders`, `ds-orders-by-month` and `ds-orders-by-status`, the ids the tiles list. Until you do, the check fails at the shape step and names the first tile and the datasource id it is missing. A datasource has this shape:

```json
"ds-kpi-orders": {
  "type": "sql",
  "columns": [{ "name": "ORDERS", "type": "NUMBER" }],
  "sql": "SELECT COUNT(*) AS ORDERS\nFROM LEARN_SNOWFLAKE.DBT_PROD.ORDERS"
}
```

The SQL is one JSON string, so a line break is `\n` and a double quote inside it needs a backslash. The column names must match the names the tile specs read:

- `ds-kpi-orders`: one number, `ORDERS`, the count of rows in `DBT_PROD.ORDERS`. It is 99.
- `ds-orders-by-month`: `ORDER_MONTH`, from `DATE_TRUNC('month', ORDER_DATE)`, and `ORDERS`, the count. The four months of 2018 hold 29, 27, 35 and 8 orders.
- `ds-orders-by-status`: `STATUS`, `ORDERS` and `CUSTOMERS`, the number of distinct customers from `DBT_PROD.CUSTOMER_ORDERS`, joined to `ORDERS` on `CUSTOMER_ID`. `completed` has 67 orders from 48 customers, `shipped` and `placed` have 13 from 13 each, `returned` 4 from 4 and `return_pending` 2 from 2.

![the three chart and table tiles of orders.dash name datasources by id, the "datasources" object is empty in the exercise file and you write its three SQL entries, which read DBT_PROD.ORDERS (99 rows) and DBT_PROD.CUSTOMER_ORDERS (100 rows).](../../images/stage11/snowflake_dashboards/orders_dash.png)

A trailing comma after the last entry makes the file invalid JSON. The check then names the line and column where it stopped reading.

## Building one: by hand or with Cortex Code

You can write the JSON in the workspace editor, as this exercise does. Snowsight's tile editor does the same without typing JSON: in **Workspaces**, choose **Create > Dashboard**, add a tile, write its SQL, pick a chart type. Cortex Code builds a dashboard from a sentence: use the `/dashboard` skill, describe what you want, and it writes the `.dash` file and each tile's SQL. Read what it writes, as you read any SQL. Chart actions, which let a click on one tile filter another, can be added only with Cortex Code today. The course file needs neither tool.

## Pushing the file to the workspace

`push_dash.sql` ships finished. It is the Stage 10 notebook push with a different file and folder:

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage11/orders.dash 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/dashboards/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
```

The check runs this file, then downloads `dashboards/orders.dash` from the workspace with `GET` and runs each datasource's SQL with `LIMIT 1`. It tests three things in order: the file is valid JSON, every tile names a datasource that exists, and every datasource returns a row. A datasource that fails does not stop the others: each is reported on its own.

## Creating and sharing an artifact (manual, not graded)

A `.dash` file is a source file. Viewers open an **artifact**, a read-only published copy:

1. In **Workspaces > Workspaces**, open `COURSE_WS`, then `dashboards/orders.dash`. The data comes from the marts, so check that each tile shows a number or a chart.
2. Select **Publish artifact**, then **Create**.
3. To let others see it, select **Share** and add a role or user as **Can view**. By default only the owner has access. Sharing needs the privilege `MANAGE ACCESS ON DASHBOARD ARTIFACTS`.

Dashboards run with **caller's rights**: each viewer's tile queries run with that viewer's own privileges. A role that cannot read `DBT_PROD` sees an error in the tile, not the owner's data. The link grants nothing: a viewer signs in to the same account and needs a grant. Each tile runs live on the viewer's warehouse, with no shared cache between viewers, so a busy dashboard uses warehouse credits for every viewer. The course role `LEARN_READER` has no grants on `DBT_PROD`, and this stage adds none.

Deleting, renaming or moving the source `.dash` file can break the artifact's link.

![orders.dash is the source file in COURSE_WS; Publish artifact makes a read-only copy, and each viewer's tiles run with the viewer's own privileges, so a role with no grant on DBT_PROD sees an error in the tile.](../../images/stage11/snowflake_dashboards/dashboard_artifact.png)

## Artifacts in Workspaces

In the Snowsight menu, published dashboards, charts and reports are under **Workspaces > Artifacts** (marked `PREVIEW`; the docs call this group Projects). An artifact has a type: `DASHBOARD`, `CHART`, `REPORT`, `FILE` or `THREAD`. Artifacts have SQL commands:

```sql
SHOW ARTIFACTS;

DESCRIBE ARTIFACT "<uuid>";
```

The `id` column of `SHOW ARTIFACTS` is a UUID. Grants name the artifact by that UUID, not by its title:

```sql
GRANT READ, WRITE ON ARTIFACT "<uuid>" TO ROLE <role>;
REVOKE READ ON ARTIFACT "<uuid>" FROM ROLE <role>;
```

There is no `SHOW GRANTS ON ARTIFACT`. Read the recorded grants with a function:

```sql
SELECT SYSTEM$SHOW_ARTIFACT_GRANTS('<uuid>');
```

Sharing a dashboard through the **Share** button needs the account privilege `MANAGE ACCESS ON DASHBOARD ARTIFACTS`. Where Snowflake has switched on the new sharing behavior, it is granted to `PUBLIC` by default, and an administrator can revoke it and grant it to chosen roles. Sharing an artifact does not give anyone access to the tables behind it. These commands are read-along: the course publishes no artifact in a graded step, and the docs say admin SQL for artifacts is still rolling out, so a command may be missing in your account. `SHOW ARTIFACTS` can also leave out artifacts that a non-admin role cannot discover.

Legacy Dashboards are deprecated. Snowflake stopped creating them on 2026-04-20 and began to remove them on 2026-06-22. A `.dash` file is the replacement.

## Common mistakes

- **A trailing comma.** `]` or `}` right after a comma is not JSON. The check names the line.
- **A datasource id that does not match.** The tile says `ds-orders-by-month` and the map says `ds-orders-by-months`: the check names the tile and the missing id.
- **Column names that do not match the spec.** The query returns `MONTH` and the line chart reads `ORDER_MONTH`: the check passes, because it runs the SQL only, and the tile draws nothing. Open the dashboard in Snowsight to see it.
- **Running dbt for `DEV` only.** The datasources read `DBT_PROD`, and `DBT_DEV` is not the same schema.
- **A run that stopped between `ADD LIVE VERSION` and `COMMIT`.** The next `ADD` fails. Run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` (or `ABORT;`) once.

## Walkthrough

1. Open `exercises/stage11/orders.dash`. Write the three entries of `datasources`: the file has none, and the tiles already name the ids they read.
2. Press `v`. The check runs `push_dash.sql`, finds `dashboards/orders.dash` in the workspace and runs the three queries.
3. Optional, ungraded: open the file in Snowsight, publish it and open the artifact.

## Further reading

- Snowflake Dashboards: https://docs.snowflake.com/en/user-guide/snowflake-dashboards
- Create and share a dashboard or HTML report: https://docs.snowflake.com/en/user-guide/snowflake-artifacts-create-share
- Getting Started with Snowflake Dashboards (with `revenue_pulse.dash`): https://github.com/Snowflake-Labs/getting-started-with-snowflake-dashboards
- Snowflake Artifacts: https://docs.snowflake.com/en/user-guide/snowflake-artifacts
- Deprecation of Legacy Worksheets and Dashboards (BCR-2260): https://docs.snowflake.com/en/release-notes/bcr-bundles/un-bundled/bcr-2260
- Work with files in a workspace using SQL: https://docs.snowflake.com/en/user-guide/ui-snowsight/workspaces-sql
