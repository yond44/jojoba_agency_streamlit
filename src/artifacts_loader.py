"""Loader ter-cache untuk semua artefak model (.pkl/.keras), JSON, dan CSV."""
from __future__ import annotations
import json
import joblib
import pandas as pd
import streamlit as st
from src.config import PATHS


@st.cache_resource(show_spinner=False)
def load_churn_sklearn():
    return joblib.load(PATHS["churn_sklearn"])


@st.cache_resource(show_spinner=False)
def load_churn_keras():
    """Mengembalikan (model, preprocessor) atau (None, None) jika TF tak terpasang / file hilang."""
    try:
        if not PATHS["churn_keras"].exists():
            return None, None
        from tensorflow import keras
        model = keras.models.load_model(PATHS["churn_keras"])
        prep = joblib.load(PATHS["churn_keras_prep"])
        return model, prep
    except Exception:
        return None, None


@st.cache_data(show_spinner=False)
def load_churn_features() -> list[str]:
    with open(PATHS["churn_features"]) as f:
        return json.load(f)


@st.cache_resource(show_spinner=False)
def load_kmeans():
    return joblib.load(PATHS["kmeans"])


@st.cache_resource(show_spinner=False)
def load_forecast_model(horizon: str = "monthly"):
    key = "forecast_monthly" if horizon == "monthly" else "forecast_weekly"
    return joblib.load(PATHS[key])


@st.cache_data(show_spinner=False)
def load_csv(key: str) -> pd.DataFrame:
    path = PATHS[key]
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def load_json(key: str):
    path = PATHS[key]
    if not path.exists():
        return {}
    with open(path) as f:
        return json.load(f)
