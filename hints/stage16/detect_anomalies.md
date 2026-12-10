## Hint 1

Five statements after the `USE` lines, in this order:

1. `CREATE OR REPLACE VIEW` for `DAILY_ORDER_TOTALS`, as in the forecast exercise.
2. A view `ORDER_TOTALS_TRAIN` of the rows before 1998-01-01.
3. A view `ORDER_TOTALS_TEST` of the rows from 1998-01-01 on.
4. `CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION` for `ORDERS_ANOMALY`, trained on the training view.
5. `CREATE OR REPLACE TABLE` for `ORDER_ANOMALIES`, filled from the model's `DETECT_ANOMALIES` method on the test view.

The model learns what a normal day looks like from the training days. It then judges the test days. The test days must come after the training days, which is why you split by date and do not mix them.

## Hint 2

The two views filter the base view on `TS`:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.ORDER_TOTALS_TRAIN AS
  SELECT * FROM LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS WHERE TS < '1998-01-01'::TIMESTAMP_NTZ;
```

The model has four arguments, and the last one is empty text because you have no labeled anomalies:

```sql
CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION LEARN_SNOWFLAKE.WORK.ORDERS_ANOMALY(
  INPUT_DATA => TABLE(...),
  TIMESTAMP_COLNAME => 'TS',
  TARGET_COLNAME => 'TOTAL',
  LABEL_COLNAME => '');
```

To judge new rows, select from the method on the test view: `SELECT * FROM TABLE(<model>!DETECT_ANOMALIES(INPUT_DATA => TABLE(<test view>), TIMESTAMP_COLNAME => 'TS', TARGET_COLNAME => 'TOTAL'))`. Put it after `AS` in a `CREATE OR REPLACE TABLE`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS AS
  SELECT O_ORDERDATE::TIMESTAMP_NTZ AS TS, SUM(O_TOTALPRICE) AS TOTAL
  FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
  GROUP BY O_ORDERDATE;

CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.ORDER_TOTALS_TRAIN AS
  SELECT * FROM LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS WHERE TS < '1998-01-01'::TIMESTAMP_NTZ;

CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.ORDER_TOTALS_TEST AS
  SELECT * FROM LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS WHERE TS >= '1998-01-01'::TIMESTAMP_NTZ;

CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION LEARN_SNOWFLAKE.WORK.ORDERS_ANOMALY(
  INPUT_DATA => TABLE(LEARN_SNOWFLAKE.WORK.ORDER_TOTALS_TRAIN),
  TIMESTAMP_COLNAME => 'TS',
  TARGET_COLNAME => 'TOTAL',
  LABEL_COLNAME => '');

CREATE OR REPLACE TABLE LEARN_SNOWFLAKE.WORK.ORDER_ANOMALIES AS
  SELECT * FROM TABLE(LEARN_SNOWFLAKE.WORK.ORDERS_ANOMALY!DETECT_ANOMALIES(
    INPUT_DATA => TABLE(LEARN_SNOWFLAKE.WORK.ORDER_TOTALS_TEST),
    TIMESTAMP_COLNAME => 'TS',
    TARGET_COLNAME => 'TOTAL'));
```

To see the model and the flagged days:

```
SHOW SNOWFLAKE.ML.ANOMALY_DETECTION LIKE 'ORDERS_ANOMALY' IN SCHEMA LEARN_SNOWFLAKE.WORK;
SELECT TS, Y, FORECAST, LOWER_BOUND, UPPER_BOUND, IS_ANOMALY
FROM LEARN_SNOWFLAKE.WORK.ORDER_ANOMALIES
WHERE IS_ANOMALY ORDER BY TS;
```

The table has one row per test day (1998-01-01 to the last order date, about 200 rows) with the column `IS_ANOMALY`. How many days it flags is not part of the check: it depends on the model.

If Snowflake says the test timestamps are not after the training timestamps, the two views overlap: check that the training view uses `<` and the test view `>=` with the same date. If it says `LABEL_COLNAME` is required, you left the argument out: pass `LABEL_COLNAME => ''`. Running the file again trains the model again, which is expected.
