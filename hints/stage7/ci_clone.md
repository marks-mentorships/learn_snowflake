## Hint 1

Two statements after the `USE` lines: a `CREATE OR REPLACE SCHEMA ... CLONE ...` and a `GRANT OWNERSHIP ON SCHEMA ...`.

The clone belongs to the role that made it, `ACCOUNTADMIN`. dbt signs in as `LEARN_DBT` with `LEARN_TRANSFORMER`, and to merge into `DBT_CI.ORDERS` it creates a temporary view in `DBT_CI`. So `LEARN_TRANSFORMER` needs the schema.

## Hint 2

The shape of the file:

```sql
CREATE OR REPLACE SCHEMA LEARN_SNOWFLAKE.DBT_CI
  CLONE LEARN_SNOWFLAKE.DBT_DEV;

GRANT OWNERSHIP ON SCHEMA ... TO ROLE ... COPY CURRENT GRANTS;
```

`COPY CURRENT GRANTS` keeps any grants already on the schema. Without `COPY` or `REVOKE`, a `GRANT OWNERSHIP` fails when the object has grants on it.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE SCHEMA LEARN_SNOWFLAKE.DBT_CI
  CLONE LEARN_SNOWFLAKE.DBT_DEV;

GRANT OWNERSHIP ON SCHEMA LEARN_SNOWFLAKE.DBT_CI
  TO ROLE LEARN_TRANSFORMER COPY CURRENT GRANTS;
```

The tables and views in a cloned schema keep the privileges they had in the source, ownership included, so `LEARN_TRANSFORMER` already owns `DBT_CI.ORDERS` and the views. Only the schema itself needs the `GRANT OWNERSHIP`. `SHOW OBJECTS IN SCHEMA LEARN_SNOWFLAKE.DBT_CI;` shows the `owner` of each.

Then the checker runs `dbt build --select orders --target ci`. The `ci` target in `profiles.yml` writes to `DBT_CI`, where `ORDERS` already exists from the clone, so dbt merges into it: 99 rows, and a `MERGE` into `DBT_CI.ORDERS` in query history.

The file is safe to run again: each run throws away the old `DBT_CI` and clones `DBT_DEV` afresh. If the clone fails with "does not exist", build the earlier models first. If dbt fails with `Insufficient privileges` in `DBT_CI`, the `GRANT OWNERSHIP` did not run.
