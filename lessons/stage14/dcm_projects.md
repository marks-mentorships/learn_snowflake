# DCM Projects

The last two lessons moved files into Git and deployed them with a command. A **DCM Project** (Database Change Management) goes a step further. You do not write the steps that create an object. You write what should exist, and Snowflake works out the changes. Stage 14 has no exercises and no checks, so this is read-along. The docs call DCM Projects "a declarative approach to managing Snowflake objects as code", with a plan-then-deploy workflow like the infrastructure-as-code tools.

## The course already does a hand-made version

Look at `setup/catch_up/stage1.sql`. Each file is a list of steps, in an order the author worked out. Every step has a guard, `CREATE ... IF NOT EXISTS`, `ALTER` to set properties, an `INSERT` that checks `WHERE NOT EXISTS`, so you can run it twice and land in the same state. That is how the course rebuilds your account at the end of any stage.

That work is hand-made, and its limits are visible:

- **The author writes the order.** A step that needs another object must come after it.
- **The author writes the guard.** `CREATE ICEBERG TABLE` with a column list has `IF NOT EXISTS` and the Iceberg CTAS form does not, so the Stage 12 file needs an insert with a guard.
- **Nothing shows you what will change.** You run the file and see.
- **Nothing removes an object you took out of the file.** The file only adds.

A DCM Project takes those four jobs over.

## The pieces

A DCM project is a folder of files, usually in Git, plus an object in Snowflake:

```text
course_dcm/
  manifest.yml
  sources/
    definitions/
      warehouse_and_table.sql
```

**`manifest.yml`** names the targets, the places you deploy to:

```yaml
manifest_version: 2
type: DCM_PROJECT
default_target: DEV
targets:
  DEV:
    account_identifier: MYORG-MYACCOUNT
    project_name: LEARN_SNOWFLAKE.WORK.COURSE_DCM
    project_owner: ACCOUNTADMIN
```

**Definition files** use `DEFINE`. The order and location of `DEFINE` statements do not matter: Snowflake collects and sorts all statements before it applies changes, so you need not order them by hand.

```sql
DEFINE WAREHOUSE LEARN_WH_DEMO WITH
  warehouse_size = 'X-SMALL'
  auto_suspend = 60;

DEFINE TABLE LEARN_SNOWFLAKE.WORK.DEMO_ORDERS (
  ID INT,
  STATUS VARCHAR
);
```

The files are Jinja templates. A variable such as `{{ wh_size }}` can take a different value per target, so one set of files serves dev and prod. The docs warn that templating variables are not for credentials.

**The DCM project object** is a schema-level object that runs the commands and keeps the files of every deployment. You need one per target environment. Making it needs the `CREATE DCM PROJECT` privilege on the schema:

```sql
CREATE DCM PROJECT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.COURSE_DCM;
```

## Plan, then deploy

A **plan** is a dry run. It lists the `CREATE`, `ALTER` and `DROP` that a deployment would do, and changes nothing. A **deploy** applies them.

```bash
snow dcm create --if-not-exists
snow dcm plan --target dev
snow dcm deploy --target dev --alias v1
```

The same two steps in SQL, with the files in a workspace (the path form is the docs' example):

```sql
EXECUTE DCM PROJECT LEARN_SNOWFLAKE.WORK.COURSE_DCM
  PLAN
FROM 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/course_dcm';

EXECUTE DCM PROJECT LEARN_SNOWFLAKE.WORK.COURSE_DCM
  DEPLOY AS "v1"
FROM 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/course_dcm';
```

The `snow dcm` commands need Snowflake CLI 3.24.0 or later. `PLAN DELTA` is a faster plan that checks only what changed since the last deployment. The docs say to run a full `PLAN` before a deploy, because the delta cannot see changes someone made outside DCM.

Run a plan against an account that someone changed by hand and it shows **drift**: the difference between your files and what is there. Deploy again and the account matches the files. Every deployment is stored in the project as an immutable record, so you can see who deployed what, and `EXECUTE DCM PROJECT ... DEPLOY FROM DEPLOYMENT` can restore an earlier state, though not the data.

![a DCM Project takes files that say what should exist, a PLAN lists the CREATE, ALTER and DROP it would run without changing anything, and a DEPLOY applies them and is stored in the project object LEARN_SNOWFLAKE.WORK.COURSE_DCM.](../../images/stage14/dcm_projects/dcm_plan_deploy.png)

`EXECUTE DCM PROJECT ... PURGE` drops everything a project manages. The docs: "PURGE is destructive by design. Use it with caution and only for non-production projects." The course database drop in `reset` is the same idea, with less ceremony.

## What it costs, and what it covers

The docs say there are no DCM-specific costs. Plan and deploy are mostly metadata operations that use Cloud Services compute, like running DDL, and a warehouse can be billed too, for example when it renders templates. An X-Small warehouse is enough. A project can hold up to 10,000 entities, grants and attachments. It covers databases, schemas, tables, views, dynamic tables, warehouses, roles and grants, and more. Semantic views and, in preview, Streamlit apps can be deployed in the same project as the tables they use.

## Catch-up files and DCM, side by side

| | Course catch-up file | DCM Project |
|---|---|---|
| You write | steps, in order | the end state, with `DEFINE` |
| Order and dependencies | you work them out | Snowflake sorts them |
| Safe to run twice | `IF NOT EXISTS` guards you add | by design |
| Preview before running | none | `PLAN` |
| Removes what you deleted from the files | no | yes, for objects the project manages, on deploy |
| Record of past runs | none | stored per deployment |

The course keeps catch-up files because they are plain SQL a mentee can read. A team that runs several environments would use DCM.

## Common mistakes

- **Skipping the plan.** A plan costs almost nothing, and a surprise `DROP` costs a lot.
- **Defining an object another team owns.** The project owner role must be able to manage it, and the docs advise a `GRANT OWNERSHIP` statement.
- **Putting secrets in template variables.** The rendered files are stored as plain text.
- **Using `PURGE` on production.** It drops everything the project manages.

## Further reading

- DCM Projects overview: https://docs.snowflake.com/en/user-guide/dcm-projects/dcm-projects-overview
- Create and deploy DCM Projects: https://docs.snowflake.com/en/user-guide/dcm-projects/dcm-projects-use
- Files and templates: https://docs.snowflake.com/en/user-guide/dcm-projects/dcm-projects-files
- EXECUTE DCM PROJECT: https://docs.snowflake.com/en/sql-reference/sql/execute-dcm-project
- Managing DCM projects with the Snowflake CLI: https://docs.snowflake.com/en/developer-guide/snowflake-cli/data-pipelines/dcm-projects
