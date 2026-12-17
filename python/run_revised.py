"""
run_revised.py -- revised disruption experiments (R2.11, R2.12, R2.13).

For every scenario in scenarios.csv:
  1. the instance's pre-disruption baseline (A3 first stable model + VNS,
     fixed seed, computed once per instance and cached) is executed until
     the event time t;
  2. operations finished or in progress at t are frozen at their actual
     start (no preemption); the one exception is an operation in progress
     on a machine that breaks down, which is interrupted and must restart;
  3. the event is applied:
       breakdown  - machine unavailable in [t, t + d)
       delay      - one operation not yet started takes d longer
       shortage   - the remaining operations of one job cannot start
                    before t + d
       rush_order - a new job (release time t) is added; the scheduling
                    graph is rebuilt over the not-yet-started operations
                    plus the new ones (frozen operations stay fixed)
  4. every method is run on the same post-event state with the same
     evaluation budget:
       right_shift    keep every machine order (new ops appended at the
                      end of their machines' queues); times shift only
       repair_greedy  N1 first-improvement descent from right_shift
       repair_vns     VNS from right_shift
       rebuild_greedy A3 re-solve over the remaining ops (first stable
                      model) + N1 descent
       rebuild_vns    A3 re-solve + VNS
  5. the revised governance rules (asp/governance_rules_v2.lp) are run to
     record the policy decision (continue / repair / rebuild and
     autonomous / human_approval) for the scenario.

Output: one CSV row per (scenario, method).
Usage: python3 run_revised.py SCENARIOS.csv JSPLIB_DIR OUT.csv [--only INST] [--limit N] [--workers K]
"""
import argparse, csv, json, os, random, sys, time
from multiprocessing import Pool

import clingo
from engine import (Instance, Budget, evaluate, descend, vns, critical_path,
                    machine_sequences, pred_from_sequences)

HERE = os.path.dirname(os.path.abspath(__file__))
ASP_SCHED = os.path.join(HERE, "..", "asp", "scheduling_model.lp")
ASP_GOV = os.environ.get("GOV_RULES", os.path.join(HERE, "..", "asp", "governance_rules_v2.lp"))
CACHE = os.path.join(HERE, "..", "results", "baselines")

BASELINE_BUDGET = 20000   # evaluations for the pre-disruption baseline
RESPONSE_BUDGET = 5000    # evaluations for every disruption response
K_MAX = 8                 # VNS shaking sizes 1..K_MAX

# Governance policy parameters (illustrative, documented as policy choices)
EVENT_WEIGHT = {"breakdown": 5, "delay": 3, "shortage": 3, "rush_order": 4}
EVENT_CLASS = {"breakdown": "timing", "delay": "timing", "shortage": "timing",
               "rush_order": "structural"}
THRESH = {"interpretation": 8, "execution_governance": 12}


# ---------------------------------------------------------------- instances
def load_jsplib(jsplib_dir, name):
    meta = {d["name"]: d for d in json.load(open(os.path.join(jsplib_dir, "instances.json")))}
    lines = [l for l in open(os.path.join(jsplib_dir, meta[name]["path"]))
             if l.strip() and not l.startswith("#")]
    n, m = map(int, lines[0].split())
    dur, jp, mach = {}, {}, {}
    for j in range(n):
        v = list(map(int, lines[1 + j].split()))
        prev = None
        for k in range(m):
            op = f"j{j+1}o{k+1}"
            mach[op] = f"m{v[2*k]+1}"; dur[op] = v[2*k+1]
            if prev:
                jp[op] = prev
            prev = op
    return Instance(dur, jp, mach), meta[name].get("optimum")


