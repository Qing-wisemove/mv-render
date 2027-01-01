"""满城  |  c44  |  100 exposures at 24 fps, one continuous rail.
Metres. +Y runs upstream. The right-hand return faces -Y. All times below
are local to the shot. Blender -b -t 4 -P c44.py -- out 640 12 0,22,99 CPU
"""
import os
where = os.path.dirname(os.path.abspath(__file__))
def source(file):
    with open(os.path.join(where,file+'.py'), encoding='utf-8') as io:
        return io.read()
exec(source('lib'))
N = 100
OUT = os.path.abspath(OUT)
FOG = (.046,.084,.104)
FK, FLOW, FH, FST = .012, 1.32, 2.6, 2.
exec(source('ye'))
exec(source('town'))
exec(source('fang'))
exec(source('ta2'))
from math import sin,cos,pi,radians,exp,sqrt
A = np.array
rng = np.random.default_rng(4409)
ru = rng.uniform
fg = (FOG,FK,FLOW,FH,FST)
ode = lambda name:link(bpy.data.objects.new(name,None))
def at(ob,parent=None,pos=(0,0,0),yaw=0):
    ob.parent=parent
    ob.location=pos
    ob.rotation_euler[2]=yaw
    return ob

def done(b,mat,name,par=None,edge=0.,sm=False):
    if not b.n:return
    o=at(b.done(mat,sm,name),par)
    if edge:bevel(o,edge,2)
    return o

def box(mat,p,d,name,par=None,edge=0):
    b=Bag()
    b.box(p,d)
    return done(b,mat,name,par,edge)

def pl(name,a,b,s=3.,rough=.7,bump=.3,d=.004):
    return plain(name,a,b,s,rough,bump,d,fog=fg)

def nosample(mat):
    mat.cycles.emission_sampling='NONE'
    return mat

def combine(m,a,b):
    return m.n('AddShader',{0:a,1:b}).outputs[0]

def lit(m,c,g):
    return m.n('Emission',{0:c,1:g}).outputs[0]

def candle(t,seed):
    a=t+seed*2.71
    return 1+.045*sin(8.2*a)+.028*sin(14.7*a+seed)+.016*cos(23.2*a)

def bloom(t,t0,span,seed):
    u=(t-t0)/span
    return e(0,.82,u)*(1+.23*exp(-8*(u-.72)**2)-.13*exp(-42*(u-1.05)**2))*candle(t,seed)

def oil(p,power,tint=(1.,.395,.113),rad=.19,name='灯下',parent=None):
    l=light('POINT',p,None,power,tint,rad,name)
    l.visible_glossy=False
    l.parent=parent
    return l

# Night skylight. The disk is always behind the camera-side bank of cloud.
sky=world((.010,.022,.036),(.099,.153,.182),.88,-.04,.46)
light('SUN',(8,14,15),(0,0,0),1.31,(.48,.76,1.),.16,'云后').visible_glossy=False
light('AREA',(-1.,7.,9.),(-1.,11.,0.),174.,(.42,.68,.93),6.8,'长天').visible_glossy=False

# Grain is in the joinery's local coordinates. Each timber and each brick is
# a disconnected island, so even contiguous members keep a different tone.
def timber(name,axis,pale=1.,detail=1):
    m=M(name)
    sc=[1.,1.,1.]
    sc[axis]=.058
    grain=m.noise(11*detail,sc,5,dist=.48)
    cut=m.noise(76*detail,sc,3)
    v=m.add(m.add(m.mul(grain,.57),m.mul(cut,.23)),m.mul(m.n('NewGeometry').outputs['Random Per Island'],.2))
    c=m.ramp(v,(.3,(.016,.009,.006)),(.49,(.073,.032,.016)),(.68,(.195,.101,.050)))
    c=m.mix(1.,c,(pale,)*3,'MULTIPLY')
    rain=m.noise(1.85,(1,1,.42),4,'World')
    s=m.bsdf(c,m.step(rain,.34,.67,.29,.63),m.bump(m.add(grain,m.mul(cut,.74)),.5,.00155),.38)
    return nosample(m.out(hazed(m,s)))
post=timber('楠柱 • 顺纹',2)
beam=timber('横枋',0)
plank=timber('铺板',1,.85)
sash=timber('小木作 • 立',2,.65,2.3)
railwood=timber('小木作 • 横',0,.75,2.0)
bronze=pl('乌铜',(.035,.018,.009),(.18,.105,.039),33,.31)
dark=pl('阴处',(.009,.008,.007),(.032,.024,.016),4)
earth=pl('树池土',(.016,.012,.006),(.063,.049,.038),6,.88,.7,.025)
moss=pl('苔衣',(.018,.034,.011),(.115,.148,.053),12,.81,.4,.007)
def stonework(tile=False):
    m=M('雨瓦' if tile else '水门青石')
    z=m.xyz('World')[2]
    t=m.noise(3.7 if tile else 2.25,(1,1,1.6),5,'World')
    b=m.noise(28 if tile else 17,(1,1,1.3),4,'World')
    v=m.add(m.mul(m.n('NewGeometry').outputs['Random Per Island'],.33),m.add(m.mul(t,.44),m.mul(b,.23)))
    if tile:
        c=m.ramp(v,(.15,(.021,.024,.025)),(.54,(.060,.065,.064)),(.82,(.13,.131,.124)))
        wet=m.step(m.add(t,m.mul(b,.34)),.54,.80)
    else:
        c=m.ramp(v,(.20,(.066,.069,.062)),(.53,(.175,.17,.147)),(.79,(.30,.292,.268)))
        y=m.add(z,m.mul(m.sub(t,.5),.45))
        stain=m.step(y,.21,.46,1.,0.)
        alg=m.mul(m.step(m.add(t,m.mul(b,.5)),.77,.99),m.step(y,.38,1.,1.,.05))
        c=m.mix(alg,c,(.058,.076,.030))
        c=m.mix(stain,c,(.32,.40,.37),'MULTIPLY')
        wet=m.mt('MAXIMUM',stain,m.step(m.add(t,m.mul(b,.32)),.53,.76))
    r=m.sub(.60,m.mul(wet,.385))
    nor=m.bump(m.add(b,m.mul(t,.42)),.38,.0021 if tile else .009)
    return nosample(m.out(hazed(m,m.bsdf(c,r,nor,.42))))
st=stonework()
tile=stonework(True)
m=M('灰墙 • 檐泪和返碱')
z=m.xyz('World')[2]
wash=m.noise(1.35,(1,1,.22),6,'World')
drip=m.noise(7.,(1,1,.087),5,'World',dist=.32)
t=m.noise(21.,d=5,kind='World')
c=m.ramp(m.add(m.mul(wash,.66),m.mul(t,.34)),(.3,(.19,.17,.128)),(.53,(.49,.45,.374)),(.7,(.64,.608,.525)))
c=m.mix(m.step(m.add(m.mul(wash,.55),m.mul(drip,.45)),.54,.71,.04,.71),c,(.119,.107,.078))
c=m.mix(m.step(m.add(z,m.add(m.mul(wash,.87),m.mul(drip,.62))),1.71,2.76,.92,0.),c,(.079,.087,.069))
lime=nosample(m.out(hazed(m,m.bsdf(c,.83,m.bump(m.add(t,wash),.48,.006),.12))))
bark=pl('柳皮',(.022,.016,.011),(.095,.081,.054),7,.89,.82,.028)
leaf=leafy('柳叶',(.031,.063,.029),(.136,.205,.086),2.2,.44)
BARK,WIL,LIT,WOOD,OLDW,WALL,TILE,STONE,DARKW=bark,leaf,dark,beam,post,lime,tile,st,dark
BRICK,EARTH,STRAW,SOIL,PEARM,VEG=st,lime,lime,earth,leaf,leaf
CLOTHS=[dark]*5
TREEM=[leaf]*3


# Broken reflections. Two longer crossing wave trains physically displace
# the surface. Shorter, travelling capillaries are filtered in the shader.
m=M('巷水 • 两股逆纹')
v=m.n('CameraData').outputs['View Distance']
a=m.noise(1.02,(.89,2.2,.7),3,dist=.35)
waves=[m.last]
b=m.noise(4.28,(.74,2.94,.8),3,dist=.52)
waves.append(m.last)
c=m.noise(15,(1.,2.3,.9),2)
waves.append(m.last)
h=m.add(a,m.add(m.mul(b,.277),m.mul(c,.059)))
strength=m.step(v,1.,21.,.601,.259)
normal=m.n('Bump',{'Height':h,'Strength':strength,'Distance':.092}).outputs[0]
f=m.n('Fresnel',{'IOR':1.334,'Normal':normal}).outputs[0]
mirror=m.n('BsdfGlossy',{'Color':(.86,.96,.98),'Roughness':.034,'Normal':normal}).outputs[0]
deep=m.n('BsdfDiffuse',{'Color':(.012,.043,.047)}).outputs[0]
s=m.mixsh(m.mt('MINIMUM',1.,m.add(.184,m.mul(f,1.19))),deep,mirror)
LK=nosample(m.out(hazed(m,s,FK*.63)))
grid_x=np.linspace(-4.8,4.2,199)
grid_y=np.r_[np.linspace(-1.,14.,395,endpoint=False),np.linspace(14.,48.,78)]
X,Y=np.meshgrid(grid_x,grid_y,indexing='ij')
XY=A([X.ravel(),Y.ravel()],dtype='f')
# Local falling drops left on the trees and eaves, no more rain.
drops=[(-1.36,1.18,-.37),(-.86,1.91,-.1),(-2.31,4.64,.46),(.17,6.28,.97),
       (1.49,7.2,1.44),(-1.2,8.2,1.88),(-.44,11.8,2.1),(1.02,10.62,2.52)]
