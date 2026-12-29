"""The large shots: petals as tide, tower, storm and sky-high hands. The glass house stands beside them to give the size."""
from wind import *
from math import exp
import track,hands,verse,bed,flora,corolla
from flora import unit
from types import SimpleNamespace
def rows(P,hue,r,key,bright=1.,rpy=None):
    n=len(P);(a,b,c,d,e,f,g,h,i,j),_=seeds(n,key);R=np.empty((n,12),'f');R[:,:3]=P;R[:,3]=r
    if rpy is None:R[:,4],R[:,5],R[:,6]=tau*a,(b-.5)*2.6,tau*c
    else:R[:,4],R[:,5],R[:,6]=rpy
    R[:,7]=hue;R[:,8]=e;R[:,9]=bright*(.75+.5*j);R[:,10]=.8;R[:,11]=.2;return R
def cloud(s,R,**k):
    if not hasattr(s,'clouds'):s.clouds=[]
    s.clouds.append(dict(rows=R,**k))
def night_(t,house=0.,ring=.9,city=.5):
    s=verse.base(t,1.);s.house=house;s.core=(0.,1.5,5.);s.eclipse=ring;s.city=city;s.dust=.10;s.gilt=.1;s.velvet=.5;return s
def go(s,t,*k):track.ride(s,t,*[tuple(q)+(float(np.linalg.norm(np.subtract(q[4:7],q[1:4]))),) for q in k])
def form(R,L,lo=.22,hi=1.25):
    """Light the large shape, not the single petal."""
    n=np.stack([np.sin(R[:,4])*np.cos(R[:,5]),np.sin(R[:,5]),np.cos(R[:,4])*np.cos(R[:,5])],1);L=unit(np.asarray(L,float))[0]
    R[:,9]*=lo+(hi-lo)*S(-.75,.95,n@L);return R
def skin(limbs,n,key,L,hue=0,r=.5,t=0.,thin=(.74,.74,.74,.74,.78,1.)):
    """Petals laid along the smooth limbs of a hand, tips overlapping towards the finger ends."""
    A=[float(np.linalg.norm(np.diff(l[0],axis=0),axis=1).sum()*np.mean(l[1][:,0]+l[1][:,1])) for l in limbs];out=[]
    for i,(l,area) in enumerate(zip(limbs,A)):
        m=max(60,int(n*area/sum(A)));(a,b,c,d,e,f,g,h,_,j),(X,Y,Z,W)=seeds(m,key+i)
        P,R,U=np.asarray(l[0],float),np.asarray(l[1],float),np.asarray(l[2],float);v=((a+.018*t)%1.)*(len(P)-1);k=np.minimum(v.astype(int),len(P)-2);w=(v-k)[:,None]
        C=P[k]*(1-w)+P[k+1]*w;rad=R[k]*(1-w)+R[k+1]*w;T=unit(P[np.minimum(k+2,len(P)-1)]-P[np.maximum(k-1,0)]);S1=unit(U[k]-(U[k]*T).sum(1)[:,None]*T);S2=np.cross(T,S1)
        q=tau*b;co,si=np.cos(q)[:,None],np.sin(q)[:,None];fluff=(1.+.10*Z+np.where(e>.94,.55*f,0.))[:,None]
        rad=rad*thin[i];Q=C+(S1*co*rad[:,:1]+S2*si*rad[:,1:])*fluff;N=unit(S1*co/np.maximum(rad[:,:1],1e-3)+S2*si/np.maximum(rad[:,1:],1e-3))
        x=rows(Q,hue,r*(.65+.6*d)*np.minimum(1.,.35+rad[:,0]/1.2),key+40+i,1.,(np.arctan2(N[:,0],N[:,2]),np.arcsin(np.clip(N[:,1],-1,1)),tau*g))
        lit=S(-.55,.95,N@L);edge=.35*np.abs(co[:,0])**6;x[:,9]*=.05+.95*lit+edge*.35
        out.append(x)
    return np.concatenate(out)
