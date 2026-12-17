"""
engine.py -- fast decode + refinement for the revised experiments.

Same semantics as decode.py / refinement.py (it reproduces every published
number exactly), but
  * completion times are computed in ONE pass in topological order (Kahn),
    instead of |O|+2 fixed-point sweeps, so one evaluation is O(|O|);
  * a cycle is detected by the same pass (topological order incomplete);
  * disruptions are general, so every event type can be expressed:
      - windows[m]  : list of (start, end) unavailability windows on machine m
      - release[op] : earliest start of op (material shortage, rush-order
                      arrival time, or "not before now" for mid-execution
                      rescheduling)
      - dur[op]     : processing times (a delay simply edits dur)
      - fixed[op]   : start time of an operation that has already started or
                      finished at the rescheduling moment (frozen, no preemption)
"""

from collections import defaultdict


class Instance:
    def __init__(self, durations, job_pred, op_to_machine):
        self.ops = list(durations)                    # fixed op order = dict order
        self.dur = dict(durations)
        self.job_pred = dict(job_pred)
        self.mach = dict(op_to_machine)
        self.job_succ = {v: k for k, v in job_pred.items()}

    @classmethod
    def from_module(cls, mod):
        return cls(mod.DURATIONS, mod.JOB_PRED, mod.OP_TO_MACHINE)


def _shift_out_of_windows(s, p, wins):
    """Earliest start >= s such that [s, s+p) overlaps no window (same test
    as decode.py: overlap iff s < end and s+p > start)."""
    moved = True
    while moved:
        moved = False
        for (a, b) in wins:
            if s < b and s + p > a:
                s = b
                moved = True
    return s


def evaluate(inst, mach_pred, windows=None, release=None, dur=None, fixed=None):
    """Return (start, completion) dicts, or None if the graph has a cycle."""
    dur = dur or inst.dur
    windows = windows or {}
    release = release or {}
    fixed = fixed or {}
    succ = defaultdict(list)
    indeg = {}
    for op in inst.ops:
        d = 0
        jp = inst.job_pred.get(op)
        if jp is not None:
            succ[jp].append(op); d += 1
        mp = mach_pred.get(op)
        if mp is not None:
            succ[mp].append(op); d += 1
        indeg[op] = d
    stack = [op for op in inst.ops if indeg[op] == 0]
    start, comp = {}, {}
    n = 0
    while stack:
        op = stack.pop()
        n += 1
        if op in fixed:
            s = fixed[op]
        else:
            s = release.get(op, 0)
            jp = inst.job_pred.get(op)
            if jp is not None and comp[jp] > s:
                s = comp[jp]
            mp = mach_pred.get(op)
            if mp is not None and comp[mp] > s:
                s = comp[mp]
            w = windows.get(inst.mach[op])
            if w:
                s = _shift_out_of_windows(s, dur[op], w)
        start[op] = s
        comp[op] = s + dur[op]
        for x in succ[op]:
            indeg[x] -= 1
            if indeg[x] == 0:
                stack.append(x)
    if n != len(inst.ops):
        return None
    return start, comp


def makespan(inst, mach_pred, **kw):
    r = evaluate(inst, mach_pred, **kw)
    return None if r is None else max(r[1].values())


def critical_path(inst, mach_pred, comp):
    """Identical tie-breaking to refinement.critical_path (job-predecessor
    first, then machine-predecessor; max() keeps the first maximum)."""
    end_op = max(comp, key=lambda o: comp[o])
    path = [end_op]
    cur = end_op
    while True:
        preds = []
        if cur in inst.job_pred:
            preds.append(inst.job_pred[cur])
        if cur in mach_pred:
            preds.append(mach_pred[cur])
        if not preds:
            break
        cur = max(preds, key=lambda p: comp[p])
        path.append(cur)
    return list(reversed(path))


def swap_adjacent(mach_pred, a, b):
    """x -> a -> b -> y  becomes  x -> b -> a -> y (machine order only)."""
    trial = dict(mach_pred)
    x = trial.get(a)
    y = next((k for k, v in trial.items() if v == b and k != a), None)
    if x is not None:
        trial[b] = x
    else:
        trial.pop(b, None)
    trial[a] = b
    if y is not None:
        trial[y] = a
    return trial


