# Apps and containers on Snowflake

> **Read along.** This lesson has no exercise and no check. Nothing here is run by the course. For each tool, the lesson says what it is, when you would use it, and why the course does not run it on your trial account.

Stage 11 built a Streamlit app that runs on a warehouse. Some programs need more than that: a web server in any language, a GPU, a long-running service, or an app you hand to other companies. Snowflake has a set of tools for them. This lesson walks through the menu pages that belong to them.

| Menu page | What it is for |
|---|---|
| Monitoring > Services & jobs | Look at container services and jobs that run in your account |
| Apps > App Runtime admin | Manage web apps that run on Snowflake App Runtime |
| Work with data > Workspaces > App packages | Build an app package for a Native App |
| Apps > App gallery | Find and open apps |

## Snowpark Container Services

**Snowpark Container Services (SPCS)** is a managed way to run containers in Snowflake. You build a container image and Snowflake runs it, so the program sits next to your data. The docs name four parts:

| Part | What it is | SQL |
|---|---|---|
| Image registry | Holds your container images, in a repository in your account | `CREATE IMAGE REPOSITORY` |
| Compute pool | A group of virtual machine nodes that run your containers. You pick the machine type and the minimum and maximum node count. Some machine types have GPUs. | `CREATE COMPUTE POOL`, `SHOW COMPUTE POOLS` |
| Service | A long-running workload. Snowflake restarts a container that exits, and you stop the service yourself. | `CREATE SERVICE` |
| Job service | A workload that ends, like a stored procedure. Snowflake does not restart it. | `EXECUTE JOB SERVICE` |

Cost is the point to learn here. A compute pool bills for its nodes, and the credits depend on the number of nodes and their machine type. The docs say a pool is billed while it is in the `IDLE`, `ACTIVE`, `STOPPING` or `RESIZING` state, and not while it is `STARTING` or `SUSPENDED`. So an idle pool still costs credits until it suspends: set `AUTO_SUSPEND`. Image repositories, stages and event tables use normal storage rates, and data transfer is billed too. The rates are in the Service Consumption Table.

**Monitoring > Services & jobs.** The Services tab lists your services. Open one and the details page has Logs, Metrics and Events tabs, which you can filter by instance and container. In SQL, `SYSTEM$GET_SERVICE_LOGS` and the table functions `SPCS_GET_LOGS` and `SPCS_GET_METRICS` return the same data. To read the metrics of a compute pool a role needs `OWNERSHIP` or `MONITOR` on it. The docs list `SNOWPARK_CONTAINER_SERVICES_HISTORY` in `ACCOUNT_USAGE` for hourly pool credits.

**When to use it.** A custom web server or API, a model that needs a GPU, a job that needs libraries a warehouse does not carry.

