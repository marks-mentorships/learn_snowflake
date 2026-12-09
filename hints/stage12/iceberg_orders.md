## Hint 1

Three statements after the `USE` lines: a `CREATE ICEBERG TABLE IF NOT EXISTS` with the four columns, an `INSERT ... SELECT` from `RAW_ORDERS` that does nothing when the table already has a row, and the `SELECT COUNT(*)`.

The two Iceberg clauses go after the column list: `CATALOG = 'SNOWFLAKE'` says Snowflake keeps the table's metadata pointer, and `EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED'` says the files live on Snowflake storage. The docs show `IF NOT EXISTS` in the plain `CREATE ICEBERG TABLE` syntax and not in the CTAS syntax, which is why the rows come in a second statement.

## Hint 2

The shape of the table:

```sql
CREATE ICEBERG TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG (
  ID INTEGER, USER_ID INTEGER, ORDER_DATE DATE, STATUS VARCHAR
)
  CATALOG = 'SNOWFLAKE'
  EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED';
```

For the rows, a plain `INSERT INTO ... SELECT ... FROM RAW_ORDERS` would add 99 more on every run. Add a `WHERE NOT EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG)` to the `SELECT`: it is true only while the table has no row, so the second run inserts nothing.

The last statement counts the rows of `ORDERS_ICEBERG` and names the column `N`.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE ICEBERG TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG (
  ID INTEGER, USER_ID INTEGER, ORDER_DATE DATE, STATUS VARCHAR
)
  CATALOG = 'SNOWFLAKE'
  EXTERNAL_VOLUME = 'SNOWFLAKE_MANAGED';

INSERT INTO LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG
  SELECT ID, USER_ID, ORDER_DATE, STATUS
  FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS
  WHERE NOT EXISTS (SELECT 1 FROM LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG);

SELECT COUNT(*) AS N FROM LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG;
```

To see the table the way the check does:

```
SHOW ICEBERG TABLES LIKE 'ORDERS_ICEBERG' IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The column `catalog_name` shows `SNOWFLAKE`, and that is the value the check reads. The column `external_volume_name` names the volume.

If the run says the table cannot be created because of a column type, check that the four columns are `INTEGER`, `INTEGER`, `DATE` and `VARCHAR`: they match `RAW_ORDERS`.

If the count is 198 or more, an earlier version of the file inserted without the guard. Run `DELETE FROM LEARN_SNOWFLAKE.WORK.ORDERS_ICEBERG;` once, then run the file again.
