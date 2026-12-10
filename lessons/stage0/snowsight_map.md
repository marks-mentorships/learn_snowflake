# A map of Snowsight

> **Read along.** This lesson has no exercise and no check. It adds nothing to your account. Read it once, then use it as an index: each menu item says which stage of this course teaches it.

Snowsight is the web app you sign in to. Its left menu changes often. This lesson follows the menu as it looked in December 2026. The docs sometimes name a page differently, and the lesson says so where it matters. If your menu differs, look for the same name nearby: Snowflake moves pages between groups.

Three course names appear below. "This course" is learn_snowflake. "The AI agents course" is `learn_ai_agents`, the sibling course that reuses your trial account. The pages for AI agents, Cortex Code and CoWork are taught there. `PREVIEW` is the label the menu itself shows on a page that is a preview feature.

## At the top

| Item | What it is | Where it is taught |
|---|---|---|
| Create | The shortcut to start something new. The course creates its files and objects with SQL and in Workspaces | Stage 0 (Workspaces) |
| Automations | A prompt that repeats on a schedule and runs in a Snowflake sandbox | The AI agents course, Stage 0 (Cortex Code in Snowflake) |
| Search | Finds objects by name from anywhere | Nothing to learn: type a name. You only see objects your active role can see |

![each group in the Snowsight left menu is taught in a named stage of this course, and the AI group is mostly taught in the sibling AI agents course.](../../images/stage0/snowsight_map/menu_to_stages.png)

## Work with data

### Workspaces

Under the shortcut **Workspaces** the menu lists the places where you write and run code.

| Item | What it is | Where it is taught |
|---|---|---|
| Workspaces | The SQL editor and file tree. It replaced Legacy Worksheets | Stage 0 (Workspaces); Git-synced workspaces in Stage 14 |
| Streamlit | Python web apps that run inside Snowflake | Stage 11 (Streamlit in Snowflake) |
| Artifacts (`PREVIEW`) | The published, shareable copies of dashboards, charts and reports | Stage 11 (Snowflake Dashboards) |
| App packages | The files and versions of a Snowflake Native App you build | Stage 17 (Apps and containers) |
| Templates | Guided walkthroughs with sample data | This lesson, section "Templates" |
| Legacy Notebooks | The older notebooks, being retired | Stage 10 (Notebooks); dates below |
| Legacy Dashboards (deprecated) | The older dashboards, being removed | Stage 11 (Snowflake Dashboards); dates below |

### Ingestion

| Item | What it is | Where it is taught |
|---|---|---|
| Add data | A guided page to load files and connect sources | Stage 3 (COPY INTO) |
| Openflow | Connectors that move data from many sources into Snowflake | Stage 17 (Ingestion beyond COPY) |
| Data connectivity proxy | A safe route from Snowflake to a private network | Stage 17 (Ingestion beyond COPY) |
| Copy history | Every load of files into tables, for the account | Stage 3 (COPY INTO) |
| Migrations | Converts code from another warehouse to Snowflake SQL | Stage 17 (Ingestion beyond COPY) |
| Zero-Copy | Reads another platform's data in place | Stage 17 (Ingestion beyond COPY) |

### Transformation

| Item | What it is | Where it is taught |
|---|---|---|
| dbt Projects | dbt projects that run inside Snowflake | Stage 7 (dbt Projects on Snowflake) |
| Code bundles | Python code that runs on a warehouse or compute pool, packaged from a folder | Stage 17 (Code bundles) |
| Dynamic tables | Tables that keep themselves up to date from a query | Stage 6 (Dynamic tables) |
| Tasks | Scheduled SQL and task graphs | Stage 6 (Tasks and task graphs) |

### AI

