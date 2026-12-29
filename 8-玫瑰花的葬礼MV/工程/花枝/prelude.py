"""00:00-00:23.9. The drum fill throws petals off the lake; they become a violin (red) and its bow (blue).
Drum and note times are measured from the recording. The bow then stands up as a stem, the body closes into a rose."""
from wind import *
from track import ride
from flora import unit
import violin,prologue,flora,hands
from residue import assemble
from violin import L,CONTACT
SHIFT=8.786
HITS=np.array([1.898,2.276,2.467,2.815,3.001])
SPOT=np.array([(-.95,.35),(.85,-.15),(-.25,-.75),(.35,.70),(0.,0.)])
from local_motion import read_motion
NOTES, FINGER = read_motion(__file__)
END=12.156
def _plan(t):
    """Raw intent for each finger: pressed or not, which string, where along it."""
    out=[]
    for i in range(4):
        use=[(NOTES[k,0],NOTES[k+1,0] if k+1<len(NOTES) else END+.4,*FINGER[int(NOTES[k,1])][1:]) for k in range(len(NOTES)) if FINGER[int(NOTES[k,1])][0]==i]
        down=0.;wt=.02;st,se=1.6*wt,(2,4,6,7)[i]*wt
        for a,b,q,m in use:
            down=max(down,float(S(a-.17,a-.045,t)*S(b+.13,b+.0,t)))
            g=float(S(a-.62,a-.20,t)*S(b+.55,b+.12,t));st+=q*g;se+=m*g;wt+=g
        out.append((down,st/wt,se/wt))
    return np.array(out)
_LINK=np.array([[1,.30,.10,.04],[.26,1,.34,.12],[.08,.38,1,.42],[.03,.14,.46,1]])   # tendons: a finger draws its neighbours
_TAPS=np.linspace(-.042,.042,7);_WT=np.cos(_TAPS/.042*pi*.42);_WT/=_WT.sum()
def stops(t):
    """The same intent after it has passed through a hand: eased, and shared between neighbouring fingers."""
    P=sum(w*_plan(t+d) for w,d in zip(_WT,_TAPS));late=sum(w*_plan(t+d-.035) for w,d in zip(_WT,_TAPS))
    follow=np.array([max(_LINK[i,j]*late[j,0] for j in range(4) if j!=i) for i in range(4)])
    P=P.copy();P[:,0]=P[:,0]+(1-P[:,0])*follow
    return P
def vibrato(t):
    k=int(np.searchsorted(NOTES[:,0],t,'right')-1)
    if k<0 or k+1>=len(NOTES):return 0.
    a,b=NOTES[k,0],NOTES[k+1,0];return sin(tau*5.4*(t-a))*float(S(a+.22,a+.50,t)*S(b,b-.10,t))
C=V(0.,1.46,0.)
def easing(x):return .45*x+.55*x*x*(3-2*x)
def _stroke(t):
    """Fraction of the bow used. Direction reverses exactly on each note."""
    k=NOTES[:,0];ends=np.where(np.arange(len(k))%2,.66,.29)
    return float(np.interp(t,k,ends)) if t<=k[0] or t>=k[-1] else float((lambda i,f:ends[i]+(ends[i+1]-ends[i])*easing(f))(*(lambda i:(i,(t-k[i])/(k[i+1]-k[i])))(int(np.searchsorted(k,t,'right')-1))))
_B=np.linspace(-.085,.085,9);_BW=np.cos(_B/.085*pi*.46);_BW/=_BW.sum()
@lru_cache(4096)
def bowing(t):
    """The arm rounds every change of direction; the turn is still centred on the note."""
    return float(sum(w*_stroke(t+d) for w,d in zip(_BW,_B)))
_LEAN=[.075 if FINGER[int(n)][1]==2 else -.095 for n in NOTES[:,1]]
def arm(t):
    """Bow angle: the whole arm carries it from one string to the next, starting before the note."""
    return _LEAN[0]+sum((b-a)*float(S(n-.36,n+.16,t)) for a,b,n in zip(_LEAN,_LEAN[1:],NOTES[1:,0]))
def pitch(t):
    t=np.asarray(t,float);i=np.clip(np.searchsorted(NOTES[:,0],t,'right')-1,0,len(NOTES)-1);j=np.maximum(i-1,0)
    return mix(NOTES[j,1],NOTES[i,1],S(0.,.10,t-NOTES[i,0]))
