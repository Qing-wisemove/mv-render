"""雨后·沿用花浪原镜的 c17 梨枝、雨滴与湿瓦。"""
import os, sys, time
from math import sin, cos, pi, tau, exp, sqrt, radians, atan2
from mathutils import Matrix
ROOT = os.path.dirname(os.path.abspath(__file__))
def source(name):
    with open(os.path.join(ROOT,name+'.py'),encoding='utf-8-sig') as stream:
        return stream.read()

exec(source('lib'))
exec(source('ye'))
N = 185
S.render.fps = FPS
S.frame_start, S.frame_end = 0, N-1
S.unit_settings.system = 'METRIC'
OUT = os.path.abspath(OUT)
FOG,FK,FLOW,FH = (.050,.109,.134), .0077, 1.04, 3.4
A = np.asarray
Z = A([0.,0.,1.])
X = A([1.,0.,0.])
Y = A([0.,1.,0.])
def dots(q):return A(q)[...,None]
def unit(q):return q/(np.linalg.norm(q,axis=-1,keepdims=True)+1.e-12)
def silent(mat):
    mat.cycles.emission_sampling='NONE'
    return mat
def sky_only(o):
    o.visible_shadow=o.visible_diffuse=o.visible_volume_scatter=False
    return o

exec(source('lu'))
def outside_camera():
    P=outer_path()
    K=[]
    for f,p in zip(range(-6,N+6),P):
        t=f/FPS
        pos=p[:3]
        a=radians(p[3])
        direction=Y*cos(a)+Z*sin(a)
        K.append((t,*pos,*(pos+direction*8),p[4],p[5],p[6]))
    cam=camera(K,N,sm=.006,shutter=.28)
    cam.data.clip_start=.002
    return cam

def wet_spur():
    # c17 is in centimetres. Only build the live flowering wood, no rain events.
    src=source('c17')
    ctx=globals().copy()
    exec(src[src.index('from math import'):src.index('# 天井.')],ctx)
    anchor=ctx['root']('窗外梨 · 厘米转米',BLOOM)
    anchor.scale=(.01,)*3
    ctx['BRANCH'].parent=anchor
    for node in ctx['PETAL'].node_tree.nodes:
        if node.type=='BUMP':node.inputs['Distance'].default_value=.00022
    for b,r,a,ev,o in ctx['DROPS']:
        ctx['pendant_at'](b,r,a,None,o,0.,0.)
    for f in range(-2,39):
        t=f/24
        q=ctx['BRANCH']
        q.rotation_euler=(.004*sin(3.3*t),.005*sin(3.65*t-.5),.002*sin(3.8*t))
        q.keyframe_insert('rotation_euler',frame=f)
        for i,stem,_,p in ctx['STEMS']:
            stem.rotation_euler=(.009*sin(t*4.5+i),.014*sin(5*t+2*i),0)
            stem.keyframe_insert('rotation_euler',frame=f)
    # The parent bough returns to the garden on the left of the house.
    B=Bag()
    B.tube([(-3.6,-9.45,.45),(-3.57,-9.53,2.8),(-3.1,-9.70,3.94),
        (-2.88,-9.88,4.80),(-2.12,-10.17,5.25),(-1.82,-10.355,5.442),
        BLOOM+(-.308,.050,-.081)],(.18,.155,.105,.068,.032,.016,.0058),12)
    B.done(wood('老枝',(.008,.006,.004),(.06,.035,.023),2,36),True)
    for p,a,w,pow_ in [((-.076,.036,.083),.111,1.,.024),((.055,-.064,.050),.071,1.,.022),
                     ((.060,.06,.021),.047,1.,.013),((-.063,-.017,.013),.019,1.,.002)]:
        l=light('AREA',BLOOM+p,BLOOM,pow_,(.78,.91,1.),a,'雨霁 · 天光')
        l.data.shape='DISK'
    for shift,w,h,k in [((-.09,-.08,.09),.010,.028,20.),((.08,.02,.06),.006,.022,16.)]:
        u,v=ctx['axes'](unit(A(shift)))
        o=mesh([BLOOM+shift+u*w*i+v*h*j for i,j in ((-1,-1),(-1,1),(1,1),(1,-1))],
               [(0,1,2,3)],silent(glowm('露心天光',(.75,.9,1.),k)))
        sky_only(o).visible_camera=False
    return ctx

