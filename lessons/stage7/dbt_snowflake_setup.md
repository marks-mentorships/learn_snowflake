# dbt on Snowflake: setup

Stage 6 kept pipelines inside Snowflake with streams, tasks and dynamic tables. dbt is the other common way to transform data in Snowflake: you write each model as a `SELECT`, and dbt works out the order, writes the `CREATE` statements, runs tests and documents the result. If you did the dbt course, the models here will look familiar. The difference is the warehouse: this time dbt talks to your Snowflake account instead of DuckDB.

This stage runs dbt on your machine. The course installs `dbt-core` and `dbt-snowflake` with `uv sync`, and the course dbt project lives in `exercises/stage7/learn_dbt/`.

## The course dbt project

```text
exercises/stage7/learn_dbt/
  dbt_project.yml          name learn_snowflake, staging as views, marts as tables
  profiles.yml             how dbt connects: account, user, key, role, warehouse
  models/staging/
    _sources.yml           where the raw tables are (an exercise)
    stg_customers.sql      rename id to customer_id
    stg_orders.sql         rename id to order_id, user_id to customer_id
    stg_payments.sql       rename id to payment_id, cents to dollars
  models/marts/
    customer_orders.sql    a permanent table (an exercise)
    customer_order_counts_dt.sql   a dynamic table (an exercise)
    orders.sql             an incremental model (an exercise)
```

Each exercise names the one file you edit. The rest ships complete. The staging models are the ones from the dbt course, reading `RAW_CUSTOMERS`, `RAW_ORDERS` and `RAW_PAYMENTS` from Stage 3. The project uses no dbt packages, so it never needs `dbt deps`.

The checker runs dbt for you, from the course folder:

```bash
dbt build --select staging --project-dir exercises/stage7/learn_dbt --profiles-dir exercises/stage7/learn_dbt
```

You can run the same command yourself with `uv run` in front. dbt writes `target/` and `logs/` inside the project folder. The course `.gitignore` ignores them, and `reset` leaves them alone.

## A separate role and a service user

dbt could sign in as you, with `ACCOUNTADMIN`. That is how many projects start, and it is a bad habit for three reasons:

- **Blast radius.** A wrong model, or a wrong `--target`, can replace anything `ACCOUNTADMIN` can see.
- **No MFA prompts in a pipeline.** A scheduler cannot answer an MFA push. A key pair has no password to prompt for.
- **Clear history.** Every query dbt runs shows `LEARN_DBT` as the user in query history, apart from your own work. Two checks in this stage read exactly that.

So the stage makes a role and a user, like `LEARN_READER` and `LEARN_SVC` in Stage 2:

| Object | What it is |
|---|---|
| `LEARN_TRANSFORMER` | The role dbt works as. Reads `RAW`, owns the schemas dbt builds. Granted to `LEARN_ROLE`, so you can use it too. |
| `LEARN_DBT` | `TYPE = SERVICE`, `DEFAULT_ROLE = LEARN_TRANSFORMER`, signs in with its own key pair at `~/.snowflake/keys/learn_dbt.p8`. |

A `SERVICE` user cannot have a password, use SAML single sign-on or enroll in MFA. It signs in with a key pair, OAuth or a programmatic access token.

## What the role needs

```sql
GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER;
GRANT CREATE SCHEMA ON DATABASE LEARN_SNOWFLAKE TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER;
GRANT SELECT ON ALL TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER;
GRANT SELECT ON FUTURE TABLES IN SCHEMA LEARN_SNOWFLAKE.RAW TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON WAREHOUSE LEARN_WH TO ROLE LEARN_TRANSFORMER;
GRANT USAGE ON WAREHOUSE LEARN_WH_LOAD TO ROLE LEARN_TRANSFORMER;
```

- **`CREATE SCHEMA` on the database.** dbt creates the target schema if it is missing (`DBT_DEV` on the first run). The role that creates a schema owns it, and an owner can create tables, views and dynamic tables inside it. So one grant on the database covers `DBT_DEV`, `DBT_CI` and `DBT_PROD`, with no grants per schema.
- **Read on `RAW`, nothing more.** `LEARN_TRANSFORMER` reads the raw data and cannot change it. `RAW` stays at 100 customers, 99 orders and 113 payments.
- **Current and future tables.** A future grant applies only to tables created after it. The three `RAW` tables already exist, so they need `ON ALL TABLES` as well.
- **Two warehouses.** `LEARN_WH` is the default in the profile. One model in the next lesson asks for `LEARN_WH_LOAD`.

The exercise also turns on change tracking for the three `RAW` tables. A dynamic table needs it on its base tables, and only the table owner (`ACCOUNTADMIN`) can turn it on. Stage 6 explained that it adds hidden columns and changes no rows.

## The key pair

The same commands as Stage 2, with a new file name:

```bash
mkdir -p ~/.snowflake/keys && chmod 700 ~/.snowflake/keys
openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out ~/.snowflake/keys/learn_dbt.p8 -nocrypt
chmod 600 ~/.snowflake/keys/learn_dbt.p8
openssl rsa -in ~/.snowflake/keys/learn_dbt.p8 -pubout | grep -v -- '-----' | tr -d '\n'
```

