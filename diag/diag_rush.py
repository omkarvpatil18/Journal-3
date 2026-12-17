import sys; sys.path.insert(0,'../python')
import clingo
from decode import parse_machine_prec, compute_completion
from refinement import refine, critical_path
import ft06_instance as FT06, ta01_instance as TA01
import run_rush_order_comparison as R

def models(inst, n):
    ctl=clingo.Control(["-n",str(n)]); ctl.load("../asp/scheduling_model.lp"); ctl.load(inst); ctl.ground([("base",[])])
    out=[]
    with ctl.solve(yield_=True) as h:
        for m in h: out.append([str(a) for a in m.symbols(shown=True)])
    return out

def multistart(mod, inst, n, iters, dur=None, jp=None, otm=None):
    dur=dur or mod.DURATIONS; jp=jp or mod.JOB_PRED; otm=otm or mod.OP_TO_MACHINE
    res=[]
    for a in models(inst,n):
        p=parse_machine_prec(a,otm); c,_=compute_completion(p,dur,jp,otm)
        _,ms,_=refine(p,dur,jp,otm,max_iterations=iters); res.append((max(c.values()),ms))
    return res

for lab,mod,inst,rushes,n,it in [("FT06",FT06,"../data/instance_ft06.lp",[("mod",R.FT06_MODERATE_RUSH,"../data/instance_ft06_plus_rush.lp"),("ext",R.FT06_EXTREME_RUSH,"../data/instance_ft06_plus_rush_extreme.lp")],5,80),
                                  ("TA01",TA01,"../data/instance_ta01.lp",[("mod",R.TA01_MODERATE_RUSH,"../data/instance_ta01_plus_rush.lp"),("ext",R.TA01_EXTREME_RUSH,"../data/instance_ta01_plus_rush_extreme.lp")],3,150)]:
    print(f"== {lab}: undisrupted, {n} ASP models each refined (seed, refined):", multistart(mod,inst,n,it), flush=True)
    base,bms=R.get_baseline(mod,"../asp/scheduling_model.lp",inst,max_iterations=it)
    for sl,rush,rinst in rushes:
        d,jp,otm,_=R.build_augmented(mod,rush)
        print(f"   {lab}-{sl} governed candidates (seed, refined):", multistart(mod,rinst,n,it,d,jp,otm), flush=True)
        # refine-from-naive: rebuild naive pred as in script
        naive=dict(base); last={}
        for op in mod.DURATIONS:
            m=mod.OP_TO_MACHINE[op]; on=[o for o in mod.DURATIONS if mod.OP_TO_MACHINE[o]==m]
            hs=set(naive.get(o) for o in on if o in naive); l=[o for o in on if o not in hs]; last[m]=l[0]
        for j,ops in rush.items():
            for k in range(len(ops)):
                op=f"{j}o{k+1}"; m=otm[op]; naive[op]=last[m]; last[m]=op
        rp,rms,_=refine(naive,d,jp,otm,max_iterations=it)
        c,_=compute_completion(rp,d,jp,otm); cp=critical_path(rp,c,jp)
        same=all(rp.get(o)==base.get(o) or (rp.get(o) in rush_ops) for rush_ops in [set(f"{j}o{k+1}" for j,ops in rush.items() for k in range(len(ops)))] for o in mod.DURATIONS)
        print(f"   {lab}-{sl} refine-from-naive={rms}; rush ops on critical path: {[o for o in cp if o.split('o')[0] in rush]}; original-op orders unchanged apart from rush insertions: {same}", flush=True)
