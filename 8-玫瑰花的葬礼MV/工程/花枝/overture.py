"""00:00-00:26.8. The drum fill throws petals off the lake and they become a violin of roses. It is played through the whole prelude,
and every bow stroke costs it petals, until only strings are left. The fallen petals then draw together on the water and write the title."""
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
END=60.
def _plan(t):
    """Raw intent for each finger: pressed or not, which string, where along it."""
    out=[]
    for i in range(4):
        use=[(NOTES[k,0],NOTES[k+1,0] if k+1<len(NOTES) else END+.4,*FINGER[int(NOTES[k,1])][1:]) for k in range(len(NOTES)) if FINGER[int(NOTES[k,1])][0]==i]
        down=0.;wt=.02;st,se=1.6*wt,(2,4,6,7)[i]*wt
        for a,b,q,m in use:
            down=max(down,float(S(a-.12,a-.015,t)*S(b+.075,b-.005,t)))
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
    a,b=NOTES[k,0],NOTES[k+1,0];return sin(tau*6.0*(t-a-.08))*float(S(a+.08,a+.34,t)*S(b,b-.09,t))
C=V(0.,1.46,0.)
def easing(x):return .45*x+.55*x*x*(3-2*x)
def _stroke(t):
    """Fraction of the bow used. Direction reverses exactly on each note."""
    k=NOTES[:,0];ends=np.where(np.arange(len(k))%2,.70,.25)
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
    lac=S(3.12,3.85,t);bare=float(S(17.6,22.6,t));violin.plates(s,M,O,lac*(1-bare))
    d=t-NOTES[:,0];d=d[d>=0];since=float(d[-1]) if len(d) else 9.
    roses(s,M,O,float(S(2.95,3.95,t)),since,t);flakes(s,M,O,t)
    loosef=(g[:,13]>=0);gg[loosef,3]*=1.-S(.35,.95,lac);gg[~loosef,3]*=1.-S(.55,1.,bare)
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
    if ti_hand(t)>0:right(s,t,along,M,xd,yd,zd,up,beta);woven(s,t,0)
    else:woven(s,t,0)
    bud=S(2.9,3.6,t)*S(END+1.0,END+.1,t)
    if bud>0:s.rose(world(M,O,V(0,1.43,.040)),1,.125*L*bud,M@V(0.,.93,.42),turn=.1*t,key=71,n=120,openness=.42,bright=1.0)
    w=lambda q:world(M,O,np.asarray(q,float))
    on=S(3.25,3.40,t)*float(S(23.9,23.3,t));loud=accent(t)
    if t<1.7:woven(s,t,1)
    if t>=1.7:
        # The left hand stops the string at the sounding pitch and leans into each note.
        m0=len(s.groups[0]);z0=len(getattr(s,'silk',None) or [])
        vb=vibrato(t);tips=[]
        plan=stops(t);mean=float((plan[:,0]*np.array([-1.,-.3,.4,1.])).sum())
        for i,(dn,st,se) in enumerate(plan):
            y=1.42-1.02*(1-2**(-se/12.));lift=1-dn
            tips.append(w((((st-1.5)*.0125+.004)+.012*lift,y+.0080*vb*dn+.004*lift,violin.board(y)+.010+.027*lift*(1.+.12*sin(1.7*t+.8*i)))))
        hands.on_neck(s,w((.0,1.205,violin.board(1.205)+.012)),M@V(0,1,0),M@V(0,0,1),1.02*L,0.,tips=tips,spread=.62,rock=.060*vb-.055*mean+.018*sin(.9*t),key=2100,k=1.,t=t,wind=V(.5,-.2,-.6));woven(s,t,1)
        if t>END:
            for g in s.silk[z0:]:g[3][:]*=S(END+.75,END+.05,t)
            for i,g in enumerate(s.groups[0][m0:]):
                prologue.embrace(g,t-SHIFT+.95,860+i);g[:,3]*=S(END+2.08,END+1.30,t)
    if on>0:
        w=lambda q:world(M,O,np.asarray(q,float));on=on*(1.+1.5*float(S(18.5,22.,t)))          # in the end only the strings are left to shine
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
        n=300;(a,b,c,d,e,f,h,i,j,k),(X,Y,Z,W)=seeds(n,969)
        ag=3.4*((a+t*.294)%1.);live=(ag<t-3.35)
        pp=air(W1,ag,t,0.)+np.stack([.62*X,.42*Y,.55*Z],1)*(.12+ag*.60)[:,None]
        s.composed=True
        s.petals(pp,np.where(c<.62,1,0),(.012+.026*d)*S(.15,.9,ag)*S(3.4,2.5,ag)*live*on,969,spin=1.1,bright=1.15,metal=.5);s.composed=False
