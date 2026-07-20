# 🌴 Jojoba Travel — ML Dashboard (Streamlit)

Dasbor Streamlit modular, dwibahasa (Indonesia 🇮🇩 / English 🇬🇧), untuk hasil
notebook ML Jojoba Travel: **prediksi churn**, **forecast revenue**, dan
**segmentasi customer** — lengkap dengan artefak model asli (`.pkl` / `.keras`)
yang dibundel langsung di dalam aplikasi sehingga bisa dipakai untuk prediksi
live, bukan cuma menampilkan hasil statis.

## ✨ Fitur

- **2 bahasa** — toggle Indonesia/English di sidebar, memengaruhi seluruh UI.
- **MongoDB + fallback lokal** — set `MONGO_URI` di `.env` untuk mode production
  (baca dari koleksi `ml_*`). Tanpa koneksi, aplikasi otomatis memakai artefak
  lokal di `artifacts/` — jadi tetap bisa dijalankan/didemokan tanpa database.
- **Artefak dibundel** — semua model (`churn_model_sklearn.pkl`,
  `churn_model.keras`, `kmeans_segmentation.pkl`, `revenue_forecast_*.pkl`)
  dan ekspor (`*.csv`, `*.json`) dari notebook ada di folder `artifacts/`,
  dan bisa dilihat/diunduh langsung dari halaman **Data Explorer**.
- **5 halaman modular**:
  1. **Home** — KPI ringkas, tren revenue, distribusi risiko churn, insight bisnis.
  2. **🔮 Churn Prediction** — form input profil customer → prediksi live
     (HistGradientBoosting, dibandingkan dengan Keras MLP jika TensorFlow terpasang)
     + tabel skor seluruh customer.
  3. **📈 Revenue Forecast** — grafik & tabel forecast bulanan/mingguan +
     simulasi perpanjangan horizon secara rekursif.
  4. **🧩 Customer Segmentation** — cek cluster RFM satu customer + scatter plot
     seluruh populasi.
  5. **💡 Business Insights** — chunk insight siap-RAG dari `insights_for_rag.json`.
  6. **🗂️ Data Explorer** — jelajahi & unduh semua artefak model/ekspor + audit
     kebersihan data.

## 🚀 Menjalankan

```bash
pip install -r requirements.txt
```

Lalu pilih **salah satu** cara konfigurasi di bawah, sesuai tempat kamu menjalankan app:

### Opsi A — Lokal / server sendiri / Docker (pakai `.env`)

```bash
cp .env.example .env      # lalu isi MONGO_URI jika ingin mode production
streamlit run Home.py
```

### Opsi B — Streamlit Community Cloud (pakai `secrets.toml`) ⚠️ penting

**Streamlit Cloud tidak membaca file `.env` sama sekali.** Cara nativenya adalah
`st.secrets`, diisi lewat `.streamlit/secrets.toml`:

```bash
cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # lalu isi MONGO_URI
streamlit run Home.py
```

Saat deploy ke [share.streamlit.io](https://share.streamlit.io), kamu tidak
perlu upload file `secrets.toml` — cukup paste isinya ke menu
**App settings → Secrets** di dashboard, Streamlit akan menyuntikkannya
sebagai `st.secrets` secara otomatis.

> `src/config.py` sudah mengecek **keduanya** secara otomatis (`st.secrets`
> dulu, baru `.env`), jadi kamu bisa pakai salah satu tanpa mengubah kode apa
> pun. Tanpa keduanya diisi, aplikasi tetap jalan memakai artefak lokal.

Tanpa mengisi `MONGO_URI` di salah satu cara di atas, aplikasi langsung jalan
memakai artefak lokal.

## ⚙️ Konfigurasi (.env)

| Variabel | Keterangan | Default |
|---|---|---|
| `MONGO_URI` | Connection string MongoDB. Kosongkan untuk mode lokal. | *(kosong)* |
| `MONGO_DB` | Nama database | `jojoba_travel` |
| `MONGO_COLLECTION_CHURN` | Koleksi skor churn | `ml_churn_scores` |
| `MONGO_COLLECTION_SEGMENTS` | Koleksi segmentasi customer | `ml_customer_segments` |
| `MONGO_COLLECTION_FORECAST` | Koleksi hasil forecast | `ml_forecast_results` |
| `MONGO_COLLECTION_INSIGHTS` | Koleksi insight RAG | `ml_insights` |
| `ARTIFACTS_DIR` | Folder artefak lokal (fallback) | `artifacts` |

## 📁 Struktur Proyek

```
├── Home.py                          # Halaman utama / dashboard ringkasan
├── pages/                           # Halaman-halaman modular (multipage app)
│   ├── 1_🔮_Churn_Prediction.py
│   ├── 2_📈_Revenue_Forecast.py
│   ├── 3_🧩_Customer_Segmentation.py
│   ├── 4_💡_Business_Insights.py
│   └── 5_🗂️_Data_Explorer.py
├── src/                              # Modul logika bersama
│   ├── config.py                     # Load .env, path artefak
│   ├── i18n.py                       # Kamus terjemahan ID/EN
│   ├── theme.py                      # CSS kustom & komponen visual
│   ├── sidebar.py                    # Sidebar bersama (bahasa + status data)
│   ├── mongo_client.py               # Koneksi Mongo + fallback CSV/JSON
│   ├── artifacts_loader.py           # Loader model .pkl/.keras (cached)
│   ├── churn_model.py                # Feature engineering + prediksi churn
│   ├── forecast_model.py             # Recursive forecasting
│   └── segmentation_model.py         # Prediksi cluster RFM
├── artifacts/                        # Artefak dari notebook (dibundel)
│   ├── models/                       # .pkl / .keras / churn_features.json
│   └── exports/                      # .csv / .json hasil ekspor
├── requirements.txt
├── .env.example
└── .streamlit/config.toml            # Tema warna bawaan Streamlit
```

## 🧠 Catatan Model

- Model dilatih dengan `scikit-learn==1.6.1`. `requirements.txt` sudah
  dikunci ke versi ini agar unpickle konsisten.
- `churn_model.keras` bersifat opsional — jika TensorFlow tidak terpasang,
  aplikasi otomatis hanya memakai model sklearn tanpa error.
- Fitur & urutan kolom prediksi churn mengikuti persis `churn_features.json`
  hasil `pd.get_dummies` di notebook — form di halaman Churn Prediction
  sudah diselaraskan dengan kontrak ini.
