"""Shots built on the rule of the film: above the water is now, in the water is then."""
from wind import *
import flood,verse,bed,flora,hands,butterfly,overture
from flora import unit
glide=overture.glide
def now(t,ring=0.,city=0.,stars=.55):
    """The present: an empty lake at night. The house shines in the water only."""
    s=flood.night_(t,0.,ring,city);s.galaxy=stars;s.dust=0.;s.gilt=0.;s.murk=(0.,1.,0.);s.light=V(-.55,.60,-.35);s.mood=(.22,.66,2.10,.88);return s
def wind_(s,t,box,vel,n,key,size=.055,hue=0,bright=.95,gust=.5,low=0.,dense=None,near=.9,kids=0):
    """Petals carried by wind, not a body: a wide region, uneven, every petal at its own speed. box = (x0,x1,y0,y1,z0,z1), vel in m/s."""
    (a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,key);x0,x1,y0,y1,z0,z1=box;L=np.array([x1-x0,y1-y0,z1-z0]);v=np.asarray(vel,float)*(.55+.9*d)[:,None]
    P=np.stack([a,b**(1.+low),c],1)*L+v*t;P=np.mod(P,L);u=P/L;edge=np.prod([S(0.,.12,u[:,k])*S(1.,.88,u[:,k]) for k in (0,2)],0)*S(1.,.85,u[:,1])
    P=P+np.array([x0,y0,z0]);w=1.1+1.3*e;P=P+gust*np.stack([.5*np.sin(w*t+tau*f)+.3*np.sin(2.3*w*t+tau*g),.42*np.sin(1.3*w*t+tau*h),.5*np.cos(.9*w*t+tau*i)],1);P[:,1]=np.maximum(P[:,1],.05)
    patch=.5+.5*np.sin(.43*P[:,0]+1.3*np.sin(.31*P[:,2]+.4*t)+.6*t);k=edge*S(.12,.62,patch+.35*(j-.5))                 # gusts: thick here, nothing there
    if dense is not None:k=k*dense(P)
    s.petals(P,hue,size*(.45+1.0*d)*k*S(near*.6,near*1.4,np.linalg.norm(P-s.eye,axis=1)),key+1,spin=1.6,bright=bright,spread=.1,metal=.25,close=True);return P
# ------------------------------------------------------------ 23.856 - 26.783   the title: nothing on the lake, and in the lake the house with all its lamps lit
def flower_on_water(s,C,turn,dead,R=.56,lift=.20):
    """A rose lying on the lake with its stem. dead 1: dry and closed, brown; 0: as it was."""
    n0=len(s.groups[0]);H=C+V(0.,lift,0.);ax=unit(V(.12,.62,.78) if dead else V(.30,.40,.80))[0]
    s.rose(H,1,R*(1.28 if dead else 1.18),ax,turn=.5,key=81,n=340,openness=.66 if dead else 1.,bright=.62 if dead else 1.55)
    if dead:
# a rose which has been left: still a rose, the heart gone to dark wine, the outer petals dry, pale and hanging
        import corolla
        g=s.groups[0][-1];(a,b,c,d,*_),_r=seeds(len(g),9111);w=corolla.rows(g)+.16*(c-.5);out=w>.80;g[:,7]=np.where(w>.93,6.,1.);g[:,9]=np.where(w>.93,.62,.30+.16*d+.10*w);g[:,11]=.39;g[:,3]*=np.where(out,.84+.22*b,.92);g[:,5]-=np.where(out,.05+.20*a,.03*a);g[:,4]+=np.where(out,.16*(d-.5),0.)
    d=V(cos(turn),0.,-sin(turn));e=V(sin(turn),0.,cos(turn));pts=(H-.30*R*ax,C+.55*d+V(0,.075,0)+.05*e,C+1.15*d+V(0,.030,0)+.16*e,C+1.95*d+V(0,.022,0)+.02*e);flora.stalk(s,pts,.024,1.,74,9112,4.,.80 if dead else .95)
    for q,g_ in ((.40,1),(.62,-1)):
        a=(1-q)**3*pts[0]+3*(1-q)**2*q*pts[1]+3*(1-q)*q*q*pts[2]+q**3*pts[3];flora.leaflet(s,a+V(0,.015,0),.72*d+.65*g_*e+V(0,.10 if dead else .22,0),V(0,1.,0)+.25*e,.27 if not dead else .22,9115+g_,1.,6 if dead else 5,bright=.42 if dead else .55)
    G=s.groups[0][n0:];del s.groups[0][n0:];return G
