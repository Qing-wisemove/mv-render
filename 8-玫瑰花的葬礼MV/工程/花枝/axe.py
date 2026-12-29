"""离散 · 浮弦。Local XY is the soundboard, +Z is the playing side.
One continuous, reversible beat clock drives the blue plectrum and all six wires.
"""
import numpy as np
from functools import lru_cache
from math import pi, sin, cos, tau
from wind import V, S, mix, seeds

_BRIDGE=.443
_NUT=2.711
_Z=.166
_PIVOT=V(0.,.751,.0)
_CENTRE=V(.458,.978,-.076)
_FRONT=V(0.,0.,1.)
_UP=V(0.,1.,0.)
_SIDE=V(1.,0.,0.)
_HITS=np.array([0.,.625,1.,1.5,2.,2.75,3.,3.5])
_GAIN=np.array([1.0,.536,.953,.607,1.,.639,1.093,.647])
_STRINGS=np.linspace(-1.,1.,6)

def vec(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)

def unit(x):
    return x/np.maximum(1.e-12,np.linalg.norm(x,axis=-1,keepdims=True))

def bez(p,a,b,q):
    t=np.linspace(.0,1.,33,endpoint=False)[:,None]
    return p*(1.-t)**3+3.*t*(1.-t)**2*a+3.*t*t*(1.-t)*b+t**3*q

@lru_cache(None)
def outline():
    # Unequal horns, a deep treble cut and a low rounded bout.
    path=[
     ((0.,.023),(-.235,.022),(-.503,.099),(-.543,.37)),
     ((-.543,.37),(-.581,.581),(-.395,.707),(-.383,.842)),
     ((-.383,.842),(-.364,.989),(-.553,1.036),(-.477,1.28)),
     ((-.477,1.28),(-.458,1.354),(-.391,1.371),(-.372,1.292)),
     ((-.372,1.292),(-.352,1.105),(-.201,.976),(-.115,1.067)),
     ((-.115,1.067),(-.055,1.127),(-.041,1.205),(.102,1.201)),
     ((.102,1.201),(.183,1.051),(.259,1.116),(.302,1.295)),
     ((.302,1.295),(.351,1.465),(.408,1.624),(.479,1.572)),
     ((.479,1.572),(.584,1.444),(.543,1.179),(.454,.983)),
     ((.454,.983),(.332,.714),(.498,.707),(.551,.487)),
     ((.551,.487),(.625,.159),(.317,.012),(0.,.023))]
    contour=np.vstack([bez(*np.asarray(points)) for points in path])
    p=np.vstack((contour,contour[:1]))
    lengths=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    return p,lengths/lengths[-1]

def border(count):
    p,lengths=outline()
    v=np.arange(count)/count
    x,y=[np.interp(v,lengths,col) for col in p.T]
    b=vec(x,y,0.)
    tangent=unit(np.roll(b,-1,axis=0)-np.roll(b,1,axis=0))
    outward=np.cross(_FRONT,tangent)
    return b,outward,tangent

def carpet(step):
    p,_=outline()
    i,j=np.meshgrid(np.arange(-15,16),np.arange(36))
    x=(i+.5*(j%2)).ravel()*step
    y=j.ravel()*step*.836+.042
    keep=np.zeros(len(x),bool)
    for (a,b),(c,d) in zip(p,p[1:]):
        if b!=d:keep^=((b>y)!=(d>y))&(x<(c-a)*(y-b)/(d-b)+a)
    return x[keep],y[keep]

def add(q,p,n,t,r,b,m,cup=.87):
    p=np.atleast_2d(p)
    a=np.empty((len(p),13))
    a[:,:3]=p
    a[:,3:6]=unit(np.broadcast_to(n,p.shape))
    a[:,6:9]=unit(np.broadcast_to(t,p.shape))
    a[:,9]=r;a[:,10]=b;a[:,11]=m;a[:,12]=cup
    q.append(a)

