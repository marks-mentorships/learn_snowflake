# Row access policies

A masking policy hides values in a column. A **row access policy** hides whole rows: a sales manager sees the orders of their own region, a reader sees only completed orders. The table holds every row; each query returns the rows the policy lets through for the role that runs it.

## A policy

```sql
CREATE ROW ACCESS POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS
  AS (order_status STRING) RETURNS BOOLEAN ->
  CURRENT_ROLE() <> 'LEARN_READER'
  OR EXISTS (
    SELECT 1 FROM LEARN_SNOWFLAKE.WORK.STATUS_ACCESS
    WHERE ROLE_NAME = CURRENT_ROLE() AND STATUS = order_status
  );
```

- The signature lists the arguments the policy needs, and it always `RETURNS BOOLEAN`.
- Snowflake evaluates the body for each row. Rows where it returns `TRUE` are kept; the others act as if they were not in the table.
- Here every role except `LEARN_READER` sees every row. `LEARN_READER` sees a row only when the mapping table says it may see that status.

You add the policy to a table and say which columns feed its arguments:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_GOV
  ADD ROW ACCESS POLICY LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS ON (STATUS);
```

A table holds at most one row access policy. Unlike masking, the `ADD` has no `FORCE` and no `IF NOT EXISTS`: adding a policy that is already on the table fails. To swap one policy for another in one statement, use `ALTER TABLE ... DROP ROW ACCESS POLICY old, ADD ROW ACCESS POLICY new ON (...)`.

## The mapping table

Writing the rule into the body, `CURRENT_ROLE() = 'LEARN_READER' AND order_status = 'completed'`, works, but every change to who sees what is then a change to the policy. A **mapping table** keeps the rule as data:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.STATUS_ACCESS (
  ROLE_NAME STRING,
  STATUS STRING
);
```

One row, `('LEARN_READER', 'completed')`, says `LEARN_READER` sees completed orders. To let it see shipped orders too, insert `('LEARN_READER', 'shipped')`; the policy stays the same. Snowflake's own examples use the same shape: a role or user column, a value column, and an `EXISTS` subquery in the body.

Two things make this work:

- **Owner's rights.** A policy runs with the privileges of its owner, `ACCOUNTADMIN` here. The subquery reads `STATUS_ACCESS` even though `LEARN_READER` has no grant on it, and `LEARN_READER` cannot read or change the mapping table itself.
- **Context functions still see the session.** `CURRENT_ROLE()` inside the policy is the role of the person running the query, not the owner.

The argument is named `order_status`, not `status`, on purpose. Inside the subquery a bare `STATUS` resolves to the mapping table's column first, so `STATUS = status` would compare that column with itself, always true, and `LEARN_READER` would see every row. Give policy arguments names no table column uses.

![ORDERS_BY_STATUS on ORDERS_GOV reads STATUS_ACCESS with the owner's rights: ACCOUNTADMIN gets all 99 orders, LEARN_READER only the 67 completed ones, and a shipped row in the mapping table would make it 80.](../../images/stage8/row_access/row_filter.png)

For speed on large tables, Snowflake suggests replacing the subquery with a **memoizable function** that returns the mapping as an array, so the lookup runs once per query instead of once per row. With one mapping row, the subquery is fine.

## Re-runnable files with Snowflake Scripting

The `ADD ROW ACCESS POLICY` fails on the second run. The file looks the policy up first and adds it only when it is missing:

```sql
EXECUTE IMMEDIATE $$
DECLARE
  attached INTEGER;
BEGIN
  SELECT COUNT(*) INTO :attached
    FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.POLICY_REFERENCES(
      REF_ENTITY_NAME => 'LEARN_SNOWFLAKE.WORK.ORDERS_GOV', REF_ENTITY_DOMAIN => 'table'))
    WHERE POLICY_NAME = 'ORDERS_BY_STATUS';
  IF (attached = 0) THEN
    ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_GOV
      ADD ROW ACCESS POLICY LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS ON (STATUS);
  END IF;
END;
$$;
```

- `POLICY_REFERENCES` lists every policy on a table: name, kind (`MASKING_POLICY`, `ROW_ACCESS_POLICY`, ...), and the column for masking policies. The checker reads the same function.
- The block between `DECLARE` and `END` is Snowflake Scripting, Snowflake's procedural SQL: variables, `IF`, loops. `SELECT ... INTO :attached` stores the count in a variable.
- `snowflake-learn` runs exercise files through the Python connector's `execute_string`, which does not parse a bare scripting block. Passing the block to `EXECUTE IMMEDIATE` as a `$$`-quoted string is the documented way around it. In a Snowsight worksheet the bare block works too.

The mapping row uses a `MERGE` for the same reason: it inserts the row only when no matching row exists, so a second run does not add a duplicate.

## Masking and row access together

A table can have a row access policy and masking policies at the same time. Snowflake applies the row access policy first, then masks the columns of the rows that remain. One column cannot be in the signature of both a masking policy and a row access policy.

## Common pitfalls

- **An argument named like a column in the subquery.** The filter becomes always true. Use a distinct name such as `order_status`.
- **Values that do not match the data.** The statuses in `RAW_ORDERS` are lower case. A mapping row with `'COMPLETED'` lets nothing through.
- **Granting the mapping table to readers.** They do not need it, and with it they can see the rules. The policy owner reads it.
- **`CURRENT_ROLE()` versus the role hierarchy.** `CURRENT_ROLE() <> 'LEARN_READER'` lets every other role through, including a role above `LEARN_READER`. If the hierarchy should count, look roles up with `IS_ROLE_IN_SESSION(ROLE_NAME)` in the subquery, as the docs' hierarchy example does.
- **Thinking a policy deletes rows.** `ACCOUNTADMIN` still counts 99. The policy filters what a query returns.

## Walkthrough

1. Open `exercises/stage8/row_access.sql`. Copy the orders, create and fill the mapping table, create the policy, add it with the block, and grant `SELECT`.
2. Run the file twice. The second run skips the `ALTER TABLE`.
3. Run the queries under "Look at the result": `ACCOUNTADMIN` sees five statuses, `LEARN_READER` sees only `completed`, 67 rows.
4. Insert `('LEARN_READER', 'shipped')` into `STATUS_ACCESS` and count again as `LEARN_READER`: 80 rows. Delete the row again before you press `v`.

## Further reading

- Row access policies: https://docs.snowflake.com/en/user-guide/security-row-intro
- Mapping tables and memoizable functions: https://docs.snowflake.com/en/user-guide/security-row-using
- `ALTER TABLE ... ADD ROW ACCESS POLICY`: https://docs.snowflake.com/en/sql-reference/sql/alter-table
- `POLICY_REFERENCES`: https://docs.snowflake.com/en/sql-reference/functions/policy_references
- Snowflake Scripting in the Python connector: https://docs.snowflake.com/en/developer-guide/snowflake-scripting/running-examples
