"""The last attempt. All paths and material coordinates use absolute song time."""
from math import sin, cos, pi, tau, exp
from functools import lru_cache
import numpy as np
from wind import Shot, S, mix, V, seeds, curve
from flora import unit, UP
import track, prelude, violin, hands, flora, corolla, house, clear
from verse import base, ride

CUTS = [189.76, 193.6, 198.5, 201.4, 207.3,
        213.2, 219., 222.16, 225.087, 227.6, 230.941, 233.868,
        236.7, 239.722, 243.4, 246.308, 249.235, 252., 255., 259.]
ZERO = V(0,0,0)
BED = V(0,-9,0)
L = 1.18*violin.L
SIDE = V(-.905,0,.425)
SIDE /= np.linalg.norm(SIDE)
HIT = 245.576
RAIN = 225.819
KEY = 1801
N = 490

def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)

def norm(v):
    return v/max(1.e-10,np.linalg.norm(v))

def window(a,b,c,d,t):
    return S(a,b,t)*S(d,c,t)

def aim(s,e,p,fov,roll=0.,blur=.0015,focus=None):
    s.look(e,p,fov,blur,.55*blur,roll)
    s.focus=float(np.linalg.norm(p-e) if focus is None else focus)

def mist(s,p,r,light,alpha):
    s.fog.append(np.column_stack(np.broadcast_arrays(*np.asarray(p).T,r,light,alpha)))

def spray(s,p,r,v,age,key):
    if 0<=age<2.55:
        s.sprays.append((p,r,v,age,key))

def world(t):
    dawn=S(225.82,227.6,t)
    blaze=window(202.35,205.33,212.65,216.3,t)
    s=base(t,1-.83*blaze-.72*dawn)
    s.sprays=[]
    # The warm nave in the vision gives way to the ruined nave at daybreak.
    if not 207.3<=t<213.2:
        del s.house
    else:
        s.house=32*S(207.3,209.72,t)
        s.core=(0,2,0)
    s.gilt=.39*blaze+.10*window(227.6,228.75,236.7,237.2,t)
    s.city=.46*(1-dawn)
    s.dust=.21+.19*blaze-.15*dawn
    s.velvet=.86
    s.eclipse=.68*(1-dawn)*(1-.95*blaze)
    s.cold=.86-.45*blaze-.41*dawn
    s.night=1-.7*dawn
    s.moon=.21*dawn
    s.galaxy=1-.98*dawn
    s.sun=mix(V(-.14,.29,-1),V(.19,.114,-1),dawn)
    s.light=norm(mix(V(-.38,.72,.54),V(.21,.25,-1),dawn))
    s.sky=mix((.005,.012,.055),(.087,.167,.317),dawn)
    s.horizon=mix((.073,.052,.126),(.84,.45,.39),dawn)
    s.key=mix(s.key,(1,.795,.735),dawn)
    if 201.4<=t<204.598:
        s.vista=0.
        s.squall=.52*blaze+.09*dawn
        s.latitude=.42*blaze
    else:
        s.dawn=dawn
        s.galaxy=1.
        s.eclipse=(.64+.31*window(204.598,207.3,214.,218.,t))*(1-S(225.82,227.52,t))
        s.city=(.74-.61*S(190.,200.,t))*(1-S(215.,222.,t))
        s.sun=mix(mix(V(-.19,.31,-1),V(-.02,.36,-1),S(204.6,207.3,t)),
                  V(.30,.119,-1),dawn)
        s.key=mix(s.key,(1.,.80,.62),dawn)
        s.moon=.40*dawn
        s.ex=.92-.12*dawn-.10*blaze
        s.gilt*=.62
        s.moonI=1.+.58*dawn
        if t<190.:
            s.key=(.68,.88,1.)
            s.dust=.15
            s.chill=0.
    s.rain=.34*window(222.89,225.6,226.7,228.75,t)
    if 200.853<=t<217.77:
        s.fw=3
        s.ft=t-200.853
    return s

# Camera positions near the mud keep a small horizontal bearing at the pole.
def dive(s,t):
    if t<193.6:
        ride(s,t,
          (189.76,-1.13,1.07,1.91,0,.01,0,60,.001,.001,-3),
          (189.963,-.76,.34,1.46,0,-.47,-.12,73,.001,.001,-2),
          (190.23,-.34,-1.66,1.36,.16,-2.62,-.08,77,.001,.001,1),
          (190.695,.86,-5.03,1.65,.16,-5.07,-.15,59,.001,.001,4),
          (191.18,1.88,-7.4,.04,.07,-6.57,0,54,.001,.001,2),
          (191.73,1.04,-8.63,-1.38,0,-7.46,0,63,.002,.001,-2),
          (192.159,-.12,-8.84,-1.76,0,-8.48,0,48,.002,.001,-3),
          (192.89,-.64,-8.64,-.72,0,-8.93,0,36,.002,.001,-1),
          (193.6,-.31,-8.86,-.22,0,-8.976,0,31,.002,.001,0))
    elif t<195.817:
        ride(s,t,
          (193.6,-1.46,-8.94,1.62,0,-8.81,0,42,.002,.001,1),
          (194.03,-.77,-8.99,1.49,0,-8.88,0,37,.002,.001,0),
          (194.354,.02,-8.96,1.38,0,-8.92,0,29,.003,.002,-1),
          (195.085,1.08,-8.79,.69,0,-8.95,0,27,.003,.002,1),
          (195.48,.85,-8.68,-.31,0,-8.935,0,31,.003,.002,2),
          (195.817,.37,-8.46,-.47,0,-8.90,0,38,.002,.001,0))
    else:
        ride(s,t,
          (195.817,1.17,-7.26,-1.78,0,-8.9,0,39,.002,.001,-2),
          (196.18,.38,-7.43,-1.26,0,-8.85,0,38,.002,.001,-1),
          (196.549,-.13,-7.56,-.64,0,-8.78,0,34,.002,.001,0),
          (197.02,-.086,-7.53,-.115,0,-8.71,0,32,.002,.001,2),
          (197.52,-.046,-7.58,-.048,0,-8.67,0,31,.002,.001,1),
          (198.012,-.034,-8.03,-.025,0,-8.64,0,30,.002,.001,0),
          (198.5,-.024,-8.46,-.013,0,-8.63,0,48,.001,.0005,-2))

