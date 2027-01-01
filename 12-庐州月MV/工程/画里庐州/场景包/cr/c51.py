"""晨河  |  245.80 s · 0..241 @ 24 fps, metres
blender -b -t 2 -P c51.py -- OUTDIR 480 8 65,89,110,124,132,143 CPU
One continuous camera. The bridge and the figures are visible in the water
only. Requires lib.py, ye.py and renying.py in this directory.
"""
import os
base = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(base,'lib.py'),encoding='utf-8').read())
TS = 1.13          # the whole take a little quicker, so that it ends on the empty river before the song does
N = 242
OUT = os.path.abspath(OUT)
FOG = (.65,.645,.546)
FK,FLOW,FH = .0052,2.3,2.7
exec(open(os.path.join(base,'ye.py'),encoding='utf-8').read())

# c10's Paeonia lactiflora, grown from the same profiles and seeds. Keep
# the botany here so that running the shot never builds the night set.
from math import pi, tau, sin, cos, exp, radians
up = np.array((0., 0., 1.))

def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1.e-12)

def polar(a):
    return np.array([cos(a), sin(a), 0.])

# All parts of a flowering shoot share an origin. Pack many small UV surfaces
# into one datablock, keeping each lamina a separate, two-sided island.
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

def petal_silk():
    m = M('胭脂 · carmine in pleated silk')
    u,v,_ = m.xyz('UV')
    island = m.n('NewGeometry').outputs['Random Per Island']
    plant = m.n('ObjectInfo').outputs['Random']
    t = m.noise(51,d=4,dist=.45)
    # Long splits in the wash run up from the claw and fork on the blade.
    spine = m.add(m.mul(v,m.add(.53,m.mul(.47,u))),m.mul(t,.054))
    co = m.n('CombineXYZ',{0:m.mul(u,2.8),1:m.mul(spine,19.),2:m.mul(island,15)}).outputs[0]
    stria = m.n('TexNoise',{'Vector':co,'Scale':1.,'Detail':3.4,'Roughness':.59}).outputs[0]
    vein = m.step(stria,.53,.70)
    # The main vascular bundles diverge and divide towards the rim. Their
    # relief and pigment follow the UVs, even as a loose petal turns over.
    fork = m.mul(m.step(u,.31,.89),m.mt('SINE',m.add(m.mul(v,11.),island)))
    track = m.add(m.mul(spine,23.),m.add(m.mul(fork,.7),m.mul(island,12.)))
    line = m.step(m.mt('ABSOLUTE',m.mt('SINE',track)),.29,.035)
    line = m.mul(line,m.mul(m.step(u,.14,.39),m.step(u,1.,.74)))
    dye = m.add(m.add(m.mul(u,.64),m.mul(island,.22)),m.add(m.mul(plant,.16),m.mul(m.sub(t,.5),.23)))
    c = m.ramp(dye,(.04,(.063,.004,.007)),(.39,(.192,.009,.019)),
               (.64,(.332,.023,.035)),(.86,(.448,.051,.066)),(1.,(.59,.105,.116)))
    c = m.mix(m.mul(vein,.46),c,(.106,.004,.013))
    c = m.mix(m.mul(m.step(stria,.37,.21),.32),c,(.59,.135,.133))
    c = m.mix(m.mul(.21,m.step(plant,.14,.86)),c,(.165,.014,.025))
    c = m.mix(m.mul(.20,line),c,(.63,.101,.114))
    tip = m.step(m.add(u,m.mul(m.sub(t,.5),.09)),.898,1.03)
    c = m.mix(m.mul(tip,.42),c,(.72,.202,.195))
    bump = m.bump(m.add(m.mul(.28,line),m.add(stria,m.mul(m.noise(1040,d=2),.34))),.27,.00023)
    # Pigment is varied by shoot, but the ribs, folds and dark claw survive
    # even on the very pale flowers. Their edges carry the transmitted sun.
    family = m.n('SeparateColor',{0:m.n('ObjectInfo').outputs['Color']}).outputs[0]
    blush = m.step(family,.12,.55)
    pale = m.step(family,.60,.94)
    wash = m.ramp(dye,(.0,(.169,.022,.022)),(.46,(.463,.156,.130)),(1.,(.947,.605,.503)))
    milk = m.ramp(dye,(.0,(.28,.132,.044)),(.47,(.69,.515,.343)),(1.,(.957,.886,.763)))
    ivory = m.mix(pale,wash,milk)
    ivory = m.mix(m.mul(.21,vein),ivory,(.50,.292,.201))
    c = m.mix(blush,c,ivory)
    tr = m.mix(.41,c,m.mix(blush,(.66,.066,.057),ivory))
    sh = thin(m,c,tr,bump,m.add(.19,m.mul(u,.32)),.446,.29)
    return m.out(air(m,sh,FOG,.013,1.2,.5,.80))

PETAL = petal_silk()
FIL = plain('silk filaments',(.41,.125,.016),(.93,.57,.121),160,.53,.13,.0001)
GOLD = plain('saffron pollen',(.59,.205,.01),(.99,.66,.102),560,.57,.4,.00017)
OVARY = plain('seed vessels',(.065,.098,.026),(.36,.44,.134),115,.57,.2,.00014)
STYLE = plain('folded stigmas',(.28,.019,.025),(.70,.156,.14),273,.5,.19,.00009)
CALYX = plain('leathery sepals',(.011,.027,.010),(.095,.137,.027),95,.49,.23,.00029)
STEM = wood('wine green stems',(.024,.040,.009),(.122,.152,.036),2,95,.57,.20, (.087,.036,.022))

# Dimensions in units of one flower radius. A cubic Bezier describes the
# midrib in a radial section. Each obovate petal has its own pair of shoulders,
# an uneven notched margin, a fluted blade and a twist about that rib.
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

def flower(seed,kind,rich=True):
    q = np.random.default_rng(seed)
    B = Skin()
    opened,frill,scale = kind
    bud = opened<.18
    half = opened<.59
    # All cohorts have different profiles, counts and divergence offsets.
    # In the double forms, the innermost organs are narrow petaloids.
    if bud:
        rows = [(5,.198,[(.033,.014),(.37,.0),(.39,.44),(.052,.536)]),
                (5,.17,[(.019,.018),(.312,.06),(.31,.48),(.016,.54)]),
                (4,.123,[(.017,.022),(.188,.11),(.21,.467),(.01,.521)])]
    else:
        rows = []
        def row(n,w,openp,closed):
            rows.append((n,w,np.array(openp)*opened+np.array(closed)*(1.-opened)))
        row(q.integers(6,9),.493,[(.07,.016),(.56,-.105),(.87,.072),(1.008,.265)],
                                 [(.06,.012),(.58,.008),(.73,.39),(.448,.748)])
        row(q.integers(7,10),.438,[(.061,.028),(.48,.015),(.825,.119),(.88,.433)],
                                  [(.056,.026),(.51,.042),(.60,.56),(.322,.802)])
        row(q.integers(7,10),.364,[(.065,.049),(.37,.034),(.59,.266),(.706,.55)],
                                  [(.05,.028),(.42,.059),(.49,.60),(.188,.787)])
        row(q.integers(8,12),.276,[(.062,.057),(.26,.049),(.516,.414),(.522,.53)],
                                   [(.037,.045),(.31,.11),(.36,.57),(.134,.76)])
        row(q.integers(9,14),.192,[(.046,.06),(.214,.09),(.345,.355),(.377,.47)],
                                  [(.045,.051),(.24,.152),(.26,.58),(.066,.758)])
        if frill>1. or half:
            row(q.integers(10,15),.134,[(.058,.06),(.154,.173),(.249,.415),(.26,.50)],
                                       [(.046,.05),(.193,.161),(.144,.595),(.038,.731)])
        if frill>1.18 and not half:
            row(9,.114,[(.028,.079),(.073,.224),(.193,.42),(.117,.536)],
                       [(.028,.079),(.073,.224),(.193,.42),(.117,.536)])
    guards = []
    for i,(n,w,rib) in enumerate(rows):
        start = q.uniform(0,tau)
        for j in range(n):
            if not rich and i>2 and j%2: continue
            a = start+tau*(j+q.uniform(-.14,.14))/n
            inn = i>=3
            res = ((20,39) if i<3 else (17,31)) if rich else ((7,10) if i<2 else (5,7))
            h = 0.24 if bud else (.56 if i<2 else .83)*frill
            V,uv = petal(q,a,rib,w,h,inn,res)
            V[...,2] *= q.uniform(.84,1.12) if not bud else 1.
            if not bud:
                shape = sin(seed*4.1+i*.87)
                V[...,2] += (shape*.048+.063*sin(2*a+seed))*uv[...,0]**2
                if i<2:
                    V[...,2] -= .136*max(.0,sin(3*a+seed))**2*uv[...,0]**6
            first = B.n
            B.patch(V,PETAL,uv)
            if rich and i<2 and not bud and (j+seed+i)%4==1:
                # A few small drops caught in the hollows of the guards.
                for r,k,l in [(.014,14,9+i*7),(.007,15,11+i*7),(.005,14,13+i*7)]:
                    norm = unit(np.cross(V[k+1,l]-V[k-1,l],V[k,l+1]-V[k,l-1]))
                    B.oval(V[k,l]+norm*.41*r,norm,r,r*.85,DEW,9,6)
            if rich and i<2 and not bud:
                # Tiny, irregular strings of rain caught by a scalloped rim.
                rq = np.random.default_rng(seed*713+i*47+j)
                if rq.random()<.79:
                    l = int(rq.integers(6,33))
                    for r,m in ((rq.uniform(.012,.021),l),(.007,l+2),(.0048,l-3)):
                        normal = unit(np.cross(V[-1,m]-V[-2,m],V[-1,m+1]-V[-1,m-1]))
                        B.oval(V[-1,m]+normal*.23*r,normal,r,.91*r,DEW,10,7)
                guards.append((first,B.n,a,i,j))
    if not half: stamens(B,q,opened,rich)
    B.oval([0,0,.036],up,.16,.088,CALYX,16,8)
    for i in range(6):
        a = tau*i/6 + q.uniform(-.20,.20)
        rib = [(.048,-.046),(.268,-.02),(.417,.292),(.165,.443)] if bud else [(.05,-.045),(.16,-.06),(.30,-.012),(.39,.08)]
        V,uv = petal(q,a,rib,.186 if bud else .149,.25,False,(11,15) if rich else (5,6))
        V[...,2] += .075*np.maximum(0.,1.-np.abs(uv[...,1])*3.)*uv[...,0]**7
        B.patch(V,CALYX,uv)
    # Radius is ten centimetres at full size.
    B.pts = [p*.103*scale for p in B.pts]
    me = B.finish('芍药 %d · %s'%(seed,'close' if rich else 'bank'))
    if rich: OUTER[me.name] = guards
    return me