def studs(q,p,r,n=8,bright=1.68,gilt=.992):
    a=np.arange(n)*tau/n
    d=vec(np.cos(a),np.sin(a),.0)
    add(q,p+d*r*.737,_FRONT+.33*d,d,r*.406,bright,gilt,.49)
    add(q,p+_FRONT*.005,_FRONT,_UP,r*.569,.207,.172,.39)

def row(q,p,v,n,r,b,m):
    add(q,np.linspace(p,v,n),_FRONT,np.subtract(v,p),r,b,m,.42)

def bloom(q,x,y,z,r,layers):
    for k,n in enumerate(layers):
        u=(k+.5)/len(layers)
        a=np.arange(n)*tau/n+2.394*k
        d=vec(np.cos(a),np.sin(a),0.)
        side=np.cross(_FRONT,d)
        rim=1.-.47*u
        center=V(x,y,z)+d*(r*(.072+.67*u))+.018*rim*_FRONT
        leaf=d+.29*side+_FRONT*(1.33-.97*u)
        facing=_FRONT*.707-(d+.196*side)*(.979-.719*u)
        add(q,center,facing,leaf,r*(.208+.091*u),.563+u*.626+.174*np.cos(3*a),.074+.121*(1.-u),1.19)

def soundboard(q):
    for front,step in [(True,.053),(False,.09)]:
        x,y=carpet(step)
        radial=np.hypot(x-.262,y-.489)
        a=np.arctan2(y-.489,x-.262)
        # Petal whorls curl clockwise out of the carved rose, then darken
        # into a black cherry sunburst under the rim.
        f=.47+.413*np.cos(a*2.174-11.13*radial)**4+.229*np.sin(29*y-8*x)**6
        b=f*(.23+.96*S(.561,.267,np.abs(x)))*S(-.062,.223,y)
        z=.063+.013*np.cos(5.71*y)*np.cos(4.64*x) if front else -.049
        p=vec(x,y,z)
        n=vec(.234*np.cos(a),.21*np.sin(a),1. if front else -1.)
        t=vec(np.sin(.52-a),np.cos(a-.52),.067)
        add(q,p,n,t,step*.941,b if front else .327,.036 if front else .061,1.06)
    # Four parallel courses: ebony sides, a lacquer-red bevel
    # and an unbroken gold fillet on the front lip.
    for n,z,d,r,lum,foil,tilt in [(117,-.053,.0,.053,.16,.081,-.2),
             (127,.007,.0,.052,.193,.083,.11),(148,.051,.005,.038,.316,.126,.46),
             (202,.092,.008,.017,1.786,.996,3.64)]:
        p,N,T=border(n)
        add(q,p+z*_FRONT-d*N,N+_FRONT*tilt,T,r,lum,foil,.535)
    # A recessed black scratch plate and raised rose, not a round sound hole.
    for x in np.arange(-.306,-.119,.039):
        y=np.linspace(.513+.42*abs(x),.953+.376*x,8)
        add(q,vec(x+.024*np.sin(11.*y),y,.102),_FRONT,_UP,.034,.094,.032,.51)
    for sign in [-1,1]:
        v=np.linspace(0.,1.,49)
        a=sign*(1.05+6.14*v)
        r=(.236-.168*v)
        p=vec(.276+np.cos(a)*r,.513+np.sin(a)*r*1.205,.105+v*.008)
        add(q,p,_FRONT,np.gradient(p,axis=0),.016-.007*v,1.354,.958,.55)
    bloom(q,.273,.498,.115,.159,[5,8,11,14,17])
    for x,y,r in [(-.312,.343,.056),(-.214,.231,.047),(-.338,.48,.044)]:
        studs(q,V(x,y,.118),r,10)
        row(q,(x-.011,y-.008,.134),(x+.014,y+.011,.134),3,.008,1.69,.941)
    p=V(-.261,.675,.123)
    studs(q,p,.041)
    row(q,p,p+V(.027,.078,.029),6,.014,1.543,.963)

def neckradius(y):
    return .121-.033*(y-1.018)/(_NUT-1.018)

