import sys, random; sys.path.insert(0,'../python')
from decode import compute_completion
from refinement import refine
from engine import Instance, evaluate, refine_greedy
import ft06_instance as FT06
from check_engine import seed
p=seed("../data/instance_ft06.lp",FT06); I=Instance.from_module(FT06)
base,_,_,_=refine_greedy(I,p,max_iterations=50)
random.seed(42); machines=list(dict.fromkeys(FT06.OP_TO_MACHINE[o] for o in FT06.DURATIONS))
ok=True
for _ in range(10):
    m=random.choice(machines); ws=random.randint(0,79-15); we=ws+random.choice([5,10,15,20])
    w={m:[(ws,we)]}
    nc,_=compute_completion(base,FT06.DURATIONS,FT06.JOB_PRED,FT06.OP_TO_MACHINE,m,ws,we)
    _,nc2=evaluate(I,base,windows=w)
    _,gms_old,_=refine(base,FT06.DURATIONS,FT06.JOB_PRED,FT06.OP_TO_MACHINE,m,ws,we)
    _,gms_new,_,_=refine_greedy(I,base,windows=w)
    print(m,(ws,we),"naive",max(nc.values()),max(nc2.values()),"governed",gms_old,gms_new); ok&=(nc==nc2 and gms_old==gms_new)
print("all identical:",ok)
