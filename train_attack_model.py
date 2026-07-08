"""
train_attack_model.py

Trains a RandomForest classifier that predicts the most likely `attack_type`
for an incident given contextual features (country, region, target type,
weapon type, year, month), and saves the model + label encoders to models/.

Run this ONCE from the project root, after placing the dataset at
data/globalterrorism.csv:

    python train_attack_model.py
"""

import os
import pickle

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report

DATA_PATH = "data/globalterrorism.csv"
MODEL_DIR = "models"
os.makedirs(MODEL_DIR, exist_ok=True)

FEATURES = ["country", "region", "target_type", "weapon_type", "year", "month"]
TARGET = "attack_type"

RENAME_MAP = {
    "iyear": "year",
    "imonth": "month",
    "country_txt": "country",
    "region_txt": "region",
    "targtype1_txt": "target_type",
    "weaptype1_txt": "weapon_type",
    "attacktype1_txt": "attack_type",
}


def main():
    print("Loading data...")
    df = pd.read_csv(DATA_PATH, encoding="latin1", low_memory=False)

    # IMPORTANT: select the raw source columns BEFORE renaming. The GTD file
    # has both numeric-code columns (e.g. "country") and text columns
    # (e.g. "country_txt"). Renaming on the full dataframe would create two
    # columns with the same name and break everything downstream.
    source_cols = [c for c in RENAME_MAP.keys() if c in df.columns]
    df = df[source_cols].copy()
    df = df.rename(columns=RENAME_MAP)

    missing = [c for c in FEATURES + [TARGET] if c not in df.columns]
    if missing:
        raise ValueError(f"Dataset is missing required columns: {missing}")

    df = df[FEATURES + [TARGET]].dropna()
    print(f"Rows after cleaning: {len(df):,}")

    # Encode categorical features
    feature_encoders = {}
    df_enc = df.copy()
    for col in ["country", "region", "target_type", "weapon_type"]:
        le = LabelEncoder()
        df_enc[col] = le.fit_transform(df_enc[col].astype(str))
        feature_encoders[col] = le

    target_encoder = LabelEncoder()
    df_enc[TARGET] = target_encoder.fit_transform(df_enc[TARGET].astype(str))

    X = df_enc[FEATURES]
    y = df_enc[TARGET]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    print("Training RandomForestClassifier...")
    model = RandomForestClassifier(
        n_estimators=200, max_depth=20, random_state=42, n_jobs=-1
    )
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print(classification_report(
        y_test, y_pred, target_names=target_encoder.classes_, zero_division=0
    ))

    with open(os.path.join(MODEL_DIR, "attack_prediction_model.pkl"), "wb") as f:
        pickle.dump(model, f)
    with open(os.path.join(MODEL_DIR, "feature_encoders.pkl"), "wb") as f:
        pickle.dump(feature_encoders, f)
    with open(os.path.join(MODEL_DIR, "target_encoder.pkl"), "wb") as f:
        pickle.dump(target_encoder, f)

    print(f"Saved model + encoders to {MODEL_DIR}/")


if __name__ == "__main__":
    main()
