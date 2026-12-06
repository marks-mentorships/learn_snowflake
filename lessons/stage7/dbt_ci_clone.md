# CI on a zero-copy clone

Before a change to a dbt model reaches `DBT_PROD`, you want to see it build and pass its tests on real data. That is continuous integration (CI): every pull request builds the changed models somewhere safe. Building the whole project from scratch for each pull request is slow and costs warehouse time. Snowflake's zero-copy clone, from Stage 5, gives a faster start: a full copy of the existing models in seconds, with no data copied.

## The pattern

1. Clone the schema the models already live in into a CI schema.
2. Build only the models the pull request changed, plus everything downstream of them, into the clone.
3. Run their tests there. Throw the clone away afterwards, or replace it on the next run.

Unchanged models are already in the clone, so dbt does not rebuild them, and the changed ones read their inputs from the clone as if they were in production.

## Cloning DBT_DEV

```sql
CREATE OR REPLACE SCHEMA LEARN_SNOWFLAKE.DBT_CI
  CLONE LEARN_SNOWFLAKE.DBT_DEV;
```

A schema clone copies the schema's tables, views and dynamic tables together. The tables share storage with `DBT_DEV` until one side changes, so the clone is nearly free. `CREATE OR REPLACE` is the right choice here, unlike in the catch-up files: `DBT_CI` is a throwaway copy, and each CI run should start from a fresh one.

Things to know about what the clone holds:

- **Dynamic tables start suspended.** Snowflake suspends every cloned dynamic table, so the copy of `CUSTOMER_ORDER_COUNTS_DT` costs no refreshes. `ALTER DYNAMIC TABLE ... RESUME` would start it.
- **Fully qualified names still point at the source.** dbt writes every reference in full, for example `LEARN_SNOWFLAKE.DBT_DEV.stg_orders`. Inside the clone, the copy of a view or dynamic table that names `DBT_DEV` still reads from `DBT_DEV`. Models that dbt rebuilds in `DBT_CI` are compiled for the `ci` target, so they read from `DBT_CI`.
- **Transient tables stay transient.** A clone keeps the table kind.

## Who owns the clone

The role that runs `CREATE ... CLONE` owns the new schema. Here that is `ACCOUNTADMIN`. The objects inside are different: a schema clone keeps the privileges that were granted on each child object, ownership included. So `DBT_CI.ORDERS` and the views are still owned by `LEARN_TRANSFORMER`, and `SHOW OBJECTS IN SCHEMA LEARN_SNOWFLAKE.DBT_CI` shows it in the `owner` column. (Pipes are the exception: the cloning role owns cloned pipes. The course has none.)

dbt, signed in as `LEARN_DBT` with `LEARN_TRANSFORMER`, needs more than the tables. To merge into `ORDERS` it first creates a temporary view, `orders__dbt_tmp`, in the same schema, and that needs the schema. So the schema changes hands:

```sql
GRANT OWNERSHIP ON SCHEMA LEARN_SNOWFLAKE.DBT_CI
  TO ROLE LEARN_TRANSFORMER COPY CURRENT GRANTS;
```

`COPY CURRENT GRANTS` keeps the grants already on the schema. A `GRANT OWNERSHIP` with neither `COPY` nor `REVOKE CURRENT GRANTS` fails when the object has grants on it. `ACCOUNTADMIN` can run it because it holds `MANAGE GRANTS`.

The clone does not copy grants on the schema itself, only on the objects in it. In a real setup you would also grant `USAGE` on the CI schema to whoever reviews the results.

## Building into the clone

The `ci` target in `profiles.yml` is the `dev` target with `schema: DBT_CI`:

```bash
dbt build --select orders --target ci --project-dir exercises/stage7/learn_dbt --profiles-dir exercises/stage7/learn_dbt
```

`ORDERS` already exists in `DBT_CI`, cloned from `DBT_DEV`, so the incremental model takes its merge path: it selects orders from the latest date on and merges them in. The table keeps its 99 rows, and query history shows `merge into ... dbt_ci.orders` by `LEARN_DBT`. Without the clone, the first CI build would create every table from scratch.

![CREATE OR REPLACE SCHEMA DBT_CI CLONE DBT_DEV copies all six models without copying data, and dbt build --select orders --target ci merges into the cloned orders, which keeps 99 rows.](../../images/stage7/ci_clone/ci_clone.png)

## Building only what changed: state and defer

The exercise builds one model by name. A real CI job picks the models from the change itself, with two dbt features that both read a **manifest**, the `target/manifest.json` that every dbt run writes:

- **`--select state:modified+`** compares the project with the manifest from the last production run, given with `--state path/to/prod/artifacts`. `state:modified` picks models whose SQL or config changed. The `+` adds everything downstream of them, because a changed model can break the models that read it.
- **`--defer`** handles the models you did not select. When a selected model `ref`s an unselected one that does not exist in the CI schema, dbt points the `ref` at the production object from the manifest instead.

```bash
dbt build --select state:modified+ --defer --state prod-artifacts/ --target ci
```

![When stg_orders changes, state:modified+ selects it and the three marts that read it, and --defer points the unselected stg_customers at DBT_PROD.](../../images/stage7/dbt_ci_clone/state_defer.png)

Clone and defer solve the same problem in two ways. Defer reads unchanged models from production in place. A clone copies them next to the changed ones, which also suits incremental models: an incremental model needs its own existing table to merge into, and the clone gives it one with real history. Many teams use both: clone production into the CI schema, then build `state:modified+`.

## Common pitfalls

- **Leaving the clone with `ACCOUNTADMIN`.** dbt fails to create its temporary relations in a schema its role does not own.
- **Expecting the clone to follow production.** A clone is a copy at one moment. Re-clone at the start of each CI run.
- **Resuming cloned dynamic tables.** They would refresh on the CI warehouse for nothing. Leave them suspended.
- **Building everything in CI.** It works, but it is slow and costs warehouse time. Select what changed.
- **Running CI against production.** `--target ci` writes to `DBT_CI`. Check the target before any `build`.

## Walkthrough

1. Open `exercises/stage7/ci_clone.sql`. Clone `DBT_DEV` to `DBT_CI` and give the schema to `LEARN_TRANSFORMER`. Press `v`. The checker runs the file, then `dbt build --select orders --target ci`.
2. Run `SHOW OBJECTS IN SCHEMA LEARN_SNOWFLAKE.DBT_CI;` and read the `owner` column.
3. Run `SHOW DYNAMIC TABLES IN SCHEMA LEARN_SNOWFLAKE.DBT_CI;`. The cloned `CUSTOMER_ORDER_COUNTS_DT` is suspended.
4. Open `exercises/stage7/learn_dbt/target/manifest.json` and find the `orders` node: it is what `--state` and `--defer` read.

## Further reading

- Cloning and access control: https://docs.snowflake.com/en/user-guide/object-clone
- Cloned dynamic tables start suspended: https://docs.snowflake.com/en/user-guide/dynamic-tables/cloning
- `GRANT OWNERSHIP` and `COPY CURRENT GRANTS`: https://docs.snowflake.com/en/sql-reference/sql/grant-ownership
- The `state:` selector: https://docs.getdbt.com/reference/node-selection/methods
- Defer: https://docs.getdbt.com/reference/node-selection/defer
