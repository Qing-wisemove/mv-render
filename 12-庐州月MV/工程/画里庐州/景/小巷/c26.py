"""研色 · 24 fps.  Run yanse26.py and elm26.py outside Blender to rebuild fen26/.
blender -b -t 3 -P c26.py -- test 640 12 0,16,33,65,95 CPU
"""
import os, math, time
from pathlib import Path
here = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(here, 'lib.py'), encoding='utf8').read())
# Only drop coordinates are imported. No SciPy, Numba or PIL in Blender.
import importlib.util
spec = importlib.util.spec_from_file_location('yanse26', os.path.join(here,'yanse26.py'))
flow26 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(flow26)
DISH, DROPS, PIG = flow26.DISH.copy(), flow26.DROPS, flow26.PIG
DISH[3]=(-.087,.068,.0385,.78)
N = 96
assert flow26.N == N
OUT = os.path.abspath(OUT)
CACHE = Path(here)/'fen26'
S.render.fps=24
S.frame_start=0
S.frame_end=N-1
S.unit_settings.system='METRIC'
S.cycles.caustics_reflective=False
S.cycles.caustics_refractive=False
S.cycles.blur_glossy=.5
S.cycles.diffuse_bounces=1
S.cycles.glossy_bounces=1
S.cycles.transmission_bounces=3
rng=np.random.default_rng(2671)
TAU=math.tau

def product(m,*factors):
    a=factors[0]
    for p in factors[1:]:a=m.mul(a,p)
    return a

def radius(m,x,y):
    return m.mt('SQRT',m.add(m.mul(x,x),m.mul(y,y)))

def gauss(m,x,w):
    return m.mt('EXPONENT',m.mul(-1/(w*w),m.mul(x,x)))

def vop(m,op,x,y):
    return m.n('VectorMath',{0:x,1:y},operation=op).outputs[0]

def add_sh(m,a,b):
    return m.n('AddShader',{0:a,1:b}).outputs[0]

# A planed, rubbed table. Long dark pores run through the growth bands.
# Coarser, wandering annual rings show where a board was cut off-axis.
def elm():
    m=M('老榆 · 油蜡下的棕眼')
    x,y,z=m.xyz()
    uv=m.n('CombineXYZ',{0:m.add(.5,m.mul(x,1/.512)),1:m.add(.5,m.mul(y,1/.32))}).outputs[0]
    field=m.img(str(CACHE/'old_elm.png'),uv,'Non-Color',ext='EXTEND')
    field.interpolation='Linear'
    fig,h,rough=m.n('SeparateXYZ',{0:field.outputs[0]}).outputs
    c=m.ramp(fig,(.19,(.004,.0023,.0017)),(.36,(.015,.0068,.0042)),
             (.493,(.036,.0163,.0098)),(.595,(.066,.033,.017)),(.785,(.134,.071,.036)))
    wax=m.step(rough,.27,.72,.315,.545)
    return m.out(m.bsdf(c,wax,m.bump(h,.38,.000265),.25,**{'Coat Weight':.06,'Coat Roughness':.28}))
board=elm()
for j,(y0,y1) in enumerate([(-.35,-.104),(-.104,.048),(.048,.198),(.198,.36)]):
    b=Bag()
    b.box((-.175*j,(y0+y1)*.5,-.016), (1.87,y1-y0-.00046,.032))
    o=bevel(b.done(board,name='榆案'),.00075,3)
    o.rotation_euler[2]=-.102
    o.location.z=[-.00008,0.,.00006,0.][j]

# The ware is thrown by hand. All surfaces use the same angular offset so
# the water climbing the glaze meets even the slightly oval mouth.
R0=.059
RW=.05518
WZ=.01215
def wave_r(a,i):
    return 1+.0047*np.cos(2*a+i*2.41)+.0025*np.sin(3*a+1.1*i)+.0012*np.sin(7*a+i)+.0007*np.cos(13*a+i*1.61)
def around(i,P):
    x,y,r,sz=DISH[i]
    return P*(r/R0,r/R0,sz)+(x,y,.00007)