# ------------------------------------------------------------ 63.80 - 67.10   a firework opens as a rose and comes down as rain
def shell(s,t,t0,C,R,hue,key,kids,n=340,normal=(.10,.10,1.),fall=1.05):
    a=t-t0
    if a<=0:return
    g=corolla.flower(s,C+V(0,-.35*a*a,0),hue,1.,unit(V(*normal))[0],turn=.3+.05*a,key=key,n=n,openness=1.,bright=1.);s.groups[0].pop();g=g.copy()
    g[:,3]=R*(1-np.exp(-3.4*a))*(1.+.06*a);g[:,9]*=(.95+2.2*np.exp(-a/.22))*float(S(3.0,1.6,a))
    core=g.copy();core[:,3]*=.99*float(S(fall+.75,fall+.05,a));core[:,9]*=1.15;s.groups[0].append(core)
    cloud(s,g,kids=kids,size=(.085*R/14.+.02)*(.35+.65*float(S(.2,1.1,a))),spread=1.,thick=.02,flutter=.04,lie=.75,full=1.,near=2.,volume=.45,gust=(max(1e-3,a-fall),30.,.50,4.),wind=(0.,-.96,.28))
def tower(t):
    u=t-63.80;s=night_(t,0.,.40,.35);L=unit(V(-.5,.4,.7))[0];s.light=L;s.look((0,1,44),(0,12,-34),52)
    C=V(-11.,34.,-54.);T0=64.83
    if t<T0:
        v=np.linspace(max(0.,(u-.30)/1.03),u/1.03,60);y=.3+C[1]*(1-(1-v)**1.8);s.trails.append((np.stack([C[0]+1.2*np.sin(3*v)*(1-v),y,0*v+C[2]],1),2,.16,1.5))
    shell(s,t,T0,C,30.,1,81,4600,fall=.85)
    shell(s,t,T0+.7318,V(-56.,24.,-66.),15.,0,63,1300,normal=(.4,.1,1.))
    a=t-T0
    if a>0:                                                    # sparks thrown ahead of the petals, dying as they fall
        n=170;(aa,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7130);D=unit(np.stack([X,Y,.6*Z],1));r=40.*(1-np.exp(-2.6*a))*(.75+.35*c);v=np.linspace(0,1,9)
        for q in range(n):
            w=np.clip(1-.10*v,0,1);P=C+D[q]*(r[q]*w)[:,None]+V(0,1,0)*(-2.2*a*a*w**2)[:,None];s.trails.append((P,2,.075,1.25*float(S(2.2,.9+.6*d[q],a))))
        s.flash=.008*np.exp(-a/.08)
    e0=((-15.5,.60,39.),(-14.8,.68,41.),(-13.8,.78,43.5));import overture;overture.glide(s,t,63.80,67.10,e0,((-10.5,15.,-44.),(-10.8,21.,-44.)),(62.,62.));s.murk=(80.,200.,.2);return s
