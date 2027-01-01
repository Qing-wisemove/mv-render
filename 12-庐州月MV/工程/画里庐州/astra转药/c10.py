"""c10 · a night among Paeonia lactiflora.  Metres, 24 fps, frames 0..95.
blender -b -t 4 -P c10.py -- OUTDIR WIDTH SAMPLES 0,20,40 CPU
"""
import os
base = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(base, 'lib.py'), encoding='utf-8').read())
N = 96
FIRST = globals().get('FIRST',0)
OUT = os.path.abspath(OUT)
FOG = (.139, .186, .212)
FK, FLOW, FH = .006, 2.8, 1.85
exec(open(os.path.join(base, 'ye.py'), encoding='utf-8').read())
def read_scene(file):
    with open(os.path.join(base,file),encoding='utf-8') as fp:
        exec(compile(fp.read(),file,'exec'),globals())
read_scene('bank.py')
read_scene('rail09.py')
# ---- the night
def sky():
    Wd = bpy.data.worlds.new('月夜')
    Wd.use_nodes = True
    S.world = Wd
    m = M('sky tools')
    m.N,m.L = Wd.node_tree.nodes,Wd.node_tree.links
    m.N.clear()
    coord = m.co('Generated')
    height = m.xyz('Generated')[2]
    mdir = m.n('VectorMath',{0:coord},operation='DISTANCE')
    dd = mdir.outputs['Value']
    cloud = m.noise(3.4,(1,1,6),5,'Generated',.38)
    drift = m.last.inputs['Location']
    colour = m.ramp(height,(.0,FOG),(.065,(.078,.125,.163)),(.22,(.027,.054,.088)),(.63,(.011,.022,.043)))
    colour = m.mix(m.mul(m.step(cloud,.38,.76),.36),colour,(.109,.16,.222))
    glow = m.add(m.mul(.41,m.mt('EXPONENT',m.mul(dd,-8.3))),m.mul(.53,m.mt('EXPONENT',m.mul(dd,-25.))))
    disc = m.mul(m.step(dd,.0245,.0205),m.sub(3.25,m.mul(2.0,cloud)))
    # Keep the moon in the sky and in reflections. Its shadow-casting light
    # is sampled as a sun, independently of the sky's importance map.
    shine = m.mul(m.add(disc,glow),m.sub(1.,m.mul(.46,m.step(cloud,.47,.75))))
    visible = m.mix(shine,colour,(1.18,1.245,1.29),'ADD')
    radiance = m.mix(m.step(height,-.35,.94),(.052,.073,.091),(.14,.188,.23))
    ray = m.n('LightPath').outputs
    background = m.n('Background',{0:m.mix(m.add(ray['Is Camera Ray'],ray['Is Glossy Ray']),radiance,visible)})
    m.L.new(background.outputs[0],m.n('OutputWorld').inputs[0])
    Wd.cycles.sampling_method = 'NONE'
    return mdir.inputs[1],drift

MOON_DIR, SKY_DRIFT = sky()
MOON = light('SUN',(0,1,5),None,2.,(.84,.923,1.),.054,'月行')
MOON.visible_glossy = False
# A wider and much dimmer specular lobe for the moon behind thin cloud.
# This keeps the glints in the dew without clipping the whole lake.
GLINT = light('SUN',(0,1,5),None,.011,(.85,.942,1.),.081,'银波')
GLINT.visible_diffuse = False
# A broad, dim return from the sky and a long strip of light off the lake.
light('AREA',(-1.15,-.68,2.08),(-.15,1.18,.5),13.,(.72,.85,1.),2.6,'天光')
light('AREA',(1.22,2.65,1.82),(-.28,1,.45),24.,(.70,.83,1.),1.75,'水光')
light('AREA',(.48,1.65,1.5),(.03,3.02,.36),7.9,(.77,.86,1.),1.23,'lake return')

