"""
ft06_instance.py -- FT06 benchmark instance data (Fisher & Thompson, 1963),
mirroring data/instance_ft06.lp. Source: OR-Library. Known optimal
makespan: 55.
"""

JOBS = {
    "j1": ["j1o1", "j1o2", "j1o3", "j1o4", "j1o5", "j1o6"],
    "j2": ["j2o1", "j2o2", "j2o3", "j2o4", "j2o5", "j2o6"],
    "j3": ["j3o1", "j3o2", "j3o3", "j3o4", "j3o5", "j3o6"],
    "j4": ["j4o1", "j4o2", "j4o3", "j4o4", "j4o5", "j4o6"],
    "j5": ["j5o1", "j5o2", "j5o3", "j5o4", "j5o5", "j5o6"],
    "j6": ["j6o1", "j6o2", "j6o3", "j6o4", "j6o5", "j6o6"],
}

DURATIONS = {
    "j1o1": 1, "j1o2": 3, "j1o3": 6, "j1o4": 7, "j1o5": 3, "j1o6": 6,
    "j2o1": 8, "j2o2": 5, "j2o3": 10, "j2o4": 10, "j2o5": 10, "j2o6": 4,
    "j3o1": 5, "j3o2": 4, "j3o3": 8, "j3o4": 9, "j3o5": 1, "j3o6": 7,
    "j4o1": 5, "j4o2": 5, "j4o3": 5, "j4o4": 3, "j4o5": 8, "j4o6": 9,
    "j5o1": 9, "j5o2": 3, "j5o3": 5, "j5o4": 4, "j5o5": 3, "j5o6": 1,
    "j6o1": 3, "j6o2": 3, "j6o3": 9, "j6o4": 10, "j6o5": 4, "j6o6": 1,
}

OP_TO_MACHINE = {
    "j1o1": "m3", "j1o2": "m1", "j1o3": "m2", "j1o4": "m4", "j1o5": "m6", "j1o6": "m5",
    "j2o1": "m2", "j2o2": "m3", "j2o3": "m5", "j2o4": "m6", "j2o5": "m1", "j2o6": "m4",
    "j3o1": "m3", "j3o2": "m4", "j3o3": "m6", "j3o4": "m1", "j3o5": "m2", "j3o6": "m5",
    "j4o1": "m2", "j4o2": "m1", "j4o3": "m3", "j4o4": "m4", "j4o5": "m5", "j4o6": "m6",
    "j5o1": "m3", "j5o2": "m2", "j5o3": "m5", "j5o4": "m6", "j5o5": "m1", "j5o6": "m4",
    "j6o1": "m2", "j6o2": "m4", "j6o3": "m6", "j6o4": "m1", "j6o5": "m5", "j6o6": "m3",
}

JOB_PRED = {}
for _job, _ops in JOBS.items():
    for _i in range(1, len(_ops)):
        JOB_PRED[_ops[_i]] = _ops[_i - 1]

KNOWN_OPTIMAL_MAKESPAN = 55
