# Snowflake materializations in dbt

A dbt model is a `SELECT`. The **materialization** decides what dbt builds from it: a view, a table, a dynamic table, or a table that dbt updates in place. On Snowflake each choice comes with settings that map straight onto the Snowflake features from earlier stages: transient tables and Time Travel from Stage 5, warehouses from Stage 1, dynamic tables from Stage 6.

## Tables are transient by default

On Snowflake, dbt-snowflake creates every table model as a **transient** table unless you say otherwise:

```sql
create or replace transient table LEARN_SNOWFLAKE.DBT_DEV.customer_orders as (...)
```

Stage 5 covered the trade-off. A transient table has no Fail-safe and at most one day of Time Travel, so it costs less storage. That suits most dbt models: dbt can rebuild them from the source at any time, so seven days of Fail-safe on each rebuild is storage you pay for and never use.

Some tables are worth protecting: a table people query directly, or one that is expensive to rebuild. Set `transient=false` to make a permanent table:

```sql
{{ config(materialized='table', transient=false) }}
```

dbt then runs `create or replace table ...`, and the table gets the full retention and Fail-safe of a permanent table. `SHOW TABLES` shows `kind` as `TABLE` instead of `TRANSIENT`. You can set it for a whole folder in `dbt_project.yml` with `+transient: false`.

## A warehouse per model

The profile names one warehouse, `LEARN_WH`. A model can ask for another:

```sql
{{ config(materialized='table', transient=false, snowflake_warehouse='LEARN_WH_LOAD') }}
```

Before it builds the model, dbt runs `use warehouse LEARN_WH_LOAD`. After it, dbt switches back. Query history records the warehouse each statement ran on, so the `CREATE` for this model shows `LEARN_WH_LOAD`. The checker reads exactly that from `QUERY_HISTORY_BY_USER(USER_NAME => 'LEARN_DBT')`.

Use it for the few heavy models that need a bigger warehouse, and keep the small default for everything else. Stage 1's rule still holds: a bigger warehouse costs more per second, so it pays off only when it finishes in proportionally less time. The role needs `USAGE` on every warehouse a model names.

The exercise builds `customer_orders`, one row per customer:

```sql
select
    c.customer_id,
    c.first_name,
    c.last_name,
    min(o.order_date)  as first_order_date,
    max(o.order_date)  as most_recent_order_date,
    count(o.order_id)  as number_of_orders
from {{ ref('stg_customers') }} c
left join {{ ref('stg_orders') }} o
    on o.customer_id = c.customer_id
group by c.customer_id, c.first_name, c.last_name
```

All 100 customers, including the 38 with no orders.

## Dynamic tables

`materialized='dynamic_table'` makes dbt write the Stage 6 `CREATE DYNAMIC TABLE` around your `SELECT`:

```sql
{{ config(
    materialized='dynamic_table',
    target_lag='1 hour',
    snowflake_warehouse='LEARN_WH',
    post_hook='alter dynamic table {{ this }} suspend'
) }}

select
    customer_id,
    count(*) as order_count
from {{ ref('stg_orders') }}
group by customer_id
```

- `target_lag` becomes `TARGET_LAG`, the freshness goal.
- `snowflake_warehouse` becomes the dynamic table's `WAREHOUSE`, which runs every refresh. For this materialization it is required.
- `refresh_mode` (`AUTO`, `FULL`, `INCREMENTAL`) and `initialize` (`ON_CREATE`, `ON_SCHEDULE`) map to the Snowflake options of the same names. The defaults are fine here.

The result is the Stage 6 table again, 62 rows, now built from `stg_orders` and named `CUSTOMER_ORDER_COUNTS_DT` in `DBT_DEV`.

On later runs dbt compares the config with the live table. If nothing changed, it leaves the table alone. If `target_lag` or the warehouse changed, it runs `ALTER DYNAMIC TABLE`. dbt-snowflake does not compare the query: if you change the `SELECT`, a plain `dbt build` keeps the old definition, and only `dbt build --full-refresh` replaces the table with the new one. The exercise's check runs with `--full-refresh` for that reason.

### Keeping it suspended

Every Stage 6 dynamic table ended with `ALTER DYNAMIC TABLE ... SUSPEND`, so it never wakes the warehouse on its own. dbt has no setting for "build it suspended", so the model does it with a **post-hook**, SQL that dbt runs right after it builds the model. `{{ this }}` is the model's own table.

This does not get in the way of the next run. dbt decides what to do from the table's config (lag, warehouse, refresh mode), not from whether it is running. An unchanged table is left as it is, and the hook suspends it again. With `--full-refresh`, dbt replaces the table, which starts it running, and the hook suspends the new one. A suspended dynamic table still answers queries with the rows from its last refresh.

The upstream view matters too. Every `dbt build` of the staging models replaces `stg_orders`, and the suspended dynamic table built on the old view does not follow it: run the dynamic table with `--full-refresh` after rebuilding staging so it picks up the new upstream.

