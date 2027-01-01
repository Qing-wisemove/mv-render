"""冷月千山  ·  画里庐州 34
The lake is z=0. Distances are metres. Looking down the old embankment towards +Y.
blender -b -t 2 -P c34.py -- out 480 8 0,12,32,55,78,99 CPU
"""
import os
base = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(base, 'lib.py'), encoding='utf-8').read())
exec(open(os.path.join(base, 'ye.py'), encoding='utf-8').read())
exec(open(os.path.join(base,'entry.py'),encoding='utf-8').read())
macro = 'build_instrument' in globals()
N = 118 if macro else 100
S.render.threads_mode = 'FIXED'
S.render.threads = 2
if macro:
    play, lacquer, board_group = build_instrument()

OUT = os.path.abspath(OUT)
start_build = time.perf_counter()
S.frame_start, S.frame_end, S.render.fps = 0, N-1, FPS
S.cycles.caustics_reflective = False
S.cycles.caustics_refractive = False
S.cycles.diffuse_bounces = 2
S.cycles.glossy_bounces = 2
S.cycles.volume_bounces = 0
S.cycles.blur_glossy = 0.
S.render.resolution_percentage = 100
PI = math.pi
MD = Vector((.197, 1, .180)).normalized()
MR = .056
FOG, FK, FLOW, FH = (.085,.149,.231), .00175, 1.1, 5.
move_maps = []

def field(x, y, seed):
    """A repeatable, smooth signed field. All erosion is in the mesh."""
    r = np.random.default_rng(seed)
    g = r.uniform(-1,1,(256,256))
    x,y = x+19.219, y+37.72
    i,j = np.floor(x).astype('i'),np.floor(y).astype('i')
    s,t = x-i,y-j
    s,t = s*s*(3-2*s),t*t*(3-2*t)
    def f(a,b): return g[a & 255,b & 255]
    return ((1-s)*f(i,j)+s*f(i+1,j))*(1-t)+((1-s)*f(i,j+1)+s*f(i+1,j+1))*t

def crag(x,y,seed,n=4,decay=.51):
    v = 0.
    for l in range(n):
        v += decay**l * field(x,y,seed+l)
        x,y = 1.65*x-1.21*y,1.21*x+1.65*y
    return v

def surface(name, xyz, mat, quads=None, attrs=None):
    """Bulk upload, so even the furthest foothills can have actual gullies."""
    if quads is None:
        a,b = xyz.shape[:2]
        q = np.arange(a*b,dtype='i').reshape(a,b)[:-1,:-1].ravel()
        quads = q[:,None]+np.array([0,b,b+1,1],dtype='i')
    me = bpy.data.meshes.new(name)
    xyz = np.ascontiguousarray(xyz,'f').reshape(-1,3)
    me.vertices.add(len(xyz))
    me.vertices.foreach_set('co',xyz.ravel())
    me.loops.add(quads.size)
    me.loops.foreach_set('vertex_index',np.ascontiguousarray(quads,'i').ravel())
    me.polygons.add(len(quads))
    me.polygons.foreach_set('loop_start',np.arange(0,quads.size,4,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(quads),bool))
    if attrs:
        for k,v in attrs.items():
            me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f').ravel())
    me.materials.append(mat)
    me.update()
    return link(bpy.data.objects.new(name,me))

def tex(m,p,f,d=4.,w=.0,r=.54):
    return m.n('TexNoise',{'Vector':p,'Scale':f,'Detail':d,'Roughness':r,'Distortion':w}).outputs[0]

def mapw(m,p,scale):
    return m.n('VectorMath',{0:p,1:scale},operation='MULTIPLY').outputs[0]

def advection(m,speed):
    move_maps.append((m.last.inputs['Location'],np.array(speed)))

def addcol(m,a,b,k=1.):
    return m.mix(k,a,b,'ADD')

def axis(m,p,k):
    return m.n('SeparateXYZ',{0:p}).outputs[k]

def expo(m,x):
    return m.mt('EXPONENT',x)

def attr(m,k):
    return m.n('Attribute',attribute_name=k).outputs['Fac']

def unit(m,p):
    return m.n('VectorMath',{0:p},operation='NORMALIZE').outputs[0]

def dot(m,u,v):
    return m.n('VectorMath',{0:u,1:v},operation='DOT_PRODUCT').outputs['Value']

# Silver, attenuated by high cloud. The very same directional radiance field
# is seen directly and after reflection, including the lunar maria and veil.
def night():
    w = bpy.data.worlds.new('霁夜')
    S.world = w
    w.use_nodes = True
    m = M.__new__(M)
    m.N,m.L,m._p = w.node_tree.nodes,w.node_tree.links,{}
    m.N.clear()
    ray = m.co('Generated')
    z = axis(m,ray,2)
    a = m.n('VectorMath',{0:ray,1:MD},operation='DISTANCE').outputs['Value']
    r = m.mul(a,1/MR)
    sky = m.ramp(z,(0.,(.116,.184,.269)),(.09,(.058,.101,.17)),
                 (.19,(.012,.028,.067)),(.355,(.004,.010,.029)),(1.,(.002,.006,.018)))
    clp = mapw(m,ray,(1.,1.8,3.9))
    cl = tex(m,clp,3.6,6,.38,.56)
    wisps = tex(m,mapw(m,ray,(1.,1.5,12.5)),7.,5,.20)
    bank = m.step(m.add(m.mul(cl,.76),m.mul(wisps,.24)),.396,.69)
    sky = m.mix(m.mul(bank,.71),sky,(.008,.018,.044))
    h = expo(m,m.mul(a,-7.8))
    g = expo(m,m.mul(a,-23.))
    sky = addcol(m,sky,(.29,.40,.55),m.mul(h,m.sub(1.,m.mul(bank,.48))))
    sky = addcol(m,sky,(.59,.64,.73),g)
    # Sample on a hemisphere so markings foreshorten near the limb.
    limb = m.mt('SQRT',m.mt('MAXIMUM',0.,m.sub(1.,m.mul(r,r))))
    ball = m.n('VectorMath',{0:ray,1:MD},operation='SUBTRACT').outputs[0]
    off = m.n('VectorMath',{0:MD,3:m.mul(limb,-MR)},operation='SCALE').outputs[0]
    ball = m.n('VectorMath',{0:ball,1:off},operation='ADD').outputs[0]
    sea = tex(m,ball,24.,6,.44,.62)
    cr = tex(m,ball,118.,5,.16)
    v = m.add(m.mul(sea,.81),m.mul(cr,.19))
    face = m.ramp(v,(.34,(.95,1.08,1.19)),(.455,(1.43,1.62,1.77)),
                  (.514,(2.7,2.95,3.18)),(.67,(4.,4.2,4.3)))
    face = m.mix(m.mul(bank,.29),face,(.35,.50,.67))
    face = m.mix(m.mul(m.sub(1.,limb),.21),face,(.52,.62,.8))
    sky = m.mix(m.step(r,.992,1.009,1.,0.),sky,face)
    lp = m.n('LightPath').outputs
    seen = m.mt('MAXIMUM',lp['Is Camera Ray'],lp['Is Glossy Ray'])
    ambient = m.mix(m.step(z,.02,.85),(.031,.061,.111),(.013,.031,.072))
    bg = m.n('Background',{0:m.mix(seen,ambient,sky),1:1.})
    m.L.new(bg.outputs[0],m.n('OutputWorld').inputs[0])
    w.cycles.sampling_method = 'NONE'
    sn = light('SUN',MD*150,(0,0,0),4.9,(.781,.908,1.),.056,'月照雪岭')
    sn.visible_glossy = False
    # Sky fill is broad, centred on the moonlit bank of cloud.
    fill = light('SUN',(1.,.29,.48),(0,0,0),.78,(.62,.798,1.),.47,'霜天漫射')
    fill.visible_glossy = False
