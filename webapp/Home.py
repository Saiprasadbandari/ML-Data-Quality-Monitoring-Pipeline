import streamlit as st

from api_client import health

st.set_page_config(
    page_title="House Price Prediction",
    page_icon="🏠",
)

st.title("🏠 House Price Prediction")

st.write(
    "Welcome to our House Price Prediction project."
)

try:
    status = health()

    st.success(
        f"API Status: {status['status']}"
    )

except Exception:

    st.error("FastAPI is not running.")
