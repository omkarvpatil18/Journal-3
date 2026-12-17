"""
run_approval.py -- cost of waiting for human approval (R2.4).

For every scenario whose policy decision is repair or rebuild:
  * the plan is computed at the event time t exactly as in run_revised.py
    (repair -> repair_vns, rebuild -> rebuild_vns; same seed and budget,
    so its makespan must equal the stored value -- checked);
  * approval arrives at t + L. Until then the shop runs the right-shift
    schedule. At t + L every operation that has started under right-shift
    is frozen at its actual start; all other operations follow the
    approved plan's machine order and cannot start before t + L;
  * approval window W = time from t until the first operation whose start
    differs between the plan and right-shift (the latest moment approval
    can arrive without the shop having already diverged from the plan).
Delays L are fractions of the pre-disruption makespan.

Usage: python3 run_approval.py SCENARIOS.csv JSPLIB RESULTS_REVISED.csv OUT.csv [--workers K]
"""
import argparse, csv, os, random, time
from multiprocessing import Pool

from engine import Budget, evaluate, vns, machine_sequences, pred_from_sequences
from run_revised import (load_jsplib, baseline, build_state, rebuild_pred, validate,
                         RESPONSE_BUDGET, K_MAX)

DELAYS = [0.0, 0.025, 0.05, 0.10, 0.20]


def run_one(args):
    sc, jsplib, decision, stored = args
    inst, _ = load_jsplib(jsplib, sc["instance"])
    base_pred, _ = baseline(sc["instance"], inst)
    (post, rs_pred, kw, movable, frozen, affected, t, d, cmax,
     base_start, extra) = build_state(inst, base_pred, sc)

    t0 = time.time()
    start = rs_pred if decision == "repair" else rebuild_pred(post, rs_pred, frozen, movable)
    plan, plan_ms = vns(post, start, Budget(RESPONSE_BUDGET), random.Random(sc["seed"]),
                        k_max=K_MAX, frozen=frozen, **kw)
    cpu = time.time() - t0

    rs_s, rs_c = evaluate(post, rs_pred, **kw)
    pl_s, _ = evaluate(post, plan, **kw)
    rs_ms = max(rs_c.values())
    diverge = [pl_s[o] for o in post.ops if o not in frozen and pl_s[o] != rs_s[o]]
    diverge += [rs_s[o] for o in post.ops if o not in frozen and pl_s[o] != rs_s[o]]
    window = (min(diverge) - t) if diverge else None

    plan_seqs = machine_sequences(post, plan)
    rows = []
    for frac in DELAYS:
        L = int(round(frac * cmax))
        ta = t + L
        started = {o for o in post.ops if o not in frozen and rs_s[o] < ta}
        fixed = dict(kw["fixed"])
        fixed.update({o: rs_s[o] for o in started})
        release = {o: max(r, ta) for o, r in kw["release"].items() if o not in fixed}
        # machine order: everything started (by start time), then the plan's
        # order for the rest
        seqs = {}
        for m, seq in plan_seqs.items():
            done = sorted([o for o in seq if o in fixed], key=lambda o: fixed[o])
            seqs[m] = done + [o for o in seq if o not in fixed]
        mp = pred_from_sequences(seqs)
        kw2 = {"windows": kw["windows"], "release": release, "fixed": fixed}
        r = evaluate(post, mp, **kw2)
        if r is None:
            rows.append({"scenario_id": sc["scenario_id"], "delay_frac": frac, "note": "cycle"})
            continue
        s, c = r
        bad = validate(post, s, kw2, set(fixed))
        ms = max(c.values())
        rows.append({
            "scenario_id": sc["scenario_id"], "decision": decision, "delay_frac": frac,
            "delay": L, "event_time": t, "pre_makespan": cmax,
            "right_shift": rs_ms, "plan_at_t": plan_ms, "approved_late": ms,
            # if the late plan is worse than right-shift, the approver (or a
            # timeout rule) keeps right-shift instead
            "with_fallback": min(ms, rs_ms),
            "approval_window": window, "stored_plan_ms": stored, "cpu_s": round(cpu, 3),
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
    res = list(csv.DictReader(open(a.results)))
    dec = {r["scenario_id"]: r["decision"] for r in res}
    want = {"repair": "repair_vns", "rebuild": "rebuild_vns"}
    stored = {r["scenario_id"]: int(r["makespan"]) for r in res
              if want.get(dec[r["scenario_id"]]) == r["method"]}
    jobs = [(scen[i], a.jsplib, dec[i], stored[i]) for i in scen if dec[i] in want]
    if a.limit:
        jobs = jobs[:a.limit]
    fields = ["scenario_id", "decision", "delay_frac", "delay", "event_time", "pre_makespan",
              "right_shift", "plan_at_t", "approved_late", "with_fallback", "approval_window",
              "stored_plan_ms", "cpu_s", "note"]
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