def accent(t):
    d=t-NOTES[:,0];d=d[d>=0];return float(np.exp(-4.2*d[-1])) if len(d) else 0.
# As a player holds it, seen from the hall: scroll to our right, belly turned up and outwards,
# the bow arm on our left. Columns are across the strings (E side), along the neck, out of the belly.
_Y=np.array([.891,.056,.45]);_Z=np.array([-.391,.594,.70]);_Y=_Y/np.linalg.norm(_Y);_Z=_Z-_Y*(_Z@_Y);_Z/=np.linalg.norm(_Z)
HELD=np.stack([np.cross(_Y,_Z),_Y,_Z],1)
def pose(t):
    sway=bowing(t)-.5;live=S(3.2,4.,t)
    M=violin.turn(.10*sin(.62*(t-3.4))+.05*sway*live,.05*sin(.9*t),.05*sway*live+.045*sin(.55*t))@HELD
    return M,V(-.22,1.50,-.10)+V(.02*sway,.035*sin(1.3*t),0.)
def world(M,O,p):return O+L*((p-np.array([0,.62,0]))@M.T)
def thrown(n,key,t,pick):
    """Where a petal is before it joins: resting on the lake, then hit from below by its drum stroke."""
    (a,b,c,d,e,f,g,h,j,k),(X,Y,Z,W)=seeds(n,key)
    q=pick[(a*len(pick)).astype(int)%len(pick)];r=.62*np.sqrt(b);th=c*tau
    age=np.maximum(0.,t-HITS[q]);v=1.25+1.45*d
    P=np.stack([SPOT[q,0]+r*np.cos(th)*(1+1.1*age),.024+np.maximum(0.,v*age-2.35*age*age),SPOT[q,1]+r*np.sin(th)*(1+1.1*age)],1)
    return P,q,age