The last command prints the public key body on one line. It goes in `ALTER USER LEARN_DBT SET RSA_PUBLIC_KEY = '...'`. The private key never leaves `~/.snowflake/keys/`. One key per service user means you can rotate or revoke the dbt key without touching `LEARN_SVC`.

## profiles.yml

dbt reads its connection from a profile. The course profile is committed, because it holds no secrets:

```yaml
learn_snowflake:
  target: dev
  outputs:
    dev:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: LEARN_DBT
      authenticator: snowflake_jwt
      private_key_path: "{{ env_var('LEARN_DBT_KEY', env_var('HOME', '') ~ '/.snowflake/keys/learn_dbt.p8') }}"
      role: LEARN_TRANSFORMER
      warehouse: LEARN_WH
      database: LEARN_SNOWFLAKE
      schema: DBT_DEV
      threads: 4
    ci:   # the same, with schema: DBT_CI
    prod: # the same, with schema: DBT_PROD
```

- `env_var('SNOWFLAKE_ACCOUNT')` reads the account from your shell, so the file is the same for everyone. dbt stops with `Env var required but not provided` if it is not set.
- `authenticator: snowflake_jwt` with `private_key_path` is key-pair sign-in. dbt signs a short-lived token with the private key and Snowflake checks it against `RSA_PUBLIC_KEY`.
- `private_key_path` defaults to `~/.snowflake/keys/learn_dbt.p8`. dbt opens the path as written and does not expand `~`, so the default is built from `HOME`. Set `LEARN_DBT_KEY` to use a key somewhere else.
- `threads: 4` lets dbt build up to four independent models at once on the same warehouse.
- The three targets differ only in `schema`. `--target ci` builds the same models into `DBT_CI`.

![Local dbt reads profiles.yml, signs a JWT with learn_dbt.p8 as the service user LEARN_DBT and works as LEARN_TRANSFORMER, which reads RAW and owns DBT_DEV, DBT_CI and DBT_PROD.](../../images/stage7/dbt_snowflake_setup/dbt_signin.png)

### Finding the account identifier

Use the same value as `account` under `[learn]` in `~/.snowflake/connections.toml`. If you need to look it up, in Snowsight open the account menu at the bottom left and choose **Account details**, or run:

```sql
SELECT CURRENT_ORGANIZATION_NAME() || '-' || CURRENT_ACCOUNT_NAME();
```

Then, in the terminal you start `snowflake-learn` from:

```bash
export SNOWFLAKE_ACCOUNT=myorg-myaccount
```

The checker passes your environment to dbt, so this one line is all dbt needs.

## Sources and staging

`_sources.yml` tells dbt where the raw tables are:

```yaml
version: 2

sources:
  - name: raw
    database: LEARN_SNOWFLAKE
    schema: RAW
    tables:
      - name: raw_customers
      - name: raw_orders
      - name: raw_payments
```

A staging model then reads `{{ source('raw', 'raw_orders') }}`, which dbt turns into `LEARN_SNOWFLAKE.RAW.raw_orders`. Snowflake folds unquoted names to upper case, so that is `RAW_ORDERS`. The staging models are views (set in `dbt_project.yml`): cheap to build, always current, no storage.

`dbt build` runs models and their tests in dependency order. `--select staging` picks every model in the `staging` folder, because dbt matches the folder name in each model's path.

## Common pitfalls

- **Signing dbt in as yourself.** It works until a model replaces something it should not. Use the service user.
- **Only a future grant on `RAW`.** The tables that already exist stay unreadable. Grant `ON ALL TABLES` too.
- **`~` in the key path.** dbt passes the path to the file system as written. Use a full path or `HOME`.
- **`SNOWFLAKE_ACCOUNT` set in another terminal.** The checker sees the environment of the terminal that started `snowflake-learn`.
- **A `-----` line in `RSA_PUBLIC_KEY`.** Paste only the body, on one line.

## Walkthrough

1. Make the key pair. Open `exercises/stage7/dbt_user.sql`, paste the public key and finish the file. Press `v`.
2. Run `export SNOWFLAKE_ACCOUNT=...` and start `snowflake-learn` from that terminal.
3. Open `exercises/stage7/learn_dbt/models/staging/_sources.yml` and declare the source. Press `v`: dbt builds the three staging views in `DBT_DEV`.
4. Run `SELECT * FROM LEARN_SNOWFLAKE.DBT_DEV.STG_ORDERS LIMIT 10;` and `SHOW SCHEMAS IN DATABASE LEARN_SNOWFLAKE;`. `DBT_DEV` is owned by `LEARN_TRANSFORMER`.

## Further reading

- dbt-snowflake profile and key-pair fields: https://docs.getdbt.com/docs/core/connect-data-platform/snowflake-setup
- Sources in dbt: https://docs.getdbt.com/docs/build/sources
- Key-pair authentication: https://docs.snowflake.com/en/user-guide/key-pair-auth
- Service users (`TYPE = SERVICE`): https://docs.snowflake.com/en/sql-reference/sql/create-user
- Future grants and `GRANT ... ON ALL`: https://docs.snowflake.com/en/sql-reference/sql/grant-privilege
