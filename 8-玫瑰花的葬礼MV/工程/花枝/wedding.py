"""119.40–149.72. A borrowed wedding, played to an empty place."""
from wind import V, S, mix, tau, pi, sin, cos, seeds, np, lru_cache, Shot
from piano2 import BEAT, X, Y, Z, DOWN, PEAK, pulse
import bed, corolla, ensemble, piano2, hands, verse, butterfly

import flood, staff_first as staff

FALL=140.936
SHORE=142.20
EXIT=149.72

END=143.863
CUTS=[119.4,DOWN,126.301,129.228,132.155,135.082,PEAK,END,146.790,149.72]

@lru_cache(None)
def garden():
    # Spend the flower budget on the lit bays facing the audience.
    p=bed.plants()
    g,w,leaf,lw=bed.table()
    priority=.38*np.cos(1.36*p[:,2])+.28*np.sin(2.9*p[:,1])+seeds(len(p),742)[0][0]
    priority+=1.35*(p[:,2]<3.8)+.49*(p[:,2]<8.8)+.46*(p[:,1]<1.1)
    keep=np.zeros(len(p),bool)
    keep[np.argsort(priority)[-198:]]=True
    use=keep[w]
    a=g[use].copy()
    a[:,7]=1.
    a[:,3]*=1.19
    a[:,9]*=.755
    return np.vstack((a,leaf[keep[lw]])),np.r_[w[use],lw[keep[lw]]]


# One straight dolly per cut. E, mid and exit share one minimum-jerk curve.
# The 1 mm offset on the two vertical axes keeps cross(forward, up) defined.
RAILS=[
    ((0,1.24,0),(0,7.19,0),(0,0,-.001),80.),
    ((-2.31,2.37,3.35),(-.95,2.37,3.35),(1.55,-.68,-3.65),39.),
    ((1.08,.64,5.74),(1.08,1.58,5.74),(.80,1.02,-4.),49.),
    ((-2.25,5.27,1.59),(-2.25,5.27,1.59),(-2.25,1.105,1.589),39.),
    ((-.87,1.37,6.68),(-.68,1.16,5.33),(-.53,1.49,1.69),38.),
    ((0,2.74,10.56),(0,2.74,8.20),(0,1.88,.19),46.6),
    ((0,1.38,8.66),(0,1.38,3.78),(0,1.33,.15),48.)]


def hall(t):
    i=int(np.clip(np.searchsorted(CUTS,t,side='right')-1,0,6))
    a,b=CUTS[i:i+2]
    u=np.clip((t-a)/(b-a),0.,1.)
    w=u**3*(10.-15.*u+6.*u*u)
    A,B,D,fov=RAILS[i]
    mid=mix(A,B,.5)
    E=mix(A,mid,2*w) if w<.5 else mix(mid,B,2*w-1.)
    aim=E+D if i in (1,2) else V(*D)
    warm=S(120.447,123.374,t)*S(142.12,FALL,t)
    s=verse.base(t,1.-.87*warm)
    s.look(E,aim,fov,.001,.0008,0.)
    s.focus=float(np.linalg.norm(aim-E))
    s.sprays=[]
    s.feature=(None,0,3,1,2,None,None)[i]
    s.core=(0.,5.35,-6.)
    # As the radius contracts, lamps 3.2, -1.4 and -6 go out in order.
    s.house=10.2*warm
    s.moonI=.82*S(141.87,141.38,t)
    if t>=141.88:s.mirage=1.

    if i==0 or t>=SHORE:del s.house
    s.light=V(-.53,.78,.36) if i in (0,3) else V(-.55,.57,.61)
    s.dust=.095;s.city=.09;s.eclipse=0.;s.moon=0.;s.galaxy=.20;s.gilt=.10*warm
    s.velvet=.80;s.ex=.96 if i==0 else .82+.11*S(141.,143.7,t)
    s.murk=(4.6,14.,.82) if i in (1,2,3,4) else (8.5,19.,.59)
    if i==6:
        cool=S(140.94,143.69,t)
        s.mood=(*mix(flood.WINE,flood.BLUE,cool),.88)
        s.murk=(8.,23.,.60)
        s.city=.09+.14*cool
        s.galaxy=.2+.36*cool
    return s


@lru_cache(None)
def tapers():
    b=piano2.Surface();tips=[]
    for side in (-1,1):
        for j in (0,1):
            p=V(side*(2.96+.28*j),.036,.33-.59*j)
            end=p+(.37+.22*j)*Y
            b.rod(p,end,.036,2.,.50,5)
            b.rod(end,end+.037*Y,.006,3.,.25)
            tips.append(end+.024*Y)
    return b.bake()[0],tips