def title(t):
    u=t-23.856;s=now(t,0.,0.,.5);bed.grow(s,0.);s.mirage=float(S(-.4,1.0,u));s.ex*=1.12;s.light=V(-.50,.62,.58);s.key=(1.,.86,.76)
    C=V(14.6,.0,11.9);bob=.012*sin(1.4*t);s.over=[np.asarray(g) for g in flower_on_water(s,C+V(0,bob,0),.42,1)]
    q=flower_on_water(s,C+V(0,bob,0),.42,0)
    for g in q:g[:,3]*=float(S(.15,1.25,u))*.999+.001          # in the lake it opens again
    s.under+=[np.asarray(g) for g in q]
    n=60;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9001);x=C[0]-.4+2.6*X;z=C[2]+.5+2.4*Z;ok=np.hypot(x-C[0],z-C[2])>.45
    s.petals(np.stack([x+.05*u*X,.02+.01*c,z],1),np.where(e<.55,6.,1.),.095*(.6+.6*d)*ok,9002,rpy=(tau*f+.05*t,1.46+.08*Y,tau*g),bright=.50,spread=.05,metal=.1,close=True)          # what the violin has lost
    s.ring(C[0]-.1,C[2],u+.55,.30)
    glide(s,t,23.856,26.783,((17.6,1.62,15.6),(17.35,1.55,15.35),(17.1,1.48,15.1)),((11.6,.60,10.6),(11.6,.56,10.45)),(47.,47.),(0.,0.),.0016,4.6);return s
# ------------------------------------------------------------ 26.783 - 29.710   he comes back: a wind of blue petals crosses the lake, and the house passes under it
def arrive(t):
    s=now(t,0.,.30,.6);bed.grow(s,0.)
    glide(s,t,26.783,29.710,((30.,5.2,50.),(19.,4.4,40.),(9.5,3.7,29.)),((14.,.6,30.),(1.4,-.5,9.)),(46.,46.));wind_(s,t,(-16.,30.,.15,5.2,-6.,48.),(-5.2,-.15,-6.2),1500,9011,.085,gust=.8,low=.7);return s
# ------------------------------------------------------------ 29.710 - 32.640   looking for a trace: the petals settle on the water, and each one opens a ring over the roses below
def search(t):
    u=(t-29.71)/2.93;s=now(t,.55,0.,.5);bed.grow(s,0.);glide(s,t,29.710,32.640,((1.6,3.6,19.5),(1.0,3.7,15.6),(.5,3.8,11.6)),((-.1,-.2,9.6),(-.2,-.2,2.0)),(52.,52.))
    n=260;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9021);x=(a-.5)*11.;z=17.-20.*b;land=29.3+3.3*(.62*b+.38*c);w=t-land;fall=np.maximum(0.,-w);y=.045+.95*fall+.12*np.sin(2.4*fall+tau*d)*(fall>0);x=x+.55*np.sin(1.5*fall+tau*e)+.9*fall;on=S(.25,0.,fall);y=np.where(fall<2.6,y,9.)
    s.petals(np.stack([x,y,z+.7*fall],1),0,.075*(.6+.8*d)*S(2.6,1.9,fall),9022,rpy=(tau*f+1.2*fall,mix(.6*np.sin(2.*fall+tau*g),1.46+.06*Y,on),tau*h+.9*fall),bright=.95,spread=.1,metal=.25,close=True)
    A=np.linspace(0,tau,44)
    for k in np.flatnonzero((w>.02)&(w<1.5)):
        for lag,am in ((0.,1.),(.22,.5)):
            q=w[k]-lag
            if q>.02:r=.05+.58*q**.8;s.trails.append((np.stack([x[k]+r*np.cos(A),0*A+.012,z[k]+r*np.sin(A)],1),0,.007,am*.55*float(S(0.,.1,q)*S(1.45,.5,q))))
    for k in np.argsort(np.abs(w-.4))[:5]:s.ring(x[k],z[k],w[k],.8) if w[k]>0 else None
    return s
