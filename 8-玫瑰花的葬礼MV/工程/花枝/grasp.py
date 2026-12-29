"""49.28–73.62. The tighter the grip, the sooner the petal slips away."""
from math import pi, tau, sin, cos, exp
from functools import lru_cache
import numpy as np
from wind import V, S, mix, seeds, Shot
from track import path
from verse import base, branch, ride, spline
from flora import face, unit, lay, code_
from residue import night
import bed, hands, corolla, prelude, violin, verse

CUTS = [49.28, 52.17, 55.11, 58.86, 61.02, 63.80, 67.10, 70.70, 73.62]
UP = V(0,1,0)
HIT = 60.866
BREAK = 64.834
KISS = 69.2245
SEAT = V(.4,1.9,-1.2)
SHELL = V(-.45,9.45,-3.1)
SALVOS = (BREAK, BREAK+2.927, BREAK+5.854)
GUARD = 33


def norm(v):
    return v / np.maximum(1.e-10,np.linalg.norm(v,axis=-1,keepdims=True))


def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)


def look(s,eye,at,fov,roll=0.,iris=.003):
    s.look(eye,at,fov,iris,.54*iris,roll)
    s.focus = float(np.linalg.norm(at-eye))


def line(s,p,c,w,k):
    if k>.001 and w>0:
        s.trails.append((p,c,w,float(k)))


@lru_cache(None)
def resting(side):
    # Reconstruct the last silent bow stroke in hand coordinates.
    q=6.30+.92*3.7*.5
    M,O=prelude.pose(q)
    origin=O
    L=violin.L
    scale=.80*L
    sink=V(0,-.16,.03)
    b=prelude.bowing(q)
    if side<0:
        a=prelude.arm(q)
        D=norm(V(-cos(a),.03,sin(a)))
        Z=V(sin(a),0,cos(a))
        P=prelude.world(M,O,V(0,violin.CONTACT,.182)-1.18*b*D+.013*Z)
        A=M@D
        P=P+L*.115*A+sink
        N=norm(M@Z-A*(A@(M@Z)))
        J=np.cross(A,N)
        F=J*cos(.25)-N*sin(.25)
        B=N*cos(.25)+J*sin(.25)
        O=P-scale*(.128*F-.078*B)
        h=sin(pi*b)-1.1
        curl=[(i+.10*h,j-.12*h,k) for i,j,k in hands.HOLD]
        return O,-A,F,B,curl,hands.THUMB,V(-.7,.25,-.3)
    X,Y,Z=M.T
    O=prelude.world(M,O,(0,1.205,violin.board(1.205)+.012))+.7*sink+scale*(.150*X+.012*Z)
    F=norm(.95*Z-.26*X+.10*Y)
    B=norm(.95*X+.26*Z)
    B=norm(B-F*(B@F))
    tips=[]
    for _,st,se in prelude.stops(q):
        y=1.42-1.02*(1-2**(-se/12.))
        p=prelude.world(M,origin,((st-1.5)*.0125+.016,y+.005,violin.board(y)+.087))+.7*sink
        tips.append((p-O)/scale)
    return O,-Y,F,B,tips,[(-.058,-.100,-.045),(-.060,-.125,-.120),(-.045,-.085,-.190)],V(.5,-.2,-.6)


def grip(t):
    # Pull the red clear of the wood before raising the bud.
    pull=S(51.45,53.126,t)
    lift=S(52.42,54.86,t)
    pinch=S(54.9,58.70,t)
    release=S(59.34,60.65,t)
    pressure=pinch*(1-release)
    sw=.05*sin(1.1*t)*(1-pull)
    red=V(-.503+.3*sw,.868,.165)+pull*V(.24,.23,.61)+lift*V(.30,.82,.18)
    beat=min(t,58.1)+.30*np.tanh(max(0.,t-58.1)/.30)
    red+=pinch*V(-.18,-.26,.18)+V(.035*sin(3*beat),.035*cos(2*beat),0)*pressure
    axis=norm(V(.1*(1-pinch),-.04-.49*pinch,1.))
    R=.47-.11*pinch+.04*release
    root=red-axis*(.87*R)*pull
    centre=root+axis*(.51*R)*pull
    return red,centre,root,axis,R,pressure


def palms(s,t,centre,pressure):
    for side,key in ((-1,2000),(1,2100)):
        O0,U0,F0,B0,bends,thumb,wind=resting(side)
        u=S(49.28,50.24,t-.032*(side+1))
        v=S(50.10,51.74,t-.014*(side+1))
        close=S(51.13,53.23,t)
        recoil=S(59.37,60.94,t)
        turn=S(49.29,51.27,t-.035*(side+1))
        # Both palms open outwards first, leaving a clear vertical shaft.
        far=V(-.34+side*1.02,1.68+.042*side,.04-.20*side)
        reach=.365+.02*(1-close)-.104*pressure+.30*recoil
        target=centre+V(side*reach,-.048+side*.027+.085*recoil,-.105+.026*pressure-.22*recoil)
        O=mix(mix(O0,far,u),target,v)+V(side*.075,.084,-.14)*sin(pi*v)
        F1=norm(V(-side*(.54-.50*close-.14*pressure+.35*recoil),.13-.15*close-.55*recoil,1.))
        B1=norm(np.cross(UP,F1))*side
        F=norm(mix(F0,F1,turn)+sin(pi*turn)*V(-.55*side,-.25,.16))
        B=mix(B0,B1,turn)+V(0,-.35*side,.5)*sin(pi*turn)
        B=norm(B-F*(B@F))
        U=norm(mix(U0,-side*np.cross(F,B),turn))
        scale=mix(.80*violin.L,1.46,u)
        curl=close*(.32+.26*pressure)*(1-.82*recoil)
        th=mix(thumb,[(-.096,-.104,-.032),(-.137,-.035,-.048-.035*curl),
                      (-.118,.064,-.06-.08*curl)],u)
        flex=[];tips=[]
        for i,length in enumerate((.234,.258,.244,.191)):
            k=curl*(1-.08*abs(i-1))
            flex.append((.085+.50*k,.14+.89*k,.075+.45*k))
            if side>0:
                a=(i-1.5)*.047
                dest=V(a*(1.44-.38*k),length*(.963-.56*k),-length*(.17+.50*k))
                tips.append(O+scale*mix(bends[i],dest@np.stack([U,F,B]),u))
        if side<0:flex=mix(bends,flex,u)
        hands.hand(s,O,U,F,B,scale,flex,th,spread=1.+.22*u-.82*curl,key=key,t=t,
                   tips=tips or None,bright=1.45+.76*pressure,
                   wind=mix(wind,V(.85*side,.35,-.44),u))


