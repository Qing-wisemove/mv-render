import sys,numpy as np,time; sys.path.insert(0,'film2')
import sets as G
for f in (G.zig('winter'),G.qiao('winter','pear'),G.zig_snow('trod'),G.ferry('base'),G.ting_last):
    t=time.time(); M,I=f(); print([(len(v),m,bool(np.isnan(v).any())) for v,m in M],len(I),round(time.time()-t,1),flush=True)