rings=[]
for x,y,t0 in drops:
    dr=np.hypot(XY[0]-x,XY[1]-y)
    idx=np.where(dr<.74)[0]
    rings.append((idx,dr[idx],t0))
def level(x,y,t):
    return (.0065*np.sin(7.4*y+2.9*x-2.86*t+.58*np.sin(x*3.9+y*1.2))
            +.0032*np.sin(15.71*y-4.3*x-4.1*t)+.002*np.cos(9.61*x+11.*y+2.76*t))
WPOS=np.stack([*XY,np.zeros_like(XY[0])],1)
def swell(t):
    H=level(*XY,t)
    for idx,r,t0 in rings:
        d=t-t0
        if 0.<d<1.38:
            u=r-.53*d
            H[idx]+=.0024*(1-e(.04,1.38,d))*np.cos(u*113)*np.exp(-((u+.035)*14)**2)
    WPOS[:,2]=H
    return WPOS
river=gridmesh(swell(0).reshape(X.shape+(3,)),LK,name='水巷')
for p,q in ((-25,-4.8),(4.2,25)):
    mesh([(p,-1,0),(q,-1,0),(q,48,0),(p,48,0)],[(0,1,2,3)],LK)
def flow44(t):
    swell(t)
    close_rings(t)
    setco(river,WPOS)
    for w,speed in zip(waves,[(.018,-.148,.104),(-.04,-.202,.127),(.06,-.21,.121)]):
        w.inputs['Location'].default_value=tuple(t*v for v in speed)

# Keep the actual c12 layered vermilion petals, UV falloff and flame, without
# building its boat or its crowd of lamps.
lotus_src=source('c12')
exec(lotus_src[lotus_src.index('rl=np.random.default_rng(17);lm='):lotus_src.index('while len(LAMPS)<250')])
nosample(LOT)
nosample(lc)
# The little rush floats sit in the water, not above its wave crests.
B=Bag()
B.lathe([(0,-.026),(.059,-.014),(.072,.007),(.071,.019),(.036,.022),(0,.021)],(0,0,0),22)
raft=done(B,pl('灯托',(.083,.021,.009),(.233,.103,.029),41),'苇托',sm=True)
raft.hide_render=True
buds=[]
for i,(x,y,k) in enumerate([(.724,3.91,1.144),(-1.86,5.34,.98),(.758,7.06,1.16),
                             (1.57,8.14,.94),(-.46,10.635,1.145),(-2.024,13.72,1.02),(-.331,18.066,1.094)]):
    ob=at(ode('红莲'),None,(x,y,0))
    ob.scale=(k,)*3
    fl=[at(put(me,(0,0,0)),ob) for me in (LM[i%4],cm.data,raft.data)]
    l=oil((0,0,.115),1.4,(1.,.24,.074),.064,'莲芯',ob)
    buds.append((x,y,ob,fl,l,ru(0,pi*2)))
slow,eddy=ru(.012,.022,2)
def drift(t):
    for i,(x,y,ob,fl,l,ph) in enumerate(buds):
        x+=.058*sin(t*1.57+ph)-(.032+slow*cos(ph))*t
        y-=t*(.088+eddy*cos(ph))
        ob.location=(x,y,float(level(x,y,t))-.003)
        ob.rotation_euler=(.039*sin(3.17*t+ph),.044*cos(2.4*t+ph),ph+.09*t)
        c=candle(t,i)*(.96+.22*sin(ph))
        fl[0].color=(c,c,c,1)
        fl[1].color=(c,c,c,1)
        l.data.energy=1.54*c


# Split-bamboo ribs over dyed silk, hemp hanger, wood rings and a silk knot.
# Each lamp hangs from its own pivot. The pole may move without tilting the flame.
def deng(loc,red=False):
    root=at(ode('悬丝'),None,loc)
    m=M('绛纱' if red else '素绢')
    x,y,z=m.xyz()
    fibre=m.noise(71.,(1,1,.35),3)
    rim=m.mt('ABSOLUTE',m.add(z,.51))
    v=m.add(m.mul(rim,3.8),m.mul(m.sub(fibre,.5),.25))
    c=m.ramp(v,(0.,(1.,.228,.028) if red else (1.,.57,.19)),
             (.36,(.88,.053,.008) if red else (1.,.326,.066)),
             (.92,(.205,.008,.004) if red else (.43,.091,.012)))
    silk=nosample(m.out(hazed(m,lit(m,c,m.val('火',3.5)))))
    B,C,D=Bag(),Bag(),Bag()
    profile=prof([(.095,-.736),(.176,-.683),(.220,-.569),(.217,-.446),(.173,-.332),(.095,-.293)],4)
    if not red:profile[:,0]*=.84
    B.lathe(profile,(0,0,0),48)
    for j in range(16):
        a=pi*j/8
        C.tube([((r+.002)*cos(a),(r+.002)*sin(a),z) for r,z in profile[::2]],.0032,4)
    for z in (-.735,-.292):
        C.lathe([(0,-.017),(.092,-.017),(.109,-.012),(.107,.009),(.096,.017),(0,.017)],(0,0,z),32)
        D.lathe([(.107,-.003),(.110,.003)],(0,0,z),32)
    for x in (-.082,.082):C.tube([(x,0,-.29),(0,0,-.096),(0,0,.008)],.005,6)
    D.lathe([(0,0),(.023,-.02),(.012,-.048),(.022,-.061),(.013,-.078),(.031,-.223),(0,-.219)],(0,0,-.746),14)
    done(B,silk,'纱灯',root,sm=True)
    done(C,railwood,'篾骨',root,sm=True)
    done(D,pl('丝穗',(.184,.017,.006),(.508,.059,.017),15),'坠穗',root,sm=True)
    L=oil((0,0,-.52),26,(1.,.188,.036) if red else (1.,.385,.104),.21,'灯晕',root)
    return root,silk,L
first,pale,baseLamp=deng((-2.16,7.60,2.28))
first.scale=(.76,)*3
B=Bag()
B.tube([(-2.81,7.6,-.3),(-2.793,7.6,2.37)],[.087,.054],11,True)
B.tube([(-2.99,7.6,2.155),(-2.10,7.6,2.29)],[.036,.027],9,True)
B.tube([(-2.8,7.6,1.89),(-2.43,7.6,2.241)],.026,8)
done(B,post,'埠头 • 灯架')
for q in (1.91,2.18,.66,.75,.8):
    B=Bag()
    B.lathe([(.078 if q<1 else .060,-.016),(.081 if q<1 else .063,0),(.077 if q<1 else .060,.015)],(-2.798,7.60,q),12)
    done(B,bronze,'箍')
def dawn(t):
    k=candle(t,4.4)
    V_(pale,'火').default_value=2.91*k
    baseLamp.visible_glossy=True
    baseLamp.data.energy=29*k
    first.rotation_euler=(.036*sin(2.8*t),.061*sin(2.52*t+.7),.22*sin(1.25*t))


animations=[]
def block(x,y,w,d,fl,roof,facade,style,turn,fh,seed,bal=False):
    k,_=wing(w,d,fl,roof,facade,style,'lat',fh,.61,bal,seed=seed,bs=.18)
    place(k.done(),(x,y,.60),turn)
block(-8.6,19.8,3.67,2.27,2,'xuan','frame','lat',1.18,2.62,50,True)
block(-9.1,26.1,2.54,2.14,1,'xie','lime','plain',.76,2.51,51)
block(-7.1,32.,3.01,2.5,2,'xie','frame','lat',.31,2.69,52)
block(-2.,39.2,4.6,2.75,1,'xuan','lime','board',-.42,2.85,53)
block(4.07,35.85,3.1,2.7,2,'xuan','board','prop',-.16,2.52,54)
block(5.51,27.85,2.84,2.61,1,'xie','frame','lat',-.85,2.69,55)
block(6.48,21.40,2.2,2.08,2,'ying','lime','plain',-1.38,2.72,56)
block(-10.51,37.85,3.6,2.32,2,'xuan','board','board',.21,3.15,57)
box(earth,(0,61.,-.3),(120,52,1.82),'后街')
box(st,(-13.35,26.,-.6),(16.3,23.,2.55),'过桥左岸')
box(st,(11.,27.,-.6),(17.4,18.,2.55),'过桥右岸')
bridge_(-1.02,26.,-.15,span=7.10,rise=1.69,wd=2.27,z0=.64)
# Use ta2's brick core, timber railings and seven tapering roofs as built.
tower=pagoda((-4.,93.,.72),.88,turn=-.21)