def circular(i,r,z,a):
    rx=r*wave_r(a,i)
    return around(i,np.stack([rx*np.cos(a),rx*np.sin(a),z+0*a],-1))

def porcelain(i):
    m=M('影青白釉 %d'%i)
    X,Y,Z=m.xyz()
    x,y,r,sz=DISH[i]
    u,v=m.sub(X,x),m.sub(Y,y)
    rr=radius(m,u,v)
    co=m.co()
    glaze=m.noise(58,d=4,dist=.18)
    grit=m.noise(722,d=2)
    flea=m.noise(1770,d=2,loc=(0,2,1))
    bend=m.n('TexNoise',{'Vector':co,'Scale':82.,'Detail':3.,'Roughness':.58}).outputs[1]
    tc=vop(m,'ADD',co,vop(m,'MULTIPLY',bend,(.005,.005,.0025)))
    cr=m.n('TexVoronoi',{'Vector':tc,'Scale':183.,'Randomness':1.},feature='DISTANCE_TO_EDGE',voronoi_dimensions='2D').outputs[0]
    fine=m.n('TexVoronoi',{'Vector':co,'Scale':344.},feature='DISTANCE_TO_EDGE',voronoi_dimensions='2D').outputs[0]
    hair=m.add(m.mul(m.step(cr,.023,.001),.86),m.mul(m.step(fine,.016,.0),.26))
    craze=product(m,hair,m.step(glaze,.31,.67,.24,1.))
    line=m.step(rr,r*.951,r*.989)
    clay=m.ramp(glaze,(.28,(.53,.625,.595)),(.51,(.705,.755,.705)),(.71,(.795,.788,.724)))
    iron=m.mul(m.step(flea,.711,.81),m.step(grit,.55,.72))
    clay=m.mix(m.mul(craze,.49),clay,(.178,.159,.102))
    clay=m.mix(iron,clay,(.078,.051,.036))
    rim=product(m,line,m.step(Z,sz*.014,sz*.0164),m.add(.31,m.mul(.42,glaze)))
    clay=m.mix(rim,clay,(.87,.787,.65))
    # The rolled inner wall occludes part of the window. A cool boundary
    # line and a very narrow band of focused light meet at the contact.
    line=m.mul(gauss(m,m.sub(rr,r*.918),r*.019),m.step(Z,.0149*sz,.0120*sz))
    bed=m.mul(m.step(rr,r*.964,r*.864),m.step(Z,.0139*sz,.0106*sz))
    clay=m.mix(bed,clay,vop(m,'MULTIPLY',clay,(.696,.793,.816)))
    clay=m.mix(m.mul(line,.74),clay,(.059,.088,.084))
    # A wavering line of concentrated light thrown onto the curved bed.
    # Modulate the broken arcs independently of the travelling impact waves.
    ph=m.val('相位',0.)
    ripple=m.add(m.mul(1320.,rr),m.add(ph,m.mul(34.,glaze)))
    wav=m.mt('SINE',ripple)
    stripe=m.sub(rr,m.mul(r,m.add(.825,m.mul(.10,m.sub(glaze,.5)))))
    stripe=m.add(stripe,m.mul(wav,.00069))
    caust=m.mul(gauss(m,stripe,.00083),m.add(.045,m.mul(.79,m.step(glaze,.458,.596))))
    accent=m.mul(m.step(wav,.54,.99),m.mul(m.step(glaze,.45,.595),gauss(m,m.sub(rr,r*.757),.005)))
    clay=m.mix(m.add(caust,m.mul(accent,.23)),clay,(1.79,1.72,1.42))
    h=m.add(m.mul(.28,grit),m.mul(.76,glaze))  # crazing lies below the clear coat
    nor=m.bump(h,.24,.00008)
    sh=m.bsdf(clay,m.add(.151,m.mul(.089,grit)),nor,.44,**{'Coat Weight':.3,'Coat Roughness':.116,'Coat Normal':nor})
    return m.out(sh),ph

