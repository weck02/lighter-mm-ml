import pandas as pd

BUY = {"buy", "bid", "b"}

def load_trades(path, include_simulated=True):
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    if "simulated" in df and not include_simulated:
        df = df[df["simulated"].astype(str).str.lower() != "true"]
    if "fill_source" in df and "client_order_index" in df:
        df = df[df["client_order_index"].notna()]
    return df.sort_values("timestamp").reset_index(drop=True)

def load_market(path):
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df.sort_values("timestamp").reset_index(drop=True)

def join_state(trades, market, tolerance_s=5):
    return pd.merge_asof(trades, market, on="timestamp", direction="backward",
                         tolerance=pd.Timedelta(seconds=tolerance_s))
