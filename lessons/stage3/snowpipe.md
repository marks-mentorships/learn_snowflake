# Snowpipe

`COPY INTO` loads when you run it. Snowpipe loads files as they arrive. This lesson has no exercise: the setup it needs is outside a trial account's reach, and the course data is already loaded.

## A pipe is a saved COPY

A pipe is a schema object that holds one `COPY INTO` statement. Snowpipe runs that statement for each new file in the pipe's stage, on serverless compute that Snowflake manages. There is no warehouse to size, start or suspend.

```sql
CREATE PIPE mydb.myschema.orders_pipe
  AUTO_INGEST = TRUE
  AS
  COPY INTO mydb.myschema.orders
    FROM @mydb.myschema.orders_stage
    FILE_FORMAT = (TYPE = 'JSON')
    MATCH_BY_COLUMN_NAME = CASE_INSENSITIVE;
```

You cannot edit a pipe's definition. To change it, you recreate the pipe.

![COPY INTO loads a batch of files when you run it on the warehouse LEARN_WH_LOAD, while a pipe loads each file as it lands on serverless compute billed per GB loaded.](../../images/stage3/snowpipe/pipe_vs_copy.png)

## How Snowpipe hears about a file

A pipe loads a file only after it learns the file is there. There are two ways:

| Way | How it works | Stages |
|---|---|---|
| Auto-ingest (`AUTO_INGEST = TRUE`) | Your cloud storage sends an event notification when a file lands. For Amazon S3 that goes through SQS, SNS or EventBridge | External stages on S3, Google Cloud Storage or Azure |
| REST API | A pipe without `AUTO_INGEST`. Your program calls the `insertFiles` endpoint with the file names, signing in with a key pair or workload identity federation | Any supported stage, including a named internal stage |

Auto-ingest needs your own cloud bucket and its event setup, which the course does not have. On a trial you can still create a pipe on the internal stage `LANDING`, but it loads nothing until a program calls the REST API. That program would sign in like `LEARN_SVC` from Stage 2, with a key pair. Auto-ingest from internal stages exists only as a preview, on AWS-hosted accounts.

## Load metadata

Each pipe keeps its own load metadata for 14 days and skips a file whose path and name it has seen, even if the file changed. Bulk `COPY` keeps separate metadata on the table for 64 days. Because each method has its own record, loading the same files with both a pipe and `COPY` loads them twice. `TRUNCATE TABLE` does not clear a pipe's metadata.

By default a pipe skips a file that has an error (`ON_ERROR = SKIP_FILE`) and keeps loading the others. A bulk `COPY` stops instead. `COPY_HISTORY` and `SYSTEM$PIPE_STATUS` show what a pipe loaded and what is waiting.

## Cost

Snowpipe charges a fixed number of credits per GB of data loaded. There is no warehouse time and no charge per file.

- Text files, such as CSV and JSON, are billed on their uncompressed size. A 1 GB gzip file that is 5 GB unzipped is billed as 5 GB.
- Binary files, such as Parquet, are billed on their size in storage.

The rate is in the Snowflake Service Consumption Table. The docs work an example at 0.0037 credits per GB: 1,100 GB a day costs about 4 credits a day. The course's three files are under 10 KB together.

## When to use what

| Need | Use |
|---|---|
| A one-time or scheduled batch of files | `COPY INTO` on a warehouse |
| Files that arrive all day, loaded within minutes | Snowpipe |
| Rows or events, loaded within seconds | Snowpipe Streaming |

Neither Snowpipe nor `COPY` can join, filter or aggregate during a load. Load the raw rows, then transform them, which is what dbt does.

## Common pitfalls

- **Expecting a pipe on an internal stage to load by itself.** It needs REST API calls.
- **Loading the same files with a pipe and with COPY.** Each keeps its own metadata, so the rows load twice.
- **Fixing a file and staging it again under the same name.** The pipe has already recorded that name and skips it.
