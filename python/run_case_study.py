"""
run_case_study.py -- Reproduces the Section 4 illustrative case study
end to end: baseline solve + refine, disruption injection, naive-response
comparison, and governed re-planning via Refinement Stage applied
directly to the disruption-adjusted existing schedule.

Requires: clingo (pip install clingo --break-system-packages)

Usage:
    cd python
    python3 run_case_study.py
"""

import clingo

from decode import parse_machine_prec, compute_completion
from refinement import refine
from ft06_instance import DURATIONS, JOB_PRED, OP_TO_MACHINE, KNOWN_OPTIMAL_MAKESPAN

ASP_RULES = "../asp/scheduling_model.lp"
ASP_INSTANCE = "../data/instance_ft06.lp"

# Disruption scenario used in Section 4: machine m5 unavailable [11, 31].
DISRUPT_MACHINE = "m5"
DISRUPT_START = 11
DISRUPT_END = 31

# Illustrative severity-scoring and governance-threshold policy values
# (Section 3.4.1); these are policy choices, not derived from the
# benchmark instance, and are documented as such.
SEVERITY = 5 + 3 + 2  # event_type_weight(breakdown) + machine_criticality(m5) + due_proximity
THRESHOLD_INTERPRETATION = 8
THRESHOLD_EXECUTION_GOVERNANCE = 12


def solve(n_models=1):
    """Invoke the ASP Scheduling Layer, returning up to n_models feasible
    (machine_prec/2) stable models."""
    ctl = clingo.Control(["-n", str(n_models)])
    ctl.load(ASP_RULES)
    ctl.load(ASP_INSTANCE)
    ctl.ground([("base", [])])
    models = []
    with ctl.solve(yield_=True) as handle:
        for m in handle:
            models.append([str(a) for a in m.symbols(shown=True)])
    return models


def validate(completion, start, n_expected=36):
    """Check: all operations resolved, no same-machine overlaps, no
    job-precedence violations."""
    if len(completion) != n_expected:
        return False
    by_machine = {}
    for op in DURATIONS:
        by_machine.setdefault(OP_TO_MACHINE[op], []).append(op)
    for _, ops in by_machine.items():
        intervals = sorted([(start[o], completion[o]) for o in ops])
        for i in range(1, len(intervals)):
            if intervals[i][0] < intervals[i - 1][1]:
                return False
    if any(start[op] < completion[pred] for op, pred in JOB_PRED.items()):
        return False
    return True


def print_schedule(label, completion, start):
    print(f"\n{label} (makespan={max(completion.values())}):")
    for op in sorted(completion, key=lambda o: start[o]):
        print(f"  {op:6s} {OP_TO_MACHINE[op]}  start={start[op]:3d}  completion={completion[op]:3d}")


def main():
    print("=" * 70)
    print("STEP 1: Scheduling Model (A3) -- initial feasible schedule")
    print("=" * 70)
    models = solve(n_models=1)
    mach_pred = parse_machine_prec(models[0], OP_TO_MACHINE)
    completion, start = compute_completion(mach_pred, DURATIONS, JOB_PRED, OP_TO_MACHINE)
    seed_makespan = max(completion.values())
    print(f"First feasible stable model: makespan = {seed_makespan}, valid={validate(completion, start)}")

    print("\n" + "=" * 70)
    print("STEP 2: Refinement Stage (A4) -- pre-disruption baseline")
    print("=" * 70)
    baseline_pred, baseline_makespan, iters = refine(mach_pred, DURATIONS, JOB_PRED, OP_TO_MACHINE)
    baseline_completion, baseline_start = compute_completion(baseline_pred, DURATIONS, JOB_PRED, OP_TO_MACHINE)
    print(f"Refined makespan: {baseline_makespan} ({iters} iterations), "
          f"valid={validate(baseline_completion, baseline_start)}")
    print(f"Known FT06 optimum (reference only): {KNOWN_OPTIMAL_MAKESPAN}")
    print_schedule("Baseline schedule", baseline_completion, baseline_start)

    print("\n" + "=" * 70)
    print(f"STEP 3: Disruption event -- {DISRUPT_MACHINE} unavailable "
          f"[{DISRUPT_START},{DISRUPT_END}]")
    print("=" * 70)
    print(f"severity(e1) = {SEVERITY}")
    print(f"threshold(interpretation) = {THRESHOLD_INTERPRETATION} "
          f"-> replan={'YES' if SEVERITY >= THRESHOLD_INTERPRETATION else 'NO'}")

    print("\n--- Naive response (same ordering, unrefined, disruption absorbed passively) ---")
    naive_completion, naive_start = compute_completion(
        baseline_pred, DURATIONS, JOB_PRED, OP_TO_MACHINE, DISRUPT_MACHINE, DISRUPT_START, DISRUPT_END)
    naive_makespan = max(naive_completion.values())
    print(f"Naive makespan: {naive_makespan}, valid={validate(naive_completion, naive_start)}")

    print("\n" + "=" * 70)
    print("STEP 4: Governed re-planning -- Refinement Stage applied to the")
    print("disruption-adjusted EXISTING schedule (not a fresh A3 solve)")
    print("=" * 70)
    governed_pred, governed_makespan, governed_iters = refine(
        baseline_pred, DURATIONS, JOB_PRED, OP_TO_MACHINE, DISRUPT_MACHINE, DISRUPT_START, DISRUPT_END)
    governed_completion, governed_start = compute_completion(
        governed_pred, DURATIONS, JOB_PRED, OP_TO_MACHINE, DISRUPT_MACHINE, DISRUPT_START, DISRUPT_END)
    print(f"Governed makespan: {governed_makespan} ({governed_iters} iterations), "
          f"valid={validate(governed_completion, governed_start)}")
    print_schedule("Governed (re-planned) schedule", governed_completion, governed_start)

    print("\n" + "=" * 70)
    print("STEP 5: Execution-governance decision (A5)")
    print("=" * 70)
    autonomous = SEVERITY < THRESHOLD_EXECUTION_GOVERNANCE
    print(f"threshold(execution_governance) = {THRESHOLD_EXECUTION_GOVERNANCE} "
          f"-> {'autonomous execution' if autonomous else 'human approval required'}")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"  Scheduling Model, initial feasible schedule:  {seed_makespan}")
    print(f"  Pre-disruption baseline (refined):             {baseline_makespan}")
    print(f"  Naive response (no re-planning):                {naive_makespan}")
    print(f"  Governed response (re-planned):                 {governed_makespan}")
    print(f"  Improvement over naive:                         "
          f"{naive_makespan - governed_makespan} "
          f"({100*(naive_makespan-governed_makespan)/naive_makespan:.1f}%)")
    print(f"  FT06 known optimum (reference only):            {KNOWN_OPTIMAL_MAKESPAN}")


if __name__ == "__main__":
    main()
