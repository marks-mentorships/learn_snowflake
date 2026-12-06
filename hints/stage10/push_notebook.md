## Hint 1

Three statements after `USE ROLE ACCOUNTADMIN;`, the same sequence as the Stage 0 workspace exercise:

1. `ALTER WORKSPACE ... ADD LIVE VERSION FROM LAST`.
2. A `PUT` of `exercises/stage10/explore_orders.ipynb`.
3. `ALTER WORKSPACE ... COMMIT`.

The only new part is the folder: the `PUT` target ends in `notebooks/`, so the file lands at `notebooks/explore_orders.ipynb` in the workspace.

## Hint 2

The workspace path with a folder:

```
snow://workspace/<database>.<schema>.<workspace>/versions/head/<folder>/
```

The upload, with the live version before it and the commit after it:

```sql
ALTER WORKSPACE <the workspace> ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage10/explore_orders.ipynb '<the path with notebooks/>'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE <the workspace> COMMIT;
```

`AUTO_COMPRESS = FALSE` matters: with compression, `PUT` gzips the file and stores `explore_orders.ipynb.gz`, a compressed file rather than a notebook, and the check does not find `explore_orders.ipynb`.

## Hint 3

The full file after the `USE ROLE ACCOUNTADMIN;` line:

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage10/explore_orders.ipynb 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/notebooks/' AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;
```

To see what is in the folder:

```sql
LIST 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/notebooks/';
```

If it says the file does not exist, you ran from another folder. Change to the course folder and verify again.

If it says the workspace already has a live version, an earlier run stopped between `ADD LIVE VERSION` and `COMMIT`. Run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` to keep that upload, or `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ABORT;` to drop it, then verify again.

If it says the workspace does not exist, run `snowflake-learn catch-up 0` to create `COURSE_WS`, then verify again.
