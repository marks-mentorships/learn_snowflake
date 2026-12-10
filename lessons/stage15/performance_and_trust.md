# Performance explorer and the Trust Center

This lesson is read along: nothing here is graded, and nothing here creates an object. Two Snowsight pages answer two questions you ask once the data is flowing. How is the workload doing, and is the account set up safely?

## Performance explorer

**Performance explorer** is a dashboard of interactive metrics on your SQL workload. Go to **Monitoring > Performance explorer**. It summarizes a past window and is not live monitoring.

| Tab | What it shows |
|---|---|
| Queries | Line charts: failures and retries per 1,000 queries, overload and blocked percentages, query duration, throughput, wait time. |
| Warehouses | The 10 warehouses that changed most for errors, out-of-memory errors, spilling, wait time and query performance, and a table of warehouse events. |
| Tables | The 10 tables that changed most for query failures, blocked queries, and read and write performance, and a table of table change events. |

The filters are **Preset** (a saved set of filters), **Period** (one week by default, up to one month, with several charts compared against the previous period of the same length), **Warehouse**, **Database** and **Role**. In a side panel, **View details** breaks a metric down by warehouse, database, role or group of similar queries.

Use it for the questions Stage 9 left you with by hand. A warehouse whose wait time doubled this week is a candidate for a bigger size or a second cluster. A table whose read performance fell right after a change is a candidate for clustering or search optimization.

### Who can open it

The page evaluates every role granted to you, as if `USE SECONDARY ROLES ALL` were on. Snowflake grants the application role `SNOWFLAKE.PERFORMANCE_EXPLORER_PUBLIC_USER` to `PUBLIC`, so everyone can open the page. What you see depends on your privileges:

- **Full account view.** `ACCOUNTADMIN`, or `IMPORTED PRIVILEGES` on the `SNOWFLAKE` database, or the application role `SNOWFLAKE.PERFORMANCE_EXPLORER_USER`.
- **Query metrics only.** The database role `GOVERNANCE_VIEWER` in `SNOWFLAKE`, or `MONITOR` or `MANAGE WAREHOUSES` on the account, or `OWNERSHIP`, `MONITOR` or `OPERATE` on at least one warehouse.
- **Top tables and table change events.** The full account view or `GOVERNANCE_VIEWER`. There is no lower-privilege way.

An empty chart can mean no activity or too few privileges, so check the roles before you trust a flat line. A change to a grant can take a few hours to show. The docs say the dashboard shows activity "similar to data in Account Usage views", and they do not list which views it reads, so treat the page as a convenient view, and `SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY` as the place to go for an exact number.

## Trust Center

The **Trust Center** checks your account against security recommendations. **Scanners** run the checks, and each problem a scanner finds is a **finding** with a way to fix it. In the left navigation, the page sits under **Horizon Catalog > Governance & security**, and the docs call it the Trust Center. Its tabs are Overview, Violations, Detections, AI Security, Organization (organization accounts only) and Manage scanners.

Scanners come in **packages**:

| Package | What it checks |
|---|---|
| Security Essentials | MFA enrollment for human users who sign in with a password, an account network policy, and an event table when event sharing is on for a native app. On by default and cannot be turned off. |
| CIS Benchmarks | Your account against the Center for Internet Security Snowflake Benchmarks. Runs once a day by default. |
| Threat Intelligence | Risks such as password-only sign-ins, dormant users who sign in, and repeated sign-in failures. Runs once a day by default. |
| AI Security | AI settings, such as who owns a Cortex Search service and Cortex AI Guardrails. |
| Data Security | Unusual unloads of data to stages, and data movement policy violations. |

Security Essentials is always on. Check the other packages in your account: the docs describe them as off until you turn them on, but Snowflake can switch some on for you, such as AI Security on certain accounts. Turning one on runs it at once. You can then turn single scanners on or off.

Two kinds of findings:

- A **violation** is a setting that does not meet a scanner's rule. It is rated low, medium, high or critical and stays listed until the package runs again, or you run it on demand, after you fix the cause.
- A **detection** is a one-time event, such as a suspicious sign-in. You cannot fix it or manage its life cycle.

You can get email notifications for findings, and programmatic ones through a notification integration. A fixed violation sends none.

### Roles and cost

An `ACCOUNTADMIN` grants two application roles: `SNOWFLAKE.TRUST_CENTER_VIEWER` to look, and `SNOWFLAKE.TRUST_CENTER_ADMIN` to manage violations, packages and scanners. In an organization account, `GLOBALORGADMIN` does the granting.

Security Essentials runs on a fixed schedule with no serverless cost, and any extra run adds serverless compute charges. The docs refer to a separate page for the cost of the other packages and give no figures here. Cortex AI Guardrails needs Enterprise Edition or higher. Reader accounts are not supported.

On a new trial, expect some findings. A network policy is a likely one: Stage 0 explained why the course does not lock a trial account to one IP address. Read the findings as a to-do list for a real account, not as faults in the course.

![four questions about a running account each have one Snowsight page, alerts and the event table have exercises in this stage, and Performance explorer and the Trust Center are read along.](../../images/stage15/performance_and_trust/four_questions.png)

## Putting the stage together

| Question | Where to look |
|---|---|
| Did a data condition cross a line? | An alert: **Monitoring > Alerts** |
| What did my function do while it ran? | The event table: **Monitoring > Traces & logs** |
| Which warehouses and tables got slower? | **Monitoring > Performance explorer** |
| Is the account set up safely? | **Horizon Catalog > Governance & security** (the Trust Center) |

## Common mistakes

- **Reading an empty Performance explorer chart as "all is well".** It may mean your role cannot see the data.
- **Turning on every Trust Center package at once.** Each one you enable runs immediately, and extra runs bill serverless compute.
- **Treating a detection like a violation.** A detection is a past event. You review it and cannot "fix" it.
- **Granting `TRUST_CENTER_ADMIN` widely.** It lets a role switch scanners off.

## Further reading

- Performance explorer: https://docs.snowflake.com/en/user-guide/performance-explorer
- Trust Center overview: https://docs.snowflake.com/en/user-guide/trust-center/overview
