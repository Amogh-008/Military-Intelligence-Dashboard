import os
import sys

import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="Attack Prediction", page_icon="🎯", layout="wide")
st.title("🎯 Attack Type Prediction")

df = load_data()

FEATURES = ["country", "region", "target_type", "weapon_type", "year", "month"]


@st.cache_resource(show_spinner="Training attack-type model (first run only)...")
def train_attack_model(data: pd.DataFrame):
    d = data.copy()
    if "month" not in d.columns:
        d["month"] = 1  # fallback if month wasn't loaded for some reason
    d = d[FEATURES + ["attack_type"]].dropna()

    encoders = {}
    d_enc = d.copy()
    for col in ["country", "region", "target_type", "weapon_type"]:
        le = LabelEncoder()
        d_enc[col] = le.fit_transform(d_enc[col].astype(str))
        encoders[col] = le

    target_le = LabelEncoder()
    d_enc["attack_type"] = target_le.fit_transform(d_enc["attack_type"].astype(str))

    clf = RandomForestClassifier(n_estimators=150, max_depth=18, random_state=42, n_jobs=-1)
    clf.fit(d_enc[FEATURES], d_enc["attack_type"])
    return clf, encoders, target_le


model, feature_encoders, target_encoder = train_attack_model(df)

st.write("Enter incident context to predict the most likely **attack type**.")

col1, col2 = st.columns(2)
with col1:
    country = st.selectbox("Country", sorted(feature_encoders["country"].classes_))
    region = st.selectbox("Region", sorted(feature_encoders["region"].classes_))
    year = st.number_input("Year", min_value=1970, max_value=2035, value=2026)
with col2:
    target_type = st.selectbox("Target type", sorted(feature_encoders["target_type"].classes_))
    weapon_type = st.selectbox("Weapon type", sorted(feature_encoders["weapon_type"].classes_))
    month = st.number_input("Month", min_value=1, max_value=12, value=1)

if st.button("Predict Attack Type", type="primary"):
    row = pd.DataFrame([{
        "country": feature_encoders["country"].transform([country])[0],
        "region": feature_encoders["region"].transform([region])[0],
        "target_type": feature_encoders["target_type"].transform([target_type])[0],
        "weapon_type": feature_encoders["weapon_type"].transform([weapon_type])[0],
        "year": year,
        "month": month,
    }])

    pred = model.predict(row)[0]
    label = target_encoder.inverse_transform([pred])[0]
    proba = model.predict_proba(row)[0]
    conf = proba.max() * 100

    st.success(f"Predicted attack type: **{label}** (confidence: {conf:.1f}%)")

    top_idx = proba.argsort()[::-1][:5]
    top_df = pd.DataFrame({
        "attack_type": target_encoder.inverse_transform(top_idx),
        "probability": proba[top_idx],
    }).set_index("attack_type")
    st.bar_chart(top_df)