# A sheet of hand-made paper is slightly slack between the muntins. The
# moving pool is parameterised in metres in the room, continuous across posts.
def hemp(name,live=False,close=False,tint=(1.,.365,.087)):
    m=M(name)
    x,y,z=m.xyz()
    f=m.noise(36,(1,1,.14),5,dist=1.22)
    g=m.noise(33,(.16,1,1),5,dist=.91,loc=(3,0,1))
    haze=m.noise(5.7,d=5)
    flecks=m.mt('MAXIMUM',m.step(f,.55,.74),m.step(g,.56,.75))
    damp=m.noise(1.92,(1.,1.,.78),4,loc=(.2,2,1.4))
    col=m.mix(m.mul(flecks,.53),(.62,.547,.435),(.88,.801,.681))
    if close:
        pulp=m.noise(144.,(1.,1.,.47),4,dist=.29)
        see=m.add(m.mul(flecks,.36),m.add(m.mul(pulp,.42),m.mul(haze,.22)))
        tone=m.ramp(see,(.198,(.435,.319,.249)),(.42,(.871,.758,.61)),(.72,(1.,.96,.857)))
        col=m.mix(.58,col,tone,'MULTIPLY')
    col=m.mix(m.mul(m.step(damp,.39,.71),.47),col,(.427,.323,.226))
    nor=m.bump(m.add(m.mul(flecks,.31),m.add(f,m.mul(haze,.86))),.38,.00054)
    s=m.mixsh(.45 if close else .12,m.n('BsdfDiffuse',{'Color':col,'Normal':nor}).outputs[0],
              m.n('BsdfTranslucent',{'Color':col,'Normal':nor}).outputs[0])
    if live:
        dx=m.sub(x,m.val('横',0.))
        dz=m.sub(z,m.val('高',0.))
        q=m.add(m.mul(dx,dx),m.mul(1.32,m.mul(dz,dz)))
        w=m.mt('DIVIDE',1.,m.add(1.,m.mul(q,m.val('距',3.8))))
        strength=m.mul(m.val('火',.0),m.add(m.val('底',.06),w))
        c=m.mix(1.,m.mix(m.step(w,.08,.86),(.82,.195,.056),tint),col,'MULTIPLY')
        c=m.mix(.6,c,m.mix(1.,c,m.add(.52,m.mul(haze,.87)),'MULTIPLY'))
        s=combine(m,s,lit(m,c,strength))
    return nosample(m.out(hazed(m,s)))
paper=hemp('冷窗')
slide=hemp('提灯过两间',True,tint=(1.,.472,.144))
behind=hemp('窗后灯',True,tint=(1.,.388,.079))
glint=hemp('柳后 • 一字暖窗',True,tint=(1.,.404,.12))
last=hemp('对岸 • 麻纸',False,True)
def setfire(mat,power,x,z,spread=3.8,floor=.06):
    for key,value in zip(('火','横','高','距','底'),(power,x,z,spread,floor)):
        V_(mat,key).default_value=value

def lattice44(parent,lo,hi,z0,z1,mat,mode='ordinary',y=0,n=12):
    # Small, bevelled woodwork. Only the arrival window has the exact paired
    # crossbars, clearances and nine-centimetre centres of c02.
    close=mode=='near'
    w=hi-lo
    h=z1-z0
    vert,horiz=Bag(),Bag()
    xs=np.linspace(lo,hi,n+1)
    if close:
        xs=np.linspace(lo,hi,23)
        zs=[z0+v-.86 for v in (.93,1.03,1.301,1.425,1.70,1.80,1.95)]
    elif mode=='long':zs=[z0+h*v for v in (.1,.19,.50,.81,.9)]
    elif mode=='casement':zs=[z0+h*v for v in (.07,.15,.38,.62,.85,.93)]
    else:zs=[z0+h*v for v in (.13,.38,.62,.87)]
    for i,x in enumerate(xs):
        side=i in (0,len(xs)-1)
        mid=i==(len(xs)-1)//2 and mode in ('near','long')
        thick=(.062 if close else .053) if (side or mid) else .0145 if close else .021
        depth=.054 if thick>.04 else .03
        vert.box((x+(0 if side or mid else ru(-.0007,.0007)),y-.005-depth/2,(z0+z1)/2),
                 (thick,depth,h+(.05 if side else 0)),0.,ru(-.0008,.0008))
    for z in zs:
        horiz.box(((lo+hi)/2,y-.0185,z),(w,.026,.0135 if close else .018),0.,ru(-.0006,.0006))
    for z in (z0-.027,z1+.027):
        horiz.box(((lo+hi)/2,y-.03,z),(w+.064,.064,.064))
    done(vert,sash,'直棂',parent,.0021 if close else .0018)
    done(horiz,railwood,'横枨',parent,.0021 if close else .0018)
    if close:
        zz=A([z0]+zs+[z1])
        X_,Z_=np.meshgrid(np.linspace(lo,hi,287),np.linspace(z0,z1,156),indexing='ij')
        cell=np.abs(np.sin(np.pi*(X_-lo)/.090))**.6
        k=np.clip(np.searchsorted(zz,Z_)-1,0,len(zz)-2)
        cz=np.maximum(0,np.sin(np.pi*np.clip((Z_-zz[k])/(zz[k+1]-zz[k]),0,1)))**.6
        amp=rng.normal(.0007,.00115,(23,9))[np.clip(((X_-lo)/.090).astype(int),0,22),k]
        Y_=y-.0033+cell*cz*(amp+.00057*fb(X_*9+Z_*13,4,4))
        at(gridmesh(np.stack([X_,Y_,Z_],-1),mat,name='贴棂的纸'),parent)
    else:
        at(mesh([(lo,y-.003,z0),(hi,y-.003,z0),(hi,y-.003,z1),(lo,y-.003,z1)],[(0,1,2,3)],mat,name='帘纸'),parent)

# A wall with actual apertures. Frames and sills project by separate amounts.
def facade(parent,x0,x1,z0,z1,holes,material= None,y=.0):
    P,H,V=Bag(),Bag(),Bag()
    def panel(a,b,c,d):
        if b-a>.004 and d-c>.004:P.box(((a+b)*.5,y+.073,(c+d)*.5),(b-a,.144,d-c))
    atx=x0
    for a,b,c,d in sorted(holes):
        panel(atx,a,z0,z1)
        panel(a,b,z0,c)
        panel(a,b,d,z1)
        for x in (a-.048,b+.048):
            V.box((x,y-.011,(c+d)/2),(.095,.168,d-c+.16))
        for z in (c-.06,d+.068):
            H.box(((a+b)/2,y-.039,z),(b-a+.24,.215,.103))
        if c-z0>.4:
            H.box(((a+b)/2,y-.10,c-.088),(b-a+.36,.288,.049))
            H.box(((a+b)/2,y-.128,c-.047),(b-a+.29,.215,.027))
        atx=b
    panel(atx,x1,z0,z1)
    done(P,material or lime,'抹灰',parent,.006)
    done(H,beam,'窗槛',parent,.005)
    done(V,post,'抱框',parent,.005)

def boards(par,lo,hi,z0,z1,y,material=post,width=.182):
    B=Bag()
    xs=np.linspace(lo,hi,max(3,int((hi-lo)/width)+1))
    for a,b in zip(xs,xs[1:]):
        B.box(((a+b)/2,y+ru(-.005,.005),(z0+z1)/2),(b-a-.003,.044,z1-z0),0,ru(-.001,.001))
    done(B,material,'板壁',par,.0025)


# The projecting upper floor on the right. Two separate rooms, a sliver
# of gallery at the return, the lower level pulled back from the water.
home=at(ode('临水两间'),None,(0,14,0))
facade(home,2.23,8.68,3.24,6.02,[(2.58,4.56,4.08,5.24),(5.075,7.53,4.035,5.46)])
lattice44(home,2.58,4.56,4.08,5.24,last,'near')
lattice44(home,5.075,6.025,4.035,5.46,behind,'casement',n=7)
hinge=at(ode('右梃 • 榫轴'),home,(7.53,-.021,4.035))
moving=hemp('推扇透纸',True,tint=(1.,.325,.095))
lattice44(hinge,-1.473,-.008,0.,1.425,moving,'casement',n=10)
B=Bag()
for x in np.linspace(-1.473,-.008,11):
    B.box((x,.008,.7125),(.022,.019,1.425))
for z in (.11,.218,.553,.888,1.219,1.336):
    B.box((-.741,.009,z),(1.46,.021,.021))
done(B,railwood,'内侧压纸条',hinge,.0017)
B=Bag()
for z in (.12,1.29):
    B.tube([(0,-.055,z-.069),(0,-.055,z+.069)],.017,10,True)
    B.box((-.087,-.059,z),(.164,.009,.045))
done(B,bronze,'叶合',hinge,.0015)
B=Bag()
B.box((5.44,5.41,3.38),(6.48,.16,5.40))
for x in (2.295,4.825,8.61):B.box((x,2.72,4.67),(.12,5.45,2.81))
B.box((8.61,2.72,2.04),(.14,5.45,2.67))
B.box((2.30,2.84,2.04),(.14,5.25,2.68))
done(B,lime,'隔墙',home)
B=Bag()
for z in (.77,3.275,5.928):
    for j in range(24):B.box((5.456,.115+.225*j,z+ru(-.001,.001)),(6.47,.224,.082))
done(B,beam,'承板',home,.002)
B=Bag()
for x in (2.23,4.826,7.818,8.68):
    B.tube([(x,-.07,.75),(x,-.053,5.94)],[.106,.096],14)
    for h in (3.02,5.64):
        B.box((x,-.178,h),(.19,.70,.18))
        B.box((x,-.084,h-.154),(.155,.43,.133))
        B.box((x,-.3,h+.118),(.46,.214,.095))
for y in (1.39,3.72,5.38):B.tube([(2.215,y,.74),(2.205,y,5.97)],.088,12)
done(B,post,'柱及托木',home,.003)
B=Bag()
for z,h in ((.93,.16),(3.207,.221),(3.4,.08),(3.89,.086),(5.765,.204),(5.92,.082)):
    B.box((5.42,-.085,z),(6.72,.162,h))
    B.box((2.18,2.65,z),(.15,5.67,h))
done(B,beam,'栏额',home,.005)
for a,b in ((2.33,4.722),(4.922,7.707),(7.92,8.6)):
    boards(home,a,b,3.42,3.918,-.022)
    boards(home,a,b,5.563,5.71,-.024)
for y in (1.91,3.05):
    smallwin_o,smallwin_p,smallwin_t,smallwin_s=Bag(),Bag(),Bag(),Bag()
    smallwin(smallwin_o,smallwin_p,smallwin_t,smallwin_s,(2.224,y,4.61),'x-',.66,.99,rng)
    for b,ma in ((smallwin_o,beam),(smallwin_p,dark),(smallwin_s,st),(smallwin_t,tile)):
        done(b,ma,'侧牖',home)