def asp_first_model(ops, inst):
    """A3: first stable model of the pairwise-disjunctive encoding over `ops`."""
    facts = []
    opset = set(ops)
    for op in ops:
        facts.append(f"operation({op},{op.split('o')[0]},{inst.mach[op]},{inst.dur[op]}).")
        p = inst.job_pred.get(op)
        if p in opset:
            facts.append(f"precedes_job({p},{op}).")
    ctl = clingo.Control(["-n", "1", "--warn=none"])
    ctl.load(ASP_SCHED)
    ctl.add("base", [], "\n".join(facts))
    ctl.ground([("base", [])])
    with ctl.solve(yield_=True) as h:
        for m in h:
            prec = [(str(a.arguments[0]), str(a.arguments[1])) for a in m.symbols(shown=True)]
            break
        else:
            return None
    # total order per machine: an op's rank = number of ops before it
    before = {}
    for i, k in prec:
        before[k] = before.get(k, 0) + 1
    seqs = {}
    for op in ops:
        seqs.setdefault(inst.mach[op], []).append(op)
    for m in seqs:
        seqs[m].sort(key=lambda o: before.get(o, 0))
    return seqs


def baseline(name, inst):
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, f"{name}.json")
    if os.path.exists(f):
        d = json.load(open(f))
        return d["mach_pred"], d
    t = time.time()
    seqs = asp_first_model(inst.ops, inst)
    seed_pred = pred_from_sequences(seqs)
    seed_ms = max(evaluate(inst, seed_pred)[1].values())
    mp, ms = vns(inst, seed_pred, Budget(BASELINE_BUDGET), random.Random(42), k_max=K_MAX)
    d = {"instance": name, "seed_makespan": seed_ms, "makespan": ms,
         "cpu_s": round(time.time() - t, 2), "mach_pred": mp}
    json.dump(d, open(f, "w"))
    return mp, d


# ---------------------------------------------------------------- scenarios
def build_state(inst, base_pred, sc):
    """Apply the event to the executing baseline; return the post-event
    instance, the right-shift machine order, and evaluation keywords."""
    start, comp = evaluate(inst, base_pred)
    cmax = max(comp.values())
    t = int(round(sc["timing_frac"] * cmax))
    d = max(1, int(round(sc["severity_value"] * cmax)))
    et = sc["event_type"]
    u1, u2 = sc["u1"], sc["u2"]

    started = {op for op in inst.ops if start[op] < t}
    unstarted = [op for op in inst.ops if op not in started]
    fixed = {op: start[op] for op in started}
    seqs = machine_sequences(inst, base_pred)
    dur = dict(inst.dur); jp = dict(inst.job_pred); mach = dict(inst.mach)
    windows, release = {}, {op: t for op in unstarted}
    affected, extra = [], {}

    if et == "breakdown":
        cands = sorted({inst.mach[o] for o in unstarted}, key=lambda m: int(m[1:]))
        m = cands[int(u1 * len(cands))]
        windows[m] = [(t, t + d)]
        for op in list(fixed):                     # interrupted op restarts
            if inst.mach[op] == m and comp[op] > t:
                del fixed[op]; release[op] = t
        affected = [m]
    elif et == "delay":
        op = sorted(unstarted, key=inst.ops.index)[int(u1 * len(unstarted))]
        dur[op] += d
        affected = [inst.mach[op]]; extra["op"] = op
    elif et == "shortage":
        jobs = sorted({o.split("o")[0] for o in unstarted}, key=lambda j: int(j[1:]))
        j = jobs[int(u1 * len(jobs))]
        rem = [o for o in unstarted if o.split("o")[0] == j]
        for o in rem:
            release[o] = t + d
        affected = sorted({inst.mach[o] for o in rem}, key=lambda m: int(m[1:]))
        extra["job"] = j
    elif et == "rush_order":
        r = random.Random(sc["seed"])
        machines = sorted(seqs, key=lambda m: int(m[1:]))
        k = max(1, int(round(sc["severity_value"] * len(machines))))
        route = r.sample(machines, k)
        pool = sorted(inst.dur.values())
        prev = None
        for i, m in enumerate(route):
            op = f"r1o{i+1}"
            dur[op] = r.choice(pool); mach[op] = m; release[op] = t
            if prev:
                jp[op] = prev
            prev = op
            seqs[m] = seqs[m] + [op]               # right shift: append
        affected = route
    post = Instance(dur, jp, mach)
    post.ops = inst.ops + [o for o in dur if o not in inst.dur]
    kw = {"windows": windows, "release": release, "fixed": fixed}
    rs_pred = pred_from_sequences(seqs)
    movable = [o for o in post.ops if o not in fixed]
    return post, rs_pred, kw, movable, set(fixed), affected, t, d, cmax, start, extra


