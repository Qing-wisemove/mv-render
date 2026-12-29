"""A floating concert grand. Coordinates are in metres, keyboard towards +Z."""
from wind import V, S, mix, tau, pi, sin, cos, seeds, np, lru_cache
import corolla, flora, hands, violin

BEAT = .73175
X, Y, Z = np.eye(3)
STEP = .060
WHITE = (np.arange(52)-25.5)*STEP
BLACK = WHITE[:-1][~np.isin(np.arange(51)%7, [1,4])] + STEP/2
PITCH = np.r_[WHITE, BLACK]
FINGERS = np.array([21,20,19,18,30,31,32,33])
HAND_SCALE = 2.13
HAND_KEYS = (5300,5400)
KEY_TRAVEL = .087


class Surface:
    """Bake all the flower heads, bindings and inlay once in instrument space."""
    def __init__(self):
        self.parts, self.lines = [], []
        self.tag = 0

    def add(self, p, r, n, up, col, light, shape, metal=3.):
        self.parts.append((*p,r,*n,*up,col,light,shape,metal,self.tag))

    def rose(self, p, r, n=Z, count=16, light=.74):
        j = len(self.parts)
        for a, grain, tone, code in corolla._petals(count, 51+j%55):
            self.add(p,r,n,(a+j*1.37,grain,0),1.,min(.85,light*tone),-code,.55)

    def rod(self, a, b, r, col=4., light=.53, sides=3):
        a,b = np.asarray(a),np.asarray(b)
        d=b-a
        length=np.linalg.norm(d)
        if length < 1.e-6:
            return
        d=d/length
        e=flora.unit(np.cross(d,Y if abs(d[1])<.9 else Z))[0]
        f=np.cross(d,e)
        k=max(.57*length,1.7*r)
        code=violin.long_(min(1.,1.93*r/k),r/k)
        for v in range(sides):
            n=cos(tau*v/sides)*e+sin(tau*v/sides)*f
            self.add((a+b)*.5+r*n,k,n,d,col,light,code)

    def wire(self, p, w=.012, amp=.8):
        self.lines.append((np.asarray(p,float),w,amp,self.tag))

    def border(self, p, r=.022, lift=Z, light=.8):
        p=np.asarray(p)
        for a,b in zip(p,p[1:]):
            self.rod(a,b,r)
        self.wire(p+lift*r*1.1,r*.58,light)

    def bake(self):
        h=np.array(self.parts,float)
        g=np.empty((len(h),12),'f4')
        g[:,:4]=h[:,:4]
        g[:,7:]=np.column_stack((h[:,10],seeds(len(h),912)[0][0],h[:,11:14]))
        flowers=h[:,13]<1.
        g[:,4:7]=np.column_stack(flora.face(h[:,4:7],h[:,7:10]))
        g[flowers,6]=h[flowers,7]
        g[flowers,8]=h[flowers,8]
        g.flags.writeable=False
        return g,h[:,14].astype(int),self.lines


def rim(z):
    # The bass side is straight. The treble side curves into the tail.
    return np.interp(z,[-2.20,-2.11,-1.93,-1.66,-1.28,-.91,-.62,-.34,
                        -.11,.09,.34,.62,1.10],
                     [-.96,-.54,-.26,-.05,.09,.21,.41,.79,1.19,1.46,1.59,1.62,1.62])