facade(home,2.24,8.64,.74,3.28,[(2.86,4.03,1.81,2.644),(5.28,6.84,.81,2.91)],y=.185)
lattice44(home,2.86,4.03,1.81,2.644,paper,y=.18,n=9)
boards(home,5.28,6.84,.80,2.94,.18)
B=Bag()
for h in (.93,1.4,2.77):B.box((6.06,.128,h),(1.56,.074,.095))
done(B,beam,'后门横档',home,.004)
# The source travels towards the window just before it moves. One side of
# the inner partition catches it. The door-side screen is farther back.
B=Bag()
for x in np.arange(5.6,8.54,.23):B.box((x,2.452,4.59),(.218,.047,2.62))
done(B,post,'室内板壁',home,.003)
B=Bag()
for z in (3.6,4.94,5.54):B.box((7.06,2.415,z),(3.02,.062,.076))
done(B,beam,'里间横木',home,.005)
box(lime,(8.18,1.301,4.59),(.081,2.23,2.68),'承光的墙',home)
interior=oil((7.375,.61,4.825),0.,(1.,.387,.091),.34,'室内灯',home)
# A luminous inner paper blind, visible in the reflection through the opening.
warmblind=hemp('里间 • 灯纱',True,tint=(1.,.50,.134))
lattice44(home,6.32,8.175,3.61,5.71,warmblind,'long',1.57,9)
spill=light('AREA',(6.98,14.18,4.89),(2.50,6.,.02),0.,(1.,.38,.082),1.02,'出窗')
spill.data.shape='RECTANGLE'
spill.data.size_y=1.03
spill.visible_glossy=True
# A soft-edged truncated shaft of *volume* emission, brightest just behind
# the moving jamb. A finite box only encloses the few cubic metres of lit air.
def mist_window():
    m=M('漏窗 • 灯雾')
    x,y,z=m.xyz('World')
    d=m.sub(14.,y)
    h=m.sub(z,m.sub(4.751,m.mul(d,.68)))
    xrel=m.sub(x,m.sub(6.771,m.mul(d,1.297)))
    rad=m.add(.737,m.mul(d,.096))
    wx=m.step(m.mt('ABSOLUTE',m.mt('DIVIDE',xrel,rad)),.68,1.12,1.,0.)
    wz=m.step(m.mt('ABSOLUTE',m.mt('DIVIDE',h,rad)),.70,1.13,1.,0.)
    fog=m.mul(m.mul(wx,wz),m.mt('EXPONENT',m.mul(-.72,d)))
    fog=m.mul(fog,m.step(d,3.81,4.73,1.,0.))
    coat=lit(m,(1.,.365,.076),m.mul(fog,m.val('火',0.)))
    m.L.new(coat,m.n('OutputMaterial').inputs['Volume'])
    o=box(m.m,(5.45,11.65,3.512),(5.72,4.70,5.046),'雾里的斜光')
    o.visible_diffuse=o.visible_glossy=o.visible_shadow=False
    return m.m
mist=mist_window()
# The very last patch of light is a real source transmitted through the
# slightly sagging paper. Emission is not used on this window.
lastlamp=oil((3.80,.317,4.533),0,(1.,.406,.105),.105,'窗内莲灯',home)
rose=oil((3.347,.38,4.24),0,(1.,.086,.021),.24,'红纸返照',home)
rimlight=oil((4.63,-.32,4.059),0,(1.,.322,.088),.46,'槛边回光',home)
def open44(t):
    p=e(.62,3.05,t)
    u=e(.70,3.15,t)
    ang=1.409*(.61*p+.39*u)+.010*e(3.0,3.4,t)
    hinge.rotation_euler.z=ang
    fire=bloom(t,.55,1.5,1.2)
    setfire(behind,.09+.94*fire,6.026,4.74,3.,.10)
    setfire(moving,(.12+1.23*fire)*(1.-.91*p),-.61,.76,2.5,.13)
    setfire(warmblind,3.25*fire,7.73,4.67,1.93,.16)
    interior.data.energy=(1.+28.*fire)*candle(t,1.)
    spill.data.energy=163.*fire*p
    V_(mist,'火').default_value=.141*fire*p
    go=bloom(t,2.97,.77,.23)
    lastlamp.data.energy=22.*go
    rose.data.energy=7.25*go
    rimlight.data.energy=2.1*go
    lastlamp.location.x=3.884-.111*e(3.,4.29,t)+.009*sin(t*6)
    lastlamp.location.z=4.582+.026*sin(t*3.1)
animations.append(open44)


# Laid grey clay. Each run has a shallow trough, a stepped overlap, and
# a separate curved cover over the joint. Short ends follow the raised eave.
def roof(par,x,y,w,d,z,h,over=.76,skirt=False):
    T,H,P,Ri=Bag(),Bag(),Bag(),Bag()
    D=d+over
    W=w+.54
    nx=int(2*W/.209)
    pitch=2*W/nx
    rows=max(3,round(D/.266))
    def rise(u,v):
        return z+h*(.61*v+.39*v*v)+(.245 if not skirt else .075)*(abs(u)/W)**5.8*(1-v)**2
    for sign in ((-1,) if skirt else (-1,1)):
        def loc(u,v,dh=0):
            return (x+u,y+sign*D*(1-v),rise(u,v)+dh)
        def curve(u,dz):
            return A([loc(u,v,dz) for v in np.linspace(0,1,9)])
        us=np.linspace(-W,W,39)
        P.grid(A([curve(u,-.04) for u in us]))
        H.grid(A([[loc(u,0,-.15),loc(u,0,-.02)] for u in us]))
        H.grid(A([[loc(u,0,-.15),loc(u,.115,-.235)] for u in us]))
        for u in np.linspace(-W+.07,W-.07,int(2*W/.273)):
            H.tube(curve(u,-.13),.063 if not skirt else .046,7,True)
        for side in (-1,1):
            H.grid(A([curve(side*W,a) for a in (-.23,-.025)]))
            T.tube(curve(side*W,.04),.066,8,True)
            if not skirt:
                u=side*(w-.038)
                G=A([[loc(u,v,-.065),(x+u,y+sign*D*(1-v),z-.11)] for v in np.linspace(over/D,1.,14)])
                P.grid(G)
        for i in range(nx):
            u0=-W+(i+.5)*pitch+ru(-.005,.005)
            for j in range(rows):
                a=j/rows+ru(-.007,.007)
                end=min((j+1.126)/rows,1.011)
                jitter=ru(-.007,.007)
                for mid,half,zs in ((u0,pitch*.524,(.026,.003,-.008,.004,.026)),
                                    (u0+pitch/2,pitch*.262,(.009,.051,.065,.048,.013))):
                    dz=ru(-.004,.004)
                    tilev=[loc(mid+half*(k/2-1)+jitter*f,a+(end-a)*f,ht+dz-.015*f) for f in (0,1) for k,ht in enumerate(zs)]
                    tilev.extend([(u,v,zz-.024) for u,v,zz in tilev[:5]])
                    T.add(tilev,[(k,k+1,k+6,k+5) for k in range(4)]+[(k,k+10,k+11,k+1) for k in range(4)])
        for u in np.linspace(-w,w,max(3,int(w/.61))):
            for t0,dz,wd in ((.105,-.196,.084),(.201,-.194,.098)):
                Ri.box(loc(u,t0,dz),(.139,wd,.104))
    if not skirt:
        Ri.box((x,y,z+h+.074),(2*W+.14,.191,.174))
        Ri.box((x,y,z+h+.174),(2*W+.18,.274,.057))
        for sg in (-1,1):
            Ri.tube([(x+sg*(W-.53),y,z+h+.183),(x+sg*(W-.159),y,z+h+.214),
                     (x+sg*(W+.06),y,z+h+.292),(x+sg*(W+.155),y,z+h+.44)],(.121,.1,.079,.022),8,True)
    done(P,lime,'山花与望板',par)
    done(T,tile,'仰瓦 • 合瓦',par)
    done(H,beam,'椽与连檐',par)
    done(Ri,tile,'压脊',par)
roof(home,5.455,2.70,3.27,2.70,5.915,1.86,.96)
# A lower awning along the side wall catches the long sky reflection.
side=at(ode('回廊'),None,(2.19,16.87,0),-pi/2)
roof(side,0,0,2.17,.17,2.92,.34,.68,True)


# Course by course along the landing. A set of steps is a break in the
# retaining wall. The inner cheeks continue below water level.
masonry,cap,lichen,rock=Bag(),Bag(),Bag(),Bag()
def piece(b,p,d,tilt=.008):
    start=b.n
    b.box(p,d,ru(-.007,.007),ru(-tilt,tilt))
    # Edge batter and split corners of individual stones
    b.V[-1][:]+=rng.normal(0,(.006,.009,.004),(8,3))
def bank(x0,x1,y0,y1,top=.74,across=False):
    def blockstone(b,x,y,z,w,l,h):
        p,d=(x,y,z),(w,l,h)
        if across:p,d=(y,x,z),(l,w,h)
        piece(b,p,d)
    xmid=(x0+x1)/2.
    w=x1-x0
    blockstone(rock,xmid,(y0+y1)/2,-.13,max(.18,w-.183),y1-y0-.02,1.21)
    for row in range(4):
        y=y0
        while y<y1-.01:
            l=ru(.57,1.07) if row<3 else ru(.83,1.61)
            if y+l>y1-.30:l=y1-y
            z=top-.102-(3-row)*.243
            height=.203 if row==3 else .249
            ww=w+ru(-.024,.053)+(.099 if row==3 else 0)
            blockstone(cap if row==3 else masonry,xmid,y+l/2,z,ww,l-.012,height)
            if row<=2 and ru()<.70:
                for c in range(rng.integers(3,11)):
                    q=x1 if xmid<0 and not across else x0
                    cy=y+ru(.01,l)
                    p=(q,cy,z+.128) if not across else (cy,q,z+.128)
                    lichen.lathe([(0,-.032),(.045,-.016),(.047,.006),(.031,.018),(0,.025)],p,6,(ru(.65,1.16),ru(.65,2.03)))
            y+=l
