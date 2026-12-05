# Learn Snowflake

An interactive, rustlings-style CLI for learning Snowflake. You write SQL exercises, and the checker reads your own Snowflake trial account to confirm each one.

## Before you start

The course runs against a real Snowflake account, not a local copy. You sign up for a free trial in Stage 0. You should already be comfortable with:

- **SQL.** `SELECT`, `JOIN`, `GROUP BY` and CTEs. The course teaches Snowflake, not SQL basics.
- **A terminal.** You run one command to start the course, and a few more to set up the connection.

Sign-up choices that matter:

- Choose **Enterprise** edition. Multi-cluster warehouses, masking policies and row access policies need it.
- Choose **AWS** as the cloud. The course is written and tested on AWS. Pick the region closest to you.
- You cannot change the edition or the cloud later.
- Add a credit card before you reach Stage 13 (Cortex AI). AI features on a trial need a card on file. Adding a card does not charge it by itself. Your trial credits are used first.

## Prerequisites

- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Python 3.11 or later
- A Snowflake trial account (Enterprise, AWS)
- [VSCode](https://code.visualstudio.com/) (recommended editor)

## Setup

**1. Clone the repo and open the course folder:**

```bash
git clone https://github.com/marks-mentorships/learn-data.git
cd learn-data/snowflake
code .
```

**2. Install the course:**

```bash
uv sync
```

This installs the Snowflake Python connector and the `snowflake-learn` command.

**3. Write the connection file.**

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

The file lives in your home folder. Never copy it into the course folder and never commit it. The lesson "Sign up and connect" explains each line, how to find your account identifier, and how to turn on MFA token caching.

To use a different connection name, set `SNOWFLAKE_CONNECTION=othername`. The default is `learn`.

## Running

```bash
uv run snowflake-learn
```

The checker connects to your account with the `learn` connection. Progress is saved to `progress.txt` in the course folder.

## Interactive session

Inside the session, you use single-key commands.

**Lessons:**

| Key | Action |
| --- | --- |
| `l` | Open the lesson in your browser |
| `n` | Go to the next item |
| `p` | Go back to the previous item |
| `c` | Open the full curriculum in your browser |
| `r` | Reset progress only (start again from item 1) |
| `q` | Quit |

**Exercises:**

| Key | Action |
| --- | --- |
| `l` | Open the lesson for this exercise |
| `v` | Verify your solution against your account |
| `h` | Show hints |
| `n` | Go to the next item (the exercise must pass first) |
| `p` | Go back to the previous item |
| `c` | Open the full curriculum in your browser |
| `x` | Restore the exercise file to its starting scaffold |
| `r` | Reset progress only (start again from item 1) |
| `q` | Quit |

## CLI commands

```bash
uv run snowflake-learn                 # start the interactive session
uv run snowflake-learn --go 5          # jump to an item by position or id, then start
uv run snowflake-learn list            # list every item and its status
uv run snowflake-learn curriculum      # open the full curriculum in your browser
uv run snowflake-learn quiz            # run the quiz for every stage
uv run snowflake-learn reset-progress  # reset progress only
uv run snowflake-learn reset           # reset progress, restore every exercise file,
                                       # and offer to drop LEARN_SNOWFLAKE, LEARN_WH
                                       # and LEARN_WH_LOAD in your account
uv run snowflake-learn catch-up N      # rebuild every course object up to the end of stage N
```

`catch-up` is for a new account. If your trial ends, sign up again with a different email, update `connections.toml`, and run `catch-up` with the last stage you finished. It is safe to run twice. Your progress file stays on your machine, so you continue where you were.

## How exercises work

Each item is a lesson or an exercise. For a lesson, press `l` to read it, then `n` to move on. For an exercise, read the lesson, then edit the SQL file the CLI points you at, such as `exercises/stage0/course_setup.sql`. Press `v`. The checker runs your file against your account, then reads the objects it made and compares each setting. Fix any failure and press `v` again. Press `n` once every check passes.

The course keeps what it creates in a few named objects: database `LEARN_SNOWFLAKE` with schema `WORK`, warehouses `LEARN_WH` and `LEARN_WH_LOAD`, role `LEARN_ROLE`, resource monitor `LEARN_MONITOR`, and the shared workspace `LEARN_SNOWFLAKE.WORK.COURSE_WS`.

## Cost

The trial gives you 30 days or $400 of credits, whichever comes first. The course is built to use a small part of that:

- `LEARN_WH` is X-Small, which uses 1 credit per hour while it runs.
- Billing is per second, with a 60 second minimum each time a warehouse resumes.
- Every course warehouse has `AUTO_SUSPEND = 60`, so an idle warehouse stops billing after one minute.
- The resource monitor `LEARN_MONITOR` has a quota of 10 credits. It notifies you at 80 percent and suspends its warehouses at 100 percent.

Check what you spend in Snowsight, or with the query in the lesson "Snowflake architecture".
