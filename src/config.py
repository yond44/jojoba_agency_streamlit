"""Konfigurasi terpusat.

Sumber setting dicek dengan urutan prioritas:
1. st.secrets       -> cara NATIF Streamlit untuk menyimpan secret. Ini yang
                        dipakai saat deploy ke Streamlit Community Cloud
                        (Streamlit TIDAK membaca file .env sama sekali di sana).
                        Diisi lewat .streamlit/secrets.toml (lokal) atau
                        menu "Settings -> Secrets" di dashboard Streamlit Cloud.
2. .env / env var   -> cara umum untuk development lokal, dibaca lewat
                        python-dotenv. Berguna kalau kamu menjalankan app di
                        luar Streamlit Cloud (Docker, VM, dsb).
3. Nilai default     -> supaya app tetap bisa jalan (mode lokal/artifact).
"""
import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")


def _get_setting(key: str, default: str = "") -> str:
    try:
        import streamlit as st
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass  # secrets.toml tidak ada / belum di dalam runtime Streamlit -> lanjut ke .env
    return os.getenv(key, default)


# --- MongoDB ---
MONGO_URI: str = _get_setting("MONGO_URI", "").strip()
MONGO_DB: str = _get_setting("MONGO_DB", "jojoba_travel").strip()

COL_CHURN: str = _get_setting("MONGO_COLLECTION_CHURN", "ml_churn_scores").strip()
COL_SEGMENTS: str = _get_setting("MONGO_COLLECTION_SEGMENTS", "ml_customer_segments").strip()
COL_FORECAST: str = _get_setting("MONGO_COLLECTION_FORECAST", "ml_forecast_results").strip()
COL_INSIGHTS: str = _get_setting("MONGO_COLLECTION_INSIGHTS", "ml_insights").strip()

# --- Artifacts lokal (dibundel bersama aplikasi) ---
ARTIFACTS_DIR: Path = ROOT_DIR / _get_setting("ARTIFACTS_DIR", "artifacts")
MODELS_DIR: Path = ARTIFACTS_DIR / "models"
EXPORTS_DIR: Path = ARTIFACTS_DIR / "exports"

# --- Path artefak spesifik ---
PATHS = {
    "churn_sklearn": MODELS_DIR / "churn_model_sklearn.pkl",
    "churn_keras": MODELS_DIR / "churn_model.keras",
    "churn_keras_prep": MODELS_DIR / "churn_keras_preprocessor.pkl",
    "churn_features": MODELS_DIR / "churn_features.json",
    "kmeans": MODELS_DIR / "kmeans_segmentation.pkl",
    "forecast_monthly": MODELS_DIR / "revenue_forecast_monthly.pkl",
    "forecast_weekly": MODELS_DIR / "revenue_forecast_weekly.pkl",
    "churn_scores_all": EXPORTS_DIR / "churn_scores_all_customers.csv",
    "churn_scores_test": EXPORTS_DIR / "churn_scores_test.csv",
    "customer_segments": EXPORTS_DIR / "customer_segments.csv",
    "revenue_forecast_results": EXPORTS_DIR / "revenue_forecast_results.csv",
    "insights_rag": EXPORTS_DIR / "insights_for_rag.json",
    "cleaning_audit": EXPORTS_DIR / "cleaning_audit.json",
}

BRAND = {
    "name": "Jojoba Travel",
    "primary": "#2a9d8f",
    "primary_dark": "#21867a",
    "dark": "#264653",
    "yellow": "#e9c46a",
    "orange": "#e76f51",
    "bg": "#0f1b1e",
}


def mongo_is_configured() -> bool:
    return bool(MONGO_URI)
