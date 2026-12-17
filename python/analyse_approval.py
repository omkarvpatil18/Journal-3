"""
analyse_approval.py -- summary of the approval-delay experiment (R2.4).

Value retained = (right_shift - approved_late) / (right_shift - plan_at_t),
over scenarios where the plan improves on right-shift at all.
Usage: python3 analyse_approval.py scenarios.csv results_approval.csv OUTDIR
"""
import os, sys
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon


def main(scen_f, res_f, out):
    os.makedirs(out, exist_ok=True)
    s = pd.read_csv(scen_f)
    d = pd.read_csv(res_f).merge(s[["scenario_id", "size_class", "event_type", "timing", "severity"]],
                                 on="scenario_id")
    lines = [f"rows {len(d)}, scenarios {d.scenario_id.nunique()}, "
             f"invalid {d.note.fillna('').str.startswith('INVALID').sum()}, "
             f"plan reproduces stored result: {(d.plan_at_t == d.stored_plan_ms).all()}"]
    d["gain0"] = d.right_shift - d.plan_at_t
    d["gainL"] = d.right_shift - d.approved_late
    d["loss_pct"] = 100 * (d.approved_late - d.plan_at_t) / d.plan_at_t
    imp = d[d.gain0 > 0]
    lines.append(f"scenarios where the plan improves on right-shift: {imp.scenario_id.nunique()}")

    rows = []
    for frac, g in d.groupby("delay_frac"):
        gi = imp[imp.delay_frac == frac]
        x = g.approved_late - g.plan_at_t
        nz = x[x != 0]
        rows.append({
            "delay_pct_of_cmax": 100 * frac,
            "mean_makespan_loss_pct": g.loss_pct.mean(),
            "share_scenarios_worse": (x > 0).mean(),
            "share_late_plan_worse_than_right_shift": (g.approved_late > g.right_shift).mean(),
            "value_retained_pct": 100 * gi.gainL.sum() / gi.gain0.sum(),
            "value_retained_with_fallback_pct": 100 * (gi.right_shift - gi.with_fallback).sum() / gi.gain0.sum(),
            "wilcoxon_p_vs_no_delay": wilcoxon(nz).pvalue if len(nz) >= 6 else np.nan})
    t = pd.DataFrame(rows).round(4)
    t.to_csv(os.path.join(out, "approval_delay.csv"), index=False)
    lines += ["", "Cost of approval delay (all scenarios with a repair or rebuild decision):", t.to_string(index=False)]

    t2 = (imp.pivot_table(index=["timing"], columns="delay_frac",
                          values=["gainL"], aggfunc="sum")["gainL"]
          .div(imp[imp.delay_frac == 0].groupby("timing").gain0.sum(), axis=0) * 100).round(1)
    t2.to_csv(os.path.join(out, "value_retained_by_timing.csv"))
    lines += ["", "Value retained (%) by event timing and delay (columns = delay as fraction of Cmax):", t2.to_string()]

    t3 = (imp.pivot_table(index=["event_type"], columns="delay_frac", values="gainL", aggfunc="sum")
          .div(imp[imp.delay_frac == 0].groupby("event_type").gain0.sum(), axis=0) * 100).round(1)
    t3.to_csv(os.path.join(out, "value_retained_by_event.csv"))
    lines += ["", "Value retained (%) by event type:", t3.to_string()]

    w = d[d.delay_frac == 0].copy()
    w["window_pct"] = 100 * w.approval_window / w.pre_makespan
    q = w.window_pct.describe(percentiles=[.1, .25, .5, .75, .9]).round(2)
    q.to_csv(os.path.join(out, "approval_window.csv"))
    lines += ["", "Approval window (time until plan and right-shift first diverge), % of Cmax:", q.to_string(),
              "", "Share of scenarios whose window is at least the delay:",
              str({f"{100*f:g}%": round((w.window_pct >= 100 * f).mean(), 3) for f in [0.025, 0.05, 0.10, 0.20]})]
    open(os.path.join(out, "summary_approval.txt"), "w").write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