KINDS = [(1.,.89,1.04),(.89,1.24,1.0),(.96,1.04,.93),(.72,1.23,.99),
         (.94,.75,1.09),(.99,1.17,.94),(.42,.82,.92),(.23,.77,.81),(.10,.62,.78),(.05,.6,.63)]
# ---- leaves and stems
def leaf_surface():
    m = M('羽叶 · divided leaf')
    u,v,_ = m.xyz('UV')
    k = m.n('NewGeometry').outputs['Random Per Island']
    noise = m.noise(39,d=3)
    value = m.add(m.mul(k,.39),m.add(m.mul(noise,.5),m.mul(u,.12)))
    c = m.ramp(value,(.14,(.004,.011,.004)),(.51,(.021,.061,.023)),(.91,(.063,.127,.036)))
    bronze = m.step(m.add(m.mul(k,.77),m.mul(noise,.29)),.58,.88)
    c = m.mix(m.mul(bronze,.88),c,m.ramp(value,(.3,(.046,.024,.008)),(.93,(.207,.095,.032))))
    av = m.mt('ABSOLUTE',v)
    rib = m.step(av,.042,.003)
    d = m.sub(u,m.mul(.153,m.mt('POWER',av,1.24)))
    veins = m.mt('ABSOLUTE',m.mt('SINE',m.add(m.mul(d,29.),m.mul(noise,.62))))
    twig = m.mul(m.step(veins,.175,.0),m.step(av,1.,.27))
    rib = m.add(rib,m.mul(twig,.39))
    c = m.mix(m.mul(rib,.52),c,(.14,.17,.052))
    h = m.bump(m.add(m.mul(rib,.62),m.noise(377,d=3)),.20,.00019)
    s = thin(m,c,m.mix(.39,c,m.mix(bronze,(.094,.174,.028),(.239,.079,.019))),h,.25,m.add(.23,m.mul(noise,.27)),.35)
    return m.out(air(m,s,FOG,.013,1.4,.6,.80))

LEAF = leaf_surface()
def dew_surface():
    m = M('露珠 · water')
    g = m.n('BsdfGlass',{'Color':(.96,.992,1.),'Roughness':.047,'IOR':1.334}).outputs[0]
    l = m.n('BsdfGlossy',{'Color':(.85,.917,1.),'Roughness':.046}).outputs[0]
    # Dawn sky in the wet margin. A small white sky return is reflected
    # at the top of each drop, fixed in the world as the blade moves.
    n = m.n('NewGeometry').outputs['Normal']
    z = m.n('SeparateXYZ',{0:n}).outputs[2]
    top = m.step(z,.47,.914)
    rim = m.mul(m.step(m.n('LayerWeight').outputs['Facing'],.31,.95),.45)
    edge = m.n('Emission',{0:(1.,.843,.551),1:m.add(m.mul(top,1.43),rim)}).outputs[0]
    dew = m.out(m.n('AddShader',{0:m.mixsh(.38,g,l),1:edge}).outputs[0])
    dew.cycles.emission_sampling = 'NONE'
    return dew
DEW = dew_surface()
OUTER = {}
FLOWERS = [flower(582+i*71,k) for i,k in enumerate(KINDS)]

def leaflets(B,q,p,a,L,rich,slope):
    # Lateral leaflets separate at the base. A few terminals have a pair
    # of deep, unequal lobes. The two halves fold together at the midrib.
    for j in (-1,1,0):
        size = L*q.uniform(.86,1.07)*(1 if j==0 else .77)
        d = a + j*q.uniform(.71,1.13)
        along,across = polar(d),polar(d+pi*.5)
        lobes = j==0 and q.random()<.49
        u,v = np.meshgrid(np.linspace(0,1,[6,9,16][rich]),np.linspace(-1,1,[3,5,9][rich]),indexing='ij')
        width = size*q.uniform(.142,.217)
        w = (.007+np.sin(pi*u**.84)**.92*(1.-.24*u))
        if lobes:
            w *= 1.0+.59*np.exp(-((u-.37)/.17)**2)-.38*np.exp(-((u-.57-.026*v)/.079)**2)
        y = width*(v*w+.16*np.sin(pi*u)*q.uniform(-1.,1.))
        x = size*(u+.045*v**2*w)
        tilt = slope+q.uniform(-.22,.17)
        turn = q.uniform(-.56,.56)+q.uniform(-.9,.9)*u
        h = size*(tilt*u-q.uniform(.24,.61)*u**2.55+.018*np.sin(5.4*u)*u)
        h += np.abs(y)*.183 + y*turn + .061*width*v*v*np.sin(16*u+d)*w
        g = p+x[...,None]*along+y[...,None]*across+h[...,None]*up
        B.patch(g,LEAF,np.stack([u,v],-1))
        if rich==2 and q.random()<.56:
            for _ in range(q.integers(1,5)):
                k,m = q.integers(3,13),q.integers(1,8)
                n = unit(np.cross(g[k+1,m]-g[k-1,m],g[k,m+1]-g[k,m-1]))
                r = q.uniform(.00048,.00260)
                B.oval(g[k,m]+.28*r*n,n,r,.79*r,DEW,9,6,.93)

def shoot(seed,rich,lean):
    q = np.random.default_rng(seed)
    B = Skin()
    bend = q.uniform(-.042,.042)
    def stem(t):
        return np.stack((lean*(.42*t+.58*t*t),bend*np.sin(pi*t),.56*t),-1)
    t = np.linspace(0.,1.,[7,11,17][rich])
    B.rod(stem(t),.0046-.00205*t,STEM,5+rich)
    for i,u in enumerate(np.linspace(.24,.823,[5,6,7][rich])):
        a = 2.39996*i + q.uniform(-.26,.26)+seed
        p = stem(u)
        L = q.uniform(.087,.132)*(1.-.39*u*u)
        d = polar(a)
        pt = p+d*L+up*L*q.uniform(.47,.94)
        B.rod([p,(pt+p)*.5+up*.007,pt],[.0019,.00158,.00112],STEM,4+rich)
        leaflets(B,q,pt,a,L*1.17,rich,q.uniform(.10,.61))
        if i< [2,4,5][rich]:
            for j in (-1,1):
                side = a+j*q.uniform(.91,1.39)
                start = p*.37+pt*.63
                end = start+polar(side)*(.52*L)+up*(.19*L)
                B.rod([start,end],[.0014,.00091],STEM,4+rich)
                leaflets(B,q,end,side,L*.91,rich,q.uniform(.04,.45))
    return B.finish('互生复叶 %d'%seed)

STALKS = [[shoot(12*i+level+25,level,.056) for i in range(6)] for level in range(3)]
SMALL = [flower(582+i*71,k,False) for i,k in enumerate(KINDS)]

# ---- Dawn. The sky, the mist over the water and the air in the valleys
# share a bearing. No screen-space sprite for the sun or its wake.
from math import atan2, tan, sqrt, degrees
def bearing(az,alt):
    a,b = radians(az),radians(alt)
    return (sin(a)*cos(b),cos(a)*cos(b),sin(b))
SUN_DIR = bearing(5.45,3.17)

def sky():
    w = bpy.data.worlds.new('初阳')
    S.world = w
    w.use_nodes = True
    m = M('dawn tools')
    m.N,m.L = w.node_tree.nodes,w.node_tree.links
    m.N.clear()
    coord = m.co('Generated')
    x,y,z = m.xyz('Generated')
    d = m.n('VectorMath',{0:coord,1:SUN_DIR},operation='DISTANCE').outputs['Value']
    mist = m.noise(3.5,(1.4,1.,8.5),5,'Generated',.28)
    cloud = m.noise(13.,(1.,1.,7.),4,'Generated',.18,loc=(0.,1.3,7.))
    colour = m.ramp(z,(.0,(.714,.755,.668)),(.074,(.151,.306,.376)),
                    (.16,(.103,.198,.278)),(.335,(.20,.318,.402)),(.65,(.113,.198,.266)))
    cloudiness = m.mul(.22,m.step(m.add(m.mul(mist,.70),m.mul(cloud,.30)),.36,.71))
    colour = m.mix(cloudiness,colour,(.838,.771,.663))
    feather = m.noise(6.4,(.96,1.,14.8),5,'Generated',.41,loc=(8.3,0.,11.))
    colour = m.mix(m.mul(.325,m.step(feather,.409,.709)),colour,(.916,.866,.778))
    lightwash = m.mt('EXPONENT',m.mul(d,-11.2))
    colour = m.mix(m.mul(lightwash,.93),colour,(2.02,1.199,.494))
    halo = m.mul(m.mt('EXPONENT',m.mul(d,-33.)),m.step(mist,.35,.73,1.,.41))
    colour = m.mix(halo,colour,(2.78,1.66,.733),'ADD')
    disc = m.mul(m.step(d,.00852,.0057),m.step(cloud,.27,.73,1.,.46))
    colour = m.mix(disc,colour,(10.,6.56,2.94),'ADD')
    # At high elevations a still blue sky behind the pale robes.
    direct = m.mix(m.step(z,-.34,.75),(.18,.182,.172),(.404,.51,.59))
    ray = m.n('LightPath').outputs
    sh = m.n('Background',{0:m.mix(m.add(ray['Is Camera Ray'],ray['Is Glossy Ray']),direct,colour)})
    m.L.new(sh.outputs[0],m.n('OutputWorld').inputs[0])
    w.cycles.sampling_method = 'NONE'

sky()
SUN = light('SUN',SUN_DIR,(0,0,0),3.18,(1.,.738,.474),.086,'低日')
SUN.visible_glossy = False
for loc,to,power,col,size in [
        ((-1.6,2.65,1.86),(-.1,.8,.51),79.,(1.,.712,.426),1.6),
        ((.54,-.884,1.63),(.1,1.,.45),54.,(.723,.808,1.),2.45),
        ((1.43,2.34,1.12),(-.1,.69,.5),19.,(1.,.859,.724),1.94)]:
    light('AREA',loc,to,power,col,size,'天光').visible_glossy = False

