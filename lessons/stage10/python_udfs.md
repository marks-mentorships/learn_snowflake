# Python UDFs

SQL covers most of what the course has done so far. Some logic reads better in Python: a chain of rules, a parser, a call into a library such as `numpy`. A **user-defined function** (UDF) lets you write that logic in Python and call it from SQL like a built-in function. The Python runs inside the warehouse, next to the data, so no rows leave Snowflake.

## A scalar UDF

A scalar UDF returns one value for each row it is called on:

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

SELECT AMOUNT, LEARN_SNOWFLAKE.WORK.ORDER_SIZE(AMOUNT) FROM LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS;
```

- `LANGUAGE PYTHON` and `RUNTIME_VERSION` pick the Python version the handler runs on. Snowflake supports 3.10, 3.11, 3.12, 3.13 and 3.14 for UDFs and procedures; 3.9 still works but is deprecated, and a free-threaded 3.14t runtime is in preview. The course uses 3.12.
- `HANDLER` names the Python function Snowflake calls for each row. The code between `$$` and `$$` is the module that holds it: an **in-line handler**. A handler can also live in a file on a stage, named with `IMPORTS`.
- Snowflake converts the arguments and the result between SQL and Python types. A `NUMBER` with scale 0, like `AMOUNT`, arrives as a Python `int`, a SQL `NULL` as `None`, and a returned `str` becomes a `STRING`.
- A UDF is a schema object, like a table. Calling it needs `USAGE` on it; creating it needs `CREATE FUNCTION` on the schema.

`RAW_PAYMENTS.AMOUNT` holds cents, so 1000 is $10.00: under $10 is small, under $30 medium, the rest large. Of the 113 payments, 39 are small, 71 medium and 3 large, and the three large ones are exactly 3000. A rule written `amount <= 3000` for medium would find no large payment at all: check the boundary against the data.

![ORDER_SIZE runs the Python handler for each AMOUNT in cents: 39 small payments under 1000, 71 medium under 3000, and 3 large, all exactly 3000.](../../images/stage10/python_udfs/order_size.png)

### What a UDF cannot do

A UDF computes a value inside a query. It cannot run SQL, create a table or change data; that is the job of a stored procedure, in the next lesson. Its code runs in a restricted sandbox inside the warehouse, with no access to the network unless an administrator attaches an external access integration.

The first call after the warehouse resumes is slower, by up to about half a minute: Snowflake installs the handler's packages on the warehouse on first use and keeps them until the warehouse suspends.

## Vectorized UDFs

A scalar handler is called once per row. A **vectorized** UDF gets a batch of rows as a pandas `DataFrame` and returns a pandas `Series` or array, one value per row in the batch. The SQL that calls it does not change.

```sql
CREATE OR REPLACE FUNCTION LEARN_SNOWFLAKE.WORK.CENTS_TO_DOLLARS(amount NUMBER)
  RETURNS FLOAT
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  PACKAGES = ('pandas')
  HANDLER = 'convert'
AS $$
import pandas
from _snowflake import vectorized

@vectorized(input=pandas.DataFrame)
def convert(df):
    return df[0] / 100
$$;
```

The `_snowflake` module exists only inside Snowflake. `df[0]` is the first argument for every row in the batch. Batches hold up to a few thousand rows and each call must finish within 180 seconds; `max_batch_size` caps the batch only when the code cannot handle more. Vectorize when the work is a pandas or numpy operation over a column: one call per batch costs less than one call per row.

## UDTFs: functions that return rows

A **user-defined table function** (UDTF) returns zero or more rows for each input row, and is called in the `FROM` clause with `TABLE(...)`. Its handler is a class:

- `process(self, ...)` runs for each input row and `yield`s output rows as tuples.
- `end_partition(self)`, optional, runs after the last row of a partition and can `yield` more rows, such as a total.
- `__init__(self)`, optional, sets up state for a partition. It cannot output rows.

```sql
CREATE OR REPLACE FUNCTION LEARN_SNOWFLAKE.WORK.RUNNING_TOTALS(method STRING, amount NUMBER)
  RETURNS TABLE (method STRING, amount NUMBER, running_total NUMBER)
  LANGUAGE PYTHON
  RUNTIME_VERSION = '3.12'
  HANDLER = 'RunningTotal'