def rooftiles():
    # Pan and cover tiles are separate kiln pieces. The cap ridge follows the
    # same lifted survey line as both pitches, with a low brick bed underneath.
    rng=np.random.default_rng(8643)
    m=M('雨后青瓦')
    rnd=m.n('NewGeometry').outputs['Random Per Island']
    fleck=m.noise(20,(1.1,.68,1),4,dist=.4)
    lichen=m.noise(3.4,d=6,dist=1.1)
    grit=m.noise(260,d=3)
    col=m.ramp(m.add(m.mul(rnd,.43),m.mul(fleck,.57)),
         (.18,(.028,.033,.036)),(.50,(.084,.089,.097)),(.80,(.183,.179,.165)))
    moss=m.mul(m.step(lichen,.50,.74),m.step(fleck,.38,.65))
    col=m.mix(moss,col,(.06,.081,.044))
    film=m.mul(m.step(lichen,.29,.65),m.sub(1.,moss))
    streak=m.noise(11.,(1.,.13,.15),5,dist=.56)
    col=m.mix(m.mul(m.step(streak,.39,.69),.47),col,(.016,.020,.018))
    clay=m.out(m.bsdf(col,m.sub(.65,m.mul(film,.302)),m.bump(m.add(fleck,m.mul(grit,.30)),.62,.0026),.42,
                 **{'Coat Weight':m.mul(film,.176),'Coat Roughness':.262,'Coat IOR':1.333}))
    brick=plain('脊泥',(.038,.036,.03),(.14,.132,.117),9,.82,.6,.009)
    tile,bed,cap,rafter=Bag(),Bag(),Bag(),Bag()
    ex=unit(A([1.,.285,0.]))
    ey=np.cross(Z,ex)
    def at(x,y,z):
        x,y,z=np.broadcast_arrays(x,y,z)
        h=6.20+.62*(x/5.5)**4+.050*np.cos(x*.93)-.47*np.abs(y)+.031*y*y
        return A([0.,-5.18,0.])+dots(x)*ex+dots(y)*ey+dots(z+h)*Z
    def strip(b,x0,x1,section):
        P=np.stack([at(np.linspace(x0,x1,5),yy,zz) for yy,zz in section])
        b.grid(P,True)
        for k in (0,-1):b.add(P[:,k],[tuple(range(len(P)))])
    pitch=.169
    for sign in (-1,1):
        for j in range(-32,33):
            x=pitch*j
            y=np.linspace(0.,sign*3.27,20)
            for h in (-.024,-.09):
                bed.grid(np.stack([at(x+q,y,h) for q in (-pitch/2,pitch/2)]))
            if j%3==0:rafter.tube(at(x,y,-.145),.065,8,True)
            for upper in (False,True):
                a=np.linspace(-1,1,9)[:,None]
                d=np.array([[0.,.024,.43,1.]])
                hw=.053 if upper else .084
                hz=.022+.036*(1.-a*a)**.74 if upper else -.015+.039*a*a
                start=rng.uniform(-.039,.041)
                for k in range(27):
                    px=x+(0 if upper else .5*pitch)+rng.normal(0,.0027)
                    py=.158+k*.119+start+rng.uniform(-.010,.010)
                    q=rng.uniform(0,tau)
                    chip=rng.uniform(.001,.006)*np.sin(10*a+q)*(1-d)**6
                    v=at(px+hw*a+rng.normal(0,.004)*d,sign*(py-d*.165+chip),
                        hz+.009*(1-d)+rng.uniform(-.0027,.0027)+.0015*np.cos(a*4+q+d*6))
                    tile.grid(v)
                    tile.grid(np.stack([v[:,0],v[:,0]-.012*Z],1))
    for j in range(-26,26):
        x=.21*j
        strip(bed,x,x+.209,[(-.105,.024),(.105,.024),(.088,.211),(-.088,.211)])
        strip(cap,x,x+.209,[(-.108,.144),(.108,.144),(.107,.183),(-.108,.183)])
    for xx in np.arange(-5.5,5.48,.129):
        a=np.linspace(-1.,1.,14)[:,None]
        d=np.array([[0.,.03,.78,1.]])
        p=at(xx+.167*d,rng.uniform(-.004,.004)+a*.128,.195+.037*(1-a*a)**.84+.012*(1.-d)+rng.uniform(-.003,.003))
        cap.grid(p)
        cap.grid(np.stack([p[:,0],p[:,0]-.015*Z],1))
        for j in (0,-1):cap.grid(np.stack([p[j],p[j]-.018*Z],1))
    tile.done(clay,True,'仰瓦与覆瓦')
    cap.done(clay,False,'叠脊瓦')
    bed.done(brick,False,'瓦下灰背')
    for x in (-4.77,-1.57,1.57,4.77):
        for y in (-2.78,2.78):
            p=at(x,y,-.22)
            rafter.tube([p*[1,1,0]+.42*Z,p],.148,12)
    for y in (-2.85,0.,2.85):rafter.tube(at(np.linspace(-5.4,5.4,54),y,-.27),.118,10)
    rafter.done(wood('檐下檩木',(.007,.005,.004),(.061,.043,.028)),True)
    light('AREA',(-2.2,-3.7,10),(-1.7,-5.4,5.8),72,(.51,.75,.88),4.,'檐上冷光')

