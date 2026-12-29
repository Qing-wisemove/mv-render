"""Where the violin plays: rose lamps on the black lake, lit by the bow, and two bare old rose trees which close over the player.
Every note sends the light further out. As the violin loses its petals the lamps go out again, the far ones first, and it is dark when the song begins."""
from wind import *
from functools import lru_cache
import flora
from flora import unit
@lru_cache(None)
def field():
    n=2300;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9301)
    r=2.6+58.*a**1.75;th=pi*(1.5+1.02*(b*2-1)+.05*X)                          # a fan which opens away from the audience
    P=np.stack([r*np.cos(th)*1.15,0*r,r*np.sin(th)*.92+1.2],1)
    front=(b>.90)&(a<.35);P[front,2]=2.+5.5*d[front]*a[front]/.35;P[front,0]=(c[front]-.5)*11.
    gap=.28+.012*r;keep=np.ones(n,bool)
    for k in range(1,n):                                                      # nobody sets two lamps on top of each other
        q=((P[:k][keep[:k]]-P[k])**2).sum(1);keep[k]=len(q)==0 or q.min()>gap[k]**2
    P=P[keep];r=np.hypot(P[:,0],P[:,2]);o=np.argsort(r);return P[o],r[o]
def glow(t):
    """0..1 for every lamp, with a flare when it catches and a wave of light on each note."""
    import overture as o
    P,r=field();n=len(P);(a,b,c,d,e,f,*_),_r=seeds(n,9302);N=o.NOTES[:,0];q=np.arange(n)/(n-1.)
    k=np.clip((q**.62*13.).astype(int),0,13);on=N[k]+.045*r+.30*a
    off=mix(23.35,17.9,np.clip((r-2.6)/34.,0,1)**.55)+.55*(b-.5)
    lit=S(0.,.22,t-on)*S(.38,0.,t-off);flare=1.4*np.exp(-np.maximum(0,t-on)/.35)*(t>on)
    d_=t-N;d_=d_[(d_>=0)&(d_<3.2)];wave=sum((np.exp(-((r-9.*x-1.)/1.5)**2)*np.exp(-.9*x) for x in d_),0*r)
    return lit*(1.+flare+.75*wave)*(.88+.12*np.sin(9.*t*(.7+.6*c)+tau*d)),lit
def lamps(s,t):
    P,r=field();n=len(P);L,lit=glow(t);(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9303)
    P=P+np.stack([.05*np.sin(.5*t+tau*a),.030+.010*np.sin(1.3*t+tau*b),.05*np.cos(.43*t+tau*c)],1)
    far=np.linalg.norm(P-s.eye,axis=1);near=S(.9,1.7,far);size=(.062+.018*d)*near*(1.+.012*np.maximum(0,far-8.))
    birth=S(0.,1.,(t-2.2-.02*r)/1.);size=size*birth
    m=min(n,520);ix=np.argsort(far)[:m]                                      # near ones are little roses, open round a flame
    for q in range(5):
        th=tau*(q/5.+a[ix]);R=np.stack([np.cos(th),0*th,np.sin(th)],1);N_=unit(-R*.75+V(0,.66,0));G=unit(R*.66+V(0,.75,0));
        g_=s.petals(P[ix]+R*(size[ix]*.55)[:,None]+V(0,.6,0)*size[ix][:,None],1,size[ix]*.82,9310+q,rpy=flora.face(N_,G),bright=.30+1.15*np.minimum(L[ix],1.6),spread=.08,metal=.2,close=True)
    fl=np.minimum(L,2.2);g_=s.petals(P+V(0,1.05,0)*size[:,None],8,size*np.where(np.isin(np.arange(n),ix),.42,.80)*S(0.,.25,lit),9320,rpy=(np.arctan2(s.eye[0]-P[:,0],s.eye[2]-P[:,2]),.10+0*a,.12*np.sin(5*t+tau*b)),bright=1.4+2.3*fl,spread=.1,metal=.1,close=True)
    k=fl>.02
    s.fog.append(np.column_stack([P+V(0,1.1,0)*size[:,None],size*(3.3+.02*far),2.+0*a,np.clip(.50*fl,0,1.)*birth])[k])
