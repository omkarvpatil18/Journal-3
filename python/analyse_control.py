"""analyse_control.py -- refresh at approval vs a plan given the same total
budget up front (2x) and applied late without refresh.
Usage: python3 analyse_control.py results_refresh.csv results_control.csv OUTDIR"""
import os, sys
import numpy as np, pandas as pd
from scipy.stats import wilcoxon
r = pd.read_csv(sys.argv[1]); c = pd.read_csv(sys.argv[2]); out = sys.argv[3]
d = r.merge(c[["scenario_id", "delay_frac", "plan2x_at_t", "plan2x_applied_late", "note"]],
            on=["scenario_id", "delay_frac"], suffixes=("", "_ctl"))
lines = [f"paired rows {len(d)}, invalid control schedules {d.note_ctl.fillna('').str.startswith('INVALID').sum()}",
         f"plan with 2x budget at t vs 1x: better in {(d.plan2x_at_t < d.plan_at_t).groupby(d.delay_frac).mean().iloc[0]:.1%} of scenarios, "
         f"mean {100*((d.plan_at_t-d.plan2x_at_t)/d.plan_at_t).groupby(d.delay_frac).mean().iloc[0]:.2f}% lower makespan", ""]
rows = []
for f, g in d.groupby("delay_frac"):
    x = g.plan2x_applied_late - g.refreshed
    nz = x[x != 0]
    gain = (g.right_shift - g.plan2x_at_t).clip(lower=0).sum()
    rows.append({"delay_pct": 100 * f,
                 "refresh_better": int((x > 0).sum()), "tie": int((x == 0).sum()), "control_better": int((x < 0).sum()),
                 "mean_makespan_advantage_of_refresh_pct": 100 * (x / g.plan2x_applied_late).mean(),
                 "value_kept_control_pct": 100 * (g.right_shift - g.plan2x_applied_late).sum() / gain,
                 "value_kept_refresh_pct": 100 * (g.right_shift - g.refreshed).sum() / gain,
                 "wilcoxon_p": wilcoxon(nz).pvalue if len(nz) >= 6 else np.nan})
t = pd.DataFrame(rows).round(4)
t.to_csv(os.path.join(out, "refresh_vs_budget_control.csv"), index=False)
lines += ["Refresh at approval (1x + 1x budget) vs plan with 2x budget applied late (value kept relative to the 2x plan):",
          t.to_string(index=False)]
open(os.path.join(out, "summary_control.txt"), "w").write("\n".join(lines)); print("\n".join(lines))
