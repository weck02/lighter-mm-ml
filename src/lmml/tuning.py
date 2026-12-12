import numpy as np, pandas as pd
from sklearn.gaussian_process import GaussianProcessRegressor
from sklearn.gaussian_process.kernels import Matern, WhiteKernel, ConstantKernel
from scipy.stats import norm

BOUNDS = {"vol_to_half_spread": (10, 50), "min_half_spread_bps": (1.5, 8.0),
          "c1_ticks": (10, 80), "skew": (0.5, 6.0)}

def fit_surrogate(grid, target="score"):
    keys = list(BOUNDS)
    lo = np.array([BOUNDS[k][0] for k in keys]); hi = np.array([BOUNDS[k][1] for k in keys])
    X = (grid[keys].values - lo) / (hi - lo)
    y = grid[target].values
    mu, sd = y.mean(), y.std() or 1.0
    k = ConstantKernel(1.0) * Matern(nu=2.5, length_scale=np.ones(len(keys))) + WhiteKernel(0.1)
    gp = GaussianProcessRegressor(k, normalize_y=False, n_restarts_optimizer=3, random_state=0).fit(X, (y - mu) / sd)
    return gp, keys, lo, hi, mu, sd

def suggest(grid, n=8, target="score", seed=0):
    gp, keys, lo, hi, mu, sd = fit_surrogate(grid, target)
    rng = np.random.default_rng(seed)
    C = rng.random((5000, len(keys)))
    m, s = gp.predict(C, return_std=True)
    best = ((grid[target].values - mu) / sd).max()
    z = (m - best) / np.maximum(s, 1e-9)
    ei = (m - best) * norm.cdf(z) + s * norm.pdf(z)
    top = np.argsort(-ei)[:n]
    out = pd.DataFrame(C[top] * (hi - lo) + lo, columns=keys)
    out["pred_score"] = m[top] * sd + mu
    out["expected_improvement"] = ei[top]
    return out

def score(df, inv_penalty=0.5):
    return df["pnl_usd"] / (df["pnl_std"].replace(0, np.nan)) - inv_penalty * df["max_inventory_usd"] / df["max_inventory_usd"].max()
