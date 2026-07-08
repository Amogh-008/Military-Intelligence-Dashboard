import os
import sys

import pandas as pd
import streamlit as st
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from utils.data_loader import load_data

st.set_page_config(page_title="Threat Level Prediction", page_icon="⚠️", layout="wide")
st.title("⚠️ Threat Level Prediction")

df = load_data()

FEATURES = ["region", "attack_type", "target_type", "weapon_type"]


@st.cache_resource(show_spinner="Training threat-level model...")
def train_threat_model(data: pd.DataFrame):
    d = data[FEATURES + ["threat_level"]].dropna()

    encoders = {}
    d_enc = d.copy()
    for col in FEATURES:
        le = LabelEncoder()
        d_enc[col] = le.fit_transform(d_enc[col].astype(str))
        encoders[col] = le

    target_le = LabelEncoder()
    d_enc["threat_level"] = target_le.fit_transform(d_enc["threat_level"])

    clf = RandomForestClassifier(n_estimators=150, max_depth=12, random_state=42, n_jobs=-1)
    clf.fit(d_enc[FEATURES], d_enc["threat_level"])
    return clf, encoders, target_le


model, encoders, target_le = train_threat_model(df)

st.write(
    "Estimate the likely **threat level** (Low / Medium / High / Critical) of an incident "
    "before it happens, based on context alone."
)

col1, col2 = st.columns(2)
with col1:
    region = st.selectbox("Region", sorted(encoders["region"].classes_))
    attack_type = st.selectbox("Attack type", sorted(encoders["attack_type"].classes_))
with col2:
    target_type = st.selectbox("Target type", sorted(encoders["target_type"].classes_))
    weapon_type = st.selectbox("Weapon type", sorted(encoders["weapon_type"].classes_))

if st.button("Predict Threat Level", type="primary"):
    row = pd.DataFrame([{
        "region": encoders["region"].transform([region])[0],
        "attack_type": encoders["attack_type"].transform([attack_type])[0],
        "target_type": encoders["target_type"].transform([target_type])[0],
        "weapon_type": encoders["weapon_type"].transform([weapon_type])[0],
    }])
    pred = model.predict(row)[0]
    label = target_le.inverse_transform([pred])[0]

    colors = {"Low": "🟢", "Medium": "🟡", "High": "🟠", "Critical": "🔴"}
    st.subheader(f"{colors.get(label, '')} Predicted Threat Level: **{label}**")
