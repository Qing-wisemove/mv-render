"""smoke3.py LETTER T0 T1 STEP : tiny pictures with the words on, errors only"""
import sys, importlib; sys.path.insert(0,'film2'); m=importlib.import_module('film3_'+sys.argv[1]); from kit import *
a,b,st=map(float,sys.argv[2:5]); g=Stage(160,90); S_=m.SHOTS; L=[x[0] for x in S_]+[b]; bad=0; n=0
for t in sorted(list(np.arange(a,b,st))+[q for q in L if a<=q<b]+[b-1/24]):
    k=max([q for q in range(len(S_)) if S_[q][0]<=t+1e-6] or [0])
    try: g.frame(t,S_[k][1],L[k],L[k+1],1); n+=1
    except Exception as e: bad+=1; print('ERR',sys.argv[1],round(float(t),3),repr(e)[:160],flush=True)
print('done',sys.argv[1],n,'bad',bad,flush=True)
