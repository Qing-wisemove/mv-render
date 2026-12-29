"""The playing, as plain motion baked by 演奏/bake.py: poses of the hands, keys, strings, drums."""
import numpy as np
from pathlib import Path
_D=dict(np.load(Path(__file__).resolve().with_name('band.npz')));_F=float(_D['fps']);AGE=['kick','snare','tom','floor','hat','crash','ride']
def _at(n,t,what):
    a=_D[n+'_'+what];x=np.clip((t-float(_D[n+'_t']))*_F,0,len(a)-1.001);i=int(x);return i,x-i,a
def _hands(n,t):
    i,f,a=_at(n,t,'h');q=(a[i]*(1-f)+a[i+1]*f).astype(float);out=[]
    for h in (0,1):
        v=q[h];M=v[72:81].reshape(3,3);U,_,W=np.linalg.svd(M);c=_D[n+'_c'][h];out.append(dict(J=v[:60].reshape(4,5,3),T=v[60:72].reshape(4,3),M=U@W,W=v[81:84],A=v[84:87]/np.linalg.norm(v[84:87]),scale=float(c[0]),bright=float(c[1]),seed=float(c[2]),k=float(c[3]),ref=None,ids=[]))
    return out
def _ages(n,t):
    i,f,a=_at(n,t,'e');x,y=a[i],a[i+1];d=f/_F;return np.where(y<x-1e-4,np.where(f>.5,y,x+d),x+d)          # an age jumps back to zero at a stroke
def pianist(t):
    n='duet' if t<60 else 'piano';i,f,a=_at(n,t,'e');k=a[i,:88]*(1-f)+a[i+1,:88]*f;g=_ages(n,t)[88:];return dict(hands=_hands(n,t),keys={int(j):float(k[j]) for j in np.flatnonzero(k>.002)},strikes={int(j):float(g[j]) for j in np.flatnonzero(g<3.)})
def guitarist(t):
    g=_ages('guitar',t);return dict(hands=_hands('guitar',t),strings={j:float(g[j]) for j in range(6)})
def drummer(t):
    g=_ages('drums',t);i,f,a=_at('drums',t,'s');s=(a[i]*(1-f)+a[i+1]*f).astype(float);return dict(hands=_hands('drums',t),sticks=[(q[:3],q[3:]) for q in s],ages={k:float(g[j]) for j,k in enumerate(AGE)})
def conductor(t):
    i,f,a=_at('lead',t,'s');q=(a[i]*(1-f)+a[i+1]*f).astype(float);return dict(hands=_hands('lead',t),baton=(q[:3],q[3:]),beat=float(_ages('lead',t)[0]))
