"""Styling terpusat — dipanggil sekali di setiap halaman lewat inject_css()."""
import textwrap
import streamlit as st
from src.config import BRAND


def render_html(html_str: str):
    """st.markdown untuk blok HTML multi-baris.

    PENTING: string HTML yang di-*indent* (mis. ditulis di dalam f\"\"\"...\"\"\"
    yang ikut lekukan kode Python) akan dianggap Markdown sebagai *code block*
    (indentasi >= 4 spasi) sehingga tag HTML tampil sebagai teks mentah,
    bukan dirender. Fungsi ini men-dedent dulu sebelum memanggil st.markdown
    supaya HTML selalu dirender dengan benar di mana pun dipanggil.
    """
    st.markdown(textwrap.dedent(html_str).strip(), unsafe_allow_html=True)


CSS = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Sora:wght@600;700;800&display=swap');

:root {{
    --brand-primary: {BRAND["primary"]};
    --brand-primary-dark: {BRAND["primary_dark"]};
    --brand-dark: {BRAND["dark"]};
    --brand-yellow: {BRAND["yellow"]};
    --brand-orange: {BRAND["orange"]};
}}

html, body, [class*="css"] {{
    font-family: 'Plus Jakarta Sans', sans-serif;
}}

h1, h2, h3, h4 {{
    font-family: 'Sora', sans-serif !important;
    letter-spacing: -0.01em;
}}

/* ---------- App background ---------- */
[data-testid="stAppViewContainer"] {{
    background:
        radial-gradient(1200px 600px at 90% -10%, rgba(42,157,143,0.16), transparent 60%),
        radial-gradient(1000px 500px at -10% 10%, rgba(231,111,81,0.12), transparent 55%),
        #0b1416;
}}

