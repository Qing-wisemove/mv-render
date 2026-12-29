"""Three soloists on the lake. The same frames are used for the tutti."""
from wind import V, S, mix, tau, pi, cos, sin, np, lru_cache
from piano2 import Surface, X, Y, Z, BEAT, rotate
import violin

DRUM=V(-2.34,0,.09)
GUITAR=V(-.77,.095,-.08)
HARP=V(2.09,0,-.46)
TILT=violin.turn(-.11,-.085,-.32)


def circle(r,y=0.,n=33):
    a=np.linspace(0,tau,n)
    return np.column_stack([r*np.cos(a),y+0*a,r*np.sin(a)])


@lru_cache(None)
def drum():
    b=Surface()
    for y in (.28,1.115):
        b.border(circle(.734,y),.031,Y)
        b.wire(circle(.726,y-.055),.014)
    for j in range(15):
        v=tau*j/15
        n=cos(v)*X+sin(v)*Z
        b.rod(.714*n+.28*Y,.714*n+Y*1.105,.095,3.)
        b.rod(.756*n+.255*Y,.756*n+Y*1.11,.019)
        if j%5==0:
            b.rod(.57*n+.34*Y,.78*n,.038)
        b.wire([.784*n+Y*.255,.784*n+Y*1.125],.010)
        n=cos(v+pi/15)*X+sin(v+pi/15)*Z
        for h in (.43,.70,.965):
            b.rose(n*.637+h*Y,.167,n,17)
    # Pearly membrane, flexing at the centre and fixed at the hoop.
    b.tag=1
    for v in np.arange(24)*tau/24:
        n=cos(v)*X+sin(v)*Z
        b.add(.33*n+1.105*Y,.411,Y+.07*n,n,2.,.61+.035*cos(3*v),.035,.08)
    for j in range(2):
        b.tag=2+j
        p=V((2*j-1)*.22,1.15,.08)
        b.rod(p,V((2*j-1)*.86,1.67,-.31),.020,4.,1.,5)
        b.rod(p-.035*Y,p+.035*Y,.043,2.,.65,6)
    return b.bake()


def bouts(y):
    return np.interp(y,[0,.025,.065,.133,.22,.35,.45,.55,.67,.76,.88,.99,
                        1.1,1.22,1.29,1.35,1.39,1.41],
                       [.0,.21,.327,.44,.507,.542,.53,.49,.39,.331,.319,
                        .366,.398,.371,.32,.24,.135,0.])


@lru_cache(None)
def guitar():
    b=Surface()
    a=np.linspace(0,pi,36)
    y=.705*(1-np.cos(a))
    for sign in (-1,1):
        for v in (-.112,.129):
            points=np.column_stack([sign*bouts(y),y,v+0*y])
            b.border(points,.021,Z)
        for h in np.linspace(.042,1.36,17):
            x=bouts(h)*sign
            b.rod((x,h,-.113),(x,h,.137),.057,3.)
    for h in np.arange(.095,1.395,.166):
        r=bouts(h)-.055
        for x in np.linspace(-r,r,1+round(2*r/.166)):
            d=np.hypot(x,h-.902)
            if d>.26:
                b.rose((x,h,.081),min(.116,d-.16),Z,18)
            b.rod((x,h-.092,-.045),(x,h+.092,-.045),.097,3.)
    a=np.linspace(0,tau,48)
    for r in (.161,.185,.209):
        b.wire(np.column_stack([r*np.sin(a),.902+r*np.cos(a),.186+0*a]),.010)
    b.add((0,.902,.086),.183,Z,Y,3.,.68,.01,.12)
    b.rod((-.238,.383,.199),(.238,.383,.199),.050,4.,.55,5)
    for x in (-.055,.0,.055):
        b.rod((x,1.13,.137),(x,2.545,.137),.043,3.,sides=5)
    for y in 2.52-2.13*(1-2**(-np.arange(19)/12)):
        b.wire([[-.097,y,.193],[.097,y,.193]],.007,.61)
    for sign in (-1,1):
        b.wire([[sign*.1,1.13,.174],[sign*.074,2.518,.174]],.011)
        b.rod((sign*.055,2.52,.129),(sign*.077,2.94,.09),.078,4.,sides=5)
        for j in range(3):
            y=2.61+.125*j
            b.rod((sign*.105,y,.103),(sign*.205,y,.103),.018)
            b.rose((sign*.195,y,.114),.059,Z,13)
    for j in range(6):
        dx=(j-2.5)*.029
        b.tag=20+j
        b.wire([[1.28*dx,.38,.247],[1.17*dx,.90,.237],[dx,2.524,.212],
                [np.sign(dx)*.12,2.61+.125*min(j,5-j),.183]],.0075,1.)
    return b.bake()


