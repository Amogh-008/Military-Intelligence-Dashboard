import os
import sys

import plotly.express as px
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data, filter_data

st.set_page_config(page_title="Global Threat Map", page_icon="🗺️", layout="wide")
st.title("🗺️ Global Threat Map")

df = load_data()

with st.sidebar:
    st.header("Filters")
    min_y, max_y = int(df["year"].min()), int(df["year"].max())
    year_range = st.slider("Year range", min_y, max_y, (max(max_y - 5, min_y), max_y))
    regions = st.multiselect("Region", sorted(df["region"].unique()))
    attack_types = st.multiselect("Attack type", sorted(df["attack_type"].unique()))

filtered = filter_data(
    df, year_range=year_range, regions=regions or None, attack_types=attack_types or None
)

st.write(f"Showing **{len(filtered):,}** incidents")

fig = px.scatter_mapbox(
    filtered,
    lat="latitude",
    lon="longitude",
    color="threat_level",
    size="casualties",
    size_max=25,
    hover_name="country",
    hover_data=["city", "attack_type", "killed", "wounded"],
    color_discrete_map={"Low": "green", "Medium": "gold", "High": "orange", "Critical": "red"},
    zoom=1,
    height=650,
    mapbox_style="carto-positron",
)
st.plotly_chart(fig, use_container_width=True)
