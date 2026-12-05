## Hint 1

You do not need to create anything. The warehouse already exists from the last exercise. One `ALTER WAREHOUSE LEARN_WH_LOAD SET ...` statement sets all three properties.

If you get an error that mentions multi-cluster or Enterprise edition, your trial is on Standard edition. Re-read the lesson section on how to check your edition and on the sign-up choice.

## Hint 2

The three property names are the same as the words in the header:

```sql
ALTER WAREHOUSE LEARN_WH_LOAD SET
  MIN_CLUSTER_COUNT = ...
  MAX_CLUSTER_COUNT = ...
  SCALING_POLICY = ...;
```

The minimum must not be larger than the maximum. The scaling policy is one of `STANDARD` or `ECONOMY`.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
ALTER WAREHOUSE LEARN_WH_LOAD SET
  MIN_CLUSTER_COUNT = 1
  MAX_CLUSTER_COUNT = 3
  SCALING_POLICY = ECONOMY;
```

If a check fails, run `SHOW WAREHOUSES LIKE 'LEARN_WH_LOAD';`. The `min_cluster_count`, `max_cluster_count` and `scaling_policy` columns are the values the checker reads. If the error says the warehouse does not exist, run `snowflake-learn catch-up 1` or finish "Size a warehouse" first.