def vessel(i):
    mat,phase=porcelain(i)
    profile=prof([(0,.0023),(.013,.0022),(.023,.00196),(.026,.00145),
                  (.0265,.00038),(.0271,.00002),(.029,.0),(.0296,.00049),(.0305,.00165),
                  (.039,.00247),(.045,.00356),(.0505,.00515),(.0542,.00710),
                  (.0570,.0102),(.0586,.0131),(.059,.01486),(.05887,.01584),
                  (.05837,.01644),(.05767,.01668),(.05693,.01655),(.05635,.01601),
                  (.05572,.01488),(.05514,.01351),(.05432,.01202),(.052,.00998),
                  (.049,.00827),(.044,.00644),(.036,.00520),(.029,.00485),
                  (.021,.00463),(.012,.00455),(0,.00453)],4)
    a=np.linspace(0,TAU,256,endpoint=False)[:,None]
    r,z=profile.T
    z=z+(r/R0)**4*(.000125*np.sin(3*a+i)+.000081*np.sin(5*a+1.48*i)+.000029*np.sin(14*a+i))
    b=Bag();b.grid(circular(i,r,z,a),True)
    b.done(mat,True,'水碟 · %d'%i)
    return phase

PHASE=[vessel(i) for i in range(len(DISH))]

# A single refracting interface above each saucer. Evaluate the small
# reflected part against the lamp and the slats analytically to avoid
# undersampling their 2% Fresnel term at only 12 samples.
def water_skin():
    m=M('清水 · 灯与漏窗')
    g=m.n('NewGeometry')
    n=g.outputs['Normal']
    ray=vop(m,'REFLECT',vop(m,'MULTIPLY',g.outputs['Incoming'],(-1.,-1.,-1.)),n)
    dx,dy,dz=m.n('SeparateXYZ',{0:ray}).outputs
    fresnel=m.n('Fresnel',{'IOR':1.332,'Normal':n}).outputs[0]
    proj=m.mt('DIVIDE',1.,m.mt('MAXIMUM',dz,.045))
    x,y,z=m.xyz('World')
    u=m.add(x,product(m,dx,proj,.38))
    v=m.add(y,product(m,dy,proj,.38))
    pu=m.add(u,m.mul(v,.19))
    pv=m.sub(v,m.mul(u,.19))
    win=product(m,m.step(pu,.014,.042),m.step(pu,.30,.25),m.step(pv,.007,.046),m.step(pv,.212,.165))
    bar=m.step(m.mt('ABSOLUTE',m.mt('SINE',m.mul(pu,63))),.025,.31,.27,1.)
    rail=m.step(m.mt('ABSOLUTE',m.mt('SINE',m.mul(pv,33))),.018,.19,.2,1.)
    win=product(m,win,bar,rail,m.step(dz,.15,.6))
    dist=radius(m,m.add(dx,.723),m.sub(dy,.31))
    disk=m.mul(m.step(dist,.235,.148),m.step(dz,.24,.44))
    sky=m.mix(win,(.066,.081,.097),(1.19,1.75,2.05))
    col=m.mix(disk,sky,(36.,20.,8.))
    d1=radius(m,m.add(u,.187),m.sub(v,.086))
    lampfall=m.add(m.mul(gauss(m,d1,.022),.065),m.mul(m.step(d1,.0078,.0047),.65))
    col=m.mix(lampfall,col,(25.,16.,8.7))
    lamp=m.n('Emission',{0:col,1:fresnel}).outputs[0]
    glass=m.n('BsdfRefraction',{'Color':(.974,.985,.984),'IOR':1.332,'Roughness':.004,'Normal':n}).outputs[0]
    return m.out(add_sh(m,lamp,glass))