ACT={}
def perform(s,t):
    act=ACT
    M,O=pose(t);g=violin.body();n=len(g)
    (a,b,c,d,e,f,h,i,j,k),(X,Y,Z,W)=seeds(n,951)
    P=world(M,O,g[:,:3]);N=g[:,3:6]@M.T;T=g[:,6:9]@M.T
    P0,q,age=thrown(n,951,t,np.array([0,2,4,1,3]))
    grow=S(0.,1.,(t-HITS[q]-.16)/(np.maximum(.30,3.42+.42*f-HITS[q]-.16)))
    P=mix(P0,P,grow[:,None]);P[:,1]+=.32*np.sin(pi*grow)*d
    die=S(END+.10+.95*f,END+1.05+.95*f,t) if t>END else 0*f
    if t>END:
        th=2.4*np.arange(n)+3.2*die+2.*t;rr=(.95-.75*die)*(.5+.7*c)
        W0=V(.06,1.80,.05)+np.stack([rr*np.cos(th),.34*Y*(1-die)+.3*np.sin(3*die),rr*np.sin(th)],1)
        P=mix(P,W0,S(0.,.75,die)[:,None])
    az,el,ro=violin.face(N,T);loose=np.clip((1.-grow)+die,0,1)
    gg=violin.put(s,P,N,T,g[:,9]*L*S(.0,.3,.30+grow)*S(1.,.62,die),np.where(grow<.55,np.minimum(1.,g[:,10]),g[:,10]),g[:,11]*(1+.30*accent(t)*grow*(t<END)),g[:,12]*(.4+.6*grow),951,g[:,13])
    lac=S(3.12,3.85,t)*S(END+.95,END+.12,t);violin.plates(s,M,O,lac)
    d=t-NOTES[:,0];d=d[d>=0];since=float(d[-1]) if len(d) else 9.
    violin.garden(s,M,O,S(2.95,3.95,t)*S(END+1.15,END+.15,t),1. if t<END else 0.,since,.06*t,act.get('life'),act.get('lean'))
    loosef=(g[:,13]>=0);gg[loosef,3]*=1.-S(.35,.95,lac)
    flat=(P0[:,1]<.03)&(grow<.02)
    gg[:,4]+=loose*(2.2*X+3.*age);gg[:,5]+=loose*(1.5*Y+2.*age);gg[:,6]+=loose*2.*Z
    gg[flat,5]=1.45+.10*Y[flat]
    # The bow
    B,BN=violin.stick();m=len(B);beta=act.get('beta',bowing(t));tilt=arm(t)
    p0=np.array([0.,CONTACT,.182])
    xd=np.array([-cos(tilt),.03,sin(tilt)]);xd/=np.linalg.norm(xd);zd=np.array([sin(tilt),0.,cos(tilt)]);yd=np.cross(zd,xd)
    up=S(END+.05,END+1.75,t)
    end0=world(M,O,p0-1.18*beta*xd+.013*zd);d0=M@xd;lf,aw=act.get('lift',0.),act.get('away',0.)
    if lf+aw>0:end0=end0+(M@zd)*(.36*L*lf)+V(-1.55,.62,.95)*aw;d0=unit(mix(d0,V(-.42,.88,.20),.85*aw))[0]
    way=unit((1-up)**2*d0+2*up*(1-up)*1.35*V(-.80,.10,.62)+up*up*V(-.02,-1.,-.02))[0]
    end=mix(end0,prologue.HEAD,up)+sin(pi*up)*V(-.22,.12,.40)
    PTS=(prologue.ROOT,prologue.ROOT+V(-.20,.72,.05),prologue.HEAD+V(.14,-.52,0.),prologue.HEAD)
    def along(q):
        a=np.atleast_1d(np.asarray(q,float))
        r=mix(end+np.outer(a*L,way),curve(np.clip(1-a/1.18,0,1),*PTS),S(.70,1.,up))
        return r if np.ndim(q) else r[0]
    TT=unit(along(B[:,0]+.01)-along(B[:,0]-.01));e1=unit(np.cross(TT,V(.31,.22,.92)));e2=np.cross(TT,e1)
    NN=BN[:,1][:,None]*e1+BN[:,2][:,None]*e2
    Q=along(B[:,0])+L*(.0088-.0038*B[:,0]/1.18)[:,None]*NN
    Q0,q2,age2=thrown(m,957,t,np.array([1,3,4]));(a,b,c,d,e,f,h,i,j,k),(X,Y,Z,W)=seeds(m,957)
    grow2=S(0.,1.,(t-HITS[q2]-.12)/np.maximum(.30,3.34+.10*f-HITS[q2]-.12))
    Q=mix(Q0,Q,grow2[:,None]);Q[:,1]+=.4*np.sin(pi*grow2)*d
    lo=1-grow2;b2=violin.put(s,Q,NN+1e-4,TT,np.full(m,.050*L)*S(END+1.98,END+1.84,t)*(.8+.3*d),4.,1.15,.10,957,violin.STICK)
    b2[:,4]+=lo*(2.*X+3*age2);b2[:,5]+=lo*(1.4*Y+2*age2);b2[(Q0[:,1]<.03)&(grow2<.02),5]=1.48
    # The right hand holds a wooden rose branch. A closed bud waits at its end.
    A=along(.0);born=S(2.75,3.5,t)
    if born>0 and t<END+4.6:
        nb=mix(M@(-xd),V(.10,.72,.55),up)
        s.rose(A,1,.060*L*born*S(END+4.6,END+3.2,t),nb,turn=.3,key=63,n=60,openness=.12,bright=1.1)
    for x,sd in ((.42,1),(.62,-1)):
        lf=S(2.9,3.6,t)*S(END+1.0,END,t)
        flora.leaflet(s,along(x),M@(xd*.8+yd*sd*.7+zd*.25),M@(zd-.2*yd*sd),.15*L*lf,970+int(x*100),lf,0,34,.8)
    if ti_hand(t)>0:right(s,t,along,M,xd,yd,zd,up,beta)
    bud=S(2.9,3.6,t)*S(END+1.0,END+.1,t)
    if bud>0:s.rose(world(M,O,V(0,1.43,.040)),1,.125*L*bud,M@V(0.,.93,.42),turn=.1*t,key=71,n=120,openness=.42,bright=1.0)
    w=lambda q:world(M,O,np.asarray(q,float))
    on=S(3.25,3.40,t)*S(END+.45,END,t)*act.get('on',1.);loud=accent(t)
    if t>3.25:
        # The left hand stops the string at the sounding pitch and leans into each note.
        m0=len(s.groups[0]);z0=len(getattr(s,'silk',None) or [])
        vb=vibrato(t);tips=[]
        plan=stops(t);mean=float((plan[:,0]*np.array([-1.,-.3,.4,1.])).sum())
        for i,(dn,st,se) in enumerate(plan):
            y=1.42-1.02*(1-2**(-se/12.));lift=1-dn
            tips.append(w((((st-1.5)*.0125+.004)+.012*lift,y+.0045*vb*dn+.005*lift,violin.board(y)+.010+.047*lift*(1.+.10*sin(1.7*t+.8*i)))))
        hands.on_neck(s,w((.0,1.205,violin.board(1.205)+.012)),M@V(0,1,0),M@V(0,0,1),1.02*L,0.,tips=tips,rock=.045*vb-.055*mean+.018*sin(.9*t),key=2100,k=S(3.25,3.40,t),t=t,wind=V(.5,-.2,-.6))
        if t>END:
            for g in s.silk[z0:]:g[3][:]*=S(END+.75,END+.05,t)
            for i,g in enumerate(s.groups[0][m0:]):
                prologue.embrace(g,t-SHIFT+.95,860+i);g[:,3]*=S(END+2.08,END+1.30,t)
    if on>0:
        w=lambda q:world(M,O,np.asarray(q,float))
        for q,wd,st in violin.lines():s.trails.append((w(q),2,wd,on*st*(.62+.55*loud)))
        hot=FINGER[int(NOTES[int(np.clip(np.searchsorted(NOTES[:,0],t,'right')-1,0,len(NOTES)-1)),1])][1]      # the string which is really being played
        for j in range(4):
            y=np.r_[np.linspace(.29,CONTACT,16),np.linspace(CONTACT,1.42,60)[1:]]
            x=(j-1.5)*np.interp(y,[.29,.40,1.42],[.014,.022,.011])
            k=np.minimum((y-.29)/(CONTACT-.29),(1.42-y)/(1.42-CONTACT))
            vib=(j==hot)*(.0055+.007*loud)*np.sin(t*151.)*np.sin(pi*np.clip((y-.40)/1.02,0,1))
            s.trails.append((w(np.stack([x+vib,y,violin.stringz(y)+RIBZ+0*y],1)),2,.0085 if j!=hot else .013,on*(.55+(j==hot)*(.7+.9*loud))))
        # The melody drawn in the air. Height is the actual pitch.
        ages=np.linspace(0.,min(3.4,max(.02,t-3.30)),220);W1=w(p0+V(0,.12,-.16))
        for col,off,wd in ((2,0.,.018),(1,.070,.034),(0,-.070,.034)):
            s.trails.append((air(W1,ages,t,off),col,wd,on*(1.05+.5*loud)*(1. if col==2 else .75)))
        n=300;(a,b,c,d,e,f,h,i,j,k),(X,Y,Z,W)=seeds(n,969)
        ag=3.4*((a+t*.294)%1.);live=(ag<t-3.35)
        pp=air(W1,ag,t,0.)+np.stack([.10*X,.16*Y,.16*Z],1)*(.10+ag*.42)[:,None]
        s.composed=True
        s.petals(pp,np.where(c<.62,1,0),(.012+.026*d)*S(.15,.9,ag)*S(3.4,2.5,ag)*live*on,969,spin=1.1,bright=1.15,metal=.5);s.composed=False
