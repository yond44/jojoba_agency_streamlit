"""Logika prediksi churn — mereplikasi feature engineering di notebook (cell 22-24)."""
from __future__ import annotations
import numpy as np
import pandas as pd

NUM_FEATURES = [
    "recency_days", "frequency", "monetary_total", "monetary_avg", "pax_avg",
    "nights_avg", "tenure_days", "avg_interval", "recency_ratio", "cancel_rate",
    "review_rating", "aspect_value", "has_review", "age",
]
CAT_FEATURES = ["review_sentiment", "segment", "acquisition_channel"]

REVIEW_SENTIMENTS = ["Positive", "Neutral", "Negative", "No Review"]
SEGMENTS = ["Bronze", "Silver", "Gold", "Platinum", "Diamond"]
ACQUISITION_CHANNELS = [
    "Email", "Google Ads", "Instagram", "Mobile App", "Partner Agency",
    "Referral", "TikTok", "Walk-in", "Website", "WhatsApp",
]


def bucket(p: float) -> str:
    if p >= 0.75:
        return "Very High"
    if p >= 0.5:
        return "High"
    if p >= 0.25:
        return "Medium"
    return "Low"


def build_input_row(values: dict) -> pd.DataFrame:
    """Bentuk satu baris DataFrame mentah (sebelum one-hot) dari input form."""
    row = {c: values.get(c) for c in NUM_FEATURES + CAT_FEATURES}
    return pd.DataFrame([row])


def encode_and_align(row_df: pd.DataFrame, feature_columns: list[str]) -> pd.DataFrame:
    """One-hot encode kategori lalu selaraskan kolom persis seperti saat training."""
    encoded = pd.get_dummies(row_df, columns=CAT_FEATURES)
    encoded = encoded.reindex(columns=feature_columns, fill_value=0)
    return encoded


def predict_sklearn(model, encoded_row: pd.DataFrame) -> float:
    return float(model.predict_proba(encoded_row)[:, 1][0])


def predict_keras(model, preprocessor: dict, encoded_row: pd.DataFrame) -> float | None:
    if model is None or preprocessor is None:
        return None
    feats = preprocessor["features"]
    x = encoded_row.reindex(columns=feats, fill_value=0).astype(float)
    x = x.fillna(preprocessor["train_median"])
    x_scaled = preprocessor["scaler"].transform(x)
    proba = model.predict(x_scaled, verbose=0).ravel()[0]
    return float(proba)


def top_permutation_style_hint(feature_columns: list[str], model) -> pd.Series:
    """Perkiraan cepat feature importance dari model sklearn (jika tersedia)."""
    importances = getattr(model, "feature_importances_", None)
    if importances is not None:
        return pd.Series(importances, index=feature_columns).sort_values(ascending=False)
    return pd.Series(dtype=float)