def surface(g,idx,d,v):
    # Evaluate the ordered petal surface at material coordinates (petal.vert).
    p=g[idx].astype(float)
    code=(-p[:,10]+.5).astype(int)
    i=code&63
    count=(code>>6)&63
    hole=(code>>12)/2048.
    q=i/(count-1)
    o=np.clip((p[:,11]-.39)/.16,0,1)
    ph=tau*p[:,8]
    a=d*mix(2.25,1.10,S(0,.42,q))*(.66+.34*v)
    e=np.maximum(0,(i+mix(.86,.52,q)*a/2.39996)/(count-1))
    K=.9+1.45*o
    phi=.07+(.18+.65*o)*np.expm1(K*e)/np.expm1(K)
    length=(.83+.17*S(0,.7,q))*(.965+.07*p[:,8])
    top=S(.55,1.,v)
    rho=v*length*(1+top*(.045*np.exp(-38*d*d)+.012*np.sin(4.6*d+ph)+.007*np.sin(9.3*d-1.7*ph)))
    psi=phi+np.sin(np.minimum(phi,1.5707))*((2.2+2*o)*1.95653*rho*np.minimum(0,1.27689*rho-1)**2
                                          +.86*o*np.minimum(1,e*e)*S(.70,1.08,rho))
    psi-=.045*(1-np.minimum(1,e*3))*S(.45,.85,rho)
    psi+=o*q**1.5*(.17*S(.76,1.,v)**2+.075*d**4*top)+.018*q*top*np.sin(5.1*d+ph)
    r=hole+(1-hole)*rho*np.sin(psi)
    az,el,spin=p[:,4],p[:,5],p[:,6]+a
    X=xyz(np.cos(az),0,-np.sin(az))
    N=xyz(np.sin(az)*np.cos(el),np.sin(el),np.cos(az)*np.cos(el))
    radial=X*np.cos(spin)[:,None]+np.cross(N,X)*np.sin(spin)[:,None]
    return p[:,:3]+p[:,3,None]*(radial*r[:,None]+N*(rho*np.cos(psi))[:,None])


def casing(s,t,root,axis,R,pressure):
    if t<51.39:return
    shut=S(52.08,54.54,t)
    root=root-.095*axis*S(52.62,51.93,t)
    g=s.rose(root,0,R,axis,turn=.32-1.35*shut-.72*pressure,key=2530,n=246,
             openness=.99-.24*shut-.53*pressure,bright=.98+.30*pressure,hole=.209)
    q=corolla.rows(g)
    (a,*_),_=seeds(len(g),2531)
    w=S(0.,1.,(t-51.39-.94*q-.16*a)/1.18)
    # All whorls share a single receptacle, including the growing guards.
    g[:,3]*=w**1.22
    g[:,6]+=.22*(1-w)
    g[:,9]*=1+.09*pressure*np.sin(31*t+q*4)
    g[:,11]+=.003*pressure*q*np.sin(34*t+q*8)
    # Two overlapping fans grow from the gaps between the actual fingers.
    # Their tips close behind the retreating lens, then curl under the guards.
    finger=np.array([s.silk[j][0][-1] for j in (0,1,2,3,6,7,8,9)]).reshape(2,4,3)
    P=.5*(finger[:,:-1]+finger[:,1:]).reshape(6,3)
    y=np.tile([1.,0.,-1.],2)
    side=np.repeat([-1.,1.],3)
    open_=S(51.56,52.16,t-.10*(1-y))
    fold=S(52.19,53.63,t-.095*(1-y))
    lip=norm(xyz(-side*.79,.32*y,.72-1.61*fold))
    out=norm(xyz(.55*side,.24*y,1.-1.62*fold))
    anchor=mix(P,root+R*xyz(.34*side,.26*y,.15),fold[:,None])
    scale=open_*(.075+.018*fold)
    fan=lay(s,anchor+lip*(.57*scale[:,None]),out,lip,0,scale,2533,1.10)
    fan[:,3]=scale
    # A white, shivering rim follows the actual outer lips.
    if pressure>.005:
        idx=np.repeat(np.arange(len(g)-7,len(g)),27)
        d=np.tile(np.linspace(-.70,.70,27),7)
        edge=surface(g,idx,d,.994).reshape(7,-1,3)
        for i,p in enumerate(edge):
            line(s,p+.0016*axis,3,.0085*pressure,(.63+.15*sin(28*t+i)) * pressure)


def slip(t,red):
    # Keep the take-off velocity through the ballistic part.
    u=S(59.18,59.84,t)
    fall=np.clip((t-59.59)/(HIT-59.59),0,1)
    x=max(t-HIT,0)
    p=mix(red,grip(59.59)[0],S(59.19,59.59,t))
    p+=V(.08*u-.35*fall**2+.12*sin(pi*fall),0,.29*u+.38*fall)
    p[1]=mix(p[1]-.104*u,.035,fall*fall)-1.9*x
    return p


