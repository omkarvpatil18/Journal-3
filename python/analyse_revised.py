"""
analyse_revised.py -- summary tables for the revised experiments.

Adds a 'policy' method per scenario (the governance decision applied:
continue -> right_shift, repair -> repair_vns, rebuild -> rebuild_vns), then
runs paired comparisons with paired_stats.analyse.

Usage: python3 analyse_revised.py scenarios.csv results_revised.csv OUTDIR
"""
import os, sys
import pandas as pd
from paired_stats import analyse

POLICY_MAP = {"continue": "right_shift", "repair": "repair_vns", "rebuild": "rebuild_vns"}


def main(scen_f, res_f, out):
    os.makedirs(out, exist_ok=True)
    scen = pd.read_csv(scen_f)
    res = pd.read_csv(res_f)
    bad = res["note"].fillna("").str.startswith("INVALID").sum()
    infeas = (res["note"] == "infeasible").sum()
    res = res[res["makespan"].notna()]
    dec = res.drop_duplicates("scenario_id").set_index("scenario_id")["decision"]
    pol = res[res.apply(lambda r: POLICY_MAP.get(dec[r.scenario_id]) == r.method, axis=1)].copy()
    pol["method"] = "policy"
    allm = pd.concat([res, pol], ignore_index=True)
    allm.to_csv(os.path.join(out, "results_with_policy.csv"), index=False)

    lines = [f"rows: {len(res)} | invalid schedules: {bad} | infeasible starts: {infeas}",
             f"scenarios: {res.scenario_id.nunique()}"]
    d = allm.merge(scen, on="scenario_id")
    d["rel_to_pre"] = 100 * (d["makespan"] - d["pre_makespan"]) / d["pre_makespan"]
    t = d.groupby(["size_class", "method"]).agg(
        makespan_increase_pct=("rel_to_pre", "mean"), stability=("stability", "mean"),
        ops_moved=("ops_moved", "mean"), cpu_s=("cpu_s", "mean")).round(2)
    t.to_csv(os.path.join(out, "summary_by_size.csv"))
    lines += ["", "Mean makespan increase over the pre-disruption schedule (%), stability, CPU:", t.to_string()]
    t2 = d.groupby(["event_type", "method"])["rel_to_pre"].mean().unstack().round(2)
    t2.to_csv(os.path.join(out, "summary_by_event.csv"))
    lines += ["", "Mean makespan increase (%) by event type:", t2.to_string()]
    g = d[d.method == "right_shift"].groupby(["event_type", "decision", "authority"]).size().unstack(fill_value=0)
    g.to_csv(os.path.join(out, "decisions.csv"))
    lines += ["", "Governance decisions:", g.to_string()]

    for ref in ["right_shift", "repair_greedy", "rebuild_vns"]:
        st = analyse(scen, allm[["scenario_id", "method", "makespan", "stability", "cpu_s"]], ref)
        st.to_csv(os.path.join(out, f"paired_vs_{ref}.csv"), index=False)
        a = st[(st.stratum == "all") & (st.metric == "makespan")]
        lines += ["", f"Paired makespan comparison vs {ref} (positive diff = method better):",
                  a[["method", "n", "wins", "ties", "losses", "median_diff", "ci95_low",
                     "ci95_high", "mean_rel_improvement_pct", "p_holm", "rank_biserial"]]
                  .round(4).to_string(index=False)]
    open(os.path.join(out, "summary.txt"), "w").write("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main(*sys.argv[1:4])
