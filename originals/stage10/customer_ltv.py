# /// script
# requires-python = ">=3.11,<3.15"
# dependencies = [
#     "snowflake-snowpark-python[secure-local-storage]>=1.59",
# ]
# ///
"""Exercise: run Snowpark from your laptop.

Goal: build each customer's lifetime value with Snowpark DataFrames. The code
runs on your laptop, but every DataFrame turns into SQL that runs in your
warehouse, so no rows travel to your laptop until you ask for them.

Task (write it in build_customer_ltv below):
  1. Read LEARN_SNOWFLAKE.RAW.RAW_ORDERS and LEARN_SNOWFLAKE.RAW.RAW_PAYMENTS
     with session.table(...).
  2. Join them: RAW_PAYMENTS.ORDER_ID matches RAW_ORDERS.ID.
  3. Per customer (RAW_ORDERS.USER_ID, named CUSTOMER_ID), sum AMOUNT as
     LIFETIME_VALUE.
  4. Save the result, with exactly the columns CUSTOMER_ID and LIFETIME_VALUE,
     as LEARN_SNOWFLAKE.WORK.CUSTOMER_LTV with save_as_table(...,
     mode="overwrite").
  5. Return the number of rows in CUSTOMER_LTV.

Tips:
  Both tables have an ID column. Select and rename the columns you need
  before the join, then join on a column name both sides share.
  Import sum from snowflake.snowpark.functions as sum_, so it does not hide
  Python's built-in sum.

Run it from the course folder:  uv run --script exercises/stage10/customer_ltv.py
The first run downloads Snowpark into uv's cache, so it needs the network.

Check it: press v in snowflake-learn. It runs this script the same way, then
counts the rows of CUSTOMER_LTV and reads the largest LIFETIME_VALUE.
"""
import os

from snowflake.snowpark import Session


def build_customer_ltv(session: Session) -> int:
    # TODO: steps 1 to 5
    raise NotImplementedError("write build_customer_ltv")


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