def hours(f):
    u = f/(N-1)
    az = radians(-161.+180.*(u+.50*u*(1.-u)) - 3.4*e(.76,1.,u))

    # At the end of the same arc the moon clears the parapet. Its
    # reflection crosses the open water as the guard petal comes down.
    alt = radians(6.25+31.0*(1.-u)**1.58+5.94*e(.55,.965,u))
    d = Vector((sin(az)*cos(alt),cos(az)*cos(alt),sin(alt)))
    MOON_DIR.default_value = d
    SKY_DRIFT.default_value = (.046*u,.022*u,.117*u)
    MOON.rotation_euler = (-d).to_track_quat('-Z','Y').to_euler()
    GLINT.rotation_euler = MOON.rotation_euler
    MOON.data.color = (.94-.29*u,.962-.143*u,1.)
    MOON.data.energy = 2.08-.19*u

edge_light((0.,0.,0.))
# The distant ridges are closed by the water. Their backs, spurs and valleys
# remain in relief under the moving light. Shorter veils lie over the shallows.
HM = hillmat('层峦',(.017,.027,.037),(.064,.095,.109),k=.0056)
for h in [(-97,125,95,63,19.,64),(-28,114,61,60,9.,72),(38,120,89,63,14.5,88),
          (84,88,93,45,13.,405),(7,188,123,117,29.,25),(121,197,92,59,36.,14),
          (-120,210,157,91,26.,26)]:
    hill(*h,HM,n=142,rough=.84)

def haze(y,height,seed):
    m = M('水烟')
    x,_,z = m.xyz('World')
    t = m.noise(.24,(.82,.8,4.6),5,'World',.48,loc=(seed,0.,0.))
    node = m.last.inputs['Location']
    r = m.step(m.add(z,m.mul(t,-height*.94)),-height*.37,height*.59)
    # Keep both the foot and the crown feathered. A hard edge at z=0
    # would draw a horizontal line across the reflections.
    fade = m.step(z,.0,height*.28)
    a = m.mul(m.mul(m.sub(1.,r),m.step(t,.33,.73)),m.mul(.48,fade))
    s = m.n('Emission',{0:(.215,.29,.36),1:.89}).outputs[0]
    mat = m.out(m.mixsh(a,m.n('BsdfTransparent').outputs[0],s))
    along = np.linspace(-90.,90.,229)
    P = np.stack([along,y+np.sin(seed+along*.36)*1.72+.4*np.sin(along*1.24),0.*along],-1)
    o = gridmesh(np.stack([P-.05*up,P+1.8*height*up],1),mat)
    o.visible_shadow = o.visible_diffuse = o.visible_transmission = False
    return node,seed
VEILS = [haze(8.9,.69,17.),haze(17.6,1.45,65.),haze(35,1.9,104.)]

def water():
    m = M('湖 · broken silver')
    dist = m.n('CameraData').outputs['View Distance']
    a = m.noise(1.29,(1,1.92,1),3,'World',.31)
    w1 = m.last
    b = m.noise(5.3,(1,2.76,1),3,'World',.46)
    w2 = m.last
    c = m.noise(18.,(1,2.18,1),2,'World')
    w3 = m.last
    h = m.add(a,m.add(m.mul(b,.226),m.mul(c,.034)))
    amp = m.step(dist,1.2,8.,.38,.87)
    n = m.n('Bump',{'Height':h,'Strength':amp,'Distance':.033}).outputs[0]
    fres = m.n('Fresnel',{'IOR':1.333,'Normal':n}).outputs[0]
    spec = m.n('BsdfAnisotropic',{'Color':(.94,.969,.99),'Roughness':.052,'Normal':n}).outputs[0]
    body = m.n('BsdfDiffuse',{'Color':(.024,.053,.064),'Normal':n}).outputs[0]
    sh = m.mixsh(m.add(.225,m.mul(fres,.775)),body,spec)
    mat = m.out(air(m,sh,FOG,.032,0.,1.,1.8))
    mat['w'] = [w1.name,w2.name,w3.name]
    return mat