dbt-snowflake also offers `scheduler='DISABLE'` with no `target_lag`: Snowflake never refreshes the table on a schedule, and dbt refreshes it on each run. That fits a dynamic table that dbt alone keeps fresh. The course uses `target_lag` with a suspend so the model matches Stage 6.

## Incremental models and merge

A table model is rebuilt from scratch on every run. For a large table that only gains a few rows a day, that is wasted work. An **incremental** model builds the table once, then on each later run selects only the new rows and merges them in:

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='order_id'
) }}

select order_id, customer_id, order_date, status
from {{ ref('stg_orders') }}

{% if is_incremental() %}
where order_date >= (select max(order_date) from {{ this }})
{% endif %}
```

- **First run.** The table does not exist, so `is_incremental()` is false and dbt creates the table from the whole `SELECT`.
- **Later runs.** `is_incremental()` is true, so the `where` keeps only orders on or after the latest date already loaded. dbt saves those rows as a temporary view, then runs:

```sql
merge into LEARN_SNOWFLAKE.DBT_DEV.orders as DBT_INTERNAL_DEST
using LEARN_SNOWFLAKE.DBT_DEV.orders__dbt_tmp as DBT_INTERNAL_SOURCE
on (DBT_INTERNAL_SOURCE.order_id = DBT_INTERNAL_DEST.order_id)
when matched then update set ...
when not matched then insert ...
```

`merge` is the default strategy on Snowflake. `unique_key` is what makes it safe to select overlapping rows: a row whose key is already in the table updates it, any other row is inserted. Without a `unique_key` there is nothing to match on, and dbt-snowflake runs a plain `insert into` instead of a `merge`, so the latest day would be added again on each run. The key must be unique in the new rows, or Snowflake stops with a nondeterministic merge error.

`dbt build --full-refresh` ignores the table and rebuilds it from the whole `SELECT`, which is how you recover after changing the model's logic.

The exercise's check runs `dbt build --select orders` twice: the first with `--full-refresh`, so the table is rebuilt from scratch whatever an earlier attempt left, the second without it, so it must merge. `ORDERS` still has 99 rows, and query history has a `merge into ... dbt_dev.orders` by `LEARN_DBT`.

## Which materialization

| | View | Table | Dynamic table | Incremental |
|---|---|---|---|---|
| Built by | dbt, instantly | dbt, from scratch each run | dbt once, then Snowflake on a lag | dbt, new rows each run |
| Storage | none | full | full | full |
| Fresh | always | as of the last run | within the target lag | as of the last run |
| Good for | staging, light logic | marts people query | marts that must stay fresh without a scheduler | large tables that grow |

![The staging models become views, customer_orders a permanent table built on LEARN_WH_LOAD with 100 rows, customer_order_counts_dt a suspended dynamic table with 62 rows, and orders an incremental table that dbt merges into with 99 rows.](../../images/stage7/dbt_materializations/materializations.png)

## Common pitfalls

- **Expecting Time Travel on a dbt table.** Transient tables keep at most one day. Use `transient=false` where it matters.
- **A `snowflake_warehouse` the role cannot use.** dbt fails at `use warehouse`. Grant `USAGE` first.
- **A dynamic table left running.** Each refresh can resume the warehouse. Suspend it, here with a post-hook.
- **Changing a dynamic table's query without `--full-refresh`.** dbt compares only the config, so the old query stays.
- **An incremental model without `unique_key`.** dbt inserts instead of merging, and overlapping rows are added again.
- **Changing an incremental model's logic.** Old rows keep the old logic until you run with `--full-refresh`.

## Walkthrough

1. Open `exercises/stage7/learn_dbt/models/marts/customer_orders.sql`. Make it a permanent table on `LEARN_WH_LOAD`. Press `v`.
2. Run `SHOW TABLES IN SCHEMA LEARN_SNOWFLAKE.DBT_DEV;` and read `kind` and `retention_time`.
3. Open `customer_order_counts_dt.sql`. Make it a dynamic table with the suspend hook. Press `v`, then run `SHOW DYNAMIC TABLES IN SCHEMA LEARN_SNOWFLAKE.DBT_DEV;`.
4. Open `orders.sql`. Make it incremental with `merge` and `unique_key`. Press `v`.
5. In Snowsight, open Monitoring, then Query history, filter on user `LEARN_DBT` and find the `MERGE`.

## Further reading

- Snowflake configurations in dbt (transient, `snowflake_warehouse`, dynamic tables, merge): https://docs.getdbt.com/reference/resource-configs/snowflake-configs
- Incremental models: https://docs.getdbt.com/docs/build/incremental-models
- Hooks: https://docs.getdbt.com/reference/resource-configs/pre-hook-post-hook
- `QUERY_HISTORY_BY_USER`: https://docs.snowflake.com/en/sql-reference/functions/query_history
- Suspending dynamic tables: https://docs.snowflake.com/en/user-guide/dynamic-tables/manage