RIBZ=0.
def ti_hand(t):return S(2.6,3.4,t)
def right(s,t,along,M,xd,yd,zd,up,beta):
    """One continuous grip: near the end of the bow while it plays, half way down once the branch stands."""
    q=mix(.115,.50,up);P=along(q);A=along(q+.02)-along(q-.02)
    N=mix(M@zd,V(.35,.10,.94),up)
    n0=len(s.groups[0]);f0=len(getattr(s,'silk',None) or []);hands.on_stick(s,P,A,N,mix(1.02*L,1.42,up),breath=sin(pi*beta)-.5,wrist=(1-up)*.30*float(np.clip((bowing(t+.05)-bowing(t-.05))*2.6,-1,1)),key=2000,k=ti_hand(t),flock=0.,bright=mix(1.9,2.3,up),t=t,wind=V(-.7,.25,-.3))
    ti=t-SHIFT
    if ti>4.35:
        for g in s.silk[f0:]:g[3][:]*=S(5.05,4.35,ti)
        for i,g in enumerate(s.groups[0][n0:]):
            prologue.embrace(g,ti,800+i)
            if ti>9.7:prologue.leave(g,ti,800+i,True)
def standing(s,t):
    pts=(prologue.ROOT,prologue.ROOT+V(-.20,.72,.05),prologue.HEAD+V(.14,-.52,0.),prologue.HEAD)
    right(s,t,lambda q:curve(np.clip(1-q/1.18,0,1),*pts),np.eye(3),V(0,-1,0),V(1,0,0),V(0,0,1),1.,.5)
