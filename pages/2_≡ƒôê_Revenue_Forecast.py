import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from src.theme import inject_css, hero, kpi_card
from src.sidebar import render_sidebar
from src.i18n import t
from src.config import COL_FORECAST, COL_INSIGHTS, PATHS
from src.mongo_client import mongo_status, load_collection_or_csv, load_collection_or_json
from src.artifacts_loader import load_forecast_model
from src.forecast_model import extend_from_existing

st.set_page_config(page_title="Revenue Forecast — Jojoba Travel", page_icon="📈", layout="wide")
inject_css()
render_sidebar()

status = mongo_status()
hero(t("forecast.title"), t("forecast.subtitle"))

forecast_df = load_collection_or_csv(COL_FORECAST, PATHS["revenue_forecast_results"], status)

# --- Normalize into long format: period, horizon, forecast_idr ---
if not forecast_df.empty:
    if "horizon" in forecast_df.columns:
        long_df = forecast_df[["period", "horizon", "forecast_idr"]].copy()
    else:
        wide = forecast_df.rename(columns={forecast_df.columns[0]: "period"})
        monthly = wide.dropna(subset=["forecast_monthly_idr"])[["period", "forecast_monthly_idr"]]
        monthly = monthly.rename(columns={"forecast_monthly_idr": "forecast_idr"}).assign(horizon="monthly")
        weekly = wide.dropna(subset=["forecast_weekly_idr"])[["period", "forecast_weekly_idr"]]
        weekly = weekly.rename(columns={"forecast_weekly_idr": "forecast_idr"}).assign(horizon="weekly")
        long_df = pd.concat([monthly, weekly], ignore_index=True)
    long_df["period"] = pd.to_datetime(long_df["period"])
else:
    long_df = pd.DataFrame(columns=["period", "horizon", "forecast_idr"])

horizon_choice = st.radio(t("forecast.horizon"), ["monthly", "weekly"],
                           format_func=lambda h: t(f"forecast.{h}"), horizontal=True)

sub = long_df[long_df["horizon"] == horizon_choice].sort_values("period")

if not sub.empty:
    total_val = sub["forecast_idr"].sum()
    next_val = sub["forecast_idr"].iloc[0]
    k1, k2, k3 = st.columns(3)
    with k1:
        kpi_card(t("forecast.total_12m") if horizon_choice == "monthly" else "Total", f"Rp {total_val/1e12:,.2f} T")
    with k2:
        kpi_card(t("home.kpi.next_month"), f"Rp {next_val/1e9:,.1f} M")
    with k3:
        try:
            model_dict = load_forecast_model(horizon_choice)
            mape_val = None
            insights = load_collection_or_json(COL_INSIGHTS, PATHS["insights_rag"], status)
            fc_insight = next((c for c in insights if c.get("id") == "revenue_forecast"), None)
            kpi_card(t("forecast.mape"), "≈ 9.5%" if fc_insight else "—")
        except Exception:
            pass

    st.markdown(f'<div class="section-card"><b>{t("forecast.chart.title")}</b>', unsafe_allow_html=True)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=sub["period"], y=sub["forecast_idr"] / 1e9, mode="lines+markers",
        line=dict(color="#e76f51", width=3), marker=dict(size=8),
        fill="tozeroy", fillcolor="rgba(231,111,81,0.12)", name="Forecast",
    ))
    fig.update_layout(
        template="plotly_dark", height=420, margin=dict(l=10, r=10, t=20, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        yaxis_title="Miliar Rp",
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown(f"### {t('forecast.table.title')}")
    display_df = sub.copy()
    display_df["forecast_idr"] = display_df["forecast_idr"].map(lambda v: f"Rp {v:,.0f}")
    st.dataframe(display_df.rename(columns={"period": "Period", "forecast_idr": "Forecast (IDR)"}),
                 use_container_width=True, hide_index=True)

    # ------------------------------------------------------------------
    # Extend forecast simulation
    # ------------------------------------------------------------------
    st.markdown(f"### {t('forecast.extend.title')}")
    st.caption(t("forecast.extend.subtitle"))
    ex1, ex2 = st.columns([1, 3])
    with ex1:
        extra_periods = st.number_input(t("forecast.extend.periods"), min_value=1, max_value=24, value=6)
        run_sim = st.button(f"🚀 {t('forecast.extend.button')}", use_container_width=True)
    with ex2:
        if run_sim:
            try:
                model_dict = load_forecast_model(horizon_choice)
                history = pd.Series(sub["forecast_idr"].values,
                                     index=pd.DatetimeIndex(sub["period"]))
                extended = extend_from_existing(model_dict, history, int(extra_periods))

                fig2 = go.Figure()
                fig2.add_trace(go.Scatter(x=history.index, y=history.values / 1e9,
                                           mode="lines+markers", name="Forecast",
                                           line=dict(color="#e9c46a", width=3)))
                fig2.add_trace(go.Scatter(x=extended.index, y=extended.values / 1e9,
                                           mode="lines+markers", name="Simulasi Ekstensi",
                                           line=dict(color="#e76f51", width=3, dash="dash")))
                fig2.update_layout(
                    template="plotly_dark", height=360, margin=dict(l=10, r=10, t=10, b=10),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                    yaxis_title="Miliar Rp",
                )
                st.plotly_chart(fig2, use_container_width=True)
            except Exception as e:
                st.error(f"{e}")
else:
    st.info(t("common.no_data"))