# ------------------------------------------------------------ 52.17 - 55.11   his hands come up under the last red petal and take it from the branch
TIP=None
def twig(s,t,k=1.):
    """The dry branch the petal hung on. It stays behind the hands."""
    sw=.012*sin(1.1*t);top=V(.02+sw,2.16,-.10);flora.stalk(s,(V(-1.30,-.05,-1.05),V(-1.02,1.25,-.95),V(-.62,2.35,-.45),top),.016,1.,66,9101,4.,.62);n=5;a=np.arange(n)*tau/n;R=np.stack([np.cos(a),-.55+0*a,np.sin(a)],1);flora.lay(s,top+R*.035,-R,R,6.,np.full(n,.075),9102,.7);return top
def pair(s,t,O_,k,key0=2000,flock=.4,bright=1.45,open_=0.):
    for g,key in ((-1,key0),(1,key0+100)):
        O=O_+V(g*(.20+open_),-.10,.10);F=unit(V(-g*.62,-.12,.58))[0];B=unit(V(g*(.18+.5*open_),-1.,-.10))[0];B=unit(B-F*(B@F))[0];U=np.cross(F,B)
        hands.hand(s,O,U,F,B,1.45,[(.16+.03*sin(t+i),.30,.22) for i in range(4)],[(-.070,-.060,-.030),(-.090,.010,-.050),(-.080,.070,-.085)],spread=1.1,key=key,k=k,bright=bright,t=t,wind=V(g*.9,.25,-.3),flock=flock)
def take(t):
    u=t-52.17;s=now(t,0.,0.,.6);bed.grow(s,0.);top=twig(s,t);up=float(S(0.,1.75,u));q=.02*sin(1.4*t);O=PALM+V(0,-.75*(1-up)+q,.25*(1-up));pair(s,t,O,1.,open_=.55*(1-up))
    w=float(S(1.75,2.65,u));y0=top[1]-.17;y=mix(y0,PALM[1]+.16+q,w*w);s.petals(V(mix(top[0],0.,w),y,mix(top[2]+.02,.13,w))[None],1,.150,9060,rpy=(np.array([.4*w]),np.array([mix(.05,1.05,w)]),np.array([mix(pi,.3,w)])),bright=1.75,spread=0.,metal=.4,close=True)
    glide(s,t,52.17,55.11,((1.75,2.45,3.05),(1.60,2.38,2.75),(1.35,2.30,2.45)),((.02,1.66,0.),(.02,1.68,0.)),(42.,42.));return s