night()

def veil(m,sh,k=1.,lake=False):
    """Optical depth of the free atmosphere and a patchy inversion over water."""
    p = m.co('World')
    z = axis(m,p,2)
    d = m.n('CameraData').outputs['View Distance']
    a = m.n('VectorMath',{0:unit(m,p),1:MD},operation='DISTANCE').outputs['Value']
    gleam = expo(m,m.mul(a,-4.7))
    fog = addcol(m,(.064,.122,.201),(.22,.277,.32),gleam)
    n = tex(m,mapw(m,p,(.62,1.,4.1)),.035,4,.26)
    l = m.mt('MAXIMUM',m.add(z,m.mul(m.sub(n,.54),9.)),0.)
    fall = expo(m,m.mul(l,-.096))
    deep = m.mul(m.step(d,37.,230.),m.add(.66,m.mul(n,1.75)))
    depth = m.add(m.mul(m.mt('MAXIMUM',m.sub(d,7.),0.),.00173),m.mul(deep,fall))
    if lake:
        depth = m.mul(depth,.67)
    else:
        high = m.sub(z,m.add(m.add(14.,m.mul(.019,d)),m.mul(m.sub(n,.52),27.)))
        bank = expo(m,m.mul(m.mul(high,high),-.0067))
        depth = m.add(depth,m.mul(m.mul(bank,.69),m.step(d,142.,455.)))
    f = m.sub(1.,expo(m,m.mul(depth,-k if isinstance(k,(float,int)) else m.mul(-1.,k))))
    return m.mixsh(f,sh,m.n('Emission',{0:fog,1:1.}).outputs[0])

def mountain_material():
    m = M('山阴 · 风积雪与岩脊')
    ng = m.n('NewGeometry').outputs
    nz = axis(m,ng['Normal'],2)
    nx = axis(m,ng['Normal'],0)
    vein = m.noise(.44,(1.,.72,1.92),5,'World',.32)
    frost = m.noise(2.4,(1.,1.,.8),3,'World')
    clump = m.noise(.115,(1.,1.,1.65),5,'World',.31)
    pack = m.add(m.mul(m.sub(vein,.5),.46),m.mul(m.sub(clump,.5),.57))
    pack = m.add(m.add(pack,m.mul(nx,.043)),m.mul(attr(m,'catch'),.31))
    coverage = m.step(m.add(nz,pack),.701,.889)
    rock = m.ramp(vein,(.24,(.018,.021,.027)),(.48,(.047,.054,.063)),(.7,(.16,.17,.18)))
    snow = m.mix(m.step(frost,.28,.72),(.55,.66,.79),(.90,.95,.99))
    col = m.mix(coverage,rock,snow)
    relief = m.add(m.mul(vein,1.35),m.mul(frost,.32))
    nor = m.bump(relief,m.sub(.72,m.mul(coverage,.48)),.19)
    lip = m.mul(coverage,attr(m,'lip'))
    sh = m.n('BsdfPrincipled',{'Base Color':col,'Normal':nor,
            'Roughness':m.sub(.87,m.mul(lip,.42)),'Specular IOR Level':.24,
            'Subsurface Weight':m.mul(.26,coverage),'Subsurface Radius':(.61,.82,1.),
            'Subsurface Scale':.055,'Sheen Weight':m.mul(lip,.18)},
            subsurface_method='BURLEY').outputs[0]
    return m.out(veil(m,sh))
HILL = mountain_material()

# Each row describes a watershed, from the lake to the far horizon. The
# control values set only the large lobes, never the visible silhouette.
ranges = [
(107,[(-.91,.207),(-.56,.118),(-.457,.134),(-.367,.083),(-.282,.057),(-.234,.055),(-.186,.025),(-.082,-.018),(.72,-.04)]),
(143,[(-.94,-.01),(.195,-.025),(.273,.019),(.337,.029),(.401,.064),(.47,.062),(.61,.126),(.88,.12)]),
(199,[(-.92,.061),(-.63,.072),(-.49,.116),(-.32,.099),(-.205,.071),(-.105,.052),(.025,.009),(.16,-.003),(.52,.01),(.96,.13)]),
(266,[(-.94,.11),(-.60,.13),(-.38,.065),(-.205,.018),(-.04,.039),(.094,.069),(.18,.047),(.246,.064),(.4,.119),(.57,.10),(.91,.119)]),
(372,[(-.93,.19),(-.635,.157),(-.53,.112),(-.39,.15),(-.29,.106),(-.18,.128),(-.083,.092),(.026,.073),(.166,.045),(.29,.061),(.5,.132),(.9,.073)]),
(513,[(-.92,.16),(-.51,.094),(-.394,.093),(-.27,.131),(-.17,.093),(-.06,.108),(.049,.092),(.138,.081),(.23,.059),(.36,.103),(.46,.176),(.57,.121),(.94,.18)]),
(729,[(-.92,.16),(-.61,.185),(-.49,.136),(-.33,.104),(-.228,.178),(-.09,.099),(.032,.108),(.18,.083),(.27,.097),(.375,.12),(.52,.193),(.91,.163)]),
(1010,[(-.94,.184),(-.49,.145),(-.38,.225),(-.22,.104),(-.115,.157),(-.038,.141),(.083,.09),(.185,.091),(.31,.114),(.46,.162),(.64,.145),(.92,.172)]),
(1400,[(-.96,.229),(-.56,.187),(-.33,.142),(-.223,.188),(-.132,.205),(.016,.131),(.133,.106),(.24,.089),(.331,.14),(.49,.174),(.91,.24)])]

def hermite(x,P):
    t,v = np.array(P).T
    h = np.diff(t)
    dv = np.diff(v)/h
    m = np.r_[dv[0],.5*(dv[:-1]+dv[1:]),dv[-1]]
    i = np.clip(np.searchsorted(t,x)-1,0,len(h)-1)
    u = np.clip((x-t[i])/h[i],0.,1.)
    return (1-u)**2*((1+2*u)*v[i]+u*h[i]*m[i])+u*u*((3-2*u)*v[i+1]+(u-1)*h[i]*m[i+1])

