## Hint 1

Two statements after the `USE` lines: a `CREATE OR REPLACE FUNCTION` with a Python handler between `$$` and `$$`, then a `SELECT` that calls the function on `RAW_PAYMENTS.AMOUNT` and groups by its result.

The clauses in order: the name and argument, `RETURNS STRING`, `LANGUAGE PYTHON`, `RUNTIME_VERSION = '3.12'`, `HANDLER = 'size'`, then `AS $$ ... $$`. `HANDLER` names the Python function Snowflake calls once per row.

The amounts are cents: 1000 is $10.00. Under 1000 is small, under 3000 is medium, 3000 and more is large. A payment of exactly 3000 is large.

## Hint 2

The shape of the function:

```sql
CREATE OR REPLACE FUNCTION LEARN_SNOWFLAKE.WORK.ORDER_SIZE(amount NUMBER)
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  HANDLER = 'size'
AS $$
def size(amount):
    ...
$$;
```

The handler gets `amount` as a Python `int`, or `None` for a SQL `NULL`. Return `None` first for a missing amount, then compare with `<`, the smaller limit first.

The count groups by the function call:

```sql
SELECT LEARN_SNOWFLAKE.WORK.ORDER_SIZE(AMOUNT) AS PAYMENT_SIZE, COUNT(*) AS PAYMENTS
FROM ...
GROUP BY PAYMENT_SIZE;
```

## Hint 3

The full file after the `USE` lines:

```sql
CREATE OR REPLACE FUNCTION LEARN_SNOWFLAKE.WORK.ORDER_SIZE(amount NUMBER)
  RETURNS STRING
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  HANDLER = 'size'
AS $$
def size(amount):
    if amount is None:
        return None
    if amount < 1000:
        return 'small'
    if amount < 3000:
        return 'medium'
    return 'large'
$$;

SELECT LEARN_SNOWFLAKE.WORK.ORDER_SIZE(AMOUNT) AS PAYMENT_SIZE, COUNT(*) AS PAYMENTS
FROM LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS
GROUP BY PAYMENT_SIZE
ORDER BY PAYMENT_SIZE;
```

The result: `large` 3, `medium` 71, `small` 39, for the 113 payments. The three large payments are exactly 3000 each, so `amount <= 3000` for medium would give no large payment at all.

The first call can take up to half a minute while the warehouse starts the Python runtime; later calls are fast.

If Snowflake says the handler is not found, `HANDLER` must match the Python function name exactly: `size`, lower case. If it says `invalid syntax`, check the indentation inside `$$`: Python counts the spaces, SQL does not.
