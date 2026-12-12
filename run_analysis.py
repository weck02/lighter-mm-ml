import argparse, sys
sys.path.insert(0, "src")
from lmml import data, features, regimes, toxicity, report

ap = argparse.ArgumentParser()
ap.add_argument("--trades", required=True); ap.add_argument("--market", required=True)
ap.add_argument("--out", default="reports"); ap.add_argument("--live-only", action="store_true")
a = ap.parse_args()

tr = data.load_trades(a.trades, include_simulated=not a.live_only)
mk = regimes.anomalies(regimes.regimes(data.load_market(a.market)))
fills = features.add_markouts(data.join_state(tr, mk), mk)
d = features.build(fills)
print(f"fills: {len(d)}, toxic rate: {d['toxic'].mean():.3f}")
rows = toxicity.evaluate(d)
model, imp = toxicity.fit_final(d)
report.save_report(a.out, rows, imp, toxicity.rules(d),
                   regimes.regime_summary(d.dropna(subset=["regime"])), d)
print("riport:", a.out + "/report.md")
