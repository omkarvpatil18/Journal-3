"""
analyse_holdout.py -- held-out test of the v3 policy, and v3 vs v2 on the
development set (in-sample, for reference only).

policy_v3: continue -> right_shift, repair -> repair_vns, rebuild -> rebuild_vns
           (decisions produced by governance_rules_v3.lp)
policy_v2: same, but rush orders -> rebuild_vns (the v2 rule)
Usage: python3 analyse_holdout.py DEV_SCEN DEV_RES HOLD_SCEN HOLD_RES OUTDIR
"""
import os, sys
import pandas as pd
from paired_stats import analyse

MAP = {"continue": "right_shift", "repair": "repair_vns", "rebuild": "rebuild_vns"}


def add_policies(res, scen, decision_col_is_v3):
    res = res[res.makespan.notna()].copy()
    first = res.drop_duplicates("scenario_id").set_index("scenario_id")
    et = scen.set_index("scenario_id")["event_type"]
    out = [res]
    for name in ["policy_v2", "policy_v3"]:
        pick = {}
        for sid, r in first.iterrows():
            dec = r["decision"]
            if et[sid] == "rush_order":
                dec = "rebuild" if name == "policy_v2" else "repair"
            pick[sid] = MAP[dec]
        p = res[res.apply(lambda r: pick[r.scenario_id] == r.method, axis=1)].copy()
        p["method"] = name
        out.append(p)
    return pd.concat(out, ignore_index=True)


def block(title, scen, allm, out, tag):
    lines = ["", "=" * 70, title, "=" * 70]
    d = allm.merge(scen, on="scenario_id")
    d["inc"] = 100 * (d.makespan - d.pre_makespan) / d.pre_makespan
    t = d.groupby("method").agg(makespan_increase_pct=("inc", "mean"),
                                ops_moved=("ops_moved", "mean"), cpu_s=("cpu_s", "mean")).round(2)
    lines += ["Mean makespan increase over pre-disruption (%), ops moved, CPU:", t.to_string()]
    t2 = d.groupby(["event_type", "method"]).inc.mean().unstack().round(2)
    lines += ["", "By event type:", t2.to_string()]
    for ref in ["right_shift", "repair_vns", "policy_v2"]:
        st = analyse(scen, allm[["scenario_id", "method", "makespan", "stability", "cpu_s"]], ref)
        st.to_csv(os.path.join(out, f"{tag}_paired_vs_{ref}.csv"), index=False)
        a = st[(st.stratum == "all") & (st.metric == "makespan")]
        lines += ["", f"Paired makespan vs {ref} (positive = method better):",
                  a[["method", "n", "wins", "ties", "losses", "median_diff", "ci95_low", "ci95_high",
                     "mean_rel_improvement_pct", "p_holm"]].round(4).to_string(index=False)]
    return lines


def main(ds, dr, hs, hr, out):
    os.makedirs(out, exist_ok=True)
    dev_s, dev_r = pd.read_csv(ds), pd.read_csv(dr)
    ho_s, ho_r = pd.read_csv(hs), pd.read_csv(hr)
    bad = ho_r.note.fillna("").str.startswith("INVALID").sum()
    lines = [f"held-out: {ho_r.scenario_id.nunique()} scenarios, {len(ho_r)} rows, invalid {bad}",
             "held-out decisions (v3 rules):",
             ho_r[ho_r.method == "right_shift"].merge(ho_s, on="scenario_id")
             .groupby(["event_type", "decision"]).size().to_string()]
    ho = add_policies(ho_r, ho_s, True)
    ho.to_csv(os.path.join(out, "holdout_with_policies.csv"), index=False)
    lines += block("HELD-OUT TEST (LA21-LA25, TA04, TA05; rule fixed before this run)", ho_s, ho, out, "holdout")
    dev = add_policies(dev_r, dev_s, False)
    lines += block("DEVELOPMENT SET (in-sample, reference only)", dev_s, dev, out, "dev")
    open(os.path.join(out, "summary_holdout.txt"), "w").write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:6])
