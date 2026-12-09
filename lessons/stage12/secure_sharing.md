# Secure data sharing

Secure Data Sharing lets one Snowflake account give another account read access to its data without copying it. Nothing is exported, loaded or sent: the second account queries the first account's data in place. This lesson is about how that works and what it costs. You build no share in this stage, because a share needs a second account, so the SQL below is a read-only example. The graded exercise comes in the lesson after next, with Iceberg.

## The words

- **Provider**: the account that shares data. The docs: "the account that shares data is called a provider."
- **Share**: a named Snowflake object that holds everything needed to share a database. A new share is an empty container. The provider adds objects to it, then chooses which accounts may use it.
- **Consumer**: any account that creates a database from a share. That database is read-only, and the consumer queries it like any other.
- **Reader account**: an account the provider creates, for a consumer that has no Snowflake account. The provider owns it.

## What goes into a share

For a direct grant, the docs list: tables, external tables, secure views, secure materialized views and secure UDFs. The docs' introduction also lists Snowflake-managed Apache Iceberg tables, such as the one the exercise in this stage builds.

A plain view is not on that list. By default, a share accepts only secure objects: the docs give `SECURE_OBJECTS_ONLY = TRUE` as the default. A share created with `SECURE_OBJECTS_ONLY = FALSE` can also hold regular views, and the docs still advise: "When possible, use secure views to enforce the security of your data." To share a join, an aggregate or a filter of your tables, put it in a **secure view**. A secure view hides its definition from the consumer, and the consumer sees the rows the view returns and nothing else. Streams cannot be shared directly.

## Nothing is copied

The docs say that "no actual data is copied or transferred between accounts." Shared data "does not take up any storage in a consumer account", so the consumer pays no storage for it. The only charges to consumers are for the compute resources (virtual warehouses) used to query the imported data. When the provider updates a table, the consumer sees the new rows on the next query, because there is only one copy.

## A share in SQL (read-only example)

On a provider account, with a role that holds the global `CREATE SHARE` privilege. Do not run this block in your trial: a share is an account-level object, so the database drop in `reset` would not remove it. If you do run it, finish with `DROP SHARE ORDERS_SHARE;`.

```sql
CREATE SECURE VIEW LEARN_SNOWFLAKE.WORK.ORDERS_PUBLIC AS
  SELECT ID, ORDER_DATE, STATUS FROM LEARN_SNOWFLAKE.RAW.RAW_ORDERS;

CREATE SHARE ORDERS_SHARE;
GRANT USAGE ON DATABASE LEARN_SNOWFLAKE TO SHARE ORDERS_SHARE;
GRANT USAGE ON SCHEMA LEARN_SNOWFLAKE.WORK TO SHARE ORDERS_SHARE;
GRANT SELECT ON VIEW LEARN_SNOWFLAKE.WORK.ORDERS_PUBLIC TO SHARE ORDERS_SHARE;
ALTER SHARE ORDERS_SHARE ADD ACCOUNTS = <organization_name>.<consumer_account_name>;
```

On the consumer account, with a role that holds `CREATE DATABASE`:

```sql
CREATE DATABASE ORDERS_FROM_PROVIDER FROM SHARE <provider_organization>.<provider_account>.ORDERS_SHARE;
GRANT IMPORTED PRIVILEGES ON DATABASE ORDERS_FROM_PROVIDER TO ROLE LEARN_ROLE;
```

`IMPORTED PRIVILEGES` is how a consumer opens the shared database to its own roles. The view hides `USER_ID`, which the provider chose not to share. The course does not run this block, and `RAW` stays as it is.

![a provider puts a secure view of RAW_ORDERS into the share ORDERS_SHARE and the consumer account builds a read-only database from it, with no copy of the data; a plain view is refused by a default share, and this is a read-only example the course never runs.](../../images/stage12/secure_sharing/share_flow.png)

## Same region only

A direct share works only with accounts in the same region. To share across regions or clouds, the docs point to **listings**, the next lesson.

## Reader accounts

A reader account is for a consumer without a Snowflake account. You create one with `CREATE MANAGED ACCOUNT ... TYPE = READER`, as `ACCOUNTADMIN` or a role with the global `CREATE ACCOUNT` privilege. Provisioning can take up to five minutes, and then you add it to a share.

Two rules to know:

- **The provider pays.** The docs: "The provider account pays for all credits consumed by warehouses in the reader account." Warehouses there can consume an unlimited number of credits, so the docs recommend a resource monitor.
- **It is mainly for reading.** Users cannot run `INSERT`, `UPDATE`, `DELETE` or `MERGE`, or `COPY INTO <table>`.

## What a trial account can share

A trial account is a normal account for this. The provider docs say: "Trial accounts can share data with specified consumers, but not on the Snowflake Marketplace." The trial page's list of features not available on trial accounts names external network access, hybrid tables, outbound private connectivity, Snowflake Openflow and Duo for multi-factor authentication. It does not name data sharing. The sharing docs add that provider sharing is enabled by default for most accounts, not all, and that you contact Snowflake Support if sharing fails.

A share needs a consumer account in the same region, which a single learner rarely has, so the course makes you build none.

## Common mistakes

- **Adding a plain view to a default share.** The grant fails, because a share accepts only secure objects unless it was created with `SECURE_OBJECTS_ONLY = FALSE`. Make the view secure.
- **Thinking the consumer holds a copy.** There is one copy, in the provider's account.
- **Forgetting that reader accounts bill the provider.** Put a resource monitor on every warehouse in one.
- **Sharing across regions with a direct share.** It works only within a region. Use a listing.

## Further reading

- About Secure Data Sharing: https://docs.snowflake.com/en/user-guide/data-sharing-intro
- Create and configure shares: https://docs.snowflake.com/en/user-guide/data-sharing-gs
- Manage reader accounts: https://docs.snowflake.com/en/user-guide/data-sharing-reader-create
- Trial accounts: https://docs.snowflake.com/en/user-guide/admin-trial-account
