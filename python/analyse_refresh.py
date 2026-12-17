"""
analyse_refresh.py -- does re-planning at approval time recover the loss
caused by approval delay?

Loss recovered = (approved_late - refreshed) / (approved_late - plan_at_t),
summed over scenarios where the delay caused a loss.
Usage: python3 analyse_refresh.py scenarios.csv results_refresh.csv OUTDIR
"""
import os, sys
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon


def main(scen_f, res_f, out):
    s = pd.read_csv(scen_f)
    d = pd.read_csv(res_f).merge(s[["scenario_id", "size_class", "event_type", "timing"]], on="scenario_id")
    lines = [f"rows {len(d)}, scenarios {d.scenario_id.nunique()}, invalid "
             f"{d.note.fillna('').str.startswith('INVALID').sum()}, floor holds in all rows: {d.floor_holds.all()}"]
    rows = []
    for frac, g in d.groupby("delay_frac"):
        lost = g[g.approved_late > g.plan_at_t]
        x = g.approved_late - g.refreshed
        nz = x[x != 0]
        gain0 = (g.right_shift - g.plan_at_t).clip(lower=0).sum()
        rows.append({
            "delay_pct_of_cmax": 100 * frac,
            "loss_pct_stale_plan": 100 * ((g.approved_late - g.plan_at_t) / g.plan_at_t).mean(),
            "loss_pct_refreshed": 100 * ((g.refreshed - g.plan_at_t) / g.plan_at_t).mean(),
            "scenarios_with_loss": len(lost),
            "loss_recovered_pct": 100 * (lost.approved_late - lost.refreshed).sum()
                                   / (lost.approved_late - lost.plan_at_t).sum(),
            "value_retained_stale_pct": 100 * (g.right_shift - g.approved_late).sum() / gain0,
            "value_retained_refreshed_pct": 100 * (g.right_shift - g.refreshed).sum() / gain0,
            "share_refreshed_better_than_plan_at_t": (g.refreshed < g.plan_at_t).mean(),
            "share_refreshed_worse_than_right_shift": (g.refreshed > g.right_shift).mean(),
            "mean_refresh_cpu_s": g.refresh_cpu_s.mean(),
            "wilcoxon_p": wilcoxon(nz).pvalue if len(nz) >= 6 else np.nan})
    t = pd.DataFrame(rows).round(4)
    t.to_csv(os.path.join(out, "refresh_at_approval.csv"), index=False)
    lines += ["", "Re-planning at approval time vs applying the stale plan:", t.T.to_string()]
    for col in ["timing", "event_type"]:
        g = d.copy()
        g["rec"] = g.approved_late - g.refreshed; g["lost"] = (g.approved_late - g.plan_at_t).clip(lower=0)
        tt = (g[g.lost > 0].groupby([col, "delay_frac"])[["rec", "lost"]].sum()
              .eval("rec / lost * 100").unstack().round(1))
        tt.to_csv(os.path.join(out, f"refresh_recovered_by_{col}.csv"))
        lines += ["", f"Loss recovered (%) by {col}:", tt.to_string()]
    open(os.path.join(out, "summary_refresh.txt"), "w").write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
