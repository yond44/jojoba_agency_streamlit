"""Koneksi MongoDB dengan fallback otomatis ke artifact lokal.

Prinsip mengikuti notebook: kebenaran hidup di MongoDB (koleksi ml_*),
tapi aplikasi harus tetap bisa dipakai tanpa database (mode demo/offline)
dengan membaca file CSV/JSON di artifacts/exports.
"""
from __future__ import annotations
import pandas as pd
import streamlit as st
from src import config


@st.cache_resource(show_spinner=False)
def get_client():
    """Buat koneksi MongoDB (di-cache). Mengembalikan None jika gagal/tidak dikonfigurasi."""
    if not config.mongo_is_configured():
        return None
    try:
        from pymongo import MongoClient
        client = MongoClient(config.MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        return client
    except Exception:
        return None


def mongo_status() -> str:
    """Mengembalikan 'connected' | 'offline' | 'not_configured'."""
    if not config.mongo_is_configured():
        return "not_configured"
    client = get_client()
    return "connected" if client is not None else "offline"


@st.cache_data(show_spinner=False, ttl=300)
def load_collection_or_csv(collection_name: str, csv_fallback_path, _status: str) -> pd.DataFrame:
    """Ambil data dari koleksi MongoDB; jika tidak tersedia, baca CSV lokal.

    _status dipakai sebagai bagian dari cache key supaya cache tidak stale
    ketika koneksi berubah dari offline -> connected dalam sesi yang sama.
    """
    if _status == "connected":
        client = get_client()
        try:
            db = client[config.MONGO_DB]
            records = list(db[collection_name].find({}, {"_id": 0}))
            if records:
                return pd.DataFrame(records)
        except Exception:
            pass
    # Fallback lokal
    if csv_fallback_path and csv_fallback_path.exists():
        return pd.read_csv(csv_fallback_path)
    return pd.DataFrame()


@st.cache_data(show_spinner=False, ttl=300)
def load_collection_or_json(collection_name: str, json_fallback_path, _status: str):
    if _status == "connected":
        client = get_client()
        try:
            db = client[config.MONGO_DB]
            records = list(db[collection_name].find({}, {"_id": 0}))
            if records:
                return records
        except Exception:
            pass
    if json_fallback_path and json_fallback_path.exists():
        import json
        with open(json_fallback_path) as f:
            return json.load(f)
    return []