def mountain(name,k,low,base_c,lit_c):
    m = M(name)
    x,y,z = m.xyz('World')
    tex = m.noise(.071,(.9,1.,1.8),6,'World',.34)
    tex2 = m.noise(.019,(1.,1.,4.),5,'World')
    c = m.ramp(m.add(m.mul(.66,tex),m.mul(.34,tex2)),(.24,base_c),(.78,lit_c))
    a = m.mt('DIVIDE',x,y)
    delta = m.mt('ABSOLUTE',m.sub(a,.096))
    oblique = m.mt('EXPONENT',m.mul(delta,-8.))
    fog = m.mix(oblique,(.403,.523,.576),(1.19,.893,.551))
    depth = m.add(m.mul(y,k),m.mul(low,m.mt('EXPONENT',m.mul(z,-.65))))
    fogged = m.sub(1.,m.mt('EXPONENT',m.mul(depth,-1.)))
    sh = m.mixsh(fogged,m.bsdf(c,.9,spec=.07),m.n('Emission',{0:fog}).outputs[0])
    mat = m.out(sh)
    mat.cycles.emission_sampling = 'NONE'
    return mat

FAR = mountain('远岫',.0038,2.42,(.065,.112,.121),(.168,.204,.20))
MID = mountain('淡墨',.00415,1.42,(.027,.059,.062),(.090,.144,.110))
NEAR = mountain('洲头',.00295,1.04,(.025,.043,.039),(.104,.124,.062))
for mat,parts in [
    (FAR,[(-61,285,126,88,15.8,19),(1,297,124,79,13.,127),(75,315,145,91,16.8,83),
          (137,267,125,77,20.8,30),(-166,270,151,70,25.,154)]),
    (MID,[(-27,149,57,39,11.6,75),(-7,155,49,44,6.2,80),(39,178,65,49,9.3,29),
          (71,138,58,48,7.92,42),(-73,166,58,53,11.,119)]),
    (NEAR,[(-25,91,36,23,2.6,129),(36,99,39,25,3.46,146)])]:
    for h in parts:
        hill(*h,mat,n=138,rough=.64)

# Two low, wooded headlands. A long shoulder falls behind a shorter one,
# with a pale passage between. Each crest has a back and a near slope.
def headland(depth,profile,seed,material):
    X,T = np.meshgrid(np.linspace(-.74,.79,924),np.linspace(-1.,1.,36),indexing='ij')
    a = (X[:,0]+.186)/.439
    spine = prof(profile,14)
    z = np.interp(a,spine[:,0],spine[:,1])
    texture = (.29*fb(a*16.,seed,5,.64)+.12*fb(a*74.,seed+2,5,.54))
    ridge = (z+texture*ss(.2,2.6,z))[:,None]
    yy = depth+5.*fb(a*4.,seed+3,4)[:,None]+T*14.
    height = ridge*(1.-np.abs(T)**1.61)+.117*fb(X*67.+T*1.21,seed+4,4)-.084
    gridmesh(np.stack((X*yy,yy,height),-1),material,name='山脚伸进水里')

headland(107,[(-1.,3.2),(-.26,6.4),(-.095,4.33),(.022,4.58),(.117,3.59),
               (.19,2.44),(.28,2.67),(.385,1.48),(.548,.28),(.7,-.2),(2.,-1.)],35,NEAR)
headland(89,[(-1.,-1.),(.48,-.4),(.665,.35),(.774,1.19),(.842,1.07),
              (.93,2.22),(1.06,3.23),(1.25,2.68),(2.,2.3)],63,NEAR)

def vapour(y,height,seed):
    m = M('水烟')
    x,_,z = m.xyz('World')
    t = m.noise(.09,(1.,1.,6.),5,'World',.48,loc=(seed,0.,0.))
    drift = m.last.inputs['Location']
    a = m.step(m.add(m.mul(t,-height*1.34),z),-.22*height,.52*height,.48,0.)
    a = m.mul(a,m.mul(m.step(t,.32,.72),m.step(z,0.,.4*height)))
    sunward = m.mt('EXPONENT',m.mul(m.mt('ABSOLUTE',m.sub(x,.096*y)),-7.8/y))
    c = m.mix(sunward,(.723,.766,.768),(1.61,1.19,.702))
    mat = m.out(m.mixsh(a,m.n('BsdfTransparent').outputs[0],m.n('Emission',{0:c}).outputs[0]))
    mat.cycles.emission_sampling = 'NONE'
    X = np.linspace(-y,y,165)
    P = np.stack([X,y+np.sin(X*.46+seed)*2.3,.0*X],-1)
    o = gridmesh(np.stack([P-.06*up,P+2.1*height*up],1),mat)
    o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
    return drift,seed
VEILS = [vapour(27.,.56,9.),vapour(50.,1.24,72.),vapour(78.,2.05,118.),vapour(123.,3.,40.)]

# ---- Water. Persistent long crests, oblique secondary wave train, then
# a travelling belt of little capillaries crossing the slow drift.
def river():
    m = M('晨河')
    x,y,z = m.xyz('World')
    dis = m.n('CameraData').outputs['View Distance']
    wind = m.val('breath')
    when = m.val('time')
    maps = []
    def train(k,stretch,depth,turn,bias):
        h = m.noise(k,(1.,stretch,1.),depth,'World',.13,loc=(bias,0.,0.))
        m.last.inputs['Rotation'].default_value[2] = turn
        maps.append((m.last.inputs['Location'],bias))
        return h
    a = train(1.62,2.56,2.4,.17,5.)
    b = train(5.6,3.36,2.2,-.16,2.)
    c = train(14.3,4.26,1.75,.09,14.)
    d = train(29.,3.6,1.44,-.13,12.)
    front = m.add(m.mul(x,1.55),m.mul(y,.79))
    phase = m.sub(m.mul(when,3.9),front)
    gust = m.mul(wind,m.step(phase,20.,24.,.13,1.))
    chop = m.add(m.mul(.078,c),m.mul(.024,d))
    h = m.add(a,m.add(m.mul(b,.258),m.mul(chop,m.add(.46,m.mul(1.48,gust)))))
    strength = m.mul(m.step(dis,4.,64.,1.,.23),m.add(m.add(.144,m.mul(.493,m.step(when,8.1,9.44))),m.mul(gust,.86)))
    # Fine transverse cat's-paws cannot carry the full swell of the
    # mid-channel in the small lee of the bank. Keep a long oblique
    # wave and a little rough sky in that quieter lane. The first wind
    # crosses it too, and the original capillaries then take over.
    lull = m.mul(m.step(when,2.60,3.40),m.step(when,6.60,6.07))
    across = m.add(x,m.mul(m.sub(a,.5),.114))
    line = m.add(m.mul(when,.295),2.154)
    lee = m.mul(m.step(m.mt('ABSOLUTE',m.add(across,.051)),.356,.189),
                m.step(m.mt('ABSOLUTE',m.sub(y,line)),.328,.122))
    shelter = m.mul(lull,lee)
    strength = m.mul(strength,m.sub(1.,m.mul(.704,shelter)))
    nor = m.n('Bump',{'Height':h,'Strength':strength,'Distance':.0068}).outputs[0]
    fres = m.n('Fresnel',{'IOR':1.333,'Normal':nor}).outputs[0]
    reflect = m.add(.416,m.mul(.575,fres))
    spec = m.n('BsdfGlossy',{'Color':m.mix(reflect,(0.,0.,0.),(.916,.973,.98)),
                             'Roughness':m.add(m.add(.028,m.mul(shelter,0.0038)),m.mul(gust,.037)),'Normal':nor}).outputs[0]
    tint = m.mix(m.step(dis,.85,8.),(.038,.072,.076),(.126,.186,.190))
    glow = m.n('Emission',{0:tint,1:m.sub(1.,reflect)}).outputs[0]
    combined = m.n('AddShader',{0:spec,1:glow}).outputs[0]
    mist = m.step(dis,18.,150.,0.,.65)
    mat = m.out(m.mixsh(mist,combined,m.n('Emission',{0:(.786,.818,.76)}).outputs[0]))
    mat.cycles.emission_sampling = 'NONE'
    return mat,maps,wind,when

WATER,MAPS,WIND,WHEN = river()

def water_at(t):
    WIND.default_value = e5(6.06,7.12,t)*(1.-e5(7.54,9.21,t))
    WHEN.default_value = t
    for (node,seed),(dx,dy,dz) in zip(MAPS,[(-.031,.048,.012),(-.037,.125,.023),
                                             (-.048,.184,.029),(-.071,.242,.044)]):
        node.default_value = seed+dx*t,dy*t,dz*t
    for node,seed in VEILS: node.default_value = seed+.061*t,.012*t,0.


# ---- The centre of 赤阑桥. U is distance along the timber deck, V is
# across it. Obliquity lets two people abreast keep separate silhouettes.
ANGLE = radians(26.8)
U,V = polar(ANGLE),polar(ANGLE+pi/2)
O = np.array([0.,11.30,0.])
def deck(u):
    return .394+1.145*cos(pi*u/46.)
def bridge_point(u,v):
    return O+U*u+V*v+up*deck(u)

def reflection_only(obj):
    obj.visible_camera = False
    obj.visible_diffuse = obj.visible_transmission = False
    obj.visible_volume_scatter = False
    return obj

