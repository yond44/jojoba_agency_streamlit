import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from sklearn.metrics import roc_auc_score

from src.theme import inject_css, hero, kpi_card, insight_card
from src.sidebar import render_sidebar
from src.i18n import t
from src.config import COL_CHURN, COL_SEGMENTS, COL_FORECAST, COL_INSIGHTS, PATHS
from src.mongo_client import mongo_status, load_collection_or_csv, load_collection_or_json
from src.segmentation_model import compute_cluster_profile

st.set_page_config(
    page_title="Jojoba Travel — ML Dashboard",
    page_icon="🌴",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_css()
render_sidebar()

status = mongo_status()

hero(
    f"🌴 {t('app.title')}",
    t("app.tagline"),
    badge="Churn · Forecast · Segmentation · RAG Insights",
)

# ---------------------------------------------------------------------------
# Load data (Mongo -> fallback CSV/JSON)
# ---------------------------------------------------------------------------
churn_df = load_collection_or_csv(COL_CHURN, PATHS["churn_scores_all"], status)
churn_test_df = load_collection_or_csv(COL_CHURN + "_test_eval", PATHS["churn_scores_test"], "offline")
segments_df = load_collection_or_csv(COL_SEGMENTS, PATHS["customer_segments"], status)
forecast_df = load_collection_or_csv(COL_FORECAST, PATHS["revenue_forecast_results"], status)
insights = load_collection_or_json(COL_INSIGHTS, PATHS["insights_rag"], status)

# ---------------------------------------------------------------------------
# KPI computations
# ---------------------------------------------------------------------------
next_month_fc, total_12m_fc = None, None
if not forecast_df.empty:
    fdf = forecast_df.copy()
    if "horizon" in fdf.columns:  # Mongo-shaped
        monthly = fdf[fdf["horizon"] == "monthly"].sort_values("period")
    else:  # CSV-shaped (wide, first col unnamed = period)
        fdf = fdf.rename(columns={fdf.columns[0]: "period"})
        monthly = fdf.dropna(subset=["forecast_monthly_idr"]).sort_values("period")
        monthly = monthly.rename(columns={"forecast_monthly_idr": "forecast_idr"})
    if not monthly.empty:
        next_month_fc = monthly["forecast_idr"].iloc[0]
        total_12m_fc = monthly["forecast_idr"].sum()

auc_val = None
if not churn_test_df.empty and "churn" in churn_test_df.columns:
    proba_col = "proba" if "proba" in churn_test_df.columns else "churn_proba"
    try:
        auc_val = roc_auc_score(churn_test_df["churn"], churn_test_df[proba_col])
    except Exception:
        auc_val = None

n_scored = len(churn_df) if not churn_df.empty else 0
high_risk_pct = None
if not churn_df.empty and "risk_bucket" in churn_df.columns:
    high_risk_pct = churn_df["risk_bucket"].isin(["High", "Very High"]).mean() * 100

n_segments = segments_df["cluster"].nunique() if (not segments_df.empty and "cluster" in segments_df.columns) else None

# ---------------------------------------------------------------------------
# KPI row
# ---------------------------------------------------------------------------
c1, c2, c3, c4, c5 = st.columns(5)
with c1:
    kpi_card(t("home.kpi.forecast_12m"),
              f"Rp {total_12m_fc/1e12:,.2f} T" if total_12m_fc else "—",
              t("common.source_mongo") if status == "connected" else t("common.source_local"))
with c2:
    kpi_card(t("home.kpi.next_month"),
              f"Rp {next_month_fc/1e9:,.1f} M" if next_month_fc else "—")
with c3:
    kpi_card(t("home.kpi.churn_auc"), f"{auc_val:.3f}" if auc_val else "—")
with c4:
    kpi_card(t("home.kpi.customers_scored"), f"{n_scored:,}")
with c5:
    kpi_card(t("home.kpi.high_risk"), f"{high_risk_pct:.1f}%" if high_risk_pct is not None else "—")

st.write("")

# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
st.markdown(f"### {t('home.charts.title')}")
chart_col1, chart_col2 = st.columns([1.4, 1])

with chart_col1:
    st.markdown(f'<div class="section-card"><b>{t("home.charts.forecast")}</b>', unsafe_allow_html=True)
    if not forecast_df.empty:
        fdf = forecast_df.copy()
        if "horizon" in fdf.columns:
            monthly = fdf[fdf["horizon"] == "monthly"].sort_values("period")
            x, y = monthly["period"], monthly["forecast_idr"]
        else:
            fdf = fdf.rename(columns={fdf.columns[0]: "period"})
            monthly = fdf.dropna(subset=["forecast_monthly_idr"]).sort_values("period")
            x, y = monthly["period"], monthly["forecast_monthly_idr"]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=x, y=y/1e9, mode="lines+markers",
                                  line=dict(color="#e76f51", width=3),
                                  marker=dict(size=7), name="Forecast",
                                  fill="tozeroy", fillcolor="rgba(231,111,81,0.12)"))
        fig.update_layout(
            template="plotly_dark", height=340, margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Miliar Rp", xaxis_title=None,
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info(t("common.no_data"))
    st.markdown("</div>", unsafe_allow_html=True)

with chart_col2:
    st.markdown(f'<div class="section-card"><b>{t("home.charts.churn_dist")}</b>', unsafe_allow_html=True)
    if not churn_df.empty and "risk_bucket" in churn_df.columns:
        counts = churn_df["risk_bucket"].value_counts().reindex(
            ["Low", "Medium", "High", "Very High"]).fillna(0)
        fig2 = go.Figure(go.Bar(
            x=counts.values, y=counts.index, orientation="h",
            marker_color=["#2a9d8f", "#e9c46a", "#e76f51", "#d90429"],
        ))
        fig2.update_layout(
            template="plotly_dark", height=340, margin=dict(l=10, r=10, t=10, b=10),
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info(t("common.no_data"))
    st.markdown("</div>", unsafe_allow_html=True)

# Segment chart
st.markdown(f'<div class="section-card"><b>{t("home.charts.segments")}</b>', unsafe_allow_html=True)
profile = compute_cluster_profile(segments_df)
if not profile.empty:
    fig3 = px.bar(profile, x="cluster", y="monetary_median_mn",
                  color="monetary_median_mn", color_continuous_scale=["#264653", "#2a9d8f", "#e9c46a"],
                  labels={"monetary_median_mn": "Median Monetary (Juta Rp)", "cluster": "Cluster"})
    fig3.update_layout(template="plotly_dark", height=320, margin=dict(l=10, r=10, t=10, b=10),
                        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                        coloraxis_showscale=False)
    st.plotly_chart(fig3, use_container_width=True)
else:
    st.info(t("common.no_data"))
st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Insights
# ---------------------------------------------------------------------------
st.markdown(f"### {t('home.insights.title')}")
st.caption(t("home.insights.subtitle"))

if insights:
    cols = st.columns(2)
    for i, chunk in enumerate(insights):
        with cols[i % 2]:
            insight_card(chunk.get("topic", ""), chunk.get("text", ""))
else:
    st.info(t("common.no_data"))

# ---------------------------------------------------------------------------
# Quick links
# ---------------------------------------------------------------------------
st.markdown(f"### {t('home.quicklinks.title')}")
q1, q2, q3, q4 = st.columns(4)
with q1:
    st.page_link("pages/1_🔮_Churn_Prediction.py", label=t("churn.title"), icon="🔮")
with q2:
    st.page_link("pages/2_📈_Revenue_Forecast.py", label=t("forecast.title"), icon="📈")
with q3:
    st.page_link("pages/3_🧩_Customer_Segmentation.py", label=t("segment.title"), icon="🧩")
with q4:
    st.page_link("pages/5_🗂️_Data_Explorer.py", label=t("explorer.title"), icon="🗂️")
