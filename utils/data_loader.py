"""
utils/data_loader.py
Loads and standardizes the Global Terrorism Database (GTD) CSV so every
page in the app can rely on the same clean column names.

If the CSV isn't present locally (e.g. on Streamlit Cloud, where the file
is too large to commit to GitHub), it is downloaded once from DATA_URL
and cached on disk for the life of the container.
"""

import os

import pandas as pd
import requests
import streamlit as st

DATA_PATH = "data/globalterrorism.csv"

# Direct download link to a GitHub Release asset (or any other direct-download
# host). Only used as a fallback if DATA_PATH doesn't already exist locally.
# Replace with your own release asset URL.
DATA_URL = "https://github.com/Amogh-008/Military-Intelligence-Dashboard/releases/download/v1.0-data/globalterrorism.csv"

# Maps raw GTD column names -> clean names used throughout the app
RENAME_MAP = {
    "iyear": "year",
    "imonth": "month",
    "iday": "day",
    "country_txt": "country",
    "region_txt": "region",
    "provstate": "state",
    "city": "city",
    "latitude": "latitude",
    "longitude": "longitude",
    "attacktype1_txt": "attack_type",
    "targtype1_txt": "target_type",
    "weaptype1_txt": "weapon_type",
    "gname": "group_name",
    "nkill": "killed",
    "nwound": "wounded",
    "summary": "summary",
    "success": "success",
    "suicide": "suicide",
}


def _ensure_data_downloaded(path: str = DATA_PATH, url: str = DATA_URL) -> None:
    """Download the dataset if it isn't already on disk."""
    if os.path.exists(path) and os.path.getsize(path) > 0:
        return

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with st.spinner("Downloading dataset (first run only, ~150MB)..."):
        resp = requests.get(url, stream=True, timeout=60)
        resp.raise_for_status()
        tmp_path = path + ".part"
        with open(tmp_path, "wb") as f:
            for chunk in resp.iter_content(chunk_size=1024 * 1024):
                if chunk:
                    f.write(chunk)
        os.replace(tmp_path, path)  # atomic rename once fully downloaded


@st.cache_data(show_spinner="Loading terrorism dataset...")
def load_data(path: str = DATA_PATH) -> pd.DataFrame:
    _ensure_data_downloaded(path)

    # Only read the columns we actually use — cuts memory use dramatically
    # since the raw GTD file has 135 columns and we only need ~17.
    usecols = list(RENAME_MAP.keys())
    df = pd.read_csv(path, encoding="latin1", low_memory=False, usecols=lambda c: c in usecols)

    # IMPORTANT: select the raw source columns BEFORE renaming. The GTD file
    # has both numeric-code columns (e.g. "country") and text columns
    # (e.g. "country_txt"). Renaming on the full dataframe would create two
    # columns with the same name and corrupt every downstream operation.
    source_cols = [c for c in RENAME_MAP.keys() if c in df.columns]
    df = df[source_cols].copy()
    df = df.rename(columns=RENAME_MAP)

    df["killed"] = df.get("killed", pd.Series(dtype=float)).fillna(0)
    df["wounded"] = df.get("wounded", pd.Series(dtype=float)).fillna(0)
    df["casualties"] = df["killed"] + df["wounded"]

    # Need coordinates + year for the mapping / trend pages
    df = df.dropna(subset=["latitude", "longitude", "year"])
    df["year"] = df["year"].astype(int)

    # Fill remaining categorical NaNs so selectboxes / models don't break
    for col in ["country", "region", "attack_type", "target_type", "weapon_type", "group_name"]:
        if col in df.columns:
            df[col] = df[col].fillna("Unknown")

    df["threat_level"] = df["casualties"].apply(_threat_level)

    return df


def _threat_level(casualties: float) -> str:
    if casualties == 0:
        return "Low"
    elif casualties <= 10:
        return "Medium"
    elif casualties <= 50:
        return "High"
    else:
        return "Critical"


def filter_data(df, year_range=None, countries=None, regions=None, attack_types=None):
    """Apply common sidebar filters used across multiple pages."""
    out = df.copy()
    if year_range:
        out = out[(out["year"] >= year_range[0]) & (out["year"] <= year_range[1])]
    if countries:
        out = out[out["country"].isin(countries)]
    if regions:
        out = out[out["region"].isin(regions)]
    if attack_types:
        out = out[out["attack_type"].isin(attack_types)]
    return out