def fingerboard(q):
    for back in (True,False):
        y=np.linspace(1.037,_NUT,30 if back else 42)
        for x in ([-.612,0.,.612] if back else [-.751,-.248,.248,.751]):
            p=vec(neckradius(y)*x,y,.093 if not back else -.021)
            add(q,p,(.16*x,0.,-1. if back else 1.),_UP,.049 if back else .037,
                (.318 if back else .094)+.043*np.cos(17*y),.041,.464)
    for d in [-1.,1.]:
        y=np.linspace(1.067,_NUT,36)
        add(q,vec(d*neckradius(y),y,.038),(d,0.,.06),_UP,.046,.216,.094,.962)
        y=np.linspace(1.061,_NUT,65)
        add(q,vec(d*neckradius(y),y,.111),(d*.44,0.,1.),_UP,.017,1.53,.987,.393)
    # Equal-tempered fret positions; paired diamonds at the octave.
    frets=_BRIDGE+(_NUT-_BRIDGE)*2.**(-np.arange(23)/12.)
    for j,y in enumerate(frets):
        w=neckradius(y)
        row(q,(-w,y,.119),(w,y,.119),9,.014 if j else .018,1.176 if j else 1.674,.921)
        if j not in (3,5,7,9,12,15,17,19,21):continue
        for x in ([-.037,.037] if j==12 else [0.]):
            a=np.arange(4)*pi*.5
            d=vec(.012*np.cos(a),.015*np.sin(a),0.)
            add(q,V(x,(frets[j-1]+y)*.5,.117)+d,_FRONT,d,.013,1.541,.852,.371)
    # Crown taper and six gold tuners, three on each side.
    y=np.linspace(_NUT,3.182,14)
    r=np.interp(y,[_NUT,2.812,3.066,3.182],[.089,.137,.119,.027])
    for j in np.linspace(-.756,.756,5):
        add(q,vec(j*r,y,.057),_FRONT,_UP,.039,.257+.356*j*j,.119)
        add(q,vec(j*r,y,-.011),-_FRONT,_UP,.039,.235,.139)
    for d in (-1.,1.):
        v=np.linspace(_NUT,3.168,21)
        add(q,vec(d*np.interp(v,y,r),v,.086),(d*.243,0.,1.),_UP,.017,1.614,.992,.5)
        for j in range(3):
            h=2.812+.117*j
            x=d*(.083-.014*j)
            row(q,(x,h,.03),(.193*d,h,.03),5,.022,1.392,.989)
            studs(q,V(x,h,.118),.036,7)
            studs(q,V(.191*d,h,.046),.038,7)
    bloom(q,.0,3.123,.088,.068,[5,7])

def hardware(q):
    for y in (.639,.948):
        for h in (y-.063,y+.063):
            row(q,(-.141,h,.129),(.141,h,.129),12,.015,1.521,.987)
        for x in (-.141,.141):
            row(q,(x,y-.061,.13),(x,y+.061,.13),6,.015,1.432,.954)
        for dy in (-.026,.026):
            row(q,(-.113,y+dy,.118),(.113,y+dy,.118),8,.034,.085,.003)
            add(q,vec(_STRINGS*.083,y+dy,.144),_FRONT,_SIDE,.012,1.466,.863,.443)
    for y in (_BRIDGE-.038,_BRIDGE+.03):
        row(q,(-.137,y,.118),(.137,y,.118),10,.024,1.038,.98)
    for d in [-1.,1.]:studs(q,V(.138*d,_BRIDGE,.143),.035,7)
    for x in _STRINGS*.088:
        row(q,(x,_BRIDGE-.016,.145),(x,_BRIDGE+.021,.145),3,.015,1.546,.979)
        add(q,(x,_BRIDGE-.014,.157),_FRONT,_UP,.008,.114,.016)

@lru_cache(None)
def model():
    parts=[]
    soundboard(parts)
    fingerboard(parts)
    hardware(parts)
    return np.concatenate(parts)