# ------------------------------------------------------------ 55.11 - 61.02   the hands go numb: petal by petal they come apart, and what they held falls through
PALM=V(0.,1.62,0.)
def numb(t):
    a=t<58.86;u=t-55.11;s=now(t,0.,0.,.6);bed.grow(s,0.);twig(s,t);k=float(S(.4,5.2,u));q=.02*sin(1.4*t)
    for g,key in ((-1,2000),(1,2100)):
        O=PALM+V(g*.20,-.10+q,.10);F=unit(V(-g*.62,-.12,.58))[0];B=unit(V(g*.18,-1.,-.10))[0];B=unit(B-F*(B@F))[0];U=np.cross(F,B)
        n0=len(s.groups[0]);z0=len(getattr(s,'silk',None) or []);m0=len(s.groups[1])
        s.melt=True;hands.hand(s,O,U,F,B,1.45,[(.16+.03*sin(t+i),.30,.22) for i in range(4)],[(-.070,-.060,-.030),(-.090,.010,-.050),(-.080,.070,-.085)],spread=1.1,key=key,k=1.,bright=1.45,t=t,wind=V(g*.9,.25,-.3),flock=.4)
        for limb in s.silk[z0:]:limb[3][:]*=max(0.,1-1.25*k)
        for G in (s.groups[0][n0:],s.groups[1][m0:]):
            for r_,r in enumerate(G):                      # the finger ends go first, the palm last
                (A,b,c,d,e,f,h,i,j,l),(X,Y,Z,W)=seeds(len(r),9050+r_+key);far=np.linalg.norm(r[:,:3]-(O-F*.25),axis=1)/.85;ts=.5+3.9*np.clip(1-far,0,1)+.9*A;w=np.maximum(0.,u-ts);gone=1-np.exp(-1.6*w)
                if len(r)>100:r[:,3]*=S(0.,.22,w)
                r[:,0]+=g*(.55*w+.30*w*w)*(.5+b)+.25*np.sin(2.1*w+tau*c)*gone;r[:,1]+=(.34*w-.03*w*w)*(.4+d)-.10*w;r[:,2]+=(-.45*w-.10*w*w)*(.4+e);r[:,4]+=2.2*w*(b-.5);r[:,5]+=1.8*w*(d-.5);r[:,6]+=1.5*w
    # the red petal: it lies in the hands, sinks between them, falls to the water, and there it touches its own reflection
    w=max(0.,t-58.86);y=PALM[1]+.16+q-.10*float(S(2.2,3.75,u)) if a else PALM[1]+.06+q-.78*w**1.7;y=max(.05,y);roll=1.6*w
    s.petals(V(.0+.10*sin(1.7*w),y,.13+.05*w)[None],1,.150,9060,rpy=(np.array([.4+.9*w]),np.array([1.05-.55*float(S(0,.5,w))+.5*sin(2.*w)]),np.array([.3+roll])),bright=1.75,spread=0.,metal=.4,close=True)
    if y<=.051:s.ring(.0+.10*sin(1.7*w),.2,w-1.50,1.2)
    if a:glide(s,t,55.11,58.86,((1.30,2.32,2.45),(1.05,2.30,2.30),(.75,2.26,2.15)),((.02,1.66,0.),(.02,1.64,.05)),(42.,42.))
    else:glide(s,t,58.86,61.02,((1.95,1.55,3.5),(1.9,1.30,3.5),(1.8,1.10,3.6)),((.05,1.35,.1),(.05,.10,.2)),(44.,44.))
    return s
# ------------------------------------------------------------ 63.80 - 67.10   he comes up inside the memory: golden rain over the glass roof
def goldrain(t):
    u=t-63.80;s=flood.night_(t,60.,0.,.45);s.core=(0.,1.5,5.);s.dust=.12;s.gilt=.5;s.fw=3;s.ft=1.62+u*.98;s.key=(1.,.78,.52);s.light=V(.10,.75,-.62);s.mood=(.25,.62,2.1,.85);s.murk=(0.,1.,0.);s.chill=.4
    glide(s,t,63.80,67.10,((-1.5,.55,.6),(-1.1,.70,-1.4),(-.5,.95,-3.2)),((.4,5.0,-20.),(.0,7.6,-20.)),(66.,66.));bed._grow(s,1.,0.,1.)
    # the light of each burst runs over the roses; loose petals come down with the sparks
    pulse=sum(np.exp(-max(0.,s.ft-x)/.35)*(s.ft>x) for x in (1.9,2.6,3.3,4.0));s.power=1.+.55*float(pulse)
    n=420;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9071);y=6.6*((c-(.085+.05*d)*t)%1.);x=(a-.5)*7.2*np.sqrt(np.clip(1-(y/7.4)**2,.05,1));z=3.-14.*b
    s.petals(np.stack([x+.18*np.sin(1.3*t+tau*e),y,z],1),1,.055*(.6+.8*d)*S(0.,.4,y),9072,spin=1.2,bright=.95,metal=.3,close=True);return s
