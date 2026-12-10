# ML functions: Forecast and Anomaly Detection

An **ML function** is machine learning you run from SQL. You give it a table, it trains a model on it, and you ask the model questions with a `SELECT`. You write no Python and manage no model files. This lesson covers the two time-series functions, Forecast and Anomaly Detection. The next lessons cover the Model Registry, Experiments, Classification, Top Insights and the Feature Store.

In Snowsight the page for these functions is **Machine learning > Functions**. The course uses SQL, so you can see exactly what each step does.

## Cost and cards

ML functions run on your warehouse. The docs say training runs on the warehouse that runs the call, so you pay its credits while the model trains. The trained model is stored in your schema, and the docs say unused models add storage cost, so you delete the ones you no longer need. The data here is small: about 2,400 daily rows. A 100,000-row series takes about 400 seconds on an `XSMALL` warehouse with evaluation off, so for this course `LEARN_WH` is enough. For large data the docs recommend a Snowpark-optimized warehouse.

About trial accounts: the docs do not list a card requirement for ML functions, the Registry or Experiments. They say Snowflake ML features are not AI features, and the trial page says AI features are disabled until you add a card. The docs do not state this for trials in so many words, so if a statement in this stage fails with a message about a card or about features being disabled, read the message in full and press v again after you have fixed what it names.

## The data

Both exercises use one series, the daily total of `O_TOTALPRICE` in the sample table `SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS`. The sample dates run from 1992-01-01 to 1998-08-02. One row per day, two columns:

```sql
CREATE OR REPLACE VIEW LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS AS
  SELECT O_ORDERDATE::TIMESTAMP_NTZ AS TS, SUM(O_TOTALPRICE) AS TOTAL
  FROM SNOWFLAKE_SAMPLE_DATA.TPCH_SF1.ORDERS
  GROUP BY O_ORDERDATE;
```

Two rules from the docs shape that view. The timestamp column must be `TIMESTAMP_NTZ`, which is why the date is cast. The target must be numeric. A series needs at least 12 rows.

## Forecast

```sql
CREATE SNOWFLAKE.ML.FORECAST IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST(
  INPUT_DATA => TABLE(LEARN_SNOWFLAKE.WORK.DAILY_ORDER_TOTALS),
  TIMESTAMP_COLNAME => 'TS',
  TARGET_COLNAME => 'TOTAL');
```

This trains a model and stores it as an object, `ORDERS_FORECAST`, in the schema. The model is called a forecast instance. Training happens in this statement and takes a minute or two here.

You ask the model for a forecast with its `FORECAST` method:

```sql
SELECT * FROM TABLE(LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST!FORECAST(FORECASTING_PERIODS => 14));
```

| Column | Meaning |
|---|---|
| `SERIES` | The series name, for data that holds several series. |
| `TS` | The forecast timestamp, one per period. |
| `FORECAST` | The predicted value. |
| `LOWER_BOUND`, `UPPER_BOUND` | The prediction interval. The default interval is 0.95. |

The exercise saves the result with `CREATE OR REPLACE TABLE ... AS SELECT * FROM TABLE(...)`, so the forecast stays after the model is gone.

Models are **immutable**: you cannot add data to one. To change the training data, drop the model and train a new one. That is why the exercise uses `IF NOT EXISTS`: a re-run keeps the model it has, and does not pay to train again.

```sql
SHOW SNOWFLAKE.ML.FORECAST LIKE 'ORDERS_FORECAST' IN SCHEMA LEARN_SNOWFLAKE.WORK;
DROP SNOWFLAKE.ML.FORECAST LEARN_SNOWFLAKE.WORK.ORDERS_FORECAST;
```

`SHOW` has the columns `created_on`, `name`, `database_name`, `schema_name`, `current_version`, `comment` and `owner`. The check in the exercise uses it.

A forecast of daily order totals from a sample table is a demo: the sample data has no real business behind it. The shape of the work is what carries over to your own tables.

![a view of daily TPCH order totals trains the forecast model ORDERS_FORECAST on LEARN_WH, and calling its FORECAST method for 14 periods gives the 14 rows saved in ORDERS_FORECAST_RESULT.](../../images/stage16/ml_functions/forecast_flow.png)

## Anomaly Detection

Forecast asks what comes next. Anomaly Detection asks which days in a stretch of data are not what the model expected.