def rebuild_pred(post, rs_pred, frozen, movable):
    """A3 over the not-yet-started operations; frozen ops keep their place
    at the head of each machine sequence."""
    rs = machine_sequences(post, rs_pred)
    head = {m: [o for o in s if o in frozen] for m, s in rs.items()}
    new = asp_first_model(movable, post)
    if new is None:
        return None
    seqs = {m: head.get(m, []) + new.get(m, []) for m in set(head) | set(new)}
    return pred_from_sequences(seqs)


def governance(sc, affected, crit, due, violates, degrades):
    facts = [f"event(e,{sc['event_type']}).", "stage(e,interpretation).",
             "stage(e,execution_governance)."]
    facts += [f"event_class({k},{v})." for k, v in EVENT_CLASS.items()]
    facts += [f"event_type_weight({k},{v})." for k, v in EVENT_WEIGHT.items()]
    facts += [f"threshold({k},{v})." for k, v in THRESH.items()]
    facts += [f"affected_machine(e,{m})." for m in affected]
    facts += [f"machine_criticality({m},{w})." for m, w in crit.items()]
    facts.append(f"due_proximity(e,{due}).")
    if violates: facts.append("violates_availability(e).")
    if degrades: facts.append("degrades(e).")
    ctl = clingo.Control(["-n", "1", "--warn=none"])
    ctl.load(ASP_GOV); ctl.add("base", [], "\n".join(facts)); ctl.ground([("base", [])])
    out = {}
    with ctl.solve(yield_=True) as h:
        for m in h:
            for a in m.symbols(shown=True):
                if a.name == "decision":
                    out[str(a.arguments[1])] = str(a.arguments[2])
                elif a.name == "severity":
                    out["severity"] = a.arguments[1].number
            break
    return out


def validate(post, s, kw, frozen):
    """Independent check of a final schedule (does not use the engine):
    every op scheduled; no overlap on a machine; job order respected;
    frozen ops at their actual start; releases and unavailability windows
    respected."""
    bad = []
    if set(s) != set(post.ops):
        bad.append("missing ops")
    e = {o: s[o] + post.dur[o] for o in s}
    by_m = {}
    for o in s:
        by_m.setdefault(post.mach[o], []).append(o)
    for m, ops in by_m.items():
        ops.sort(key=lambda o: s[o])
        for a, b in zip(ops, ops[1:]):
            if s[b] < e[a]:
                bad.append(f"overlap {a},{b}")
        for (w0, w1) in kw["windows"].get(m, []):
            for o in ops:
                if s[o] < w1 and e[o] > w0:
                    bad.append(f"window {o}")
    for o, p in post.job_pred.items():
        if s[o] < e[p]:
            bad.append(f"precedence {p}->{o}")
    for o, st in kw["fixed"].items():
        if s[o] != st:
            bad.append(f"frozen moved {o}")
    for o, r in kw["release"].items():
        if s[o] < r:
            bad.append(f"release {o}")
    return bad


