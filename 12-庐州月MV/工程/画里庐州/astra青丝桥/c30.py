"""c30 · 108 frames at 24 fps.
A fixed lock on the right-hand spans. The knot comes from c29, the room,
cup, flower and the last segment of the dolly from c31. No simulation clock
advances in the room before c31 starts. Local craft dimensions in mm.
"""
import os
home=os.path.dirname(os.path.abspath(__file__))
def source(name):
    with open(os.path.join(home,name+'.py'),encoding='utf-8') as f:
        return compile(f.read(),name+'.py','exec')
exec(source('lib'))
OUT=os.path.abspath(OUT)
room=dict(globals(),bridge=True)
exec(source('c31'),room)
# Keep room shaders and the painted-silk image loader in separate namespaces.
exec(source('an'))
N=108
S.frame_start,S.frame_end,S.render.fps=0,N-1,FPS
cam=room['CAM']
# Hold the laden flower at the exact pose that starts c31, for the whole shot.
S.frame_set(0)
for obj in S.objects:
    if obj!=cam and obj.animation_data: obj.animation_data_clear()
for shape in bpy.data.shape_keys:
    if shape.animation_data: shape.animation_data_clear()
cam.data.clip_start=.00023
cam.data.dof.aperture_blades=9
mm=.001
yaw=Quaternion((0,0,1),.51)
across=Quaternion((0,0,1),.21)
base=across@Vector((-369,-106,.52))
root=link(bpy.data.objects.new('展开的画 · 以结为原点',None))
root.location=base*mm
root.rotation_mode='QUATERNION'
root.rotation_quaternion=yaw
before=set(S.objects)
# Build only the knot and the strand shader, using the same thread construction.
tie=dict(globals(),flat=True)
exec(source('c29'),tie)
curves=tie['curves']
black=tie['black']
EDGE=268.
def silk_ground():
    m=M('熟绢 · 松烟、赭石、经纬')
    x,y,z=m.xyz()
    pigment=m.img('hua/hua.png',ext='EXTEND').outputs[0]
    def yarn(p,period,axis):
        # Fine irregular warp and weft. Glints break along the long fibres.
        n=m.noise(186,axis,d=3,dist=.28)
        phase=m.add(m.mul(p,math.tau/period),m.mul(n,5.9))
        return m.mt('SINE',phase)
    a=yarn(x,.000236,(1.,.163,1))
    b=yarn(y,.00031,(.11,1.,1))
    slub=m.noise(1650,(.115,1.,1.),d=3,dist=.35)
    grit=m.noise(3340,d=2)
    cloud=m.noise(32,d=6,dist=.45)
    texture=m.add(m.mul(.23,a),m.add(m.mul(.21,b),m.add(m.mul(.64,slub),m.mul(.51,grit))))
    value=m.add(m.mul(.38,cloud),m.mul(.5,texture))
    tone=m.ramp(value,(.12,(.55,.50,.41)),(.49,(.94,.89,.76)),(.93,(1.29,1.22,1.06)))
    c=m.mix(1,pigment,tone,'MULTIPLY')
    c=m.mix(1,c,(.48,.48,.45),'MULTIPLY')
    h=m.add(texture,m.mul(.2,cloud))
    return m.out(m.bsdf(c,.73,m.bump(h,.46,.000058),.095,**{'Sheen Weight':.017}))
ground=silk_ground()
# Grain of the lining just shows under the cut edge. The painting itself
# retains its full 660 x 1100 mm scale. V is measured from the bottom.
def sheet():
    x=np.array([-392.,-202.,-52.,76.,155.,226.,253.,264.,266.5,267.5,267.92,268.])[:,None]
    y=np.linspace(-343.2,756.8,601)[None,:]
    X=x+ss(264,268,x)*(.037*np.sin(y*.25)+.013*np.sin(y*1.1))
    Y=y+0*x
    h=-.072*ss(267.6,268,x)+0*y
    P=np.stack((X,Y,h),-1)
    uv=np.stack([1+(X-EDGE)/660,.312+Y/1100],-1)
    gridmesh(P*mm,ground,uv,name='赤阑桥 · 画心')
    m=plain('旧托纸',(.166,.123,.075),(.394,.290,.163),135,.81,.18,.00016)
    B=Bag()
    B.box((-.062, .2068,-.000296),(.65992,1.10,.00045))
    bevel(B.done(m,name='画背'),.00009,3)
    # Scattered fibrils at the selvedge, attached at the paper edge.
    g=np.random.default_rng(618)
    u=np.linspace(0,1,8)[None]
    y=g.uniform(-66,69,(440,1))
    x=267.88+g.uniform(.13,.53,y.shape)*u
    z=-.105-g.uniform(.02,.34,y.shape)*u+.068*np.sin(np.pi*u)
    curves('绢边细毛',np.stack([x,y+u*g.normal(0,.28,y.shape),z],-1),.014*(1-.85*u),m)
sheet()

def centre(x):
    # Small swells where the lock was pressed flat, then it drapes onto the table.
    return (4.4*np.sin(x*.038)*ss(0,28,x)+2.2*np.sin(x*.071)*ss(0,54,x)
            +1.6*np.sin(x*.020)-15*ss(244,322,x))
def drop(x):
    return -.52*ss(267.7,272.1,x)

