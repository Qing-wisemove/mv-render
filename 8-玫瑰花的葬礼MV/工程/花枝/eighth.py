"""Version eight: what holds the branch, what the hands turn into, where petals and lights come from."""
from wind import *
from functools import lru_cache
import acting,butterfly,cane,flora,hands
from flora import unit
@lru_cache(None)
def cues():
    """Moments only: when a string is plucked and which circle it belongs to; when a petal may be laid; when a bell sounds."""
    import pathlib;z=np.load(pathlib.Path(__file__).with_name('cues.npz'));return {k:z[k] for k in z.files}
RF=np.array([.0205,.0228,.0184,.0157,.0118]);RT=np.array([.0270,.0232,.0196,.0130]);FAT=np.array([.98,1.03,1.,.87])
# ------------------------------------------------------------------------------------------ a hand which really closes round the branch
GRIP=dict(y=.0487,z=-.1233,tilt=-.0255,yaw=.137,flex=np.array([[.656,1.181,.827],[.654,1.399,.922],[.591,1.216,.895],[.575,.668,.438]]),thumb=np.array([[-.080,-.060,-.046],[-.0472,-.0158,-.1094],[-.0170,.0296,-.1534]]))
def wrap(Q,A,n,scale=1.,close=1.,arm=None,key=2000,bright=1.55):
    """Q on the axis of the branch, A along it towards the calyx, n roughly the back of the hand. The fingers go round it and the thumb closes from the other side."""
    g=GRIP;l=unit(V(cos(g['yaw'])*cos(g['tilt']),sin(g['yaw']),sin(g['tilt'])))[0];b=V(0.,0.,1.);b=unit(b-l*(b@l))[0];L=np.stack([l,b,np.cross(l,b)],1)
    a=-unit(np.asarray(A,float))[0];n=np.asarray(n,float);n=unit(n-a*(n@a))[0];M=np.stack([a,n,np.cross(a,n)],1)@L.T;U,F,B=M.T;o=1-float(close)
    flex=g['flex']*np.array([1-.55*o,1-.62*o,1-.50*o]);th=g['thumb']+np.array([[0,0,0],[-.012,-.004,.020],[-.030,-.030,.040]])*o;O=np.asarray(Q,float)-scale*(M@V(0.,g['y'],g['z']))
    return acting.take(hands.hand,O,U,F,B,scale,[tuple(q) for q in flex],th,spread=.25,key=key,bright=bright,arm=arm)
# ------------------------------------------------------------------------------------------ places on the skin which can be followed from frame to frame
@lru_cache(None)
def places(n,key,arm=.22):
    """Finger (or arm), distance along it, angle round it: fixed for good."""
    (a,b,c,d,e,f,*_),_r=seeds(n,key);q=(np.arange(n)*.61803%1.*5).astype(int)%5;forearm=e<arm;x=np.where(q==4,a*2.999,np.where(c<.45,a*1.35,1+a*2.999));return np.where(forearm,5,q),x,(d-.5)*pi*1.45,f
def skin(h,q,x,th):
    U,F,B=h['M'].T;n=len(q);P=np.empty((n,3));N=np.empty((n,3));sc=h['scale']
    for k in range(6):
        m=q==k
        if not m.any():continue
        if k==5:                                                             # the forearm, from the wrist back
            A=h['A'];s1=unit(U-A*(A@U))[0];s2=np.cross(s1,A);s2=s2*np.sign(s2@B+1e-9);v=(x[m]%1.);nn=s1*np.sin(th[m]*1.6)[:,None]+s2*np.cos(th[m]*1.6)[:,None];P[m]=h['W']+A*(sc*(.02+.30*v))[:,None]+nn*(sc*.034);N[m]=nn;continue
        C=np.asarray(h['J'][k] if k<4 else h['T'],float);R=(RF*FAT[k] if k<4 else RT)*sc;i=np.minimum(x[m].astype(int),len(C)-2);f=x[m]-i;T=unit(C[i+1]-C[i]);S1=unit(U-T*(T@U)[:,None]);D=np.cross(S1,T);D=D*np.sign(D@B+1e-9)[:,None];nn=D*np.cos(th[m])[:,None]+S1*np.sin(th[m])[:,None];P[m]=C[i]*(1-f)[:,None]+C[i+1]*f[:,None]+nn*(R[i]*(1-f)+R[i+1]*f)[:,None];N[m]=nn
    return P,N,(P-h['W'])@F/(.50*sc)