@lru_cache(None)
def grand():
    b=Surface()
    for j,(x,z) in enumerate([(-1.42,1.35),(1.42,1.35),(-.96,-1.86)]):
        p=V(x,0,z)
        b.rod(p,p+Y,.062,sides=6)
        a=np.linspace(0,1,35)
        for v in (0,pi):
            theta=v+a*5.7+j
            vine=p+np.column_stack((.088*np.cos(theta),a,.088*np.sin(theta)))
            b.wire(vine,.016)
            for k in range(3,34,5):
                b.rose(vine[k],.105,V(cos(theta[k]),.24,sin(theta[k])),15)
        for y in (.065,.86):
            b.rod(p+Y*(y-.05),p+Y*(y+.05),.108,4.,1.,6)
    for x in (-.16,.16):
        b.rod((x,.23,1.21),(x,.96,1.27),.026)
    b.rod((-.2,.23,1.21),(.2,.23,1.21),.05)
    for x in (-.11,0,.11):
        b.wire([(x,.24,1.22),(x,.17,1.47),(x,.17,1.56)],.041,1.15)
    z=np.linspace(-2.20,1.07,30)
    outline=np.vstack(([[-1.62,1.07],[-1.62,-1.76],[-1.54,-2.02],[-1.31,-2.16]],
                       np.column_stack((rim(z),z)),[[-1.62,1.07]]))
    for y in (.92,1.40):
        b.border([V(x,y,v) for x,v in outline],.032,Y)
    for a,d in zip(outline,outline[1:]):
        normal=flora.unit(V(d[1]-a[1],0,a[0]-d[0]))[0]
        m=max(1,round(np.linalg.norm(d-a)/.245))
        for u in (np.arange(m)+.5)/m:
            x,v=mix(a,d,u)
            b.rod((x,.9,v),(x,1.41,v),.114,3.,.45,4)
            for y in (1.025,1.27):
                b.rose(V(x,y,v)+normal*.079,.142,normal,15)
    for x in (-1.63,1.63):
        b.rod((x,1.05,1.03),(x,1.05,1.75),.075,3.,sides=5)
        b.wire([(x,1.14,1.04),(x,1.14,1.76)],.014)
    b.rod((-1.68,.965,1.697),(1.68,.965,1.697),.075,3.,sides=6)
    b.wire([(-1.68,1.019,1.755),(1.68,1.019,1.755)],.014)
    for x in np.linspace(-1.52,1.52,15):
        b.rose((x,.92,1.71),.113,Z,15)
    # The lid rotates as a single leaf about the bass hinge.
    b.tag=1
    b.border([V(x,1.48,v) for x,v in outline],.036,Y)
    for j,v in enumerate(np.linspace(-2.04,.95,12)):
        left=-1.47+.12*(v < -1.82)
        right=rim(v)-.11
        b.rod((left-.1,1.48,v),(right+.1,1.48,v),.057,3.)
        for i,x in enumerate(np.linspace(left,right,1+round((right-left)/.285))):
            b.rose((x,1.49,v),.171,Y,16,.735+.055*sin(i+j))
            b.rose((x,1.46,v),.158,-Y,13,.68)
    b.tag=0
    # A dark soundboard beneath the wire fan.
    for v in np.linspace(-2.,.88,23):
        b.rod((-1.5,.94,v),(rim(v)-.04,.94,v),.083,4.,.54,4)
    for j,x in enumerate(WHITE):
        end=np.interp(x,[-1.53,-1.,-.34,.1,.45,1.53],[-1.68,-2.08,-1.85,-1.08,-.54,.33])
        b.tag=100+j
        b.rod((x,1.038,.98),(x,1.08,.52),.010,4.,1.)
        b.rod((x,1.08,.52),(x,1.144,.52),.021,2.,.64,5)
        b.tag=200+j
        b.wire([(x,1.27,.94),(x,1.27,.52),(x*.98-.022,1.27,end)],.006,.60)
    for j,x in enumerate(PITCH):
        b.tag=300+j
        black=j>=52
        w,h,v=(.017,1.191,1.465) if black else (.026,1.12,1.72)
        # Short overlapping scales keep the key width constant down to the lip.
        for z in np.linspace(1.116,v-.044,4 if black else 7):
            for sign in (-1,1):
                b.add((x,h-.007,z),.078,Y,sign*Z,3 if black else 2,.69,violin.long_(w/.078))
        b.rod((x-w,h-.025,v-.026),(x+w,h-.025,v-.026),.022,3 if black else 2,.59,4)
    # Recessed, dark felt remains visible through the gaps as neighbours move.
    b.tag=0
    for x in WHITE[:-1]+STEP/2:
        b.rod((x,1.041,1.075),(x,1.041,1.71),.014,3.,.27)
    return b.bake()


def action(t):
    # A visual pulse for each fingertip. The hammer escapes before key release.
    b=(t-126.301)/BEAT
    use=np.array([0.,1.5,1.,.5,.5,0.,1.5,1.])
    dt=(b-use+.46)%2.-.46
    on=S(125.93,126.28,t)*S(139.47,139.20,t)
    press=S(-.24,0.,dt)*S(.56,.20,dt)*on
    hammer=S(-.19,.0,dt)*S(.29,.015,dt)*on
    return press,hammer


def position(t):
    return V(0,0,-1.05-2.65*S(130.21,131.78,t)-6.2*S(139.47,142.85,t))


