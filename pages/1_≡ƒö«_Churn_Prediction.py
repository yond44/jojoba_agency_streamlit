import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.theme import inject_css, hero, risk_badge
from src.sidebar import render_sidebar
from src.i18n import t
from src.config import COL_CHURN, COL_INSIGHTS, PATHS
from src.mongo_client import mongo_status, load_collection_or_csv, load_collection_or_json
from src.artifacts_loader import load_churn_sklearn, load_churn_keras, load_churn_features
from src.churn_model import (
    build_input_row, encode_and_align, predict_sklearn, predict_keras, bucket,
    REVIEW_SENTIMENTS, SEGMENTS, ACQUISITION_CHANNELS,
)

st.set_page_config(page_title="Churn Prediction — Jojoba Travel", page_icon="🔮", layout="wide")
inject_css()
render_sidebar()

status = mongo_status()
hero(t("churn.title"), t("churn.subtitle"))

model = load_churn_sklearn()
feature_columns = load_churn_features()
keras_model, keras_prep = load_churn_keras()

# ============================================================================
# Single prediction form
# ============================================================================
left, right = st.columns([1.05, 1])

with left:
    st.markdown(f'<div class="section-card"><b>{t("churn.form.header")}</b><br><br>', unsafe_allow_html=True)
    with st.form("churn_form"):
        c1, c2 = st.columns(2)
        with c1:
            recency_days = st.number_input(t("churn.form.recency_days"), min_value=0, value=45)
            frequency = st.number_input(t("churn.form.frequency"), min_value=1, value=3)
            monetary_total = st.number_input(t("churn.form.monetary_total"), min_value=0, value=15_000_000, step=500_000)
            monetary_avg = st.number_input(t("churn.form.monetary_avg"), min_value=0, value=5_000_000, step=250_000)
            pax_avg = st.number_input(t("churn.form.pax_avg"), min_value=1.0, value=2.0, step=0.5)
            nights_avg = st.number_input(t("churn.form.nights_avg"), min_value=0.0, value=3.0, step=0.5)
            tenure_days = st.number_input(t("churn.form.tenure_days"), min_value=0, value=400)
            avg_interval = st.number_input(t("churn.form.avg_interval"), min_value=0.0, value=120.0, step=5.0)
        with c2:
            cancel_rate = st.slider(t("churn.form.cancel_rate"), 0.0, 1.0, 0.05, 0.01)
            review_rating = st.slider(t("churn.form.review_rating"), 1.0, 5.0, 4.0, 0.5)
            has_review = st.selectbox(t("churn.form.has_review"), [t("common.yes"), t("common.no")])
            aspect_value = st.slider(t("churn.form.aspect_value"), 1.0, 5.0, 3.5, 0.5)
            age = st.number_input(t("churn.form.age"), min_value=17, max_value=100, value=32)
            review_sentiment = st.selectbox(t("churn.form.review_sentiment"), REVIEW_SENTIMENTS)
            segment = st.selectbox(t("churn.form.segment"), SEGMENTS)
            acquisition_channel = st.selectbox(t("churn.form.acquisition_channel"), ACQUISITION_CHANNELS)

        submitted = st.form_submit_button(f"⚡ {t('churn.form.submit')}", use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with right:
    st.markdown(f'<div class="section-card"><b>{t("churn.result.title")}</b><br><br>', unsafe_allow_html=True)
    if submitted:
        recency_ratio = recency_days / avg_interval if avg_interval else 0
        values = dict(
            recency_days=recency_days, frequency=frequency, monetary_total=monetary_total,
            monetary_avg=monetary_avg, pax_avg=pax_avg, nights_avg=nights_avg,
            tenure_days=tenure_days, avg_interval=avg_interval, recency_ratio=recency_ratio,
            cancel_rate=cancel_rate, review_rating=review_rating,
            aspect_value=aspect_value, has_review=1 if has_review == t("common.yes") else 0,
            age=age, review_sentiment=review_sentiment, segment=segment,
            acquisition_channel=acquisition_channel,
        )
        row = build_input_row(values)
        encoded = encode_and_align(row, feature_columns)
        proba = predict_sklearn(model, encoded)
        risk = bucket(proba)

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=proba * 100,
            number={"suffix": "%", "font": {"size": 40}},
            gauge={
                "axis": {"range": [0, 100]},
                "bar": {"color": "#e76f51"},
                "steps": [
                    {"range": [0, 25], "color": "rgba(42,157,143,0.35)"},
                    {"range": [25, 50], "color": "rgba(233,196,106,0.35)"},
                    {"range": [50, 75], "color": "rgba(231,111,81,0.35)"},
                    {"range": [75, 100], "color": "rgba(217,4,41,0.35)"},
                ],
            },
        ))
        fig.update_layout(height=260, margin=dict(l=20, r=20, t=10, b=10),
                           paper_bgcolor="rgba(0,0,0,0)", font_color="#e8f3f1")
        st.plotly_chart(fig, use_container_width=True)

        st.markdown(f"**{t('churn.result.bucket')}:** {risk_badge(risk)}", unsafe_allow_html=True)

        if keras_model is not None:
            proba_nn = predict_keras(keras_model, keras_prep, encoded)
            st.markdown(f"**{t('churn.result.keras_compare')}**")
            kc1, kc2 = st.columns(2)
            kc1.metric("HistGradientBoosting", f"{proba*100:.1f}%")
            kc2.metric("Keras MLP", f"{proba_nn*100:.1f}%" if proba_nn is not None else "—")
    else:
        st.info("👈 " + t("churn.form.submit"))
    st.markdown("</div>", unsafe_allow_html=True)

# ============================================================================
# Batch view + insight
# ============================================================================
insights = load_collection_or_json(COL_INSIGHTS, PATHS["insights_rag"], status)
churn_insight = next((c for c in insights if c.get("id") == "churn_overview"), None)
if churn_insight:
    st.markdown(f"### {t('churn.drivers.title')}")
    st.markdown(
        f"""<div class="insight-card"><span class="insight-topic">{churn_insight.get('topic','')}</span>
        <div class="insight-text">{churn_insight.get('text','')}</div></div>""",
        unsafe_allow_html=True,
    )

st.markdown(f"### {t('churn.batch.title')}")
churn_df = load_collection_or_csv(COL_CHURN, PATHS["churn_scores_all"], status)

if not churn_df.empty:
    fc1, fc2 = st.columns(2)
    with fc1:
        risk_opts = [t("common.all")] + sorted(churn_df["risk_bucket"].dropna().unique().tolist())
        risk_filter = st.selectbox(t("churn.batch.filter_risk"), risk_opts)
    with fc2:
        track_opts = [t("common.all")] + sorted(churn_df["track"].dropna().unique().tolist()) if "track" in churn_df.columns else [t("common.all")]
        track_filter = st.selectbox(t("churn.batch.filter_track"), track_opts)

    filtered = churn_df.copy()
    if risk_filter != t("common.all"):
        filtered = filtered[filtered["risk_bucket"] == risk_filter]
    if "track" in churn_df.columns and track_filter != t("common.all"):
        filtered = filtered[filtered["track"] == track_filter]

    st.dataframe(filtered.head(500), use_container_width=True, height=380)
    st.caption(f"{len(filtered):,} / {len(churn_df):,} customers — "
               f"{t('common.source_mongo') if status=='connected' else t('common.source_local')}")
else:
    st.info(t("common.no_data"))
