## Hint 1

One statement after the `USE` lines: a `CALL` of the stored procedure `SYSTEM$CLASSIFY`.

Classification samples the values of each column and recommends a semantic category, such as `EMAIL` or `NAME`, and a privacy category, such as `IDENTIFIER`. With `NULL` as the options it only reports. To have it set the system tags too, ask for it in the options object.

## Hint 2

The shape of the call:

```sql
CALL SYSTEM$CLASSIFY('LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', {...: true});
```

The option that sets the tags is `auto_tag`. It needs the role that owns the schema, and `ACCOUNTADMIN` owns `WORK`.

## Hint 3

The full file after the `USE` lines:

```sql
CALL SYSTEM$CLASSIFY('LEARN_SNOWFLAKE.WORK.CUSTOMERS_PII', {'auto_tag': true});
```

The result is one JSON value. Under `classification_result`, `EMAIL` has `"semantic_category": "EMAIL"` and a `tags` list with `"tag_applied": true` for `snowflake.core.semantic_category` and `snowflake.core.privacy_category`.

The file is safe to run again: a second call classifies the table again and sets the same tags.

If the call fails with a privilege error, check that the session role is `ACCOUNTADMIN`. If `EMAIL` gets no tag, check that the column holds the addresses. `SYSTEM$CLASSIFY` runs with the caller's rights, and `ACCOUNTADMIN` sees the emails unmasked.