[data-testid="stHeader"] {{
    background: transparent;
}}

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] {{
    background: linear-gradient(180deg, #0f2027 0%, #142a2e 100%);
    border-right: 1px solid rgba(255,255,255,0.06);
}}
[data-testid="stSidebar"] * {{
    color: #e8f3f1;
}}

/* ---------- Hero banner ---------- */
.hero-banner {{
    background: linear-gradient(120deg, var(--brand-dark) 0%, var(--brand-primary-dark) 55%, var(--brand-primary) 100%);
    border-radius: 20px;
    padding: 2.1rem 2.4rem;
    margin-bottom: 1.6rem;
    box-shadow: 0 12px 32px rgba(0,0,0,0.35);
    position: relative;
    overflow: hidden;
}}
.hero-banner::after {{
    content: "";
    position: absolute; inset: 0;
    background: radial-gradient(400px 200px at 85% 20%, rgba(233,196,106,0.25), transparent 70%);
}}
.hero-banner h1 {{
    color: white; font-size: 2.1rem; margin: 0 0 0.35rem 0; position: relative;
}}
.hero-banner p {{
    color: rgba(255,255,255,0.88); font-size: 1.02rem; margin: 0; position: relative;
}}
.hero-badge {{
    display: inline-block;
    background: rgba(255,255,255,0.14);
    border: 1px solid rgba(255,255,255,0.25);
    color: white; padding: 3px 12px; border-radius: 999px;
    font-size: 0.78rem; margin-bottom: 0.7rem; position: relative;
}}

/* ---------- KPI cards ---------- */
.kpi-card {{
    background: linear-gradient(160deg, rgba(255,255,255,0.05), rgba(255,255,255,0.015));
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 16px;
    padding: 1.1rem 1.3rem;
    height: 100%;
    transition: transform 0.15s ease, border-color 0.15s ease;
}}
.kpi-card:hover {{
    transform: translateY(-2px);
    border-color: rgba(42,157,143,0.5);
}}
.kpi-label {{
    color: #9db3b0; font-size: 0.8rem; font-weight: 600;
    text-transform: uppercase; letter-spacing: 0.04em; margin-bottom: 0.35rem;
}}
.kpi-value {{
    color: #f4faf9; font-size: 1.65rem; font-weight: 800; font-family: 'Sora', sans-serif;
}}
.kpi-sub {{ color: #7f9895; font-size: 0.78rem; margin-top: 0.2rem; }}

/* ---------- Section card ---------- */
.section-card {{
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 18px;
    padding: 1.4rem 1.6rem;
    margin-bottom: 1.2rem;
}}

/* ---------- Insight chunk card ---------- */
.insight-card {{
    background: linear-gradient(135deg, rgba(42,157,143,0.10), rgba(38,70,83,0.20));
    border: 1px solid rgba(42,157,143,0.28);
    border-left: 4px solid var(--brand-primary);
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.9rem;
}}
.insight-topic {{
    display: inline-block;
    background: rgba(233,196,106,0.18);
    color: var(--brand-yellow);
    border: 1px solid rgba(233,196,106,0.35);
    font-size: 0.72rem; font-weight: 700; text-transform: uppercase;
    letter-spacing: 0.05em; padding: 2px 10px; border-radius: 999px;
    margin-bottom: 0.5rem;
}}
.insight-text {{ color: #dfeeec; font-size: 0.95rem; line-height: 1.55; }}

/* ---------- Risk badges ---------- */
.badge {{ padding: 3px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700; display: inline-block; }}
.badge-low {{ background: rgba(42,157,143,0.18); color: #6fe3cf; border: 1px solid rgba(42,157,143,0.4); }}
.badge-medium {{ background: rgba(233,196,106,0.18); color: #f0d187; border: 1px solid rgba(233,196,106,0.4); }}
.badge-high {{ background: rgba(231,111,81,0.18); color: #f4a184; border: 1px solid rgba(231,111,81,0.4); }}
.badge-veryhigh {{ background: rgba(217,4,41,0.22); color: #ff8a8a; border: 1px solid rgba(217,4,41,0.45); }}

/* ---------- Buttons ---------- */
.stButton>button {{
    background: linear-gradient(120deg, var(--brand-primary), var(--brand-primary-dark));
    color: white; border: none; border-radius: 10px; font-weight: 700;
    padding: 0.55rem 1.4rem; transition: transform 0.12s ease, box-shadow 0.12s ease;
    box-shadow: 0 4px 14px rgba(42,157,143,0.3);
}}
.stButton>button:hover {{
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(42,157,143,0.45);
}}

/* ---------- Metric widget ---------- */
[data-testid="stMetric"] {{
    background: rgba(255,255,255,0.035);
    border: 1px solid rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 0.9rem 1.1rem;
}}

/* ---------- Tabs ---------- */
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; }}
.stTabs [data-baseweb="tab"] {{
    background: rgba(255,255,255,0.04);
    border-radius: 10px 10px 0 0;
    padding: 8px 16px;
}}

/* ---------- Dataframe corners ---------- */
[data-testid="stDataFrame"] {{ border-radius: 12px; overflow: hidden; }}

footer {{ visibility: hidden; }}
</style>
"""


def inject_css():
    st.markdown(CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str, badge: str | None = None):
    badge_html = f'<div class="hero-badge">{badge}</div>' if badge else ""
    html = (f'<div class="hero-banner">{badge_html}'
            f'<h1>{title}</h1><p>{subtitle}</p></div>')
    st.markdown(html, unsafe_allow_html=True)


def kpi_card(label: str, value: str, sub: str = ""):
    html = (f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
            f'<div class="kpi-value">{value}</div>'
            f'<div class="kpi-sub">{sub}</div></div>')
    st.markdown(html, unsafe_allow_html=True)


def section_card(inner_html: str, title: str | None = None):
    """Bungkus HTML/teks di dalam .section-card. inner_html boleh multi-baris;
    akan di-dedent otomatis supaya tidak dianggap code block oleh Markdown."""
    title_html = f"<b>{title}</b><br><br>" if title else ""
    body = textwrap.dedent(inner_html).strip()
    st.markdown(f'<div class="section-card">{title_html}{body}</div>', unsafe_allow_html=True)


def insight_card(topic: str, text: str, extra: str = ""):
    extra_html = f'<div style="margin-top:0.5rem;font-size:0.72rem;color:#7f9895;">{extra}</div>' if extra else ""
    html = (f'<div class="insight-card"><span class="insight-topic">{topic}</span>'
            f'<div class="insight-text">{text}</div>{extra_html}</div>')
    st.markdown(html, unsafe_allow_html=True)


def risk_badge(bucket: str) -> str:
    key = bucket.lower().replace(" ", "")
    cls = {"low": "badge-low", "medium": "badge-medium", "high": "badge-high",
           "veryhigh": "badge-veryhigh"}.get(key, "badge-medium")
    return f'<span class="badge {cls}">{bucket}</span>'
