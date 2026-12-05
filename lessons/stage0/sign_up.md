# Sign up and connect

You need your own Snowflake account to do this course. A free trial is enough. This lesson covers the sign-up choices, and then how to connect to the account from your machine.

## The free trial

- The trial lasts 30 days or until you spend $400 of credits, whichever comes first.
- You choose the cloud, the region and the edition at sign-up. You cannot change them later.
- Choose **Enterprise** edition. Masking policies, row access policies and multi-cluster warehouses need it.
- Choose **AWS** as the cloud. The course is written and tested on AWS. Pick the region closest to you.

## What needs a credit card

Most of the course works without a card. Two limits matter:

- AI features on a trial need a credit card on file. Stage 13 (Cortex AI) uses them. Add a card before you reach Stage 13.
- External network access and hybrid tables are capped at 10 credits a day until you add payment. The course does not use them.
- Openflow is not available on trial accounts. The course skips it.

Adding a card does not charge it by itself. Your trial credits are used first.

## If the trial ends

Your trial can end before you finish the course. When it does, sign up for a new trial with a different email address. Then rebuild your work with one command from the course folder:

```bash
uv run snowflake-learn catch-up 3
```

Replace `3` with the stage you had finished. The command rebuilds every object the course expects up to that stage. It is safe to run twice.

Your progress file stays on your machine, so you continue from where you were.

## Connect from your machine

The course checks your work by connecting to your account. It reads one file on your machine: `~/.snowflake/connections.toml`. Both the Python connector (`snowflake-connector-python`) and the `snow` command line tool read this same file.

### Step 1: find your account identifier

In Snowsight, open the account menu at the bottom left, then choose **Account details**. Copy the account identifier. It looks like `myorg-myaccount`.

### Step 2: write the connection file

Create `~/.snowflake/connections.toml` with a block named `learn`:

```toml
[learn]
account = "myorg-myaccount"
user = "YOUR_USER_NAME"
password = "YOUR_PASSWORD"
authenticator = "username_password_mfa"
warehouse = "COMPUTE_WH"
```

Then make the file private:

```bash
chmod 600 ~/.snowflake/connections.toml
```

This file lives in your home folder. Never copy it into the course folder and never commit it.

### Step 3: allow MFA token caching

Trial accounts require multi-factor authentication (MFA). Each new connection would ask you to approve a push on your phone. Token caching asks once, then reuses the approval for up to four hours.

In a Snowsight worksheet, run this once as `ACCOUNTADMIN`:

```sql
ALTER ACCOUNT SET ALLOW_CLIENT_MFA_CACHING = TRUE;
```

The setting `authenticator = "username_password_mfa"` in your file turns caching on for the client. In connector version 5 and later, `client_store_temporary_credential` is already `True` by default.

### Step 4: test it

Install the `snow` command line tool once:

```bash
uv tool install snowflake-cli
```

Then test the connection:

```bash
snow connection test -c learn
```

Approve the push on your phone when it arrives. The next connection in the next four hours does not ask again.

From Python the same block works like this:

```python
import snowflake.connector

with snowflake.connector.connect(connection_name="learn") as conn:
    print(conn.cursor().execute("SELECT CURRENT_USER()").fetchone())
```

To use a different connection name, set `SNOWFLAKE_CONNECTION=othername` before you run `snowflake-learn`. The default is `learn`.

### Why not a programmatic access token?

A programmatic access token (PAT) replaces the password and needs no phone approval. For a human user, Snowflake only accepts a PAT when the user is covered by a network policy. That means you would first lock the account to your IP address. A home or office IP address changes. MFA with token caching works on a fresh trial with one setting, so the course uses it.

## Common pitfalls

- **Account name with a dot or the wrong format.** Use `orgname-accountname`, not the full URL.
- **A missing `authenticator` line.** Without it, the connector sends a plain password and MFA rejects it.
- **Caching never turns on.** The `ALTER ACCOUNT` statement needs `ACCOUNTADMIN`. Check the role in Snowsight.
- **No push arrives.** The connector asks for a push approval by default. Enroll Duo Mobile as your MFA method in Snowsight. A passkey or an authenticator app code cannot answer a push.
- **A file that anyone can read.** `snow` warns when `connections.toml` is too open. Run `chmod 600`.
- **Putting the password in the course folder.** Keep secrets in `~/.snowflake/` only.

## Walkthrough

1. Sign up for a trial. Choose Enterprise and AWS.
2. Write `~/.snowflake/connections.toml` with the `[learn]` block.
3. Run the `ALTER ACCOUNT` statement as `ACCOUNTADMIN`.
4. Run `snow connection test -c learn` and approve the push.
5. Open `exercises/stage0/connect.sql` and press `v` to check it.
