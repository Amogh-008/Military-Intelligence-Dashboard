import os
import sys

import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data, filter_data

st.set_page_config(page_title="Data Explorer", page_icon="🔎", layout="wide")
st.title("🔎 Data Explorer")

df = load_data()

with st.sidebar:
    st.header("Filters")
    min_y, max_y = int(df["year"].min()), int(df["year"].max())
    year_range = st.slider("Year range", min_y, max_y, (min_y, max_y))
    countries = st.multiselect("Country", sorted(df["country"].unique()))
    attack_types = st.multiselect("Attack type", sorted(df["attack_type"].unique()))

filtered = filter_data(
    df, year_range=year_range, countries=countries or None, attack_types=attack_types or None
)

st.write(f"**{len(filtered):,}** rows match your filters")
st.dataframe(filtered, use_container_width=True, height=550)

csv = filtered.to_csv(index=False).encode("utf-8")
st.download_button("Download filtered data as CSV", csv, "filtered_gtd.csv", "text/csv")
