import streamlit as st
import pandas as pd
import json

from src.theme import inject_css, hero
from src.sidebar import render_sidebar
from src.i18n import t
from src.config import PATHS, MODELS_DIR, EXPORTS_DIR

st.set_page_config(page_title="Data Explorer — Jojoba Travel", page_icon="🗂️", layout="wide")
inject_css()
render_sidebar()

hero(t("explorer.title"), t("explorer.subtitle"))

# ---------------------------------------------------------------------------
# Models
# ---------------------------------------------------------------------------
st.markdown(f"### {t('explorer.models.title')}")
model_files = sorted(MODELS_DIR.glob("*")) if MODELS_DIR.exists() else []
cols = st.columns(3)
for i, f in enumerate(model_files):
    size_kb = f.stat().st_size / 1024
    with cols[i % 3]:
        st.markdown(
            f"""
            <div class="section-card" style="padding:1rem;">
                <div style="font-weight:700;color:#f4faf9;">🧠 {f.name}</div>
                <div style="font-size:0.78rem;color:#9db3b0;">{size_kb:,.1f} KB</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        with open(f, "rb") as fh:
            st.download_button(t("explorer.download"), fh.read(), file_name=f.name,
                                key=f"dl_model_{f.name}", use_container_width=True)

# ---------------------------------------------------------------------------
# Exports (CSV / JSON)
# ---------------------------------------------------------------------------
st.markdown(f"### {t('explorer.exports.title')}")
export_files = sorted(EXPORTS_DIR.glob("*")) if EXPORTS_DIR.exists() else []

for f in export_files:
    if f.name == "cleaning_audit.json":
        continue  # shown separately below
    with st.expander(f"📄 {f.name}"):
        if f.suffix == ".csv":
            df = pd.read_csv(f)
            st.caption(f"{len(df):,} {t('explorer.rows')} · {len(df.columns)} kolom")
            st.dataframe(df.head(200), use_container_width=True, height=300)
        elif f.suffix == ".json":
            with open(f) as fh:
                data = json.load(fh)
            st.json(data)
        with open(f, "rb") as fh:
            st.download_button(t("explorer.download"), fh.read(), file_name=f.name,
                                key=f"dl_export_{f.name}")

# ---------------------------------------------------------------------------
# Cleaning audit
# ---------------------------------------------------------------------------
st.markdown(f"### {t('explorer.audit.title')}")
audit_path = PATHS["cleaning_audit"]
if audit_path.exists():
    with open(audit_path) as f:
        audit = json.load(f)
    rows = []
    for field, checks in audit.items():
        for check, val in checks.items():
            rows.append({"field": field, "check": check, "value": val})
    audit_df = pd.DataFrame(rows)
    flagged = audit_df[audit_df["value"] > 0] if not audit_df.empty else audit_df
    t1, t2 = st.tabs(["⚠️ Flagged (>0)", "📋 Semua / All"])
    with t1:
        st.dataframe(flagged, use_container_width=True, height=350)
    with t2:
        st.dataframe(audit_df, use_container_width=True, height=350)
else:
    st.info(t("common.no_data"))
