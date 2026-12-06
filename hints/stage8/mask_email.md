## Hint 1

Four statements after the `CREATE TABLE`: a `CREATE MASKING POLICY`, an `ALTER TABLE ... MODIFY COLUMN ... SET MASKING POLICY` and two `GRANT`s.

A masking policy is a schema object with one input value and one return value of the same type. Snowflake calls it for every value of the column it is set on, at query time, and returns what the policy returns. The data in the table never changes.

`CURRENT_ROLE()` returns the session's primary role. The checker runs the count as `LEARN_READER` with secondary roles switched off, and once more as `ACCOUNTADMIN`.

## Hint 2

The shape of the file after the `CREATE TABLE`:

```sql
CREATE MASKING POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.EMAIL_MASK
  AS (val STRING) RETURNS STRING ->
  CASE WHEN ... THEN val ELSE '***MASKED***' END;

ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  MODIFY COLUMN EMAIL SET MASKING POLICY ... FORCE;

GRANT USAGE ON SCHEMA ... TO ROLE LEARN_READER;
GRANT SELECT ON TABLE ... TO ROLE LEARN_READER;
```

Without `FORCE`, the second run fails because `EMAIL` already has a policy. `FORCE` replaces the policy on the column in one statement, here with the same one.

`LEARN_READER` has `USAGE` on `RAW` from Stage 2, not on `WORK`. Without `USAGE` on the schema, the `SELECT` grant on the table does not help.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII AS
SELECT
  ID,
  FIRST_NAME,
  LAST_NAME,
  LOWER(FIRST_NAME) || '.' || ID || '@example.com' AS EMAIL
FROM LEARN_SNOWFLAKE.RAW.RAW_CUSTOMERS;

CREATE MASKING POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.EMAIL_MASK
  AS (val STRING) RETURNS STRING ->
  CASE WHEN CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val ELSE '***MASKED***' END;

ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  MODIFY COLUMN EMAIL SET MASKING POLICY LEARN_SNOWFLAKE.WORK.EMAIL_MASK FORCE;

GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE LEARN_READER;
GRANT SELECT ON TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII TO ROLE LEARN_READER;
```

The file is safe to run again: the table and the policy are created only if missing, `FORCE` sets the same policy again, and repeating a grant changes nothing.

If `LEARN_READER` sees real emails, check the policy body: `SELECT GET_DDL('POLICY', 'LEARN_SNOWFLAKE.WORK.EMAIL_MASK');`. `IF NOT EXISTS` keeps an old body, so fix it with `ALTER MASKING POLICY LEARN_SNOWFLAKE.WORK.EMAIL_MASK SET BODY -> ...`. If the count as `LEARN_READER` fails with "does not exist or not authorized", one of the grants is missing.
