## Hint 1

Two statements after `USE ROLE ACCOUNTADMIN;`. First a `CREATE ROLE IF NOT EXISTS` so the role exists. Then a `GRANT ROLE` that puts it under `LEARN_ROLE`.

The role you grant is the child. The role that receives it is the parent and inherits the child's privileges.

## Hint 2

The shape of the file:

```sql
CREATE ROLE IF NOT EXISTS ...;
GRANT ROLE ... TO ROLE ...;
```

`LEARN_READER` goes after `GRANT ROLE`. `LEARN_ROLE` goes after `TO ROLE`. Swapping them would put the course role under the read-only role, which is the wrong way round.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
CREATE ROLE IF NOT EXISTS LEARN_READER;
GRANT ROLE LEARN_READER TO ROLE LEARN_ROLE;
```

If `LEARN_ROLE` is not found, run `snowflake-learn catch-up 0`. To see what the checker reads, run `SHOW GRANTS TO ROLE LEARN_ROLE;`. A granted role shows up as a row with `privilege` `USAGE`, `granted_on` `ROLE` and `name` `LEARN_READER`.