def yaw(a):
    return np.array([[cos(a),0,sin(a)],[0,1,0],[-sin(a),0,cos(a)]])


def turn_grip(s,first_group,first_line,p,angle):
    # Turn both wrists together. The fingers, loose petals and lip light follow.
    M=yaw(angle)
    for g in s.groups[0][first_group:]:
        g[:,:3]=p+(g[:,:3]-p)@M.T
        g[:,4]+=angle
    for P,_,A,_,_ in s.silk:
        P[:]=p+(P-p)@M.T
        A[:]=A@M.T
    for i in range(first_line,len(s.trails)):
        P,c,w,b=s.trails[i]
        s.trails[i]=(p+(P-p)@M.T,c,w,b)


def heartlight(s,g,p,t):
    # A red filament catches light on the convex face of the last petal.
    az,el,ro=g[0,4:7].astype(float)
    N=V(sin(az)*cos(el),sin(el),cos(az)*cos(el))
    X=V(cos(az),0.,-sin(az))
    Y=np.cross(N,X)
    X,Y=X*cos(ro)+Y*sin(ro),Y*cos(ro)-X*sin(ro)
    side=np.sign(N@(s.eye-p))
    w=S(49.28,50.16,t)
    y=np.linspace(-.93,.94,65)
    for a in (-.67,.0,.67):
        x=a*np.sqrt(1-y*y)*.667*(1-.42*S(-.1,1.,y))*(1+.05*np.sin(5*y+tau*g[0,8]))
        z=.11*(1-y*y)-.05*y**3+.018*np.sin(3*y+tau*g[0,8])-.825*x*x+.03*np.exp(-26*abs(x))
        P=p+.118*(np.outer(x,X)+np.outer(y,Y)+np.outer(z+.024*side,N))
        line(s,P,1,.013 if a else .023,(.22 if a else .31)*w)
    # Backlight is warm, but the local red emission stays on the petal.
    s.key=mix(s.key,(1.,.71,.49),.77*w)
    back=norm(-.80*N*side+.44*UP-.37*X)
    falling=norm(p-s.eye)
    falling=norm(falling+.57*norm(np.cross(falling,UP)))
    back=norm(mix(back,falling,S(59.31,59.94,t)))
    s.light=norm(mix(s.light,back,.88*w))


def tonight(t):
    s=base(t,1.)
    verse.adrift(s,t)
    s.gilt=.10*S(49.94,49.28,t);s.dust=.59+.16*S(50.1,49.28,t)
    for x,z,age in ((-.45,.14,49.28),(.69,.87,50.199),(-1.18,-.36,50.93)):
        if t<age+3.:s.ring(x,z,t-age,.52)
    red,C,root,axis,R,k=grip(t)
    drift=len(s.trails)
    branch(s,t)
    g=s.groups[0][-1]
    p=slip(t,red)
    g[0,:3]=p
    for i in range(drift,len(s.trails)):
        q,c,r,b=s.trails[i]
        s.trails[i]=(q,c,r,b*S(51.45,49.28,t))
    u=S(51.45,53.10,t)
    fall=S(59.18,HIT,t)
    g[0,4:7]=mix(g[0,4:7],V(.18,-.20,3.0),u)+V(.86*fall,1.58*fall,4.8*fall)
    g[0,5]+=.38*S(49.28,50.1,t)*S(51.52,50.39,t)
    g[0,9]=mix(g[0,9],1.22,S(49.28,49.95,t))
    first=len(s.groups[0])
    palms(s,t,C,k)
    casing(s,t,root,axis,R,k)
    s.eclipse=.42+.54*S(52.4,54.57,t)
    if t<52.17:
        ride(s,t,
          (49.28,.02,4.62,.42,-.1,1.1,0,46,.001,.001,0,3.6),
          (49.76,.29,4.94,.77,-.08,1.35,.19,46,.002,.001,1),
          (50.20,.69,4.68,1.32,-.18,1.32,.19,50,.002,.001,3),
          (50.55,.91,3.72,1.89,-.25,1.22,.13,55,.002,.001,4),
          (50.93,.55,1.69,1.80,-.39,1.04,.15,57,.002,.001,1),
          (51.26,.10,.85,1.36,-.48,1.04,.17,48,.003,.002,-2),
          (51.57,-.14,.76,.98,-.49,.93,.19,39,.004,.002,-2),
          (51.90,-.22,.85,.85,-.45,.93,.31,31,.005,.002,-1),
          (52.17,-.25,.99,.83,-.39,.97,.45,30,.005,.002,0))
    elif t<55.11:
        # Reverse through the throat, skim the lake and reveal the whole nave.
        x,y,z,f,r=path(t,[
          (52.17,.036,-.018,.157,35,0),(52.43,.018,-.012,.235,40,-1),
          (52.80,-.062,-.04,.43,45,-3),(53.126,-.26,-.17,.89,51,-4),
          (53.45,-.63,-.55,2.21,58,-2),(53.86,-.71,-1.23,5.72,60,1),
          (54.24,-.22,-1.64,8.34,54,2),(54.60,.20,-1.63,9.85,49,1),
          (54.88,.37,-1.56,10.22,46,0),(55.11,.40,-1.53,10.27,45,0)])
        look(s,p+V(x,y,z),mix(p,C,S(52.64,53.70,t))+UP*.61*S(53.44,54.85,t),
             f,r,.001+.003*S(53.6,52.4,t))
    elif t<58.86:
        # One and a half turns. Travel in polar coordinates to hold the radius.
        a,r,h,f,bank=path(t,[
          (55.11,-3.141593,2.66,.48,45,-1),(55.44,-2.39,2.51,1.03,46,-3),
          (56.053,-.08,2.09,.44,49,-5),(56.45,1.54,1.89,-.56,48,-4),
          (56.83,2.96,1.63,-.49,45,-2),(57.20,4.16,1.28,.41,42,2),
          (57.62,5.30,1.02,.28,39,3),(58.00,6.02,.81,-.19,36,1),
          (58.35,6.24,.69,-.29,34,0),(58.63,6.274,.65,-.31,33,0),
          (58.86,tau,.644,-.314,33,0)])
        a+=pi
        twist=a-.47*sin(a)*S(58.65,57.40,t)
        turn_grip(s,first,drift,red,twist)
        g[0,4]+=twist
        hub=red+yaw(twist)@(C-red)
        look(s,hub+V(r*sin(a),h,r*cos(a)),mix(hub,p,.87*S(57.42,58.82,t)),f,bank,.0035)
    else:
        x,y,z,f,r=path(t,[
          (58.86,.068,-.084,.248,33,0),(59.18,.064,-.08,.25,33,0),
          (59.55,.012,-.05,.34,36,-2),(59.89,-.20,.018,.58,40,-3),
          (60.20,-.34,.18,.68,43,-1),(60.54,-.25,.32,.52,48,2),
          (60.77,-.09,.25,.29,56,2),(60.91,-.017,.22,.19,64,1),
          (61.02,.016,.285,.151,68,0)])
        turn_grip(s,first,drift,red,pi)
        unwind=pi*S(60.90,59.57,t)
        # The petal clears the mouth before the camera swings under it.
        p+=V(0,0,-.56)*S(59.18,59.84,t)*S(60.84,59.84,t)
        g[0,:3]=p
        g[0,4]+=unwind
        look(s,p+yaw(unwind)@V(x,y,z),p,f,r,.004-.003*S(60.3,60.9,t))
        age=t-HIT
        if age>=0:
            s.sprays=[(p*[1,0,1],.09,1.47,age,13.)]
            s.ring(p[0],p[2],age,1.42)
            s.ring(p[0],p[2],age-.066,.86)
            s.bang=1.1*exp(-8*age)
    heartlight(s,g,p,t)
    bed.grow(s,0.)
    return s


