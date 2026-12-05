## Hint 1

Four statements after `USE ROLE ACCOUNTADMIN;`:

1. `CREATE WORKSPACE IF NOT EXISTS` with the full three-part name `LEARN_SNOWFLAKE.WORK.COURSE_WS`.
2. `ALTER WORKSPACE ... ADD LIVE VERSION FROM LAST`. A workspace only takes uploads while it has a live version.
3. A `PUT` of `exercises/stage0/hello.sql` into the workspace path.
4. `ALTER WORKSPACE ... COMMIT` to publish the upload. The commit also ends the live version, so the next run can add a new one.

Check that `hello.sql` has a `SELECT` in it, and that you run `snowflake-learn` from the course folder.

## Hint 2

The upload path has this form:

```
snow://workspace/<database>.<schema>.<workspace>/versions/head/
```

The upload, with a live version before it and a commit after it:

```sql
ALTER WORKSPACE <the workspace> ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage0/hello.sql '<the path above>'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE <the workspace> COMMIT;
```

Fill in the workspace name and the path with the course workspace.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
CREATE WORKSPACE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.COURSE_WS;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage0/hello.sql 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
```

To see what is in the workspace:

```sql
LIST 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/';
```

If it says the file does not exist, you ran from another folder. Change to the course folder and verify again.

If it says the workspace already has a live version, an earlier run stopped between `ADD LIVE VERSION` and `COMMIT`. Run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` to keep that upload, or `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ABORT;` to drop it, then verify again.