def lid(p,a):
    q=p-V(-1.62,1.48,0)
    return q@violin.turn(0,0,a).T+V(-1.62,1.48,0)


def rotate(g,R):
    th,ph,ro=g[:,4:7].T
    a=np.column_stack([np.cos(th),0*th,-np.sin(th)])
    n=np.column_stack([np.sin(th)*np.cos(ph),np.sin(ph),np.cos(th)*np.cos(ph)])
    T=np.cross(n,a)*np.cos(ro[:,None])-a*np.sin(ro[:,None])
    apply=lambda v: v@R.T if R.ndim==2 else np.einsum('ijk,ik->ij',R,v)
    g[:,4:7]=np.column_stack(flora.face(apply(n),apply(T)))


def hinge_x(g,mask,angle,y0,z0):
    # Turn the whole lever, including its normals, about a fixed axle.
    b=g[mask]
    cs,sn=np.cos(angle),np.sin(angle)
    y,z=b[:,1]-y0,b[:,2]-z0
    b[:,1]=y0+cs*y-sn*z
    b[:,2]=z0+sn*y+cs*z
    R=np.zeros((len(b),3,3))
    R[:,0,0]=1.
    R[:,1,1]=R[:,2,2]=cs
    R[:,1,2]=-sn
    R[:,2,1]=sn
    rotate(b,R)
    g[mask]=b


def hinged(angle):
    template,tag,lines=grand()
    g=template.copy()
    cover=tag==1
    panel=g[cover]
    panel[:,:3]=lid(panel[:,:3],angle)
    rotate(panel,violin.turn(0,0,angle))
    g[cover]=panel
    return g


@lru_cache(None)
def opened():
    return hinged(.80)


def piano(s,t):
    template,tag,lines=grand()
    base=position(t)
    angle=.80*S(124.55,125.91,t)
    g=opened().copy() if t>=125.91 else hinged(angle) if angle else template.copy()
    press,hammer=action(t)
    weights=np.zeros(88)
    weights[FINGERS]=press
    keys=(tag>=300)&(weights[np.clip(tag-300,0,87)]>0)
    force=weights[tag[keys]-300]
    if len(force):
        hinge_x(g,keys,-KEY_TRAVEL*force,1.12,1.06)
        g[keys,9]-=.07*force
    hits=np.zeros(52)
    hits[FINGERS]=hammer
    striker=(tag>=100)&(tag<152)&(hits[np.clip(tag-100,0,51)]>0)
    a=hits[tag[striker]-100]*.228
    if len(a):
        hinge_x(g,striker,a,1.038,.98)
    g[:,:3]+=base
    if t<125.91:
        born=122.91+.65*template[:,1]+.23*(1.4-template[:,2])+.29*(tag==1)
        g[:,3]*=S(0.,.51,t-born)
    s.groups[0].append(g)
    if t>=141.32:
        return
    for p,w,l,j in lines:
        if j==1:
            p=lid(p,angle)
        if j>=200:
            u=hits[j-200]
            p=p.copy()
            p[1,1]+=.005*u*sin(116*t)
            l+=.91*u
        glow=1. if t>125.91 else S(.0,.46,t-123.01-.61*(1.48 if j==1 else p[:,1].mean())-.22*(1.4-p[:,2].mean())-.30*(j==1))
        if glow>0:
            s.trails.append((base+p,2,w,l*glow))
    if angle>.09:
        p=lid(V(.92,1.48,.55),angle)
        s.trails.append((base+np.array([[1.43,1.39,.26],p]),2,.026,S(.1,.57,angle)))


def contact(key,i,dn):
    # The fingertip rides the same rotation as its key, including the Z shift.
    lever=(1.572,1.535,1.565,1.614)[i]-1.06
    a=KEY_TRAVEL*dn
    return V(WHITE[key],1.125-lever*sin(a)+.074*(1-dn),1.06+lever*cos(a))


def palm(t,side):
    return V(side*1.17,1.35+.09*sin(t+(side+1)/2),-.08)


