import sys, time; sys.path.insert(0,'../python')
import clingo
from decode import parse_machine_prec, compute_completion
from refinement import refine
from engine import Instance, evaluate, refine_greedy
import ft06_instance as FT06, ft10_instance as FT10, ta01_instance as TA01
def seed(inst,mod):
    ctl=clingo.Control(["-n","1"]); ctl.load("../asp/scheduling_model.lp"); ctl.load(inst); ctl.ground([("base",[])])
    with ctl.solve(yield_=True) as h:
        for m in h: return parse_machine_prec([str(a) for a in m.symbols(shown=True)], mod.OP_TO_MACHINE)
for lab,mod,f,it in [("FT06",FT06,"../data/instance_ft06.lp",100),("FT10",FT10,"../data/instance_ft10.lp",100),("TA01",TA01,"../data/instance_ta01.lp",150)]:
    p=seed(f,mod); I=Instance.from_module(mod)
    c_old,s_old=compute_completion(p,mod.DURATIONS,mod.JOB_PRED,mod.OP_TO_MACHINE); s_new,c_new=evaluate(I,p)
    t=time.time(); rp,ms,its,ev=refine_greedy(I,p,max_iterations=it); tn=time.time()-t
    print(lab,"decode identical:",c_old==c_new,"| new refine:",ms,its,"iters",ev,"evals",f"{tn:.2f}s")
    if lab!="TA01":
        t=time.time(); op,oms,oits=refine(p,mod.DURATIONS,mod.JOB_PRED,mod.OP_TO_MACHINE,max_iterations=it); to=time.time()-t
        print("   old refine:",oms,oits,f"{to:.2f}s","| same final ordering:",op==rp)