def bridge():
    def timber(name,dark,light,axis):
        m = M(name)
        st = [1.,1.,1.]
        st[axis] = .076
        grain = m.noise(11,st,d=4,dist=.52)
        age = m.noise(2.,d=3)
        var = m.n('NewGeometry').outputs['Random Per Island']
        c = m.ramp(m.add(m.mul(grain,.45),m.add(m.mul(.28,age),m.mul(.27,var))),
                   (.20,dark),(.78,light))
        sh = m.bsdf(c,.63,m.bump(grain,.39,.00094),.21)
        # Cool scattered light between the pier and its reflection.
        sh = m.mixsh(.29,sh,m.n('Emission',{0:(.24,.096,.055)}).outputs[0])
        # Ground fog cuts the very bottom of the pilings out of the
        # reflected view, feathering into the same sky as the water.
        low = m.step(m.xyz('World')[2],.16,1.51,1.,0.)
        return m.out(m.mixsh(low,sh,m.n('BsdfTransparent').outputs[0]))
    red = timber('漆阑 · 横',(.087,.012,.004),(.342,.085,.033),0)
    posts = timber('漆阑 · 柱',(.042,.008,.006),(.267,.057,.019),2)
    beam = timber('梁',(.037,.017,.012),(.143,.062,.024),0)
    pile = timber('桩',(.012,.010,.008),(.056,.038,.024),2)
    plank = timber('桥板',(.043,.027,.016),(.165,.079,.042),1)
    # The long bridge from 花浪/qiao.py and the painted c13 bridge.
    # Station zero is the crown of the existing walk. U, V and the top
    # of the boards remain in the original coordinate system of c51.
    X0,X1 = -19.5,19.5
    BAY,ROW = 1.525,3.05
    VRAIL = 1.08
    # A reflection at ankle height, viewed from below the deck. On the
    # far walk the ray to her hair crosses the front rail at 0.79-1.02 m.
    # Seat both balustrades low on the outside fascia in this view. A fixed
    # elevation for the whole shot; no moving posts or per-frame cut-outs.
    # The horizontal set-out, panel pattern and bud profile follow qiao.
    H = .632
    A,B,C,D,E,F,G = [Bag() for _ in range(7)]
    def pt(u,v,h):
        return (u,v,deck(u)+h)
    def lengthwise(bag,start,end,v,h,width,height):
        a,b = deck(start)+h,deck(end)+h
        bag.box(((start+end)*.5,v,(a+b)*.5),
                (math.hypot(end-start,b-a),width,height),0,atan2(b-a,end-start))
    # The board TOP is the datum of the soles (not the timber centre).
    # The dark bed under the joints is recessed, with no random lift.
    for u in np.arange(X0,X1-.0001,.24):
        lengthwise(B,u,min(X1,u+.215),0.,-.0375,2.30,.075)
        if u+.215<X1:
            lengthwise(C,u+.215,min(X1,u+.24),0.,-.016,2.29,.028)
    xp = np.arange(X0+1.20,X1,ROW)
    cuts = np.r_[X0,xp,X1]
    stations = np.linspace(X0,X1,90)
    head = [(0,-.012),(.072,-.012),(.076,0.),(.060,.016),(.052,.028),(.070,.050),
            (.080,.078),(.076,.108),(.056,.138),(.028,.158),(0,.164)]
    spindle = [(0,.63),(.052,.63),(.060,.665),(.036,.700),(.034,.745),
               (.058,.800),(.074,.845),(.060,.885),(0,.89)]
    for sign in (-1,1):
        v = sign*VRAIL
        E.tube([pt(u,sign*.95,-.17) for u in stations],.13,8)
        for u0,u1 in zip(cuts,cuts[1:]):
            lengthwise(C,u0+.006,u1-.006,sign*1.17,-.105,.070,.250)
        G.tube([pt(u,sign*1.17,.030) for u in stations],.036,8)
        posts_u = np.r_[np.arange(X0,X1-.07,BAY),X1-.07]
        for u in posts_u:
            width = .145 if u == posts_u[-1] else .138
            D.box(pt(u,v,.5*H),(width,width,1.06*H))
            F.lathe(np.array(head)*.84,pt(u,v,1.035*H),30)
        for h,r in ((.925,.053),(.625,.036),(.085,.048)):
            A.tube([pt(u,v,h*H) for u in stations],r,12)
        for u,end in zip(posts_u,posts_u[1:]):
            mid = .5*(u+end)
            k = (end-u)/BAY
            # Two full-height muntins, divided centre and the two pairs
            # of short horizontal bars. The turned stiles sit above them.
            def bar(a,h,b,z,r):
                A.tube([pt(mid+k*a,v,H*h),pt(mid+k*b,v,H*z)],r,8)
            for s in (-1,1):
                bar(s*.36,.10,s*.36,.61,.022)
                for h in (.27,.44):
                    bar(s*.7625,h,s*.36,h,.0185)
                F.lathe([(r,H*z) for r,z in spindle],pt(mid+k*s*.38,v,0.),22)
            bar(-.36,.355,.36,.355,.0185)
    for u in xp:
        h = deck(u)
        # The approaches fall towards the water. Keep the pegged ties
        # and their braces below the transverse beams at both ends.
        tie = min(.62,h-.76)
        for sign in (-1,1):
            e = sign*1.02
            E.tube([(u+.03,e*1.16,-1.4),(u+.02,e*1.10,.2),(u,e,h-.30)],
                   np.array([.172,.158,.134]),22)
            # Six-sided corbel on either side of the projecting crossbeam.
            poly = [(-.52,.075),(.52,.075),(.52,.02),(.34,-.075),(-.34,-.075),(-.52,.02)]
            vv = [(u+x,sign*.98+dy,h-.27+z) for dy in (-.08,.08) for x,z in poly]
            C.add(vv,[tuple(range(6)),tuple(range(11,5,-1))]+
                  [(j,j+6,(j+1)%6+6,(j+1)%6) for j in range(6)])
            E.tube([(u-.19,sign*1.13,tie),(u+.21,sign*1.13,tie)],.020,10)
        C.box((u,0.,h-.43),(.21,3.04,.20))
        C.box((u+.13,0.,tie),(.075,2.60,.15))
        # The c13 bracing is across the paired piles. Fit it to the local
        # freeboard so that its lower joint meets the tie below the cap.
        for sign in (-1,1):
            a = np.array([u+.13*sign,1.10*sign,tie+.10])
            b = np.array([u+.13*sign,-1.02*sign,h-.62])
            d = b-a
            C.box(.5*(a+b),(np.linalg.norm(d),.07,.125),atan2(d[1],d[0]),
                  atan2(d[2],abs(d[1])))
    group = []
    for bag,mat,smooth,name in [(A,red,False,'方心格扇'),(B,plank,False,'横铺桥板'),
                                (C,beam,False,'梁枋与托木'),(D,posts,False,'望柱'),
                                (E,pile,True,'成对木桩'),(F,posts,True,'莲苞柱头与净瓶'),
                                (G,red,False,'边沿')]:
        obj = reflection_only(bag.done(mat,smooth,name))
        obj.location = O
        obj.rotation_euler.z = ANGLE
        group.append(obj)
    return group
BRIDGE = bridge()

# ---- Two full, unmarked shapes, under the same sun as the flowers.
# No facial features or hands. The outer sleeves fall past the waist.
def silk(name,dark,pale):
    m = M(name)
    weave = m.noise(33,(1.,1.,.18),3,dist=.26)
    c = m.ramp(weave,(.22,dark),(.73,pale))
    # The lit side of fine cloth remains legible from behind.
    mat = m.out(m.mixsh(.51,m.bsdf(c,.82,spec=.14),
                        m.n('BsdfTranslucent',{'Color':pale}).outputs[0]))
    return mat
BLUE = silk('霜青布衫',(.415,.495,.467),(.799,.887,.858))
CREAM = silk('荼白衫裙',(.694,.464,.277),(.996,.817,.605))
TRIM = silk('素绦',(.154,.118,.076),(.344,.244,.176))
HAIR = plain('发髻',(.013,.011,.010),(.046,.026,.016),31.,.72,.12,.001)
INK = plain('布履',(.017,.011,.011),(.085,.063,.044),15.,.75,.13,.001)
def walker(female):
    mat = CREAM if female else BLUE
    stature = 1.614 if female else 1.764
    root = link(bpy.data.objects.new('她' if female else '他',None))
    root.rotation_euler.z = ANGLE
    root.scale = (stature,)*3
    def part(o,parent=root,loc=(0,0,0)):
        reflection_only(o)
        o.parent = parent
        o.location = loc
        return o
    upper = part(link(bpy.data.objects.new('肩',None)))
    trunk = Bag()
    # A fluted skirt, weighted train behind her heel, slight asymmetry at
    # the shoulder. All widths and heights in fractions of one stature.
    A = np.arange(36)[:,None]*tau/36
    profile = prof([(.159,.027),(.152,.078),(.128,.207),(.097,.405),(.071,.574),
                    (.082,.663),(.083,.741),(.083,.796),(.059,.83),(.032,.863)],4)
    r,z = profile.T
    t = np.maximum(1.-z/.635,0.)
    pleat = 1.+(.071+.069*t)*np.sin(10*A+.81*np.sin(z*5))+.044*np.sin(17*A-z)
    X = r*np.cos(A)*pleat-(.025 if female else .009)*t**1.7+.017*z
    Y = r*np.sin(A)*pleat*(1.0 if female else 1.06)
    Z = z+.006*np.sin(4*A+.81)*t
    P = np.stack([X,Y,Z],-1)
    trunk.grid(P,True)
    skirt = part(trunk.done(mat,True,'衣摆'),upper)
    G = Bag()
    G.lathe([(.069,.544),(.076,.545),(.077,.567),(.073,.572)],(.007,0.,0.),22,(1.07,1.05))
    G.lathe([(.052,.81),(.044,.851),(.032,.876),(.032,.909)],(.014,0.,0.),22)
    part(G.done(mat,True,'衣领'),upper)
    H = Bag()
    H.lathe(prof([(0.,-.059),(.033,-.051),(.049,-.027),(.053,.005),(.049,.038),
                  (.027,.057),(0.,.062)],4),(.018,0.,.927),22,(1.04,.94))
    if female:
        H.lathe(prof([(0.,-.032),(.023,-.022),(.029,.001),(.024,.024),(0.,.035)],4),
                (-.037,0.,.924),18,(1.13,1.))
    else:
        H.lathe([(.021,.972),(.032,.993),(.028,1.016),(.018,1.025),(0.,1.026)],
                (.004,0.,0.),16,(1.06,1.))
    head = part(H.done(HAIR,True,'低髻' if female else '束发'),upper,(.013,0.,.863))
    for vert in head.data.vertices:
        vert.co -= Vector((.013,0.,.863))
    sleeves,shoes = [],[]
    for side in (-1,1):
        sleeve = Bag()
        t = np.linspace(0.,1.,24)
        h = np.interp(t,[0.,.07,.22,.6,.87,.96,1.],[.004,.033,.047,.056,.065,.048,.004])
        ax = .004+.032*t**1.6-.034*np.sin(pi*t)
        ay = side*(.057+.039*t-.009*t**2)
        az = -.403*t if female else -.358*t
        B = np.arange(21)[:,None]*tau/21
        sleeve.grid(np.stack([ax+h*np.cos(B)*(1.+.04*np.sin(B*6+t*4)),
                              ay+.81*h*np.sin(B),az+.018*t*np.cos(B)],-1),True)
        arm = part(sleeve.done(mat,True,'垂袖'),upper,(.008,side*.021,.827))
        sleeves.append(arm)
        foot = Bag()
        foot.lathe([(.0,.0),(.032,.0),(.034,.013),(.028,.026),(.02,.038),(0.,.043)],
                   (0.,0.,0.),15,(2.11,.85))
        shoes.append(part(foot.done(INK,True,'履')))
    return root,upper,skirt,P,sleeves,shoes,head,stature