def run_scenario(args):
    sc, jsplib = args
    inst, _ = load_jsplib(jsplib, sc["instance"])
    base_pred, bd = baseline(sc["instance"], inst)
    (post, rs_pred, kw, movable, frozen, affected, t, d, cmax,
     base_start, extra) = build_state(inst, base_pred, sc)

    # machine criticality = load rank (1 = lightest third ... 3 = heaviest)
    load = {}
    for op in inst.ops:
        load[inst.mach[op]] = load.get(inst.mach[op], 0) + inst.dur[op]
    ranked = sorted(load, key=load.get)
    crit = {m: 1 + (3 * i) // len(ranked) for i, m in enumerate(ranked)}
    # due proximity proxy: 2 if the event touches the baseline critical path
    _, bcomp = evaluate(inst, base_pred)
    cp_open = [o for o in critical_path(inst, base_pred, bcomp) if base_start[o] >= t]
    if sc["event_type"] == "delay":
        touched = extra["op"] in cp_open
    elif sc["event_type"] == "shortage":
        touched = any(o.split("o")[0] == extra["job"] for o in cp_open)
    else:
        touched = bool(set(affected) & {inst.mach[o] for o in cp_open})
    due = 2 if touched else 0

    rows = []
    def record(method, mp, cpu, evals, note=""):
        r = evaluate(post, mp, **kw)
        s, c = r
        problems = validate(post, s, kw, frozen)
        if problems:
            note = "INVALID: " + "; ".join(problems[:3])
        orig = [o for o in inst.ops if o not in frozen]
        rows.append({
            "scenario_id": sc["scenario_id"], "method": method,
            "makespan": max(c.values()),
            "stability": sum(abs(s[o] - base_start[o]) for o in orig),
            "ops_moved": sum(1 for o in orig if s[o] != base_start[o]),
            "cpu_s": round(cpu, 4), "evals": evals, "note": note})

    t0 = time.time(); record("right_shift", rs_pred, time.time() - t0, 1)
    rs_ms = rows[0]["makespan"]
    pre_ms = cmax
    rs_start = evaluate(post, rs_pred, **kw)[0]
    viol = (sc["event_type"] != "rush_order"
            and any(rs_start[o] != base_start[o] for o in inst.ops if o not in frozen))
    gov = governance(sc, affected, crit, due, viol, rs_ms > pre_ms)

    seed = sc["seed"]
    for name, start_fn, search in [
            ("repair_greedy", lambda: rs_pred, "greedy"),
            ("repair_vns", lambda: rs_pred, "vns"),
            ("rebuild_greedy", lambda: rebuild_pred(post, rs_pred, frozen, movable), "greedy"),
            ("rebuild_vns", lambda: rebuild_pred(post, rs_pred, frozen, movable), "vns")]:
        t0 = time.time()
        st = start_fn()
        if st is None or evaluate(post, st, **kw) is None:
            rows.append({"scenario_id": sc["scenario_id"], "method": name, "note": "infeasible"})
            continue
        b = Budget(RESPONSE_BUDGET)
        if search == "greedy":
            mp, _ = descend(post, st, b, frozen=frozen, **kw)
        else:
            mp, _ = vns(post, st, b, random.Random(seed), k_max=K_MAX, frozen=frozen, **kw)
        record(name, mp, time.time() - t0, b.used)

    for r in rows:
        r.update({"pre_makespan": pre_ms, "event_time": t, "event_size": d,
                  "severity_score": gov.get("severity"),
                  "decision": gov.get("interpretation"),
                  "authority": gov.get("execution_governance")})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scenarios"); ap.add_argument("jsplib"); ap.add_argument("out")
    ap.add_argument("--only"); ap.add_argument("--limit", type=int)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    scen = list(csv.DictReader(open(a.scenarios)))
    for s in scen:
        for k in ("timing_frac", "severity_value", "u1", "u2", "u3"):
            s[k] = float(s[k])
        s["seed"] = int(s["seed"])
    if a.only:
        scen = [s for s in scen if s["instance"] in a.only.split(",")]
    if a.limit:
        scen = scen[:a.limit]
    # baselines first (sequential, cached), so workers never race on them
    for name in dict.fromkeys(s["instance"] for s in scen):
        inst, opt = load_jsplib(a.jsplib, name)
        _, bd = baseline(name, inst)
        print(f"baseline {name}: seed {bd['seed_makespan']} -> {bd['makespan']} (opt {opt}), {bd['cpu_s']}s", flush=True)
    fields = ["scenario_id", "method", "makespan", "stability", "ops_moved", "cpu_s",
              "evals", "note", "pre_makespan", "event_time", "event_size",
              "severity_score", "decision", "authority"]
    done = set()
    if os.path.exists(a.out):
        done = {(r["scenario_id"]) for r in csv.DictReader(open(a.out))}
    todo = [s for s in scen if s["scenario_id"] not in done]
    new = not os.path.exists(a.out)
    with open(a.out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        if new:
            w.writeheader()
        with Pool(a.workers) as pool:
            for i, rows in enumerate(pool.imap_unordered(run_scenario, [(s, a.jsplib) for s in todo])):
                w.writerows(rows); f.flush()
                if (i + 1) % 50 == 0:
                    print(f"{i+1}/{len(todo)} scenarios", flush=True)
    print("done", a.out)


if __name__ == "__main__":
    main()
