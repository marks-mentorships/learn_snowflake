## Hint 1

One YAML block under `version: 2`: a `sources:` list with one source. The staging models already call `{{ source('raw', 'raw_orders') }}` and the other two, so the source must be named `raw` and list exactly those three tables.

Before you press `v`, set the account for dbt in the terminal you run `snowflake-learn` from:

```bash
export SNOWFLAKE_ACCOUNT=myorg-myaccount
```

Use the same account identifier as `[learn]` in `~/.snowflake/connections.toml`. `LEARN_DBT_KEY` is only needed if your key is not at `~/.snowflake/keys/learn_dbt.p8`.

## Hint 2

The shape of the file:

```yaml
version: 2

sources:
  - name: raw
    database: ...
    schema: ...
    tables:
      - name: raw_customers
      - ...
```

`database` and `schema` tell dbt where the tables are. Without them, dbt looks in the target's database and a schema named after the source, `raw`, which happens to match here, but only by luck. Snowflake folds unquoted names to upper case, so `raw_orders` finds `RAW_ORDERS`.

## Hint 3

The full file:

```yaml
version: 2

sources:
  - name: raw
    database: LEARN_SNOWFLAKE
    schema: RAW
    tables:
      - name: raw_customers
      - name: raw_orders
        columns:
          - name: id
            data_tests:
              - unique
              - not_null
      - name: raw_payments
```

The two tests on `raw_orders.id` are optional: `dbt build` runs them along with the models, and they show that `build` tests as it goes.

`dbt build --select staging` makes three views in `LEARN_SNOWFLAKE.DBT_DEV`. dbt creates `DBT_DEV` on the first run, which is why `LEARN_TRANSFORMER` needs `CREATE SCHEMA` on the database. `STG_ORDERS` has the 99 orders.

If dbt says `Env var required but not provided: 'SNOWFLAKE_ACCOUNT'`, export it as in hint 1 and start `snowflake-learn` again from that terminal. If it says `JWT token is invalid`, the public key on `LEARN_DBT` does not match `~/.snowflake/keys/learn_dbt.p8`: run "Create the dbt role and service user" again with the key printed from that file. If it says `does not exist or not authorized` for `RAW_ORDERS`, run that exercise again so the `SELECT` grants are in place. To see the full output, run the command the checker prints from the course folder.
