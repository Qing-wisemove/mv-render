"""Letting a hanging scroll fall open. The roll at the foot is a cylinder rolling down its own paper: a = g / (1 + I / m r^2) = 2/3 g,
held back by air and by the curl of the paper. At full length the paper snaps taut while the roll is still spinning, so it climbs
back a little and drops again, less each time. The snap sets the whole length swinging like a pendulum that dies away."""
import math
import numpy as np
G=9.81;LMAX=1.184;L0=.105;R0=.0125;TH=.00085      # length, what hangs out while tied, bare roller, thickness of paper and mounting
FALL=20/21                                          # one beat at 63 bpm: from the release to the snap
def radius(L):return math.sqrt(R0*R0+max(LMAX-L,0)*TH/math.pi)
def run(c,T=7.,dt=1/2400,rest=(.46,.40,.34,.28)):
    L,v,t,hit,k=L0,0.,0.,[],0;out=[]
    while t<T:
        out.append((t,L,v));r=radius(L);curl=.9*(1-L/LMAX);a=2/3*G-curl-c*v if L<LMAX else 0.;v+=a*dt;L+=v*dt;t+=dt
        if L>=LMAX and v>0:
            hit.append((t,v));L=LMAX;e_=rest[k] if k<len(rest) else 0.;k+=1;v=-v*e_
            if -v<.05:v=0.;L=LMAX;out.append((t,L,v));break
    return np.array(out),hit
def solve():
    a,b=0.,40.
    for _ in range(40):
        c=(a+b)/2;h=run(c)[1][0][0]
        if h<FALL:a=c
        else:b=c
    return c
C=solve();PATH,HITS=run(C)
def length(t):
    if t<=0:return L0
    if t>=PATH[-1,0]:return LMAX
    return float(np.interp(t,PATH[:,0],PATH[:,1]))
W0=math.sqrt(G/(LMAX*.93));Z_=.115                   # pendulum with its weight near the foot, damping ratio
def swing(t):
    """angle fore and aft in radians: the falling roll hangs in front of the paper, so the snap throws the foot backwards"""
    q=0.
    for h,v in HITS:
        if t>h:u=t-h;wd=W0*math.sqrt(1-Z_*Z_);q+=.052*v/HITS[0][1]*math.exp(-Z_*W0*u)*math.sin(wd*u)
    return q
def ripple(t,s):
    """the shock running up the paper from the foot, quickly spent"""
    h=HITS[0][0]
    if t<=h:return 0*s
    u=t-h;return .0085*math.exp(-3.4*u)*np.sin(2*math.pi*(s/LMAX*1.5+u*2.6))*np.sin(math.pi*np.clip(s/LMAX,0,1))
if __name__=='__main__':
    print('drag %.2f'%C,'snap at %.3f s, speed %.2f m/s'%HITS[0]);print('rebounds, mm:',[round(1000*(LMAX-PATH[(PATH[:,0]>a[0])&(PATH[:,0]<b[0]),1].min()),1) for a,b in zip(HITS,HITS[1:])],'at',[round(h[0],3) for h in HITS]);print('at rest after %.2f s; pendulum period %.2f s'%(PATH[-1,0],2*math.pi/W0));print('roll radius tied %.1f mm, open %.1f mm'%(1000*radius(L0),1000*radius(LMAX)))
