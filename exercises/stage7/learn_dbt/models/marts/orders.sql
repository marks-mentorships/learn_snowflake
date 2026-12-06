-- Exercise: an incremental model with merge
--
-- Goal: an orders table that dbt updates in place with MERGE instead of
-- rebuilding it on every run.
--
-- Task:
--   1. Replace the config with materialized='incremental',
--      incremental_strategy='merge' and unique_key='order_id'.
--   2. Select order_id, customer_id, order_date and status from
--      ref('stg_orders').
--   3. In an is_incremental() block, keep only orders on or after the latest
--      order_date already in the table (this, the model's own relation).
--
-- Check it: press v in snowflake-learn. It runs
--   dbt build --select orders --full-refresh
--   dbt build --select orders
-- The first run rebuilds the table from the whole select, the second merges.
-- It expects 99 rows in DBT_DEV.ORDERS and a MERGE by LEARN_DBT in query history.

-- TODO: replace this config and the select below
{{ config(materialized='view') }}

select 1 as todo