def chamber(s,t):
    tab,_=garden();g=tab.copy()
    life=S(141.88,141.14,t)
    g[:,3]*=.53+.47*life
    g[:,9]*=.10+life*(.40+.22*np.cos(g[:,2]*1.17)**2)
    g[g[:,7]>1.,7]=6.
    s.groups[0].append(g)
    wax,tips=tapers();q=np.linspace(0,1,9)
    if life>0:
        body=wax.copy();body[:,3]*=life;s.groups[0].append(body)
        for j,p in enumerate(tips):
            flame=S(.21,0.,t-FALL-.195*(0,2,3,1)[j])
            bend=.022*sin(6.9*t+2.2*j)
            path=p+np.column_stack((bend*q*q,.108*q+.012*q*cos(j+9.*t),.011*q))
            s.trails.append((path,2,.033*flame,flame*(1.17+.17*cos(8.*t+j))))


def overture(s,t):
    dt=t-120.447
    if dt<.28:
        rose=staff.heart().copy()
        s.groups[0].append(rose)
        q=corolla.rows(rose)
        release=S(.0,.175,dt-.075*(1.-q))
        rose[:,3]*=1.-release
        rose[:,0]+=.24*release*np.cos(rose[:,6])
        rose[:,2]-=.24*release*np.sin(rose[:,6])
        rose[:,1]+=.22*release
    if dt>=0:
        s.bang=1.2*S(.29,.0,dt)
        for delay in (0.,.13,.35):s.ring(0.,0.,dt-delay,1.51)
        if dt<1.1:s.sprays.append((V(0,.015,0),.52,1.45,dt,39.))


def assemble(s,t,g,i):
    """Each row flies from the flower to its own socket. Scale the socket only after arrival."""
    (a,b,c,d,e,f,h,*_),_=seeds(len(g),8600+i)
    stop=g[:,:3].copy()
    r=np.hypot(stop[:,0],stop[:,2]);theta=np.arctan2(stop[:,2],stop[:,0])
    # The feet arrive before the strings. Short azimuthal fans separate the routes.
    start=120.447+.115*b**2
    finish=(121.62,121.49,121.67,121.85)[i]+.24*stop[:,1]+.097*r+.21*a
    u=np.clip((t-start)/(finish-start),0.,1.)
    soar=np.sin(pi*u)
    radial=.14+.39*np.sqrt(c)
    th=theta+(1.-u)*(.43+1.41*d)+.33*soar*np.sin(8.*c+u*3.*b)
    dist=mix(radial,r,1.-(1.-u)**2)+(.16+.42*e)*soar
    y=mix(.12+.35*a,stop[:,1],S(.0,1.,u))+(.24+.55*f)*soar
    P=np.column_stack((dist*np.cos(th),y,dist*np.sin(th)))
    lock=S(.85,1.,u)
    loose=S(.0,.071,t-start)*(1.-lock)*(g[:,3]>0)
    R=flood.rows(P,1,(.033+.047*h)*loose,8610+i,.93,(th,1.32+u*5*c,b*tau+u*7))
    flood.cloud(s,R,kids=7,size=.005+.007*S(120.54,121.47,t),spread=1.04,thick=.58,flutter=.003,
                lie=.44,full=.05,near=.19,volume=.42)
    # The larger petals remain visible as each spray folds into the final surface.
    g[:,:3]=P
    g[:,3]=g[:,3]*S(.10,1.,lock)+(.010+.014*u)*loose
    free=lock<.10
    g[free,7]=1.;g[free,10]=.76;g[free,11]=.22
    g[free,4:7]=R[free,4:7]


def lines(s,t,i,wires):
    if t>=PEAK+.50:return
    for p,width,light in wires:
        if t<DOWN:
            start=(121.83,121.78,122.05,122.15)[i]+.20*p[:,1].mean()
            reach=S(start,start+.55,t)
            if reach<=0:continue
            if reach<1:
                # Draw the actual growing length, anchored to the first bridge.
                v=reach*(len(p)-1);j=int(v)
                p=np.vstack((p[:j+1],mix(p[j],p[j+1],v-j)))
            light*=reach
        light*=S(PEAK+.50,PEAK+.08,t)
        if s.feature not in (None,i):light*=.26
        s.trails.append((p,2,width,light))


