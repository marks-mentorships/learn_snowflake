## Hint 1

Three statements after the `USE` lines. A `CREATE USER IF NOT EXISTS` so the user exists. An `ALTER USER ... SET` that states the type, the default role, the default warehouse and the public key. A `GRANT ROLE ... TO USER` so the user may actually use the role.

The public key goes in the `ALTER`, not the `CREATE`. That way a re-run with a new key replaces the old one.

## Hint 2

The shape of the file:

```sql
CREATE USER IF NOT EXISTS LEARN_SVC
  TYPE = SERVICE
  ...;
ALTER USER LEARN_SVC SET
  TYPE = SERVICE
  ...
  RSA_PUBLIC_KEY = '...';
GRANT ROLE ... TO USER ...;
```

The key is a string, so it goes in single quotes. Paste only the body: no `-----BEGIN PUBLIC KEY-----` line, no `-----END PUBLIC KEY-----` line, and no line breaks. The `openssl ... | grep -v -- '-----' | tr -d '\n'` command in the file header prints it that way.

## Hint 3

The full file after the `USE WAREHOUSE LEARN_WH;` line. Replace the placeholder with your own public key body:

```sql
CREATE USER IF NOT EXISTS LEARN_SVC
  TYPE = SERVICE
  DEFAULT_ROLE = LEARN_READER
  DEFAULT_WAREHOUSE = LEARN_WH;
ALTER USER LEARN_SVC SET
  TYPE = SERVICE
  DEFAULT_ROLE = LEARN_READER
  DEFAULT_WAREHOUSE = LEARN_WH
  RSA_PUBLIC_KEY = '<paste the public key body here>';
GRANT ROLE LEARN_READER TO USER LEARN_SVC;
```

If the `GRANT` fails because `LEARN_READER` does not exist, finish "Create a read-only role" and "Grant read access to a schema" first, then run this file again.

`snowflake-learn catch-up 2` creates `LEARN_SVC` without a public key, because the key lives only on your machine. After a catch-up, run this exercise again to set the key. If `RSA_PUBLIC_KEY_FP` is empty, the `ALTER` did not run: look for an error about the key, which usually means a `-----` line or a line break was pasted in. Run `DESC USER LEARN_SVC;` to see `TYPE`, `DEFAULT_ROLE` and `RSA_PUBLIC_KEY_FP`, and `SHOW GRANTS TO USER LEARN_SVC;` to see the `role` column.
