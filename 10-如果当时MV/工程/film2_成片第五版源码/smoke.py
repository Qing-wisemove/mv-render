"""smoke.py T0 T1 STEP : tiny pictures of everything between, reporting errors only (also at both ends of every shot)"""
import sys; sys.path.insert(0,'film2'); from film2b import *
a,b,st=map(float,sys.argv[1:4]); g=Stage(160,90); L=[x[0] for x in SHOTS]+[316.2]; bad=0; T=list(np.arange(a,b,st))+[q+d for q in L for d in (0.,-1/24) if a<=q+d<b]; n=0
for t in sorted(T):
    i=max(k for k in range(len(SHOTS)) if SHOTS[k][0]<=t+1e-6); f=SHOTS[i][1]
    if f is None: continue
    try: im=g.frame(t,f,L[i],L[i+1],2); n+=1; m=float(im.mean()); (m<6 and 2<t<314) and print('dark',t,m,flush=True)
    except Exception as e: bad+=1; print('ERR',round(t,3),f.__name__,repr(e)[:200],flush=True)
print('done',n,'bad',bad,flush=True)
