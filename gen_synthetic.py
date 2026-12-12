import numpy as np, pandas as pd, os
rng = np.random.default_rng(1); os.makedirs("data", exist_ok=True)
n = 20000
t = pd.date_range("2026-12-01", periods=n, freq="1s", tz="UTC")
vol = np.abs(rng.normal(1, .3, n)).cumsum() % 3 + .5
obi = rng.normal(0, 1, n)
mid = 90000 + np.cumsum(rng.normal(0, 3, n) * vol / 2 + 0.4 * obi)
mk = pd.DataFrame({"timestamp": t, "mid": mid, "vol": vol, "obi_z": obi,
                   "spread": 1 + vol * .5, "binance_diff_bps": rng.normal(0, 1, n)})
mk.to_csv("data/market_state_BTC.csv", index=False)
idx = np.sort(rng.choice(n - 100, 800, replace=False))
side = rng.choice(["buy", "sell"], len(idx))
tr = pd.DataFrame({"timestamp": t[idx], "symbol": "BTC", "side": side, "price": mid[idx], "size": .0002,
                   "level": rng.integers(0, 2, len(idx)), "simulated": "false",
                   "mid_at_fill": mid[idx], "spread_capture_bps": rng.normal(2, .5, len(idx)),
                   "inventory_after_usd": rng.normal(0, 10, len(idx)),
                   "client_order_index": np.arange(len(idx)), "fill_source": "strategy"})
tr.to_csv("data/trades_BTC.csv", index=False)
g = pd.DataFrame({"vol_to_half_spread": rng.uniform(10, 50, 40), "min_half_spread_bps": rng.uniform(1.5, 8, 40),
                  "c1_ticks": rng.uniform(10, 80, 40), "skew": rng.uniform(.5, 6, 40)})
g["pnl_usd"] = 5 - .02 * (g["vol_to_half_spread"] - 28) ** 2 - .3 * (g["skew"] - 3) ** 2 + rng.normal(0, .5, 40)
g["pnl_std"] = 1 + rng.random(40); g["max_inventory_usd"] = 20 + 30 * rng.random(40)
g.to_csv("data/grid_results.csv", index=False)
print("ok")
