# Least privilege

Least privilege means each role gets only the access its job needs. A dashboard or an AI agent that only reads data should run as a role that only reads data. If it is misused, it can do little harm.

This lesson builds `LEARN_READER` into that role for the new `RAW` schema.

## The USAGE chain

Objects live inside containers: a table is in a schema, and a schema is in a database. To reach a table, a role needs a privilege at every level:

| Level | Privilege | Statement |
|---|---|---|
| Database | `USAGE` | `GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_READER;` |
| Schema | `USAGE` | `GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_READER;` |
| Table | `SELECT` | `GRANT SELECT ON TABLE ... TO ROLE LEARN_READER;` |

`SELECT` on a table without `USAGE` on its schema and database does nothing. The query fails with "does not exist or not authorized". Even `SHOW TABLES IN SCHEMA` needs `USAGE` on the database and the schema.

To run a query, the role also needs a warehouse:

```sql
GRANT USAGE ON WAREHOUSE LEARN_WH TO ROLE LEARN_READER;
```

Always write the full name, `LEARN_SNOWFLAKE.RAW`. A plain `RAW` means whatever database the session happens to be in.

![LEARN_READER needs USAGE on the database LEARN_SNOWFLAKE, USAGE on the schema LEARN_SNOWFLAKE.RAW, SELECT on future tables in it, and USAGE on the warehouse LEARN_WH.](../../images/stage2/least_privilege/usage_chain.png)

## Future grants

`RAW` is empty now. Stage 3 loads tables into it. A grant on a table only works once the table exists, so you would have to grant again after every load.

A future grant solves this. It applies to each new object of a type in a schema:

```sql
GRANT SELECT ON FUTURE TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_READER;
```

Each table created in `RAW` from now on comes with `SELECT` for `LEARN_READER`. A future grant does not touch tables that already exist. For those, use:

```sql
GRANT SELECT ON ALL TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_READER;
```

Read future grants back with `SHOW FUTURE GRANTS IN SCHEMA LEARN_SNOWFLAKE.RAW`. The row's `name` is `LEARN_SNOWFLAKE.RAW.<TABLE>`, the schema plus the object type in angle brackets.

Granting on future objects in a standard schema needs the global `MANAGE GRANTS` privilege, which only `SECURITYADMIN` and `ACCOUNTADMIN` have by default. The exercise runs as `ACCOUNTADMIN`, the role that owns the course database.

## What a read-only role holds

When this stage is done, `LEARN_READER` holds exactly:

- `USAGE` on the database `LEARN_SNOWFLAKE`
- `USAGE` on the schema `LEARN_SNOWFLAKE.RAW`
- `USAGE` on the warehouse `LEARN_WH`
- `SELECT` on future tables in `LEARN_SNOWFLAKE.RAW`

It owns nothing and cannot create, change or drop anything. `LEARN_ROLE` inherits all of it, because `LEARN_READER` is granted to `LEARN_ROLE`.

## Common pitfalls

- **Granting SELECT without the USAGE chain.** The role still cannot see the table.
- **Expecting a future grant to cover existing tables.** It covers new ones only. Add `ON ALL TABLES` for the rest.
- **Mixing database and schema future grants.** If the same object type has future grants at both the database and the schema level, the schema-level grants win and the database-level ones are ignored, even when they are for different roles.
- **Granting ALL to be safe.** `ALL` on a schema lets a role create objects in it. A reader needs only `USAGE` and `SELECT`.
- **Forgetting the warehouse.** A role with read access but no warehouse cannot run a query.

## Walkthrough

1. Open `exercises/stage2/schema_grants.sql`.
2. Create `LEARN_SNOWFLAKE.RAW`, grant the three `USAGE` privileges and the future `SELECT`.
3. Press `v` to verify.
