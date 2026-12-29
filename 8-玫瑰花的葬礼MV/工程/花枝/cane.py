"""The one dry rose branch of this film. It has a single, rigid shape; every scene only decides where it stands, how large it is and which way it turns.
No flower and no leaf is left on it: a crooked cane with thorns, two dead side shoots, a bent neck and an empty calyx."""
from wind import *
from functools import lru_cache
import flora
from flora import unit
# centre line in the plane of the bend (x towards the hook, y along the cane), with a little depth. The calyx sits at the last point.
LINE=np.array([(0.,0.,0.),(.020,.10,.004),(.012,.21,.012),(-.026,.33,.010),(-.034,.45,-.006),(-.006,.57,-.014),(.030,.68,-.006),(.034,.79,.008),(.026,.885,.010),(.044,.955,.006),(.088,.992,.002),(.136,.985,.0),(.166,.945,.0),(.176,.895,.0)])
@lru_cache(None)
def shape():
    """Smooth samples: position, distance along the cane, thickness."""
    n=len(LINE);t=np.arange(n);q=np.linspace(0,n-1,220);i=np.clip(q.astype(int),0,n-2);f=(q-i)[:,None];P=np.vstack([2*LINE[0]-LINE[1],LINE,2*LINE[-1]-LINE[-2]]);a,b,c,d=P[i],P[i+1],P[i+2],P[i+3]
    C=.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))];return C,L/L[-1],L[-1]
def at(u):
    C,L,_=shape();return np.stack([np.interp(u,L,C[:,k]) for k in range(3)],-1)
def frame_(P,H,hint):
    """Rotation, scale and origin which bring the root to P and the calyx to H. hint: roughly where the hook points."""
    P,H=np.asarray(P,float),np.asarray(H,float);e=LINE[-1];l=np.linalg.norm(e);D=H-P;L=np.linalg.norm(D);y=D/max(L,1e-9);x=np.asarray(hint,float);x=x-y*(x@y);x/=max(1e-9,np.linalg.norm(x));z=np.cross(x,y)
    c=e/l;s_=np.stack([x,y,z],1);a=np.arctan2(c[0],c[1]);R=np.array([[cos(a),-sin(a),0],[sin(a),cos(a),0],[0,0,1]])          # turns the chord on to +y
    return s_@R,L/l,P
def place(P,H,hint=(1,0,0)):
    M,k,O=frame_(P,H,hint);return lambda q:O+k*(np.asarray(q,float)@M.T)
def draw(s,P,H,hint=(1,0,0),bright=.72,thick=1.,grow=1.,key=9500,calyx=True,under=False):
    """The branch from its root P to its empty calyx H. Returns a function giving points along it."""
    M,k,O=frame_(P,H,hint);w=lambda q:O+k*(np.asarray(q,float)@M.T);n0=len(s.groups[0]);r0=.0112*k*thick
    n=130;u=(np.arange(n)+.5)/n*min(1.,grow);p=at(u);T=unit(at(np.minimum(1.,u+.006))-at(np.maximum(0.,u-.006)));W=np.array([0.,0.,1.]);X=unit(np.cross(T,W));Y=np.cross(T,X);th=np.arange(n)*2.39996
    knot=1.+.30*sum(np.exp(-((u-q)/.012)**2) for q in (.13,.29,.44,.58,.71,.83));r=(1.10-.52*u)*knot*r0/k;R=np.cos(th)[:,None]*X+np.sin(th)[:,None]*Y
    l=np.maximum(2.6*1.20/n,r*3.3);g=flora.lay(s,w(p+R*r[:,None]),R@M.T,(T+.02*R)@M.T,4.,l*k,key,bright);g[:,3]=l*k
    g[:,10]=[flora.code_(min(1.,1.55*a/b),max(.02,.92*a/b)) for a,b in zip(r,l)];g[:,11]=3.
    # thorns, all bent downwards the way rose thorns are
    m=17;v=np.linspace(.05,.86,m)+.018*np.sin(5.*np.arange(m));v=v[v<grow];m=len(v);a=np.arange(m)*2.4+.6;p=at(v);T=unit(at(v+.004)-at(v-.004));X=unit(np.cross(T,W));Y=np.cross(T,X);R=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y;q=(.020+.007*np.sin(3.1*np.arange(m)))*(1.1-.4*v)
    if m:
        g=flora.lay(s,w(p+R*((1.10-.52*v)*r0/k+.40*q)[:,None]),np.cross(R,T)@M.T,(R-.42*T)@M.T,4.,q*k,key+1,bright*1.15);g[:,3]=q*k;g[:,10]=flora.code_(.30);g[:,11]=3.
    # two dead side shoots, broken off short
    for j,(v,ang,le) in enumerate(((.44,1.15,.150),(.71,-.95,.105))):
        if grow<v:continue
        p=at(np.array([v]))[0];d=np.array([sin(ang),cos(ang),.30*(-1)**j]);d/=np.linalg.norm(d);e=np.array([sin(ang*.55),cos(ang*.55),.10])
        flora.stalk(s,[w(p),w(p+d*le*.38),w(p+d*le*.72+.05*le*e),w(p+d*le*.92+.22*le*e)],.0052*k*thick,1.,22,key+4+j,4.,bright*.92)
    if calyx and grow>=1:
        c=at(np.array([1.]))[0];ax=unit(at(np.array([1.]))[0]-at(np.array([.975]))[0])[0];X=unit(np.cross(ax,W))[0];Y=np.cross(ax,X);n=5;a=np.arange(n)*tau/n+.3;R=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y;q=np.array([.050,.043,.052,.046,.040])
        flora.lay(s,w(c-ax*.004)[None],(X@M.T)[None],(ax@M.T)[None],4.,np.array([.020*k]),key+8,bright)[:,10]=flora.code_(.95,.30)          # the swollen hip under the lost flower
        g=flora.lay(s,w(c+ax*.006+R*(.017+.30*q[:,None])),(R*.80-ax*.35)@M.T,(R*np.array([.42,.62,.34,.50,.74])[:,None]+ax*.80)@M.T,6.,q*k,key+9,.62);g[:,3]=q*k;g[:,10]=flora.code_(.36);g[:,11]=3.
    if under:
        G=s.groups[0][n0:];del s.groups[0][n0:];s.under=(getattr(s,'under',None) or [])+[np.asarray(g) for g in G]
    return lambda v:w(at(np.atleast_1d(np.asarray(v,float))))
