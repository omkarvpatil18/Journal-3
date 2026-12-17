"""
run_experiments.py -- Reproduces the Section 5 computational experiments:
structural validation, grounding/solving performance, refinement quality,
a fixed-seed disruption battery, and governance decision correctness.

Requires: clingo (pip install clingo --break-system-packages)

Usage:
    cd python
    python3 run_experiments.py
"""

import random
import time

import clingo

from decode import parse_machine_prec, compute_completion
from refinement import refine

import ft06_instance as FT06
import ft10_instance as FT10
import ta01_instance as TA01

RANDOM_SEED = 42


def solve(rules_path, instance_path, n_models=1):
    ctl = clingo.Control(["-n", str(n_models)])
    ctl.load(rules_path)
    ctl.load(instance_path)
    ctl.ground([("base", [])])
    models = []
    with ctl.solve(yield_=True) as handle:
        for m in handle:
            models.append([str(a) for a in m.symbols(shown=True)])
    return models


def validate(completion, start, durations, op_to_machine, job_pred):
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


def section_5_2_5_4(name, rules_path, instance_path, durations, job_pred, op_to_machine, known_optimum,
                     max_refine_iterations=100):
    print(f"\n--- {name}: structural validation, grounding/solving performance, refinement quality ---")
    t0 = time.time()
    ctl = clingo.Control(["-n", "1"])
    ctl.load(rules_path)
    ctl.load(instance_path)
    ctl.ground([("base", [])])
    ground_time = time.time() - t0

    t0 = time.time()
    with ctl.solve(yield_=True) as h:
        for m in h:
            atoms = [str(a) for a in m.symbols(shown=True)]
            break
    solve_time = time.time() - t0

    mach_pred = parse_machine_prec(atoms, op_to_machine)
    completion, start = compute_completion(mach_pred, durations, job_pred, op_to_machine)
    seed_makespan = max(completion.values())
    seed_valid = validate(completion, start, durations, op_to_machine, job_pred)

    t0 = time.time()
    refined_pred, refined_makespan, iters = refine(
        mach_pred, durations, job_pred, op_to_machine, max_iterations=max_refine_iterations)
    refine_time = time.time() - t0
    rc, rs = compute_completion(refined_pred, durations, job_pred, op_to_machine)
    refined_valid = validate(rc, rs, durations, op_to_machine, job_pred)

    print(f"  Operations: {len(durations)}")
    print(f"  Grounding time: {ground_time:.4f}s | Solving time: {solve_time:.4f}s")
    print(f"  Seed makespan: {seed_makespan} (valid={seed_valid})")
    print(f"  Refined makespan: {refined_makespan} (valid={refined_valid}), "
          f"{iters} iterations, {refine_time:.4f}s")
    print(f"  Reduction: {100*(seed_makespan-refined_makespan)/seed_makespan:.1f}%")
    print(f"  Known optimum (reference only): {known_optimum}")

    return refined_pred