| Item | What it is | Where it is taught |
|---|---|---|
| Agent Studio | Builds and manages Cortex Agents | The AI agents course, Stage 6 (Cortex Agents) |
| MCP & tools | MCP servers and the tools an agent can call | The AI agents course, Stage 6 (MCP & tools and AI Gateway) |
| Skills and plugins | The catalog of skills and plugins for Cortex Code | The AI agents course, Stage 0 (Cortex Code in Snowflake) |
| CoCo Admin (`PREVIEW`) | Administration of Cortex Code (CoCo) for the account | The AI agents course, Stage 0 (Cortex Code in Snowflake) |
| CoWork Admin (`PREVIEW`) | Administration of Snowflake CoWork for the account | The AI agents course, Stage 6 (Snowflake CoWork, formerly Snowflake Intelligence) |
| AI Functions | `AI_COMPLETE`, `AI_CLASSIFY`, `AI_EXTRACT` and friends | Stage 13 (AI SQL functions) |
| Analyst | Cortex Analyst over a semantic view | Stage 13 (Semantic views and Cortex Analyst) |
| Search | Cortex Search services | Stage 13 (Cortex Search services) |
| More tools | A page in the AI group that the docs checked for this lesson do not describe | Not taught. Open it to see what your account lists |
| Snowflake CoWork | The chat app for talking to your data | The AI agents course, Stage 6 (Snowflake CoWork, formerly Snowflake Intelligence) |

### Machine learning

All four pages are taught in Stage 16.

| Item | What it is | Lesson |
|---|---|---|
| Models | The Model Registry | Model Registry and Experiments |
| Features | The Feature Store | Feature Store, Classification and Top Insights |
| Experiments | Runs of a training job, with their parameters and metrics | Model Registry and Experiments |
| Functions | Forecasting, Anomaly Detection, Classification and Top Insights | ML functions: Forecast and Anomaly Detection |

### Monitoring

| Item | What it is | Where it is taught |
|---|---|---|
| Query history | Every statement that ran, with its time and warehouse | Stage 1 (Query history) |
| Services & jobs | Container services and jobs | Stage 17 (Apps and containers) |
| Traces & logs | Log lines and traces from the event table | Stage 15 (Event tables, logging and tracing) |
| Performance explorer | Interactive metrics on your SQL workload | Stage 15 (Performance explorer and the Trust Center) |
| Spark | The Spark monitoring page for Snowpark Connect | Stage 17 (Snowpark Connect) |
| Alerts | Alerts on a data condition | Stage 15 (Alerts) |

### Apps

| Item | What it is | Where it is taught |
|---|---|---|
| App gallery | The apps in your account | Stage 17 (Apps and containers) |
| App Runtime admin (`PREVIEW`) | Admin page for web apps on Snowflake App Runtime | Stage 17 (Apps and containers) |

### Marketplace

| Item | What it is | Where it is taught |
|---|---|---|
| Snowflake Marketplace | The catalog of data, apps and services you can get | Stage 12 (Listings and the Snowflake Marketplace) |
| Consumer Hub | The consumer side of listings | Stage 12 (Listings and the Snowflake Marketplace) |
| Provider Studio | Where providers create and manage listings | Stage 12 (Listings and the Snowflake Marketplace) |

## Horizon Catalog

Horizon Catalog is Snowflake's name for its catalog and governance layer. It has its own group in the menu.

| Item | What it is | Where it is taught |
|---|---|---|
| Catalog | Browse your databases and the products published in your organization. Four tabs: **Explorer** (browse objects), **Connections**, **Business Ontology** (`PREVIEW`) and **Internal Marketplace** | Stage 12 (Horizon Catalog) |
| Data sharing | Publish data products and share with other accounts | Stage 12 (Secure data sharing) |
| AI Gateway | One place to manage model access, spend and AI activity for Cortex AI | The AI agents course, Stage 6 (MCP & tools and AI Gateway) |
| Governance & security | Permissions, data access monitoring and security policies, including the Trust Center | Stage 8 (Governance); Trust Center in Stage 15 |

## Manage

