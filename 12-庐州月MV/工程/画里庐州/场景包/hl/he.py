"""The river opens between two banks. All dimensions in metres."""
def riverbank(y,s):
    y=A(y)
    # The outer points turn behind the abutments.  The camera passes
    # the last orchard; there are no fading or shrinking trees.
    r=np.interp(y,[-14,3,8,13,17,21,25,30,36,40,44,47,51,58,72,112],
                [1.9,1.1,1.5,2.45,3.3,5.3,8.9,11.3,13.6,15.1,15.6,16.4,25.,36.,46.,65.])
    return s*(r+.24*np.sin(y*.74+s)+.21*np.sin(1.35*y-.6*s)+.13*np.cos(y*2.17)) + (ss(23.,43.,y)*(-.48 if s<0 else 4.5))
def ground(x,y,s):
    d=s*(x-riverbank(y,s))
    h=1.24+.44*np.sin(.48*y+.13*x)*np.cos(.59*x)-.13*np.cos(2.31*y-.41*x)+.067*np.sin(4.4*x+1.3*y)
    h+=.74*ss(29,13,y)+1.3*ss(6,18,d)
    return -.34+(h+.34)*ss(-.7,1.77,d)
def front(x,y):
    return 1.96+.069*(y-7)+.030*x+.045*np.cos(.82*y+.2*x)
def shore_lines():
    earth=plain('根下·潮土',(.008,.017,.019),(.082,.116,.082),1.4,.84,.61,.043,fog=(FOG,.004,.5,3))
    rock=plain('岸石',(.018,.026,.022),(.117,.136,.109),4.3,.58,.45,.015,fog=(FOG,.0065,.9,3.))
    g=Bag()
    r=np.random.default_rng(107)
    for s in (-1,1):
        d,y=np.meshgrid(np.r_[np.linspace(-1,2,14),np.linspace(2.2,11,23),np.linspace(12,33,14)],np.linspace(-14,68,292),indexing='ij')
        x=riverbank(y,s)+d*s
        gridmesh(np.stack((x,y,ground(x,y,s)),-1),earth,name='汀岸')
        for yy in r.uniform(3,55,320):
            xx=riverbank(yy,s)+s*r.uniform(-.75,.9)
            p=(xx,yy,.03)
            a=np.arange(8)*tau/8
            b=r.uniform(.61,1.31,(8,1))*np.stack([np.cos(a)*.84,np.sin(a)*1.14,a*0],1)
            g.grid(p+r.uniform(.16,.58)*np.stack((b-.31*Z,.99*b+.17*Z,.65*b+.46*Z,.04*b+.62*Z),1)*r.uniform(.83,1.12,(8,4,1)),True)
    g.done(rock,False,'淝水·断岸')
    lake=lakemat('月与灯',(.004,.019,.026),1.27,.0032,.019,38.)
    mesh([(-370,-10,0),(370,-10,0),(370,710,0),(-370,710,0)],[(0,1,2,3)],lake,name='缓流')
    return lake

def bough_cups(points,mat):
    p,n,k=zip(*points)
    c=A(p);n=unit(A(n))
    u=unit(np.cross(n,[.3,.88,.52]));v=np.cross(n,u)
    k=dots(A(k))
    t=np.arange(len(n))[:,None]*2.3999
    verts=[]
    for j in range(5):
        a=t+j*tau/5
        h=(u*np.cos(a)+v*np.sin(a))*k;w=(-u*np.sin(a)+v*np.cos(a))*k
        verts.append(np.stack((c,c+.62*h+.37*w+.16*k*n,c+h+.42*k*n,c+.62*h-.38*w+.16*k*n,c+.55*h-.05*k*n),1))
    p=np.concatenate(verts)
    faces=(np.arange(len(p))[:,None,None]*5+A([[0,1,4,3],[1,2,3,4]])).reshape(-1,4)
    return mesh(p,faces,mat,True,name='画里斜枝的花')

