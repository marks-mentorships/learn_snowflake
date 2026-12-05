# Workspaces

Workspaces is the SQL editor in Snowsight. It replaced Legacy Worksheets. Snowflake began removing worksheets on June 22, 2026 and migrated them automatically.

A workspace holds files, not just one query. It can hold SQL, Python, notebooks (`.ipynb`), dbt projects, Streamlit apps and dashboards (`.dash`).

## Three kinds of workspace

| Kind | Where it lives | Who can see it |
|---|---|---|
| Private | Your personal database | Only you |
| Git-synced | Private, synced to a branch in a Git repository | Only you. It cannot be shared |
| Shared | A schema-level object | Roles that you grant `READ` or `WRITE` on it |

![Private and Git-synced workspaces are only for you, and a shared workspace is a schema object that the course uses.](../../images/stage0/workspaces/workspace_kinds.png)

A shared workspace is a real Snowflake object. You create it and list it with SQL:

```sql
CREATE WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS;

SHOW WORKSPACES IN SCHEMA LEARN_SNOWFLAKE.WORK;
```

The course uses one shared workspace, `LEARN_SNOWFLAKE.WORK.COURSE_WS`. Later stages put SQL, Python and notebook files in it. The checker reads this workspace, not your local folder.

## Files have `snow://` paths

Every file in a shared workspace has a path:

```
snow://workspace/<database>.<schema>.<workspace>/versions/head/<path>
```

For the course workspace, a file called `hello.sql` is here:

```
snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/hello.sql
```

You can upload and list files at that path with SQL. An upload takes three statements:

1. Add a live version. A workspace only takes uploads while it has one.
2. `PUT` the file. Run it from the course folder, because the local path is relative.
3. Commit. This publishes the upload and ends the live version.

```sql
ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS ADD LIVE VERSION FROM LAST;

PUT file://exercises/stage0/hello.sql
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;

LIST 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/';
```

![PUT copies hello.sql from your machine into COURSE_WS, where the checker lists it.](../../images/stage0/course_workspace/put_into_workspace.png)

`AUTO_COMPRESS = FALSE` keeps the file as plain `.sql`. `OVERWRITE = TRUE` lets you upload the same file again after an edit. Because the commit ends the live version, every new upload starts with `ADD LIVE VERSION` again.

## Local files or Snowsight

You can edit in either place:

- Edit the file on your machine, then run `PUT` to push it.
- Edit in Snowsight, in the Workspaces editor.

The course keeps your local file as the starting copy. `reset` restores the local copy. If you let it drop the course objects, it also drops `LEARN_SNOWFLAKE`, and `COURSE_WS` with it, because the workspace lives in that database. Run this exercise again, or `snowflake-learn catch-up 0`, to make it again.

## Git workspaces

A Git-synced workspace connects to a branch of a Git repository. You pull and push from Snowsight. A later stage covers this. For now, remember that a Git workspace is private, so you cannot grant it to a role.

## Common pitfalls

- **Wrong path form.** The path starts with `snow://workspace/`, names the workspace as `<database>.<schema>.<workspace>`, and then continues with `/versions/head/`. Copy it from the example.
- **Running `PUT` from another folder.** `file://exercises/...` is relative to where you run it. The checker runs from the course folder. Do the same.
- **`PUT` with no live version.** The upload fails until you run `ADD LIVE VERSION FROM LAST`. Run it again after every commit.
- **Forgetting to commit.** Until you commit, an upload in a shared workspace is visible only to you. Other users see it after the commit.
- **"Already has a live version".** An earlier run stopped between `ADD LIVE VERSION` and `COMMIT`. Run `ALTER WORKSPACE LEARN_SNOWFLAKE.WORK.COURSE_WS COMMIT;` to keep that upload, or `... ABORT;` to drop it, then run the file again.
- **Looking for Legacy Worksheets.** They are gone. Use Workspaces.
- **Granting a Git workspace.** You cannot. Use a shared workspace for anything others must read.

## Walkthrough

1. Open `exercises/stage0/hello.sql` and write a short `SELECT`. See the example below.
2. Open `exercises/stage0/course_workspace.sql`.
3. Create the workspace, add a live version, upload `hello.sql` with `PUT`, then commit.
4. Press `v` to verify. The checker lists the workspace and looks for `hello.sql`.
5. In Snowsight, open Workspaces, find `COURSE_WS` and see your file.

Example for `hello.sql`:

```sql
SELECT 'hello from the course workspace' AS message;
```
