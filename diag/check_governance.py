"""Exhaustive check of the governance rules (Section 5.9).

Runs asp/governance_rules_v3.lp for every combination of
  event class (timing / structural) x severity {0,4,6,8,10,12,15}
  x violates_availability x degrades [x repair_infeasible for structural]
= 28 + 56 = 84 combinations, with tau_interpretation = 8 and
tau_execution_governance = 12, and checks that each produces exactly one
stable model with exactly one decision per stage, equal to the decision
function of the paper.
Usage (from the repository root): python3 diag/check_governance.py
"""
import itertools, os, clingo

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "..", "asp", "governance_rules_v3.lp")
T_INT, T_EXE = 8, 12


def expected(cls, s, viol, deg, rinf):
    if cls == "structural":
        a2 = "rebuild" if rinf else "repair"
    else:
        a2 = "repair" if (s >= T_INT or viol or deg) else "continue"
    return a2, ("human_approval" if s >= T_EXE else "autonomous")


def run(cls, s, viol, deg, rinf):
    typ = "rush_order" if cls == "structural" else "delay"
    facts = [f"event(e,{typ}).", f"event_class({typ},{cls}).",
             f"event_type_weight({typ},{s}).",          # severity = s (no machine, no due weight)
             f"threshold(interpretation,{T_INT}).", f"threshold(execution_governance,{T_EXE}).",
             "stage(e,interpretation).", "stage(e,execution_governance)."]
    if viol: facts.append("violates_availability(e).")
    if deg: facts.append("degrades(e).")
    if rinf: facts.append("repair_infeasible(e).")
    ctl = clingo.Control(["0", "--warn=none"])
    ctl.load(RULES); ctl.add("base", [], " ".join(facts)); ctl.ground([("base", [])])
    models = []
    ctl.solve(on_model=lambda m: models.append([str(x) for x in m.symbols(shown=True)]))
    return models


n = ok = 0
for cls in ["timing", "structural"]:
    rinfs = [False, True] if cls == "structural" else [False]
    for s, viol, deg, rinf in itertools.product([0, 4, 6, 8, 10, 12, 15], [False, True], [False, True], rinfs):
        n += 1
        models = run(cls, s, viol, deg, rinf)
        if len(models) != 1:
            print("NOT ONE MODEL:", cls, s, viol, deg, rinf, len(models)); continue
        dec = {a.split(",")[1]: a.split(",")[2].rstrip(")") for a in models[0] if a.startswith("decision(")}
        got = (dec.get("interpretation"), dec.get("execution_governance"))
        if len(dec) == 2 and got == expected(cls, s, viol, deg, rinf):
            ok += 1
        else:
            print("MISMATCH:", cls, s, viol, deg, rinf, got, expected(cls, s, viol, deg, rinf))
print(f"{ok}/{n} combinations: exactly one stable model, one decision per stage, as expected")
