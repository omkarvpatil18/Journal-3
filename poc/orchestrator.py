"""
orchestrator.py -- proof of concept of the envisioned RPA orchestration.

A work queue receives event notifications from a simulated ERP system.
For each work item the orchestrator runs the activities of Figure 1:

  A1  ReadBot      read orders, machine master, schedule, notification;
                   validate (business exception -> human work queue)
  A2  Decision     call the ASP governance rules (interpretation stage);
                   the workflow BRANCHES ON THE RULE OUTCOME, not on code
  A3/A4 Scheduler  rebuild (ASP + search) or repair (search) as decided
  A5  Decision     call the ASP governance rules (execution governance);
                   if human_approval: approval task with a deadline equal
                   to the approval window; while pending, right-shift runs;
                   on approval, re-plan from the approved proposal (floor)
  A6  WriteBot     post the schedule to the ERP (system exception -> retry)
  A7  Audit        one record per step, with facts, rules fired, outcome

The ERP system and the planner's replies are simulated. This is not a
commercial RPA platform; it demonstrates the control flow and the audit
trail, using the real governance rules and scheduling components.

Usage: python3 orchestrator.py   (writes audit_log.json, erp_postings.json)
"""
import json, os, random, sys
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "python"))

import clingo
import ft06_instance as FT06
from decode import parse_machine_prec
from engine import (Instance, evaluate, refine_greedy, vns, Budget,
                    machine_sequences, pred_from_sequences)
from run_revised import asp_first_model, validate
from mock_erp import MockERP

GOV = os.path.join(HERE, "..", "asp", "governance_rules_v3.lp")
SCHED = os.path.join(HERE, "..", "asp", "scheduling_model.lp")
POLICY = {"event_type_weight": {"breakdown": 5, "delay": 3, "shortage": 3, "rush_order": 4},
          "event_class": {"breakdown": "timing", "delay": "timing", "shortage": "timing",
                          "rush_order": "structural"},
          "threshold": {"interpretation": 8, "execution_governance": 12},
          "budget": 5000, "write_retries": 3,
          "approval_deadline": 5}   # time units after the event; then the proposal lapses

audit = []
def log(item, activity, **kw):
    rec = {"seq": len(audit) + 1, "event_id": item["id"], "activity": activity}
    rec.update(kw); audit.append(rec)


# ----------------------------------------------------------------- set-up
def build_erp():
    """FT06 orders, the case-study baseline (makespan 79) as the active
    schedule, and the notifications of the four worked events plus one
    malformed notification."""
    orders = {j: [(o, FT06.OP_TO_MACHINE[o], FT06.DURATIONS[o]) for o in ops]
              for j, ops in FT06.JOBS.items()}
    machines = {f"m{i}": {"criticality": 3 if i == 5 else 1} for i in range(1, 7)}
    inst = Instance.from_module(FT06)
    ctl = clingo.Control(["-n", "1"]); ctl.load(SCHED)
    ctl.load(os.path.join(HERE, "..", "data", "instance_ft06.lp")); ctl.ground([("base", [])])
    with ctl.solve(yield_=True) as h:
        for m in h:
            atoms = [str(a) for a in m.symbols(shown=True)]; break
    base, _, _, _ = refine_greedy(inst, parse_machine_prec(atoms, FT06.OP_TO_MACHINE), max_iterations=50)
    schedule = {"version": 1, "sequences": machine_sequences(inst, base)}
    N = lambda **kw: dict(status="open", **kw)
    notes = [
        N(id="E1", type="delay", source="MES shop-floor terminal", occurred=30, received=30,
          operation="j5o6", extra=1, due_weight=0),
        N(id="E2", type="breakdown", source="machine controller m5", occurred=11, received=11,
          machine="m5", window=[11, 31], due_weight=2),
        N(id="E3", type="rush_order", source="ERP sales order", occurred=20, received=20,
          route=[["m2", 6], ["m5", 4], ["m1", 7], ["m6", 5]], due_weight=2),
        N(id="E4", type="breakdown", source="machine controller m5", occurred=11, received=11,
          machine="m5", window=[11, 31], due_weight=4, planner_reply_after=3, planner_reply="approve"),
        N(id="E4b", type="breakdown", source="machine controller m5", occurred=11, received=11,
          machine="m5", window=[11, 31], due_weight=4, planner_reply_after=8, planner_reply="approve"),
        N(id="E5", type="breakdown", source="machine controller (unknown)", occurred=25, received=25,
          machine="m9", window=[25, 35], due_weight=0),
    ]
    return MockERP(orders, machines, schedule, notes, fail_writes=1), inst


# ----------------------------------------------------------------- A1
class BusinessException(Exception): pass

def read_bot(erp, item):
    # Replay mode: every notification is evaluated against schedule version 1,
    # so that the results match the worked example (Section 4.5). In operation
    # the bot would read the version in force when the event occurred.
    orders, mm, sched = erp.read_orders(), erp.read_machine_master(), erp.read_schedule(version=1)
    n = item["note"]
    if n["type"] in ("breakdown",) and n["machine"] not in mm:
        raise BusinessException(f"machine {n['machine']} not in machine master")
    if n["type"] == "delay" and not any(o == n["operation"] for ops in orders.values() for o, _, _ in ops):
        raise BusinessException(f"operation {n['operation']} not found")
    return orders, mm, sched


