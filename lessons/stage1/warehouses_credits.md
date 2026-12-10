# Warehouses and credits

A virtual warehouse is the compute that runs your SQL. It is the part of Snowflake you pay for by the second, so most cost control starts here.

## Size and credits

Each warehouse has a size. Each size up doubles the credits it uses per hour.

| Size | Credits per hour |
|---|---|
| X-Small | 1 |
| Small | 2 |
| Medium | 4 |
| Large | 8 |
| X-Large | 16 |
| 2X-Large | 32 |

The table is for standard first-generation warehouses. Bigger sizes keep doubling, up to 6X-Large at 512.

A bigger warehouse has more compute, so a large query usually finishes sooner. A small query does not get faster just because the warehouse is bigger. You pay more for no gain.

## How billing works

- Billing is per second while the warehouse runs.
- Every time a warehouse starts or resumes, you pay for at least 60 seconds.
- A suspended warehouse bills nothing.

An X-Small warehouse that runs for 10 minutes uses about 0.17 credits. A Small warehouse for the same 10 minutes uses about 0.33.

![X-Small uses 1 credit per hour, Small 2, Medium 4 and Large 8, and a 10 second query is billed for 60 seconds.](../../images/stage1/warehouses_credits/size_credits.png)

## Auto-suspend and auto-resume

Two properties keep an idle warehouse from billing:

- `AUTO_SUSPEND` is the number of idle seconds before the warehouse stops. The course uses 60.
- `AUTO_RESUME = TRUE` starts the warehouse again when a query arrives.

Do not set a very low value like 1 or 5 seconds. Each resume costs at least 60 seconds, and the warehouse cache is lost when it suspends.

## Properties you set in SQL

Create the warehouse, then use `ALTER` to set the properties. The end state is the same every time you run the file:

```sql
CREATE WAREHOUSE IF NOT EXISTS LEARN_WH_LOAD
  WAREHOUSE_SIZE = SMALL
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;

ALTER WAREHOUSE LEARN_WH_LOAD SET WAREHOUSE_SIZE = SMALL;
```

`INITIALLY_SUSPENDED = TRUE` means a new warehouse does not start billing until the first query. Avoid `CREATE OR REPLACE WAREHOUSE`. It drops every property you set before.

You can resize a warehouse at any time, even while it runs. A running query keeps its old resources. New and queued queries use the new size.

## Guardrails

Two settings stop a bad day from becoming an expensive one.

**Resource monitors.** A resource monitor sets a credit quota. At a percentage of the quota it can notify you, and at a higher one it can suspend every warehouse attached to it. A monitor does nothing until you attach it:

```sql
ALTER WAREHOUSE LEARN_WH_LOAD SET RESOURCE_MONITOR = LEARN_MONITOR;
```

A query that is already running can finish after a plain suspend. A monitor counts credits from the warehouse and from the cloud services that support it. A warehouse-level monitor cannot stop cloud services costs.

**Statement timeout.** `STATEMENT_TIMEOUT_IN_SECONDS` stops any single statement that runs longer than the limit. The default is 172800 seconds, which is two days. A runaway query on a large warehouse can burn a lot of credits in that time. Set a lower limit on the warehouse:

```sql
ALTER WAREHOUSE LEARN_WH_LOAD SET STATEMENT_TIMEOUT_IN_SECONDS = 600;
```

The timeout counts all of the statement's time, including queueing.

Read it back with:

```sql
SHOW PARAMETERS LIKE 'STATEMENT_TIMEOUT_IN_SECONDS' IN WAREHOUSE LEARN_WH_LOAD;
```

## Adaptive warehouses

A standard warehouse has a size. An **adaptive warehouse** has none. Snowflake sizes, scales and routes the queries for you. You do not set the size, multi-cluster settings, query acceleration or suspend and resume.

```sql
CREATE ADAPTIVE WAREHOUSE my_adaptive_wh;
```

Two properties are left:

| Property | Meaning | Default |
|---|---|---|
| `MAX_QUERY_PERFORMANCE_LEVEL` | The most performance any one query can get, as a size from `XSMALL` to `X4LARGE` | `XLARGE` |
| `QUERY_THROUGHPUT_MULTIPLIER` | How much query work can run at once. `0` means unlimited, otherwise 2 or more | 2 |

Billing is per query, for the resources each query uses. You are not charged for creating an adaptive warehouse, and charges start with the first query. You can convert a standard warehouse with `ALTER WAREHOUSE ... SET WAREHOUSE_TYPE = 'ADAPTIVE'`, with no downtime.

Adaptive warehouses became generally available on 2026-06-16, on AWS, in some regions. The warehouse docs also list select Azure and GCP regions and say Enterprise Edition or higher. The course keeps its warehouses standard, because Stage 1 teaches size, auto-suspend and credits, and those settings do not exist on an adaptive warehouse. Read this section, do not run it.

## The Compute page

In Snowsight, **Manage > Compute** lists your warehouses and compute pools. The docs say you can create a warehouse there and pick the Adaptive type, or create it with SQL. Compute pools are for containers and are not warehouses. Stage 17 (Apps and containers) covers them.

## Common pitfalls

- **Sizing up to fix a slow query.** A bigger warehouse hides a missing filter. It does not remove it.
- **A long auto-suspend.** A warehouse that waits 10 minutes before suspending bills for those 10 minutes after every burst of work.
- **A monitor that is not attached.** It watches nothing.
- **Leaving the timeout at the default.** One bad query can run for two days.
- **Setting a size on an adaptive warehouse.** There is no size to set. Use `MAX_QUERY_PERFORMANCE_LEVEL`.

## Walkthrough

You will build `LEARN_WH_LOAD` in two exercises.

1. Open `exercises/stage1/warehouse_sizing.sql`. Create the warehouse and set size, auto-suspend and auto-resume. Press `v`.
2. After the next lesson, open `exercises/stage1/cost_guardrails.sql`. Attach `LEARN_MONITOR` and set the timeout. Press `v`.

## Further reading

- Adaptive warehouses: https://docs.snowflake.com/en/user-guide/warehouses-adaptive
- Adaptive Compute general availability, 2026-06-16: https://docs.snowflake.com/en/release-notes/2026/other/2026-06-16-adaptive-compute-ga
- Snowsight navigation menu: https://docs.snowflake.com/en/user-guide/ui-snowsight-navigation
