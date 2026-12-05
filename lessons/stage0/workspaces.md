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

You can upload and list files at that path with SQL. Run `PUT` from the course folder, because the local path is relative:

```sql
PUT file://exercises/stage0/hello.sql
  'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/'
  AUTO_COMPRESS = FALSE OVERWRITE = TRUE;

LIST 'snow://workspace/LEARN_SNOWFLAKE.WORK.COURSE_WS/versions/head/';
```

![PUT copies hello.sql from your machine into COURSE_WS, where the checker lists it.](../../images/stage0/course_workspace/put_into_workspace.png)

`AUTO_COMPRESS = FALSE` keeps the file as plain `.sql`. `OVERWRITE = TRUE` lets you upload the same file again after an edit.

## Local files or Snowsight

You can edit in either place:

- Edit the file on your machine, then run `PUT` to push it.
- Edit in Snowsight, in the Workspaces editor.

The course keeps your local file as the starting copy. `reset` restores the local copy only. It does not change what is already in the workspace.

## Git workspaces

A Git-synced workspace connects to a branch of a Git repository. You pull and push from Snowsight. A later stage covers this. For now, remember that a Git workspace is private, so you cannot grant it to a role.

## Common pitfalls

- **Wrong path form.** The path starts with `snow://workspace/`, names the workspace as `<database>.<schema>.<workspace>`, and then continues with `/versions/head/`. Copy it from the example.
- **Running `PUT` from another folder.** `file://exercises/...` is relative to where you run it. The checker runs from the course folder. Do the same.
- **Missing files for teammates.** In a shared workspace, files uploaded by one user must be published before other users see them. The course workspace is only yours, so you do not need this yet.
- **Looking for Legacy Worksheets.** They are gone. Use Workspaces.
- **Granting a Git workspace.** You cannot. Use a shared workspace for anything others must read.

## Walkthrough

1. Open `exercises/stage0/hello.sql` and write a short `SELECT`. See the example below.
2. Open `exercises/stage0/course_workspace.sql`.
3. Create the workspace, then upload `hello.sql` into it.
4. Press `v` to verify. The checker lists the workspace and looks for `hello.sql`.
5. In Snowsight, open Workspaces, find `COURSE_WS` and see your file.

Example for `hello.sql`:

```sql
SELECT 'hello from the course workspace' AS message;
```