def players(s,t):
    press,_=action(t)
    settle=S(121.15,125.88,t)
    lift=S(139.47,141.98,t)
    still=S(139.47,140.29,t)
    k=1.-S(143.94,144.97,t)
    if k<=.001:
        return
    for h,side in enumerate((-1,1)):
        fingers=FINGERS[4*h:4*h+4]
        force=press[4*h:4*h+4]
        x=WHITE[fingers].mean()
        b=(t-126.301)*pi/BEAT+h*1.23
        travel=V(.034*sin(b),.015*cos(2*b)-.012*force.sum(),.027*cos(b))
        home=V(x,1.317,1.834)+position(min(t,139.47))+travel*(1-still)
        O=mix(palm(t,side),home,settle)
        O+=Y*(.66*sin(pi*settle))
        O=mix(O,V(side*.79,1.53,.37),lift)+V(side*.14,.35,0)*sin(pi*lift)
        before=1.-S(121.,125.75,t)
        yaw=side*(.94*before+.77*lift)
        M=violin.turn(yaw,-.32*lift+.12*before,0)
        tips=[]
        for i,(key,dn) in enumerate(zip(fingers,force)):
            p=contact(key,i,dn)+position(min(t,139.47))
            tips.append(O+M@mix(p-home,V(side*(i-1.5)*.108,-.10,-.35+.02*i),max(before,lift)))
        start=len(s.groups[0])
        hands.hand(s,O,M@(side*X),M@(-Z),M@Y,HAND_SCALE,[(.24,.45,.19)]*4,
                   [(-.075,-.055,-.027),(-.112,.042,-.051),(-.122,.097,-.061)],
                   tips=tips,key=HAND_KEYS[h],k=k,bright=1.48,t=t,wind=V(.18*side,.22,.33))
        # Let the continuous silk define the fingers; keep the loose cuff compact.
        for i,g in enumerate(s.groups[0][start:]):
            g[:,3]*=.68 if i<5 else .72
            g[:,9]*=.80
            if i==6:
                delta=g[:,:3]-O
                g[:,:3]=O+delta*np.minimum(.68,.55/np.maximum(.01,np.linalg.norm(delta,axis=1)))[:,None]
                g[:,3]*=.54


# Third chorus pass. The old players() is used only to reconstruct the knot.
DOWN = 123.374
PEAK = DOWN + 22*BEAT
STAGE = V(0.,0.,-2.12)