RIBZ=0.
def ti_hand(t):return float(t>=1.7)
def woven(s,t,which):
    """The hands are made of blue petals which come flying in from both sides, over the red ones on the lake."""
    import acting
    c,r=(((-1.55,.55),.95),((1.35,.35),.95))[which]
    if t>=1.7:acting.weave(s,t,6900+40*which,born=(2.70,3.50,('wind',float(np.sign(c[0])))),dies=(22.75+.1*which,23.84,('up',V((-.5,.6)[which],.55,-.5))),quick=.62)
def turnover(t):
    """Seconds since the nearest change of bow."""
    d=t-NOTES[:,0];return float(d[np.argmin(np.abs(d))])
def right(s,t,along,M,xd,yd,zd,up,beta):
    """One continuous grip: near the end of the bow while it plays, half way down once the branch stands."""
    q=mix(.115,.50,up);P=along(q);A=along(q+.02)-along(q-.02)
    N=mix(M@zd,V(.35,.10,.94),up)
    n0=len(s.groups[0]);f0=len(getattr(s,'silk',None) or []);hands.on_stick(s,P,A,N,mix(1.02*L,1.42,up),beta=1-beta if False else beta,change=turnover(t),wrist=(1-up)*.30*float(np.clip((bowing(t+.05)-bowing(t-.05))*2.6,-1,1)),key=2000,k=ti_hand(t),flock=0.,bright=mix(1.9,2.3,up),t=t,wind=V(-.7,.25,-.3))
    ti=t-SHIFT
    if t>END and ti>4.35:                       # the hand holds the bow to the last note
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
# ---------------------------------------------------------------- what the playing costs
ORDER=None
NEAR=np.zeros(3)
def plan():
    """When each rose gives way. Always on a note; the rims first, the heart of the violin last."""
    global ORDER
    if ORDER is None:
        B=violin.blooms();rng=np.random.default_rng(4);far=np.array([np.hypot(x,y-violin.CONTACT) for x,y,*_ in B])+rng.uniform(-.13,.13,len(B))
        ix=np.argsort(-far);T=np.empty(len(B));n=NOTES[:,0];n=n[(n>4.5)&(n<22.5)]
        want=4.836+17.55*(np.arange(len(B))/(len(B)-1.))**.86
        for k,i in enumerate(ix):T[i]=n[np.argmin(abs(n-want[k]))]+.05*(k%3)
        ORDER=T
    return ORDER
@lru_cache(4096)
def _pose(q):return pose(q/96.)
def drop(p0,v,ag,seed):
    """Thrown by the stroke, slowed by the air, then fluttering down to the lake, where it goes on drifting."""
    a,b,c,d=seed;q=np.maximum(0.,ag);w=.74+.34*a;y=p0[:,1]+v[:,1]*(1-np.exp(-2.6*q))/2.6-w*(q-(1-np.exp(-2.*q))/2.)
    # time of landing, found once per petal by a few Newton steps
    L_=np.maximum(.3,(p0[:,1]+v[:,1]/2.6)/w+.5)
    on=S(-.10,.40,q-L_);f=np.minimum(q,L_);out=(1-np.exp(-1.5*f))/1.5
    sway=.17*np.sin(2.2*f+tau*b)*S(0.,.7,f);P=np.stack([p0[:,0]+v[:,0]*out+sway,y,p0[:,2]+v[:,2]*out+.8*sway*np.cos(tau*c)],1)
    r=np.hypot(P[:,0]+.1,P[:,2])+1e-3;go=.055*np.maximum(0.,q-L_)*S(3.6,1.2,r);P[:,0]+=go*(P[:,0]+.1)/r-.03*np.maximum(0.,q-L_)*P[:,2]/r;P[:,2]+=go*P[:,2]/r+.03*np.maximum(0.,q-L_)*P[:,0]/r
    P[:,1]=np.maximum(.026+.012*d,y);return P,on,f
