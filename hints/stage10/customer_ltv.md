## Hint 1

The session is already built for you in `main()`: it reads your `[learn]` connection from `~/.snowflake/connections.toml`, switches to `ACCOUNTADMIN` and `LEARN_WH`, and closes the session at the end, even after an error. You only write `build_customer_ltv(session)`.

Four DataFrame steps: two `session.table(...)` calls, a `join`, a `group_by(...).agg(...)`, and `write.save_as_table(...)`. Then count the rows of the new table and return the count.

Run the script with `uv run --script exercises/stage10/customer_ltv.py` from the course folder. The plain course command `uv run python ...` cannot import Snowpark: it lives only in the script's own environment.

## Hint 2

Rename before the join, so each side has one `ORDER_ID` and nothing else clashes:

```python
from snowflake.snowpark.functions import col, sum as sum_

orders = session.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS").select(
    col("ID").alias("ORDER_ID"), col("USER_ID").alias("CUSTOMER_ID"))
payments = session.table("LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS").select("ORDER_ID", "AMOUNT")
```

`orders.join(payments, "ORDER_ID")` joins on the shared column and keeps it once. Then group by `"CUSTOMER_ID"`, sum `"AMOUNT"` with `.alias("LIFETIME_VALUE")`, and save with `mode="overwrite"`.

## Hint 3

The full file, without the task text at the top:

```python
# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "snowflake-snowpark-python[secure-local-storage]>=1.59",
# ]
# ///
import os

from snowflake.snowpark import Session
from snowflake.snowpark.functions import col, sum as sum_


def build_customer_ltv(session: Session) -> int:
    orders = session.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS").select(
        col("ID").alias("ORDER_ID"), col("USER_ID").alias("CUSTOMER_ID"))
    payments = session.table("LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS").select("ORDER_ID", "AMOUNT")
    ltv = (
        orders.join(payments, "ORDER_ID")
        .group_by("CUSTOMER_ID")
        .agg(sum_("AMOUNT").alias("LIFETIME_VALUE"))
    )
    ltv.write.save_as_table("LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV", mode="overwrite")
    return session.table("LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV").count()


def main() -> None:
    connection_name = os.environ.get("SNOWFLAKE_CONNECTION", "learn")
    session = (
        Session.builder
        .config("connection_name", connection_name)
        # Connector 4.x, which Snowpark needs, caches the MFA token on Linux only when asked.
        .config("client_request_mfa_token", True)
        .create()
    )
    try:
        session.use_role("ACCOUNTADMIN")
        session.use_warehouse("LEARN_WH")
        rows = build_customer_ltv(session)
        print(f"CUSTOMER_LTV has {rows} rows")
    finally:
        session.close()


if __name__ == "__main__":
    main()
```

The script prints `CUSTOMER_LTV has 62 rows`: 62 of the 100 customers have at least one paid order. The largest `LIFETIME_VALUE` is 9900, for customer 51.

If the script stops at `NotImplementedError`, the `raise` line is still in `build_customer_ltv`. If it fails with `ModuleNotFoundError: No module named 'snowflake.snowpark'`, you ran it with `python` or `uv run python`: use `uv run --script`. If it fails with `Invalid connection_name 'learn'`, the `[learn]` block is missing from `~/.snowflake/connections.toml`, or `SNOWFLAKE_CONNECTION` names another block.

The first run in this environment may ask for an MFA approval again. Its connector is version 4, not the course's version 5, and the two do not promise to share a cached MFA token. Approve it once; later runs within the cache lifetime reuse it.
