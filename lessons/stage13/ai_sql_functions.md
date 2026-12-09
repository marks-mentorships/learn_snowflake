# AI SQL functions: AI_COMPLETE, AI_CLASSIFY, AI_EXTRACT

> **Read along. Do not run this on a trial without a card.** The docs say: "AI features are disabled by default on self-service trial accounts." They turn on when you add a credit card, and adding a card "doesn't upgrade the trial to a paid account or end the trial period." The trial page does not list which AI features it means, so this stage treats every Cortex feature as card-gated. Stage 13 has no exercises and no checks. The SQL below uses course tables, and you read it.

A Cortex AI function is a SQL function that calls a large language model (LLM) that Snowflake hosts. You call it in a `SELECT` like any other function, and it runs once per row. Three of them cover most work:

| Function | Does | Returns |
|---|---|---|
| `AI_COMPLETE` | writes text from a prompt | a string |
| `AI_CLASSIFY` | puts an input into one or more of your categories | an object with a `labels` array |
| `AI_EXTRACT` | pulls named facts out of text or a file | an object with a `response` field |

To call any of them, your role needs the `USE AI FUNCTIONS` account-level privilege and one of the `CORTEX_USER` or `AI_FUNCTIONS_USER` database roles.

## AI_COMPLETE

The syntax has two required arguments, the model and the prompt, and four optional ones:

```sql
AI_COMPLETE( <model>, <prompt> [ , <model_parameters>, <response_format>, <show_details> ] )
```

Read along, against the `DBT_PROD` mart from Stage 7:

```sql
SELECT customer_id,
       AI_COMPLETE(
         'claude-sonnet-5',
         CONCAT('Write one friendly sentence about a customer named ', first_name,
                ' who has placed ', number_of_orders, ' orders.')
       ) AS blurb
FROM LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS
LIMIT 5;
```

The model name comes from the docs' own example. Which models you can use depends on your region, and the docs note that "Supported models might have different costs", so check the supported-model list for your account. `model_parameters` can set `temperature` (default 0), `top_p`, `max_tokens` (default 4096, and "small values can result in truncated responses") and `guardrails`. With `show_details => TRUE` the result is a JSON object that includes a `usage` field with the token counts. `AI_COMPLETE` is the newer version of the older `COMPLETE` function.

The `LIMIT 5` is the most important line. The function runs for every row the query returns, and every call costs money.

![an AI function runs once per row the query returns and bills the tokens it reads and writes, so LIMIT 5 on CUSTOMER_ORDERS makes 5 model calls where no LIMIT would make 100; on a trial the AI features need a card on file.](../../images/stage13/ai_sql_functions/ai_per_row.png)

## AI_CLASSIFY

```sql
AI_CLASSIFY( <input>, <list_of_categories> [, <config_object> ] [, <return_error_details> ] )
```

The list needs at least two unique categories. A category is a plain string, or an object with a `label` and an optional `description` of up to 25 words. The categories are case sensitive. The result is an object whose `labels` field is an array: exactly one element by default, several if you set `'output_mode': 'multi'` in the config object.

```sql
SELECT customer_id,
       AI_CLASSIFY(
         CONCAT(first_name, ' has placed ', number_of_orders, ' orders'),
         ['new', 'returning', 'loyal']
       ):labels[0]::STRING AS segment
FROM LEARN_SNOWFLAKE.DBT_PROD.CUSTOMER_ORDERS
LIMIT 5;
```

A word of caution about this example. The answer depends only on `number_of_orders`, a number you already have. A `CASE WHEN number_of_orders >= 3 THEN 'loyal' ...` gives the same label for no tokens and no model, and it gives the same answer every time. Use an AI function when the input is text no rule can read, such as a support message or a review. The course tables hold no free text, so the example borrows a sentence it builds itself.

## AI_EXTRACT

```sql
AI_EXTRACT( text => <text>, responseFormat => <responseFormat> [, scores => TRUE | FALSE ] [, citation => TRUE | FALSE ] )
AI_EXTRACT( file => <file>,  responseFormat => <responseFormat> [, scores => TRUE | FALSE ] [, citation => TRUE | FALSE ] )
```

`responseFormat` says what to extract. The simplest form maps a label to a question:

```sql
SELECT AI_EXTRACT(
  text => 'Hi, order 42 arrived two days late and the box was damaged. Shawn',
  responseFormat => {'order_id': 'What is the order number?',
                     'problem':  'What went wrong with the order?'}
):response AS extracted;
```

The result has a `response` field with the answers, an `error` field, and, with `scores => TRUE`, a `scoring` field with a score from 0 to 1 for each answer. A file input can be a PDF, a Word file, an image and other formats, under 100 MB, read from a stage with `TO_FILE`.

## What it costs

Cortex AI functions are billed by the amount of text they process, in **tokens**. A token is roughly four characters, and the exact size varies by model. The docs give the rate as credits per million tokens, in Snowflake's Service Consumption Table, and the rate differs by model. This lesson states no price, because the table changes.

- **Input and output.** For functions that generate text, such as `AI_COMPLETE`, "both input and output tokens are billable." A longer prompt and a longer answer both cost more.
- **`AI_CLASSIFY`.** The labels, descriptions and examples "are counted as input tokens for each record processed." They are charged on every row, not once per query.
- **`AI_EXTRACT`.** Both input and output tokens are counted, the `responseFormat` counts as input, and "each page in a document is counted as 970 tokens."
- **Hidden prompt text.** Several functions add their own prompt around your text, so the billed tokens exceed the text you wrote.
- **The warehouse.** A warehouse that is running to call the function is billed as always. The docs recommend a size no larger than `MEDIUM`, because a larger one does not speed it up.

To see what you spent, query `SNOWFLAKE.ACCOUNT_USAGE.CORTEX_FUNCTIONS_USAGE_HISTORY` (credits and tokens per call) or `CORTEX_FUNCTIONS_QUERY_USAGE_HISTORY` (per query). The docs say a cancelled query is still charged for what it consumed up to the cancel.

## Common mistakes

- **No `LIMIT` while testing.** A function over a million rows is a million calls.
- **Using a model where `CASE` works.** If a rule gives the answer, use the rule.
- **Long category descriptions on a big table.** They are billed again on every row.
- **Assuming a trial can run it.** On a self-service trial the AI features are off until you add a card.

## Further reading

- Cortex AI functions: https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql
- AI_COMPLETE (single string): https://docs.snowflake.com/en/sql-reference/functions/ai_complete-single-string
- AI_CLASSIFY: https://docs.snowflake.com/en/sql-reference/functions/ai_classify
- AI_EXTRACT: https://docs.snowflake.com/en/sql-reference/functions/ai_extract
- Cost considerations: https://docs.snowflake.com/en/user-guide/snowflake-cortex/aisql-cost
- Trial accounts: https://docs.snowflake.com/en/user-guide/admin-trial-account
