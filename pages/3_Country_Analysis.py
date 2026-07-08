import os
import sys

import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="Country Analysis", page_icon="🌍", layout="wide")
st.title("🌍 Country Analysis")

df = load_data()
country = st.selectbox("Select a country", sorted(df["country"].unique()))
c_df = df[df["country"] == country]

col1, col2, col3 = st.columns(3)
col1.metric("Total Incidents", f"{len(c_df):,}")
col2.metric("Killed", f"{int(c_df['killed'].sum()):,}")
col3.metric("Wounded", f"{int(c_df['wounded'].sum()):,}")

trend = c_df.groupby("year").size().reset_index(name="incidents")
st.plotly_chart(
    px.area(trend, x="year", y="incidents", title=f"Incidents in {country} Over Time"),
    use_container_width=True,
)

c1, c2 = st.columns(2)
with c1:
    at = c_df["attack_type"].value_counts().reset_index()
    at.columns = ["attack_type", "count"]
    st.plotly_chart(
        px.bar(at, x="count", y="attack_type", orientation="h", title="Attack Types"),
        use_container_width=True,
    )
with c2:
    grp = c_df["group_name"].value_counts().head(10).reset_index()
    grp.columns = ["group_name", "count"]
    st.plotly_chart(
        px.bar(grp, x="count", y="group_name", orientation="h", title="Top Groups Involved"),
        use_container_width=True,
    )