def build_state(inst, sched, n):
    """Facts at event time t: started operations fixed, the rest released
    at t; event applied (as in the experiments, Section 5.6/5.7)."""
    base = pred_from_sequences(sched["sequences"])
    bs, bc = evaluate(inst, base); C0 = max(bc.values()); t = n["occurred"]
    fixed = {o: bs[o] for o in inst.ops if bs[o] < t}
    dur, jp, mach = dict(inst.dur), dict(inst.job_pred), dict(inst.mach)
    seqs = machine_sequences(inst, base); windows = {}; affected = []
    if n["type"] == "delay":
        dur[n["operation"]] += n["extra"]; affected = [mach[n["operation"]]]
    if n["type"] == "breakdown":
        m = n["machine"]; windows[m] = [tuple(n["window"])]; affected = [m]
        for o in list(fixed):
            if mach[o] == m and bc[o] > t: del fixed[o]
    release = {o: t for o in inst.ops if o not in fixed}
    if n["type"] == "rush_order":
        prev = None
        for k, (m, p) in enumerate(n["route"]):
            o = f"r1o{k+1}"; dur[o] = p; mach[o] = m; release[o] = t
            seqs[m] = seqs[m] + [o]; affected.append(m)
            if prev: jp[o] = prev
            prev = o
    post = Instance(dur, jp, mach); post.ops = inst.ops + [o for o in dur if o not in inst.dur]
    kw = {"windows": windows, "release": release, "fixed": fixed}
    rs = pred_from_sequences(seqs)
    s, c = evaluate(post, rs, **kw)
    viol = n["type"] != "rush_order" and any(s[o] != bs[o] for o in inst.ops if o not in fixed)
    return dict(post=post, kw=kw, rs=rs, rs_ms=max(c.values()), C0=C0, t=t, bs=bs,
                affected=affected, viol=viol, degr=max(c.values()) > C0)


# ----------------------------------------------------------------- A2 / A5
def decide(n, st, mm, repair_infeasible=False):
    e = n["id"].lower()                       # ASP constants must start lower-case
    n = dict(n, id=e)
    f = [f"event({n['id']},{n['type']}).", f"stage({n['id']},interpretation).",
         f"stage({n['id']},execution_governance).", f"due_proximity({n['id']},{n['due_weight']})."]
    f += [f"event_class({k},{v})." for k, v in POLICY["event_class"].items()]
    f += [f"event_type_weight({k},{v})." for k, v in POLICY["event_type_weight"].items()]
    f += [f"threshold({k},{v})." for k, v in POLICY["threshold"].items()]
    f += [f"machine_criticality({m},{d['criticality']})." for m, d in mm.items()]
    f += [f"affected_machine({n['id']},{m})." for m in sorted(set(st["affected"]))]
    if st["viol"]: f.append(f"violates_availability({n['id']}).")
    if st["degr"]: f.append(f"degrades({n['id']}).")
    if repair_infeasible: f.append(f"repair_infeasible({n['id']}).")
    ctl = clingo.Control(["--warn=none"]); ctl.load(GOV); ctl.add("base", [], "\n".join(f))
    ctl.ground([("base", [])])
    out = {"triggers": []}
    def cb(m):
        for a in m.symbols(shown=True):
            if a.name == "decision": out[str(a.arguments[1])] = str(a.arguments[2])
            elif a.name == "severity": out["severity"] = a.arguments[1].number
            elif a.name == "trigger": out["triggers"].append(str(a.arguments[1]))
    ctl.solve(on_model=cb)
    out["facts"] = f
    return out


# ----------------------------------------------------------------- A3 / A4
def schedule_step(st, decision, seed):
    post, kw, rs = st["post"], st["kw"], st["rs"]; frozen = set(kw["fixed"])
    if decision == "continue":
        return rs, st["rs_ms"]
    start = rs
    if decision == "rebuild":
        mv = [o for o in post.ops if o not in frozen]
        hd = {m: [o for o in s if o in frozen] for m, s in machine_sequences(post, rs).items()}
        nw = asp_first_model(mv, post)
        start = pred_from_sequences({m: hd.get(m, []) + nw.get(m, []) for m in set(hd) | set(nw)})
    return vns(post, start, Budget(POLICY["budget"]), random.Random(seed), k_max=8, frozen=frozen, **kw)


def approval_window(st, plan):
    ps, _ = evaluate(st["post"], plan, **st["kw"]); rs, _ = evaluate(st["post"], st["rs"], **st["kw"])
    diff = [min(ps[o], rs[o]) for o in st["post"].ops if o not in st["kw"]["fixed"] and ps[o] != rs[o]]
    return (min(diff) - st["t"]) if diff else None


