# Notebooks in Workspaces

A notebook mixes code, results and charts in one file you run a cell at a time. Snowflake's notebooks live in **Workspaces**, the same place as the `COURSE_WS` workspace you made in Stage 0. They are standard Jupyter `.ipynb` files, so a notebook you write on your laptop opens there unchanged.

## How a notebook runs

Notebooks in Workspaces run on the **container runtime**, never on a warehouse alone:

- Running a notebook starts a **notebook service**, a Snowflake-managed container that holds the Python kernel. Each service belongs to one user and takes one node of a **compute pool**. Several of your notebooks can share one service.
- Snowflake provisions two compute pools for notebooks in each account, `SYSTEM_COMPUTE_POOL_CPU` and `SYSTEM_COMPUTE_POOL_GPU`. Your role needs `USAGE` on the pool.
- SQL cells and Snowpark DataFrame actions still run in the notebook's **query warehouse**, chosen with the role and warehouse picker or `USE WAREHOUSE`.
- The runtime image comes with Snowpark and common data science packages; `!pip freeze` in a cell lists them. Installing more with `pip` from the internet needs an external access integration on the service.

Two meters run: the compute pool bills credits while the service is running, until you suspend it or it reaches its idle timeout, 24 hours by default; the warehouse bills only while queries run. Suspend the service when you finish: open **Connected**, hover over the service and select **Suspend**. Suspending clears the kernel's variables and installed packages.

Legacy Snowflake Notebooks let you choose between a warehouse runtime and the container runtime. Notebooks in Workspaces replaced them, and accounts created after April 2026 cannot create legacy notebooks. For other accounts, Snowflake stops creation of Legacy Notebooks on 2027-04-30 and stops running them on 2027-05-31.

### On a trial account

The graded part of this lesson is putting the file in the workspace, which works on any account. Running the notebook is a separate, ungraded step, and it may not work on a trial:

- Notebook services are Snowpark Container Services, and Snowflake's Snowpark Container Services tutorials state that trial accounts are not supported.
- External access, which `pip install` from the internet needs, is off by default on trial accounts. The course notebook needs no extra package.

If the service cannot start on your trial, open the file anyway and read its cells. That is enough to follow the rest of the course.

## The course notebook

`exercises/stage10/explore_orders.ipynb` is complete. It has three cells.

The session. Inside Snowflake the notebook is already connected, so it asks for the active session instead of reading a connection file:

```python
from snowflake.snowpark.context import get_active_session

session = get_active_session()
session.use_warehouse("LEARN_WH")
print(session.get_current_role(), session.get_current_warehouse())
```

A DataFrame over `RAW_ORDERS`, counted per status:

```python
from snowflake.snowpark.functions import col

orders = session.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")
by_status = orders.group_by("STATUS").count().sort(col("COUNT").desc())
by_status.show()
```

A chart. `to_pandas()` brings the five rows to the kernel, and pandas draws them with matplotlib:

```python
counts = by_status.to_pandas()
ax = counts.plot.bar(x="STATUS", y="COUNT", legend=False, rot=0)
ax.set_title("Orders per status")
ax.set_ylabel("orders")
```

The bars: `completed` 67, `shipped` 13, `placed` 13, `returned` 4, `return_pending` 2. The cells use fully qualified names, because a notebook in Workspaces sets no database or schema by itself.

Compare the first cell with the script from the previous lesson. Same DataFrames, different session: `get_active_session()` inside Snowflake, `Session.builder.config("connection_name", ...)` on your laptop.

## Putting a file in a workspace folder

Stage 0 put `hello.sql` at the top of `COURSE_WS`. A folder is part of the path:

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage10/explore_orders.ipynb 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/notebooks/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
```

The same three steps as Stage 0: a live version to take the upload, the `PUT`, and the `COMMIT` that publishes the file and ends the live version. The file lands at `notebooks/explore_orders.ipynb`. `AUTO_COMPRESS = FALSE` keeps it a plain `.ipynb`, and `OVERWRITE = TRUE` lets you push it again after an edit. The Stage 7 dbt project used the same form for its folders.

![The graded step puts explore_orders.ipynb into COURSE_WS under notebooks/ with ADD LIVE VERSION, PUT and COMMIT; running it is optional, needs a notebook service on the container runtime that may not start on a trial, and charts 67 completed, 13 shipped, 13 placed, 4 returned and 2 return_pending orders.](../../images/stage10/notebooks/notebook_flow.png)

## Common mistakes

- **No live version.** A `PUT` into a workspace without `ADD LIVE VERSION` fails.
- **A run that stopped between `ADD LIVE VERSION` and `COMMIT`.** The next `ADD` fails. Run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` (or `ABORT;`) once.
- **Running from another folder.** `file://exercises/...` is relative to where you run `snowflake-learn`.
- **Leaving the notebook service running.** It bills until it suspends. Suspend it by hand when you finish.

## Walkthrough

1. Open `exercises/stage10/push_notebook.sql`. Write the live version, the `PUT` and the `COMMIT`.
2. Press `v`. The check lists the workspace and finds `notebooks/explore_orders.ipynb`.
3. Optional, ungraded: in Snowsight, open **Workspaces > Workspaces**, then `COURSE_WS`, then `notebooks/explore_orders.ipynb`. Pick a role that can read `RAW` and use `LEARN_WH`, then run all cells. When you create the notebook service, pick the compute pool `SYSTEM_COMPUTE_POOL_CPU`. Suspend the service when you finish.

## Further reading

- Snowflake Notebooks in Workspaces: https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-overview
- Compute setup for Notebooks in Workspaces: https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-compute-setup
- Editing and running Notebooks in Workspaces: https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-edit-run
- Notebooks in Workspaces limitations: https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-limitations
- Disable Legacy Notebook creation: https://docs.snowflake.com/en/release-notes/bcr-bundles/un-bundled/bcr-disable-legacy-notebooks
- Migrating legacy notebooks to Workspaces: https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-in-workspaces/notebooks-in-workspaces-migrate
- Snowpark Container Services tutorial setup (trial accounts): https://docs.snowflake.com/en/developer-guide/snowpark-container-services/tutorials/common-setup
- Set up external access for Snowflake Notebooks: https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-external-access
