"""Shared planted edge of the lake, in metres. Uses lib and ye in the caller."""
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
    tr = m.mix(.43,c,(.666,.104,.079))
    sh = thin(m,c,tr,bump,m.add(.16,m.mul(u,.28)),m.add(.28,m.mul(.17,t)),.37)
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

def flower(seed,kind,rich=True,near=False):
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
    for i,(n,w,rib) in enumerate(rows):
        start = q.uniform(0,tau)
        for j in range(n):
            if not rich and i>2 and j%2: continue
            a = start+tau*(j+q.uniform(-.14,.14))/n
            inn = i>=3
            res = ((32,57) if i<3 else (23,41)) if near else ((20,39) if i<3 else (17,31)) if rich else ((7,10) if i<2 else (5,7))
            h = 0.24 if bud else (.56 if i<2 else .83)*frill
            V,uv = petal(q,a,rib,w,h,inn,res)
            V[...,2] *= q.uniform(.84,1.12) if not bud else 1.
            if not bud:
                shape = sin(seed*4.1+i*.87)
                V[...,2] += (shape*.048+.063*sin(2*a+seed))*uv[...,0]**2
                if i<2:
                    V[...,2] -= .136*max(.0,sin(3*a+seed))**2*uv[...,0]**6
            B.patch(V,PETAL,uv)
            if near:
                # A near guard has a few much smaller beads beside each large one.
                dew_rng = np.random.default_rng(seed+111*i+47*j)
                for _ in range(dew_rng.integers(2,7)):
                    k,l = int(dew_rng.uniform(.57,.965)*(res[0]-1)),int(dew_rng.uniform(.17,.83)*(res[1]-1))
                    nrm = unit(np.cross(V[k+1,l]-V[k-1,l],V[k,l+1]-V[k,l-1]))
                    r = .0034+.016*dew_rng.random()**2
                    B.oval(V[k,l]+nrm*.26*r,nrm,r,r*.84,DEW,13,8,.92)
            if rich and i<2 and not bud and (j+seed+i)%4==1:
                # A few small drops caught in the hollows of the guards.
                for r,k,l in [(.014,14,9+i*7),(.007,15,11+i*7),(.005,14,13+i*7)]:
                    norm = unit(np.cross(V[k+1,l]-V[k-1,l],V[k,l+1]-V[k,l-1]))
                    B.oval(V[k,l]+norm*.41*r,norm,r,r*.85,DEW,9,6)
    if near:
        # On this double form the inner stamens have turned to narrow,
        # incurving petals. Keep the deep centre the colour of wine.
        for j in range(11):
            a = j*tau/11+.13
            V,uv = petal(q,a,[(.026,.072),(.075,.165),(.157,.435),(.054,.493)],
                         .079,1.30,True,(26,38))
            B.patch(V,PETAL,uv)
    elif not half: stamens(B,q,opened,rich)
    B.oval([0,0,.036],up,.16,.088,CALYX,16,8)
    for i in range(6):
        a = tau*i/6 + q.uniform(-.20,.20)
        rib = [(.048,-.046),(.268,-.02),(.417,.292),(.165,.443)] if bud else [(.05,-.045),(.16,-.06),(.30,-.012),(.39,.08)]
        V,uv = petal(q,a,rib,.186 if bud else .149,.25,False,(11,15) if rich else (5,6))
        V[...,2] += .075*np.maximum(0.,1.-np.abs(uv[...,1])*3.)*uv[...,0]**7
        B.patch(V,CALYX,uv)
    # Radius is ten centimetres at full size.
    B.pts = [p*.103*scale for p in B.pts]
    return B.finish('芍药 %d · %s'%(seed,'close' if rich else 'bank'))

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
def dew_surface():
    m = M('露珠 · water')
    g = m.n('BsdfGlass',{'Color':(.96,.992,1.),'Roughness':.047,'IOR':1.334}).outputs[0]
    l = m.n('BsdfAnisotropic',{'Color':(.70,.86,1.),'Roughness':.094}).outputs[0]
    return m.out(m.mixsh(.46,g,l))
