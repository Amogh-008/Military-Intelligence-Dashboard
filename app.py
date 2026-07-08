import streamlit as st

st.set_page_config(
    page_title="Military Intelligence Dashboard",
    page_icon="🛰️",
    layout="wide",
)

st.title("🛰️ HanuMan AI")
st.caption("AI-powered threat detection, analysis & visualization system")

st.markdown(
    """
Manual monitoring of large-scale intelligence data is slow and error-prone.
This system automates analysis of the **Global Terrorism Database**, detects
threat patterns using machine learning, and visualizes the results through
interactive dashboards with geo-spatial and predictive analytics.

**Use the sidebar (or the links below) to navigate:**
"""
)

col1, col2, col3 = st.columns(3)
with col1:
    st.page_link("pages/1_Home.py", label="Home", icon="🏠")
    st.page_link("pages/2_Global_Threat_Map.py", label="Global Threat Map", icon="🗺️")
    st.page_link("pages/3_Country_Analysis.py", label="Country Analysis", icon="🌍")
with col2:
    st.page_link("pages/4_Attack_Prediction.py", label="Attack Prediction", icon="🎯")
    st.page_link("pages/5_Threat_Level_Prediction.py", label="Threat Level Prediction", icon="⚠️")
    st.page_link("pages/6_Forecasting.py", label="Forecasting", icon="📈")
with col3:
    st.page_link("pages/7_AI_Intelligence_Report.py", label="AI Intelligence Report", icon="📝")
    st.page_link("pages/8_Data_Explorer.py", label="Data Explorer", icon="🔎")
    st.page_link("pages/9_Settings.py", label="Settings", icon="⚙️")

st.divider()
st.info("Dataset: Global Terrorism Database (GTD) — via Kaggle "
        "(https://www.kaggle.com/datasets/START-UMD/gtd)")