AS $$
class RunningTotal:
    def __init__(self):
        self._total = 0

    def process(self, method, amount):
        self._total += amount
        yield (method, amount, self._total)
$$;

SELECT t.method, t.amount, t.running_total
FROM LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS p,
     TABLE(LEARN_SNOWFLAKE.WORK.RUNNING_TOTALS(p.PAYMENT_METHOD, p.AMOUNT)
           OVER (PARTITION BY p.PAYMENT_METHOD ORDER BY p.ID)) t;
```

`OVER (PARTITION BY ...)` sends each payment method to its own handler instance, so `self._total` adds up one method's payments, in the order `ORDER BY` gives. `process` must `yield` (or return an iterable of tuples): a `process` that returns `None` stops the processing. This one only repeats `SUM(AMOUNT) OVER (...)`; UDTFs earn their place when one row turns into many, such as splitting a text into tokens, or when the logic needs Python state across the rows of a partition. The exercise does not use these two kinds; they are here so you recognize them.

## Packages

`PACKAGES = ('pandas', 'numpy==1.26.4')` asks Snowflake to install packages for the handler. Packages come from one of two sources:

- **Anaconda.** A curated set of packages built by Anaconda for Snowflake, at no extra cost. `SELECT * FROM INFORMATION_SCHEMA.PACKAGES WHERE LANGUAGE = 'python'` lists them and their versions.
- **The shared PyPI repository**, named with `ARTIFACT_REPOSITORY = snowflake.snowpark.pypi_shared_repository`. Snowflake gives the database role `SNOWFLAKE.PYPI_REPOSITORY_USER` to `PUBLIC` by default.

The `DEFAULT_PYTHON_ARTIFACT_REPOSITORY` parameter on an account, database or schema sets the source for functions that do not name one.

About terms: the page on third-party packages says no separate Anaconda terms apply to use inside Snowflake. The stored procedure overview still describes a one-time step, done by `ORGADMIN` under **Admin > Terms**, to acknowledge the External Offerings Terms, and says that without it you can still use `snowflake-snowpark-python` without a version pin. The course needs no acknowledgment either way: `ORDER_SIZE` imports nothing, and the procedure in the next lesson uses only `snowflake-snowpark-python`, unpinned.

### No network on a trial

A handler cannot reach the internet. Code that calls an API, or a package that downloads data at run time, needs an **external access integration** with a network rule, created by an administrator and named in `EXTERNAL_ACCESS_INTEGRATIONS`. Snowflake does not enable external access for trial accounts by default; your account team can turn it on. The course stays inside that limit: every Python object in Stage 10 uses only packages Snowflake installs itself and reads only your tables.

## Common mistakes

- **`HANDLER` does not match the function name.** It is case-sensitive: `HANDLER = 'Size'` does not find `def size`.
- **Indentation inside `$$`.** SQL ignores spaces; Python does not. Keep the body flush left with four-space indents.
- **A boundary off by one.** `<` and `<=` change the counts. Test the edge values: `ORDER_SIZE(999)`, `ORDER_SIZE(1000)`, `ORDER_SIZE(3000)`.
- **A UDF that runs SQL.** It cannot. Use a stored procedure.

## Walkthrough

1. Open `exercises/stage10/order_size_udf.sql`. Write the function and the count per size.
2. Run it in Snowsight or with `snow sql -c learn -f exercises/stage10/order_size_udf.sql`. Try `SELECT LEARN_SNOWFLAKE.WORK.ORDER_SIZE(3000);`.
3. Press `v`. The check calls `ORDER_SIZE(500)` and `ORDER_SIZE(1000)` and counts the large payments: 3.

## Further reading

- Introduction to Python UDFs: https://docs.snowflake.com/en/developer-guide/udf/python/udf-python-introduction
- `CREATE FUNCTION`: https://docs.snowflake.com/en/sql-reference/sql/create-function
- Vectorized Python UDFs: https://docs.snowflake.com/en/developer-guide/udf/python/udf-python-batch
- Writing a UDTF in Python: https://docs.snowflake.com/en/developer-guide/udf/python/udf-python-tabular-functions
- Using third-party packages: https://docs.snowflake.com/en/developer-guide/udf/python/udf-python-packages
- External network access limitations: https://docs.snowflake.com/en/developer-guide/external-network-access/external-network-access-limitations