def roses(s,M,O,grow,since,t):
    e=.004;T=plan();B=violin.blooms();out=[]
    for i,(x,y,r,tone,key) in enumerate(B):
        d=np.hypot(x,y-CONTACT);k=float(S(.55*d,.45+.55*d,grow))
        if k<=.01:continue
        z=.052+.062*(1-(x/max(float(violin.width(y)),1e-3))**2)*np.sin(pi*y)**.55;n=unit(np.array([x*1.1,(y-.5)*.35,1.]))[0]
        wave=float(np.exp(-((since-.10-d*.62)/.16)**2));p=np.array([x,y,z])-n*r*.40-V(0,.62,0);u=t-T[i];gone=u>0
        far=u>2.2
        if not far:
            g=s.rose(O+L*(M@p),1,r*1.13*L*k*(1+.07*wave),M@n,turn=i*1.7+.06*t,key=key,n=26+int(r*900),openness=min(1.,.62+.10*tone+.38*wave+.5*max(0.,min(1.,(u+.35)/.35))),bright=tone*(1.16+.55*wave))
        N=int(min(44,max(18,round(13+1.45*np.sqrt(26+int(r*900))))));m=N;(a,b,c,dd,e_,f,h,j,q_,l),(X,Y,Z,W)=seeds(m,7800+i)
        if u<=-.01:continue
        q=np.arange(N)/(N-1.);tr=1.15*(1-q)**1.2+.16*a;ag=u-tr
        if not far:
            idx=np.concatenate([q,[0.]]);tt=np.concatenate([tr,[1.25]]);g[:,3]*=S(.30,.0,u-tt)
        M0,O0=_pose(int(round((T[i]+.4)*96)));c0=O0+L*(M0@p);nn=M0@n;th=tau*(a+i*.37)
        side=unit(np.stack([X,.2*Y,Z],1)-(np.stack([X,.2*Y,Z],1)@nn)[:,None]*nn)
        keep=np.where(j<.80-.45*float(S(15.,21.,T[i])),1.,0.);p0=c0+side*(r*L*(.35+.75*q))[:,None]+nn*.03;v=side*(.35+.55*b)[:,None]+nn*(.55+.75*c)[:,None]+V(0,.45,.15)
        P,on,f_=drop(p0,v,ag,(a,b,c,dd));sz=np.minimum(.085,r*L*(.60+.30*dd))*S(0.,.30,ag)*keep*S(1.0,2.0,np.linalg.norm(P-NEAR,axis=1))*(1-.75*on*S(3.,6.,ag))
        az=th+2.1*f_*(e_-.5);el=mix(.6*np.sin(1.8*f_+tau*dd),1.44+.09*Y,on);ro=tau*e_+1.3*f_*(h-.5)
        out.append((P,sz,az,el,ro,np.full(m,.80*tone)))
    if out:
        P,sz,az,el,ro,br=(np.concatenate([o[k] for o in out]) for k in range(6));s.petals(P,1,sz,7790,rpy=(az,el,ro),bright=br,spread=.05,metal=.18,close=True)
