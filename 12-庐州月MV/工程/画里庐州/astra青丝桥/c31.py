"""落花入杯 | 画里庐州 c31 | 0..177, metres, 24 fps
blender -b -t 3 -P c31.py -- OUTDIR 640 12 0,45,57,63,79,107,138,177 CPU
"""
import os
from math import pi, tau, sin, cos, exp, radians, sqrt
import numpy as np
base = os.path.dirname(os.path.abspath(__file__))
bridge=globals().get('bridge',False)
if not bridge: exec(open(os.path.join(base, 'lib.py'), encoding='utf-8').read())
N = 178
OUT = os.path.abspath(OUT)
FOG = (.053,.078,.112)
FK,FLOW,FH = .2,0.,.5
exec(open(os.path.join(base, 'ye.py'), encoding='utf-8').read())
up = np.array([0.,0.,1.])

# c10's radial Bezier, irregular shoulders and transverse folds. Keep the
# construction here so loading this shot never has to build the whole bank.
def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.e-12)

def polar(a):
    return np.array([cos(a), sin(a), 0.])

def petal(q,angle,profile,width,ruffle,inner,res):
    nu,nv = res
    u,v = np.meshgrid(np.linspace(0,1,nu),np.linspace(-1,1,nv),indexing='ij')
    ph,a,b,c = q.uniform(0,tau,4)
    v0 = q.uniform(-.36,.36)
    lip = (.015*np.sin(9*v+a)+.010*np.sin(19*v+b)+.006*np.sin(34*v+c)
           -.074*np.exp(-((v-v0)/.102)**2) - .034*np.exp(-((v+v0-.27)/.067)**2))
    # Cut the shoulders back, retaining a generous, rounded free edge.
    s = u+(ruffle*lip-.22*v**6-.08*v*v+q.uniform(-.062,.062)*v)*u**3
    p0,p1,p2,p3 = np.array(profile,float)
    p1 += q.uniform(-.036,.036,2)
    p2 += q.uniform(-.079,.079,2)
    p3 += q.uniform(-.058,.058,2)
    P = ((1-s)**3)[...,None]*p0+(3*s*(1-s)**2)[...,None]*p1+(3*s*s*(1-s))[...,None]*p2+(s**3)[...,None]*p3
    D = ((1-s)**2)[...,None]*(p1-p0)+(2*s*(1-s))[...,None]*(p2-p1)+(s**2)[...,None]*(p3-p2)
    X,Z = np.moveaxis(P,-1,0)
    dx,dz = np.moveaxis(unit(D),-1,0)
    wd = width*q.uniform(.91,1.2)*(.089+.947*np.sin(pi*u*.773)**.84)
    wd *= 1+(.075*np.sin(5*s+ph)+.066*v)*s
    y = wd*v + q.uniform(-.11,.11)*s*s
    roll = (q.uniform(-.33,.33)+q.uniform(-.14,.14)*s)*y
    pleat = (.022*np.sin(6.2*v+a+s*2.2)+.018*np.sin(11.8*v+b-s*1.7)
            +(.008+.006*s)*np.sin(19*v+c+2*s)+.0055*s*np.sin(34*v+ph+3*s))
    turn = wd*(q.uniform(.22,.45)*v**2 - .105*v**4) + roll
    turn += ruffle*s**1.45*(pleat+.028*np.sin(4.6*v+ph+3*s))
    turn += ruffle*u**8*(.014*np.sin(14*v+b)+.009*np.sin(23*v+a)+.004*np.sin(39*v+c))
    if inner: turn += .038*s*np.sin(4.1*v+ph+s*3.)+.045*v*s*s
    X = X-turn*dz
    Z = Z+turn*dx
    # Bend the whole transverse section around the receptacle.
    A = angle + y/(np.maximum(.083,X)+.49*wd+.026)
    L = X + .26*y*y/(np.maximum(.14,X)+wd*.34)
    V = np.stack([L*np.cos(A),L*np.sin(A),Z],-1)
    return V, np.stack([u,v],-1)


# The wall of the cup is also the contact surface. The bowl joins the
# circular section of the soft lip on their common tangent.
WELL, RI, RIM = .0081, .044, .033
POWER = 2.72
ROLL = .00134
SLOPE = 1.50
for _ in range(6):
    LIP = RI + ROLL*SLOPE/sqrt(1+SLOPE**2)
    ZI = RIM - ROLL + ROLL/sqrt(1+SLOPE**2)
    SLOPE = POWER*(ZI-WELL)/RI
def bowl(r):
    return WELL+(ZI-WELL)*(r/RI)**POWER

PIN = np.array([-.03245,.017,.103])
blade,uv0 = petal(np.random.default_rng(327),0.,
                  [(.055,.008),(.485,-.118),(.861,-.092),(1.042,.099)],
                  .498,.81,False,(41,69))
blade *= .059
blade -= blade[0,34].copy()
# Integrate the density over the actual pleated surface. The claw is
# thicker than the blade. A coarse set of samples suffices for air forces.
du,dv = np.gradient(blade,axis=(0,1))
dA = np.linalg.norm(np.cross(du,dv),axis=2)
thick = .000123+.000139*(1-uv0[...,0])**2
dm = dA*thick
dm[[0,-1],:] *= .5
dm[:,[0,-1]] *= .5
mass = 590*dm.sum()
dm /= dm.sum()
cg = (blade*dm[...,None]).sum((0,1))
body = (blade-cg).reshape(-1,3)
cov = (body.T*dm.ravel())@body
inertia = np.eye(3)*np.trace(cov)-cov
invJ = np.linalg.inv(inertia)
check = (blade[::2,::2]-cg).reshape(-1,3)
air_pts = (blade[4::8,5::12]-cg).reshape(-1,3)
air_n = unit(np.cross(du,dv)[4::8,5::12].reshape(-1,3))
air_k = .5*1.22*1.23*dA[4::8,5::12].ravel()*96./mass
RELEASE = 52.
SLOW = 3.55   # time dilation for the short drop, preserved from v1
def skew(x):
    a,b,c=x
    return np.array([[0,-c,b],[c,0,-a],[-b,a,0]])

def rot(w):
    t = np.linalg.norm(w)
    k = skew(w)
    if t<1.e-5: return np.eye(3)+k+.5*(k@k)
    return np.eye(3)+(sin(t)/t)*k+((1.-cos(t))/(t*t))*(k@k)

def pose(a,az):
    d = polar(az)
    return np.column_stack([cos(a)*d-sin(a)*up,polar(az+pi/2),sin(a)*d+cos(a)*up])

def peel():
    # Torque about the last fibres holding the claw. The rest angle is
    # found from equilibrium under gravity. Residual stiffness is lost
    # progressively as the loaded fibres pull apart. Angles in radians.
    a,w = radians(45.),0.
    J = inertia[1,1]+cg[0]**2+cg[2]**2
    def gravity(a): return 9.81*(cg[0]*cos(a)+cg[2]*sin(a))
    k = gravity(a)/a
    path = []
    dt = 1./(24*48)
    for i in range(28*48+1):
        u = i/(28*48)
        if i%12==0: path.append((24+i/48.,a,w))
        spring = k*(1.-.978*e(0.,.89,u))
        drag = .043*(1.-.42*u)
        w += (gravity(a)-spring*a-w*drag)*dt/J
        a += w*dt
    return path

def contacts(points):
    x,y,h = points.T
    r = np.hypot(x,y)
    rim = r>RI
    d = r/RI
    slope = SLOPE*d**(POWER-1)
    nz = 1./np.sqrt(1.+slope*slope)
    sep = (h-bowl(r))*nz
    sep[rim] = np.hypot(r[rim]-LIP,h[rim]-RIM+ROLL)-ROLL
    return sep-.00009, r, slope

