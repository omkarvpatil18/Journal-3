"""Paired analysis of the revised experiments (R2.12).

Input: results.csv in long format, one row per (scenario, method):
    scenario_id, method, makespan, stability, cpu_s[, approvals]
plus the scenario columns (instance, size_class, event_type, timing, severity)
merged in from scenarios.csv.

For each method versus the reference method, and for each stratum, reports:
  n, wins / ties / losses, median paired difference with a 95% bootstrap CI,
  mean relative improvement (%), Wilcoxon signed-rank p (Holm-corrected
  within each metric), rank-biserial effect size.
Lower is better for every metric.

Usage: python3 -I paired_stats.py scenarios.csv results.csv REF_METHOD OUT.csv
"""
import sys
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

METRICS = ["makespan", "stability", "cpu_s"]
STRATA = [None, "size_class", "event_type", "timing", "severity"]
B = 5000  # bootstrap resamples
rng = np.random.default_rng(42)


def boot_ci_median(d):
    if len(d) == 0:
        return (np.nan, np.nan)
    idx = rng.integers(0, len(d), size=(B, len(d)))
    meds = np.median(d[idx], axis=1)
    return tuple(np.percentile(meds, [2.5, 97.5]))


def rank_biserial(d):
    d = d[d != 0]
    if len(d) == 0:
        return 0.0
    r = pd.Series(np.abs(d)).rank().to_numpy()
    wpos, wneg = r[d > 0].sum(), r[d < 0].sum()
    return (wpos - wneg) / (wpos + wneg)


def holm(p):
    p = np.asarray(p, float); n = np.sum(~np.isnan(p))
    order = np.argsort(np.where(np.isnan(p), np.inf, p))
    adj = np.full_like(p, np.nan); running = 0.0
    for k, i in enumerate(order):
        if np.isnan(p[i]):
            continue
        running = max(running, min(1.0, (n - k) * p[i])); adj[i] = running
    return adj


def analyse(scen, res, ref):
    df = res.merge(scen, on="scenario_id", how="left")
    out = []
    for metric in METRICS:
        if metric not in df:
            continue
        wide = df.pivot_table(index="scenario_id", columns="method", values=metric)
        wide = wide.join(scen.set_index("scenario_id"))
        for method in [c for c in res["method"].unique() if c != ref]:
            for stratum in STRATA:
                groups = [("all", wide)] if stratum is None else wide.groupby(stratum)
                for level, g in groups:
                    g = g[[ref, method]].dropna()
                    # d > 0  means the method is better (lower) than the reference
                    d = (g[ref] - g[method]).to_numpy()
                    with np.errstate(invalid="ignore", divide="ignore"):
                        rel = 100 * d / g[ref].replace(0, np.nan).to_numpy()
                    nz = d[d != 0]
                    p = wilcoxon(nz).pvalue if len(nz) >= 6 else np.nan
                    lo, hi = boot_ci_median(d)
                    out.append({
                        "metric": metric, "method": method, "reference": ref,
                        "stratum": stratum or "all", "level": level, "n": len(d),
                        "wins": int((d > 0).sum()), "ties": int((d == 0).sum()),
                        "losses": int((d < 0).sum()),
                        "median_diff": float(np.median(d)) if len(d) else np.nan,
                        "ci95_low": lo, "ci95_high": hi,
                        "mean_rel_improvement_pct": (float(np.nanmean(rel)) if np.isfinite(rel).any() else np.nan),
                        "wilcoxon_p": p, "rank_biserial": rank_biserial(d),
                    })
    out = pd.DataFrame(out)
    out["p_holm"] = np.nan
    for metric, idx in out.groupby("metric").groups.items():
        out.loc[idx, "p_holm"] = holm(out.loc[idx, "wilcoxon_p"].to_numpy())
    return out


if __name__ == "__main__":
    scen = pd.read_csv(sys.argv[1]); res = pd.read_csv(sys.argv[2])
    analyse(scen, res, sys.argv[3]).to_csv(sys.argv[4], index=False)
    print("written", sys.argv[4])
