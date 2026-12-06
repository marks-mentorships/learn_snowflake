# Tags and classification

Setting a masking policy column by column works for one table. With hundreds of tables, someone forgets a column. **Tags** mark what a column holds; a masking policy on the tag then protects every column that carries it. **Classification** goes one step further: Snowflake reads the data and tells you which columns hold personal data, and can tag them for you.

## Tags

A tag is a schema object. You set it on an object or a column with a string value:

```sql
CREATE TAG IF NOT EXISTS LEARN_SNOWFLAKE.WORK.PII ALLOWED_VALUES 'email', 'name';

ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  MODIFY COLUMN LAST_NAME SET TAG LEARN_SNOWFLAKE.WORK.PII = 'name';
```

- `ALLOWED_VALUES` limits what anyone can set. `PII = 'phone'` fails until the tag allows it (`ALTER TAG ... ADD ALLOWED_VALUES 'phone'`).
- Setting the tag again on the same column sets the value again, so the statement is safe to repeat.
- `SYSTEM$GET_TAG('LEARN_SNOWFLAKE.WORK.PII', 'LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII.LAST_NAME', 'COLUMN')` returns `name`, or NULL when the tag is not set.
- An object can carry at most 50 tags, and the columns of one table at most 50 different tags between them.

Tags are also for cost and ownership: `COST_CENTER = 'finance'` on a warehouse lets you split the bill by team.

## Tag lineage: inheritance and propagation

A tag reaches more objects than the ones you set it on, in two ways:

- **Inheritance.** A tag set on a schema is inherited by the tables in it, and a tag on a table by its columns. `TAG_REFERENCES` and `TAG_REFERENCES_ALL_COLUMNS` in `INFORMATION_SCHEMA` show the inherited tags, with the level they came from.
- **Propagation.** A tag created with `PROPAGATE = ON_DEPENDENCY` follows object dependencies, for example from a table to a view on it. `ON_DATA_MOVEMENT` follows the data, for example into a table made with `CREATE TABLE ... AS SELECT`. `ON_DEPENDENCY_AND_DATA_MOVEMENT` does both. Propagation needs Enterprise edition.

`SNOWFLAKE.ACCOUNT_USAGE.TAG_REFERENCES_WITH_LINEAGE` lists the objects that carry a tag, including the ones that inherited it. The `apply_method` column of `INFORMATION_SCHEMA.TAG_REFERENCES` tells you whether a tag was set by hand or propagated.

## Tag-based masking

A masking policy can be set on a tag instead of a column:

```sql
CREATE MASKING POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.PII_TAG_MASK
  AS (val STRING) RETURNS STRING ->
  CASE WHEN CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val ELSE '***MASKED***' END;

ALTER TAG LEARN_SNOWFLAKE.WORK.PII
  SET MASKING POLICY LEARN_SNOWFLAKE.WORK.PII_TAG_MASK FORCE;
```

Every column that carries `PII` and is a `STRING` is now masked. A new table that gets the tag is protected the moment the tag is set; nobody has to remember the policy.

- A tag holds one masking policy per data type: one for `STRING`, one for `NUMBER`, and so on. Set several in one statement with `SET MASKING POLICY a, MASKING POLICY b`.
- `FORCE` replaces the tag's policy of the same data type. It makes the statement safe to run twice. Without a policy on the tag, `FORCE` has no effect.
- A policy set directly on a column wins over a tag's policy. If `PII` were set on `EMAIL`, `EMAIL_MASK` would still decide, which is why the exercise tags only `LAST_NAME`.
- Set the tag on a schema or a database instead of a column, and every matching column below it is protected, including columns in tables created later.
- Setting a policy on a tag needs the global `APPLY MASKING POLICY` privilege; `ACCOUNTADMIN` has it. Tag-based masking needs Enterprise edition.

`POLICY_REFERENCES` lists tag-based policies with the column they protect and the tag in `TAG_NAME`. Their kind is `MASKING_POLICY`, the same as a policy set on the column directly.

A policy body can read the column's tag with `SYSTEM$GET_TAG_ON_CURRENT_COLUMN('LEARN_SNOWFLAKE.WORK.PII')`. One policy can then mask `email` columns one way and `name` columns another.

## Classification

Sensitive data classification samples the values of each column and recommends two categories:

