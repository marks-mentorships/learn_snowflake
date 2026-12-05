## Hint 1

The file needs one `SELECT`. Snowflake has three functions for this: `CURRENT_USER()`, `CURRENT_ROLE()` and `CURRENT_WAREHOUSE()`. Put an alias on each with `AS`, using the exact names the header asks for.

If the connection itself fails, run `snow connection test -c learn` first. It shows the real error.

## Hint 2

The shape of the query:

```sql
SELECT
    CURRENT_USER()      AS CURRENT_USER,
    ...
```

Add the other two columns the same way, separated by commas, and end the statement with a semicolon.

If you see an MFA error, check that `connections.toml` has `authenticator = "username_password_mfa"`, and that you ran `ALTER ACCOUNT SET ALLOW_CLIENT_MFA_CACHING = TRUE;` as `ACCOUNTADMIN`.

## Hint 3

The full file body:

```sql
SELECT
    CURRENT_USER()      AS CURRENT_USER,
    CURRENT_ROLE()      AS CURRENT_ROLE,
    CURRENT_WAREHOUSE() AS CURRENT_WAREHOUSE;
```

`CURRENT_WAREHOUSE` can be empty (NULL) if your connection sets no warehouse. That still passes. The check only needs the three column names and one row.