# ------------------------------------------------------------ 76.54 - 79.47   the burial: petals fall on the water until the house in it can no longer be seen
def bury(t):
    u=t-76.54;s=now(t,0.,0.,.45);bed.grow(s,0.);s.mirage=1.;s.key=(.94,.92,1.);s.light=V(-.55,.72,-.25)
    n=16500;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9081);far=78.*b**1.55;z=25.-far;x=(a-.5)*(17.+1.45*far)+.6*X;ctr=np.hypot(x/5.4,(z-5.)/16.);patch=.5+.25*np.sin(.55*x+1.7*np.sin(.27*z))+.25*np.sin(.41*z-.8*np.sin(.5*x))
    on=S(0.,.15,(u/2.80)**1.2*1.25-(.30*patch+.38*c+.42*np.clip(1.15-ctr,0,1)))          # it closes from the edges, in drifts; the lamps in the middle are the last to go
    hue=np.where(e<.86,1.,7.);P=np.stack([x,.018+.02*c+.012*np.sin(1.1*t+x+.6*z),z],1);tone=(.34+.34*patch)*np.exp(-far/60.)
    flood.cloud(s,flood.rows(P,hue,(.24+.011*far)*on*(.7+.5*h),9082,np.where(hue==1,1.,1.1)*tone,(tau*f,1.47+.07*Y,tau*g)),kids=13,size=.082,spread=1.25,thick=.22,flutter=.006,lie=.80,full=.10,near=1.6,volume=.25)
    n=1700;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9085);y=13.*((c-(.17+.06*d)*t)%1.);x=(a-.5)*30.+.7*np.sin(.9*t+tau*e);z=22.-34.*b
    flood.cloud(s,flood.rows(np.stack([x,y,z],1),np.where(e<.86,1.,7.),.45*S(0.,.6,y)*S(13.,10.,y)*float(S(2.95,2.2,u)),9086,.70),kids=5,size=.062,spread=2.6,thick=4.,flutter=.18,full=.15,near=2.2,volume=.1)
    glide(s,t,76.54,79.47,((3.4,7.6,23.5),(2.4,8.3,21.4),(1.2,9.0,19.2)),((-.1,-.4,7.6),(-.1,-.4,6.6)),(48.,48.));return s
# ------------------------------------------------------------ 213.20 - 219.0   the dress of flowers comes undone from the hem: every blossom leaves the water and goes up into the night
@lru_cache(1)
def _gown():
    import letgo
    s=letgo.fourth(213.198);return [dict(c,rows=np.asarray(c['rows']).copy()) for c in getattr(s,'clouds',[])],[np.asarray(g).copy() for g in s.groups[0]],[np.asarray(g).copy() for g in s.groups[1]],{k:getattr(s,k) for k in ('light','key','mood','galaxy','ex','horizon','sky','city','chill','velvet','power') if hasattr(s,k)}