water=water_skin()
class Pool:
    def __init__(self,i):
        a=np.linspace(0,TAU,224 if i==0 else 152,endpoint=False)[:,None]
        r=np.linspace(RW+.00036,.0,156 if i==0 else 103)[None,:]
        # Contact angle varies around the mouth. Keep a narrow overlap inside
        # the wall, where the line of contact cannot be seen from above.
        z=WZ+.00146*np.exp((r-RW)/.00165)*(1+.066*np.sin(a*3+i)+.037*np.cos(a*5+1.48*i))
        q=circular(i,r,z,a)
        self.p=q.copy()
        self.env=np.clip((RW-r)*780,0,1)
        self.hits=[]
        if i<len(DROPS):
            for f,x,y,wx,wy,d,rot in DROPS[i][::3]:
                rd=np.hypot(r*np.cos(a)/RW-x,r*np.sin(a)/RW-y)
                self.hits.append((f,d,rd))
        self.base_z=q[...,2]
        b=Bag();b.grid(q,True)
        self.o=b.done(water,True,'凹月面 %d'%i)
        self.o.visible_shadow=False
        self.o.visible_diffuse=False
        self.o.visible_glossy=False
    def at(self,f):
        h=0.
        for t,d,rd in self.hits:
            age=f-t
            if age<0 or age>20:continue
            r=rd-.105*age
            w=.104+.012*age
            h+=d*.000146*np.exp(-(r/w)**2-age*.117)*np.cos(50*r-1.1*age)
        self.p[...,2]=self.base_z+self.env*h
        setco(self.o,self.p)

POOLS=[Pool(i) for i in range(5)]

# The channels are sampled in *different ray positions*. Each stratum
# follows the rise of the ceramic floor, so it gets thinner in the shallows.
# The coloured transmission and the light returned from a stratum are
# integrated separately. This retains the glaze beneath the faintest wash.
def pigment(i):
    first=CACHE/PIG[i]/'f0000.png'
    if not first.is_file():
        raise FileNotFoundError('Missing density bake. Run python yanse26.py outside Blender: '+str(first))
    im=bpy.data.images.load(str(first))
    im.source='SEQUENCE'
    im.colorspace_settings.name='Non-Color'
    im.use_fake_user=True
    return im

def density_at(m,im,uv,layer):
    tex=m.n('TexImage',{'Vector':uv})
    tex.image=im
    tex.interpolation='Linear'
    tex.extension='EXTEND'
    user=tex.image_user
    user.frame_duration=N
    user.frame_start=0
    user.frame_offset=-1  # f0000 is shot frame 0, not 1.
    user.use_auto_refresh=True
    return m.n('SeparateXYZ',{0:tex.outputs[0]}).outputs[layer]

def wash(i,layer,im):
    m=M('%s · %s'%(PIG[i],('浮','悬','沉')[layer]))
    uv=m.co('UV')
    val=density_at(m,im,uv,layer)
    # Texture stores 1-exp(-1.4 * rho). Beer-Lambert is a power of 1-v.
    substrate=m.noise(1300.,d=2,loc=(.6*layer,3,1))
    dust=m.noise(5600.,d=1,loc=(.1,layer,0))
    gran=m.add(m.mul(.43,substrate),m.mul(.57,dust))
    k=([3.14,2.21,1.95],[3.03,2.68,2.18],[2.7,2.4,1.85])[i][layer]
    tau=m.mt('POWER',m.mt('MAXIMUM',m.sub(1.,val),.002),m.mul(k,m.add(.63,m.mul(.74,gran))))
    a=m.sub(1.,tau)
    tint=[(.082,.37,.248),(.064,.223,.49),(.81,.48,.073)][i]
    # Cross-section of the mineral, including its fine, light-catching edge.
    palette=[
        [((.059,.197,.137),(.009,.049,.034)),((.030,.138,.103),(.005,.034,.026)),((.029,.125,.094),(.004,.026,.021))],
        [((.050,.121,.221),(.013,.045,.116)),((.017,.077,.177),(.004,.025,.064)),((.010,.046,.105),(.003,.019,.053))],
        [((.46,.233,.025),(.19,.065,.003)),((.36,.153,.01),(.14,.041,.002)),((.34,.116,.007),(.09,.030,.001))]]
    lightcol,darkcol=palette[i][layer]
    body=m.mix(m.step(val,.085,.76),lightcol,darkcol)
    # Radiance at the edge of a filament is higher on the lamp side.
    U,V,Z=m.n('SeparateXYZ',{0:uv}).outputs
    sun=m.add(m.mul(m.sub(1.,U),.48),m.mul(V,.32))
    scatter=product(m,a,m.add(.52,sun),m.add(.54,m.mul(.95,gran)))
    if i==0:
        # Oblique illumination through a rolled edge. A second, upstream
        # density sample darkens the far side of each fold.
        p=vop(m,'ADD',uv,(-.012,.008,0.))
        upstream=density_at(m,im,p,layer)
        relief=m.step(m.sub(val,upstream),-.19,.19,.54,1.56)
        scatter=m.mul(scatter,relief)
    scatter=m.n('Emission',{0:body,1:scatter}).outputs[0]
    absorb=m.mix(m.mul(a,.78),(1.,1.,1.),tint)
    through=vop(m,'MULTIPLY',absorb,m.n('CombineXYZ',{0:tau,1:tau,2:tau}).outputs[0])
    trans=m.n('BsdfTransparent',{'Color':through}).outputs[0]
    return m.out(add_sh(m,trans,scatter))