# ------------------------------------------------------------ 67.10 - 69.23   the red spreads like a skirt, and small gold flowers light up on it
def skirt(t):
    u=t-67.10;s=night_(t,0.,.0,.0);del s.house;s.galaxy=.25;s.look((0,20,1),(0,0,0),50);s.light=V(-.70,.42,.35);L=unit(V(-.70,.42,.35))[0]
    n=11000;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7700);open_=2.2+8.6*S(-.35,1.9,u);q=np.sqrt(.006+.994*a);r=open_*q
    turn=-(2.3*u+.9*sin(1.3*u))*(1.12-.5*q);th=tau*b+turn-1.1*q
    folds=9.;w=folds*tau*b+2.4*np.sin(2.6*q)-1.2*u;lift=(.18+.62*q)*open_/10.8;y=.25+1.35*(1-q)**1.6+lift*(1.+np.sin(w))
    dy=lift*np.cos(w)*folds/np.maximum(r,.4);N=unit(np.stack([-np.sin(th)*-dy,np.ones(n),np.cos(th)*-dy],1))          # slope of the folds
    tier=((q*4.2)%1.);P=np.stack([r*np.cos(th),y+.18*tier,r*np.sin(th)],1);sh=.10+1.05*S(-.35,.95,N@L);sh=sh*(.35+.65*S(0.,.45,tier))*(.65+.35*(1.+np.sin(w))/2.)
    cloud(s,rows(P,1,(.34+.16*d)*S(1.,.985,q),7701,sh*.95,(np.arctan2(N[:,0],N[:,2]),np.arcsin(np.clip(N[:,1],-1,1)),tau*f)),kids=22,size=.078,spread=1.25,thick=.35,flutter=.03,lie=.8,full=.15,near=1.6,volume=.15)
    m=170;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(m,7710);q=np.sqrt(.03+.9*a);r=open_*q;th=tau*b-(2.3*u+.9*sin(1.3*u))*(1.12-.5*q)-1.1*q;w=folds*tau*b+2.4*np.sin(2.6*q)-1.2*u
    y=.25+1.35*(1-q)**1.6+(.18+.62*q)*open_/10.8*(1.+np.sin(w))+.30;on=S(0.,.22,u-.25-1.25*c);fl=1.+1.6*np.exp(-np.maximum(0,u-.25-1.25*c)/.18)*(on>0)
    C=np.stack([r*np.cos(th),y,r*np.sin(th)],1);k=np.arange(6)*tau/6;R=.115*(.7+.6*d)*on
    P=(C[:,None]+np.stack([np.cos(k),0*k,np.sin(k)],1)[None]*(R*.62)[:,None,None]).reshape(-1,3)
    s.petals(P,8,np.repeat(R*.60,6),7711,bright=np.repeat(.55*fl,6),rpy=(np.zeros(6*m),np.full(6*m,1.35),np.tile(-k+pi/2,m)),spread=.05,metal=.1,close=True)
    n=260;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7720);k=(a+.42*t)%1.;P=np.stack([11.*X*.6,15.*(1.-k),9.*Z*.6],1)
    s.petals(P,8,.020*(.6+.8*d)*S(0.,.1,k)*S(1.,.9,k),7721,bright=2.2,close=True)
    for q_ in (0.,.75,1.5):s.ring(0.,0.,u-q_,.8)
    go(s,t,(67.10,1.2,24.,2.2,0.,0.,0.,46.,.001,.001,-26.),(67.8,.9,19.,1.9,0.,0.,0.,48.,.001,.001,-8.),(68.6,.5,14.,1.4,.3,.4,.1,50.,.001,.001,10.),(69.23,.3,8.2,.9,1.2,.6,.3,50.,.001,.001,24.))
    s.murk=(0.,1.,0.);return s
# ------------------------------------------------------------ 76.54 - 79.47   petals fall like snow until the house is gone, and the light under them goes out
def wave(t):
    u=t-76.54;s=night_(t,60.*float(S(2.75,1.9,u)),.55,.25);s.look((0,1,40),(0,8,-10),50);L=unit(V(-.60,.70,.15))[0];s.light=L;s.key=(.92,.92,1.)
    n=13500;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7200);z=4.4+(a-.5)*56.;x=(b-.5)*36.
    end=S(17.5,14.8,abs(z-4.4));hx=np.clip(1-(np.abs(x)/4.6)**2.2,0,1)**.5;roof=end*7.55*hx                    # the vault itself
    k=float(S(-.25,2.5,u));drift=(.05+2.6*np.exp(-((np.abs(x)-4.6)/3.0)**2)*S(24.,14.,abs(z-4.4)))*k*k+.55*k*end       # snow slides off the glass and heaps up along the walls
    hill=np.maximum(roof+.12+.5*k*end,drift);y=np.where(np.abs(x)<4.7,hill,drift+.02)+.10*np.sin(1.3*x+z)*k;edge=S(17.5,7.5,np.hypot((z-4.4)*.60,x*.95)+3.4*(h-.5)+1.6*np.sin(.7*x+.5*z)+1.2*np.sin(1.1*z-x))
    on=S(0.,.22,k*1.18-(.80*c+.30*(np.abs(x)<4.7)*(1-hx)));dx=.05;sl=np.where((np.abs(x)<4.4)&(end>.5),x/4.6*2.2,0.)
    N=unit(np.stack([sl,np.ones(n),.12*np.sin(z)],1));br=.30+1.10*S(-.1,1.,N@L)
    hue=np.where(d<.06,1.,np.where(d<.34,7.,2.))
    cloud(s,rows(np.stack([x+.1*X,y,z+.1*Z],1),hue,.36*on*edge,7201,br*np.where(hue==1,.8,1.05),(np.arctan2(N[:,0],N[:,2]),np.arcsin(np.clip(N[:,1],-1,1)),tau*f)),kids=15,size=.105,spread=1.25,thick=.35,flutter=.01,lie=.7,full=.12,near=2.,volume=.2)
    n=1900;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7210);yy=30.*((c-(.16+.06*d)*t)%1.);x=(a-.5)*64.+1.2*np.sin(.8*t+tau*e);z=4.+(b-.5)*70.
    cloud(s,rows(np.stack([x,yy,z],1),np.where(d<.18,1.,np.where(d<.45,7.,2.)),.8*S(0.,1.,yy)*S(30.,24.,yy),7211,1.15),kids=7,size=.095,spread=2.6,thick=4.,flutter=.25,full=.2,near=2.,volume=.15)
    import overture;overture.glide(s,t,76.54,79.47,((17.,8.5,42.),(15.,10.5,40.),(12.5,12.5,37.5)),((.8,2.4,5.),(.4,2.6,5.)),(42.,42.));s.murk=(90.,200.,.2);return s