def flakes(s,M,O,t):
    """Once the roses have gone the red wood itself comes away, as small petals."""
    if t<17.4:return
    import flood
    n=560;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7850);y=.02+.96*a;x=(2*b-1)*.93*violin.width(y);tr=17.7+4.7*(.55*c+.45*(1-np.abs(y-.485)/.52));ag=t-tr
    k=ag>0
    if not k.any():return
    M0,O0=_pose(int(round(20.*96)));p0=O0+L*((np.stack([x,y-.62,.07+violin.arch(x,y)],1))@M0.T);v=np.stack([.30*X,.25+.3*d,.45+.3*Z],1)
    P,on,f_=drop(p0,v,ag,(d,e,f,g));flood.cloud(s,flood.rows(P,1,.045*S(0.,.25,ag)*k*S(3.4,2.4,ag),7851,.80),kids=4,size=.019,spread=1.4,thick=.9,flutter=.012,lie=.2,full=.03,near=.7,volume=.2)
CUTS=[0.,23.856]
def glide(s,t,a,b,E,A,F=(45.,45.),roll=(0.,0.),dof=.003,focus=None):
    """One clean movement: a single curve, soft at both ends."""
    u=float(np.clip((t-a)/(b-a),0,1));w=.45*u+.55*u*u*(3-2*u);e=curve(w,*E) if len(E)==4 else ((1-w)**2*V(*E[0])+2*w*(1-w)*V(*E[1])+w*w*V(*E[2]) if len(E)==3 else mix(V(*E[0]),V(*E[1]),w))
    q=mix(V(*A[0]),V(*A[-1]),w);s.look(np.asarray(e,float).reshape(3),q,mix(F[0],F[1],w),dof,.002,mix(roll[0],roll[1],w));s.focus=focus or float(np.linalg.norm(s.eye-s.at))
def view(s,t):
    """The whole prelude in one movement: up from the water, along the bow, round to the left hand, out and up over the lamps, and down again when nothing is left."""
    import acting
    acting.film(s,t,((0.,-1.25,.20,2.75,.05,.12,-.6,43.),(1.9,-.80,.32,3.15,.03,.42,-.3,45.),(3.7,.05,.82,3.65,.0,1.12,.0,46.),(6.2,.55,1.30,3.10,-.02,1.38,.02,44.),(9.2,-.30,1.34,2.62,-.20,1.38,.03,43.),(11.8,-.85,1.36,2.70,-.16,1.40,.0,43.),(14.6,.45,1.66,2.42,-.02,1.46,.0,44.),(17.2,1.15,2.45,3.05,-.02,1.25,.0,46.),(19.4,.85,2.70,3.75,-.06,1.05,.0,47.),(21.6,.30,1.55,3.80,-.10,1.28,.0,46.),(23.856,-.02,1.18,3.05,-.14,1.40,.0,45.)),dof=.003,lens=.002)
def play(t):
    s=prologue.air_only(t);s.t=t;s.sun=mix(V(-.62,.70,.34),V(-.02,.36,-1.),S(11.,18.,t));s.eclipse=.85*float(S(12.2,20.,t));s.gilt=.12
    if t<4.:s.sun=V(-.62,.70,.34)
    s.light=V(-.62,.70,.34);s.sprays=[]
    view(s,t);NEAR[:]=s.eye
    import stage
    perform(s,t);stage.build(s,t);s.gilt=max(s.gilt,.55*S(3.,3.4,t)*S(23.4,18.,t))
    for j in range(5):
        if 0<t-HITS[j]<1.9:s.ring(SPOT[j,0],SPOT[j,1],t-HITS[j],1.)
    s.sprays=[(V(SPOT[j,0],0,SPOT[j,1]),(.26,.30,.27,.34,.50)[j],(1.8,1.95,1.85,2.1,2.5)[j],t-HITS[j],j+1.) for j in range(5) if 0<t-HITS[j]<2.]
    for x in NOTES[:,0]:
        if 0<t-x<1.3 and s.nr<6:s.ring(0.,.1,t-x,.30)
    s.mood=(.25,.70,2.40,.30+.50*float(S(9.,20.,t)));s.murk=(0.,1.,0.);return s
