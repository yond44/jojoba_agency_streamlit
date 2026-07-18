"""Konfigurasi terpusat — dimuat sekali dari .env, dipakai di seluruh modul."""
import os
from pathlib import Path
from dotenv import load_dotenv

# Cari .env di root proyek (satu level di atas src/)
ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / ".env")

# --- MongoDB ---
MONGO_URI: str = os.getenv("MONGO_URI", "").strip()
MONGO_DB: str = os.getenv("MONGO_DB", "jojoba_travel").strip()

COL_CHURN: str = os.getenv("MONGO_COLLECTION_CHURN", "ml_churn_scores").strip()
COL_SEGMENTS: str = os.getenv("MONGO_COLLECTION_SEGMENTS", "ml_customer_segments").strip()
COL_FORECAST: str = os.getenv("MONGO_COLLECTION_FORECAST", "ml_forecast_results").strip()
COL_INSIGHTS: str = os.getenv("MONGO_COLLECTION_INSIGHTS", "ml_insights").strip()

# --- Artifacts lokal (dibundel bersama aplikasi) ---
ARTIFACTS_DIR: Path = ROOT_DIR / os.getenv("ARTIFACTS_DIR", "artifacts")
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