def section_5_5_disruption_battery(baseline_pred, durations, job_pred, op_to_machine,
                                    rules_path, instance_path, n_scenarios, window_lengths,
                                    max_window_start_margin=15):
    print(f"\n--- Disruption battery (fixed seed={RANDOM_SEED}, {n_scenarios} scenarios) ---")
    random.seed(RANDOM_SEED)

    by_machine = {}
    for op in durations:
        by_machine.setdefault(op_to_machine[op], []).append(op)
    machines = list(by_machine.keys())

    baseline_completion, _ = compute_completion(baseline_pred, durations, job_pred, op_to_machine)
    baseline_makespan = max(baseline_completion.values())

    scenarios = []
    for _ in range(n_scenarios):
        mach = random.choice(machines)
        ws = random.randint(0, max(1, baseline_makespan - max_window_start_margin))
        wl = random.choice(window_lengths)
        scenarios.append((mach, ws, ws + wl))

    results = []
    for (mach, ws, we) in scenarios:
        naive_c, naive_s = compute_completion(
            baseline_pred, durations, job_pred, op_to_machine, mach, ws, we)
        if not validate(naive_c, naive_s, durations, op_to_machine, job_pred):
            print(f"  {mach} [{ws},{we}]: naive response invalid, skipped")
            continue
        naive_ms = max(naive_c.values())

        governed_pred, governed_ms, iters = refine(
            baseline_pred, durations, job_pred, op_to_machine, mach, ws, we)
        gc, gs = compute_completion(governed_pred, durations, job_pred, op_to_machine, mach, ws, we)
        governed_valid = validate(gc, gs, durations, op_to_machine, job_pred)

        imp = naive_ms - governed_ms
        pct = 100 * imp / naive_ms if naive_ms else 0
        results.append((mach, ws, we, naive_ms, governed_ms, imp, pct))
        print(f"  {mach} [{ws:4d},{we:4d}]: naive={naive_ms:5d}  governed={governed_ms:5d}  "
              f"imp={imp:+5d} ({pct:+.1f}%)  valid={governed_valid}")

    better = sum(1 for r in results if r[5] > 0)
    tied = sum(1 for r in results if r[5] == 0)
    worse = sum(1 for r in results if r[5] < 0)
    avg_pct = sum(r[6] for r in results) / len(results) if results else 0
    print(f"\n  Better: {better}, Tied: {tied}, Worse: {worse}")
    print(f"  Average improvement: {avg_pct:.1f}%")
    print(f"  Governed never worse than naive: {worse == 0}")


def section_5_6_governance_correctness(threshold_interpretation=8, threshold_execution_governance=12):
    print(f"\n--- Governance decision correctness "
          f"(threshold_interpretation={threshold_interpretation}, "
          f"threshold_execution_governance={threshold_execution_governance}) ---")
    print(f"{'Severity':<10}{'violates_avail':<16}{'Interpretation':<18}{'Execution-Gov':<18}")

    for severity in [0, 4, 8, 10, 12, 15, 20]:
        for violates in [False, True]:
            facts = f"""
event(e1).
stage(e1,interpretation). stage(e1,execution_governance).
severity(e1,{severity}).
threshold(interpretation,{threshold_interpretation}).
threshold(execution_governance,{threshold_execution_governance}).
{'violates_availability(e1).' if violates else ''}
"""
            ctl = clingo.Control(["-n", "1"])
            ctl.add("base", [], facts)
            ctl.load("../asp/governance_rules.lp")
            ctl.ground([("base", [])])
            decisions = {}
            with ctl.solve(yield_=True) as h:
                for m in h:
                    for a in m.symbols(shown=True):
                        decisions[str(a.arguments[1])] = str(a.arguments[2])
                    break
            print(f"{severity:<10}{str(violates):<16}{decisions.get('interpretation','?'):<18}"
                  f"{decisions.get('execution_governance','?'):<18}")


def main():
    ft06_refined = section_5_2_5_4(
        "FT06", "../asp/scheduling_model.lp", "../data/instance_ft06.lp",
        FT06.DURATIONS, FT06.JOB_PRED, FT06.OP_TO_MACHINE, FT06.KNOWN_OPTIMAL_MAKESPAN)

    section_5_2_5_4(
        "FT10", "../asp/scheduling_model.lp", "../data/instance_ft10.lp",
        FT10.DURATIONS, FT10.JOB_PRED, FT10.OP_TO_MACHINE, FT10.KNOWN_OPTIMAL_MAKESPAN,
        max_refine_iterations=100)

    section_5_2_5_4(
        "TA01", "../asp/scheduling_model.lp", "../data/instance_ta01.lp",
        TA01.DURATIONS, TA01.JOB_PRED, TA01.OP_TO_MACHINE, TA01.KNOWN_OPTIMAL_MAKESPAN,
        max_refine_iterations=150)

    section_5_5_disruption_battery(
        ft06_refined, FT06.DURATIONS, FT06.JOB_PRED, FT06.OP_TO_MACHINE,
        "../asp/scheduling_model.lp", "../data/instance_ft06.lp",
        n_scenarios=10, window_lengths=[5, 10, 15, 20])

    section_5_6_governance_correctness()


if __name__ == "__main__":
    main()
