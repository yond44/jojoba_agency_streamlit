"""Sidebar bersama — dipanggil di setiap halaman: render_sidebar()."""
import streamlit as st
from src.i18n import t, LANGS
from src.mongo_client import mongo_status
from src.config import BRAND


def render_sidebar():
    if "lang" not in st.session_state:
        st.session_state["lang"] = "id"

    with st.sidebar:
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:10px;margin-bottom:0.4rem;">
                <div style="font-size:1.9rem;">🌴</div>
                <div>
                    <div style="font-weight:800;font-size:1.05rem;color:white;">{BRAND['name']}</div>
                    <div style="font-size:0.72rem;color:#9db3b0;">ML Dashboard</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.divider()

        # --- Language toggle ---
        st.caption(t("sidebar.language"))
        lang_choice = st.radio(
            "lang", options=list(LANGS.keys()), format_func=lambda k: LANGS[k],
            index=list(LANGS.keys()).index(st.session_state["lang"]),
            label_visibility="collapsed", horizontal=True, key="lang_radio",
        )
        st.session_state["lang"] = lang_choice

        st.divider()

        # --- Data source status ---
        st.caption(t("sidebar.data_source"))
        status = mongo_status()
        if status == "connected":
            st.success(f"🟢 {t('sidebar.mongo_connected')}")
        elif status == "offline":
            st.warning(f"🟡 {t('sidebar.mongo_error')}")
        else:
            st.info(f"🔵 {t('sidebar.mongo_offline')}")

        st.divider()
        with st.expander(t("sidebar.about")):
            st.caption(t("sidebar.about_text"))
