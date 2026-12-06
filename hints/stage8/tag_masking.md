## Hint 1

Four statements after the `USE` lines: a `CREATE TAG`, an `ALTER TABLE ... MODIFY COLUMN ... SET TAG`, a `CREATE MASKING POLICY` and an `ALTER TAG ... SET MASKING POLICY`.

A tag is a schema object that holds a string value on whatever it is set on. `ALLOWED_VALUES` limits the values anyone can set. A masking policy set on a tag protects every column that carries the tag, as long as the column's data type matches the policy's.

## Hint 2

The shape of the file:

```sql
CREATE TAG IF NOT EXISTS LEARN_SNOWFLAKE.WORK.PII ALLOWED_VALUES ..., ...;

ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  MODIFY COLUMN LAST_NAME SET TAG LEARN_SNOWFLAKE.WORK.PII = ...;

CREATE MASKING POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.PII_TAG_MASK
  AS (val STRING) RETURNS STRING -> ...;

ALTER TAG LEARN_SNOWFLAKE.WORK.PII SET MASKING POLICY ... FORCE;
```

A tag holds one masking policy per data type. On the second run the tag already has a `STRING` policy, and `FORCE` replaces it, here with the same one.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE TAG IF NOT EXISTS LEARN_SNOWFLAKE.WORK.PII ALLOWED_VALUES 'email', 'name';

ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  MODIFY COLUMN LAST_NAME SET TAG LEARN_SNOWFLAKE.WORK.PII = 'name';

CREATE MASKING POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.PII_TAG_MASK
  AS (val STRING) RETURNS STRING ->
  CASE WHEN CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val ELSE '***MASKED***' END;

ALTER TAG LEARN_SNOWFLAKE.WORK.PII
  SET MASKING POLICY LEARN_SNOWFLAKE.WORK.PII_TAG_MASK FORCE;
```

The file is safe to run again: the tag and the policy are created only if missing, setting the tag again sets the same value, and `FORCE` sets the same policy on the tag again.

`POLICY_REFERENCES` for `CUSTOMERS_PII` now lists `PII_TAG_MASK` on `LAST_NAME` with `TAG_NAME` `PII`: the policy reached the column through the tag. If setting the tag fails with an allowed-values error, the value is not exactly `'name'`.