def refine_greedy(inst, mach_pred, max_iterations=50, frozen=(), **kw):
    """Exact re-implementation of refinement.refine (N1 neighbourhood:
    every adjacent same-machine pair on the critical path; first
    improvement), plus `frozen` ops that may not be moved.
    Returns (mach_pred, makespan, iterations, evaluations)."""
    frozen = set(frozen)
    best = dict(mach_pred)
    _, comp = evaluate(inst, best, **kw)
    best_ms = max(comp.values())
    it, evals, improved = 0, 1, True
    while improved and it < max_iterations:
        improved = False
        it += 1
        _, comp = evaluate(inst, best, **kw)
        cp = critical_path(inst, best, comp)
        for i in range(len(cp) - 1):
            a, b = cp[i], cp[i + 1]
            if inst.mach[a] != inst.mach[b] or best.get(b) != a:
                continue
            if a in frozen or b in frozen:
                continue
            trial = swap_adjacent(best, a, b)
            r = evaluate(inst, trial, **kw); evals += 1
            if r is None:
                continue
            ms = max(r[1].values())
            if ms < best_ms:
                best, best_ms, improved = trial, ms, True
                break
    return best, best_ms, it, evals


# ---------------------------------------------------------------------------
# Budgeted search used in the revised experiments (R2.11): every method gets
# the same cap on schedule evaluations, so comparisons are budget-matched.
# ---------------------------------------------------------------------------

class Budget:
    def __init__(self, max_evals):
        self.max_evals = max_evals
        self.used = 0

    def left(self):
        return self.used < self.max_evals

    def eval(self, inst, mp, **kw):
        self.used += 1
        return evaluate(inst, mp, **kw)


def descend(inst, mach_pred, budget, frozen=(), **kw):
    """N1 first-improvement descent (same move rule as refine_greedy), run
    until a local optimum or until the shared budget is spent."""
    frozen = set(frozen)
    best = dict(mach_pred)
    r = budget.eval(inst, best, **kw)
    best_ms = max(r[1].values())
    comp = r[1]
    improved = True
    while improved and budget.left():
        improved = False
        cp = critical_path(inst, best, comp)
        for i in range(len(cp) - 1):
            a, b = cp[i], cp[i + 1]
            if inst.mach[a] != inst.mach[b] or best.get(b) != a or a in frozen or b in frozen:
                continue
            if not budget.left():
                break
            trial = swap_adjacent(best, a, b)
            r = budget.eval(inst, trial, **kw)
            if r is None:
                continue
            ms = max(r[1].values())
            if ms < best_ms:
                best, best_ms, comp, improved = trial, ms, r[1], True
                break
    return best, best_ms


def machine_sequences(inst, mach_pred):
    """{machine: [ops in processing order]} from the predecessor map."""
    succ = {v: k for k, v in mach_pred.items()}
    seqs = {}
    for op in inst.ops:
        if op not in mach_pred:                     # first op on its machine
            seq, cur = [op], op
            while cur in succ:
                cur = succ[cur]; seq.append(cur)
            seqs[inst.mach[op]] = seq
    return seqs


def pred_from_sequences(seqs):
    mp = {}
    for seq in seqs.values():
        for i in range(1, len(seq)):
            mp[seq[i]] = seq[i - 1]
    return mp


def shake(inst, mach_pred, k, rng, frozen=()):
    """k random adjacent swaps of movable operations on random machines."""
    frozen = set(frozen)
    seqs = machine_sequences(inst, mach_pred)
    pairs = [(m, i) for m, s in seqs.items() for i in range(len(s) - 1)
             if s[i] not in frozen and s[i + 1] not in frozen]
    if not pairs:
        return dict(mach_pred)
    for _ in range(k):
        m, i = pairs[rng.randrange(len(pairs))]
        s = seqs[m]; s[i], s[i + 1] = s[i + 1], s[i]
    return pred_from_sequences(seqs)


def vns(inst, mach_pred, budget, rng, k_max=4, frozen=(), **kw):
    """Basic variable neighbourhood search: shake with k = 1..k_max random
    adjacent swaps, descend with N1, accept only strict improvements
    (so the result is never worse than the starting schedule)."""
    best, best_ms = descend(inst, mach_pred, budget, frozen=frozen, **kw)
    k = 1
    while budget.left():
        cand = shake(inst, best, k, rng, frozen=frozen)
        if budget.eval(inst, cand, **kw) is None:    # shaking created a cycle
            k = k + 1 if k < k_max else 1
            continue
        if not budget.left():
            break
        cand, ms = descend(inst, cand, budget, frozen=frozen, **kw)
        if ms < best_ms:
            best, best_ms, k = cand, ms, 1
        else:
            k = k + 1 if k < k_max else 1
    return best, best_ms
