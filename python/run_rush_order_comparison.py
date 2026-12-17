"""
run_rush_order_comparison.py -- Reproduces Section 5.5b: structural
disruption response to rush-order insertion, at moderate and extreme
severity, comparing naive (append-at-end) versus governed (genuine
Scheduling Model re-invocation) responses, on both FT06 and TA01.

Requires: clingo (pip install clingo --break-system-packages)

Usage:
    cd python
    python3 run_rush_order_comparison.py
"""

import clingo

from decode import parse_machine_prec, compute_completion
from refinement import refine
import ft06_instance as FT06
import ta01_instance as TA01

# Rush-order definitions: (machine, duration) sequences, sized
# proportionally to each instance's own operation-duration range.
FT06_MODERATE_RUSH = {
    "j7": [("m2", 6), ("m5", 4), ("m1", 7), ("m6", 5)],
}
FT06_EXTREME_RUSH = {
    "j7": [("m2", 6), ("m5", 4), ("m1", 7), ("m6", 5)],
    "j8": [("m3", 8), ("m4", 6), ("m6", 9), ("m2", 7), ("m1", 5)],
}
TA01_MODERATE_RUSH = {
    "j16": [("m3", 45), ("m8", 60), ("m12", 35), ("m1", 55), ("m10", 40)],
}
TA01_EXTREME_RUSH = {
    "j16": [("m3", 45), ("m8", 60), ("m12", 35), ("m1", 55), ("m10", 40)],
    "j17": [("m5", 70), ("m2", 50), ("m14", 65), ("m7", 45), ("m9", 80), ("m11", 55)],
}


def build_augmented(base_module, rush_jobs):
    """Return (durations, job_pred, op_to_machine, asp_facts) for the
    given base instance module plus the given rush-order job(s)."""
    durations = dict(base_module.DURATIONS)
    op_to_machine = dict(base_module.OP_TO_MACHINE)
    job_pred = dict(base_module.JOB_PRED)

    facts = []
    for job_id, ops in rush_jobs.items():
        op_ids = []
        for k, (mach, dur) in enumerate(ops):
            op_id = f"{job_id}o{k+1}"
            op_ids.append(op_id)
            durations[op_id] = dur
            op_to_machine[op_id] = mach
            facts.append(f"operation({op_id},{job_id},{mach},{dur}).")
        for i in range(1, len(op_ids)):
            job_pred[op_ids[i]] = op_ids[i - 1]
            facts.append(f"precedes_job({op_ids[i-1]},{op_ids[i]}).")

    return durations, job_pred, op_to_machine, facts


def validate(completion, start, durations, job_pred, op_to_machine):
    if len(completion) != len(durations):
        return False
    by_machine = {}
    for op in durations:
        by_machine.setdefault(op_to_machine[op], []).append(op)
    for _, ops in by_machine.items():
        intervals = sorted([(start[o], completion[o]) for o in ops])
        for i in range(1, len(intervals)):
            if intervals[i][0] < intervals[i - 1][1]:
                return False
    if any(start[op] < completion[pred] for op, pred in job_pred.items()):
        return False
    return True


def get_baseline(base_module, rules_path, instance_path, max_iterations=50):
    ctl = clingo.Control(["-n", "1"])
    ctl.load(rules_path)
    ctl.load(instance_path)
    ctl.ground([("base", [])])
    with ctl.solve(yield_=True) as h:
        for m in h:
            atoms = [str(a) for a in m.symbols(shown=True)]
            break
    mach_pred = parse_machine_prec(atoms, base_module.OP_TO_MACHINE)
    baseline_pred, baseline_makespan, _ = refine(
        mach_pred, base_module.DURATIONS, base_module.JOB_PRED,
        base_module.OP_TO_MACHINE, max_iterations=max_iterations)
    return baseline_pred, baseline_makespan


def naive_response(baseline_pred, base_module, rush_jobs, durations, job_pred, op_to_machine):
    """Append rush-order operations to the end of each required machine's
    existing queue, in job order -- no re-optimisation."""
    naive_pred = dict(baseline_pred)

    by_machine_last = {}
    for op in base_module.DURATIONS:
        mach = base_module.OP_TO_MACHINE[op]
        all_on_mach = [o for o in base_module.DURATIONS if base_module.OP_TO_MACHINE[o] == mach]
        has_succ = set(naive_pred.get(o) for o in all_on_mach if o in naive_pred)
        last = [o for o in all_on_mach if o not in has_succ]
        by_machine_last[mach] = last[0] if last else None

    prev_on_machine = dict(by_machine_last)
    for job_id, ops in rush_jobs.items():
        for k in range(len(ops)):
            op = f"{job_id}o{k+1}"
            mach = op_to_machine[op]
            if prev_on_machine.get(mach) is not None:
                naive_pred[op] = prev_on_machine[mach]
            prev_on_machine[mach] = op

    completion, start = compute_completion(naive_pred, durations, job_pred, op_to_machine)
    return completion, start