**Why the course does not run it.** The SPCS tutorial setup page says: "Note that trial accounts are not supported." (https://docs.snowflake.com/en/developer-guide/snowpark-container-services/tutorials/common-setup). The trial page does not list SPCS, but the SPCS setup page does. A second reason is cost: a compute pool bills while it is idle. That is also why Stage 16 asks you to log the model for the `WAREHOUSE` target only: the other target is containers on a compute pool. If you try it on your own, drop the pool or set `AUTO_SUSPEND` first.

## Snowflake App Runtime

**Snowflake App Runtime** runs a web app inside Snowflake, next to your data, with no infrastructure to set up. The docs name Node.js apps, with a focus on Next.js, and Python apps in public preview.

- **Compute.** Managed compute is the default and runs the app until you suspend it. Serverless compute starts the app on the first request, suspends it after an idle period and resumes it on the next request. The docs list serverless compute, Python apps and Snowsight Workspaces as public preview.
- **Admin.** **Apps > App Runtime admin** shows every app in the account. In the live menu it is marked PREVIEW. The docs are not consistent: a release note dated 2026-09-01 says App Runtime is generally available, and the limitations page still says public preview. An `ACCOUNTADMIN` sets a destination database, schema and query warehouse once, in Settings.
- **Sharing.** You grant `USAGE` on the database, the schema and the application service.
- **When to use it.** You want a real front end, not a Streamlit page, on Snowflake data.
- **Why the course does not run it.** The docs say it is not available on trial accounts or in government regions.

## App packages and Native Apps

The **Snowflake Native App Framework** lets a **provider** build an application on Snowflake and share it with other accounts, the **consumers**. The app can hold data, Streamlit front ends, and stored procedures and functions in Snowpark, JavaScript or SQL. An app that needs containers runs them on SPCS and a compute pool.

The unit you build is the **application package**. The docs say it holds the data content, the application logic, metadata and a setup script, and it has a manifest file with the configuration and versions. A package tracks versions and patches. The provider publishes it as a **listing**: on Snowflake Marketplace to reach many consumers, or as a private listing to chosen accounts, free or paid. A consumer installs the listing, and that creates the Native App object in their account and runs the setup script. A provider can test from a single account, and the app can write event logs for troubleshooting.

In Snowsight, packages are under **Work with data > Workspaces > App packages**. The docs call this page Projects > App packages. Uploading a full set of files starts a build. In SQL it is `CREATE APPLICATION PACKAGE`, which needs the global privilege of that name.

**When to use it.** You sell or hand a data product or a tool to other companies and want it to run in their account, with their data staying put.

**Why the course does not run it.** The pages checked state no trial limit for the framework. A Native App is a product for consumers, and the course has none. If your work is inside one company, you do not need it.

## App gallery

**Apps > App gallery** is the menu page for apps in your account. The docs pages checked for this lesson describe the consumer side without this name: a consumer finds apps under **Marketplace > Snowflake Marketplace**, or in a private listing, and the docs say installed apps appear under Catalog > Apps. They also say all human users must have MFA before an app can be installed. No docs page checked for this lesson names the App gallery, so open it in your own account to see what it lists.

![a Streamlit app runs on a trial, while App Runtime and Snowpark Container Services are not available on one, a compute pool bills while it is idle, and a Native App is something you ship to other accounts, so the course only reads about the last three.](../../images/stage17/apps_and_containers/choosing_a_tool.png)

## Choosing

| You want | Reach for |
|---|---|
| A report or a small tool for your team | Streamlit in Snowflake (Stage 11) |
| A web front end in Node.js on Snowflake data | App Runtime |
| A custom service, an API or a GPU job | Snowpark Container Services |
| Something you ship to other Snowflake accounts | A Native App, from an app package |

## Further reading

- Snowpark Container Services: https://docs.snowflake.com/en/developer-guide/snowpark-container-services/overview
- Monitoring services: https://docs.snowflake.com/en/developer-guide/snowpark-container-services/monitoring-services
- SPCS tutorial setup (trial accounts are not supported): https://docs.snowflake.com/en/developer-guide/snowpark-container-services/tutorials/common-setup
- Snowpark Container Services costs: https://docs.snowflake.com/en/developer-guide/snowpark-container-services/accounts-orgs-usage-views
- Snowflake App Runtime: https://docs.snowflake.com/en/developer-guide/snowflake-app-runtime/about-snowflake-app-runtime
- App Runtime administrator setup: https://docs.snowflake.com/en/developer-guide/snowflake-app-runtime/account-admin-setup
- App Runtime general availability note: https://docs.snowflake.com/en/release-notes/2026/other/2026-09-01-snowflake-app-runtime-ga
- Native App Framework: https://docs.snowflake.com/en/developer-guide/native-apps/native-apps-about
- Create and manage an application package: https://docs.snowflake.com/en/developer-guide/native-apps/creating-app-package
- Install an app from a listing: https://docs.snowflake.com/en/developer-guide/native-apps/ui-consumer-installing
- Trial accounts: https://docs.snowflake.com/en/user-guide/admin-trial-account
