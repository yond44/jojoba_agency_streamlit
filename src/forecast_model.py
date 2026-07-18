"""Logika forecast revenue — replikasi build_forecast/recursive_forecast (cell 19-20)."""
from __future__ import annotations
import numpy as np
import pandas as pd


def recursive_forecast(model, feature_columns: list[str], history: pd.Series,
                        season: int, horizon: int) -> pd.Series:
    """Proyeksi maju bertahap: hasil tiap langkah menjadi lag untuk langkah berikutnya.

    history: pd.Series revenue aktual/proyeksi terindeks waktu (harus punya
             minimal `season` titik data agar lag musiman valid).
    season:  12 untuk bulanan, 52 untuk mingguan.
    """
    hist = history.copy()
    out = []
    for _ in range(horizon):
        nxt = hist.index[-1] + (pd.offsets.MonthBegin(1) if season == 12
                                 else pd.Timedelta(weeks=1))
        row = {"lag1": hist.iloc[-1],
               "lag_s": hist.iloc[-season] if len(hist) >= season else hist.iloc[0],
               "t": len(hist)}
        p = nxt.month if season == 12 else int(pd.Timestamp(nxt).isocalendar().week)
        for c in feature_columns:
            if c.startswith("period_"):
                row[c] = 1.0 if c == f"period_{p}" else 0.0
        pred = float(model.predict(pd.DataFrame([row])[feature_columns])[0])
        pred = max(pred, 0.0)
        out.append((nxt, pred))
        hist.loc[nxt] = pred
    return pd.Series(dict(out))


def extend_from_existing(model_dict: dict, existing_forecast: pd.Series, horizon: int) -> pd.Series:
    """Perpanjang forecast memakai forecast yang sudah ada sebagai riwayat 'semu'.

    Ini adalah simulasi: karena kita tidak membawa data mentah booking ke
    aplikasi, kita memakai deret forecast yang sudah divalidasi sebagai basis
    untuk proyeksi tambahan. Cocok untuk eksplorasi "bagaimana jika trennya
    berlanjut", bukan pengganti retraining dengan data aktual terbaru.
    """
    return recursive_forecast(
        model_dict["model"], model_dict["features"], existing_forecast,
        model_dict["season"], horizon,
    )
