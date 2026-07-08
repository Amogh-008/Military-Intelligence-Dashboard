import os
import pickle
import sys

import pandas as pd
import streamlit as st

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

st.set_page_config(page_title="Attack Prediction", page_icon="🎯", layout="wide")
st.title("🎯 Attack Type Prediction")

MODEL_PATH = "models/attack_prediction_model.pkl"
FEAT_ENC_PATH = "models/feature_encoders.pkl"
TARGET_ENC_PATH = "models/target_encoder.pkl"

if not (os.path.exists(MODEL_PATH) and os.path.exists(FEAT_ENC_PATH) and os.path.exists(TARGET_ENC_PATH)):
    st.error("Model not found. Run `python train_attack_model.py` from the project root first.")
    st.stop()

with open(MODEL_PATH, "rb") as f:
    model = pickle.load(f)
with open(FEAT_ENC_PATH, "rb") as f:
    feature_encoders = pickle.load(f)
with open(TARGET_ENC_PATH, "rb") as f:
    target_encoder = pickle.load(f)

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
