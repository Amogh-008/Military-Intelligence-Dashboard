import streamlit as st

st.set_page_config(page_title="Settings", page_icon="⚙️", layout="wide")
st.title("⚙️ Settings")

st.subheader("About")
st.write(
    """
**Military Intelligence Dashboard** — a Streamlit application for analyzing,
visualizing, and forecasting global terrorism activity using the
Global Terrorism Database (GTD).
"""
)

st.subheader("Data Source")
st.code("Global Terrorism Database on Kaggle\nhttps://www.kaggle.com/datasets/START-UMD/gtd")

st.subheader("Cache")
if st.button("Clear cached data"):
    st.cache_data.clear()
    st.cache_resource.clear()
    st.success("Cache cleared. Reload the app to fetch fresh data.")

st.subheader("Theme")
st.write("Use Streamlit's top-right menu → Settings → Theme to switch between light and dark mode.")