def _rotation(t,B,pose):
    # Local tilt and recoil precede the supplied parent pose. All children
    # share the pivot, including the string pins and the sweeping blue braid.
    kick=np.exp(-5.14*(B%1.))*sin((B%1.)*pi*2.)
    th=.693+.014*sin(1.31*t)-.019*kick
    a=.009*sin(1.62*t)+.012*kick
    c,h=cos(th),sin(th)
    u,v=cos(a),sin(a)
    R=np.array([[c,-h*u,h*v],[h,c*u,-c*v],[0.,v,u]])
    A=np.eye(4) if pose is None else np.asarray(pose,dtype=float)
    scale=np.linalg.norm(A[:3,1])
    center=_CENTRE+V(.009*sin(1.673*t),.012*cos(2.107*t)-.008*kick,-.004*kick)
    axis=A[:3,:3]@R/max(scale,1.e-12)
    origin=A[:3,3]+A[:3,:3]@center-scale*(axis@_PIVOT)
    return axis,origin,scale

def _place(p,frame):
    R,O,k=frame
    return (p@R.T)*k+O

def _emit(s,q,col,key,frame,grow,flare):
    n=len(q)
    (a,b,c,d,e,f,g,h,i,j),_=seeds(n,key)
    P=q[:,:3]
    N=q[:,3:6]
    T=q[:,6:9]
    alpha=1.
    if grow<1.:
        # Each leaf has a permanent birth order. Dissolution is the reverse
        # path, with no reshuffle on a repeated shutter sample.
        open_=S(.12*a+.27*np.clip(P[:,1]/3.22,.0,1.),.595+.28*b+.095*h,grow)
        u=1.-open_
        theta=3.33*P[:,1]+tau*d+2.91*u
        P=_PIVOT+(P-_PIVOT)*vec(1.-.19*u,1.-.224*u,1.-.561*u)
        P=P+vec(np.sin(theta)*.178,.105*np.cos(theta),.053*np.cos(theta+f))*u[:,None]
        alpha=open_**.739
        N=unit(N+vec(np.sin(theta),.64*np.cos(theta*.7),2.*d-1.)*u[:,None])
        T=T+vec(np.sin(e*tau),np.cos(e*tau),np.cos(theta))*u[:,None]
    R,O,k=frame
    Q=_place(P,frame)
    N=N@R.T
    T=T@R.T
    az=np.arctan2(N[:,0],N[:,2])
    el=np.arcsin(np.clip(N[:,1],-1.,1.))
    x=vec(np.cos(az),0.,-np.sin(az))
    y=np.cross(N,x)
    roll=np.arctan2(-np.sum(x*T,axis=1),np.sum(y*T,axis=1))
    dst=s.petals(Q,col,q[:,9]*alpha*k,key,bright=1.,rpy=(az,el,roll),spread=.0,close=True)
    dst[:,9]=q[:,10]*(.932+.124*j)*flare
    dst[:,10]=q[:,12]
    dst[:,11]=q[:,11]

def _draw(s,p,col,width,amp,frame):
    if amp>.0001:
        s.trails.append((_place(p,frame),col,width*frame[2],float(min(1.5,amp))))

_HALF=.114
_SPAN=.266
_NOTES=.793+.039*np.sin(_HITS*pi*.5+.21)

def _sweep(B):
    # At the centre of a stroke the blue tip is in the string plane. At
    # either return it lifts, crossing neither the pickups nor the fingerboard.
    v=(np.asarray(B)+_HALF)%4.
    j=np.searchsorted(_HITS,v,side='right')-1
    side=1.-2.*(j%2)
    dt=v-_HITS[j]
    next_=np.r_[_HITS[1:],4.][j]
    span=next_-_HITS[j]
    f=np.minimum(dt/(2.*_HALF),1.)
    x=-_SPAN*side*np.cos(pi*f)
    arc=S(2.*_HALF,span,dt)
    y=mix(_NOTES[j],_NOTES[(j+1)%len(_HITS)],arc)
    y+=.048*np.sin(pi*arc)**2*side
    z=_Z+.041*S(.091,_SPAN,np.abs(x))+.006*np.sin(pi*arc)**2
    return vec(x,y,z)

