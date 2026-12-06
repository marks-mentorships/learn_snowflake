## Hint 1

Two statements after the `USE` lines: an `EXECUTE IMMEDIATE` block that adds search optimization only when the table has none, and a `DESCRIBE SEARCH OPTIMIZATION`.

`ALTER TABLE ... ADD SEARCH OPTIMIZATION ON EQUALITY(col)` builds a search access path for equality and `IN` lookups on one column. Each run of the statement adds to the table's configuration, so look before you add. `SHOW TABLES` has a `search_optimization` column that reads `ON` or `OFF`.

## Hint 2

The shape of the block:

```sql
EXECUTE IMMEDIATE $$
DECLARE
  optimized INTEGER;
BEGIN
  SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;
  SELECT COUNT(*) INTO :optimized
    FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
    WHERE "search_optimization" = ...;
  IF (optimized = 0) THEN
    ALTER TABLE ... ADD SEARCH OPTIMIZATION ON EQUALITY(...);
  END IF;
END;
$$;
```

The last statement is `DESCRIBE SEARCH OPTIMIZATION ON <table>;`, which lists one row per search method and column.

## Hint 3

The full file after the `USE` lines:

```sql
EXECUTE IMMEDIATE $$
DECLARE
  optimized INTEGER;
BEGIN
  SHOW TABLES LIKE 'ORDERS_SAMPLE' IN SCHEMA LEARN_SNOWFLAKE.WORK;
  SELECT COUNT(*) INTO :optimized
    FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
    WHERE "search_optimization" = 'ON';
  IF (optimized = 0) THEN
    ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE ADD SEARCH OPTIMIZATION ON EQUALITY(O_CUSTKEY);
  END IF;
END;
$$;

DESCRIBE SEARCH OPTIMIZATION ON LEARN_SNOWFLAKE.WORK.ORDERS_SAMPLE;
```

`DESCRIBE` returns one row: `method` = `EQUALITY`, `target` = `O_CUSTKEY`, `target_data_type` = `NUMBER(38,0)`. `active` is `false` while the build runs in the background and `true` once it is done. `SHOW TABLES` shows `search_optimization` = `ON` straight away and `search_optimization_progress` climbing to 100.

The file is safe to run again: when `SHOW TABLES` already reads `ON`, the block skips the `ALTER TABLE`, so a second run adds nothing and starts no second build.

If the `ALTER TABLE` fails with a message about the edition, the account is Standard Edition, which has no search optimization. If it fails with a privilege error, check the role: adding search optimization needs `OWNERSHIP` of the table and `ADD SEARCH OPTIMIZATION` on the schema, and `ACCOUNTADMIN` owns both here. If `ORDERS_SAMPLE` does not exist, finish "Cluster a copy of the orders" first.