def neck(x):
    return 2.76+.43*x-.235*np.cos((x+.16)*3.76)


@lru_cache(None)
def harp():
    b=Surface()
    x=np.linspace(-.98,.87,33)
    for v in (-.065,.065):
        b.border(np.column_stack([x,neck(x),v+0*x]),.057,Z)
    for i,u in enumerate(np.linspace(-.946,.834,12)):
        b.rose((u,neck(u),.055),.109,Z,16)
    b.rod((.82,.148,0),(.82,neck(.82),0),.082,3.,sides=6)
    for u in (-.093,.093):
        b.wire([(.82+u,.19,.062),(.82+u,neck(.82),.062)],.020,1.)
    y=np.linspace(.19,neck(.82),170)
    a=5.8*y
    vine=np.column_stack([.82+.118*np.cos(a),y,.118*np.sin(a)])
    b.wire(vine,.018,1.)
    for p in vine[::11]:
        b.rose(p,.117,p-X*.82-Y*p[1],15)
    for y,r in ((.13,.164),(.35,.126),(3.16,.163),(3.34,.22)):
        b.rod((.82,y-.053,0),(.82,y+.053,0),r,4.,.88,6)
        b.wire(circle(r*1.07,y)+.82*X,.020)
    b.rose((.82,3.39,0),.22,Y+.55*Z,23)
    b.rod((.055,.14,0),(.974,.14,0),.12,3.,sides=6)
    root=V(.44,.24,0)
    top=V(-.986,neck(-.98),0)
    for v in (-1,1):
        b.rod(root+v*.094*X,top,.118,4.,sides=6)
        b.wire([root+v*.19*X+.09*Z,top+v*.07*X+.09*Z],.023)
        for f in np.linspace(.0,.99,14):
            p=mix(root,top,f)+v*(.106-.058*f)*X
            b.rose(p+.086*Z,.137-.048*f,Z,15)
    for j,u in enumerate(np.linspace(-.849,.587,24)):
        y0=.24+(top[1]-.24)*max(0.,(.59-u)/1.5)
        y1=neck(u)-.038
        b.tag=20+j
        b.wire([[u,y0,.026],[u,.46*y1+.54*y0,.026],[u,y1,.026]],.010,1.)
    return b.bake()


@lru_cache(None)
def standing():
    template,tag,lines=guitar()
    g=template.copy()
    g[:,:3]=g[:,:3]@TILT.T
    rotate(g,TILT)
    return g