# Water throws diffuse light up into the sleeves under the balustrade.
RETURN = light('AREA',(.6,8.1,2.61),(.4,11.,2.36),363.,(1.,.834,.664),5.2,'river return')
RETURN.visible_glossy = False
MAN,WOMAN = walker(False),walker(True)
SPEED,STEP = .820,.496
def softplus(v,r=.13):
    if v<=-r: return 0.
    if v>=r: return v
    return (v+r)**2/(4.*r)
def passage(t,female):
    u = .297+SPEED*(t-5.0)
    if female: return u-.571
    return u-SPEED*(softplus(t-4.97)-softplus(t-5.51))

def walking(t,female,person):
    root,upper,skirt,P,sleeves,shoes,head,H = person
    u = passage(t,female)
    # At the wait u = .297 - .03*SPEED. Phase 1/2 means double
    # support, both soles on the bridge throughout the pause.
    stride = (u-(.297-.03*SPEED))/STEP+(.416 if female else .5)
    v = .393 if female else -.398
    v += .014*sin(stride*pi)
    root.location = bridge_point(u,v)
    ph = pi*stride
    upper.location.z = .009*(cos(ph)**2)
    pause = 0. if female else e(4.73,5.14,t)*(1.-e(5.39,5.83,t))
    upper.rotation_euler = (.014*sin(ph),.018+.010*sin(2.*ph)-.018*pause,.049*sin(ph-.1)+.084*pause)
    head.rotation_euler = (-.066*pause,.031+.034*pause,.183*pause)
    pos = []
    for i,(sleeve,shoe) in enumerate(zip(sleeves,shoes)):
        # Alternate contacts every .496 m of ground covered. The planted
        # foot holds one deck coordinate, including during the pause.
        n = 2*math.floor((stride-i+.5)/2.)+i
        s = stride-n
        swing = e(.5,1.5,s)
        dx = STEP*(n+2.*swing-stride)
        height = .056*sin(pi*min(1.,max(.0,s-.5)))**2
        shoe.location = ((dx+.033)/H,(i-.5)*.092,(deck(u+dx)-deck(u)+height)/H)
        shoe.rotation_euler.y = .14*sin(2.*pi*swing)
        sleeve.rotation_euler.y = (-.258 if female else -.29)*sin(ph-i*pi-.245)*(1.-.50*pause)
        pos.append(dx/H)
    Q = P.copy()
    weight = np.maximum(1.-P[...,2]/.54,0.)**1.56
    Q[...,0] += weight*(.38*(pos[0]+pos[1])+.29*(pos[1]-pos[0])*np.sin(np.arange(len(P))[:,None]*tau/len(P)))
    Q[...,2] += weight*.005*sin(ph-.44)
    setco(skirt,Q)


# ---- The figures return in the river. Measurements in deck space are in
# metres. Times below are *output frames*, after the original 1.13 retime.
# Keep the old, out-of-focus reflection through f54, where the red guard
# completely covers the pair. Only the water sees either set of meshes.
exec(open(os.path.join(base,'renying.py'),encoding='utf-8').read())
REF_BODY, REF_HEAD, REF_BUN = renying()
FIRST = 55

# Left and right landings. The second foot comes up SHORT to rest beside
# the planted one. It never swings through its partner to make a stop.
# Feet use a fixed v at each contact, including while the shoulders lean.
def trail(woman):
    if woman:
        approach = [(62,-1.618),(74,-1.154),(86,-.674),(98,-.170),
                    (109,.327),(119,.246)]
        apart,near = .389,.352
    else:
        approach = [(61,-1.141),(74,-.639),(87,-.133),(100,.397),(111,.309)]
        apart,near = -.395,-.367
    f0,x0 = approach[0]
    gap = 12 if woman else 13
    length = .464 if woman else .502
    path = [(f0+i*gap,x0+i*length) for i in range(-8,0)]+approach
    # The step off only starts under the crest, after the shared breath.
    # Keep both soles on their marks all the way through the head tilt.
    end = approach[-1][0]
    front = approach[-2][1]
    for i in range(12):
        path.append(((151 if woman else 150)+13*i,front+.376+i*(.456 if woman else .463)))
    track = []
    for j,(f,x) in enumerate(path):
        side = 1 if j%2==0 else -1
        y = apart+(near-apart)*e5(75,end,f)
        y += side*(.072 if woman else .084)
        track.append((f,x,y,side))
    return track

TRACKS = [trail(False),trail(True)]
def pelvis_path(woman):
    m = TRACKS[woman]
    out = []
    stop = 119 if woman else 111
    for k in range(1,len(m)):
        f,x,y,side = m[k]
        if f>stop and m[k-1][0]==stop:
            out.append((137 if woman else 136,*out[-1][1:]))
        mid = .5*(x+m[k-1][1])
        out.append((f,mid,.5*(y+m[k-1][2])))
    return out
PATHS = [pelvis_path(False),pelvis_path(True)]

def contact(f,woman):
    # Each interval starts with 2.0-2.5 frames of double support. The
    # trailing sole holds its deck coordinate, then rolls up and passes.
    marks = TRACKS[woman]
    j = next(i for i,m in enumerate(marks) if m[0]>f)-1
    start,x,y,side = marks[j]
    prev,px,py,_ = marks[j-1]
    end,nx,ny,_ = marks[j+1]
    if end-start>20:
        start = 137 if woman else 136
    p = max(0.,min(1.,(f-start)/(end-start)))
    a = max(0.,min(1.,(p-.16)/.84))
    swing = a*a*(3.-2.*a)
    step = min(1.,abs(nx-px)/.88)
    lift = sin(pi*a)**2
    # Toe trails the ankle in early swing, heel leads on landing.
    angle = (.22*sin(tau*a)+.083*lift)*step
    height = .076*lift*(.43+.57*step)
    step_u,step_v = px+(nx-px)*swing,py+(ny-py)*swing
    feet = [(x,y,0.,0.),(step_u,step_v,height,angle)]
    if side>0: feet.reverse()
    u,v = rail(f,PATHS[woman])
    # The pelvis crosses from one planted leg to the next. A smaller
    # opposite twist of the shoulders keeps the weight over the foot.
    weight = sin(pi*p)*(.5+.5*step)
    sway = side*weight
    u -= .009*sin(tau*p)*step
    v += (.032 if woman else .037)*sway
    rise = (.022 if woman else .025)*weight**2
    return u,v,rise,sway,feet

def section(poly,z):
    """Widths from the actual 3 curves of the bare place on the silk."""
    x0,z0 = poly.T
    x1,z1 = np.roll(poly,-1,axis=0).T
    a = []
    for h in z:
        h = np.clip(h,z0.min()+1.e-6,z0.max()-1.e-6)
        k = (z0>h)!=(z1>h)
        cut = x0[k]+(h-z0[k])*(x1[k]-x0[k])/(z1[k]-z0[k])
        a.append((.5*(cut.max()+cut.min()),.5*(cut.max()-cut.min())))
    return np.array(a).T

def textile(name,lo,hi,shade):
    m = M(name)
    t = m.noise(9.1,(1.,1.,.38),3,dist=.24)
    c = m.ramp(t,(.29,lo),(.73,hi))
    soft = m.mixsh(.34,m.bsdf(c,.84,spec=.105),
                   m.n('BsdfTranslucent',{'Color':hi}).outputs[0])
    # A small, even sky return fills the grooves of the cloth. Never an
    # outlined rim. The water and the rail still occlude the entire form.
    mat = m.out(m.mixsh(.22,soft,m.n('Emission',{0:shade}).outputs[0]))
    mat.cycles.emission_sampling = 'NONE'
    return mat

WASH = textile('青灰旧布',(.182,.238,.233),(.399,.493,.477),(.204,.259,.279))
SILK = textile('杏色旧绢',(.492,.315,.197),(.795,.646,.457),(.418,.324,.229))
# The person is seen obliquely from the water. A small open patch of
# warm silk under the sweep of the hair separates the nape from the gown.
# The cheek has no features. The hairline follows the sides of the skull.
def brushed():
    m = M('淡墨 · 髻')
    rim = m.step(m.n('LayerWeight',{0:.44}).outputs['Facing'],.15,.862)
    fibre = m.noise(19,(1.,1.,.63),2,dist=.24)
    k = m.add(m.mul(.58,rim),m.mul(.40,fibre))
    # A muted turn of reflected sky over the temple. No line art.
    x,_,z = m.xyz('Object')
    light = m.mul(m.step(x,-.022,.046),m.step(z,.083,.018))
    k = m.add(k,m.mul(.175,light))
    dye = m.mix(k,(.039,.038,.036),(.163,.150,.132))
    mat = m.out(m.mixsh(.26,m.bsdf(dye,.83,spec=.16),
                    m.n('Emission',{0:m.mix(k,(.047,.048,.046),(.145,.156,.148))}).outputs[0]))
    mat.cycles.emission_sampling = 'NONE'
    return mat
DARK = brushed()
NACRE = textile('颊与颈 · 旧绢',(.324,.209,.133),(.585,.417,.287),(.396,.279,.168))
COLLAR = textile('衣缘 · 鸦青',(.03,.039,.033),(.074,.086,.081),(.049,.058,.054))
BANDS = [textile('素带 · 青灰',(.098,.135,.133),(.179,.222,.21),(.129,.166,.16)),
         textile('素带 · 秋茶',(.225,.142,.083),(.398,.273,.181),(.227,.162,.11))]

