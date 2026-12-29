"""A single crossing in the second fireworks shot. Time in seconds from its cut."""
import numpy as np
from functools import lru_cache
from wind import S, V, mix, seeds, tau
from act1 import fireworks

# Each row gives pelvis, breastbone, crown, two hands, two toes in stage XY.
# The nearer dancer passes in a split leap. The far dancer folds into a low
# sweep. The hand which leads on approach trails after the crossing.
_B = np.array([
[1.9, -1.16,.83,-1.08,1.29,-1.06,1.63, -.78,.84,-1.72,1.64,-.66,.04,-1.44,.06],
[2.9, -.96,.87,-.86,1.33,-.81,1.68, -.30,1.03,-1.52,1.49,-.48,.04,-1.38,.04],
[3.56,-.77,.87,-.635,1.31,-.56,1.67, -.017,1.26,-1.29,1.23,-.44,.04,-1.33,.04],
[4.04,-.72,.89,-.61,1.37,-.55,1.70, -.017,1.54,-1.28,.99,-.44,.04,-1.28,.04],
[4.53,-.83,.74,-.69,1.18,-.61,1.52, -.19,1.53,-1.32,.89,-.44,.04,-1.28,.04],
[4.85,-.79,.88,-.71,1.36,-.65,1.70, -.24,1.84,-1.39,1.29,-.46,.47,-1.22,.04],
[5.22,-.53,1.32,-.42,1.78,-.39,2.10, .14,2.08,-1.09,1.61, .10,1.291,-1.29,.82],
[5.56, .00,1.54, .11,1.99, .18,2.32, .74,2.20,-.61,1.89, .98,1.37,-.97,1.35],
[5.90, .53,1.30, .63,1.76, .76,2.06, 1.26,1.94,-.07,1.65, 1.20,.59,-.38,1.286],
[6.23, .89,.80,1.02,1.25,1.16,1.55, 1.58,1.54, .36,1.19, 1.19,.04, .06,.62],
[6.57, .95,.77,1.04,1.22,1.12,1.54, 1.62,1.33, .42,.92,1.19,.04, .43,.04],
[7.01, .89,.85, .85,1.33, .76,1.65,1.43,1.54, .45,.84,1.19,.04, .43,.04],
[7.55, .77,.79, .52,1.19, .35,1.49,1.21,1.48,-.138,.97,1.19,.04, .32,.04],
[7.98, .72,.72, .43,1.08, .23,1.36,1.12,1.41,-.23,.74,1.19,.04, .26,.04],
[8.79, .73,.69, .39,1.03, .19,1.28,1.09,1.31,-.25,.68,1.19,.04, .26,.04]])
_R = np.array([
[1.9,1.09,.91,1.04,1.36, .96,1.68, .64,.92,1.57,1.77,.79,.04,1.48,.04],
[2.9,.95,.87,.84,1.31,.79,1.63, .32,1.04,1.41,1.65,.54,.04,1.41,.04],
[3.56,.75,.85,.63,1.31,.55,1.64, .017,1.26,1.23,1.44,.44,.04,1.29,.04],
[4.04,.72,.90,.61,1.37,.56,1.71, .017,1.54,1.22,1.23,.44,.04,1.23,.08],
[4.53,.77,.71,.66,1.16,.54,1.46, .23,1.47,1.28,.91,.44,.04,1.23,.04],
[4.85,.72,.51,.52,.86,.38,1.124, .16,.54,1.13,.82,.35,.04,1.24,.04],
[5.22,.56,.32,.24,.565,.035,.79, -.16,.23, .82,.657,.03,.04,1.24,.04],
[5.56, .0,.35,-.36,.58,-.61,.80,-.91,.34, .32,.69,-.49,.04,.86,.04],
[5.90,-.57,.40,-.83,.75,-1.00,1.02,-1.40,.59,-.23,.67,-.84,.04,.25,.04],
[6.23,-.90,.61,-1.04,1.03,-1.09,1.33,-1.55,.82,-.54,1.11,-1.12,.04,-.22,.04],
[6.57,-.94,.83,-.82,1.28,-.69,1.59,-1.45,1.01,-.21,1.32,-1.12,.04,-.47,.04],
[6.99,-.88,.83,-.69,1.24,-.55,1.54,-1.33,1.02,-.055,1.15,-1.12,.04,-.47,.04],
[7.40,-.93,.74,-.83,1.19,-.79,1.48,-1.40,.92,-.283,.92,-1.12,.04,-.47,.04],
[7.88,-1.01,.62,-.96,1.06,-.92,1.35,-1.53,.81,-.48,.66,-1.12,.04,-.47,.04],
[8.79,-1.11,.42,-1.09,.86,-1.12,1.16,-1.65,.68,-.61,.41,-1.17,.04,-.51,.04]])

