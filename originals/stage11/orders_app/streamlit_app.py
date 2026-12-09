import streamlit as st
from snowflake.snowpark.context import get_active_session

st.title("Orders")

session = get_active_session()
orders = session.table("LEARN_SNOWFLAKE.DBT_PROD.ORDERS")

st.metric("Orders", orders.count())

by_status = orders.group_by("STATUS").count().to_pandas()
st.bar_chart(by_status, x="STATUS", y="COUNT")
