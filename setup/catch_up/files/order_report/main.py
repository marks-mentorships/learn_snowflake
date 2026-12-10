"""Entrypoint of the code bundle ORDER_REPORT: run() counts the orders per status."""
from snowflake.snowpark.context import get_active_session
from snowflake.snowpark.functions import count


def run() -> str:
    session = get_active_session()
    orders = session.table("LEARN_SNOWFLAKE.RAW.RAW_ORDERS")
    total = orders.count()
    by_status = orders.group_by("STATUS").agg(count("*").alias("ORDERS"))
    by_status.write.save_as_table("LEARN_SNOWFLAKE.WORK.ORDER_REPORT_RESULT", mode="overwrite")
    return f"{total} orders"
