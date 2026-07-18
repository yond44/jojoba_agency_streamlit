import streamlit as st
import pandas as pd
import plotly.express as px

from src.theme import inject_css, hero
from src.sidebar import render_sidebar
from src.i18n import t
from src.config import COL_SEGMENTS, PATHS
from src.mongo_client import mongo_status, load_collection_or_csv
from src.artifacts_loader import load_kmeans, load_csv
from src.segmentation_model import predict_cluster, compute_cluster_profile

st.set_page_config(page_title="Customer Segmentation — Jojoba Travel", page_icon="🧩", layout="wide")
inject_css()
render_sidebar()

status = mongo_status()
hero(t("segment.title"), t("segment.subtitle"))

kmeans_bundle = load_kmeans()
segments_df = load_collection_or_csv(COL_SEGMENTS, PATHS["customer_segments"], status)

left, right = st.columns([1, 1.3])

with left:
    st.markdown(f'<div class="section-card"><b>{t("segment.form.header")}</b><br><br>', unsafe_allow_html=True)
    with st.form("segment_form"):
        recency = st.number_input(t("segment.form.recency"), min_value=0, value=60)
        frequency = st.number_input(t("segment.form.frequency"), min_value=1, value=2)
        monetary = st.number_input(t("segment.form.monetary"), min_value=0, value=12_000_000, step=500_000)
        submitted = st.form_submit_button(f"🧭 {t('segment.form.submit')}", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    if submitted:
        cluster_id = predict_cluster(kmeans_bundle, recency, frequency, monetary)
        st.markdown(
            f"""
            <div class="section-card" style="text-align:center;">
                <div class="kpi-label">{t('segment.result.cluster')}</div>
                <div style="font-size:2.6rem;font-weight:800;color:#e9c46a;font-family:'Sora',sans-serif;">
                    #{cluster_id}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

with right:
    st.markdown(f'<div class="section-card"><b>{t("segment.profile.title")}</b><br><br>', unsafe_allow_html=True)
    profile = compute_cluster_profile(segments_df)
    if not profile.empty:
        st.dataframe(
            profile.rename(columns={
                "cluster": "Cluster", "n": "N Customer",
                "recency_median": "Median Recency (hari)",
                "frequency_median": "Median Frequency",
                "monetary_median_mn": "Median Monetary (Juta Rp)",
            })[["Cluster", "N Customer", "Median Recency (hari)", "Median Frequency", "Median Monetary (Juta Rp)"]],
            use_container_width=True, hide_index=True,
        )
    else:
        st.info(t("common.no_data"))
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown(f"### {t('segment.scatter.title')}")
scatter_df = segments_df
if scatter_df.empty or not {"recency_days", "monetary_total", "cluster"}.issubset(scatter_df.columns):
    # Skema MongoDB (ml_customer_segments) tidak menyimpan RFM mentah per
    # customer -- hanya median per cluster. Untuk visualisasi sebaran titik,
    # pakai ekspor CSV lokal yang dibundel bersama aplikasi sebagai fallback.
    scatter_df = load_csv("customer_segments")
    if not scatter_df.empty:
        st.caption("ℹ️ " + t("common.source_local"))

if not scatter_df.empty and {"recency_days", "monetary_total", "cluster"}.issubset(scatter_df.columns):
    sample = scatter_df.sample(min(5000, len(scatter_df)), random_state=42)
    fig = px.scatter(
        sample, x="recency_days", y="monetary_total", color=sample["cluster"].astype(str),
        color_discrete_sequence=["#2a9d8f", "#e9c46a", "#e76f51", "#264653", "#d90429", "#8ecae6"],
        opacity=0.55, labels={"recency_days": "Recency (hari)", "monetary_total": "Monetary Total (IDR)", "color": "Cluster"},
        log_y=True,
    )
    fig.update_layout(template="plotly_dark", height=460, margin=dict(l=10, r=10, t=10, b=10),
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info(t("common.no_data"))

st.markdown(f"### {t('segment.table.title')}")
if not segments_df.empty:
    st.dataframe(segments_df.head(500), use_container_width=True, height=380)
    st.caption(f"{len(segments_df):,} customers — "
               f"{t('common.source_mongo') if status=='connected' else t('common.source_local')}")
