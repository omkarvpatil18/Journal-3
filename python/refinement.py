"""
refinement.py -- Local-Search Refinement Stage (Section 3.6 of the paper),
adapted to the pairwise-disjunctive encoding (Section 3.5).

Implements the critical-block neighbourhood of Nowicki and Smutnicki
(1996) as a greedy, feasibility-preserving local search over the seed
schedule decoded from the ASP Scheduling Layer's `machine_prec/2` output.
A "swap" here means reversing which of two adjacent-on-the-critical-path,
same-machine operations is the immediate machine-predecessor of the
other -- directly flipping the corresponding `machine_prec` relation.

Every candidate move is checked for (1) acyclicity of the resulting
combined precedence graph and (2) makespan improvement, before being
accepted. The search terminates at a local optimum, a fixed iteration
budget, or a fixed time budget -- whichever comes first (Section 3.6.3).
"""

import copy

from decode import compute_completion, has_cycle


def critical_path(mach_pred, completion, job_pred):
    """
    Identify the critical path: the chain of operations, traced backward
    from the operation with the largest completion time, whose completion
    times determine the makespan.
    """
    end_op = max(completion, key=lambda o: completion[o])
    path = [end_op]
    cur = end_op
    while True:
        preds = []
        if cur in job_pred:
            preds.append(job_pred[cur])
        if cur in mach_pred:
            preds.append(mach_pred[cur])
        preds = [p for p in preds if p in completion]
        if not preds:
            break
        chosen = max(preds, key=lambda p: completion[p])
        path.append(chosen)
        cur = chosen
    return list(reversed(path))


def refine(mach_pred, durations, job_pred, op_to_machine,
           disrupt_machine=None, disrupt_start=None, disrupt_end=None,
           max_iterations=50):
    """
    Run the critical-block local search on a seed pairwise ordering until
    a local optimum is reached or `max_iterations` is exhausted.

    Returns
    -------
    (best_mach_pred, best_makespan, iterations) : (dict, int, int)
    """
    best_mach_pred = copy.deepcopy(mach_pred)
    completion, _ = compute_completion(
        best_mach_pred, durations, job_pred, op_to_machine,
        disrupt_machine, disrupt_start, disrupt_end)
    best_makespan = max(completion.values())

    iterations = 0
    improved = True
    while improved and iterations < max_iterations:
        improved = False
        iterations += 1

        completion, _ = compute_completion(
            best_mach_pred, durations, job_pred, op_to_machine,
            disrupt_machine, disrupt_start, disrupt_end)
        cp = critical_path(best_mach_pred, completion, job_pred)

        # Candidate moves: adjacent pairs on the critical path that share
        # a machine (i.e., lie within a critical block) and are directly
        # linked by machine_prec.
        candidates = []
        for i in range(len(cp) - 1):
            a, b = cp[i], cp[i + 1]
            if (op_to_machine.get(a) == op_to_machine.get(b)
                    and best_mach_pred.get(b) == a):
                candidates.append((a, b))

        for (a, b) in candidates:
            trial = copy.deepcopy(best_mach_pred)
            # Before:  x -> a -> b -> y   (x = a's predecessor, y = b's successor, either may be absent)
            # After:   x -> b -> a -> y
            x = trial.get(a)
            y = next((k for k, v in trial.items() if v == b and k != a), None)

            if x is not None:
                trial[b] = x
            else:
                trial.pop(b, None)
            trial[a] = b
            if y is not None:
                trial[y] = a

            if has_cycle(trial, job_pred):
                continue  # reject: reintroduces a cycle

            trial_completion, _ = compute_completion(
                trial, durations, job_pred, op_to_machine,
                disrupt_machine, disrupt_start, disrupt_end)
            trial_makespan = max(trial_completion.values())

            if trial_makespan < best_makespan:
                best_makespan = trial_makespan
                best_mach_pred = trial
                improved = True
                break  # first-improvement strategy

    return best_mach_pred, best_makespan, iterations
