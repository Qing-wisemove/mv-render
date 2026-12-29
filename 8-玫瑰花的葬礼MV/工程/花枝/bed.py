"""Every rose of the glass house, as one table. Life runs from 0 (closed, brown) to 1 (in full bloom)."""
from wind import *
import corolla,house,flora
from flora import unit
@lru_cache(None)
def plants():
    """x y z, normal, radius, key"""
    rng=np.random.default_rng(31);R=[]
    for k in range(17):
        z=house.Z0-house.BAY*k
        if z<house.Z1:break
        for sd in (-1,1):
            for u in (.07,.155,.235,.315,.40,.475,.555,.64,.73,.82,.92):
                if rng.random()<.10:continue
                u=u+rng.uniform(-.022,.022);x,y=house.section(u);x2,y2=house.section(min(1.,u+.02));d=np.array([-(y2-y),(x2-x)]);d/=np.linalg.norm(d)+1e-9
                r=rng.uniform(.13,.25)*(1.15 if u<.42 else .95);nn=np.array([sd*d[0],d[1],rng.uniform(.30,.85)])+rng.normal(0,.16,3)
                R.append((sd*(float(x)-.13),float(y)-.03,z+rng.uniform(.02,.17),*(nn/np.linalg.norm(nn)),r,rng.integers(20,90)))
        if k<16:
            for sd in (-1,1):
                for j in range(6):                       # swags between the ribs
                    v=(j+.5)/6;x,y=house.section(.355);R.append((sd*(float(x)-.10),float(y)-.10-.52*4*v*(1-v)*rng.uniform(.85,1.1),z-house.BAY*v,-sd*.75,rng.uniform(-.25,.2),rng.uniform(.4,.8),rng.uniform(.085,.15),rng.integers(20,90)))
                for j in range(3):                       # along the low wall
                    v=(j+rng.uniform(.2,.8))/3;R.append((sd*(house.W-rng.uniform(-.02,.14)),.50+rng.uniform(0,.16),z-house.BAY*v,-sd*rng.uniform(.2,.6),.8,rng.uniform(.1,.6),rng.uniform(.14,.27),rng.integers(20,90)))
    R=np.array(R,float);R[:,3:6]/=np.linalg.norm(R[:,3:6],axis=1)[:,None];return R
@lru_cache(None)
def table():
    """All petals of all roses in one array, and which rose each belongs to."""
    P=plants();G=[];who=[]
    for i,p in enumerate(P):
        N=int(round(np.interp(p[6],[.08,.26],[13,22])));t=corolla._petals(N,int(p[7]));g=np.empty((len(t),12))
        g[:,:3]=p[:3];g[:,3]=p[6];g[:,4]=np.arctan2(p[3],p[5]);g[:,5]=np.arcsin(p[4]);g[:,6]=t[:,0]+i*1.3;g[:,7]=1.;g[:,8]=t[:,1];g[:,9]=t[:,2];g[:,10]=-t[:,3];g[-1,10]=-63.;g[:,11]=.5
        G.append(g);who+=[i]*len(t)
    # two or three leaves behind every flower
    rng=np.random.default_rng(8);L=[];lw=[]
    for i,p in enumerate(P):
        n=p[3:6];X=np.cross(n,[.1,1,.2]);X/=np.linalg.norm(X);Y=np.cross(n,X)
        for j in range(2 if p[6]<.15 else 3):
            a=rng.uniform(0,tau);d=cos(a)*X+sin(a)*Y;c=p[:3]+d*p[6]*1.05-n*p[6]*.25;az,el,ro=flora.face((n+d*.35)[None],(d-.1*n)[None])
            L.append((*c,p[6]*rng.uniform(.55,.85),az[0],el[0],ro[0],5.,rng.random(),rng.uniform(.7,1.1),flora.code_(.50),3.));lw.append(i)
    return np.concatenate(G).astype('f4'),np.array(who),np.array(L,'f4'),np.array(lw)
def grow(s,life,glow=0.,sway=0.):
    """life and glow per rose. In the present there is no house on the lake: it is grown in the reflection only, and there it is still in flower."""
    if not memory(s.t) and np.mean(life)<.5:
        s.mirage=1.;s.house=60.
        if getattr(s,'under',None) is None:s.under=[]
        if s.under:return
        import types
        q=types.SimpleNamespace(eye=np.asarray(s.eye,float)*(1,-1,1),at=np.asarray(s.at,float)*(1,-1,1),fov=min(110.,s.fov+14.),t=s.t,groups=[[],[]]);_grow(q,1.,0.,1.);s.under+=q.groups[0];return
    _grow(s,life,glow,sway)
def memory(t):return 37.7<=t<44.345 or 61.01<=t<73.616 or 119.39<=t<143.87
def _grow(s,life,glow=0.,sway=0.):
    P=plants();G,w,Lf,lw=table();life=np.broadcast_to(life,(len(P),));glow=np.broadcast_to(glow,(len(P),))
    f=unit(np.asarray(s.at)-np.asarray(s.eye))[0];d=(P[:,:3]-s.eye)@f;off=np.linalg.norm(P[:,:3]-s.eye-d[:,None]*f,axis=1);see=(d>-.4)&(d<30.)&(off<1.6+1.9*np.tan(np.radians(s.fov*.5))*np.maximum(d,0)*1.15)
    k=see[w];g=G[k].copy();i=w[k];l=life[i];q=glow[i]
    g[:,3]*=(.56+.44*l)+.40*q;g[:,9]*=.085+.92*l+1.75*q;g[:,11]=.39+.16*np.clip(.02+.98*l+.62*q,0,1);g[:,6]+=.05*s.t*l+.25*l
    g[:,5]-=(1-l)*(1-.8*np.minimum(1,q))*.55                                      # dead heads nod
    s.groups[0].append(g)
    k=see[lw];g=Lf[k].copy();l=life[lw[k]];g[:,7]=6.-l;g[:,3]*=.72+.28*l;g[:,9]*=.45+.55*l;s.groups[0].append(g)
