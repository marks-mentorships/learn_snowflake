-- Exercise: a permanent table on its own warehouse
--
-- Goal: one row per customer with their first order, latest order and number
-- of orders, built as a permanent (not transient) table on LEARN_WH_LOAD.
--
-- Task:
--   1. Replace the config with materialized='table', transient=false and
--      snowflake_warehouse='LEARN_WH_LOAD'.
--   2. Select from ref('stg_customers') left joined to ref('stg_orders') on
--      customer_id, grouped by customer:
--        customer_id, first_name, last_name,
--        first_order_date, most_recent_order_date, number_of_orders
--
-- Check it: press v in snowflake-learn. It runs
--   dbt build --select customer_orders
-- and expects CUSTOMER_ORDERS in DBT_DEV with kind TABLE, 100 rows, and its
-- CREATE run on LEARN_WH_LOAD.

-- TODO: replace this config and the select below
{{ config(materialized='view') }}

select 1 as todo