- a **semantic category**, the kind of data: `EMAIL`, `NAME`, `PHONE_NUMBER`, `DATE_OF_BIRTH` and so on;
- a **privacy category**, how sensitive it is: `IDENTIFIER`, `QUASI_IDENTIFIER` or `SENSITIVE`.

It records them in two **system tags**, `SNOWFLAKE.CORE.SEMANTIC_CATEGORY` and `SNOWFLAKE.CORE.PRIVACY_CATEGORY`. Snowflake owns these tags; you read them like any other tag.

To classify one table now, call the stored procedure `SYSTEM$CLASSIFY`:

```sql
CALL SYSTEM$CLASSIFY('LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', {'auto_tag': true});
```

- With `NULL` or `{}` as the second argument it only reports. `'auto_tag': true` also sets the system tags, and needs a role that owns the schema.
- `'sample_count'` sets how many rows it samples, from 1 to 10,000.
- It returns one JSON value: under `classification_result`, each column with its recommendation, confidence and the tags it set.
- It runs with the caller's rights, so it reads the values as your role sees them.

For a whole account, the current approach is a **classification profile**: `CREATE SNOWFLAKE.DATA_PRIVACY.CLASSIFICATION_PROFILE`, then `ALTER DATABASE ... SET CLASSIFICATION_PROFILE = '...'`. Snowflake then classifies new and changed tables in the background, on serverless compute, and can map semantic categories to your own tags, for example set `PII = 'email'` wherever it finds `EMAIL`. The Trust Center in Snowsight sets the same thing up without SQL. The course uses the one-off `SYSTEM$CLASSIFY`, so nothing keeps running and costing credits after the exercise.

Classification needs Enterprise edition and uses compute, which you pay for.

![PII = 'name' on LAST_NAME brings in PII_TAG_MASK through the tag, EMAIL keeps EMAIL_MASK because a column policy wins, and SYSTEM$CLASSIFY with auto_tag sets SEMANTIC_CATEGORY = 'EMAIL' on EMAIL.](../../images/stage8/tags_classification/tag_masking.png)

## Common pitfalls

- **A policy type that does not match the column.** A `STRING` policy on a tag does nothing for a `NUMBER` column with the tag. Add a `NUMBER` policy to the tag.
- **Expecting the tag's policy to win.** A policy set on the column directly takes precedence.
- **A value outside `ALLOWED_VALUES`.** The `SET TAG` fails. Check with `SYSTEM$GET_TAG_ALLOWED_VALUES('LEARN_SNOWFLAKE.WORK.PII')`.
- **Trusting classification blindly.** It samples and guesses, with a confidence for each guess. Review the result before you put masking on it.
- **Classifying as a role that sees masked values.** Classification of `'***MASKED***'` finds nothing.

## Walkthrough

1. Open `exercises/stage8/tag_masking.sql`. Create the tag, set it on `LAST_NAME`, create `PII_TAG_MASK` and set it on the tag with `FORCE`. Press `v`.
2. Query `POLICY_REFERENCES` for `CUSTOMERS_PII` as in the file: `EMAIL_MASK` on `EMAIL`, `PII_TAG_MASK` on `LAST_NAME` through the tag `PII`.
3. Open `exercises/stage8/classify.sql` and call `SYSTEM$CLASSIFY` with `auto_tag`. Read the JSON it returns.
4. Run the `TAG_REFERENCES_ALL_COLUMNS` query from the file. `EMAIL` carries `SEMANTIC_CATEGORY = 'EMAIL'`; `LAST_NAME` carries your `PII = 'name'`.

## Further reading

- Introduction to object tagging, inheritance and propagation: https://docs.snowflake.com/en/user-guide/object-tagging/introduction
- Create and set tags, `ALLOWED_VALUES`, `PROPAGATE`: https://docs.snowflake.com/en/user-guide/object-tagging/work
- Tag-based masking policies: https://docs.snowflake.com/en/user-guide/tag-based-masking-policies
- `ALTER TAG ... SET MASKING POLICY ... FORCE`: https://docs.snowflake.com/en/sql-reference/sql/alter-tag
- `SYSTEM$GET_TAG`: https://docs.snowflake.com/en/sql-reference/functions/system_get_tag
- Sensitive data classification: https://docs.snowflake.com/en/user-guide/classify-intro
- `SYSTEM$CLASSIFY`: https://docs.snowflake.com/en/sql-reference/stored-procedures/system_classify
- Classification profiles in SQL: https://docs.snowflake.com/en/user-guide/classify-auto
