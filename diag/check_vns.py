import sys, time, random; sys.path.insert(0,'../python')
from engine import *
from check_engine import seed
import ft06_instance as FT06, ft10_instance as FT10, ta01_instance as TA01
for lab,mod,f in [("FT06",FT06,"../data/instance_ft06.lp"),("FT10",FT10,"../data/instance_ft10.lp"),("TA01",TA01,"../data/instance_ta01.lp")]:
    I=Instance.from_module(mod); p=seed(f,mod)
    for B in (3000,20000):
        t=time.time(); b=Budget(B); _,ms=vns(I,p,b,random.Random(1)); print(lab,"VNS budget",B,"->",ms,f"{time.time()-t:.1f}s  (opt {mod.KNOWN_OPTIMAL_MAKESPAN})")
