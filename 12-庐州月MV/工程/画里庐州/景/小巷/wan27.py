"""The north lip. Executes in c27's Blender namespace.
Reuse the actual c26 potter, lamp, pattern of cracks and optical model.
"""
def take26():
    body = read_shot('c26.py')
    ns = dict(globals())
    # Reuse declarations and constructors, without launching another shot.
    for q in body:
        if assignment(q,'PHASE') or assignment(q,'POOLS') or assignment(q,'POWDER'): continue
        if isinstance(q,ast.For) and any(isinstance(k,ast.Call) and
            isinstance(k.func,ast.Name) and k.func.id=='stratum' for k in ast.walk(q)): continue
        if call(q,'scholar_brush','rest','spill','print','run') or assignment(q,'cam'): continue
        if isinstance(q,ast.Assert):continue
        one(q,ns,'c26.py')
    ns['N']=39
    return ns

D=take26()
for name in ('vessel','DISH','RW','WZ','wave_r','circular','water','wash','LAMP','COOL','EDGE'):
    globals()[name]=D[name]
PHASE = vessel(0)
# At grazing incidence the reflected lamp lies behind the frame of the
# window. Keep the wide reflected sky but cut the hard disc off the crest.
for node in water.node_tree.nodes:
    if node.type=='MIX':
        for socket in node.inputs:
            if socket.type=='RGBA' and socket.default_value[0]>20.:
                socket.default_value=(1.65,1.42,1.03,1.)
# Ellipse of the thrown lip, with an extra angular subdivision at its low spot.
k0=math.pi*.5-math.asin(.0043/.058)
ang=np.linspace(-math.pi,math.pi,417)
ang=ang-.63*np.sin(ang)+k0
theta=ang[:,None]
alpha=theta-k0
def makepool():
    im=sequence('wan',39)
    layers=[]
    for k in range(4):
        a=theta if not k else theta[::2]
        s=np.linspace(0,1,167 if k==0 else 96)[None]
        t=1.-.18*s-.82*s*s
        r=(RW+.00016)*t
        p=circular(0,r,WZ+0*r,a)
        if k==0:
            mat=water
            uv=None
        else:
            uv=np.stack([.5+.499*r/RW*np.cos(a),.5+.499*r/RW*np.sin(a)],-1)
            mat=wash(0,k-1,im)
        o=gridmesh(p,mat,uv,True,['釉口的一弯水','翠·浮','翠·悬','翠·沉'][k])
        o.visible_shadow=False
        o.visible_diffuse=False
        o.visible_glossy=False
        layers.append((o,a,t))
    return layers
pool=makepool()

def surge(f,a,t,k):
    # A wave shoals at a single, slightly low place in the rolled rim.
    # The advancing contact line pins at the crown, leaving the meniscus
    # convex. It releases when the head exceeds the local capillary rise.
    u=a-k0
    fr=e(3,13.3,f)*(1.-.29*e(24,36,f))
    breadth=np.exp(-((u-.012)/.353)**2)
    spout=np.exp(-((u+.004)/.123)**2)
    stand=np.exp(-(u/.25)**2)
    lift=fr*(.62*breadth+.38*stand)
    fat=np.exp(-((u-.023)/.103)**2)
    r=(RW+.00036)*t+(.00213*lift+.00174*e(7,14,f)*fat)*t**4
    rc=1000*r
    wall=np.interp(rc,[0,12,21,29,36,44,49,52,54.32,55.14,55.72,56.35,56.93,57.67,58.37,59],
                      [4.53,4.55,4.63,4.85,5.20,6.44,8.27,9.98,12.02,13.51,14.88,16.01,16.55,16.68,16.44,15.0])
    rim=(r/.059)**4*(.125*np.sin(3*a)+.081*np.sin(5*a)+.029*np.sin(14*a))
    wall=wall+rim
    dish=12.15+1.46*np.exp(((RW+.00036)*t-RW)/.00165)*(1+.066*np.sin(a*3)+.037*np.cos(a*5))
    wave=lift*(5.03*np.exp(-((rc-55.8)/12.)**2)+.88*np.exp(-((rc-56.8)/2.14)**2))
    phase=rc-35.6-1.51*f
    swell=e(0,6,f)*e(23,11,f)*breadth*np.exp(-(phase/7.8)**2)*1.14
    wav=.23*np.sin(rc*1.26+.44*f+1.1*np.sin(14.*u))*np.exp(-((rc-50)/6)**2)
    z=dish+wave+swell+lift*wav
    z+=ss(.963,1.,t)*lift*(wall-.17-z)
    z+=fr*fat*1.46*np.exp(-((t-.982)/.026)**2)
    z+=e(14.8,19.4,f)*spout*(1.-.52*e(24,34,f))*ss(.956,1.,t)*1.23
    if k:
        r-=.000034*t
        z=wall+(z-wall)*[0,.90,.54,.125][k]
    return circular(0,r,z*.001,a)