DEW = dew_surface()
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
# ---- bank
def shore(y):
    return (.34-.50*ss(1.23,2.66,y)+.064*np.sin(y*3.44)+.028*np.sin(8.75*y)
            -.35*ss(4.3,6.43,y)-2.7*ss(3.2,6.75,y))

def ground(x,y):
    d = np.minimum(shore(y)-x,6.62-y+.112*np.sin(x*3.2))
    return -.071+.164*ss(-.15,.22,d)+.089*ss(.21,1.65,d)+.023*np.sin(x*5.+.4)*np.cos(y*4.4)

X,Y = np.meshgrid(np.linspace(-5.25,.85,121),np.linspace(-2,7.3,234),indexing='ij')
Z = ground(X,Y)+.013*fb(8*X+1.4*Y,134,4)+.009*fb(11*Y-4*X,316,4)
SOIL = plain('湿苔',(.011,.016,.006),(.065,.073,.029),6.,.77,.58,.008)
gridmesh(np.stack([X,Y,Z],-1),SOIL)
STONE = plain('湖石',(.022,.028,.027),(.104,.111,.095),15.,.63,.6,.0034)
q = np.random.default_rng(100)
B = Skin()
for i in range(169):
    y = q.uniform(-.5,6.61)
    k = q.uniform(.017,.146)
    p = np.array([shore(y)+q.uniform(-.093,.057),y,.016])
    B.oval(p,up+polar(y)*.41,k,.68*k,STONE,11,8,q.uniform(.71,1.51))
    B.pts[-1] = p+(B.pts[-1]-p)*q.uniform(.85,1.12,(len(B.pts[-1]),1))
put(B.finish('rough stones'),(0,0,0))
GRASS = leafy('shore grasses',(.012,.026,.009),(.073,.116,.033),4.,.33)
SEDGES = [tuft(GRASS,19,.05,.23,.066,541+i,.0037,.82) for i in range(6)]
for i in range(327):
    y = q.uniform(-.5,6.61)
    x = shore(y)-q.uniform(.004,.42)
    put(SEDGES[i%6],(x,y,float(ground(x,y))-.023),q.uniform(0,tau),q.uniform(.62,1.21))

# ---- planting plan
garden = np.random.default_rng(812)
crowns = []
pivots = []
hero_pos = (.054,3.075,.374)
hero_ang = (.81,0.,.77)
hero_scale = 1.09
def plant(pos,index,scale,tilt,yaw,quality,root=None,still=False):
    x,y,z = pos
    a = garden.uniform(-pi,pi)
    if root is None:
        root = (x-.056*cos(a),y-.056*sin(a))
        root = (min(root[0],float(shore(root[1]))-.052),root[1])
    else: a = math.atan2(y-root[1],x-root[0])
    foot = (root[0],root[1],float(ground(*root))-.025)
    stretch = np.hypot(x-root[0],y-root[1])/.056
    stem = put(STALKS[quality][garden.integers(6)],foot,a,(stretch,garden.uniform(.89,1.11),(z-foot[2])/.56))
    if stretch>1.48:
        stem.data = shoot(235+len(crowns),quality,stretch*.056)
        stem.scale.x = 1.
    bloom = put((FLOWERS if quality==2 else SMALL)[index],pos,yaw,scale,(tilt,0.))
    crowns.append((x,y,z))
    if globals().get('DUSK') and (x < -.37-.40*max(y,0.) or y>4.35):
        # Off the left of the entire approach, behind the visible shoots.
        stem.hide_render=bloom.hide_render=True
        return bloom
    if quality>0 and not still:
        gust = link(bpy.data.objects.new('微风',None))
        gust.location = foot
        for obj in (bloom,stem):
            obj.parent = gust
            obj.location -= Vector(foot)
        pivots.append((gust,x,y,garden.uniform(0,tau),garden.uniform(.55,1.0)))
    return bloom