class Going:
    """A hand which becomes butterflies. First the wings open on the skin, from the finger ends on; only when they have left is the skin under them gone."""
    def __init__(s,pose,t0,rate=.285,n=300,key=7950):
        s.pose,s.t0,s.rate,s.n,s.key=pose,t0,rate,n,key;s.q,s.x,s.th,s.a=places(n,key);L=skin(pose(t0),s.q,s.x,s.th)[2];s.L=np.clip(L,-.75,1.05);s.ts=t0+.95+(1.05-s.L)/rate+.30*s.a;B=cues()['bell'];i=np.searchsorted(B,s.ts);ok=i<len(B);s.ts=np.where(ok,B[np.minimum(i,len(B)-1)]+.17*seeds(n,key+3)[0][5],s.ts)
        k=np.argsort(s.ts);P=np.empty((n,3));N=np.empty((n,3))
        for c in np.array_split(k,min(n,120)):                                # the hand moves on while they leave: each one from where its finger is just then
            z0,z1=s.ts[c[0]],s.ts[c[-1]]+1e-6;u=((s.ts[c]-z0)/(z1-z0))[:,None];p0,n0,_=skin(pose(z0),s.q[c],s.x[c],s.th[c]);p1,n1,_=skin(pose(z1),s.q[c],s.x[c],s.th[c]);P[c]=p0+(p1-p0)*u;N[c]=unit(n0+(n1-n0)*u)
        s.P,s.N=P,N
    def gone(s,t):
        """The front of what is still there, for palm.py: behind the wings, never before them."""
        f=1.05-(t-s.t0-.95-.74)*s.rate+.20;return float(np.clip((.90-f)/1.55,0.,1.4))
    def draw(s,shot,t,sun,h=None,bright=1.7):
        w=t-s.ts;m=(w>-1.15)&(w<17.)
        if not m.any():return
        (a,b,c,d,e,f,*_),(X,Y_,Z_,_)=seeds(s.n,s.key+1);P,N=s.P.copy(),s.N.copy();on=w<0
        if h is not None and on.any():p,q,_=skin(h,s.q,s.x,s.th);P[on],N[on]=p[on],q[on]
        z=np.maximum(0.,w);far=1-np.exp(-.45*z);Q=P+N*(.012+.10*np.minimum(1.,z*1.3))[:,None]+np.stack([(.10+.40*b)*z*sun[0]+.62*X*far+.13*np.sin(1.3*z+tau*c)*far,(.34+.42*d)*z+.045*z*z+.12*np.sin(2.1*z+tau*e)*far+.16*Y_*far,(.30+.50*f)*z*sun[2]-.03*z*z+.55*Z_*far],1)
        side=unit(np.cross(N,np.stack([X,Y_+.3,Z_],1)));go=S(0.,.8,z);Fd=mix(side,np.stack([.45*sun[0]+.5*np.cos(1.2*z+tau*c),.45+.35*np.cos(1.9*z+tau*e),-.8+0*z],1),go[:,None]);wake=S(-1.15,-.25,w);sit=.18+1.15*(.5+.5*np.cos(2.6*(w+1.15)+tau*.15*b));fly=.10+1.22*(.5+.5*np.sin((8.+3*b)*t+tau*a))
        butterfly.flock(shot,Q[m],Fd[m],((.040+.030*d)*wake)[m],s.key+2,bright=bright,open_=mix(sit,fly,go)[m])

# ------------------------------------------------------------------------------------------ two hands which carry a flower
def lotus(t,C,e,dx,dy):
    """Heels of the hands together, fingers opening upwards under the flower like its calyx. e: how steeply they rise, in degrees; dx, dy: apart, and up."""
    out=[];c=float(np.clip((e-24.)/40.,0,1));e=np.radians(e)
    for g in (-1,1):
        F=V(g*cos(e),sin(e),-.22);B=V(g*sin(e),-cos(e),.14);O=np.asarray(C,float)+V(g*(.17+dx),-.04+dy,.030)
        q=[(mix(.10,.30,c)-.02*i+.008*sin(1.7*t+i+g),mix(.16,.40,c)+.03*i,mix(.12,.28,c)) for i in range(4)]
        out.append(acting.pose(O,F,B,1.0,q,[(-.080,-.062,-.040),(-.118,.000,-.058),(-.126,.060,-.078)],right=g>0,spread=mix(1.05,.70,c),key=2000 if g<0 else 2100,arm=V(g*.42,-.86,.36)))
    return out
def bones_(h,n=6):
    """Points inside the hand with the thickness of the flesh there."""
    sc=h['scale'];P=[];R=[];u=np.linspace(0,1,n)
    for k in range(5):
        C=np.asarray(h['J'][k] if k<4 else h['T'],float);r=(RF*FAT[k] if k<4 else RT)*sc
        for j in range(len(C)-1):P.append(C[j]+(C[j+1]-C[j])*u[:,None]);R.append(r[j]*(1-u)+r[j+1]*u)
    P.append(h['W']+h['A']*(sc*np.linspace(0,.28,8))[:,None]);R.append(np.full(8,.040*sc));return np.concatenate(P),np.concatenate(R)
@lru_cache(None)
def _hold():
    import pathlib;z=np.load(pathlib.Path(__file__).with_name('hold.npz'));return z['t'],z['e'],z['dx'],z['dy']