def apply_at(st, plan, ta, seed):
    """Approval arrives at ta: started ops fixed, plan order for the rest,
    then re-plan from it (the applied plan is the floor)."""
    post, kw = st["post"], st["kw"]
    rs_s, _ = evaluate(post, st["rs"], **kw)
    fixed = dict(kw["fixed"]); fixed.update({o: rs_s[o] for o in post.ops if o not in fixed and rs_s[o] < ta})
    rel = {o: max(r, ta) for o, r in kw["release"].items() if o not in fixed}
    seqs = {m: sorted([o for o in s if o in fixed], key=fixed.get) + [o for o in s if o not in fixed]
            for m, s in machine_sequences(post, plan).items()}
    applied = pred_from_sequences(seqs); kw2 = {"windows": kw["windows"], "release": rel, "fixed": fixed}
    floor = max(evaluate(post, applied, **kw2)[1].values())
    ref, ms = vns(post, applied, Budget(POLICY["budget"]), random.Random(seed + 1), k_max=8, frozen=set(fixed), **kw2)
    return ref, ms, floor, kw2


# ----------------------------------------------------------------- main loop
def run():
    erp, inst = build_erp()
    queue = deque({"id": n["id"], "note": n} for n in erp.read_open_notifications())
    summary = []
    while queue:
        item = queue.popleft(); n = item["note"]
        log(item, "A1 receive", source=n["source"], occurred=n["occurred"], received=n["received"], type=n["type"])
        try:
            orders, mm, sched = read_bot(erp, item)
        except BusinessException as e:
            log(item, "A1 business exception", detail=str(e), routed_to="human work queue")
            erp.close_notification(n["id"], "business_exception")
            summary.append({"event": n["id"], "outcome": "business exception: " + str(e)}); continue
        st = build_state(inst, sched, n)
        log(item, "A1 facts", schedule_version=sched["version"], violates_availability=st["viol"],
            degrades=st["degr"], right_shift_makespan=st["rs_ms"], pre_disruption_makespan=st["C0"])
        g = decide(n, st, mm)
        log(item, "A2 decision", severity=g["severity"], rules_fired=sorted(g["triggers"]),
            outcome=g["interpretation"])
        plan, ms = schedule_step(st, g["interpretation"], seed=sum(map(ord, n["id"])))
        assert not validate(st["post"], evaluate(st["post"], plan, **st["kw"])[0], st["kw"], set(st["kw"]["fixed"]))
        log(item, "A3/A4 schedule", method={"continue": "keep", "repair": "repair (VNS)",
                                             "rebuild": "rebuild (ASP + VNS)"}[g["interpretation"]], makespan=ms)
        log(item, "A5 decision", outcome=g["execution_governance"])
        final, final_kw, final_ms, approval = plan, st["kw"], ms, None
        if g["execution_governance"] == "human_approval":
            w = approval_window(st, plan)
            deadline = st["t"] + POLICY["approval_deadline"]
            reply_t = st["t"] + n.get("planner_reply_after", 10**9)
            log(item, "A5 approval requested", approval_window=w, deadline=deadline,
                interim="right-shifted schedule stays in force")
            if n.get("planner_reply") == "approve" and reply_t <= deadline:
                ref, rms, floor, kw2 = apply_at(st, plan, reply_t, seed=sum(map(ord, n["id"])))
                final, final_kw, final_ms = ref, kw2, rms
                approval = {"reply_at": reply_t, "approved_plan_makespan_at_reply": floor, "replanned_makespan": rms}
                log(item, "A5 approval received", reply_at=reply_t, outcome="approved",
                    approved_plan_applied=floor, replanned_at_approval=rms, floor_holds=rms <= floor)
            else:
                log(item, "A5 approval lapsed", outcome="right-shift kept")
                final, final_ms = st["rs"], st["rs_ms"]
        if g["interpretation"] == "continue":
            log(item, "A6 skipped", detail="schedule kept, no ERP update")
            erp.close_notification(n["id"], "closed"); doc = None
        else:
            seqs = machine_sequences(st["post"], final)
            for attempt in range(1, POLICY["write_retries"] + 1):
                try:
                    doc = erp.write_schedule(seqs, reason=f"{n['id']} {g['interpretation']}")
                    log(item, "A6 ERP update", attempt=attempt, erp_document=doc,
                        new_schedule_version=erp.schedule["version"], makespan=final_ms); break
                except ConnectionError as e:
                    log(item, "A6 system exception", attempt=attempt, detail=str(e), action="retry")
            erp.close_notification(n["id"], "closed")
        log(item, "A7 closed", trigger_event_id=n["id"])
        summary.append({"event": n["id"], "type": n["type"], "severity": g["severity"],
                        "rules_fired": sorted(g["triggers"]), "decision": g["interpretation"],
                        "authority": g["execution_governance"], "right_shift": st["rs_ms"],
                        "proposal": ms, "executed": final_ms, "approval": approval, "erp_document": doc})
    json.dump(audit, open(os.path.join(HERE, "audit_log.json"), "w"), indent=1)
    json.dump(erp.posted, open(os.path.join(HERE, "erp_postings.json"), "w"), indent=1)
    for s in summary:
        print(s)
    print(f"audit records: {len(audit)}; ERP postings: {len(erp.posted)}")


if __name__ == "__main__":
    run()
