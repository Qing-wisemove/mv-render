"""梅影入纸 · 画里庐州 35.  0..99, 24 fps. Metres, desktop at z = 0.
blender -b -t 3 -P c35.py -- OUTDIR 640 12 0,36,60,99 CPU
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
from math import pi, tau, sin, cos, radians, exp, sqrt
from mathutils import Matrix
N = 100
OUT = os.path.abspath(OUT)
S.render.fps = FPS
S.frame_start, S.frame_end = 0, N-1
A = np.asarray
X,Y,Z = np.eye(3)
rng = np.random.default_rng(3524)

def unit(d):
    return d/(np.linalg.norm(d,axis=-1,keepdims=True)+1.e-13)
def dot(v):
    return A(v)[...,None]
def turn(a):
    return A(((cos(a),-sin(a)),(sin(a),cos(a))))
def basis(n):
    n=unit(A(n))
    u=unit(np.cross(Y if abs(n[1])<.9 else X,n))
    return np.stack((u,np.cross(n,u),n),1)
def bean(b,c,sz,ax=None,n=12,k=9):
    a=np.linspace(0,tau,n,endpoint=False)[:,None]
    v=np.linspace(-pi/2,pi/2,k)[None,:]
    p=np.stack((np.cos(a)*np.cos(v),np.sin(a)*np.cos(v),np.sin(v)+0*a),-1)*sz
    if ax is not None:p=p@ax.T
    b.grid(c+p,True)
def cubic(p,q,s,r,t):
    t=dot(t)
    return p*(1-t)**3+3*q*t*(1-t)**2+3*s*t*t*(1-t)+r*t**3
def block(name,m,c,d,w=.001,a=0.):
    b=Bag()
    b.box((0,0,0),d)
    o=b.done(m,False,name)
    o.location=c
    o.rotation_euler.z=a
    if w:bevel(o,w,4)
    return o
def node(name,p,parent=None):
    o=link(bpy.data.objects.new(name,None))
    o.parent=parent
    o.location=p
    return o

# 光从左上穿过中间的空扇。Layout in centimetres on z=0, plus actual
# height towards the moon. Lift *each* joint onto its ray before sweeping
# the bark, building flowers or applying wind. The silk has no image input.
MOON=A((-.48,.94,1.))
def lift(x,y,h):
    return .01*(X*x+Y*y+h*MOON)

# A hierarchy of bending points. A rest coordinate frame inside each joint
# lets parent and daughter wood share their exact point of attachment.
def wind(sec,phase):
    u=sec-1.5-phase
    if u<=0:return 0.
    return (e(0,.54,u)*exp(-.82*max(0,u-.53))*cos(4.76*(u-.51))
            +.33*e(.36,1.16,u)*exp(-1.1*max(0,u-1.16))*sin(6.32*(u-.65))
            +.09*e(.5,1.7,u))
class Joint:
    def __init__(self,name,pt,up,gain,phase,axis):
        self.p=A(pt)
        self.up=up
        self.phase=phase
        self.g=gain
        self.axis=Vector(unit(A(axis)))
        self.o=node(name,pt,up.space if up else None)
        self.space=node('枝上坐标',-self.p,self.o)
        self.o.rotation_mode='QUATERNION'
        for f in range(-2,N+3):
            self.o.rotation_quaternion=self.q(f/FPS)
            self.o.keyframe_insert('rotation_quaternion',frame=f)
    def q(self,t):
        return Quaternion(self.axis,self.g*wind(t,self.phase))
    def pose(self,t):
        rot=A(self.q(t).to_matrix())
        d=self.p-rot@self.p
        if not self.up:return rot,d
        r,p=self.up.pose(t)
        return r@rot,r@d+p
def attach(o,j):
    o.parent=j.space
    return o

BARK=plain('苍皮',(.013,.009,.009),(.125,.089,.067),90,.76,.6,.001)
CALYX=plain('宿萼',(.038,.008,.015),(.135,.031,.033),168,.68,.15,.0001)
ANTHER=plain('花药',(.26,.127,.038),(.51,.36,.166),420,.55,.18,.00006)
def plum_skin():
    m=M('霜梅 · 薄瓣')
    u,v,_=m.xyz('UV')
    fan=m.mt('DIVIDE',m.sub(v,.49),m.add(.29,m.mul(u,.79)))
    tex=m.n('CombineXYZ',{0:m.mul(fan,35.),1:m.mul(u,2.4),2:0.25})
    silk=m.n('TexNoise',{'Vector':tex.outputs[0],'Scale':1.,'Detail':4.,'Distortion':.42}).outputs[0]
    gr=m.noise(21,(.31,1,1),4,'UV')
    c=m.ramp(m.add(u,m.mul(m.sub(silk,.5),.16)),(.02,(.154,.031,.067)),
        (.26,(.42,.143,.217)),(.48,(.865,.68,.708)),(.78,(.99,.983,.99)),(.99,(.88,.88,.91)))
    n=m.bump(m.add(silk,m.mul(gr,.55)),.23,.000083)
    sh=m.mixsh(.19,m.bsdf(c,.53,n,.25,**{'Sheen Weight':.18}),
               m.n('BsdfTranslucent',{'Color':c,'Normal':n}).outputs[0])
    # Light transmitted by one petal, attenuated again where petals overlap.
    # A single, continuous surface travels from the flower all the way down.
    tr=m.mul(m.add(.13,m.mul(m.step(u,.03,.97),.34)),m.add(.78,m.mul(silk,.43)))
    ray=m.n('LightPath').outputs['Is Shadow Ray']
    return m.out(m.mixsh(m.mul(tr,ray),sh,m.n('BsdfTransparent',{'Color':(.94,.96,.99)}).outputs[0]))
PETAL=plum_skin()

def limb(j,marks,name='老干',ancient=False):
    # Tight fillets on the backs of the elbows, flatter on the long strokes.
    p=A([lift(*m[:3]) for m in marks])
    rad=A([m[-1] for m in marks])*.001
    T=np.gradient(p,axis=0)
    C=[]; rr=[]
    for i,(a,b) in enumerate(zip(p,p[1:])):
        L=np.linalg.norm(b-a)
        u=np.linspace(0,1,max(9,int(L/.0016)),endpoint=False)
        k=.135 if ancient else .225
        C.append(cubic(a,a+unit(T[i])*k*L,b-unit(T[i+1])*k*L,b,u))
        rr.append(rad[i]+(rad[i+1]-rad[i])*u)
    C=np.vstack(C+[p[-1:]])
    w=np.r_[np.concatenate(rr),rad[-1]]
    dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
    T=unit(np.gradient(C,axis=0))
    U=[basis(T[0])[:,0]]
    for t in T[1:]:U.append(unit(U[-1]-t*(t@U[-1])))
    U=A(U); V=np.cross(T,U)
    seed=int(rng.integers(99999))
    w*=1+(.198 if ancient else .087)*fb(dist*83,seed,4)
    C+=dot(w*(.123 if ancient else .046))*(U*dot(fb(dist*124,seed+2,3))+V*dot(fb(dist*107,seed+5,3)))
    a=np.linspace(0,tau,28 if ancient else 11,endpoint=False)[:,None]
    r=w*(1+.083*np.sin(3*a+dist*29)+.047*np.cos(7*a-dist*15)+.035*np.cos(11*a+dist*62))
    skin=C+dot(r*np.cos(a))*U+dot(r*np.sin(a))*V
    b=Bag()
    b.grid(skin,True)
    b.grid(np.stack((skin[:,-1],np.broadcast_to(C[-1],skin[:,-1].shape)),1),True)
    for i in range(1,len(marks)-1):
        if rng.random()>.66:continue
        f=basis(unit(p[i+1]-p[i-1]))
        bean(b,p[i],rad[i]*A((1.12,1.07,.72)),f)
    if ancient:
        for i in range(int(dist[-1]*270)):
            ix=int(rng.integers(0,len(C)))
            t=rng.random()*tau
            k=rng.uniform(.09,.325)*w[ix]
            bean(b,C[ix]+(U[ix]*cos(t)+V[ix]*sin(t))*.97*w[ix],k*A((.86,1.,1.72)),basis(T[ix]),8,6)
    # Raised bark plates, the torn bases of worn-off spurs, and dried
    # scales at the younger nodes. These are all on the actual wood.
    rrng=np.random.default_rng(seed+41)
    for i in range(int(dist[-1]*(149 if ancient else 43))):
        ix=int(rrng.integers(2,len(C)-2))
        az=rrng.uniform(-pi,pi)
        d=U[ix]*cos(az)+V[ix]*sin(az)
        r=w[ix]
        tang=T[ix]
        if r<.00067:continue
        k=min(.0037,r*.38)
        a=C[ix]+d*.76*r
        v=rrng.uniform(.3,1.94)*tang
        l=rrng.uniform(.53,1.8) if ancient else rrng.uniform(1.,2.7)
        b.tube([a,a+k*(d*.94+v*.48),a+k*(l*d+v),a+k*(l*d+v*1.46)],
               k*A([.7,.63,.41,.048]),6)
    attach(b.done(BARK,True,name),j)
    return p

# The bole enters from below and to the left. The high spur bends away
# from the opening. The low one comes back almost to the snow on the sill.
ROOT=Joint('老枝受风',lift(-68,-38,95),None,.018,0.,(-.32,.15,-1.))
bole=limb(ROOT,[(-68,-38,95,39),(-49,-25,77,29),(-32,-13,70,22),
 (-26,-9.9,68,16.2),(-21.7,-6.7,65,13.8),(-19.2,-6.2,63,9.7),
 (-16.4,-4.1,61,11.2),(-14.6,-4.38,60,8.2),(-11.4,-2.55,58,7.8),
 (-10.1,.14,55,8.96),(-7.75,1.35,54,5.98),(-7.97,3.27,52,5.1),
 (-6.5,4.1,51,4.95),(-2.7,3.66,49,3.64),(-.3,4.6,48,3.12),
 (2.9,5.18,47,2.14),(5.4,6.84,46,1.28),(9.2,7.51,46,.69),(10.5,8.36,46,.16)],ancient=True)
NEAR=Joint('横斜',bole[9],ROOT,.054,.045,(.6,.25,-1.))
near=limb(NEAR,[(-10.1,.14,55,4.9),(-7.25,-.21,54,3.9),(-5.58,-1.23,53,3.22),
 (-3.9,-1.37,52.5,3.02),(-1.32,-2.97,52,2.43),(1.33,-2.75,51,2.27),
 (3.4,-1.35,49.5,1.87),(5.54,-.49,48.5,1.66),(8.31,-.05,47,1.31),
 (11.85,2.29,46,.98),(14.25,2.28,46,.68),(16.47,3.46,46,.19)],'迎风梢')
FAR=Joint('隔院斜出',bole[6],ROOT,.014,.11,(1.,.18,.46))
far=limb(FAR,[(-16.4,-4.1,61,4.7),(-14.7,-.6,86,3.43),(-15.6,2.26,112,2.56),
 (-13.08,5.78,136,2.22),(-12.68,9.74,153,1.87),(-9.4,13.,164,1.38),
 (-7.9,17.69,179,.96),(-5.7,19.6,185,.33)],'疏影 · 远梢')
LOW=Joint('下垂',bole[8],ROOT,.079,.126,(-.46,.71,1.))
low=limb(LOW,[(-11.4,-2.55,58,3.2),(-11.26,-4.6,57,2.83),
 (-9.37,-6.36,56,1.92),(-8.27,-8.8,56,1.33),(-5.63,-10.12,56,.86),
 (-4.18,-11.12,56,.14)],'垂枝')
def side(j,path):
    return limb(j,path,'一折')
side(ROOT,[(-14.6,-4.38,60,5.5),(-15.7,-6.52,59,3.6),(-15.68,-7.33,59,2.6)])
side(ROOT,[(-16.4,-4.1,61,3.8),(-18.42,-2.58,61,2.46),(-19.31,-.25,63,1.14),(-21.1,1.44,65,.37)])
side(ROOT,[(-7.75,1.35,54,3.2),(-5.64,1.72,53,1.86),(-4.68,2.55,53,.62)])
up=side(ROOT,[(-6.5,4.1,51,2.56),(-4.93,6.71,51,1.87),(-5.1,8.58,50,1.24),(-4.3,11.46,52,.73),(-4.83,12.86,53,.24)])
side(ROOT,[(-.3,4.6,48,2.2),(.67,6.9,49,1.46),(2.63,10.,52,.33)])
side(ROOT,[(2.9,5.18,47,1.82),(5.62,4.65,46,1.25),(6.84,5.14,46,.58)])
side(FAR,[(-15.6,2.26,112,1.86),(-18.16,4.,126,1.53),(-18.4,6.3,137,1.21),(-20.3,9.68,149,.6),(-23.57,10.62,155,.26)])
side(FAR,[(-13.08,5.78,136,1.63),(-9.39,7.88,143,1.26),(-7.24,10.22,147,.24)])
side(LOW,[(-9.37,-6.36,56,1.4),(-10.18,-8.96,56,.75),(-9.69,-10.3,57,.28)])
spur=side(NEAR,[(1.33,-2.75,51,1.9),(1.87,-1.29,50,1.67),(3.22,.23,48,1.35),(3.69,1.48,47,.6)])
side(NEAR,[(8.31,-.05,47,1.09),(10.38,-.17,47,.83),(12.6,-.84,47,.26)])
side(NEAR,[(-5.58,-1.23,53,1.56),(-4.4,-3.22,53,.89),(-2.87,-4.52,54,.22)])
# Short spurs and a strand splitting from the old wood.
state=rng.bit_generator.state
side(ROOT,[(-19.2,-6.2,63,4.96),(-16.6,-5.98,62,3.34),(-15.39,-5.28,61,2.91),(-14.6,-4.38,60,2.9)])
side(ROOT,[(-11.4,-2.55,58,3.42),(-10.98,-.67,57,2.08),(-11.7,1.74,56,1.73),(-10.97,2.44,55,1.12),(-10.58,4.03,55,.16)])
side(ROOT,[(-11.7,1.74,56,1.11),(-12.29,2.27,56,.76),(-12.56,3.06,56,.14)])
side(ROOT,[(-7.75,1.35,54,2.38),(-7.39,2.92,52.8,1.6),(-6.5,4.1,51,1.1)])
side(ROOT,[(-2.7,3.66,49,1.26),(-1.48,3.94,49,.85),(.07,3.83,48,.12)])
side(ROOT,[(5.4,6.84,46,1.1),(6.42,7.81,46.2,.67),(8.25,8.7,46.34,.12)])
side(NEAR,[(3.4,-1.35,49.5,1.39),(4.55,-1.91,49.63,.89),(4.92,-2.85,49.86,.12)])
side(NEAR,[(11.85,2.29,46,.78),(12.63,3.15,46,.52),(14.59,3.74,46,.17)])
side(LOW,[(-8.27,-8.8,56,1.14),(-7.76,-9.74,56,.68),(-6.73,-11.08,56,.14)])
rng.bit_generator.state=state


# Five cupped petals, a short calyx, individual filaments and anthers.
def blade(length,width,cup,phase,free):
    nu,nv=(49,31) if free else (23,15)
    u,v=np.meshgrid(.5-.499995*np.cos(np.linspace(0,pi,nu)),np.linspace(-1,1,nv),indexing='ij')
    span=np.sqrt(4*u*(1-u))
    y=width*v*span*(.56+.72*u)*(1+.038*np.sin(11*u+phase+v))
    y+=.043*np.sin(phase)*u*u
    x=.031+.97*u+(.013*np.cos(24*y+phase)+.006*np.sin(47*y-phase))*u**3
    z=(.122*np.sin(pi*u)+cup*u*u+.134*(v*span)**2*(.35+.73*u)
       +.104*cos(phase)*y*u+.018*np.sin(16*y+phase+4*u)*u
       +.023*np.cos(8*u+3*v+phase)*u+.015*np.sin(20*u+phase)*v**4*u)
    return length*np.stack((x,y,z),-1),np.stack((u,.5+.5*v),-1)

def bloom(j,base,offset,r,normal,rot,cup=.12,hero=False):
    global flying, local_leaf, leaf_c, leaf_R, leaf_j
    c=base+lift(*offset)
    U,V,n=basis(normal).T
    b=Bag(); pollen=Bag()
    stem=cubic(base,base*.7+c*.3+Z*.0015,c-.0047*n,c,np.linspace(0,1,14))
    b.tube(stem,np.linspace(.00084,.00053,len(stem)),8)
    bean(b,c-.0014*n,(.00216,.00221,.00228),basis(n))
    for k in range(5):
        a=radians(rot+k*72)+rng.uniform(-.09,.09)
        d=U*cos(a)+V*sin(a); v=V*cos(a)-U*sin(a)
        ax=np.stack((d,v,n),1)
        free=hero and k==0
        p,uv=blade(.001*r*(1.232 if free else rng.uniform(.91,1.07)),rng.uniform(.378,.46),
                   cup+rng.uniform(-.078,.077),rng.uniform(0,tau),free)
        center=c+n*(.00024*(k%2))
        if free:
            local_leaf=p-.00056*r*X
            leaf_c=center+ax@(.00056*r*X)
            leaf_R=ax
            leaf_j=j
            flying=gridmesh(local_leaf,PETAL,uv,name='离枝 · 此瓣从萼上到绢面')
        else:
            attach(gridmesh(p@ax.T+center,PETAL,uv,name='梅瓣'),j)
        d=U*cos(a+.53)+V*sin(a+.53)
        b.tube([c-n*.0024,c+.0017*d-n*.0016,c+.0034*d-.00036*n],[.00053,.0009,.00018],7)
    for k in range(17):
        a=k*2.399+rng.uniform(-.19,.19)
        d=U*cos(a)+V*sin(a)
        tip=c+(n*rng.uniform(.32,.57)+d*rng.uniform(.167,.438))*(r*.001)
        foot=c+d*.0009
        path=cubic(foot,foot+n*.0025,tip-.0018*n-.00082*d,tip,np.linspace(0,1,8))
        b.tube(path,np.linspace(.000207,.00014,8),5)
        bean(pollen,tip,(.00053,.00052,.00089),basis(np.cross(n,d)),8,6)
    attach(b.done(CALYX,True,'萼 · 花丝'),j)
    attach(pollen.done(ANTHER,True,'花药'),j)
def bud(j,p,ofs,size):
    d=lift(*ofs)
    c=p+d
    n=unit(d);ax=basis(n)
    b=Bag()
    b.tube([p,p+.53*d+.0008*Z,c],np.array([.00094,.00069,.00055]),7)
    w=.001*size
    bean(b,c-n*.33*w,(.89*w,.91*w,.81*w),ax)
    attach(b.done(CALYX,True,'蒂'),j)
    b=Bag()
    bean(b,c+n*.23*w,(w,.977*w,1.18*w),ax,17,10)
    attach(b.done(PETAL,True,'初蕾'),j)

bloom(NEAR,spur[2],(1.39,1.25,-.26),16.9,(-.095,.069,1),-40,.114,True)
bloom(NEAR,spur[1],(-.93,.96,.13),13.3,(.33,.03,1),23,.23)
bloom(NEAR,near[5],(-.52,-1.26,.37),11.5,(.056,-.86,.41),-1,.41)
bloom(NEAR,near[2],(-.61,-.93,.31),13.6,(-.18,-.3,.97),61,.17)
bloom(NEAR,near[8],(.24,.99,-.24),10.8,(.13,.52,.62),-17,.46)
bloom(ROOT,bole[12],(-1.16,1.36,.42),12.8,(-.37,.15,1),16,.13)
bloom(ROOT,up[1],(1.31,-.04,-.21),14.5,(.14,.03,1),34,.16)
bloom(ROOT,bole[14],(-.68,1.11,.33),11.8,(.054,.52,.63),46,.42)
bloom(ROOT,bole[15],(.25,-1.02,.21),10.6,(.05,-.72,.42),72,.3)
bloom(LOW,low[2],(1.26,-.35,.15),14.1,(.05,-.04,1),-44,.23)
bloom(LOW,low[3],(-1.26,-.47,-.31),10.5,(-.37,.62,.39),72,.43)
bloom(FAR,far[2],(-1.23,-.47,.2),13.8,(.24,.03,1),2,.31)
bloom(FAR,far[3],(1.01,-.39,.15),15.,(-.32,-.29,.94),-25,.24)
bloom(FAR,far[4],(-.74,.19,-.63),11.4,(.22,.32,.67),8,.5)
for j,p,d,r in [
    (ROOT,up[2],(-.39,.4,.12),3.4),(ROOT,bole[16],(.55,.48,-.18),4.1),
    (ROOT,bole[17],(.47,-.09,.22),2.95),(ROOT,bole[10],(-.46,.67,.04),3.4),
    (LOW,low[1],(-.37,-.66,.12),3.46),(LOW,low[4],(.42,.17,-.11),3.22),
    (NEAR,near[3],(.27,.66,-.04),4.2),(NEAR,spur[3],(-.14,.62,-.06),3.34),
    (NEAR,near[7],(.63,-.45,-.07),3.4),(NEAR,near[9],(-.07,.53,.15),3.3),
    (NEAR,near[10],(.36,-.31,-.17),2.79),(FAR,far[3],(-.6,.34,-.12),4.9)]:
    bud(j,p,d,r)

# No moon-colour or design is baked into the cloth. Two slightly wandering
# sets of threads, occasional slubs, and a broad shallow set from rolling.
SX,SY=.322,.174
ORIGIN=A((-.009,.002))
ANGLE=radians(-3.8)
def paper(x,y):
    return ORIGIN+turn(ANGLE)@A((x,y))
def height(x,y):
    # x,y are local to the cloth. Pressure diminishes the waves under the stones.
    force=1.
    for px,py,rx,ry in [(-.238,-.143,.072,.023),(.282,.061,.023,.071)]:
        force=force*ss(1.,1.77,np.maximum(abs(x-px)/rx,abs(y-py)/ry))
    edge=np.minimum(abs(y)/SY,1.)**13+.61*np.minimum(abs(x)/SX,1.)**22
    wav=(.5+.5*np.cos(58*x+6*y+1.1*np.sin(17*y-6*x)))**2
    return .00032+force*(.00009+.00133*wav*(.64+.31*np.cos(17*y+8*x))+
            .00019*(1+np.sin(125*x+19*y))+.0034*edge*(.51+.49*np.sin(64*x+38*y+.7))
            +.00053*(1+np.cos(32*x-9*y+np.sin(7*x+5*y)))*(.5+.5*np.sin(11*y-24*x)))
def top(xy):
    return height(*(turn(-ANGLE)@(A(xy)-ORIGIN)))

def satin():
    m=M('素绢 · 经与纬')
    x,y,_=m.xyz()
    a=m.noise(13,(.29,3,1),4)
    b=m.noise(16,(3,.35,1),4)
    m1=m.mt('SINE',m.mul(m.add(x,m.mul(b,.00043)),24500.))
    m2=m.mt('SINE',m.mul(m.add(y,m.mul(a,.00041)),21000.))
    weave=m.mt('MAXIMUM',m1,m2)
    sl=m.add(m.step(m.noise(330,(.018,1,1),3),.54,.76),m.step(m.noise(417,(1,.023,1),3),.57,.79))
    sl=m.add(sl,m.mul(.56,m.add(m.noise(850,(.04,1,1),2),m.noise(710,(1,.038,1),2))))
    cloud=m.noise(8,d=6)
    nap=m.add(m.noise(195,(.18,1,1),4),m.noise(237,(1,.25,1),3))
    c=m.ramp(m.add(m.add(m.mul(cloud,.74),m.mul(sl,.054)),m.mul(nap,.096)),
             (.25,(.41,.328,.215)),(.49,(.576,.465,.324)),(.71,(.755,.645,.476)))
    c=m.mix(m.mul(m.step(weave,.16,1.,1.,0.),.106),c,(.282,.245,.201))
    bump=m.bump(m.add(m.mul(weave,.42),m.mul(sl,.73)),.38,.000117)
    return m.out(m.bsdf(c,.62,bump,.21,**{'Sheen Weight':.115,'Sheen Roughness':.55}))
SILK=satin()
xx,yy=np.meshgrid(np.linspace(-SX,SX,301),np.linspace(-SY,SY,175),indexing='ij')
xx+=.00063*fb(yy*27,17,5)*(xx/SX)**7
yy+=.00051*fb(xx*28,18,5)*(yy/SY)**7
ZZ=height(xx,yy)
cloth=gridmesh(np.stack((xx,yy,ZZ),-1),SILK,name='绢 · 无画')
cloth.rotation_euler.z=ANGLE
cloth.location=(*ORIGIN,0)
thick=cloth.modifiers.new('薄边','SOLIDIFY')
thick.thickness=.00029
# Threads returning at the selvedges.
b=Bag()
for k in (0,-1):
    for i in range(3):
        p=np.stack((xx[:,k],yy[:,k],ZZ[:,k]),-1)
        p[:,1]+=(1 if k==0 else -1)*(.00019*i)
        b.tube(p,.000108,6)
o=b.done(SILK,True,'绢边')
o.rotation_euler.z=ANGLE
o.location=(*ORIGIN,0)

# Worn desk, closed mortised border around four separate wide boards.
def lumber(name,axis,k,offset):
    m=M(name)
    scale=np.ones(3);scale[axis]=.12
    g=m.noise(30.,scale,7,dist=1.26,loc=(offset,3.51,1.32))
    scale[axis]=.049
    pore=m.noise(362,scale,4,dist=.53,loc=(offset,0,0))
    broad=m.noise(8,(.73,1,2),5,dist=.56,loc=(offset,0,0))
    t=m.add(m.mul(g,.56),m.add(m.mul(pore,.23),m.mul(broad,.21)))
    col=m.ramp(t,(.326,(.006,.005,.005)),(.465,(.033*k,.026*k,.023*k)),
               (.583,(.085*k,.063*k,.049*k)),(.708,(.167*k,.119*k,.091*k)))
    pock=m.step(pore,.593,.697)
    col=m.mix(m.mul(pock,.52),col,(.009,.008,.008))
    rub=m.noise(19,(.83,1,1),5,dist=.78,loc=(1.,offset,0))
    col=m.mix(m.mul(m.step(m.add(rub,m.mul(g,.3)),.71,.835),.19),col,(.151,.118,.087))
    r=m.sub(.653,m.mul(m.step(rub,.32,.74),.133))
    return m.out(m.bsdf(col,r,m.bump(m.sub(m.add(g,pore),m.mul(.92,pock)),.36,.00052),.29))
PLANK=[lumber('乌木 · %d'%i,0,k,i*2.17) for i,k in enumerate((.86,1.12,1.,.95,1.22))]
POST=lumber('窗木 · 直纹',2,.64,3.8)
BEAM=lumber('窗木 · 横纹',0,.78,1.82)
FRONT,BACK=-.30,.313
for i,(a,b) in enumerate(zip([-.257,-.123,.037,.183],[-.123,.037,.183,.277])):
    block('案板',PLANK[i],(0,(a+b)/2,-.016-(i%2)*.000095),(1.32,b-a-.00044,.032),.00048)
for a,b in [(FRONT,-.257),(.277,BACK)]:
    block('攒边',PLANK[4],(0,(a+b)/2,-.018),(1.322,b-a-.00049,.036),.0024)
block('案沿下肩',PLANK[0],(0,FRONT+.029,-.052),(1.274,.033,.044),.0015)
block('冰盘沿',PLANK[3],(0,FRONT+.009,-.032),(1.306,.016,.007),.0022)
block('背板',PLANK[2],(0,.002,-.038),(1.302,.521,.017),.001)
for sg in (-1,1):
    block('抹头',PLANK[2],(sg*.685,.0065,-.018),(.05,.613,.036),.0024)
    for y in (-.241,.262):
        block('方足',POST,(sg*.613,y,-.385),(.055,.059,.704),.002)
block('地',PLANK[0],(0,-.8,-.767),(4,3,.06),.003)

def stone(name,v):
    m=M(name)
    feld=m.noise(168,d=6,dist=.13)
    grain=m.noise(736,d=4)
    seam=m.noise(37,(.7,1.3,2.6),6,dist=.82,loc=(v,1.4,0))
    t=m.add(m.mul(feld,.6),m.mul(seam,.4))
    c=m.ramp(t,(.28,(.015,.022,.021)),(.54,(.065,.083,.081)),(.72,(.175,.19,.179)))
    vein=m.noise(21,(1.96,.58,1.),6,dist=.92,loc=(13.+v,1.2,-1.5))
    c=m.mix(m.mul(m.step(m.mt('ABSOLUTE',m.sub(vein,.504)),.027,.004),.46),c,(.245,.238,.207))
    # Grip polish along the shoulders, granular stone in the hollows.
    x,y,z=m.xyz()
    edge=m.step(m.add(m.mt('ABSOLUTE',y),m.mul(feld,.0025)),.0112,.0157)
    ends=m.step(m.mt('ABSOLUTE',x),.042,.06)
    grip=m.mt('MAXIMUM',edge,ends)
    c=m.mix(m.mul(grip,.25+v*.16),c,(.224,.24,.208))
    c=m.mix(.13*v,c,(.113,.154,.145))
    rough=m.sub(m.add(.408,m.mul(grain,.24)),m.mul(grip,.224))
    return m.out(m.bsdf(c,rough,m.bump(m.add(feld,grain),.31,.000267),.31))

def weight(k,x,y,angle):
    # Individually ground bars. The flat sole meets the pressed-down silk.
    # Rings wander independently along the shoulders. Two losses on the
    # arris, a shallow crown and asymmetric rounding at the ends.
    l,w=(.0623,.0154) if k==0 else (.0569,.0145)
    r=.00415+.00118*k
    line=[]
    for j in range(4):
        def corner(i):
            return (l-r)*np.sign(cos(i*pi/2+pi/4)),(w-r)*np.sign(sin(i*pi/2+pi/4))
        c=A(corner(j))
        for a in np.linspace(j*pi/2,(j+1)*pi/2,12,endpoint=False):
            line.append(c+r*A((cos(a),sin(a))))
        n=A((cos((j+1)*pi/2),sin((j+1)*pi/2)))
        for t in np.linspace(0,1,69 if j%2==0 else 16,endpoint=False):
            line.append(c*(1-t)+t*A(corner(j+1))+r*n)
    line=A(line)
    a,b=line.T
    chipping=(np.exp(-((a-(-.032+.058*k))/.0033)**2-((b+.014)/.004)**2)
              +.71*np.exp(-((a-(.043-.068*k))/.005)**2-((b-.013)/.006)**2))
    wear=fb(a*72+1.3*b,65+k,5)
    sec=[]
    for d,z in [(1.93,0),(.97,.16),(.23,.87),(0,1.88),(.05,5.4),(.26,10.1),
                (.68,13.3),(1.39,15.1),(2.86,16.27),(5.1,16.94),(9.2,17.32),(12.7,17.5)]:
        f=e(.4,16,z)
        loss=(d+f*(.29*wear+.92*chipping))*.001
        xx=a*(1-loss/l)+f*(.00036*np.sin(180*b+63*a+1.7*k))
        yy=b*(1-loss/w)+f*.00039*wear
        zz=.001*(z*(1-.077*k)+f*(.43*wear-.87*chipping-.79*(a/l)**4))
        sec.append(np.column_stack((xx,yy,zz)))
    grid=np.stack(sec,1)
    # The last two rings converge into the slightly crowned central ridge.
    cap=grid[:,-1].copy()
    cap[:,1]=0.
    cap[:,2]=.01776*(1-.077*k)-.0012*(cap[:,0]/l)**4
    base=grid[:,0].copy()
    base[:,:2]=0.
    bag=Bag()
    bag.grid(np.concatenate((base[:,None],grid,cap[:,None]),1),True)
    o=bag.done(stone('磨旧镇石',k),True,'镇石 · 平底')
    o.location=(*paper(x,y),.00032)
    o.rotation_euler.z=ANGLE+angle
for k,(px,py,a) in enumerate([(-.238,-.143,.058),(.282,.061,1.534)]):
    weight(k,px,py,a)



# 三峰小笔山. The first saddle takes the shaft, the dark cap at the other
# end touches the wood. Profiles below are in the brush's own coordinates.
def brush():
    col=M('龙泉 · 灰青釉')
    p=col.noise(136,d=5,dist=.24)
    c=col.ramp(p,(.26,(.042,.081,.082)),(.49,(.134,.216,.207)),(.72,(.27,.363,.33)))
    cel=col.out(col.bsdf(c,.34,col.bump(p,.21,.00024),.26,
                    **{'Coat Weight':.22,'Coat Roughness':.23}))
    def crest(t):
        return (.0096+.0147*np.exp(-((t+.0155)/.0068)**2)
                +.0217*np.exp(-((t-.0135)/.0065)**2)
                +.0135*np.exp(-((t-.0345)/.0056)**2)+.0012*np.sin(159*t-.36))
    # The inner valley is located on the centre line of the shaft.
    # Rounded wheel-foot and a continuous top. Pair the two sides of the
    # ridge by evaluating the same cross section on an elliptical footprint.
    th=np.linspace(0,tau,120,endpoint=False)[:,None]
    q=np.linspace(-pi/2,pi/2,55)[None,:]
    v=.010+.0363*np.sin(q)
    rr=np.cos(q)
    h=crest(v)*rr**.49
    side=np.sign(np.cos(th))*np.abs(np.cos(th))**.62
    up=.5+.5*np.sign(np.sin(th))*np.abs(np.sin(th))**.61
    xx=.0101*rr*side*(1-.27*up+.08*np.sin(470*v+up*1.8))
    yy=v+rr*.00154*up*np.sin(200*v)
    zz=h*up*(1+.08*np.sin(570*v+up*1.6)*side)
    mountain=np.stack((xx,yy,zz),-1)
    b=Bag()
    b.grid(mountain[::-1],True)
    support=b.done(cel,True,'笔山 · 三峰')
    restpos=A((.107,-.234,0.))
    az=radians(-8.1)
    support.rotation_euler.z=az
    support.location=restpos
    bamboo=wood('旧斑竹',(.053,.038,.023),(.231,.18,.103),2,99.,.49,.23)
    horn=wood('乌角',(.008,.008,.008),(.048,.035,.027),2,168.,.38,.13)
    thread=plain('缠丝',(.104,.068,.031),(.34,.282,.166),580,.51,.11,.00018)
    m=M('干毫 · 秃锋')
    z=m.xyz()[2]
    g=m.noise(3100,(1,1,.019),3)
    ends=m.add(z,m.mul(m.sub(g,.5),.0115))
    c=m.ramp(m.step(ends,.0005,.034),(.025,(.007,.009,.011)),(.19,(.034,.032,.031)),
             (.46,(.198,.165,.117)),(.74,(.515,.438,.324)),(.96,(.364,.27,.166)))
    hair=m.out(m.bsdf(c,.71,m.bump(g,.42,.00022),.23,**{'Sheen Weight':.18}))
    # Intersect the lower semicircle of the handle with the saddle surface.
    radius=.00525
    xd,yd,zd=mountain.reshape(-1,3).T
    valid=abs(yd)<radius
    tilt=-.042
    for it in range(4):
        at_rest=np.max(zd[valid]+np.sqrt(radius*radius-yd[valid]**2)-xd[valid]*tilt)
        tilt=(.0059-at_rest)/.180
    axis=unit(A((cos(az),sin(az),tilt)))
    origin=restpos+Z*at_rest-axis*.066
    parent=node('卧笔',origin)
    parent.rotation_mode='QUATERNION'
    parent.rotation_quaternion=Vector(axis).to_track_quat('Z','Y')
    def lathe(name,mat,profile,n=56):
        b=Bag();b.lathe(.001*A(profile),(0,0,0),n)
        o=b.done(mat,True,name)
        o.parent=parent
    lathe('节竹',bamboo,[(0,34),(5.,34),(5.31,43),(5.25,66),(5.11,110),
          (5.04,142),(5.34,181),(5.53,185),(5.24,187),(5.19,238),(0,239)])
    lathe('笔斗',horn,[(0,31.3),(5.36,31.3),(5.97,32.2),(6.12,34),(5.86,39.3),(5.33,42),(0,42)])
    lathe('笔尾',horn,[(5.19,230),(5.57,231),(5.88,244),(5.86,246),(5.25,247.6),(0,248.5)])
    for zi,r in [(34.,6.09),(38.,5.94),(42.1,5.3),(43.,5.3),(228.,5.26),(230.,5.41),(241.,5.86)]:
        lathe('缠线',thread,[(r-.21,zi-.32),(r+.109,zi-.21),(r+.125,zi+.18),(r-.21,zi+.28)],36)
    a=np.linspace(0,tau,99,endpoint=False)[:,None];t=np.linspace(0,1,54)[None,:]
    def brush_hair(a,t):
        w=.0052*np.interp(t,[0,.04,.21,.45,.7,.86,1],[.011,.066,.243,.602,.97,1.,.93])
        w=w*(1+.051*np.cos(13*a+1.6*t)+.036*np.sin(a*29-2*t)+.024*np.cos(53*a+t))
        return np.stack((.0028*(1-t)**2.5+w*np.cos(a),w*np.sin(a)-.0015*(1-t)**2,t*.033+0*a),-1)
    b=Bag();b.grid(brush_hair(a,t),True)
    for i in range(74):
        angle=rng.uniform(0,tau)
        ts=np.linspace(rng.uniform(.025,.38),.99,24)
        path=brush_hair(angle,ts)
        path+=dot((1-ts)**1.9)*A((cos(angle),sin(angle),0))*rng.uniform(.00012,.002)
        b.tube(path,np.linspace(.000019,.000082,len(ts)),5)
    b.done(hair,True,'干笔 · 散毫').parent=parent
    cord=plain('旧笔绦',(.021,.017,.012),(.099,.062,.045),470,.81,.15,.00012)
    end=origin+.248*axis
    u=np.linspace(0,1,45)
    course=turn(az)@A([.023*np.sin(pi*u),.0047*np.sin(2*pi*u)+.0036*np.sin(pi*u)])
    strand=np.column_stack((course.T,.00047+(.5+.5*np.cos(2*pi*u))**4*(end[2]-.00047)))
    strand[:,:2]+=end[:2]
    b=Bag();b.tube(strand,.00048,7);b.done(cord,True,'笔尾绦环')
brush()

# Lower part of a lattice window. Open in the middle, without glazing.
SILL=.054
block('窗下',POST,(0,.396,-.351),(3,.132,.77),.006)
block('窗槛',BEAM,(0,.388,.026),(2.86,.152,.056),.004)
for sg,inner,outer in [(-1,-.544,-1.02),(1,.188,1.03)]:
    for x in (inner,outer):
        block('扇梃',POST,(x,.373,.686),(.032,.04,1.264),.002)
    dx=abs(outer-inner)-.032
    cx=(inner+outer)*.5
    block('下抹头',BEAM,(cx,.373,.073),(dx,.037,.038),.002)
    n=round(dx/.047)
    for i in range(1,n):
        x=cx+dx*(i/n-.5)+rng.uniform(-.0006,.0006)
        block('棂 · 直',POST,(x,.373,.687),(.0089,.014,1.196),.00078)
    for z in (.137,.193,.41,.469,.77,1.03,1.13):
        block('棂 · 横',BEAM,(cx,.373,z),(dx,.0145,.0084),.00078)
    block('下槛压线',BEAM,(cx,.352,.087),(dx,.009,.007),.0021)
    block('扇脚',BEAM,(cx,.355,.062),(dx,.008,.009),.0017)
block('窗楣',BEAM,(0,.373,1.35),(2.3,.148,.11),.005)
block('里沿',BEAM,(0,.32,.016),(2.3,.031,.027),.004)
SNOW=plain('积雪',(.54,.645,.738),(.91,.944,.995),170,.87,.46,.0014)
a,t=np.meshgrid(np.linspace(-1.1,1.1,499),np.linspace(0,1,41),indexing='ij')
l=.396+.006*fb(a*15,52,5)-.031*ss(.015,.1,np.minimum(.188-a,a+.544))
b=.463+.003*fb(a*13,53,5)
y=l+(b-l)*t
z=SILL-.0003+(.016+.0073*fb(a*12,56,5)+.003*fb(a*49+y*24,124,4)
       +.0023*fb(y*83-a*73,92,5)+.0017*fb(a*245+y*187,155,3))*np.sin(t*pi)**.41
gridmesh(np.stack((a,y,z),-1),SNOW,name='槛外残雪')
block('庭前雪',SNOW,(0,1.85,-.765),(5.,3.,.095),.02)
# Wind-scoured breaks along the inner lip. The small accumulations lie
# on the sill itself, with a few grains trapped against each frame.
def snowbank():
    sr=np.random.default_rng(493)
    b=Bag()
    for _ in range(174):
        x=sr.uniform(-.86,.86)
        inward=-.03*ss(.015,.1,min(.188-x,x+.544))
        y=.397+inward+sr.normal(0,.007)
        size=.00105+sr.random()**3*.0062
        bean(b,(x,y,SILL-.00048),(size*1.68,size*1.12,size*.79),None,9,6)
    for _ in range(110):
        x=sr.uniform(-.56,.44)
        y=.335+sr.random()*.024
        r=.00041+.00186*sr.random()**3
        bean(b,(x,y,SILL-.00014),(1.3*r,r,.65*r),None,7,5)
    b.done(SNOW,True,'槛上 · 碎雪')
snowbank()
garden=plain('庭石',(.027,.036,.046),(.089,.104,.107),15,.86,.43,.002)
block('庭墙',garden,(0,1.89,-.14),(4,.18,1.39),.017)
def garden_bed():
    stones=Bag(); caps=Bag(); stems=Bag()
    r=np.random.default_rng(180)
    for i in range(30):
        x,y=r.uniform(-1.34,1.34),r.uniform(.84,1.69)
        a=r.uniform(.058,.212)
        b=a*r.uniform(.57,1.37)
        h=r.uniform(.092,.285)
        c=A((x,y,-.739))
        bean(stones,c,(a,b,h),None,17,11)
        bean(caps,c+.26*h*Z,(a*.87,b*.89,h*.86),None,17,11)
    for x0,y0 in [(-.73,1.24),(-.49,1.47),(.15,1.37),(.77,1.05)]:
        for i in range(15):
            p=A((x0+r.normal(0,.068),y0+r.normal(0,.065),-.728))
            u=np.linspace(0,1,14)
            d=A((r.normal(0,.114),r.normal(0,.096),r.uniform(.12,.42)))
            q=p+dot(u)*d+dot(u*u)*(r.normal(0,.103)*X-.075*Z)
            stems.tube(q,np.linspace(.004,.00031,len(u)),6)
            for j in (6,10):
                v=r.uniform(-.063,.063)*X+.049*Z
                stems.tube([q[j],q[j]+v,q[j]+v*.97+Z*.035],[.002,.001,.0004],6)
    stones.done(garden,True,'院石')
    caps.done(SNOW,True,'石上雪')
    stems.done(BARK,True,'雪庭枯草')
garden_bed()
# The branch is borne by an old plum rooted outside the left jamb.
tree=Bag()
tree.tube([(-1.39,1.03,-.83),(-1.34,1.,-.27),(-1.27,.9,.29),
           (-1.32,.75,.635),(-1.21,.641,.85),ROOT.p],
          [.182,.122,.086,.079,.058,.04],21)
tree.done(BARK,True,'窗外老梅')

# Flurries travel from the garden through the middle opening. Each flake
# is a linked, ragged aggregate of ice crystals. All are outside the opening
# at the beginning. They fall continuously, with true shutter integration.
def flurry():
    r=np.random.default_rng(3745)
    m=M('飘雪 · 冰晶')
    c=(.771,.884,1.)
    ice=m.mixsh(.43,m.bsdf(c,.85,spec=.18),m.n('BsdfTranslucent',{'Color':c}).outputs[0])
    glint=m.n('Emission',{0:c,1:.41}).outputs[0]
    snow=m.n('AddShader',{0:ice,1:glint}).outputs[0]
    mat=m.out(m.mixsh(m.n('LightPath').outputs['Is Shadow Ray'],snow,
              m.n('BsdfTransparent',{'Color':(.919,.93,.94)}).outputs[0]))
    mat.cycles.emission_sampling='NONE'
    shapes=[]
    for i in range(4):
        b=Bag()
        bean(b,(0,0,0),(.71,.69,.44),None,9,7)
        for j in range(8):
            a=j*2.4
            bean(b,(.52*cos(a),.57*sin(a),r.uniform(-.30,.31)),r.uniform(.27,.54)*A((1,.86,.69)),None,7,5)
        o=b.done(mat,True,'雪粒 · 样')
        shapes.append(o.data)
        o.hide_render=True
    # Crossings at the sill plane, followed by fall speed and wind drift.
    flight=[(46,-.291,.432,.378,.361,.158,.0021),
            (49,-.431,.352,.326,.42,.123,.00282),
            (53,.073,.362,.388,.337,.142,.00219),
            (57,-.147,.289,.242,.292,.165,.00152),
            (61,-.354,.261,.224,.291,.11,.0029),
            (64,-.108,.332,.327,.405,.114,.00145),
            (71,-.272,.196,.287,.405,.12,.00178),
            (73,.128,.271,.202,.228,.145,.00295),
            (76,-.447,.258,.281,.346,.197,.00149),
            (78,-.282,.273,.243,.408,.112,.00236),
            (83,-.094,.198,.211,.26,.101,.00211),
            (87,-.418,.188,.22,.181,.088,.00224),
            (88,.044,.245,.341,.383,.128,.00178),
            (92,-.151,.116,.236,.291,.157,.0014)]
    for i,(f0,x,z,speed,blow,drift,rad) in enumerate(flight):
        o=link(bpy.data.objects.new('片雪',shapes[i%4]))
        o.scale=(rad,)*3
        phase=r.uniform(0,tau)
        hit=None
        for f in range(-2,N+3):
            t=(max(f,36)-f0)/FPS
            px=x+drift*t+.021*(sin(5*t+phase)-sin(phase))
            py=.37-blow*t+.017*(cos(4.7*t+phase)-cos(phase))
            pz=z-speed*t+.014*(sin(5.1*t-phase)+sin(phase))
            u,v=turn(-ANGLE)@(A((px,py))-ORIGIN)
            base=height(u,v) if abs(u)<SX and abs(v)<SY else 0.
            if hit is None and pz<base+.6*rad:
                hit=(px,py,base+.6*rad,t)
            if hit is not None:
                px,py,pz,t=hit
            o.location=(px,py,pz)
            o.rotation_euler=(phase+5*t,.68*sin(6*t+phase),2.43*t)
            o.keyframe_insert('location',frame=f)
            o.keyframe_insert('rotation_euler',frame=f)
flurry()

# A single petal. Until release it shares precisely the parent transform.
# During flight the lateral drift is specified in the two directions in
# the desk plane. Height fixes the lead of the shadow. There is no second
# mesh, visibility switch, light animation or compositing of silhouettes.
RELEASE,LAND=49.,83.
def anchor(f):
    rot,delta=leaf_j.pose(f/FPS)
    return rot@leaf_c+delta,rot@leaf_R
origin,start_rot=anchor(RELEASE)
v0=(origin-anchor(RELEASE-.02)[0])/.02
land_xy=A((.169,-.092))
start_e=A(Matrix(start_rot).to_euler('XYZ'))
def free_pose(f):
    if f<=RELEASE:return anchor(f)
    life=LAND-RELEASE
    u=min(1.,(f-RELEASE)/life)
    s=e(0.,1.,u+.087*sin(pi*u)**2)
    a=tau*u
    w=sin(pi*u)
    h=e(.0,.34,u)
    settle=max(f-LAND,0.)
    bounce=sin(settle*.85)*exp(-.58*settle)
    # First the claw peels away. Then the petal turns almost edge-on,
    # rocks twice, and the downwind lip comes to rest on the threads.
    angle=start_e*(1-s)+A((-.081,.131,.46))*s
    angle+=A((.641*sin(2.18*a-.74)+.187*sin(4.1*a),
              .54*sin(1.63*a+.25)-.165*sin(3.49*a),-2.23*sin(.87*a-.39)+.32*sin(2.4*a)))*w*h
    angle+=A((.185,-.089,.11))*bounce
    rot=A(Euler(angle,'XYZ').to_matrix())
    xy=origin[:2]*(1-s)+land_xy*s
    xy+=v0[:2]*(life*u*(1-u)**2)
    xy+=A((.035*sin(1.7*a-.72),.024*sin(1.75*a-.04)))*w*h
    xy[1]-=.021*e(0,.2,u)*(1-e(.2,.45,u))
    xy+=A((.0027,-.0015))*e(0,4,settle)
    # The contact constraint uses all the vertices of the curved petal
    # against the same continuous surface as the actual silk.
    shape=local_leaf.reshape(-1,3)@rot.T
    rel=(shape[:,:2]+xy-ORIGIN)@turn(ANGLE)
    foot=(float(np.max(height(*rel.T)-shape[:,2]))+.000019)*e(.32,.77,u)
    z=origin[2]*(1-s)+foot*s+v0[2]*(life*u*(1-u)**2)
    z+=.012*w*h*sin(2.26*a+.16)+.0011*max(0.,bounce)
    return A((*xy,max(z,foot))),rot
flying.rotation_mode='QUATERNION'
prev=None
for f in range(-2,N+3):
    p,rot=free_pose(f)
    q=Matrix(rot).to_quaternion()
    if prev:q.make_compatible(prev)
    prev=q
    flying.location=p
    flying.rotation_quaternion=q
    flying.keyframe_insert('location',frame=f)
    flying.keyframe_insert('rotation_quaternion',frame=f)

world((.042,.064,.109),(.128,.186,.27),.148)
light('SUN',MOON,(0,0,0),3.85,(.71,.788,.99),.00149,'月 · 树在窗外')
light('AREA',(-.21,.54,.42),(.05,0,0),1.46,(.341,.566,1.),.62,'雪光')
light('AREA',(.56,-.42,.53),(.26,.38,.12),1.31,(.375,.634,1.),.64,'室内 · 漫反射')
light('AREA',(-.34,-.46,-.066),(-.15,-.29,-.036),.67,(.42,.61,.86),.47,'地上余光')
light('AREA',(.17,.223,.195),(.17,.403,.195),.86,(.46,.63,.98),.36,'绢上返照')
def cam(t):
    q=t/(99/FPS)
    a=radians(6.+38.*(.61*q+.39*e(.17,1.064,q)))
    az=radians(1.6-10.6*q)
    d=.491+.024*q+1.052*e(.37,1.07,q)
    ctr=A((.011-.012*q,-.009+.06*e(.35,1.05,q),0.))
    eye=ctr+d*A((sin(a)*sin(az),-sin(a)*cos(az),cos(a)))
    return (*eye,*ctr,44.5-1.5*q,d-.036*q,8.6-.83*q)
K=[(f/24,*cam(f/24)) for f in range(-4,105,2)]
camera(K,N,sm=.115,shutter=.365)
# Shared between the last pull across the drafts and the edge of the plum study.
# The selvage stands up along an old diagonal crease. Its flat part is weighted.
def last_leaf():
    u,v=np.meshgrid(np.linspace(0,1,148),np.linspace(0,1,95),indexing='ij')
    x=.247+u*.285+.023*(v-.5)+.00055*fb(v*23,891)
    y=-.247+.263*v+.018*u+.00035*fb(u*23,11)
    fold=np.clip(1.-u*1.88-.57*(1.-v),0,1)
    z=.0075+.096*fold**2+.00082*np.sin(48*x+23*y)+.00048*np.sin(81*x+4*y)
    m=M('稿角 · 素绫夹边')
    U,V,_=m.xyz('UV')
    h=m.noise(17,(2,1,1),5,'UV')
    w=m.noise(239,(1,.025,1),2,'UV')
    b=m.noise(297,(.032,1,1),2,'UV')
    def t(p,q):return m.mt('SINE',m.add(m.mul(p,q),m.mul(h,2.6)))
    fibre=m.add(m.mul(m.mt('MAXIMUM',t(U,6148),t(V,5321)),.36),m.mul(.82,m.add(w,b)))
    pearl=m.add(m.mul(h,.63),m.mul(.23,fibre))
    c=m.ramp(pearl,(.29,(.239,.227,.186)),(.56,(.415,.396,.325)),(.84,(.617,.594,.532)))
    # The two hairlines are pigment on the silk, not screen graphics.
    for pos,width in ((.087,.0031),(.099,.0013)):
        c=m.mix(m.step(m.mt('ABSOLUTE',m.sub(U,pos)),width*.45,width*1.4,.74,0),c,(.11,.069,.037))
    pigment=m.img('hua/di.png',m.n('CombineXYZ',{0:m.mul(U,.35),1:m.add(.49,m.mul(V,.42))}).outputs[0],ext='EXTEND').outputs[0]
    fade=m.step(m.add(U,m.mul(m.sub(h,.5),.75)),.15,.56)
    c=m.mix(fade,c,pigment)
    norm=m.bump(fibre,.26,.000091)
    diff=m.bsdf(c,.64,norm,.15,**{'Sheen Weight':.12})
    # Approximate broad skylight in the tightly folded corner, shared by both sets.
    ambient=m.n('Emission',{0:m.mix(1.,c,(.34,.425,.575),'MULTIPLY'),1:1.}).outputs[0]
    mat=m.out(m.mixsh(m.step(U,.12,.51,.92,.18),diff,ambient))
    mat.cycles.emission_sampling='NONE'
    P=np.stack([x,y,z],-1)
    o=gridmesh(P,mat,np.stack([u,v],-1),name='废稿 · 翘角')
    b=Bag()
    for i in range(4):
        q=P[0].copy();q[:,0]-=.000105*i
        b.tube(q,.000105,5)
    r=b.done(mat,True,'散丝')
    for a in (o,r):a.visible_shadow=False
    return o,r

# marks in frames: centre xyz, rail distance, downward pitch, lens, focus, stop
# The last five marks are also baked on the reverse hand-off in c35.
CROSS=[
 (180,.409,-.099,.019,.198,75.8,51,.205,12.),
 (186,.333,-.084,.039,.112,78.7,51,.117,18.),
 (190,.296,-.077,.056,.075,80.4,51,.077,26.),
 (192,.283,-.074,.061,.070,81.1,51,.070,29.),
 (194,.271,-.071,.065,.077,81.7,50,.074,25.),
 (197,.248,-.061,.049,.146,82.3,48,.17,15.),
 (201,.181,-.043,.012,.257,82.2,46,.265,8.2),
 (207,.056,-.017,0.,.442,81.,44.5,.435,8.4),
 (214,.0083,-.009,0.,.496,78.5,44.16,.488,8.41)]
def optical(mark):
    x,y,z,d,pitch,lens,focus,stop=mark
    a=radians(pitch)
    return (x,y-d*cos(a),z+d*sin(a),x,y,z,lens,focus,stop)

# Only the approach is new. The shot keeps its original baked keys from 22.
def approach():
    extra=last_leaf()
    # Match the skylight returned by the neighbouring hanging sheets in c36.
    # Only the curled scrap needs that bounce. Its backing goes out of frame.
    corner_mat=extra[0].data.materials[0]
    sky=next(n for n in corner_mat.node_tree.nodes if n.type=='EMISSION')
    sky.inputs['Strength'].default_value=1.155
    for o in extra:
        o.hide_render=False
        o.keyframe_insert('hide_render',frame=21)
        o.hide_render=True
        o.keyframe_insert('hide_render',frame=22)
    c=S.camera
    d=c.data
    new=soft(np.array([optical(rail(192+f,CROSS)) for f in range(-6,26)]),.051)
    for f in range(-2,22):
        S.frame_set(f)
        a=new[f+6]
        eye=Vector(a[:3]); target=Vector(a[3:6])
        q=(target-eye).to_track_quat('-Z','Y')
        q.make_compatible(c.rotation_quaternion)
        c.rotation_quaternion=q.slerp(c.rotation_quaternion,e(13,22,f))
        w=e(16,22,f)
        c.location=eye.lerp(c.location,w)
        d.lens=a[6]*(1-w)+d.lens*w
        d.dof.focus_distance=a[7]*(1-w)+d.dof.focus_distance*w
        d.dof.aperture_fstop=a[8]*(1-w)+d.dof.aperture_fstop*w
        for ob,key in ((c,'location'),(c,'rotation_quaternion'),(d,'lens'),(d.dof,'focus_distance'),(d.dof,'aperture_fstop')):
            ob.keyframe_insert(key,frame=f)
approach()
def setup(f):
    """All motion is keyed above, including shutter handles. run sets the frame."""

print('SCENE VERTICES',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),flush=True)
run(setup,expo=.12,glare=.11,bounces=3,clamp=4.)

