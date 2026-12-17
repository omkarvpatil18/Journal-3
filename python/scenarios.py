"""Generate the disruption scenarios for the revised experiments (R2.12, R2.13).

Every scenario is defined relative to the instance's pre-disruption baseline
schedule, so the file does not depend on any particular scheduling code:
  - times are fractions of the baseline makespan (Cmax),
  - the affected machine / operation / job is chosen later from uniform
    draws u1..u3 against the baseline schedule state at the event time
    (e.g. "the k-th operation not yet started at t", k = floor(u1 * n)).
Seeds are fixed, so the file is fully reproducible and can be published.

Usage: python3 -I scenarios.py JSPLIB_DIR OUT.csv
"""
import csv, json, sys, random, hashlib

# Instances (all public, JSPLIB / OR-Library / Taillard)
import os
if os.environ.get("HOLDOUT"):
    # held-out test set: never used during development
    INSTANCES = {"15x10": ["la21", "la22", "la23", "la24", "la25"],
                 "15x15": ["ta04", "ta05"]}
    REPS = {"15x10": 5, "15x15": 5}
else:
    INSTANCES = {
        "small":  ["ft06"],
        "10x10":  ["ft10", "la16", "la17", "la18", "la19", "la20"],
        "15x15":  ["la36", "la37", "la38", "ta01", "ta02", "ta03"],
    }
    REPS = {"small": 10, "10x10": 10, "15x15": 5}

EVENT_TYPES = ["breakdown", "delay", "shortage", "rush_order"]
TIMING = {"early": 0.2, "mid": 0.5, "late": 0.8}  # event time / baseline Cmax

# Severity per event type: low / medium / high
SEVERITY = {
    # machine unavailable for this fraction of baseline Cmax
    "breakdown":  {"low": 0.05, "medium": 0.10, "high": 0.20},
    # one unstarted operation takes this fraction of Cmax longer
    "delay":      {"low": 0.05, "medium": 0.10, "high": 0.20},
    # material for the remaining operations of one job arrives this much later
    "shortage":   {"low": 0.05, "medium": 0.10, "high": 0.20},
    # new job with this share of the machines (ops), released at event time
    "rush_order": {"low": 0.33, "medium": 0.67, "high": 1.00},
}

BASE_SEED = 42


def seed_for(*parts):
    """Stable per-scenario seed: same inputs give the same seed on any machine."""
    h = hashlib.sha256(("|".join(map(str, (BASE_SEED,) + parts))).encode()).hexdigest()
    return int(h[:8], 16)


def main(jsplib_dir, out):
    meta = {d["name"]: d for d in json.load(open(f"{jsplib_dir}/instances.json"))}
    rows = []
    for size, names in INSTANCES.items():
        for inst in names:
            m = meta[inst]
            for et in EVENT_TYPES:
                for tname, tfrac in TIMING.items():
                    for sname, sval in SEVERITY[et].items():
                        for rep in range(REPS[size]):
                            s = seed_for(inst, et, tname, sname, rep)
                            r = random.Random(s)
                            rows.append({
                                "scenario_id": f"{inst}-{et}-{tname}-{sname}-r{rep}",
                                "instance": inst, "size_class": size,
                                "jobs": m["jobs"], "machines": m["machines"],
                                "optimum": m.get("optimum", ""),
                                "event_type": et, "timing": tname, "timing_frac": tfrac,
                                "severity": sname, "severity_value": sval,
                                "rep": rep, "seed": s,
                                # uniform draws used to pick machine / op / job,
                                # and (rush orders) machine routing and durations
                                "u1": round(r.random(), 6),
                                "u2": round(r.random(), 6),
                                "u3": round(r.random(), 6),
                            })
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    by = {}
    for x in rows:
        by[x["size_class"]] = by.get(x["size_class"], 0) + 1
    print(f"{len(rows)} scenarios written to {out}; per size class: {by}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
