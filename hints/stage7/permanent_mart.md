## Hint 1

Two changes in one file: the `config` at the top and the `select` below it.

dbt makes every Snowflake table transient unless told otherwise. A transient table has at most one day of Time Travel and no Fail-safe. `transient=false` makes a permanent table. `snowflake_warehouse` makes dbt run `USE WAREHOUSE` before this model and switch back after it.

## Hint 2

The shape of the file:

```sql
{{ config(
    materialized='table',
    transient=...,
    snowflake_warehouse='...'
) }}

select
    c.customer_id,
    ...
    min(o.order_date)  as first_order_date,
    ...
from {{ ref('stg_customers') }} c
left join {{ ref('stg_orders') }} o
    on o.customer_id = c.customer_id
group by ...
```

A `left join` keeps the 38 customers with no orders, so the table has all 100 customers.

## Hint 3

The full file:

```sql
{{ config(
    materialized='table',
    transient=false,
    snowflake_warehouse='LEARN_WH_LOAD'
) }}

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

`count(o.order_id)` gives 0 for a customer with no orders, where `count(*)` would give 1.

The checker reads `kind` from `SHOW TABLES LIKE 'CUSTOMER_ORDERS' IN SCHEMA LEARN_SNOWFLAKE.DBT_DEV`: `TABLE` for permanent, `TRANSIENT` if `transient=false` is missing. It then looks in `QUERY_HISTORY_BY_USER` for the latest `create or replace table ... customer_orders` that `LEARN_DBT` ran, and reads its `WAREHOUSE_NAME`. If it says `LEARN_WH`, the `snowflake_warehouse` line is missing or misspelled. If dbt fails with `No active warehouse` or `not authorized` on `LEARN_WH_LOAD`, run "Create the dbt role and service user" again.
