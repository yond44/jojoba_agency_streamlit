import streamlit as st

from src.theme import inject_css, hero
from src.sidebar import render_sidebar
from src.i18n import t
from src.config import COL_INSIGHTS, PATHS
from src.mongo_client import mongo_status, load_collection_or_json

st.set_page_config(page_title="Business Insights — Jojoba Travel", page_icon="💡", layout="wide")
inject_css()
render_sidebar()

status = mongo_status()
hero(t("insights.title"), t("insights.subtitle"))

insights = load_collection_or_json(COL_INSIGHTS, PATHS["insights_rag"], status)

if insights:
    topics = sorted(set(c.get("topic", "") for c in insights))
    topic_filter = st.multiselect(t("insights.topic"), topics, default=topics)

    filtered = [c for c in insights if c.get("topic", "") in topic_filter]
    cols = st.columns(2)
    for i, chunk in enumerate(filtered):
        with cols[i % 2]:
            st.markdown(
                f"""
                <div class="insight-card">
                    <span class="insight-topic">{chunk.get('topic','')}</span>
                    <div class="insight-text">{chunk.get('text','')}</div>
                    <div style="margin-top:0.5rem;font-size:0.72rem;color:#7f9895;">id: {chunk.get('id','')}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

    st.markdown("---")
    st.caption(f"{len(filtered)} / {len(insights)} chunks — "
               f"{t('common.source_mongo') if status=='connected' else t('common.source_local')}")
    with st.expander("JSON raw"):
        st.json(insights)
else:
    st.info(t("common.no_data"))