def flight(pin=PIN, az=radians(-52.)):
    hinge = peel()
    path = []
    for f,a,w in hinge:
        M0 = pose(a,az)
        pos = pin+M0@cg
        path.append((f,pos,M0))
    omega = M0[:,1]*w
    v = skew(omega)@(pos-pin)
    L = M0@inertia@M0.T@omega
    # Integrate a rigid lamina, per unit mass. The torques on opposite
    # ends of the plate differ even in still air. Carry angular momentum
    # in the desk frame, solve contact impulses in the current body frame.
    steps = 24
    dt = 1./(24*SLOW*steps)
    touch = None
    for i in range(1,47*steps+1):
        f = RELEASE+i/steps
        Ji = M0@invJ@M0.T
        omega = Ji@L
        arms = air_pts@M0.T
        normals = air_n@M0.T
        vel = v+arms@skew(omega).T
        vn = (vel*normals).sum(axis=1)
        force = -(air_k*vn*np.abs(vn))[:,None]*normals
        v = v+dt*(force.sum(axis=0)-9.81*up-.24*v)
        L = L+dt*(np.cross(arms,force).sum(axis=0)-.65*L)
        pos = pos+dt*v
        M0 = rot((Ji@L)*dt)@M0
        pts = check@M0.T+pos
        dist,rad,grad = contacts(pts)
        for itr in range(5):
            k = dist.argmin()
            if dist[k]>=0.: break
            p,r = pts[k],rad[k]
            if touch is None: touch = (f,p.copy())
            out = np.array([p[0]/r,p[1]/r,0.])
            n = unit((r-LIP)*out+(p[2]-RIM+ROLL)*up) if r>RI else unit(up-grad[k]*out)
            arm = skew(p-pos)
            eff = np.eye(3)-arm@Ji@arm
            vc = v-arm@(Ji@L)
            normal_speed = n@vc
            # Small restitution on impact only. Coulomb friction changes
            # from sliding to sticking as the blade comes to rest.
            j = max(0.,-(1.+(.16 if normal_speed<-.07 else 0.))*normal_speed/(n@eff@n))
            slip = vc+eff@(j*n)
            t = unit(slip-n*(n@slip))
            jt = min(.31*j, max(0.,(slip@t)/max(1.e-8,t@eff@t)))
            imp = n*j-t*jt
            L = L+arm@imp
            v = v+imp
            delta = -dist[k]*n
            pos = pos+delta
            dist += delta[2]/np.sqrt(1.+grad**2)-(pts[:,0]*delta[0]+pts[:,1]*delta[1])*grad/(rad*np.sqrt(1.+grad**2)+1.e-12)
            dist[k]=1.e-6
        if i%(steps//4)==0:
            path.append((f,pos.copy(),M0.copy()))
    return path,touch


# ---- Blender
from mathutils import Matrix
trajectory, kiss = flight()
print('peony | claw releases at',RELEASE,'| first contact',kiss,'| mass %.3f g'%(mass*1e3),flush=True)
# Dry curled lip: the last contact excites its lowest flexural mode. Solve
# a damped torsional oscillator and re-seat the lowest point after the roll.
# Its initial velocity comes from the last change of angular momentum.
def fit_turning(xyz):
    # Invert the two small wheel errors of throw(). Only the final fit
    # needs the actual glazed surface rather than the nominal section.
    a=np.arctan2(xyz[:,1],xyz[:,0])
    z=xyz[:,2]
    t=1.2+.9*z
    scale=1.+.0014*np.sin(2*a+t)+.00087*np.cos(3*a+t*5)
    level=z-ss(0.,.012,z)*(.000097*np.cos(2*a+t)+.000044*np.sin(5*a+1.5))
    test=np.column_stack([xyz[:,:2]/scale[:,None],level])
    sep,r,grad=contacts(test)
    return sep+.00009,r,grad,level

def settle(path):
    prev = 0.
    rate = 0.
    out = []
    debut = 65.
    mode = unit(np.array([.80,.59,.15]))
    dt = .25/(24*SLOW)
    edge = unit(np.cross(du,dv))*thick[...,None]*.5
    skin = np.concatenate([body+edge.reshape(-1,3),body-edge.reshape(-1,3)])
    # Static friction holds the mean of the last contact manifold. Filter
    # chatter from switching between neighbouring samples on the dry clay.
    rest = np.mean([p for _,p,_ in path[-32:]],axis=0)
    axis = np.mean([b for _,_,b in path[-32:]],axis=0)
    for i,(f,p,b) in enumerate(path):
        if f==debut:
            dw = (b-path[i-8][2])@b.T/(8*dt)
            rate = np.clip(1.52*np.array([dw[2,1],dw[0,2],dw[1,0]])@mode,-12.,12.)
            print('recoil rad/s',rate)
        if f>70.:
            h=e(70.,79.,f)
            p=(1.-h)*p+h*rest
            l,_,r=np.linalg.svd((1.-h)*b+h*axis)
            b=l@r
        if f>debut:
            rate -= dt*(13.8*rate+40.5**2*prev)
            prev += dt*rate
            b = rot(mode*(prev*e(91.5,86.,f)))@b
        if f>=56.5:
            points = skin@b.T+p
            for _ in range(4):
                ds,rd,sl,level = fit_turning(points)
                k = ds.argmin()
                if f<debut and ds[k]>=0: break
                nz = 1./sqrt(1.+sl[k]**2) if rd[k]<RI else max(.38,(level[k]-RIM+ROLL)/ROLL)
                dz = -ds[k]/nz
                points[:,2]+=dz
                p = p+up*dz
                if abs(dz)<.000001: break
        out.append((f,p,b))
    return out
trajectory = settle(trajectory)
def bake(o,path):
    o.rotation_mode='QUATERNION'
    q0=None
    for f,p,b in path:
        q=Matrix(b).to_quaternion()
        if q0 is not None: q.make_compatible(q0)
        q0=q
        o.location=p
        o.rotation_quaternion=q
        o.keyframe_insert('location',frame=f)
        o.keyframe_insert('rotation_quaternion',frame=f)

# Laminae with closed edges and tapering thickness. The backs of the
# shells pass transmitted light through the second interface just once.
# Each leaf and petal remains a separate island in the packed mesh.
grids = {}
class Skin:
    def __init__(self):
        self.pts, self.quads, self.uv, self.ids, self.mats = [], [], [], [], []
        self.n = 0

    def patch(self, p, mat, uv=None, wrap=False):
        a,b = p.shape[:2]
        if (a,b,wrap) not in grids:
            i = np.arange(a*b,dtype='i').reshape(a,b)
            j = np.vstack([i, i[0]]) if wrap else i
            grids[a,b,wrap] = np.stack((j[:-1,:-1],j[1:,:-1],j[1:,1:],j[:-1,1:]),-1).reshape(-1,4)
        faces = grids[a,b,wrap]
        self.pts.append(p.reshape(-1,3))
        self.quads.append(faces+self.n)
        self.n += a*b
        self.uv.append(uv.reshape(-1,2) if uv is not None else np.zeros((a*b,2),'f'))
        if mat not in self.mats: self.mats.append(mat)
        self.ids.append(np.full(len(faces), self.mats.index(mat),'i'))

    def rod(self,p,r,mat,n=7):
        p = np.asarray(p)
        t = unit(np.gradient(p, axis=0))
        v = unit(np.cross(t,[.842,.431,.27]))
        w = np.cross(t,v)
        a = np.arange(n)[:,None,None] * (tau/n)
        self.patch(p+(np.cos(a)*v+np.sin(a)*w)*np.broadcast_to(r,len(p))[:,None],mat,wrap=True)

    def oval(self,p,axis,w,l,mat,n=8,b=7,squash=1.):
        a = np.arange(n)[:,None,None] * (tau/n)
        u = np.linspace(-pi/2+.002,pi/2-.002,b)[:,None]
        d = unit(np.array(axis))
        v = unit(np.cross(d,[.814,.15,.41]))
        self.patch(p + np.sin(u)*l*d + (np.cos(a)*v+np.sin(a)*np.cross(d,v)*squash)*w*np.cos(u),mat,wrap=True)

    def finish(self,name):
        me = bpy.data.meshes.new(name)
        p = np.concatenate(self.pts).astype('f')
        quads = np.concatenate(self.quads)
        me.vertices.add(len(p))
        me.vertices.foreach_set('co',p.ravel())
        me.loops.add(quads.size)
        me.loops.foreach_set('vertex_index',quads.ravel())
        me.polygons.add(len(quads))
        me.polygons.foreach_set('loop_start',np.arange(0,quads.size,4,dtype='i'))
        for mat in self.mats: me.materials.append(mat)
        me.polygons.foreach_set('material_index',np.concatenate(self.ids))
        me.polygons.foreach_set('use_smooth',np.ones(len(quads),bool))
        me.update(calc_edges=True)
        lay = me.uv_layers.new()
        lay.data.foreach_set('uv',np.concatenate(self.uv).astype('f')[quads].ravel())
        return me

def thin(m,c,back,normal,trans,rough,spec):
    r = m.bsdf(c,rough,normal,spec)
    d = {'Color':back}
    if normal is not None: d['Normal']=normal
    return m.mixsh(trans,r,m.n('BsdfTranslucent',d).outputs[0])


def shell(B,p,mat,uv,h):
    u,v = np.gradient(p,axis=(0,1))
    lift = unit(np.cross(u,v))*(h*.5)[...,None]
    a,b = p+lift,p-lift
    B.patch(a,mat,uv)
    B.patch(b[::-1],mat,uv[::-1])
    for j in (0,-1):
        face = slice(None,None,1 if j==0 else -1)
        B.patch(np.stack([b[j,face],a[j,face]]),mat,np.stack([uv[j,face]]*2))
        B.patch(np.stack([a[face,j],b[face,j]]),mat,np.stack([uv[face,j]]*2))

def silk(age):
    m = M('迟红 / %d'%age)
    u,v,_=m.xyz('UV')
    seed=m.n('NewGeometry').outputs['Random Per Island']
    # Vascular lines fork away from the thick claw, then break in the
    # fluted margin. Include an age gradient and islands of desiccation.
    dry=m.noise(134,d=4,dist=.33)
    wav=m.noise(48,d=3)
    fan=m.add(m.mul(v,m.add(.53,m.mul(.47,u))),m.mul(wav,.066))
    co=m.n('CombineXYZ',{0:m.mul(u,3.),1:m.mul(fan,24.),2:m.mul(seed,8.)}).outputs[0]
    stria=m.n('TexNoise',{'Vector':co,'Scale':1.,'Detail':3.4,'Roughness':.59}).outputs[0]
    track=m.add(m.mul(fan,25.),m.mul(m.step(u,.3,.91),m.mt('SINE',m.mul(v,11.))))
    mid=m.step(m.mt('ABSOLUTE',m.mt('SINE',track)),.22,.01)
    vein=m.mul(mid,m.mul(m.step(u,.12,.35),m.step(u,.99,.41)))
    dye=m.add(m.add(m.mul(.57,u),m.mul(.18,seed)),m.add(m.mul(.27,stria),m.mul(.18,m.sub(wav,.5))))
    c=m.ramp(dye,(0.,(.049,.003,.005)),(.3,(.098,.004,.009)),(.54,(.198,.008,.015)),
               (.76,(.335,.021,.033)),(1.,(.461,.061,.067)))
    c=m.mix(m.mul(.35,vein),c,(.484,.088,.062))
    c=m.mix(m.mul(.46,m.step(stria,.51,.78)),c,(.089,.002,.006))
    stress=m.add(m.mt('MAXIMUM',u,m.mul(.94,m.mt('ABSOLUTE',v))),m.mul(.48,m.sub(dry,.45)))
    rust=m.step(stress,1.11-.085*age,1.191-.09*age)
    c=m.mix(rust,c,m.mix(m.step(dry,.42,.69),(.078,.015,.005),(.215,.059,.013)))
    wax=m.bump(m.add(m.mul(.35,vein),m.add(stria,m.mul(.42,m.noise(1400,d=2)))),.22,.00019)
    tr=m.mix(.59,c,(.51,.037,.029))
    sh=thin(m,c,tr,wax,m.mul(m.add(.12,m.mul(u,.29)),m.sub(1.,m.mul(.6,rust))),m.add(.47,m.mul(.22,rust)),.19)
    inside=m.n('NewGeometry').outputs['Backfacing']
    return m.out(m.mixsh(inside,sh,m.n('BsdfTransparent').outputs[0]))

REDS = [silk(i) for i in range(3)]
B=Skin()
shell(B,blade-cg,REDS[2],uv0,thick)
LOOSE=put(B.finish('一瓣 · 从跗到盏'),(0,0,0))
bake(LOOSE,trajectory)
FIL = plain('丝',(.27,.065,.008),(.69,.298,.041),160,.6,.13,.0001)
GOLD = plain('残蕊',(.51,.186,.015),(.82,.46,.088),560,.57,.4,.00017)
OVARY = plain('心皮',(.045,.062,.013),(.219,.25,.061),115,.57,.2,.00014)
STYLE = plain('柱头',(.24,.016,.016),(.51,.1,.088),273,.5,.19,.00009)
CALYX = plain('萼',(.023,.036,.009),(.135,.168,.053),95,.49,.23,.00029)
STEM = wood('梗',(.021,.030,.008),(.118,.13,.035),2,115,.57,.2,(.087,.036,.022))

def stamens(B,q,k,rich):
    # Slightly bowed filaments, each with a narrow, two-lobed anther.
    count = (100 if rich else 19) if k>.76 else (62 if rich else 10)
    for j in range(count):
        a = 2.39996*j+q.uniform(-.1,.1)
        d = polar(a)
        r = q.uniform(.083,.185)
        b = np.array([0.,0.,.062])+r*.49*d
        t = np.linspace(0,1,6 if rich else 3)[:,None]
        l = q.uniform(.229,.332)-.4*(r-.128)
        bend = q.uniform(.035,.123)
        p = b + up*l*t + (d*(r*.36*t+bend*t*t)+polar(a+pi/2)*q.uniform(-.052,.052)*t*t)
        B.rod(p,np.linspace(.0065,.0039,len(t)),FIL,5 if rich else 3)
        axis = unit(up+polar(a+q.uniform(-1.4,1.4))*q.uniform(.4,2.9))
        if rich:
            for side in (-1,1):
                B.oval(p[-1]+axis*.011+polar(a+pi/2)*.0049*side,axis,.0069,q.uniform(.013,.021),GOLD,6,5)
        else: B.oval(p[-1],axis,.014,.022,GOLD,4,4)
    for j in range(4):
        d = polar(j*pi/2+.42)
        B.oval(d*.043+up*.172,up+d*.27,.044,.123,OVARY,11 if rich else 6)
        B.oval(d*.072+up*.293,d+up*.2,.022,.043,STYLE,9 if rich else 5)

def leaf_surface():
    m = M('羽叶 · divided leaf')
    u,v,_ = m.xyz('UV')
    k = m.n('NewGeometry').outputs['Random Per Island']
    noise = m.noise(39,d=3)
    value = m.add(m.mul(k,.39),m.add(m.mul(noise,.5),m.mul(u,.12)))
    c = m.ramp(value,(.14,(.004,.011,.004)),(.51,(.021,.061,.023)),(.91,(.063,.127,.036)))
    av = m.mt('ABSOLUTE',v)
    rib = m.step(av,.042,.003)
    d = m.sub(u,m.mul(.153,m.mt('POWER',av,1.24)))
    veins = m.mt('ABSOLUTE',m.mt('SINE',m.add(m.mul(d,29.),m.mul(noise,.62))))
    twig = m.mul(m.step(veins,.175,.0),m.step(av,1.,.27))
    rib = m.add(rib,m.mul(twig,.39))
    c = m.mix(m.mul(rib,.52),c,(.14,.17,.052))
    h = m.bump(m.add(m.mul(rib,.62),m.noise(377,d=3)),.20,.00019)
    s = thin(m,c,m.mix(.34,c,(.094,.174,.028)),h,.25,m.add(.23,m.mul(noise,.27)),.35)
    return m.out(air(m,s,FOG,.013,1.4,.6,.80))

LEAF = leaf_surface()
# ---- A loaded flowering stem. The angular state is measured from the
# horizontal. Arc length, not a fitted Bezier parameter, sets every node.
LENGTH=.272
stations=np.linspace(0.,1.,137)
ds=LENGTH/(len(stations)-1)
diam=.00518-.00088*stations**1.23
YAW=radians(-34.)
def prefix(a):
    return np.r_[0.,np.cumsum((a[1:]+a[:-1])*(.5*ds))]
def tail(a):
    return prefix(a[::-1])[::-1]

def elastica(clamp,E,loss=0.):
    # Planar bending with variable EI for soft pith and the short, firmer pedicel. Solve
    # the nonlinear cantilever by alternating a backward integration
    # of the moment and a forward integration of the tangent angle.
    u=stations
    head=.0096
    load=9.81*(head-loss + tail(.25*pi*diam**2*845.)+
               .00180*(u<.175)+.00142*(u<.383))
    EI=E*pi*diam**4/64.*(1.-.97*u+.65*(.5+.5*np.tanh(9*(u-.73))))
    theta=clamp-(clamp+radians(57.))*(1.-(1.-u)**1.45)
    for it in range(160):
        moment=tail(load*np.cos(theta))+head*9.81*.020*cos(theta[-1])
        angle=clamp-prefix(moment/EI)
        error=np.max(abs(angle-theta))
        theta=.62*theta+.38*angle
        if error<3.e-10: break
    assert error < 1.e-7
    return theta

def shaft_frame(t,az):
    axis=np.stack([np.cos(t)*np.cos(az),np.cos(t)*np.sin(az),np.sin(t)],-1)
    cross=unit(np.cross(up,axis))
    return np.stack([cross,np.cross(axis,cross),axis],-1)

def shoot(theta):
    # A slight intrinsic lateral sweep, with a rotating material frame.
    u=stations
    az=YAW+.049*np.sin(u*pi*1.74)*(1.-u)
    frame=shaft_frame(theta,az)
    section=frame[:,:,2]
    coord=np.stack([prefix(v) for v in section.T],1)
    return coord,frame

AIM=radians(-59.35)
dPin=shaft_frame(AIM,YAW)@np.array([-.011,-.0059,.0084])
CROWN=PIN-dPin
neck_z=.145
# Choose neck inclination and flexural modulus so that the loose claw
# reaches the established rim contact without altering its trajectory.
def miss(clamp,E):
    th=elastica(clamp,E)
    return np.array([th[-1]-AIM,(neck_z+prefix(np.sin(th))[-1]-CROWN[2])/LENGTH])
clamp,E=radians(69.),77.e6
for _ in range(9):
    res=miss(clamp,E)
    if np.linalg.norm(res)<1.e-8: break
    J=np.column_stack([miss(clamp+1.e-4,E)-res,miss(clamp,E*1.0001)-res])*1.e4
    da,dk=np.linalg.solve(J,res)
    clamp-=da
    E*=1.-dk
th=elastica(clamp,E)
P,A=shoot(th)
Q,DYN=shoot(elastica(clamp,E,mass))
PIVOT=CROWN-P[-1]
VASE=PIVOT-.011462*polar(YAW)-neck_z*up
FAR=np.array([.098,.218,0.])
assert np.all((np.degrees(th[-31:])<=-50.) & (np.degrees(th[-31:])>=-60.))
print('stem mm',LENGTH*1e3,'angles',np.round(np.degrees(th[[0,-31,-29,-1]]),2),
      'top %.1f mm'%((P[:,2].max()+neck_z)*1e3),'E %.2f MPa'%(E/1.e6),flush=True)
print('crown',CROWN,'vase',VASE,'axis',A[-1,:,2],flush=True)
print('rise mm',1000*(Q[-1]-P[-1]),flush=True)

def cane(pos):
    # Follow the same tangent through the throat and into the belly.
    h=np.linspace(.131336,0.,180,endpoint=False)
    k=(th[0]-th[1])/ds
    run=h/math.tan(clamp)-.5*h*h*k/sin(clamp)**3*np.exp(-h/.025)
    inside=-h[:,None]*up-run[:,None]*polar(YAW)
    rib=np.vstack([inside,pos])
    T=unit(np.gradient(rib,axis=0))
    U=unit(np.cross(up,T))
    V=np.cross(T,U)
    s=np.r_[-h,stations*LENGTH]
    twist=1.33*s+.044*np.sin(s*19.5)
    phi=tau*np.arange(24)[:,None]/24.
    r=np.r_[np.full(len(h),diam[0]),diam]*.5
    r=r*(1.+.034*np.cos(2*phi)+.011*np.sin(7*phi+.044*np.sin(s*20)))
    for node in (24,52): r=r*(1.+.105*np.exp(-((s-stations[node]*LENGTH)/.00265)**2))
    b=(phi+twist)[...,None]
    return rib+(np.cos(b)*U+np.sin(b)*V)*r[...,None]
B=Skin()
B.patch(cane(P),STEM,wrap=True)
STALK=put(B.finish('芍药 · 弹性茎'),PIVOT)
STALK.shape_key_add(name='负重')
RISE=STALK.shape_key_add(name='卸重')
RISE.slider_max=2.
RISE.data.foreach_set('co',cane(Q).astype('f').ravel())

def mount(i,name):
    node=link(bpy.data.objects.new(name,None))
    node.location=PIVOT+P[i]
    node.rotation_mode='QUATERNION'
    return (node,i)
ROOT,_=mount(-1,'花托')
parts=[(ROOT,-1)]
def attach(B,name,parent=ROOT):
    o=put(B.finish(name),(0,0,0))
    o.parent=parent
    return o
# ---- Two biternate leaves. Each has a main petiole, three smaller
# stalks, and three separate leaflets on each of those stalks.
def biternate(node,az,scale,seed):
    q=np.random.default_rng(seed)
    B=Skin()
    g=np.linspace(0.,1.,13)[:,None]
    a=polar(az)
    # Limp rachis with a long, quiet bend, still attached at the node.
    rib=scale*(a*(.034*g+.010*g*g)+up*(.005*g-.022*g*g))
    B.rod(rib,np.linspace(.00124,.00086,len(g))*scale,STEM,10)
    for j in (-1,0,1):
        base=rib[-1 if j==0 else 9]
        theta=az+j*q.uniform(.82,1.07)
        m=scale*(1. if j==0 else q.uniform(.69,.86))
        br=base+m*(polar(theta)*(.022*g-.002*g*g)+up*(-.010*g-.012*g*g))
        B.rod(br,m*np.linspace(.00081,.00050,len(g)),STEM,8)
        for h in (-1,0,1):
            t=theta+h*q.uniform(.74,1.0)
            p=br[-1 if h==0 else 10]
            L=m*q.uniform(.055,.067)*(1.14 if h==0 else .89)
            axis=polar(t)
            lateral=polar(t+pi/2)
            u,v=np.meshgrid(np.linspace(0.,1.,33),np.linspace(-1.,1.,17),indexing='ij')
            slope=q.uniform(.57,.98)
            twist=q.uniform(-1.02,.69)
            curl=q.uniform(.65,1.05)
            line=u[:,0]
            ang=slope+curl*line**1.13
            span=np.column_stack([np.cos(ang),-np.sin(ang)])
            spine=np.vstack([np.zeros(2),np.cumsum((span[1:]+span[:-1])*.5,axis=0)])*L/(len(ang)-1)
            mid=p+spine[:,0,None]*axis+spine[:,1,None]*up
            mid=mid+lateral*L*q.uniform(-.14,.13)*line[:,None]**2
            normal=np.sin(ang)[:,None]*axis+np.cos(ang)[:,None]*up
            width=L*q.uniform(.093,.128)*(np.sin(pi*u**.87)**.95+.003)*(1.-.13*u)
            if h==0:
                width*=1.+.44*np.exp(-((u-.32)/.13)**2)-.21*np.exp(-((u-.51+.071*v)/.087)**2)
            roll=twist+q.uniform(-1.28,1.34)*u+.26*np.sin(4.*u+theta)
            along=width*(v+.041*np.sin(13*u+az)*v*v)
            fold=width*(.23*abs(v)-.17*v*v+.103*np.sin(13*u+theta)*v**3)
            y=along*np.cos(roll)-fold*np.sin(roll)
            z=along*np.sin(roll)+fold*np.cos(roll)
            surface=mid[:,None,:]+y[...,None]*lateral+z[...,None]*normal[:,None,:]
            B.patch(surface,LEAF,np.stack([u,v],-1))
            B.rod(mid[:20],np.linspace(.00034,.000075,20),STEM,6)
    ll=np.concatenate(B.pts)+np.array(node.location)
    rr=np.linalg.norm(ll[:,:2]-VASE[:2],axis=1)
    gap=rr-np.interp(ll[:,2],[0,.045,.067,.084,.098,.11,.121,.145,.146],[.036,.046,.048,.045,.037,.022,.016,.0173,-.3])
    assert gap.min()>0., "leaf crosses the vase"
    attach(B,'二回三出 · 垂叶',node)
for i,a,k,seed in [(24,2.453,1.15,285),(52,-1.115,1.10,573)]:
    holder=mount(i,'叶枕')
    parts.append(holder)
    biternate(holder[0],a,k,seed)

# ---- Gravity-loaded petals. Solve the bending of the middle vein with
# its fluted transverse sections attached. Each section supports the weight
# of all the succeeding sections. Keep the section arclength on bending.
def drape(p,flex):
    backbone=p[:,p.shape[1]//2]
    length=np.linalg.norm(np.diff(backbone,axis=0),axis=-1)
    s=np.r_[0.,np.cumsum(length)]
    s/=s[-1]
    r=unit((backbone[-1]-backbone[0])*[1.,1.,0.])
    axle=np.cross(up,r)
    w=np.linalg.norm(np.cross(*np.gradient(p,axis=(0,1))),axis=-1).sum(axis=1)
    w/=w.sum()
    tailmass=np.cumsum(w[::-1])[::-1]
    swing=np.zeros_like(s)
    z0=backbone[0]
    for _ in range(9):
        b=(swing[1:]+swing[:-1])*.5
        tangent=np.diff(backbone,axis=0)
        ca,sa=np.cos(b)[:,None],np.sin(b)[:,None]
        edge=tangent*ca+np.cross(axle,tangent)*sa+(tangent@axle)[:,None]*axle*(1.-ca)
        curve=z0+np.vstack([np.zeros(3),np.cumsum(edge,axis=0)])
        x=(curve-z0)@r
        torque=(np.cumsum((w*x)[::-1])[::-1]-x*tailmass)/sum(length)
        compliance=flex*(.049+2.32*s**2.17)
        curvature=torque*compliance
        target=np.r_[0.,np.cumsum(.5*(curvature[1:]+curvature[:-1])*np.diff(s))]
        swing=.48*swing+.52*target
    arm=p-backbone[:,None,:]
    ca=np.cos(swing)[:,None,None]
    sa=np.sin(swing)[:,None,None]
    return curve[:,None,:]+arm*ca+np.cross(axle,arm)*sa+(arm@axle)[...,None]*axle*(1.-ca)

def bloom():
    # The axis is the terminal tangent of the loaded shoot. In its normal
    # plane the first guard is the loose blade already attached at PIN.
    orient=A[-1]
    axis=orient[:,2]
    q=np.random.default_rng(1092)
    rows=[
        (9,.510,[(.118,.082),(.52,.004),(.856,.045),(1.00,.177)],12.),
        (9,.451,[(.078,.081),(.47,.024),(.84,.137),(.902,.427)],7.3),
        (10,.396,[(.066,.075),(.41,.085),(.68,.286),(.711,.556)],5.4),
        (11,.274,[(.062,.093),(.26,.098),(.487,.418),(.526,.611)],4.8),
        (12,.203,[(.049,.109),(.23,.11),(.35,.389),(.359,.562)],4.1)]
    B=Skin()
    adjacent=[]
    low_z=[]
    slot=math.atan2(-.0059,-.011)
    for i,(n,w,rib,soft) in enumerate(rows):
        start=slot if i==0 else slot+q.uniform(.16,.56)
        for j in range(n):
            if i==0 and j==0: continue
            a=start+tau*(j+q.uniform(-.115,.115))/n
            lower=.5-.5*sin(a)
            wilt=(i==0 and j in (2,7))
            pr=np.array(rib)
            if i<2:
                pr[-1,1]+=q.uniform(-.095,.104)+.084*(1.-lower)
                pr[-1,0]+=q.uniform(-.064,.031)
            p,uv=petal(q,a,pr,w,1.01 if i<2 else 1.13,i>2,(36,61) if i<3 else (26,49))
            u,v=uv[...,0],uv[...,1]
            p[...,2]*=q.uniform(.839,1.13)
            p[...,2]+=q.uniform(-.094,.084)*u*u
            if wilt:
                # Substantial irregular roll on two parched guard edges.
                p[...,2]-=u**7*(.146+.088*np.sin(v*4.7+a))
                p[...,:2]-=u[...,None]**8*polar(a)[:2]*(.088+.04*v[...,None])
            L=q.uniform(.056,.0645) if i==0 else q.uniform(.055,.061)
            sus=1.
            if i==0:
                # Opening, length and degree of collapse of individual guards.
                spread,turn,sus=[(0.,0.,0.),(1.14,-.046,1.22),(1.08,-.1,1.03),
                                 (.97,.08,.92),(1.09,.02,1.12),(1.03,.073,1.36),
                                 (1.10,.115,1.99),(1.12,.102,1.40),(1.035,.053,1.83)][j]
                p[...,2]+=turn*u*u
                p[...,:2]*=spread
            # A petal's fan can turn to either side of its midrib.
            p[...,2]+=(.045*sin(2.1*j+1.08*i)+.054*v)*np.sin(5.*v+2*u+j)*u**2
            pt=drape((p@orient.T)*L,soft*sus*q.uniform(.76,1.36))
            # A clear gap beneath the remaining skirt when the guard falls.
            # The low side carries longer guards. Preserve the tip scallops.
            drop=-pt[...,2].min()
            limit=q.uniform(.040,.0485) if i==0 else q.uniform(.036,.045)
            if drop>limit: pt[...,2]*=limit/drop
            # Keep the falling guard the longest blade in the flower.
            centre=pt[:,pt.shape[1]//2]
            arc=np.linalg.norm(np.diff(centre,axis=0),axis=1).sum()
            if arc>.0608: pt=centre[0]+(pt-centre[0])*(.0608/arc)
            low_z.append(pt[...,2].min()+CROWN[2])
            age=2 if wilt else (1 if i==0 else 0)
            moving=i<3 and cos(a-slot)>.45
            group=Skin() if moving else B
            shell(group,pt,REDS[age],uv,.000115+.000157*(1-u)**2)
            if moving:
                obj=attach(group,'颤瓣')
                adjacent.append((obj,orient@polar(a+pi/2)*q.uniform(.046,.115)*q.choice([-1,1]),q.uniform(28.,44.)))
    initial=trajectory[0]
    height=(body@initial[2].T+initial[1])[:,2].min()
    assert RIM < height < min(low_z)
    print('guard initial %.2f mm, next %.2f mm'%(height*1000,min(low_z)*1000))
    H=Skin()
    stamens(H,q,1.,True)
    H.pts=[p@orient.T*.060+axis*.0045 for p in H.pts]
    # The long outer filaments droop beyond the shorter anthers. Only a
    # few on the lowered side can be glimpsed under the torn-open skirt.
    late=np.random.default_rng(781)
    for a in np.linspace(.40,2.72,36):
        outward=orient@polar(a)
        bend=orient@polar(a+pi/2.)
        u=np.linspace(0.,1.,10)[:,None]
        length=late.uniform(.022,.0325)
        position=axis*(.006+length*(u-.26*u*u))+outward*(.004+late.uniform(.0038,.011)*u)
        position+=bend*late.uniform(-.004,.004)*u*u-up*(.012+.004*sin(4*a))*u**2.1
        H.rod(position,np.linspace(.000355,.000201,len(u)),FIL,6)
        tip=unit(position[-1]-position[-2]+late.uniform(-.004,.004)*bend)
        for side_ in (-1,1):
            H.oval(position[-1]+.000264*side_*bend,tip,.00034,late.uniform(.00074,.00126),GOLD,8,7)
    # The green involucre sits astride the end of the stem. Short layered
    # sepals turn over the back of the guards, ending in narrow points.
    H.oval(axis*.0005,axis,.0117,.0144,CALYX,32,21)
    H.rod(np.array([.15*dPin,.73*dPin,.996*dPin]),[.004,.0024,.00083],CALYX,11)
    for j in range(5):
        a=tau*j/5-.37+q.uniform(-.19,.19)
        r=orient@polar(a)
        side=orient@polar(a+pi/2)
        u,v=np.meshgrid(np.linspace(0.,1.,31),np.linspace(-1.,1.,19),indexing='ij')
        L=q.uniform(.022,.030)
        w=q.uniform(.0076,.0104)*(.044+np.sin(pi*u**.85)**.86)*(1.-.67*u**4)
        x=.0029+L*(.69*u+.33*u**1.34)-.002*v*v*u
        y=w*v+.0021*np.sin(3.8*u+a)*u
        z=-.0117+.0104*u**1.63+q.uniform(-.001,.0032)*u**5+.0024*v*v*np.sin(pi*u)-.00115*np.exp(-(v/.26)**2)*u
        g=r*x[...,None]+side*y[...,None]+axis*z[...,None]
        shell(H,g,CALYX,np.stack([u,v],-1),.00031+.00020*(1-u))
        H.rod(g[:26,9]-.00014*axis,np.linspace(.00056,.00010,26),STEM,6)
    attach(H,'花萼与残蕊')
    attach(B,'迟开的芍药')
    return adjacent
guards=bloom()

# Unloading changes the whole equilibrium curve. Carry every socket by
# its section of the stem, with a damped response about the new solution.
for f in range(51,115):
    t=max(0.,(f-RELEASE)/FPS)
    rise=1.-exp(-6.8*t)*(cos(15.3*t)+6.8/15.3*sin(15.3*t))
    RISE.value=rise
    RISE.keyframe_insert('value',frame=f)
    for node,i in parts:
        node.location=PIVOT+P[i]+(Q[i]-P[i])*rise
        delta=Matrix(DYN[i]@A[i].T).to_quaternion()
        node.rotation_quaternion=Quaternion(delta.axis,delta.angle*rise)
        node.keyframe_insert('location',frame=f)
        node.keyframe_insert('rotation_quaternion',frame=f)
    for obj,axis,hz in guards:
        obj.rotation_euler=axis*(sin(hz*t)*exp(-6.35*t))
        obj.keyframe_insert('rotation_euler',frame=f)



# ---- Stoneware and celadon
def mag(m,x,y):return m.mt('SQRT',m.add(m.mul(x,x),m.mul(y,y)))
def glaze(stain=False,vase=False):
    m=M('乌釉' if vase else '青釉 · 残痕' if stain else '青釉 · 未动')
    x,y,z=m.xyz()
    n=m.noise(57 if vase else 93,d=4,dist=.42)
    fine=m.noise(777,d=3)
    rings=m.noise(330,(.098,.11,1.),d=3)
    if vase:
        c=m.ramp(n,(.21,(.006,.008,.009)),(.52,(.021,.027,.027)),(.78,(.061,.047,.033)))
        rough=m.add(.187,m.mul(fine,.095))
        bump=m.bump(m.add(fine,m.mul(.47,rings)),.16,.00014)
        return m.out(m.bsdf(c,rough,bump,.41,**{'Coat Weight':.32,'Coat Roughness':.151}))
    offset=m.n('TexNoise',{'Vector':m.co(),'Scale':176.,'Detail':3.2}).outputs['Color']
    drift=m.n('VectorMath',{0:offset,'Scale':.00166},operation='SCALE').outputs[0]
    cc=m.n('VectorMath',{0:m.co(),1:drift},operation='ADD').outputs[0]
    crazing=m.n('TexVoronoi',{'Vector':cc,'Scale':119.,'Randomness':.93},feature='DISTANCE_TO_EDGE').outputs[0]
    var=m.add(m.mul(n,.81),m.mul(rings,.19))
    c=m.ramp(var,(.23,(.131,.255,.201)),(.54,(.254,.418,.334)),(.79,(.348,.481,.38)))
    craze=m.mul(m.step(crazing,.022,.002),m.step(fine,.23,.64))
    c=m.mix(m.mul(craze,.32),c,(.044,.076,.052))
    thinlip=m.step(m.add(z,m.mul(.00091,m.sub(n,.52))),RIM-.0029,RIM-.00025)
    c=m.mix(m.mul(.54,thinlip),c,(.53,.534,.423))
    biscuit=m.step(z,.0019,.0002)
    c=m.mix(biscuit,c,(.122,.078,.046))
    rough=m.add(.159,m.mul(fine,.087))
    if stain:
        r=mag(m,x,m.sub(y,.00124))
        wav=m.add(m.mul(.00178,m.sub(n,.5)),m.mul(.00060,m.sub(fine,.5)))
        l=m.add(r,wav)
        band=m.step(m.mt('ABSOLUTE',m.sub(l,.0192)),.00154,.0003)
        wash=m.add(m.mul(.19,m.step(l,.0196,.0156)),m.mul(m.step(n,.27,.61),m.mul(.81,band)))
        wash=m.mul(wash,m.mul(m.step(z,.0079,.0081),m.step(z,.0147,.0127)))
        c=m.mix(wash,c,(.16,.052,.013))
        rough=m.add(rough,m.mul(wash,.32))
    bump=m.bump(m.add(m.mul(.48,rings),m.sub(fine,m.mul(.28,craze))),.096,.000062)
    base=m.bsdf(c,rough,bump,.38,**{'Coat Weight':.34,'Coat Roughness':.112})
    if not stain:
        # Grazing reflection of the one strip of sky left uncovered. The
        # inward roll of the lip sees it first; the arc dies at both ends.
        geo=m.n('NewGeometry').outputs
        nz=m.n('SeparateXYZ',{0:geo['Normal']}).outputs[2]
        ny=m.n('SeparateXYZ',{0:geo['Normal']}).outputs[1]
        top=m.mul(m.step(nz,.72,.995),m.step(ny,.16,-.13))
        arc=m.mul(top,m.mul(m.step(y,.018,.039),thinlip))
        # Evaluate the broad strip of sky in the mirror direction. Sampling
        # that small solid angle with a second light would sparkle at 12 spp.
        v=m.n('VectorMath',{0:geo['Incoming'],'Scale':-1.},operation='SCALE').outputs[0]
        r=m.n('VectorMath',{0:v,1:geo['Normal']},operation='REFLECT').outputs[0]
        alt=m.n('SeparateXYZ',{0:r}).outputs[2]
        lobe=m.mul(m.step(alt,.16,.46),m.step(alt,.97,.78))
        arc=m.mul(arc,lobe)
        global STRAND
        STRAND=m.val('last glint',.31)
        sheen=m.n('Emission',{0:(.56,.793,1.),1:m.mul(arc,STRAND)}).outputs[0]
        base=m.n('AddShader',{0:base,1:sheen}).outputs[0]
    return m.out(base)
def throw(name,pr,org,mat,phase,vase=False):
    # A slightly oval body; never disturb the contact plane at the foot.
    a=np.linspace(0,tau,240,endpoint=False)[:,None]
    r,z=np.asarray(pr).T
    # Grind a small flat on the biscuit ring without moving the bowl.
    z=np.maximum(0.,z-.000065*ss(.0014,0.,z))
    f=ss(0.,.012,z)
    t=phase+.9*z
    rad=r*(1.+(.0024 if vase else .0014)*np.sin(2*a+t)+.00087*np.cos(3*a+t*5))
    zz=z+f*(.000097*np.cos(a*2+t)+.000044*np.sin(5*a+1.25*phase))
    P=np.stack([rad*np.cos(a),rad*np.sin(a),zz],-1)
    B=Skin()
    B.patch(P,mat,wrap=True)
    return put(B.finish(name),org)

def cup(org,first):
    a=np.linspace(-.53,pi-math.atan(SLOPE),38)
    mouth=np.column_stack([LIP+ROLL*np.cos(a),RIM-ROLL+ROLL*np.sin(a)])
    r=np.linspace(RI,0.,100)
    # Foot ring, parabolic belly, turned rim, and the well.
    outer=prof([(0,.0031),(.0087,.0031),(.012,.0029),(.01265,.00054),(.01325,.00008),
                (.01472,.00008),(.01527,.00053),(.01544,.00365),(.01673,.00528),
                (.023,.00778),(.030,.01187),(.0369,.01753),(.04168,.02357),
                (.04413,.02786),(.04556,.02999),tuple(mouth[0])],6)
    pr=np.vstack([outer[:-1],mouth[:-1],np.stack([r,bowl(r)],1)])
    return throw('空盏' if first else '满盏',pr,org,glaze(stain=first),1.2 if first else 4.22)
NEAR=cup((0,0,0),True)
FULL=cup(FAR,False)
vase=prof([(0,.004),(.027,.004),(.030,.003),(.031,.0004),(.034,.0002),(.036,.002),
           (.036,.007),(.039,.016),(.046,.044),(.048,.067),(.045,.084),(.037,.098),
           (.022,.11),(.0159,.121),(.016,.138),(.0173,.143),(.0166,.1448),
           (.0144,.145),(.0136,.142),(.0127,.126),(.016,.111),(.038,.089),(.039,.034),(.03,.013),(0,.011)],7)
throw('一只小乌釉瓶',vase,VASE,glaze(vase=True),2.3,True)

# ---- Wine. A still free surface, climbing just under a millimetre at
# the wall. A little sediment colours the reflected blue from within.
def wine():
    m=M('清酒')
    fr=m.n('Fresnel',{'IOR':1.342}).outputs[0]
    ref=m.n('BsdfGlossy',{'Color':(.905,.958,1.),'Roughness':.017}).outputs[0]
    bou=m.n('BsdfDiffuse',{'Color':(.026,.041,.033),'Roughness':.4}).outputs[0]
    wine=m.out(m.mixsh(m.add(.071,m.mul(.929,fr)),bou,ref))
    a=np.linspace(0.,tau,320,endpoint=False)[:,None]
    r=np.r_[np.linspace(0.,.039,108,endpoint=False),np.linspace(.039,.04472,43)]
    def surface(r):return .03207+.00085*np.exp((r-.04472)/.00105)
    # Unbroken wine, disturbed only by micron-scale surface relief. The
    # slight change of slope distorts the outline of the reflected moon.
    x,y=r*np.cos(a),r*np.sin(a)
    ripple=(.00000155*np.sin(y*729.+np.sin(x*158.)+.82*np.cos(y*107.+x*53.))
            +.00000069*np.sin(1451.*y-276.*x+1.25*np.sin(x*368.))
            +.00000038*np.cos(y*901.+x*423.+.50))
    P=np.stack([x,y,surface(r)+.76*ripple*ss(.041,.034,r)],-1)
    B=Skin()
    B.patch(P[:,::-1],wine,wrap=True)
    dust=plain('尘',(.218,.192,.166),(.65,.58,.45),2060,.73,.15,.00004)
    q=np.random.default_rng(131)
    for x,y,h in [(-.025,.007,.00059),(.007,-.018,.00049),(.016,.013,.00038),
                  (-.0085,.0194,.00022),(.0084,-.019,.00022),(.028,-.003,.00025),(-.0231,.006,.00018)]:
        p=np.array([x,y,surface(np.hypot(x,y))+.000035])
        B.oval(p,up+polar(x*65)*.12,h,.44*h,dust,9,6,q.uniform(.42,.79))
    put(B.finish('酒面'),FAR)
wine()

def deskwood(i):
    m=M('旧案 · %02d'%i)
    fibres=m.noise(196,(.088,1.,1.4),d=4,dist=.35,loc=(.5*i,1.5*i,.01*i))
    spring=m.noise(56,(.115,.96,1.3),d=5,dist=.59,loc=(.1*i,1.35*i,0.))
    wear=m.noise(21,(.68,1.,1.2),d=5,dist=.71)
    pours=m.noise(1127,(.17,1.,1.4),d=3,dist=.27)
    v=m.add(m.mul(.40,spring),m.add(m.mul(.34,fibres),m.mul(.26,wear)))
    c=m.ramp(v,(.26,(.009,.007,.007)),(.47,(.037,.027,.024)),(.676,(.109,.075,.063)),
               (.79,(.154,.115,.092)))
    c=m.mix(m.mul(m.step(pours,.63,.78),.58),c,(.015,.011,.01))
    c=m.mix(m.mul(.28,m.step(wear,.54,.73)),c,(.082,.073,.070))
    polished=m.add(m.mul(.71,wear),m.mul(.29,fibres))
    normal=m.bump(m.add(m.add(fibres,m.mul(.67,pours)),m.mul(.48,spring)),.36,.00051)
    return m.out(m.bsdf(c,m.step(polished,.32,.67,.59,.345),normal,.225))

def block(c,d,mat,w=.001,name='窗',yaw=0.):
    B=Bag()
    B.box(c,d,yaw)
    return bevel(B.done(mat,False,name),w,3)
q=np.random.default_rng(437)
edges=[-.427,-.255,-.096,.066,.152,.288,.381]
for i,(a,b) in enumerate(zip(edges,edges[1:])):
    block((.198,(a+b)/2,-.018), (1.114+q.uniform(-.002,.002),b-a-.00058,.036),
          deskwood(i),.00112,'榆木 · 案板')
# Short rubbed streaks and old shallow cuts catch light selectively.
def marks():
    B=Skin()
    g=np.random.default_rng(16)
    pale=plain('露木',(.043,.03,.022),(.139,.091,.066),310,.63,.16,.00013)
    dark=plain('积墨',(.007,.005,.004),(.037,.027,.022),310,.64,.19,.00009)
    for _ in range(158):
        p=np.array([g.uniform(-.26,.29),g.uniform(-.117,.383),.000012])
        d=g.normal(0,.082) if g.random()<.8 else g.uniform(-1.4,1.4)
        l=g.uniform(.006,.049)
        w=g.uniform(.00004,.00023)
        u=np.linspace(0,1,13)[:,None]
        rib=l*u*polar(d)+p+np.sin(pi*u)*g.normal(0,.00032)*polar(d+.5*pi)
        if np.min(np.abs(rib[:,1,None]-edges))<.0014: continue
        size=w*(.09+np.sin(pi*u)**.66)*g.uniform(.44,1.22,(13,1))
        B.patch(np.stack([rib-size*polar(d+.5*pi),rib+size*polar(d+.5*pi)],1),pale if g.random()<.43 else dark)
    put(B.finish('顺木理的旧痕'),(0,0,0))
marks()
frame=wood('乌木窗槅',(.009,.006,.004),(.034,.021,.016),2,14.,.59,.26)
block((.198,.3935,-.017), (1.115,.025,.041),frame,.002)
# The top clears the side sill. Pegged aprons sit between the four legs.
for x in (-.310,.706):
    for y in (-.376,.344):
        block((x,y,-.408),(.056,.056,.744),frame,.003,'案足')
    block((x,-.016,-.075),(.030,.666,.078),frame,.002,'牙条')
    block((x,-.016,-.578),(.029,.67,.043),frame,.002,'横枨')
for y in (-.376,.344):
    block((.198,y,-.075),(.963,.031,.078),frame,.002,'长牙条')
block((.198,-.016,-.793),(2.50,2.10,.026),frame,.002,'室内地面')
block((0,.46,.016), (2.20,.106,.074),frame,.004,'窗槛')
block((0,.421,.058), (2.20,.024,.017),frame,.0016)
for x in [-.984,-.825,-.701,-.585,-.477,-.429,-.398,.037,.225,.291,.416,.52,.655,.72,.86]:
    block((x,.453,.65),(.015,.021,1.2),frame,.0012)
for z in [.116,.151,.35,.67,.718,1.12]:
    block((-.691,.453,z),(.594,.022,.013),frame,.001)
# The lower open bay lies behind the bend. The transom clears the leaves.
for z in [.352,.671,.719,1.12]:
    block((-.1805,.453,z),(.435,.022,.013),frame,.001)
for x in [-.302,-.175]:
    block((x,.453,.80),(.014,.020,.898),frame,.0012)
block((.65,.46,.62),(.786,.095,1.3),frame,.004)
block((-.988,.45,.62),(.067,.08,1.32),frame,.003)

# ---- Light arriving through the open bay
def outside():
    # A few out-of-focus shoots rising past the sill, lit by the same sky.
    g=np.random.default_rng(111)
    B=Skin()
    willow=plain('窗外细枝',(.003,.008,.006),(.009,.019,.019),83,.67,.26,.00032)
    for x,y,h,lean in [(.66,1.20,.67,-.458),(.22,1.31,.29,-.38),(-.31,1.06,.22,.16),(.56,1.24,.27,-.24)]:
        t=np.linspace(0,1,23)
        r=np.stack([x+lean*t+.017*np.sin(5*t),y+.07*t,-.29+h*t+.025*np.sin(4*t)],1)
        B.rod(r,np.linspace(.005,.001,23),willow)
        for i in range(5,22,3):
            d=g.choice([-1,1])
            v=np.array([g.uniform(.067,.191)*d,g.uniform(-.036,.047),g.uniform(.05,.146)])
            B.rod([r[i],r[i]+v],np.array([.002,.00062]),willow)
            for j in range(2,8):
                w=v*float(j/7)+r[i]
                k=polar(g.uniform(-.65,.81))*g.choice([-1.,1.])
                t=np.linspace(0.,1.,10)[:,None]
                a=t*g.uniform(.059,.137)
                b=w+a*k+up*(.026*np.sin(t*pi)-g.uniform(.036,.125)*t)
                c=np.sin(pi*t)*g.uniform(.004,.013)*unit(np.cross(k,[0,1,.4]))
                B.patch(np.stack([b-c,b+c],1),willow)
    put(B.finish('窗外'),(0,0,0))
outside()
def sky():
    w=bpy.data.worlds.new('云隙')
    w.use_nodes=True
    S.world=w
    m=M('夜')
    m.N,m.L=w.node_tree.nodes,w.node_tree.links
    m.N.clear()
    x,y,z=m.xyz('Generated')
    cloud=m.noise(8.,(1.,1.,4.),4,'Generated',.47)
    tint=m.mix(m.step(z,-.12,.43),(.031,.064,.108),(.011,.03,.059))
    tint=m.mix(m.mul(m.step(cloud,.37,.66),.43),tint,(.075,.131,.18))
    val=m.val('night',.74)
    bg=m.n('Background',{0:tint,1:val})
    m.L.new(bg.outputs[0],m.n('OutputWorld').inputs[0])
    w.cycles.sampling_method='NONE'
    return val
NIGHT=sky()
def break_in_cloud():
    # A distant disk occluded by a scudding bank of cloud. It is sampled
    # in reflections. The sun supplies its direct lighting separately.
    m=M('云中满月')
    x,y,z=m.xyz()
    d=mag(m,x,z)
    disk=m.step(d,.01685,.01565)
    # A single circular disc. A separate soft, irregular cloud front
    # travels across it after the rack has found the undisturbed cup.
    shadow=m.val('cloud edge',-.043)
    phase=m.val('through cloud',1.)
    mist=m.noise(34.,(1.,1.,1.3),d=4,dist=.45)
    edge=m.add(m.add(x,m.mul(.37,z)),m.mul(m.sub(mist,.5),.024))
    opening=m.step(m.sub(edge,shadow),-.006,.005)
    silver=m.mul(disk,m.add(.12,m.mul(1.61,opening)))
    halo=m.mul(.105,m.step(d,.050,.011))
    k=m.mul(m.add(halo,silver),phase)
    glow=m.n('Emission',{0:(.72,.887,1.),1:k}).outputs[0]
    sh=m.n('AddShader',{0:m.n('BsdfTransparent').outputs[0],1:glow}).outputs[0]
    me=mesh([(-.103,0,-.103),(.103,0,-.103),(.103,0,.103),(-.103,0,.103)],[(0,1,2,3)],m.out(sh),name='窗外月色')
    me.location=FAR+np.array([-.045,1.,.245])*6.+.032*up
    me.scale=(6.,6.,6.)
    me.visible_camera=False
    me.visible_diffuse=False
    me.visible_shadow=False
    return phase,shadow
DISC,CLOUD_EDGE=break_in_cloud()
MOON=light('SUN',(-.96,-.57,1.21),(0,0,0),2.4,(.484,.684,1.),.018,'疏棂')
MOON.visible_glossy=False
SKY=light('AREA',(-.295,.276,.38),(-.025,.04,0),1.9,(.48,.685,1.),.59,'天光')
RETURN=light('AREA',(.115,-.287,.256),(-.035,.03,.085),.37,(.756,.814,1.),.32,'案前反光')
BAY=light('AREA',(-.18,.382,.232),(0.,.061,.012),.97,(.56,.742,1.),.52,'窗外',shape='RECTANGLE',size_y=.205)
# A high, long break in the cloud, reflected at grazing incidence.
THREAD=light('AREA',(.083,.383,.246),(.118,.218,.032),.26,(.661,.814,1.),.56,'流光',shape='RECTANGLE',size_y=.027)
THREAD.visible_diffuse=False
RETURN.visible_glossy=False

# The side of the same opening returns around the corner of the desk.
for y in [-.465,-.38,-.293,-.198,-.17,-.012,.043,.072,.150,.221,.306,.343,.419]:
    block((-.388,y,.57),(.020,.0195,1.17),frame,.0013)
for z in [.087,.176,.275,.303,.396,.558,.706,.741,.847]:
    block((-.388,-.013,z),(.019,.937,.018),frame,.001)
block((-.388,-.013,.002),(.049,.942,.122),frame,.0027)
block((-.388,-.013,-.4195),(.052,.942,.721),frame,.002,'窗下墙')
block((0,.46,-.4005),(2.20,.097,.759),frame,.002,'窗下墙')
block((-.388,-.013,1.167),(.047,.942,.060),frame,.002,'窗楣')
block((0,.453,1.25),(2.20,.047,.068),frame,.002,'窗楣')
def setup(f):
    t0=time.perf_counter()
    cloud=e5(126.,172.,f)
    dim=e(136.,176.,f)
    MOON.data.angle=.010+.156*e(124.,161.,f)
    MOON.data.energy=3.96*(1.-cloud)
    SKY.data.energy=.657*(1.-.987*dim)
    BAY.data.energy=.43*(1.-.992*dim)
    RETURN.data.energy=.756*(1.-.986*dim)
    THREAD.data.energy=.065*(1.-dim)
    # The near side of the foot is in the peony's penumbra at the join.
    if f<13:
        shade=1.-e5(1,13,f)
        MOON.data.energy-=2.61*shade
        SKY.data.energy-=.297*shade
        RETURN.data.energy-=.346*shade
    STRAND.default_value=.47+1.27*e(137.,172.,f)
    NIGHT.default_value=.55*(1.-.925*dim)
    CLOUD_EDGE.default_value=-.035+.068*e(139.,161.,f)
    DISC.default_value=1.-e(137.,165.,f)
    print('setup(%d) %.5fs'%(f,time.perf_counter()-t0),flush=True)

# ---- The dolly slips around the first foot ring and into the opening.
K=[(-.18,.064,-.447,.106, -.043,.015,.093, 39.7,.48,8.7),
   (.97,.056,-.403,.132, -.032,.013,.0935, 38.,.425,7.95),
   (1.88,.048,-.340,.158, -.008,.000,.07, 44.6,.36,7.15),
   (2.45,.047,-.304,.176,  .005,.000,.058, 49.,.34,8.4),
   (3.18,.050,-.28,.184, .015,.000,.052, 51.,.334,7.1),
   (3.66,.055,-.272,.185, .023,.001,.052, 51.5,.329,6.3),
   (4.29,.067,-.256,.175, .049,.071,.042, 54.,.371,5.35),
   (5.25,.093,-.205,.139, .091,.202,.026, 62.,.44,12.6),
   (6.21,.123,-.153,.12, .098,.218,.0275, 68.,.385,15.4),
   (7.59,.143,-.106,.105, .098,.218,.038, 74.,.339,11.0)]
CAM=camera(K,N,sm=.234,shutter=.39)
# One lens path from the silk past the outside of the near bowl.
def lip_camera(o):
    S.frame_set(23)
    q1=o.rotation_quaternion.copy()
    pos=np.array(o.location)*1000
    focus=o.data.dof.focus_distance*1000
    target=pos-np.array(q1@Vector((0,0,focus)))
    w=focus*36/o.data.lens
    z=Quaternion((0,0,1),.21)
    marks=[(-17,-144,-22,1.,90,61,26),(-11,-100,-23,1.,71,61,26),
           (-7,-57,-23,1.1,50,64,46),(-5,-34,-21,4.6,40,65,56),
           (-3,-11,-30,14.,26,66,67),(-1,-2.2,-38.5,20.15,15.6,66,68),
           (1,2.9,-41.6,23.7,16.4,66,68),(3,7,-44,28.,30,65,46),
           (5,10,-43,34.,46,63,32),(8,10,-17,57.,99,58,23),
           (12,0,1,83.,194,49,14),(17,-9,5,92.,324,41,9.5),
           (23,*(z.inverted()@Vector(target)),w,o.data.lens,o.data.dof.aperture_fstop)]
    return q1,z,marks

def lift(f,info):
    q1,z,marks=info
    x,y,h,w,lens,stop=rail(f,marks)
    old=Quaternion((1,0,0),-16.5/25.5) @ Quaternion((0,0,1),-.303) @ Quaternion((1,0,0),.91) @ Quaternion((0,0,1),-.093)
    q0=Quaternion((0,0,1),.51) @ old.slerp(Quaternion((0,0,1),-.17) @ Quaternion((1,0,0),.433) @ Quaternion((0,0,1),-.16),.56)
    v=rail(f,[(-110,-.016),(-108,0.),(-102,.048),(-12,.795),(-5,.85),(-4,.858),(3,.944),(5,.959),(17,1.),(23,1.)])[0]
    a=q0.slerp(q1,max(0.,min(1.,v)))
    return z@Vector((x,y,h)),a,w,lens,stop

def lip_key(f,p):
    t,a,w,lens,stop=p
    d=w*lens/36
    c=CAM.data
    CAM.location=(Vector(t)+a@Vector((0,0,d)))*.001
    CAM.rotation_quaternion=a
    c.lens=lens
    c.dof.focus_distance=d*.001
    c.dof.aperture_fstop=stop
    for ob,key in ((CAM,'location'),(CAM,'rotation_quaternion'),(c,'lens'),(c.dof,'focus_distance'),(c.dof,'aperture_fstop')):
        ob.keyframe_insert(key,frame=f)
info=lip_camera(CAM)
if not bridge:
    for f in range(-3,23): lip_key(f,lift(f,info))

S.frame_start,S.frame_end,S.render.fps=0,N-1,FPS
S.cycles.diffuse_bounces=2
S.cycles.glossy_bounces=2
S.cycles.transmission_bounces=2
S.cycles.volume_bounces=0
print('Total vertices',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),flush=True)
if not bridge: run(setup,expo=.39,glare=.115,bounces=4,clamp=2.85)