```sql
CREATE OR REPLACE SNOWFLAKE.ML.ANOMALY_DETECTION LEARN_SNOWFLAKE.WORK.ORDERS_ANOMALY(
  INPUT_DATA => TABLE(LEARN_SNOWFLAKE.WORK.ORDER_TOTALS_TRAIN),
  TIMESTAMP_COLNAME => 'TS',
  TARGET_COLNAME => 'TOTAL',
  LABEL_COLNAME => '');
```

`LABEL_COLNAME` is required. It names a Boolean column that marks days you already know were anomalies. With no such column you pass an empty string, and the model trains without labels.

```sql
SELECT * FROM TABLE(LEARN_SNOWFLAKE.WORK.ORDERS_ANOMALY!DETECT_ANOMALIES(
  INPUT_DATA => TABLE(LEARN_SNOWFLAKE.WORK.ORDER_TOTALS_TEST),
  TIMESTAMP_COLNAME => 'TS',
  TARGET_COLNAME => 'TOTAL'));
```

You train on one set of days and detect on another, and the docs require the detection timestamps to come after the training timestamps. That is why the exercise makes two views: the days before 1998-01-01 to train on, and the days from 1998-01-01 on to judge.

| Column | Meaning |
|---|---|
| `TS`, `Y` | The day and its real value. |
| `FORECAST`, `LOWER_BOUND`, `UPPER_BOUND` | What the model expected for the day, and the range around it. |
| `IS_ANOMALY` | Whether the model flags the day as an anomaly. |
| `PERCENTILE`, `DISTANCE` | Further measures of how far the value is from what the model expected. |

The create page for Anomaly Detection documents `OR REPLACE` and does not mention `IF NOT EXISTS`, so the exercise retrains on every run. On 2,200 rows that costs little. The catch-up file checks with `SHOW` first, so it trains only once.

![the daily totals are split at 1998-01-01, the days before train ORDERS_ANOMALY with no labels, DETECT_ANOMALIES judges the later days, and the result table ORDER_ANOMALIES has an IS_ANOMALY column.](../../images/stage16/ml_functions/anomaly_split.png)

## Privileges

The course runs as `ACCOUNTADMIN`, which owns the `WORK` schema, so it needs no extra grant. A role of your own needs, from the docs:

```sql
GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE <role>;
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
GRANT CREATE SNOWFLAKE.ML.FORECAST ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
GRANT CREATE SNOWFLAKE.ML.ANOMALY_DETECTION ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE <role>;
```

It also needs `USAGE` on the warehouse and `SELECT` on the table it trains on. To call a model that someone else owns, a role needs `USAGE` on the model. These statements are examples to read: the course adds no grants.

## Common mistakes

- **Forgetting the cast.** A `DATE` column is not accepted as the timestamp. Cast it to `TIMESTAMP_NTZ`.
- **Expecting IF NOT EXISTS to pick up new data.** A forecast model is immutable. Drop it and train again.
- **Testing on days that overlap the training days.** The test timestamps must come after the training timestamps.
- **Forgetting `LABEL_COLNAME`.** It is required. Use an empty string when you have no labels.
- **Leaving unused models around.** They cost storage. Drop what you no longer need.

## Further reading

- Forecasting: https://docs.snowflake.com/en/user-guide/ml-functions/forecasting
- Anomaly detection: https://docs.snowflake.com/en/user-guide/ml-functions/anomaly-detection
- CREATE SNOWFLAKE.ML.FORECAST: https://docs.snowflake.com/en/sql-reference/classes/forecast/commands/create-forecast
- SHOW SNOWFLAKE.ML.FORECAST: https://docs.snowflake.com/en/sql-reference/classes/forecast/commands/show-forecast
- CREATE SNOWFLAKE.ML.ANOMALY_DETECTION: https://docs.snowflake.com/en/sql-reference/classes/anomaly-detection/commands/create-anomaly-detection
- SHOW SNOWFLAKE.ML.ANOMALY_DETECTION: https://docs.snowflake.com/en/sql-reference/classes/anomaly-detection/commands/show-anomaly-detection
- Opting out of AI features (ML features are not AI features): https://docs.snowflake.com/en/user-guide/snowflake-cortex/opting-out
- Trial accounts: https://docs.snowflake.com/en/user-guide/admin-trial-account
