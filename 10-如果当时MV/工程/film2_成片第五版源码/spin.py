"""spin.py LETTERS : how fast the lens turns (deg/s), banks and travels, frame by frame; prints the stretches that make a viewer dizzy"""
import sys, importlib; sys.path.insert(0,'film2'); from kit import *; import kit
S=dict(a=(0,38.2917),b=(38.2917,64.2917),c=(64.2917,89.2083),d=(117.2083,168.5),e=(168.5,219),f=(219,269.7083),h=(269.7083,316.1667))
for l in sys.argv[1]:
    try:
        m=importlib.import_module('film3_'+l); g=Stage(64,36); T0,T1=S[l]; A=m.SHOTS; L=[x[0] for x in A]; D=[]
        for i in range(round(T0*12),round(T1*12)):
            t=i/12+1e-4; k=max([j for j in range(len(A)) if A[j][0]<=t] or [0]); g.t0=t; q=A[k][1](g,t); e,a=np.asarray(q['eye'],float),np.asarray(q['at'],float); D.append((t,k,e,nz(a-e),q.get('roll',0.),q.get('fov',.6)))
        W=[]
        for p,q in zip(D,D[1:]):
            if p[1]!=q[1]: continue
            w=np.degrees(np.arccos(np.clip(p[3]@q[3],-1,1)))*12; W.append((p[0],w/np.degrees(p[5])*35,abs(q[4]-p[4])*12*57.3,np.linalg.norm(q[2]-p[2])*12))
        W=np.array(W); bad=(W[:,1]>55)|(W[:,2]>25); i=0; O=[]
        while i<len(W):
            if bad[i]:
                j=i
                while j+1<len(W) and bad[j+1:j+4].any(): j+=1
                O.append('%.1f-%.1f turn %.0f bank %.0f'%(W[i,0],W[j,0],W[i:j+1,1].max(),W[i:j+1,2].max())); i=j
            i+=1
        print(l,'median turn %.0f'%np.median(W[:,1]),' | '.join(O),flush=True)
    except Exception as ex: print('ERR',l,repr(ex)[:200],flush=True)
open('out/spin_%s'%sys.argv[1],'w').write('ok')