bank(-5.12,-3.042,-3.5,5.304)
bank(-5.12,-3.84,5.304,6.424)
bank(-5.12,-3.042,6.423,10.64)
bank(-5.10,-3.883,10.64,13.07)
bank(-5.10,-2.51,13.07,15.64)
bank(-5.33,-2.618,15.62,17.616)
bank(-5.30,-4.32,17.614,20.63)
bank(3.43,5.92,-2.47,8.865)
bank(3.43,5.89,8.865,10.659)
bank(4.77,8.942,10.655,11.427)
bank(4.77,9.25,11.427,12.97)
bank(1.968,9.01,12.966,13.339)
bank(2.162,9.01,13.339,14.443)
bank(1.968,9.01,14.443,19.55)
bank(1.14,2.5,20.37,25.03)
bank(2.41,6.401,19.54,23.1)
bank(8.95,16.,-2.,21.5)
# One flight descends along the left quay. A broader one below the lit
# window faces upstream. Absorbed edges and tide stain continue underwater.
for i in range(7):
    z=.726-.155*i
    piece(cap,(-3.237,12.899-.349*i,z-.12),(1.258,.378,.235))
    piece(masonry,(-3.25,12.899-.349*i,z-.693),(1.18,.365,.997))
    piece(cap,(3.452,12.826-.331*i,z-.128),(2.62,.357,.24))
    piece(masonry,(3.452,12.826-.331*i,z-.72),(2.53,.346,1.024))
    for j in range(4):
        lichen.lathe([(0,-.021),(.05,-.014),(.065,.004),(.02,.017),(0,.02)],
                     (ru(2.233,2.372),12.89-.331*i,z),7,(ru(.66,1.57),.77))
done(masonry,st,'驳岸 • 错缝',edge=.018)
done(cap,st,'踏步和压顶',edge=.023)
done(rock,earth,'岸芯')
done(lichen,moss,'潮线以上',sm=True)
# Unequal paving and a bollard protected by worn rope.
B=Bag()
for x,y in ((-2.75,13.429),(-2.684,14.927),(2.147,13.188),(3.494,9.014)):
    B.lathe([(.111,.719),(.114,.82),(.081,.855),(.078,.968),(.113,.985),(.10,1.058),(0,1.06)],(x,y,0),9)
done(B,st,'系石',edge=.007)
B=Bag()
for j in range(3):B.tube([(-2.75+.097*cos(a),13.429+.097*sin(a),.862+.028*j+.018*a/(2*pi)) for a in np.linspace(0,2*pi,28)],.015,5)
B.tube([(-2.665,13.454,.90),(-2.488,13.49,.77),(-2.451,13.474,.70),(-2.467,13.46,.198)],.017,6)
done(B,pl('旧缆',(.03,.022,.015),(.14,.115,.071),32),'搭在埠头的缆',sm=True)
sedges=[tuft(leaf,27,.044,.211,.07,i+100,.008,.85,5) for i in range(3)]
for i in range(84):
    pos=[(-3.016,ru(6.2,10.53),.73),(ru(-3.23,-2.58),13.109,.735),
         (ru(2.04,2.341),13.044,.727),(2.024,ru(14.,19.52),.702),
         (ru(3.57,4.8),8.93,.734),(-2.54,ru(13.9,15.),.735)][i%6]
    put(sedges[i%3],pos,ru(0,6),ru(.49,1.28))
block(7.10,4.11,4.09,2.09,1,'xuan','lime','plain',-pi/2,2.89,19)
block(11.196,10.667,2.65,2.713,2,'ying','frame','board',-pi/2,2.93,21)
box(earth,(11.,6.19,-.45),(11.34,13.5,2.31),'铺后')
box(earth,(-9.033,8.377,-.45),(8.45,19.796,2.34),'西街')


# Left bank. The near end is a plastered shop, the upper rooms timbered.
# The procession of light takes place behind two unequal sections of screen.
left=at(ode('西岸 • 长楼'),None,(-4.665,9.65,0),pi/2)
facade(left,-5.39,4.65,.77,3.51,[(-3.84,-2.19,1.81,2.82),(-1.74,.30,1.59,2.95),
                                (.86,2.22,1.64,2.91),(2.78,4.26,1.79,2.8)])
lattice44(left,-3.84,-2.19,1.81,2.82,paper,'long',n=12)
lattice44(left,-1.74,.30,1.59,2.95,slide,'long',n=13)
lattice44(left,2.78,4.26,1.79,2.80,slide,n=9)
lattice44(left,.86,2.22,1.64,2.91,slide,'long',n=9)
facade(left,-5.39,4.65,3.48,6.24,[(-4.61,-2.85,4.27,5.55),(-2.39,-.305,4.14,5.69),
                              (.042,2.28,4.14,5.69),(2.72,4.26,4.04,5.73)],post)
lattice44(left,-4.61,-2.85,4.27,5.55,paper,n=11)
for a,b in ((-2.39,-.305),(.042,2.28)):
    lattice44(left,a,b,4.14,5.69,paper,'long',n=14)
boards(left,-5.36,4.61,3.62,4.074,-.023)
boards(left,-5.36,4.61,5.764,6.13,-.023)
# The far bay opens on to a railing at waist height.
B=Bag()
for x in np.linspace(2.75,4.24,9):
    B.box((x,-.117,4.186),(.039,.048,.362))
for z in (4.08,4.36):B.box((3.51,-.118,z),(1.648,.085,.066))
done(B,beam,'倚栏',left,.004)
B=Bag()
for x in (-5.392,-2.59,-.12,2.52,4.65):
    B.tube([(x,-.038,.76),(x,-.057,6.26)],[.106,.09],12)
    for z in (3.257,5.873):
        B.box((x,-.232,z),(.158,.62,.173))
        B.box((x,-.358,z+.107),(.402,.21,.091))
        B.tube([(x,-.087,z-.397),(x,-.467,z-.026)],.062,8)
done(B,post,'出跳',left,.004)
B=Bag()
for z,h in ((1.066,.11),(3.369,.208),(3.59,.073),(3.98,.088),(5.873,.119),(6.048,.21)):
    B.box((-.318,-.070,z),(10.36,.17,h))
for z in (.795,3.46,6.19):
    B.box((-.31,2.525,z),(10.13,5.26,.1))
done(B,beam,'穿枋与楼板',left,.004)
B=Bag()
for x in (-5.322,4.60,2.542):
    B.box((x,2.61,3.486),(.139,5.21,5.59))
B.box((-.357,5.18,3.48),(10.1,.2,5.6))
done(B,lime,'西山',left)
roof(left,-.37,2.576,5.055,2.61,6.163,1.91,.899)
roof(left,-.33,.016,5.016,.07,3.124,.388,.77,True)
carry=oil((0,-.24,4.76),0,(1.,.378,.098),.58,'移灯返光',left)

# A pole sliding over a fork wedged into the eaves; the loop hangs on the
# outside of the last bamboo node. The hanger lags the forward stroke.
B=Bag()
for dx in (-.088,.088):
    B.tube([(3.55,-.437,5.82),(3.55,-.437,5.436),(3.55+dx,-.437,5.366),
            (3.55+dx,-.437,5.269),(3.55,-.437,5.234)],.015,7)
done(B,bronze,'竹竿托环',left,sm=True)
pole=at(ode('挑竿'),left)
B,C=Bag(),Bag()
B.tube([(0,2.54,-.12),(0,.895,-.023),(0,.232,.004),(0,-.062,0)],[.037,.028,.022,.019],9,True)
for y in np.arange(.045,2.54,.313):C.tube([(0,y,-.037*y),(0,y+.022,-.037*y)],.025+.005*y,8)
done(B,beam,'竹竿',pole,sm=True)
done(C,bronze,'竹节',pole)
redlamp,redsilk,redpool=deng((0,0,0),True)
redlamp.parent=pole
redlamp.scale=(1.09,)*3
def west(t):
    k=bloom(t,1.202,.467,3.4)
    s=e(1.27,2.53,t)
    x=.37+3.265*s
    z=2.079+.047*sin(9.2*t)+.12*s
    # Dip, then return on the other side of the division between rooms.
    k*=1.-.47*exp(-((x-2.52)/.32)**2)
    setfire(slide,3.57*k,x,z,4.12,.026)
    carry.location=(x,-.24,z)
    carry.data.energy=11.8*k
    carry.visible_glossy=True
    p=e5(1.895,2.942,t)
    d=max(t-2.50,0.)
    pole.location=(3.55,1.06-p*3.044,5.261+.041*p+.049*sin(pi*p))
    p2=max(t-2.73,0.)
    redlamp.rotation_euler=(.211*sin(p*2*pi)+.101*sin(5.1*d)*exp(-1.4*p2),
                            .096*sin(3.7*d+.35),.13*sin(t*1.81))
    k=candle(t,5.31)*(.46+.54*e(2.201,2.87,t))
    V_(redsilk,'火').default_value=3.60*k
    redpool.data.energy=38.*k
    redpool.visible_glossy=True
animations.append(west)