def hairvolume(woman):
    # Revolve the head from the bridge painting into a shallow oval.
    # Both the cheek and the cap use these meridians. Sweep the cap up
    # the temple and over the crown. Its rear edge turns into a tucked
    # loop of hair, entirely attached to the occiput.
    a = (tau/40)*np.arange(40)[:,None]
    ca,sa = np.cos(a),np.sin(a)
    z0,z1 = REF_HEAD[:,1].min(),REF_HEAD[:,1].max()
    z = np.linspace(z0+.00001,z1-.00001,131)
    axis,width = section(REF_HEAD,z)
    t = .5-.5*np.cos(np.linspace(.002,pi-.002,32))[None]
    def volume(h,cap):
        cx,r = np.interp(h,z,axis),np.interp(h,z,width)
        jaw = ss(.93,.86,h)
        r *= (1.-.18*jaw)
        u = .975*cx+.009*jaw
        height = (h-.861)*(.955 if woman else .915)
        v = 0.*h
        if cap:
            r *= 1.068+.10*jaw
            u -= .0034
            height += -.001+.007*ss(.884,.991,h)+.002*ss(.959,.992,h)
            r *= 1.-.054*ss(.95,.991,h)
            # A narrower version of the painted knot. Press its inside
            # into the crown, leaving only the low outer sweep visible.
            knot = REF_BUN[:,1]
            k = .5*(knot.min()+knot.max())
            if woman:
                kh = (h-.895)/.62+k
                hs = np.linspace(knot.min(),knot.max(),75)
                _,rk = section(REF_BUN,hs)
                lobe = np.interp(kh,hs,rk,left=0.,right=0.)
                u -= .97*lobe*ss(-.405,-.94,ca)
                height -= .005*ss(.935,.90,h)*ss(-.25,-.83,ca)
            else:
                fold = ss(-.30,-.96,ca)*np.exp(-((h-.971)/.021)**2)*ss(z1,.977,h)
                u -= .003*fold
                height += .002*fold
        x = .985*u+ca*r*(.942 if woman else 1.015)
        y = v+sa*r*(.802 if woman else .865)
        return np.stack([x,y,height+.014*r*ca-.026*r*sa],-1)
    face = volume(z0+(z1-z0)*t,False)
    line = .867+.004*(1.+ca)+.059*ss(.086 if woman else .216,.81 if woman else .90,ca)
    line += .010*ss(-.76,-.31,ca)*ss(.37,-.016,ca)+.001*sa
    hair = volume(line+(z1-line)*t,True)
    hair[:,0] = .5*(hair[:,0]+hair[:,1])
    hair[:,0,:2] *= .87
    return face,hair

def throat(base,top):
    # The two ends stay inside the cloth and inside the jaw even while
    # she inclines. This keeps the nape continuous on the moving shoulder.
    t = np.linspace(0.,1.,13)[:,None]
    a = (tau/32)*np.arange(32)[:,None,None]
    mid = (1.-t)*base+t*top
    r = (.0235+.014*(1.-t)**4+.008*t**3)
    return mid+r*(np.cos(a)*[1.,0.,0.]+np.sin(a)*[0.,.95,0.])

def figure(woman):
    H = 1.616 if woman else 1.727
    cloth = SILK if woman else WASH
    root = link(bpy.data.objects.new('她 · 隔水' if woman else '他 · 隔水',None))
    root.rotation_euler.z = ANGLE
    root.scale = (H,)*3
    def bind(obj,parent=root):
        reflection_only(obj)
        obj.parent = parent
        return obj
    face,hair = hairvolume(woman)
    B = Bag()
    B.grid(hair,True)
    if not woman:
        # A short tied fold swept up from the back of the head.
        B.lathe([(.001,.091),(.015,.098),(.021,.113),(.020,.121),
                 (.013,.129),(.0001,.131)],(-.033,.002,0.),28,(1.12,.96))
    head = bind(B.done(DARK,True,'低髻 · 画中' if woman else '束发 · 向后'))
    A = Bag()
    A.grid(face,True)
    bind(A.done(NACRE,True,'颊侧'),head)
    A = Bag()
    A.grid(throat(np.array([.0,.0,.795]),np.array([.0,.0,.897])),True)
    neck = bind(A.done(NACRE,True,'颈后'))
    ang = np.arange(48)[:,None]*tau/48
    z = np.unique(np.r_[np.linspace(.024,.52,19),np.linspace(.54,.77,21),
                        .582,.586,.612,.627,.632,.779,.788,.797,.805,.811,
                        .816,.822,.831,.836,.841])
    ca,sa = np.cos(ang),np.sin(ang)
    def radius(rows):
        p = prof(rows,6)
        return np.interp(z,p[:,0],p[:,1])
    core = radius([(.02,.14),(.17,.123),(.36,.096),(.53,.084),(.611,.072),
                   (.71,.079),(.771,.082),(.8,.076),(.828,.056),(.851,.031),(.87,.025)])
    mid,edge = section(REF_BODY,z)
    train = ss(.58,.024,z)
    # The part outside the waist of the reference is the falling sleeve.
    # The ribcage, not that sleeve, defines the three-dimensional waist.
    if woman:
        rx = core+(np.minimum(edge,.155)-core)*ss(.49,.28,z)
        ry = core*(1.055+.09*ss(.64,.8,z))
        cx = mid*ss(.47,.13,z)*.76
    else:
        rx = core*(.94-.13*train)
        ry = core*(1.18+.192*ss(.65,.793,z)-.32*train)
        cx = .004+0.*z
    # Fitted shoulder yoke. The greatest width is across the back,
    # above the underarm. The outer edges round into the hanging sleeves.
    shoulder = ss(.618,.735,z)
    breadth = radius([(.615,.08),(.671,.095),(.713,.114),(.74,.122),
                      (.761,.123),(.779,.115),(.793,.103),(.805,.085),
                      (.816,.069),(.83,.054),(.841,.041)])
    depth = radius([(.62,.074),(.70,.081),(.747,.091),(.774,.091),
                    (.805,.082),(.816,.072),(.831,.057),(.841,.049)])
    rx = rx*(1.-shoulder)+shoulder*depth*(1.145 if woman else 1.091)
    ry = ry*(1.-shoulder)+shoulder*breadth*(1.094 if woman else 1.066)
    # Ease below the shoulder blades and draw in the sash. The binding
    # and neckband are sewn to the robe and use its live surface.
    waist = ss(.51,.581,z)*ss(.693,.632,z)
    ease = 1.-.064*waist
    ease += .047*ss(.582,.586,z)*ss(.632,.627,z)
    ease += .062*ss(.797,.805,z)*ss(.841,.831,z)
    crease = 1.+(1.-.66*waist-.41*shoulder)*((.048+.023*train)*np.sin(8*ang+.52*np.sin(z*4.6))+.023*np.sin(13*ang-2.51*z))
    X = cx+rx*ca*crease*ease
    Y = ry*sa*crease*ease
    Z = z+(.005*np.sin(3.*ang+.4)+.009*(1.+ca))*train**3
    Z += waist*(.007*sa-.004*ca)
    Z -= (.024*ss(-.41,.925,ca)+.005*sa+.006*ss(-.48,-.995,ca))*ss(.756,.825,z)+.013*ss(.663,.814,z)
    P = np.stack([X,Y,Z],-1)
    trunk = Bag()
    trunk.grid(P,True)
    robe = bind(trunk.done(cloth,True,'行裾' if woman else '直裰'))
    robe.data.materials.append(COLLAR)
    robe.data.materials.append(BANDS[woman])
    middle = (z[1:]+z[:-1])*.5
    material = np.where(middle>.797,1,np.where((middle>.582)&(middle<.632),2,0))
    robe.data.polygons.foreach_set('material_index',np.tile(material,len(ang)).astype('i'))
    robe.data.update()
    sleeves,soles = [],[]
    for side in (-1,1):
        A = Bag()
        r = np.arange(24)[:,None]*tau/24
        t = .5-.5*np.cos(np.linspace(.004,pi-.004,29))
        long = woman and side==-1
        length = (.462 if long else .288) if woman else (.374 if side<0 else .39)
        u = (t if long else t**1.15)
        depth = (.064 if long else .056) if woman else .064
        w = depth*np.sin(pi*(.71*t+.29*t**3))**.45
        w *= 1.+.26*t
        ax = ((-.070*t-.063*np.sin(.82*pi*t)) if long else
              (.108*t**1.58-.023*np.sin(pi*t)) if woman else
              ((.107 if side>0 else -.029)*t**1.72-.053*np.sin(pi*t)))
        ay = side*((.079 if woman else .083)+.032*np.sin(pi*t*.77)-.029*t**3)
        az = -.021-(length-.017)*u
        Q = np.stack([ax+w*np.cos(r)*(1.+.05*np.sin(5.*r+3.*t)),
                      ay+w*.739*np.sin(r),az+.54*w*np.cos(r)*t+.13*w*np.sin(r)],-1)
        A.grid(Q,True)
        sleeve = bind(A.done(cloth,True,'垂袖' if long else '袖'))
        sleeves.append((sleeve,Q,t))
        foot = Bag()
        foot.lathe([(.0,.0),(.031,.0),(.032,.011),(.027,.024),(.021,.032),(0.,.042)],
                   (.026,0.,0.),20,(2.12,.89))
        soles.append(bind(foot.done(INK,True,'贴桥布履')))
    return root,H,robe,P,sleeves,soles,head,neck

PAIR = [figure(False),figure(True)]