def open_air():
    world((.026,.052,.083),(.084,.145,.172),.67,-.12,.8)
    sun=light('SUN',(2.6,8.,5.3),(0,0,0),.92,(.63,.84,1.),.116,'月光')
    sun.visible_glossy=False
    return sun


# Sky with a single high, broken sheet of cirrus. Use the incoming ray so the
# disk is at infinity in both the taking lens and the wind-ruffled reflection.
MX,MZ,MRAD = .076,.125,.0348
def sky():
    m=M('雨霁 · 薄云与霜月')
    ix,iy,iz=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Incoming']}).outputs
    x,z=m.mt('DIVIDE',ix,iy),m.mt('DIVIDE',iz,iy)
    dx,dz=m.sub(x,MX),m.sub(z,MZ)
    r=m.mt('SQRT',m.add(m.mul(dx,dx),m.mul(dz,dz)))
    def noise(a,b,seed,det,dist):
        v=m.n('CombineXYZ',{0:m.mul(x,a),1:m.mul(z,b),2:seed}).outputs[0]
        return m.n('TexNoise',{'Vector':v,'Scale':1.,'Detail':det,
             'Distortion':dist,'Roughness':.57}).outputs[0]
    def halo(w):return m.mt('EXPONENT',m.mul(r,-1/w))
    def plus(a,b,k):return m.mix(k,a,b,'ADD')
    base=m.mix(m.step(z,-.035,.26),(.057,.130,.155),(.003,.012,.026))
    base=plus(base,(.087,.157,.177),halo(.163))
    base=plus(base,(.72,.78,.70),halo(.033))
    n1=noise(3.,16.,3.83,7,.61)
    n2=noise(9.,124.,7.14,6,.31)
    n3=noise(1.7,7.4,.81,5,.55)
    cl=m.add(m.mul(n1,.53),m.add(m.mul(n2,.31),m.mul(n3,.16)))
    cov=m.step(cl,.454,.667)
    gap=m.step(r,.022,.131)
    op=m.mul(cov,m.add(.18,m.mul(gap,.67)))
    haze=m.mix(m.step(cl,.47,.67),(.112,.194,.224),(.027,.064,.093))
    haze=plus(haze,(.47,.536,.52),halo(.123))
    cirrus=m.mul(m.step(n2,.46,.70),m.step(n1,.48,.65))
    field=m.mix(op,base,haze)
    disc=m.step(r,MRAD+.00028,MRAD-.00028)
    maria=noise(41,47,5.05,6,.48)
    moon=m.mix(m.step(maria,.32,.61),(1.05,1.32,1.42),(2.16,2.12,1.76))
    moon=m.mix(m.mul(.58,op),moon,haze)
    moon=m.mix(m.n('LightPath').outputs['Is Glossy Ray'],moon,(3.3,4.4,4.9))
    # A bank of cloud crosses the same direction as the wind. Its
    # transmission is identical to the eye and the lake.
    wind=m.val('VAPOUR',-.38)
    u=m.add(dx,m.add(m.mul(dz,-.70),m.add(m.mul(m.sub(n1,.5),.210),m.mul(m.sub(n2,.5),.079))))
    shroud=m.step(m.sub(wind,u),-.058,.064)
    behind=m.mix(m.step(n2,.34,.67),(.083,.146,.174),(.16,.214,.230))
    field=m.mix(disc,field,moon)
    field=m.mix(m.mul(shroud,m.step(r,.30,.105)),field,behind)
    field=plus(field,(.26,.35,.39),m.mul(cirrus,m.add(.115,halo(.123))))
    field=plus(field,(.068,.094,.104),m.step(z,.026,-.043))
    mat=silent(m.out(m.n('Emission',{0:field,1:1.}).outputs[0]))
    sky_only(mesh([(-1250,785,-250),(1250,785,-250),(1250,785,1190),(-1250,785,1190)],
               [(0,1,2,3)],mat,name='云隙'))
    return mat

