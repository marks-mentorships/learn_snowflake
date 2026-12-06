## Hint 1

Eight statements after the `USE` lines, in this order: add a live version, three `PUT`s, `CREATE DBT PROJECT IF NOT EXISTS`, `ALTER DBT PROJECT ... DEPLOY FROM`, commit, `EXECUTE DBT PROJECT`.

The upload is the same three-step sequence as "Create the course workspace" in Stage 0, with one `PUT` per local folder. The project object then copies the workspace folder `learn_dbt/` into its own storage, so it keeps running the same files even if you edit the workspace later.

## Hint 2

The shape of the file:

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage7/learn_dbt/*.yml
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
-- two more PUTs: models/staging/* and models/marts/*

CREATE DBT PROJECT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.LEARN_DBT
  FROM 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/learn_dbt'
  ...;

ALTER DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT DEPLOY FROM '...';

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;

EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = '...';
```

`PUT` writes to `versions/head/`. The project object reads from `versions/live/`, the live version you added, so deploy before the commit ends it. `IF NOT EXISTS` makes the first run create the object; the `DEPLOY` makes every later run replace its files with your current ones.

## Hint 3

The full file after the `USE` lines:

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage7/learn_dbt/*.yml
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage7/learn_dbt/models/staging/*
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/models/staging/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
PUT file://exercises/stage7/learn_dbt/models/marts/*
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/learn_dbt/models/marts/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

CREATE DBT PROJECT IF NOT EXISTS LEARN_SNOWFLAKE.WORK.LEARN_DBT
  FROM 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/learn_dbt'
  DBT_VERSION = '1.12.3'
  DEFAULT_TARGET = 'prod'
  AUTO_COMPILE = FALSE;

ALTER DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT
  DEPLOY FROM 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/live/learn_dbt';

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;

EXECUTE DBT PROJECT LEARN_SNOWFLAKE.WORK.LEARN_DBT ARGS = 'build --target prod';
```

`*.yml` at the project root picks up `dbt_project.yml`, `profiles.yml` and `dbt_projects_profiles.yml`. It may also pick up the hidden `.user.yml` that local dbt writes; that file does no harm in the workspace. Snowflake reads `dbt_projects_profiles.yml` and ignores `profiles.yml`. `DBT_VERSION = '1.12.3'` matches the dbt 1.12 you run locally. `AUTO_COMPILE = FALSE` keeps the deploy to a file copy, so a dbt error shows up in `EXECUTE DBT PROJECT`, after the commit, and cannot leave the workspace with an open live version.

The build runs with the role in the profile, `LEARN_TRANSFORMER`, which creates `DBT_PROD` and owns everything in it. `ORDERS` gets 99 rows on the first build and keeps 99 on later ones, because its merge updates rows that are already there.

The file is safe to run again. If it stops with "already has a live version", run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ABORT;` and run it again. If `EXECUTE DBT PROJECT` fails, its error is dbt's output: fix the model locally, then run the file again to push and deploy the fix.
