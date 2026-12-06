## Hint 1

The same table as "Create a dynamic table" in Stage 6, written as a dbt model. You write only the `select`. dbt writes the `CREATE DYNAMIC TABLE ... TARGET_LAG ... WAREHOUSE ... AS` around it from the config.

dbt has no setting that leaves a dynamic table suspended, so the model suspends it itself with a `post_hook`: SQL that dbt runs right after it builds the model.

## Hint 2

The shape of the file:

```sql
{{ config(
    materialized='dynamic_table',
    target_lag='...',
    snowflake_warehouse='...',
    post_hook='alter dynamic table {{ this }} suspend'
) }}

select
    customer_id,
    count(*) as order_count
from {{ ref('stg_orders') }}
group by ...
```

`{{ this }}` inside the hook is the model's own table, `LEARN_SNOWFLAKE.DBT_DEV.customer_order_counts_dt`. dbt fills it in when it runs the hook.

## Hint 3

The full file:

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

The table has 62 rows, one per customer who placed an order. The first refresh runs inside the `CREATE`, so the rows are there before the hook suspends it. `SHOW DYNAMIC TABLES IN SCHEMA LEARN_SNOWFLAKE.DBT_DEV` shows `scheduling_state` `SUSPENDED`.

The checker runs `dbt build --select customer_order_counts_dt --full-refresh`. dbt-snowflake compares only the config (lag, warehouse, refresh mode) with the live dynamic table, never the query, so without `--full-refresh` a changed `select` would keep the old definition. With it, dbt replaces the table, which starts it running, and the hook suspends the new one. Running it again is safe.

If dbt fails with `Change tracking is not enabled`, run "Create the dbt role and service user" again: its last block turns on change tracking on the `RAW` tables, which only their owner can do. If dbt fails with `is not a valid group by expression`, the `group by customer_id` is missing. If `scheduling_state` is `RUNNING`, the `post_hook` is missing: add it and run again, or run `ALTER DYNAMIC TABLE LEARN_SNOWFLAKE.DBT_DEV.CUSTOMER_ORDER_COUNTS_DT SUSPEND;` yourself.