# The two nearest rows run either side of the camera. Heads along the
# focus path were placed one at a time. Leave a gap for the drooping shoot.
marks = [
    (-.479,.208,.562,3,1.04,.64,-.44),(-.355,.246,.528,4,.93,.73,.38),
    (-.342,.574,.604,0,1.04,.966,.34),(.017,.533,.567,6,.95,.32,-.51),
    (-.508,.664,.634,8,.98,.38,.25),(-.032,.737,.521,1,.98,.44,-1.04),
    (-.427,.896,.525,5,.98,.97,.56),(.106,1.018,.559,4,1.01,.98,-.31),
    (-.281,1.183,.552,2,1.02,.82,.32),(-.131,1.358,.552,8,1.05,.18,.18),
    (.218,1.381,.558,3,1.02,.72,-.24),(-.282,1.521,.626,6,.93,.52,.19),
    (.191,1.682,.442,8,.98,.41,-.77),(-.145,1.846,.541,1,.98,.46,-1.19),
    (-.318,1.981,.61,8,1.02,.52,.42),(.033,2.065,.459,7,.91,.46,-.06),
    (-.234,2.207,.493,0,.93,.63,.17),(-.265,2.501,.562,3,1.10,.79,.48),
    (-.148,2.724,.425,6,1.06,.69,.61),(-.207,3.225,.573,2,.92,.61,.36),
    (-.316,3.069,.535,9,1.,.34,.11),(.023,1.58,.585,2,1.08,.98,.58)]
for x,y,z,i,k,tilt,a in marks:
    rx = min(shore(y)-.057,x+.057*garden.choice([-1.,1.]))
    plant((x,y,z),i,k,tilt,a,2,(rx,y+garden.uniform(-.032,.032)))
plant(hero_pos,4,hero_scale,hero_ang[0],hero_ang[2],2,(-.286,3.163),True)
# The bed is sown in irregular drifts. Lower, shadier plants stand near
# the edge. No two nearby crowns occupy the same volume.
for _ in range(4000):
    y = garden.uniform(-.55,6.38)
    x = shore(y)-garden.uniform(.053,2.87)
    if y<2.9 and x<-.85-.56*max(0.,y-1.18): continue
    if y<.54 and x>-.62: continue
    if -.26<y<2.4 and abs(x-(-.347+.303*y))<.276: continue
    if 2.38<y<3.74 and x>-.27: continue
    if y>4.9 and x<-3.8: continue
    k = garden.uniform(.68,1.08)
    z = float(ground(x,y))+.494+garden.uniform(-.112,.114)+.045*sin(x*6.2+y*4.)
    if y<1.46 and x>-.64: z = min(z,.579+.026*sin(x*12.+y*7.))
    if any((x-bx)**2+(y-by)**2+.47*(z-bz)**2<.171**2 for bx,by,bz in crowns): continue
    j = int(garden.choice(10,p=[.14,.127,.109,.128,.12,.13,.064,.047,.08,.055]))
    qual = 1 if x>-.81 and y<4.41 else 0
    plant((x,y,z),j,k,garden.uniform(.08,.77),garden.uniform(-pi,pi),qual)
    if len(crowns)>=295: break


# One particular full double flower on a bowed shoot. Local origin is
# the camera's station at 54.75. Nothing here is parented to the lens.
FLOWERS.append(flower(653,(.96,1.26,1.04),True,True))
PASS = plant((.018,.186,.631),10,1.095,1.21,-.16,2,(.115,.270),True)
PASS.name = '露重 · 水际第一枝'
def stir(t):
    for o,x,y,phase,flex in pivots:
        wind = .012*sin(1.46*t-.95*y-.36*x)+.005*sin(2.12*t+phase)
        o.rotation_euler = (flex*.004*sin(1.63*t+phase+y),flex*wind,0.)
