import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

STATE = ["vol", "obi_z", "spread"]

def regimes(market, k=3, seed=0):
    X = StandardScaler().fit_transform(market[STATE])
    gm = GaussianMixture(k, random_state=seed).fit(X)
    out = market.copy()
    out["regime"] = gm.predict(X)
    return out

def anomalies(market, contamination=0.01, seed=0):
    X = StandardScaler().fit_transform(market[STATE])
    out = market.copy()
    out["anomaly"] = IsolationForest(contamination=contamination, random_state=seed).fit_predict(X) == -1
    return out

def regime_summary(fills_with_regime, horizon=30):
    return fills_with_regime.groupby("regime")[[f"markout_{horizon}", "spread_capture_bps"]].agg(["mean", "count"])
