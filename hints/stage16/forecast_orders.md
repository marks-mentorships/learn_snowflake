## Hint 1

Three statements after the `USE` lines, in this order:

1. `CREATE OR REPLACE VIEW` for `DAILY_ORDER_TOTALS`: one row per `O_ORDERDATE`, with `TS` (the date as `TIMESTAMP_NTZ`) and `TOTAL` (the sum of `O_TOTALPRICE`).
2. `CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS` for `ORDERS_FORECAST`, trained on the view.
3. `CREATE OR REPLACE TABLE` for `ORDERS_FORECAST_RESULT`, filled from the model's `FORECAST` method for 14 periods.

The model is an object in the schema. Training happens in the `CREATE`, on `LEARN_WH`. After that the model never changes: you only ask it for forecasts.

## Hint 2

The view groups the sample orders by date:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS AS
  SELECT O_ORDERDATE::TIMESTAMP_NTZ AS TS, SUM(O_TOTALPRICE) AS TOTAL
  FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
  GROUP BY O_ORDERDATE;
```

The model takes the view with `TABLE(...)` and the two column names as text:

```sql
CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST(
  INPUT_DATA => TABLE(...),
  TIMESTAMP_COLNAME => 'TS',
  TARGET_COLNAME => 'TOTAL');
```

To read a forecast, select from the model's method: `SELECT * FROM TABLE(<model>!FORECAST(FORECASTING_PERIODS => 14))`. Put that after `AS` in a `CREATE OR REPLACE TABLE`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS AS
  SELECT O_ORDERDATE::TIMESTAMP_NTZ AS TS, SUM(O_TOTALPRICE) AS TOTAL
  FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
  GROUP BY O_ORDERDATE;

CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST(
  INPUT_DATA => TABLE(LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS),
  TIMESTAMP_COLNAME => 'TS',
  TARGET_COLNAME => 'TOTAL');

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST_RESULT AS
  SELECT * FROM TABLE(LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST!FORECAST(FORECASTING_PERIODS => 14));
```

To see the model and the forecast:

```
SHOW SNOWFLAKE.ML.FORECAST LIKE 'ORDERS_FORECAST' IN SCHEMA LEARN_SNOWFLAKE.WORK;
SELECT * FROM LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST_RESULT ORDER BY TS;
```

The forecast has 14 rows, one for each day after the last order date in the data, with `FORECAST`, `LOWER_BOUND` and `UPPER_BOUND` columns.

If Snowflake says the timestamp column has the wrong type, check the `::TIMESTAMP_NTZ` cast in the view. If it complains about missing days or too few rows, the model needs at least 12 rows per series, ideally evenly spaced; read the full error. If you changed the view after the model was trained, drop the model with `DROP SNOWFLAKE.ML.FORECAST LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST` and run the file again, because `IF NOT EXISTS` keeps the old one. If the check says the model is not found, wait a moment and press v again.
