import os
import sys

import numpy as np
import plotly.graph_objects as go
import streamlit as st
from sklearn.linear_model import LinearRegression

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="Forecasting", page_icon="📈", layout="wide")
st.title("📈 Attack Frequency Forecasting")

df = load_data()

scope = st.radio("Scope", ["Global", "Specific Country"], horizontal=True)
if scope == "Specific Country":
    country = st.selectbox("Country", sorted(df["country"].unique()))
    data = df[df["country"] == country]
else:
    data = df

years_ahead = st.slider("Years to forecast", 1, 10, 5)

yearly = data.groupby("year").size().reset_index(name="incidents")

if len(yearly) < 2:
    st.warning("Not enough historical data for this selection to build a forecast.")
    st.stop()

X = yearly["year"].values.reshape(-1, 1)
y = yearly["incidents"].values

model = LinearRegression()
model.fit(X, y)

future_years = np.arange(
    yearly["year"].max() + 1, yearly["year"].max() + 1 + years_ahead
).reshape(-1, 1)
future_preds = np.clip(model.predict(future_years), 0, None)

fig = go.Figure()
fig.add_trace(go.Scatter(x=yearly["year"], y=yearly["incidents"], mode="lines+markers", name="Historical"))
fig.add_trace(go.Scatter(
    x=future_years.flatten(), y=future_preds, mode="lines+markers",
    name="Forecast", line=dict(dash="dash", color="red"),
))
fig.update_layout(title="Incident Forecast", xaxis_title="Year", yaxis_title="Incidents")
st.plotly_chart(fig, use_container_width=True)

st.caption(
    "This uses a simple linear-trend model for demonstration purposes. "
    "For production use, consider ARIMA / Prophet with seasonality."
)