def act(f,woman):
    root,H,robe,P,sleeves,soles,head,neck = PAIR[woman]
    u,v,rise,weight,feet = contact(f,woman)
    # The last stride is smaller. She inclines before accelerating and
    # recovers over the supporting leg. He looks across while waiting.
    gait = 1.-e(104 if woman else 95,120 if woman else 112,f)+e(137,152,f)
    reach = e5(82,96,f)*(1.-e5(102,117,f)) if woman else 0.
    look = e5(99,114,f)*(1.-e5(132,150,f)) if not woman else 0.
    lean = e5(116,130,f)*(1.-e5(139,159,f)) if woman else 0.
    inhale = sin(.133*f+(.9 if woman else 2.32))
    dx = (feet[1][0]-feet[0][0])/.51
    twist = (.158 if woman else .191)*dx+.26*look-.20*lean
    back = .230 if woman else .094
    slope = (.016 if woman else .055)*gait+.048*reach-.022*look
    bend = .012 if woman else .062
    chest_x = .36*slope+.40*bend+.014*weight+.015*lean-.019*look
    chest_y = .021*weight-.020*lean+.016*look
    roll = -.042*weight+.036*lean-.024*look
    root.location = bridge_point(u,v)
    lift = rise/H
    breath = .0035*inhale
    # Head bends about the neck. Lean is towards the man across the
    # bridge (-v), also slightly forward. His spine has the older curve.
    hx = chest_x+.032*slope+.47*bend+.011*lean-.013*look
    hy = chest_y-.008*lean+.004*look
    head.location = hx,hy,.877+lift+breath-.008*reach-.006*lean-.009*look
    head.rotation_euler = (.012*weight+.209*lean-.099*look,
                           (.045 if woman else .092)+1.7*slope+.111*lean-.145*look,
                           twist*.7+.38*look-.158*lean+(.111 if woman else .157))
    # A side seam follows its own knee. The train moves through the
    # supporting leg and settles after it, rather than translating with
    # the waist or rotating the soles with the chest.
    old_u,old_v,_,lag,delayed = contact(f-2.65,woman)
    d0,d1 = ((p[0]-old_u)/H for p in delayed)
    left,right = ((p[0]-u)/H for p in feet)
    Q = P.copy()
    x,y,z = np.moveaxis(P,-1,0)
    above = ss(.45,.87,z)
    low = ss(.566,.022,z)
    train = ss(.34,.011,z)
    yoke = twist*above+back*ss(.55,.795,z)
    ca,sa = np.cos(yoke),np.sin(yoke)
    Q[...,0] = x*ca-y*sa+above*(chest_x+.50*bend*ss(.78,.87,z))
    Q[...,1] = y*ca+x*sa+above*chest_y
    Q[...,2] += ss(.02,.48,z)*lift+above*(breath+roll*y-slope*x)
    side = np.tanh(y*11.)
    front = np.tanh(x*12.)
    delta = .5*(d1-d0)
    folds = .5*(d0+d1)+delta*side
    slack = .5*(left+right)+.5*(right-left)*side
    ripple = np.sin(5.*np.arctan2(y,x)+6.*z+1.62*lag)
    knee = .070*np.exp(-((z-.272)/.137)**2)*(1.-abs(weight)*.42)
    trailing = ((.036 if woman else .024)*gait+.024*reach)
    Q[...,0] += low*(.68*folds+.22*slack+.010*ripple-.029*lag*side)
    Q[...,0] += train*(.41*abs(delta)*front-trailing*(1.-.42*front))
    Q[...,0] += knee*(.26+.75*np.maximum(0.,front))*(.72+.28*lag)
    Q[...,1] += low*(.015*ripple-.022*lag)+.15*train*(old_v-v)/H
    Q[...,2] += low*front*lag*.006+train*(.024*abs(delta)*front+.007*ripple)
    Q[...,2] += train*(.015*(1.-side)*delayed[0][2]+.015*(1.+side)*delayed[1][2])
    Q[...,2] = np.maximum(Q[...,2],.0075)
    setco(robe,Q)
    neck0 = Q[:,-1].mean(axis=0)-.029*up-.007*polar(twist)
    neck1 = np.array(head.location)+.025*up+.005*polar(twist)
    setco(neck,throat(neck0,neck1))
    # The upper seam moves on the current shoulder. The cuff hangs by
    # gravity from the elbow of 2.35 output frames earlier. The inner
    # arm gathers one sleeve, leaving her other sleeve below the waist.
    pu,pv,pr,plag,late = contact(f-2.35,woman)
    spread = (late[1][0]-late[0][0])/.51
    for i,((obj,G,t),shoe) in enumerate(zip(sleeves,soles)):
        s = 2*i-1
        line = (1.-t)*dx+t*spread
        sweep = -.5*s*line
        width = (.337 if i==0 else .182) if woman else .326
        swing = width*sweep
        Q = G.copy()
        l = G[...,0]+(.86*t+.14*t*t)*swing+.29*t*t*(pu-u)/H
        w = G[...,1]-.010*plag*t+.011*s*t*abs(spread)
        arm_angle = twist+back*ss(.79,.0,t)
        l += .38*bend*ss(.66,.0,t)
        Q[...,0] = chest_x+l*np.cos(arm_angle)-w*np.sin(arm_angle)
        Q[...,1] = chest_y+l*np.sin(arm_angle)+w*np.cos(arm_angle)
        Q[...,2] += .820+lift+breath+roll*w-slope*l
        Q[...,2] += t*(1.21*swing*swing+.23*(pr-rise)/H+.008*s*plag)
        setco(obj,Q)
        ax,ay,alt,angle = feet[i]
        # Tilt around the heel or toe, compensating for its offset so
        # even at takeoff the sole cannot penetrate the cambered deck.
        grade = atan2(deck(ax+.08)-deck(ax-.08),.16)
        tip = .026*math.sin(angle)+.068*abs(math.sin(angle))
        shoe.location = (ax-u)/H,(ay-v)/H,(deck(ax)-deck(u)+alt)/H+tip+.00035
        shoe.rotation_euler = (0.,angle-grade,s*.064)

# Preserve the originally rendered occluded lead-in exactly. The change
# of rigs takes place behind one opaque petal, never in a visible blend.
OLD_MESHES = [o for actor in (MAN,WOMAN) for o in actor[0].children_recursive if o.type=='MESH']
NEW_MESHES = [o for actor in PAIR for o in actor[0].children_recursive if o.type=='MESH']
def reflection_at(f,t):
    for o in OLD_MESHES: o.hide_render = f>=FIRST
    for o in NEW_MESHES: o.hide_render = f<FIRST
    if f<FIRST:
        walking(t,False,MAN)
        walking(t,True,WOMAN)
    else:
        act(f,False)
        act(f,True)


# ---- Bank. The shoal recedes on the right. Large plants are clustered
# further back. The leaning shoots at the very lip are rooted uphill.
def edge(x):
    return 1.275+.84*ss(-.115,-.63,x)+1.76*ss(-.48,-1.83,x)+.079*np.sin(7.1*x)
def soil(x,y):
    d = edge(x)-y
    return -.069+.183*ss(-.099,.174,d)+.051*ss(.24,1.21,d)+.017*np.cos(6.*x-3.*y)
EARTH = plain('潮土',(.014,.012,.006),(.081,.068,.032),9.,.81,.46,.007)
STONE = plain('青石',(.018,.024,.020),(.119,.118,.093),11.,.64,.58,.0048)
GRASS = leafy('岸芷',(.014,.026,.011),(.084,.119,.036),3.5,.32)
garden = np.random.default_rng(5127)
CROWNS,STEMS = [],[]
def bank():
    X,Y = np.meshgrid(np.linspace(-4.,3.,185),np.linspace(-1.6,4.48,157),indexing='ij')
    Z = soil(X,Y)+.016*fb(3.8*X+6.*Y,45,4)+.009*fb(7.*X-3.4*Y,61,4)
    gridmesh(np.stack([X,Y,Z],-1),EARTH)
    stones = Skin()
    sedges = [tuft(GRASS,17,.049,.225,.055,81+i,.0035,.73) for i in range(5)]
    q = np.random.default_rng(75)
    for i in range(162):
        x = q.uniform(-2.55,1.64)
        height = q.uniform(.019,.087)
        pos = np.array([x,edge(x)+q.uniform(-.104,.051),.021])
        stones.oval(pos,up+polar(x*17)*.47,1.4*height,height,STONE,10,7,q.uniform(.68,1.68))
        stones.pts[-1] = pos+(stones.pts[-1]-pos)*q.uniform(.82,1.15,(len(stones.pts[-1]),1))
        y = edge(x)-q.uniform(.053,.311)
        put(sedges[i%5],(x,y,soil(x,y)-.027),q.uniform(0,tau),q.uniform(.53,1.27))
    put(stones.finish('岸脚'),(0,0,0))

def plant(x,y,z,i,k,tilt,yaw,dye,level=2,root=None):
    CROWNS.append((x,y,z))
    if root is None:
        a = garden.uniform(.18,2.94)
        root = (x-.057*cos(a),y-.057*sin(a))
    rx,ry = root
    ry = min(ry,edge(rx)-.139)
    foot = (rx,ry,float(soil(rx,ry))-.029)
    length = math.hypot(x-rx,y-ry)
    a = atan2(y-ry,x-rx)
    stalk = put(STALKS[level][garden.integers(6)],foot,a,(length/.056,1.,(z-foot[2])/.56))
    if length>.086:
        stalk.data = shoot(410+len(CROWNS),level,length)
        stalk.scale.x = 1.
    head = put((FLOWERS if level==2 else SMALL)[i],(x,y,z),yaw,k,(tilt,0))
    head.color = (dye,.32,.12,1.)
    if level>0:
        pivot = link(bpy.data.objects.new('根',None))
        pivot.location = foot
        for obj in (stalk,head):
            obj.parent = pivot
            obj.location -= Vector(foot)
        STEMS.append((pivot,x,y,garden.uniform(0,tau),garden.uniform(.47,1.)))
    return head

def unfurl(bloom):
    # In the cool first frame the guard petals still cup the centre.
    # Each flexes about its own tangent at the claw. No scaling of the
    # corolla. The little drops are part of the same moving islands.
    guards = OUTER[bloom.data.name]
    bloom.data = bloom.data.copy()
    bloom.shape_key_add(name='全开')
    P = np.empty((len(bloom.data.vertices),3),'f')
    bloom.data.vertices.foreach_get('co',P.ravel())
    for group in range(3):
        Q = P.copy()
        for first,last,a,i,j in guards:
            if j%3!=group: continue
            radius = polar(a)
            L = P[first:last]@radius-.0062
            Z = P[first:last,2]-.002
            theta = (.291 if not i else .131)*(.83+.22*cos(3.2*a))*ss(.0,.053,L)
            Q[first:last] += np.outer(L*(np.cos(theta)-1.)-Z*np.sin(theta),radius)
            Q[first:last,2] += L*np.sin(theta)+Z*(np.cos(theta)-1.)
        shape = bloom.shape_key_add(name='含露 %d'%group,from_mix=False)
        shape.data.foreach_set('co',Q.ravel())
        for f in range(0,71,2):
            shape.value = 1.-e5(16.+3.8*group,54.+4.83*group,f)
            shape.keyframe_insert('value',frame=f)