def pulse(t):
    """Nearest blow, signed seconds, intensity, attack and ringing light."""
    n = int(np.clip(np.floor((t-DOWN)/BEAT+.5),0,22))
    dt = t-(DOWN+n*BEAT)
    def intensity(j):
        return 1.28 if j==22 else (.62+.066*(j//4))*(1.07 if j%4==0 else .85)
    adjacent=int(np.clip(n+(-1 if dt<0 else 1),0,22))
    power = float(mix(intensity(n),intensity(adjacent),.5*S(.225,BEAT/2,abs(dt))))
    hit = S(-.118,0.,dt)*S(.19,.032,dt)
    flash = S(-.036,0.,dt)*S(.34,.018,dt)*power
    return n,dt,power,hit,flash


def notes(n):
    # The first bar follows the tracking shot from bass to treble.
    root=(14,19,27,34,28,23,19,24,29,31,26,21,16,20,27,32,29,23,17,24,30,24,19)[n]
    return np.array([root,root+2,root+4,root+7] if n==22 else [root,root+3])


def swell(s,t):
    """A rolling breaker with a curled tail and a fine splash over every sounding key."""
    import flood
    n,dt,power,hit,flash=pulse(t)
    now=notes(n)
    x=WHITE[now].mean()
    # Cross over to the next chord while the breaker is in the air.
    other=notes(int(np.clip(n+(-1 if dt<0 else 1),0,22)))
    x=mix(x,WHITE[other].mean(),.5*S(.12,BEAT/2,abs(dt)))
    (a,b,c,d,e,f,*_),_=seeds(870,8371)
    tail=a**2
    phase=tau*b+5.*tail-3.*t
    def spread(keys):
        return WHITE[keys[(e*len(keys)).astype(int)]]-WHITE[keys].mean()
    strand=mix(spread(now),spread(other),.5*S(.15,BEAT/2,abs(dt)))
    delay=.26*tail
    local=(dt-delay+.31)%BEAT-.31
    if n==22 and dt>0:local=dt-delay
    dive=S(-.22,0.,local)*S(.31,.01,local)
    recoil=S(.0,.13,local)*S(.40,.13,local)
    r=(.014+.085*(1.-dive)+.036*tail)*np.sqrt(d)
    base=1.113-.530*sin(KEY_TRAVEL*hit)
    height=.48+.26*power+.22*np.cos(4.*tail+1.3)
    P=np.column_stack((x+strand*(1.-.65*tail)-.58*tail+r*np.cos(phase),
        base+.031+(1.-dive)*height+.13*tail+.21*recoil+r*np.sin(phase),
        1.59+.19*tail+.11*(1.-dive)*np.sin(4.*tail)+.06*(c-.5)))
    P+=STAGE
    P=incoming(P,t,1,8460)
    k=S(.59,.21,t-PEAK)
    R=flood.rows(P,0,k*(.014+.025*(1.-dive)+.023*tail),8372,.85+.38*dive)
    flood.cloud(s,R,kids=9,size=.013,spread=.80,thick=.37,flutter=.002,lie=.39,full=.024,near=.19,volume=.47)
    for j,key in enumerate(now):
        if not 0.<dt<.34:continue
        (a,b,c,d,e,*_),_=seeds(94,8410+j)
        v=dt/.34;theta=b*tau
        rad=(.05+.24*a)*sin(pi*v)
        P=np.column_stack((WHITE[key]+rad*np.cos(theta),base+.042+(.13+.40*c)*4*v*(1-v)+.29*v,
                           1.59+rad*.32*np.sin(theta)+.17*v)) + STAGE
        flood.cloud(s,flood.rows(P,0,.025*S(0,.035,dt)*S(.34,.21,dt),8450+j,1.22),
                    kids=5,size=.012,spread=.74,thick=.5,flutter=.002,full=.021,near=.18)


def concert(t):
    """Pose the keys, hammers and lid; return strokes separately for the assembly pass."""
    template,tag,lines=grand()
    n,dt,power,hit,flash=pulse(t)
    angle=.80*S(123.374,125.75,t)
    g=opened().copy() if angle==.80 else hinged(angle) if angle else template.copy()
    chord=notes(n)
    keys=np.isin(tag,300+chord)
    if hit>0:
        hinge_x(g,keys,np.full(keys.sum(),-KEY_TRAVEL*hit),1.12,1.06)
        g[keys,9]+=.16*flash
        hammer=np.isin(tag,100+chord)
        hinge_x(g,hammer,np.full(hammer.sum(),.25*S(-.08,0.,dt)*S(.105,0.,dt)),1.038,.98)
    g[:,:3]+=STAGE
    wires=[]
    for p,w,l,j in lines:
        if j==1:p=lid(p,angle)
        if j>=200:
            played=j-200 in chord
            if played and dt>=0:
                p=p.copy();p[1,1]+=.017*flash*sin(86*dt)
            l+=flash*(2.45 if played or n%4==0 or n==22 else .24)
            w*=1.+.48*flash
        wires.append((p+STAGE,w,l))
    if angle>.10:
        wires.append((STAGE+np.array([[1.43,1.39,.26],lid(V(.92,1.48,.55),angle)]),.022,S(.1,.5,angle)))
    return g,wires


def incoming(P,t,side,key):
    """Two blue wakes hit the outer red guards, fork, then become the four players."""
    if t>=123.32:return P
    a,b,c,d,e,f=seeds(len(P),key)[0][:6]
    dt=t-120.447
    # The two outer forks have a common leading edge and an open centre.
    tail=a**1.5
    arrival=S(-1.075,0.,dt)
    sweep=S(0.,1.56,dt-.27*tail)
    angle=tau*b+7.*tail-4.*t
    radius=(.064+.095*tail)*np.sqrt(c)
    x=.555+1.87*(1.-arrival)+1.68*tail*(1.-.47*sweep)+.65*sweep
    z=.39*np.sin(4.2*tail+.52*(1.-arrival))+.09*np.sin(pi*arrival)+radius*np.cos(angle)
    th=1.35*sweep+.12*tail
    Q=np.column_stack((side*(x*np.cos(th)-z*np.sin(th)),
                       .29+radius*np.sin(angle)+.28*sweep+.15*tail,
                       side*(x*np.sin(th)+z*np.cos(th))))
    w=S(.89,2.65,dt-.19*tail)
    # Bass and treble part around the open fronts of the instruments.
    arc=np.sin(pi*w)
    if key==8460:
        Q[:,2]-=2.56*sweep
    else:
        Q[:,2]+=1.82*sweep
    out=mix(Q,P,w[:,None])
    out[:,1]+=(1.49+.26*d)*arc
    return out