ground = []
def watershed(j,d,P):
    seed = 180+j*41
    left,right = ((-.94,.07) if j==0 else (.06,.98) if j==1 else (-.91,.94))
    a,b = ((665,205) if j<2 else (745,171) if j<5 else (587,129))
    x = np.linspace(left,right,a)
    y = np.linspace(-.48,.48,b)
    X,Y = np.meshgrid(x,y,indexing='ij')
    trunk = .071*fb(x*3.8,seed,4)+.043*np.sin(x*7.7+j*4.3)
    v = Y-trunk[:,None]
    wind = crag(6*X,5*Y,seed+2,3)
    u = X+.031*wind+.21*v
    h = hermite(u,P)
    width = .135 + np.maximum(.0,h)*1.86 + .045*wind
    along = crag(17*u+v,6*v,seed+7,4)
    t = (v+.012*along)/(width*(1+.23*along))
    env = np.maximum(0.,1.-np.abs(t)**1.68)**1.76
    crown = crag(u*12.,v*10.,seed+12,5)
    # Cut across the fall line. Broad spurs divide into successively
    # narrower drainage channels as they approach the lake.
    warp = X+.019*wind+.008*along+.29*v*np.sin(11.*X+j)
    crease = crag(warp*27.,v*5.3,seed+20,4,.53)
    talus = crag(66.*warp+17*v,32*v,seed+25,4,.53)
    ridge = np.sqrt(crease**2+.009)
    side = np.minimum(1.,np.abs(t)*4.7)
    shape = h*(.93 if j<3 else .85) + (.0052*crown+.0027*along+.0015*talus)*ss(-.01,.056,h)
    rock = (.0092*(ridge-.46)+.0048*along+.0018*talus)*side
    Z = d*((shape+rock)*env-.0055)
    pack = np.clip(.88*(.41-ridge)+.14*talus+.12*crown,-1,1)
    surface('岚 · %04dm'%d,np.stack([X*d,(Y+1)*d,Z],-1),HILL,attrs={'catch':pack,'lip':np.exp(-np.square(t/.255))})
    if j<4: ground.append((x*d,(y+1)*d,Z,pack))

for j,(d,P) in enumerate(ranges):
    watershed(j,d,P)

def leafless(seed,near,mat):
    """Trunk, broken leaders and lateral sprays. Units are fractions of height."""
    b = Bag()
    r = np.random.default_rng(seed)
    def shoot(origin,direction,length,radius,order):
        count = [8,5,3,3][order]
        p = [origin]
        d = direction.copy()
        for l in range(1,count):
            d += r.normal(0,.105+.052*order,3)
            d[2] += .092*order
            d /= np.linalg.norm(d)
            p.append(p[-1]+d*length/(count-1))
        p = np.array(p)
        b.tube(p,np.linspace(radius,radius*.14,count),5 if order==0 else 3)
        if order >= (3 if near else 2): return
        a = r.uniform(0,6.)
        howmany = (8 if near else 7,3 if near else 2,2)[order]
        for i in range(howmany):
            at = int(np.clip((.27+.64*(i+r.random())/howmany)*(count-1),1,count-2))
            a += r.uniform(1.8,3.46)
            local = (p[at+1]-p[at-1])/(2*length/(count-1))
            run = r.uniform(.56,1.20)
            direction = local*.58+np.array([run*math.cos(a),run*math.sin(a),r.uniform(-.39,.71)])
            L = length*r.uniform(.35,.69)*(1-.48*at/(count-1))
            shoot(p[at],direction,L,radius*r.uniform(.38,.62),order+1)
    shoot(np.array([0,0,-.086]),np.array([r.normal(0,.12),r.normal(0,.11),1.]),1.05,.022,0)
    o = b.done(mat,True,'落叶杂木 · 母株')
    o.hide_render = True
    return o.data

def winter_woods():
    m = M('寒林 · 湿树皮')
    c = m.mix(m.n('ObjectInfo').outputs['Random'],(.021,.021,.022),(.131,.114,.103))
    mat = m.out(veil(m,m.bsdf(c,.89,spec=.14)))
    close = [leafless(461+i,True,mat) for i in range(9)]
    far = [leafless(641+i,False,mat) for i in range(8)]
    r = np.random.default_rng(944)
    for j,(x,y,height,hold) in enumerate(ground):
        X,Y = np.meshgrid(x,y,indexing='ij')
        sx,sy = np.gradient(height,x,y)
        steep = np.hypot(sx,sy)
        grove = crag(X*.133,Y*.125,j+308,3)
        fertile = ((height>.16)&(steep<.94)&(X>-.645*Y)&(X<.689*Y)&
                   (Y<(1.03 if j<2 else 1.05)*ranges[j][0])&
                   (grove-.49*hold>.24)&(np.abs(X-road(Y))>2.45))
        candidates = np.column_stack(np.where(fertile))
        r.shuffle(candidates)
        spacing = set()
        count = 0
        for ix,iy in candidates:
            px,py,z = x[ix],y[iy],height[ix,iy]
            key = (int(px/.94),int(py/.94))
            if key in spacing: continue
            spacing.add(key)
            size = r.uniform(1.18,3.85)*(1. if j<2 else 1.35)*r.uniform(.71,1.14)
            if z<.69: size *= .61
            if steep[ix,iy]>.78: size *= .69
            shapes = close if j<2 and size>1.55 else far
            me = shapes[r.integers(len(shapes))]
            span = size*r.uniform(.77,1.12)
            put(me,(px,py,z),r.uniform(0,math.tau),(span,span,size),tuple(r.normal(0,.076,2)))
            count += 1
            if count>=(219,226,460,375)[j]: break
def lake(bench=False):
    m = M('未冻的湖心')
    # Use explicit, near-horizontal wave slopes. At grazing angles a
    # subpixel bump alone averages the whole moon into a vertical blur.
    a = m.noise(.52,(.64,2.24,.75),3,'World',.26)
    advection(m,(-.084,.105,.072))
    b = m.noise(1.51,(.49,2.52,1.),2,'World',.24)
    advection(m,(-.12,.22,.105))
    c = m.noise(5.87,(.65,2.72,1.),2,'World',.32)
    advection(m,(-.107,.293,.227))
    w = m.noise(.21,(.41,1.21,1.),3,'World',.48)
    advection(m,(-.099,.087,.047))
    side = m.noise(.98,(1.21,1.85,.8),3,'World',.21,loc=(.25,2.,2.))
    advection(m,(-.085,.175,.113))
    amp = m.add(.45,m.mul(w,1.18))
    small = m.add(m.mul(m.sub(c,.5),.071),m.mul(m.sub(b,.5),.145))
    ny = m.mul(amp,m.add(small,m.mul(m.sub(a,.5),.206)))
    nx = m.mul(amp,m.add(m.mul(m.sub(side,.5),.059),m.mul(m.sub(b,.5),.025)))
    n = unit(m,m.n('CombineXYZ',{0:nx,1:ny,2:1.}).outputs[0])
    if bench:
        return lacquer(m, nx, ny)
    fr = m.n('Fresnel',{'IOR':1.333,'Normal':n}).outputs[0]
    g = m.n('BsdfGlossy',{'Color':(.80,.90,.96),'Roughness':.044,'Normal':n}).outputs[0]
    dif = m.n('BsdfDiffuse',{'Color':(.012,.043,.072)}).outputs[0]
    sh = m.mixsh(m.mt('MINIMUM',1.,m.add(.071,m.mul(fr,1.04))),dif,g)
    return m.out(veil(m,sh,.81,True))