def _joint(t,track):
    # Monotone Hermite with no overshoot at the waterline.
    i = np.searchsorted(track[:,0],t).clip(1,len(track)-1)
    a,b = track[i-1:i+1]
    h = b[0]-a[0]
    w = np.clip((t-a[0])/h,0.,1.)
    def slope(j):
        if j==0 or j==len(track)-1:
            return 0.
        q = np.diff(track[j-1:j+2],axis=0)
        p,r = q[:,1:]/q[:,:1]
        return np.divide(2*p*r,p+r,out=np.zeros_like(p),where=p*r>0)
    return (mix(a[1:],b[1:],w*w*(3-2*w))
            + h*w*(1-w)*((1-w)*slope(i-1)-w*slope(i))).reshape(-1,2)

def _unit(p):
    return p/max(1.e-9,np.linalg.norm(p))

@lru_cache(None)
def _sample(n,col):
    g=np.random.default_rng(462+col)
    order=g.permutation(n)
    step=np.rint(np.cumsum([0,31,4,10,10,10,15,15,5])*n*.01).astype(int)
    return order,tuple(slice(i,j) for i,j in zip(step,step[1:]))

def _body(t,col,n):
    xy=_joint(t,(_B,_R)[col])
    side=1.-2.*col
    flight=S(4.03,5.15,t)*(1-S(5.91,6.89,t))
    lane=.07+.248*flight
    joined=S(2.98,3.55,t)*(1-S(4.04,4.56,t))
    depth=side*np.array([lane,lane,lane, lane*(1-joined)+.044*joined,lane+.07,lane+.10,lane-.10])
    hip,shoulder,crown,hand,arm,toe,heel=np.column_stack((xy,depth))
    up=_unit(crown-hip)
    axis=side*np.array([up[1],-up[0],0.])
    spine=shoulder-hip
    neck=shoulder+.125*up
    out=np.empty((n,3))
    order,sections=_sample(n,col)
    (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,195+col)
    def tube(index,A,B,width,C=None):
        z=sections[index]
        p=a[z]
        u=p[:,None]
        P=mix(A,B,u)
        if C is not None:
            P+=4*u*(1-u)*C
        r=np.interp(p,np.linspace(0.,1.,len(width)),width)
        # Volumetric clouds of individual petals, with sparse flyaway tips.
        radial=(.52+.34*e[z]+.88*k[z]**9)*r
        theta=b[z]*tau+.75*t+.41*np.sin(3*t+c[z]*tau)
        tangent=_unit(B-A)
        right=_unit(np.cross(tangent,[0,0,1.]))
        out[z]=P+np.outer(radial*np.cos(theta),right)+np.outer(radial*np.sin(theta),np.cross(right,tangent))
    tube(0,hip-.066*up,shoulder+.037*up,[.078,.126,.092,.088,.108,.148,.075],-.036*axis)
    tube(1,shoulder,neck+.043*up,[.059,.041,.046])
    tube(2,neck,crown,[.014,.078,.092,.079,.014])
    step=S(4.64,5.32,t)*(1-S(5.82,6.40,t))
    bow=S(4.32,5.08,t)*(1-S(5.76,6.56,t))
    for i,direction in enumerate((1.,-1.)):
        A=shoulder+axis*.099*direction
        B=(hand,arm)[i]
        # Round the elbows on approach and let them unfold in flight.
        curve=V(-.035*side,-.042-.081*(1-step),.084*direction)
        if i==1:
            curve*=1-.63*S(6.48,7.32,t)
        tube(3+i,A,B,[.055,.052,.039,.033,.029,.020],curve)
        H=hip+axis*.068*direction
        T=(toe,heel)[i]
        shift=T-H
        flex=np.sqrt(max(0.,.85**2-np.dot(shift,shift)))*.40
        K=(T+H)*.5+flex*_unit(V(-shift[1]*side,shift[0]*side,.64*direction))
        if col:
            K=mix(K,mix(H,T,.53)+V(-.115,.184 if not i else -.094,.081*direction),bow)
        joint=K-mix(H,T,.5)
        tube(5+i,H,T,[.078,.069,.044,.048,.041,.029,.012],joint)
    z=sections[-1]
    a0=tau*b[z]+1.84*t
    r=.079+(.239 if col else .074)*c[z]
    out[z]=hip+np.outer(np.cos(a0)*r,axis)-np.outer(.033+.16*c[z]*(1.-.67*step),up)+np.outer(np.sin(a0)*r,[0,0,1])
    drift=.004+.011*f+.040*h**8
    out+=drift[:,None]*np.stack([xx+.58*np.sin(3*t+tau*j),yy,zz],1)
    # Preserve the dividing plane right at the joined fingertips.
    z=sections[3]
    out[z,0]=mix(out[z,0],-side*np.maximum(.008,-side*out[z,0]),joined)
    out[z,2]=mix(out[z,2],side*np.maximum(.036,side*out[z,2]),joined)
    return out[order]

