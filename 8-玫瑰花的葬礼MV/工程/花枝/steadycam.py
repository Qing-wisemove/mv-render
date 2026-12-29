"""One clean movement per shot. The authored camera of every shot is replaced by the smoothest path which still tells the same thing.
build(): local tool, reads the whole film once and writes cam.npz.   apply(s,t): used by the renderer."""
import numpy as np
from pathlib import Path
_f=Path(__file__).resolve().with_name('cam.npz');_T=np.load(_f) if _f.exists() else None
def apply(s,t):
    if _T is None:return s
    i=int(np.searchsorted(_T['cut'],t,'right')-1)
    if i<0 or i>=len(_T['cut'])-1:return s
    a,n=int(_T['first'][i]),int(_T['count'][i])
    if n<3 or not _T['on'][i]:return s
    x=np.clip((t-_T['cut'][i])/(_T['cut'][i+1]-_T['cut'][i]),0,1)*(n-1);k=min(n-2,int(x));w=x-k;q=_T['q'][a+k]*(1-w)+_T['q'][a+k+1]*w
    s.eye=q[:3].astype(float);s.at=q[3:6].astype(float);s.roll=float(q[6]);s.fov=float(q[7]);s.focus=float(q[8]);return s
def rate(E,A,dt):
    f=A-E;f=f/np.linalg.norm(f,axis=1)[:,None];return np.degrees(np.linalg.norm(np.diff(f,axis=0),axis=1))/dt
def fit(x,Y,deg):
    B=np.polynomial.chebyshev.chebvander(2*x-1,deg);w=np.ones(len(x));return B@np.linalg.lstsq(B,Y,rcond=None)[0]
def tame(x,E,A,dt,keep):
    """Lowest order which follows the subject; then the swing around the subject is reduced until the eye is at rest."""
    d=np.linalg.norm(A-E,axis=1);T=(len(x)-1)*dt;deg=3 if T<3.2 else 4 if T<5 else 5
    A1=fit(x,A,deg);R=E-A;R1=fit(x,R,3 if T<4.5 else 4);l=np.linalg.norm(R1,axis=1);R1=R1*(np.maximum(l,.45*d)/np.maximum(l,1e-6))[:,None];E1=A1+R1
    for _ in range(14):
        w=rate(E1,A1,dt)
        if w.mean()<keep and w.max()<keep*2.2:break
        m=R1.mean(0);R1=m+.88*(R1-m);l=np.linalg.norm(R1,axis=1);R1=R1*(np.maximum(l,.6*d.min())/np.maximum(l,1e-6))[:,None];ma=A1.mean(0);A1=ma+.95*(A1-ma);E1=A1+R1
    return E1,A1