# A set-back gate faces down the reach. The right stile stays still. The
# other leaf moves inward about twelve centimetres. Only the slit sees light.
gate=at(ode('水门'),None,(-3.99,15.43,0),.122)
facade(gate,-1.877,1.626,.735,3.527,[(-.799,1.019,.795,2.915)])
box(lime,(-.125,1.859,3.452),(3.48,3.82,.148),'门内顶',gate)
for x in (-1.799,1.55):box(lime,(x,1.922,2.03),(.144,3.95,2.7),'门内侧墙',gate)
box(lime,(-.14,3.73,2.02),(3.48,.112,2.67),'过道',gate)
roof(gate,-.128,1.871,1.767,1.86,3.432,1.14,.65)
knob=Bag()
swing=at(ode('偏轴'),gate,(-.79,.029,0))
for dr,a,b in ((swing,0.,.899),(gate,.113,1.016)):
    boards(dr,a,b,.788,2.931,.025,post,.17)
    B=Bag()
    for z in (.88,1.551,2.766):
        B.box(((a+b)/2,-.016,z),(b-a,.066,.097))
    for x in (a+.033,b-.033):B.box((x,-.015,1.862),(.069,.057,2.14))
    done(B,beam,'户枢',dr,.003)
    B=Bag()
    knobX=a+.126 if dr==gate else b-.126
    B.tube([(knobX+.054*cos(q),-.064,1.747+.065*sin(q)) for q in np.linspace(0,2*pi,22)],.009,6)
    B.box((knobX,-.056,1.813),(.061,.038,.061))
    done(B,bronze,'门钚',dr,sm=True)
doorlamp=oil((.205,.54,1.537),0,(1.,.408,.083),.28,'门灯',gate)
doorlamp.visible_glossy=True
gap=glowm('内院纱屏',(1.,.461,.113),.0)
box(gap,(-.164,.764,1.895),(1.48,.03,2.42),'过道屏',gate)
def ajar(t):
    d=e(1.57,2.09,t)-.116*e(2.09,2.35,t)
    swing.rotation_euler.z=-.194*d
    k=bloom(t,1.52,.431,.813)
    V_(gap,'E').default_value=3.51*k
    doorlamp.data.energy=92.*k
animations.append(ajar)


# Reuse the blind openings modelled by ta2, changing only faces of the
# fifth storey, leaving the jambs, timber gallery and roof in silhouette.
ta_dark=next(o for o in tower.children if o.data.materials[0].name.startswith('ta_dark'))
tm=M('塔 • 一层灯')
q=tm.n('NewGeometry').outputs['Random Per Island']
ta_g=tm.out(hazed(tm,lit(tm,(1.,.408,.127),tm.mul(tm.val('火'),tm.add(.64,tm.mul(.46,q))))))
ta_dark.data.materials.append(ta_g)
floor5=1.05+sum(3.45*(1-.36*i/6)+.36+.70*(1-.2*i/6)+.14 for i in range(4))
for poly in ta_dark.data.polygons:
    if floor5<=poly.center.z<floor5+2.49:poly.material_index=1
def high(t):
    V_(ta_g,'火').default_value=3.45*bloom(t,2.434,.478,1.91)
animations.append(high)
# Distant country, broad swollen ridges only.
hm=hillmat('水烟外',(.022,.032,.038),(.068,.097,.11),k=.005)
for x,y,wd,ht,seed in [(-92,144,137,16,3),(69,177,163,23,5),(15,223,180,26,9)]:
    hill(x,y,wd,71,ht,seed,hm,n=72,rough=.46)


# The return at the bend, behind the tree. These screens have been alight
# all night. Light does not depend on the frame or on the camera here.
bend=at(ode('柳后 • 水阁'),None,(2.332,22.46,0),-.186)
facade(bend,-2.11,2.11,.745,3.436,[(-1.82,-.775,1.776,2.941),(-.58,.38,1.776,2.941),(.57,1.78,1.776,2.941)],post)
for a,b in ((-1.82,-.775),(-.58,.38),(.57,1.78)):
    lattice44(bend,a,b,1.776,2.941,glint,'long',n=6)
for x in (-2.052,2.052):
    box(lime,(x,1.41,2.075),(.118,2.87,2.686),'阁山',bend)
box(lime,(0,2.721,2.085),(4.21,.12,2.71),'水阁后墙',bend)
box(beam,(0,1.03,.751),(4.39,3.561,.16),'水阁挑台',bend)
B=Bag()
for x in np.linspace(-1.984,1.98,5):
    B.tube([(x,-.592,-.36),(x,-.592,.768)],.106,10)
    B.tube([(x,-.592,.81),(x,-.592,1.477)],.039,8)
    B.tube([(x,.02,-.37),(x,.02,3.352)],.063,10)
for z in (1.,1.415):B.box((0,-.592,z),(4.02,.069,.072))
done(B,post,'水桩',bend)
roof(bend,0,1.437,2.144,1.446,3.33,.99,.797)
setfire(glint,1.65,-.81,2.266,1.85,.341)
oil((-.38,-.287,2.226),14.,(1.,.292,.051),.48,'水阁映光',bend).visible_glossy=True

# Real hollows for the willows. Anchor each tress at a specific branching
# node, not in a bounding box. Thirteen leaf/stem pairs are shared.
def hollow(x,y,wx,wy):
    b=Bag()
    b.box((x,y,-.11),(wx,wy,1.521))
    done(b,earth,'根土')
    B=Bag()
    for i in (-1,1):
        piece(B,(x+i*(wx/2-.073),y,.643),(.148,wy,.21))
        piece(B,(x,y+i*(wy/2-.077),.649),(wx-.28,.148,.23))
    done(B,st,'池沿',edge=.012)
    for i in range(25):put(sedges[i%3],(x+ru(-.4,.4)*wx,y+ru(-.4,.4)*wy,.639),ru(0,6),ru(.53,1.15))
hollow(1.954,19.961,1.349,.82)
hollow(-3.734,18.79,1.249,2.30)
hollow(-3.34,5.864,1.04,1.12)
thread=pl('柳丝',(.029,.028,.012),(.098,.101,.037),16,.7)
locks=[frond(leaf,thread,2.8,701+i,17,26) for i in range(13)]
# Each stem/leaf pair has identical pivots and wind phase.
sprays=[]
def hang(p,length,lean,force=1.,breeze=False):
    j=int(rng.integers(len(locks)))
    az=ru(0,6.28)
    k=length/2.8
    w=ru(1.44,2.01) if breeze else ru(.90,1.37)
    ph=ru(0,pi*2)
    for me in locks[j]:
        obj=put(me,p,az,(w,w,k))
        obj.rotation_mode='ZYX'
        sprays.append((obj,ph,lean,force,breeze))
def willow(base,sign,H,count,reach,curtain=False):
    B=Bag()
    origin=A(base)
    t=np.linspace(0,1,16)
    trunk=origin+np.stack([sign*(.14*t+.42*np.sin(2.1*t)*t),.131*np.sin(4*t)*t,H*(.49*t)],1)
    B.tube(trunk,H*(.047-.024*t+.008*np.exp(-t*10)),12)
    for a in np.arange(0.,6.24,.782):
        B.tube([origin+[.347*cos(a),.297*sin(a),0],origin+[.162*cos(a),.147*sin(a),.16],trunk[3]],[.038,.087,.117],7)
    for j in range(count):
        v=trunk[int(rng.integers(9,16))]
        az=ru(-1.37,1.37)
        L=ru(.39,1.0)*reach
        drift=ru(-.37,.37)
        h=ru(.245,.482)*H
        P=v+np.stack([sign*L*t*np.cos(az+drift*t),L*t*np.sin(az+drift*t),h*np.sin(t*2.084)],1)
        P+=np.cumsum(rng.normal(0,.017,(len(t),3)),0)
        P[0]=v
        B.tube(P,np.linspace(H*.018,.009,16),8)
        for j2 in range(5):
            a=az+ru(-.93,.93)
            q=P[int(rng.integers(6,16))]
            reach2=ru(.3,.88)
            v2=q+np.stack([sign*reach2*t*cos(a),reach2*t*sin(a),ru(.14,.60)*np.sin(t*3.16)],1)
            v2+=np.cumsum(rng.normal(0,.01,(len(t),3)),0)
            v2[0]=q
            B.tube(v2,np.linspace(.022,.003,16),5)
            for j3 in range(5):
                p=v2[int(rng.integers(4,16))]
                length=min(ru(.22,.83)*max(.6,p[2]-.4),p[2]-.69,5.38)
                if base[1]<8 and p[0]>-1.13:length=min(length,p[2]-2.53)
                if curtain and p[0]<.62:length=min(length,p[2]-3.046)
                hang(p,max(.47,length),ru(-.121,.126),ru(.48,1.06))
    if curtain:
        # A dense, dipping branch shields the three warm openings. An eddy
        # lifts its long ends towards the bank while its base stays fixed.
        r=trunk[13]
        Q=r+np.stack([-1.15*t,-.19*t,2.32*np.sin(t*2.15)],1)
        B.tube(Q,np.linspace(.079,.008,16),8)
        for j in range(17):
            p=Q[int(rng.integers(7,16))]
            target=A([ru(.23,2.58),ru(18.8,19.78),ru(4.86,5.79)])
            tip=p+(target-p)*t[:,None]
            tip[:,2]+=ru(.1,.44)*np.sin(pi*t)
            B.tube(tip,np.linspace(.024,.003,16),6)
            for j2 in range(12):
                a=tip[int(rng.integers(7,16))]
                hang(a,a[2]-ru(.52,1.515),ru(-.082,.12),ru(.75,1.23),True)
    done(B,bark,'欹柳 • 干与梢',sm=True)
