"""Logika segmentasi customer — replikasi RFM + K-Means (cell 28)."""
from __future__ import annotations
import numpy as np
import pandas as pd


def predict_cluster(kmeans_bundle: dict, recency_days: float, frequency: float,
                     monetary_total: float) -> int:
    scaler = kmeans_bundle["scaler"]
    kmeans = kmeans_bundle["kmeans"]
    x = np.array([[recency_days, frequency, monetary_total]])
    x_log = np.log1p(x)
    x_scaled = scaler.transform(x_log)
    return int(kmeans.predict(x_scaled)[0])


def compute_cluster_profile(segments_df: pd.DataFrame) -> pd.DataFrame:
    """Hitung ulang profil cluster (n, median recency/frequency/monetary) dari data segmen.

    Dua skema didukung, sesuai kontrak artefak di notebook:
    - Ekspor CSV lokal (customer_segments.csv): satu baris per customer dengan
      RFM mentah -> recency_days, frequency, monetary_total.
    - Koleksi MongoDB ml_customer_segments: sudah didenormalisasi per notebook
      (cell 33) menjadi customer_id, cluster, cluster_freq_median,
      cluster_monetary_median_mn -- tanpa recency mentah sama sekali.
    """
    if segments_df.empty or "cluster" not in segments_df.columns:
        return pd.DataFrame()

    has_raw_rfm = {"recency_days", "frequency", "monetary_total"}.issubset(segments_df.columns)
    has_mongo_medians = {"cluster_freq_median", "cluster_monetary_median_mn"}.issubset(segments_df.columns)

    if has_raw_rfm:
        profile = (
            segments_df.groupby("cluster")
            .agg(
                n=("cluster", "size"),
                recency_median=("recency_days", "median"),
                frequency_median=("frequency", "median"),
                monetary_median=("monetary_total", "median"),
            )
            .sort_values("monetary_median", ascending=False)
        )
        profile["monetary_median_mn"] = (profile["monetary_median"] / 1e6).round(1)
        return profile.reset_index()

    if has_mongo_medians:
        # Data sudah median per cluster (bukan per customer) -> cukup ambil nilai pertama.
        profile = (
            segments_df.groupby("cluster")
            .agg(
                n=("cluster", "size"),
                frequency_median=("cluster_freq_median", "first"),
                monetary_median_mn=("cluster_monetary_median_mn", "first"),
            )
            .sort_values("monetary_median_mn", ascending=False)
        )
        profile["recency_median"] = None  # tidak tersedia di skema MongoDB
        return profile.reset_index()

    # Skema tidak dikenali — hanya hitung jumlah customer per cluster.
    profile = segments_df.groupby("cluster").size().reset_index(name="n")
    for col in ["recency_median", "frequency_median", "monetary_median_mn"]:
        profile[col] = None
    return profile