@lru_cache(None)
def mirrorfield():
    n=5200;(a,b,c,d,*_),(X,Y,Z,_)=seeds(n,9390);r=.7+44.*a**1.9;th=pi*(1.5+1.06*(b*2-1));front=c<.22;P=np.stack([r*np.cos(th)*1.2,0*r,r*np.sin(th)*.95+.9],1);P[front]=np.stack([(b[front]-.5)*7.5,0*a[front],.4+3.4*a[front]],1);return P,np.hypot(P[:,0]-.1,P[:,2]-.2)
def strokes(s,t):
    """What the bow draws from the strings falls on the lake as gold: a fine rain under the bow, and from every note one ring of light which runs out over the water."""
    import overture as o,tones
    P,r=mirrorfield();N=o.NOTES[:,0];d=t-N;d=d[(d>=0)&(d<6.5)];hold=float(S(3.2,4.4,t)*S(24.,21.,t));amp=0*r
    for x in d:
        R=.35+4.6*x**.92;amp+=.9*np.exp(-((r-R)/(.30+.16*x))**2)*np.exp(-.42*x)*(1-.35*np.sin(3.*np.arctan2(P[:,2],P[:,0])+2*x)**2)
    path=np.exp(-(P[:,0]/(.9+.16*r))**2)*np.exp(-.030*r)*.30                 # and a quiet path of light towards us
    tones.glitter(s,t,P,(amp+path)*hold,9395)
    tones.filigree(s,t,(.05,0.,.35),d,9396,1.25*hold,1.15)
    for x in d:
        if x<3.2:s.ring(.05,.35,x,.55*hold)
    n=520;(a,b,c,e,f,g,*_),(X,Y,Z,_)=seeds(n,9398);per=1.5+.9*e;age=((t/per+a)%1.)*per;born=t-age;k=np.clip(np.searchsorted(N,born,'right')-1,0,len(N)-1);live=np.exp(-2.2*np.maximum(0.,born-N[k]))*(born>N[0])*(born<23.);y=1.34-.10*age-.62*age**2
    Q=np.stack([-.10+.30*X*(.3+.5*age)+.10*np.sin(3*age+tau*b),y+.10*Y,.26+.20*Z*(.4+.6*age)],1);s.petals(Q,8,.0075*(.5+c)*live*S(0.,.08,age)*(y>.01),9399,spin=5.,bright=3.4,spread=.1,close=True)
def branch(s,t):
    """The branch of the film, in the size the hands have here. It stands beside the player with the last petal it will keep."""
    import cane,verse,overture as o
    k=float(S(2.1,3.9,t))
    if k<=.01:return
    w=cane.draw(s,V(2.42,-.03,-1.75),V(1.56,2.06,-1.35),V(-1.,0.,.25),bright=.92,grow=k if k<1 else 1.)
    if k>=1:
        H=w(1.)[0];n=len(s.groups[0]);sw=.05*sin(1.1*t);verse.last(s,sw,at=V(0,0,0));g=s.groups[0][-1];g[:,:3]=H+1.42*g[:,:3];g[:,3]*=1.42*float(S(3.9,4.6,t))
def mist(s,t):
    n=46;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,9360);x=((a+.006*t*(1+b))%1.-.5)*64.;z=-14.-30.*c;k=S(2.,5.,t)
    s.fog.append(np.column_stack([x,.7+1.6*d*d,z,4.+4.*e,.35+.5*f,(.030+.035*g)*k*S(0.,.12,(x/64.+.5))*S(1.,.88,(x/64.+.5))]))
def build(s,t):
    if getattr(s,'fog',None) is None:s.fog=[]
    import tones;tones.tone(s,'silver');mist(s,t);branch(s,t);strokes(s,t);s.galaxy=max(s.galaxy,.85);s.city=min(s.city,.12);s.aurora=1.05*float(S(3.3,7.,t)*S(23.8,21.5,t))
