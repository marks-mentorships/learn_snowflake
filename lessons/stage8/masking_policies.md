# Masking policies

Grants decide whether a role can read a table at all. Often that is too coarse: an analyst should count customers, but not read their email addresses. A **masking policy** hides the values of one column from some roles, at query time, without copying the table or changing the stored data. Snowflake calls this Dynamic Data Masking.

## Edition

Masking policies, row access policies, tag-based masking and classification need Enterprise edition or higher. The course asked for Enterprise when you signed up, in "Sign up and connect". Plain tags work on every edition. Data metric functions need Enterprise too, and trial accounts do not support them at all, so the lesson "Data quality and lineage" covers them without an exercise.

## A policy

```sql
CREATE MASKING POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.EMAIL_MASK
  AS (val STRING) RETURNS STRING ->
  CASE WHEN CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val ELSE '***MASKED***' END;
```

- A masking policy is a schema object, like a table or a view.
- The signature `(val STRING) RETURNS STRING` says which columns it can protect: the input type and the return type must match the column's type.
- The body after `->` is an ordinary SQL expression. Snowflake evaluates it for every value it reads from the column, and the query gets what the body returns.

The policy does nothing until you set it on a column:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII
  MODIFY COLUMN EMAIL SET MASKING POLICY LEARN_SNOWFLAKE.WORK.EMAIL_MASK FORCE;
```

A column holds at most one masking policy. Setting a policy on a column that already has one fails, unless you add `FORCE`, which replaces it in one statement. That makes `FORCE` the way to write a file you can run twice. The other way, `UNSET` and then `SET`, leaves the column unprotected between the two statements.

Masking applies wherever the column is read, including a `CREATE TABLE ... AS SELECT` and a `COPY INTO` unload: the new table or the unloaded file gets the masked values. A role that only sees `'***MASKED***'` cannot copy the real values out.

## Conditional masking

A policy can take more arguments than the value it masks. With `USING`, the extra arguments come from other columns in the same row:

```sql
CREATE MASKING POLICY email_unless_public AS (val STRING, visibility STRING) RETURNS STRING ->
  CASE WHEN visibility = 'public' OR CURRENT_ROLE() = 'ACCOUNTADMIN' THEN val
       ELSE '***MASKED***' END;

ALTER TABLE t MODIFY COLUMN email
  SET MASKING POLICY email_unless_public USING (email, visibility);
