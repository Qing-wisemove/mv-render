"""Collision pass for airborne leaves, run in the render process only."""
import ctypes as C
import numpy as np
from pathlib import Path
SOLVE=None
meter=np.zeros(4,'f')
def install():
    global SOLVE
    if SOLVE:return
    lib=C.CDLL(str(Path(__file__).resolve().with_name("contact.so")))
    SOLVE=lib.keepapart
    SOLVE.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_float,C.c_int,C.c_int,C.c_void_p]
    SOLVE.restype=None
def solid(s,A,B,quality=3):
    if len(B)==0:return B
    install()
    B=np.ascontiguousarray(B,dtype='f4')
    blocks=[[*s.eye,getattr(s,'keep',.148)]]
    if s.drop is not None:
        pos,r,aspect=s.drop
        blocks.append([*pos,r*max(1,aspect)+.012])
    if len(A) and not 97.031<=s.t<105.812:
        x=A[A[:,10]>=0];blocks.extend(np.column_stack([x[:,:3],x[:,3]*1.25+.009]).tolist())
    for b in getattr(s,'guards',()):blocks.append(b)
    blocks=np.array(blocks,'f4')
    if 132.155<=s.t<143.863:
        # A swarm is deliberately dense inside the hand. Give the leaves room
        # in depth while keeping the silhouette and the wrist formation.
        B[:,3]*=.855
    elif len(B)>2400:B[:,3]*=.965
    elif s.t<189.65:B[:,3]*=.972
    SOLVE(B.ctypes.data,len(B),blocks.ctypes.data,len(blocks),.002 if s.water else -999.,int(s.bridge and not getattr(s,'open_span',False)),quality,meter.ctypes.data)
    return B

# Preserve petal identity through the shutter. Smooth only separation offsets
# and contact radii. The authored motion and the two keepsakes remain exact.
from functools import lru_cache
import bisect
@lru_cache(32)
def solved(frame):
    import story
    s=story.shot(frame/48.)
    a,b=s.batches()
    c=solid(s,a,b.copy(),4)
    c[:,:3]-=b[:,:3]
    c[:,3]=c[:,3]/np.maximum(b[:,3],1.e-7)
    return c,b[:,:3].copy()
@lru_cache(18)
def stageA(frame):
    import story
    i=bisect.bisect_right(story.CUTS,frame/48.)-1
    lo,hi=story.CUTS[i:i+2]
    at,p=solved(frame)
    if not len(p):return at[:,:4]
    tot=at[:,:4]*5.; wt=np.full((len(at),1),5.,'f')
    for j in (-4,-3,-2,-1,1,2,3,4):
        if not lo<=(frame+j)/48.<hi:continue
        v,q=solved(frame+j)
        if len(p)!=len(q):continue
        use=(5-abs(j))*np.maximum(0.,1.-np.sum((p-q)**2,1)*12.)[:,None]
        tot+=v[:,:4]*use;wt+=use
    return tot/wt
@lru_cache(16)
def limit(frame):
    import story
    s=story.shot(frame/48.)
    a,b=s.batches()
    q=stageA(frame)
    b[:,:3]+=q[:,:3];b[:,3]*=q[:,3]
    # Project onto the remaining available diameter and take its lower
    # envelope over time so a passing neighbour cannot make a leaf blink.
    return solid(s,a,b,0)[:,3]
def exposure(s,a,b):
    import story
    frame=round(s.t*48)
    if not len(b):return b
    index=bisect.bisect_right(story.CUTS,s.t)-1
    lo,hi=story.CUTS[index:index+2]
    q=stageA(frame)
    b[:,:3]+=q[:,:3]
    size=limit(frame).copy()
    for j in (-5,-4,-3,-2,-1,1,2,3,4,5):
        if not lo<=(frame+j)/48.<hi:continue
        v=limit(frame+j)
        if len(v)==len(size):
            size=np.minimum(size,v+.0032*abs(j))
    b[:,3]=size
    return solid(s,a,b,0)
