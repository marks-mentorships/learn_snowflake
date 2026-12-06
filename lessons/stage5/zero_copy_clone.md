# Zero-copy cloning

Testing a change against production data usually means copying it first, which takes time and doubles the storage. In Snowflake, `CLONE` makes a full copy of a table, schema or database in seconds and uses no extra storage until something changes.

## How a clone works

A table is a list of micro-partitions. A clone is a new table that starts with the same list. No data is copied, only metadata, which is why it is fast even for terabytes.

From then on the two are independent:

- A `DELETE`, `UPDATE` or `INSERT` on the clone writes new micro-partitions that belong only to the clone.
- A change on the source writes micro-partitions that belong only to the source.
- Neither side ever sees the other's changes.

Storage grows only for the micro-partitions that are new on either side. A clone of a 1 TB table whose changes touch 1% of its micro-partitions costs about 10 GB of extra storage.

![After the clone, RAW and RAW_DEV read the same micro-partitions with 99 rows; the DELETE on RAW_DEV writes new micro-partitions with 89 rows that only the clone sees.](../../images/stage5/zero_copy_clone/shared_partitions.png)

## Cloning a schema

```sql
CREATE SCHEMA IF NOT EXISTS LEARN_SNOWFLAKE.RAW_DEV CLONE LEARN_SNOWFLAKE.RAW;
```

`RAW_DEV` now has its own `RAW_CUSTOMERS`, `RAW_ORDERS`, `RAW_PAYMENTS` and `ORDER_EVENTS`, with the same rows as `RAW`. The exercise then deletes 10 orders from the clone:

```sql
DELETE FROM LEARN_SNOWFLAKE.RAW_DEV.RAW_ORDERS WHERE ID <= 10;
```

`RAW_DEV.RAW_ORDERS` has 89 rows and `RAW.RAW_ORDERS` still has 99. `IF NOT EXISTS` works with `CLONE` and keeps the file safe to run again: a second run keeps the clone, and the `DELETE` finds no rows left with `ID <= 10`. `CREATE OR REPLACE SCHEMA ... CLONE` would throw away the clone and make a fresh one, which is what you want for a CI copy that should match production each time. The two clauses cannot be used together.

The same syntax works for one table and for a whole database:

```sql
CREATE TABLE LEARN_SNOWFLAKE.WORK.ORDERS_COPY CLONE LEARN_SNOWFLAKE.RAW.RAW_ORDERS;
CREATE DATABASE LEARN_SNOWFLAKE_DEV CLONE LEARN_SNOWFLAKE;
```

## Cloning the past

A clone takes `AT` and `BEFORE` like a query does, so it can copy an object as it was earlier:

```sql
CREATE SCHEMA LEARN_SNOWFLAKE.RAW_YESTERDAY CLONE LEARN_SNOWFLAKE.RAW AT(OFFSET => -86400);
```

This is the quickest way to recover a whole schema after a bad deployment: clone it from before the deployment, check it, then swap it in. It fails if a table in the schema has a shorter retention than the point you ask for. `IGNORE TABLES WITH INSUFFICIENT DATA RETENTION` skips those tables instead.

## What a schema or database clone copies

A clone of a database or schema includes the child objects that exist when it runs: tables, views, file formats, sequences, streams, tasks and more. Some things are different or missing:

- **Internal named stages are not cloned by default.** `LANDING` in `RAW` is an internal named stage, so `RAW_DEV` has no `LANDING`. Add `INCLUDE INTERNAL STAGES` to clone them. Even then, files are copied only from stages with a directory table. A stage without one is cloned empty.
- **Table stages are empty.** Each cloned table gets its own table stage, without the source's files.
- **Pipes on internal stages are not cloned.** Only pipes that load from external stages (S3, GCS, Azure) come along, and they do not load anything until you resume them.
- **Tasks are suspended.** Cloned tasks do not run until you resume them, so a dev clone does not start writing on a schedule.
- **Tasks are not cloned from the past.** A schema or database cloned with `AT` or `BEFORE` has no tasks. A clone of the current state does.
- **Streams lose their pending rows.** Unconsumed changes in a stream are not available in the clone.
- **Load history is not cloned.** `COPY INTO` on a cloned table can load files again that the source already loaded.
- **External tables are not cloned.**
- **Grants.** Privileges on the child objects come along. Privileges on the cloned schema or database itself do not: grant `USAGE` on the new container again.

## What clones are good for

- **Development copies.** A developer clones production, tries a change and drops the clone. Stage 7 builds dbt models in a clone for CI this way.
- **Testing a migration.** Run the migration on a clone of the database first.
- **Point-in-time copies.** Clone with `AT` before a risky load, so you can compare or roll back.

A clone still costs storage once it diverges, and it keeps its own Time Travel history. Drop clones you no longer need.

## Common pitfalls

- **Deleting from the source.** The `DELETE` names `RAW_DEV`. The checker also counts `RAW` to make sure it still has 99 rows.
- **Expecting the stage.** `SHOW STAGES IN SCHEMA LEARN_SNOWFLAKE.RAW_DEV;` returns nothing. Load into a clone from the source's stage, or clone with `INCLUDE INTERNAL STAGES`.
- **Cloning a changed source.** `IF NOT EXISTS` keeps an old clone. If `RAW` was reloaded after the clone, drop `RAW_DEV` and clone again.
- **Forgetting the container grant.** A role that read `RAW` cannot read `RAW_DEV` until it has `USAGE` on `RAW_DEV`.

## Walkthrough

1. Open `exercises/stage5/clone_schema.sql`. Clone `RAW` to `RAW_DEV` and delete orders 1 to 10 from the clone. Press `v`: 89 and 99.
2. Run `SHOW TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW_DEV;` and `SHOW STAGES IN SCHEMA LEARN_SNOWFLAKE.RAW_DEV;`. The tables are there, the stage is not.
3. Run `SHOW FILE FORMATS IN SCHEMA LEARN_SNOWFLAKE.RAW_DEV;`. The file formats came along.