```

The first column in `USING` is the masked one. This is conditional masking: the decision depends on the data as well as on the role. The exercise does not need it.

## Who owns the policy

The role that creates a policy owns it, here `ACCOUNTADMIN`. The owner can change the body, and setting a policy on a column needs the global `APPLY MASKING POLICY` privilege or `APPLY` on that policy. In a team, a security or privacy role owns the policies, and table owners cannot take the protection off their own columns.

Policies run with the owner's rights. A policy body that reads a mapping table (as the row access policy in the next lesson does) reads it with the owner's privileges, so the people being filtered need no grant on it.

`CREATE MASKING POLICY IF NOT EXISTS` keeps a policy that already exists, wrong body included. To change the rule in place, run `ALTER MASKING POLICY ... SET BODY -> ...`, or use `CREATE OR ALTER MASKING POLICY`, which creates the policy when it is missing and otherwise changes it to match the statement. The new body applies to the next query, on every column the policy protects.

## CURRENT_ROLE() and secondary roles

A session has one **primary role** and can have **secondary roles**. Since 2024, a new user's `DEFAULT_SECONDARY_ROLES` is `('ALL')`, so every role granted to you is active as a secondary role from the moment you sign in. The primary role creates objects; the primary and secondary roles together authorize everything else.

That matters for policy bodies:

| Function | What it checks |
| --- | --- |
| `CURRENT_ROLE()` | The primary role only |
| `IS_ROLE_IN_SESSION('ANALYST')` | Whether `ANALYST` is anywhere in the active primary or secondary role hierarchy |
| `INVOKER_ROLE()` | The role running the statement, which is a view's owner inside a view |

The course policies decide with `CURRENT_ROLE()`. Suppose you sign in with primary role `LEARN_READER` and secondary roles `ALL`. Then `CURRENT_ROLE()` is `LEARN_READER` and you see `'***MASKED***'`. A policy written with `IS_ROLE_IN_SESSION('ACCOUNTADMIN')` would show you the real emails, because `ACCOUNTADMIN` is one of your secondary roles. Snowflake recommends `IS_ROLE_IN_SESSION` when the role hierarchy and secondary roles should count. That is usually what a real team wants: anyone who holds the analyst role sees the data, whatever their primary role.

![With primary role LEARN_READER and secondary roles ALL, CURRENT_ROLE() returns LEARN_READER and the email is masked, while IS_ROLE_IN_SESSION('ACCOUNTADMIN') returns TRUE and shows it; the checker uses USE SECONDARY ROLES NONE.](../../images/stage8/masking_policies/secondary_roles.png)

The checker keeps the two cases apart. To count as `LEARN_READER`, it runs `USE ROLE LEARN_READER` and then `USE SECONDARY ROLES NONE`, so only that role is active, and afterwards it puts your own roles back. Every Stage 8 exercise file starts with `USE ROLE ACCOUNTADMIN`, so the other counts run with `ACCOUNTADMIN` as the primary role, whatever default role your user has.

## Granting the reader

`LEARN_READER` has `USAGE` on `RAW` from Stage 2, but nothing in `WORK`. To read `CUSTOMERS_PII` it needs two grants:

```sql
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE LEARN_READER;
GRANT SELECT ON TABLE LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII TO ROLE LEARN_READER;
```

`USAGE` on the schema shows nothing by itself; only the tables with a `SELECT` grant can be read. Masking comes on top of the grant: the reader may read the table, and the policy decides what the reader sees in `EMAIL`.

![The same SELECT on CUSTOMERS_PII returns michael.1@example.com to ACCOUNTADMIN and ***MASKED*** to LEARN_READER, because EMAIL_MASK checks CURRENT_ROLE() at query time; the table keeps the real emails.](../../images/stage8/mask_email/mask_email.png)

## Common pitfalls

- **A policy type that does not match the column.** A `STRING` policy cannot protect a `NUMBER` column. Write one policy per data type.
- **Forgetting `FORCE`.** The second run of the file fails with an error that the column already has a policy.
- **Testing as yourself.** With secondary roles `ALL` you may hold the role the policy lets through. Test with `USE ROLE ...` and `USE SECONDARY ROLES NONE`, as the checker does.
- **Joining on a masked column.** The join compares masked values, so for a role that sees `'***MASKED***'` every row matches every other. Snowflake's docs call it an anti-pattern. Mask the columns people read, not the keys tables join on.
- **Thinking a policy changes the data.** The table stores the real emails. Anyone the policy lets through, now or after a body change, sees them.

## Walkthrough

1. Open `exercises/stage8/mask_email.sql`. The `CREATE TABLE` is done. Write the policy, set it on `EMAIL` with `FORCE`, and grant `LEARN_READER`.
2. Run the file twice. The second run must pass too.
3. Run the queries under "Look at the result" in the file: `ACCOUNTADMIN` sees `michael.1@example.com`, `LEARN_READER` sees `***MASKED***`.
4. Run `SELECT CURRENT_ROLE(), CURRENT_SECONDARY_ROLES();` to see your own primary and secondary roles.

## Further reading

- Dynamic Data Masking: https://docs.snowflake.com/en/user-guide/security-column-ddm-intro
- Masking policies, `FORCE` and conditional masking: https://docs.snowflake.com/en/user-guide/security-column-intro
- `CURRENT_ROLE`, `INVOKER_ROLE` and `IS_ROLE_IN_SESSION` in policies: https://docs.snowflake.com/en/user-guide/security-column-advanced
- `IS_ROLE_IN_SESSION`: https://docs.snowflake.com/en/sql-reference/functions/is_role_in_session
- `DEFAULT_SECONDARY_ROLES`: https://docs.snowflake.com/en/sql-reference/sql/create-user