# Two currents rise through the same hole in the sky, then part over the lake.
RED=((-1.9,-9,-2),(.52,-6.7,-.5),(1.41,-3.8,.46),(1.44,-.05,-.33),
     (2.68,3.32,-1.01),(4.4,5.26,-3.1),(3.57,4.35,-5.2),
     (1.37,2.82,-4.46),(-.58,1.24,-2.70),(.4,1.9,-1.2))
BLUE=((-4.1,-9,-2),(-1.50,-6.7,-.7),(-1.14,-3.8,.15),(-1.67,0,-.42),
      (-2.04,3.12,-1.44),(-3.2,5.66,-3.8),(-5.7,4.18,-4.12),
      (-6.64,1.24,-1.6),(-4.24,.66,.26),(-2.93,1.44,-.94))


def head_at(t,col):
    arrival=67.64 if col else 71.54
    return path(t,[(61.02,.086),(61.907,.164),(62.74,.26),(63.8,.358),
                   (64.834,.551),(66.1,.75 if col else .627),
                   (arrival,1.05),(arrival+1.6,1.36)])[0]


def leader(s,t):
    # The falling petal resurfaces at the head of the red current.
    x=t-61.02
    p=V(-.404,-.258,1.805)+V(.21,-1.90,-.29)*x+V(.31,1.37,-.26)*x*x
    w=head_at(t,1)+.012
    p=mix(p,spline(RED,[w])[0],S(61.39,62.66,t))
    g=lay(s,p[None],V(.18,.23,1.),V(.50,-1,.03)[None],1.,np.array([.118]),1304,1.33)
    g[0,3]=.118*S(1.03,.975,w)
    g[0,10]=code_(.66);g[0,11]=2.6
    g[0,4:7]=V(1.04,1.38,7.8)+V(-.73*x,-1.67*x,2.32*x)


def currents(s,t):
    if t<67.64:leader(s,t)
    for col,pts in ((1,RED),(0,BLUE)):
        head=head_at(t,col)
        if head>1.32:continue
        (a,b,c,d,e,*_), (X,Y,Z,_)=seeds(490,2600+col)
        w=head-.32*a
        theta=30*w+2.1*t+tau*b
        rad=(.035+.22*c)*(.85+.4*np.sin(16*w)**2)*S(1.04,.8,w)
        P=spline(pts,w)+xyz(rad*np.cos(theta)+.051*X,.09*Y,rad*np.sin(theta)+.04*Z)
        size=(.024+.035*d)*S(0,.045,w)*S(1.,.93,w)*S(61.03,61.70,t)
        size*=S(1.18,1.68,np.linalg.norm(P-s.eye,axis=1))
        size*=S(-.04,.11,P[:,1]) if s.water else S(.05,-.14,P[:,1])
        s.petals(P,col,size,2600+col,spin=1.56,bright=1.42,metal=.12,close=True)
        u=np.linspace(max(0,head-.27),min(head,1.),95)
        Q=spline(pts,u)
        Q=Q[Q[:,1]>.015] if s.water else Q[Q[:,1]<0]
        if len(Q)>3:line(s,Q,col,.039,.63*S(61.02,61.87,t)*S(1.22,1.,head))


