import os
import sys

import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="Home", page_icon="🏠", layout="wide")
st.title("🏠 Home — Overview")

df = load_data()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Incidents", f"{len(df):,}")
col2.metric("Countries Affected", df["country"].nunique())
col3.metric("Total Killed", f"{int(df['killed'].sum()):,}")
col4.metric("Total Wounded", f"{int(df['wounded'].sum()):,}")

st.divider()

c1, c2 = st.columns(2)
with c1:
    yearly = df.groupby("year").size().reset_index(name="incidents")
    fig = px.line(yearly, x="year", y="incidents", title="Incidents Over Time", markers=True)
    st.plotly_chart(fig, use_container_width=True)

with c2:
    top_countries = df["country"].value_counts().head(10).reset_index()
    top_countries.columns = ["country", "incidents"]
    fig2 = px.bar(
        top_countries, x="incidents", y="country", orientation="h",
        title="Top 10 Most Affected Countries",
    )
    fig2.update_layout(yaxis={"categoryorder": "total ascending"})
    st.plotly_chart(fig2, use_container_width=True)

st.subheader("Attack Type Distribution")
attack_counts = df["attack_type"].value_counts().reset_index()
attack_counts.columns = ["attack_type", "count"]
fig3 = px.pie(attack_counts, names="attack_type", values="count", hole=0.4)
st.plotly_chart(fig3, use_container_width=True)
