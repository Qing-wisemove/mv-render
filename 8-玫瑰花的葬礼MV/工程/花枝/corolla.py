"""A garden rose from ordered broad petals, for Shot.groups[0]."""
from functools import lru_cache
from math import atan2, hypot, tau
import numpy as np
GOLD=2.39996323
@lru_cache(maxsize=128)
def _petals(N,key):
    rng=np.random.default_rng(key)
    i=np.arange(N)
    rows=np.stack([GOLD*i+rng.uniform(-.09,.09,N),rng.uniform(.05,.95,N),rng.uniform(.93,1.08,N),i+64.*N],1)
    rows=np.vstack([rows,(0.,.2,.4,63.)]).astype('f8')
    rows.flags.writeable=False
    return rows
def rows(g):
    """0 for the innermost petal, 1 for the outermost."""
    c=(-g[:,10]+.5).astype('i');i=c&63
    return np.where(i==63,0.,i/np.maximum(1.,((c>>6)&63)-1.))
def cap(g):return ((-g[:,10]+.5).astype('i')&63)==63
def flower(s,p,col,radius,normal=(0,1,0),turn=0.,openness=1.,loose=0.,
           key=48,bright=.95,n=188,hole=0.):
    """Add one complete layered rose, or an open cup if hole > 0."""
    if radius <= .0001 or n <= 0:
        return
    x,y,z = map(float,normal)
    if abs(x)+abs(y)+abs(z) < 1.e-10:
        raise ValueError('flower normal must be nonzero')
    N = int(min(44,max(18,round(13+1.45*np.sqrt(n)))))
    # 11 bits for the empty centre. The packed integer fits float32 exactly.
    # Round outward to preserve the requested clearance.
    cut = int(np.ceil(min(.80,max(0.,hole))*2048.))
    tab = _petals(N,int(key))
    if cut:tab=tab[:-1]
    # Gentle release opens the lips together rather than jittering each base.
    opened = min(1.,max(0.,openness+.34*min(.2,max(0.,loose))))
    dst=np.empty((len(tab),12),'f4')
    dst[:,:3]=p
    dst[:,3]=radius
    dst[:,4]=atan2(x,z)
    dst[:,5]=atan2(y,hypot(x,z))
    dst[:,6]=tab[:,0]+float(turn)
    dst[:,7]=col
    dst[:,8]=tab[:,1]
    dst[:,9]=tab[:,2]*bright
    dst[:,10]=-(tab[:,3]+4096*cut)
    if not cut:dst[-1,10]=-63.
    # Metal response and openness share a continuous positive parameter.
    dst[:,11]=.39+.16*opened
    s.groups[0].append(dst)
    return dst