willow((1.93,19.94,.588),-1,6.7,6,1.26,True)
willow((-3.84,18.93,.591),1,7.413,7,1.48)
willow((-3.33,5.864,.594),1,5.57,5,1.004)
def sway(t):
    gust=e5(1.828,2.807,t)-.12*e(2.97,3.39,t)
    for obj,ph,lean,force,over in sprays:
        a=.036*sin(1.593*t+.82*ph)+.015*sin(3.7*t+ph)
        b=force*(.047*sin(1.6*t+ph)+.021*cos(2.5*t+.7*ph))
        if over:b+=force*(.098-.712*gust)
        else:b-=.064*gust
        obj.rotation_euler.x=a
        obj.rotation_euler.y=lean+b
animations.append(sway)


# In the blue gaps between tiled roofs. The cloud is broad, never a disk.
WN=sky.id_data.nodes
WL=sky.id_data.links
def sky_node(kind,values):
    node=WN.new('ShaderNode'+kind)
    for key,value in values.items():
        if hasattr(value,'node'):WL.new(value,node.inputs[key])
        else:node.inputs[key].default_value=value
    return node
coord=next(q for q in WN if q.type=='TEX_COORD').outputs['Generated']
mp=sky_node('Mapping',{'Vector':coord,'Scale':(3.26,2.92,10.6),'Location':(.6,3.17,.2)})
wisps=sky_node('TexNoise',{'Vector':mp.outputs[0],'Scale':1.78,'Detail':5.,'Roughness':.58,'Distortion':.43})
col=sky.inputs[0].links[0].from_socket
fac=sky_node('MapRange',{'Value':wisps.outputs[0],'From Min':.247,'From Max':.71,'To Min':.01,'To Max':.236})
shade=sky_node('MixRGB',{0:fac.outputs[0],1:col,2:(.17,.233,.257,1.)})
WL.new(shade.outputs[0],sky.inputs[0])
# Side-light reflected from the open sky and the still-wet paving.
light('AREA',(.16,17.82,8.45),(-1.5,13.1,2.),319.,(.44,.734,.92),5.63,'天井').visible_glossy=False
light('AREA',(-3.02,12.4,6.78),(4.05,14.2,3.42),165.,(.50,.69,.88),4.0,'照壁').visible_glossy=False
light('AREA',(5.94,11.67,6.77),(1.,12.6,.51),113.,(.39,.67,.91),3.4,'水门月色').visible_glossy=False
light('AREA',(-3.35,17.9,5.32),(-3.69,15.7,3.74),48.,(.54,.74,.92),2.56,'脊上').visible_glossy=False
# Behind the right corner and the arch: staggered foreshortened walls.
block(13.33,22.58,4.20,2.67,2,'xie','frame','plain',-.56,2.75,107)
block(-13.86,27.51,3.66,2.71,2,'xuan','lime','lat',.66,2.76,108)
# Additional bankside foliage around the crowns. The branches divide outwards
# rather than ending abruptly at the tops of the long hanging shoots.
def tips44(root,ends,seed):
    r=np.random.default_rng(seed)
    B,D=Bag(),Bag()
    for end in ends:
        v=A(end)-A(root)
        t=np.linspace(0.,1.,16)
        main=A(root)+v*t[:,None]
        main+=np.sin(pi*t[:,None])*A([ru(-.38,.38),ru(-.41,.41),ru(.33,.68)])
        main[1:]+=np.cumsum(r.normal(0,.038,(15,3)),0)
        B.tube(main,np.linspace(.082,.012,16),9)
        for j in range(13):
            p=main[r.integers(6,16)]
            a=ru(0,2*pi)
            L=ru(.43,1.15)
            tw=p+t[:,None]*A([L*cos(a),L*sin(a),ru(-.65,.22)])
            tw[:,2]+=ru(.13,.56)*np.sin(pi*t)
            tw[1:]+=np.cumsum(r.normal(0,.015,(15,3)),0)
            B.tube(tw,np.linspace(.023,.003,16),6)
            for j2 in range(3):
                q=tw[r.integers(7,16)]
                hang(q,ru(.55,2.94),ru(-.16,.174),ru(.52,1.26))
            # clustered, lanceolate young foliage along the terminal twigs
            for j2 in range(80):
                p=tw[r.integers(3,16)]+r.normal(0,.102,3)
                d=r.normal(0,.057,3)-[0,0,.086]
                sd=np.cross(d,[.45,.89,.0])
                D.add([p,p+.43*d+.196*sd,p+d,p+.43*d-.196*sd],[(0,1,2,3)])
    done(B,bark,'树冠',sm=True)
    done(D,leaf,'短叶')
tips44((-3.371,18.928,3.899),[(-3.58,15.04,7.361),(-4.74,17.34,8.035),(-5.52,19.14,7.013),
                                    (-2.91,18.015,6.20),(-3.66,20.3,6.71)],603)
tips44((1.494,19.848,3.67),[(1.94,19.75,6.516),(.743,19.49,5.683),(2.72,20.43,6.073)],516)
# Traces of cold mist drift across the lower part of the far bend.
def breath():
    m=M('桥下水气')
    x,y,z=m.xyz()
    l=m.noise(.152,(.72,.66,2.78),3)
    offset=m.last
    def taper(v,c,r):return m.step(m.mt('ABSOLUTE',m.sub(v,c)),r*.21,r,1.,0.)
    k=m.mul(taper(y,25.5,8.20),m.mul(taper(x,-.5,6.4),taper(z,.67,1.67)))
    k=m.mul(k,m.step(l,.367,.666,.00012,.00248))
    em=lit(m,(.429,.772,.91),k)
    m.L.new(em,m.n('OutputMaterial').inputs['Volume'])
    mist=box(m.m,(-.5,25.5,.72),(13.03,16.6,3.54),'桥下')
    mist.visible_diffuse=mist.visible_glossy=mist.visible_shadow=False
    animations.append(lambda t:setattr(offset.inputs['Location'],'default_value',(.28*t,.031*t,.106*t)))
breath()


# A pear tree in the unpaved pocket of the return. One rain-weighted spur
# reaches the left leaf of the warm window. Its last droplet is still there.
hollow(1.754,13.891,.819,1.103)
P,G,F,Bd,An,Dr=Bag(),Bag(),Bag(),Bag(),Bag(),Bag()
prng=np.random.default_rng(73)
def path44(points,r0,r1,bend=.15):
    a=A(points)
    u=np.linspace(0,len(a)-1,(len(a)-1)*4+1)
    q=np.stack([np.interp(u,np.arange(len(a)),t) for t in a.T],1)
    v=np.linspace(0,1,len(u))
    rad=r0*(1-v)+r1*v
    q[1:-1]+=prng.normal(0,bend,(len(q)-2,3))*rad[1:-1,None]
    P.tube(q,rad,9,True)
    return q
def bead(p,r):
    Dr.lathe([(.13*r,.06*r),(.42*r,-.13*r),(.74*r,-.81*r),(.75*r,-1.19*r),
              (.53*r,-1.56*r),(0,-1.69*r)],p,10)
def sprout(p,d,w,drip=False):
    d=A(d)
    v=np.cross([-.14,-1.,.32],d)
    v/=np.linalg.norm(v)+1e-8
    g=np.linspace(0,1,9)
    middle=p+d*g[:,None]+A([0,.005,.014])*np.sin(pi*g[:,None])
    width=w*np.sin(np.clip(pi*g,0,pi))**.86
    G.grid(np.stack([middle+width[:,None]*v,middle+np.sin(g[:,None]*pi)*A([0,-.003,.001]),middle-width[:,None]*v],1))
    P.tube(middle,.00055,4)
    if drip:bead(middle[-1],.0043)
def floret(p,r,ph):
    # Five distinct bowl-shaped petals and a small dried centre, all dim in
    # the wet moonlight. The branch, not the flower, leads the eye.
    for j in range(5):
        a=j*2*pi/5+ph
        v=A([cos(a),prng.uniform(-.5,.47),sin(a)])*r
        side=A([-sin(a),.03,cos(a)])*r*.436
        u,s=np.meshgrid(np.linspace(0.,1.,6),np.linspace(-1.,1.,5),indexing='ij')
        petal=p+u[...,None]*v+side*(s*np.sin(pi*u*.87)**.64)[...,None]
        petal[...,1]+=(.26*np.sin(pi*u)-.16*s**2-.38*u**2)*r
        F.grid(petal)
    for a in np.arange(9)*2*pi/9:
        q=p+A([.26*cos(a),-.467,.26*sin(a)])*r
        An.tube([p,q],.00033,4)
        Bd.lathe([(0,-.0006),(.00077,0),(0,.0009)],q,5)
def cluster(p,sc,angle,full=False):
    for j in range(4):
        a=j*2.4+angle
        q=p+sc*A([.023*cos(a),.012*sin(1.37*a),.021*sin(a)-.011])
        P.tube([p,q],sc*.00123,5)
        r=sc*prng.uniform(.0037,.0052)
        if full and (j==0 or j==3):floret(q,sc*.0164,a)
        else:
            Bd.lathe([(0,-r),(r*.85,-r*.63),(r,0),(r*.57,.77*r),(0,1.05*r)],q,8)
    for j in range(2):
        a=angle+j*2.64
        sprout(p,A([.052*cos(a),-.034*prng.random(),.046*sin(a)-.029])*sc,.011*sc)
trunk44=path44([(1.76,13.84,.588),(1.823,13.817,1.273),(1.703,13.69,2.004),(1.9,13.617,2.58),
                (1.932,13.531,3.318),(2.228,13.563,3.93),(2.405,13.568,4.394),
                (2.643,13.642,4.96),(2.878,13.623,5.183)],.102,.01,.098)