LAKE = water()
read_scene('span.py')
# ---- one falling guard petal
# The same piece of geometry sits in the corolla, peels back on its claw,
# tumbles, then rides the water. Key the rotation as well as the centroid.
q = np.random.default_rng(941)
FLAKE,uv = petal(q,0,[(.055,.008),(.498,-.115),(.86,-.106),(1.03,.08)],.499,.48,False,(22,39))
FLAKE *= .103*hero_scale
pivot = np.array([.063,0,0])
FLAKE -= pivot
B = Skin()
B.patch(FLAKE,PETAL,uv)
FLAKE_DATA = B.finish('落英')
LOOSE = put(FLAKE_DATA,(0,0,0))
HIT = np.array([.235,3.002,0.])
H0 = -float(FLAKE[...,2].min())-.0012
for x,y,a,k in [(.178,1.99,.37,.64),(-.013,2.612,.19,.53),(-.04,3.58,-1.07,.82),
                (.632,3.982,2.57,.89),(1.31,5.064,-.61,.79),(-.13,4.43,.52,.76)]:
    put(FLAKE_DATA,(x,y,H0*k*.67),a,(k,k*(.92+.22*sin(a)),k*.67),(.136,-.042))

def release(f):
    t = np.clip((f-84.)/7.35,0.,1.)
    lag = max(f-91.35,0.)
    roll = e(81.,85.5,f)
    rb = Euler(hero_ang).to_quaternion() @ Quaternion((0,0,1),-.71)
    start = Vector(hero_pos)+rb @ Vector(pivot)
    k = e(.03,.98,t)
    rock = Quaternion((0,1,0),.58*roll*(1.-k)+.98*sin(t*pi))
    spin = Quaternion((0,0,1),.97*t-.16*sin(pi*t))
    rot = spin @ rb.slerp(Quaternion(),k) @ rock @ Quaternion((1,0,0),.87*sin(pi*t))
    interp = t*t*(1.24-.24*t)
    p = start.lerp(Vector(HIT+up*H0),interp)
    p.x = start.x + (HIT[0]-start.x)*(.71*t+.29*k)+lag*.0017
    p.y += .023*sin(t*tau)-.0008*lag
    p.z -= .012*roll*(1.-t)+.017*sin(t*pi)
    if lag>0:
        p.z += .0019*sin(1.62*lag)*exp(-.59*lag)
        rot = rot @ Quaternion((1,0,0),.064*sin(1.42*lag)*exp(-.53*lag))
    return p,rot
LOOSE.rotation_mode = 'QUATERNION'
for f in range(79,99):
    LOOSE.location,LOOSE.rotation_quaternion = release(f)
    for prop in ('location','rotation_quaternion'): LOOSE.keyframe_insert(prop,frame=f+FIRST)
# A continuous surface. Use a denser patch only within reach of the wave.
xx = np.r_[-520.,-1.0,np.linspace(-.174,.174,155),1.,520.]
yy = np.r_[-380.,-1.,np.linspace(-.174,.174,155),1.,680.]
X,Y = np.meshgrid(xx,yy,indexing='ij')
WATER = np.stack([X,Y,0.*X],-1)+HIT
RAD = np.hypot(X,Y)
SURF = gridmesh(WATER,LAKE)
def ripple(f):
    dt = max(0.,(f-91.35)/24.)
    r = RAD-(.024+.556*dt)
    amp = .00475*e(0.,.017,dt)*exp(-2.68*dt)
    WATER[...,2] = amp*(np.exp(-(r/.0076)**2)-.72*np.exp(-((r+.011)/.009)**2)
                        +.32*np.exp(-((r+.022)/.0077)**2))*ss(.006,.026,RAD)
    setco(SURF,WATER)
CAM = track(FIRST)
S.frame_start,S.frame_end,S.render.fps = 0,N-1,FPS
S.cycles.diffuse_bounces = 1
S.cycles.glossy_bounces = 1
S.cycles.transmission_bounces = 3
S.cycles.volume_bounces = 0
S.cycles.min_light_bounces = 0
for mat in bpy.data.materials:
    mat.cycles.emission_sampling = 'NONE'
print('Peonies',len(crowns),'| vertices incl. instances',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH' and not o.hide_render),flush=True)

def setup(f):
    t0 = time.perf_counter()
    f -= FIRST
    t = f/24.
    hours(f)
    flow(LAKE,t,(.018,.029))
    ripple(f)
    for node,seed in VEILS: node.default_value = (seed+.107*t,.014*t,0)
    stir(t)
    print('setup(%d) %.4f s'%(f,time.perf_counter()-t0),flush=True)

run(setup,expo=.65,glare=.18,bounces=3,clamp=2.8)
