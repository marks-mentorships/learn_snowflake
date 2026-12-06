## Hint 1

Two statements after the `USE` lines: a `CREATE SCHEMA ... CLONE` and a `DELETE` on the clone.

A clone is a new schema whose tables point at the same micro-partitions as the source. It is ready in seconds and costs no storage until one side changes. Changes on one side never show on the other.

This exercise needs `RAW_ORDERS` with 99 rows. If it is missing, run `snowflake-learn catch-up 3`.

## Hint 2

The shape of the file:

```sql
CREATE SCHEMA IF NOT EXISTS LEARN_SNOWFLAKE.RAW_DEV CLONE ...;

DELETE FROM LEARN_SNOWFLAKE.RAW_DEV.RAW_ORDERS WHERE ...;
```

`IF NOT EXISTS` goes before the new name, and `CLONE` and the source come after it. Name the clone in the `DELETE`, not `RAW`: the second check makes sure `RAW` still has 99 rows.

## Hint 3

The full file after the `USE` lines:

```sql
CREATE SCHEMA IF NOT EXISTS LEARN_SNOWFLAKE.RAW_DEV CLONE LEARN_SNOWFLAKE.RAW;

DELETE FROM LEARN_SNOWFLAKE.RAW_DEV.RAW_ORDERS WHERE ID <= 10;
```

`RAW_DEV.RAW_ORDERS` has 89 rows and `RAW.RAW_ORDERS` keeps 99. A second run keeps the clone, and the `DELETE` finds nothing left with `ID <= 10`.

If `RAW.RAW_ORDERS` is not 99, the `DELETE` ran on `RAW`: run `snowflake-learn catch-up 3` to reload it. If `RAW_DEV.RAW_ORDERS` is not 89, the clone was made from a `RAW` that did not have 99 rows. Run `DROP SCHEMA LEARN_SNOWFLAKE.RAW_DEV;` and run the file again. `SHOW STAGES IN SCHEMA LEARN_SNOWFLAKE.RAW_DEV;` returns nothing: the internal stage `LANDING` is not cloned without `INCLUDE INTERNAL STAGES`.