# ------------------------------------------------------------ 189.76 - 193.60   hands as tall as the sky
def giants(t):
    u=t-189.76;s=night_(t,0.,.95,.30);s.look((0,2,50),(0,9,0),50);rise=float(S(-.25,2.1,u));c=float(S(1.6,3.8,u));L=unit(V(-.62,.45,-.40))[0];s.light=L
    for g,key in ((-1,2000),(1,2100)):
        tmp=Shot(t);Sc=76.;O=V(g*mix(17.,15.2,c),mix(-26.,14.5,rise)+.3*sin(1.1*t+g),-17.+3.*c)
        F=unit(V(g*(.20+.10*c),1.,.05+.12*c))[0];B=unit(V(g*.72,.05,-.75))[0];B=unit(B-F*(B@F))[0];U=np.cross(F,B)*1.
        if U[0]*g>0:U=-U                                              # the index finger is the inner one
        w=.05*np.sin(1.3*t+np.arange(4)*.7)
        hands.hand(tmp,O,U,F,B,Sc,[(.04+.30*c+w[i],.16+.42*c,.10+.34*c) for i in range(4)],[(-.085,-.080,-.020),(-.140,-.020,-.040-.03*c),(-.165+.04*c,.055,-.055-.06*c)],spread=1.7,key=key,k=1.,bright=1.3,t=t*.25,wind=V(0.,-1.,0.))
        R=skin(tmp.silk,9500,key*3,L,0,.62,t);R[:,9]*=.40+.75*S(-2.,26.,R[:,1])
        cloud(s,R,kids=17,size=.125,spread=1.25,thick=.7,flutter=.05,lie=.7,full=.25,near=2.2,volume=.25)
        n=420;(a,b,c_,d,e,f,g_,h,i,j),(X,Y,Z,W)=seeds(n,key+77);k=(a+.32*t)%1.;q=R[(b*len(R)).astype(int)]
        P=q[:,:3]+np.stack([.5*X,-17.*k*k-1.*k,.8*Z+.8*k],1);ok=P[:,1]>.1
        cloud(s,rows(P,0,.5*ok*S(0.,.12,k)*S(1.,.85,k),key+78,.6),kids=6,size=.11,spread=1.5,thick=4.5,flutter=.12,full=.2,near=1.8,volume=.2)
        for q_ in (0.,.9,1.8):s.ring(O[0],-15.,u-q_,1.)
    go(s,t,(189.76,3.2,.45,28.,2.2,4.2,-10.,50.,.001,.001,4.),(190.5,2.6,.55,33.,1.4,8.0,-12.,58.,.001,.001,3.),(191.5,1.2,1.4,43.,.3,12.4,-12.,62.,.001,.001,0.),(192.6,.4,3.2,52.,0.,14.0,-12.,60.,.001,.001,-1.),(193.6,0.,4.2,55.,0.,13.4,-12.,57.,.001,.001,0.))
    s.murk=(60.,150.,.25);return s
