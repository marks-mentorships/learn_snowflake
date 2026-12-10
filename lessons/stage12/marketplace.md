# Listings and the Snowflake Marketplace

A direct share goes to named accounts in your region. A **listing** is the larger package: a share plus a description, usage examples and terms, which can reach accounts in other regions and clouds. A listing can be free or paid, and it can be private (offered to named accounts) or public on the **Snowflake Marketplace**, the catalog of datasets, apps and services that Snowflake accounts can browse and install.

## What a consumer does

For a free listing, the consumer needs `ACCOUNTADMIN`, or a role with the `CREATE DATABASE` and `IMPORT SHARE` privileges. In Snowsight:

1. Go to **Marketplace > Snowflake Marketplace** and find the listing.
2. Select **Get**. If the listing is not yet available in your region, the button says **Request** instead.
3. Optionally name the database and add roles that can use it. Select **Get** again.
4. Select **Open** for an example worksheet, or **Done**.

Snowflake creates a database from the listing, and your roles can query it. It works as a share does: the data stays with the provider, takes no storage in your account, and you pay for the warehouse that queries it. The docs state no price for a free listing, so what you pay is the compute of your own queries.

A **paid** listing needs more: your account must be set up to pay, your role needs the `PURCHASE DATA EXCHANGE LISTING` privilege, and an organization administrator must accept the Provider and Consumer Terms. The docs: "You cannot get access to the listing until these terms are accepted."

## Get one by hand (not graded)

Nothing in this stage checks this step, because the data you pick is yours to choose.

1. Sign in to Snowsight with `ACCOUNTADMIN`, the role the course uses for setup.
2. Open **Marketplace > Snowflake Marketplace** and filter for free listings. Pick one that is small and has a sample query.
3. Select **Get**, accept the defaults and open the example worksheet.
4. Run one query from it on `LEARN_WH`, which has `AUTO_SUSPEND = 60` and a resource monitor.
5. Drop the database when you finish, so the account stays clean: `DROP DATABASE <the name Snowflake gave it>;`.

The trial page does not list Marketplace listings among the features unavailable on trial accounts, and the listing docs state no trial restriction on getting a listing. If the **Get** button is missing or stays disabled in your account, skip this step. The course goes on.

## What a trial can publish

The provider docs are direct: "Trial and Partner Access accounts are not eligible for Snowflake Marketplace listings." They add: "Trial accounts can share data with specified consumers, but not on the Snowflake Marketplace." To publish a listing you need a full Capacity or On Demand account, and an `ORGADMIN` who accepts the combined Provider and Consumer Terms. A Marketplace listing and any paid listing need a provider profile that Snowflake approves; free private listings do not. You cannot be using a reader account.

## Provider Studio and Consumer Hub

The **Marketplace** group in the menu has three pages: **Snowflake Marketplace**, **Consumer Hub** and **Provider Studio**.

- **Provider Studio** is where a provider creates and manages listings: Marketplace listings and listings for specified consumers. Since a January 2026 release note it sits under **Marketplace**. Organizational listings are no longer made there. They are under **Data sharing > Internal sharing**, and the next lesson covers them. A trial cannot publish on the Marketplace, so the course does not use it.
- **Consumer Hub** is the consumer's side of the same group. The docs checked for this lesson do not describe it, so open it in your account to see what it lists.

## Listing or direct share

| | Direct share | Listing |
|---|---|---|
| Regions | the same region only | other regions and clouds too, per the docs |
| Audience | accounts you name | named accounts, or the Marketplace |
| Page for consumers | none | a description, examples and terms |

![a direct share reaches named accounts in the same region, a listing adds a description, examples and terms and reaches other regions, other clouds and the Marketplace, and a trial account can share but cannot publish on the Marketplace.](../../images/stage12/marketplace/share_vs_listing.png)

Pick a direct share for a few accounts in your own region. Pick a listing when the consumer is elsewhere, when you want to describe and document the data, or when you want to sell it.

## Common mistakes

- **Expecting to publish from a trial.** Trial accounts cannot list on the Marketplace.
- **Leaving the imported database around.** It costs no storage, but it clutters the account and its grants stay.
- **Skipping the role.** Without `IMPORT SHARE` and `CREATE DATABASE` the **Get** step fails.

## Further reading

- Access listings as a consumer: https://docs.snowflake.com/en/collaboration/consumer-listings-access
- Become a provider: https://docs.snowflake.com/en/collaboration/provider-becoming
- About Secure Data Sharing: https://docs.snowflake.com/en/user-guide/data-sharing-intro
- Reorganized UI for listings, 2026-01-07: https://docs.snowflake.com/en/release-notes/2026/other/2026-01-07-listings-ui-reorganization