def under(t):
    s=night(Shot(t))
    s.deep();s.below=1.;s.water=0.;s.gilt=0.
    s.sun=V(-.18,.285,-1.);s.eclipse=.88;s.galaxy=1.;s.dust=.26
    s.chill=.58;s.key=(.65,.81,1.)
    s.light=V(-.27,.91,.28)
    # Complete the inversion below the surface, where there is no horizon.
    ride(s,t,
       (61.02,-.388,-.025,1.93,-.404,-.258,1.805,68,.002,.001,0),
       (61.12,-.35,-.22,1.966,-.384,-.435,1.78,65,.002,.001,-3),
       (61.27,-.23,-.66,2.17,-.342,-.69,1.68,60,.003,.001,-16),
       (61.50,.29,-1.53,2.58,-.23,-.88,1.24,55,.003,.001,-57),
       (61.907,1.02,-3.83,2.96,.06,-1.32,.74,62,.002,.001,-132),
       (62.30,.7,-5.54,2.13,.08,-.77,.09,66,.002,.001,-169),
       (62.70,.06,-5.91,1.36,-.04,-.29,-.23,63,.002,.001,-180),
       (62.99,-.37,-5.40,1.10,-.09,-.1,-.27,56,.002,.001,-180),
       (63.31,-.48,-3.93,.87,-.12,.52,-.44,56,.002,.001,-180),
       (63.60,-.22,-1.81,.85,-.17,1.35,-.46,67,.001,.001,-180),
       (63.80,.05,-.035,.95,-.16,2.86,-.65,72,.001,.001,-180))
    # A second half turn straightens the remembered sky on the way up.
    s.roll-=180*S(62.38,63.79,t)
    # Refraction, sky and shafts all come from water.glsl.
    currents(s,t)
    return s


def lake(t):
    s=night(Shot(t),.42)
    join=S(71.26,73.616,t)
    s.silk=[];s.fog=[];s.city=1.-.45*join;s.galaxy=1.;s.eclipse=.88+.06*join
    s.sun=mix(V(-.18,.285,-1.),V(-.06,.27,-1.),join)
    s.fw=1;s.ft=t-(BREAK-1.55)+.884*join
    warm=S(BREAK-.025,BREAK+.25,t)
    s.key=mix((.65,.81,1.),(1.,.72,.46),warm)
    s.light=norm(V(-.94,.30,-.34));s.gilt=(.18+.48*join)*warm
    s.dust=.23+.22*join;s.chill=(.58-.31*warm)*(1-join)
    s.velvet=mix(.80,.55,join)
    s.sky=mix(s.sky,(.010,.006,.012),join)
    s.horizon=mix(s.horizon,(.035,.018,.018),join)
    s.bang=1.4*exp(-5*max(t-BREAK,0))*warm
    s.flash=sum(.010*exp(-((t-cue-.048)/.09)**2) for cue in SALVOS)
    for i,x in enumerate((-1.67,1.44)):
        age=t-63.49+.055*i
        if age<2.5:
            s.ring(x,-.39,age,1.18)
            s.ring(x,-.39,age-.25,.73)
        if age<1.9:
            if not hasattr(s,'sprays'):s.sprays=[]
            s.sprays.append((V(x,0,-.39),.31,2.16,age,22.+i))
    return s


def envelope(age):
    return -np.expm1(-.58*age)/.58


def ballistic(age,velocity):
    f=envelope(age)
    return SHELL+velocity*f[...,None]-UP*(2.75*(age-f)/.58)[...,None]


# Each downbeat fires a crown and two companion shells at different depths.
BURSTS=(
    ((SHELL,8.8),(V(-5.9,8.6,-9.2),5.6),(V(5.2,7.8,-8.6),5.1)),
    ((V(-4.8,3.8,-3.2),4.0),(V(2.85,3.1,-6.8),3.7),(V(-2.6,3.7,-9.1),3.3)),
    ((V(-5.5,5.9,-13.6),5.3),(V(7.2,4.8,-17.),5.5),(V(-10.,4.,-18.),4.6)))


def firework(s,t,i,j):
    age=t-SALVOS[i]
    if age<-.97 or age>4.6:return
    O,speed=BURSTS[i][j]
    key=2750+10*i+j
    if age<.29:
        a=np.linspace(max(-1.12,age-.52),min(0,age),42)
        launch=O+xyz(.29*a,O[1]*a*(.72-.18*a),-.35*a)
        line(s,launch,2,.041,S(-.97,-.56,age)*S(.29,0.,age)*.91)
    if age<=0:return
    n=158 if i==j==0 else (96 if j==0 else 63)
    (a,b,c,d,e,f,*_),_=seeds(n,key)
    h=1.-2*(np.arange(n)+.5)/n
    r=np.sqrt(1.-h*h)
    ang=np.arange(n)*2.39996+.1*a+1.78*j
    vel=xyz(r*np.cos(ang),h,r*np.sin(ang))*(speed*(.79+.28*c))[:,None]
    life=2.69+1.40*e+.42*h
    tails=np.linspace(0,1,16)
    u=np.maximum(0,age-(.55+.82*d[:,None])*tails)
    P=O-SHELL+ballistic(u,vel[:,None,:])
    w=S(0,.15,u)*S(life[:,None],life[:,None]-.8,u)*S(.015,.36,P[:,:,1])
    w*=S(1.20,1.71,np.linalg.norm(P-s.eye,axis=2))
    size=w*(.031-.027*tails)*(.64+.48*b[:,None])
    # The gold grains are real geometry in both the direct and reflected pass.
    s.petals(P.reshape(-1,3),8,size.ravel(),key,bright=1.44,spread=.16,close=True)
    for k in range(0,n,13 if j==0 else 23):
        line(s,P[k,::-1],2,.045+.018*b[k],.68*w[k,0])
    # A fork inherits the position and residual velocity of its parent.
    ids=np.arange(0,n,6)
    born=.57+.76*f[ids]
    dt=np.maximum(0,age-born)
    if dt.max()<=0:return
    pos=O-SHELL+ballistic(born,vel[ids])
    v0=vel[ids]*np.exp(-.58*born[:,None])-UP*2.75*envelope(born)[:,None]
    (phase,rad,heat,*_),noise=seeds(len(ids)*9,key+70)
    v=np.repeat(v0,9,axis=0)*.64+norm(noise[:3].T)*(.87+1.84*rad[:,None])
    dt=np.repeat(dt,9)
    q=np.repeat(pos,9,axis=0)+ballistic(dt,v)-SHELL
    glint=S(0,.075,dt)*S(1.07,.41,dt)*S(.01,.24,q[:,1])
    glint*=S(1.2,1.68,np.linalg.norm(q-s.eye,axis=1))
    lum=.84+1.12*heat+.31*np.sin(19*dt+tau*phase)
    s.petals(q,8,(.011+.019*rad)*glint,key+70,bright=lum,close=True)