def undress(t):
    import letgo
    C,G0,G1,look=_gown();u=t-213.2;s=now(t,0.,0.,.7);del s.house
    for k,v in look.items():setattr(s,k,v)
    s.eclipse=0.;ca,sa=cos(-.126*u),sin(-.126*u)
    for m,c in enumerate(C):
        R=c['rows'].copy();n=len(R);x,y,z=R[:,0].copy(),R[:,1].copy(),R[:,2].copy();R[:,0]=ca*x-sa*z;R[:,2]=sa*x+ca*z;r=np.hypot(x,z);a=np.random.default_rng(90+m).random((n,4))
        w=np.maximum(0.,u-(.10+3.5*np.clip(1-r/33.,0,1)+1.1*a[:,0]));rise=.35*w+(.34+.42*a[:,1])*w*w;R[:,1]=y+rise;th=.5*w*(a[:,2]-.3)
        R[:,0]+=.7*w*np.sin(1.1*w+tau*a[:,3])+.35*w*w*(a[:,2]-.35);R[:,2]+=.7*w*np.cos(.9*w+tau*a[:,1])-.22*w*w;R[:,4]+=1.1*w*(a[:,0]-.5);R[:,5]+=1.0*w*(a[:,3]-.5);R[:,3]*=S(4.6,2.4,w)
        cc={k:v for k,v in c.items() if k!='rows'};cc['near']=1.8;flood.cloud(s,R,**cc)
    # the large blossoms near the waist rise as well
    for g in G0:
        g=g.copy()
        if len(g)>400:
            r=np.hypot(g[:,0],g[:,2]);a=np.random.default_rng(99).random((len(g)//6+1,3)).repeat(6,0)[:len(g)];w=np.maximum(0.,u-(1.6+1.9*np.clip(1-r/9.,0,1)+.9*a[:,0]));g[:,1]+=.30*w+(.30+.4*a[:,1])*w*w;g[:,0]+=.5*w*(a[:,2]-.4);g[:,3]*=S(4.2,2.2,w)*(1. if t<216.12 else S(1.6,3.0,np.hypot(g[:,0]-2.7,g[:,2]-4.7)))
        s.groups[0].append(g)
    s.groups[1]+=[g.copy() for g in G1]
    # the rose at her waist gives its petals to the water, one after another
    rose=[g for g in s.groups[0] if len(g)>20 and (g[:,7]==1).mean()>.7 and g[0,10]<0]
    if rose:
        import corolla
        g=max(rose,key=lambda q:q[:,3].max());q=corolla.rows(g);out=np.argsort(-q)[:12];H=g[0,:3].copy();R_=float(np.median(g[:,3]))
        for k,j in enumerate(out):
            w=u-(1.7+.32*k)
            if w<=0:continue
            g[j,3]*=float(S(.35,0.,w));(a,b,c,d,*_),_r=seeds(1,9300+k);th=k*2.4;fall=min(w,1.9);y=H[1]-.10*fall-.16*fall**1.6;on=float(S(.12,.03,y));y=max(.03,y)
            s.petals(np.array([[H[0]+cos(th)*(.45*R_+.22*fall)+.12*sin(2.2*fall+k),y,H[2]+sin(th)*(.45*R_+.22*fall)]]),1,.30*R_*float(S(0.,.3,w)),9310+k,rpy=(np.array([th+1.1*fall]),np.array([mix(.5+.6*sin(2.1*fall+k),1.46,on)]),np.array([2.*k+.8*fall])),bright=.95,spread=0.,metal=.2,close=True)
            if on>.9 and s.nr<5:s.ring(H[0]+cos(th)*(.45*R_+.4),H[2]+sin(th)*(.45*R_+.4),w-1.85,.7)
    if t<216.12:e=letgo.fourth(213.198);E,A=np.asarray(e.eye,float),np.asarray(e.at,float);glide(s,t,213.2,216.12,(E,.5*(E+V(-.6,4.2,12.5))+V(0,.6,0),V(-.6,4.2,12.5)),(A,V(0.,1.6,-4.)),(float(e.fov),54.))
    else:glide(s,t,216.12,219.0,((3.3,1.25,5.4),(2.8,1.15,4.7),(2.2,1.05,4.1)),((-.7,1.15,0.),(-.6,.95,0.)),(46.,46.))
    s.murk=(0.,1.,0.);return s
# ------------------------------------------------------------ 227.6 - 259   morning
def morning(s,t):
    """Laid over letgo's dawn. The hands let the branch go, and what they were made of flies away. In the water the house pales with the light."""
    s.mirage=float(S(252.,228.,t))*.95
    if t>=237.6:
        for G in s.groups:G[:]=[g for g in G if not (len(g) and (g[:,7]<.5).all() and t>238.9)]
        s.clouds=[];s.silk=[] if t>238.6 else getattr(s,'silk',[]);n=330;(a,b,c,d,e,f,g_,h,i,j),(X,Y,Z,W)=seeds(n,9201)
        side=np.where(a<.5,-1.,1.);A=np.stack([6.05+side*.45+.20*X,1.25+.22*Y,17.2+.18*Z],1);ts=237.6+2.3*c+.5*b;w=np.maximum(0.,t-ts);k=S(0.,.8,w);n_=.55+.9*d
        # each on its own way: up first, wavering, then with the light, towards the sun
        P=A+np.stack([side*.5*S(0,1.6,w)*(.4+e)+.62*n_*w+.030*w*w+.55*np.sin(1.1*w+tau*f)*S(0,2,w),(.46+.30*e)*w+.33*np.sin(1.7*w+tau*g_)*S(0,1,w)+.012*w*w,-.55*n_*w-.075*w*w+.5*np.cos(.9*w+tau*h)*S(0,2,w)],1)
        F=np.stack([.7+.5*np.cos(1.1*w+tau*f),.35+.3*np.sin(1.7*w),-.9+0*w],1);z=k>0;butterfly.turn_into(s,A[z],P[z],F[z],(.085+.075*b)[z],9210,np.clip(k[z],.02,1),bright=1.35,t=t)
    return s
