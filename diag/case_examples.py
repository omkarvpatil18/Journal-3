"""Four worked governance examples on the FT06 case-study baseline (makespan 79)."""
import sys, random; sys.path.insert(0, '.')
import clingo
import ft06_instance as FT06
from decode import parse_machine_prec
from engine import Instance, evaluate, refine_greedy, vns, Budget, machine_sequences, pred_from_sequences
from run_revised import asp_first_model, validate
I = Instance.from_module(FT06)
ctl = clingo.Control(["-n","1"]); ctl.load("../asp/scheduling_model.lp"); ctl.load("../data/instance_ft06.lp"); ctl.ground([("base",[])])
with ctl.solve(yield_=True) as h:
    for m in h: atoms=[str(a) for a in m.symbols(shown=True)]; break
base,_,_,_ = refine_greedy(I, parse_machine_prec(atoms, FT06.OP_TO_MACHINE), max_iterations=50)
bs, bc = evaluate(I, base); C0 = max(bc.values()); print("baseline", C0)
CRIT = {m:1 for m in [f"m{i}" for i in range(1,7)]}; CRIT["m5"] = 3
W = {"breakdown":5,"delay":3,"shortage":3,"rush_order":4}
def gov(et, aff, due, viol, degr, tau_e=12):
    f=[f"event(e,{et}).","stage(e,interpretation).","stage(e,execution_governance).","threshold(interpretation,8).",f"threshold(execution_governance,{tau_e}).",
       "event_class(breakdown,timing). event_class(delay,timing). event_class(shortage,timing). event_class(rush_order,structural)."]
    f+=[f"event_type_weight({k},{v})." for k,v in W.items()]+[f"machine_criticality({k},{v})." for k,v in CRIT.items()]
    f+=[f"affected_machine(e,{m})." for m in aff]+[f"due_proximity(e,{due})."]+(["violates_availability(e)."] if viol else [])+(["degrades(e)."] if degr else [])
    c=clingo.Control(["--warn=none"]); c.load("../asp/governance_rules_v3.lp"); c.add("base",[],"\n".join(f)); c.ground([("base",[])])
    out={}
    def cb(m):
        for a in m.symbols(shown=True):
            if a.name=="decision": out[str(a.arguments[1])]=str(a.arguments[2])
            if a.name=="severity": out["sev"]=a.arguments[1].number
            if a.name=="trigger": out.setdefault("triggers",[]).append(str(a.arguments[1]))
    c.solve(on_model=cb); return out
def run(name, t, et, aff, due, windows=None, durx=None, rush=None):
    started={o for o in I.ops if bs[o]<t}; fixed={o:bs[o] for o in started}
    dur=dict(I.dur); jp=dict(I.job_pred); mach=dict(I.mach); seqs=machine_sequences(I, base)
    if durx: dur[durx[0]]+=durx[1]
    if windows:
        for m,(a,b) in windows.items():
            for o in list(fixed):
                if mach[o]==m and bc[o]>t: del fixed[o]
    rel={o:t for o in I.ops if o not in fixed}
    if rush:
        prev=None
        for k,(m,p) in enumerate(rush):
            o=f"r1o{k+1}"; dur[o]=p; mach[o]=m; rel[o]=t; seqs[m]=seqs[m]+[o]
            if prev: jp[o]=prev
            prev=o
    post=Instance(dur,jp,mach); post.ops=I.ops+[o for o in dur if o not in I.dur]
    kw={"windows":{m:[w] for m,w in (windows or {}).items()},"release":rel,"fixed":fixed}
    rs=pred_from_sequences(seqs); s,c=evaluate(post,rs,**kw); rsm=max(c.values())
    viol = (not rush) and any(s[o]!=bs[o] for o in I.ops if o not in fixed)
    g=gov(et,aff,due,viol,rsm>C0)
    rep,repm=vns(post,rs,Budget(5000),random.Random(1),k_max=8,frozen=set(fixed),**kw)
    mv=[o for o in post.ops if o not in fixed]
    hd={m:[o for o in sq if o in fixed] for m,sq in machine_sequences(post,rs).items()}; nw=asp_first_model(mv,post)
    rb0=pred_from_sequences({m:hd.get(m,[])+nw.get(m,[]) for m in set(hd)|set(nw)})
    rb,rbm=vns(post,rb0,Budget(5000),random.Random(1),k_max=8,frozen=set(fixed),**kw)
    for p in (rs,rep,rb): assert not validate(post,evaluate(post,p,**kw)[0],kw,set(fixed))
    print(f"{name}: t={t} sev={g.get('sev')} triggers={g.get('triggers',[])} decision={g['interpretation']} authority={g['execution_governance']} | right-shift={rsm} repair={repm} rebuild={rbm}")
run("E1 delay j5o6 +1 (slack)", 30, "delay", ["m4"], 0, durx=("j5o6",1))
run("E2 breakdown m5 [11,31] (case study)", 11, "breakdown", ["m5"], 2, windows={"m5":(11,31)})
run("E3 rush order at t=20", 20, "rush_order", ["m2","m5","m1","m6"], 2, rush=[("m2",6),("m5",4),("m1",7),("m6",5)])
run("E4 breakdown m5 [40,60], due 4", 40, "breakdown", ["m5"], 4, windows={"m5":(40,60)})