def make_lock():
    g=np.random.default_rng(19968)
    n=1420
    ng=112
    group=g.integers(0,ng,(n,1))
    guide=lambda a,b:g.uniform(a,b,ng)[group]
    rand=lambda a,b:g.uniform(a,b,(n,1))
    side=np.where(group<57,-1.,1.)
    ph=guide(0,math.tau)
    eta=rand(0,math.tau)
    r=guide(.11,.915)**.59
    a=r*np.cos(ph)+g.normal(0,.088,(n,1))
    b=r*np.sin(ph)+g.normal(0,.089,(n,1))
    mag=np.maximum(1.,np.hypot(a,b))
    a,b=a/mag,b/mag
    length=guide(241,293)+side*6+g.normal(0,6,(n,1))
    length[:19]=rand(302,329)[:19]
    length[0]=344
    length[1]=339
    t=np.linspace(0,1,246)[None]
    x=-46+(length+46)*t
    free=ss(2.,23.,abs(x))
    sep=ss(115.,177.,x)
    fall=ss(219,315,x)
    loose=ss(260,328,x)
    wave=guide(.046,.099)*x+ph
    zz=guide(.068,.143)*x+eta
    stray=(g.random((n,1))<.024)
    a=a+free*(.115*np.sin(wave)+.067*np.cos(zz)+.28*fall*np.sin(wave*.83))
    b=b+free*(.095*np.cos(zz*.85)+.117*np.sin(wave+.7))
    width=1.97+free*(2.62+.64*np.sin(x*.071)+.35*np.cos(.13*x)-2.18*sep+.45*fall)
    pair=side*sep*(5.54+1.38*np.sin(x*.063)+.70*np.sin(x*.119+1.7))*(1-.27*fall)
    y=centre(x)+pair+a*width+free*stray*(1.9*np.sin(zz*.54)+2.4*np.sin(.052*x+ph))
    depth=2.8-free*(1.23+.22*np.sin(x*.136)+.43*sep)
    h=.056+.98*np.exp(-(x/7.2)**2)+depth*np.maximum(0.,1+b)+free*stray*(1.1+.94*np.sin(wave))
    h=.055+(h-.055)*(1-.83*fall)*(1-.92*ss(.936,1,t))
    radius=rand(.034,.052)*(1-.86*ss(rand(.90,.97),1,t))
    # A pair of long flyaway ends catches the last raking light on the wood.
    y[:2]=y[:2]*(1-loose[:2])+loose[:2]*(-18.+2*np.sin(x[:2]*.077+ph[:2]))
    curves('并肩 · 青丝',np.stack((x,y,h+drop(x)),-1),radius,black)
make_lock()
for ob in set(S.objects)-before:
    ob.parent=root

# Raking window light. The small high light at the right throws the hanging
# peony's own shadow across the ends. All lamps are stationary.
def point(x,y,h):
    return (base+yaw@Vector((x,y,h)))*mm
def slit(name,p,q,energy,color,w,h,spread=133):
    return light('AREA',point(*p),point(*q),energy,color,w*mm,name,
                 shape='RECTANGLE',size_y=h*mm,spread=math.radians(spread))
key=slit('窗上冷绡',(108,118,166),(123,0,0),.125,(.51,.72,1.),258,54)
softbox=slit('绢上回光',(66,-112,119),(55,0,0),.017,(.60,.82,1.),80,133)
stripe=slit('发端天光',(221,42,96),(188,0,0),.029,(.57,.805,1.),23,162,46)
slit('结上余光',(3,19,105),(-2,0,0),.012,(.64,.85,1.),20,88,41)
shadow=light('AREA',(.037,.087,.217),(-.095,-.047,.0),.56,(.54,.76,1.),.011,'花影',spread=math.radians(36))

rim=slit('微光 · 青丝',(89,-88,91),(78,0,0),.012,(.38,.71,1.),14,58,26)
rim.visible_diffuse=False
slit('结上窗隙',(24,173,112),(0,0,8),.041,(.58,.83,1.),14,114,15)
# One take. Lens width is specified at the focus plane, in millimetres.
marks=[(2,.32,-2.35,9.04,2.316,78,174),
       (4,1.12,-2.03,8.57,7.3,78,146),
       (7,3.39,-1.24,6.1,17.5,78,76),
       (12,8.12,-.64,3.65,32,77,56),
       (19,20.1,1.,2.8,47,75,42),
       (29,45.,.1,2.45,64,71,39),
       (42,80.,-10.,1.4,104,65,40),
       (56,117.,-20.,.4,141,61,46),
       (67,148.,-14.,.8,120,59,42),
       (76,175.,-4.5,1.65,82,59,36),
       (84,206.,-1.,1.55,71,60,36),
       (91,237.,-1.,1.2,80,61,38),
       (97,276.,-2.,.7,71,61,26),
       (101,317.,-11.,.45,50,64,32)]
def travel(f):
    j=f-N
    goal,a,w,lens,stop=room['lift'](j,room['info'])
    if f>=99: return goal,a,w,lens,stop
    if f<=2:
        v,width=tie['cross'](f)
        a=yaw@tie['knot_angle']() if f<0 else a
        return base+yaw@Vector(v),a,width,78,174
    x,y,h,width,glass,ap=rail(f,marks)
    blend=e5(85,99,f)
    return ((base+yaw@Vector((x,y,h))).lerp(goal,blend),a,
            width+(w-width)*blend,glass+(lens-glass)*blend,ap+(stop-ap)*blend)
prev=None
turn=[]
for f in range(-3,N+4):
    p=travel(f)
    if prev is not None: turn.append(math.degrees(prev.rotation_difference(p[1]).angle)*FPS)
    prev=p[1]
    room['lip_key'](f,p)
print('track',max(turn), 'deg/s, vertices',sum(len(d.vertices) for d in bpy.data.meshes),
      'curve keys',sum(len(d.points) for d in bpy.data.hair_curves),flush=True)
def setup(f):
    room['setup'](0)
    S.render.motion_blur_shutter=.37+.02*e(8,80,f)
run(setup,expo=.39,glare=.115,bounces=4,clamp=2.85)