def branch44(p,d,r,life):
    p=A(p)
    d=A(d)
    q=path44([p,p+d*.34+prng.normal(0,.047,3),p+d*.67+prng.normal(0,.046,3),p+d],r,.21*r)
    if life==0:
        for i in (4,8,12):
            cluster(q[i],prng.uniform(.64,1.13),prng.uniform(0,6.),prng.random()<.32)
        return
    for j in range(4):
        v=prng.normal(0,.461,3)+[0.,0.,.191]
        v[1]*=.46
        if q[3+3*j,1]>13.58:v[1]=-abs(v[1])
        v=d*.405+v*np.linalg.norm(d)*.55
        branch44(q[3+3*j],v,r*.42,life-1)
for j,d in [(11,(-.934,-.17,.877)),(14,(-.756,.031,1.425)),(16,(-.856,-.26,.787)),
            (23,(.296,-.091,.513)),(25,(-.803,-.362,.451)),(30,(.133,.095,.496))]:
    branch44(trunk44[j],A(d),.028,2)
tip=path44([trunk44[28],(2.844,13.756,5.032),(3.009,13.808,4.956),
            (3.129,13.851,4.887),(3.208,13.857,4.882),(3.274,13.863,4.838),
            (3.361,13.858,4.821),(3.432,13.853,4.773)],.015,.0019,.16)
for i in (4,9,13,16,20,24,28):
    cluster(tip[i],.867 if i>18 else 1.,i*1.76,i in (9,16,24))
spur=path44([tip[15],(3.227,13.831,4.799),(3.248,13.832,4.739),
             (3.306,13.849,4.712),(3.371,13.849,4.665)],.005,.0014)
cluster(spur[7],.87,2.667,True)
sprout(spur[11],(.029,-.001,-.077),.012,True)
sprout(spur[-1],(.056,-.004,-.033),.013,True)
sprout(tip[24],(.068,-.007,.016),.016)
for q in (tip[18],tip[21],tip[24],spur[5],spur[-1]):bead(q,.0034)
done(P,bark,'梨木',sm=True)
done(G,leafy('新叶',(.012,.036,.012),(.081,.138,.036),34,.35),'梨叶',sm=True)
done(F,leafy('雨梨',(.174,.167,.122),(.43,.391,.342),68,.31),'梨花',sm=True)
done(An,post,'花丝',sm=True)
done(Bd,pl('萼',(.092,.055,.028),(.32,.22,.081),54),'蕊与花芽',sm=True)
m=M('雨珠')
wet=m.out(m.n('BsdfGlass',{'Color':(.963,.989,1.),'Roughness':.046,'IOR':1.333}).outputs[0])
done(Dr,wet,'叶尖的水',sm=True)
# Very thin wet edges on a few of the exterior muntins. The face under the
# eave stays matte. A little reflected light makes their grain legible.
B=Bag()
for x in (2.94,3.12,3.30,3.39,3.57,3.84,4.11,4.29):
    for _ in range(9):
        q=ru(4.22,5.119)
        r=ru(.00069,.00207)
        B.lathe([(0,-1.48*r),(.85*r,-.57*r),(r,.11*r),(.61*r,1.088*r),(0,1.41*r)],
                (x+ru(-.006,.006),13.941 if x==3.57 else 13.965,q),8)
done(B,wet,'棂上余雨',sm=True)
light('AREA',(2.214,13.26,5.412),(3.37,13.824,4.72),3.85,(.479,.689,.834),.84,'梨枝冷边').visible_glossy=False


# The lower curtain is dense enough to interrupt the line of sight (as
# opposed to changing the intensity of the lamps). Two bending limbs
# support the fine twigs, which hang lower at their outer ends.
C=Bag()
for side in (-1,1):
    q=A([1.458,19.911,3.607])
    t=np.linspace(0.,1.,22)
    r=q+np.stack([1.44*side*t,-.25*t+.14*np.sin(t*4.),1.44*np.sin(t*1.996)+.433*t],1)
    C.tube(r,np.linspace(.061,.008,22),8)
    for i in range(14):
        v=r[int(3+i*1.36)]
        arm=v+t[:,None]*A([ru(-.224,.235),ru(-.92,.73),ru(-.011,.617)])
        arm[:,2]+=.218*np.sin(pi*t)
        C.tube(arm,np.linspace(.016,.0022,22),5)
        for j in range(14):
            p=arm[7+j]+ru(-.009,.009,3)
            hang(p,p[2]-ru(.77,1.627),ru(-.064,.093),ru(.80,1.20),True)
done(C,bark,'压低的柳条',sm=True)
# A few unobstructed hanging threads near the lens, against the little gate.
C=Bag()
a=A([-2.828,5.767,3.314])
r=a+np.stack([1.48*t,.603*t,1.036*np.sin(2.39*t)],1)
C.tube(r,np.linspace(.045,.005,22),7)
for i in (7,11,17,18,21):
    v=r[i]
    s=v+t[:,None]*A([ru(-.21,.21),ru(-.33,.33),ru(-.149,.08)])
    s[:,2]+=.076*np.sin(pi*t)
    C.tube(s,np.linspace(.012,.0021,22),5)
    for j in range(5):
        p=s[j*4+5]
        hang(p,ru(.98,2.142),ru(-.06,.171),.79)
done(C,bark,'探过水面的细梢',sm=True)


# Hand-worked slabs laid crosswise behind the head of the steps. The dark
# grain of the inner door is interrupted by two small hanging ring pulls.
flags=Bag()
for i in range(6):
    x=2.082+i*1.084
    for j in range(2):
        if x<2.5 and j==1:continue
        piece(flags,(x+.544,13.211+j*.462,.74+ru(-.004,.004)),(1.066,.453,.033),.0024)
done(flags,st,'槛外湿石',edge=.007)
B=Bag()
for x in (5.914,6.206):
    B.tube([(x+.077*cos(a),14.073,1.907+.087*sin(a)) for a in np.linspace(0,2*pi,25)],.011,7)
    B.tube([(x,14.061,1.991),(x,14.167,1.991)],.034,8,True)
    B.box((x,14.104,1.991),(.097,.019,.129))
done(B,bronze,'旧环',sm=True)
# The paper floats rock on the water. Their wavelets travel outwards and
# decay within a few handbreadths, disturbing the same reflecting surface.
def close_rings(t):
    for i,(x,y,ob,fl,l,ph) in enumerate(buds[:4]):
        u,v=ob.location[:2]
        ix=round((u-grid_x[0])/(grid_x[1]-grid_x[0]))
        iy=round((v-grid_y[0])/(grid_y[1]-grid_y[0]))
        coords=WPOS.reshape(len(grid_x),len(grid_y),3)[max(0,ix-11):ix+12,max(0,iy-13):iy+14]
        r=np.hypot(coords[:,:,0]-u,coords[:,:,1]-v)
        coords[:,:,2]+=.00165*np.exp(-((r-.23)*8.78)**2)*np.sin(52*r-6.22*t+ph)


# Key in yaw and pitch, convert to marks for the shared smoothed camera rail.
# No target singularity in the final ten frames.
def mark(f,x,y,z,yaw,el,mm,focus,stop):
    a,b=radians(yaw),radians(el)
    return (f/24,x,y,z,x+5*sin(a)*cos(b),y+5*cos(a)*cos(b),z+5*sin(b),mm,focus,stop)
K=[mark(*row) for row in [
    (-6,-1.51,-.39,.193,-5.0,-14.17,54,1.01,7.0),
    (0,-1.515,0,.215,-4.15,-12.12,47.2,1.52,10.4),
    (10,-1.46,.79,.377,-1.45,-7.44,32.1,2.34,4.62),
    (22,-1.24,1.88,.805,2.28,-2.32,21.4,9.83,2.72),
    (35,-.95,3.15,1.382,4.98,-.67,19.55,11.2,3.5),
    (49,-.58,4.73,2.18,5.73,-1.45,19.36,10.25,3.56),
    (63,-.075,6.76,3.20,6.0,-2.36,19.5,8.1,3.85),
    (74,.61,8.84,3.968,8.2,-2.63,20.5,5.92,3.73),
    (84,1.61,11.05,4.447,12.6,-2.11,22.9,3.44,3.36),
    (91,2.57,12.42,4.617,16.15,-1.51,26.48,1.69,3.34),
    (96,3.211,13.185,4.684,18.35,-1.24,29.62,.799,6.7),
    (100,3.296,13.337,4.707,19.52,-1.14,30.4,.644,8.08),
    (106,3.323,13.386,4.725,20.8,-1.05,33.1,.577,8.06)]]
cam=camera(K,N,sm=.138,shutter=.227)
S.cycles.diffuse_bounces=1
S.cycles.glossy_bounces=2
S.cycles.volume_bounces=0
S.cycles.blur_glossy=.27
S.render.fps=24
for mat in bpy.data.materials:
    if mat.use_nodes:nosample(mat)

def setup(f):
    t=f/24.
    drift(t)
    flow44(t)
    dawn(t)
    for update in animations:update(t)
print('COUNT',sum(len(d.vertices) for d in bpy.data.meshes),'unique verts,',
      sum(len(o.data.vertices) for o in S.objects if o.type=='MESH' and not o.hide_render),'instanced',flush=True)
if 'CHECK44' in AR:
    tests=[]
    for fr in range(N):
        start=time.perf_counter()
        setup(fr)
        tests.append(time.perf_counter()-start)
    print('SETUP 100 frames, median %.4f, max %.4f s'%(np.median(tests),max(tests)),flush=True)
    graph=bpy.context.evaluated_depsgraph_get()
    count=sum(len(o.evaluated_get(graph).data.vertices) for o in S.objects
              if o.type=='MESH' and not o.hide_render)
    print('COUNT evaluated vertices, instances included',count,flush=True)
    assert count<6000000
run(setup,expo=.50,bounces=3,glare=.64,clamp=12)

