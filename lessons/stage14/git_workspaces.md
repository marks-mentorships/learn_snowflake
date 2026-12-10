# Git-synced workspaces

Stage 0 put your SQL files in `COURSE_WS`, a workspace inside `LEARN_SNOWFLAKE`. A workspace edits files in Snowsight, and `COURSE_WS` keeps them in Snowflake only: no branches, and no copy outside the account. A **Git workspace** is a workspace that syncs with a branch of a Git repository, so the files you edit in Snowsight live in Git. Stage 14 has no exercises and no checks. It is read-along, and it covers the Snowsight side of the same idea the other two lessons cover from the command line.

## What you can do in one

The docs list these actions in a Git workspace:

- create a new branch, switch branches, or fetch a remote branch;
- pull the latest changes from the repository;
- see which files you added, changed or deleted (marked `A`, `M`, `D` in the Changes tab);
- commit and push your changes from Snowsight, with a diff view;
- resolve conflicts in the workspace.

The docs say a Git workspace can hold the files for Streamlit apps, notebooks and dbt projects. Those are Stages 11, 10 and 7 of this course.

## Connect a repository

Two points trip people up before the first click.

**You cannot connect `COURSE_WS` to a Git repository.** The docs: "An existing private or shared workspace can't be connected to a Git repository." The page says nothing about workspaces made with `CREATE WORKSPACE`, which is how the course made `COURSE_WS`, so plan as if it cannot be done. The path that works is the reverse: create a **new** workspace from a repository, then copy the files you want to keep into it and commit.

**A Git workspace belongs to you, not to a role.** The docs: it "is always owned by the user who creates it" and "you can't share a Git workspace with other users or roles, so each user who wants to work with the repository creates their own Git workspace." If a task or stored procedure must read files from a repository, use a **Git repository clone** instead, which is a read-only object owned by a role.

![a Git workspace is a new workspace created from a repository, owned by you and not shared, while COURSE_WS cannot be connected so you copy its files in; pushing and pulling moves files, never tables.](../../images/stage14/git_workspaces/git_workspace.png)

To create one in Snowsight:

1. Open **Workspaces > Workspaces**, and in the Workspaces menu select **From Git repository**.
2. Paste the repository URL, for example `https://github.com/my-user/my-repo-name`.
3. Pick an **API integration** that allows that URL. Creating one needs the `CREATE API INTEGRATION` privilege, which many accounts keep for admins. If someone else made it, your current role needs `USAGE` on it.
4. Pick how to sign in: **OAuth2**, a **personal access token** stored in a secret, or **Public repository**. A public repository needs no sign-in, and you cannot push to it from the workspace.
5. Select **Create**.

The repository needs at least one branch, because an empty repository is not supported, and it must be under 2 GB. By default commits carry your Snowflake name and email, which you can change under Changes with **Edit credentials**.

## The course folder as the Git version

Your course folder on your machine is already a Git repository if you cloned it. The catch-up files and the exercise files are plain text, so they work in Git as they are. A workable pattern:

1. Fork the course repository, or make your own repository for your answers.
2. Create a Git workspace from it.
3. Edit the SQL in Snowsight, and commit and push.
4. Pull on your machine, or pull in the workspace after you commit and push locally.

What does not move are the Snowflake objects. A pull changes files, not tables. The files describe objects; something must still run them. The next two lessons are about that.

## Common mistakes

- **Trying to connect `COURSE_WS`.** Create a new Git workspace and copy files in.
- **Planning to share one Git workspace.** Each person creates their own.
- **Pushing to a public repository from a workspace.** The docs say that is not possible.
- **Believing a pull updates your tables.** It updates files only.

## Further reading

- Integrate workspaces with a Git repository: https://docs.snowflake.com/en/user-guide/ui-snowsight/workspaces-git