# Small, stretched pendant sheet. Cross sections are closed, flattened
# ovals. The lower end accelerates under gravity until it wets the silk.
def pour_material():
    m=M('越釉的石绿')
    g=m.n('NewGeometry')
    strands=m.noise(260.,(2.7,.72,.34),3,dist=.56)
    cloud=m.noise(625.,(1,.8,.47),3)
    ab=m.add(m.mul(.68,strands),m.mul(.32,cloud))
    nor=m.bump(ab,.29,.000196)
    c=m.ramp(ab,(.26,(.011,.055,.049)),(.46,(.016,.126,.093)),(.69,(.06,.231,.181)))
    ref=m.n('BsdfRefraction',{'Color':(.28,.65,.56),'IOR':1.332,'Roughness':.04,'Normal':nor}).outputs[0]
    body=m.bsdf(c,.119,nor,.61,**{'Coat Weight':.48,'Coat Roughness':.11})
    gl=m.n('Fresnel',{'IOR':1.333,'Normal':nor}).outputs[0]
    sh=m.mixsh(.19,body,ref)
    a,b,c=m.n('SeparateXYZ',{0:nor}).outputs
    # Broad window reflected by the two turning shoulders of the tongue.
    v=m.add(a,m.mul(.45,c))
    fleck=m.mul(m.step(m.mt('ABSOLUTE',m.add(v,.48)),.084,.007),m.step(ab,.36,.56))
    cold=m.step(m.mt('ABSOLUTE',m.sub(m.add(b,m.mul(.48,a)),.46)),.089,.026)
    streak=m.mul(m.step(ab,.345,.54),m.mul(cold,m.step(c,-.2,.92)))
    bounce=m.add(m.add(m.mul(.14,gl),m.mul(.11,fleck)),m.mul(.18,streak))
    bs=m.n('AddShader',{0:sh,1:m.n('Emission',{0:(.58,.78,.84),1:bounce}).outputs[0]}).outputs[0]
    x,y,z=m.xyz('World')
    r=D['radius'](m,x,y)
    # The tongue joins the surface under a thin meniscus. Only the part
    # outside this line constitutes a second optical interface.
    rad=m.add(r,m.mul(.00069,m.sub(cloud,.53)))
    join=m.step(rad,.05642,.05882)
    return m.out(m.mixsh(join,m.n('BsdfTransparent').outputs[0],bs))
guide=prof([(54.35,16.09),(55.5,17.44),(56.65,18.02),(57.53,18.33),
            (58.21,18.30),(59.08,17.93),(59.83,17.11),(60.45,15.67),
            (61.17,12.58),(61.77,8.41),(62.15,4.92),(62.47,2.26),(62.72,.34)],9)
arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(guide,axis=0),axis=1))]
arc/=arc[-1]
def sheet(f):
    t=np.linspace(0.,1.,100)[None,:]
    a=np.linspace(0,math.tau,84)[:,None]
    # Use arclength along the round shoulder followed by ballistic flight.
    df=max(0.,f-16.)
    advance=min(1.,.242*e(9.,14.6,f)+.024*df+.0265*df**2)
    u=t*advance
    head=e(10.8,16.,f)*e(39.6,27.,f)
    spread=(.36+.64*head)
    rx=4.42*(1.-.78*ss(.11,.49,u)+.211*ss(.9,1.,u))*spread
    rx*=.79+.24*e(16,21,f)
    thick=(.57+.27*np.sin(u*5.+.5)-.12*ss(.1,.44,u)+.39*ss(.8,1.,u))*spread
    toe=np.sqrt(np.clip(1.-ss(.924-.41*(1.-advance)**3,1.,t)**2,0.,1.))*np.sqrt(ss(0.,.118,u))
    toe+=ss(.942,1.,t)*.94*e(20.6,21.,f)
    rr=np.interp(u,arc,guide[:,0])
    zz=np.interp(u,arc,guide[:,1])
    rr+=.16*np.sin(u*5+f*.57)*u
    sh=(np.sin(a*3.+u*4.1-f*.6)*.058+.044*np.sin(7*a+u*5+f*.55))
    side=np.cos(a)*rx*toe*(1.+sh)+.78*u*np.sin(f*.29+u*4.)+1.34*(1-u)**2-1.02*np.sin(u*5.)
    skew=(.89*(side/4.)**2-.055*side)*(1.-u)+(.076+.083*u)*np.sin(a*2+f*.18)*toe
    h=np.sin(a)*thick*toe*(1.+sh)
    px=rr+h*ss(.17,.345,u)-skew
    z=zz+h*(1.-ss(.17,.345,u))-.48*(side/4.)**2*(1.-u)
    z-=(1.-head)*1.15*(1.-ss(.0,.215,u))
    z-=ss(.928,1.,u)*.28
    phi=k0+side/58.
    return np.stack([px*np.cos(phi),px*np.sin(phi),z+0*a],-1)*.001
stream=gridmesh(sheet(21),pour_material(),smooth=True,name='水舌 · 过口')
stream.visible_shadow=False
stream.visible_transmission=False
stream.visible_glossy=False
stream.visible_diffuse=False
def impact(f):
    # A standing ripple where the vertical velocity is turned into a film.
    # Its centre follows the lower end of the tongue, including the sway.
    a=np.linspace(0.,math.tau,101)[:,None]
    r=np.linspace(1.,0.,36)[None,:]
    tip=sheet(f)[:,-1,:].mean(axis=0)*1000.
    gain=e(20.55,22.7,f)*e(34.,27.,f)
    size=1.57+gain*1.68
    w=size*r*(1.+.078*np.sin(3*a+.65*f)+.079*np.cos(a*5-.5*f)+.024*np.sin(10*a+f))
    x=tip[0]+w*np.cos(a)
    y=tip[1]+.92*w*np.sin(a)+.37*r*r
    wave=np.exp(-((r-.66+.051*np.sin(3*a+f*.55))/.164)**2)
    h=1.25*np.exp(-(r/.47)**2)+.25*wave
    z=lie(x-DX,y-DY)+(.6+.4*gain)*h-.036
    return .001*np.stack([x,y,z],axis=2)

def impact_mesh():
    m=M('落水处 · 破光')
    t=m.noise(617.,d=3,dist=.27)
    nor=m.bump(t,.19,.00017)
    dx,dy,dz=m.n('SeparateXYZ',{0:nor}).outputs
    sheen=m.step(m.mt('ABSOLUTE',m.add(dx,m.mul(dy,.53))),.14,.44)
    band=m.step(m.mt('ABSOLUTE',m.sub(dy,m.mul(.27,dx))),.21,.57)
    bs=m.bsdf(m.mix(t,(.005,.067,.051),(.046,.179,.134)),.11,nor,.44,
              **{'Coat Weight':.52,'Coat Roughness':.096})
    damp=m.mixsh(m.add(.2,m.mul(.54,sheen)),m.n('BsdfTransparent').outputs[0],bs)
    glow=m.n('Emission',{0:(.43,.64,.77),1:m.mul(.15,m.mul(band,sheen))}).outputs[0]
    mat=m.out(m.n('AddShader',{0:damp,1:glow}).outputs[0])
    o=gridmesh(impact(23),mat,smooth=True,name='落在经丝上')
    o.visible_shadow=False
    o.visible_glossy=False
    return o

def bowl_at(f):
    t=(95+f)/24
    PHASE.default_value=.64*math.sin(t*2.64)+.3*math.cos(t*4.2)
    LAMP.data.energy=.44*(1+.009*math.sin(6.5*t)+.004*math.sin(8.1*t+1.5))
    for k,(o,a,r) in enumerate(pool):
        if f<39:setco(o,surge(f,a,r,k))
        o.hide_render=f>=39
    stream.hide_render=f<11 or f>=39
    if not stream.hide_render:setco(stream,sheet(f))
    landing.hide_render=f<21 or f>=34
    if not landing.hide_render:setco(landing,impact(f))

