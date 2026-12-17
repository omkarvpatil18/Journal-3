import sys, time, random, statistics as st; sys.path.insert(0,'../python')
from engine import Instance, evaluate, refine_greedy, vns, Budget
from check_engine import seed
import ft06_instance as FT06, ft10_instance as FT10, ta01_instance as TA01
for lab,mod,f in [("FT06",FT06,"../data/instance_ft06.lp"),("FT10",FT10,"../data/instance_ft10.lp"),("TA01",TA01,"../data/instance_ta01.lp")]:
    I=Instance.from_module(mod); p=seed(f,mod); s0=max(evaluate(I,p)[1].values())
    _,g,_,ge=refine_greedy(I,p,max_iterations=10**6)
    res=[];ts=[]
    for sd in range(5):
        t=time.time(); _,ms=vns(I,p,Budget(20000),random.Random(sd),k_max=8); ts.append(time.time()-t); res.append(ms)
    print(f"{lab}: seed {s0} | greedy {g} ({ge} evals) | VNS 20000 evals x5 seeds: {res} mean {st.mean(res):.1f} sd {st.stdev(res):.1f} best {min(res)} time {st.mean(ts):.1f}s | opt {mod.KNOWN_OPTIMAL_MAKESPAN}")
