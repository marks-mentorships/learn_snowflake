## Hint 1

Five statements after `USE ROLE ACCOUNTADMIN;`. One `CREATE SCHEMA IF NOT EXISTS`, three `GRANT USAGE` statements (database, schema, warehouse), and one `GRANT SELECT ON FUTURE TABLES`.

A role reaches a table only through its containers. Without `USAGE` on the database and the schema, `SELECT` on a table does nothing.

## Hint 2

The shape of the grants:

```sql
GRANT USAGE ON DATABASE ... TO ROLE LEARN_READER;
GRANT USAGE ON SCHEMA ... TO ROLE LEARN_READER;
GRANT USAGE ON WAREHOUSE ... TO ROLE LEARN_READER;
GRANT SELECT ON FUTURE TABLES IN SCHEMA ... TO ROLE LEARN_READER;
```

Write the schema as `LEARN_SNOWFLAKE.RAW` every time. A plain `RAW` depends on which database the session is in.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
CREATE SCHEMA IF NOT EXISTS LEARN_SNOWFLAKE.RAW;

GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_READER;
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_READER;
GRANT USAGE ON WAREHOUSE LEARN_WH TO ROLE LEARN_READER;
GRANT SELECT ON FUTURE TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_READER;
```

If `LEARN_READER` is not found, finish "Create a read-only role" or run `snowflake-learn catch-up 2`. To see what the checker reads, run `SHOW GRANTS TO ROLE LEARN_READER;` (three `USAGE` rows) and `SHOW FUTURE GRANTS IN SCHEMA LEARN_SNOWFLAKE.RAW;` (a `SELECT` row on `TABLE` named `LEARN_SNOWFLAKE.RAW.<TABLE>`). Neither `SHOW` needs a running warehouse.
