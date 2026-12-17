import sys, time, random; sys.path.insert(0,'../python')
import engine
from engine import *
from check_engine import seed
import ft10_instance as FT10, ta01_instance as TA01
def shake_ins(inst, mp, k, rng, frozen=()):
    frozen=set(frozen); seqs=machine_sequences(inst, mp); ms=list(seqs)
    for _ in range(k):
        m=ms[rng.randrange(len(ms))]; s=seqs[m]; mov=[i for i,o in enumerate(s) if o not in frozen]
        if len(mov)<2: continue
        i=rng.choice(mov); op=s.pop(i); lo=min(mov); j=rng.randrange(lo, len(s)+1); s.insert(j,op)
    return pred_from_sequences(seqs)
for lab,mod,f in [("FT10",FT10,"../data/instance_ft10.lp"),("TA01",TA01,"../data/instance_ta01.lp")]:
    I=Instance.from_module(mod); p=seed(f,mod)
    for name,sh,km in [("adj k4",engine.shake,4),("adj k8",engine.shake,8),("ins k4",shake_ins,4),("ins k2",shake_ins,2)]:
        engine_shake=engine.shake; engine.shake=sh
        t=time.time(); _,ms=vns(I,p,Budget(20000),random.Random(1),k_max=km); engine.shake=engine_shake
        print(lab,name,ms,f"{time.time()-t:.1f}s")
