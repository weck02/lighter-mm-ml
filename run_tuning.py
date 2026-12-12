import argparse, sys, os
sys.path.insert(0, "src")
import pandas as pd
from lmml import tuning

ap = argparse.ArgumentParser()
ap.add_argument("--grid", required=True); ap.add_argument("--out", default="reports")
ap.add_argument("-n", type=int, default=8)
a = ap.parse_args()
g = pd.read_csv(a.grid)
if "score" not in g: g["score"] = tuning.score(g)
os.makedirs(a.out, exist_ok=True)
s = tuning.suggest(g, n=a.n)
s.to_csv(f"{a.out}/next_grid.csv", index=False)
print(s.round(3).to_string())
