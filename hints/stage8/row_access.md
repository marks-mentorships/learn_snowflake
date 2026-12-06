## Hint 1

Seven statements after the `USE` lines: two `CREATE TABLE IF NOT EXISTS`, a `MERGE` that adds the mapping row only when it is missing, a `CREATE ROW ACCESS POLICY`, an `EXECUTE IMMEDIATE` block that adds the policy to the table, and two `GRANT`s: `USAGE` on the schema `WORK` and `SELECT` on `ORDERS_GOV`.

A row access policy returns a `BOOLEAN` for each row. Snowflake keeps the rows where it returns `TRUE`. The policy's argument is the value of the column you name when you add it to the table, here `STATUS`.

The policy runs with its owner's rights, so the subquery on `STATUS_ACCESS` works even though `LEARN_READER` cannot read that table. `CURRENT_ROLE()` inside it is still the role of the person running the query.

## Hint 2

The shape of the policy and the block:

```sql
CREATE ROW ACCESS POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS
  AS (order_status STRING) RETURNS BOOLEAN ->
  CURRENT_ROLE() <> 'LEARN_READER'
  OR EXISTS (
    SELECT 1 FROM LEARN_SNOWFLAKE.WORK.STATUS_ACCESS
    WHERE ROLE_NAME = CURRENT_ROLE() AND STATUS = order_status
  );

EXECUTE IMMEDIATE $$
DECLARE
  attached INTEGER;
BEGIN
  SELECT COUNT(*) INTO :attached
    FROM TABLE(LEARN_SNOWFLAKE.INFORMATION_SCHEMA.POLICY_REFERENCES(
      REF_ENTITY_NAME => '...', REF_ENTITY_DOMAIN => 'table'))
    WHERE POLICY_NAME = 'ORDERS_BY_STATUS';
  IF (attached = 0) THEN
    ALTER TABLE ... ADD ROW ACCESS POLICY ... ON (STATUS);
  END IF;
END;
$$;
```

The argument is `order_status`, not `status`. In `STATUS = status` both names would mean the mapping table's column, the condition would always be true, and `LEARN_READER` would see all 99 orders.

`snowflake-learn` runs the file through the Python connector, which needs a Snowflake Scripting block wrapped in `EXECUTE IMMEDIATE $$ ... $$`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_GOV AS
SELECT * FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

CREATE TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.STATUS_ACCESS (
  ROLE_NAME STRING,
  STATUS STRING
);

MERGE INTO LEARN_SNOWFLAKE.WORK.STATUS_ACCESS AS t
USING (SELECT 'LEARN_READER' AS ROLE_NAME, 'completed' AS STATUS) AS s
  ON t.ROLE_NAME = s.ROLE_NAME AND t.STATUS = s.STATUS
WHEN NOT MATCHED THEN INSERT (ROLE_NAME, STATUS) VALUES (s.ROLE_NAME, s.STATUS);

CREATE ROW ACCESS POLICY IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS
  AS (order_status STRING) RETURNS BOOLEAN ->
  CURRENT_ROLE() <> 'LEARN_READER'
  OR EXISTS (
    SELECT 1 FROM LEARN_SNOWFLAKE.WORK.STATUS_ACCESS
    WHERE ROLE_NAME = CURRENT_ROLE() AND STATUS = order_status
  );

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

GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO ROLE LEARN_READER;
GRANT SELECT ON TABLE LEARN_SNOWFLAKE.WORK.ORDERS_GOV TO ROLE LEARN_READER;
```

67 of the 99 orders in `raw_orders.csv` are `completed`, so `LEARN_READER` counts 67 and `ACCOUNTADMIN` counts 99.

The file is safe to run again: the tables and the policy are created only if missing, the `MERGE` inserts nothing when the row is there, repeating a grant changes nothing, and the block skips the `ALTER TABLE` when `POLICY_REFERENCES` already lists the policy.

If `LEARN_READER` sees 0 rows, compare the mapping row with the data: statuses are lower case, `'completed'`. If it sees 99, check the argument name in `GET_DDL('POLICY', 'LEARN_SNOWFLAKE.WORK.ORDERS_BY_STATUS')`, and fix a wrong body with `ALTER ROW ACCESS POLICY ... SET BODY -> ...`.
