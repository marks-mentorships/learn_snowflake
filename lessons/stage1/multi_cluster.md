# Multi-cluster warehouses

A normal warehouse is one cluster of compute. If more queries arrive than that cluster can run, the extra queries wait in a queue.

A multi-cluster warehouse can add more clusters of the same size. The new clusters run the queued queries at the same time.

## Edition

Multi-cluster warehouses need Enterprise edition or higher. You chose the edition when you signed up, in the lesson "Sign up and connect". The course asked for Enterprise.

If the `ALTER WAREHOUSE` in the exercise fails with an error about multi-cluster warehouses or Enterprise edition, your account is on Standard. Check it in Snowsight. Open the account selector at the bottom left and choose View account details. The dialog shows the edition. Then go back to the sign-up lesson. Starting a new trial on Enterprise is the simplest fix, and `snowflake-learn catch-up 1` rebuilds your objects on the new account.

## Two properties

A multi-cluster warehouse has a minimum and a maximum number of clusters.

| Property | Meaning |
|---|---|
| `MIN_CLUSTER_COUNT` | Clusters that run whenever the warehouse is running |
| `MAX_CLUSTER_COUNT` | The most clusters Snowflake may start |

When the minimum is lower than the maximum, the warehouse is in auto-scale mode. Snowflake starts and stops clusters as the load changes. When both are equal and above 1, it is in maximized mode. All clusters start together.

Start small. A maximum of 2 or 3 and a minimum of 1 is a good first setting.

## What it costs

Credits are the size multiplied by the number of clusters that run.

A Medium warehouse (4 credits per hour) with a maximum of 3 clusters can use up to 12 credits per hour. If only one cluster runs for the hour, it uses 4.

![Queued queries run on three Medium clusters at once, which can use up to 12 credits per hour.](../../images/stage1/multi_cluster/clusters_queue.png)

Auto-suspend works on the whole warehouse. It happens only when the minimum number of clusters is running and the warehouse has been idle. Auto-resume works when the whole warehouse is suspended.

## Scaling policy

The scaling policy decides when Snowflake starts and stops extra clusters in auto-scale mode.

| Policy | Favours | A new cluster starts |
|---|---|---|
| `STANDARD` | Avoiding queues | When a query queues, or Snowflake expects the running clusters to run short of resources |
| `ECONOMY` | Keeping clusters busy | Only when there is enough work to keep a new cluster busy for about 6 minutes |

`STANDARD` is the default. It saves your users from waiting. `ECONOMY` saves credits, but queries may queue for longer. The course uses `ECONOMY`.

## When not to use it

Multi-cluster warehouses help with many users or queries at once. They do not make one slow query faster. For a slow query, use a bigger size or fix the query.

## Set it in SQL

```sql
ALTER WAREHOUSE LEARN_WH_LOAD SET
  MIN_CLUSTER_COUNT = 1
  MAX_CLUSTER_COUNT = 3
  SCALING_POLICY = ECONOMY;
```

Check it with `SHOW WAREHOUSES LIKE 'LEARN_WH_LOAD';`. The columns `min_cluster_count`, `max_cluster_count` and `scaling_policy` hold the values.

## Common pitfalls

- **Expecting a faster single query.** More clusters do not split one query.
- **A minimum above 1.** Those clusters run whenever the warehouse runs, so they cost credits even when idle.
- **Forgetting the size.** Each extra cluster is the same size as the warehouse.

## Walkthrough

1. Open `exercises/stage1/multi_cluster_wh.sql`.
2. Write one `ALTER WAREHOUSE` statement under the TODO.
3. Press `v` to verify.