def reflections(s,t):
    # Broken columns of light ripple lengthwise towards the observer.
    high=S(64.88,65.74,t)*S(69.16,68.21,t)
    far=S(70.70,71.61,t)
    show=high+.54*far
    u=np.linspace(0,1,86)
    for j,(x,z) in enumerate(((-7,-11),(-4.4,-7.6),(-2.3,-5.5),(.5,-9.1),
                               (3.3,-8.2),(6.,-10.7),(8.2,-12.2))):
        fall=1.9*t+.92*j
        l=6.4+1.63*cos(fall)
        y=.01+0*u
        q=x+.18*np.sin(22*u+fall)+.095*np.sin(73*u-2*fall)+.03*np.sin(196*u+fall)
        pos=xyz(q*(1-.22*u),y,z+l*u)
        line(s,pos,2,.19+.06*sin(fall),(.47+.16*cos(fall))*show)
        line(s,pos+xyz(.13*np.sin(43*u+fall),0,.21),2,.063,.56*show)
    # The shore and its shorter, cooler reflection bracket the warm streaks.
    for k in (-1,1):
        x=k*(1.+21*u)
        line(s,xyz(x,.34+.075*np.sin(41*u),-18.4-.14*x),3,.092,.36*show)
        line(s,xyz(x,.01,-16.7-.15*x+.23*np.sin(34*u+t)),2,.103,.34*show)
    (a,b,c,d,e,f,*_),_=seeds(830,2801)
    th=tau*b+.078*t
    radius=2.4+1.63*np.floor(a*5)+.33*np.sin(th*3)+.32*(d-.5)
    Q=xyz(radius*np.cos(th),.019+.009*f,-3.6+.63*radius*np.sin(th))
    size=(.024+.044*e)*S(1.2,1.83,np.linalg.norm(Q-s.eye,axis=1))
    s.petals(Q,np.where(c<.44,0,1),size,2801,rpy=(th,1.46+.09*d,tau*f),
             bright=.78,metal=.23,close=True)


def willow(s,t):
    for i,cue in enumerate(SALVOS):
        for j in range(3):firework(s,t,i,j)
        for j,(point,_) in enumerate(BURSTS[i]):
            age=t-cue-.76-.24*j
            if 0<=age<2.85:s.ring(point[0],point[2]+1.2,age,1.12)
    reflections(s,t)


def opening(t):
    spread=S(66.94,68.81,t)
    radius=.18+1.32*S(66.33,68.48,t)
    axis=norm(mix(V(.05,1.,.21),V(-.17,.34,.925),spread))
    axis=norm(mix(axis,V(0,0,1),S(71.31,73.616,t)))
    turn=pi-93.520859-4.8*(1-S(66.58,69.52,t))-.14*S(73.616,69.52,t)
    return radius,axis,turn,.09+.91*spread


def dress(s,t):
    R,N,turn,opened=opening(t)
    g=s.rose(SEAT,1,R,N,turn=turn,openness=opened,key=2400,n=347,bright=.76)
    q=corolla.rows(g)
    w=S(0,1,(t-66.12-.91*q)/1.17)
    g[:,3]*=w
    # The current feeds the skirt from behind, in spiral order.
    feed=spline(RED,.77+.23*w)
    g[:,:3]=mix(feed,SEAT,w[:,None])
    g[:,6]+=.75*(w-1)
    return g


def brooch(g):
    idx=np.array([GUARD])
    d=np.array([.04])
    p=surface(g,idx,d,.966)[0]
    U=norm(surface(g,idx,d+.004,.966)[0]-p)
    N=norm(np.cross(U,surface(g,idx,d,.970)[0]-p))
    if N@(p-SEAT)<0:N=-N
    return p+.008*N,U,N


@lru_cache(None)
def ignition():
    g=dress(Shot(KISS),KISS)
    target=brooch(g)[0]
    age=KISS-BREAK
    return (target-ballistic(age,V(0,0,0)))/envelope(age)


def ember(s,t):
    age=min(t,KISS)-BREAK
    p=ballistic(age,ignition())
    if 0<age and t<KISS+.18:
        u=np.linspace(max(0.,age-.39),age,44)
        tail=ballistic(u,ignition())
        line(s,tail,2,.026,1.02*S(KISS+.18,KISS,t))
        s.hero(p,8,.017*S(KISS+.09,KISS,t),bright=1.55,key=2660,metal=.18)
    return p


def floret_sites(g):
    # Eight distinct burns fit on the same folded guard. Other guards light later.
    (a,b,c,d,e,*_),_=seeds(59,2670)
    idx=10+np.arange(len(a))%30
    idx[idx==GUARD]=27
    u=.97*(b-.5)
    v=.91+.072*c
    idx[:8]=GUARD
    u[:8]=(.04,-.025,.105,-.087,.17,.023,.101,-.028)
    v[:8]=(.966,.957,.965,.961,.949,.925,.925,.918)
    A=surface(g,idx,u,v)
    X=unit(surface(g,idx,u+.003,v)-A)
    Z=unit(np.cross(X,surface(g,idx,u,v+.003)-A))
    Z*=np.where((Z*(A-SEAT)).sum(1)<0,-1.,1.)[:,None]
    R=.030+.023*d
    R[:8]=(.051,.035,.037,.032,.043,.032,.036,.030)
    delay=1.10+1.76*a+.31*(3.4-A[:,1])
    delay[:8]=[0,.133,.284,.437,.586,.73175,.893,1.052]
    return A+.008*Z,X,np.cross(Z,X),Z,R,delay,e


