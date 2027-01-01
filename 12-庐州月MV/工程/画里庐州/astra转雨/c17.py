"""梨花雨  ·  96 frames, 24 fps. One Blender unit here is a centimetre.
blender -b -t 3 -P c17.py -- OUTDIR WIDTH SAMPLES 0,10,20,95 CPU
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
N = 96
OUT=os.path.abspath(OUT)
S.render.fps = FPS
FOG = (.018,.055,.073)
FK,FLOW,FH = .00055,0,1
exec(open(os.path.join(here,'ye.py'),encoding='utf-8').read())
exec(open(os.path.join(here,'yu.py'),encoding='utf-8').read())
from math import sin,cos,pi,tau,exp,sqrt,radians
from functools import lru_cache
A=np.asarray
Z=A((0.,0.,1.))
X=A((1.,0.,0.))
Y=A((0.,1.,0.))
GRAV=981.
SHUTTER=.30
rng=np.random.default_rng(1717)
def unit(v):
    return v / (np.linalg.norm(v, axis=-1,keepdims=True)+1.e-12)
def axes(n):
    a=unit(np.cross(n,X if abs(n[0])<.8 else Y))
    return a,np.cross(n,a)
def dots(q): return A(q)[...,None]
def cub(a,b,c,d,t):
    t=dots(t)
    return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def hang(o,pa):
    if pa is not None:o.parent=pa
    return o
def root(name,p,pa=None):
    o=hang(link(bpy.data.objects.new(name,None)),pa)
    o.location=p
    return o
def skin(B,m,name,pa=None):
    if not B.n:return None
    return hang(B.done(m,True,name),pa)
def frame(n): return np.stack((*axes(n),n),1)
def uvball(n,j):
    a=np.linspace(0,tau,n,endpoint=False)[:,None]
    b=np.linspace(-pi/2,pi/2,j)[None,:]
    return np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)+0*a],-1)
def oval(B,c,d,n=12,j=9,ax=None):
    v=uvball(n,j)*d
    if ax is not None:v=v@ax.T
    B.grid(v+c,True)

# A blade bends as a cantilever. Each mode receives velocity impulses.
# x''+2*b*x'+(w*w+b*b)*x = 0 between impulses, w the damped frequency.
def spring(t,hz,b):
    if t<=0:return 0.
    w=tau*hz
    return exp(-b*t)*sin(w*t)/w
# bloom, petal, arrival in frames, separation, drop radius, impulse, initial/final rim coordinate
EVENTS=[(0,0,10.95,22.785,.187,10.6,.095,-.56),
        (2,4,28.98,36.74,.112,8.0,1.06,-.12),
        (1,4,42.96,53.75,.166,11.,-.81,.16),
        (4,0,59.95,65.75,.146,10.,.44,-.30),
        (0,4,68.95,79.76,.135,9.,-.13,.48),
        (3,0,86.98,93.73,.145,10.,-.98,-.40)]
HAND={(i,j):ev for ev in EVENTS for i,j in [ev[:2]]}
def flex(ev,t):
    dt=t-ev[2]/FPS
    return ev[5]*spring(dt,5.05,9.4)-1.25*spring(t-ev[3]/FPS,6.,10)
def stem_bend(i,t):
    return sum(v*spring(t-f/FPS,3.35,5.9)*.113 - .28*spring(t-g/FPS,3.3,6.)
               for k,j,f,g,r,v,a,b in EVENTS if k==i)
def twig_bend(t):
    return (.0034*sin(t*2.34-.4)+.0012*sin(t*5.7)+
            sum((.12+.008*v)*spring(t-f/FPS,2.35,4.4)
                -.078*spring(t-g/FPS,2.35,4.4) for i,j,f,g,r,v,a,b in EVENTS))

# Wet surfaces. The striae use the coordinates of the petal itself, also when flexing.
def blossom_mat():
    m=M('月白 · 薄瓣')
    u,v,z=m.xyz('UV')
    small=m.noise(28,(.21,1,1),3,'UV',.23)
    veins=m.noise(16,(.16,1,1),4,'UV',.34)
    blot=m.noise(4,d=3,kind='UV')
    r=m.n('NewGeometry').outputs['Random Per Island']
    base=m.ramp(m.add(u,m.mul(m.sub(veins,.5),.17)),
        (.025,(.19,.31,.107)),(.185,(.62,.687,.40)),(.46,(.90,.91,.82)),(.95,(.99,.99,.975)))
    # thin as wet mulberry paper: the light goes through, the surface itself is dull, fine veins fork from the claw,
    # tiny creases run between them, and only where rain has spread does it shine
    dv=m.sub(v,.5);fan=m.n('Math',{0:dv,1:m.add(.20,m.mul(u,.62))},operation='DIVIDE').outputs[0]
    f1=m.n('TexNoise',{'Vector':m.n('CombineXYZ',{0:m.mul(fan,34.),1:m.mul(u,1.1),2:m.mul(r,9.)}).outputs[0],'Scale':1.,'Detail':5.,'Distortion':.25}).outputs[0]
    f2=m.n('TexNoise',{'Vector':m.n('CombineXYZ',{0:m.mul(fan,92.),1:m.mul(u,2.6),2:m.mul(r,5.)}).outputs[0],'Scale':1.,'Detail':3.}).outputs[0]
    cr=m.n('TexNoise',{'Vector':m.n('CombineXYZ',{0:m.mul(u,13.),1:m.mul(v,10.),2:m.mul(r,7.)}).outputs[0],'Scale':1.,'Detail':6.,'Distortion':1.3}).outputs[0]
    line=m.mul(m.step(m.mt('ABSOLUTE',m.sub(f1,.5)),.045,.0),m.step(u,.98,.35));fine=m.mul(m.step(m.mt('ABSOLUTE',m.sub(f2,.5)),.05,.0),m.step(u,1.,.55))
    white=m.ramp(m.add(u,m.mul(m.sub(f1,.5),.12)),(.02,(.30,.38,.17)),(.15,(.74,.78,.60)),(.34,(.90,.90,.875)),(.95,(.955,.95,.95)))
    pale=m.mix(m.mul(line,.30),white,(.70,.725,.74));pale=m.mix(m.mul(fine,.14),pale,(.74,.76,.78));pale=m.mix(m.mul(m.step(cr,.42,.66),.10),pale,(.78,.80,.84))
    nor=m.bump(m.add(m.mul(cr,1.),m.add(m.mul(f1,.55),m.mul(f2,.25))),.62,.017)
    wet=m.step(m.add(blot,m.mul(m.sub(small,.5),.35)),.56,.70)
    tr=m.n('BsdfTranslucent',{'Color':m.mix(m.mul(line,.45),m.mix(.35,white,(.97,.97,.93)),(.62,.68,.66)),'Normal':nor}).outputs[0]
    surf=m.bsdf(pale,m.sub(.70,m.mul(wet,.34)),nor,m.add(.10,m.mul(wet,.16)),**{'Coat Weight':m.mul(wet,.20),'Coat Roughness':.13,'Coat IOR':1.33,'Sheen Weight':.10,'Sheen Roughness':.5})
    body=m.mixsh(m.add(.50,m.mul(r,.10)),surf,tr);rimthin=m.mul(m.step(u,.55,1.),.13)
    return m.out(m.mixsh(rimthin,body,m.n('BsdfTransparent',{'Color':(.96,.97,.98)}).outputs[0]))
PETAL=blossom_mat()
m=M('露水 · 双界面 1.333')
water=m.n('BsdfGlass',{'Color':(.955,.992,.992),'Roughness':.004,'IOR':1.333},distribution='GGX').outputs[0]
# A very fine, reflected rim on the moving water. The clear interior
# still uses the two physical refractions of the glass closure.
normal=m.n('NewGeometry').outputs['Normal']
nz=m.n('SeparateXYZ',{0:normal}).outputs[2]
face=m.n('LayerWeight',{0:.5}).outputs['Facing']
rimlight=m.mul(m.mt('POWER',face,3.),m.step(nz,-.18,-.82))
water=m.n('AddShader',{0:water,1:m.n('Emission',{0:(.63,.92,.99),1:m.mul(.55,rimlight)}).outputs[0]}).outputs[0]
WATER=m.out(m.mixsh(m.n('LightPath').outputs['Is Shadow Ray'],water,
                    m.n('BsdfTransparent',{0:(.58,.72,.78)}).outputs[0]))
WATER.cycles.emission_sampling='NONE'
def glaze(name,a,b,s,rough,d=.003,st=(1,1,1),gl=.22):
    m=M(name);grain=m.noise(s,st,d=4,dist=.32);micro=m.noise(7*s,st,d=3)
    c=m.ramp(grain,(.28,a),(.69,b))
    return m.out(m.bsdf(c,m.add(rough,m.mul(micro,.11)),m.bump(m.add(grain,m.mul(.38,micro)),.44,d),
        .37,**{'Coat Weight':gl,'Coat Roughness':.18,'Coat IOR':1.333}))
BARK=glaze('浸透的梨枝',(.013,.006,.006),(.136,.067,.042),6,.28,.044,(.21,1,1),.32)
NODE=glaze('芽鳞',(.061,.016,.009),(.24,.084,.029),11,.30,.008)
GREEN=glaze('花梗',(.076,.115,.021),(.30,.42,.11),14,.30)
FIL=glaze('花丝',(.51,.50,.25),(.98,.91,.65),28,.30,.0006)
POLLEN=glaze('绀红花药',(.058,.002,.016),(.39,.026,.058),36,.28,.0018)
STIGMA=glaze('柱头',(.26,.29,.045),(.78,.66,.15),21,.26)
MIDRIB=glaze('叶脉',(.085,.14,.066),(.34,.40,.21),12,.32)
m=M('新叶 · 湿')
f1=m.noise(3.,d=5);f2=m.noise(29,d=4)
base=m.ramp(m.add(m.mul(f1,.8),m.mul(f2,.2)),(.27,(.047,.081,.048)),(.56,(.132,.222,.112)),(.72,(.28,.36,.178)))
thin=m.add(.32,m.mul(m.n('ObjectInfo').outputs['Random'],.34))
LEAF=m.out(m.mixsh(thin,m.bsdf(base,.286,m.bump(f2,.35,.004),.32,**{'Coat Weight':.19,'Coat Roughness':.16}),
                   m.n('BsdfTranslucent',{'Color':m.mix(.21,base,(.38,.47,.20))}).outputs[0]))
budwhite=glaze('待放',(.51,.57,.29),(.94,.91,.77),5,.33)

# All coordinates of the flowering spur are relative to the same hinge in the wood.
PIVOT=A((-10.4,2.65,-3.52))
BRANCH=root('梨枝 · 弯曲支点',PIVOT)
SPRAY=root('花簇',-PIVOT,BRANCH)
def woodline(points,radii,pa=SPRAY,sides=22,knots=True):
    # Catmull-Rom centreline, parallel transported section with fine ridges.
    p=A(points);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    t=np.linspace(0,1,11,endpoint=False)[:,None];C=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        C.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    C=np.vstack(C+[p[-1:]]);s=np.arange(len(C))/11
    rr=np.interp(s,np.arange(len(p)),radii)
    rr*=1+.04*fb(s*3.2,int(rng.integers(2000)),4)+.038*np.sin(21*s)
    T=unit(np.gradient(C,axis=0));U=[axes(T[0])[0]]
    for n in T[1:]:U.append(unit(U[-1]-n*(n@U[-1])))
    U=A(U);V=np.cross(T,U);a=np.linspace(0,tau,sides,endpoint=False)[:,None]
    w=rr*(1+.039*np.cos(a*5+.65*s)+.018*np.cos(a*9-.52*s)+.019*np.cos(3*a+s))
    section=C+dots(w)*(U*dots(np.cos(a))+V*dots(np.sin(a)))
    B=Bag();B.grid(section,True)
    B.grid(np.stack([section[:,-1],np.broadcast_to(C[-1],(sides,3))],1),True)
    skin(B,BARK,'骨枝',pa)
    B=Bag();D=Bag()
    for k in range(1,len(p)-1):
        if not knots:break
        ix=k*11
        for off in range(-2,3):
            r=rr[ix];c=C[ix]+T[ix]*r*.28*off
            oval(B,c,(r*1.09,r*1.08,r*.28),15,7,np.stack([U[ix],V[ix],T[ix]],1))
    for k in range(int(np.sum(np.linalg.norm(np.diff(C,axis=0),axis=1))*5)):
        j=int(rng.integers(1,len(C)-1));az=rng.uniform(-pi,pi)
        n=U[j]*cos(az)+V[j]*sin(az);r=min(rng.uniform(.014,.065),.6*rr[j])
        oval(D,C[j]+n*(rr[j]+.18*r),(r,r*1.13,.86*r),10,7,frame(n))
    skin(B,NODE,'环痕',pa);skin(D,WATER,'枝上宿雨',pa)

woodline([(-31,5,-8.2),(-17,3.6,-5.5),PIVOT,(-7,2.,-2.7),(-4.98,1.73,-1.42),
          (-3.7,1.36,-1.02),(-1.56,1.,-.41),(-.76,1.23,-.13),(1.06,1.71,.08),
          (2.7,1.92,.82),(3.47,2.15,1.0),(5.2,2.6,1.72),(6.,2.37,2.27)],
         [.61,.50,.38,.34,.29,.26,.218,.19,.15,.128,.106,.076,.042])
woodline([(-1.55,1,-.41),(-1.27,.62,-.07),(-1.28,.5,.23)], [.16,.134,.107])
woodline([(-4.98,1.73,-1.42),(-4.99,1.6,.04),(-5.67,1.18,1.31),(-5.49,1.,2.7),
          (-5.78,1.23,3.6)], [.2,.133,.098,.07,.036])
woodline([(2.7,1.92,.82),(2.49,1.7,1.4),(2.03,1.66,2.25),(2.17,1.68,2.82)],[.102,.078,.063,.033])

class Blade:
    def __init__(self,i,j,rad,angle,axis,right,up,op,pa):
        self.ev=HAND.get((i,j))
        a=angle+rng.normal(0,.046)
        self.L=rad*rng.uniform(.94,1.065)
        self.w=rng.uniform(.341,.385)
        self.N=axis
        self.U=right*cos(a)+up*sin(a)
        self.V=up*cos(a)-right*sin(a)
        self.lift=op+rng.normal(.0,.074);self.tw=rng.uniform(-.19,.19)
        self.ph=rng.uniform(0,tau);self.bias=rng.uniform(-.046,.046)
        self.curl=rng.uniform(.117,.17)
        self.parent=pa
        ns,nv=(43,33) if i<3 else (26,19)
        u,v=np.meshgrid(.5-.49999*np.cos(np.linspace(0,pi,ns)),np.linspace(-1,1,nv),indexing='ij')
        self.base,self.mode=self.sample(u,v)
        uv=np.stack((u,.5+.5*v),-1)
        self.obj=hang(gridmesh(self.base,PETAL,uv,name='梨花 · 瓣'),pa)
        self.beads=[]
        B=Bag();weights=[]
        for k in range(int(rng.integers(9,23))):
            s,h=rng.uniform(.21,.957),rng.uniform(-.98,.98)
            r=(.014+.075*rng.random()**3)*self.L/1.5
            if k==0:r+=.045
            c,d=self.sample(s,h)
            normal=unit(np.cross(self.sample(s+.0001,h)[0]-c,self.sample(s,h+.0001)[0]-c))
            f=frame(normal);ix=B.n
            oval(B,c+normal*.31*r,(r,r*rng.uniform(.91,1.24),.91*r),14 if r>.03 else 9,10 if r>.03 else 7,f)
            weights.extend([d]*(B.n-ix))
        self.beads=(skin(B,WATER,'叶露 · 随瓣',pa),np.concatenate(B.V),A(weights))
    def sample(self,u,v):
        u=A(u);v=A(v);p=self.ph
        # Round distal rim, short claw, asymmetric rolled margins and a few high flutes.
        span=np.sqrt(np.maximum(.000001,4*u*(1-u)))
        w=self.w*span*(.56+.649*u)
        y=w*v*(1+.037*np.sin(12*u+p+v)) + self.bias*u**1.5
        x=.079+.92*u + (.012*np.sin(y*29+p)+.006*np.sin(y*61-2*p)+.008*np.cos(10*u+4*v))*u**3
        h=(.035+.166*u+self.lift*u**1.91+.052*np.sin(pi*u)
           +self.curl*(v*span)**2*(.31+.77*u)+self.tw*y*u
           +.009*np.sin(17*y+p+u*4)*u+.0025*np.cos(42*y-p+u*3)*u**1.9
           +.041*np.cos(9*u+4*y+p)*u
           +np.clip((np.abs(v)-.52)/.48,0,1)**1.5*(.030*np.sin(11*u+2.3*p+1.7*np.sign(v))+.013*np.sin(23*u-p))*u**.7
           +.016*np.sin(19*y+2.4*p+2.*np.sin(5*u))*u**2.2+.007*np.sin(31*y-9*u+p)*u**1.6)
        q=self.L*(dots(x)*self.U+dots(y)*self.V+dots(h)*self.N)
        mode=dots(u*u*(3-u)*.5*(1+.17*v))*(-Z+.14*X-.16*Y-.16*self.U)
        return q,mode
    @lru_cache(maxsize=160)
    def edge_sample(self,a):
        # a=0 at the very tip. Trace either side of the actual mesh boundary.
        u=.5+.49999*cos(a);v=np.sign(a)*min(1.,abs(a)/.011)
        return self.sample(u,v)
    def rim(self,a,bend):
        p,d=self.edge_sample(a)
        return p+bend*d
    def move(self,t):
        b=flex(self.ev,t)
        if getattr(self,'last_bend',0.)==b:return b
        self.last_bend=b
        setco(self.obj,self.base+b*self.mode)
        o,p,d=self.beads;setco(o,p+b*d)
        return b

BLADES={};STEMS=[]
def flower(i,base,centre,axis,rad,rot,op):
    base=A(base);c=A(centre)-base;axis=unit(A(axis))
    fork=root('花梗 · 支点',base,SPRAY);bloom=root('花冠 %d'%i,c,fork)
    STEMS.append((i,fork,base,c))
    right=unit(np.cross(Z,axis));up=np.cross(axis,right)
    B=Bag();a=c-axis*.19
    path=cub(np.zeros(3),.42*c+Z*.16,.87*c-.35*axis,a,np.linspace(0,1,18))
    B.tube(path,np.linspace(.051,.039,18),12)
    oval(B,c-axis*.14,(.172,.172,.235),20,14,frame(axis))
    for j in range(5):
        ang=radians(rot+72*j)
        BLADES[i,j]=Blade(i,j,rad,ang,axis,right,up,op,bloom)
        sg=ang+pi/5;d=right*cos(sg)+up*sin(sg);w=np.cross(axis,d)
        u,v=np.meshgrid(np.linspace(0,1,13),np.linspace(-1,1,7),indexing='ij')
        G=c+d*dots(.10+.393*u)+w*dots(.086*v*(1-u**2)) +axis*dots(-.16+.205*u-.061*u**3+.021*v*v)
        B.grid(G)
    skin(B,GREEN,'萼与花梗',fork)
    B=Bag();oval(B,(0,0,0),(.238,.233,.107),24,13,frame(axis));skin(B,STIGMA,'花心',bloom)
    F=Bag();P=Bag();G=Bag();H=Bag()
    for j in range(24):
        a=j*2.399+rng.normal(0,.12);d=right*cos(a)+up*sin(a)
        v=np.cross(axis,d);sty=j>=19
        w=rng.uniform(.05,.12) if sty else rng.uniform(.224,.492)
        h=(rng.uniform(.54,.68) if sty else rng.uniform(.39,.67)-.23*w)*rad/1.4
        p0=d*(.04 if sty else .106)
        tip=d*w*rad/1.43+axis*h
        path=cub(p0,p0+axis*.19,tip-d*.15-axis*h*.24+v*rng.normal(0,.053),tip,np.linspace(0,1,11))
        (G if sty else F).tube(path,np.linspace(.016,.0096,11)*rad/1.4,7)
        if sty:oval(H,tip,(.024,.023,.019),10,7,frame(axis))
        else:
            # Paired pollen sacs astride the tip of a curved filament.
            b=unit(v+d*rng.normal(0,.48)+axis*rng.normal(0,.48))
            mid=unit(np.cross(d,b));a1=np.stack([np.cross(mid,b),mid,b],1)
            for s in (-1,1):oval(P,tip+mid*(s*.015),(.025,.020,.051),10,8,a1)
    for b,m,n in ((F,FIL,'花丝'),(P,POLLEN,'双室花药'),(G,GREEN,'花柱'),(H,STIGMA,'柱头')):skin(b,m,n,bloom)
flower(0,(-1.29,.52,.12),(0,0,0),(.175,-.889,.409),1.399,-52,.118)
flower(1,(1.04,1.69,.08),(2.69,.39,.96),(-.52,-.70,.53),1.31,-29,.20)
flower(2,(-1.31,.53,.18),(-2.62,.66,.60),(-.68,-.40,.72),1.18,-17,.26)
flower(3,(-5.49,1.,2.64),(-4.59,.33,3.21),(.34,-.77,.56),1.31,-50,.17)
flower(4,(5.21,2.61,1.72),(5.95,1.79,2.44),(.29,-.86,.58),1.19,-64,.13)
flower(5,(2.04,1.68,2.21),(1.38,1.38,3.01),(-.51,-.24,.83),1.15,13,.28)
flower(6,(-5.64,1.17,1.29),(-6.84,.83,1.8),(-.46,-.58,.68),1.25,-43,.23)


# Petioles, finely serrated laminae, and buds in several stages of opening.
def leaf(p,end,width,face,bow=.15,roll=.25):
    p=A(p);d=A(end)-p;u=unit(d);v=unit(np.cross(face,u));n=np.cross(u,v)
    ph=rng.uniform(0,tau)
    def surface(t,h):
        t=A(t);h=A(h)
        side=roll*(t-.25)
        a=np.cos(side);b=np.sin(side);w=.412*width
        saw=1.-.053*(t*23%1.)**2*abs(h)**4
        k=w*np.maximum(0,np.sin(pi*(np.maximum(t,.105)-.105)/.895))**.81*(1.24-.51*t)
        y=k*h*saw
        z=k*(.28*abs(h)**.74-.195*h*h+.034*np.cos(37*t-5*abs(h))*h*h)
        return p+dots(t)*d+dots(w*.135*np.sin(pi*t)+a*y-b*z)*v+dots(b*y+a*z+bow*np.sin(pi*t))*n
    t,h=np.meshgrid(np.linspace(.106,.9999,93),np.linspace(-1,1,15),indexing='ij')
    hang(gridmesh(surface(t,h),LEAF,name='锯齿 · 新叶'),SPRAY)
    B=Bag();G=Bag();ts=np.linspace(0,1,32)
    B.tube(surface(ts,ts*0)+.006*n,.023*(1-ts)**1.4+.002,7)
    for s in (-1,1):
        for j in range(6):
            a=.20+.107*j+rng.uniform(-.025,.025);t=np.linspace(0,1,9)
            B.tube(surface(a+(.18*t+.07*t**2)*(1-.65*a),s*t*.93)+.002*n,np.linspace(.007,.001,9),5)
    for k in range(16):
        c=surface(rng.uniform(.21,.9),rng.uniform(-.88,.88))
        r=.013+.053*rng.random()**3
        oval(G,c+n*.18*r,(r,r,.82*r),10,7,frame(n))
    skin(B,MIDRIB,'叶筋',SPRAY);skin(G,WATER,'叶上雨',SPRAY)
def bud(base,c,n,w):
    n=unit(A(n));c=A(c);base=A(base)
    u,v=axes(n);B=Bag();P=Bag();D=Bag()
    B.tube(cub(base,base+.35*(c-base)+Z*.12,c-n*w*1.4,c,np.linspace(0,1,14)),np.linspace(.038,.028,14),8)
    oval(P,c+n*.18*w,(.77*w,.77*w,1.01*w),18,11,frame(n))
    oval(B,c-n*.58*w,(.77*w,.77*w,.52*w),14,9,frame(n))
    for j in range(5):
        a=j*tau/5;d=u*cos(a)+v*sin(a);b=np.cross(n,d)
        t,h=np.meshgrid(np.linspace(0,1,18),np.linspace(-1,1,10),indexing='ij')
        phi=h*.8+.39*t
        ang=pi*(t*.74-.3)
        dist=(1-.08*h**2)*np.cos(ang)*(.89+.19*t)
        P.grid(c+w*(dots(dist*np.cos(phi))*d+dots(dist*np.sin(phi))*b+dots(.19+np.sin(ang)*1.09-.21*t*h*h)*n))
        B.grid(c+w*(dots(.49+.50*np.sin(2.31*t)-.14*h*h)*d+dots(h*(1-t)*.46)*b+dots(-.88+1.24*t)*n))
    for i in range(8):
        a=rng.uniform(0,tau);g=rng.uniform(-.7,.9)
        oval(D,c+w*((u*cos(a)+v*sin(a))*.936*cos(g)+n*(.17+sin(g))),(w*rng.uniform(.064,.126),)*3)
    skin(P,budwhite,'半开',SPRAY);skin(B,GREEN,'宿萼',SPRAY);skin(D,WATER,'蕾上雨',SPRAY)
leaf((-1.32,.58,.16),(-2.16,.12,-1.39),.88,(.25,-.8,.5),.17,-.62)
leaf((-1.31,.54,.21),(-2.19,1.2,1.84),.98,(-.6,-.5,.6),.09,.55)
leaf((1.06,1.73,.12),(3.09,.88,-1.17),.81,(.1,-.9,.51),.18,.69)
leaf((1.1,1.67,.15),(.35,1.52,1.23),.75,(.52,-.58,.55),-.26,.88)
leaf((2.53,1.69,1.31),(4.43,1.12,2.38),.83,(-.20,-.28,.84),.30)
leaf((5.22,2.61,1.74),(6.52,1.24,.72),.97,(.16,-.86,.55),.30,.83)
leaf((2.03,1.65,2.26),(3.53,1.42,3.59),.68,(.21,-.81,.65),.17,.63)
leaf((-5.65,1.16,1.26),(-4.06,.97,1.75),.69,(-.06,-.91,.55),.11)
leaf((-5.46,1.,2.69),(-6.94,1.78,3.81),.80,(-.27,-.61,.64),.10,-.69)
leaf((-4.99,1.58,.0),(-5.95,.29,-1.22),.99,(.14,-.81,.81),.36,.90)
bud((-1.29,.51,.23),(-1.57,-.06,.87),(-.27,-.55,.79),.355)
bud((-1.27,.56,.2),(-.91,.29,1.44),(-.28,-.05,.91),.244)
bud((2.49,1.67,1.44),(3.52,1.04,2.16),(.65,-.24,.72),.284)
bud((6.,2.37,2.27),(7.43,2.36,3.47),(.69,-.18,.65),.306)
bud((2.17,1.68,2.82),(2.31,1.06,3.66),(.24,-.55,.8),.38)
bud((-5.78,1.23,3.6),(-5.84,1.09,4.23),(-.34,-.15,.85),.301)
bud((-4.97,1.62,-.03),(-4.33,.92,.41),(.61,-.43,.8),.369)

# A secondary spur comes slowly into view below the plane of focus.
woodline([(-7.,2.,-2.7),(-6.41,1.22,-2.84),(-6.16,.83,-3.21),
          (-5.22,.14,-3.62),(-4.38,-.37,-3.51)],[.172,.124,.106,.076,.048])

flower(7,(-6.14,.87,-3.19),(-6.78,-.25,-3.51),(-.37,-.86,.24),1.13,-65,.21)
flower(8,(-4.44,-.35,-3.52),(-3.67,-1.20,-3.08),(.69,-.59,.39),1.18,-18,.23)

leaf((-6.44,1.24,-2.84),(-5.27,.35,-2.07),.94,(.03,-.82,.55),.26,-.58)
leaf((-5.17,.16,-3.61),(-4.21,.05,-4.85),.74,(-.40,-.84,.13),.19,.87)

bud((-5.24,.12,-3.58),(-5.21,-1.13,-3.63),(.38,-.87,.22),.37)


# Meniscus to equator is a pair of tangent-matched cubics. The lower
# hemisphere is circular, including at the pole. Always wind from bottom up.
@lru_cache(maxsize=96)
def pear_profile(n,stretch,pinch):
    a=np.linspace(0,tau,n,endpoint=False)[:,None]
    g=np.linspace(-pi/2,.36,20)
    h=1.46+stretch
    throat=.45*(1.-pinch)+.065
    joint=np.array([throat,h-.088])
    t=np.linspace(0,1,17)[1:]
    lo=cub(A([cos(.36),sin(.36)]),A([cos(.36),sin(.36)])+.46*A([-sin(.36),cos(.36)]),
           joint-A([0.,.32+.12*stretch]),joint,t)
    hi=cub(joint,joint+A([0.,.12]),A([throat+.265,h+.058]),A([0.,h+.29]),t)
    r,z=np.vstack([np.stack([np.cos(g),np.sin(g)],1),lo,hi]).T
    return np.stack([r*np.cos(a),r*np.sin(a),z-h+0*a],-1),1.-ss(.34,h,z)
def pear_shape(n,stretch,pinch,dx=0.):
    shape,weight=pear_profile(n,stretch,pinch)
    q=shape.copy()
    q[...,0]+=weight*dx
    return q
DROPS=[]
def pendant(b,r,a,ev=None):
    B=Bag();B.grid(pear_shape(112 if b==BLADES[0,0] else 36,0,0),True)
    o=skin(B,WATER,'垂珠 · 折射',b.parent)
    DROPS.append((b,r,a,ev,o))
for ev in EVENTS:pendant(BLADES[ev[:2]],ev[4],ev[6],ev)
for i,j,r,a in [(0,3,.095,.83),(0,1,.085,-1.08),(1,0,.097,.09),(2,0,.08,-.85),
                (3,4,.10,.69),(5,3,.117,.72),(6,0,.104,-.41),(4,4,.073,.38),(7,0,.137,-.53),(8,4,.113,.87)]:
    pendant(BLADES[i,j],r,a)
def pendant_at(b,r,a,ev,o,t,bend):
    f=t*FPS;stretch=.0;pinch=.0
    if ev:
        _,_,hit,leave,_,v,a0,a1=ev
        u=max(0.,min(1.,(f-hit)/(leave-hit)))
        a=a0+(a1-a0)*u**1.4
        if f<leave:
            stretch=.1+.2*u+.68*e(leave-2.65,leave,f)
            pinch=e(leave-2.,leave,f)
            r*=((.63 if b==BLADES[0,0] else .50)**3*(1-e(hit,hit+4.,f))+e(hit,hit+4.,f))**(1/3)
        else:
            r*=.16+.12*e(leave,leave+24,f)
    elif r>.095:stretch=.07
    p=b.rim(a,bend)
    setco(o,p+r*pear_shape(112 if b==BLADES[0,0] else 36,stretch,pinch,.08*sin(t*4+a)))
# 天井. The reflected sky and banks also extend outside the camera cone.
def backdrop(o):
    o.scale=(2.,)*3
    o.location=(0.,20.,0.)
m=M('雨夜 · 云层')
x,y,z=m.xyz('Object')
n=m.noise(.0026,(1,.8,1.5),5,'Object',.65)
n2=m.noise(.008,(1.,1.,2.3),4,'Object')
h=m.add(m.step(z,-435,421),m.add(m.mul(m.sub(n,.5),.75),m.mul(m.sub(n2,.5),.26)))
co=m.ramp(h,(.07,(.053,.134,.173)),(.38,(.085,.204,.258)),(.60,(.123,.266,.341)),(.94,(.352,.56,.646)))
def sq(m,x):return m.mul(x,x)
dist=m.mt('SQRT',m.add(sq(m,m.add(x,185)),sq(m,m.sub(z,72))))
co=m.mix(m.mul(m.step(dist,580,12),.84),co,(.41,.68,.74))
# As the sky is seen through water the eye picks up the bright clear
# opening above the eave. The curved glass interfaces trace the image.
SKY=m.out(m.n('Emission',{0:co,1:m.add(.176,m.mul(m.n('LightPath').outputs['Is Transmission Ray'],1.14))}).outputs[0])
SKY.cycles.emission_sampling='NONE'
backdrop(mesh([(-2550,1420,-1200),(2550,1420,-1200),(2550,1420,1800),(-2550,1420,1800)],[(0,1,2,3)],SKY))
def moon_disk(x,y,z,r,c,s):
    m=glowm('散光',c,s);m.cycles.emission_sampling='NONE'
    a=np.arange(48)*tau/48
    o=mesh(np.stack([x+r*np.cos(a),a*0+y,z+r*np.sin(a)],1),[tuple(range(48))],m)
    backdrop(o);o.visible_shadow=False
moon_disk(-185,1418,72,32,(.67,.87,.99),2.3)
# Real silhouettes end below the cloud light, with three depths of mist.
for i in range(3):
    x=np.linspace(-1700,1700,471);y=1310-88*i
    z=-53-30*i+33*fb(x/153+i,70+i)+36*fb(x/260,99+i)+14*fb(x/42,36+i)
    m=M('远山');noise=m.noise(.009,(1,1,2),4,'Object')
    t=m.mul(m.add(m.step(m.xyz('Object')[2],-200,20),noise),.5)
    c=m.mix(t,(.021,.056,.067),(.012,.036,.044))
    mt=m.out(m.n('Emission',{0:m.mix(.55-.19*i,c,(.039,.088,.113)),1:.48}).outputs[0]);mt.cycles.emission_sampling='NONE'
    backdrop(gridmesh(np.stack([np.stack([x,0*x+y,z],1),np.stack([x,x*0+y,0*x-530],1)]),mt))
# The wall runs obliquely away to the left. All setbacks, roof courses and
# falling water share this local frame. The gate has a real recessed opening.
# Physical centimetres. The gallery remains at its original level. The
# lower court and the wall are seen from across it, below the sill.
FLOOR=-333.
GATE=A((712.,1665.,FLOOR))
GX=348.      # centre line in the joinery drawing
JAMB=1.485   # drawing unit in cm, in the plane of the oblique wall
ALONG=unit(X-.035*Y)
OUTWARD=np.cross(ALONG,Z)
PEAR=A((282.,1260.,FLOOR+16.))
def gate_local(x,y):
    x=x-GATE[0];y=y-GATE[1]
    return ((x*ALONG[0]+y*ALONG[1])/JAMB,-(x*OUTWARD[0]+y*OUTWARD[1])/JAMB)
clay=plain('旧瓦',(.008,.013,.014),(.056,.069,.061),.091,.46,.41,.145,fog=(FOG,.00023))
post=wood('桁下',(.009,.004,.004),(.053,.023,.016),2,.067,.46,.47,fog=(FOG,.00042))
m=M('雨蚀石灰')
x,y,z=m.xyz('World')
z=m.sub(m.mul(m.sub(z,FLOOR),1/1.34),164.25)
bloom=m.noise(.026,(1.2,1.2,.9),5,'World',.6)
lime=m.noise(.24,(1,1,.81),4,'World',.45)
runlet=m.noise(.172,(1.,1.,.056),4,'World',.31)
line=m.noise(.54,(1.,1.,.065),3,'World',.2)
erosion=m.add(m.mul(bloom,.58),m.add(m.mul(lime,.21),m.mul(runlet,.21)))
plaster=m.ramp(erosion,(.28,(.14,.15,.126)),(.51,(.428,.447,.371)),(.71,(.67,.68,.596)))
drained=m.step(m.add(m.mul(runlet,.74),m.mul(line,.26)),.485,.719)
drained=m.mul(drained,m.step(m.add(z,m.mul(m.sub(bloom,.5),96)),-150,-62,.17,.88))
plaster=m.mix(drained,plaster,(.091,.109,.082))
damp=m.step(m.add(z,m.add(m.mul(m.sub(bloom,.5),84),m.mul(m.sub(lime,.5),26))),-107,-157)
plaster=m.mix(damp,plaster,(.05,.072,.055))
alga=m.mul(m.step(m.add(m.mul(bloom,.58),m.mul(lime,.42)),.455,.592),m.step(z,-99,-139))
plaster=m.mix(alga,plaster,(.069,.108,.038))
plaster_sh=m.bsdf(plaster,.76,m.bump(m.add(erosion,m.mul(lime,.33)),.46,.39),.17)
wall=m.out(air(m,m.n('AddShader',{0:plaster_sh,1:m.n('Emission',{0:m.mix(.57,plaster,(.16,.26,.267),'MULTIPLY'),1:.21}).outputs[0]}).outputs[0],FOG,.000205))
wall.cycles.emission_sampling='NONE'
m=M('黛瓦 · 水亮')
patina=m.noise(.103,(1.01,.56,1.17),5,'World',.21)
tint=m.ramp(patina,(.28,(.011,.016,.022)),(.54,(.045,.059,.061)),(.71,(.116,.138,.113)))
tint=m.mix(m.step(m.noise(.19,d=3,kind='World'),.584,.755),tint,(.06,.087,.032))
tile=m.out(air(m,m.bsdf(tint,.255,m.bump(patina,.46,.18),.46,
                    **{'Coat Weight':.53,'Coat Roughness':.15}),FOG,.000145))
moss=plain('苔衣',(.016,.032,.009),(.107,.16,.057),.18,.64,.59,.33,fog=(FOG,.00017))
m=M('门扇 · 陈漆')
p=m.noise(.24,(1,1,.066),5,'World',.68)
q=m.noise(.054,(1,1,.31),4,'World',.82)
c=m.ramp(m.add(m.mul(p,.63),m.mul(q,.37)),(.32,(.024,.007,.004)),(.57,(.146,.043,.019)),(.72,(.25,.14,.074)))
c=m.mix(m.step(m.xyz('World')[2],FLOOR+71,FLOOR+7),c,(.025,.018,.012))
door=m.out(air(m,m.bsdf(c,.44,m.bump(p,.4,.23),.28),FOG,.00011))
lintel=wood('门枋',(.024,.011,.008),(.11,.052,.024),0,.16,.39,.4,fog=(FOG,.00013))
stone=plain('门枕石',(.039,.045,.038),(.21,.225,.202),.085,.46,.43,.42,fog=(FOG,.00038))
metal=glaze('旧铜',(.088,.05,.017),(.55,.374,.145),.43,.23,.056)
def RIM(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z)
    x=x-GX
    return GATE+JAMB*(dots(x)*ALONG-dots(y)*OUTWARD)+dots(1.34*(z+164.25))*Z
def block(B,x,y,z,w,d,h):
    p=A([[x+sx*w*.5,y+sy*d*.5,z+sz*h*.5] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)])
    B.add(RIM(*p.T),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
finish=np.random.default_rng(674)
WALLSPILL=[]
masonry,pan,fascia,beam,panels,hinges,sill,lichen=[Bag() for _ in range(8)]
for lo,hi in [(-460.,GX-60.),(GX+60.,1100.)]:
    block(masonry,(lo+hi)*.5,12,-116,hi-lo,22,120)
    block(sill,(lo+hi)*.5,10,-159.,hi-lo,26,13.)
    block(fascia,(lo+hi)*.5,11,-56.,hi-lo,31,6.)
    block(fascia,(lo+hi)*.5,11,-51.9,hi-lo,40,4.4)
for x in (-221.,-33.,147.,553.,770.):
    block(masonry,x,-1,-109.5,14,11,108.)
    block(sill,x,-1,-153.,18,15,22.)
def coping(l,r,front,depth,height,rise,up,spacing):
    # Facing concave pans end below little overlapping half-round covers.
    # Eaves rise only at the gate cheeks, over projecting timber brackets.
    count=round((r-l)/spacing);pitch=(r-l)/count
    def level(x,y):
        end=np.abs(2.*(x-l)/(r-l)-1.)
        return height+up*end**5+rise*(.65*y+.35*y*y)+.66*np.sin(x*.071)
    for side in (1,-1):
        t,h=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,7),indexing='ij')
        a=.5*pi*(t+1.)
        for i in range(count+1):
            x=l+i*pitch
            rad=.223*pitch-.39*h
            xx=x+rad*np.cos(a)
            y=front+depth*(1.-side*(1.03-h))
            z=level(xx,h)+rad*np.sin(a)+1.26
            cap=RIM(xx,y,z)
            pan.grid(cap);pan.grid(np.stack([cap[:,0],cap[:,0]-Z*1.31],1))
            if i==count:continue
            xx=x+.5*pitch*(1.+t)
            y=front+depth*(1.-side*(1.-h))
            top=RIM(xx,y,level(xx,h)+1.77*t*t)
            pan.grid(top);pan.grid(np.stack([top[:,0],top[:,0]-Z*1.26],1))
            if side==1:
                centre=x+.5*pitch
                outlet=RIM(centre,front-.3,level(centre,0)-.69)
                if finish.random()<.38:WALLSPILL.append(outlet)
                if finish.random()<.31:
                    for _ in range(finish.integers(3,9)):
                        oval(lichen,outlet+finish.normal(0,1,3)*(5.,.85,.88),finish.uniform(.7,2.9,3),7,5)
    xx=np.linspace(l-2,r+2,1+count*2)
    pan.tube(RIM(xx,front+depth,level(xx,1.)+2.32),JAMB*(3.45 if up else 2.69),10,True)
coping(-440.,GX-57.,-12.,22.,-49.,8.2,0.,10.6)
coping(GX+57.,936.,-12.,22.,-49.,8.2,0.,10.6)

# Paired, closed, inset plank leaves with a meeting stile, bronze ring pulls,
# threshold, stone shoes, shallow steps and a separate saddle of black tile.
block(fascia,GX,12,-89,129.,6,145)
for sg in (-1,1):
    x=GX+sg*63.
    block(masonry,x+sg*10,9,-83,26,34,164)
    block(sill,x+sg*10,7,-150,30,40,30)
    block(beam,x,-6,-83,10.4,15,149)
    block(sill,x,-9,-148,15,23,23)
    for i in range(7):
        off=4.25+i*8.11
        block(panels,GX+sg*off,finish.uniform(3.,3.84),-87,7.95,5.5,128)
    block(beam,GX+sg*2.45,-1.1,-87,3.5,4.,129.)
    for z in (-30.,-76.,-139.):
        block(beam,GX+sg*30.,-1.85,z,55.,4.,5.5)
        for u in (7.,21.,43.,53.):oval(hinges,RIM(GX+sg*u,-4.,z),(1.55,1.47,1.58),9,6)
    for z in (-47.,-121.):block(fascia,GX+sg*50,-3.,z,16,2.4,3.2)
    x=GX+sg*11.3
    oval(hinges,RIM(x,-3.8,-83.),(4.14,2.41,4.40),11,8)
    a=np.linspace(0,tau,23)
    hinges.tube(RIM(x+3.40*np.cos(a),-6.2,-86.4+3.65*np.sin(a)),1.31,7)
    for i in range(3):
        block(beam,GX+sg*61,-11-4*i,-13+i*4.1,17.+i*9.,23.+9*i,4.6)
block(beam,GX,-5,-18,161.,17,13.)
block(beam,GX,-14,-9,174.,28,6.)
block(fascia,GX,-22,-5.,185.,32,6.)
block(sill,GX,-7,-151,123.,19.,10.)
# The top surfaces of the stone runs catch the sky. Recess the risers
# behind the projecting, worn front arrises of the three steps.
m=M('雨洗门阶')
grain=m.noise(.14,d=5,dist=.68)
pepper=m.noise(.78,d=3)
tone=m.add(m.mul(grain,.74),m.mul(pepper,.26))
face=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Normal']}).outputs[2]
lit=m.step(face,.26,.88)
rock=m.ramp(tone,(.28,(.066,.064,.051)),(.52,(.231,.237,.208)),(.72,(.367,.382,.338)))
rock=m.mix(lit,m.mix(1.,rock,(.37,.39,.39),'MULTIPLY'),rock)
tread=m.out(air(m,m.bsdf(rock,m.sub(.54,m.mul(lit,.23)),m.bump(tone,.41,.32),.39,
          **{'Coat Weight':m.mul(lit,.38),'Coat Roughness':.21}),FOG,.00014))
steps=Bag()
for i in range(3):
    block(steps,GX,-16.-i*18.,-153.-i*4.65,147.+i*11,36.,7.)
    block(steps,GX,-33.8-i*18.,-150.45-i*4.65,148.+i*11,5.8,2.10)
bevel(steps.done(tread,False,'门前三级'),.93,3)
coping(GX-99,GX+99,-41.,49.,-5.,18.,10.6,11.25)
for g,mt,name in [(masonry,wall,'粉墙'),(fascia,clay,'檐口'),(pan,tile,'滴水瓦'),
                  (beam,lintel,'门楣'),(panels,door,'双扇门'),(hinges,metal,'铺首衔环'),
                  (sill,stone,'门阶'),(lichen,moss,'瓦垄间的苔')]:
    obj=g.done(mt,g in (pan,hinges,lichen),name)
    if g in (beam,panels,sill):bevel(obj,.57,2)

# An open-centred old pear. Each fruiting spur is a linked mesh, including
# the short shoot, pedicels, folded leaves, individual cupped petals and eyes.
rng2=np.random.default_rng(412)
m=M('老梨 · 水皮')
furrow=m.noise(.36,(1,1,.091),6,dist=.63)
grain=m.add(m.mul(furrow,.68),m.mul(m.noise(.43,(1,1,.37),5,dist=.43),.32))
black=m.ramp(grain,(.31,(.005,.004,.003)),(.51,(.043,.023,.014)),(.69,(.149,.115,.071)))
farTwig=m.out(air(m,m.bsdf(black,.32,m.bump(grain,.61,.68),.35,
                           **{'Coat Weight':.28,'Coat Roughness':.24}),FOG,.000092))
m=M('树梢 · 月白')
x,y,z=m.xyz('World')
x=m.sub(x,PEAR[0]);y=m.sub(y,PEAR[1]);z=m.sub(z,PEAR[2])
isle=m.n('NewGeometry').outputs['Random Per Island']
age=m.n('ObjectInfo').outputs['Random']
tint=m.add(m.mul(m.noise(.052,d=3,kind='World'),.52),m.add(m.mul(age,.34),m.mul(isle,.14)))
color=m.ramp(tint,(.09,(.31,.42,.37)),(.42,(.71,.80,.756)),(.74,(.965,.978,.912)))
# Part of the western crown lies under the shadow of the gallery. Break
# that shadow up with altitude and the intervening shoots.
shade=m.step(m.add(x,m.add(m.mul(m.sub(z,290.),.53),m.mul(m.sub(tint,.50),132.))),-255.,-43.)
color=m.mix(shade,m.mix(1.,color,(.54,.68,.69),'MULTIPLY'),color)
sh=m.mixsh(.41,m.bsdf(color,.43,spec=.23),m.n('BsdfTranslucent',{'Color':color}).outputs[0])
# Skylight is weaker under the low shelves of blossom, especially on the back limbs.
skyfill=m.mul(m.add(.091,m.mul(m.step(z,114,405),.214)),m.step(y,213,-170,.63,1.))
skyfill=m.add(skyfill,m.mul(m.n('LightPath').outputs['Is Glossy Ray'],.79))
sh=m.n('AddShader',{0:sh,1:m.n('Emission',{0:color,1:skyfill}).outputs[0]}).outputs[0]
CANOPY=m.out(air(m,sh,FOG,.000215));CANOPY.cycles.emission_sampling='NONE'
FOL=leafy('庭梨新叶',(.049,.089,.049),(.232,.304,.167),.13,.54,.48,.00020)
throat=plain('花托',(.123,.103,.033),(.447,.401,.158),.67,.43,.2,.01,fog=(FOG,.00017))
eye=plain('远蕊',(.071,.004,.016),(.211,.021,.033),.7,.46,.2,.01,fog=(FOG,.00017))
BLOOM_COUNT={}
def prototype(i):
    r=rng2
    pet,tw,lf,heart,anther=[Bag() for _ in range(5)]
    h=r.uniform(4.1,9.7)
    P=cub(0*Z,Z*h*.42,Z*h*.82+r.normal(0,.91,3),Z*h+X*r.uniform(-2.,2.),np.linspace(0,1,6))
    tw.tube(P,np.linspace(.245,.089,6),5)
    phase=r.uniform(0,tau)
    # A loose corymb. Pedicels from different nodes fan out into the light.
    for j in range(r.integers(3,8)):
        a=phase+j*2.4+r.normal(0,.29)
        out=X*cos(a)+Y*sin(a)
        n=unit(Z*r.uniform(.15,1.25)+out*r.uniform(.45,1.12)+r.normal(0,.28,3))
        p=P[5-j%3];c=p+out*r.uniform(1.65,4.34)+n*r.uniform(.6,1.2)+Z*r.uniform(.88,3.42)
        tw.tube([p,.5*(p+c)-.52*Z,c],(.086,.067,.054),4)
        u,v=axes(n);w=r.uniform(1.56,2.36)
        rot=r.uniform(0,tau)
        cup=r.uniform(.14,.49)
        for l in range(5):
            a=rot+l*tau/5+r.normal(0,.055)
            d=u*cos(a)+v*sin(a);b=np.cross(n,d)
            length=w*r.uniform(.9,1.09)
            # Two rolled edges, a rounded lip and a recessed claw.
            s=A([.052,.31,.63,.88,.995])[:,None]
            side=A([-1.,0.,1.])[None,:]
            k=A([.024,.219,.363,.278,.045])[:,None]*side
            z=.06+s*.08+cup*s*s+.75*k*k+r.uniform(-.15,.15)*k
            pet.grid(c+length*(dots(s-.14*k*k)*d+dots(k)*b+dots(z)*n))
        oval(heart,c+n*.16,(.45,.45,.28),6,4,frame(n))
        for j1 in range(4):
            a=j1*1.57+rot
            p=c+.49*n+.45*(u*cos(a)+v*sin(a))
            anther.add([p+.15*u,p-.15*u,p+.19*v,p-.19*v,p+.23*n,p-.15*n],
                       [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
    for j in range(r.integers(2,6)):
        p=P[r.integers(1,5)];d=unit(r.normal(0,1,3)+.35*Z);u,v=axes(d)
        t=A([0,.25,.53,.84,1.])[:,None];k=np.sin(pi*t)*A([-1.,0.,1.])[None,:]
        lf.grid(p+dots(t*r.uniform(3.1,6.7))*d+dots(.94*k)*u+dots(.3*k*k+.6*t*t)*v)
    bag=Bag();ends=[]
    for b in (tw,lf,pet,heart,anther):
        bag.add(np.concatenate(b.V),b.F)
        ends.append(len(bag.F))
    o=bag.done(farTwig,True,'短果枝 %02d'%i);o.hide_render=True
    me=o.data
    for mat in (FOL,CANOPY,throat,eye):me.materials.append(mat)
    me.polygons.foreach_set('material_index',np.searchsorted(ends,np.arange(len(me.polygons)),side='right').astype('i'))
    BLOOM_COUNT[me.name]=pet.n//(5*5*3)
    return me
SPRIGS=[prototype(i) for i in range(24)]
TIPS=[]
def sprig(p,d,w):
    o=link(bpy.data.objects.new('雪簇',SPRIGS[rng2.integers(len(SPRIGS))]))
    o.location=PEAR+p;o.scale=(w,)*3
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=Vector(d).to_track_quat('Z','Y')@Quaternion((0,0,1),rng2.uniform(0,tau))
    TIPS.append(o)
    return o

OLD=Bag()
def bough(path,radii):
    # Keep the crooks between pruned sections. A fluted cross-section
    # follows the grain around each bend, even through near-horizontal forks.
    p=A(path,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    t=np.linspace(0,1,6,endpoint=False)[:,None];C=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        C.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    C=np.vstack(C+[p[-1:]]);s=np.arange(len(C))/6
    r=np.interp(s,np.arange(len(p)),radii)
    seed=int(rng2.integers(50000))
    C+=np.stack([fb(s*1.4,seed+i,3) for i in range(3)],1)*dots(.12+.044*r)*dots(np.sin(pi*s))
    T=unit(np.gradient(C,axis=0));U=[axes(T[0])[0]]
    for n in T[1:]:U.append(unit(U[-1]-n*(n@U[-1])))
    U=A(U);V=np.cross(T,U);a=np.linspace(0,tau,32 if r[0]>10 else 16 if r[0]>3 else 9,endpoint=False)[:,None]
    w=r*(1+.043*fb(3.1*s,seed,4)+.071*np.cos(4*a+.55*s)+.041*np.sin(7*a-.47*s)+.03*np.cos(3*a+s))
    if r[0]>10:
        w*=1.+.016*np.cos(13*a+.48*s)+.023*np.cos(9*a-.37*s)
    shell=C+dots(w)*(U*dots(np.cos(a))+V*dots(np.sin(a)))
    OLD.grid(shell,True)
    if r[0]>18.:
        # Raised bark ribs follow the taper. Half buried in the wood at
        # both ends, they interrupt the bright vertical reflection.
        for i,start,end in [(2,2,26),(6,10,27),(13,25,39),(19,9,31),(25,12,47),(29,2,38)]:
            t=np.linspace(0,1,end-start)
            row=shell[i,start:end]
            line=C[start:end]+(row-C[start:end])*dots(.978+.033*np.sin(pi*t))
            OLD.tube(line,.11+.78*np.sin(pi*t)**.67,6)
    return p
# All centre lines, fruiting wood and hit addresses below are in cm
# from the root collar. A single bole inclines towards the open court.
tr=bough([(0,0,-12),(0,0,4),(-4,-2,23),(-3,2,53),(-9,5,83),
          (-18,4,107),(-22,2,130),(-21,0,145),(-32,2,162),(-37,7,185)],
         [24.,21.8,17.4,16.1,15.7,14.8,14.45,15.,12.9,10.8])
# The flare runs into the soil at different distances, well inside the coping.
for a,length,turn,r in [(-2.95,57,-11,9),(-2.29,69,8,8.7),(-1.56,46,-5,7.7),
                        (-.95,70,11,10),(-.24,69,-8,8.7),(.53,53,9,7.1),
                        (1.23,68,8,8),(2.26,61,-8,8.4)]:
    d=X*cos(a)+Y*sin(a);n=np.cross(Z,d)
    bough([tr[2]+d*8,tr[1]+d*17+Z*5,d*26+n*turn*.35+Z*3.6,
           d*(length*.70)+n*turn*.53+.65*Z,d*(length*.85)+n*turn-Z*3.8,
           d*length+n*(turn*.76)-Z*10],[r*.61,r,r*.84,r*.55,r*.37,.64])
# Three scaffolds at staggered heights. The lowest extends to the gate
# and bends down short of the jamb. The upper forks are offset in depth.
right=bough([tr[7],(-10,-3,166),(2,-4,191),(27,-8,212),(46,-6,235),
             (53,-2,252),(79,5,270),(108,17,275),(127,16,268),(136,15,251),
             (136,14,236)],[10.2,9.8,8.6,7.3,6.6,5.85,4.63,3.31,2.56,1.53,.40])
left=bough([tr[9],(-66,1,201),(-91,-8,221),(-119,-14,226),(-152,-13,241),
            (-181,-5,245),(-212,9,237),(-232,12,215),(-241,19,194)],
           [8.65,7.36,6.45,5.35,4.39,3.48,2.53,1.52,.37])
upper=bough([tr[9],(-38,16,211),(-29,17,245),(-27,21,266),(-32,29,295),
             (-55,41,320),(-76,56,345),(-103,66,360),(-122,71,380),
             (-147,79,391),(-175,78,389),(-197,76,376)],
            [9.46,8.84,7.98,7.27,6.55,5.63,4.84,4.15,3.4,2.7,1.76,.41])
crown=bough([upper[4],(-15,24,319),(-6,27,338),(14,22,353),(34,27,377),
             (66,45,383),(85,47,378),(109,51,355),(115,48,336)],
            [5.38,4.81,4.14,3.59,3.,2.21,1.53,.95,.23])
spire=bough([upper[6],(-63,76,365),(-55,85,390),(-38,96,404),(-30,109,414),
             (-2,117,411),(13,119,400)],[3.84,3.14,2.42,1.9,1.34,.83,.25])
fan=bough([upper[5],(-104,40,329),(-128,24,325),(-154,19,332),(-176,8,347),
           (-204,5,351),(-224,5,342),(-246,-2,320)],
          [4.49,3.78,3.2,2.74,2.12,1.67,.95,.26])
west=bough([left[4],(-185,11,268),(-201,28,288),(-232,43,303),(-257,49,308),
            (-286,50,298),(-307,57,284),(-316,51,264)],
           [4.3,3.71,3.19,2.6,2.08,1.42,.88,.25])
bow=bough([left[2],(-106,-43,220),(-132,-74,230),(-143,-108,225),(-170,-130,209),
           (-179,-147,190),(-190,-150,169)],[4.8,4.1,3.4,2.68,1.66,1.12,.27])
back=bough([right[4],(51,59,257),(39,106,270),(21,137,280),(26,161,274),
            (41,175,257),(51,178,230)],[5.9,4.9,4.14,3.13,2.31,1.71,.56])
low=bough([right[3],(50,17,212),(63,43,223),(87,67,219),(99,85,205),
           (104,89,182)],[4.4,3.9,3.07,2.24,1.4,.36])
outer=bough([right[6],(93,-21,297),(100,-29,315),(119,-31,331),
             (145,-22,336),(157,-15,331),(166,-8,313)],[3.36,2.98,2.44,1.84,1.22,.75,.29])
high=bough([crown[3],(21,-20,379),(29,-32,394),(49,-54,400),(71,-65,394)],
           [3.2,2.67,1.91,1.27,.36])
pendant_limb=bough([west[2],(-213,65,273),(-231,96,264),(-241,129,237),
                    (-240,148,213),(-226,166,185)],[2.6,2.17,1.8,1.46,.91,.32])
bare=bough([upper[3],(-48,-8,278),(-64,-25,297),(-74,-48,307),
            (-97,-77,311),(-117,-86,303)],[3.4,2.91,2.2,1.54,.99,.29])

# Fruiting wood is intermittent. A shelf is several *connected* sprays,
# not a filled ellipsoid. The underside sags and the youngest tips turn up.
def spray(p,reach,count,vigour=1.):
    r=rng2
    d=A(reach,float)
    def switch(a,delta,rad):
        t=np.linspace(0,1,9)[:,None]
        D=unit(delta);ortho=unit(np.cross(D,Y))
        h=np.linalg.norm(delta)
        C=a+t*delta+np.sin(t*pi)*(.145*h*Z+r.uniform(-.1,.1)*h*Y)
        C+=np.sin(t*2*pi)*r.normal(0,.048)*h*ortho
        C[1:]+=r.normal(0,.79,(8,3))
        OLD.tube(C,np.linspace(rad,.096,9)*r.uniform(.89,1.13,9),6,True)
        return C
    main=switch(p,d,1.09)
    for k in range(count):
        j=int(r.integers(2,9))
        aim=unit(r.normal(size=3)*(.78,1.1,.66)+unit(d)*.71+Z*.29)
        C=switch(main[j],r.uniform(14.,32.)*aim,r.uniform(.39,.72))
        if k%3==0:
            switch(C[4],unit(aim+r.normal(size=3))*r.uniform(10,24),.33)
        if k==0 or r.random()>.13:
            for q in sorted(r.choice(np.arange(1,9),r.integers(4,8),replace=False)):
                direction=unit(.42*aim+unit(r.normal(size=3))+.35*Z)
                sprig(C[q],direction,vigour*r.uniform(.89,1.41))
    if count>1:
        for q in (3,6,8):
            sprig(main[q],unit(r.normal(size=3)+.56*Z),vigour*r.uniform(.84,1.28))
# Leave air beside the principal forks, between the two high banks and
# around the foreground bud. Lower, rain-laden twigs hang into the reflection.
for path,banks in [
    (west,[(-1,(-21,-4,-17),7),(-2,(-20,17,7),7),(5,(-22,-22,25),10),
           (4,(6,24,26),6),(3,(11,-28,-9),5),(1,(-10,-15,19),4)]),
    (pendant_limb,[(-1,(-8,0,-21),6),(-2,(10,9,-10),5),(3,(-36,3,4),9)]),
    (left,[(-1,(-14,-9,-24),6),(-2,(-31,-21,1),8),(6,(-14,-32,21),7),
           (4,(-16,25,-22),7),(3,(-12,-19,12),3),(1,(-8,-21,13),1)]),
    (bow,[(-1,(3,16,-21),6),(-2,(-26,-3,-8),8),(3,(-14,-28,13),5),(2,(-7,-13,-22),4)]),
    (fan,[(-1,(-16,-16,-7),8),(-2,(-17,-2,18),7),(5,(-19,24,21),8),
          (4,(8,-31,-6),5),(2,(-15,-32,1),7),(1,(0,-16,24),2)]),
    (upper,[(-1,(-28,-2,-8),7),(-2,(-29,34,11),8),(9,(-7,-22,25),10),
            (8,(-29,-15,7),6),(7,(-14,-25,23),4),(5,(8,-17,31),5),(3,(-9,29,15),2)]),
    (spire,[(-1,(20,9,-14),6),(-2,(7,23,9),6),(4,(-11,7,14),6),(3,(-28,12,8),8),
            (2,(-35,-5,12),6),(1,(27,-21,1),3)]),
    (crown,[(-1,(8,9,-22),6),(-2,(24,12,14),8),(5,(14,26,22),8),(4,(39,-18,1),5),
            (2,(18,-31,-8),4),(1,(-12,-25,24),4)]),
    (high,[(-1,(10,18,-12),6),(3,(-21,18,12),8),(2,(-16,20,2),5),(1,(-13,-26,4),3)]),
    (outer,[(-1,(13,-5,-29),4),(-2,(16,19,14),6),(3,(14,15,8),4),(2,(-19,4,14),5)]),
    (right,[(-1,(-9,4,-19),4),(-2,(6,11,8),3),(8,(-5,-15,14),6),
            (6,(6,23,18),8),(5,(-11,-28,22),5),(4,(-12,-32,-5),3),(2,(4,-15,27),1)]),
    (back,[(-1,(5,18,-19),6),(-2,(20,1,9),8),(3,(17,-3,19),8),
           (2,(-5,23,17),6),(1,(13,10,6),3)]),
    (low,[(-1,(8,-7,-17),6),(-2,(-12,21,4),7),(3,(-9,-16,11),4),(1,(13,-16,-10),3)]),
    (bare,[(-1,(-21,-16,6),0),(3,(18,-14,29),2)])]:
    for j,d,n in banks:spray(path[j],d,n,rng2.uniform(.92,1.09))
# Older, unproductive wood extends beyond a few of the flower clouds. Leave
# the thin zigzags exposed, including the old spur ends at each node.
for path in (left,upper,crown,right,spire,low,fan,bow,bare,back,west,pendant_limb,outer,high):
    for p,q in zip(path[1:],path[2:]):
        r=rng2
        for _ in range(int(r.integers(1,4))):
            d=unit((q-p)*.025+r.normal(size=3)+.43*Z)
            t=np.linspace(0,1,7)[:,None]
            C=p+(q-p)*r.random()+r.uniform(11.,36.)*t*d
            C[1:]+=r.normal(0,1.1,(6,3))+Z*4*np.sin(t[1:]*pi)
            OLD.tube(C,np.linspace(.71,.075,7),6)
            for j in (2,4,5):
                v=unit(r.normal(size=3)+.64*d)
                OLD.tube([C[j],C[j]+v*3,C[j]+v*r.uniform(4,14)+d*2],(.29,.18,.066),5)
# Slender dieback, and a few dormant spurs crossing gaps in the blossom.
for p,d in [(right[2],(32,-29,37)),(upper[1],(-31,19,27)),(left[3],(-17,15,-39)),
            (crown[1],(36,14,38)),(bow[3],(-21,12,-20)),(outer[2],(35,-24,-15)),
            (fan[4],(-42,-34,33)),(spire[3],(-18,-10,38))]:
    d=A(d,float)
    twig=bough([p,p+.26*d+5*X,p+.59*d-4*Y,p+.80*d+2*Z,p+d],[1.48,1.08,.67,.39,.13])
    for j in range(1,4):
        a=unit(rng2.normal(size=3)+.82*Z)
        OLD.tube([twig[j],twig[j]+7*a,twig[j]+16*a+.13*d],(.41,.24,.08),5)
        if j==2:sprig(twig[j]+7*a,unit(a+.32*Z),.84)
snag=bough([upper[8],(-148,79,409),(-169,81,416),(-181,87,430),
            (-209,79,432),(-231,78,424),(-248,81,429)],[2.1,1.69,1.31,.95,.75,.54,.16])
for j,tip in [(2,(-173,68,437)),(4,(-222,79,446)),(5,(-252,84,408))]:
    a=snag[j];b=A(tip,float)
    bough([a,.6*a+.4*b+2*X,.34*a+.66*b+3*Z,b],[.65,.5,.36,.09])
    OLD.tube([a*.7+b*.3+X,a*.5+b*.5+6*X+3*Z],[.36,.084],5)
# Long wet switches turn down at the back of the crown. Their light is
# caught in the low-angle puddle reflection, below the higher flower banks.
for start,reach in [(low[3],(8,39,-67)),(back[4],(29,50,-69)),
                    (left[5],(-15,61,-47)),(left[3],(-21,49,-55)),
                    (pendant_limb[4],(32,23,-55)),(west[5],(-4,15,-58))]:
    d=A(reach,float)
    path=bough([start,start+.33*d+Z*12,start+.61*d+Z*10-X*4,start+d],
              [1.51,1.07,.67,.19])
    spray(path[1],(-12,14,-9),4,.97)
    spray(path[2],(9,-8,-21),7,1.04)
    spray(path[-1],(-6,5,-17),4,.93)
skin(OLD,farTwig,'庭中梨树 · 鹿角枝').location=PEAR
print('FRUITING SPURS',len(TIPS),'FLOWERS',sum(BLOOM_COUNT[o.data.name] for o in TIPS),flush=True)

# The battered edge, the soil, the break in the flags and the exclusion
# zone for raindrops are all taken from the same survey line.
def bed_radius(a):
    return 102.+5.9*np.sin(3*a+.61)+4.8*np.cos(5*a-.46)+2.6*np.sin(8*a-.43)
def bed_dist(x,y):
    x=x-PEAR[0];y=(y-PEAR[1])/.88
    return np.hypot(x,y)-bed_radius(np.arctan2(y,x))
def ground_point(a,r,z):
    return PEAR-16*Z+dots(r*np.cos(a))*X+dots(.88*r*np.sin(a))*Y+dots(z)*Z
def soil_height(a,r):
    x=r*np.cos(a);y=.88*r*np.sin(a)
    return (16.6-.049*r+1.06*np.sin(.131*x+.78*np.sin(.25*y))
            +.64*np.cos(.18*y+.057*x)+.47*np.sin(.33*x-.29*y)+.35*np.sin(.57*y+.22*x))
def make_bed():
    r=np.random.default_rng(520)
    m=M('树池 · 湿土')
    fine=m.noise(.72,d=4,dist=.74);t=m.noise(.097,d=6,dist=.64)
    dirt=m.ramp(m.add(m.mul(fine,.43),m.mul(t,.57)),
                (.29,(.013,.008,.005)),(.50,(.079,.045,.024)),(.7,(.147,.093,.049)))
    mud=m.out(air(m,m.bsdf(dirt,m.step(t,.32,.67,.29,.57),m.bump(fine,.64,.88),.31),FOG,.00009))
    m=M('树池 · 水磨青石')
    a=m.noise(.066,d=6,dist=.37);b=m.noise(.49,d=4,dist=.6)
    grey=m.add(m.mul(m.n('NewGeometry').outputs['Random Per Island'],.25),
               m.add(m.mul(a,.49),m.mul(b,.26)))
    color=m.ramp(grey,(.22,(.057,.072,.063)),(.51,(.225,.222,.191)),(.76,(.44,.407,.362)))
    damp=m.step(m.add(m.xyz()[2],m.mul(a,14)),FLOOR+21,FLOOR+4)
    color=m.mix(damp,color,(.037,.048,.032))
    stain=m.step(m.add(m.mul(a,.62),m.mul(b,.38)),.529,.643)
    color=m.mix(stain,color,(.075,.112,.031))
    edging=m.out(air(m,m.bsdf(color,.41,m.bump(m.add(b,m.mul(a,.63)),.64,.91),.39,
                     **{'Coat Weight':.27,'Coat Roughness':.21}),FOG,.00014))
    moss_mat=plain('树池 · 绒苔',(.049,.067,.021),(.222,.294,.093),.44,.71,.54,.61,fog=(FOG,.00011))
    m=M('雨浸残白')
    ivory=m.ramp(m.noise(.43,d=3),(.24,(.37,.408,.32)),(.64,(.894,.895,.804)))
    wet_petals=m.out(air(m,m.bsdf(ivory,.36,m.bump(m.noise(.83,d=3),.25,.02),.34,
             **{'Emission Color':ivory,'Emission Strength':.46}),FOG,.00012))
    wet_petals.cycles.emission_sampling='NONE' 
    soil,rocks,cushions,chips,petals,hearts=[Bag() for _ in range(6)]
    a=np.linspace(0,tau,176,endpoint=False)[:,None];rho=bed_radius(a)*np.linspace(.89,0,42)
    soil.grid(ground_point(a,rho,soil_height(a,rho)),True)
    # Each stone has separate beds, faces and shoulders. Tilt the individual
    # tops and knock pieces out of the arrises, especially at the joints.
    widths=r.uniform(.60,1.43,16)
    edges=np.r_[0.,np.cumsum(widths)]*tau/widths.sum()+.14
    for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
        n=10;u=np.linspace(0,1,n)
        start=lo+r.uniform(.003,.012);end=hi-r.uniform(.003,.011)
        height=r.uniform(15.6,24.7);slope=r.uniform(-5.1,5.1);skew=r.uniform(-2.1,2.1)
        width=r.uniform(19.5,26.);offset=r.uniform(-2.5,2.5)
        # Sweep a roughly rectangular footprint up through weathered sections.
        v=np.linspace(0,1,6)
        t=np.r_[u[:-1],1.+0*v[:-1],u[:0:-1],0*v[:-1]]
        f=np.r_[u[:-1]*0,v[:-1],1.+0*u[:0:-1],v[:0:-1]]
        top=height+slope*(t-.5)+skew*(f-.5)+r.normal(0,.76,len(t))
        chipsize=r.uniform(.2,2.1,len(t))
        def outline(inset,z):
            s=t+(1.-2.*t)*inset/((end-start)*93)
            g=f+(1.-2.*f)*inset/width
            a=start+(end-start)*s+.014*(g-.5)*np.sin(i)
            rad=bed_radius(a)+offset-width*g
            return ground_point(a,rad,z)+r.normal(0,.3,(len(t),3))
        layers=[outline(.8,-3.),outline(0.,top*.38),outline(-.24,top-3.6-chipsize),
                outline(.69,top-1.6),outline(1.65+chipsize,top),outline(4.5,top+.34)]
        strip=np.stack(layers,1)
        rocks.grid(strip,True)
        ix=rocks.n-1-np.arange(len(t))*len(layers)
        rocks.F.append(tuple(ix[::-1]))
        # Low colonies over the broken ends and down the joints. No uniform border.
        for _ in range(r.integers(1,4)):
            j=int(r.choice([0,n-2,n-1,n+2,len(t)-1,r.integers(len(t))]))
            centre=strip[j,r.integers(3,6)]
            for _ in range(r.integers(6,18)):
                size=r.uniform(.64,3.5)
                oval(cushions,centre+r.normal(0,1,3)*(2.8,1.6,.91),(size,size*.89,.61*size),8,5)
    # Pebbles and the wet moss creeping onto the base of a few stones.
    fleck=np.random.default_rng(8)
    for a in (-2.79,-2.42,-1.51,-.97,-.31,.12):
        for _ in range(fleck.integers(9,21)):
            b=fleck.normal(a,.067);dist=bed_radius(b)+fleck.uniform(-2.,3.7)
            w=fleck.uniform(.83,3.64)
            oval(cushions,ground_point(b,dist,fleck.uniform(.09,3.9)),(1.36*w,w,.81*w),8,5)
    # A few open corollas lie on their sides where they have washed up
    # against the roots. The claw sits below the curved, rain-pressed tip.
    def blown_flower(p,angle,lean):
        side=X*cos(angle)+Y*sin(angle)
        axis=unit(Z-lean*Y+.13*side)
        u,v=axes(axis)
        p=p+.77*Z
        oval(hearts,p,(.65,.61,.35),9,6,frame(axis))
        for j in range(5):
            a=angle+j*tau/5+fleck.normal(0,.081)
            d=u*cos(a)+v*sin(a)
            t=A([.04,.39,.78,.94,1.])[:,None]
            w=A([.05,.34,.39,.25,.07])[:,None]*A([-1.,0.,1.])[None,:]
            blade=p+fleck.uniform(1.85,2.58)*(dots(t)*d+dots(w)*np.cross(axis,d))
            blade+=dots(.16*t+.38*t*t+.41*w*w)*axis
            blade[...,2]=np.maximum(p[2]-.67,blade[...,2])
            petals.grid(blade)
    for a,d in [(-2.84,50),(-2.78,56),(-2.46,58),(-1.97,53),(-1.9,57),
                (-1.51,59),(-.61,54),(-.54,57),(-.43,54),(-.09,52)]:
        p=ground_point(a,d,soil_height(a,d)+.36)
        blown_flower(p,3.*a,fleck.uniform(.3,1.1))
    # Pressed blossoms caught on the uneven upper lips of a few stones.
    # Sample the actual top faces; save only short groups that fit the ledge.
    for index in (9,11,14):
        strip=rocks.V[index].reshape(-1,6,3)
        i=3+(index%4)
        a=strip[i,5];b=strip[i+1,5];c=strip[-6-i,5]
        centre=.46*a+.39*b+.15*c+Z*.27
        u=unit(b-a);v=unit(c-a-u*((c-a)@u))
        for k in range(5):
            h=1.2566*k+fleck.uniform(-.11,.11)
            t=A([.04,.44,.82,1.])[:,None]
            w=A([.05,.35,.37,.075])[:,None]*A([-1.,0.,1.])[None,:]
            petals.grid(centre+fleck.uniform(1.7,2.53)*(dots(t)*(u*cos(h)+v*sin(h))+
                        dots(w)*(v*cos(h)-u*sin(h)))+Z*dots(.17*t*t+.66*w*w))
        oval(hearts,centre,(.58,.53,.35),7,5)
    for _ in range(163):
        a=r.uniform(0,tau);d=r.uniform(24.,81.)
        p=ground_point(a,d,soil_height(a,d)-.19)
        w=r.uniform(.4,2.8)
        oval(chips,p,(w,1.2*w,.72*w),7,5)
    for _ in range(31):
        a=r.uniform(-pi,.38);d=r.uniform(44,77)
        for _ in range(r.integers(3,12)):
            b=a+r.normal(0,.072);q=d+r.normal(0,3.2);w=r.uniform(1.,4.8)
            oval(cushions,ground_point(b,q,soil_height(b,q)),(w,w*.85,w*.48),8,5)
    # A handful of rain-flattened corollas and loose petals. Their contact
    # heights are sampled independently on the undulating soil.
    for a,d,count in [(-2.92,58,6),(-2.26,54,4),(-1.66,61,6),(-1.2,42,2),
                      (-.74,65,6),(-.14,55,5),(-2.37,136,7),(-1.12,123,6),(-.53,119,4),(-2.74,67,7),(-.4,57,8),(-1.44,54,5)]:
        for j in range(count):
            b=a+r.normal(0,.087);q=d+r.normal(0,5.)
            inside=d<90
            centre=ground_point(b,q,0.)
            def touch(xy):
                if not inside:return xy+Z*.19
                x,y=(xy-PEAR)[...,:2].T
                return xy+dots(.28+soil_height(np.arctan2(y/.88,x),np.hypot(x,y/.88)))*Z
            if j==0:oval(hearts,touch(centre),(.66,.62,.41),7,5)
            phase=r.uniform(0,tau)
            for k in range(5 if j==0 or j==3 else 1):
                h=phase+k*tau/5+r.normal(0,.095)
                tip=X*cos(h)+Y*sin(h)
                t=A([.04,.44,.82,1.])[:,None]
                w=A([.05,.35,.37,.075])[:,None]*A([-1.,0.,1.])[None,:]
                length=r.uniform(2.,2.65)
                xy=centre+length*(dots(t)*tip+dots(w)*np.cross(Z,tip))
                petals.grid(touch(xy.reshape(-1,3)).reshape(xy.shape)+dots(.32*t*t+.75*w*w)*Z)
    for b,m,n in [(soil,mud,'树下湿土'),(rocks,edging,'旧石围沿'),(chips,mud,'湿土砾'),
                  (cushions,moss_mat,'石隙青苔'),(petals,wet_petals,'雨打落瓣'),(hearts,throat,'残蕊')]:
        skin(b,m,n)
make_bed()

# The white in the paving comes from the actual tree in a rippled water film.
# Broad pools alternate with rougher, just-wet islands of flagstone. A thin
# displacement mesh carries the circular wave packets; no painted ellipses.
garden=np.random.default_rng(106)
stones=plain('石根',(.015,.029,.026),(.064,.096,.081),.26,.37,.4,.26,fog=(FOG,.00019))
m=M('天井 · 积水')
x,y,z=m.xyz('World')
lake=m.noise(.0085,(1.,1.43,1.),4,'World',.48)
grit=m.noise(.119,(1.,1.28,1.),3,'World',.31)
wrinkle=m.noise(.034,(.6,1.52,1.),3,'World',.25)
pool=m.step(m.add(m.mul(lake,.85),m.mul(grit,.15)),.37,.51,.08,1.)
pat=m.mix(m.step(grit,.31,.66),(.023,.034,.033),(.094,.103,.082))
n=m.bump(m.add(wrinkle,m.mul(grit,.123)),m.sub(.72,m.mul(pool,.37)),.46)
fr=m.n('Fresnel',{'IOR':1.333,'Normal':n}).outputs[0]
wet=m.n('BsdfAnisotropic',{'Color':(.81,.917,.94),'Normal':n,'Roughness':m.sub(.225,m.mul(pool,.179))}).outputs[0]
paver=m.bsdf(pat,.55,m.bump(grit,.64,.46),.14)
mix=m.mul(m.add(.246,m.mul(fr,.87)),m.add(.34,m.mul(pool,.66)))
# A narrow silver part of the sky is caught by the moving slopes of
# the capillary crests. Use the deformed surface normal, not the stone bump.
nx,ny,nz=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Normal']}).outputs
glint=m.step(m.add(m.mul(nx,.48),m.mul(ny,-1.)),.018,.105)
glint=m.mul(glint,m.add(.14,m.mul(pool,.86)))
sky=m.n('Emission',{0:(.081,.152,.18),1:glint}).outputs[0]
PUDDLE=m.out(air(m,m.n('AddShader',{0:m.mixsh(mix,paver,wet),1:sky}).outputs[0],FOG,.000115))
PUDDLE.cycles.emission_sampling='NONE'
class RainPool:
    def __init__(self):
        r=np.random.default_rng(681)
        x=np.arange(-384.,950.,1.84);y=np.arange(600.,1748.,2.36)
        xx,yy=np.meshgrid(x,y,indexing='ij')
        self.p=np.stack([xx,yy,0*xx+FLOOR],-1).astype('f')
        # Keep the rectangular wave indices but omit all faces inside
        # the stone ring. Even under the soil there is no sheet of water.
        i,j=np.nonzero(bed_dist(xx[:-1,:-1]+.92,yy[:-1,:-1]+1.18)>-7.)
        k=i*len(y)+j
        faces=k[:,None]+A([0,len(y),len(y)+1,1])
        self.o=mesh(self.p,faces,PUDDLE,True,name='天井 · 层波')
        # Small disturbances are evaluated in local windows of the water
        # surface. They overlap by superposition; the crests disperse.
        n=243
        i=r.integers(27,len(x)-27,n);j=r.integers(22,len(y)-22,n)
        self.lane=np.arange(n)
        self.age=r.random(n);self.period=r.uniform(.74,1.57,n)
        self.k=r.uniform(.51,1.24,n);self.v=r.uniform(26.,36.,n)
        ix,iy=np.mgrid[-25:26,-20:21];dist=np.hypot(ix*.92,iy*1.18)
        mask=dist<22.6
        # Cache the travelling profile in 1/20 cm increments of radius.
        # The onset, decay, speed, strength and positions are independent.
        offset=dist[mask][None,:]-np.arange(524)[:,None]/20.
        self.wave=(.29*np.cos(1.67*offset+.028*offset*offset)*np.exp(-.104*(offset+1.77)**2)).astype('f')
        self.rel=ix[mask]*len(y)+iy[mask]
        self.lobes=r.uniform(0,tau,(n,1))
        # Tiny scalloped splash crowns and five secondary ballistic drops.
        a=np.arange(15)[:,None]*tau/15
        self.az=a[None];self.bead=uvball(6,4)[None,None]
        self.speed=r.uniform(11,25,(n,5));self.hop=r.uniform(35,71,(n,5))
        self.a=r.uniform(0,tau,(n,5))
        # A new location on every impact, including out-of-order rendering.
        count=2+math.ceil(N/FPS/min(self.period))
        i=r.integers(27,len(x)-27,(count,n));j=r.integers(22,len(y)-22,(count,n))
        # Select only open pavement. Discard the footprint of the wall,
        # the steps and the bed without moving unaffected impacts.
        def blocked():
            u,v=gate_local(x[i],y[j])
            return (bed_dist(x[i],y[j])<3.)|(v>-6)|((np.abs(u)<86)&(v>-72))
        mask=blocked()
        while mask.any():
            i[mask]=r.integers(27,len(x)-27,mask.sum())
            j[mask]=r.integers(22,len(y)-22,mask.sum())
            mask=blocked()
        self.origin=i*len(y)+j
        self.centre=np.stack([x[i],y[j],np.full(i.shape,FLOOR)],-1)
        B=Bag()
        for i in range(n):
            B.grid(np.zeros((15,3,3)),True)
            for k in range(5):B.grid(np.zeros((6,4,3)),True)
        self.splash=skin(B,GROUND_GLINT,'石上雨花')
        self.splash.visible_shadow=False
    def sample(self,t):
        inc=t+self.age*self.period
        ix=(np.floor(inc/self.period).astype(int),self.lane)
        a=inc%self.period
        centres=self.centre[ix]
        self.p[:,:,2]=FLOOR
        active=a<.70
        radius=np.rint(20*a[active]*self.v[active]).astype(int)
        w=self.k*ss(0.,.049,a)*ss(.70,.21,a)
        h=self.wave[radius]*w[active,None]
        idx=(self.origin[ix][active,None]+self.rel).ravel()
        self.p[:,:,2]+=np.bincount(idx,weights=h.ravel(),minlength=self.p.shape[0]*self.p.shape[1]).reshape(self.p.shape[:2])
        # The centre of each ring is also the launch point of its splash.
        r=a[:,None,None]
        ph=self.az+self.lobes[:,:,None]
        dr=(.52+r*13.5)*A([.38,.72,1.])
        high=(.08+40*r-.5*GRAV*r*r)*(1+.28*np.sin(6*ph)+.18*np.cos(4*ph))*A([0.,.64,1.])
        c=centres[:,None,None]+dots(dr*np.cos(ph))*X+dots(dr*np.sin(ph))*Y+dots(high-.04)*Z
        c[a>.084]=centres[a>.084,None,None]-1.3*Z
        u=a[:,None];z=self.hop*u-.5*GRAV*u*u
        offset=dots(self.speed*u)*(dots(np.cos(self.a))*X+dots(np.sin(self.a))*Y)+dots(z)*Z
        offset[z<-.22]=-Z
        q=centres[:,None]+offset
        beads=q[:,:,None,None]+self.bead*A([.19,.19,.30])*self.k[:,None,None,None,None]
        spray=np.concatenate([c.reshape(len(c),-1,3),beads.reshape(len(c),-1,3)],1)
        return self.p[:,:,2].copy(),spray.astype('f')
m=M('溅起的月光')
sh=m.bsdf((.39,.58,.63),.125,spec=.51)
GROUND_GLINT=m.out(m.n('AddShader',{0:sh,1:m.n('Emission',{0:(.43,.68,.75),1:.53}).outputs[0]}).outputs[0])
GROUND_GLINT.cycles.emission_sampling='NONE'
POOL=RainPool()
# Water extends beyond the frame, with an actual hole under the soil.
# Use the ripple mesh inside its footprint, solid flags outside it.
a=POOL.p[0,0];b=POOL.p[-1,-1]
for x0,x1,y0,y1 in [(-2000,a[0],50,2200),(b[0],2200,50,2200),
                    (a[0],b[0],50,a[1]),(a[0],b[0],b[1],2200)]:
    mesh([(x0,y0,FLOOR),(x1,y0,FLOOR),(x1,y1,FLOOR),(x0,y1,FLOOR)],[(0,1,2,3)],PUDDLE)
# Worn flag joints, cut back to the outside face of the tree pit.
joints=Bag()
cuts=np.random.default_rng(838)
def seam(x,y,dx,dy):
    f=np.linspace(0.,1.,1+int(np.hypot(dx,dy)/2.))
    a=x+dx*f;b=y+dy*f
    h=FLOOR-.42+fb(f*3.8,int(cuts.integers(2500)),4)*.68
    p=np.stack([a,b,h],1)+cuts.normal(0,.15,(len(f),3))*(1.,1.,.36)
    ok=bed_dist(a,b)>-2.
    for ix in np.flatnonzero(ok & ~np.r_[False,ok[:-1]]):
        j=ix+int(np.argmax(np.r_[~ok[ix:],True]))
        if j-ix>1:joints.tube(p[ix:j],cuts.uniform(.58,1.13,j-ix),6)
for k in range(12):
    y=694.+k*84.
    seam(-264,y,1104,-170.)
    for j in range(8):
        x=-228+145*j+66*(k%2)+cuts.uniform(-16,16)
        seam(x,y-(x+264)*.154,12.6,82.)
skin(joints,stones,'浸水的石缝')
GRASS=leafy('墙脚雨草',(.014,.033,.019),(.094,.159,.076),.042,.36,.46,.00021)
clumps=[tuft(GRASS,18,3,16,5.,227+i,wd=.55,lean=.94,seg=4) for i in range(5)]
for j in range(230):
    x=garden.uniform(-220,571)
    if abs(x-GX)<90:continue
    p=RIM(x,-garden.uniform(2,21),-164.68)
    put(clumps[j%5],p,garden.uniform(0,tau),garden.uniform(.49,1.84))
for j in range(38):
    a=garden.choice([-2.86,-2.13,-.53,.26,1.68])+garden.normal(0,.11)
    d=garden.uniform(64,79)
    p=ground_point(a,d,soil_height(a,d)-1.)
    put(clumps[j%5],p,garden.uniform(0,tau),garden.uniform(.28,.79))

# Rain. Analytically integrate the path during the shutter, in 3D, before
# lens sampling. Point sampling a sub-pixel sphere 12 times leaves pinpricks.
# The long exposure sheds brightness in proportion to trail length; UV controls
# the cross section and the leading/trailing edge of the swept water highlight.
def rain_material(name,gain):
    m=M(name)
    u,v,a=m.xyz('UV')
    side=m.sub(1.,sq(m,m.sub(m.mul(u,2.),1.)))
    edge=m.mul(m.step(v,0,.15),m.step(v,1.,.86))
    f=m.mul(m.mul(side,edge),m.mul(m.n('Attribute',attribute_name='glint').outputs['Fac'],gain))
    # Across the courtyard the streaks brighten where they cross the shafts of moonlight.
    x,y,z=m.xyz('World')
    moon=m.add(.58,m.mul(m.noise(.024,(1,1,.046),2,'World'),.79))
    # Amber light only reaches drops in the shallow pool in front of the
    # paper windows. The vertical fall alternates between cold and warm.
    lamp=m.add(sq(m,m.mul(m.add(x,144),1/84)),m.add(sq(m,m.mul(m.sub(y,339),1/128)),
                  sq(m,m.mul(m.add(z,66),1/86))))
    rim=m.step(lamp,1.45,.05)
    em=m.n('Emission',{0:m.mix(rim,(.58,.88,1.),(1.,.628,.304)),
                       1:m.mul(f,m.mul(moon,m.add(1.,m.mul(rim,5.65))))}).outputs[0]
    mat=m.out(m.n('AddShader',{0:m.n('BsdfTransparent').outputs[0],1:em}).outputs[0])
    mat.cycles.emission_sampling='NONE'
    return mat
MISTRAIN=rain_material('逆光雨 · 快门积分',1.)
def camera_only(o):
    o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
    o.visible_volume_scatter=o.visible_shadow=False
def streaks(count,glint,name,mat=MISTRAIN):
    ix=4*np.arange(count)[:,None];F=ix+np.arange(4)
    uv=np.tile(A([[0,0],[1,0],[1,1],[0,1]]),(count,1))
    o=mesh(np.zeros((count*4,3)),F,mat,False,uv,name)
    a=o.data.attributes.new(name='glint',type='FLOAT',domain='POINT')
    a.data.foreach_set('value',np.repeat(np.broadcast_to(glint,(count,)),4).astype('f'))
    camera_only(o)
    return o
def ribbons(start,end,width):
    d=end-start
    w=dots(width)*unit(np.stack([-d[:,2],np.zeros(len(start)),d[:,0]],1))
    return np.stack([start-w,start+w,end+w,end-w],1)
class Shower:
    def __init__(self,y0,y1,count,strength,width,seed):
        r=np.random.default_rng(seed)
        y=r.uniform(y0,y1,count)
        self.side=0.;self.depth=y0;self.y=y;self.w=(y+44)*1.22+21;self.h=(y+44)*.72+23
        self.az,self.phase=r.uniform(0,1,(2,count))
        self.vz=r.uniform(345,661,count)
        self.vx=.081*self.vz+r.normal(0,6.5,count)
        self.size=r.uniform(*width,count)
        self.d=dots(SHUTTER/FPS*.5)*np.stack([self.vx,r.uniform(-4,4,count),-self.vz],1)
        gain=strength*(.28+.98*r.random(count)**2)*(500/self.vz)
        self.obj=streaks(count,gain,'疏雨' if y0<20 else '密雨')
    def sample(self,t):
        x=(self.az-.5)*self.w+self.vx*t
        z=self.phase*self.h-self.vz*t
        # Different passages through the top have different offsets.
        n=np.floor(z/self.h)
        x=(x-n*.382*self.w)%self.w-self.w*.47+self.side
        z=z-n*self.h-.54*self.h
        p=np.stack([x,self.y,z],1)
        # Finer foreground glints as the stop closes. Keep the macro
        # exposure and velocity through the last frame of the close-up.
        k=e(50,89,t*FPS)
        width=self.size*(1-k*(.61 if self.depth<43 else .29 if self.depth<138 else .07))
        return ribbons(p-self.d,p+self.d,width).astype('f')
RAIN=[Shower(-5,9,121,.148,(.008,.022),7),Shower(9,43,174,.327,(.014,.029),6),
      Shower(43,138,395,.32,(.018,.048),15),Shower(138,349,769,.38,(.032,.072),12),
      Shower(349,730,1380,.41,(.040,.097),41),
      Shower(246,353,676,.54,(.024,.06),17),Shower(615,853,2147,.54,(.044,.103),183)]
# A sparse sheet of drops crossing the light under the eave. The warm
# component comes from the window volume in rain_material, not a fixed tint.
window_rain=Shower(249,372,236,.48,(.027,.061),348)
window_rain.w*=.32
window_rain.az+=.18
window_rain.side=-132.
RAIN.append(window_rain)

# Distant rain strikes on existing instanced sprays, in front of the crown.
# For each, track a real outer petal on a short spur back to its local pivot.
# At this distance the response reads primarily as a tremor in the white.
TAPS=[]
for dest,hit in [((-161,-106,244),48.96),((-25,7,337),66.98),
                 ((124,-16,321),77.94),((100,73,185),91.97)]:
    o=min(TIPS,key=lambda a:(a.location-Vector(PEAR+dest)).length_squared)
    q=o.rotation_quaternion.copy()
    petals=[face for face in o.data.polygons if face.material_index==2]
    p=max((q@(face.center*o.scale.x) for face in petals),key=lambda v:v.z+.37*v.x)
    arm=Vector((-p.y,p.x,0.)).normalized()
    for f in range(int(hit)-1,min(N+1,int(hit)+18)):
        u=(f-hit)/FPS
        o.rotation_quaternion=Quaternion(arm,1.07*spring(u,3.7,5.5))@q
        o.keyframe_insert('rotation_quaternion',frame=f)
    if 'CHECK' in AR:print('TAP',hit,np.round(A(o.location+p),2),flush=True)
    TAPS.append((A(o.location+p),hit,streaks(1,1.8,'庭树 · 着雨')))
def visible(o,show):
    if o.hide_render==show:o.hide_render=not show
def far_hits(t):
    half=SHUTTER/(FPS*2.)
    for c,h,o in TAPS:
        dt=t-h/FPS;visible(o,-.65<dt<half)
        if o.hide_render:continue
        v=A([48.,4.,-627.])
        setco(o,ribbons((c+v*(dt-half))[None],(c+v*min(0.,dt+half))[None],np.array([.111])))

# Water leaves the mouths of the concave pan tiles. Behind them are
# overlapping half-round covers, a rolled verge, rafter tails and a fascia.
# Small grey country tiles, each its own piece of fired clay, laid by hand: every course shows five centimetres.
m=M('小青瓦 · 湿');isl=m.n('NewGeometry').outputs['Random Per Island'];pt=m.n('NewGeometry').outputs['Pointiness']
cloud=m.noise(.030,(1,1,1),6,dist=.8);blot=m.noise(.34,(1,1,1),8,dist=1.1,rough=.62);run_=m.noise(1.1,(1,.10,.16),6,dist=.5);sand=m.noise(7.5,d=6,rough=.70);grit=m.noise(26.,d=4,rough=.7);pit=m.n('TexVoronoi',{'Vector':m.co(),'Scale':2.6}).outputs['Distance']
tint=m.ramp(m.add(m.mul(isl,.68),m.mul(blot,.32)),(.20,(.058,.066,.071)),(.38,(.128,.141,.146)),(.58,(.218,.228,.224)),(.78,(.375,.367,.338)))          # every firing came out differently
tint=m.mix(m.mul(m.step(m.add(m.mul(sand,.6),m.mul(grit,.4)),.46,.62),.55),tint,(.260,.255,.235))                                     # sand showing through the clay skin
tint=m.mix(m.mul(m.step(run_,.52,.70),.50),tint,(.036,.044,.040))                                                                      # black algae where the water runs
lic=m.mul(m.step(m.noise(.62,d=9,dist=1.6,rough=.68,loc=(7,3,1)),.585,.625),m.step(sand,.40,.56));tint=m.mix(m.mul(lic,.70),tint,(.420,.440,.360))        # grey-green lichen, crusty at the edge
mo_=m.mul(m.step(m.add(m.mul(cloud,.62),m.mul(blot,.38)),.445,.555),m.step(sand,.33,.55));tint=m.mix(m.mul(mo_,.85),tint,m.ramp(grit,(.3,(.052,.080,.024)),(.7,(.165,.212,.066))))
film=m.mul(m.step(m.add(m.mul(cloud,.5),m.mul(run_,.5)),.46,.60),m.sub(1.,m.mul(mo_,.9)))
rgh=m.sub(m.add(.80,m.mul(m.sub(sand,.5),.35)),m.mul(film,m.add(.42,m.mul(sand,.20))))
hgt=m.add(m.mul(blot,.9),m.add(m.mul(sand,.55),m.add(m.mul(grit,.22),m.add(m.mul(lic,.35),m.add(m.mul(mo_,.8),m.mul(m.step(pit,.0,.16),.30))))))
slate=m.out(m.bsdf(tint,rgh,m.bump(hgt,.95,.30),.42))
roof=Bag();under=Bag();rafter=Bag();lip=Bag();OUTLETS=[]
EX=unit(A((1.,.345,0.)));EY=np.cross(Z,EX)
TIP=A((-15.,239.,17.))
def at_roof(x,y,z=0.):
    x,y,z=np.broadcast_arrays(x,y,z)
    h=24.*np.exp(np.minimum(0.,x/38.))
    return TIP+dots(x)*EX+dots(y+(.23*h)*(1-np.exp(-y/70)))*EY+dots(h-24+y*.38+.00117*y*y+z)*Z
def slab(b,x0,x1,y0,y1,z,h):
    if y1-y0>20.:                                                # follow the sag of the roof, or the boards come up through the tiles
        g=np.linspace(y0,y1,15)
        for p,q in zip(g[:-1],g[1:]):slab(b,x0,x1,p,q,z,h)
        return
    b.add([at_roof(x,y,w) for w in (z,z+h) for y in (y0,y1) for x in (x0,x1)],
          [(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(1,3,7,5),(0,4,6,2)])
pitch=13.0;SHOW=5.5;TH=.70;tr=np.random.default_rng(404)
def clay_tile(b,x,y,zf,hw,len_,front=True):
    """one curved tile with a real thickness; zf(a) = its arch across; it lies on the tile below, so the front edge stands proud"""
    a=np.linspace(-1,1,19);ph=tr.uniform(0,6.3,4);dx,dz,yaw=tr.normal(0,.30),abs(tr.normal(0,.20)),tr.normal(0,.055);y=y+tr.normal(0,.55);v=np.array([0.,.03,.10,.24,.42,.66,1.]);wv=lambda q:.13*np.sin(a*2.3+ph[0]+q*3)+.075*np.sin(a*6.1+ph[1]-q*5)+.045*np.sin(a*13+ph[2]+q*9)
    chip=(.55*np.maximum(0,1-np.abs(a-tr.uniform(-1,1))/.22) if tr.random()<.30 else 0*a)
    top=np.stack([at_roof(x+dx+a*hw+yaw*q*len_,y+q*len_+(chip+.10*np.sin(a*5+ph[3])+.05*np.sin(a*17+ph[2]))*(q<.05)+yaw*a*hw,zf(a)+dz+wv(q)+TH*(1-q*len_/SHOW)-(.17 if q==0 else .04 if q==.03 else 0.)) for q in v],1);low=top-TH*.92*Z
    b.grid(np.concatenate([top,low[::-1]],0),True)
    b.grid(np.stack([top[:,0],low[:,0]],1))
PAN=lambda a:.35+2.35*a*a
COV=lambda a:2.55+3.05*(1-a*a)**.80
NC=30
for j in range(24):
    x=-pitch*j
    if j:
        xc=x+.5*pitch
        for k in range(NC):clay_tile(roof,xc,k*SHOW-1.4,PAN,.47*pitch,7.4)
        a=np.linspace(-1,1,25);ln=1.15+4.3*np.maximum(0,1-np.abs(a)**1.55)**1.05+.55*np.abs(np.sin(a*pi*1.5))*(np.abs(a)<.99)          # the drip tile: a pointed tongue that throws the water clear of the wood
        P=np.stack([at_roof(xc+a*.455*pitch*(1-.05*q),-1.45-q*ln*.30,PAN(a)+.55-q*ln) for q in np.linspace(0,1,6)],1);lip.grid(P);lip.grid(P+.62*EY);lip.grid(np.stack([P[:,-1],P[:,-1]+.62*EY],1))
        E_=P[1:-1,-1]-.10*EY+Z*.42;lip.tube(E_,.17,6);lip.tube(np.stack([at_roof(xc+.24*pitch*np.cos(q),-1.95,-.55+1.05*np.sin(q)) for q in np.linspace(0,tau,25)]),.13,6)
        OUTLETS.append(at_roof(xc,-1.45-5.45*.30,PAN(0.)+.55-5.55))
        slab(under,x,x+pitch,1.,165.,-2.4,1.9)
        slab(under,x,x+pitch,8.,11.,-9.8,7.5)
        slab(rafter,x+4.,x+8.,4.6,108.,-6.9,4.3)
        slab(rafter,x,x+pitch,5.1,8.3,-4.3,2.2)
    for k in range(NC):clay_tile(roof,x,k*SHOW-1.0,COV,.365*pitch,7.4)
    a=np.linspace(-1,1,21);ln=1.55+.42*np.cos(a*pi*4);P=np.stack([at_roof(x+a*.365*pitch*(1+.10*q),-1.25-q*ln*.45,COV(a)+.5-q*ln) for q in np.linspace(0,1,5)],1);lip.grid(P);lip.grid(P+.62*EY);lip.grid(np.stack([P[:,-1],P[:,-1]+.62*EY],1));lip.tube(P[1:-1,-1]-.08*EY+Z*.22,.13,6)
    mort=np.stack([at_roof(x+a*.33*pitch,.6,q) for q in(1.0,)]+[at_roof(x+a*.33*pitch,.6,COV(a)-.3)],1);under.grid(mort)                # lime stuffed behind the end of each row
# the verge: two courses of thin brick bedded in lime, saddled with the same tiles, lifting a little at the end
for z0,hw,h in((2.2,4.6,2.6),(4.8,3.7,2.3),(7.1,4.7,.9)):
    ys=np.linspace(-1.2,160,40);lift=.9*np.exp(-np.maximum(ys,0)/9.)
    sec=[(-hw,z0),(hw,z0),(hw,z0+h),(-hw,z0+h)];P=np.stack([at_roof(q,ys,w+lift) for q,w in sec],0);under.grid(P,True);under.add(P[:,0],[(0,1,2,3)])
for k in range(27):y=k*6.0-2.;clay_tile(roof,0.,y,lambda a:7.9+.9*np.exp(-max(y,0)/9.)+2.5*(1-a*a)**.8,4.9,8.6)
for j in (5,13,21):
    p=at_roof(-j*pitch,48,-9)
    under.tube([p-X*.15-Z*255,p],7.6,16)
    for i in range(3):slab(rafter,-j*pitch-10.-3*i,-j*pitch+10.+3*i,31.-8*i,67.,-22+6*i,5.8)
MS=Bag();PT=Bag();GR=Bag();u8,v5=np.meshgrid(np.linspace(0,tau,9)[:-1],np.linspace(0,1,5),indexing='ij')
for _ in range(4200):
    j_=tr.integers(0,23);side=tr.choice([-1,1]);x_=-pitch*j_+side*(.345*pitch+tr.normal(0,.35));y_=SHOW*tr.integers(0,NC-1)+tr.normal(-.5,.7);z_=1.55+tr.normal(0,.2);clump=.5+.5*math.sin(x_*.09+2)*math.sin(y_*.07+1)
    if tr.random()>.10+.90*clump**1.3:continue
    r_=tr.uniform(.24,.74)*(.55+.85*clump);q=np.cos(v5*pi/2);w_=1+.18*np.sin(u8*3+x_);MS.grid(at_roof(x_+r_*1.5*q*w_*np.cos(u8),y_+r_*q*w_*np.sin(u8),z_+r_*.75*np.sin(v5*pi/2)),True)
for _ in range(46):
    j_=tr.integers(0,14);on=tr.random()<.6;x_=-pitch*(j_+(.5 if on else 0))+tr.normal(0,.9);y_=tr.uniform(-.5,75);z_=(1.6 if on else 6.0);an=tr.uniform(0,tau);L_=tr.uniform(1.0,1.45);p,q=np.meshgrid(np.linspace(0,1,7),np.linspace(-1,1,5),indexing='ij');w_=L_*.42*np.sin(np.pi*np.clip(p*.86+.10,0,1))**.7*q;l_=L_*(p-.5)
    PT.grid(at_roof(x_+l_*np.cos(an)-w_*np.sin(an),y_+l_*np.sin(an)+w_*np.cos(an),z_+.28*q*q+.25*p**2+(0 if on else -.30*(l_*np.cos(an)-w_*np.sin(an))**2*.3)))
for _ in range(13):
    x_=-pitch*tr.integers(0,16)-.36*pitch;y_=SHOW*tr.integers(1,18)-.6
    for _ in range(9):
        an=tr.uniform(0,tau);h_=tr.uniform(1.6,4.6);t_=np.linspace(0,1,7);GR.tube(at_roof(x_+tr.normal(0,.3)+np.cos(an)*h_*.55*t_**2,y_+np.sin(an)*h_*.45*t_**2,1.6+h_*t_*(1-.25*t_)),np.linspace(.085,.012,7),4)
MOSSY=glaze('瓦上苔',(.040,.066,.016),(.165,.225,.058),1.6,.80,.25,gl=.0);skin(MS,MOSSY,'瓦缝苔');skin(GR,glaze('瓦头草',(.040,.055,.018),(.130,.150,.055),.6,.6,.05,gl=.05),'瓦头草')
m=M('落瓣');fc=m.noise(1.4,d=4);PTM=m.out(m.mixsh(.30,m.bsdf(m.ramp(fc,(.3,(.60,.62,.60)),(.7,(.80,.81,.79))),.42,spec=.3),m.n('BsdfTranslucent',{'Color':(.8,.82,.80)}).outputs[0]));skin(PT,PTM,'落瓣')
skin(roof,slate,'覆瓦');skin(lip,slate,'滴水与花边');skin(under,post,'檐下');skin(rafter,BARK,'椽头')
# A dark recess, with just a little warm light through two paper windows.
B=Bag();B.box((-189.,398.,-58.),(289.,12.,214.));B.done(post)
paper=glowm('微灯',(.92,.59,.35),.193);paper.cycles.emission_sampling='NONE'
B=Bag();D=Bag()
for x in (-139.,-232.):
    B.box((x,390.,-61.),(54,2,84))
    for i in range(6):D.box((x-27.+10.8*i,388.,-61.),(1.55,3,86))
    for i in (-34,-27,0,27,34):D.box((x,388.,-61.+i),(56,3,1.5))
B.done(paper);D.done(post)
# The gallery stands on a dressed stone sill. Catch a thin warm reflection
# on the wet outer post and panel edges under the window.
jamb=wood('廊柱',(.025,.008,.004),(.102,.038,.016),2,.166,.31,.41,fog=(FOG,.00021))
B=Bag();D=Bag();E=Bag()
for x in (-48.,-96.,-115.,-175.,-204.):
    B.box((x,386.,-58.),(7.2,11.,196.))
    E.box((x,384.,-147.),(12,17,17))
for z in (-11.,-106.,-136.):
    D.box((-156.,384.,z),(224.,11.,5.))
    D.box((-156.,382.,z+3.3),(220.,12.,1.4))
for x in np.arange(-188.,-49.,13.5):B.box((x,390.,-121.),(1.65,5.,26.))
E.box((-158.,383.,-157.),(241.,39.,16.))
E.box((-155.,364.,-162.),(247.,32.,6.))
bevel(B.done(jamb),.65,2);bevel(D.done(lintel),.56,2);bevel(E.done(stone),.87,2)
# The filaments thin by continuity as water accelerates, then separate
# into strings of glints. Look up the flux at emission, not observation.
class Runoff:
    def __init__(self):
        r=np.random.default_rng(8);self.falls=[]
        for k,o in enumerate(OUTLETS[:15]):
            if k in (2,6,11):continue
            self.falls.append((o,r.uniform(.68,1.15),r.uniform(0,tau),r.uniform(4.5,12.)))
        self.tau=np.linspace(.0,.635,97)
        self.pos=A([v[0] for v in self.falls])[:,None,:]
        k,ph,u=A([v[1:] for v in self.falls]).T[:,:,None]
        self.k,self.ph,self.u=k,ph,u
        self.obj=streaks((len(self.tau)-1)*len(k),np.repeat(k,96)*1.13,'檐溜')
        a=np.linspace(0,tau,8,endpoint=False)
        self.ring=(dots(np.cos(a))*X+dots(np.sin(a))*Y)[None,:,None,:]
        B=Bag()
        for p in self.pos:B.grid(np.zeros((8,97,3)),True)
        self.body=skin(B,WATER,'檐滴 · 水股')
        self.body.visible_shadow=False
    def sample(self,t):
        s=self.tau;u=t-s;p=self.ph;k=self.k
        flux=.60+.24*np.sin(19*u+p)+.26*np.sin(49*u+2*p)+.092*np.sin(123*u+3*p)
        r=k*flux*np.sqrt(42/(42+GRAV*s))
        r=r*ss(.17,.056,s-.12*flux*k)+(.045+.15*k)*ss(.115,.18,s)*(np.sin(261*u+p)>.32)
        r=np.maximum(.002,r)*(1-.58*e(50,86,t*FPS))
        c=self.pos-dots(self.u*s*(1+.25*np.sin(13*u+p)))*EY-dots(s*(43+.5*GRAV*s))*Z+dots(4*s*s+.19*np.sin(23*u+p)*s)*X
        body=c[:,None]+dots(r[:,None])*self.ring
        glints=ribbons(c[:,:-1].reshape(-1,3)-X*.12,c[:,1:].reshape(-1,3)-X*.12,(.73*r[:,:-1]).ravel())
        return body.astype('f'),glints.astype('f')
DRIPS=Runoff()
# Water from the wall coping catches light at the lip, breaks up and
# fades in the shadow of the wall. Each thread begins at a real pan outlet.
class WallWater:
    def __init__(self):
        r=np.random.default_rng(648)
        self.pos=A([p for p in WALLSPILL if -570<p[0]<1050])[:,None,:]
        n=len(self.pos)
        self.k=r.uniform(.34,.99,(n,1))
        self.ph=r.uniform(0.,tau,(n,1))
        self.u=r.uniform(6,12,(n,1))
        self.tau=np.linspace(0.,.725,53)
        self.o=streaks(n*52,np.repeat(.45+.61*self.k,52),'墙头落水')
    def sample(self,t):
        s=self.tau;u=t-s;k=self.k;p=self.ph
        dr=.51+.25*np.cos(21*u+2*p)+.21*np.cos(63*u+p)+.13*np.sin(48*u+3*p)
        fall=s*(26+.5*GRAV*s)
        q=self.pos+dots(s*self.u)*OUTWARD-dots(fall)*Z
        q[...,2]=np.maximum(q[...,2],FLOOR)
        r=JAMB*k*(.15+.58*dr)*np.sqrt(26./(26.+GRAV*s))
        r*=ss(.19,.057,s-.16*k*dr)+ss(.07,.18,s)*.86*(np.sin(168*u+2*p)>.21)
        return ribbons(q[:,:-1].reshape(-1,3),q[:,1:].reshape(-1,3),r[:,:-1].ravel()).astype('f')
SPILL=WallWater()

# lighting
world((.19,.36,.50),(.008,.025,.044),.5,-.18,.68)
moon=light('SUN',(-3,4.,6.),(0,0,0),2.38,(.65,.91,1.),.14,'水月')
key=light('AREA',(-4.6,2.16,3.6),(0,0,0),158.,(.76,.90,1.),3.0,'云隙')
fill=light('AREA',(3.78,-3.65,3.46),(0,0,0),57.,(.91,.96,1.),3.25,'反光')
rim=light('AREA',(5.5,3.,1.4),(0,0,.3),92.,(.64,.82,1.),2.8,'一线天')
for l in (key,fill,rim):l.data.shape='DISK'
light('AREA',(-6.6,-1.93,1.7),(0,0,0),13.,(.68,.87,.99),.92,'水光')
# Off-axis cloud openings reflected in the wet film.
def silver(p,w,h,a):
    u,v=axes(unit(A(p)))
    o=mesh([A(p)+u*w*i+v*h*j for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))],[(0,1,2,3)],glowm('水中天',(.81,.93,1.),a))
    o.visible_camera=o.visible_shadow=o.visible_diffuse=False
    o.data.materials[0].cycles.emission_sampling='NONE'
silver((-9.,-8.,9.),.96,2.8,59.)
silver((8.,2.,6.),.62,2.6,39.)
light('AREA',PEAR+(97,-347,533),PEAR+(-66,0,204),1240000,(.67,.85,.96),310,'庭月')
light('AREA',GATE+(-161,-398,239),GATE+(0,-23,88),424000,(.858,.814,.685),186,'窗纸反照')
light('AREA',GATE+(147,-257,305),GATE+(0,-31,178),205000,(.69,.85,1.),105,'檐外散光')
light('AREA',(-128,299,-65),(-113,387,-61),13700,(1.,.61,.33),77,'窗下')
# the wet court throws the sky back up under the eave; without it the drip tiles are a black band
light('AREA',(-95,120,-150),(-95,245,12),46000,(.66,.82,.88),190,'雨地反光')
# camera
K=[(-.3,.88,-10.65,.74, .37,0,-.075,125,10.11,.64),
   (0.,.94,-11.02,.79, .39,0,-.06,124,10.48,.63),
   (.9,1.17,-12.59,1.02, .55,0,.005,121,12.06,.56),
   (1.65,1.55,-15.96,1.43, .97,0,.26,114,15.49,.50),
   (2.45,2.19,-22.89,2.20, 2.34,0,.97,102,22.61,.39),
   (3.25,3.01,-31.57,3.21, 4.32,0,1.80,89,31.51,.30),
   (4.25,4.02,-41.20,4.52, 6.98,0,2.82,78,41.46,.235)]
K=[(*row[:-1],1.66*row[-1]) for row in K]
# Retain every smoothed macro key through 50. The continuation matches
# position and velocity there, including the optical axis and focus.
CAM=camera(K,N,sm=.20,shutter=SHUTTER)
# The last traverse runs along the beam rather than panning at the post.
# In the two rooms its front face subtends the same 15.8 cm field.
HOUSE_YAW=-math.atan(.081)
HOUSE_RIGHT=A((cos(HOUSE_YAW),sin(HOUSE_YAW),0.))
HOUSE_AT=A((31.5,-41.65,5.45))
HOUSE_RAY=unit(A((.081,1.,-.08)))
GALLERY=YuEave(HOUSE_AT+15.92*HOUSE_RAY,HOUSE_YAW,100.,.47)
def garden_rail():
    P=soft(A([rail(f/FPS,K) for f in range(-2,N+3)]),.20)
    def optics(p):
        x,y,z,tx,ty,tz,lens,focus,stop=p
        return A([x,y,z,(tx-x)/-y,(tz-z)/-y,lens,focus,stop])
    a=optics(P[52]);v=(optics(P[53])-optics(P[51]))*.5
    b=A([3.22,-26.08,4.42,.052,-.148,70.8,33.8,1.83])
    w=A([.008,-.053,.033,.0004,-.00084,-.36,.19,.014])
    poses=[];side=[]
    for f in range(-2,N+3):
        p=optics(P[f+2])
        if f>50:
            u=(f-50)/45
            p=cub(a,a+15*v,b-15*w,b,u)
        if f in (60,61):side.append((f,*p))
        if f==62:
            side.extend([(68,2.97,-25.21,3.44,.031,-.112,91.,27.9,1.25),
                         (75,3.78,-27.92,4.02,.049,-.133,84.,33.,1.69),
                         (80,5.69,-30.68,4.44,.060,-.132,79.,37.4,1.86),
                         (84,9.51,-34.10,4.85,.071,-.121,75.3,41.4,2.03),
                         (87,14.41,-37.06,5.14,.078,-.103,73.4,41.7,2.24),
                         (89,18.06,-39.29,5.31,.080,-.09,72.4,31.4,2.45)])
            for j in (91,93,96,99):
                side.append((j,*(HOUSE_AT+(j-95.5)*2.10*HOUSE_RIGHT),
                             .081,-.08,72.,16.82 if j==91 else 15.87,2.2))
        if f>61:p=rail(f,side)
        x,y,z,h,k,lens,focus,stop=p
        q=Vector((h,1,k)).to_track_quat('-Z','Y')
        poses.append(q)
        if f<=50:continue
        CAM.location=(x,y,z);CAM.rotation_quaternion=q
        CAM.data.lens=lens;CAM.data.dof.focus_distance=focus;CAM.data.dof.aperture_fstop=stop
        for obj,key in [(CAM,'location'),(CAM,'rotation_quaternion'),(CAM.data,'lens'),
                        (CAM.data.dof,'focus_distance'),(CAM.data.dof,'aperture_fstop')]:
            obj.keyframe_insert(key,frame=f)
    print('CAMERA garden fastest turn %.2f deg/s'%max(math.degrees(q.rotation_difference(r).angle)*FPS
          for q,r in zip(poses,poses[1:])),flush=True)
garden_rail()
CAM.data.sensor_width=72.
CAM.data.clip_end=3400
CAM.data.dof.aperture_blades=9
# A little opening headroom for the tallest bud. No extra pan or roll.
for f,s in ((-2,.015),(0,.015),(10,0.),(N,0.)):
    CAM.data.shift_y=s
    CAM.data.keyframe_insert('shift_y',frame=f)
# Compute the contact in the moving branch's reference frame, then let go.
# Neither a flying bead nor the released drop inherits any subsequent sway.
def hinge(t):
    return (.0025*cos(t*3.45),twig_bend(t),.0021*sin(2.63*t))
def stalk(i,t,c):
    a=stem_bend(i,t)/np.hypot(c[0],c[1])
    return (-a*c[1]+.011*sin(i+t*3.1),a*c[0],.007*cos(3.15*t+i*3.7))
def to_world(i,t,q):
    _,_,p,c=STEMS[i]
    r=A(Euler(hinge(t)).to_matrix());a=A(Euler(stalk(i,t,c)).to_matrix())
    return PIVOT+r@(p-PIVOT+a@(c+q))

# The same wet lip that receives the first impact. Do not track the shake
# after the impact: the blade must be free to bend away from the lens.
FIRST_WATER,first_light = yu_water(.47)
def from_water():
    b,r,a,ev,o = DROPS[0]
    r *= .63
    P=soft(A([rail(f/FPS,K) for f in range(-2,N+3)]),.20)
    # Distance in radii, horizontal/vertical position of the equator
    # in picture widths, focal length and stop.
    path=[(-2,1.85,.11,.00,147.6,4.5),(-1,2.13,.041,.00,147.6,4.5),
          (0,2.54,-.041,.00,147.6,4.45),(1,3.06,-.108,-.006,147.6,4.25),
          (2,4.05,-.159,-.016,147.6,4.1),(3,5.39,-.176,-.029,147.,3.8),
          (5,9.67,-.138,-.055,144.,3.3),(6,12.15874074,-0.1003037037,-0.06773333333,142.1333333,3.037407407),
          # Give the impact room before it arrives. At 12 the loaded petal dips
          # almost a third of a centimetre; keep both crown and bead in the gate.
          (8,21.35,-.018,-.058,138.,2.62),
          (11,40.1,.045,-.049,132.,2.12),(12,46.65,.066,-.054,130.,1.98),
          (15,61.6,.101,-.093,127.,1.59),(20,81.5,.116,-.127,123.,1.21),
          (24,93.6,.111,-.163,121.,1.02),(28,104.,.092,-.172,120.,.94)]
    for f in range(-2,27):
        t=min(10.8,f)/FPS
        centre=to_world(0,t,b.rim(a,0.)+r*A([.08*sin(t*4+a),0.,-1.56]))
        d,dx,dz,lens,stop=rail(f,path)
        d*=r
        orig=P[f+2]
        v=unit(orig[3:6]-orig[:3])
        right=unit(np.cross(v,Z))
        up=np.cross(right,v)
        eye=centre-d*v-(right*dx+up*dz)*d*72./lens
        focus=d-r*.86+.30*e(9,19,f)
        k=e5(15,27,f)
        yu_key(CAM,f,eye*(1-k)+k*orig[:3],v,lens*(1-k)+k*orig[6],
               focus*(1-k)+k*orig[7],stop*(1-k)+k*orig[8])
        CAM.data.shift_y=0.
        CAM.data.keyframe_insert('shift_y',frame=f)
from_water()

def shape_ball(n,k):
    B=Bag();B.grid(uvball(n,k),True);o=skin(B,FLYING,'水滴 · 原型')
    o.hide_render=True
    return o.data
m=M('水花 · 碎光')
glass=m.n('BsdfGlass',{'Color':(.95,.993,1.),'Roughness':.007,'IOR':1.333}).outputs[0]
facing=m.n('LayerWeight').outputs['Facing']
nz=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Normal']}).outputs[2]
f=m.add(m.mul(.416,m.mt('POWER',facing,1.85)),m.mul(.48,m.step(nz,-.33,-.89)))
FLYING=m.out(m.n('AddShader',{0:glass,1:m.n('Emission',{0:(.77,.95,1.),1:f}).outputs[0]}).outputs[0])
FLYING.cycles.emission_sampling='NONE'
LENS=shape_ball(44,30)
LENS.materials[0]=WATER
PEARL=shape_ball(14,11)
def flight(origin,v,r,f0,life,hero=False):
    o=link(bpy.data.objects.new('离枝' if hero else '溅珠',LENS if hero else PEARL))
    # Transform motion is evaluated by Cycles over the same exposure as the rain.
    for f in np.arange(np.floor(f0*4-1),np.ceil((f0+life*FPS)*4+2))*.25:
        t=(f-f0)/FPS
        o.location=origin+v*t-.5*GRAV*t*t*Z
        h=1.+(.19*cos(t*156)*exp(-19*t) if hero else .047)
        rad=r*e(-.0009,.0004,t)*(1-e(life*.80,life,t))
        o.scale=(rad/sqrt(h),rad/sqrt(h),rad*h)
        o.keyframe_insert('location',frame=f)
        o.keyframe_insert('scale',frame=f)
    o.cycles.motion_steps=2
    BALLS.append((o,f0,f0+life*FPS))
IMPACTS=[];BALLS=[]
for idx,ev in enumerate(EVENTS):
    i,j,hit,split,r,v,a0,a1=ev
    b=BLADES[i,j];rgen=np.random.default_rng(3007+idx)
    arrival=hit/FPS;detach=split/FPS
    p,d=b.sample(.876,.79 if i==0 and j==0 else (-.42 if a0<0 else .46))
    c=to_world(i,arrival,p)
    tail=streaks(1,.46,'着花 · 来雨')
    B=Bag();B.grid(np.zeros((48,8,3)),True);fountain=skin(B,FLYING,'溅起水冠')
    IMPACTS.append((b,ev,c,p,d,tail,fountain))
    for k in range(13):
        a=tau*(k+rgen.uniform(-.3,.3))/13
        sp=rgen.uniform(4.,13.5)
        vel=A([sp*cos(a)+7.6,sp*sin(a)-9.4,rgen.uniform(15,35)])
        flight(c+.055*unit(vel),vel,rgen.uniform(.018,.047),hit,rgen.uniform(.050,.087))
    def release_point(t):
        return to_world(i,t,b.rim(a1,flex(ev,t)))-r*2.44*Z
    q=release_point(detach)
    vel=(q-release_point(detach-.0005))/.0005+1.0*X-3.55*Z
    flight(q,vel,r*.97,split,.245,True)
def splash(t):
    for o,first,last in BALLS:visible(o,first-.18<=t*FPS<=last+.18)
    for b,ev,c,p,d,tail,fountain in IMPACTS:
        i,j,f=ev[:3]
        dt=t-f/FPS;h=SHUTTER/(FPS*2.)
        show=-.15<dt<h
        visible(tail,show)
        if show:
            v=A((51.,-12.,-486.))
            start=c+v*(dt-h);end=c+v*min(0.,dt+h)
            setco(tail,ribbons(start[None],end[None],np.array([.017])))
        visible(fountain,0<=dt<.035)
        if not fountain.hide_render:
            # A flared, scalloped annulus and the detached ballistic beads above it.
            a=np.linspace(0,tau,48,endpoint=False)[:,None]
            s=np.linspace(0,1,8)
            w=(.048+(s**.68)*(.167+dt*2.))*(1+.13*np.cos(7*a+i))
            z=(.126+.091*np.sin(7*a+i)+.064*np.cos(11*a))*(s**2)*(1-dt/.035)
            q=to_world(i,t,p+d*flex(ev,t))
            setco(fountain,q+dots(w*np.cos(a))*X+dots(.72*w*np.sin(a))*Y+dots(z-.018)*Z)

# Bake the soft, global motion. The local hit deformation is evaluated once
# per image, directly on the thin surface and on all its contact points.
for f in range(-2,N+3):
    t=f/FPS
    BRANCH.rotation_euler=hinge(t);BRANCH.keyframe_insert('rotation_euler',frame=f)
    for i,o,base,c in STEMS:
        o.rotation_euler=stalk(i,t,c);o.keyframe_insert('rotation_euler',frame=f)

# No Blender mesh copies. Cache one height channel for the flags and the
# sampled water paths, only for frames that will actually be rendered.
@lru_cache(maxsize=N)
def rain_sample(f):
    t=f/FPS
    return POOL.sample(t),[r.sample(t) for r in RAIN],DRIPS.sample(t),SPILL.sample(t)
begin_bake=time.perf_counter()
for f in (range(N) if 'CHECK' in AR else FR):
    if 'CHECK' in AR or not os.path.isfile(os.path.join(OUT,'f%04d.png'%f)):rain_sample(f)
print('BAKED rain %.3fs for %d exposures'%
      (time.perf_counter()-begin_bake,rain_sample.cache_info().currsize),flush=True)
def setup(f):
    start=time.perf_counter();t=f/FPS;splash(t);far_hits(t)
    GALLERY.at(f,f>=70)
    first_light(f)
    material=FIRST_WATER if f<9 else WATER
    slots=DROPS[0][-1].data.materials
    if slots[0]!=material:slots[0]=material
    (z,spray),showers,(body,glints),runoff=rain_sample(f)
    for r,points in zip(RAIN,showers):yu_coords(r.obj,points)
    yu_coords(DRIPS.body,body);yu_coords(DRIPS.obj,glints);yu_coords(SPILL.o,runoff)
    POOL.p[:,:,2]=z
    yu_coords(POOL.o,POOL.p);yu_coords(POOL.splash,spray)
    for b,r,a,ev,o in DROPS:
        bend=b.move(t) if ev else 0.
        pendant_at(b,r,a,ev,o,t,bend)
    elapsed=time.perf_counter()-start
    print("SETUP",f,round(elapsed,5),flush=True)
    return elapsed
print("OBJECTS",len(S.collection.objects),flush=True)
print('VERTICES',sum(len(me.vertices) for me in bpy.data.meshes),
      'with instances',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH' and not o.hide_render),flush=True)
if 'CHECK' in AR:
    # Measure the real mesh, including the rotated tips, rather than
    # projecting the corners of a bounding box over the last few flowers.
    def vertices(me):
        xyz=np.empty((len(me.vertices),3),'f')
        me.vertices.foreach_get('co',xyz.ravel())
        return xyz
    samples={me.name:vertices(me) for me in SPRIGS}
    def tree_bounds():
        wood=np.concatenate(OLD.V)
        low=wood.min(axis=0);high=wood.max(axis=0)
        for o in TIPS:
            local=samples[o.data.name]@A(o.rotation_quaternion.to_matrix()).T*o.scale.x
            p=local+A(o.location)-PEAR
            low=np.minimum(low,p.min(axis=0));high=np.maximum(high,p.max(axis=0))
        return low,high
    lowlim,highlim=tree_bounds()
    wall_axis=ALONG[:2]
    rim_pts=vertices(bpy.data.objects['旧石围沿'].data)
    step_pts=vertices(bpy.data.objects['门前三级'].data)
    door_pts=vertices(bpy.data.objects['双扇门'].data)
    roof_pts=vertices(bpy.data.objects['滴水瓦'].data)
    clearance=(step_pts[:,:2]@wall_axis).min()-(rim_pts[:,:2]@wall_axis).max()
    opening=np.ptp(door_pts[:,:2]@wall_axis)
    print('TREE cm height, spread, fork',np.round([highlim[2],highlim[0]-lowlim[0],tr[7,2]],2),flush=True)
    print('ROUTE cm clear, pair of doors, gate height',
          np.round([clearance,opening,roof_pts[:,2].max()-FLOOR],2),flush=True)
    assert clearance>opening and 450.<highlim[2]<600.

    # Optional timing pass. Check every frame, independent of the render list.
    costs=[]
    for f in range(N):
        S.frame_set(f)
        costs.append(setup(f))
        bpy.context.view_layer.update()
    print('TIMES ms med/p95/max',np.round(np.percentile(costs,[50,95,100])*1000,3),flush=True)
run(setup,expo=.47,glare=.20,bounces=6,clamp=7.)