def stratum(i,layer,im):
    a=np.linspace(0,TAU,145)[:,None]
    r=np.linspace(RW+.00016,.0,58)[None,:]
    floor=np.interp(r,[0,.012,.021,.029,.036,.044,.049,.052,.05432,.0554],
                      [.00453,.00455,.00463,.00485,.0052,.00644,.00827,.00998,.01202,.0139])
    free=WZ+.00146*np.exp((r-RW)/.00165)
    w=[.90,.54,.125][layer]
    z=floor+(free-floor)*w
    uv=np.stack([.5+.499*r/RW*np.cos(a),.5+.499*r/RW*np.sin(a)],-1)
    o=gridmesh(circular(i,r,z,a),wash(i,layer,im),uv,True,'矿色悬层')
    o.visible_shadow=False
    o.visible_diffuse=False
for i in range(3):
    im=pigment(i)
    for layer in range(3):stratum(i,layer,im)

# Shards are individually tumbling grains of ground stone. Their landing
# centres and impact times come from exactly the same pinches as the solver.
def mineral(i):
    m=M(PIG[i]+' · 石屑')
    deep=[(.008,.070,.043),(.005,.039,.131),(.485,.141,.006)][i]
    pale=[(.19,.46,.251),(.083,.248,.465),(.83,.546,.103)][i]
    gleam=[(1.,.82,.48),(.83,.925,1.),(1.,.698,.234)][i]
    val=m.n('NewGeometry').outputs['Random Per Island']
    co=m.mix(val,deep,pale)
    glint=m.n('VectorMath',{0:m.n('NewGeometry').outputs['Normal'],1:(-.394,.171,.903)},operation='DOT_PRODUCT').outputs['Value']
    z=m.xyz('World')[2]
    k=product(m,m.step(z,DISH[i][3]*.0115,DISH[i][3]*.023,.08,1.),m.step(glint,.939,.995),m.add(2.6,m.mul(13.,val)))
    return m.out(m.bsdf(co,.29,spec=.49,**{'Metallic':.16,'Emission Color':gleam,'Emission Strength':k}))

