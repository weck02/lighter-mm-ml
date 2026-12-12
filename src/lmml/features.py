import numpy as np, pandas as pd
from .data import BUY

HORIZONS = (5, 30, 60)
FEATURES = ["level", "spread_capture_bps", "inventory_after_usd", "hour",
            "vol", "obi_z", "spread", "binance_diff_bps"]

def add_markouts(df, market, horizons=HORIZONS):
    sgn = np.where(df["side"].str.lower().isin(BUY), 1.0, -1.0)
    mid = market.drop_duplicates("timestamp").set_index("timestamp")["mid"]
    out = df.copy()
    for h in horizons:
        idx = mid.index.get_indexer(out["timestamp"] + pd.Timedelta(seconds=h), method="nearest")
        fut = mid.values[idx]
        out[f"markout_{h}"] = sgn * (fut - out["mid_at_fill"]) / out["mid_at_fill"] * 1e4
    return out

def build(df, toxic_bps=2.0, horizon=30):
    d = df.copy()
    d["hour"] = d["timestamp"].dt.hour
    d["toxic"] = (d[f"markout_{horizon}"] < -toxic_bps).astype(int)
    return d.dropna(subset=FEATURES + [f"markout_{horizon}"]).reset_index(drop=True)