def held(t):T,*q=_hold();return tuple(float(np.interp(t,T,x)) for x in q)
# ------------------------------------------------------------------------------------------ 61 - 73.6   fireflies, and the butterflies who bring them
NF=132
@lru_cache(None)
def meeting():
    """Which butterfly takes which light, when, and where on the flower it puts it down."""
    (a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(NF,8810);n=np.arange(NF);take=66.0+4.2*((n*.61803)%1.)**.85+.3*a;down=take+1.45+.45*b;ix=np.clip((40*(.56+.425*((n*.7548)%1.)**.60)).astype(int),0,39);sd=-.86+1.72*((n*.5698)%1.)
    home=np.stack([-.95+(1.5+2.3*c)*np.sign(X),.55+2.0*d,.9-3.6*e],1);return take,down,ix,sd,home
def lights(t):
    """Where the fireflies are while nobody carries them, and how bright: each has its own slow blinking."""
    (a,b,c,d,e,f,*_),_r=seeds(NF,8811);H=meeting()[4];P=H+np.stack([.34*np.sin(.55*t+tau*a)+.10*np.sin(1.7*t+tau*b),.20*np.sin(.7*t+tau*c)+.06*np.sin(2.1*t+tau*d),.30*np.cos(.5*t+tau*e)],1);return P,.12+.88*S(.10,.80,.5+.5*np.sin(1.9*t*(.7+.5*f)+tau*b))
def rim(d):return .5+.5*(1-np.abs(d)**2.9)**(1/2.9)
def carried(s,t,G,burst,E):
    """Blue butterflies pick the fireflies out of the air and set them down on the edge of the petals. Returns the time at which every light arrived."""
    import funeral as fu
    take,down,ix,sd,_h=meeting();(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(NF,8812);L,bl=lights(t);Lk=lights_at_take();Q,QN,QT=fu.on_rose(G,ix,sd,rim(sd)-.004);up=QN*np.sign((QN*(E-Q)).sum(1)+1e-6)[:,None]
    z=np.maximum(0.,burst-.12*e);away=np.stack([1.3*X*z+(.8*sd)*z,.9*z+.8*np.abs(Y)*z,1.8*z+Z*z],1)
    # the light: free, then carried, then a small lamp on the hem
    k=np.clip((t-take)/(down-take),0,1);u=k*k*(3-2*k);seat=Q+up*.014;mid=.5*(Lk+seat)+np.stack([.30*X,.42+.25*b,.25*np.abs(Z)],1);way=lambda u:((1-u)**2)[:,None]*Lk+(2*u*(1-u))[:,None]*mid+(u*u)[:,None]*seat;P=np.where((t<take)[:,None],L,np.where((t>=down)[:,None],seat,way(u)))+away
    glow=np.where(t<take,bl,mix(bl,1.,S(0.,.3,t-take)));near=np.linalg.norm(P-np.asarray(s.eye,float),axis=1);on=S(.35,.9,near);laid=t>=down;lay=S(0.,.9,t-down)
    g=s.petals(P,8,(.0085+.004*d)*(1-.30*lay)*(1+.10*near)*glow**.4*on*S(.9,.4,z),8813,rpy=(np.arctan2(s.eye[0]-P[:,0],s.eye[2]-P[:,2]),0*a,tau*a),bright=(2.2+2.6*glow)*(1-.45*lay),spread=.1,metal=.1,close=True)
    s.fog.append(np.column_stack([P,(.050+.022*d)*(1-.35*lay)*(1+.12*near),2.+0*a,np.clip(.58*glow*(1-.72*lay),0,1)*on*S(.8,.3,z)]))
    # who carries it: from outside the picture to the light, with the light to the flower, a short rest, and round
    arrive=take-2.6-.8*c;w=np.clip((t-arrive)/(take-arrive),0,1);w=w*w*(3-2*w);side=np.where(Lk[:,0]<-.45,-1.,1.);S0=np.stack([-.45+side*(5.5+1.5*d),.8+2.2*e,1.8+2.2*f],1);mid0=.5*(S0+Lk)+np.stack([.3*X,.5*Y,.6*Z],1);w0=((1-w)**2)[:,None]*S0+(2*w*(1-w))[:,None]*mid0+(w*w)[:,None]*Lk
    rest=down+.35+.9*f;o=np.maximum(0.,t-rest);ph=np.arctan2(seat[:,2]-G[0,2],seat[:,0]-G[0,0])+(.55+.35*c)*o*side;ro=.78+.62*d;orb=np.stack([G[0,0]+ro*np.cos(ph),G[0,1]+.18+.62*b+.10*np.sin(1.8*t+tau*e),G[0,2]+.8*ro*np.sin(ph)],1);lift=S(0.,1.6,o)
    over=V(0,1,0)*.030;B=np.where((t<take)[:,None],w0,np.where((t<down)[:,None],way(u),mix(seat,orb,lift[:,None])))+over*(1-S(-.25,.0,t-down))[:,None]+up*(.022*S(-.25,0.,t-down))[:,None]+away*1.4
    v=1e-3;head=lambda q:np.where((q<take)[:,None],Lk-S0+.6*np.stack([np.sin(1.4*q+tau*a),.5*np.cos(1.7*q+tau*b),0*a],1),np.where((q<down)[:,None],way(np.minimum(1.,u+.05))-way(np.maximum(0.,u-.05)),np.where((lift<.02)[:,None],QT,np.stack([-np.sin(ph)*side,.2*np.cos(1.8*t+tau*e),np.cos(ph)*side],1))))
    sit=S(-.1,.25,t-down)*S(.12,0.,o);fly=.10+1.22*(.5+.5*np.sin((8.+3*b)*t+tau*a));op=mix(fly,1.02+.22*np.sin(1.6*t+tau*c),sit)
    butterfly.flock(s,B,unit(head(t)+1e-6),(.030+.016*e)*S(0.,.3,t-arrive)*S(.55,1.3,np.linalg.norm(B-np.asarray(s.eye,float),axis=1)),8815,bright=1.7+.6*glow*(t>take),open_=op)
@lru_cache(None)
def lights_at_take():
    take=meeting()[0];return np.stack([lights(x)[0][i] for i,x in enumerate(take)])
@lru_cache(None)
def hem(m,N_):
    """The small flowers of the hem: petal, place on its edge, and the moment they open, which runs outwards from every light put down there."""
    _,down,ix,sd,_h=meeting();(a,b,c,d,e,f,*_),_r=seeds(m,7740);j=np.minimum(N_-1,(N_*(.38+.62*a**.7)).astype(int));q=-.97+1.94*((np.arange(m)*.61803+.02*b)%1.);far=np.abs(q[:,None]-sd[None])*.9+.16*np.abs(j[:,None]-ix[None])+.5*(np.abs(j[:,None]-ix[None])>2);return j,q,(down[None]+far/.62+.10*c[:,None]).min(1)

# ------------------------------------------------------------------------------------------ 83 - 97   every butterfly takes a spark from the flame and draws with it: a rose of light over the lake, and the same rose in the lake
LINES=((.27,3,.30,.46,.20,.24),(.47,5,.30,.38,.17,-.17),(.71,5,.29,.31,.14,.13),(.99,8,.27,.24,.12,-.10),(1.32,8,.26,.18,.10,.08),(1.70,13,.22,.13,.07,-.06))     # radius, petals, depth of the notches, height, how far the tips rise, turning
HOP=(83.10,84.45,85.80,87.15,88.50,89.85)
def string_(k,t):
    """How far the string of circle k swings just now, and how brightly it sounds."""
    q=cues();x=t-q['pluck'][q['ring']==k];x=x[(x>=0)&(x<2.2)]
    return (0.,0.) if not len(x) else (float(np.sum(np.exp(-2.7*x)*np.sin(tau*6.3*x)*np.minimum(1.,x*30.))),float(np.sum(np.exp(-3.4*x)*np.minimum(1.,x*30.))))
def loop_(k,u,t,bar):
    """Line k is the outline of one circle of petals, each leaning a little over the next, as in a rose."""
    R,m,A,y,up,w=LINES[k];br=1+.045*bar*(1 if k%2 else -1);th=tau*np.asarray(u,float);x=m*th;f=np.sqrt(np.cos(.5*x)**2+.012);r=R*br*(1-A+A*f**.8);a=th+.42*np.sin(x)/m+w*(t-84.)+.9*k;vb=string_(k,t)[0]*np.sin((2*m+1)*th+.7*k);r=r+(.020+.016*R)*vb
    return np.stack([r*np.cos(a),y+up*(f-.5)+.012*np.sin(2*a+1.3*t)+(.030+.014*R)*vb,r*np.sin(a)],-1)
@lru_cache(None)
def pond_():
    n=3000;(a,b,*_),_r=seeds(n,8970);r=2.35*np.sqrt(a);th=tau*b;return np.stack([r*np.cos(th),0*a,r*np.sin(th)],1),r,th
def rose_of_light(s,t,c,flame,out):
    """Twenty-odd butterflies on five lines. The line stays in the air where they have flown; when a circle is closed it goes on glowing, and it breathes with the bars."""
    import funeral as fu
    import tones
    bar=.5-.5*np.cos(tau*(t-fu.DRUM0)/2.927);C=np.asarray(c,float)*(1,0,1);E=np.asarray(s.eye,float);P=[];F=[];Z=[];G=[];fade=float(1-S(94.6,96.3,t));dawn=float(1-.25*S(91.,95.,t));W,wr,wa=pond_();wet=0*wr
    for k in range(len(LINES)):
        R,m,A,y,w=LINES[k][:5];n=m if m>3 else 5;x=t-HOP[k]
        if x<-3.6:continue
        x-=.75;lap=max(0.,x)/(2.75*n);i=np.arange(n);head=(i/n+lap)%1.;grown=float(min(1.,max(0.,x)/2.75))            # one butterfly for every petal: it draws the outline of one, and where it stops the next has begun
        if x>0:
            old=(.50+.42*bar*(1 if k%2 else .55)+.9*np.exp(-max(0.,x-2.75)/.5)*(grown>=1))*fade*dawn;ring_=min(1.5,string_(k,t)[1]);fl_=(1.+.55*np.exp(-R/.6)*flame)*(.72+1.35*ring_)
            for j in i:
                v=np.linspace(0,1,46);p=C+loop_(k,head[j]-(1-v)*grown/n*1.01,t,bar);near=float(S(.25,.8,np.linalg.norm(p-E,axis=1).min()))
                s.trails.append((p,2 if k<4 else 1,.0062+.0014*k,old*fl_*near*(1. if k<4 else 1.25)));q=p[-12:];s.trails.append((q,2,.011+.0015*k,1.5*fade*near))
                g_=p[::5];l=np.linalg.norm(g_-E,axis=1);s.fog.append(np.column_stack([g_,.058+.016*k+0*l,2.+0*l,(.11+.07*bar+.24*ring_)*fade*dawn*float(S(.05,.7,x))*S(.4,1.1,l)*np.linspace(.6,1.,len(g_))]))
            f=np.sqrt(np.cos(.5*m*(wa-LINES[k][5]*(t-84.)-.9*k))**2+.012);rk=R*(1-A+A*f**.8);wet+=np.exp(-((wr-rk)/.085)**2)*grown*(.6+.4*bar+1.1*ring_)
    if wet.max()>.02:tones.glitter(s,t,W+C,1.15*np.minimum(wet,1.4)*fade*dawn,8971,size=.026)
    for k in range(len(LINES)):
        R,m,A,y,w=LINES[k][:5];n=m if m>3 else 5;x=t-HOP[k]
        if x<-3.6:continue
        lap=max(0.,x-.75)/(2.75*n);i=np.arange(n);head=(i/n+lap)%1.
        # those who draw: they come out of the dark to the flame, take fire there, and run out on their line
        (a,b,d,e,f,g,*_),(X,Y,Z_,_)=seeds(n,8900+k);u=head;tgt=C+loop_(k,u,t,bar);t2=C+loop_(k,u+.004,t+.02,bar);dirn=t2-tgt;side=C+np.stack([(4.5+2.*a)*np.where(i%2,1.,-1.),.9+1.6*b,.5+2.4*Z_*.5],1)
        come=S(-3.6-.0*a,-.35,x-.25*a);rise=S(-.25,.9,x);fl=np.asarray(c,float)+np.stack([.05*X,.10+.05*Y,.05*Z_],1);mid=.5*(side+fl)+np.stack([.5*X,.35+.4*b,.4*Z_],1);p=((1-come)**2)[:,None]*side+(2*come*(1-come))[:,None]*mid+(come**2)[:,None]*fl;p=mix(p,tgt,float(rise));fd=np.where((x>.3),unit(dirn),unit(fl-side+.3*np.stack([np.sin(3*t+tau*a),np.cos(2*t+tau*b),0*a],1)))
        if out>0:o=out;p=p+np.stack([X*.5*o,(.6+.5*b)*o+.35*o*o,(.5*Z_-1.1)*o],1);fd=unit(fd*(1-min(1.,o))+np.array([0.,.8,-1.])*min(1.,o))
        P.append(p);F.append(fd);Z.append((.036+.012*d+.006*k)*S(0.,.4,come));G.append(np.full(n,float(S(-.4,.1,x))*fade)*(flame>.0))
    # and the many who only dance: loosely, further out and higher
    n=120;(a,b,d,e,f,g,*_),(X,Y,Z_,_)=seeds(n,8950);tin=81.4+7.*a;come=1-np.exp(-.7*np.maximum(0.,t-tin));th=tau*b+(.20+.16*d)*(t-84.)*np.where(e<.5,1.,-1.);r=1.15+1.6*d**.8+(1-come)*6.;yy=.75+1.15*f+.14*np.sin(1.3*t+tau*g)+(1-come)*1.3;p=C+np.stack([r*np.cos(th),yy,.85*r*np.sin(th)],1);sg=np.where(e<.5,1.,-1.);fd=np.stack([-np.sin(th)*sg,.3*np.cos(1.3*t+tau*g),np.cos(th)*sg],1)-(1-come)[:,None]*np.stack([np.cos(th),0*a,np.sin(th)],1)
    if out>0:p=p+np.stack([X*.5*out,(.5+.5*d)*out+.35*out*out,(.4*Z_-1.2)*out],1)
    P.append(p);F.append(fd);Z.append((.046+.024*g)*S(0.,.3,t-tin)*S(1.1,2.5,np.linalg.norm(p-E,axis=1)));G.append(0*a+.10);P,F,Z,G=map(np.concatenate,(P,F,Z,G));dl=np.linalg.norm(P-E,axis=1);butterfly.flock(s,P,F,Z*S(.35,.95,dl),8960,bright=1.25+.9*G+.9*flame*np.exp(-np.linalg.norm(P-np.asarray(c),axis=1)/.9))
    m=G>.15
    if m.any():s.fog.append(np.column_stack([P[m],.045+0*G[m],2.+0*G[m],.42*G[m]*S(.4,1.,dl[m])]))

# ------------------------------------------------------------------------------------------ 154.74 - 161.3   one drop puts out the last lamp; where its ring runs over the lake the stars come on, and the last spark goes up to them
ASTAR=V(15.,21.,-6.);UP0,UP1=154.86,161.30
def ring_r(t,t0):
    x=max(0.,t-t0);return .10+.95*x+.62*x**2.15
def spark_at(t):
    u=np.clip((np.asarray(t,float)-UP0)/(UP1-UP0),0,1);e=u**1.25*(1.6-.6*u);sw=np.sin(pi*u);return np.stack([-.084+(ASTAR[0]+.084)*u**2.4+.10*np.sin(5.2*(t-UP0))*np.exp(-2.*u)*np.minimum(1.,6*u),.20+(ASTAR[1]-.20)*u**2.6+.28*np.minimum(1.,5*u)*(1-u),-2.563+(ASTAR[2]+2.563)*u**2.2+.05*np.sin(4.1*(t-UP0))*np.exp(-3.*u)],-1)
@lru_cache(None)
def heaven_():
    """The same stars as funeral.firmament."""
    n=4200;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,8040);az=-2.0+4.0*a;el=.035+1.10*b**1.25;D=np.stack([np.sin(az)*np.cos(el),np.sin(el),-np.cos(az)*np.cos(el)],1)
    river=c<.60;u=-1.35+2.7*a;ax_=unit(V(.52,.50,-.69))[0];q1=unit(V(-.62,.16,-.77))[0];side=unit(np.cross(q1,ax_))[0];R=np.cos(u)[:,None]*unit(q1+ax_)[0]+np.sin(u)[:,None]*unit(ax_-q1)[0]+side*(.085*X*(1+.5*np.sin(3*u)))[:,None];return np.where(river[:,None],unit(R),D),np.where(river,.10+.13*e**4,.12+.24*e**8),(a,b,c,d,e,f)
def stars(s,t,t0,C,k=1.):
    """In the water they are lit by the ring which runs over it; in the sky by the spark which passes them. A star which is on in both is one star and its reflection."""
    D,mag,(a,b,c,d,e,f)=heaven_();up=D[:,1]>.03;E=np.asarray(s.eye,float);hit=E[[0,2]]+D[:,[0,2]]*(E[1]/np.maximum(D[:,1],.02))[:,None];far=np.hypot(hit[:,0]-C[0],hit[:,1]-C[2]);R=ring_r(t,t0);w=S(.10*R+.12,-.25*R-.12,far-R)*(R>.12);flare=np.exp(-((far-R)/(.10+.16*R))**2)*(t<t0+6.)
    dr=unit(spark_at(min(t,UP1))-E)[0];ang=np.arccos(np.clip(D@dr,-1,1));g=ASTAR-np.array([6.6,1.1,29.5]);ang=np.arccos(np.clip(D@unit(g)[0],-1,1));y=S(0.,.9,t-(157.0+1.55*ang+.5*a));tw=.72+.28*np.sin((1.6+3.2*d)*t+tau*f)
    P=E*(1,0,1)+D*76.;face=np.arctan2(-D[:,0],-D[:,2]);el=-np.arcsin(np.clip(D[:,1],-1,1));hue=np.where(f<.80,2.,np.where(f<.92,8.,0.));sz=mag*tw*k*up*S(.03,.12,D[:,1]);br=(1.9+2.6*e**6)*tw
    s.petals(P,hue,sz*y*(1+.7*np.exp(-np.maximum(0.,t-(157.0+1.55*ang+.5*a))/.5)*(y<1)),8041,rpy=(face,el,tau*f),bright=br,spread=.04,metal=.05,close=True)
    q=Shot(t);q.petals(P,hue,sz*np.clip(w-y,0,1)*(1.75+1.5*flare),8041,rpy=(face,el,tau*f),bright=br*(1.7+1.6*flare),spread=.04,metal=.05,close=True);s.under=(getattr(s,'under',None) or [])+q.groups[0]
def wave(s,t,t0,C):
    """The ring itself: one thin line of light, and the water glittering where it passes."""
    import tones
    x=t-t0;R=ring_r(t,t0)
    if not 0<x<5.2:return
    A=np.linspace(0,tau,150);E=np.asarray(s.eye,float)
    for j,(l,q) in enumerate(((0.,1.),(.17,.5),(.36,.28))):
        r=ring_r(t-l,t0)
        if x>l+.03:
            r_=r*(1+.006*np.sin(7*A+2*t)+.004*np.sin(13*A-3*t));p=np.stack([C[0]+r_*np.cos(A),0*A+.012,C[2]+r_*np.sin(A)],1)
            for z in range(5):
                m=slice(z*30,min(150,z*30+31));dl=np.linalg.norm(p[m]-E,axis=1).min();s.trails.append((p[m],2,.0050+.0060*min(R,14.),1.7*q*float(np.exp(-.22*x))*(.55+.45*sin(z*1.9+t))*float(S(.3,1.,dl))))
    n=3000;(a,b,c,*_),(X,*_r)=seeds(n,8990);th=tau*b;r=R*(1-.30*a**1.6)+.05*X;tones.glitter(s,t,np.stack([C[0]+r*np.cos(th),0*r,C[2]+r*np.sin(th)],1),1.9*np.exp(-2.6*a)*np.exp(-.16*x)*S(0.,.35,x),8991,size=.026,hue=2)
def spark(s,t,fall):
    """What is left of the flame. It becomes the brightest star, and waits there."""
    if t<UP0 or t>fall:return
    P=spark_at(t);l=float(np.linalg.norm(P-np.asarray(s.eye,float)));k=float(S(0.,.12,t-UP0));tw=1+.16*sin(9.*t)*sin(3.7*t);r=.012*l**.92+.012
    s.fog.append(np.array([[*P,r*2.6*tw,2.,.95*k],[*P,r*8.,2.,.30*k*tw]]));v=np.linspace(0,1,26);q=np.array([spark_at(max(UP0,t-.62*(1-x))) for x in v]);ln=np.linalg.norm(q[-1]-q[0])
    if ln>.03:s.trails.append((q,2,.0035*l**.8+.002,1.15*k*float(S(UP1,UP1-.8,t))))
    n=46;(a,b,c,d,*_),(X,Y,Z,_)=seeds(n,8995);age=1.5*a;w=t-age;q=np.array([spark_at(max(UP0,x)) for x in w])+np.stack([X,Y-.6*age,Z],1)*(.02+.05*age*l**.5)[:,None];s.petals(q,8,.0045*l**.75*(1-a)*(w>UP0),8996,spin=4.,bright=4.,spread=.1,close=True)

# ------------------------------------------------------------------------------------------ 189.8 - 213   the great rose is carried in: every petal by its own butterflies
def axes_(g):
    """The rotation of every row: columns x, y (towards the lip), normal."""
    th,ph,ro=g[:,4].astype(float),g[:,5].astype(float),g[:,6].astype(float);a=np.stack([np.cos(th),0*th,-np.sin(th)],1);b=np.stack([-np.sin(ph)*np.sin(th),np.cos(ph),-np.sin(ph)*np.cos(th)],1);c,s_=np.cos(ro)[:,None],np.sin(ro)[:,None];return np.stack([a*c+b*s_,b*c-a*s_,np.cross(a,b)],2)
def turned(M0,M1,k):
    """From M1 (k=1) back towards M0 (k=0), each by its shortest way."""
    R=M0@M1.transpose(0,2,1);tr=np.clip((np.trace(R,axis1=1,axis2=2)-1)/2,-1,1);an=np.arccos(tr);v=np.stack([R[:,2,1]-R[:,1,2],R[:,0,2]-R[:,2,0],R[:,1,0]-R[:,0,1]],1);v=v/np.maximum(1e-6,np.linalg.norm(v,axis=1))[:,None];w=an*(1-k);K=np.zeros((len(M0),3,3));K[:,0,1],K[:,0,2],K[:,1,0],K[:,1,2],K[:,2,0],K[:,2,1]=-v[:,2],v[:,1],v[:,2],-v[:,0],-v[:,1],v[:,0]
    return (np.eye(3)+np.sin(w)[:,None,None]*K+(1-np.cos(w))[:,None,None]*(K@K))@M1
LAY0,LAY1=194.0,204.4;BUD=12;BUD_AT=192.9
@lru_cache(None)
def crews():
    """For each of the 40 petals: when it is laid, how long it is under way, from where; and for each butterfly: which petal, and where on its edge it holds it."""
    import funeral as fu
    n=40;q=np.arange(n)/(n-1.);z=np.clip((np.arange(n)-BUD)/(n-1.-BUD),0,1);(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,9000);ta=LAY0+(LAY1-LAY0)*z**.90;beat=.36588;ta=190.70+np.round((ta-190.70)/beat)*beat;C_=cues()['lay'];near=C_[np.argmin(np.abs(C_[None]-ta[:,None]),1)];ta=np.where(np.abs(near-ta)<.20,near,ta);fl=4.3+1.1*q+.5*a;side=np.where(np.arange(n)%2==0,-1.,1.);bud=np.arange(n)<BUD;ta[bud]=BUD_AT;fl[bud]=4.9;side[bud]=1.
    src=[]
    for i in range(n):                                                       # outside the picture, on one side of it, as the picture is when they set out
        k=acting.rail(ta[i]-fl[i],fu.SWAY);E,A=k[:3],k[3:6];w=unit(A-E)[0];r=unit(np.cross(w,V(0,1,0)))[0];l=3.4 if bud[i] else 2.6+3.2*d[i];half=np.tan(np.radians(k[6]/2))*16/9.;P=E+w*l+r*side[i]*(l*half*1.16+1.15);P[1]=1.5 if bud[i] else .35+2.3*c[i];src.append(P)
    src=np.array(src);cnt=np.where(bud,1,np.round(mix(2.,13.,q**1.1)).astype(int));own=np.repeat(np.arange(n),cnt);pos=np.concatenate([(np.arange(k)+.5)/k*2-1 for k in cnt])*.90;return ta,fl,side,src,own,pos,(a,b,c,d,e,f)
def assembled(t,g,C,ax):
    """The rows of the flower at time t: petals which are laid stand where they belong, the others are on their way."""
    import funeral as fu
    ta,fl,side,src,own,pos,(a,b,c,d,e,f)=crews();n=len(ta);G=g[:n].copy();u=np.clip((t-ta+fl)/fl,0,1);M=axes_(G);i=np.arange(n);mid_=fu.on_rose(g,i,0*a,0*a+.62)[0]-G[:,:3]        # the middle of each petal, seen from the heart
    rad=mid_-ax*(mid_@ax)[:,None];rad=unit(rad);bud=i<BUD;mid_=np.where(bud[:,None],mid_[:BUD].mean(0),mid_);rad=np.where(bud[:,None],V(.5,.75,.2),rad);q=i/(n-1.);k=S(0.,1.,u);h=1-k;seat=G[:,:3]+mid_
    wait=seat+rad*(.55+.75*q)[:,None]-ax*(.10+.34*q)[:,None]+V(0,.10,0)                       # it comes home from outside and from behind, under the edge of those which are there
    v=np.clip(u,0,1);v=v*v*(3-2*v)*.55+.45*v;p0=src;p1=mix(src,wait,.38)+np.stack([.8*side*(c-.3),1.15+.9*d,1.1*np.where(b<.6,1.,-.5)],1);p3=seat;p2=wait
    B=((1-v)**3)[:,None]*p0+(3*(1-v)**2*v)[:,None]*p1+(3*(1-v)*v*v)[:,None]*p2+(v**3)[:,None]*p3
    # on the way it hangs from its bearers like a sail: lip forward and up, belly to the wind, swinging a little
    dv=(3*(1-v)**2)[:,None]*(p1-p0)+(6*(1-v)*v)[:,None]*(p2-p1)+(3*v*v)[:,None]*(p3-p2);go=unit(dv*np.array([1.,.35,1.])+1e-6);sw=.26*np.sin(1.9*t+tau*e);N0=unit(np.stack([-.35*go[:,0],.75+.12*np.sin(1.3*t+tau*f),.55-.35*go[:,2]],1)+np.cross(go,V(0,1,0))*sw[:,None]);T0=unit(go*.55+V(0,.62,0));T0=unit(T0-N0*(T0*N0).sum(1)[:,None]);M0=np.stack([np.cross(T0,N0),T0,N0],2);w=S(.52,.985,v);R=turned(M0,M,w)
    b_=float(w[0]);y_,x_=-.95*(1-b_),.40*(1-b_)*np.sin(1.5*t);R0=np.array([[cos(y_),0,sin(y_)],[0,1,0],[-sin(y_),0,cos(y_)]])@np.array([[1,0,0],[0,cos(x_),-sin(x_)],[0,sin(x_),cos(x_)]]);R[bud]=R0@M[bud]      # the heart of the flower comes as one small bud
    off=np.einsum('nij,nj->ni',R@M.transpose(0,2,1),mid_);G[:,:3]=B-off;az,el,ro=flora.face(R[:,:,2],R[:,:,1]);fly=u<1
    G[fly,4],G[fly,5],G[fly,6]=az[fly],el[fly],ro[fly];G[:,3]*=1.*(u>0);x=t-ta;G[:,9]*=(1+.30*np.exp(-np.maximum(0.,x)/.5)*(x>0))*np.where(bud,mix(1.5,1.,w),mix(2.3,1.,w));return G,u,x
@lru_cache(None)
def _land(m):return 1.*(((np.arange(m)*.7548+.31)%1.)<.46)
def carry(s,t):
    """188-213.4. Blue butterflies fly in from both sides of the lake. Each company holds one red petal by its edge, brings it round, lowers it into its place and lets go. Nothing moves by itself."""
    import funeral as fu
    if t<187.0:return None
    g,wr,ax=fu.bough(min(t,219.));C=fu.heart(t);n=40;E=np.asarray(s.eye,float);G,u,x=assembled(t,g,C,np.asarray(ax,float));ta,fl,side,src,own,pos,(a0,b0,c0,d0,e0,f0)=crews();gone=S(.8,.0,t-(213.45+4.9*(1-wr)**.85));full=np.concatenate([G,g[n:]]) if len(g)>n else G
    if len(g)>n:full[n:,:3]=G[0,:3];full[n:,3]*=S(193.0,193.7,t);full[n:,4:7]=np.where(u[0]<1,G[0,4:7],full[n:,4:7])
    D_=np.linalg.norm(full[:,:3]-E,axis=1);full[:,3]*=.97*gone;full[:,9]*=1.05+.62*S(202.6,204.5,t);full[:,11]+=.21*(full[:,11]<.56);s.groups[0].append(full[full[:,3]>.004])
    m=len(own);(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(m,9010);on=np.clip(t-213.2-3.2*f-.8*c,0,None);uo=u[own];xo=x[own];sd=np.where(a<.5,-1.,1.)
    # on the edge of the petal
    H,HN,HT=fu.on_rose(np.concatenate([G,g[n:]]),own,pos,rim(pos)-.015);out_=unit(HT+.35*HN*np.sign((HN*(E-H)).sum(1)+1e-6)[:,None]);H=H+out_*.030
    th_=S(.02,.16,uo)*(1-.0*xo);nr=S(.60,.93,uo)[:,None];lift=unit(V(0,1.,0)*(1-nr)+(.42+1.1*nr)*out_+.10*np.stack([np.sin(1.7*t+tau*a),0*a,np.cos(1.5*t+tau*c)],1))*((.17+.13*d+.05*np.sin(2.3*t+tau*e))*th_*(own>=BUD))[:,None];foot=H-out_*.030;H=H+lift
    ls=cues()['lay'];xn=t-ls;xn=xn[(xn>=0)&(xn<1.4)];ringing=float(np.sum(np.exp(-3.2*xn))) if len(xn) else 0.;hum=float(np.sum(np.exp(-3.*xn)*np.sin(tau*6.7*xn))) if len(xn) else 0.
    for i in np.flatnonzero((own>=BUD)&(uo>.02)&(xo<.95)&(gone[own]>.5)):      # one thread for every bearer; it sounds when its petal is laid, and is gone
        off=max(0.,float(xo[i]));v=np.linspace(0,1,9);bow=np.sin(pi*v);cr=unit(np.cross(lift[i],E-foot[i]))[0];q=foot[i]+lift[i]*v[:,None]+cr*(bow*(.007*hum*np.sin(2.4*i)+.030*np.exp(-3.5*off)*np.sin(tau*7.*off)*(off>0)))[:,None]+V(0,-.05,0)*(off*off*(1-v))[:,None];dl=float(np.linalg.norm(q[4]-E));s.trails.append((q,2,.0026+.0010*dl,(.62+.55*ringing+1.3*np.exp(-5.*off)*(off>0))*float(S(.95,.25,off))*float(S(.5,1.4,dl))))
    ph=tau*b+(.42+.26*d)*(t-200.)*sd;ro=1.50+1.35*c;orb=C+np.stack([ro*np.cos(ph),.30*Y.clip(-1.7,1.7)+.42*(e-.4)*ro*np.sin(ph)+.10*np.sin(2.1*t+tau*f),ro*np.sin(ph)*.92],1);free=np.maximum(0.,xo-.18-.35*a);k=S(0.,2.6,free);swing=np.stack([.35*X,.30+.35*b,.45+.3*Z],1)*(4*k*(1-k))[:,None]
    # later each comes down once more, on the edge of a petal, and is a flower on her dress
    j=np.minimum(39,(40*(.56+.44*((np.arange(m)*.61803)%1.)**.8)).astype(int));sj=-.92+1.84*((np.arange(m)*.7548)%1.);L,LN,LT=fu.on_rose(g,j,sj,rim(sj)-.02);up=LN*np.sign((LN*(E-L)).sum(1)+1e-6)[:,None];tl=206.7+2.9*((np.arange(m)*.5698)%1.);l=S(-1.7,0.,t-tl)*_land(m);P=mix(H,orb,k[:,None])+swing;P=mix(P,L+up*.028,l[:,None])+np.stack([.2*X,.45+.3*b,.35+.2*Z],1)*(4*l*(1-l))[:,None]*.6
    vel=np.stack([-np.sin(ph)*sd,.25*np.cos(2.1*t+tau*f),np.cos(ph)*sd],1);G2,_,_=assembled(t+.03,fu.bough(min(t+.03,219.))[0],fu.heart(t+.03),np.asarray(ax,float));mv=(G2[own,:3]-G[own,:3])/.03;F=unit(np.where((uo<1)[:,None],mv+1e-5,mix(HT,vel,k[:,None])));F=unit(mix(F,LT,S(.6,1.,l)[:,None]))
    z=on;P=fu.swirl(P,C,.5*z)+np.stack([(.6*X+.4*sd)*(1-np.exp(-.6*z)),(.75+.7*d)*z+.16*z*z,-(.35+.5*e)*z],1);F=unit(np.where((z>0)[:,None],np.stack([.5*X,.7+0*a,-.7+0*a],1),F));beat=.10+1.22*(.5+.5*np.sin((9.+3*b)*t+tau*a));op=mix(beat,.95+.24*np.sin(1.2*t+tau*c),S(.9,1.,l)*(z<=0));calm=1-.22*l
    butterfly.flock(s,P,F,(.050+.024*d+.016*(own/39.))*calm*(uo>0)*(z<7.)*S(.8,1.9,np.linalg.norm(P-E,axis=1)),9011,bright=1.75,open_=op)
    # some fly along on both sides and carry nothing: they light nothing up, they only keep company
    q=150;(a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(q,9020);tin=189.9+8.*a;come=1-np.exp(-.55*np.maximum(0.,t-tin));sd=np.where(e<.5,-1.,1.);ph=tau*b+(.22+.16*d)*(t-200.)*sd;ro=2.3+2.6*c+(1-come)*6.;P=C+np.stack([ro*np.cos(ph),.9*(d-.45)*2.+.14*np.sin(1.7*t+tau*f),ro*np.sin(ph)],1);P[:,1]=np.maximum(P[:,1],.12);z=np.maximum(0.,t-213.6-3.*f);P=P+np.stack([.5*X*z,(.7+.6*d)*z+.15*z*z,-.6*z],1);F=np.stack([-np.sin(ph)*sd,.25*np.cos(1.7*t+tau*f)+(z>0)*.8,np.cos(ph)*sd],1);butterfly.flock(s,P,F,(.050+.030*e)*S(0.,.4,t-tin)*(z<7.)*S(.9,2.1,np.linalg.norm(P-E,axis=1)),9021,bright=1.6)
    # a petal which is lowered into its place gives off a breath of gold
    m=900;(a1,b1,c1,d1,e1,f1,*_),(X1,Y1,Z1,_)=seeds(m,9030);j=(np.arange(m)*.61803%1.*n).astype(int);x1=t-ta[j]-.15*d1;o=(x1>0)&(x1<2.4)
    if o.any():
        j=j[o];x1=x1[o];sq=((b1-.5)*1.8)[o];Q,QN,_=fu.on_rose(g,j,sq,rim(sq)-.01);r=1-np.exp(-1.5*x1);Q=Q+QN*(.10*r)[:,None]+np.stack([X1[o]*.16*r,Y1[o]*.12*r-.05*x1*x1,Z1[o]*.16*r],1);s.petals(Q,8,.0050*(.4+c1[o])*S(0.,.10,x1)*S(2.4,.8,x1)*S(.3,.8,np.linalg.norm(Q-E,axis=1)),9031,spin=4.,bright=3.4,spread=.1,close=True)
    return j
def dress_hem(m,N_):
    """The small flowers of her dress open where a butterfly has come down, and spread from there along the edge."""
    return _dress_hem(m,N_)
@lru_cache(None)
def _dress_hem(m,N_):
    k=len(crews()[4]);i=np.flatnonzero(_land(k)>0);bj=np.minimum(39,(40*(.56+.44*((i*.61803)%1.)**.8)).astype(int));bs=-.92+1.84*((i*.7548)%1.);tl=206.7+2.9*((i*.5698)%1.);(a,b,c,d,e,f,*_),_r=seeds(m,7740);j=np.minimum(N_-1,(N_*(.40+.60*a**.7)).astype(int));q=-.97+1.94*((np.arange(m)*.61803+.02*b)%1.);return j,q,(tl[None]+np.abs(q[:,None]-bs[None])/.55+.35*np.abs(j[:,None]-bj[None])+.1*c[:,None]).min(1)

def bells(s,t):
    """The last notes sound over an empty lake: every one is a ring of light on the water, further and further out along the way of the sun."""
    import tones
    B=cues()['bell'];x=t-B
    for i in np.flatnonzero((x>0)&(x<4.2)):
        a=i/(len(B)-1.);sd=1 if i%2 else -1;C=(-.15+sd*(.45+1.1*((i*.618)%1.))+1.9*a,0.,.9-7.5*a+.8*((i*.7548)%1.));tones.filigree(s,t,C,[.95*x[i]],8900+int(i),1.15*(1-.25*a),1.05,.0050);q=x[i]
        if q<1.:s.fog.append(np.array([[C[0],.03,C[2],.10+.30*q,2.,.50*float(np.exp(-4.*q))*float(S(0.,.04,q))]]))