MINERALS=[mineral(i) for i in range(3)]
class Pinch:
    def __init__(self,i):
        self.i=i
        data=[]
        for t,x,y,sx,sy,q,ang in DROPS[i]:
            for k in range(int(140*q)+18):
                u,v=rng.normal(size=2)
                spread=1.07+(rng.random()<.11)*1.22
                u,v=u*sx*spread,v*sy*spread
                data.append((t+np.clip(rng.normal(0,.83),-2,2),
                    x+u*math.cos(ang)-v*math.sin(ang),y+v*math.cos(ang)+u*math.sin(ang)))
        self.dt,dx,dy=np.array(data).T
        n=len(data)
        x,y,rad,sz=DISH[i]
        k=rad*RW/R0
        self.x=x+k*dx; self.y=y+k*dy; self.z=WZ*sz+.00007
        self.r=.000146*np.clip(rng.lognormal(0,.72,n),.38,4.8)
        self.vz=rng.uniform(.008,.018,n)
        self.sinking=rng.uniform(.00023,.00074,n)
        self.depth=sz*np.maximum(.0018,.0071-.007*(dx**2+dy**2)**2)
        self.fall=rng.uniform(5.3,7.3,n)
        self.vx=rng.normal([.0035,-.0041,.0044][i],.0019,n)
        self.vy=rng.normal([-.0017,-.0022,.0021][i],.0016,n)
        self.spin=rng.normal(1.1,.6,n)
        self.phase=rng.random(n)*TAU
        self.life=rng.uniform(3.2,15.2,n)
        self.float=rng.uniform(.00008,.00053,n)
        # Octahedra with unequal facets. One mesh update per dish.
        self.shape=np.array([[1,0,0],[.13,.83,0],[-1.,.14,0],[-.18,-1.,.1],[0,.03,.66],[.2,-.1,-.74]])
        self.shape=self.shape[None]*rng.uniform(.62,1.25,(n,6,3))
        faces=np.array([(k,(k+1)%4,4) for k in range(4)]+[((k+1)%4,k,5) for k in range(4)])
        F=(faces[None]+6*np.arange(n)[:,None,None]).reshape(-1,3)
        self.o=mesh(self.vertices(-2),F,MINERALS[i],name='落粉 · '+PIG[i])
        self.o.visible_shadow=False
    def vertices(self,f):
        t=f-self.dt
        air=np.clip(-t,0,self.fall)
        sub=np.minimum(np.maximum(t,0),self.life)
        x=self.x-self.vx*air+self.float*sub*np.cos(self.phase)+.14*self.vx*np.minimum(sub,2.)
        y=self.y-self.vy*air+self.float*sub*np.sin(self.phase)+.14*self.vy*np.minimum(sub,2.)
        z=self.z+self.vz*air+.0019*air**2-np.minimum(self.depth,self.sinking*sub)
        a=self.phase+self.spin*(.31*sub-air)
        b=self.phase*.53+a*.72
        s,c=np.sin(a)[:,None],np.cos(a)[:,None]
        w,q=np.sin(b)[:,None],np.cos(b)[:,None]
        X,Y,Z=np.moveaxis(self.shape,-1,0)
        A=X*c-Y*s
        B=X*s+Y*c
        d=self.r*ss(-self.fall,-self.fall+2.9,t)*(1.-ss(.3*self.life,self.life,t))
        p=np.stack([A,B*q-Z*w,B*w+Z*q],axis=2)*d[:,None,None]
        return p+np.stack([x,y,z],axis=1)[:,None,:]
    def at(self,f):
        active=self.dt.min()-8.0<f<self.dt.max()+16.
        self.o.hide_render=not active
        if active:setco(self.o,self.vertices(f))

POWDER=[Pinch(i) for i in range(3)]

