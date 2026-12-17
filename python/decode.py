"""
decode.py -- Decode stage of the encode-solve-decode pipeline (pairwise
disjunctive-graph encoding, Section 3.5).

Given the `machine_prec/2` atoms returned by the ASP Scheduling Layer
(asp/scheduling_model.lp), this module reconstructs actual operation
start/completion times via longest-path propagation over the combined
job-precedence + machine-precedence graph.

Disruption-adjusted machine availability (Eq. 3) is enforced here, not
inside the ASP program: if a propagated start time falls within a
disrupted machine's unavailability window, the operation's start is
deferred to the end of that window, with the delay propagating forward
through both job- and machine-successors.
"""

import re


def parse_machine_prec(atoms, op_to_machine):
    """
    Parse 'machine_prec(I,K)' atoms into {K: I}, i.e., operation K's
    IMMEDIATE machine-predecessor is I.

    The ASP encoding of Section 3.5.2 emits one machine_prec(I,K) or
    machine_prec(K,I) atom for EVERY pair of operations sharing a
    machine (a full pairwise tournament), not only for immediately
    adjacent pairs. Since any accepted stable model is guaranteed
    acyclic (Section 3.5.2's cycle-freeness constraint), the tournament
    restricted to a single machine's operations is itself acyclic, and
    an acyclic tournament is necessarily a strict total order. This
    function reconstructs that total order via topological sort and
    returns only the IMMEDIATE predecessor of each operation on its
    machine -- the representation compute_completion() expects.
    """
    # Collect all pairwise "I precedes K" edges, grouped by machine.
    edges_by_machine = {}
    for a in atoms:
        m = re.match(r"machine_prec\((\w+),(\w+)\)", a)
        if m:
            i, k = m.group(1), m.group(2)
            mach = op_to_machine[i]
            edges_by_machine.setdefault(mach, []).append((i, k))

    mach_pred = {}
    for mach, edges in edges_by_machine.items():
        ops = sorted({op for e in edges for op in e})
        precedes = {op: set() for op in ops}  # precedes[I] = set of ops I precedes
        for i, k in edges:
            precedes[i].add(k)

        # Topological order: repeatedly pick the operation that precedes
        # every remaining operation not yet placed (i.e., a source node
        # in the remaining tournament -- nothing among 'remaining' must
        # happen before it). O(n^2) is fine at this scale.
        remaining = set(ops)
        order = []
        while remaining:
            head = next(
                op for op in remaining
                if all(other in precedes[op] or other == op for other in remaining)
            )
            order.append(head)
            remaining.remove(head)

        for idx in range(1, len(order)):
            mach_pred[order[idx]] = order[idx - 1]

    return mach_pred


def compute_completion(mach_pred, durations, job_pred, op_to_machine,
                        disrupt_machine=None, disrupt_start=None, disrupt_end=None):
    """
    Compute start/completion times for every operation via longest-path
    propagation over the combined job- and machine-precedence graph,
    optionally deferring operations that would otherwise start during a
    disrupted machine's unavailability window.

    Parameters
    ----------
    mach_pred : dict
        {operation_id: immediate machine-predecessor operation_id},
        as returned by parse_machine_prec().
    durations : dict
        {operation_id: processing_time}.
    job_pred : dict
        {operation_id: immediate job-predecessor operation_id}.
    op_to_machine : dict
        {operation_id: machine_id}.
    disrupt_machine, disrupt_start, disrupt_end : optional
        If given, any operation on `disrupt_machine` whose propagated
        start would overlap [disrupt_start, disrupt_end) is deferred to
        start at disrupt_end instead.

    Returns
    -------
    (completion, start) : (dict, dict)
    """
    completion, start_t = {}, {}
    all_ops = list(durations.keys())

    # Fixed-point iteration: safe and terminating since the combined
    # precedence graph is a DAG (acyclicity is guaranteed upstream by
    # the ASP Scheduling Layer's cycle-freeness constraint).
    for _ in range(len(all_ops) + 2):
        for op in all_ops:
            preds = []
            ready = True
            if op in job_pred:
                if job_pred[op] in completion:
                    preds.append(completion[job_pred[op]])
                else:
                    ready = False
            if op in mach_pred:
                if mach_pred[op] in completion:
                    preds.append(completion[mach_pred[op]])
                else:
                    ready = False
            if not ready:
                continue

            s = max(preds) if preds else 0

            if (disrupt_machine and op_to_machine.get(op) == disrupt_machine
                    and s < disrupt_end and s + durations[op] > disrupt_start):
                s = max(s, disrupt_end)

            c = s + durations[op]
            completion[op] = c
            start_t[op] = s

    return completion, start_t


def has_cycle(mach_pred, job_pred):
    """
    Check whether the combined job-precedence + machine-precedence graph
    implied by `mach_pred` contains a cycle. Mirrors the acyclicity
    condition enforced inside the ASP Scheduling Layer (Section 3.5.2);
    used by the Refinement Stage to verify that a candidate swap remains
    feasible before it is accepted.
    """
    prec = {}
    for k, v in job_pred.items():
        prec.setdefault(v, set()).add(k)
    for k, v in mach_pred.items():
        prec.setdefault(v, set()).add(k)

    WHITE, GRAY, BLACK = 0, 1, 2
    color = {}

    def dfs(u):
        color[u] = GRAY
        for w in prec.get(u, ()):
            c = color.get(w, WHITE)
            if c == GRAY:
                return True
            if c == WHITE and dfs(w):
                return True
        color[u] = BLACK
        return False

    nodes = set(list(job_pred) + list(job_pred.values())
                + list(mach_pred) + list(mach_pred.values()))
    for n in nodes:
        if color.get(n, WHITE) == WHITE and dfs(n):
            return True
    return False