def smoulder(s,t,A,X,Y,Z,age):
    # Fragments break off the leading spark and land in sequence.
    for j in range(1,8):
        u=np.clip(1+age[j]/.178,0,1)
        if not 0<u<1:continue
        v=np.linspace(max(0,u-.46),u,19)
        p=mix(A[j-1],A[j],v[:,None])+np.outer(.032*np.sin(pi*v),Z[j])
        line(s,p,2,.0038,.78*S(0,.14,u))
    (a,b,c,d,*_),_=seeds(104,2699)
    i=np.arange(len(a))%8
    x=age[i]-.16*a
    h=np.maximum(0,x)
    drift=xyz(.09*(b-.5),.12+.10*c,.058*(d-.5))+.034*Z[i]
    q=A[i]+h[:,None]*drift-np.outer(.32*h*h,UP)
    live=S(0,.04,x)*S(.57,.21,x)
    s.petals(q,8,live*(.00075+.00128*d),2699,bright=1.20+.45*b,close=True)
    # A single translucent wisp lifts and curls downwind from the first burn.
    u=np.linspace(.0,1.,37)
    x=t-KISS
    f=S(.0,.22,x-1.04*u)*S(1.73,.62,x-.57*u)
    q=A[0]+np.outer(.014+.142*u,UP)+np.outer(.013+.045*u,Z[0])
    q+=np.outer(.048*u+.016*u*np.sin(10*u-4*x),X[0])+.011*np.outer(u*np.cos(7*u-4*x),Y[0])
    s.fog.append(np.column_stack([q,.006+.027*u,.37+.10*u,.102*f*(1.-u)]))


def gild(s,g,t):
    if t<KISS:return
    A,X,Y,Z,R,delay,phase=floret_sites(g)
    age=t-KISS-delay
    smoulder(s,t,A,X,Y,Z,age)
    h=np.maximum(0,-age)
    rain=S(1.15,.75,h)*S(.055,0.,age)
    rain[:8]=0.
    Q=A+xyz(.38*(phase-.5)*h,3.34*h-.52*h*h,.6*h)
    rain*=S(1.20,1.56,np.linalg.norm(Q-s.eye,axis=1))
    s.petals(Q,8,rain*.009,2672,bright=1.29,close=True)
    # Six uneven gold petals with a bent lip and a tiny seed cluster.
    a,b,c=seeds(len(A)*6,2683)[0][:3].reshape(3,len(A),6)
    u=age[:,None]-.017*np.arange(6)
    grow=S(0.,.225,u)
    heat=S(.01,.15,u)*S(.54,.18,u)
    size=R[:,None]*grow*(.89+.11*b)
    theta=tau*(phase[:,None]+np.arange(6)/6)+.094*(a-.5)
    T=X[:,None]*np.cos(theta)[:,:,None]+Y[:,None]*np.sin(theta)[:,:,None]
    lift=.15+.23*c+.86*(1-grow)
    L=T*np.cos(lift)[:,:,None]+Z[:,None]*np.sin(lift)[:,:,None]
    N=Z[:,None]*np.cos(lift)[:,:,None]-T*np.sin(lift)[:,:,None]
    P=A[:,None]+size[:,:,None]*(.51*L+.105*Z[:,None])
    B=lay(s,P.reshape(-1,3),N.reshape(-1,3),L.reshape(-1,3),8,
          .49*size.ravel(),2673,1.)
    B[:,3]=.49*size.ravel()
    B[:,9]=((.28+.48*grow+.56*heat)*(.92+.08*a)).ravel()
    B[:,10]=(.63+.19*b).ravel()
    B[:,11]=.22
    core=R*S(.02,.16,age)
    tips=A[:,None]+core[:,None,None]*(.21*Z[:,None]+.114*T[:,::2])
    s.petals(tips.reshape(-1,3),8,np.repeat(.082*core,3),2676,
             bright=1.04,spread=.16,close=True)
    # A short arc moves from seam to seam as each first catches fire.
    arc=np.linspace(-.65,.65,16)
    for i in range(8):
        k=int(np.argmax(heat[i]))
        if heat[i,k]<.035:continue
        side=np.cross(N[i,k],L[i,k])
        p=P[i,k]+.48*size[i,k]*(np.outer(np.cos(arc),L[i,k])+np.outer(np.sin(arc),side))
        line(s,p+.0012*N[i,k],2,.0023,.52*heat[i,k])