| Item | What it is | Where it is taught |
|---|---|---|
| Compute | Warehouses, and compute pools | Stage 1 (Warehouses and credits; adaptive warehouses); compute pools in Stage 17 |
| Postgres | Snowflake Postgres instances | Stage 17 (Snowflake Postgres) |
| Admin | Accounts, billing and terms, admin contacts and integrations | Users and roles in SQL are in Stage 2 (Access control); credits and cost in Stage 1 |

## Templates

A template is a guided walkthrough, shipped as a worksheet, a notebook or a Streamlit app, with sample data. Templates run in their own learning environment:

| Object | Name |
|---|---|
| Role | `SNOWFLAKE_LEARNING_ROLE` |
| Warehouse | `SNOWFLAKE_LEARNING_WH`, size X-Small, owned by `ACCOUNTADMIN` |
| Database | `SNOWFLAKE_LEARNING_DB` |

The docs say standard usage costs apply to that warehouse, so a template that runs queries uses credits. The environment is separate from the course objects: nothing here uses `LEARN_WH` or `LEARN_SNOWFLAKE`. You can leave it alone. To opt out, an `ACCOUNTADMIN` runs this statement. The docs also give a longer script that drops the three objects:

```sql
SELECT SYSTEM$DISABLE_SNOWFLAKE_LEARNING_ENVIRONMENT();
```

Do not run it for the course. It is shown so you know the switch exists.

## Two pages on their way out

| Page | What the docs say |
|---|---|
| Legacy Notebooks | Creation stops on 2027-04-30 (on a new trial you cannot create one at all). Existing notebooks stop running on 2027-05-31. Notebooks in Workspaces replace them (Stage 10) |
| Legacy Dashboards | Creating dashboards stopped on 2026-04-20. Snowflake began to remove the pages on 2026-06-22. Snowflake Dashboards replace them, and the docs point to Streamlit apps for conversions (Stage 11) |

The Workspaces lesson already told you that Legacy Worksheets are gone. Legacy Dashboards go the same way.

## Pages that need a word

- **More tools.** The docs pages checked for this lesson do not describe it. Open it in your account to see what it lists.
- **Business Ontology (`PREVIEW`).** A layer of agreed business terms, such as "net revenue", for the Catalog. It is in private preview, so most accounts do not have it. The course does not use it.
- **Consumer Hub.** The docs do not describe it. The menu puts it next to Snowflake Marketplace and Provider Studio, so it is the consumer's side of the same area.
- **Catalog Explorer.** The docs call it Horizon Catalog Explorer. It is in public preview and replaces Database Explorer. Stage 12 covers it.
- **Provider Studio.** The docs name two places for it: under Data sharing and under Marketplace. A January 2026 release note says it is now under Marketplace, which is where the menu shows it.

## What to do now

Nothing is graded here. If you want to see the menu in your account:

1. Sign in to Snowsight as `ACCOUNTADMIN`.
2. Open each group and compare it with the tables above. Note pages that are missing: the account may not show a preview page, or may not have it in your region.
3. Open **Monitoring > Query history** and find the statements you ran in Stage 0. Do not change anything.

## Further reading

- Snowsight navigation menu: https://docs.snowflake.com/en/user-guide/ui-snowsight-navigation
- Snowsight Templates: https://docs.snowflake.com/en/user-guide/ui-snowsight/snowsight-templates
- Deprecation of Legacy Worksheets and Dashboards (BCR-2260): https://docs.snowflake.com/en/release-notes/bcr-bundles/un-bundled/bcr-2260
- Disable Legacy Notebook creation: https://docs.snowflake.com/en/release-notes/bcr-bundles/un-bundled/bcr-disable-legacy-notebooks
- Horizon Catalog Explorer UI (preview), 2026-09-15: https://docs.snowflake.com/en/release-notes/2026/other/2026-09-15-horizon-catalog-explorer-ui
- Reorganized UI for listings, 2026-01-07: https://docs.snowflake.com/en/release-notes/2026/other/2026-01-07-listings-ui-reorganization
- The AI agents course: https://github.com/marks-mentorships/learn_ai_agents