def garden_set():
    bank()
    # The unbroken line of the dolly passes between these shoots.
    for mark in [
        (-.439,.148,.542,4,1.116,1.08,.52,.986),
        (-.098,.223,.559,1,1.02,.41,-.86,.01),
        (-.417,.312,.635,0,.98,.49,.75,.07),
        (-.303,.553,.493,4,1.0,.978,.77,.028),
        ( .031,.537,.627,2,1.06,.75,-.57,.53),
        (-.443,.691,.643,3,.96,.98,-.16,.55),
        (-.197,.812,.490,8,1.03,.372,.14,.06),
        ( .075,.811,.532,1,1.06,.95,-.77,.02),
        (-.284,.954,.598,5,1.09,.73,.86,.018),
        (-.406,1.151,.669,2,1.01,.52,.19,.83),
        ( .155,1.077,.617,0,.98,.82,-.42,.97),
        ( .258,1.228,.520,6,.87,.83,-.22,.008),
        (-.237,1.196,.468,7,.94,.44,.42,.046),
        (-.326,1.421,.641,1,1.04,.712,.55,.09),
        (-.267,1.610,.478,5,.87,.98,.51,.59),
        (-.492,1.693,.529,4,.93,.74,-.09,.041),
        (-.510,1.942,.434,0,.88,.99,1.19,.001),
        ( .216,1.416,.524,5,1.08,.68,-.56,.024),
        ( .230,1.586,.636,8,1.15,.42,-.84,.047),
        (-.082,1.734,.416,6,.92,.83,.39,.59),
        (-.221,1.875,.607,3,1.01,.97,.74,.023)]:
        plant(*mark)
    hero = plant(-.096,1.388,.528,4,1.097,.872,.432,.061,root=(-.212,1.18))
    unfurl(hero)
    for _ in range(1500):
        x,y = garden.uniform(-1.94,1.13),garden.uniform(.0,3.54)
        if y>edge(x)-.044 or abs(x-(-.297+.246*y))<.229: continue
        z = soil(x,y)+garden.uniform(.326,.573)+.038*sin(x*9.+y*4.)
        if any((x-u)**2+(y-v)**2+.47*(z-w)**2<.167**2 for u,v,w in CROWNS): continue
        i = int(garden.choice(10,p=[.156,.128,.141,.124,.123,.114,.063,.036,.061,.054]))
        hue = garden.choice([.02,.54,.99],p=[.73,.175,.095])
        level = 2 if -.67<x<.45 and y<1.9 else (1 if -.86<x<.68 else 0)
        plant(x,y,z,i,garden.uniform(.69,1.055),garden.uniform(.18,.948),garden.uniform(-pi,pi),hue,level)
        if len(CROWNS)>147: break
    print('Paeonia',len(CROWNS),flush=True)
garden_set()

def flowers_at(t):
    for o,x,y,p,flex in STEMS:
        a = .011*sin(1.86*t-.74*y-.21*x)+.0061*sin(2.31*t+p)
        o.rotation_euler = (flex*.005*sin(1.43*t+p+y),flex*a,0.)
    # Exposure closes as the lens clears the luminous white guard.
    S.view_settings.exposure = .22+3.63*(1.-e5(-.105,.947,t))


# ---- Spent guard petals. A continuous patch of denser water under them
# carries a short meniscus. All six petals ride the same low swell.
SX = np.r_[-455.,-7.,-2.3,np.linspace(-1.47,-.145,214),.3,3.,455.]
SY = np.r_[-220.,1.,3.1,np.linspace(3.652,6.21,386),7.,10.,670.]
WX,WY = np.meshgrid(SX,SY,indexing='ij')
SHEET = np.stack([WX,WY,0.*WX],-1)
TAPER = ss(-1.47,-1.31,WX)*ss(-.145,-.265,WX)*ss(3.65,3.88,WY)*ss(6.21,6.08,WY)
SURFACE = gridmesh(SHEET,WATER,name='河心')
FLOATS = []
def loose(j,x,y,a,k,dye):
    q = np.random.default_rng(226+31*j)
    P,uv = petal(q,0,[(.009,.015),(.311,-.073),(.861,-.126),(1.04,.082)],
                 q.uniform(.366,.487),q.uniform(.58,.94),False,(19,38))
    P *= .093*k
    P[...,0] -= .056*k
    P[...,1] -= P[...,1].mean()
    # A pliant, wetted belly and a curled free margin.
    z = P[...,2]*.61
    z += k*(.0065*uv[...,1]**2+.0031*np.sin(3.1*uv[...,0]+j)*uv[...,1])
    # The thin lamina yields where it touches, absorbing water up the
    # veins. Keep the convex side of the blade just above the film.
    wet = z-np.min(z)
    P[...,2] = wet*(.394+.54*ss(.0,.011,wet))
    if j>=4:
        # Looser margins are seen edge-on at the end of the move.
        u,v = uv[...,0],uv[...,1]
        P[...,2] += k*(.0033*np.sin(5.1*v+1.64*j)*u**3+.0026*u**4-.0017*v)
        P[...,2] -= P[...,2].min()
    B = Skin()
    B.patch(P,PETAL,uv)
    obj = put(B.finish('流红 %d'%j),(x,y,0))
    obj.color = (dye,.32,.12,1.)
    FLOATS.append((obj,x,y,a,k,q.uniform(-pi,pi),P))

for j,p in enumerate([
    (-.534,4.092,1.13,.69,.02),(-.608,4.247,2.35,.91,.51),
    (-.839,4.385,-.52,.74,.02),(-.886,4.875,4.19,.55,.05),
    (-.931,5.639,2.218,.843,.07),(-1.051,6.057,1.42,.68,.65)]):
    loose(j,*p)

def floats_at(t):
    # Long waves roll toward the bank across a weak lateral current.
    def swell(x,y):
        return (.000359*np.sin(9.5*y-2.61*x+3.7*t)+.00017*np.sin(18.*y+3.82*x+4.74*t)
                +.000088*np.sin(33.*y-5.82*x+6.27*t))
    H = swell(WX,WY)*TAPER
    for j,(o,x0,y0,a,k,ph,mesh0) in enumerate(FLOATS):
        dt = t-(7.71 if j<4 else 10.37)
        # The last two enter a backwater along the lee of the pier.
        if j>=4: dt -= .825*(softplus(t-8.86,.79)-softplus(10.37-8.86,.79))
        x = x0+(.078+.013*cos(ph))*dt+.005*sin(1.3*t+ph)
        y = y0-.011*dt+.0055*sin(1.78*t+ph)
        yaw = a+.068*dt+.126*sin(.97*t+ph)
        X,Y = cos(yaw),sin(yaw)
        gradx = (swell(x+.004,y)-swell(x-.004,y))/.008
        grady = (swell(x,y+.004)-swell(x,y-.004))/.008
        roll = -Y*gradx+X*grady+.024*sin(2.6*t+ph)
        pitch = -X*gradx-Y*grady+.014*sin(3.16*t+ph)
        o.location = x,y,0.
        o.rotation_euler = 0.,0.,yaw
        Q = mesh0.copy()
        px,py = Q[...,0],Q[...,1]
        z = Q[...,2]+px*pitch+py*roll
        z = .59*(z-np.min(z))+.41*mesh0[...,2]
        z = z - np.min(z)
        # The lip of the meniscus and the small lee wave trailing the claw.
        sx = slice(*np.searchsorted(SX,[x-.126,x+.126]))
        sy = slice(*np.searchsorted(SY,[y-.115,y+.115]))
        dx,dy = WX[sx,sy]-x,WY[sx,sy]-y
        r = np.sqrt(((X*dx+Y*dy)/(.039*k))**2+((X*dy-Y*dx)/(.025*k))**2)
        H[sx,sy] += .000049*np.exp(-((r-.80)/.23)**2)-.000093*np.exp(-((r-1.195)/.326)**2)
        d = np.hypot((dx+.012)*.83,dy)
        window = ss(.031,.054,d)*ss(.093,.053,d)
        H[sx,sy] += .000102*window*np.cos(192.*d+sin(t*1.56+ph))
        # Match the sub-millimetre waterline to the local surface, even
        # where the swell is fading. Contact survives out-of-order renders.
        ex,ey = x+px*X-py*Y,y+px*Y+py*X
        ix,iy = np.searchsorted(SX,ex)-1,np.searchsorted(SY,ey)-1
        fx = (ex-SX[ix])/(SX[ix+1]-SX[ix])
        fy = (ey-SY[iy])/(SY[iy+1]-SY[iy])
        lo = H[ix,iy]*(1.-fx)+H[ix+1,iy]*fx
        hi = H[ix,iy+1]*(1.-fx)+H[ix+1,iy+1]*fx
        Q[...,2] = (1.-fy)*lo+fy*hi+z
        setco(o,Q)
    SHEET[...,2] = H
    setco(SURFACE,SHEET)


# ---- Travelling shot. Specify tilt, not a distant point that can overshoot
# on the way past a close subject. Lens and focus run on the same clock.
def mark(t,x,y,z,pan,dip,lens,focus,stop):
    return (t,x,y,z,x+sin(radians(pan)),y+cos(radians(pan)),z-tan(radians(dip)),lens,focus,stop)

K = [
    mark(-.21,-.438,-.033,.547,8.4, 1.4,39.,.039,2.65),
    mark( .236,-.350,.039,.550,8.0, 1.5,39.,.165,3.52),
    mark( .584,-.249,.148,.554,7.7, 1.7,39.,.365,4.7),
    mark(1.03,-.185, .413,.567,6.0, 2.8,39.,.484,5.1),
    mark(1.68,-.112, .682,.597,4.6, 4.1,39.,.673,5.1),
    mark(2.38,-.028, .997,.637,3.1, 6.1,40.,.392,5.6),
    mark(2.97, .056,1.260,.674,2.3, 10.98,43.,.463,5.7),
    mark(3.43, .107,1.473,.699,2.0,14.16,49.,1.22,6.4),
    mark(4.17, .129,1.796,.691,1.4,16.5,57.,8.4,8.6),
    mark(5.11, .045,2.150,.638, .5,17.1,60.,9.6,9.4),
    mark(5.97,-.118,2.468,.578,-.4,17.86,63.,9.3,9.4),
    mark(6.68,-.342,2.754,.501,-.55,18.14,65.,8.9,9.2),
    mark(7.38,-.561,3.032,.420,-2.05,18.88,69.,2.05,9.3),
    mark(7.78,-.668,3.179,.368,-2.77,17.11,74.,1.30,11.5),
    mark(8.48,-.776,3.412,.282,-1.98,10.91,76.,1.40,13.),
    mark(9.29,-.830,3.649,.186, .89,2.8,80.,2.93,18.),
    mark(9.97,-.859,3.798,.149, 1.875,-.318,82.,3.69,25.),
    mark(10.57,-.864,3.834,.145, 1.948,-.453,82.,3.85,26.)]
CAM = camera([(k_[0]/TS,*k_[1:]) for k_ in K],N,sm=.197,shutter=.38)
S.frame_start,S.frame_end,S.render.fps = 0,N-1,FPS
S.cycles.diffuse_bounces = 2
S.cycles.glossy_bounces = 2
S.cycles.transmission_bounces = 3
S.cycles.volume_bounces = 0
print('Scene vertices incl. instances',sum(len(o.data.vertices) for o in S.objects
      if o.type=='MESH' and not o.hide_render),flush=True)
def setup(f):
    tic = time.perf_counter()
    t = f/24.*TS
    water_at(t)
    reflection_at(f,t)
    flowers_at(t)
    floats_at(t)
    print('setup(%d) %.4f s'%(f,time.perf_counter()-tic),flush=True)

run(setup,expo=.24,glare=0.,bounces=4,clamp=4.)

