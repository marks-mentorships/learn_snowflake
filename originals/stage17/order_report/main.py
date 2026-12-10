"""Entrypoint of the code bundle ORDER_REPORT: run() counts the orders per status.

Snowflake injects a Snowpark session when the bundle runs, so there is no
login in this file. EXECUTE CODE BUNDLE calls run() through
ENTRYPOINT = 'main.py:run' and returns what run() returns as the value of the
column RETURN_VALUE.

Task: finish run().
  Save by_status as LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT with
  save_as_table(..., mode="overwrite"), then remove the raise line.
"""
from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import count


def run() -> str:
    session = get_active_session()
    orders = session.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")
    total = orders.count()
    by_status = orders.group_by("STATUS").agg(count("*").alias("ORDERS"))
    # TODO: save by_status as LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT
    raise NotImplementedError("save by_status")
    return f"{total} orders"