_GLYPH=np.load(__file__.rsplit('overture.py',1)[0]+'glyph.npz')['p']         # x, y inside the six characters, with their index
def title(t):
    """The petals which fell during the prelude drift together and spell the name of the song on black water."""
    import flood
    u=t-23.856;s=verse_base(t);n=len(_GLYPH);(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7900);gx,gy,k=_GLYPH.T
    W0=9.0;tx=(gx-.5)*W0;tz=gy*W0*1.16;r0=.6+4.4*np.sqrt(a);th=tau*b;x0=.55*tx+r0*np.cos(th)*.75;z0=r0*np.sin(th)*.62
    q=S(0.,1.,(u+.45-.09*k-.30*c)/(1.05+.25*d));arc=np.sin(pi*q);x=mix(x0,tx,q)+arc*.35*np.sin(tau*e);z=mix(z0,tz,q)+arc*.35*np.cos(tau*e)
    front=-7.+15.5*max(0.,u-1.95);blow=np.maximum(0.,(front-tx)/15.5-.02*c);wake=1-np.exp(-3.*blow);x=x+wake*(1.5+.8*a)+blow*.6*X;z=z+wake*(np.where(tz>-.05,1.,-1.)*(.35+1.1*d))+.35*np.sin(6.*blow+tau*b)*wake
    bob=.010*np.sin(1.7*t+2.2*x)+.05*arc+.30*wake*c
    # a silver ripple runs out from the middle; where it passes the red goes out of the petals and moonlight stays in them
    ring=np.hypot(x,1.3*z);pass_=(5.6*max(0.,u-.30)**1.15-ring)/.62;hue=np.where(pass_+.5*(h-.5)<0,1.,np.where((pass_+.5*(h-.5)<1.)|(e>.955),7.,2.))
    br=np.where(hue==1,1.2,np.where(hue==7,1.9,1.55+.30*np.sin(3.1*x+1.1*t)))*(1.+1.2*np.exp(-((pass_-.35)/.45)**2))
    R_=flood.rows(np.stack([x,.030+.010*g+bob,z],1),hue,.021*(.8+.4*h),7901,br,(tau*f,1.45+.10*Y,tau*e))
    flood.cloud(s,R_,kids=13,size=.0205,spread=1.0,thick=.45,flutter=.004,lie=.62,full=.015,near=1.,volume=.35)
    if u>1.7:                                            # a blue current passes over it and takes it along: he left
        m=2300;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(m,7920);xs=front+.6-5.2*a**1.3;R0=(.10+.62*a)*np.sqrt(b);th=tau*c+2.2*xs-3.*t
        P=np.stack([xs+.1*X,.16+np.abs(R0*np.sin(th))*.8,.10*np.sin(.9*xs)+R0*np.cos(th)*1.25],1)
        flood.cloud(s,flood.rows(P,0,.055*(.6+.8*d)*S(0.,.12,a)*S(1.,.75,a),7921,1.05),kids=16,size=.026,spread=1.6,thick=1.4,flutter=.015,lie=.25,full=.03,near=1.,volume=.5)
    for q_ in (.30,.42):s.ring(0.,0.,u-q_,.9)
    glide(s,t,23.856,26.783,((0.,8.3,5.6),(0.,7.9,5.3),(0.,7.6,5.1)),((0.,0.,.22),(0.,0.,.20)),(46.,46.),(0.,0.),.001);s.mood=(.25,.70,2.40,.8);s.murk=(0.,1.,0.);return s
def verse_base(t):
    s=prologue.air_only(t);s.galaxy=.55;s.dust=0.;s.gilt=.05;s.eclipse=0.;s.city=0.;s.horizon=(.003,.006,.014);s.sky=(.001,.003,.008);s.key=(1.,.84,.76);s.light=V(-.60,.62,-.50);s.chill=1.;s.velvet=.5;return s
def scene(t):return play(t) if t<23.856 else title(t)
