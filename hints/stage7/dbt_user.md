## Hint 1

Two parts, both before the block that is already written. First the role: `CREATE ROLE IF NOT EXISTS`, a `GRANT ROLE ... TO ROLE LEARN_ROLE` so you can use it too, then six grants. Then the user, the same way as `LEARN_SVC` in Stage 2: `CREATE USER IF NOT EXISTS`, `ALTER USER ... SET` with the public key, and `GRANT ROLE ... TO USER`.

dbt creates its own schemas (`DBT_DEV`, `DBT_CI`, `DBT_PROD`), so the role needs `CREATE SCHEMA` on the database, not grants on each schema. A schema it creates is its own, with every privilege inside.

## Hint 2

The shape of the file:

```sql
CREATE ROLE IF NOT EXISTS LEARN_TRANSFORMER;
GRANT ROLE LEARN_TRANSFORMER TO ROLE LEARN_ROLE;

GRANT USAGE ON DATABASE ... TO ROLE LEARN_TRANSFORMER;
GRANT CREATE SCHEMA ON DATABASE ... TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON SCHEMA ... TO ROLE LEARN_TRANSFORMER;
GRANT SELECT ON FUTURE TABLES IN SCHEMA ... TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON WAREHOUSE ... TO ROLE LEARN_TRANSFORMER;   -- twice

CREATE USER IF NOT EXISTS LEARN_DBT
  TYPE = SERVICE
  ...;
ALTER USER LEARN_DBT SET
  ...
  RSA_PUBLIC_KEY = '...';
GRANT ROLE LEARN_TRANSFORMER TO USER LEARN_DBT;
```

The key goes in the `ALTER`, so a re-run with a new key replaces the old one. Paste only the body of the public key, on one line, with no `-----` lines.

## Hint 3

The full file after the `USE` lines. Replace the placeholder with your own public key body:

```sql
CREATE ROLE IF NOT EXISTS LEARN_TRANSFORMER;
GRANT ROLE LEARN_TRANSFORMER TO ROLE LEARN_ROLE;

GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER;
GRANT CREATE SCHEMA ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER;
GRANT SELECT ON FUTURE TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON WAREHOUSE LEARN_WH TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON WAREHOUSE LEARN_WH_LOAD TO ROLE LEARN_TRANSFORMER;

CREATE USER IF NOT EXISTS LEARN_DBT
  TYPE = SERVICE
  DEFAULT_ROLE = LEARN_TRANSFORMER
  DEFAULT_WAREHOUSE = LEARN_WH;
ALTER USER LEARN_DBT SET
  TYPE = SERVICE
  DEFAULT_ROLE = LEARN_TRANSFORMER
  DEFAULT_WAREHOUSE = LEARN_WH
  RSA_PUBLIC_KEY = '<paste the public key body here>';
GRANT ROLE LEARN_TRANSFORMER TO USER LEARN_DBT;

GRANT SELECT ON ALL TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER;
ALTER TABLE LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS SET CHANGE_TRACKING = TRUE;
ALTER TABLE LEARN_SNOWFLAKE.RAW.RAW_ORDERS SET CHANGE_TRACKING = TRUE;
ALTER TABLE LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS SET CHANGE_TRACKING = TRUE;
```

Every statement is safe to run again: the `IF NOT EXISTS` lines skip what exists, a repeated `GRANT` changes nothing, and the `ALTER USER` sets the key again.

`snowflake-learn catch-up 7` creates `LEARN_DBT` without a public key, because the key lives only on your machine. After a catch-up, run this exercise again to set the key. If `RSA_PUBLIC_KEY_FP` is empty, the `ALTER USER` did not run: look for an error about the key, which usually means a `-----` line or a line break was pasted in. If the last block fails with "does not exist", finish Stage 3 or run `snowflake-learn catch-up 3` first.
