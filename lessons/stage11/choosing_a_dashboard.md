# Dashboard, Streamlit app or BI tool

You now have the same orders data in two forms: a `.dash` file and a Streamlit app. A third option is a BI tool outside Snowflake: Tableau, Power BI, Looker, Metabase, Sigma. This lesson is about which to pick. There is no winner. The questions below decide.

## Side by side

| | Snowflake Dashboard | Streamlit in Snowflake | BI tool outside Snowflake |
|---|---|---|---|
| What you write | JSON, with SQL in each datasource; or tiles in Snowsight; or a sentence to Cortex Code | Python | clicks and drag, in the tool |
| Runs as | the viewer's role (caller's rights) | the owner's role (owner's rights) | the tool's connection user, or each viewer if the tool passes identity through |
| Interactivity | filters, tabs, hierarchies, drill-down, chart actions | anything Python can do: forms, buttons, writing back to a table | what the tool offers |
| Compute | the viewer's warehouse, per viewer | the app's query warehouse (or a compute pool) | a warehouse the tool connects to, plus the tool's own license |
| Where it lives | a file in a workspace, published as an artifact | a `STREAMLIT` object in a schema | the tool's server or cloud |
| On a trial | yes, all accounts | yes, on the warehouse runtime | yes, if the tool can connect |

![a dashboard runs as the viewer's role, a Streamlit app as its owner's role, and a BI tool as its connection user, yet all three should read the same 99 orders from DBT_PROD.ORDERS, with the number defined once in dbt.](../../images/stage11/choosing_a_dashboard/three_options.png)

## Pick a dashboard when

- The question is "how are we doing": a few numbers, a trend, a table.
- Each viewer should see only what their role may read. Caller's rights enforce that without extra code, and the masking and row access policies from Stage 8 apply.
- Anyone who writes SQL should be able to change it, and a file in a workspace, or in git, is the right place for it.

## Pick a Streamlit app when

- The page needs logic: a form that writes a row, a model score, a chart type no dashboard offers, or a multi-step flow.
- The same code should also run in tests or locally, since it is Python.
- You accept owner's rights: the app shows data through the owner's role, so what viewers see is what you code, not what their own role allows. Build it with a dedicated role.

## Pick an outside BI tool when

- Your company already runs one, with its own governance, scheduling, email delivery and a catalog of reports.
- Viewers are outside your Snowflake account. A dashboard artifact needs the viewer to sign in to the same account with a grant.
- The tool's modeling layer already holds the metric definitions.

A BI tool works well on top of the dbt marts. Whatever you pick, keep the logic that defines a number in one place. The three queries in `orders.dash` and the one in `streamlit_app.py` all count orders from `DBT_PROD.ORDERS`, so they agree. A fourth tool that counts raw rows from `RAW_ORDERS` would also say 99 today and drift tomorrow. Define it once in dbt, and read the mart everywhere.

## Cost

Each choice costs credits in a different place. A dashboard runs its queries on every viewer's warehouse each time it opens. A warehouse-runtime Streamlit app bills its code warehouse for the time it is active, about 15 minutes past a viewer's last activity, and the same warehouse runs its queries. A BI tool queries from its own connection, often with a cache that cuts repeat queries and with its own license on top. For the same orders question, all three read 99 rows from one table in milliseconds; the difference shows up with many viewers or large tables. Put a resource monitor on the warehouse any of them uses, as `LEARN_MONITOR` does for `LEARN_WH`.

## Common mistakes

- **Building a Streamlit app for a static report.** A dashboard needs no Python and respects each viewer's privileges.
- **Treating owner's rights as a detail.** An app owned by `ACCOUNTADMIN` can show anything `ACCOUNTADMIN` can read to anyone with `USAGE`.
- **Defining a metric in three places.** Count it once, in a dbt model.
- **Leaving an app open.** Its code warehouse, `LEARN_WH` for `ORDERS_APP`, stays active until the connection expires, about 15 minutes after the last activity, instead of suspending after 60 seconds.

## Further reading

- Snowflake Dashboards: https://docs.snowflake.com/en/user-guide/snowflake-dashboards
- Owner's rights in Streamlit in Snowflake: https://docs.snowflake.com/en/developer-guide/streamlit/owners-rights
- Create and share a dashboard or HTML report: https://docs.snowflake.com/en/user-guide/snowflake-artifacts-create-share