# A small, used wool brush and a finer weasel brush at the near edge.
# Turned horn sockets, binding thread, tarnished metal and a few stray hairs.
def scholar_brush(index,end,yaw,r,tuft):
    end=np.asarray(end)
    u=np.array([math.cos(yaw),math.sin(yaw),.0])
    v=np.array([-u[1],u[0],0.])
    z=np.array([0.,0.,1.])
    def P(d,side=0,lift=0):
        return end+u*np.asarray(d)[...,None]+v*np.asarray(side)[...,None]+z*np.asarray(lift)[...,None]
    m=M('斑竹' if not index else '乌漆')
    fi=m.noise(830,(.033,1,1),4,dist=.18)
    spot=m.noise(45,d=4)
    c=m.ramp(fi,(.31,(.087,.038,.009)),(.53,(.39,.17,.041)),(.72,(.51,.32,.107)))
    if index:c=m.mix(m.mul(spot,.19),(.016,.009,.008),c)
    c=m.mix(m.mul(.55,m.step(spot,.56,.68)),c,(.03,.011,.003))
    shaft=m.out(m.bsdf(c,.32,m.bump(fi,.15,.00013),.39,**{'Coat Weight':.31,'Coat Roughness':.16}))
    horn=plain('乌角',(.009,.006,.004),(.041,.023,.014),250.,.26,.14,.00004)
    m=M('旧铜');st=m.noise(272,d=4)
    metal=m.out(m.bsdf(m.mix(st,(.12,.043,.012),(.62,.32,.080)),.30,**{'Metallic':.84}))
    def turn(name,mat,profile):
        # Use local shaft-space coordinates for the fibres in the bamboo.
        a=np.linspace(0,TAU,36,endpoint=False)[:,None]
        l,sz=np.asarray(profile).T
        b=Bag();b.grid(np.stack([l+0*a,r*sz*np.cos(a),r*sz*np.sin(a)],axis=2),True)
        o=b.done(mat,True,name)
        o.location=end;o.rotation_euler[2]=yaw
    turn('笔管',shaft,[(-.232,1.18),(-.217,1.16),(-.149,1.06),(-.105,1.03),(-.073,1.014),(-.032,.996),(-.012,.984)])
    turn('笔斗',horn,[(-.016,.95),(-.015,1.05),(-.0142,1.075),(-.0137,1.039),(-.0128,1.01),(-.009,1.),(-.005,1.04),(-.003,1.054),(-.001,1.11),(-.00045,1.09),(0,1.03),(.0002,.88),(.0002,.0)])
    for d,w in [(-.0145,.00057),(-.0125,.00024),(-.0031,.00058),(-.0022,.00023)]:
        turn('铜丝',metal,[(d-w,1.025),(d-w*.8,1.075),(d,1.084),(d+w*.8,1.075),(d+w,1.025)])
    m=M('入墨的笔毫')
    co=m.co('UV');a,b,_=m.n('SeparateXYZ',{0:co}).outputs
    hair=m.noise(177,(1,.022,.2),3,kind='UV',dist=.18)
    root=(.43,.286,.147) if not index else (.58,.526,.414)
    ink=(.012,.016,.012) if not index else (.023,.014,.008)
    fac=m.step(m.add(b,m.mul(m.sub(hair,.5),.40)),.07 if not index else .24,.78)
    col=m.mix(fac,m.mix(hair,root,(.13,.078,.046)),ink)
    mat=m.out(m.bsdf(col,m.sub(.47,m.mul(fac,.21)),m.bump(hair,.21,.000028)))
    def filament(t,a,k):
        bulge=np.sqrt(np.maximum(0.,1-t**1.57))*(.96+.16*np.sin(4.6*t))*(1-.54*t**2.7)
        return P(t*tuft,-.00108*t*t+r*k*bulge*np.sin(a),-.00123*t**2.3+r*k*bulge*np.cos(a))
    a,t=np.meshgrid(np.linspace(0,TAU,114),np.linspace(0,1,38),indexing='ij')
    gridmesh(filament(t,a,.975+.021*np.sin(a*22+t*4)),mat,np.stack([a/TAU,t],-1),True,'锋')
    b=Bag()
    for j in range(36):
        a0=rng.uniform(0,TAU)
        t=np.linspace(0,rng.uniform(.64,1.045),16)
        pts=filament(t,a0,.985+rng.random()*.059)
        pts+=v*rng.normal(0,.00044)*t[:,None]**3
        b.tube(pts,np.linspace(.000038,.000008,len(t)),4)
    b.done(plain('游丝',(.021,.012,.007),(.11,.067,.036),561,.44,.11,.00002),True,'散毫')

scholar_brush(0,(-.057,-.072,.0098),.151,.00455,.035)
scholar_brush(1,(-.074,-.090,.0080),.087,.0032,.0265)
def rest():
    # A three-peaked stone brush mountain. Its saddles are just below the shafts.
    b=Bag()
    y=np.linspace(-.107,-.064,103)
    a=np.linspace(0,TAU,43,endpoint=False)[:,None]
    w=.0056*np.maximum(.001,1-((y+.0865)/.0215)**6)**.35
    h=.0048+.0083*np.exp(-((y+.1045)/.0049)**2)+.0108*np.exp(-((y+.0878)/.003)**2)+.0091*np.exp(-((y+.068)/.0041)**2)
    h=h+.00039*fb(y*150,709,3)
    h*=np.maximum(.0001,1.-((y+.0865)/.0215)**12)**.46
    b.grid(np.stack([-.118+w*np.cos(a)+.00071*np.sin(y*1134),y+0*a,h*(.45+.52*np.sin(a))],axis=2),True)
    m=M('笔山 · 青石')
    cloud=m.noise(121.,(.81,1.,1.7),6,dist=.62)
    c=m.ramp(cloud,(.35,(.016,.039,.035)),(.61,(.085,.129,.112)),(.65,(.17,.196,.147)))
    b.done(m.out(m.bsdf(c,.316,m.bump(cloud,.29,.00026))),True,'笔山')
