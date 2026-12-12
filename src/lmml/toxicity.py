import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import roc_auc_score
from sklearn.tree import DecisionTreeClassifier, export_text
from .features import FEATURES

def walk_forward(d, n_splits=4, min_train=0.4):
    n = len(d); start = int(n * min_train); step = (n - start) // n_splits
    for i in range(n_splits):
        a = start + i * step
        b = n if i == n_splits - 1 else a + step
        yield d.iloc[:a], d.iloc[a:b]

def evaluate(d):
    rows = []
    for tr, te in walk_forward(d):
        if tr["toxic"].nunique() < 2 or te["toxic"].nunique() < 2:
            continue
        m = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=150)
        m.fit(tr[FEATURES], tr["toxic"])
        p = m.predict_proba(te[FEATURES])[:, 1]
        rows.append({"n_test": len(te), "base_rate": te["toxic"].mean(), "auc": roc_auc_score(te["toxic"], p)})
    return rows

def fit_final(d):
    m = HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=150)
    m.fit(d[FEATURES], d["toxic"])
    imp = permutation_importance(m, d[FEATURES], d["toxic"], n_repeats=5, random_state=0)
    return m, dict(sorted(zip(FEATURES, imp.importances_mean), key=lambda x: -x[1]))

def rules(d, depth=3):
    t = DecisionTreeClassifier(max_depth=depth, min_samples_leaf=30, random_state=0).fit(d[FEATURES], d["toxic"])
    return export_text(t, feature_names=FEATURES)

def spread_multiplier(p, lo=1.0, hi=1.5):
    return float(np.clip(lo + (hi - lo) * p, lo, hi))

def size_multiplier(p, lo=0.55, hi=1.0):
    return float(np.clip(hi - (hi - lo) * p, lo, hi))