LK = lake()
if macro:
    PANEL = lake(True)
waterbody = mesh([(-1500,-100,0),(1500,-100,0),(1500,1800,0),(-1500,1800,0)],[(0,1,2,3)],LK,name='水镜')


course = [(-5.,.38),(0.,0.),(3.,-.43),(7.,-1.91),(12.,-3.92),(19.,-5.88),(23.,-5.81),
          (28.,-4.62),(33.,-2.53),(39.,-.61),(44.,-.41),(52.,-1.74),(69.,-8.86),
          (82.,-13.7),(98.,-15.7),(120.,-21.),(150.,-34.)]

def road(y):
    return hermite(np.asarray(y),course)

def pavement(y):
    return .324+.025*np.sin(y*.42)+.018*np.sin(.94*y+.8)

def width(y):
    return .979+.043*np.sin(y*1.71)+.066*np.cos(y*.605)

winter_woods()

# ---- causeway
def foundation():
    y = np.linspace(-4.,139.,1001)
    sec = [(-2.28,-.98),(-1.72,-.562),(-1.31,-.44),(-1.15,-.26),(-.97,-.087),(-.80,-.055),(.84,-.06),(.97,-.09),(1.15,-.27),(1.31,-.45),(1.72,-.562),(2.28,-.98)]
    p = np.array([np.stack([road(y)+u*width(y)+.044*fb(y*1.32,41+i),y,pavement(y)+v+.018*fb(y*1.7,70+i)],-1) for i,(u,v) in enumerate(sec)])
    surface('卧堤',p,plain('风化条石',(.043,.05,.066),(.155,.156,.156),3.,.78,.56,.017))
foundation()
# ---- stone and snow
def stone_material():
    m = M('踏石 · 页理与水痕')
    x,y,z = m.xyz('World')
    grain = m.noise(14.,(1.,.84,2.6),6,'World',.64,.59)
    pits = m.noise(94.,(1.,1.,1.4),4,'World')
    strata = m.noise(3.1,(.8,1.2,4.3),5,'World',1.)
    smoothed = m.mul(m.step(z,.205,.30),m.step(strata,.36,.68))
    tone = m.add(m.mul(attr(m,'tone'),.39),m.add(m.mul(grain,.32),m.mul(strata,.29)))
    c = m.ramp(tone,(.23,(.046,.045,.043)),(.45,(.115,.114,.113)),(.68,(.258,.253,.232)),(.81,(.34,.34,.32)))
    slate = m.step(m.mt('ABSOLUTE',m.sub(strata,.595)),.005,.022,1.,0.)
    c = m.mix(m.mul(slate,.14),c,(.41,.416,.405))
    wet = m.step(m.add(z,m.mul(m.sub(grain,.5),.12)),.04,.176,1.,0.)
    c = m.mix(m.mul(wet,.74),c,(.018,.024,.029))
    rough = m.sub(m.sub(.83,m.mul(wet,.52)),m.mul(smoothed,.28))
    h = m.add(m.mul(strata,.55),m.add(grain,m.mul(pits,.24)))
    sh = m.bsdf(c,rough,m.bump(h,m.sub(.67,m.mul(smoothed,.35)),.008),.28)
    return m.out(veil(m,sh,.87))

def snow_material():
    m = M('新雪 · 松粉与风壳')
    fine = m.noise(335.,(1.,1.,1.),3,'World',.16,.57)
    crust = m.noise(46.,(.76,1.4,1.15),5,'World',.32,.6)
    loose = m.noise(6.2,(.82,1.7,.95),5,'World',.42)
    g = m.add(m.mul(crust,.34),m.mul(fine,.66))
    col = m.mix(m.step(g,.33,.62),(.565,.663,.751),(.968,.984,1.))
    c = m.mix(m.mul(m.step(loose,.57,.76),.36),col,(.54,.635,.747))
    h = m.add(m.mul(loose,1.85),m.add(m.mul(crust,.62),m.mul(fine,.22)))
    nor = m.bump(h,.56,.0042)
    facets = m.step(m.add(m.mul(fine,.87),m.mul(crust,.13)),.62,.718)
    rough = m.sub(.79,m.mul(facets,.65))
    sh = m.n('BsdfPrincipled',{'Base Color':c,'Normal':nor,'Roughness':rough,
           'Specular IOR Level':.32,'IOR':1.31,'Subsurface Weight':.47,
           'Subsurface Radius':(.66,.87,1.),'Subsurface Scale':.024,'Sheen Weight':.11},
            subsurface_method='BURLEY').outputs[0]
    return m.out(veil(m,sh,.86))
STONE = stone_material()
SNOW = snow_material()

def quads_grid(a,b,wrap=False):
    q = np.arange(a*b,dtype='i').reshape(a,b)
    l,r = q,np.roll(q,-1,axis=0)
    F = np.stack([l[:,:-1],r[:,:-1],r[:,1:],l[:,1:]],-1)
    return (F if wrap else F[:-1]).reshape(-1,4)

