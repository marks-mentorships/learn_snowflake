-- Exercise: a dynamic table built by dbt
--
-- Goal: the Stage 6 dynamic table again, this time as a dbt model: one row per
-- customer who placed an order, with their number of orders.
--
-- Task:
--   1. Replace the config with materialized='dynamic_table',
--      target_lag='1 hour', snowflake_warehouse='LEARN_WH' and a post_hook
--      that runs ALTER DYNAMIC TABLE ... SUSPEND on the model's own relation
--      (this), so it never refreshes on its own.
--   2. Select customer_id and count(*) as order_count from ref('stg_orders'),
--      grouped by customer_id.
--
-- Check it: press v in snowflake-learn. It runs
--   dbt build --select customer_order_counts_dt --full-refresh
-- and expects the dynamic table CUSTOMER_ORDER_COUNTS_DT in DBT_DEV with 62
-- rows and scheduling_state SUSPENDED.

-- TODO: replace this config and the select below
{{ config(materialized='view') }}

select 1 as todo
