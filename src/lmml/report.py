import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

def save_report(out, eval_rows, importances, rule_text, regime_tbl, fills):
    os.makedirs(out, exist_ok=True)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    ax.barh(list(importances)[::-1], list(importances.values())[::-1])
    ax.set_title("Permutation importance (toxic fill)")
    fig.tight_layout(); fig.savefig(f"{out}/importance.png", dpi=120); plt.close(fig)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    fills["markout_30"].clip(-30, 30).hist(bins=50, ax=ax)
    ax.set_title("30 s markout (bps)")
    fig.tight_layout(); fig.savefig(f"{out}/markout.png", dpi=120); plt.close(fig)
    lines = ["# Elemzési riport", "", "## Walk-forward kiértékelés", "| n_test | base_rate | AUC |", "|---|---|---|"]
    lines += [f"| {r['n_test']} | {r['base_rate']:.3f} | {r['auc']:.3f} |" for r in eval_rows]
    lines += ["", "AUC ~0.5 = nincs használható jel.", "", "## Rezsimek", "```", regime_tbl.to_string(), "```",
              "", "## Szabályfa", "```", rule_text, "```", "", "![imp](importance.png)", "![mo](markout.png)"]
    with open(f"{out}/report.md", "w") as f:
        f.write("\n".join(lines))
