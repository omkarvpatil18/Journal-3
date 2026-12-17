"""
run_control.py -- budget control for run_refresh.py.

The plan is computed at t with TWICE the response budget (the same total
search as plan + refresh), then applied late exactly as in run_approval.py
(no refresh). If refresh still beats this, its gain is not just extra search.

(original description follows)
re-planning at approval time (R2.4 follow-up).

Same setting as run_approval.py. At approval time t + L the approved plan
is first applied to the actual state (started operations frozen, others
not before t + L). The system then refreshes the timing: VNS starting from
that applied plan, same evaluation budget as every other response
(RESPONSE_BUDGET). VNS accepts only strict improvements, so the refreshed
schedule is never worse than the approved plan applied late (the
"approved plan is a floor" rule); this is also checked explicitly.

Usage: python3 run_refresh.py SCENARIOS.csv JSPLIB RESULTS_REVISED.csv OUT.csv [--workers K]
"""
import argparse, csv, random, time
from multiprocessing import Pool

from engine import Budget, evaluate, vns, machine_sequences, pred_from_sequences
from run_revised import (load_jsplib, baseline, build_state, rebuild_pred, validate,
                         RESPONSE_BUDGET, K_MAX)

DELAYS = [0.025, 0.05, 0.10, 0.20]


def run_one(args):
    sc, jsplib, decision = args
    inst, _ = load_jsplib(jsplib, sc["instance"])
    base_pred, _ = baseline(sc["instance"], inst)
    (post, rs_pred, kw, movable, frozen, affected, t, d, cmax,
     base_start, extra) = build_state(inst, base_pred, sc)
    start = rs_pred if decision == "repair" else rebuild_pred(post, rs_pred, frozen, movable)
    plan, plan_ms = vns(post, start, Budget(2 * RESPONSE_BUDGET), random.Random(sc["seed"]),
                        k_max=K_MAX, frozen=frozen, **kw)
    rs_s, rs_c = evaluate(post, rs_pred, **kw)
    rs_ms = max(rs_c.values())
    plan_seqs = machine_sequences(post, plan)
    rows = []
    for frac in DELAYS:
        L = int(round(frac * cmax)); ta = t + L
        started = {o for o in post.ops if o not in frozen and rs_s[o] < ta}
        fixed = dict(kw["fixed"]); fixed.update({o: rs_s[o] for o in started})
        release = {o: max(r, ta) for o, r in kw["release"].items() if o not in fixed}
        seqs = {}
        for m, seq in plan_seqs.items():
            done = sorted([o for o in seq if o in fixed], key=lambda o: fixed[o])
            seqs[m] = done + [o for o in seq if o not in fixed]
        applied = pred_from_sequences(seqs)
        kw2 = {"windows": kw["windows"], "release": release, "fixed": fixed}
        r = evaluate(post, applied, **kw2)
        bad = validate(post, r[0], kw2, set(fixed))
        rows.append({"scenario_id": sc["scenario_id"], "decision": decision,
                     "delay_frac": frac, "plan2x_at_t": plan_ms,
                     "plan2x_applied_late": max(r[1].values()),
                     "note": ("INVALID: " + "; ".join(bad[:2])) if bad else ""})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios"); ap.add_argument("jsplib"); ap.add_argument("results"); ap.add_argument("out")
    ap.add_argument("--workers", type=int, default=2); ap.add_argument("--limit", type=int)
    a = ap.parse_args()
    scen = {s["scenario_id"]: s for s in csv.DictReader(open(a.scenarios))}
    for s in scen.values():
        for k in ("timing_frac", "severity_value", "u1", "u2", "u3"):
            s[k] = float(s[k])
        s["seed"] = int(s["seed"])
    dec = {r["scenario_id"]: r["decision"] for r in csv.DictReader(open(a.results))}
    jobs = [(scen[i], a.jsplib, dec[i]) for i in scen if dec[i] in ("repair", "rebuild")]
    if a.limit:
        jobs = jobs[:a.limit]
    fields = ["scenario_id", "decision", "delay_frac", "plan2x_at_t", "plan2x_applied_late", "note"]
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields); w.writeheader()
        with Pool(a.workers) as p:
            for i, rows in enumerate(p.imap_unordered(run_one, jobs)):
                w.writerows(rows); f.flush()
                if (i + 1) % 200 == 0:
                    print(f"{i+1}/{len(jobs)}", flush=True)
    print("done")


if __name__ == "__main__":
    main()