def play(s,t,i):
    start=(129.61,130.19,130.84)[i]
    if t<start:
        return
    tab,tag,lines=(drum,guitar,harp)[i]()
    g=(standing() if i==1 else tab).copy()
    p=(DRUM,GUITAR,HARP)[i].copy()
    retreat=S(139.44,142.80,t)
    p+=V((-.68,-1.11,.63)[i],0,(-6.4,-8.1,-7.)[i])*retreat
    beat=(t-130.691)/BEAT
    f=beat-i
    age=(f+.42)%3.-.42
    touch=np.exp(-(age/.14)**2)
    duration=(.64,1.12,1.46)[i]
    delay=duration/(1.1,2.92,3.52)[i]
    if t<133.:
        g[:,3]*=S(.0,.34,t-start-tab[:,1]*delay)
    g[:,9]*=1.+.075*touch
    g[:,9]=np.minimum(g[:,9],np.where(g[:,7]==2.,.78,.85))
    if i==0:
        g[tag==1,1]-=.048*touch
        for j in range(2):
            m=tag==j+2
            hit=np.exp(-(((f-3*j+.54)%6.-.54)/.22)**2)
            pivot=V((2*j-1)*.86,1.67,-.31)
            R=violin.turn(0,0,(1-2*j)*.62*(1.-hit))
            stick=g[m]
            stick[:,:3]=pivot+(stick[:,:3]-pivot)@R.T
            rotate(stick,R)
            g[m]=stick
        if .0<age<.72:
            v=age/.72
            s.trails.append((p+circle(.68*v,1.154),2,.026,.95*sin(pi*v)))
    g[:,:3]+=p
    s.groups[0].append(g)
    if t>=141.32:
        return
    for path,w,l,j in lines:
        strength=1. if t>133. else S(-.09,.28,t-start-np.max(path[:,1])*delay)
        if strength<=0:
            continue
        if j>=20:
            d=(f-.018*(j-20)+.38)%3.-.38
            stroke=S(-.13,.0,d)*S(.91,.03,d)
            path=path.copy()
            path[1,0]+=.013*stroke*sin(75*t+.5*j)
            l+=.56*stroke
        if i==1:
            path=path@TILT.T
        s.trails.append((path+p,2,w,l*strength))
    if t-start<2.35:
        s.ring(p[0],p[2],t-start,.78)


# Separate staging leaves a clear strip between the keyboard and the three soloists.
BASS=V(-2.25,0.,1.59)
LUTE=V(-.91,.11,1.51)
LYRE=V(1.86,0.,1.60)


def frame(i,t):
    # The two vertical instruments first lie face-up on the lake.
    if i==0:return BASS,np.eye(3)
    fold=1.-S(122.17,123.374,t)
    p=(LUTE if i==1 else LYRE)+V(0,.25*fold,1.60*fold)
    return p,violin.turn(0,-1.45*fold,0)


def concert(i,t):
    from piano2 import pulse
    n,dt,power,hit,flash=pulse(t)
    tab,tag,lines=(drum,guitar,harp)[i]()
    p,R=frame(i,t)
    g=(standing() if i==1 else tab).copy()
    if i==0:
        # Keep the row indices for the knot but remove both drumsticks.
        g[tag>=2,3]=0.
        g[tag==1,1]-=.064*hit
        g[tag==1,9]+=.21*flash
    elif t<123.374:
        g[:,:3]=g[:,:3]@R.T
        rotate(g,R)
    if i==1:R=R@TILT
    g[:,:3]+=p
    wires=[]
    for path,w,l,j in lines:
        if j>=20:
            # A rake travelling from low to high. Both ends remain pinned.
            u=(j-20)/(5. if i==1 else 23.)
            age=dt-(u-.5)*(.125 if i==1 else .25)
            stroke=S(-.055,0.,age)*S(.23,.012,age)
            path=path.copy()
            path[1,2]-=(.014 if i==1 else .043)*stroke*cos(75*max(0,age))
            path[1,0]+=(.006 if i==1 else .018)*stroke*sin(92*max(0,age))
            l+=2.15*stroke*power+flash*(2.28 if n%4==0 or n==22 else .27)
            w*=1.+.65*stroke+.33*flash
        wires.append((path@R.T+p,w,l))
    return g,wires