# ------------------------------------------------------------ 213.20 - 216.31   the great rose lets go of every petal
@lru_cache(1)
def great():
    import letgo
    q=[g for g in letgo.scene(212.4).groups[0] if len(g) and g[0,7]==1 and g[:,3].max()>5 and g[0,10]<0][0].copy();return q
def scatter(t):
    u=t-213.20;s=night_(t,60.*float(S(1.5,.7,u)),.95,.30);s.look((0,2,50),(0,9,0),50);s.light=V(-.45,.60,-.30);R=great().copy();R[:,9]*=.80
    core=R.copy();core[:,3]*=.985*float(S(1.45,.45,u));core[:,9]*=1.15;s.groups[0].append(core)
    cloud(s,R,kids=4300,size=.155*float(S(-.1,.75,u)),spread=1.,thick=.05,flutter=.04,lie=.85*float(S(1.4,.1,u)),full=1.,near=9.,volume=.55,gust=(max(1e-3,u-.10),30.,1.30,3.6),wind=tuple(unit(V(-.13,-.115,1.))[0]))
    import overture;overture.glide(s,t,213.20,216.31,((-9.,1.0,33.),(-9.8,.95,35.5),(-10.6,.9,38.)),((-1.5,15.5,-46.),(-3.,12.5,-30.)),(48.,52.),(0.,0.),.0008)
    s.murk=(120.,260.,.2);return s
# ------------------------------------------------------------ masses laid into shots which already exist
def ropes(s,t):
    k=float(S(143.95,145.2,t)*S(152.4,150.9,t))
    for g in s.groups[0]:
        if len(g)>9000 and k>0:
            q=g[g[:,10]>0].copy();q[:,9]*=.62;cloud(s,q,kids=8,size=.030*k,spread=3.4,thick=5.,flutter=.03,lie=.1,full=.02,near=.8,volume=.75)
def tide(s,t):
    u=t-170.30
    if u<0:return
    n=5200;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7400);D=1.+10.5*u**1.25;side=np.where(e<.5,-1.,1.);x=side*(.95+2.75*np.sqrt(f));v=a**.7
    z=.2+np.where(b<.55,1.,-.62)*(.7+v*D);crest=np.exp(-((v-.95)/.07)**2);bank=(np.abs(x)/3.7)**2
    y=.10+(c**1.6)*(.45+1.25*bank)+crest*(.5+1.5*c)+.10*np.sin(1.7*z-6.*t+tau*d);ok=(z<19.3)&(z>-10.6)
    cloud(s,rows(np.stack([x+.12*X,y,z+.2*Z],1),1,.30*ok*(.6+.7*g)*S(0.,.5,u),7401,.62+.35*crest),kids=22,size=.052,spread=1.3,thick=1.2,flutter=.05,lie=.1,full=.12,near=1.5,volume=.7)
def galaxy(s,t):
    k=float(S(219.0,220.2,t)*S(225.05,224.4,t))
    for G in s.groups:
        for g in G:
            q=g[(g[:,10]>0)&(g[:,3]>.01)&(g[:,3]<.25)&(g[:,7]<1.5)]
            if len(q)>30 and k>0:q=q.copy();q[:,9]*=.7;cloud(s,q,kids=26 if len(q)<4000 else 9,size=.030*k,spread=3.6,thick=.8,flutter=.03,lie=.3,full=.03,near=1.2,volume=.3)
def redrain(s,t):
    n=2300;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7500);E=np.asarray(s.eye,float);k=float(S(110.2,111.2,t)*S(118.2,117.0,t))
    y=17.*((c-t*(.115+.05*d))%1.);x=E[0]+((a*34.-E[0]+.35*np.sin(t+tau*e))%34.)-17.;z=E[2]+((b*40.-E[2])%40.)-28.
    cloud(s,rows(np.stack([x,y,z],1),1,.62*k*S(17.,15.5,y),7501,.85),kids=6,size=.058,spread=2.4,thick=4.5,flutter=.12,full=.2,near=1.9,volume=.2)