def governed_response(rules_path, instance_facts_path, durations, job_pred, op_to_machine,
                       n_candidates=3, max_iterations=150):
    """Genuinely re-invoke the Scheduling Model over the augmented instance,
    obtain several candidates, refine each, and return the best."""
    ctl = clingo.Control(["-n", str(n_candidates)])
    ctl.load(rules_path)
    ctl.load(instance_facts_path)
    ctl.ground([("base", [])])
    candidates = []
    with ctl.solve(yield_=True) as h:
        for m in h:
            candidates.append([str(a) for a in m.symbols(shown=True)])

    best = None
    for atoms in candidates:
        cand_pred = parse_machine_prec(atoms, op_to_machine)
        refined_pred, refined_ms, _ = refine(
            cand_pred, durations, job_pred, op_to_machine, max_iterations=max_iterations)
        rc, rs = compute_completion(refined_pred, durations, job_pred, op_to_machine)
        if validate(rc, rs, durations, job_pred, op_to_machine):
            if best is None or refined_ms < best[0]:
                best = (refined_ms, rc, rs)
    return best


def refine_from_naive_response(naive_pred, durations, job_pred, op_to_machine, max_iterations=250):
    """Strategy 2: apply the Refinement Stage directly to the naive
    (append-at-end) ordering, WITHOUT re-invoking the Scheduling Model --
    the rush-order analogue of the strategy that worked for timing
    disruptions in Section 5.5a / run_experiments.py."""
    return refine(naive_pred, durations, job_pred, op_to_machine, max_iterations=max_iterations)


def run_scenario(instance_label, scenario_label, base_module, rush_jobs,
                  baseline_pred, rules_path, augmented_instance_path,
                  n_candidates=3, max_iterations=150):
    durations, job_pred, op_to_machine, _ = build_augmented(base_module, rush_jobs)

    # Strategy 1: naive (append, no refinement)
    naive_c, naive_s = naive_response(baseline_pred, base_module, rush_jobs, durations, job_pred, op_to_machine)
    naive_valid = validate(naive_c, naive_s, durations, job_pred, op_to_machine)
    naive_makespan = max(naive_c.values())

    # Reconstruct the naive PREDECESSOR MAP (not just its decoded timing) as
    # the seed for strategy 2.
    naive_pred = dict(baseline_pred)
    by_machine_last = {}
    for op in base_module.DURATIONS:
        mach = base_module.OP_TO_MACHINE[op]
        all_on_mach = [o for o in base_module.DURATIONS if base_module.OP_TO_MACHINE[o] == mach]
        has_succ = set(naive_pred.get(o) for o in all_on_mach if o in naive_pred)
        last = [o for o in all_on_mach if o not in has_succ]
        by_machine_last[mach] = last[0] if last else None
    prev_on_machine = dict(by_machine_last)
    for job_id, ops in rush_jobs.items():
        for k in range(len(ops)):
            op = f"{job_id}o{k+1}"
            mach = op_to_machine[op]
            if prev_on_machine.get(mach) is not None:
                naive_pred[op] = prev_on_machine[mach]
            prev_on_machine[mach] = op

    # Strategy 2: refine directly from the naive ordering, no A3 re-invocation
    rfn_pred, rfn_makespan, rfn_iters = refine_from_naive_response(
        naive_pred, durations, job_pred, op_to_machine, max_iterations=max_iterations)
    rfn_c, rfn_s = compute_completion(rfn_pred, durations, job_pred, op_to_machine)
    rfn_valid = validate(rfn_c, rfn_s, durations, job_pred, op_to_machine)

    # Strategy 3: governed (fresh A3 candidates, discard naive ordering entirely)
    governed_makespan, gc, gs = governed_response(
        rules_path, augmented_instance_path, durations, job_pred, op_to_machine,
        n_candidates=n_candidates, max_iterations=max_iterations)
    governed_valid = validate(gc, gs, durations, job_pred, op_to_machine)

    added_ops = sum(len(v) for v in rush_jobs.values())
    added_time = sum(d for ops in rush_jobs.values() for _, d in ops)

    print(f"{instance_label} -- {scenario_label}: {added_ops} new ops, {added_time} time units added")
    print(f"  1. Naive:              {naive_makespan:5d}  (valid={naive_valid})")
    print(f"  2. Refine-from-naive:  {rfn_makespan:5d}  ({rfn_iters} iters, valid={rfn_valid})")
    print(f"  3. Governed (A3 re-invoked): {governed_makespan:5d}  (valid={governed_valid})")
    print()


