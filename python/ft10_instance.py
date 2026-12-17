"""
ft10_instance.py -- FT10 benchmark instance data (Fisher & Thompson, 1963),
mirroring data/instance_ft10.lp. Source: OR-Library, cross-verified
against JSPLIB, a Colorado State University course repository, and
multiple published results tables. Known optimal makespan: 930.
"""

_RAW_JOBS = [
    [(0, 29), (1, 78), (2, 9), (3, 36), (4, 49), (5, 11), (6, 62), (7, 56), (8, 44), (9, 21)],
    [(0, 43), (2, 90), (4, 75), (9, 11), (3, 69), (1, 28), (6, 46), (5, 46), (7, 72), (8, 30)],
    [(1, 91), (0, 85), (3, 39), (2, 74), (8, 90), (5, 10), (7, 12), (6, 89), (9, 45), (4, 33)],
    [(1, 81), (2, 95), (0, 71), (4, 99), (6, 9), (8, 52), (7, 85), (3, 98), (9, 22), (5, 43)],
    [(2, 14), (0, 6), (1, 22), (5, 61), (3, 26), (4, 69), (8, 21), (7, 49), (9, 72), (6, 53)],
    [(2, 84), (1, 2), (5, 52), (3, 95), (8, 48), (9, 72), (0, 47), (6, 65), (4, 6), (7, 25)],
    [(1, 46), (0, 37), (3, 61), (2, 13), (6, 32), (5, 21), (9, 32), (8, 89), (7, 30), (4, 55)],
    [(2, 31), (0, 86), (1, 46), (5, 74), (3, 32), (6, 88), (9, 19), (8, 48), (7, 36), (4, 79)],
    [(0, 76), (1, 69), (3, 76), (5, 51), (2, 85), (9, 11), (6, 40), (7, 89), (4, 26), (8, 74)],
    [(1, 85), (0, 13), (2, 61), (6, 7), (8, 64), (9, 76), (5, 47), (3, 52), (4, 90), (7, 45)],
]

JOBS, DURATIONS, OP_TO_MACHINE = {}, {}, {}
for _j, _ops in enumerate(_RAW_JOBS):
    _job_id = f"j{_j + 1}"
    _op_ids = []
    for _k, (_mach, _dur) in enumerate(_ops):
        _op_id = f"{_job_id}o{_k + 1}"
        _op_ids.append(_op_id)
        DURATIONS[_op_id] = _dur
        OP_TO_MACHINE[_op_id] = f"m{_mach + 1}"
    JOBS[_job_id] = _op_ids

JOB_PRED = {}
for _job, _ops in JOBS.items():
    for _i in range(1, len(_ops)):
        JOB_PRED[_ops[_i]] = _ops[_i - 1]

KNOWN_OPTIMAL_MAKESPAN = 930