def long_bridge():
    # Place the view of the original painting (c13, on the last beat) at
    # the end of the runway. Same geometry, sun on the far side of the river.
    ctx=globals().copy()
    def mat(tag,a,b,scale=3.,k=.005,rough=.68):
        m=M(tag)
        t=m.noise(scale,(1.,1.,1.7),3)
        c=m.mix(m.step(t,.31,.68),a,b)
        return silent(m.out(air(m,m.bsdf(c,rough,spec=.18),(.065,.117,.138),k,.94,4.1)))
    lacquer=M('木栏 · 余朱')
    a=lacquer.noise(21,(.16,1.,.86),4,dist=.37)
    color=lacquer.ramp(a,(.30,(.14,.019,.013)),(.57,(.39,.064,.036)),(.70,(.56,.126,.062)))
    sh=lacquer.n('AddShader',{0:lacquer.bsdf(color,.52,spec=.22),1:lacquer.n('Emission',{0:color,1:.074}).outputs[0]})
    ctx['lacquer']=silent(lacquer.out(air(lacquer,sh.outputs[0],(.051,.100,.126),.0033,.55,3.)))
    for tag,a,b,k in [
        ('plank',(.033,.022,.017),(.129,.079,.048),.003),
        ('post',(.012,.011,.012),(.082,.057,.043),.0032),
        ('ashlar',(.048,.057,.062),(.20,.22,.2),.0049),
        ('tile_',(.012,.014,.021),(.067,.081,.094),.0035),
        ('trim',(.021,.020,.017),(.071,.062,.047),.0033),
        ('col_',(.053,.022,.014),(.133,.067,.041),.0031),
        ('wall_',(.12,.137,.134),(.33,.34,.316),.0036),
        ('winoff',(.021,.019,.014),(.114,.094,.063),.0044),
        ('far_leaf',(.018,.036,.028),(.081,.113,.090),.005),
        ('isoil',(.016,.021,.021),(.087,.101,.082),.0054),
        ('bark',(.008,.008,.008),(.073,.057,.036),.0056)]:
        ctx[tag]=mat(tag,a,b,k=k)
    ctx.update(ileaf=ctx['far_leaf'],itrunk=ctx['bark'],R=np.random.default_rng(21))
    ctx['win']=silent(glowm('楼上 · 胧灯',(1.,.51,.226),.60))
    ctx['BARE']=silent(glowm('桥心留素',(.244,.257,.232),.91))
    exec(source('renying'),ctx)
    before=set(S.collection.objects)
    exec(source('qiao'),ctx)
    m=M('月下梨枝')
    petal=silent(m.out(m.n('AddShader',{0:m.bsdf((.78,.85,.80),.52,spec=.16),1:m.n('Emission',{0:(.57,.76,.83),1:.15}).outputs[0]}).outputs[0]))
    cup=bough_cups(ctx['petals'],petal)
    # Same seeded, three-dimensional ridges and shore as the study.
    # More light in the interleaving valleys, keep the original summits.
    m=M('山色 · 雨雾')
    z=m.xyz('World')[2]
    airp=m.noise(.027,(1.,1.,2.9),6,'World',dist=.54)
    deep=m.mix(m.step(airp,.27,.69),(.014,.031,.052),(.056,.097,.113))
    level=m.add(z,m.mul(m.sub(airp,.5),11.))
    base=m.mix(m.step(level,3.,45.),(.122,.207,.241),deep)
    rock=m.bsdf(base,.94,spec=.04)
    sh=m.mixsh(.68,rock,m.n('Emission',{0:base,1:.91}).outputs[0])
    h=silent(m.out(air(m,sh,(.066,.137,.173),.00089,.77,7.)))
    for args in ((-150,330,170,100,70,1),(-40,430,190,110,52,2),(150,360,150,90,46,3),(270,420,190,110,64,4),(-330,430,200,110,74,6)):
        hill(*args,h,n=260)
    # The bank where the pear bough is rooted and the two abutments.
    sb=Bag()
    sb.tube([(-10.54,-6.40,.34),(-10.78,-6.54,2.13),(-10.70,-6.53,3.35),(-10.35,-6.31,4.76),(-10.48,-6.35,5.52),(-10.20,-6.42,6.13),(-9.5,-6.6,6.74),(-8.6,-6.7,6.96)],(.39,.299,.25,.214,.19,.16,.14,.124),10)
    sb.tube([(-10.46,-6.35,5.52),(-11.2,-6.34,6.45),(-11.62,-6.39,7.05),(-11.8,-6.4,7.68)],(.15,.097,.067,.028),9)
    sb.tube([(-9.5,-6.59,6.74),(-9.18,-6.79,7.05),(-9.06,-6.82,7.45),(-8.7,-6.84,7.95)],(.095,.064,.038,.015),8)
    sb.done(ctx['bark'],True)
    for x,y in ((-15,15),(24.,14.3)):
        s=1 if x>0 else -1
        b=Bag()
        for i in range(5):
            b.box((x+s*1.1,y,.12+.225*i),(3.12-i*.10,3.83-.093*i,.224))
        b.done(ctx['ashlar'])
    arc=Matrix.Translation((0.,16.,3.74329)) @ Matrix.Rotation(radians(-6.962512),4,'Z') @ Matrix.Translation((-4.657958,12.024660,-3.74329))
    for ob in set(S.collection.objects)-before:
        ob.matrix_world=arc@ob.matrix_world
        if ob.type=='MESH' and ob.data.materials and ob.data.materials[0].name.startswith('山色'):ob.visible_shadow=False
    light('AREA',(-6,29,10),(0,44,3),387,(.57,.73,.88),14.,'水面返光').visible_glossy=False
    light('AREA',(-6.5,16,9),(-4.5,21,4),55,(.65,.82,.96),7.,'枝上月').visible_glossy=False
    return ctx['BARE']

def exterior():
    LIVE=not globals().get("MACRO_ONLY", False)
    cam=outside_camera()
    open_air()
    wet_spur()
    rooftiles()
    sky_mat=sky()
    if LIVE:
        lake=shore_lines()
        bare=long_bridge()
        grove=Orchard()
        lamps=Lamps()
        petals=Fallen(grove)
    def setup(f):
        if LIVE:
            V_(sky_mat,'VAPOUR').default_value=-.18+.36*e(82.,112.,f)
            flow(lake,f*.021,(.080,.134))
            grove.at(f)
            lamps.at(f/FPS)
            petals.at(f/FPS)
    print('MESHES',len(bpy.data.meshes),'VERTICES',sum(len(me.vertices) for me in bpy.data.meshes),flush=True)
    S.cycles.diffuse_bounces=1
    S.cycles.glossy_bounces=2
    for ma in bpy.data.materials:
        if ma.name in ('山色 · 雨雾','月下梨枝','木栏 · 余朱'):ma.cycles.emission_sampling='NONE' 
    run(setup,expo=.14,glare=.215,bounces=5,clamp=6.)