def lower_bounds(base_module, rush_jobs):
    """Two elementary lower bounds on any feasible schedule's makespan:
    the total processing time of the most heavily loaded job (its own
    operations are sequential), and of the most heavily loaded machine
    (processes one operation at a time)."""
    durations, job_pred, op_to_machine, _ = build_augmented(base_module, rush_jobs)
    jobs = {}
    for op in durations:
        jobs.setdefault(op.split("o")[0], []).append(op)
    lb_job = max(sum(durations[op] for op in ops) for ops in jobs.values())
    machines = {}
    for op in durations:
        machines.setdefault(op_to_machine[op], []).append(op)
    lb_machine = max(sum(durations[op] for op in ops) for ops in machines.values())
    return max(lb_job, lb_machine)


def write_augmented_instance_file(base_lp_path, rush_jobs, out_path):
    with open(base_lp_path) as f:
        original = f.read()
    facts = []
    for job_id, ops in rush_jobs.items():
        op_ids = []
        for k, (mach, dur) in enumerate(ops):
            op_id = f"{job_id}o{k+1}"
            op_ids.append(op_id)
            facts.append(f"operation({op_id},{job_id},{mach},{dur}).")
        for i in range(1, len(op_ids)):
            facts.append(f"precedes_job({op_ids[i-1]},{op_ids[i]}).")
    job_decls = "job(" + "). job(".join(rush_jobs.keys()) + ")."
    with open(out_path, "w") as f:
        f.write(original + "\n% Rush order additions\n" + job_decls + "\n" + "\n".join(facts) + "\n")


def main():
    print("=" * 70)
    print("Section 5.5b: Structural Disruption Response (Rush Order Insertion)")
    print("=" * 70)
    print()

    # ---- FT06 ----
    ft06_baseline_pred, ft06_baseline_ms = get_baseline(
        FT06, "../asp/scheduling_model.lp", "../data/instance_ft06.lp", max_iterations=50)
    print(f"FT06 baseline makespan: {ft06_baseline_ms}\n")

    write_augmented_instance_file("../data/instance_ft06.lp", FT06_MODERATE_RUSH,
                                   "../data/instance_ft06_plus_rush.lp")
    write_augmented_instance_file("../data/instance_ft06.lp", FT06_EXTREME_RUSH,
                                   "../data/instance_ft06_plus_rush_extreme.lp")

    run_scenario("FT06", "Moderate rush order (j7)", FT06, FT06_MODERATE_RUSH,
                 ft06_baseline_pred, "../asp/scheduling_model.lp",
                 "../data/instance_ft06_plus_rush.lp", n_candidates=5, max_iterations=80)
    run_scenario("FT06", "Extreme rush order (j7+j8)", FT06, FT06_EXTREME_RUSH,
                 ft06_baseline_pred, "../asp/scheduling_model.lp",
                 "../data/instance_ft06_plus_rush_extreme.lp", n_candidates=5, max_iterations=80)

    # ---- TA01 (slower -- larger instance) ----
    print("Solving TA01 baseline (larger instance, this takes ~30s)...")
    ta01_baseline_pred, ta01_baseline_ms = get_baseline(
        TA01, "../asp/scheduling_model.lp", "../data/instance_ta01.lp", max_iterations=150)
    print(f"TA01 baseline makespan: {ta01_baseline_ms}\n")

    write_augmented_instance_file("../data/instance_ta01.lp", TA01_MODERATE_RUSH,
                                   "../data/instance_ta01_plus_rush.lp")
    write_augmented_instance_file("../data/instance_ta01.lp", TA01_EXTREME_RUSH,
                                   "../data/instance_ta01_plus_rush_extreme.lp")

    print("Running TA01 moderate scenario (this takes ~1-2 minutes)...")
    run_scenario("TA01", "Moderate rush order", TA01, TA01_MODERATE_RUSH,
                 ta01_baseline_pred, "../asp/scheduling_model.lp",
                 "../data/instance_ta01_plus_rush.lp", n_candidates=3, max_iterations=150)

    print("Running TA01 extreme scenario (this takes ~1-2 minutes)...")
    run_scenario("TA01", "Extreme rush order", TA01, TA01_EXTREME_RUSH,
                 ta01_baseline_pred, "../asp/scheduling_model.lp",
                 "../data/instance_ta01_plus_rush_extreme.lp", n_candidates=3, max_iterations=150)


if __name__ == "__main__":
    main()