def resonance(s,t):
    n,dt,power,hit,flash=pulse(t)
    s.bang=flash*(1.08 if n%4==0 or n==22 else .48)
    # The stock fireworks have their first burst at 1.55, followed by a beat grid.
    # Change reels during the downward shot. The second reel's twelfth blow is the peak.
    if DOWN<=t<PEAK+1.61:
        s.fw=3
        s.ft=1.55+t-(DOWN if t<DOWN+10*BEAT else DOWN+10*BEAT)
    feet=(piano2.STAGE+V(0,0,1.6),ensemble.BASS,ensemble.LUTE,ensemble.LYRE+.41*X)
    for j in range(min(22,int((t-DOWN)/BEAT)), -1,-1):
        age=t-DOWN-j*BEAT
        if age>2.5:break
        if age<0:continue
        which=(0,3,1,2,0,0)[j//4]
        for i in ([which]+[k for k in range(4) if k!=which] if j%4==0 or j==22 else [which]):
            p=feet[i];s.ring(p[0],p[2],age,1.+.041*j)
        if s.nr>=6:break
    if t>=SHORE:
        # The gust touches the lake after the last lights go out.
        for delay in (0.,.12,.34):s.ring(0.,.1,t-SHORE-delay,1.44)
    if flash<=0:return
    # Shafts start inside the four sound boxes, behind the contact surfaces.
    for i,p in enumerate((V(0,1.14,-1.4),ensemble.BASS+Y*1.08,
                          ensemble.LUTE+ensemble.TILT@V(0,.90,.17),ensemble.LYRE+V(.18,1.37,0))):
        if s.feature not in (None,i):continue
        v=np.linspace(0.,1.,19)
        vec=(V(.02,1.,-.34),Y,V(.18,.51,1.),V(-.19,1.,-.19))[i]
        reach=(.76+.52*power)*(1.85 if n==22 else 1.)
        P=p+v[:,None]*vec*reach
        s.fog.append(np.column_stack((P,.095+v*.33,1.+v*0,.21*flash*(1.-v)**1.5)))
        for side in (-1,1):
            s.trails.append((P+X*(side*(.035+.22*v[:,None])),2,.013,.68*flash))


def shiver(s,t,g,i):
    """Flakes spring from the exposed rim, travel out, then curl back to the roses."""
    n,dt,power,hit,flash=pulse(t)
    if t<DOWN or t>=PEAK:return
    beat=int((t-DOWN)/BEAT)
    age=t-(DOWN+beat*BEAT)
    if age>.68:return
    rim=g[(g[:,7]==1.) & (g[:,10]<0.) & (g[:,1]>.42)]
    if i==0:rim=rim[rim[:,2]>-.54]
    if not len(rim):return
    a,b,c,d,e,f=seeds(178,8691+i)[0][:6]
    P=rim[(a*len(rim)).astype(int),:3].copy()
    v=np.clip((age-.047*b)/.62,0,1)
    jump=4.*v*(1.-v)
    amp=(.65+.066*(beat//4))*(1.42 if beat%4==0 else .77)
    th=tau*c+v*2.1
    P[:,0]+=.17*np.sin(th)*jump
    P[:,1]+=(.105+.54*d)*jump*amp
    P[:,2]+=(.13+.25*e)*jump+.05
    if i==3:P[:,0]=np.minimum(P[:,0],2.91)
    if i==1:
        delta=P-ensemble.BASS
        P[:,[0,2]]+=delta[:,[0,2]]*(.15*jump[:,None])
    R=flood.rows(P,1,(.022+.036*f)*jump,8702+i,.89)
    flood.cloud(s,R,kids=5,size=.015*amp,spread=.88,thick=.48,flutter=.003,full=.038,near=.20,volume=.32)



# Four separate registers, each with its own hammer and its own player.
LANES=np.array([5,20,33,46])
PLAYERS=((0,1,2,3),(4,5),(6,7),(8,9))


def chord(n):
    return LANES+np.array([(-2,1,2,-1,0)[(n+j*3)%5] for j in range(4)])


def keyboard(t):
    n,dt,power,hit,flash=pulse(t)
    tab,tag,lines_=piano2.grand()
    angle=.80*S(DOWN,125.75,t)
    g=piano2.opened().copy() if angle==.80 else piano2.hinged(angle) if angle else tab.copy()
    keys=chord(n)
    if hit>0:
        mask=np.isin(tag,300+keys)
        piano2.hinge_x(g,mask,np.full(mask.sum(),-piano2.KEY_TRAVEL*hit),1.12,1.06)
        g[mask,9]+=.22*flash
        mask=np.isin(tag,100+keys)
        travel=.25*S(-.085,0.,dt)*S(.11,0.,dt)
        piano2.hinge_x(g,mask,np.full(mask.sum(),travel),1.038,.98)
    g[:,:3]+=piano2.STAGE
    edges=[]
    for path,width,light,j in lines_:
        if j==1:path=piano2.lid(path,angle)
        if j>=200:
            played=j-200 in keys
            if played and dt>=0:
                path=path.copy()
                path[1,1]+=.017*flash*sin(86*dt)
            light+=flash*(2.45 if played or n%4==0 or n==22 else .24)
            width*=1.+.48*flash
        edges.append((path+piano2.STAGE,width,light))
    if angle>.10:
        prop=np.array([[1.43,1.39,.26],piano2.lid(V(.92,1.48,.55),angle)])
        edges.append((prop+piano2.STAGE,.022,S(.1,.5,angle)))
    return g,edges


def timing(t):
    n,dt,power,hit,flash=pulse(t)
    other=int(np.clip(n+(-1 if dt<0 else 1),0,22))
    shift=.5*S(.09,BEAT/2,abs(dt))
    # The wrist snaps down in the last 130 ms, then recoils past its rest.
    v=(dt+.5*BEAT)%BEAT-.5*BEAT
    up=1.-S(-.139,-.004,v)*S(.195,.028,v)
    up*=.74+.26*cos(tau*(v+.18)/BEAT)**2
    recoil=S(.025,.147,v)*S(.305,.147,v)
    return n,dt,hit,flash,other,shift,(.48+.24*power)*up+.24*recoil, recoil


def sweep(dt,duration,reset):
    # Linear between the outer strings, parabolic ease in the air beyond them.
    q=dt/duration
    a=max(0.,min(.16,abs(q)-.5))
    x=min(abs(q),.5)+a-a*a/.32
    return (-x if q<0 else x)-1.16*S(reset,.35,dt)


def pose(j,t):
    n,dt,hit,flash,other,shift,lift,kick=timing(t)
    side=2*(j%2)-1
    # A pianist stays close to the keys. Only the first beat of a bar is taken from higher up; the drummer lifts from the wrist.
    if j<4:lift*=.20+.12*S(.5,.1,min(abs(((t-DOWN)/BEAT)%4-3.6),1.))
    elif j<6:lift*=.62
    # Tangent, forward and surface normal at each contact point.
    if j<4:
        x=mix(piano2.WHITE[chord(n)[j]],piano2.WHITE[chord(other)[j]],shift)
        a=piano2.KEY_TRAVEL*hit
        p=piano2.STAGE+V(x,1.122-.54*sin(a),1.06+.54*cos(a))
        p+=Y*lift*(.91+.14*cos(2.7*j+t))+.10*lift*Z
        return p,side*X,-Z,Y,1.48
    if j<6:
        p=ensemble.BASS+V(.266*side,1.119-.064*hit,.055*side)
        p+=Y*lift*(1.03+.19*side*cos(pi*(t-DOWN)/BEAT))+.13*lift*side*X
        return p,side*Z,-side*X,Y,1.39
    if j<8:
        R=ensemble.TILT
        if j==6:
            # A complete crossing of all six strings through the sound hole.
            x=.17*sweep(dt,.125,.14)
            away=1.-S(-.24,-.078,dt)*S(.24,.078,dt)
            p=V(x,.9+.12*away,.254+.29*away+.10*kick)
        else:
            y=1.83+.22*cos((t-DOWN)*pi/BEAT)
            p=V(0,y,.245+.26*lift)
        return ensemble.LUTE+R@p,R@(-side*Y),R@(-side*X),R@Z,1.39
    # Two consecutive half-rakes. The low and high players pass at different heights.
    v=.5+sweep(dt,.25,.19)
    f=np.clip(2*v-(j-8),0.,1.)
    x=-.849+.718*(f+j-8)
    y0=.24+(ensemble.neck(-.98)-.24)*max(0.,(.59-x)/1.5)
    y1=ensemble.neck(x)-.038
    y=mix(y0,y1,.60 if j==8 else .33)
    rise=1.-S(-.29,-.14,dt)*S(.29,.14,dt)
    # The first very short strings are set under the rose-carved scroll.
    z=.046+.17*S(-.38,-.84,x)+.40*rise+.08*kick
    p=ensemble.LYRE+V(x,y+.08*rise,z)
    return p,side*Y,-side*X,Z,1.42


# Bake two relaxed poses in local coordinates. Point the longest fingertip at the
# actual moving contact. The back of the palm rises on the rebound.
@lru_cache(None)
def hand_shape(j,raised,coat=False):
    q=Shot(125.)                                   # inside the wedding: the lighter coat
    q.melt=coat
    bend=.18 if raised else .34
    flex=[(bend+.035*abs(k-1),.34+.11*raised,.18+.13*raised) for k in range(4)]
    hands.hand(q,V(0,0,0),X,Y,Z,1.,flex,
               [(-.088,-.07,-.02),(-.14,.028,-.065),(-.162,.096,-.092)],
               spread=1.45,key=9600+50*j,bright=1.94,flock=1.58)
    origin=q.silk[1][0][-1]
    g=q.batches()[0]
    g[:,:3]-=origin
    # Leave the broad wrist open. Replace the long wake with free windblown flakes.
    g[-34:,:3]=q.silk[-1][0][5]-origin
    g[-34:,3]=.025
    h=q.palms[0];h=dict(h,J=h['J']-origin,T=h['T']-origin,W=h['W']-origin,ref=None)
    return g,h


def play_hand(s,j,t,coat=False):
    p,U,F,B,scale=pose(j,t)
    n,dt,hit,flash,other,shift,lift,kick=timing(t)
    angle=.11+.21*lift
    M=np.stack((U,cos(angle)*F-sin(angle)*B,cos(angle)*B+sin(angle)*F),1)
    a,rest=hand_shape(j,False,coat);b,open_=hand_shape(j,True,coat)
    loose=S(0.,.74,lift)
    g=a.copy()
    g[:,:3]=mix(a[:,:3],b[:,:3],loose)
    g[:,3]*=.73
    # The pads cannot cross the plane of a key, a drum skin or a string.
    g[:,:3]=g[:,:3]@M.T
    margin=g[:,3]*.78-g[:,:3]@B
    g[:,:3]+=np.maximum(0.,margin)[:,None]*B
    g[:,:3]=p+scale*g[:,:3]
    g[:,3]*=scale
    piano2.rotate(g,M)
    a,b,c,d,e,f=seeds(len(g),10200+j)[0][:6]
    # Each leaf has a distinct flight time and direction, with no connected wake.
    v=(a+(t-DOWN)*(.72+.77*b))%1.
    th=tau*c+v*(d-.5)*2.8
    drift=U*np.cos(th)[:,None]+F*np.sin(th)[:,None]
    off=(.038+.122*e)*v
    off[:-34]*=.07
    off+=kick*(.024+.097*f)*S(.38,1.,d)
    g[:,:3]+=drift*off[:,None]+B*(off*(.36+.52*b))[:,None]
    g[-34:,3]*=S(0.,.12,v[-34:])*S(1.,.48,v[-34:])
    g[:,9]*=1.03+.49*flash
    if getattr(s,'palms',None) is None:s.palms=[]
    at=lambda n:p+B*(.012*scale)+scale*mix(rest[n],open_[n],loose)@M.T
    J=at('J')
    if t<PEAK:
        # Between the chords the fingers go on by themselves: one falls while the last one rises, four to the beat.
        q=((t-DOWN)/BEAT)%1.;busy=S(.10,.24,q)*S(.97,.84,q)*(1. if j<4 else .55 if j in (7,8,9) else 0.)
        order=(3,1,2,0) if j%2 else (0,2,1,3)
        for i in range(4):
            c=(q*4.-order[i]-.5+2.)%4.-2.;up=1.-S(-.55,-.06,c)*S(.85,.30,c)
            up=busy*up*(.036+.007*cos(1.9*t+i))*scale
            J[i,2]+=B*up*.62;J[i,3]+=B*up*1.0+F*up*.10;J[i,4]+=B*up*1.35+F*up*.30
    s.palms.append(dict(J=J,T=at('T'),W=at('W'),M=M@rest['M'],A=M@rest['A'],scale=scale,k=1.,bright=rest['bright']*(1.+.30*flash),seed=rest['seed'],ref=None,ids=[]))
    return g


def percussion(s,t):
    n,dt,power,hit,flash=pulse(t)
    for k in (n-1,n):
        age=t-DOWN-k*BEAT
        if k<0 or not 0<=age<.75:continue
        for side in (-1,1):
            p=ensemble.BASS+V(.266*side,1.066,.055*side)
            s.sprays.append((p,.17,1.12+.55*power,age,101.+2*k+side*.5))
        if age<.34:
            s.trails.append((ensemble.BASS+ensemble.circle(.07+1.82*age,1.143-.064*hit),0,.019,1.4*S(.34,.04,age)))
    a,b,c,d,e=seeds(128,8593)[0][:5]
    v=np.clip(((t-DOWN+1.e-8)%BEAT-.04*a)/.60,0,1)
    hop=4*v*(1.-v)
    rad=.44+.16*c+.065*hop
    th=tau*b+.19*hop
    P=np.column_stack((rad*np.cos(th),1.158-.064*hit+(.15+.42*d)*hop*power,rad*np.sin(th)))
    g=flood.rows(P+ensemble.BASS,1,(.016+.017*e)*S(PEAK+.26,PEAK,t),8594,.79,(th,1.53+hop*2.4,d*tau+hop*5.))
    s.groups[0].append(g)


def arrive(s,t,j,g):
    # Loose, multidirectional snowfall, brighter near the leading impacts.
    a,b,c,d,e,f,h,k=seeds(len(g),10500+j)[0][:8]
    u=t-120.447
    side=1 if j%2 else -1
    meet=S(-1.04-.33*b,.02+.48*a,u)
    G1,G2,G3=seeds(len(g),10540+j)[1][:3]
    x=side*(.25+1.25*np.abs(G1)**1.25+(1.-meet)*(2.2+1.1*k))+.35*G3
    z=G2*(.75+.95*f)
    z+=.28*np.sin(tau*a+u*(.6+1.6*d))
    home=S(.57+.86*f,2.56+.28*b,u)
    P=np.column_stack((x,.18+.47*a+.15*np.sin(tau*b+u),z))
    P=mix(P,g[:,:3],home[:,None])
    P[:,1]+=np.sin(pi*home)*(.69+1.86*h)
    g[:,:3]=P
    g[:,3]=mix((.010+.026*d)*(k<.62),g[:,3],home)*mix(S(.55,1.5,np.linalg.norm(P-s.eye,axis=1)),1.,home)
    g[:,6]+=(1.-home)*(tau*c+u*(1.+2.*f))
    g[:,9]*=.81+.19*home
    s.palms[-1]['k']*=S(1.75,2.75,u);g[:,3]*=1.-S(2.45,2.92,u)*(np.arange(len(g))>=166)


def players(s,t,i,coat=False):
    for j in PLAYERS[i]:
        g=play_hand(s,j,t,coat or t<DOWN)
        if t<DOWN:arrive(s,t,j,g)
        s.groups[0].append(g)


@lru_cache(None)
def snapshot():
    # One row per attached leaf, including the real hand edges at impact.
    s=hall(PEAK)
    for i in range(4):players(s,PEAK,i,True)
    blue=s.batches()[0]
    red=np.vstack([keyboard(PEAK)[0]]+[ensemble.concert(i,PEAK)[0] for i in range(3)])
    red=red[red[:,3]>0.]
    idx=np.flatnonzero(red[:,7]==1.)
    rng=np.random.default_rng(11147)
    keep=rng.choice(idx,size=2650,replace=False)
    rest=np.delete(red,keep,axis=0)
    return np.vstack((blue,red[keep])),rest,s.palms


def wind_table(n,key):
    a,b,c,d,e,f,h,j,k,m=seeds(n,key)[0]
    # Uncorrelated edges and several soft pockets of denser colour.
    gust=np.floor(6*a).astype(int)
    width=.38+.61*h**2
    x=np.array([-.64,.55,.89,-.18,-.9,.1])[gust]+width*(c-.5)*2.9
    z=np.array([.3,-.63,.61,-.87,.32,.19])[gust]+(e-.5)*(.85+2.68*m)
    return x,z


def lake_positions(g,t):
    # Wind settles in two broad, irregular banks. Individual leaves skim the water.
    x,z=wind_table(len(g),11162)
    a,b,c,d,e,f,h,j,k,m=seeds(len(g),11163)[0]
    side=np.where(g[:,7]==0.,1.,-1.)
    age=t-SHORE
    G1,G2=seeds(len(g),11164)[1][:2]
    x=side*(1.2+.5*c)+1.0*x+.8*G1-side*age*(.17+.23*f)
    z=1.1*z-.38+.7*G2+age*(b-.5)*.45
    y=.042+(.014+.25*d**3)*S(142.31,143.66,t-.16*a)
    return np.column_stack((x,y,z))


def heave(g,t,carry):
    dt=t-PEAK
    a,b,c,d,e,f,h,j,k,m=seeds(len(g),11111+int(carry))[0]
    rise=1.-(1.-np.clip((dt-.071*a)/(BEAT-.071*a),0.,1.))**3
    fall=S(FALL+.21*b,SHORE+.12+.66*c,t)
    detach=S(.035,.38,rise)
    blue=g[:,7]==0.
    P=g[:,:3].copy()
    G1,G2,G3=seeds(len(g),11121+int(carry))[1][:3]
    P[:,0]+=.95*G1*rise
    P[:,2]+=1.25*G2*rise
    up=P[:,1]+rise*(.15+3.1*e**1.7+.35*G3)*np.exp(-(P[:,0]/3.1)**2)
    P[:,1]=np.where(up>3.,3.+1.5*np.tanh((up-3.)/1.5),np.maximum(up,.05))
    # Fold the outer edges in below the iron scrolls.
    r=np.abs(P[:,0])
    P[:,0]=mix(P[:,0],np.sign(P[:,0])*(1.9+1.0*np.tanh((r-1.9)/1.0)),(r>1.9)*rise)
    landing=lake_positions(g,t)
    if not carry:
        landing[:,0]=P[:,0]+.32*(k-.5)
        landing[:,2]=P[:,2]+.48*(m-.5)
    P=mix(P,landing,fall[:,None])
    P[:,0]+=.43*np.sin(pi*fall)*np.sin(4*d+tau*h)
    P[:,2]+=.28*np.sin(pi*fall)*np.cos(tau*j+fall*2.4)
    g[:,:3]=P
    free=detach>.72
    g[free,10]=.65+.29*d[free]
    g[free,11]=.16
    g[free,7]=np.where(blue[free],0.,1.)
    g[:,3]=mix(g[:,3],(.016+.022*h)*(.52 if not carry else 1.),S(.0,.72,detach))
    g[:,9]=mix(g[:,9],np.where(blue,1.18,.96)*(.71+.51*m),detach)
    g[:,4]+=S(.72,1.,detach)*(tau*c+fall*(d-.5)*7.)
    g[:,5]=mix(g[:,5],1.46+.19*(d-.5),fall)
    g[:,6]+=S(.72,1.,detach)*(tau*e+fall*(1.5+4.*c))
    if not carry:
        g[:,3]*=S(1.,.62,fall)
    return g


@lru_cache(None)
def shore():
    return heave(snapshot()[0].copy(),END,True)


def aftershock(s,t):
    main,rest,limbs=snapshot()
    dt=t-PEAK
    if dt<.21:
        s.palms=[dict(h,k=float(S(.20,.01,dt))) for h in limbs]
    if dt<.50:
        lines(s,t,0,keyboard(PEAK)[1])
        for i in range(3):lines(s,t,i+1,ensemble.concert(i,PEAK)[1])
    g=heave(main.copy(),t,True)
    s.groups[0].append(g)
    if t<143.02:s.groups[0].append(heave(rest.copy(),t,False))
    if t<142.72:
        f=g.copy()
        a,b,c=seeds(len(f),11182)[0][:3]
        f[:,3]=(.04+.115*b)*S(.02,.29,dt)*S(142.62,141.05,t-.10*a)
        f[:,10]=.69
        f[:,9]*=.74
        flood.cloud(s,f,kids=8,size=.014,spread=1.,thick=.77,flutter=0.,
                    lie=1.,full=.083,near=.42,volume=.45)


def performance(t):
    s=hall(t)
    if t<DOWN:overture(s,t)
    else:
        if t<141.88:chamber(s,t)
        resonance(s,t)
        if s.feature in (None,1) and t<PEAK+.31:percussion(s,t)
    if t>=PEAK:
        aftershock(s,t)
        return s
    for i in range(4):
        # Keep foreground instruments out of the four portrait setups.
        if s.feature not in (None,i):continue
        players(s,t,i)
        if t<=120.447:continue
        g,wires=keyboard(t) if i==0 else ensemble.concert(i-1,t)
        if t<DOWN:assemble(s,t,g,i)
        else:shiver(s,t,g,i)
        lines(s,t,i,wires)
        s.groups[0].append(g)
    return s


def ease(u):
    u=np.clip(u,0.,1.)
    return u**3*(10.-15.*u+6.*u*u)


def open_air(t):
    s=verse.base(t,1.)
    del s.house
    s.moon=s.eclipse=0.
    s.gilt=0.;s.velvet=.83;s.chill=1.
    s.murk=(26.,84.,.31)
    s.mood=(.35,.78,1.66,.71)
    s.dust=.048;s.power=1.09
    s.ex=1.02
    if t<146.790:
        # Same framing as the opening lake move in flood.dress.
        u=ease((t-END)/2.927)
        eye=(1-u)**2*V(0,1.5,11)+2*u*(1-u)*V(0,3.6,15)+u*u*V(0,8.6,18)
        aim=mix(V(0,2.6,-1),V(0,14.2,1),u)
        s.look(eye,aim,50,.001,.001,0.)
    else:
        # A straight, slow approach with room for the wind to open above the lake.
        u=ease((t-146.790)/(EXIT-146.790))
        eye=mix(V(4.6,10.6,9.6),V(2.2,11.6,8.2),u)
        aim=mix(V(.9,14.6,0.),V(-.2,15.2,0.),u)
        s.look(eye,aim,58.,.001,.001,0.)
    s.focus=float(np.linalg.norm(s.at-s.eye))
    rain=S(148.61,149.718,t)
    s.rain=.52*rain
    s.sky=mix((.002,.007,.021),(.0014,.0035,.009),rain)
    s.horizon=mix((.011,.027,.054),(.003,.008,.018),rain)
    s.light=mix(V(-.56,.65,.52),V(.13,.86,.54),rain)
    s.key=(.62,.82,1.)
    s.galaxy=.56-.37*rain;s.city=.23*(1.-rain)
    s.cold=.69;s.ex-=.105*rain;s.power-=.09*rain
    return s


EYE=V(0.,15.,0.)                                     # centre of the ring, also used by clear._wash


def crosswind(t):
    """Blue and red leave the lake from two sides and wheel round one another. No spine, no head and no tail: a wide, thin annulus."""
    g=shore().copy();n=len(g)
    a,b,c,d,e,f,h,j,k,m=seeds(n,11201)[0]
    A,B,C,D=seeds(n,11202)[1]
    side=np.where(g[:,7]==0.,1.,-1.)
    age=t-END
    launch=ease((age-1.05*h)/(2.0+.9*b))
    far=-np.log(1.-.97*c)                              # most of it near the inner rim, thinning outwards
    r=4.75+.30*A+1.35*far+.45*np.sin(3*tau*a)
    turn=.30*age+.62*np.maximum(age-.8,0.)*(5./r)**1.5
    th=side*pi/2+.92*B+.35*far-turn
    r=r*(1.+.05*np.sin(2.*th+t*.7))
    P=np.column_stack((EYE[0]+r*np.cos(th),EYE[1]+r*np.sin(th)*.97,EYE[2]+.85*C*(.6+.4*far)+1.1*np.sin(th+.7)))
    P+=.16*np.column_stack((np.sin(t*(.9+a)+tau*b),np.sin(t*(.8+b)+tau*d),np.sin(t*(.7+d)+tau*e)))
    start=g[:,:3].copy();mid=start*[1.25,0.,1.]+V(0.,5.5,0.)+np.column_stack((side*2.2,2.*e,A))
    w=launch[:,None];g[:,:3]=(1-w)**2*start+2*w*(1-w)*mid+w*w*P
    g[:,1]=np.maximum(.041,g[:,1])
    loft=S(0.,.8,launch)
    g[:,3]*=1.+loft*(.75+1.5*e**2)
    g[:,4]+=age*(.22+.78*c)
    g[:,5]+=loft*(3.*b-1.5)+age*(f-.5)
    g[:,6]+=np.maximum(age-.5,0.)*(2.*m-1.)
    g[:,9]*=1.+loft*(.24+.30*h)
    return g


@lru_cache(None)
def fold_plan():
    # Each butterfly takes five neighbouring petals, four wings and one body.
    # Partition at the time of folding, so the leaves do not shoot across the frame.
    blue=np.flatnonzero(shore()[:,7]==0.)
    def neighbours(P,ix):
        if len(ix)==5:return [ix]
        split=np.ptp(P[ix],axis=0).argmax()
        order=ix[np.argsort(P[ix,split])]
        m=5*(len(order)//10)
        return neighbours(P,order[:m])+neighbours(P,order[m:])
    batches=[]
    times=[]
    # Only a few scouts rise early. Most open their wings as the colours part.
    for when,ix in zip((144.78,147.86,148.30,148.73,149.12),
                       np.split(blue,[200,630,1160,1700])):
        cells=neighbours(crosswind(when)[:,:3],ix)
        batches.extend(cells)
        times.extend([when]*len(cells))
    return np.array(batches),np.array(times)


def wings(s,g,t):
    ids,when=fold_plan()
    a,b,c,d,e,f=seeds(len(ids),11204)[0][:6]
    age=t-when+.21*(a-.5)
    gather=S(-.48,.02,age)
    open_=S(-.035,.31,age)
    group=g[ids,:3]
    p=group.mean(axis=1)
    F=np.column_stack((1.61*c-.81,.51+e,.66*(f-.5)))
    Q=p+F*(np.maximum(0.,age)*(.24+.25*b))[:,None]
    Q[:,1]+=.14*np.sin(t*(1.55+c)+tau*f)
    Q[:,1]=np.maximum(Q[:,1],.25)
    # Keep row identities and ordering through the cut into clear._wash.
    g[ids,:3]=mix(group,p[:,None,:],gather[:,None,None])
    size=.086+.059*e
    tmp=Shot(t)
    tmp.eye=s.eye
    wing=butterfly.flock(tmp,Q,F,size,11206,bright=1.89)
    wing=wing.reshape(5,len(ids),12).transpose(1,0,2)
    u=open_[:,None,None]
    g[ids,:4]=mix(g[ids,:4],wing[:,:,:4],u)
    folded=open_>.08
    g[ids[folded],4:]=wing[folded,:,4:]


def departure(t):
    # clear._seam reads exactly this group at 149.718. Include wing petals in it.
    t=min(t,EXIT-.002)
    s=open_air(t)
    g=crosswind(t)
    if t>144.16:wings(s,g,t)
    s.groups[0].append(g)
    for i in range(3):
        s.ring((-1)**i*(.82+.28*i),-.45+.13*i,t-END-.25*i,1.08)
    return s


def scene(t):
    return performance(t) if t<END else departure(t)

