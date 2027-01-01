"""画里庐州 · 28   门环 / The empty house, 0…99 at 24 fps.
All dimensions in metres. The ground is below the crown of the threshold,
the outside of the closed doors lies near y = 0, and the yard is at -y.
    blender -b -t 3 -P c28.py -- checks 640 12 0,32,72,99 CPU
"""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
OUT = os.path.abspath(OUT)  # R.filepath also needs the drive for a relative OUTDIR.
N = 134                                                    # from frame 88 on the two leaves swing open inwards and the lens goes through
OPEN0,OPEN1=3.62,5.42
def opening(t):
    q=np.clip((t-OPEN0)/(OPEN1-OPEN0),0,1);return 1.42*(q**2.1*(3.1-2.1*q)/1.0)            # heavy: slow to start, runs, comes to rest against the wall
S.render.fps = FPS
S.frame_start, S.frame_end = 0, N-1
pi, tau = np.pi, np.pi*2
sin, cos = np.sin, np.cos
rng = np.random.default_rng
from mathutils import Matrix

def frame(name, loc=(0,0,0), parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.parent = parent
    o.location = loc
    return o

def mount(o, parent, loc=(0,0,0)):
    o.parent = parent
    o.location = loc
    return o

def brick(name, center, size, mat, wear=0):
    b = Bag()
    b.box(center, size)
    o = b.done(mat, name=name)
    if wear:
        bevel(o, wear, 4)
    return o

def stack(*xyz):
    return np.stack(np.broadcast_arrays(*xyz), -1)

def unit(a):
    return a/(np.linalg.norm(a, axis=-1, keepdims=True)+1.e-12)

def path3(p, n=6):
    p = np.array(p, float)
    return np.c_[prof(p[:,:2],n),prof(p[:,1:],n)[:,1]]

def oval(b, c, rad, n=12, k=8):
    u = np.arange(n)[:,None]*tau/n
    v = np.linspace(-pi/2, pi/2, k)
    b.grid(c+stack(cos(u)*cos(v), sin(u)*cos(v), sin(v))*rad, True)

def absn(m,v): return m.mt('ABSOLUTE', v)
def high(m,a,b): return m.mt('MAXIMUM',a,b)
def low(m,a,b): return m.mt('MINIMUM',a,b)
def sumw(m,*terms):
    out = 0
    for x, w in terms: out = m.add(out,m.mul(x,w))
    return out

# The slight wash of the night sky sets a floor to the very deepest blacks.
def finish(m, sh):
    return m.out(air(m, sh, (.060,.097,.135), .044, .70,.35, .18))

# Each hewn board has its own crown, split ends, worn shoulders and arrises.
# The two attributes are distances from an edge and the rust run below a nail.
def attrib(obj, name, vals):
    a = obj.data.attributes.new(name,'FLOAT','POINT')
    a.data.foreach_set('value',np.asarray(vals,'f').ravel())

def pat(m, name): return m.n('Attribute', attribute_name=name).outputs['Fac']

def lacquer():
    m = M('乌漆 / flaked lampblack over grey elm')
    x,y,z = m.xyz()
    edge, stain = pat(m,'wear'), pat(m,'runoff')
    # The checking is broken up by islands of sound lacquer, and follows
    # the same undulations as the long exposed fibres beneath the finish.
    fade=m.noise(5.2,(1.45,1,.67),5,dist=.5)
    curl=m.noise(14,(1,1,.25),5,dist=.4,loc=(8,3,1))
    wave=m.noise(4.2,(1,1,.60),3,loc=(.2,3,3))
    long=m.add(x, sumw(m,(wave,.018),(curl,.005)))
    coord=m.n('CombineXYZ',{0:long,1:y,2:z}).outputs[0]
    def fibre(scale,stretch,detail):
        p=m.n('VectorMath',{0:coord,1:(1.,1.,stretch)},operation='MULTIPLY').outputs[0]
        return m.n('TexNoise',{'Vector':p,'Scale':scale,'Detail':detail,'Roughness':.58}).outputs[0]
    f, pore, chips = fibre(86.,.045,4),fibre(293.,.037,3),fibre(46.,.28,5)
    base=m.step(z,.018,.25,.075,0.)
    age=m.add(sumw(m,(fade,.47),(curl,.18),(chips,.18),(f,.17),(edge,.18)),base)
    peel=m.step(age,.589,.629)
    redcoat=m.step(age,.565,.594)
    grit=m.noise(235.,(1,1,.64),3)
    uneven=m.n('TexNoise',{'Vector':coord,'Scale':31.,'Detail':3.}).outputs['Color']
    grid=m.n('VectorMath',{0:coord,1:(1.,1.,.38)},operation='MULTIPLY').outputs[0]
    jag=m.n('VectorMath',{0:uneven,1:(.018,.016,.019)},operation='MULTIPLY').outputs[0]
    vv=m.n('VectorMath',{0:grid,1:jag},operation='ADD').outputs[0]
    cell=m.n('TexVoronoi',{'Vector':vv,'Scale':54.},feature='DISTANCE_TO_EDGE').outputs[0]
    craze=m.mul(m.step(cell,.000,.021,1.,0.),m.step(age,.497,.614))
    crack=high(m,craze, m.mul(m.step(f,.255,.337,.95,0.),m.step(chips,.31,.53)))
    pigment=m.ramp(sumw(m,(fade,.45),(f,.30),(curl,.25)),
                   (.31,(.008,.007,.007)),(.49,(.021,.019,.017)),(.64,(.050,.043,.037)))
    bare=m.ramp(sumw(m,(f,.62),(pore,.25),(fade,.13)),
                (.32,(.032,.025,.020)),(.50,(.095,.082,.066)),(.68,(.198,.184,.145)))
    c=m.mix(redcoat,pigment,(.071,.037,.022))
    c=m.mix(peel,c,bare)
    grain=m.mul(m.step(f,.34,.50,.86,0.),m.step(curl,.33,.67,.27,.97))
    c=m.mix(grain,c,(.005,.004,.003))
    c=m.mix(m.mul(crack,.88),c,(.003,.002,.0015))
    c=m.mix(m.mul(stain,m.step(f,.28,.57,.85,.38)),c,(.095,.029,.009))
    c=m.mix(m.mul(m.step(z,.035,.118,.85,0),m.step(chips,.26,.62)),c,(.034,.044,.023))
    rough=m.add(m.add(.275,m.mul(curl,.28)),m.mul(peel,.31))
    h=sumw(m,(f,.51),(pore,.24),(chips,.11),(grit,.09),(crack,-.21),(peel,-.19),(curl,.52))
    return finish(m,m.bsdf(c,rough,m.bump(h,.71,.0035),.36,
                         **{'Coat Weight':m.mul(m.sub(1.,redcoat),.115),'Coat Roughness':.38}))
LAC = lacquer()
DARK = plain('shadows between boards',(.003,.002,.001),(.015,.010,.006),16)
ELM = wood('门枋',(.016,.011,.008),(.084,.055,.037),2,14,.48,.65,(.115,.084,.057))
LIME = plain('粉墙 / smoked lime',(.106,.096,.078),(.32,.29,.255),6,.88,.42,.006)
JAMB = .516
HINGE = np.array((JAMB,.025,0.))
LEAF = frame('右扇 · windward hinge',HINGE)
LHINGE=Vector((-HINGE[0],HINGE[1],HINGE[2]));LLEAF=frame('左扇 · hinge',LHINGE);HALF = {-1:frame('左扇 · boards',-LHINGE,LLEAF),1:frame('右扇 · boards',-HINGE,LEAF)}
STUDS = {}
for s in (-1,1):
    r=rng(900+s)
    rows=[]
    for j,height in enumerate((.227,.660,1.301,1.754)):
        for k,dist in enumerate((.081,.245,.432)):
            rows.append((s*(dist+r.normal(0,.003)),height+r.normal(0,.003),
                         r.uniform(.0165,.0205),j==1 and k==1 and s==-1))
    STUDS[s]=rows

def plank(s,i,a,b):
    seed=230+i*13+s
    r=rng(seed)
    u=np.r_[0,.004,.012,.026,np.linspace(.050,.95,37),.974,.988,.996,1.]
    v=np.r_[0,.0007,.002,.004,.008,np.linspace(.013,.983,325),.993,1]
    U,V=np.meshgrid(u,v,indexing='ij')
    X=s*(a+(b-a)*U)
    Z=.026+V*2.12+r.uniform(-.003,.004)
    lo=fb(U*7,seed,6)
    Z+=ss(.05,0,V)*(.005*lo+.008*ss(.05,.6,fb(U*3,seed+11,5))+.010*ss(.65,1.2,lo))
    edge=np.minimum(U,1-U)
    shoulder=ss(.040,0,edge)
    rim=fb(Z*3.3,seed+50,6)+fb(Z*31,seed+14,4)*.45
    X+=s*shoulder*(1-2*U)*(.00068*rim+.00105*ss(.65,1.4,rim))
    Y=r.uniform(-.0018,.0018)+r.uniform(-.0022,.0022)*(U-.5)
    Y+=.0017*fb(Z*.95+U*.24,seed+10,4)+.0008*fb(U*3+Z*.33,seed+51,3)
    Y+=.00018*fb(U*21+Z*1.1,seed+43,4)+.0036*shoulder+.0037*ss(.003,0,V)
    Y+=.0019*shoulder*ss(.29,1.,rim)
    P=stack(X,Y,Z)
    wear=ss(.12,0,edge)*(.34+.52*ss(-.8,.9,rim))+.4*ss(.022,0,V)
    rust=0.*X
    for x,z,rad,lost in STUDS[s]:
        dz=z-Z
        dx=X-x-.0014*fb(Z*16,seed+3,4)
        rust+=ss(.035,.012,np.hypot(dx,dz))+.78*ss(.135,0,dz)*ss(-.004,.01,dz)*ss(.013,.001,abs(dx+.005))
    if s<0:
        P,wear,rust=P[::-1],wear[::-1],rust[::-1]
    o=gridmesh(P,LAC,name='手刨门板')
    attrib(o,'wear',wear)
    attrib(o,'runoff',np.clip(rust,0,1))
    mount(o,HALF[s])
    # The inner arris has been planed away at the back of the meeting stile.
    b1=Bag()
    for j in (0,-1):
        Q=P[j]
        back=Q.copy()
        back[:,1]=.058
        back[:,0]+=s*.017 if i==0 and j==(0 if s==1 else -1) else 0.
        b1.grid(np.array([Q,back]))
    Q=P[:,0]
    b1.grid(np.array([Q,Q+[0,.052,0]]))
    mount(b1.done(ELM,True,'old end grain'),HALF[s])

for s,limits in [(-1,[.0026,.167,.341,.526]),(1,[.0025,.178,.326,.526])]:
    for i in range(3): plank(s,i,limits[i]+(.00125 if i else 0),limits[i+1]-.0012)
    mount(brick('backing', (.276*s,.049,1.098),(.504,.024,2.116),DARK),HALF[s])
    brick('门框',(.589*s,.011,1.10),(.146,.128,2.25),ELM,.006)
    brick('raised bead',(.524*s,-.053,1.09),(.020,.032,2.20),ELM,.006)
    brick('stone wall', (s*1.215,.098,1.2),(1.10,.21,3.2),LIME,.007)
FAR_=brick('darkness inside',(0,3.4,1.2),(9.,.06,6.),DARK)

# Clenched, flattened iron heads with a washer pressed into the wood.
def iron():
    m=M('雨锈 / wrought iron')
    a=m.noise(40,d=4,dist=.38,kind='World')
    b=m.noise(240,d=3,rough=.62,kind='World')
    v=sumw(m,(a,.62),(b,.29),(m.n('NewGeometry').outputs['Random Per Island'],.09))
    c=m.ramp(v,(.26,(.021,.022,.020)),(.44,(.052,.044,.035)),
              (.515,(.093,.032,.011)),(.615,(.216,.074,.019)),(.76,(.068,.024,.009)))
    return finish(m,m.bsdf(c,m.step(v,.4,.62,.44,.82),m.bump(b,.53,.00165),.42,
                      Metallic=m.step(v,.395,.57,.78,.08)))
IRON=iron()
HOLE=plain('missing nail',(.002,.001,.001),(.014,.007,.004),75)
def disc(b,profile,n=64,pos=(0,0,0),wobble=0,phase=0):
    # Radius / projection from the face of the door. Positive projection = -Y.
    a=np.arange(n)[:,None]*tau/n
    rad,d=np.asarray(profile).T
    rr=rad*(1+wobble*(sin(3*a+phase)+.5*sin(a*7-2*phase)+.26*cos(a*17+phase)))
    b.grid(pos+stack(rr*cos(a),-d,rr*sin(a)),True)

for s in (-1,1):
    B=Bag()
    for j,(x,z,r,lost) in enumerate(STUDS[s]):
        if lost:
            b=Bag()
            disc(b,[(.010,.001),(.006,.003),(0,.002)],16,(x,0,z),.08,2)
            mount(b.done(HOLE,True,'拔钉处'),HALF[s])
            continue
        disc(B,np.array([(1.14,-.20),(1.2,.085),(1.17,.17),(1.08,.21),(.90,.19),
                          (.91,.29),(.86,.42),(.72,.59),(.46,.73),(.22,.77),(0.,.785)])*r,
             28,(x,-.0004,z),.029,j*1.7+s)
    mount(B.done(IRON,True,'锻铁门钉'),HALF[s])

# Old bronze. Oxide sits in the sheltered parts of the casting. Only the
# underside of the hoop carries the long, warm rub from the palm.
def cast_bronze(hoop=False):
    m=M('抚痕 / rubbed bronze' if hoop else '铜绿 / sand cast bronze')
    x,y,z=m.xyz()
    seed=m.n('ObjectInfo').outputs['Random']
    offset=m.n('CombineXYZ',{0:seed,1:m.mul(seed,2.65),2:m.mul(seed,-1.62)}).outputs[0]
    pool=m.noise(15.,d=5,rough=.62,dist=.45)
    m.put(m.last.inputs['Location'],offset)
    salts=m.noise(112.,d=4,rough=.62,dist=.30)
    m.put(m.last.inputs['Location'],offset)
    pores=m.noise(610.,d=2)
    m.put(m.last.inputs['Location'],offset)
    A=sumw(m,(pool,.54),(salts,.30),(pores,.16),(seed,.038))
    if hoop:
        palm=m.step(m.add(z,m.mul(m.sub(pool,.5),.052)),-.105,-.148)
        contact=m.step(absn(m,x),.016,.009)
        wear=high(m,palm,m.mul(contact,.65))
    else:
        wear=m.mul(m.step(y,-.004,-.020),.26)
    low_=m.sub(1.,m.step(m.mt('ABSOLUTE',y),.0045,.0115)) if not hoop else m.val('zero',0.);oxide=m.mul(m.step(m.add(A,m.mul(low_,.075)),.520,.690),m.sub(1.,wear))          # verdigris keeps to the hollows and under the rim; the open bronze is brown-black
    raw=m.ramp(A,(.28,(.040,.026,.017)),(.465,(.092,.057,.030)),(.63,(.050,.031,.019)))
    raw=m.mix(m.mul(wear,.8),raw,(.36,.225,.110))
    patina=m.ramp(sumw(m,(pool,.44),(salts,.56)),
                  (.35,(.010,.013,.011)),(.50,(.021,.027,.018)),(.61,(.042,.052,.034)),(.76,(.105,.115,.080)))
    c=m.mix(oxide,raw,patina)
    pits=m.mul(m.step(salts,.465,.660),m.step(pores,.50,.68))
    c=m.mix(m.mul(pits,.73),c,(.013,.013,.006))
    rough=m.add(m.sub(.465,m.mul(wear,.245)),m.mul(oxide,.275))
    h=sumw(m,(pool,.52),(salts,.38),(pores,.33),(oxide,.24),(pits,-.64))
    return finish(m,m.bsdf(c,rough,m.bump(h,m.sub(.49,m.mul(wear,.34)),.00105),.4,
                      Metallic=m.sub(.91,m.mul(oxide,.78))))
BRONZE=cast_bronze()
RUB=cast_bronze(True)
# A single master casting, fixed with eight peened pins. The shallow flutes
# run into a rolled lip, leaving the inner field of the boss unadorned.
def casting():
    B=Bag()
    p=prof([(.094,-.002),(.096,.003),(.095,.005),(.093,.0065),(.091,.006),
            (.089,.0042),(.087,.0054),(.084,.0062),(.079,.005),(.074,.004),
            (.063,.006),(.052,.008),(.049,.0095),(.048,.0115),(.046,.0128),
            (.044,.0125),(.042,.0105),(.040,.010),(.038,.011),(.036,.014),
            (.032,.019),(.026,.023),(.018,.026),(.010,.027),(0,.028)],3)
    a=np.arange(256)[:,None]*tau/256
    r,d=p.T
    flower=cos(8*a)
    rr=r*(1+ss(.042,.087,r)*(.050*flower-.013*cos(16*a)+.003*cos(24*a))
          +.0024*sin(a*5+.21)+.0014*sin(a*23))
    depth=d+.0034*ss(.048,.060,r)*ss(.084,.066,r)*(.55+.45*flower)**.55
    depth+=.00028*sin(7*a+.03)*ss(.032,.077,r)
    B.grid(stack(rr*cos(a),-depth,rr*sin(a)),True)
    for j in range(8):
        th=j*pi/4
        disc(B,[(.0058,.006),(.0057,.009),(.0043,.0117),(.0025,.0127),(0,.013)],
             20,(cos(th)*.074,0,sin(th)*.074),.025,j)
    # A folded bail passes around the slender top of the ring. Its hole
    # runs along the hinge pin, so the hoop can lift and fall freely.
    a=np.arange(80)[:,None]*tau/80
    pr=np.array([(.0108,-.0125),(.0115,-.0138),(.016,-.0135),(.018,-.0115),
                 (.0188,-.007),(.0185,.008),(.0178,.011),(.016,.013),
                 (.0118,.0135),(.0106,.012),(.0105,-.0126)])
    rr,xx=pr.T
    B.grid(stack(xx,-.051+rr*cos(a),rr*sin(a)),True)
    disc(B,[(.018,.022),(.017,.026),(.015,.030),(.0118,.032),
            (.0115,.035),(.014,.039),(.011,.040),(0,.040)],56)
    return B.done(BRONZE,True,'葵口铜铺首')
def hoop():
    B=Bag()
    a=np.arange(208)[:,None]*tau/208
    v=np.linspace(0,tau,33)
    rad=.075
    rho=.0081+.0047*(.5-.5*cos(a))**1.2+.00017*sin(7*a)+.00009*cos(13*a)
    # Gently flattened palm and a pair of fine chased fillets on each shoulder.
    ar=np.minimum(a,tau-a)
    for ang,h,w in [(.295,.00135,.024),(.362,.00082,.017),(.454,.0004,.012)]:
        rho+=h*np.exp(-((ar-ang)/w)**2)
    tube=rad+rho*cos(v)
    B.grid(stack(tube*sin(a)*.974,rho*sin(v)*.96+.0004*sin(a*3),tube*cos(a)-rad),True)
    return B.done(RUB,True,'衔环 · 磨亮下弧')

PLATE, RING = casting(), hoop()
def copyshape(o): return link(bpy.data.objects.new(o.name,o.data))
ZB=1.018
RB=.156
PIVOT=np.array((RB,-.052,ZB))
for s in (-1,1):
    pos=(s*RB,-.0015,ZB+(0 if s>0 else .0038))
    base=mount(PLATE if s>0 else copyshape(PLATE),HALF[s],pos)
    base.rotation_euler.y= .034 if s>0 else -.31
    # The load has worn a slightly diagonal bearing in the right eye.
    seat=frame('环眼', (pos[0],PIVOT[1],pos[2]),HALF[s])
    seat.rotation_euler.z=.145 if s>0 else -.097
    ring=mount(RING if s>0 else copyshape(RING),seat)
    if s>0: SWING=ring
    else: SWL=ring
    pin=Bag()
    disc(pin,prof([(.025,-.002),(.026,.004),(.024,.006),(.020,.007),(.019,.009),
                   (.017,.014),(.012,.017),(.005,.018),(0.,.018)],3),52)
    mount(pin.done(BRONZE,True,'承环钉'),HALF[s],(pos[0],-.001,pos[2]-.15))

# Slightly buckled paper. The edges are missing in bites of several sizes,
# and the stains left by the ink have no legible character or glyph.
def redpaper():
    m=M('残联 / bleached madder on bast paper')
    x,y,z=m.xyz()
    u,v,_=m.xyz('UV')
    edge=high(m,absn(m,m.sub(u,.5)),m.mul(absn(m,m.sub(v,.5)),.96))
    pulp=m.noise(93.,(1,1,.42),5,dist=.8)
    bleach=m.noise(8.,(1,1,.72),6,dist=.45)
    tide=m.noise(23.,(1.4,1,.78),4,dist=1.6)
    c=m.ramp(sumw(m,(bleach,.62),(pulp,.38)),
             (.29,(.085,.015,.011)),(.53,(.253,.056,.035)),(.685,(.390,.175,.104)))
    stain=m.mul(m.step(absn(m,m.sub(u,.5)),.36,.25),m.step(tide,.500,.571))
    c=m.mix(m.mul(stain,.73),c,(.029,.016,.012))
    edge=m.add(edge,m.mul(m.sub(pulp,.5),.088))
    c=m.mix(m.step(edge,.467,.516),c,(.40,.267,.162))
    return finish(m,m.bsdf(c,.84,m.bump(pulp,.36,.00072),.18))
RED=redpaper()
for s in ():          # red paper couplets are later than the Song; the posts stay bare
    seed=440+s
    U,V=np.meshgrid(np.linspace(0,1,39),np.linspace(0,1,480),indexing='ij')
    Z=.303+.058*s+1.55*V
    Z+=ss(.063,0,V)*(.034*fb(U*2,seed,8)+.022*fb(U*7,seed+2,7)+.052*U)
    X=.590*s+.103*(U-.5)+.003*fb(V*4,seed,3)+.009*s*(V-.5)
    tear=fb(Z*8,seed+7,5)+.48*fb(Z*73,seed+13,4)
    uptake=fb(Z*11,seed+6,6)+.32*fb(Z*87,seed+9,3)
    X+=ss(.38,0,U)*(.0017*tear+.017*ss(.33,1.26,tear))
    X-=ss(.65,1,U)*(.0028*uptake+.020*ss(.58,1.2,uptake))
    Y=-.0548-.00068*fb(U*4+Z*6,seed,4)-.00035*fb(Z*33-U,seed+1,3)
    Y-=ss(.16,0,np.minimum(U,1-U))*(.0018+.011*ss(.15,.94,tear))
    Y-=ss(.04,0,V)*(.014+.012*fb(U*3,seed+1,3))
    gridmesh(stack(X,Y,Z),RED,stack(U,V),name='春联残纸')

# Cut stone, the worn centre slightly hollow from traffic.
def stone_mat():
    m=M('青石 / damp gneiss')
    t=m.noise(7.,(1,1,2),6,dist=.34)
    g=m.noise(60.,(1,1,1.5),5,rough=.64)
    f=m.noise(328.,d=3)
    c=m.ramp(sumw(m,(t,.41),(g,.35),(f,.24)),
        (.32,(.033,.032,.026)),(.49,(.101,.103,.094)),(.65,(.245,.239,.206)))
    c=m.mix(m.step(f,.66,.78,0,.58),c,(.39,.38,.32))
    return finish(m,m.bsdf(c,m.step(t,.37,.67,.38,.81),
                           m.bump(sumw(m,(t,.54),(g,.46),(f,.24)),.63,.0045),.30))
STONE=stone_mat()
def crown(x,y):
    return .005-.013*np.exp(-((x+.034)/.305)**2)*ss(.055,-.17,y)+.003*fb(6*x+y*7,263,4)+.0017*fb(22*x-y*28,310,4)
hprof=np.array([[-.279,-.165],[-.279,-.08],[-.278,-.048],[-.275,-.027],[-.269,-.017],
                [-.259,-.010],[-.245,-.005],[-.230,-.0025],[-.215,0],[.135,0]])
U,V=np.meshgrid(np.linspace(-.91,.91,540),np.r_[np.arange(8),np.linspace(8,9,75)],indexing='ij')
Y=np.interp(V,np.arange(len(hprof)),hprof[:,0])
Z=np.interp(V,np.arange(len(hprof)),hprof[:,1])
chips=ss(.29,1.24,fb(U*17+Z*4,71,5)+.37*fb(U*58-Z*32,79,4))*ss(.202,.272,-Y)
Y+=ss(.22,.27,-Y)*(.005*fb(U*6+Z*15,198,4)+.005*chips)
Z+=crown(U,Y)-.009*chips+.00064*fb(U*85+Y*68,278,4)
gridmesh(stack(U,Y,Z),STONE,name='踏穿的石槛')
brick('院地',(0,-.4,-.205),(4,3,.13),STONE,.02)


# ---- Between the paving stones --------------------------------------------------
# Tapered blades are folded down the midrib. The low sorrel has three
# notched, cupped leaflets. Small old culms thread up through the new growth.
def green(name,a,b,trans=.24):
    m=M(name)
    g=m.noise(26.,d=3)
    rnd=m.n('NewGeometry').outputs['Random Per Island']
    z=m.xyz()[2]
    t=sumw(m,(g,.29),(rnd,.39),(m.step(z,.001,.142),.32))
    c=m.ramp(t,(.08,tuple(x*.26 for x in a)),(.37,a),(.79,b))
    sh=m.mixsh(trans,m.bsdf(c,.51,spec=.24),m.n('BsdfTranslucent',{'Color':c}).outputs[0])
    return finish(m,sh)

SEDGE=green('石上新草',(.027,.062,.014),(.187,.295,.066))
WOODRUSH=green('宿草',(.084,.055,.019),(.336,.241,.087),.17)
SORREL=green('酢浆草',(.014,.051,.017),(.108,.241,.049),.36)
HAIRS=green('细穗',(.082,.086,.024),(.356,.361,.142),.22)
m=M('真苔 / cushions')
velvet=m.noise(95.,d=4,rough=.64)
buds=m.noise(485.,d=2)
tone=m.ramp(sumw(m,(velvet,.6),(buds,.4)),(.27,(.008,.013,.003)),(.49,(.033,.052,.009)),(.68,(.116,.142,.025)))
MOSS=finish(m,m.bsdf(tone,.91,m.bump(m.add(velvet,buds),.68,.002),.11))
SOIL=plain('泥屑',(.008,.006,.003),(.062,.045,.022),80,.95,.44,.002)
IVORY=plain('旧瓣',(.36,.30,.195),(.665,.638,.519),80,.63,.15,.00048)
dew=M('夜露')
DEW=dew.out(dew.bsdf((.80,.91,.97),.065, spec=.50,
                    **{'Transmission Weight':.96,'IOR':1.332}))
r=rng(1985)
grass,dry,sorrel,head,water=[Bag() for _ in range(5)]
def clump(root,num,height,spread,width,reach=1.,drops=False):
    u,v=np.meshgrid(np.linspace(0,1,16),[-1,0,1],indexing='ij')
    for j in range(num):
        a=r.uniform(0,tau)
        foot=np.array(root)+r.uniform(.1,1.)*spread*np.array((cos(a),sin(a)*.4,0))
        angle=a+r.normal(0,.54)
        if root[1]>-.1 and sin(angle)>0: angle=-angle
        h=height*r.uniform(.48,1.22)
        dr=r.random()<.145
        tilt=r.uniform(.11,1.07)*reach
        curl=r.uniform(.26,.91)*tilt+.06
        z=h*(u-curl*.73*u**3.1)
        length=h*tilt*(.20*u+.67*u**2.2)
        ph=angle+r.normal(0,.52)*u
        across=angle+r.uniform(-1.16,1.16)+u*r.uniform(-1.5,1.5)
        w=width*r.uniform(.45,1.05)*(.65+.68*u)*(1.-u**2.15)**.67
        P=foot+stack(length*cos(ph)-w*v*sin(across),length*sin(ph)+w*v*cos(across),
                     z+w*(.38*abs(v)+.38*v*cos(across)))
        (dry if dr else grass).grid(P)
        if drops and j%8==2:
            q=P[r.integers(8,15),r.choice([0,2])]
            size=r.uniform(.00077,.00170)
            oval(water,q,(size,size,size*1.17))
def corymb(x,y,h):
    a=r.uniform(0,tau)
    end=np.array((x+.026*cos(a),y-abs(.021*sin(a)),h))
    root=np.array((x,y,-.004))
    sorrel.tube(path3([root,(root+end)/2+[.005,0,.005],end]),np.linspace(.00078,.00042,13),6)
    u,v=np.meshgrid(np.linspace(0,1,10),np.linspace(-1,1,9),indexing='ij')
    size=r.uniform(.011,.023)
    for j in range(3):
        ang=a+j*tau/3+r.normal(0,.1)
        l=size*r.uniform(.88,1.08)
        wd=np.sin(pi*(u*.89+.035))**.60*(.33+.45*u)
        n=u*(1-.17*np.exp(-(v/.20)**2)*u**6)
        rise=r.uniform(-.08,.56)
        sorrel.grid(end+l*stack(n*cos(ang)-v*wd*sin(ang),n*sin(ang)+v*wd*cos(ang),
                        .22*abs(v)*wd+rise*n-.34*n**4+.12*wd*v))
def spike(p,h,d):
    u=np.linspace(0,1,42)
    P=np.array(p)+stack(d*u**1.65+.006*sin(3*u),-.042*u**2,h*(u-.11*u**4))
    grass.tube(P,np.linspace(.00092,.00032,len(P)),6)
    for j in range(30,42):
        w=unit(P[j]-P[j-1])
        a=2.4*j
        arm=w+np.array((.77*cos(a),.58*sin(a),.1))
        k=.006*r.uniform(.78,1.22)
        head.tube([P[j],P[j]+arm*k*.52,P[j]+arm*k], [.00028,.0013,.0002],6)
for x,y,n,h,rad,wd in [(-.365,-.024,32,.101,.061,.0038),(-.253,-.008,21,.062,.026,.0024),
    (-.142,-.016,19,.079,.023,.0038),(-.078,-.014,34,.136,.019,.0038),
    (-.018,-.006,21,.20,.015,.0036),(.022,-.011,16,.116,.013,.0025),
    (.064,-.016,9,.053,.019,.003),(.159,-.018,12,.041,.024,.002),
    (.279,-.021,22,.096,.031,.003),(.355,-.010,28,.113,.039,.0034)]:
    clump((x,y,-.006),n,h,rad,wd,drops=True)
for i in range(24):
    x=r.choice([-.20,-.123,.031,.195,.251])+r.normal(0,.017)
    corymb(x,r.uniform(-.055,-.024),r.uniform(.023,.066))
spike((-.043,-.032,0),.235,-.064)
spike((-.086,-.025,0),.171,-.079)
spike((.012,-.021,0),.167,.065)
spike((.257,-.014,0),.128,.043)
# A foreground leaf, bent by the pendant drop at its tip.
u,v=np.meshgrid(np.linspace(0,1,36),[-1,0,1],indexing='ij')
tip=stack(-.39+.225*u,-.368-.062*u+.005*v*(1-u*u),
          -.138+.565*u-.388*u**2+.006*v*(1-u**2))
grass.grid(tip)
oval(water,tip[-1,1]-[0,0,.0023],(.0029,.0028,.0035),16,10)
for x,y,n,h in [(-.38,-.315,19,.296),(.29,-.312,27,.242),(-.308,-.523,12,.34),(.128,-.54,10,.245)]:
    clump((x,y,-.142),n,h,.038,.0049,.62)
GRASS=[]
for bag,mat,name in [(grass,SEDGE,'春草'),(sorrel,SORREL,'三叶'),(dry,WOODRUSH,'去年枯叶'),(head,HAIRS,'穗'),(water,DEW,'露')]:
    o=bag.done(mat,True,name)
    P=np.concatenate(bag.V)
    GRASS.append((o,P))
# Moss colonises the damp border and a few shallow pits. Fine, crumbling
# hummocks and sporophyte stems break the outline against the wet stone.
mounds,sprigs,grit=Bag(),Bag(),Bag()
for j in range(148):
    x=r.uniform(-.64,.64)
    y=r.uniform(-.052,.017) if j<120 else r.uniform(-.232,-.204)
    if j>=120 and abs(x)<.165: continue
    z=float(crown(np.array(x),np.array(y)))
    scale=r.uniform(.010,.048) if j<120 else r.uniform(.008,.023)
    u,v=np.meshgrid(np.linspace(0,tau,19,endpoint=False),np.linspace(1.56,0,8),indexing='ij')
    rad=scale*(1+.23*cos(3*u+j)+.16*sin(u*7+j)+.14*r.normal(size=u.shape))
    a=rad*sin(v)
    xx,yy=x+a*cos(u),y+.61*a*sin(u)
    P=stack(xx,yy,crown(xx,yy)-.005+rad*cos(v)*r.uniform(.25,.48)+.0015*r.normal(size=a.shape))
    mounds.grid(P,True)
    for k in range(r.integers(23,48)):
        start=P[r.integers(19),r.integers(2,6)]
        end=start+r.uniform(.001,.006)*np.array((r.normal(0,.4),r.normal(0,.4),1.))
        sprigs.tube([start-[0,0,.002],end], [.00125,.00045],4)
        if k==4 and j%4==1:
            tip=end+np.array([r.normal(0,.006),-.002,r.uniform(.009,.020)])
            sprigs.tube([end,tip],.00023,4)
            oval(sprigs,tip,(.00076,.00065,.00165),6,5)
for j in range(341):
    x,y=r.uniform(-.55,.55),-min(.234,r.exponential(.051))
    rad=r.uniform(.0007,.0044)
    oval(grit,(x,y,float(crown(np.array(x),np.array(y)))),(rad*1.28,rad,rad*.68),6,5)
mounds.done(MOSS,True,'湿苔')
sprigs.done(SEDGE,True,'苔上细茎')
grit.done(SOIL,True,'尘土')
petals=Bag()
def petal(b,c,d,side,normal,length,bend):
    u,v=np.meshgrid(np.linspace(0,1,11),np.linspace(-1,1,7),indexing='ij')
    w=(sin(pi*(u*.982+.009))**.50)*(.20+.419*u)
    a=u*(1-.072*u**8*np.exp(-(v/.29)**2))
    b.grid(np.asarray(c)+length*(a[...,None]*d+(w*v)[...,None]*side+
        (bend*u*u+.15*v*v*w+.07*u*v+.08*sin(4*u))[...,None]*normal))
for x,y,angle,length in [(-.275,-.116,1.4,.020),(-.212,-.124,-.35,.017),
    (-.197,-.130,1.2,.021),(-.111,-.21,-2.7,.021),(.091,-.097,.3,.022),
    (.114,-.088,-2.,.017),(.147,-.17,-.42,.020),(.287,-.108,-2.15,.021),
    (.009,-.038,-1.5,.022),(-.25,-.041,.23,.019),(.242,-.061,.66,.019)]:
    z=float(crown(np.array(x),np.array(y)))
    petal(petals,(x,y,z+.001),np.array((cos(angle),sin(angle),0)),
          np.array((-sin(angle),cos(angle),0)),np.array((0,0,1)),length,r.uniform(.07,.27))
petals.done(IVORY,True,'石上梨花')

# A handful of fine splits in the oldest boards. Narrow tapered slivers
# standing at the lip expose the darker wood in the fissure.
def checks():
    r=rng(1924)
    split=plain('裂隙',(.002,.001,.0005),(.014,.009,.006),33)
    for s in (-1,1):
        b=Bag()
        for i in range(21):
            x=s*r.uniform(.018,.497)
            z=r.uniform(.017,1.24)
            length=min(r.uniform(.045,.30),max(.02,z-.029))
            if i<6: z=.023+length
            u=np.linspace(0,1,32)
            t=fb(u*3,11*i+2,5)
            w=r.uniform(.00034,.00118)*(1-u**2)*(.87+.23*t)
            a=x+r.uniform(-.010,.010)*u+.0014*t
            height=z-length+u*length
            P=stack(a,-.0023+.00054*t,height)
            b.grid(np.stack([P-stack(w,0,0),P+stack(w,0,0)],1))
        mount(b.done(split,False,'木裂'),HALF[s])
checks()
# ---- Outside the frame --------------------------------------------------------
# Draw the structure in its projection on the doors, then lift every knot
# into space along the ray. Depth differences soften the farther sprays.
# The sun sees solid twigs, veined and folded leaves and five-petalled flowers.
DIRECTION=Vector((.88,1.,-1.36)).normalized()
def pear_tree():
    r=rng(317)
    woodbag,leaves,blossom=Bag(),Bag(),Bag()
    ray=np.array(DIRECTION)/DIRECTION.y
    def lift(x,z,depth): return np.array((x,0.,z))-depth*ray
    def shoot(P,thick,tip=.0013):
        p=path3(P,7)
        u=np.linspace(0,1,len(p))
        side=np.sin(pi*np.arange(len(p))/7)
        p+=r.normal(size=p.shape)*(.00094*side[:,None])
        woodbag.tube(p,(tip+(thick-tip)*(1-u)**1.15)*(1+.063*sin(31*u)),10)
        return p
    def leaf(root,axis,l):
        along=unit(axis)
        side=unit(np.cross(along,ray+r.normal(0,.46,3)))
        n=unit(np.cross(side,along))
        u,v=np.meshgrid(np.linspace(0,1,11),np.linspace(-1,1,5),indexing='ij')
        w=.265*(sin(pi*u)**.78)*(1.25-.54*u)
        leaves.grid(root+l*(u[...,None]*along+(w*v)[...,None]*side+
                              (.33*abs(v)*w-.26*u**2)[...,None]*n))
    def cluster(P,d,scale):
        d=unit(d)
        n=int(r.integers(1,4))
        for i in range(n):
            stalk=unit(.54*d+r.normal(0,.77,3))*scale*r.uniform(.017,.033)
            c=P+stalk
            woodbag.tube([P,c],np.array([.00075,.00044]),5)
            axis=unit(-ray*.78+r.normal(0,.57,3))
            a=unit(np.cross(axis,[.173,.34,1.]))
            b=np.cross(a,axis)
            radius=scale*r.uniform(.016,.022)
            if r.random()<.23:
                oval(blossom,c,np.array([1,.94,1.15])*radius*.44,8,6)
                continue
            oval(blossom,c,(.0037,)*3,6,5)
            ph=r.uniform(0,tau)
            for k in range(5):
                th=ph+tau*k/5+r.uniform(-.06,.06)
                petal(blossom,c,a*cos(th)+b*sin(th),b*cos(th)-a*sin(th),axis,
                      radius*r.uniform(.87,1.08),r.uniform(.09,.31))
        for k in range(r.integers(1,4)):
            leaf(P,d*.42+unit(r.normal(size=3)),scale*r.uniform(.034,.072))
    def stem(marks,diam,amount=0,k=.9):
        line=shoot([lift(*p) for p in marks],diam,diam*.125)
        for j in np.linspace(1,len(line)-1,amount).astype(int):
            i=np.clip(j+r.integers(-2,3),1,len(line)-1)
            cluster(line[i],line[i]-line[i-1],r.uniform(.72,1.09)*k)
        return line
    stem([(-.97,1.36,1.03),(-.63,1.15,.85),(-.49,1.155,.78),(-.34,1.107,.76),
          (-.234,1.127,.71),(-.098,1.202,.69),(.044,1.232,.69),(.17,1.314,.68)],.038)
    stem([(-.493,1.151,.78),(-.414,1.052,.73),(-.329,1.025,.68),(-.258,.972,.61)],.009,3)
    stem([(-.416,1.055,.73),(-.392,.963,.77),(-.343,.922,.78),(-.309,.849,.76)],.004,3)
    stem([(-.341,1.107,.76),(-.304,1.179,.81),(-.239,1.222,.77),(-.205,1.300,.82)],.008,4)
    stem([(-.235,1.126,.71),(-.163,1.102,.69),(-.105,1.120,.65),(-.015,1.086,.63)],.0064,3)
    stem([(-.104,1.198,.69),(-.045,1.167,.70),(.048,1.180,.72),(.093,1.141,.68)],.005,3)
    stem([(-.62,.936,.94),(-.454,.864,.83),(-.363,.774,.77),(-.273,.749,.75),
          (-.191,.774,.74),(-.091,.736,.74)],.013,4)
    stem([(-.359,.777,.77),(-.314,.710,.73),(-.311,.654,.68),(-.251,.59,.66)],.0054,4)
    # A thinner returning spray to the right keeps the two ring shadows
    # separated from the shadows of the bough.
    stem([(.86,1.37,1.17),(.669,1.188,1.01),(.512,1.097,.95),(.447,1.021,.88),
          (.392,.885,.86),(.324,.843,.87),(.283,.764,.83)],.022,3)
    stem([(.449,1.021,.88),(.407,1.042,.84),(.354,1.047,.79),(.307,1.076,.76)],.006,2)
    stem([(.512,1.097,.95),(.452,1.18,.81),(.413,1.205,.89),(.377,1.316,.83)],.013,4)
    stem([(.399,.90,.86),(.403,.961,.85),(.394,.980,.83)],.004,1)
    stem([(.324,.842,.87),(.362,.765,.79),(.352,.704,.73),(.312,.646,.71)],.005,4)
    # Two of the nearest flowers face the moon nearly square on. Put
    # their scalloped shadows in the space beside the right hand ring.
    stem([(.450,1.022,.88),(.406,.973,.72),(.376,.942,.64),(.342,.922,.56),(.308,.875,.46)],.005)
    stem([(.376,.942,.64),(.317,.949,.51),(.289,.965,.45)],.0032)
    for x,z,y,ph,size in [(.310,.875,.46,.21,.035),(.288,.965,.45,.65,.035),
                         (.366,.929,.61,.34,.019)]:
        c=lift(x,z,y)
        for j in range(5):
            th=ph+j*tau/5.
            petal(blossom,c,np.array((cos(th),.03,sin(th))),
                         np.array((-sin(th),0,cos(th))),np.array((0,-1.,0)),
                         size*r.uniform(.94,1.08),r.uniform(.02,.12))
        oval(blossom,c,(.005,)*3,7,5)
    leaf(lift(.342,.922,.56),np.array([.68,-.02,-.73]),.058)
    leaf(lift(.378,.942,.64),np.array([.90,0,-.38]),.071)
    leaf(lift(.335,.944,.55),np.array([.18,.05,.92]),.055)
    # Reflected lower growth visible only during the ascent.
    stem([(.921,.965,1.6),(.682,.773,1.36),(.567,.748,1.27),(.412,.588,1.13),
          (.253,.548,1.01),(.135,.473,1.0),(-.031,.448,.94),(-.117,.384,.87)],.032,6)
    stem([(.416,.591,1.13),(.392,.512,1.11),(.421,.406,1.15),(.35,.30,1.1)],.011,4)
    stem([(.252,.548,1.01),(.204,.64,1.06),(.133,.684,1.06),(.106,.757,1.11)],.007,5)
    stem([(.131,.474,1.0),(.106,.393,.89),(.026,.345,.87),(-.011,.249,.83)],.0074,4)
    stem([(-.034,.446,.94),(-.068,.508,.89),(-.136,.550,.83),(-.205,.53,.81)],.006,3)
    stem([(-.856,.511,1.14),(-.537,.25,.94),(-.418,.204,.86),(-.344,.122,.79),
          (-.239,.104,.74),(-.190,.042,.78)],.021,5)
    stem([(-.344,.122,.79),(-.324,.184,.75),(-.254,.195,.72),(-.224,.231,.74)],.005,3)
    anchor=Vector(lift(-.65,1.15,.85))
    tree=frame('梨梢 · 月影',anchor)
    for b,mat,name in [(woodbag,ELM,'曲枝'),(leaves,SEDGE,'梨叶'),(blossom,IVORY,'簇花')]:
        o=b.done(mat,True,name)
        o.data.transform(Matrix.Translation(-anchor))
        mount(o,tree)
        o.visible_camera=False
        o.visible_glossy=False
        o.visible_diffuse=False
    return tree
PEAR=pear_tree()

# Fine dust and a few larger scales of paint shaken from a high crevice.
# After a brief free acceleration the terminal speeds differ by grain size.
def motes():
    m=M('侧光里的灰')
    v=m.n('ObjectInfo').outputs['Random']
    c=m.mix(v,(.28,.258,.208),(.69,.72,.70))
    mat=m.out(m.bsdf(c,.84,spec=.13,**{'Emission Color':c,'Emission Strength':m.mul(v,.51)}))
    b=Bag()
    oval(b,(0,0,0),(1.,.73,1.18),7,5)
    model=b.done(mat,True,'尘屑')
    model.hide_render=True
    r=rng(716)
    for j in range(58):
        o=copyshape(model)
        o.visible_shadow=False
        root=r.choice([.007,.072,.21,.256],p=[.43,.21,.23,.13])
        x=root+r.normal(0,.019)
        z=r.uniform(1.16,1.23) if j%5 else r.uniform(1.035,1.145)
        y=-r.uniform(.007,.049) if j%4 else -r.uniform(.065,.158)
        start=r.uniform(2.793,3.144)+.065*(x>.18)
        size=r.uniform(.00024,.00084)*(1.12 if j%7==2 else 1)
        speed=r.uniform(.155,.48)
        ph=r.uniform(0,tau)
        for f in range(62,104,2):
            dt=max(f/FPS-start,0.)
            rad=size*e(0.,.063,dt)*e(1.17,.72,dt)
            travel=speed*(dt-.074*(1-math.exp(-dt/.074)))
            o.location=(x+.023*dt+.015*dt*sin(ph+6*dt),y-.072*dt+.012*sin(4*dt+ph)*dt,
                        z-travel+.008*dt*sin(9*dt+ph))
            o.scale=(max(rad,1.e-7),)*3
            o.rotation_euler=(ph+dt*5,ph-dt*12,0.)
            for key in ('location','scale','rotation_euler'):
                o.keyframe_insert(key,frame=f)
motes()
# A dark room seen through a tapered, irregular slit. The lamp falls on a
# patch of plaster inside. The warm reflection dies out at either end.
def inside():
    m=M('一线灯')
    x,y,z=m.xyz()
    d=m.add(z,m.mul(m.sub(m.noise(17,d=3),.5),.035))
    f=m.mul(m.step(d,.849,.978),m.step(d,1.114,1.008))
    w=m.val('lamp')
    a=m.n('Emission',{0:(1.,.392,.113),1:m.mul(w,f)}).outputs[0]
    return m.out(a)
LAMP=inside()
STRIP=brick('灯色映在门后',(-.0036,.019,1.0),(.0032,.001,.56),LAMP)
LUX=light('AREA',(-.002,.022,.981),(-.002,-.14,.98),0,(1.,.366,.098),.014,'漏光',shape='RECTANGLE',size_y=.245)
# Filled in by the northern sky, with the moon high over the left wall.
world((.054,.091,.154),(.087,.127,.159),.405)
MOON=light('SUN',(-2,-3,4),None,3.10,(.533,.766,1.),.0042,'月')
MOON.rotation_euler=DIRECTION.to_track_quat('-Z','Y').to_euler()
# Two gaps in the canopy, aligned with the moon. A soft pool of raking
# light at the threshold, another along the edge of the still-dark stile.
def shaft(where,power,angle):
    loc=Vector(where)-DIRECTION*10.
    return light('SPOT',loc,where,power,(.56,.808,1.),.015,'疏影',
                 spot_size=angle,spot_blend=.99)
shaft((.267,0,.98),4250.,.057)
shaft((-.056,-.067,.08),4400.,.061)
light('AREA',(-1.25,-1.1,1.70),(.0,.0,.87),5.2,(.51,.72,1.),1.4,'院墙反光')
light('AREA',(.65,-.80,1.47),(.08,.0,.99),3.5,(.60,.81,1.),.67,'天窗',shape='RECTANGLE',size_y=1.26)
light('AREA',(-.22,-.53,.52),(-.01,0,.08),1.0,(.68,.84,.98),.48,'水汽')
glint=light('AREA',(.42,-.56,.94),(.15,-.045,.865),1.62,(.87,.91,1.),.042,'环底映月',shape='RECTANGLE',size_y=.28)
glint.visible_diffuse=False
# Just the moving hoop sees the little piece of bright sky between the eaves.
reflectors=bpy.data.collections.new('环上天光')
reflectors.objects.link(SWING)
glint.light_linking.receiver_collection=reflectors
# The focus starts between the first green shoots, passes along the meeting
# stiles and leaves the plane of the wood for the front of the moving hoop.
K=[
    (-.20,-.197,-.840,.153, -.033,-.060,.043, 38,.795,2.5),
    ( .39,-.162,-.931,.245, -.022,-.033,.115, 38,.912,2.5),
    (1.06,-.062,-1.287,.462, -.008,0,.401, 37,1.29,3.1),
    (1.61, .031,-1.425,.681, .003,0,.678, 36.6,1.42,3.2),
    (1.96, .081,-1.354,.803, .006,0,.805, 36.8,1.34,3.1),
    (2.23, .115,-1.226,.867, .015,0,.880, 38,1.20,2.9),
    (2.78, .160,-.990,.939, .030,0,.947, 41,.945,2.55),
    (3.52, .185,-.894,.960, .043,0,.964, 42,.839,2.45),
    (4.05, .150,-.860,.968, .030,.10,.970, 41,.86,3.0),
    (4.75, .050,-.560,.965, .006,.60,.968, 38,1.0,3.4),
    (5.65, .004,.120,.965, .000,1.4,.966, 36,1.3,3.6)]
camera(K,N,sm=.18,shutter=.29)
# Base excitation of a massive hoop with a moving point of suspension.
# Drive a hinged 516 mm leaf by about five mm and let it settle against
# the jamb. The bearing acceleration projected onto the swing plane is
# the forcing, not a keyframed oscillation of the ring.
def integrate():
    sub=24
    fr=np.arange(-3*sub,(N+4)*sub+1)/sub
    dt=1/(FPS*sub)
    t=fr/FPS
    push=.0059*ss(2.705,2.867,t)*(1-ss(2.99,3.31,t))
    push+=.00054*ss(3.31,3.405,t)*(1-ss(3.405,3.575,t))
    angle=-np.arcsin(push/JAMB)-opening(t)
    x,y,z=PIVOT-HINGE
    pos=stack(x*cos(angle)-y*sin(angle),x*sin(angle)+y*cos(angle))
    accel=np.gradient(np.gradient(pos,dt,axis=0),dt,axis=0)
    tangent=stack(-sin(angle+.145),cos(angle+.145))
    force=(accel*tangent).sum(axis=1)
    # Compound pendulum: I about top = I_diameter + m*r*r.
    length=.075*1.5
    theta=np.zeros(len(t))
    vel=0.
    for j in range(1,len(t)):
        q=theta[j-1]
        dv=-(9.81*math.sin(q)+force[j-1]*math.cos(q))/length-4.7*vel
        vel+=dt*dv
        theta[j]=q+dt*vel
    for j in range(0,len(fr),sub//2):
        f=float(fr[j])
        if 61<f<N+3 or f in (-3,0,61):
            LEAF.rotation_euler.z=angle[j]
            SWING.rotation_euler.x=theta[j]
            LEAF.keyframe_insert('rotation_euler',index=2,frame=f)
            LLEAF.rotation_euler.z=float(opening(t[j]));LLEAF.keyframe_insert('rotation_euler',index=2,frame=f)
            SWL.rotation_euler.x=theta[j]*.9 if t[j]>3.5 else 0.;SWL.keyframe_insert('rotation_euler',index=0,frame=f)
            SWING.keyframe_insert('rotation_euler',index=0,frame=f)
    print('SEAM %.2fmm  RING %.3f ... %.3f deg, peak %.2fmm'%
        (1000*max(push),min(theta)*180/pi,max(theta)*180/pi,150*max(abs(sin(theta)))),flush=True)
integrate()
S.cycles.diffuse_bounces=2
S.cycles.glossy_bounces=3
S.cycles.transmission_bounces=2
S.cycles.use_animated_seed=False
def setup(f):
    then=time.perf_counter()
    t=f/FPS
    breeze=e(2.45,2.94,t)*(1-e(2.94,3.84,t))
    PEAR.rotation_euler=(.0019*sin(1.6*t),.0051*sin(1.83*t+.4)+.0067*breeze,
                         .0029*cos(1.11*t)+.0031*breeze)
    for o,p in GRASS:
        q=p.copy()
        h=np.maximum(p[:,2],0.)
        q[:,0]+=.095*h*h*np.sin(2.42*t+6.*p[:,0]+2.*h)
        q[:,1]+=.048*h*h*np.cos(2.9*t+4.*p[:,1])
        setco(o,q)
    glow=e(2.777,2.966,t)*(1-e(3.012,3.315,t))
    V_(LAMP,'lamp').default_value=glow*2.38
    LUX.data.energy=.065*glow
    STRIP.hide_render=t>3.35
    print('SETUP %d %.4fs'%(f,time.perf_counter()-then),flush=True)
print('GEOMETRY',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),flush=True)
if 'MASK' in AR:                                             # a second, cheap pass: white where one looks through the open door into the dark
    def flat(name,v):m=M(name);m.out(m.n('Emission',{0:(v,v,v),1:1.}).outputs[0]);return m.m
    bk,wh=flat('mk0',0.),flat('mk1',1.)
    for o in S.objects:
        if o.type=='MESH':
            if o.data.materials:
                for i_ in range(len(o.data.materials)):o.data.materials[i_]=wh if o is FAR_ else bk
            if o.name.startswith(('尘屑',)):o.hide_render=True
        elif o.type=='LIGHT':o.hide_render=True
    S.view_settings.view_transform='Raw';RAW=True
run(setup,expo=.85 if 'MASK' not in AR else 0.,glare=.27 if 'MASK' not in AR else 0.,bounces=4,clamp=3.)
