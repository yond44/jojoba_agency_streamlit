"""Modul internasionalisasi (i18n) sederhana — Bahasa Indonesia & English.

Dipakai lewat: from src.i18n import t
lalu t("home.title") mengembalikan teks sesuai bahasa aktif di session_state.
"""
import streamlit as st

LANGS = {"id": "🇮🇩 Indonesia", "en": "🇬🇧 English"}

TRANSLATIONS = {
    # ---------- Umum / Sidebar ----------
    "app.title": {"id": "Jojoba Travel — Dasbor ML", "en": "Jojoba Travel — ML Dashboard"},
    "app.tagline": {"id": "Prediksi churn, forecast revenue, dan segmentasi customer dalam satu tempat.",
                     "en": "Churn prediction, revenue forecasting, and customer segmentation in one place."},
    "sidebar.language": {"id": "Bahasa", "en": "Language"},
    "sidebar.data_source": {"id": "Sumber Data", "en": "Data Source"},
    "sidebar.mongo_connected": {"id": "Terhubung ke MongoDB", "en": "Connected to MongoDB"},
    "sidebar.mongo_offline": {"id": "Mode lokal (artifact bundel)", "en": "Local mode (bundled artifacts)"},
    "sidebar.mongo_error": {"id": "MongoDB tidak terjangkau — fallback ke lokal", "en": "MongoDB unreachable — falling back to local"},
    "sidebar.nav": {"id": "Navigasi", "en": "Navigation"},
    "sidebar.about": {"id": "Tentang", "en": "About"},
    "sidebar.about_text": {
        "id": "Dasbor ini membaca artefak hasil notebook ML Jojoba Travel: model churn, "
              "forecast revenue, dan segmentasi customer — baik dari MongoDB (production) "
              "maupun file lokal (artifacts/) sebagai fallback.",
        "en": "This dashboard reads artifacts produced by the Jojoba Travel ML notebook: "
              "churn model, revenue forecast, and customer segmentation — from MongoDB "
              "(production) or local files (artifacts/) as fallback."},

    # ---------- Home ----------
    "home.kpi.forecast_12m": {"id": "Proyeksi Revenue 12 Bulan", "en": "12-Month Revenue Forecast"},
    "home.kpi.next_month": {"id": "Proyeksi Bulan Depan", "en": "Next Month Forecast"},
    "home.kpi.churn_auc": {"id": "AUC Model Churn", "en": "Churn Model AUC"},
    "home.kpi.customers_scored": {"id": "Customer Ter-skor", "en": "Customers Scored"},
    "home.kpi.high_risk": {"id": "Risiko Tinggi (Churn)", "en": "High Churn Risk"},
    "home.kpi.segments": {"id": "Jumlah Segmen", "en": "Number of Segments"},
    "home.insights.title": {"id": "💡 Ringkasan Insight Bisnis", "en": "💡 Business Insight Summary"},
    "home.insights.subtitle": {
        "id": "Chunk siap-embed untuk RAG/chatbot — dihasilkan otomatis dari hasil model.",
        "en": "Embed-ready RAG/chatbot chunks — auto-generated from model results."},
    "home.quicklinks.title": {"id": "🚀 Mulai Cepat", "en": "🚀 Quick Start"},
    "home.charts.title": {"id": "📊 Ringkasan Visual", "en": "📊 Visual Summary"},
    "home.charts.forecast": {"id": "Tren Revenue: Aktual + Forecast", "en": "Revenue Trend: Actual + Forecast"},
    "home.charts.churn_dist": {"id": "Distribusi Risiko Churn", "en": "Churn Risk Distribution"},
    "home.charts.segments": {"id": "Nilai Median per Segmen", "en": "Median Value per Segment"},

    # ---------- Churn Page ----------
    "churn.title": {"id": "🔮 Prediksi Churn Customer", "en": "🔮 Customer Churn Prediction"},
    "churn.subtitle": {
        "id": "Isi profil perilaku customer untuk memprediksi probabilitas churn 365 hari ke depan.",
        "en": "Fill in the customer's behavioral profile to predict 365-day churn probability."},
    "churn.form.header": {"id": "Profil Customer", "en": "Customer Profile"},
    "churn.form.recency_days": {"id": "Recency (hari sejak booking terakhir)", "en": "Recency (days since last booking)"},
    "churn.form.frequency": {"id": "Frequency (jumlah booking)", "en": "Frequency (number of bookings)"},
    "churn.form.monetary_total": {"id": "Total Belanja (IDR)", "en": "Total Spend (IDR)"},
    "churn.form.monetary_avg": {"id": "Rata-rata Belanja per Booking (IDR)", "en": "Average Spend per Booking (IDR)"},
    "churn.form.pax_avg": {"id": "Rata-rata Jumlah Peserta (pax)", "en": "Average Party Size (pax)"},
    "churn.form.nights_avg": {"id": "Rata-rata Malam Menginap", "en": "Average Nights Stayed"},
    "churn.form.tenure_days": {"id": "Tenure (hari sejak booking pertama)", "en": "Tenure (days since first booking)"},
    "churn.form.avg_interval": {"id": "Rata-rata Interval Antar Booking (hari)", "en": "Average Interval Between Bookings (days)"},
    "churn.form.cancel_rate": {"id": "Rasio Pembatalan (0–1)", "en": "Cancellation Rate (0–1)"},
    "churn.form.review_rating": {"id": "Rating Review Terakhir (1–5)", "en": "Last Review Rating (1–5)"},
    "churn.form.has_review": {"id": "Pernah Memberi Review?", "en": "Has Given a Review?"},
    "churn.form.aspect_value": {"id": "Skor Aspek 'Value for Money'", "en": "'Value for Money' Aspect Score"},
    "churn.form.age": {"id": "Usia Customer", "en": "Customer Age"},
    "churn.form.review_sentiment": {"id": "Sentimen Review Terakhir", "en": "Last Review Sentiment"},
    "churn.form.segment": {"id": "Segmen Loyalitas", "en": "Loyalty Segment"},
    "churn.form.acquisition_channel": {"id": "Kanal Akuisisi", "en": "Acquisition Channel"},
    "churn.form.submit": {"id": "Prediksi Sekarang", "en": "Predict Now"},
    "churn.result.title": {"id": "Hasil Prediksi", "en": "Prediction Result"},
    "churn.result.proba": {"id": "Probabilitas Churn", "en": "Churn Probability"},
    "churn.result.bucket": {"id": "Kategori Risiko", "en": "Risk Category"},
    "churn.result.keras_compare": {"id": "Perbandingan Model Keras (MLP)", "en": "Keras (MLP) Model Comparison"},
    "churn.batch.title": {"id": "📋 Skor Churn — Seluruh Customer", "en": "📋 Churn Scores — All Customers"},
    "churn.batch.filter_risk": {"id": "Filter Kategori Risiko", "en": "Filter Risk Category"},
    "churn.batch.filter_track": {"id": "Filter Jalur", "en": "Filter Track"},
    "churn.drivers.title": {"id": "🔎 Faktor Pendorong Churn Teratas", "en": "🔎 Top Churn Drivers"},

    # ---------- Forecast Page ----------
    "forecast.title": {"id": "📈 Forecast Revenue", "en": "📈 Revenue Forecast"},
    "forecast.subtitle": {
        "id": "Proyeksi revenue mingguan & bulanan memakai model Ridge tervalidasi out-of-time.",
        "en": "Weekly & monthly revenue projections using an out-of-time validated Ridge model."},
    "forecast.horizon": {"id": "Horizon", "en": "Horizon"},
    "forecast.monthly": {"id": "Bulanan", "en": "Monthly"},
    "forecast.weekly": {"id": "Mingguan", "en": "Weekly"},
    "forecast.chart.title": {"id": "Grafik Proyeksi Revenue", "en": "Revenue Projection Chart"},
    "forecast.table.title": {"id": "Tabel Proyeksi", "en": "Projection Table"},
    "forecast.mape": {"id": "MAPE Model (out-of-time test)", "en": "Model MAPE (out-of-time test)"},
    "forecast.extend.title": {"id": "🔧 Simulasi: Perpanjang Horizon Forecast", "en": "🔧 Simulate: Extend Forecast Horizon"},
    "forecast.extend.subtitle": {
        "id": "Jalankan ulang model secara rekursif untuk memproyeksikan lebih jauh ke depan "
              "dari titik forecast terakhir yang tersedia. Semakin jauh horizon, semakin besar ketidakpastian.",
        "en": "Re-run the model recursively to project further beyond the latest available "
              "forecast point. The further the horizon, the greater the uncertainty."},
    "forecast.extend.periods": {"id": "Jumlah periode tambahan", "en": "Additional periods"},
    "forecast.extend.button": {"id": "Jalankan Simulasi", "en": "Run Simulation"},
    "forecast.total_12m": {"id": "Total Proyeksi 12 Bulan", "en": "Total 12-Month Projection"},

    # ---------- Segmentation Page ----------
    "segment.title": {"id": "🧩 Segmentasi Customer (RFM + K-Means)", "en": "🧩 Customer Segmentation (RFM + K-Means)"},
    "segment.subtitle": {
        "id": "Kelompokkan customer berdasarkan Recency, Frequency, Monetary — atau cek cluster satu customer.",
        "en": "Group customers by Recency, Frequency, Monetary — or check a single customer's cluster."},
    "segment.form.header": {"id": "Cek Cluster Customer", "en": "Check Customer Cluster"},
    "segment.form.recency": {"id": "Recency (hari)", "en": "Recency (days)"},
    "segment.form.frequency": {"id": "Frequency (jumlah booking)", "en": "Frequency (bookings)"},
    "segment.form.monetary": {"id": "Monetary Total (IDR)", "en": "Total Monetary (IDR)"},
    "segment.form.submit": {"id": "Cari Cluster", "en": "Find Cluster"},
    "segment.result.cluster": {"id": "Cluster", "en": "Cluster"},
    "segment.profile.title": {"id": "Profil Tiap Cluster", "en": "Cluster Profiles"},
    "segment.scatter.title": {"id": "Sebaran Customer per Cluster", "en": "Customer Distribution by Cluster"},
    "segment.table.title": {"id": "Data Segmen Customer", "en": "Customer Segment Data"},

    # ---------- Insights Page ----------
    "insights.title": {"id": "💡 Insight Bisnis (RAG-ready)", "en": "💡 Business Insights (RAG-ready)"},
    "insights.subtitle": {
        "id": "Chunk teks berbahasa Indonesia yang dihasilkan otomatis dari hasil model — siap di-embed ke Vector DB.",
        "en": "Auto-generated Indonesian-language text chunks from model results — ready to embed into a Vector DB."},
    "insights.topic": {"id": "Topik", "en": "Topic"},

    # ---------- Data Explorer ----------
    "explorer.title": {"id": "🗂️ Penjelajah Artefak", "en": "🗂️ Artifact Explorer"},
    "explorer.subtitle": {
        "id": "Semua artefak model, ekspor CSV, dan JSON dari notebook — bisa dilihat & diunduh langsung di sini.",
        "en": "All model artifacts, CSV exports, and JSON files from the notebook — viewable & downloadable here."},
    "explorer.models.title": {"id": "🧠 Model", "en": "🧠 Models"},
    "explorer.exports.title": {"id": "📤 Ekspor (CSV / JSON)", "en": "📤 Exports (CSV / JSON)"},
    "explorer.audit.title": {"id": "🧪 Audit Kebersihan Data", "en": "🧪 Data Cleaning Audit"},
    "explorer.download": {"id": "Unduh", "en": "Download"},
    "explorer.preview": {"id": "Pratinjau", "en": "Preview"},
    "explorer.rows": {"id": "baris", "en": "rows"},

    # ---------- Common ----------
    "common.loading": {"id": "Memuat...", "en": "Loading..."},
    "common.no_data": {"id": "Data tidak tersedia.", "en": "No data available."},
    "common.source_mongo": {"id": "sumber: MongoDB", "en": "source: MongoDB"},
    "common.source_local": {"id": "sumber: artifact lokal", "en": "source: local artifact"},
    "common.all": {"id": "Semua", "en": "All"},
    "common.yes": {"id": "Ya", "en": "Yes"},
    "common.no": {"id": "Tidak", "en": "No"},
}


def get_lang() -> str:
    return st.session_state.get("lang", "id")


def t(key: str) -> str:
    """Ambil string terjemahan untuk key tertentu sesuai bahasa aktif."""
    entry = TRANSLATIONS.get(key)
    if entry is None:
        return key
    return entry.get(get_lang(), entry.get("id", key))
