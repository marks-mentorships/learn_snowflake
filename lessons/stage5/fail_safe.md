# Fail-safe and retention

Time Travel keeps old data for as long as you ask, up to a limit. After that, permanent tables get one more layer, Fail-safe, that you cannot touch yourself. Both cost storage. This lesson is about choosing how much protection each table needs.

## The lifecycle of changed data

When a row in a permanent table is deleted or changed, the old micro-partitions go through three periods:

1. **Current data.** The live table.
2. **Time Travel.** The retention period of the table. You can query, clone and undrop.
3. **Fail-safe.** 7 days after Time Travel ends. Only Snowflake can recover from it.

After Fail-safe the data is gone for good.

![Changed data in the permanent table ORDERS_RESTORED stays 7 days in Time Travel and then 7 fixed days in Fail-safe that only Snowflake Support can read, while the transient table SCRATCH with retention 0 has neither.](../../images/stage5/fail_safe/lifecycle.png)

## Retention by edition

`DATA_RETENTION_TIME_IN_DAYS` sets the Time Travel period. The limits depend on the edition and the table type:

| Edition | Permanent tables | Transient and temporary tables |
|---|---|---|
| Standard | 0 or 1 day | 0 or 1 day |
| Enterprise and higher | 0 to 90 days | 0 or 1 day |

The default is 1 day everywhere. The course trial is Enterprise, so a permanent table can keep up to 90 days.

You can set retention on the account, a database, a schema or a table. A table takes it from its schema, the schema from its database, and the database from the account, unless you set it lower down:

```sql
ALTER TABLE LEARN_SNOWFLAKE.WORK.ORDERS_RESTORED SET DATA_RETENTION_TIME_IN_DAYS = 7;
```

`SHOW TABLES` shows the result in the `retention_time` column. An account admin can also set `MIN_DATA_RETENTION_TIME_IN_DAYS` on the account. The effective retention is then the larger of the two, so a table set to 0 might still keep a day.

Setting retention to 0 turns Time Travel off for that table. A dropped table with retention 0 cannot be undropped. Changing retention later only affects data still in Time Travel: raising it from 1 to 7 days keeps today's old rows longer, but rows already past the old limit do not come back.

## Fail-safe

Fail-safe is a fixed 7-day period that starts when Time Travel ends. It is:

- **Not configurable.** You cannot shorten it, lengthen it or turn it off on a permanent table.
- **Not for you.** There is no SQL to read it. Recovery means a case with Snowflake Support, on a best-effort basis, and it can take hours to days.
- **Not free.** Data in Fail-safe counts towards your storage bill. Snowsight shows it under Admin, Cost management, Consumption, with the Storage filter.

Treat Fail-safe as a disaster-recovery layer for Snowflake, not a backup you plan around. If you need to get data back yourself after Time Travel, keep longer retention, or use clones or Snowflake backups.

## Transient and temporary tables

Some data does not need that protection: staging tables you rebuild every night, scratch results, intermediate steps of a pipeline. Two table types skip Fail-safe:

| Type | Lives until | Time Travel | Fail-safe |
|---|---|---|---|
| Permanent | dropped | 0 to 90 days (Enterprise) | 7 days |
| Transient | dropped | 0 or 1 day | none |
| Temporary | the session ends | 0 or 1 day | none |

```sql
CREATE TRANSIENT TABLE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.SCRATCH (ID INT)
  DATA_RETENTION_TIME_IN_DAYS = 0;
```

With retention 0 and no Fail-safe, changed or dropped data in `SCRATCH` costs nothing after the change. The other side: once it is gone, nobody can get it back, not even Snowflake.

`SHOW TABLES` shows `TRANSIENT` in the `kind` column. A table cannot be switched between permanent and transient after it is created. To change it, create a new table and copy the rows. A transient schema or database makes every table created in it transient.

Temporary tables are visible only in the session that made them and vanish when it ends. They suit a script that needs a working table for a few minutes.

dbt makes transient tables by default on Snowflake for the same reason: a model is rebuilt from its sources, so Fail-safe on it is storage you pay for and never use. Stage 7 comes back to this.

## Choosing retention

- **Raw data you cannot reload.** Permanent, with longer retention, for example 7 to 30 days.
- **Tables you can rebuild from other tables.** Transient, retention 0 or 1.
- **Scratch tables.** Transient with retention 0, or temporary.
- **Large tables that change a lot.** Each change keeps old micro-partitions for retention plus Fail-safe. Long retention on a table rewritten every hour can cost more storage than the table itself.

## Common pitfalls

- **Retention above 1 day on Standard edition.** The `ALTER` fails. The course trial is Enterprise.
- **Transient with retention 7.** Transient and temporary tables accept only 0 or 1.
- **Recreating a table resets retention.** `CREATE OR REPLACE` makes a new table with the default. That is why re-running "Restore deleted rows" means running this exercise again.
- **IF NOT EXISTS keeps a wrong table.** If `SCRATCH` was first created without `TRANSIENT`, `CREATE TRANSIENT TABLE IF NOT EXISTS` leaves it as it is. Drop it and run the file again.

## Walkthrough

1. Open `exercises/stage5/retention.sql`. Set 7 days on `ORDERS_RESTORED` and create `SCRATCH`. Press `v`.
2. Run `SHOW TABLES IN SCHEMA LEARN_SNOWFLAKE.WORK;` and compare `kind` and `retention_time` across the tables.
3. Try `ALTER TABLE LEARN_SNOWFLAKE.WORK.SCRATCH SET DATA_RETENTION_TIME_IN_DAYS = 7;` and read the error.
