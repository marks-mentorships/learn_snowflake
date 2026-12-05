## Hint 1

Two statements after `USE ROLE ACCOUNTADMIN;`:

1. `CREATE WORKSPACE IF NOT EXISTS` with the full three-part name `LEARN_SNOWFLAKE.WORK.COURSE_WS`.
2. A `PUT` of `exercises/stage0/hello.sql` into the workspace path.

Check that `hello.sql` has a `SELECT` in it, and that you run `snowflake-learn` from the course folder.

## Hint 2

The upload path has this form:

```
snow://workspace/<database>.<schema>.<workspace>/versions/head/
```

The `PUT` statement:

```sql
PUT file://exercises/stage0/hello.sql '<the path above>'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
```

Fill in the path with the course workspace name.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
CREATE WORKSPACE IF NOT EXISTS LEARN_SNOWFLAKE.WORK.COURSE_WS;

PUT file://exercises/stage0/hello.sql 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;
```

To see what is in the workspace:

```sql
LIST 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/';
```

If it says the file does not exist, you ran from another folder. Change to the course folder and verify again.