ROAD=((6.2,1.0,17.2),(7.4,1.9,15.6),(10.2,3.6,13.0),(15.,6.4,9.0),(23.,10.5,1.),(36.,16.,-14.))
def leaving_blue(s,t):
    n=1500;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,7600);head=1.05*float(S(238.9,247.5,t));tail=float(S(246.,251.6,t));w=tail+(head-tail)*((a+.05*t)%1.)
    P=verse.spline(ROAD,w);r=(.12+1.2*w)*(.15+1.0*b);th=tau*np.floor(c*4.)/4.+.5*X+9.*w-.9*t;P=P+np.stack([r*np.cos(th),.55*r*np.sin(th)+.3*np.sin(9.*w-t),.4*Z],1);P[:,1]=np.maximum(P[:,1],.08)
    cloud(s,rows(P,0,(.12+.50*w)*S(.02,.24,w)*S(0.,.10,(w-tail))*S(0.,.10,head-w)*(w>0.001),7601,.75),kids=9,size=.046,spread=2.2,thick=3.4,flutter=.06,full=.08,near=1.3,volume=.5)
# ------------------------------------------------------------ 84.39 - 87.17   rain opens on the lake like flowers
def rainfall(t):
    import ripple,overture
    s=ripple.open_lake(t,rain=.45,ruin=True);s.murk=(60.,200.,.3);s.moonI=1.3;s.ex*=1.30;s.trails=[]
    overture.glide(s,t,84.39,87.17,((11.6,3.0,37.5),(11.2,2.6,36.6),(10.7,2.3,35.8)),((6.6,.15,24.),(6.4,.15,24.)),(46.,46.))
    n=120;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,8300);z=34.4-23.*a**1.25;x=5.+ (b-.42)*(8.+.95*(37.-z));x=np.where((np.abs(x)<4.9)&(z<20.),9.+7.*b,x);per=1.5+.9*d;age=((t/per+c)%1.)*per;A=np.linspace(0,tau,56)
    for k in range(n):
        for m,(lag,am) in enumerate(((0.,1.),(.16,.55),(.32,.28))):
            q=age[k]-lag
            if q<=.02 or q>1.35:continue
            r=(.05+.62*q**.8)*(.7+.7*e[k]);s.trails.append((np.stack([x[k]+r*np.cos(A),0*A+.012,z[k]+r*np.sin(A)],1),0,.0085+.004*q,am*.80*float(S(0.,.08,q)*S(1.35,.45,q))))
    near=np.argsort((x-s.eye[0])**2+(z-s.eye[2]+4.)**2)[:6]
    for k in near:s.ring(x[k],z[k],age[k],.8)
    return s
# ------------------------------------------------------------ 152.645 - 158.50   one petal in the rain, and then below it
def lone(t):
    a=t<155.572;s=verse.base(t,1.);del s.house;s.dust=0.;s.gilt=0.;s.city=.25;s.eclipse=.62;s.light=V(-.60,.55,-.35);s.velvet=.4
    if a:
        u=t-152.645;y=.06+7.2*(1-(u/2.927))**1.0;x=.45*np.sin(1.5*u);P=V(x,y,0.);s.rain=.85
        s.petals(P[None],1,.20,8101,rpy=(np.array([.6*u]),np.array([.85+.55*np.sin(1.9*u)]),np.array([.5+.7*u])),bright=1.5,spread=0.,metal=.4,close=True)
        k=S(2.35,2.927,u);s.look(V(1.5-.3*u/2.9,y+.32+.35*k,3.1),V(x*.5,y+.12-.05*k,0.),40,.004,.002,0.);s.focus=3.2
    else:
        u=t-155.572;s.below=1.;s.water=0.;y=-.15-2.9*(1-np.exp(-.42*u))/(1-np.exp(-1.23));x=.35*np.sin(1.1*u+.4);P=V(x,y,0.);s.dust=.35
        s.petals(P[None],1,.20,8101,rpy=(np.array([1.8+.35*u]),np.array([.95+.40*np.sin(1.2*u)]),np.array([2.5+.3*u])),bright=1.7,spread=0.,metal=.4,close=True)
        if u<1.6:s.sprays=[]
        s.look(V(-1.2+.25*u,y-1.15,2.9),V(x*.6,y+.35,0.),50,.003,.002,0.);s.focus=3.1
        n=26;(aa,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,8110);q=np.stack([x+.5*X,y+.3+(1.6*aa+.5*u)%2.4,.5*Z],1);s.fog.append(np.column_stack([q,.012+.022*b,.9+0*b,.30+.3*c]))
    s.murk=(0.,1.,0.);return s
