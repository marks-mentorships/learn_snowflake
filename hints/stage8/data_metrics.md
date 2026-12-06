## Hint 1

Two statements after the `USE` lines: an `ALTER TABLE ... SET DATA_METRIC_SCHEDULE` and an `EXECUTE IMMEDIATE` block that adds each data metric function only when it is missing.

A data metric function (DMF) measures one thing about a table and returns a number. `SNOWFLAKE.CORE.NULL_COUNT` counts NULLs in a column and `SNOWFLAKE.CORE.DUPLICATE_COUNT` counts the distinct values that appear more than once. Adding one to a table makes Snowflake run it on the table's schedule and store each result.

## Hint 2

The shape of the file:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  SET DATA_METRIC_SCHEDULE = 'TRIGGER_ON_CHANGES';

EXECUTE IMMEDIATE $$
DECLARE
  nulls INTEGER;
  dupes INTEGER;
BEGIN
  SELECT COUNT_IF(METRIC_NAME = 'NULL_COUNT'), COUNT_IF(METRIC_NAME = 'DUPLICATE_COUNT')
    INTO :nulls, :dupes
    FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.DATA_METRIC_FUNCTION_REFERENCES(
      REF_ENTITY_NAME => '...', REF_ENTITY_DOMAIN => 'TABLE'));
  IF (nulls = 0) THEN
    ALTER TABLE ... ADD DATA METRIC FUNCTION SNOWFLAKE.CORE.NULL_COUNT ON (EMAIL);
  END IF;
  ...
END;
$$;
```

`DATA_METRIC_FUNCTION_REFERENCES` returns one row per function on the table, with its name in `METRIC_NAME`.

## Hint 3

The full file after the `USE` lines:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  SET DATA_METRIC_SCHEDULE = 'TRIGGER_ON_CHANGES';

EXECUTE IMMEDIATE $$
DECLARE
  nulls INTEGER;
  dupes INTEGER;
BEGIN
  SELECT COUNT_IF(METRIC_NAME = 'NULL_COUNT'), COUNT_IF(METRIC_NAME = 'DUPLICATE_COUNT')
    INTO :nulls, :dupes
    FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.DATA_METRIC_FUNCTION_REFERENCES(
      REF_ENTITY_NAME => 'LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', REF_ENTITY_DOMAIN => 'TABLE'));
  IF (nulls = 0) THEN
    ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
      ADD DATA METRIC FUNCTION SNOWFLAKE.CORE.NULL_COUNT ON (EMAIL);
  END IF;
  IF (dupes = 0) THEN
    ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
      ADD DATA METRIC FUNCTION SNOWFLAKE.CORE.DUPLICATE_COUNT ON (EMAIL);
  END IF;
END;
$$;
```

The file is safe to run again: setting the schedule again changes nothing, and the block adds a function only when `DATA_METRIC_FUNCTION_REFERENCES` does not list it yet.

The checker also calls `SNOWFLAKE.CORE.DUPLICATE_COUNT(SELECT EMAIL FROM LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII)` as `ACCOUNTADMIN`. Every email holds the customer ID, so there are 0 duplicates. As `LEARN_READER` the same call would see 100 copies of `'***MASKED***'`, one distinct value that occurs more than once, and return 1: a DMF reads the column as the role that runs it sees it. Scheduled runs use the table owner's role, here `ACCOUNTADMIN`.