def _wind(t,col,n,leaving):
    (a,b,c,d,e,f,g,h,j,k),(x,y,z,w)=seeds(n,129+col)
    side=(1.-2.*col) if leaving else (2.*col-1.)
    theta=t*(1.94+e*.37)+tau*c+3.5*b
    trailing=a**3
    radial=.13+.38*b+.038*x
    if leaving:
        settle=S(7.26,11.67,t)
        cx=1.09-.19*settle if col else .94-.48*settle
        cy=.85-.68*settle if col else .96-.21*settle
        rx=.82 if col else .69
        ry=.58-.46*settle if col else .72
    else:
        settle=S(0.,2.83,t)
        cx=1.32-.28*settle
        cy=.91-.19*np.sin(t*1.82+col*2.35)
        rx=.91
        ry=.78
    dx=radial*np.cos(theta)*rx
    dy=radial*np.sin(theta)*ry
    extent=1.05 if leaving else 1.03
    xx=side*(cx+dx+extent*trailing)
    # A little room between the opposing currents, even after the bow.
    layer=(cy+dy+trailing*(.35*np.sin(2.3*trailing+t)+.082*x))
    if leaving and col:
        layer=cy+(layer-cy)*(1.-.84*settle)+.031*y
    return np.stack([xx,layer,.19*z+.135*np.cos(2.*theta)+.09*side],1)

def dance(s,t):
    fireworks(s,t,2)
    v=s.ft
    high=S(4.1,5.39,v)*(1.-S(5.80,6.95,v))
    fall=S(7.28,11.708,v)
    s.look((.43*np.sin(.55*v-.9),1.19-.28*fall+.48*high,4.14+.42*high-.32*fall),
           (0.,.976+.169*high-.386*fall,0.),36.8,.00142,.0023)
    s.power=.93
    s.gilt=.52
    s.ex=.95
    n=2480
    for col in (0,1):
        (_,b,c,d,e,*_),_=seeds(n,129+col)
        formed=S(1.19+.91*b,2.76+.63*b,v)
        dissolve=S(7.72+.59*e+.36*(1-col),9.28+.92*e+.49*(1-col),v)
        phase=formed*(1.-dissolve)
        points=_body(v,col,n)
        cloud=_wind(v,col,n,v>5.55)
        P=mix(cloud,points,phase[:,None])
        # Hands remain for the first phrase. In the crossing, their profiles
        # break into two countercurrents, separated by a band of reflected sky.
        (xx,yy,zz,ww)=seeds(n,129+col)[1]
        side=1.-2.*col
        fallaway=S(4.02,5.10,v+.24*d)*(1.-S(6.15,7.41,v-.19*d))
        dx=side*(-.92+1.84*S(4.39,6.82,v)) + .58*np.tanh(xx)+.095*zz-side*.82*b**3
        theta=tau*c+4.23*v+3.54*dx
        radius=(.065+.218*c)*(.85-.32*np.tanh(abs(xx)))*(.97-.68*b**3)
        plume=np.stack([dx, 1.02+side*(.475+.297*np.cos(2.26*dx-side*.6)+.41*b**2)+radius*np.sin(theta)+.051*yy,
                        .12*side+radius*np.cos(theta)+.111*zz],1)
        fuzz=.014+.015*e+.121*c**4
        P+=np.stack([fuzz*xx,.86*fuzz*yy,fuzz*zz],1)*phase[:,None]
        P=mix(P,plume,fallaway[:,None])
        radius=mix(.029,.022,phase)
        P[:,1]=np.maximum(.031,P[:,1])
        s.petals(P,col,radius,129+col,bright=1.04,spin=.52,spread=.41,metal=.85)
    s.ring(-.6,0.,v-4.82)
    s.ring(.6,.07,v-6.82)
    s.ring(-.98,-.09,v-10.43,.64)
    return s