# ------------------------------------------------------------ shots which keep their contents but get one new, simple movement
CAM=[]                                                        # every long take carries its own camera (acting.film)
LAYER=[]
# ------------------------------------------------------------ one colour of night for each part of the song
BLUE,WINE,SILVER,TEAL,STEEL=(.25,.70,2.40),(.95,.24,.46),(.86,.98,1.20),(.22,.92,2.05),(.42,.92,1.84)
MOOD=[(26.7,BLUE,.80),(37.76,WINE,.92),(44.345,BLUE,.80),(73.616,BLUE,.80),(79.47,STEEL,.8),(82.4,SILVER,.8),(97.0,TEAL,.85),(119.4,BLUE,.80),(123.37,WINE,.92),(143.863,BLUE,.85),(149.72,STEEL,.85),(167.28,WINE,.92),(175.325,BLUE,.85)]
def dress(s,t):
    for a,b,E,A,F in CAM:
        if a<=t<b:
            import overture
            overture.glide(s,t,a,b,E,A,F)
    s.drop=None                                        # no glass drops anywhere in this film
    if hasattr(s,'house') and not bed.memory(t) and not getattr(s,'solid',False):bed.grow(s,0.)      # above the water: now. In the water: then.
    if False:
        import lake
        for G in s.groups:                                   # what climbs over the house belongs to the house
            s.under+=[g for g in G if len(g)>250 and (g[:,7]==5).all()];G[:]=[g for g in G if not (len(g)>250 and (g[:,7]==5).all())]
        lake.morning(s,t)
    if False:
        k=max(.002,float(S(225.2,227.6,t)));s.dawn=k;s.eclipse*=float(S(226.5,225.1,t));s.city*=1-k;s.sun=mix(np.asarray(s.sun,float),V(.30,.10,-1.),float(S(225.0,227.4,t)));s.key=mix(np.asarray(s.key,float),(1.,.80,.62),k);s.rain*=1-.8*k
    m=None
    for a,b,f in LAYER:
        if a<=t<b:f(s,t)
    for a,c,k in MOOD:
        if t>=a:m=(c,k)
    if m and not hasattr(s,'mood'):s.mood=(*m[0],m[1])
    if not hasattr(s,'murk') and m:
        wine=m[0] is WINE;s.murk=(6.,26.,.62) if wine else (14.,70.,.35);s.murkC=(.0065,.0022,.0052) if wine else (.004,.007,.014)
        if float(getattr(s,'dawn',0.))>0:s.murk=(0.,1.,0.)
    if 123.37<=t<143.863:s.ex*=1.+.55*float(S(123.37,124.4,t)*S(143.86,141.8,t))
    if 37.76<=t<44.345:s.ex*=1.12
    return s
def grip_(t):
    import grip
    return grip.scene(t)
def _lake(name):
    def f(t):
        import lake
        return getattr(lake,name)(t)
    return f
def _play(t):
    import players
    return players.scene(t)
def _fun(name):
    def f(t):
        import funeral
        return getattr(funeral,name)(t)
    return f
OVER=[(23.856,26.783,_fun('title')),(26.783,37.76,_fun('home')),(44.345,61.02,_fun('lost')),(61.02,73.616,_fun('under')),(73.616,79.47,_fun('cover')),(79.47,97.031,_fun('vigil')),(105.812,119.40,_fun('crossing')),(143.863,154.74,_fun('farewell')),(154.74,167.28,_fun('wish')),(167.28,178.27,_fun('recall')),(178.27,189.76,_fun('reach')),(189.76,227.6,_fun('compose')),(227.6,259.01,_fun('dawn')),(37.76,44.345,_play),(119.40,143.863,_play)]
def shot(t):
    for a,b,f in OVER:
        if a<=t<b:return f(t)