class Parts:
    """Join disjoint solid pieces without losing each piece's mineral tone."""
    def __init__(self):
        self.V,self.F,self.T,self.count = [],[],[],0
    def add(self,p,q,tone):
        self.V.append(p.reshape(-1,3))
        self.F.append(q+self.count)
        self.T.append(np.full(p.size//3,tone,'f'))
        self.count += p.size//3
    def finish(self,name,mat):
        return surface(name,np.concatenate(self.V),mat,np.concatenate(self.F),
                       {'tone':np.concatenate(self.T)})

def pavers():
    r = np.random.default_rng(473)
    pieces = Parts()
    y = -2.8
    while y<132.:
        dy = r.uniform(.48,1.32)
        # No straight running joint. The long axis of a large flag may
        # cross the whole path, or share a course with one or two fragments.
        n = r.choice([1,2,3],p=[.17,.63,.20])
        div = np.linspace(-1.,1.,n+1)
        div[1:-1] += r.uniform(-.20,.20,n-1)
        div[[0,-1]] += r.uniform(-.055,.055,2)
        lean = r.uniform(-.084,.084,n+1)
        a,b = ((31,26) if y<6 else (16,13) if y<22 else (9,8) if y<56 else (6,5))
        U,V = np.meshgrid(np.linspace(-1,1,a),np.linspace(-1,1,b),indexing='ij')
        gr = np.arange(a*b,dtype='i').reshape(a,b)
        loop = np.r_[gr[:-1,0],gr[-1,:-1],gr[:0:-1,-1],gr[0,:0:-1]]
        for i in range(n):
            L,Rt = div[i]+lean[i]*V,div[i+1]+lean[i+1]*V
            rad = r.uniform(.065,.163)
            u = (L+Rt)*.5 + U*((Rt-L)*.5-.009)*(1-rad*V**8)
            Y = y+dy*.5+V*(dy*.5-.009)*(1-rad*U**8)
            X = road(Y)+u*width(Y)
            cuts = field(3.*U,3.*V,int(r.integers(10000)))
            chips = r.uniform(.004,.016)
            X += chips*(cuts*U**5+r.normal(0,.18,U.shape))
            Y += chips*(cuts*V**5+r.normal(0,.15,U.shape))
            wear = .009*np.exp(-((u-.09)**2/.19))*(1.+.29*cuts)
            Z = (pavement(Y)+r.uniform(-.012,.012)+r.uniform(-.014,.014)*U+
                 r.uniform(-.014,.014)*V+.005*cuts-wear+
                 .003*field(7*U,7*V,int(r.integers(10000)))-
                 (.018+.012*cuts)*(U**10+V**10))
            top = np.stack([X,Y,Z],-1).reshape(-1,3)
            rim = top[loop]
            dirs = rim-top.mean(0)
            side = rim.copy()
            side[:,:2] += dirs[:,:2]*.021
            side[:,2] -= r.uniform(.015,.036,len(rim))
            foot = rim.copy()
            foot[:,:2] += r.uniform(-.028,.027,(len(foot),2))
            foot[:,2] -= r.uniform(.155,.242)
            inds = np.stack([loop,a*b+np.arange(len(loop)),a*b+len(loop)+np.arange(len(loop))],1)
            nxt = np.roll(inds,-1,axis=0)
            sk = np.stack([inds[:,:-1],inds[:,1:],nxt[:,1:],nxt[:,:-1]],-1).reshape(-1,4)
            pieces.add(np.vstack([top,side,foot]),np.vstack([quads_grid(a,b),sk]),r.uniform(.1,.93))
        y += dy
    pieces.finish('踏面 · 大小错缝的青石',STONE)
pavers()

def mantle():
    # The base of this continuous snow mantle lies in the bedding.
    # The worn stone crowns come up through it in the middle of the path.
    y = np.r_[np.linspace(-2.,5.,763,endpoint=False),np.linspace(5.,15.,337,endpoint=False),
              np.linspace(15.,50.,444,endpoint=False),np.linspace(50.,129.,477)]
    u = np.linspace(-1.21,1.21,173)
    U,Y = np.meshgrid(u,y,indexing='ij')
    X = road(Y)+U*width(Y)
    shelf = np.abs(U)
    coarse = crag(1.34*U,.84*Y,317,4,.47)
    fine = crag(5.5*U,7.4*Y,621,4,.48)
    sweep = field(1.15*U,4.8*Y+2.3*U+.36*fine,972)
    lane = U-.141*np.sin(Y*.74)-.17*field(U*.51,Y*.83,821)
    load = .015+.047*coarse+.009*fine+.009*sweep
    load += (.054+.026*field(U,Y*.65,713))*ss(.27,.85,np.abs(lane))
    load -= .057*np.exp(-np.square(lane/.418))+.005
    load += .047*field(.36*U,Y*.62,113)
    load += .013*np.maximum(0,sweep)*ss(.33,.77,shelf)
    load -= .322*ss(.865,1.223,shelf+.033*coarse)
    Z = pavement(Y)+np.maximum(-.24,load)
    roll = np.stack([X,Y,Z],-1)
    skirt = roll[[0,-1]].copy()
    skirt[:,:,2] = -.079
    full = np.concatenate([roll,skirt[1:],skirt[:1]])
    surface('堤上 · 风扫路心',full,SNOW,quads_grid(*full.shape[:2],True))
    # A sparse top layer of fused grains casts its own tiny broken shadows.
    # Its roots are sampled from the snow mesh, even across the sloping edge.
    r = np.random.default_rng(200)
    n = 23200
    i = r.integers(63,159,n)
    j = r.integers(235,616,n)
    q = np.flatnonzero(load[i,j]>.0)
    i,j = i[q],j[q]
    def sample():
        return r.random((len(i),1))
    pos = roll[i,j]+sample()*(roll[i+1,j]-roll[i,j])+sample()*(roll[i,j+1]-roll[i,j])
    radius = (.00048+.00168*sample()**4)*(1+.42*ss(.015,.056,load[i,j,None]))
    A = sample()*PI+np.arange(4)*(.5*PI)
    pts = np.stack([radius*np.cos(A),radius*np.sin(A),.11*radius*np.sin(A)],-1)
    upper = pts*np.array([.29,.29,.04])
    upper[:,:,2] += radius*(.42+.31*sample())
    cloud = pos[:,None,:]+np.concatenate([pts,upper],1)
    face = np.array([[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7],[4,5,6,7],[3,2,1,0]])
    f = face[None,:,:]+np.arange(len(pos))[:,None,None]*8
    m = M('雪 · 凝晶')
    sh = m.bsdf((.82,.916,.982),.38,spec=.43,IOR=1.31)
    surface('近处细晶',cloud,m.out(sh),f.reshape(-1,4))
mantle()

def boulder(parts,r,c,size,yaw,sharp=.81,steps=10,snow=None):
    """Angular fieldstone. Caps follow the same broken horizontal outline."""
    x,y,z = c
    w,d,h = size
    a = np.arange(steps)[:,None]*(math.tau/steps)+r.uniform(0,1)
    def sp(x): return np.sign(x)*np.abs(x)**sharp
    bound = r.uniform(.78,1.15,(steps,1))
    ux,uy = sp(np.cos(a))*bound,sp(np.sin(a))*bound
    ca,sa = math.cos(yaw),math.sin(yaw)
    dx,dy = ux*w*ca-uy*d*sa,uy*d*ca+ux*w*sa
    zs = r.uniform(-.16,.16)*ux+r.uniform(-.17,.17)*uy
    base = np.array([.0001,.84,1.,.91,.685,.0001])
    level = np.array([-.98,-.73,-.19,.55,.84,1.])
    scale = base*r.uniform(.88,1.1,(steps,len(base)))
    pos = np.stack([x+dx*scale,y+dy*scale,z+h*(level+zs*scale+
                   r.uniform(-.119,.119,scale.shape))],-1)
    parts.add(pos,quads_grid(steps,len(base),True),r.uniform(.13,.87))
    if snow is None: return
    f = r.uniform(.82,1.08,(steps,1))
    a = np.array([.56,.868,.821,.655,.385,.001])*f
    L = np.array([.41,.655,.90,1.06,1.134,1.164])
    p = np.stack([x+dx*a,y+dy*a,z+h*(L+zs*a+(f-.92)*a)],-1)
    snow.add(p,quads_grid(steps,len(L),True),1.)

def revetment():
    r = np.random.default_rng(228)
    dry,cap = Parts(),Parts()
    for side in [-1,1]:
        y = -3.
        while y<113:
            w = r.uniform(.115,.35)
            h = r.uniform(.107,.234)
            d = r.uniform(.14,.40)
            x = road(y)+side*(width(y)+r.uniform(-.126,.168))
            boulder(dry,r,(x,y,r.uniform(-.029,.067)),(w,d,h),r.uniform(-.64,.64),
                    r.uniform(.53,.92),12 if y<12 else 8,cap if r.random()<.56 else None)
            y += d*r.uniform(1.08,1.76)
    for i in range(174):
        y = r.uniform(-.3,23.)
        s = r.choice([-1.,1.])
        x = road(y)+s*(width(y)+r.uniform(.13,.62))
        w = r.uniform(.052,.225)
        boulder(dry,r,(x,y,-.03),(w,.84*w,r.uniform(.50,1.08)*w),r.uniform(0.,6.3),
                steps=9,snow=cap if r.random()<.36 else None)
    dry.finish('驳岸 · 护脚乱石',STONE)
    cap.finish('石间未消的雪',SNOW)
revetment()


def ice_material():
    m = M('岸冰 · 白茬与冰下的气泡')
    crack = m.noise(3.8,(1.1,.81,1.),5,'World',.64)
    cloud = m.noise(.88,(1.,.62,1.5),5,'World',.45)
    pits = m.noise(36.,(1.,1.,1.),3,'World')
    rim = attr(m,'rime')
    branch = m.step(m.mt('ABSOLUTE',m.sub(crack,.51)),.001,.012,1.,0.)
    n = m.add(m.mul(cloud,.55),m.add(m.mul(crack,.28),m.mul(pits,.17)))
    white = m.step(m.add(m.mul(rim,.53),n),.65,.95)
    white = m.mt('MAXIMUM',white,m.mul(branch,.16))
    col = m.mix(white,(.078,.172,.229),(.59,.706,.77))
    normal = m.bump(m.add(cloud,m.mul(crack,.34)),.43,.013)
    sh = m.bsdf(col,m.add(.18,m.mul(white,.56)),normal,.42,IOR=1.31)
    refl = m.n('BsdfGlossy',{'Color':(.63,.82,.96),'Normal':normal,'Roughness':.14}).outputs[0]
    return m.out(veil(m,m.mixsh(m.sub(.30,m.mul(white,.27)),sh,refl),.85))
ICE = ice_material()

def fringes():
    # The shelf sinks through the lake at its free edge. Small separate
    # panes are actually separated by water, including at glancing angles.
    for side in (-1,1):
        seed = 43+side*17
        y = np.r_[np.linspace(-3.,10.,302,endpoint=False),np.linspace(10.,55.,525,endpoint=False),np.linspace(55.,115.,341)]
        u = np.linspace(.76,4.75,57)[::side]
        D,Y = np.meshgrid(u,y,indexing='ij')
        X = road(Y)+side*(D+width(Y)-1.)
        ice = crag(X*.73,Y*.55,seed,4)
        grain = field(7*X,5*Y,seed+8)
        w = 1.71+.66*fb(Y*.21,seed+1,4)+.55*ice+.181*grain
        w += 1.08*np.exp(-((Y-16.)/3.7)**2)+1.27*np.exp(-((Y-47)/5.4)**2)
        w -= .44*ss(24.,30.,Y)*ss(42.,35.,Y)
        rel = D-w
        z = .023+.009*ice+.006*grain-.068*ss(-.08,.13,rel)
        frost = .363+.65*ss(1.92,1.07,D)+.64*ss(-.25,.018,rel)+.31*ice
        p = np.stack([X,Y,z],-1)
        Q = quads_grid(*D.shape)
        Q = Q[z.ravel()[Q].max(1)>-.003]
        surface('堤畔 · 薄冰',p,ICE,Q,{'rime':frost})
    # The same relief that meets the water makes ragged ice in the coves.
    for j,(x,y,h,_) in enumerate(ground):
        X,Y = np.meshgrid(x,y,indexing='ij')
        g = crag(X*.25,Y*.48,640+j,4)
        t = h+.20+.138*g
        zi = .025+.014*g-.087*ss(.114,-.076,t)
        q = quads_grid(*h.shape)
        q = q[(zi.ravel()[q].max(1)>.001)&(h.ravel()[q].min(1)<.38)]
        ix,inds = np.unique(q,return_inverse=True)
        p = np.stack([X,Y,zi],-1).reshape(-1,3)[ix]
        surface('湾中初封',p,ICE,inds.reshape(-1,4),{'rime':(.63+.24*g+.17*ss(.19,.01,t)).ravel()[ix]})
fringes()

# Reeds have jointed stems, twisted blades and branching winter panicles.
# Individual tussocks are rooted below the flooded toe, clear of the paving.
def rush_mat(name,dark,pale,tr):
    m = M(name)
    r = m.n('NewGeometry').outputs['Random Per Island']
    grain = m.noise(65.,(1.,1.,.094),3)
    c = m.mix(m.add(m.mul(r,.67),m.mul(grain,.33)),dark,pale)
    sh = m.mixsh(tr,m.bsdf(c,.81,spec=.18),m.n('BsdfTranslucent',{0:c}).outputs[0])
    return m.out(veil(m,sh,.83))
REED = rush_mat('荻 · 霜梗',(.053,.034,.021),(.31,.228,.142),.24)
SILK = rush_mat('荻 · 散穗',(.27,.19,.112),(.79,.678,.503),.44)
bend_reeds = []
def reed_clump(seed,n,close):
    r = np.random.default_rng(seed)
    b,h = Bag(),Bag()
    for k in range(n):
        foot = np.r_[r.uniform(-.136,.136,2),0.]
        height = r.uniform(.51,1.22)
        lean = np.r_[r.uniform(-.124,.31),r.uniform(-.25,.193),0.]
        arc = np.r_[r.uniform(-.086,.155),r.uniform(-.112,.14),0.]
        def point(t):
            t = np.asarray(t)[...,None]
            return foot+lean*t+np.array([0.,0.,height])*t+arc*t**2
        length = .79 if k%4 else .94
        t = np.linspace(0,length,12 if close else 7)
        b.tube(point(t),r.uniform(.0032,.0068)*(1.-t*.68),6 if close else 4)
        a = r.uniform(0.,math.tau)
        for j in range(5 if close else 3):
            a += r.uniform(2.1,3.78)
            u = r.uniform(.15,.66)
            L = r.uniform(.183,.475)
            wd = r.uniform(.006,.014)
            s = np.linspace(0,1,14 if close else 6)
            sag = r.uniform(.25,1.31)
            A = a+r.uniform(-.6,.6)*s
            turn = r.uniform(-.4,.35)+r.uniform(-1.77,1.77)*s
            dr = np.stack([np.cos(A),np.sin(A),np.zeros_like(s)],1)
            up = np.array([0.,0.,1.])
            cross = np.cross(dr,up)*np.cos(turn[:,None])+up*np.sin(turn[:,None])
            tip = point(u)+L*((.34*s+.32*s**1.5)[:,None]*dr+
                    (.58*s-sag*s**2.17)[:,None]*up)
            w = wd*(.55+.45*np.sin(s*PI))*(1.-s**3.5)
            mid = tip+np.cross(dr,cross)*(.28*w[:,None])
            b.grid(np.stack([tip-w[:,None]*cross,mid,tip+w[:,None]*cross]))
        if (not close and (k%4==0 or k%3==0)): continue
        origin = point(length)
        dir = point(length)-point(length-.15)
        dir /= np.linalg.norm(dir)
        dir[0] += r.uniform(.03,.25)
        L = r.uniform(.125,.246)
        def stem(s):
            v = np.asarray(s)[...,None]
            return origin+L*(v*dir+v*v*np.array([.21,.011,-.14]))
        t = np.linspace(0,1,8)
        h.tube(stem(t),.0016*(1-t*.95),4)
        for i in range(31 if close else 12):
            u = r.uniform(0,.91)
            phi = i*2.4+.4
            length2 = r.uniform(.23,.49)*L*(1-.57*u)
            out = np.array([math.cos(phi),math.sin(phi),0.])
            d = out*r.uniform(.29,.67)+dir
            root = stem(u)
            end = root+d*length2
            h.tube([root,root+length2*(d+out*.14)*.54,end],
                   [.00055,.0028 if close else .0034,.0001],3)
            if close:
                for _ in range(3):
                    start = root+r.uniform(.21,.68)*(end-root)
                    tip = end+r.normal(0,.008,3)+.008*dir
                    h.tube([start,tip],[r.uniform(.00048,.0013),.00007],3)
    stem = b.done(REED,True,'芦根')
    head = h.done(SILK,True,'穗')
    stem.hide_render = head.hide_render = True
    return stem.data,head.data

def sedges():
    r = np.random.default_rng(719)
    high = [reed_clump(111+i,n,True) for i,n in enumerate([7,5,9,6])]
    low = [reed_clump(512+i,n,False) for i,n in enumerate([6,9,4,11,7])]
    def root(data,x,y,scale,rot):
        stalk,head = data
        parent = put(stalk,(x,y,-.116),rot,scale)
        child = put(head,(0,0,0))
        child.parent = parent
        bend_reeds.append((parent,r.uniform(0,6.),scale))
    root(high[0],1.144,1.407,.972,1.71)
    root(high[1],1.361,1.96,1.059,2.49)
    root(high[2],road(7.46)+1.325,7.46,1.07,-.69)
    root(high[3],road(8.21)+1.239,8.21,.755,.59)
    root(high[1],road(4.62)-1.24,4.62,1.22,-.43)
    for y0,side,n in [(9.,1,3),(14.,-1,4),(17.8,1,2),(23.4,-1,3),(26.,1,3),
                      (40.8,-1,4),(48.,1,3),(57.,1,4),(61.,-1,3),(74.,1,5)]:
        for i in range(n):
            y = y0+r.normal(0,.58)
            x = road(y)+side*(width(y)+r.uniform(.212,.545))
            root(low[r.integers(5)],x,y,r.uniform(.49,1.13),r.uniform(-2.,2.))
sedges()

# Small bounded volumes. Suspended snow is advected through the crest,
# with an optically thin, moonlit single-scattering source term.
def vapour(m,density,source,col,centre,dims,name):
    vol = m.n('VolumePrincipled',{'Color':(.0,.0,.0),'Density':density,
                     'Emission Color':col,'Emission Strength':source})
    m.L.new(vol.outputs[0],m.n('OutputMaterial').inputs['Volume'])
    m.m.cycles.emission_sampling = 'NONE'
    b = Bag()
    b.box((0.,0.,0.),dims)
    o = b.done(m.m,False,name)
    o.location = centre
    o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
    return o

def sq(m,v): return m.mul(v,v)
def bell(m,v,width):
    return expo(m,m.mul(sq(m,v),-1./(width*width)))

def drift(origin,L,H,T,index,lake=False):
    m = M('贴水烟岚' if lake else '风雪一缕')
    x,y,z = m.xyz()
    u = m.add(.5,m.mul(x,1./L))
    f = (.077 if lake else .52)
    v = -.255 if lake else -1.82
    # Wind has a slower, denser layer close to the surface.
    large = m.noise(f,(.62,1.,3.4 if lake else 1.58),4,dist=.32)
    advection(m,(v,.037,.016))
    fine = m.noise(f*2.43,(.72,.92,2.47),4,dist=.31)
    advection(m,(v*1.37,-.041,-.043))
    lift = m.mul(m.sub(large,.5),H*1.57)
    curve = m.add(m.mul(m.sub(u,.5),-.31*H),m.mul(m.mt('SINE',m.mul(u,3.5)),H*.27))
    dz = m.sub(m.sub(z,curve),lift)
    shape = m.mul(bell(m,dz,H*.354),bell(m,y,T*.234))
    taper = m.mul(m.step(u,.0,.22),m.step(u,.35,1.,1.,0.))
    mask = m.step(m.add(m.mul(large,.48),m.mul(fine,.52)),.347,.654)
    power = (.039 if lake else .22)*index
    den = m.mul(power,m.mul(shape,m.mul(mask,taper)))
    color = (.296,.426,.573) if lake else (.575,.728,.90)
    return vapour(m,den,den,color,origin,(L,T,H*3.3),'湖上寒烟' if lake else '岭上飞雪')
S.cycles.volume_step_rate = .77
S.cycles.volume_max_steps = 88
drift((-38.7,99.2,10.81),13.8,1.77,5.2,1.27)
drift((-31.7,97.3,8.00),12.2,1.36,4.3,1.04)
drift((-20.9,96.45,5.24),10.4,1.10,4.8,.69)
drift((13.,95.,1.29),162.,2.66,16.2,1.24,True)
drift((-5.,133.3,3.27),195.,3.58,18.3,1.28,True)

def warm_air():
    m = M('灯畔薄雾')
    p = m.co('Object')
    r2 = dot(m,p,p)
    fall = m.mt('DIVIDE',.016,m.add(.017,r2))
    fall = m.mul(m.step(r2,.03,.605,1.,0.),fall)
    return vapour(m,0.,fall,(1.,.205,.012),(0,0,0),(1.62,1.62,1.62),'灯晕')
haze_lamp = warm_air()

# ---- One light, no silhouette. Integrate the easing analytically so that
#      the bob freezes with the feet, also on fractional exposure times.
def eased_integral(t,a,b):
    u = min(1.,max(0.,(t-a)/(b-a)))
    return (b-a)*u**3*(1.-.5*u)+max(0.,t-b)

# The lamp hangs on something: an old post at the lake side of the embankment, an arm, a cord. It only swings a little.
LY=33.6;LX=road(LY)+.80*width(LY);LZ=pavement(LY);ARM=.62;HOOK=np.array([LX-ARM+.05,LY,LZ+2.16]);DROP_=.40
pm=M('灯柱旧木');gr_=pm.noise(1.,(26.,26.,2.2),4);POST=pm.out(pm.bsdf(pm.ramp(gr_,(.3,(.014,.011,.009)),(.7,(.060,.046,.036))),.72,pm.bump(gr_,.4,.004)))
sm_=M('灯柱积雪');SNOWC=sm_.out(sm_.bsdf((.70,.77,.86),.6))
def bar(B,a,b,r0,r1,n=9):
    a,b=np.array(a,float),np.array(b,float);k=np.linspace(0,1,7)[:,None];B.tube(a+(b-a)*k,r0+(r1-r0)*k[:,0],n)
B=Bag();bar(B,(LX+.02,LY,LZ-.35),(LX-.015,LY,LZ+2.42),.066,.052);bar(B,(LX+.16,LY,LZ+2.20),(LX-ARM-.04,LY,LZ+2.225),.034,.026);bar(B,(LX-.01,LY,LZ+1.72),(LX-.36,LY,LZ+2.19),.022,.020);PO_=B.done(POST,True,'灯柱')
B=Bag();B.lathe([(0,.075),(.045,.066),(.072,.035),(.076,.0),(.055,-.012),(0,-.012)],(LX-.015,LY,LZ+2.42),18);bar(B,(LX+.14,LY,LZ+2.243),(LX-ARM,LY,LZ+2.262),.026,.018);B.lathe([(0,.17),(.12,.15),(.27,.085),(.40,.02),(.47,-.05)],(LX+.02,LY,LZ-.02),22);SN_=B.done(SNOWC,True,'灯柱积雪')
def lamp_swing(t):return .050*math.sin(1.55*t+.4)+.018*math.sin(3.4*t),.030*math.sin(1.32*t+1.2)
def lamp_path(t):
    a,b=lamp_swing(t);return HOOK+np.array([math.sin(a)*DROP_,math.sin(b)*DROP_,-DROP_*math.cos(a)])
B=Bag();bar(B,(0,0,DROP_),(0,0,.19),.006,.006,6);B.lathe([(0,.215),(.040,.205),(.088,.180),(.096,.160),(.0,.160)],(0,0,0),20);B.lathe([(0,-.160),(.080,-.160),(.074,-.182),(0,-.190)],(0,0,0),20);bar(B,(0,0,-.19),(0,0,-.40),.010,.004,6);HNG=B.done(POST,True,'灯笼架')
m = M('灯火')
co = m.n('LayerWeight').outputs['Facing']
glow = m.mix(m.step(co,.22,.97),(1.,.219,.016),(1.,.084,.005))
flame = m.out(m.n('Emission',{0:glow,1:8.}).outputs[0])
flame.cycles.emission_sampling = 'NONE'
B = Bag()
B.lathe([(0,-.165),(.078,-.160),(.128,-.105),(.150,-.02),(.147,.045),(.122,.115),(.084,.160),(0,.164)],(0,0,0),28)
lamp = B.done(flame,True,'一灯')
lamp.visible_shadow = False
lp = light('POINT',(0,0,0),None,23.,(1.,.228,.043),.135,'灯下微明')
for f in range(-2,N+3):
    lamp_time = (f - JOIN if macro else f)/FPS
    sw=lamp_swing(lamp_time)
    for o in (lamp,HNG):o.rotation_euler=(-sw[1],-sw[0],0);o.keyframe_insert('rotation_euler',frame=f)
    for o in (lamp,lp,haze_lamp,HNG):
        o.location = lamp_path(lamp_time)
        o.keyframe_insert('location',frame=f)

# ---- crane, lens and focus
K = []
for t in np.linspace(-.28,4.45,24):
    u = t/4.125
    s = .5-.5*math.cos(PI*u)
    s = .16*u+.84*s
    eye = np.array([.64+2.12*s,.575*(1.-math.exp(-1.05*t))+.045*t,.529+5.42*s])
    pitch = .021+.003*s
    yaw = .012-.025*s
    target = eye+np.array([yaw,1.,pitch])*47.
    K.append((t,*eye,*target,38.6-5.3*s,1./(.83-.812*e5(.13,1.35,t)),3.5+3.2*s))
cam = camera(K,100,sm=.108,shutter=.37)
if macro:
    rise(cam,True)
elif min(FR) < 37:
    approach_cam = camera(K,100,sm=.108,shutter=.37)
    rise(approach_cam,False)
    approach_cam.data.clip_end = 3500.
    approach_cam.data.dof.aperture_blades = 9
    S.camera = cam
# The crane descends on the outside of the second bend. Use the original
# camera keys, including their shutter handles, up to the last 0.8 s.
def snow_pass():
    marks=[(81,2.62,.75,5.64,33.6,53,0),
           (84,2.35,1.73,5.53,34.2,35,-.006),
           (87,1.01,6.65,4.62,36.,21,-.023),
           (90,-1.31,14.39,3.09,39.,12,-.061),
           (93,-3.35,21.41,1.63,43.,5.5,-.100),
           (95,-4.00,23.84,.986,50.,2.86,-.132),
           (97,-4.153,24.83,.745,82.,1.60,-.202),
           (99,-4.225,25.13,.668,196.,1.17,-.36),
           (102,-4.266,25.23,.648,197.,1.11,-.37)]
    for f in range(81,103):
        S.frame_set(f)
        d=cam.data
        v=e(81,85,f)
        x,y,z,lens,focus,shift=rail(f,marks)
        cam.location=cam.location.lerp(Vector((x,y,z)),v)
        pitch=math.radians(1.37-.575*(f-81))
        rot=Vector((-.012,1.,math.tan(pitch))).to_track_quat('-Z','Y')
        rot.make_compatible(cam.rotation_quaternion)
        cam.rotation_quaternion=cam.rotation_quaternion.slerp(rot,e(81,82,f))
        d.shift_y=shift
        d.lens+=(lens-d.lens)*v
        d.dof.focus_distance+=(focus-d.dof.focus_distance)*v
        d.dof.aperture_fstop+=v*(6.6-d.dof.aperture_fstop)
        d.dof.aperture_fstop+=0.+4.5*e(91,99,f)
        for obj,key in ((cam,'location'),(cam,'rotation_quaternion'),(d,'lens'),(d,'shift_y'),
                        (d.dof,'focus_distance'),(d.dof,'aperture_fstop')):
            obj.keyframe_insert(key,frame=f)
if not macro:
    snow_pass()
else:
    landscape = [o for o in S.objects if o not in board_group and o not in (waterbody,cam)
                 and not o.hide_render and o.type == 'MESH']
    light_pair = [(o,o.data.energy) for o in S.objects if o.type=='LIGHT' and o.data.type=='SUN']
    S.render.motion_blur_shutter = .37

flakes = fall(macro)
cam.data.clip_end = 3500
cam.data.dof.aperture_blades = 9
S.cycles.use_light_tree = False
vertex_count = sum(len(o.data.vertices) for o in S.objects if o.type=='MESH' and not o.hide_render)
print('BUILD %.2fs, %d source verts, %d incl. instances, %d objects'%(
      time.perf_counter()-start_build,sum(len(me.vertices) for me in bpy.data.meshes),
      vertex_count,len(S.objects)),flush=True)
def setup(f):
    tick = time.perf_counter()
    if not macro:
        S.camera = approach_cam if f<37 else cam
    t = (f - JOIN if macro else f)/FPS
    if macro:
        play(f)
        waterbody.data.materials[0] = PANEL if f<108 else LK
        for o in landscape:
            if o.hide_render != (f<82):
                o.hide_render = f<82
        for o,power in light_pair:
            o.data.energy = power*e5(89,105,f)
            o.hide_render = f < 89
        lp.hide_render = f < 82
    for o in flakes:
        if o.hide_render != (f<55 if macro else f>=35):
            o.hide_render = (f<55 if macro else f>=35)
    for socket,vel in move_maps:
        socket.default_value = vel*t
    for o,phase,scale in bend_reeds:
        o.rotation_euler.x = .017*math.sin(1.67*t+phase)
        o.rotation_euler.y = .036*math.sin(1.51*t+.5*phase)+.013*math.cos(2.83*t+phase)
    lp.data.energy = 23.+.42*math.sin(t*5.3)+.23*math.sin(t*9.6)
    print('SETUP %.5fs'%(time.perf_counter()-tick),flush=True)
run(setup,expo=.54,glare=.38,bounces=4,clamp=6.)