def seabed(s,t):
    # A low, dark silt bed. No raised edges in the lens path.
    (a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(182,1830)
    r=.09+3.3*a**.86
    th=tau*b
    y=-9.075+.008*np.sin(4*r+np.sin(3*th))+.004*Y
    p=xyz(r*np.cos(th),y,r*np.sin(th))
    s.petals(p,6.,.018+.054*c*c,1830,bright=.21+.07*e,
             rpy=(th,1.54+.05*X,tau*g),close=True,spread=.13)
    mist(s,p[::3]-UP*.14,.24+.48*c[::3],.012,.35+.16*b[::3])
    age=np.maximum(0,t-193.57-.74*a)
    w=1-np.exp(-1.18*age)
    r=.06+.52*b+w*(.3+1.4*c)
    p=xyz(r*np.sin(th),-9.03+w*(.12+.54*f)+.035*Y,r*np.cos(th))
    s.petals(p,6.,(.003+.006*d)*(1-.8*w),1831,bright=.25,close=True)
    mist(s,p[::4],.12+.28*w[::4],.14,.15*w[::4]*S(198.6,195.4,t))
    if t<193.6:
        # Air travels up against the descent.
        u=t-189.76
        r=.25+.61*a+.15*np.sin(7*b+u)
        y=-8.95*b+.38*u
        p=xyz(r*np.sin(th),y,r*np.cos(th))
        mist(s,p[::2],(.026+.082*c[::2]),.98,.48*S(.0,-.42,y[::2])*S(193.6,192.,t))
    if t<198.5:
        light=S(195.817,196.549,t)
        p=BED+UP*(.37*S(195.085,197.7,t))
        s.hero(p,1,.078,(.22,1.19,.41+.32*light),.74+.11*light,1304,1.12,.08)
        a=np.linspace(0,tau,90)
        s.trails.append((p+xyz(.065*np.cos(a),.013*np.sin(2*a),.053*np.sin(a)),1,
                         .021,.09+.21*light))
        mist(s,p-UP*.055,.51,.96,.28*light)

def height(t):
    return -8.63+(8.63+L+.026)*S(198.5,201.23,t)+9.15*window(207.32,211.916,212.648,216.306,t)

def radius(t):
    return (.17+1.21*S(200.03,201.67,t)+.47*S(204.59,207.3,t)
            +9.85*window(207.32,211.916,212.648,216.306,t)-.89*S(216.306,219.,t))

def axis(t):
    a=-1.41*window(200.4,201.4,204.59,206.56,t)+1.04*window(205.46,207.29,215.2,218.5,t)
    return norm(V(.15*sin(a),cos(a),sin(a)))

# Third movement. The camera rides one straight rail per shot. The plant
# supplies the changes of speed, never a correction to the camera path.
def glide(a,b,t):
    u=np.clip((t-a)/(b-a),0.,1.)
    return u**3*(10.+u*(-15.+6.*u))

ROOT_LIGHT=V(0,-8.63,0)
STEM_R=.028*.52

def shoot_point(H,d):
    # Distance down from the growing point. Old nodes stop stretching first.
    h=H[1]-ROOT_LIGHT[1]
    u=np.clip(1.-np.asarray(d)/max(h,1e-8),0.,1.)
    bend=.22*np.sin(tau*u)*u+.115*np.sin(4.2*d)*np.exp(-.68*d)*u
    return xyz(H[0]*u-bend*min(1.,h),H[1]-d,
               H[2]*np.exp(-1.06*d)*u+.06*np.sin(pi*u))

def internodes(s,H,t):
    # The rolled skins use flora.stalk's gauge and golden-angle winding.
    # Short sleeves stop at the growing point, even when the shoot is 10 m long.
    height=H[1]-ROOT_LIGHT[1]
    if height<.002:return
    depth=height if not s.water else max(0.,H[1])
    if depth<.001:return
    i=np.arange(560)
    d=(i+.5)*.019
    d=d[d<depth+.049]
    p=shoot_point(H,d)
    T=unit(shoot_point(H,d-.001)-shoot_point(H,d+.001))
    X=unit(np.cross(T,V(.13,.05,1.)))
    th=np.arange(len(d))*2.39996
    R=X*np.cos(th[:,None])+np.cross(T,X)*np.sin(th[:,None])
    r=STEM_R*(.29+.71*glide(198.54,199.85,t))*(.54+.46*S(0.,.58,d))
    l=np.minimum(.051,np.minimum(d,depth+.051-d))
    keep=l>.001
    r,l,T,R,p=(v[keep] for v in (r,l,T,R,p))
    g=flora.lay(s,p+r[:,None]*R,R,T,5.,l,8110,.50)
    g[:,3]=l
    # Stable skin grain even as the visible count changes at the waterline.
    seed=seeds(560,8110)[0]
    g[:,8]=seed[4,:len(g)]
    g[:,9]=.50*(.77+.43*seed[9,:len(g)])
    g[:,10]=-(61+64*np.rint(63*np.minimum(1.,1.55*r/l))+4096*np.rint(1024*np.minimum(3.9,.92*r/l)))
    g[:,11]=3.
    # A real rolled blade (kind 61) straightens across the midrib as it swings out.
    for j,(sign,start,level,length) in enumerate(((-1,198.96,.51,.36),(1,199.30,.31,.31),(-1,199.52,.16,.22))):
        k=glide(start,start+.64,t)
        if k<.001:continue
        d=level*(.65+.35*k)+.18*glide(199.94,200.86,t)
        if d>depth+.13:continue
        base=shoot_point(H,d)
        a=1.13-.98*k+.09*sin(4*t+j)*k
        T=norm(V(sign*cos(a),sin(a),.16))
        U=norm(V(-sign*.32*sin(a),.32*cos(a),1.))
        root=base+V(sign*.009,0,0)
        span=.5*length*k*glide(d-.13,d+.045,depth)
        g=flora.lay(s,(root+T*span)[None],U,T,5.,[span],8112+j,.44)
        g[:,3]=span
        g[:,10]=flora.code_(.34,.16/(1.045-k))
        g[:,11]=3.

# The last petal is the only red mark until the bud comes up.
def lake(t):
    s=base(t,.92)
    del s.house
    s.sprays=[]
    s.eclipse=s.city=s.moon=s.galaxy=s.dust=s.gilt=0.
    s.sun=V(.08,.17,1.)
    s.light=norm(V(-.48,.82,.32))
    s.mood=(.10,.32,.74,.92)
    s.murk=(22.,75.,.28)
    s.velvet=.62
    s.ex=1.02
    return s

def shoal(s,t):
    import butterfly
    u=t-189.76
    k=glide(189.76,193.60,t)
    eye=mix(V(-3.6,7.8,26.),V(-2.5,5.2,17.),k)
    aim(s,eye,eye+V(.362,-.26,-1.)*23.,43.,blur=.0008)
    s.mirage=.66
    s.galaxy=.18
    s.power=1.28
    s.light=norm(V(-.29,.61,-.76))
    # A broad wind from all bearings, broken by irregular patches of open water.
    n=3380
    (a,b,c,d,e,f,g,h,i,j),_=seeds(n,8400)
    th=tau*b+.095*np.sin(5.*tau*b+2.1*c)+.08*(j-.5)
    hit=.61+2.99*(.05*a+.95*a**.92)+.054*np.sin(4.*th)
    left=np.maximum(0.,hit-u)
    age=u-hit
    alpha=th+.21*np.sin(2.*th+.3)+(.05+.14*e)*left+.085*np.sin(4.*th+1.2*left+tau*i)
    r=.3+1.8*np.sqrt(f)+left*(5.4+2.3*g+2.6*np.sin(3.*th+.4)**2)
    x=r*np.cos(alpha)
    z=.73*r*np.sin(alpha)
    # Break the glossy sweep with a few high, separately legible wings.
    crest=.5+.5*np.sin(3.*th+1.9*left+1.4*d)
    y=.07+S(0.,.52,left)*(.11+.42*d+.64*crest**3+1.14*h**12+
                           .065*np.sin(tau*j+5.*u))
    P=xyz(x,y,z)
    F=unit(xyz(-np.cos(alpha)+.18*left*np.sin(alpha),
               -.04-.48*S(.43,.0,left),-.73*np.sin(alpha)-.14*left*np.cos(alpha)))
    size=(.071+.033*i+.092*S(22.,7.,np.linalg.norm(P-eye,axis=1)))
    # Fold both wings about the same hinge that becomes the sinking petal.
    fold=glide(-.16,.022,age)
    phase,rate=seeds(n,8401)[0][:2]
    beat=.65+.54*np.sin(phase*tau+u*(7.2+3.*rate))
    butterfly.flock(s,P,F,size*(1.-fold),8401,bright=1.9,t=u,
                    open_=mix(beat,1.47,fold))
    fall=np.maximum(0.,age)
    Q=P+xyz(-.49*fall*np.cos(th),-.92*fall-1.4*fall**2,-.49*fall*np.sin(th))
    live=(fold>.001)&(Q[:,1]>-.14)
    q=s.petals(Q[live],0,(size*fold*.83)[live],8402,bright=1.97,close=True,
               rpy=(alpha[live],(.47+4.1*fall)[live],tau*e[live]),spread=0.)
    q[:,8]=d[live]
    q[:,9]=1.55+.63*c[live]
    # Small expansion rings locate the impact even in the long shot.
    for ix in range(0,n,27):
        w=age[ix]
        if 0.<w<.82:
            v=np.linspace(0,tau,36)
            rad=.045+.49*w
            s.trails.append((xyz(x[ix]+rad*np.cos(v),.009,z[ix]+rad*np.sin(v)),
                             0,.009,.42*S(.82,.14,w)))
    for j,when in enumerate((190.695,191.427,192.159,192.89,193.24)):
        a=2.4*j
        s.ring(.84*cos(a),.68*sin(a),t-when,1.45)
    return s

def seed_centre(t):
    return ROOT_LIGHT-UP*(.255*(1.-glide(194.05,198.12,t)))

def seed_shell(s,t):
    # Rows climb from the heel to the crown. They approach along their
    # own meridians, so the red core is never pierced by an incoming petal.
    C=seed_centre(t)
    cover=glide(193.78,198.35,t)
    split=glide(198.50,199.12,t)
    heart=.080-.059*cover+.011*split
    s.hero(C+.035*cover*UP,1,heart,(.09,1.02,.62),2.66-1.68*cover,1304,.85,.12)
    # Warm seam on the red petal, occluded as the blue scales close over it.
    a=np.linspace(-2.56,1.44,32)
    rim=xyz(np.cos(a),.49*np.sin(a),-.81*np.sin(a))
    s.trails.append((C+.035*cover*UP+.91*heart*rim,1,
                     .31*heart,.20*(1.-.89*cover)))
    mist(s,(C-.047*UP)[None],.26-.14*cover,.52,.13-.09*cover)
    # A staggered second skin covers the seams of the first. Only a small
    # polar aperture remains. The upper rows peel apart before the shoot.
    for tier,(count,lat,rad,span,start,end) in enumerate((
          (7,-.96,.112,.053,193.91,194.49),(10,-.29,.116,.051,194.36,195.08),
          (10,.38,.120,.049,194.95,195.79),(8,1.01,.124,.041,195.58,196.40),
          (9,-.69,.147,.060,196.11,196.81),(12,-.02,.151,.059,196.60,197.44),
          (11,.65,.154,.054,197.18,197.94),(6,1.235,.156,.038,197.91,198.39))):
        (a,b,c,d,e,f,*_),_=seeds(count,8430+tier)
        step=3 if count==10 else 5
        az=tau*((np.arange(count)*step)%count)/count
        az+=tier*2.4+.065*(b-.5)
        due=mix(start,end,(np.arange(count)+.21*a)/count)
        airborne=1.-glide(due-1.32,due,t)
        open_=glide(198.50+.026*(7-tier),198.91+.026*(7-tier),t)
        theta=az+.47*airborne*np.sin(2.7*airborne+tau*b)+.21*open_
        theta+=airborne*.20*np.sin((t-193.6)*(.54+d)+tau*f)
        pitch=lat*(1.-.86*airborne)+airborne*(.11+.38*d)-open_*(.36+.81*max(0.,lat))
        R=xyz(np.cos(theta),0.,np.sin(theta))
        N=R*np.cos(pitch[:,None])+UP*np.sin(pitch[:,None])
        T=UP*np.cos(pitch[:,None])-R*np.sin(pitch[:,None])
        # Leave the corridor in front of the lens clear.
        off=airborne**1.5*(.65+.47*e+.16*np.maximum(0.,due-1.32-t))
        P=C+N*(rad+.003*(f-.5)+off)[:,None]
        P[:,1]+=.05*off+.022*airborne*np.sin(t*3.+tau*f)
        P+=R*(open_*(.11+.035*c))[:,None]
        P[:,1]-=.085*open_
        visible=S(.12,.32,np.linalg.norm(P-s.eye,axis=1))
        size=span*(1.+.065*(a-.5))*visible
        side=np.cross(N,T)
        normal=N+side*(airborne*.84*np.sin(5.*t+tau*c))[:,None]
        row=flora.lay(s,P,normal,T+.15*side,0.,size,8450+tier,
                      (.94+.44*f)*(1.-.26*cover))
        row[:,3]=size
        row[:,10]=flora.code_(.77)
        row[:,11]=2.45

def burial(s,t):
    s.deep()
    s.light=norm(V(-.59,.81,.33))
    s.murk=(1.,3.5,.77)
    s.dust=.16
    s.power=1.23
    k=glide(193.6,198.5,t)
    C=seed_centre(t)
    E=mix(V(.0836,-7.49,.38),V(.012,-7.98,.059),k)
    aim(s,E,C+V(.041*(1.-k),.008,0),43.,blur=.0007)
    seed_shell(s,t)
    return s

# One plant and one clock on both sides of the waterline.
ROSE_AXIS=norm(V(-.20,.79,.63))
ROSE_SEAT=V(0.,.56,0.)
ROSE_R=.54

def plant(s,t):
    sprout=glide(198.62,199.06,t)
    seek=glide(198.66,201.4,t)
    surface=glide(201.40,202.51,t)
    H=mix(mix(ROOT_LIGHT,V(0.,-.385,0.),seek),ROSE_SEAT,surface)
    H[0]=.146*sin(3.4*pi*seek)*4.*seek*(1.-seek)
    internodes(s,H,t)
    sepals=glide(199.76,200.48,t)
    swell=glide(200.08,201.39,t)
    flower=glide(202.403,205.98,t)
    axis=norm(mix(UP,ROSE_AXIS,glide(201.76,205.42,t))+
              V(.16*sin(3.*pi*seek),0.,.065*(1.-seek)))
    # Transport the tangent as the shoot bends through the vertical.
    az=np.arctan2(axis[0],axis[2])
    X=V(cos(az),0,-sin(az))
    spin=-.21+np.arctan2(np.cross(axis,X)@XAX,X@XAX)
    r=.034*sprout+.11*sepals+.208*swell+(ROSE_R-.352)*flower
    if r<.0002:return
    g=corolla.flower(s,H,1,r,axis,turn=spin,key=KEY,n=N,openness=0.,bright=1.62)
    q=corolla.rows(g)
    green=(q>.90)
    # Green guards open first. The red core then overtakes their tips.
    g[green,7]=5.
    g[green,9]*=.32
    g[green,3]*=1.-.63*glide(200.46,201.77,t)
    g[green,11]=.39+.113*glide(199.92,200.48,t-.32*(1.-q[green]))+.047*glide(202.2,204.85,t)
    inner=~green
    g[inner,3]*=glide(200.34,201.06,t)
    wave=glide(202.18,204.92,t-1.95*(1.-q[inner]))
    g[inner,11]=.39+.16*wave
    g[inner,9]*=1.+.41*glide(201.76,202.72,t)
    return g

def rise(s,t):
    s.deep()
    s.light=norm(V(-.55,.80,-.10))
    s.power=1.27
    s.murk=(3.,14.,.35)
    s.dust=.23
    s.mood=(.18,.65,1.6,.82)
    k=glide(198.66,201.4,t)
    y=mix(-8.55,-.49,k)
    E=V(.13,y,1.19)
    aim(s,E,E+V(-.11,-.064+.20*k,-1.)*1.2,47.,blur=.0005)
    if y< -7.:seed_shell(s,t)
    plant(s,t)
    return s

def fireworks(s,t):
    u=glide(201.4,207.3,t)
    # Pitch fixes the waterline at one third from the top. A fixed bearing
    # places the stem on the right third throughout the push.
    z=6.15-1.48*u
    eye=V(-.223*z,.28,z)
    aim(s,eye,eye+V(0.,-np.tan(np.radians(20.5))/3.,-1.)*z,41.,blur=.0007)
    s.mood=(.055,.086,.175,.987)
    s.mirage=1.
    s.murk=(38.,120.,.14)
    s.fw=3
    s.fw_under=True
    s.ft=t-200.853
    # Each reflected shell lights the underside at its actual burst time.
    dt=t-202.403-.73175*np.array([0.,1.,2.,3.,4.,6.])
    glow=np.sum(np.exp(-((dt-.09)/.30)**2))
    s.key=(1.32,.74,.34)
    s.power=1.30+.84*glow
    s.gilt=.035+.23*glow
    s.light=norm(V(-.56,-.77,.36))
    age=t-201.555
    spray(s,ZERO,.23,1.38,age,18)
    s.ring(0.,0.,age,1.05)
    s.ring(0.,0.,age-.29,.61)
    s.ring(0.,0.,t-205.33,.48)
    plant(s,t)
    return s

# The skirt is made of individual rooted blossoms. The front runs through
# the field; no particles are transported from ring to ring.
DRESS_N=17600
DRESS_NEAR=2900
DRESS_RADIUS=32.
DRESS_KEY=8520

@lru_cache(1)
def pattern():
    # Golden-angle planting avoids spokes and retains a minimum separation.
    (a,b,c,d,e,f,g,h,i,j),_=seeds(DRESS_N,DRESS_KEY)
    ix=np.arange(DRESS_N)
    q=np.sqrt((ix+.5)/DRESS_N)
    r=np.sqrt(.82**2+(DRESS_RADIUS**2-.82**2)*q*q)
    theta=ix*corolla.GOLD+.058*(e-.5)/r
    scallop=1.+q**3*(.033*np.sin(12*theta)+.013*np.sin(5*theta+.36))
    r*=scallop
    # Each successive circle breaks at slightly different times around its rim.
    band=np.floor(q*23.)
    due=207.29+4.94*(.52*q+.48*band/23.)+.16*(a-.5)+.048*np.sin(theta*3.)
    for beat in (208.257,211.184):
        due-=.115*np.tanh((due-beat)/.205)*np.exp(-((due-beat)/.54)**2)
    dye=b+.125*np.sin(12.*theta+3.*q)+.095*np.sin(7.*pi*q)
    hue=np.where(dye<.46,2.,np.where(dye<.81,7.,8.))
    return r,q,theta,due,hue

def garden(s,t):
    import flood
    r,q,theta,due,hue=pattern()
    (a,b,c,d,e,f,g,h,i,j),_=seeds(DRESS_N,DRESS_KEY)
    age=t-due
    k=glide(0.,.38+.18*b,age)
    u=t-207.3
    phase=.126*u
    angle=theta+phase-.34*q
    fold=12.*theta+2.*np.sin(2.7*q)-.43*u
    # A few folds in the cloth, a smaller wave crossing them. Every flower
    # tips with the local slope and opens to a slightly different extent.
    wave=1.86*r-2.52*u+.49*np.sin(5.*theta)
    lift=(.05+.57*q**1.23)
    height=.157+.071*glide(.28,.42,q)+lift*(1.+np.cos(fold))+.039*np.sin(wave)+.026*d
    slope=-12.*lift*np.sin(fold)/r
    dr=.073*np.cos(wave)-lift*np.sin(fold)*(5.4*np.cos(2.7*q)/DRESS_RADIUS)
    ca,sa=np.cos(angle),np.sin(angle)
    P=xyz(r*ca,height,r*sa)
    N=unit(xyz(slope*sa-dr*ca,1.,-slope*ca-dr*sa))
    lace=.86+.27*np.cos(46.*pi*q+.62*np.sin(12.*theta))**6
    shade=(.42+.55*(.5+.5*np.cos(fold))+.14*np.sin(wave))*(.83+.27*c)*lace
    # 7 is the warm blush dye. Keep it luminous next to the ivory and gold.
    hue=np.where((hue==8)&(e<.62),2.,hue)          # gold only here and there
    light=np.where(hue==7,3.7,np.where(hue==2,1.75,.95))*shade
    light*=1.+.48*np.exp(-((age-.37)/.25)**2)
    M=DRESS_NEAR
    # Near the lens, give each blossom five cupped petals and a gold eye.
    T=unit(np.cross(N[:M],V(0.,0.,1.)))
    B=np.cross(N[:M],T)
    az=tau*g[:M,None]+phase+np.arange(5)*tau/5.
    spoke=T[:,None]*np.cos(az[:,:,None])+B[:,None]*np.sin(az[:,:,None])
    tilt=(.18+.94*(1.-k[:M]))[:,None,None]
    out=spoke*np.cos(tilt)+N[:M,None]*np.sin(tilt)
    face=N[:M,None]*np.cos(tilt)-spoke*np.sin(tilt)
    span=(.129+.043*h[:M])*k[:M]
    tips=P[:M,None]+out*(.52*span[:,None,None])
    pet=flora.lay(s,tips.reshape(-1,3),face.reshape(-1,3),out.reshape(-1,3),
                  np.repeat(hue[:M],5),np.repeat(.48*span,5),8521,np.repeat(light[:M],5))
    pet[:,3]=np.repeat(.48*span,5)
    pet[:,10]=flora.code_(.72)
    pet[:,11]=3.
    eyes=P[:M]+N[:M]*(.11*span[:,None])
    centres=s.petals(eyes,8.,.184*span,8522,bright=1.3*shade[:M],
                     rpy=flora.face(N[:M],T),spread=0.,close=True)
    # Each plant carries both its petals and its centre.
    s.groups[0][-2:]=[np.concatenate((pet,centres))]
    # Far flowers have one compact disc per plant. Keep row indices fixed
    # while closed, otherwise the GPU would re-seed every open flower.
    tilt=np.arcsin(np.clip(N[M:,1],-1.,1.))
    yaw=np.arctan2(N[M:,0],N[M:,2])
    radius=.000012+(.073+.043*f[M:])*k[M:]
    R=flood.rows(P[M:],hue[M:],radius,8523,light[M:],(yaw,tilt,tau*g[M:]+phase))
    flood.cloud(s,R,kids=11,size=.057,spread=.87,thick=.075,flutter=.0015,
                lie=.975,full=.095,near=.8,volume=.10)

def hem(s,t):
    # The same little rose at the waist. Rise vertically and let the change
    # of perspective reveal the whole hem, including the dark water beyond.
    k=glide(207.3,213.2,t)
    # Not from above: the skirt has to stay a landscape, running out to the horizon.
    eye=V(-1.35-2.2*k,.45+9.6*k**1.25,7.35+12.5*k)
    target=V(.42-.9*k,.35-.6*k,-.26-5.5*k)
    aim(s,eye,target,56.+4.*k,blur=.0004)
    # Keep even the reflected sky clear if the shared night grade adds a ring.
    s.sun=norm(V(.08,.01,1.))
    s.light=norm(V(-.50,.62,-.42))
    s.mood=(.31,.19,.47,.94)
    s.murk=(30.,75.,.55)
    s.mirage=.38
    s.key=(1.16,.82,.56)
    s.gilt=.042
    s.ex=1.02
    s.power=1.34
    plant(s,t)
    garden(s,t)
    return s

def fourth(t):
    """Sample the fourth cut, inclusive of the hand-off pose at 213.20."""
    s=lake(t)
    if t<193.6:return shoal(s,t)
    if t<198.5:return burial(s,t)
    if t<201.4:return rise(s,t)
    if t<207.3:return fireworks(s,t)
    return hem(s,t)

def waterline(s,t):
    if t<198.5:
        dive(s,t)
    else:
        rise(s,t)
    if s.eye[1]<0:
        s.deep()
        s.dust=.6
        s.light=norm(V(-.24,.93,.32))
        s.ex=.99
        seabed(s,t)
    if t<191.5:
        u=t-189.76
        spray(s,ZERO,.63,3.45,u+.085,72)
        spray(s,V(.15,0,-.19),.32,2.63,u+.03,71)
        spray(s,V(-.18,0,.16),.29,2.28,u-.025,73)
        s.ring(0,0,u+.07,2.)
        for j in range(3):
            p=V(.39*cos(j*2.4),0,.39*sin(j*2.4))
            age=u+1.65-.38*j
            s.ring(p[0],p[2],age,.59)
            spray(s,p,.083,.74,age,55+j)
        s.ex+=.10*exp(-6*u)

# The bow has a fixed length, including while it rotates into the water.
def music_time(t):
    # Ease the last upstroke to rest before the next change of direction.
    x=max(0.,t-236.22)
    return 3.361+.964*(max(0.,min(236.22,t)-227.6)+.24*(1-(1-min(x/.48,1.))**2))

@lru_cache(256)
def bow(t):
    q=music_time(t)
    M,O=prelude.pose(q)
    a,b=prelude.arm(q),prelude.bowing(q)
    A=norm(M@V(-cos(a),.03,sin(a)))
    B=M@V(sin(a),0,cos(a))
    P=prelude.world(M,O,(0,violin.CONTACT,.182))+.013*violin.L*B-b*L*A
    return P,A,B,b,M,O

def stick(t):
    if t<227.6:
        # Only the part above the surface is visible in the reflection pass.
        h=height(t)
        bottom=min(.026,cup(t,-1)[0][1]+.14) if t<202.62 else h-L
        return UP*bottom,UP,UP*h
    P,A,_,_,_,_=bow(t)
    lift=S(227.6,228.746,t)
    lay=S(236.7,238.99,t)
    P=mix(mix(.026*UP,P,lift),V(.165,.026,-.17),lay)
    A=norm(mix(mix(UP,A,lift),norm(UP+.045*SIDE),lay))
    if t>=243.4:
        u=min(1.,(t-243.4)/(HIT-243.4))
        age=max(0.,t-HIT)
        angle=.045+1.504*(.10*u*u+.9*u**3)
        angle-=.091*exp(-1.75*age)*sin(5.15*age)
        angle+=.007*S(0.,1.4,age)*sin(1.87*age)
        yaw=.042*(1-exp(-.44*age))**2
        D=SIDE*cos(yaw)+np.cross(UP,SIDE)*sin(yaw)
        A=UP*cos(angle)+D*sin(angle)
        P+=V(.084,.006*sin(2*age),.095)*(1-exp(-.43*age))**2
    return P,A,P+L*A

def twig(P,H):
    # The opening rose's two control offsets, in a rigid local frame.
    A=norm(H-P)
    X=V(.425,0,.905)
    X=norm(X-A*(X@A))
    Z=np.cross(X,A)
    length=np.linalg.norm(H-P)
    return (P,P+length*(.42*A-.12*X+.03*Z),H+length*(-.30*A+.084*X),H),X,Z

def shoots(s,t,stem,X,Z):
    u=np.array([.285,.55,.78,.40,.68])
    P=curve(u,*stem)
    D=unit(curve(u+.003,*stem)-curve(u-.003,*stem))
    phase=np.array([.60,3.38,-.32,2.89,.31])
    R=np.outer(np.cos(phase),X)+np.outer(np.sin(phase),Z)
    R=unit(R-D*(D*R).sum(1)[:,None])
    size=V(.034,.026,.031)
    thorns=flora.lay(s,P[:3]+.029*R[:3],unit(np.cross(R[:3],D[:3])),
                     R[:3]-.42*D[:3],4.,size,1814,.85)
    thorns[:,10]=flora.code_(.26)
    for j in (3,4):
        gain=S(228.75+2.93*(j-3),235.33+2.93*(j-3),t)
        direction=R[j]+.54*D[j]+UP*(.41+.055*sin(1.63*t+j))
        flora.leaflet(s,P[j],direction,UP+.56*Z,(.196,.249)[j-3],1815+j,
                      gain,5.,bright=.84)

def wood(s,t):
    P,A,H=stick(t)
    if s.water and P[1]<0:
        P=P-A*P[1]/A[1]
    if H[1]<P[1]+.0003 and t<201.4:return
    r=.016+.010*S(198.5,200.5,t)+.25*window(207.32,211.916,212.648,216.306,t)
    if t>=216.306:
        stem,X,Z=twig(P,H)
        flora.stalk(s,stem,.028*.52,1.,74,1802,4.,.93)
        shoots(s,t,stem,X,Z)
    else:
        flora.stalk(s,(P,H),r,1.,72,1802,4.,1.14)
    # A five-point calyx survives the loss of the guards.
    U=norm(np.cross(A,V(.24,.1,.94)))
    W=np.cross(A,U)
    a=np.arange(5)*tau/5+.28
    R=U*np.cos(a[:,None])+W*np.sin(a[:,None])
    b=(.081+2.3*max(0,r-.026))*S(198.5,199.1,t)
    if t>=216.306:b=.045+.012*S(233.8,243.4,t)
    g=flora.lay(s,H+b*(.46*R-.07*A),R-.61*A,.5*R+.8*A,6.,np.full(5,b),1803,.72)
    g[:,10]=flora.code_(.4)
    if t<201.4:
        born=S(198.5,198.97,t)
        s.hero(H,1,.078*(1-born),(.22,1.19,.73),.85,1304)
        if born>0:
            bloom(s,t,born,0.,0.,.81)
    if t>=219.:
        bud=S(228.746,246.308,t)
        r=(.047+.087*bud)*S(219.,221.,t)
        s.rose(H,1,r,norm(A+.41*UP-.15*X),turn=.7,openness=.05+.22*bud,
               key=63,n=68,bright=.66+.16*bud)

def cup(t,h):
    # h=-1 is the bow hand, its thumb faces the audience.
    join=S(193.60,195.817,t)
    lift=S(195.085,197.7,t)
    big=window(207.32,211.916,212.648,216.306,t)
    loose=S(213.2,216.306,t)
    wide=window(214.11,217.04,224.356,227.6,t)
    size=1.48+5.05*big
    y=-8.78-.36*join+.37*lift+9.89*S(198.5,202.62,t)
    y+=8.44*big-.68*wide
    x=.24*size+.65*(1-join)+.47*wide+.10*loose
    O=V(h*x,y,.038*h+.16*wide)
    tilt=.12+.13*join-.21*loose
    F=V(-h*cos(tilt),sin(tilt),0)
    B=V(-h*sin(tilt),-cos(tilt),0)
    curl=.37+.63*join-.93*loose
    flex=np.array([(.19,.44,.25),(.16,.45,.26),(.21,.43,.24),(.23,.38,.23)])*curl
    thumb=np.array([(-.08,-.075,-.044),(-.11,.024,-.095),(-.084,.092,-.125)])
    return O,F,B,size,flex,thumb

def gesture(t,h):
    O,F,B,size,flex,thumb=cup(t,h)
    relax=S(213.2,216.306,t)
    spread=1.+.8*relax
    if t<225.087:return O,F,B,size,flex,thumb,spread
    P,A,_=stick(min(t,239.722))
    _,_,N,b,M,C=bow(t)
    take=S(225.087,227.6,t)
    free=S(236.7,238.99,t)
    size=mix(size,.8*violin.L,take)
    if h<0:
        N=norm(N-A*(A@N))
        q=music_time(t)
        wrist=.24*np.clip(2.6*(prelude.bowing(q+.05)-prelude.bowing(q-.05)),-1,1)*(1-free)
        f=np.cross(A,N)
        f,n=f*cos(wrist)+N*sin(wrist),N*cos(wrist)-f*sin(wrist)
        stem,_,_=twig(P,P+L*A)
        G=curve(.115/1.18,*stem)-size*(hands.SEAT[0]*f+hands.SEAT[1]*n)
        G+=free*V(-.34,.24,.03)
        # Rotate the palm under the stick before closing the four fingers.
        n=norm(mix(B,n,take)+V(0,.0,.68)*sin(pi*take))
        touch=np.array(hands.HOLD)+V(.10,-.12,0)*(sin(pi*b)-.5)
        T=np.array(hands.THUMB)
    else:
        X,Y,Z=M.T
        f=norm(.95*Z-.26*X+.10*Y)
        n=norm(.95*X+.26*Z)
        G=prelude.world(M,C,(0.,1.205,violin.board(1.205)+.012))+size*(.150*X+.012*Z)
        G+=free*V(.24,-.61,-.26)
        n=norm(mix(B,n,take))
        touch=np.array([[.72,1.10,.62],[.75,1.14,.60],[.66,1.02,.55],[.50,.86,.45]])
        touch[:,0]-=.18*(1-prelude._plan(music_time(t))[:,0])
        T=np.array([(-.058,-.10,-.045),(-.06,-.125,-.12),(-.045,-.085,-.19)])
    F=norm(mix(F,f,take))
    B=norm(n-F*(F@n))
    O=mix(O,G,take)
    step=np.arange(4) if h<0 else np.arange(3,-1,-1)
    release=S(236.79+.31*step,237.57+.31*step,t)
    flex=mix(flex,mix(touch,V(.052,.095,.05),release[:,None]),take)
    thumb=mix(thumb,T,take*(1-S(237.56,238.64,t)))
    return O,F,B,size,flex,thumb,spread-.81*take+1.1*free

def plunge(t,a,b,c,h):
    u=np.maximum(0,t-189.76-.8*a)
    y=-8.35*(1-np.exp(-1.03*u))+.035+5.2*np.maximum(0,.8*a-(t-189.76))
    th=3.65*a+1.97*u+.58*(b-.5)
    r=.22+.49*a+.22*c+.24*S(191.4,193.7,t)
    return xyz(h*r*np.cos(th),y+.12*(b-.5),h*.8*r*np.sin(th))

def current(t,h,a,b,c,X,Y,Z):
    # Each strand circles the impact point once, then follows the wind offshore.
    u=np.clip((t-238.63-.72*a)/3.34,0,1)
    angle=tau*(u-.075*np.sin(tau*u))+.11*X
    r=.82+1.47*np.sin(pi*u)+.75*u+.10*Z
    e=np.maximum(0,t-241.97-.72*a)
    p=xyz(h*r*np.cos(angle),.84+.44*h+3.5*u+.12*Y,h*r*np.sin(angle))
    # Long staggered departure over the open water, clear of the roof.
    flight=(.56+.94*b)*e
    high=p+xyz((.42+.46*c)*flight+.34*X*e,
               .29*e+.18*Y*e+.33*np.sin(flight+.5*X),
               -.53*flight**1.63+.24*Z*e)
    # The last eddy brushes the lake before the breeze takes it away.
    out=np.maximum(0.,e-4.15-1.55*b)
    theta=h*1.32+.93*e+1.2*b+.065*X
    r=1.71+.54*e+.18*Y
    low=xyz(r*np.cos(theta)+.62*out**1.4,
            .16+.10*np.sin(2.4*e+X)+.07*b+.29*out,
            r*np.sin(theta)-.77*out**1.62)
    return mix(high,low,(S(1.,3.56,e)*S(.32,.16,c))[...,None])

def eddy(t,h,u,X,Y):
    # Opposite arms of the same spiral. The outside lanes lag behind.
    phase=.88*(t-219.)-6.57*u+.061*X
    r=(.34+3.31*u+.087*Y)*(1-.69*S(222.8,226.4,t-.42*u))
    y=.087+.044*np.sin(phase*3+2*u)+.17*(1-u)**3+.021*X
    return xyz(h*r*np.cos(phase),np.maximum(.028,y),h*r*np.sin(phase))

def incoming(t,h,m,n):
    # Keep the material coordinates and downward velocity of clear.fracture.
    (a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,5820-10*h+m)
    v=.025+.95*a**1.63
    u=t-184.84
    angle=tau*c+2.68*u+5*v
    r=(.08+.275*v)*(.46+.68*b)
    p=clear._current(u,-h,v)+xyz(r*np.cos(angle)+.048*X,.124*Y,r*np.sin(angle)+.043*Z)
    return p,(.032+.044*f)*(1.-.48*v),1.19+.41*e

def blue(s,t):
    for h,key in ((-1,2000),(1,2100)):
        O,F,B,size,flex,thumb,spread=gesture(t,h)
        j=len(s.groups[0])
        i=len(s.silk)
        s.melt=t<195. or 218.05<t<227.56
        hands.hand(s,O,-h*np.cross(F,B),F,B,size,flex,thumb,spread,key=key,
                   bright=1.86,t=t,wind=V(h*.84,.16,-.3))
        gather=S(192.53,194.34,t)
        let=S(238.24,240.17,t)
        whirl=window(218.05,219.89,223.78,227.56,t)
        for m,row in enumerate(s.silk[i:]):
            row[3][:]*=gather*(1-S(238.29+.11*m,239.54+.11*m,t))
            if whirl:row[3][:]*=1-window(218.05+.09*m,219.48+.06*m,224.28,227.56,t)
        if gather>=1 and let<=0 and not whirl:continue
        for m,g in enumerate(s.groups[0][j:]):
            (a,b,c,d,*_), (X,Y,Z,W)=seeds(len(g),1850+key+m)
            if whirl:
                k=window(218.05+.93*a,219.89,223.78+.63*a,227.56-.54*(1-a),t)
                g[:,:3]=mix(g[:,:3],eddy(t,h,a,X,Y),k[:,None])
                g[:,3]=mix(g[:,3],.041+.036*d,k)
                g[:,4:7]+=k[:,None]*xyz(X+.55*(t-220.),Y+.42,Z)
                continue
            size=(.023+.028*d)*S(253.18,249.6,t-1.8*a)
            if t<195.:
                k=1-S(192.19+.81*a,193.77+.65*a,t)
                target=plunge(t,a,b,c,h)
                if t<190.61:
                    source,r,light=incoming(t,h,m,len(g))
                    blend=S(189.76,190.61,t)
                    target=mix(source,target,blend)
                    size=mix(r,size,blend)
                    g[:,9]=mix(light,g[:,9],blend)
            else:
                k=S(238.25+.11*m+.38*a,239.37+.11*m+.38*a,t)
                target=current(t,h,a,b,c,X,Y,Z)
            g[:,:3]=mix(g[:,:3],target,k[:,None])
            g[:,3]=mix(g[:,3],size,k)
            g[:,4:7]+=xyz(X+.62*(t-(190 if t<195 else 240)),Y+.35*sin(t),Z)*k[:,None]
    if t<193.6:
        a=np.linspace(0.,1.,96)
        for h in (-1,1):
            p=mix(clear._current(t-184.84,-h,.03+.83*a),
                  plunge(t,a,.5,.43,h),S(189.76,190.61,t))
            s.trails.append((p,0,.035,.64*S(193.41,191.68,t)))
    if 218.95<t<226.6:
        a=np.linspace(0,1,138)
        for h in (-1,1):
            p=eddy(t,h,a,0.,0.)
            s.trails.append((p,0,.028,.29*window(218.95,220.,223.65,226.6,t)))
    if 238.32<t<245.:
        for h in (-1,1):
            a=np.linspace(0,1,90)
            z=0*a
            s.trails.append((current(t,h,a,z,z,z,z,z),0,.023,
                             .51*window(239.15,240.2,242.6,244.9,t)))

# The same polar frame on both sides of the vertical. Avoid a half turn at zenith.
XAX=norm(V(1,0,-.15))
def flower_frame(t):
    A=axis(t)
    return XAX,np.cross(A,XAX),A

@lru_cache(None)
def layout():
    g=corolla.flower(Shot(0),ZERO,1,1,key=KEY,n=N)[:-1]
    q=corolla.rows(g)
    phi=g[:,6].astype(float)-g[-1,6]-.21
    return q,phi,g[:,8].astype(float)

def local(q,id,v):
    # Centre meridian of corollaPt in petal.vert, in units of the flower radius.
    phi=.07+.83*np.expm1(2.35*q)/np.expm1(2.35)
    top=S(.55,1.,v)
    lip=1+top*(.045+.012*np.sin(tau*id)+.007*np.sin(-1.7*tau*id))
    rho=v*(.83+.17*S(0,.7,q))*(.965+.07*id)*lip
    psi=phi+np.sin(phi)*(4.2*1.95653*rho*np.minimum(0.,1.27689*rho-1)**2+
                             .86*q*q*S(.7,1.08,rho))
    psi-=.045*(1-np.minimum(1.,3*q))*S(.45,.85,rho)
    psi+=q**1.5*.17*S(.76,1.,v)**2+.018*q*top*np.sin(tau*id)
    return rho*np.sin(psi),rho*np.cos(psi)

def on_flower(t,ix,v):
    q,phi,id=layout()
    X,Y,A=flower_frame(t)
    r,z=local(q[ix],id[ix],v)
    return height(t)*UP+radius(t)*(np.outer(r*np.cos(phi[ix]),X)+
                                    np.outer(r*np.sin(phi[ix]),Y)+np.outer(z,A))

def lip(t,ix,v,d):
    # Hit the full width of each guard, including its curled outer corners.
    q,phi,seed=layout()
    a=d*1.1*(.66+.34*v)
    w=q[ix]+(.86-.34*q[ix])*a/(2.39996*(len(q)-1))
    r,z=local(w,seed[ix],v)
    X,Y,A=flower_frame(t)
    th=phi[ix]+a
    radial=np.outer(np.cos(th),X)+np.outer(np.sin(th),Y)
    p=height(t)*UP+radius(t)*(r[:,None]*radial+np.outer(z,A))
    return p+.011*unit(A+.5*radial)

def embroidery(s,t):
    # A hot seed cools into six small gold petals on the rim.
    n=264
    (a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,1897)
    q,phi,_=layout()
    ix=len(q)-1-(a*12).astype(int)
    contact=206.37+3.74*b
    age=t-contact
    live=S(-1.65,-.55,age)*S(215.82,213.22,t-1.02*d)
    p=lip(t,ix,.775+.19*c,1.24*(h-.5))
    fall=S(209.38,212.75,t-1.2*d)
    theta=phi[ix]+.20*X+fall*(.39+.05*Z)
    x=radius(t)*(.64+.28*c+.27*fall)
    lower=xyz(x*np.cos(theta),height(t)-(.14+.79*e)*radius(t)*.92,
              x*np.sin(theta))
    p=mix(p,lower,fall[:,None])
    before=np.maximum(0,-age)
    p+=xyz(.31*X*before,3.82*before+1.2*before**2,-2.68*before**2)
    k=S(0,.28,age)
    scale=(.041+.032*f)*live
    s.petals(p,8,scale*(.24-.09*k),1898,bright=1.04+.44*np.exp(-age*age*38),
             spin=.6,spread=.05,metal=.32,close=True)
    u=theta[:,None]+np.arange(6)*tau/6
    rays=xyz(np.cos(u),np.sin(u),.25*np.sin(u+theta[:,None]))
    pos=p[:,None,:]+rays*(.54*scale*k)[:,None,None]
    flower=flora.lay(s,pos.reshape(-1,3),unit((.39*rays+V(0,.15,1)).reshape(-1,3)),
                     rays.reshape(-1,3),8,np.repeat(scale*.44*k,6),1899,.99)
    flower[:,10]=flora.code_(.68)
    flower[:,11]=3.
    for idx in np.flatnonzero((age>-.92)&(age<.19))[:20]:
        tail=np.linspace(0,.18,9)
        arc=p[idx]+xyz(.31*X[idx]*tail,(3.82+2.4*before[idx])*tail,
                       -5.36*before[idx]*tail)
        s.trails.append((arc,2,.008+.1*scale[idx],.67*S(.19,-.04,age[idx])))
    if t>209.38:
        a=np.linspace(0,1,84)
        for i in range(12):
            th=tau*i/12+.43*a
            R=radius(t)*(.66+.43*a)
            points=xyz(R*np.cos(th),height(t)-radius(t)*(.02+.83*a**1.64),R*np.sin(th))
            s.trails.append((points,2,.033,.48*window(210.,211.9,213.13,215.2,t)))

def spiral(u,t,phi,id):
    theta=phi+1.26*u+.32*np.sin(2.45*u)
    run=(2.64+.6*id)*S(0.,1.93,u)
    run*=1-.945*S(221.43,226.65,t-.58*id)
    return theta,run

def detach(t):
    q,phi,id=layout()
    start=216.45+6.44*(1-q)+.17*id
    start[-1]=213.2
    last=len(q)//2
    start[last]=RAIN
    age=t-start
    u=np.maximum(0.,age)
    k=S(0.,1.55,u)
    k[-1]=S(0.,3.106,u[-1])
    k[last]=S(0.,1.06,u[last])
    # The first guard passes through the opening between both sets of fingertips.
    theta,run=spiral(u,t,phi,id)
    run[last]=.42*S(0.,1.24,u[last])
    sink=S(224.,226.88,t-.48*id)
    sink[last]=S(1.,1.66,u[last])
    y=.054+.033*id+.27*(1-S(1.17,2.13,u))+.015*np.sin(4.*u)-.68*sink
    y[last]=.057-.66*sink[last]
    p=xyz(run*np.cos(theta),y,run*np.sin(theta))
    p[-1]=track.path(t,[
        (213.2,1.16,1.62,.62),(214.843,.7,1.42,.46),
        (215.575,.37,1.1,.23),(216.306,.18,.69,.14),
        (216.86,-.03,.41,.20),(217.38,-.36,.28,.52),
        (218.,-.79,.18,.55),(218.68,-1.37,.052,.26),
        (219.65,-2.18,.064,-1.12),(220.8,.14,.05,-2.96),
        (221.8,2.87,.05,-.68),(222.89,1.12,.05,2.39),
        (224.,-1.68,.043,.65),(225.09,-.4,.04,-.77),(226.31,.18,-.15,-.12),
        (227.6,.1,-.64,.1)])
    anchor=on_flower(t,np.arange(len(q)),.68)
    w=mix(anchor,p,k[:,None])
    w+=xyz(.11*np.sin(theta),.32+.14*id,.14*np.cos(theta))*np.sin(pi*k[:,None])
    return age,k,w

def bloom(s,t,scale,opened,gap,bright):
    A=axis(t)
    q,phi,id=layout()
    g=corolla.flower(s,height(t)*UP,1,radius(t)*scale,A,openness=opened,
                     hole=gap,key=KEY,n=N,bright=bright)
    if g is None:return
    if gap==0:
        g[-1,3]*=S(224.,221.,t)
        g=g[:-1]
    # Use a signed elevation to keep even the released petals continuous.
    g[:,4]=np.arctan(.15)
    g[:,5]=np.arctan2(A[1],A@np.cross(XAX,UP))
    g[:,6]=phi
    return g

def rose(s,t):
    q,phi,id=layout()
    gap=(.031+.302*S(201.6,204.58,t))*S(205.69,204.58,t)
    opened=S(201.4,204.54,t)
    g=bloom(s,t,1.,opened,gap,1.33 if t<204.598 else .78)
    if opened<1:
        g[:,11]=.39+.16*S(201.4+1.48*(1-q),203.01+1.48*(1-q),t)
        g[:,9]*=1+.86*(1-opened)
    if 204.8<t<217.:embroidery(s,t)
    if t<213.2:return
    age,k,p=detach(t)
    # Rotate the real petal about its material centre, not the base of the rose.
    r,z=local(q,id,.68)
    g[:,3]=mix(g[:,3],.26+.16*id,k)
    g[:,4]+=k*(.86+.27*age)
    g[:,5]+=k*(.35*np.sin(age*2.15+phi)-.51)
    g[:,6]+=k*(1.13+.33*age)
    g[:,11]=np.where(age>0,2+k,.55)
    a,b,c=g[:,4:7].T
    U=xyz(np.cos(a),0,-np.sin(a))
    B=xyz(-np.sin(b)*np.sin(a),np.cos(b),-np.sin(b)*np.cos(a))
    R=U*np.cos(c[:,None])+B*np.sin(c[:,None])
    g[:,:3]=p-g[:,3:4]*(r[:,None]*R+z[:,None]*np.cross(U,B))
    # Keep each ripple centred on the actual impact while the petal drifts on.
    theta,run=spiral(2.10,t-age+2.10,phi,id)
    if 218.68<=t<221.4:s.ring(-1.37,.26,t-218.68,1.24)
    for j in np.argsort(age):
        if j not in (len(q)-1,len(q)//2) and 2.1<age[j]<4.:
            s.ring(run[j]*cos(theta[j]),run[j]*sin(theta[j]),age[j]-2.10,.34)
    return p

def whorl(s,t,p):
    # Underlying red layers follow their guards, then separate on the water.
    n=276
    (a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,1861)
    birth=217.33+4.92*a
    age=t-birth
    u=S(0.,1.29,age)
    parent=len(p)-2-(a*29).astype(int)
    angle=.88*(t-219.)-6.57*b+pi*(c>.5)+1.38+.072*X
    radius=(.51+3.24*b+.075*Y)*(1-.64*S(222.88,226.65,t-.48*d))
    sink=S(224.45,226.67,t-1.24*b)
    q=xyz(radius*np.cos(angle),.029+.01*e-.24*sink,radius*np.sin(angle))
    q=mix(p[parent],q,u[:,None])
    q[:,1]+=(.07+.14*f)*np.sin(pi*u)
    size=(.032+.043*g)*S(0.,.58,age)*S(.67,.08,sink)
    size*=S(.60,1.21,np.linalg.norm(q-s.eye,axis=1))
    s.petals(q,1,size,1862,rpy=(angle,1.45+.16*Y+.75*(1-u),tau*h+.55*age),
             bright=.81,spread=.08,metal=.15,close=True)
    # Broken reflections of the blue rim skim the moving wave crests.
    strength=window(218.66,219.99,223.8,226.79,t)
    for j in range(8):
        a=np.linspace(0.,1.,44)
        th=2.4*j+.26*(t-219.)+a*(.24+.3*(j%3))
        r=(1.56+.34*j+.021*np.sin(24*th+t))*(1-.36*S(222.,226.,t))
        s.trails.append((xyz(r*np.cos(th),.014,r*np.sin(th)),0,.017,.17*strength))

def shedding(s,t,p):
    if t<216.306:
        q=track.path(t,[
            (213.2,5.7,2.87,7.25,51,-2),(213.65,4.85,1.53,6.05,50,-1),
            (214.11,3.92,-.34,4.49,54,1),(214.59,2.61,-.71,3.28,55,3),
            (215.04,1.21,-.51,2.58,49,2),(215.575,.31,-.14,1.72,38,0),
            (216.01,-.15,.04,.83,29,-2),(216.306,-.09,.07,.37,36,-1)])
        aim(s,p[-1]+q[:3],p[-1],q[3],q[4],.0018)
    elif t<219.:
        ride(s,t,
          (216.306,1.64,.13,1.69,0,1.13,0,65,.001,.001,1),
          (216.7,.95,.075,1.72,0,.84,.12,59,.001,.001,0),
          (217.038,.21,.051,1.78,-.12,.55,.26,45,.001,.001,-1),
          (217.445,-.67,.065,1.81,-.41,.35,.51,34,.002,.001,-2),
          (218.05,-1.97,.13,1.39,-.84,.22,.46,28,.002,.001,0),
          (218.55,-2.04,.27,.59,-1.21,.091,.37,34,.002,.001,2),
          (219.,-1.95,.19,.16,-1.74,.05,-.12,45,.001,.001,1))
    elif t<222.16:
        # A near-nadir camera with constant bearing. Only the rose spins.
        x,z,y,f=track.path(t,[
            (219.,-1.76,-.12,3.37,38),(219.47,-1.51,-.45,5.42,46),
            (219.965,-.53,-.39,8.36,51),(220.69,0,0,9.63,47),
            (221.43,.09,.04,8.96,44),(222.16,.01,.02,7.02,56)])
        aim(s,V(x,y,z+.027*y),V(x,0,z),f)
    elif t<225.087:
        # Look up through the red circle, then clear the high rim into plan view.
        ride(s,t,
          (222.16,1.55,.086,1.08,0,1.59,0,61,.001,.001,1),
          (222.52,2.85,.27,.61,0,1.04,0,55,.001,.001,2),
          (222.892,3.76,1.47,-.65,0,.66,0,54,.001,.001,1),
          (223.28,3.4,3.87,-1.32,0,.37,0,49,.001,.001,0),
          (223.624,1.33,5.86,-.96,0,.14,0,41,.001,.001,-1),
          (224.01,.45,5.18,-.31,0,.13,0,38,.001,.001,-1),
          (224.356,.31,4.67,-.15,0,.28,0,31,.001,.001,0),
          (225.087,.22,3.04,-.041,.16,2.23,.03,33,.001,.001,0))
    else:
        leaf=p[len(p)//2]
        if t<RAIN:
            a=RAIN-t
            drop=leaf+UP*(.046+.14*a+1.62*a*a)
            s.drop=(tuple(drop),.042,1.17)
            target=mix(leaf,drop,S(RAIN,225.28,t))
        else:
            target=leaf.copy()
            target[1]=max(.018,target[1])
        q=track.path(t,[
            (225.087,.14,.48,.72,32,0),(225.4,.27,.24,.47,29,-1),
            (225.819,.31,.03,.21,33,-2),(226.15,.52,-.15,.11,39,0),
            (226.55,1.03,-.28,-.2,42,2),(226.88,1.38,.21,-.33,35,1),
            (227.25,.76,.68,-.09,40,0),(227.6,.11,.44,.04,44,0)])
        e=target+q[:3]
        e[1]=max(.07,e[1])
        aim(s,e,target,q[3],q[4],.002)
        spray(s,V(.145,0,.382),.136,.98,t-226.84,56)
        s.ring(.145,.382,t-226.84,1.7)
    if t>217.33:whorl(s,t,p)

def solo(s,t):
    P,A,H=stick(t)
    G=P+.115*violin.L*A
    if t<230.941:
        ride(s,t,
          (227.6,-2.55,.10,5.9,-.4,1.35,0,40,.001,.001,-1),
          (228.014,-2.05,.11,5.1,-.35,1.36,0,42,.001,.001,0),
          (228.746,-.72,.18,3.81,-.25,1.39,0,46,.001,.001,1),
          (229.12,1.62,.21,3.42,-.22,1.36,.08,43,.001,.001,2),
          (229.478,3.15,.31,1.91,-.26,1.45,0,41,.001,.001,1),
          (230.21,2.31,.42,-2.06,-.26,1.44,0,48,.001,.001,-2),
          (230.61,.69,.24,-3.69,-.16,1.39,0,42,.001,.001,-1),
          (230.941,-1.44,.14,-3.49,-.18,1.45,0,41,.001,.001,0))
    elif t<233.868:
        q=track.path(t,[
            (230.941,-.56,.06,.51,.11,31,-1),(231.37,-.39,.23,.62,.17,36,1),
            (231.673,-.22,.33,.73,.26,41,2),(232.04,.24,.45,.89,.57,48,2),
            (232.405,.67,.28,.71,.80,45,1),(233.137,.84,-.11,.24,.92,32,0),
            (233.55,.62,-.24,-.17,.61,37,-1),(233.868,.38,-.25,-.34,.24,42,0)])
        C=mix(G,H,q[3])
        aim(s,C+q[:3],C,q[4],q[5],.0025)
    elif t<236.7:
        ride(s,t,
          (233.868,-2.43,3.02,-2.51,-.23,1.42,0,41,.001,.001,0),
          (234.22,-3.42,2.28,-.68,-.31,1.44,0,39,.001,.001,1),
          (234.6,-3.44,1.05,1.53,-.21,1.41,0,40,.001,.001,2),
          (235.05,-1.95,.22,3.56,-.18,1.44,.08,44,.001,.001,1),
          (235.332,-.77,.12,3.85,-.04,1.43,.08,43,.001,.001,0),
          (236.064,.06,.27,3.52,-.19,1.48,0,39,.002,.001,-1),
          (236.7,.77,.69,2.62,-.26,1.56,0,43,.002,.001,0))
    else:
        q=track.path(t,[
            (236.7,-.29,.03,.62,32,1),(237.17,-.02,.08,.58,34,0),
            (237.527,.28,.12,.52,37,-1),(238.,.68,.21,.37,43,-2),
            (238.52,1.07,.33,-.1,51,0),(238.99,.87,.56,-.93,52,1),
            (239.42,.25,.91,-1.57,47,1),(239.722,-.51,1.18,-1.78,55,0)])
        C=mix(gesture(t,-1)[0],V(0,.9,0),S(238.2,239.722,t))
        aim(s,C+q[:3],C,q[3],q[4],.002)
    # Light catches only the moving portion of the wood. No strings, no instrument.
    age=t-227.6
    s.ring(.145,.382,t-226.84,1.1)
    s.ring(0,0,age,.98)
    if .02<age<9.1:
        a=np.linspace(0,min(.26,age),30)
        path=np.array([stick(t-u)[2] for u in a])
        s.trails.append((path,2,.013,.48*window(227.6,228.7,236.28,236.7,t)))
        for beat in (228.746,231.673,234.6):
            x=t-beat
            if 0<=x<2.9:
                Q=stick(beat)[0]
                s.ring(Q[0],Q[2],x,.54)

def goodbye(s,t):
    # Follow the upper current round the point where the last petal went in.
    u=(t-239.722)/3.678
    a=-1.29+tau*(u-.047*sin(tau*u))
    r,y,f=track.path(t,[
        (239.722,3.21,.15,58),(240.1,3.78,.62,55),
        (240.454,4.41,1.23,53),(241.186,4.2,3.72,56),
        (241.917,3.58,5.21,61),(242.27,3.84,6.72,57),
        (242.649,4.24,8.48,48),(243.4,5.15,11.56,52)])
    e=V(r*cos(a),y,r*sin(a))
    mid=.5*(current(t,1,.47,0.,.4,0.,0.,0.)+current(t,-1,.47,0.,.4,0.,0.,0.))
    aim(s,e,mid*.79+UP*.24,f,2*sin(tau*u))

def first_frame():
    s=prelude.scene(.5)
    return s.eye,s.at,s.fov,s.roll,s.focus,s.dof,s.lens

OPENING=first_frame()

# The ruined house is fixed in world space. Stage the morning in open water
# outside its entrance, keeping the bow, spray, wakes and camera in one frame.
SHORE=V(6.4,0,17.2)

@lru_cache(1)
def ivy():
    # A pair of runners winds up each rib, with gaps at the broken panes.
    n=17*2*32
    (a,b,c,d,e,f,g,h,i,j),_=seeds(n,1871)
    idx=np.arange(n)
    bay=idx//64
    side=np.where((idx//32)%2,-1.,1.)
    u=.065+.805*((idx%32)+.75*a)/32
    x,y=house.section(u)
    x1,y1=house.section(u+.001)
    z=house.Z0-bay*house.BAY
    axis=unit(xyz(side*(x1-x),y1-y,0.))
    normal=unit(xyz(side*(y1-y),x-x1,0.))
    th=idx*2.4+u*4
    facing=normal*np.cos(th[:,None])+xyz(0.,0.,np.sin(th))
    P=xyz(side*x,y,z)+.081*facing
    T=unit(facing+.6*axis+xyz(.35*(a-.5),.3*d,.35*(c-.5)))
    length=(.083+.144*b)*(.75+.25*np.sin(16*u+bay))*(.36+.64*S(.2,.37,f))
    birth=227.62+7.6*u+.48*bay+2.27*c
    return P,T,normal,axis,length,birth

def morning(s,t):
    s.house=0.
    s.core=(0,1.5,0)
    s.eye=s.eye+SHORE
    s.at=s.at+SHORE
    for batch in s.groups:
        for g in batch:g[:,:3]+=SHORE
    for p,*_ in s.silk:p+=SHORE
    for row in s.fog:row[:,:3]+=SHORE
    s.trails=[(p+SHORE,*params) for p,*params in s.trails]
    s.sprays=[(p+SHORE,*params) for p,*params in s.sprays]
    s.rings[:s.nr,0]+=SHORE[0]
    s.rings[:s.nr,1]+=SHORE[2]
    P,T,N,D,length,birth=ivy()
    span=length*S(0.,2.72,t-birth)
    flutter=.085*np.sin(1.6*t+P[:,2]*.74+P[:,1])
    tip=unit(T+flutter[:,None]*D)
    leaf=flora.lay(s,P+tip*span[:,None],.63*N+.76*UP+V(0,0,.61),
                   tip,5.,span,1872,.98)
    leaf[:,10]=flora.code_(.48)
    leaf[:,11]=3.
    # Two low banks, a gap down the middle for the reflected sun.
    (a,b,c,d,e,f,*_),_=seeds(108,1873)
    x=-29+68*a+.56*np.sin(.26*t+5*b)
    z=np.where(c<.47,6.7,-14.)+4.*b
    alpha=(.042+.061*d)*(.26+.74*S(1.,5.,abs(x-12)))
    mist(s,xyz(x,.08+.31*e,z),.84+1.48*f,.30,alpha)

def last_red(s,t,H,A):
    # A single guard catches on the bud, lifts with the gust and settles.
    land=249.967
    age=t-land
    k=S(247.04,land,t)
    start=H+.087*A+.059*UP
    stop=V(-.59,.032,.64)
    p=mix(start,stop,k)+sin(pi*k)*V(-.09,.36,.15)
    d=max(0.,age)
    p+=V(.21,.006*sin(3*d),.09)*(1-exp(-.78*d))
    s.hero(p,1.,.062*S(244.84,246.8,t),(.6+2.4*k,1.42-.83*sin(pi*k),.6+.38*k+.13*d),
           .79,1880,.78,.13)
    for delay,power in ((0.,1.11),(.39,.65),(.91,.29)):
        s.ring(stop[0],stop[2],age-delay,power)
    if 0.<age<3.8:
        a=np.linspace(0,tau,140)
        for j in (0,1):
            r=(.62-.11*j)*age
            pts=stop+xyz(r*np.cos(a),-.019,r*np.sin(a))
            s.trails.append((pts,0,.01,.12*window(0.,.2,.51,3.8,age)))

def empty(s,t):
    P,A,H=stick(t)
    age=t-HIT
    Q=stick(HIT)[2]*V(1,0,1)
    last_red(s,t,H,A)
    for j,w in enumerate((1.,.69,.37)):
        point=mix(Q,V(.165,0,-.17),1-w)
        spray(s,point,.24*w,1.48*w,age-.085*j,91+j)
        if age<5.2:
            s.ring(point[0],point[2],age-.085*j,w*1.5)
            s.ring(point[0],point[2],age-.45-.085*j,.48*w)
    if t<246.308:
        ride(s,t,
          (243.4,1.33,.1,3.13,.12,1.03,-.1,43,.001,.001,0),
          (244.113,-.08,.15,2.86,.01,1.03,-.1,38,.001,.001,1),
          (244.845,-.62,.27,2.34,-.49,1.05,.13,42,.001,.001,2),
          (245.22,-.92,.34,2.06,-.96,.84,.32,43,.001,.001,1),
          (245.576,-1.12,.10,1.72,-1.33,.10,.52,38,.002,.001,0),
          (245.89,-1.22,.13,1.46,-1.32,.09,.51,42,.002,.001,-1),
          (246.308,-1.30,.22,1.30,-1.31,.08,.48,48,.001,.001,-1))
    elif t<249.235:
        ride(s,t,
          (246.308,-1.31,1.81,.62,-1.32,0,.54,42,.001,.001,1),
          (246.68,-1.03,3.68,.77,-1.08,0,.57,47,.001,.001,0),
          (247.04,-.76,6.25,.93,-.82,0,.63,51,.001,.001,-1),
          (247.772,-.16,9.81,3.47,-.55,0,.31,47,.001,.001,0),
          (248.503,1.85,10.02,8.47,-.51,0,.26,43,.001,.001,1),
          (249.235,3.89,7.19,13.33,-.49,.19,.21,45,.001,.001,0))
    elif t<252.:
        ride(s,t,
          (249.235,-.07,.083,1.39,-.68,.13,.34,41,.002,.001,0),
          (249.61,-.54,.092,1.53,-.68,.085,.31,39,.002,.001,1),
          (249.967,-1.09,.11,1.83,-.64,.065,.23,40,.002,.001,1),
          (250.698,-1.68,.14,1.86,-.87,.09,.4,30,.002,.001,0),
          (251.43,-1.39,.16,2.24,-.47,.12,.14,35,.004,.002,-1),
          (252.,*OPENING[0],*OPENING[1],OPENING[2],OPENING[5],OPENING[6],OPENING[3],OPENING[4]))
    elif t<255.:
        # A last pass from the floating petal across the shoot to the bud.
        ride(s,t,
          (252.,-.31,.23,1.29,-.43,.05,.64,32,.003,.001,0),
          (252.53,-.59,.33,1.17,-.62,.073,.50,34,.003,.001,0),
          (253.05,-.97,.38,1.03,-.89,.10,.41,37,.002,.001,0),
          (253.625,-1.27,.32,1.16,-1.27,.092,.67,32,.002,.001,0),
          (254.357,-1.54,.21,1.17,-1.30,.102,.72,28,.002,.001,0),
          (255.,-1.69,.19,1.20,-1.32,.112,.73,29,.002,.001,0))
    else:
        # Keep a locked horizon and the upper third clear for the end titles.
        u=(t-255.)/4.
        # Almost constant apparent recession, with the roof held at frame left.
        eye=V(2.,3.16,14.5)+V(9.,2.05,19.)*(np.expm1(.78*u)/np.expm1(.78))
        forward=norm(V(.036,.082,-1.))
        aim(s,eye,eye+forward*np.linalg.norm(eye-H),42.+10.*u,0.,.0006)
    s.fade=S(259.,257.46,t)
    s.dust*=S(255.,250.,t)

def scene(t):
    if 189.76<=t<213.2:return fourth(t)
    s=world(t)
    if t<189.76:waterline(s,t)
    if t<255.:blue(s,t)
    if t>=198.5:wood(s,t)
    if 201.4<=t<227.6:
        p=rose(s,t)
        if t>=213.2:shedding(s,t,p)
        if t<203.1:
            spray(s,ZERO,.39,2.61,t-200.527,18)
            s.ring(0,0,t-200.527,1.44)
    elif 227.6<=t<239.722:
        solo(s,t)
    elif 239.722<=t<243.4:
        goodbye(s,t)
    elif t>=243.4:
        empty(s,t)
    if t>=227.6:morning(s,t)
    if not 201.4<=t<204.598:
        forward=norm(s.at-s.eye)
        right=norm(np.cross(forward,UP))
        up=np.cross(right,forward)
        s.light=norm(.76*right+.66*up+.37*forward)
    return s
