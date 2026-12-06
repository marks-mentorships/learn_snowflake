## Hint 1

An incremental model has two jobs in one file. On the first run, when the table does not exist, dbt builds it from the whole `select`. On every later run, dbt runs the `select` with the `is_incremental()` block switched on, and merges those rows into the table.

`unique_key` tells the merge how to match: a row whose `order_id` is already in the table updates it, any other row is inserted. That is why the second run adds no duplicates.

## Hint 2

The shape of the file:

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='...'
) }}

select
    order_id,
    ...
from {{ ref('stg_orders') }}

{% if is_incremental() %}
where order_date >= (select max(order_date) from {{ this }})
{% endif %}
```

`>=` and not `>`: orders that land later on the latest day already loaded are picked up too. The merge updates the ones that are already there.

## Hint 3

The full file:

```sql
{{ config(
    materialized='incremental',
    incremental_strategy='merge',
    unique_key='order_id'
) }}

select
    order_id,
    customer_id,
    order_date,
    status
from {{ ref('stg_orders') }}

{% if is_incremental() %}
where order_date >= (select max(order_date) from {{ this }})
{% endif %}
```

The checker runs `dbt build --select orders` twice. The first run adds `--full-refresh`, so dbt rebuilds `DBT_DEV.ORDERS` from the whole `select`, whatever an earlier attempt or the scaffold's view left behind. The second run finds the table, builds a temporary view of the new rows, and runs `merge into ... using ... on ... order_id`. The table still has 99 rows, and query history has the `MERGE` by `LEARN_DBT`.

If the count is 100 or more, the `unique_key` line is missing: without it dbt-snowflake runs `insert into` instead of `merge`, so the latest day was added again. If there is no `MERGE`, the second run rebuilt the table: check that `materialized='incremental'` is spelled right. To start over from an empty table, run `dbt build --select orders --full-refresh` with the command the checker prints.