def returning(s,t):
    if t<69.82:return
    # The right-hand current folds back on itself at the wrist.
    join=S(69.82,71.84,t)
    reach=S(71.4,73.12,t)
    handoff=S(72.77,73.616,t)
    if join<=.001:return
    O=V(-2.88,1.35,-.78)+V(1.034,.30,-.155)*reach+V(.01,.105,.17)*sin(pi*reach)
    # Resolve the remaining gap on the pickup into ripple's index macro.
    O=mix(O,V(-1.35587006,1.9008912,-.64617945),handoff)
    F=norm(mix(V(1.,.41-.28*reach,-.14+.10*reach),V(cos(.08),sin(.08),0),handoff))
    B=norm(mix(V(-.20,.93,.51),UP,handoff))
    B=norm(B-F*(B@F))
    U=np.cross(F,B)
    fingers=[(.062+.066*i+.14*(1-reach),.098+.11*i,.07+.07*i) for i in range(4)]
    start=len(s.groups[0])
    final=[(.042,.063,.027)]
    for i in range(3):
        curl=.23+.09*i-.046*sin(i)
        final.append((curl,1.38*curl,.68*curl))
    thumb=mix([(-.097,-.112,-.038),(-.14,-.046,-.076),(-.152,.008,-.16)],
              [(-.078,-.077,-.045),(-.112,.004,-.083),(-.121,.079,-.085)],handoff)
    hands.hand(s,O,U,F,B,1.54-.08*handoff,mix(fingers,final,handoff),thumb,
               key=2000,k=join,bright=1.70+.15*handoff,spread=1.08-.08*handoff,
               t=t,wind=mix(V(-1,.28,.33),-F+.19*B,handoff))
    if handoff>0:
        joint=s.silk[-6][0]
        D=norm(joint[-1]-joint[-2])
        N=norm(B-D*(B@D))
        P=joint[-1]-.025*D+.023*N
        tip=lay(s,P[None],N[None],D[None],0,np.array([.046]),2661,1.58)
        tip[0,3],tip[0,8],tip[0,10],tip[0,11]=.046*handoff,.5,code_(.61),3.
    if join>=1:return
    for j,g in enumerate(s.groups[0][start:]):
        (a,b,c,*_),_=seeds(len(g),2690+j)
        w=S(0,.78,join-.21*b)
        q=spline(BLUE,.72+.25*a)
        g[:,:3]=mix(q,g[:,:3],w[:,None])+xyz(.12*np.cos(tau*b),.33*c,.19*np.sin(tau*b))*np.sin(pi*w)[:,None]
        g[:,6]+=(1-w)*tau


def skyward(t):
    s=lake(t)
    ride(s,t,
       (63.80,.05,.032,.95,-.16,2.93,-.65,72,.001,.001,0),
       (64.12,.25,2.56,.94,-.32,6.24,-2.60,65,.002,.001,2),
       (64.49,.50,5.02,.52,-.40,8.20,-3.03,58,.002,.001,3),
       (64.834,.49,7.42,.01,-.45,9.45,-3.1,55,.002,.001,2),
       (65.14,.27,9.66,-.64,-.52,9.18,-3.58,72,.001,.001,-1),
       (65.49,-.86,12.05,-.32,-.60,8.33,-4.59,79,.001,.001,-4),
       (65.91,-2.65,14.14,1.19,-.34,5.10,-4.63,72,.001,.001,-3),
       (66.30,-2.34,14.89,3.56,.08,2.63,-3.49,65,.001,.001,-1),
       (66.63,-.89,14.65,4.61,.40,3.33,-2.86,57,.001,.001,1),
       (66.89,.25,14.13,4.81,.57,5.25,-2.32,49,.002,.001,2),
       (67.10,.72,13.48,4.51,.55,7.49,-1.56,41,.002,.001,2))
    currents(s,t)
    willow(s,t)
    ember(s,t)
    if t>66.12:dress(s,t)
    return s


def sparkfall(t):
    s=lake(t)
    g=dress(s,t)
    p=ember(s,t)
    pin=brooch(g)[0]
    if t<70.70:
        # Dive alongside the chosen ember. Brake before the camera hits silk.
        x,y,z,f,b=path(t,[
            (67.10,.52,.95,1.05,46,2),(67.42,1.03,1.27,.90,53,4),
            (67.761,1.06,1.72,1.09,62,5),(68.14,.17,2.19,1.58,61,2),
            (68.48,-.79,1.93,1.52,54,-3),(68.86,-.60,1.05,1.09,45,-4),
            (69.10,-.30,.58,.64,39,-2),(69.33,-.14,.26,.29,34,0),
            (69.61,-.075,.171,.189,36,1),(69.96,.008,.26,.29,37,1),
            (70.29,.077,.35,.33,39,0),(70.54,.061,.386,.36,38,-1),
            (70.70,.016,.397,.37,37,-1)])
        # Anticipate the contact rather than abruptly clamping vertical speed.
        centre=mix(p,pin,S(69.03,KISS,t))
        centre+=V(-.042,-.067,.068)*S(69.41,70.23,t)
        aim=centre+V(.0,-.68,-.24)*S(67.1,67.78,t)*S(69.00,68.48,t)
        look(s,centre+V(x,y,z),aim,f,b,.002+.003*S(68.5,69.8,t))
    else:
        # Start inside the floret; clear the whole bloom before banking down.
        x,y,z,ax,ay,az,f,b=path(t,[
            (70.70,-.057,.046,.151,0,0,0,38,0),
            (70.92,-.12,.084,.34,0,-.024,-.018,40,1),
            (71.17,-.32,.13,1.16,-.02,-.26,-.22,48,3),
            (71.49,-.84,-.53,3.33,-.30,-1.08,-.44,53,3),
            (71.88,-1.68,-2.32,5.39,-.72,-1.53,-.49,49,1),
            (72.22,-1.75,-3.03,5.97,-.93,-1.63,-.51,44,-2),
            (72.55,-1.32,-3.08,5.70,-.94,-1.61,-.48,42,-2),
            (72.91,-.85,-2.91,5.14,-.89,-1.53,-.42,41,-1),
            (73.30,-.60,-2.75,4.86,-.80,-1.48,-.38,40,0),
            (73.62,-.578,-2.724,4.824,-.77,-1.47,-.37,40,0)])
        guide=mix(pin,V(.278,3.324,-.624),S(70.95,71.87,t))
        look(s,guide+V(x,y,z),guide+V(ax,ay,az),f,b,.0017+.003*S(71.64,70.71,t))
    currents(s,t)
    willow(s,t)
    gild(s,g,t)
    returning(s,t)
    return s


def scene(t):
    if t<61.02:return tonight(t)
    if t<63.80:return under(t)
    if t<67.10:return skyward(t)
    return sparkfall(t)