def _strum(s,t,B,frame,grow,gate):
    n=188
    (a,b,c,d,e,f,g,h,i,j),_=seeds(n,2698)
    u=np.linspace(.0,1.,n)
    delay=.028*S(.0,.11,u)+.267*u**1.37
    p=_sweep(B-delay)
    th=2.399963*np.arange(n)+t*2.47+u*9.14
    width=(.032+.052*u)*S(.0,.097,u)*(.27+.73*g)
    p+=vec(width*np.cos(th),width*np.sin(th)+.117*u**2,.316*width*np.cos(th+.4))
    p[:,2]+=.044*S(.0,.136,u)+.016*u
    direction=_sweep(B-delay+.017)-_sweep(B-delay-.017)
    direction+=vec(.011*np.cos(th),-.032*np.sin(th),.029+.024*u)
    q=[]
    add(q,p,vec(.461*np.cos(th),.412*np.sin(th),1.),direction,
        (.011+.016*e)*(1.-.576*u),1.133+.647*b,.167+.292*j,.981)
    _emit(s,q[0],0,2698,frame,grow,1.)
    v=np.linspace(1.,0.,62)
    a=_sweep(B-.294*v)
    a[:,2]+=.044*S(.0,.113,v)+.016*v
    a[:,1]+=.123*v**2
    _draw(s,a,0,.047,gate*.719,frame)
    return p[0]

def _wires(s,B,frame,gate):
    if gate<.0001:return
    # Solve the blue tip's exact crossing time for each course. The attack
    # occurs on opposite strings first when the picking direction reverses.
    sign=1.-2.*(np.arange(len(_HITS))%2)
    fraction=(_NOTES-_BRIDGE)/(_NUT-_BRIDGE)
    contact=_STRINGS[:,None]*(.088-.025*fraction)
    shift=(2.*_HALF/pi)*np.arcsin(contact/(_SPAN*sign))
    age=(B-_HITS[None,:]-shift)%4.
    amp=_GAIN*np.exp(-7.12*age)
    phase=(29.71+2.327*np.arange(6)[:,None])*age
    first=(amp*sign*np.sin(phase)).sum(1)
    second=(amp*np.sin(2.*phase)*np.exp(-2.71*age)).sum(1)
    v=np.linspace(0.,1.,69)
    P=vec(_STRINGS[:,None]*(.088-.025*v),_BRIDGE+(_NUT-_BRIDGE)*v,_Z)
    P[:,:,0]+=.0054*first[:,None]*np.sin(pi*v)
    P[:,:,2]+=.0091*first[:,None]*np.sin(pi*v)+.003*second[:,None]*np.sin(2.*pi*v)
    response=np.max(amp,axis=1)
    for i,p in enumerate(P):
        j=min(i,5-i)
        x=(-1. if i<3 else 1.)*(.083-.014*j)
        peg=V(x,2.812+.117*j,.128)
        wire=np.vstack((p,np.linspace(p[-1],peg,10)[1:]))
        _draw(s,wire,2 if i<3 else 3,.0096-.00061*i,gate*(.878+.491*response[i]),frame)
    p,N,T=border(194)
    p=p+.102*_FRONT-.01*N
    _draw(s,np.vstack((p[-17:],p,p[:9])),2,.0117,.64*gate,frame)
    for d in (-1.,1.):
        y=np.linspace(1.035,_NUT,56)
        _draw(s,vec(d*neckradius(y),y,.129),2,.008,.531*gate,frame)

def play(s,t,B,pose,grow):
    """Add one guitar. B is the continuous quarter-note count, not seconds."""
    grow=float(np.clip(grow,.0,1.))
    if grow<=.0001:return s
    frame=_rotation(float(t),float(B),pose)
    if frame[2]<=1.e-8:return s
    q=model()
    age=(B-_HITS)%4.
    pulse=float(np.max(_GAIN*np.exp(-5.68*age)))
    bright=1.+.152*pulse+.082*pulse*np.cos(18.32*q[:,1]-t*11.651)
    _emit(s,q,1,2671,frame,grow,bright)
    gate=float(S(.677,.96,grow))
    _wires(s,B,frame,gate)
    _strum(s,t,B,frame,grow,gate)
    return s