rest()


def spill():
    # A little water left on the wood after rinsing the brushes.
    prng=np.random.default_rng(111)
    b=Bag()
    for cx,cy,count,dx,dy in [(-.032,.071,9,.012,.004),(.063,.006,7,.005,.008),
                              (.148,-.044,10,.010,.010),(-.135,.032,6,.014,.008),
                              (-.029,-.061,7,.008,.003),(.009,-.078,5,.005,.007)]:
        for j in range(count):
            x=cx+prng.normal(0,dx);y=cy+prng.normal(0,dy)
            r=.00024+prng.power(.66)*.00135
            if j==0:r=.00215
            if any(math.hypot(x-X,y-Y)<sz+r+.001 for X,Y,sz,H in DISH):continue
            a=np.linspace(0,TAU,24,endpoint=False)[:,None]
            t=np.linspace(1.,0,9)
            s=t*r*(1+.069*np.sin(2*a+j)+.036*np.cos(3*a-1.3*j))
            p=np.stack([x+s*np.cos(a),y+.89*s*np.sin(a),.000019+r*.58*(1.-t*t)**.83+0*a],-1)
            b.grid(p,True)
    o=b.done(water,True,'洗笔余珠')
    o.visible_shadow=False

spill()

# Lamplight from the left and the wide, quiet shadow of the blue window.
world((.036,.062,.092),(.052,.071,.083),.46)
LAMP=light('AREA',(-.213,.082,.141),(-.047,-.007,.004),.44,(1.,.613,.322),.107,'纸灯',shape='DISK')
COOL=light('AREA',(.148,.157,.224),(.028,.004,0),.73,(.398,.654,.91),.203,'夜窗',shape='RECTANGLE',size_y=.185)
EDGE=light('AREA',(-.056,-.198,.104),(-.025,-.035,.015),.056,(.48,.64,.78),.135,'案前',shape='RECTANGLE',size_y=.024)
# Physical dolly, fixed prime. At the last mark even the four corners
# of the gate are under the lip. The optical axis stays vertical.
marks=[(-.32,.006,-.007,.428,4.2),(0.,.004,-.005,.411,4.15),
       (.72,.0015,-.0005,.370,4.2),(1.42,.000,.0035,.316,4.5),
       (2.,-.003,.005,.259,5.0),(2.55,-.004,.006,.201,6.5),
       (3.08,-.0024,.0106,.140,8.8),(3.57,-.0008,.01666,.092,12.4),
       (4.04,.0002,.023,.0615,15.1),(4.30,.0009,.0245,.054,16.)]
mm=61.
K=[(t,x,y,.009+width*mm/36,x,y,0.,mm,width*mm/36+.0016*e(2.9,3.96,t),stop) for t,x,y,width,stop in marks]
zero=Vector((0.,0.,-1.)).to_track_quat('-Z','Y').to_euler().z
cam=camera(K,N,sm=.20,shutter=.34,roll=lambda t:math.radians(-4.1+1.2*t+3.5*e(-.25,4.41,t))-zero)

def setup(f):
    begin=time.perf_counter()
    t=f/24
    for group in POWDER:group.at(f)
    for i in range(3):POOLS[i].at(f)
    for i,p in enumerate(PHASE):
        p.default_value=.64*math.sin(t*2.64+i*3.9)+.3*math.cos(t*4.2-i*1.13)+i*1.73
    LAMP.data.energy=.44*(1+.009*math.sin(6.5*t)+.004*math.sin(8.1*t+1.5))
    print('setup(%d) %.4fs'%(f,time.perf_counter()-begin),flush=True)
print('c26 | unique vertices',sum(len(me.vertices) for me in bpy.data.meshes),flush=True)
run(setup,expo=.30,bounces=3,glare=.15,clamp=3.5,trans=12)

