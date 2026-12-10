# Feature Store, Classification and Top Insights

> **Read along.** This lesson has no exercise and no check. The SQL and Python below are examples to read. Nothing here is run by the course.

Three more tools from the Machine learning menu. Classification and Top Insights are ML functions, like Forecast, and use the same pattern: create an instance, then call a method. The Feature Store is a different kind of tool: it keeps the inputs of models, not the models.

## Classification

Classification puts each row into a class, using what it learns from rows you have labeled. It handles two classes (binary) or more (multi-class).

```sql
CREATE OR REPLACE SNOWFLAKE.ML.CLASSIFICATION order_status_model(
  INPUT_DATA => SYSTEM$REFERENCE('VIEW', 'order_training_view'),
  TARGET_COLNAME => 'label'
);

SELECT order_status_model!PREDICT(INPUT_DATA => {*}) AS prediction
FROM new_orders;
```

The docs' rules: the label and the features are numeric, Boolean or string (timestamps must be `TIMESTAMP_NTZ`). The label needs more than one distinct value, and no more than 255 classes. The prediction input must use the same column names and types as the training data. Models are immutable, as with Forecast. A role needs `CREATE SNOWFLAKE.ML.CLASSIFICATION` on the schema. The course does not run it: the course tables have no labeled data worth training on.

## Top Insights

Top Insights finds the **segments that drive a change in a metric**. You give it two groups of rows, a control group and a test group, and it reports which combinations of dimensions explain the difference.

```sql
CREATE SNOWFLAKE.ML.TOP_INSIGHTS IF NOT EXISTS my_insights();
-- then call my_insights!GET_DRIVERS with an input (table, view or query), a label column and a metric column
```

The label column is Boolean: `FALSE` marks the control rows and `TRUE` marks the test rows. Number columns are continuous dimensions. Text and Boolean columns are categorical. Output columns include `CONTRIBUTION`, `RELATIVE_CONTRIBUTION`, `METRIC_CONTROL`, `METRIC_TEST` and `GROWTH_RATE`, ordered by contribution. The instance holds no state, so its storage cost is small. The compute cost grows with rows and dimensions, and the docs recommend a Snowpark-optimized warehouse for large data.

## Feature Store

A **feature** is a column a model reads, such as "orders in the last 30 days". Teams compute the same features again and again, in notebooks and pipelines, and they drift apart. A feature store computes each feature once, keeps it, and lets everyone read it.

The docs say that a feature store in Snowflake is a schema. The parts:

| Part | What it is |
|---|---|
| Entity | The thing the features describe, such as a customer. It has join keys. The docs implement it as a tag. |
| Feature view | A query that turns raw data into related features, one feature per column. A Snowflake-managed feature view is a dynamic table (Stage 6) that Snowflake refreshes on a schedule. An external one is kept by another tool, such as dbt. |

The Python API is part of `snowflake-ml-python`. From the docs:

```python
from snowflake.ml.feature_store import Entity, FeatureView

entity = Entity(name="CUSTOMER", join_keys=["CUSTOMER_ID"], desc="a customer")
fs.register_entity(entity)

fv = FeatureView(name="CUSTOMER_ORDERS", entities=[entity], feature_df=my_df, refresh_freq="1 day")
fs.register_feature_view(feature_view=fv, version="1")
```

`fs` is a `FeatureStore` object that points at a schema. The docs mention a Snowsight page for searching and discovering features: **Machine learning > Features**.

Two cautions. A Snowflake-managed feature view is a dynamic table, and it refreshes on a warehouse: it keeps costing credits until you drop it or suspend it. And the docs pages for the Feature Store do not state an edition. The course plan assumed it needs Enterprise Edition, which the docs do not confirm. A trial account is not the place to find out, so this lesson stays read-along.

![Classification and Top Insights are ML functions you call with a method, the Feature Store keeps model inputs as entities and feature views, a managed feature view is a dynamic table that keeps costing credits, and all three are read along.](../../images/stage16/features_and_insights/three_tools.png)

## Where this leaves you

| Menu page | What you did |
|---|---|
| Machine learning > Functions | Forecast and Anomaly Detection (exercises) |
| Machine learning > Models | `ORDER_MODEL` in the Registry (exercise) |
| Machine learning > Experiments | `ORDER_EXPERIMENT` with one run per script run (exercise) |
| Machine learning > Features | Read along, in this lesson |

## Further reading

- Classification: https://docs.snowflake.com/en/user-guide/ml-functions/classification
- Top Insights: https://docs.snowflake.com/en/user-guide/ml-functions/top-insights
- Feature Store overview: https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/overview
- Entities: https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/entities
- Feature views: https://docs.snowflake.com/en/developer-guide/snowflake-ml/feature-store/feature-views
