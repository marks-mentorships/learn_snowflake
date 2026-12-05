# Snowflake architecture

Snowflake has three layers. Knowing them explains most of its pricing and performance.

| Layer | What it does | You pay for |
|---|---|---|
| Storage | Holds tables as compressed, columnar micro-partitions in cloud object storage. | TB per month |
| Compute (virtual warehouses) | Clusters that run your queries. Each warehouse is independent. | Credits per second while running |
| Cloud services | Login, query planning, metadata, security, the result cache. | Mostly free (up to 10% of daily compute) |

![Cloud services, compute and storage are stacked layers, and compute is billed in credits per second while it runs.](../../images/stage0/architecture/three_layers.png)

## Micro-partitions and pruning

Each table is split into micro-partitions of 50 to 500 MB uncompressed. Snowflake stores the minimum and maximum of every column for each partition.

A filter like `WHERE order_date = '2026-01-01'` skips every partition whose range cannot match. This is called pruning. It is the main reason a well-filtered query is cheap.

## Caches

- **Result cache.** The same query on unchanged data returns instantly and costs nothing, for 24 hours.
- **Warehouse cache.** A running warehouse keeps recently read data on local SSD.

## Warehouses and credits

A virtual warehouse is the compute that runs your SQL. Sizes go X-Small, Small, Medium, Large and up. Each step doubles the credits per hour and roughly doubles the speed. An X-Small warehouse uses 1 credit per hour of running time.

Billing is per second, with a 60 second minimum each time a warehouse starts. A warehouse that is suspended costs nothing.

Rules of thumb:

- Start at X-Small. Size up only when a query is slow and spills to disk.
- Keep `AUTO_SUSPEND` low (60 seconds) so an idle warehouse stops billing.
- Use separate warehouses for loading, transforming and BI so one job does not block another.
- Use multi-cluster warehouses for many users at once, not for one slow query.

## Objects you will create in this course

Snowflake organizes objects in a tree: account, then database, then schema, then tables. Warehouses, roles and resource monitors sit at account level.

The course keeps everything it creates in a few named objects, so you can find them and delete them:

| Object | Name | Purpose |
|---|---|---|
| Resource monitor | `LEARN_MONITOR` | Stops spending at 10 credits |
| Warehouse | `LEARN_WH` | X-Small, suspends after 60 seconds |
| Role | `LEARN_ROLE` | The role the course works with |
| Database | `LEARN_SNOWFLAKE` | Holds everything you build |
| Schema | `LEARN_SNOWFLAKE.WORK` | Your working schema |

![The course creates LEARN_MONITOR, LEARN_WH, LEARN_ROLE and LEARN_SNOWFLAKE with schema WORK, and the monitor is attached to the warehouse.](../../images/stage0/course_setup/course_objects.png)

Creating a resource monitor needs the `ACCOUNTADMIN` role or the `CREATE RESOURCE MONITOR` privilege. Create it, then attach it to the warehouse:

```sql
USE ROLE ACCOUNTADMIN;

CREATE RESOURCE MONITOR IF NOT EXISTS LEARN_MONITOR WITH CREDIT_QUOTA = 10;

ALTER RESOURCE MONITOR LEARN_MONITOR SET CREDIT_QUOTA = 10
  TRIGGERS ON 80 PERCENT DO NOTIFY
           ON 100 PERCENT DO SUSPEND;
```

At 80 percent Snowflake sends a notification. At 100 percent it suspends the warehouses attached to the monitor. A query already running finishes first.

A warehouse takes its size, its auto-suspend time and its monitor as properties:

```sql
CREATE WAREHOUSE IF NOT EXISTS LEARN_WH
  WAREHOUSE_SIZE = XSMALL
  AUTO_SUSPEND = 60
  AUTO_RESUME = TRUE
  INITIALLY_SUSPENDED = TRUE;

ALTER WAREHOUSE LEARN_WH SET RESOURCE_MONITOR = LEARN_MONITOR;
```

`IF NOT EXISTS` makes a statement safe to run twice. `ALTER` then sets the properties, so the end state is the same on every run.

Check what you spend:

```sql
SELECT warehouse_name, SUM(credits_used) AS credits
FROM snowflake.account_usage.warehouse_metering_history
WHERE start_time >= DATEADD(day, -7, CURRENT_TIMESTAMP())
GROUP BY 1
ORDER BY 2 DESC;
```

Account usage views can lag by up to a few hours.

## Common pitfalls

- **A warehouse with no auto-suspend.** It keeps billing until you stop it.
- **Sizing up to fix a bad query.** A bigger warehouse hides a missing filter. It does not remove it.
- **Creating a resource monitor with the wrong role.** You need `ACCOUNTADMIN` or a role with the `CREATE RESOURCE MONITOR` privilege.
- **Forgetting to attach the monitor.** A monitor does nothing until a warehouse or the account uses it.

## Walkthrough

You will build the course objects in the `course_setup` exercise.

1. Open `exercises/stage0/course_setup.sql`.
2. Write each statement under its comment.
3. Press `v` to verify. The checker reads your account and compares each setting.