def tune(t):
    """The same pitches, gliding, for the drawn melody."""
    t=np.asarray(t,float);h=0.
    for q in np.linspace(-.42,.42,9):h=h+pitch(t+q)*(1+cos(pi*q/.5))
    return h/sum(1+cos(pi*q/.5) for q in np.linspace(-.42,.42,9))
def air(W1,ages,t,off):
    """One slow band behind the player: out past the right shoulder, then home across the sky."""
    a=np.asarray(ages,float);k=S(0.,1.,a)
    return W1+np.stack([1.95*np.sin(.95*a)*k+.25*a*0,((tune(t-a)-70)*.075+.10*np.sin(1.2*a+.6*t))*k+.17*a+off*np.cos(1.5*a+.8*t)*k,-.15-.62*a+off*np.sin(1.5*a+.8*t)*k],1)
def scene(t):
    ti=t-SHIFT
    s=prologue.opening(max(ti,0.)) if ti>2.4 else prologue.air_only(t)
    s.t=t
    front=S(5.8,3.6,ti)
    s.sun=mix(s.sun,V(-.62,.70,.34),front)
    if END+2.1<=t<SHIFT+15.2:standing(s,t)
    if t<END+2.1:
        perform(s,t)
        s.gilt=max(s.gilt,.55*S(3.,3.4,t)*S(END+1.5,END,t))
        for j in range(5):
            if 0<t-HITS[j]<1.9:s.ring(SPOT[j,0],SPOT[j,1],t-HITS[j],1.)
        s.sprays=[(V(SPOT[j,0],0,SPOT[j,1]),(.26,.30,.27,.34,.50)[j],(1.8,1.95,1.85,2.1,2.5)[j],t-HITS[j],j+1.) for j in range(5) if 0<t-HITS[j]<2.]
        for x in NOTES[:,0]:
            if 0<t-x<1.3 and s.nr<6:s.ring(0.,.1,t-x,.30)
    ride(s,t,
        (0.,-1.25,.15,2.35,.1,.10,-.6,42.,.010,.006,-1.5,2.3),
        (1.898,-.55,.26,2.95,.03,.34,-.2,45.,.006,.004,-1.,2.95),
        (3.361,.45,.78,3.65,.0,1.18,0.,46.,.003,.002,1.5,3.7),
        (4.836,.72,1.12,3.00,.12,1.36,0.,43.,.003,.002,1.,3.0),
        (5.93,.92,1.60,2.00,.36,1.42,.12,41.,.005,.003,0.,1.85),
        (7.401,.05,1.42,2.85,.04,1.27,.05,45.,.005,.004,-1.5,2.6),
        (9.230,-.55,1.45,2.90,.02,1.30,.03,45.,.005,.004,-2.5,2.75),
        (10.90,-.35,1.02,3.25,-.05,1.44,0.,45.,.003,.002,-1.,3.3),
        (12.156,.25,.90,3.45,.0,1.40,0.,46.,.003,.002,1.,3.45),
        (13.62,1.25,1.05,3.10,.03,1.30,0.,46.,.003,.002,4.,3.3),
        (15.08,1.75,1.45,2.75,.04,1.55,0.,41.,.004,.003,5.,3.2),
        (16.70,.62,2.05,1.35,.05,1.93,.12,40.,.009,.005,3.,1.40),
        (18.013,.10,.92,2.75,.05,1.62,.0,46.,.005,.003,0.,2.75),
        (19.40,-.28,.98,3.45,.0,1.46,0.,45.,.003,.002,-.6,3.45),
        (20.70,-.52,.90,3.80,-.14,1.24,-.05,45.,.003,.002,-.8,3.8),
        (21.70,-.88,.80,3.62,-.66,.86,.12,45.,.003,.002,-.8,3.5),
        (22.45,-1.12,.70,3.30,-1.12,.46,.28,44.,.003,.002,-.5,3.0),
        (23.89,-1.10,.86,3.02,-1.18,.32,.30,43.,.003,.002,.0,2.75))
    return s