def rake(s,t,i):
    import flood
    from wind import seeds
    from piano2 import pulse,PEAK,incoming
    n,dt,power,hit,flash=pulse(t)
    (a,b,c,d,e,f,*_),_=seeds(570 if i==1 else 920,8550+i)
    # Trace the same bridge-to-neck midpoint as the vibrating wire.
    width=.125 if i==1 else .25
    lag=.115*a*a
    age=(dt-lag+.30)%BEAT-.30
    if n==22 and dt>0:age=dt-lag
    # Keep the rake linear across the sounding span. The reset is off the strings.
    sweep=np.clip(.5+age/width,0.,1.)
    u=sweep-S(.16,.426,age)
    r=(.014 if i==1 else .04)*np.sqrt(b)
    angle=tau*c+8.*a-5.*t
    if i==1:
        x=-.085+.17*u
        y=.90+.12*a+.072*np.cos(angle)*b
        z=.259
    else:
        x=-.85+1.44*u
        lo=.24+(neck(-.98)-.24)*np.maximum(0.,(.59-x)/1.5)
        y=.46*(neck(x)-.038)+.54*lo+.13*np.cos(angle)*b+.14*a
        z=.055
    arc=1.-S(-.29,-.5*width,age)*S(.32,.5*width,age)
    if i==2:
        # At the short end the neck roses overhang the strings. Clear their lips.
        z+=.17*S(-.48,-.85,x)
    # During the return the current curls out towards the audience.
    z=z+.095*a*a+(.27+.16*power)*arc+r*(1.+np.sin(angle))
    P=np.column_stack((x+r*np.cos(angle),y+.13*arc,z))
    P=P@TILT.T+LUTE if i==1 else P+LYRE
    P=incoming(P,t,-1 if i==1 else 1,8598+i)
    k=S(.55,.19,t-PEAK)
    R=flood.rows(P,0,k*(.019+.024*a),8560+i,.89+.34*flash)
    flood.cloud(s,R,kids=8,size=.013 if i==1 else .016,spread=.65,thick=.48,
                flutter=.002,lie=.42,full=.021,near=.21,volume=.45)


def thunder(s,t):
    from piano2 import pulse,PEAK,incoming
    import flood
    from wind import seeds
    n,dt,power,hit,flash=pulse(t)
    (a,b,c,d,e,f,*_),_=seeds(1080,8591)
    lag=.21*a**4
    age=(dt-lag+.32)%BEAT-.32
    if n==22 and dt>=0:age=dt-lag
    down=S(-.18,0.,age)*S(.26,.015,age)
    foam=S(.0,.14,age)*S(.36,.14,age)
    angle=tau*b+6.*lag+3.*t
    radius=(.157+.06*down+.31*foam)*np.sqrt(c)
    # A coiled mass compacts at the hoop, then opens into a hollow crown.
    y=1.105-.064*hit+.059+(.76+.27*power)*(1.-down)+(.10+.16*(1-down))*d+.45*lag
    x=radius*np.cos(angle)+.39*(1.-down)*np.cos(4.1*t)
    z=radius*np.sin(angle)+.34*(1.-down)*np.sin(4.1*t)
    k=S(.57,.20,t-PEAK)
    P=incoming(BASS+np.column_stack((x,y,z)),t,-1,8597)
    R=flood.rows(P,0,(.029+.022*e)*k,8592,.79+.37*down)
    flood.cloud(s,R,kids=10,size=.017,spread=.81,thick=.54,flutter=.003,full=.03,lie=.38,near=.19,volume=.46)
    if t<122.94:return
    k*=S(122.94,123.26,t)
    if 0<=dt<.36:
        s.sprays.append((BASS+Y*(1.114-.064*hit),.32,1.08+.67*power,dt,71.+n))
        s.trails.append((BASS+circle(.06+1.76*dt,1.143-.064*hit),0,.016,1.38*S(.36,.04,dt)))
    # Petals already resting on the membrane leap out and settle between blows.
    a,b,c,d,e=seeds(152,8593)[0][:5]
    v=np.clip(((t-123.374+1.e-8)%BEAT-.04*a)/.60,0,1)
    hop=4*v*(1.-v)*S(123.373,123.425,t)
    rad=.245+.34*np.sqrt(c)+.084*hop
    th=tau*b+.23*hop
    P=np.column_stack((rad*np.cos(th),1.158-.064*hit+(.12+.42*d)*hop*power,rad*np.sin(th)))
    g=flood.rows(P+BASS,1,k*(.016+.018*e),8594,.79,(th,1.53+hop*2.4,d*tau+hop*5.))
    s.groups[0].append(g)
