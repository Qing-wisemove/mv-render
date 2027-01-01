"""门内 · 乌篷过雨 | 163.2–170.9 | 24 fps, cm
blender -b -t 2 -P c37.py -- OUTDIR 480 8 0:185:1 CPU
Local support: lib.py, ye.py.
"""

import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'lib.py'), encoding='utf-8').read())
N = 185
OUT=os.path.abspath(OUT)
S.render.fps = FPS
S.name='门内'
S.frame_start=0
S.frame_end=N-1

# Direct access to the contiguous position attribute keeps the boughs,
# rain and deforming water independent of frame order even on CPU.
def move_vertices(obj,p):
    me=obj.data
    me.attributes['position'].data.foreach_set('vector',np.ascontiguousarray(p,dtype='f').ravel())
    me.update()
FOG = (.027,.056,.088)
FK,FLOW,FH = .00055,0,1
exec(open(os.path.join(here,'ye.py'),encoding='utf-8').read())
from math import sin,cos,pi,tau,exp,sqrt,radians
A=np.asarray
Z=A((0.,0.,1.))
X=A((1.,0.,0.))
Y=A((0.,1.,0.))
GRAV=981.
SHUTTER=.37
rng=np.random.default_rng(1717)
def unit(v):
    return v / (np.linalg.norm(v, axis=-1,keepdims=True)+1.e-12)
def axes(n):
    a=unit(np.cross(n,X if abs(n[0])<.8 else Y))
    return a,np.cross(n,a)
def dots(q): return A(q)[...,None]
def cub(a,b,c,d,t):
    t=dots(t)
    return a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
def hang(o,pa):
    if pa is not None:o.parent=pa
    return o
def root(name,p,pa=None):
    o=hang(link(bpy.data.objects.new(name,None)),pa)
    o.location=p
    return o
def skin(B,m,name,pa=None):
    if not B.n:return None
    return hang(B.done(m,True,name),pa)
def frame(n): return np.stack((*axes(n),n),1)
def uvball(n,j):
    a=np.linspace(0,tau,n,endpoint=False)[:,None]
    b=np.linspace(-pi/2,pi/2,j)[None,:]
    return np.stack([np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)+0*a],-1)
def oval(B,c,d,n=12,j=9,ax=None):
    v=uvball(n,j)*d
    if ax is not None:v=v@ax.T
    B.grid(v+c,True)

def glaze(name,a,b,s,rough,d=.003,st=(1,1,1),gl=.22):
    m=M(name);grain=m.noise(s,st,d=4,dist=.32);micro=m.noise(7*s,st,d=3)
    c=m.ramp(grain,(.28,a),(.69,b))
    return m.out(m.bsdf(c,m.add(rough,m.mul(micro,.11)),m.bump(m.add(grain,m.mul(.38,micro)),.44,d),
        .37,**{'Coat Weight':gl,'Coat Roughness':.18,'Coat IOR':1.333}))

# Use the same gate joinery, wet lime, root flare, twenty-four fruiting
# spur meshes and stone tree bed as c17. Origin here is on the worn sill.
FLOOR=0.
# The tree stands on the near side. Leave enough water behind the
# low landing for a full broadside, seen over the lower steps.
DEEP=.797
bank_parts=set(S.objects)
GATE=A((317.,1224.,FLOOR))
GX=348.
JAMB=1.15
ALONG=unit(X-.035*Y)
OUTWARD=np.cross(ALONG,Z)
PEAR=A((105.,1550.,FLOOR+16.))
def gate_local(x,y):
    x=x-GATE[0];y=y-GATE[1]
    return ((x*ALONG[0]+y*ALONG[1])/JAMB,-(x*OUTWARD[0]+y*OUTWARD[1])/JAMB)
clay=plain('旧瓦',(.008,.013,.014),(.056,.069,.061),.091,.46,.41,.145,fog=(FOG,.00023))
post=wood('桁下',(.009,.004,.004),(.053,.023,.016),2,.067,.46,.47,fog=(FOG,.00042))
m=M('雨蚀石灰')
x,y,z=m.xyz('World')
z=m.sub(m.mul(m.sub(z,FLOOR),1/1.34),164.25)
bloom=m.noise(.026,(1.2,1.2,.9),5,'World',.6)
lime=m.noise(.24,(1,1,.81),4,'World',.45)
runlet=m.noise(.172,(1.,1.,.056),4,'World',.31)
line=m.noise(.54,(1.,1.,.065),3,'World',.2)
erosion=m.add(m.mul(bloom,.58),m.add(m.mul(lime,.21),m.mul(runlet,.21)))
plaster=m.ramp(erosion,(.28,(.14,.15,.126)),(.51,(.428,.447,.371)),(.71,(.67,.68,.596)))
drained=m.step(m.add(m.mul(runlet,.74),m.mul(line,.26)),.485,.719)
drained=m.mul(drained,m.step(m.add(z,m.mul(m.sub(bloom,.5),96)),-150,-62,.17,.88))
plaster=m.mix(drained,plaster,(.091,.109,.082))
damp=m.step(m.add(z,m.add(m.mul(m.sub(bloom,.5),84),m.mul(m.sub(lime,.5),26))),-107,-157)
plaster=m.mix(damp,plaster,(.05,.072,.055))
alga=m.mul(m.step(m.add(m.mul(bloom,.58),m.mul(lime,.42)),.455,.592),m.step(z,-99,-139))
plaster=m.mix(alga,plaster,(.069,.108,.038))
plaster_sh=m.bsdf(plaster,.76,m.bump(m.add(erosion,m.mul(lime,.33)),.46,.39),.17)
wall=m.out(air(m,m.n('AddShader',{0:plaster_sh,1:m.n('Emission',{0:m.mix(.57,plaster,(.16,.26,.267),'MULTIPLY'),1:.21}).outputs[0]}).outputs[0],FOG,.000205))
wall.cycles.emission_sampling='NONE'
m=M('黛瓦 · 水亮')
patina=m.noise(.103,(1.01,.56,1.17),5,'World',.21)
tint=m.ramp(patina,(.28,(.011,.016,.022)),(.54,(.045,.059,.061)),(.71,(.116,.138,.113)))
tint=m.mix(m.step(m.noise(.19,d=3,kind='World'),.584,.755),tint,(.06,.087,.032))
tile=m.out(air(m,m.bsdf(tint,.255,m.bump(patina,.46,.18),.46,
                    **{'Coat Weight':.53,'Coat Roughness':.15}),FOG,.000145))
moss=plain('苔衣',(.016,.032,.009),(.107,.16,.057),.18,.64,.59,.33,fog=(FOG,.00017))
m=M('门扇 · 陈漆')
p=m.noise(.24,(1,1,.066),5,'World',.68)
q=m.noise(.054,(1,1,.31),4,'World',.82)
c=m.ramp(m.add(m.mul(p,.63),m.mul(q,.37)),(.32,(.024,.007,.004)),(.57,(.146,.043,.019)),(.72,(.25,.14,.074)))
c=m.mix(m.step(m.xyz('World')[2],FLOOR+71,FLOOR+7),c,(.025,.018,.012))
door=m.out(air(m,m.bsdf(c,.44,m.bump(p,.4,.23),.28),FOG,.00011))
lintel=wood('门枋',(.024,.011,.008),(.11,.052,.024),0,.16,.39,.4,fog=(FOG,.00013))
stone=plain('门枕石',(.039,.045,.038),(.21,.225,.202),.085,.46,.43,.42,fog=(FOG,.00038))
metal=glaze('旧铜',(.088,.05,.017),(.55,.374,.145),.43,.23,.056)
def RIM(x,y,z):
    x,y,z=np.broadcast_arrays(x,y,z)
    x=x-GX
    return GATE+JAMB*(dots(x)*ALONG-dots(y)*OUTWARD)+dots(1.34*(z+164.25))*Z
def block(B,x,y,z,w,d,h):
    p=A([[x+sx*w*.5,y+sy*d*.5,z+sz*h*.5] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)])
    B.add(RIM(*p.T),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
finish=np.random.default_rng(674)
WALLSPILL=[]
masonry,pan,fascia,beam,panels,hinges,sill,lichen=[Bag() for _ in range(8)]
for lo,hi in [(-590.,GX-536.),(GX-221.,GX-60.),(GX+60.,1100.)]:
    block(masonry,(lo+hi)*.5,12,-116,hi-lo,22,120)
    block(sill,(lo+hi)*.5,10,-159.,hi-lo,26,13.)
    block(fascia,(lo+hi)*.5,11,-56.,hi-lo,31,6.)
    block(fascia,(lo+hi)*.5,11,-51.9,hi-lo,40,4.4)
for x in (-268.,143.,553.,770.):
    block(masonry,x,-1,-109.5,14,11,108.)
    block(sill,x,-1,-153.,18,15,22.)
def coping(l,r,front,depth,height,rise,up,spacing):
    # Facing concave pans end below little overlapping half-round covers.
    # Eaves rise only at the gate cheeks, over projecting timber brackets.
    count=round((r-l)/spacing);pitch=(r-l)/count
    def level(x,y):
        end=np.abs(2.*(x-l)/(r-l)-1.)
        return height+up*end**5+rise*(.65*y+.35*y*y)+.66*np.sin(x*.071)
    for side in (1,-1):
        t,h=np.meshgrid(np.linspace(-1,1,7),np.linspace(0,1,7),indexing='ij')
        a=.5*pi*(t+1.)
        for i in range(count+1):
            x=l+i*pitch
            rad=.223*pitch-.39*h
            xx=x+rad*np.cos(a)
            y=front+depth*(1.-side*(1.03-h))
            z=level(xx,h)+rad*np.sin(a)+1.26
            cap=RIM(xx,y,z)
            pan.grid(cap);pan.grid(np.stack([cap[:,0],cap[:,0]-Z*1.31],1))
            if i==count:continue
            xx=x+.5*pitch*(1.+t)
            y=front+depth*(1.-side*(1.-h))
            top=RIM(xx,y,level(xx,h)+1.77*t*t)
            pan.grid(top);pan.grid(np.stack([top[:,0],top[:,0]-Z*1.26],1))
            if side==1:
                centre=x+.5*pitch
                outlet=RIM(centre,front-.3,level(centre,0)-.69)
                if finish.random()<.38:WALLSPILL.append(outlet)
                if finish.random()<.31:
                    for _ in range(finish.integers(3,9)):
                        oval(lichen,outlet+finish.normal(0,1,3)*(5.,.85,.88),finish.uniform(.7,2.9,3),7,5)
    xx=np.linspace(l-2,r+2,1+count*2)
    pan.tube(RIM(xx,front+depth,level(xx,1.)+2.32),JAMB*(3.45 if up else 2.69),10,True)
coping(-575.,GX-533.,-12.,22.,-49.,8.2,0.,10.6)
coping(GX-224.,GX-57.,-12.,22.,-49.,8.2,0.,10.6)
coping(GX+57.,936.,-12.,22.,-49.,8.2,0.,10.6)

# Paired, closed, inset plank leaves with a meeting stile, bronze ring pulls,
# threshold, stone shoes, shallow steps and a separate saddle of black tile.
block(fascia,GX,12,-89,129.,6,145)
for sg in (-1,1):
    x=GX+sg*63.
    block(masonry,x+sg*10,9,-83,26,34,164)
    block(sill,x+sg*10,7,-150,30,40,30)
    block(beam,x,-6,-83,10.4,15,149)
    block(sill,x,-9,-148,15,23,23)
    for i in range(7):
        off=4.25+i*8.11
        block(panels,GX+sg*off,finish.uniform(3.,3.84),-87,7.95,5.5,128)
    block(beam,GX+sg*2.45,-1.1,-87,3.5,4.,129.)
    for z in (-30.,-76.,-139.):
        block(beam,GX+sg*30.,-1.85,z,55.,4.,5.5)
        for u in (7.,21.,43.,53.):oval(hinges,RIM(GX+sg*u,-4.,z),(1.55,1.47,1.58),9,6)
    for z in (-47.,-121.):block(fascia,GX+sg*50,-3.,z,16,2.4,3.2)
    x=GX+sg*11.3
    oval(hinges,RIM(x,-3.8,-83.),(4.14,2.41,4.40),11,8)
    a=np.linspace(0,tau,23)
    hinges.tube(RIM(x+3.40*np.cos(a),-6.2,-86.4+3.65*np.sin(a)),1.31,7)
    for i in range(3):
        block(beam,GX+sg*61,-11-4*i,-13+i*4.1,17.+i*9.,23.+9*i,4.6)
block(beam,GX,-5,-18,161.,17,13.)
block(beam,GX,-14,-9,174.,28,6.)
block(fascia,GX,-22,-5.,185.,32,6.)
block(sill,GX,-7,-151,123.,19.,10.)
# The top surfaces of the stone runs catch the sky. Recess the risers
# behind the projecting, worn front arrises of the three steps.
m=M('雨洗门阶')
grain=m.noise(.14,d=5,dist=.68)
pepper=m.noise(.78,d=3)
tone=m.add(m.mul(grain,.74),m.mul(pepper,.26))
face=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Normal']}).outputs[2]
lit=m.step(face,.26,.88)
rock=m.ramp(tone,(.28,(.066,.064,.051)),(.52,(.231,.237,.208)),(.72,(.367,.382,.338)))
rock=m.mix(lit,m.mix(1.,rock,(.37,.39,.39),'MULTIPLY'),rock)
tread=m.out(air(m,m.bsdf(rock,m.sub(.54,m.mul(lit,.23)),m.bump(tone,.41,.32),.39,
          **{'Coat Weight':m.mul(lit,.38),'Coat Roughness':.21}),FOG,.00014))
steps=Bag()
for i in range(3):
    block(steps,GX,-16.-i*18.,-153.-i*4.65,147.+i*11,36.,7.)
    block(steps,GX,-33.8-i*18.,-150.45-i*4.65,148.+i*11,5.8,2.10)
bevel(steps.done(tread,False,'门前三级'),.93,3)
coping(GX-99,GX+99,-41.,49.,-5.,18.,10.6,11.25)
for g,mt,name in [(masonry,wall,'粉墙'),(fascia,clay,'檐口'),(pan,tile,'滴水瓦'),
                  (beam,lintel,'门楣'),(panels,door,'双扇门'),(hinges,metal,'铺首衔环'),
                  (sill,stone,'门阶'),(lichen,moss,'瓦垄间的苔')]:
    obj=g.done(mt,g in (pan,hinges,lichen),name)
    if g in (beam,panels,sill):bevel(obj,.57,2)

farwall=root('河埠 · 临水山墙',(0,0,0))
for item in set(S.objects)-bank_parts-{farwall}:
    if item.parent is None:item.parent=farwall
farwall.scale=(DEEP,)*3
before_pear=set(S.objects)
# An open-centred old pear. Each fruiting spur is a linked mesh, including
# the short shoot, pedicels, folded leaves, individual cupped petals and eyes.
rng2=np.random.default_rng(412)
m=M('老梨 · 水皮')
furrow=m.noise(.36,(1,1,.091),6,dist=.63)
grain=m.add(m.mul(furrow,.68),m.mul(m.noise(.43,(1,1,.37),5,dist=.43),.32))
black=m.ramp(grain,(.31,(.005,.004,.003)),(.51,(.043,.023,.014)),(.69,(.149,.115,.071)))
farTwig=m.out(air(m,m.bsdf(black,.32,m.bump(grain,.61,.68),.35,
                           **{'Coat Weight':.28,'Coat Roughness':.24}),FOG,.000092))
m=M('树梢 · 月白')
x,y,z=m.xyz('World')
x=m.sub(x,PEAR[0]);y=m.sub(y,PEAR[1]);z=m.sub(z,PEAR[2])
isle=m.n('NewGeometry').outputs['Random Per Island']
age=m.n('ObjectInfo').outputs['Random']
tint=m.add(m.mul(m.noise(.052,d=3,kind='World'),.52),m.add(m.mul(age,.34),m.mul(isle,.14)))
color=m.ramp(tint,(.09,(.31,.42,.37)),(.42,(.71,.80,.756)),(.74,(.965,.978,.912)))
# Part of the western crown lies under the shadow of the gallery. Break
# that shadow up with altitude and the intervening shoots.
shade=m.step(m.add(x,m.add(m.mul(m.sub(z,290.),.53),m.mul(m.sub(tint,.50),132.))),-255.,-43.)
color=m.mix(shade,m.mix(1.,color,(.54,.68,.69),'MULTIPLY'),color)
sh=m.mixsh(.41,m.bsdf(color,.43,spec=.23),m.n('BsdfTranslucent',{'Color':color}).outputs[0])
# Skylight is weaker under the low shelves of blossom, especially on the back limbs.
skyfill=m.mul(m.add(.099,m.mul(m.step(z,114,405),.166)),m.step(y,213,-170,.63,1.))
petal_gain=m.val('花阴',1.)
skyfill=m.mul(petal_gain,m.add(skyfill,m.mul(m.n('LightPath').outputs['Is Glossy Ray'],.26)))
sh=m.n('AddShader',{0:sh,1:m.n('Emission',{0:color,1:skyfill}).outputs[0]}).outputs[0]
CANOPY=m.out(air(m,sh,FOG,.000215));CANOPY.cycles.emission_sampling='NONE'
FOL=leafy('庭梨新叶',(.049,.089,.049),(.232,.304,.167),.13,.54,.48,.00020)
throat=plain('花托',(.123,.103,.033),(.447,.401,.158),.67,.43,.2,.01,fog=(FOG,.00017))
eye=plain('远蕊',(.071,.004,.016),(.211,.021,.033),.7,.46,.2,.01,fog=(FOG,.00017))
BLOOM_COUNT={}
def prototype(i):
    r=rng2
    pet,tw,lf,heart,anther=[Bag() for _ in range(5)]
    h=r.uniform(4.1,9.7)
    P=cub(0*Z,Z*h*.42,Z*h*.82+r.normal(0,.91,3),Z*h+X*r.uniform(-2.,2.),np.linspace(0,1,6))
    tw.tube(P,np.linspace(.245,.089,6),5)
    phase=r.uniform(0,tau)
    # A loose corymb. Pedicels from different nodes fan out into the light.
    for j in range(r.integers(3,8)):
        a=phase+j*2.4+r.normal(0,.29)
        out=X*cos(a)+Y*sin(a)
        n=unit(Z*r.uniform(.15,1.25)+out*r.uniform(.45,1.12)+r.normal(0,.28,3))
        p=P[5-j%3];c=p+out*r.uniform(1.65,4.34)+n*r.uniform(.6,1.2)+Z*r.uniform(.88,3.42)
        tw.tube([p,.5*(p+c)-.52*Z,c],(.086,.067,.054),4)
        u,v=axes(n);w=r.uniform(1.56,2.36)
        rot=r.uniform(0,tau)
        cup=r.uniform(.14,.49)
        for l in range(5):
            a=rot+l*tau/5+r.normal(0,.055)
            d=u*cos(a)+v*sin(a);b=np.cross(n,d)
            length=w*r.uniform(.9,1.09)
            # Two rolled edges, a rounded lip and a recessed claw.
            s=A([.052,.31,.63,.88,.995])[:,None]
            side=A([-1.,0.,1.])[None,:]
            k=A([.024,.219,.363,.278,.045])[:,None]*side
            z=.06+s*.08+cup*s*s+.75*k*k+r.uniform(-.15,.15)*k
            pet.grid(c+length*(dots(s-.14*k*k)*d+dots(k)*b+dots(z)*n))
        oval(heart,c+n*.16,(.45,.45,.28),6,4,frame(n))
        for j1 in range(4):
            a=j1*1.57+rot
            p=c+.49*n+.45*(u*cos(a)+v*sin(a))
            anther.add([p+.15*u,p-.15*u,p+.19*v,p-.19*v,p+.23*n,p-.15*n],
                       [(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
    for j in range(r.integers(2,6)):
        p=P[r.integers(1,5)];d=unit(r.normal(0,1,3)+.35*Z);u,v=axes(d)
        t=A([0,.25,.53,.84,1.])[:,None];k=np.sin(pi*t)*A([-1.,0.,1.])[None,:]
        lf.grid(p+dots(t*r.uniform(3.1,6.7))*d+dots(.94*k)*u+dots(.3*k*k+.6*t*t)*v)
    bag=Bag();ends=[]
    for b in (tw,lf,pet,heart,anther):
        bag.add(np.concatenate(b.V),b.F)
        ends.append(len(bag.F))
    o=bag.done(farTwig,True,'短果枝 %02d'%i);o.hide_render=True
    me=o.data
    for mat in (FOL,CANOPY,throat,eye):me.materials.append(mat)
    me.polygons.foreach_set('material_index',np.searchsorted(ends,np.arange(len(me.polygons)),side='right').astype('i'))
    BLOOM_COUNT[me.name]=pet.n//(5*5*3)
    return me
SPRIGS=[prototype(i) for i in range(24)]
TIPS=[]
def sprig(p,d,w):
    o=link(bpy.data.objects.new('雪簇',SPRIGS[rng2.integers(len(SPRIGS))]))
    o.location=PEAR+p;o.scale=(w,)*3
    o.rotation_mode='QUATERNION'
    o.rotation_quaternion=Vector(d).to_track_quat('Z','Y')@Quaternion((0,0,1),rng2.uniform(0,tau))
    TIPS.append(o)
    return o

OLD=Bag()
def bough(path,radii):
    # Keep the crooks between pruned sections. A fluted cross-section
    # follows the grain around each bend, even through near-horizontal forks.
    p=A(path,float);q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]])
    t=np.linspace(0,1,6,endpoint=False)[:,None];C=[]
    for a,b,c,d in zip(q,q[1:],q[2:],q[3:]):
        C.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    C=np.vstack(C+[p[-1:]]);s=np.arange(len(C))/6
    r=np.interp(s,np.arange(len(p)),radii)
    seed=int(rng2.integers(50000))
    C+=np.stack([fb(s*1.4,seed+i,3) for i in range(3)],1)*dots(.12+.044*r)*dots(np.sin(pi*s))
    T=unit(np.gradient(C,axis=0));U=[axes(T[0])[0]]
    for n in T[1:]:U.append(unit(U[-1]-n*(n@U[-1])))
    U=A(U);V=np.cross(T,U);a=np.linspace(0,tau,32 if r[0]>10 else 16 if r[0]>3 else 9,endpoint=False)[:,None]
    w=r*(1+.043*fb(3.1*s,seed,4)+.071*np.cos(4*a+.55*s)+.041*np.sin(7*a-.47*s)+.03*np.cos(3*a+s))
    if r[0]>10:
        w*=1.+.016*np.cos(13*a+.48*s)+.023*np.cos(9*a-.37*s)
    shell=C+dots(w)*(U*dots(np.cos(a))+V*dots(np.sin(a)))
    OLD.grid(shell,True)
    if r[0]>18.:
        # Raised bark ribs follow the taper. Half buried in the wood at
        # both ends, they interrupt the bright vertical reflection.
        for i,start,end in [(2,2,26),(6,10,27),(13,25,39),(19,9,31),(25,12,47),(29,2,38)]:
            t=np.linspace(0,1,end-start)
            row=shell[i,start:end]
            line=C[start:end]+(row-C[start:end])*dots(.978+.033*np.sin(pi*t))
            OLD.tube(line,.11+.78*np.sin(pi*t)**.67,6)
    return p
# All centre lines, fruiting wood and hit addresses below are in cm
# from the root collar. A single bole inclines towards the open court.
tr=bough([(0,0,-12),(0,0,4),(-4,-2,23),(-3,2,53),(-9,5,83),
          (-18,4,107),(-22,2,130),(-21,0,145),(-32,2,162),(-37,7,185)],
         [24.,21.8,17.4,16.1,15.7,14.8,14.45,15.,12.9,10.8])
# The flare runs into the soil at different distances, well inside the coping.
for a,length,turn,r in [(-2.95,57,-11,9),(-2.29,69,8,8.7),(-1.56,46,-5,7.7),
                        (-.95,70,11,10),(-.24,69,-8,8.7),(.53,53,9,7.1),
                        (1.23,68,8,8),(2.26,61,-8,8.4)]:
    d=X*cos(a)+Y*sin(a);n=np.cross(Z,d)
    bough([tr[2]+d*8,tr[1]+d*17+Z*5,d*26+n*turn*.35+Z*3.6,
           d*(length*.70)+n*turn*.53+.65*Z,d*(length*.85)+n*turn-Z*3.8,
           d*length+n*(turn*.76)-Z*10],[r*.61,r,r*.84,r*.55,r*.37,.64])
# Three scaffolds at staggered heights. The lowest extends to the gate
# and bends down short of the jamb. The upper forks are offset in depth.
right=bough([tr[7],(-10,-3,166),(2,-4,191),(27,-8,212),(46,-6,235),
             (53,-2,252),(79,5,270),(108,17,275),(127,16,268),(136,15,251),
             (136,14,236)],[10.2,9.8,8.6,7.3,6.6,5.85,4.63,3.31,2.56,1.53,.40])
left=bough([tr[9],(-66,1,201),(-91,-8,221),(-119,-14,226),(-152,-13,241),
            (-181,-5,245),(-212,9,237),(-232,12,215),(-241,19,194)],
           [8.65,7.36,6.45,5.35,4.39,3.48,2.53,1.52,.37])
upper=bough([tr[9],(-38,16,211),(-29,17,245),(-27,21,266),(-32,29,295),
             (-55,41,320),(-76,56,345),(-103,66,360),(-122,71,380),
             (-147,79,391),(-175,78,389),(-197,76,376)],
            [9.46,8.84,7.98,7.27,6.55,5.63,4.84,4.15,3.4,2.7,1.76,.41])
crown=bough([upper[4],(-15,24,319),(-6,27,338),(14,22,353),(34,27,377),
             (66,45,383),(85,47,378),(109,51,355),(115,48,336)],
            [5.38,4.81,4.14,3.59,3.,2.21,1.53,.95,.23])
spire=bough([upper[6],(-63,76,365),(-55,85,390),(-38,96,404),(-30,109,414),
             (-2,117,411),(13,119,400)],[3.84,3.14,2.42,1.9,1.34,.83,.25])
fan=bough([upper[5],(-104,40,329),(-128,24,325),(-154,19,332),(-176,8,347),
           (-204,5,351),(-224,5,342),(-246,-2,320)],
          [4.49,3.78,3.2,2.74,2.12,1.67,.95,.26])
west=bough([left[4],(-185,11,268),(-201,28,288),(-232,43,303),(-257,49,308),
            (-286,50,298),(-307,57,284),(-316,51,264)],
           [4.3,3.71,3.19,2.6,2.08,1.42,.88,.25])
bow=bough([left[2],(-106,-43,220),(-132,-74,230),(-143,-108,225),(-170,-130,209),
           (-179,-147,190),(-190,-150,169)],[4.8,4.1,3.4,2.68,1.66,1.12,.27])
back=bough([right[4],(51,59,257),(39,106,270),(21,137,280),(26,161,274),
            (41,175,257),(51,178,230)],[5.9,4.9,4.14,3.13,2.31,1.71,.56])
low=bough([right[3],(50,17,212),(63,43,223),(87,67,219),(99,85,205),
           (104,89,182)],[4.4,3.9,3.07,2.24,1.4,.36])
outer=bough([right[6],(93,-21,297),(100,-29,315),(119,-31,331),
             (145,-22,336),(157,-15,331),(166,-8,313)],[3.36,2.98,2.44,1.84,1.22,.75,.29])
high=bough([crown[3],(21,-20,379),(29,-32,394),(49,-54,400),(71,-65,394)],
           [3.2,2.67,1.91,1.27,.36])
pendant_limb=bough([west[2],(-213,65,273),(-231,96,264),(-241,129,237),
                    (-240,148,213),(-226,166,185)],[2.6,2.17,1.8,1.46,.91,.32])
bare=bough([upper[3],(-48,-8,278),(-64,-25,297),(-74,-48,307),
            (-97,-77,311),(-117,-86,303)],[3.4,2.91,2.2,1.54,.99,.29])

# Fruiting wood is intermittent. A shelf is several *connected* sprays,
# not a filled ellipsoid. The underside sags and the youngest tips turn up.
def spray(p,reach,count,vigour=1.):
    r=rng2
    d=A(reach,float)
    def switch(a,delta,rad):
        t=np.linspace(0,1,9)[:,None]
        D=unit(delta);ortho=unit(np.cross(D,Y))
        h=np.linalg.norm(delta)
        C=a+t*delta+np.sin(t*pi)*(.145*h*Z+r.uniform(-.1,.1)*h*Y)
        C+=np.sin(t*2*pi)*r.normal(0,.048)*h*ortho
        C[1:]+=r.normal(0,.79,(8,3))
        OLD.tube(C,np.linspace(rad,.096,9)*r.uniform(.89,1.13,9),6,True)
        return C
    main=switch(p,d,1.09)
    for k in range(count):
        j=int(r.integers(2,9))
        aim=unit(r.normal(size=3)*(.78,1.1,.66)+unit(d)*.71+Z*.29)
        C=switch(main[j],r.uniform(14.,32.)*aim,r.uniform(.39,.72))
        if k%3==0:
            switch(C[4],unit(aim+r.normal(size=3))*r.uniform(10,24),.33)
        if k==0 or r.random()>.13:
            for q in sorted(r.choice(np.arange(1,9),r.integers(4,8),replace=False)):
                direction=unit(.42*aim+unit(r.normal(size=3))+.35*Z)
                sprig(C[q],direction,vigour*r.uniform(.89,1.41))
    if count>1:
        for q in (3,6,8):
            sprig(main[q],unit(r.normal(size=3)+.56*Z),vigour*r.uniform(.84,1.28))
# Leave air beside the principal forks, between the two high banks and
# around the foreground bud. Lower, rain-laden twigs hang into the reflection.
for path,banks in [
    (west,[(-1,(-21,-4,-17),7),(-2,(-20,17,7),7),(5,(-22,-22,25),10),
           (4,(6,24,26),6),(3,(11,-28,-9),5),(1,(-10,-15,19),4)]),
    (pendant_limb,[(-1,(-8,0,-21),6),(-2,(10,9,-10),5),(3,(-36,3,4),9)]),
    (left,[(-1,(-14,-9,-24),6),(-2,(-31,-21,1),8),(6,(-14,-32,21),7),
           (4,(-16,25,-22),7),(3,(-12,-19,12),3),(1,(-8,-21,13),1)]),
    (bow,[(-1,(3,16,-21),6),(-2,(-26,-3,-8),8),(3,(-14,-28,13),5),(2,(-7,-13,-22),4)]),
    (fan,[(-1,(-16,-16,-7),8),(-2,(-17,-2,18),7),(5,(-19,24,21),8),
          (4,(8,-31,-6),5),(2,(-15,-32,1),7),(1,(0,-16,24),2)]),
    (upper,[(-1,(-28,-2,-8),7),(-2,(-29,34,11),8),(9,(-7,-22,25),10),
            (8,(-29,-15,7),6),(7,(-14,-25,23),4),(5,(8,-17,31),5),(3,(-9,29,15),2)]),
    (spire,[(-1,(20,9,-14),6),(-2,(7,23,9),6),(4,(-11,7,14),6),(3,(-28,12,8),8),
            (2,(-35,-5,12),6),(1,(27,-21,1),3)]),
    (crown,[(-1,(8,9,-22),6),(-2,(24,12,14),8),(5,(14,26,22),8),(4,(39,-18,1),5),
            (2,(18,-31,-8),4),(1,(-12,-25,24),4)]),
    (high,[(-1,(10,18,-12),6),(3,(-21,18,12),8),(2,(-16,20,2),5),(1,(-13,-26,4),3)]),
    (outer,[(-1,(13,-5,-29),4),(-2,(16,19,14),6),(3,(14,15,8),4),(2,(-19,4,14),5)]),
    (right,[(-1,(-9,4,-19),4),(-2,(6,11,8),3),(8,(-5,-15,14),6),
            (6,(6,23,18),8),(5,(-11,-28,22),5),(4,(-12,-32,-5),3),(2,(4,-15,27),1)]),
    (back,[(-1,(5,18,-19),6),(-2,(20,1,9),8),(3,(17,-3,19),8),
           (2,(-5,23,17),6),(1,(13,10,6),3)]),
    (low,[(-1,(8,-7,-17),6),(-2,(-12,21,4),7),(3,(-9,-16,11),4),(1,(13,-16,-10),3)]),
    (bare,[(-1,(-21,-16,6),0),(3,(18,-14,29),2)])]:
    for j,d,n in banks:spray(path[j],d,n,rng2.uniform(.92,1.09))
# Older, unproductive wood extends beyond a few of the flower clouds. Leave
# the thin zigzags exposed, including the old spur ends at each node.
for path in (left,upper,crown,right,spire,low,fan,bow,bare,back,west,pendant_limb,outer,high):
    for p,q in zip(path[1:],path[2:]):
        r=rng2
        for _ in range(int(r.integers(1,4))):
            d=unit((q-p)*.025+r.normal(size=3)+.43*Z)
            t=np.linspace(0,1,7)[:,None]
            C=p+(q-p)*r.random()+r.uniform(11.,36.)*t*d
            C[1:]+=r.normal(0,1.1,(6,3))+Z*4*np.sin(t[1:]*pi)
            OLD.tube(C,np.linspace(.71,.075,7),6)
            for j in (2,4,5):
                v=unit(r.normal(size=3)+.64*d)
                OLD.tube([C[j],C[j]+v*3,C[j]+v*r.uniform(4,14)+d*2],(.29,.18,.066),5)
# Slender dieback, and a few dormant spurs crossing gaps in the blossom.
for p,d in [(right[2],(32,-29,37)),(upper[1],(-31,19,27)),(left[3],(-17,15,-39)),
            (crown[1],(36,14,38)),(bow[3],(-21,12,-20)),(outer[2],(35,-24,-15)),
            (fan[4],(-42,-34,33)),(spire[3],(-18,-10,38))]:
    d=A(d,float)
    twig=bough([p,p+.26*d+5*X,p+.59*d-4*Y,p+.80*d+2*Z,p+d],[1.48,1.08,.67,.39,.13])
    for j in range(1,4):
        a=unit(rng2.normal(size=3)+.82*Z)
        OLD.tube([twig[j],twig[j]+7*a,twig[j]+16*a+.13*d],(.41,.24,.08),5)
        if j==2:sprig(twig[j]+7*a,unit(a+.32*Z),.84)
snag=bough([upper[8],(-148,79,409),(-169,81,416),(-181,87,430),
            (-209,79,432),(-231,78,424),(-248,81,429)],[2.1,1.69,1.31,.95,.75,.54,.16])
for j,tip in [(2,(-173,68,437)),(4,(-222,79,446)),(5,(-252,84,408))]:
    a=snag[j];b=A(tip,float)
    bough([a,.6*a+.4*b+2*X,.34*a+.66*b+3*Z,b],[.65,.5,.36,.09])
    OLD.tube([a*.7+b*.3+X,a*.5+b*.5+6*X+3*Z],[.36,.084],5)
# Long wet switches turn down at the back of the crown. Their light is
# caught in the low-angle puddle reflection, below the higher flower banks.
for start,reach in [(low[3],(8,39,-67)),(back[4],(29,50,-69)),
                    (left[5],(-15,61,-47)),(left[3],(-21,49,-55)),
                    (pendant_limb[4],(32,23,-55)),(west[5],(-4,15,-58))]:
    d=A(reach,float)
    path=bough([start,start+.33*d+Z*12,start+.61*d+Z*10-X*4,start+d],
              [1.51,1.07,.67,.19])
    spray(path[1],(-12,14,-9),4,.97)
    spray(path[2],(9,-8,-21),7,1.04)
    spray(path[-1],(-6,5,-17),4,.93)
# A low spur near the upper fork carries the outgoing focus (.50,.22).
hearth=bough([upper[5],(-63,21,319),(-71,-2,315),(-82,-16,301),(-86,-18,287)],
             [1.82,1.42,1.,.69,.25])
spray(hearth[2],(-11,-19,4),5,1.13)
spray(hearth[3],(1,-16,-9),6,1.18)
spray(hearth[1],(5,-21,-12),4,.98)
TRUNK=skin(OLD,farTwig,'庭中梨树 · 鹿角枝');TRUNK.location=PEAR
print('FRUITING SPURS',len(TIPS),'FLOWERS',sum(BLOOM_COUNT[o.data.name] for o in TIPS),flush=True)

# The battered edge, the soil, the break in the flags and the exclusion
# zone for raindrops are all taken from the same survey line.
def bed_radius(a):
    return 102.+5.9*np.sin(3*a+.61)+4.8*np.cos(5*a-.46)+2.6*np.sin(8*a-.43)
def bed_dist(x,y):
    x=x-PEAR[0];y=(y-PEAR[1])/.88
    return np.hypot(x,y)-bed_radius(np.arctan2(y,x))
def ground_point(a,r,z):
    return PEAR-16*Z+dots(r*np.cos(a))*X+dots(.88*r*np.sin(a))*Y+dots(z)*Z
def soil_height(a,r):
    x=r*np.cos(a);y=.88*r*np.sin(a)
    return (16.6-.049*r+1.06*np.sin(.131*x+.78*np.sin(.25*y))
            +.64*np.cos(.18*y+.057*x)+.47*np.sin(.33*x-.29*y)+.35*np.sin(.57*y+.22*x))
def make_bed():
    r=np.random.default_rng(520)
    m=M('树池 · 湿土')
    fine=m.noise(.72,d=4,dist=.74);t=m.noise(.097,d=6,dist=.64)
    dirt=m.ramp(m.add(m.mul(fine,.43),m.mul(t,.57)),
                (.29,(.013,.008,.005)),(.50,(.079,.045,.024)),(.7,(.147,.093,.049)))
    mud=m.out(air(m,m.bsdf(dirt,m.step(t,.32,.67,.29,.57),m.bump(fine,.64,.88),.31),FOG,.00009))
    m=M('树池 · 水磨青石')
    a=m.noise(.066,d=6,dist=.37);b=m.noise(.49,d=4,dist=.6)
    grey=m.add(m.mul(m.n('NewGeometry').outputs['Random Per Island'],.25),
               m.add(m.mul(a,.49),m.mul(b,.26)))
    color=m.ramp(grey,(.22,(.057,.072,.063)),(.51,(.225,.222,.191)),(.76,(.44,.407,.362)))
    damp=m.step(m.add(m.xyz()[2],m.mul(a,14)),FLOOR+21,FLOOR+4)
    color=m.mix(damp,color,(.037,.048,.032))
    stain=m.step(m.add(m.mul(a,.62),m.mul(b,.38)),.529,.643)
    color=m.mix(stain,color,(.075,.112,.031))
    edging=m.out(air(m,m.bsdf(color,.41,m.bump(m.add(b,m.mul(a,.63)),.64,.91),.39,
                     **{'Coat Weight':.27,'Coat Roughness':.21}),FOG,.00014))
    moss_mat=plain('树池 · 绒苔',(.049,.067,.021),(.222,.294,.093),.44,.71,.54,.61,fog=(FOG,.00011))
    m=M('雨浸残白')
    ivory=m.ramp(m.noise(.43,d=3),(.24,(.37,.408,.32)),(.64,(.894,.895,.804)))
    wet_petals=m.out(air(m,m.bsdf(ivory,.36,m.bump(m.noise(.83,d=3),.25,.02),.34,
             **{'Emission Color':ivory,'Emission Strength':.09}),FOG,.00012))
    wet_petals.cycles.emission_sampling='NONE' 
    soil,rocks,cushions,chips,petals,hearts=[Bag() for _ in range(6)]
    a=np.linspace(0,tau,176,endpoint=False)[:,None];rho=bed_radius(a)*np.linspace(.89,0,42)
    soil.grid(ground_point(a,rho,soil_height(a,rho)),True)
    # Each stone has separate beds, faces and shoulders. Tilt the individual
    # tops and knock pieces out of the arrises, especially at the joints.
    widths=r.uniform(.60,1.43,16)
    edges=np.r_[0.,np.cumsum(widths)]*tau/widths.sum()+.14
    for i,(lo,hi) in enumerate(zip(edges,edges[1:])):
        n=10;u=np.linspace(0,1,n)
        start=lo+r.uniform(.003,.012);end=hi-r.uniform(.003,.011)
        height=r.uniform(15.6,24.7);slope=r.uniform(-5.1,5.1);skew=r.uniform(-2.1,2.1)
        width=r.uniform(19.5,26.);offset=r.uniform(-2.5,2.5)
        # Sweep a roughly rectangular footprint up through weathered sections.
        v=np.linspace(0,1,6)
        t=np.r_[u[:-1],1.+0*v[:-1],u[:0:-1],0*v[:-1]]
        f=np.r_[u[:-1]*0,v[:-1],1.+0*u[:0:-1],v[:0:-1]]
        top=height+slope*(t-.5)+skew*(f-.5)+r.normal(0,.76,len(t))
        chipsize=r.uniform(.2,2.1,len(t))
        def outline(inset,z):
            s=t+(1.-2.*t)*inset/((end-start)*93)
            g=f+(1.-2.*f)*inset/width
            a=start+(end-start)*s+.014*(g-.5)*np.sin(i)
            rad=bed_radius(a)+offset-width*g
            return ground_point(a,rad,z)+r.normal(0,.3,(len(t),3))
        layers=[outline(.8,-3.),outline(0.,top*.38),outline(-.24,top-3.6-chipsize),
                outline(.69,top-1.6),outline(1.65+chipsize,top),outline(4.5,top+.34)]
        strip=np.stack(layers,1)
        rocks.grid(strip,True)
        ix=rocks.n-1-np.arange(len(t))*len(layers)
        rocks.F.append(tuple(ix[::-1]))
        # Low colonies over the broken ends and down the joints. No uniform border.
        for _ in range(r.integers(1,4)):
            j=int(r.choice([0,n-2,n-1,n+2,len(t)-1,r.integers(len(t))]))
            centre=strip[j,r.integers(3,6)]
            for _ in range(r.integers(6,18)):
                size=r.uniform(.64,3.5)
                oval(cushions,centre+r.normal(0,1,3)*(2.8,1.6,.91),(size,size*.89,.61*size),8,5)
    # Pebbles and the wet moss creeping onto the base of a few stones.
    fleck=np.random.default_rng(8)
    for a in (-2.79,-2.42,-1.51,-.97,-.31,.12):
        for _ in range(fleck.integers(9,21)):
            b=fleck.normal(a,.067);dist=bed_radius(b)+fleck.uniform(-2.,3.7)
            w=fleck.uniform(.83,3.64)
            oval(cushions,ground_point(b,dist,fleck.uniform(.09,3.9)),(1.36*w,w,.81*w),8,5)
    # A few open corollas lie on their sides where they have washed up
    # against the roots. The claw sits below the curved, rain-pressed tip.
    def blown_flower(p,angle,lean):
        side=X*cos(angle)+Y*sin(angle)
        axis=unit(Z-lean*Y+.13*side)
        u,v=axes(axis)
        p=p+.77*Z
        oval(hearts,p,(.65,.61,.35),9,6,frame(axis))
        for j in range(5):
            a=angle+j*tau/5+fleck.normal(0,.081)
            d=u*cos(a)+v*sin(a)
            t=A([.04,.39,.78,.94,1.])[:,None]
            w=A([.05,.34,.39,.25,.07])[:,None]*A([-1.,0.,1.])[None,:]
            blade=p+fleck.uniform(1.85,2.58)*(dots(t)*d+dots(w)*np.cross(axis,d))
            blade+=dots(.16*t+.38*t*t+.41*w*w)*axis
            blade[...,2]=np.maximum(p[2]-.67,blade[...,2])
            petals.grid(blade)
    for a,d in [(-2.84,50),(-2.78,56),(-2.46,58),(-1.97,53),(-1.9,57),
                (-1.51,59),(-.61,54),(-.54,57),(-.43,54),(-.09,52)]:
        p=ground_point(a,d,soil_height(a,d)+.36)
        blown_flower(p,3.*a,fleck.uniform(.3,1.1))
    # Pressed blossoms caught on the uneven upper lips of a few stones.
    # Sample the actual top faces; save only short groups that fit the ledge.
    for index in (9,11,14):
        strip=rocks.V[index].reshape(-1,6,3)
        i=3+(index%4)
        a=strip[i,5];b=strip[i+1,5];c=strip[-6-i,5]
        centre=.46*a+.39*b+.15*c+Z*.27
        u=unit(b-a);v=unit(c-a-u*((c-a)@u))
        for k in range(5):
            h=1.2566*k+fleck.uniform(-.11,.11)
            t=A([.04,.44,.82,1.])[:,None]
            w=A([.05,.35,.37,.075])[:,None]*A([-1.,0.,1.])[None,:]
            petals.grid(centre+fleck.uniform(1.7,2.53)*(dots(t)*(u*cos(h)+v*sin(h))+
                        dots(w)*(v*cos(h)-u*sin(h)))+Z*dots(.17*t*t+.66*w*w))
        oval(hearts,centre,(.58,.53,.35),7,5)
    for _ in range(163):
        a=r.uniform(0,tau);d=r.uniform(24.,81.)
        p=ground_point(a,d,soil_height(a,d)-.19)
        w=r.uniform(.4,2.8)
        oval(chips,p,(w,1.2*w,.72*w),7,5)
    for _ in range(31):
        a=r.uniform(-pi,.38);d=r.uniform(44,77)
        for _ in range(r.integers(3,12)):
            b=a+r.normal(0,.072);q=d+r.normal(0,3.2);w=r.uniform(1.,4.8)
            oval(cushions,ground_point(b,q,soil_height(b,q)),(w,w*.85,w*.48),8,5)
    # A handful of rain-flattened corollas and loose petals. Their contact
    # heights are sampled independently on the undulating soil.
    for a,d,count in [(-2.92,58,6),(-2.26,54,4),(-1.66,61,6),(-1.2,42,2),
                      (-.74,65,6),(-.14,55,5),(-2.37,136,7),(-1.12,123,6),(-.53,119,4),(-2.74,67,7),(-.4,57,8),(-1.44,54,5)]:
        for j in range(count):
            b=a+r.normal(0,.087);q=d+r.normal(0,5.)
            inside=d<90
            centre=ground_point(b,q,0.)
            def touch(xy):
                if not inside:return xy+Z*.19
                x,y=(xy-PEAR)[...,:2].T
                return xy+dots(.28+soil_height(np.arctan2(y/.88,x),np.hypot(x,y/.88)))*Z
            if j==0:oval(hearts,touch(centre),(.66,.62,.41),7,5)
            phase=r.uniform(0,tau)
            for k in range(5 if j==0 or j==3 else 1):
                h=phase+k*tau/5+r.normal(0,.095)
                tip=X*cos(h)+Y*sin(h)
                t=A([.04,.44,.82,1.])[:,None]
                w=A([.05,.35,.37,.075])[:,None]*A([-1.,0.,1.])[None,:]
                length=r.uniform(2.,2.65)
                xy=centre+length*(dots(t)*tip+dots(w)*np.cross(Z,tip))
                petals.grid(touch(xy.reshape(-1,3)).reshape(xy.shape)+dots(.32*t*t+.75*w*w)*Z)
    for b,m,n in [(soil,mud,'树下湿土'),(rocks,edging,'旧石围沿'),(chips,mud,'湿土砾'),
                  (cushions,moss_mat,'石隙青苔'),(petals,wet_petals,'雨打落瓣'),(hearts,throat,'残蕊')]:
        skin(b,m,n)
make_bed()
orchard=root('岸上梨树',(0,0,0))
ORCH=.542
for treepart in (set(S.objects)-before_pear-{orchard}):
    treepart.parent=orchard
orchard.scale=(ORCH,)*3

# Wind load rises sharply above the first fork. Each gust travels from
# right to left, and the thin ends react before the weight of the crown.
def gust(t):
    return (.56+.17*sin(2.81*t+.25)+.078*sin(5.15*t-1.4)
            +.38*exp(-((t-2.39)/.62)**2)+.35*exp(-((t-6.8)/.47)**2))
wood0=np.concatenate(OLD.V).astype('f')
spr0=A([A(o.location)-PEAR for o in TIPS],'f')
def wind_weights(p):
    x,y,z=p.T
    arm=(np.hypot(x+.08*z,y)+.36*z)
    w=(np.clip((z-42)/386,0,1.1)**1.83 +
       .49*ss(72,290,arm)*ss(61,193,z)).astype('f')
    lag=(.0047*x+.004*y+.005*z).astype('f')
    return w,lag,np.sin(lag*4.7),np.cos(lag*4.7)
ww,ws=wind_weights(wood0),wind_weights(spr0)
def drift(p,b,t):
    w,lag,a,c=b
    d=w*(16.+23.*gust(t)+4.6*np.sin(t*3.1+lag)+1.85*(a*cos(6.8*t)+c*sin(6.8*t)))
    q=p.copy()
    q[:,0]-=d+.096*p[:,0]*ss(75,188,p[:,2])
    q[:,1]-=.20*d
    q[:,2]-=d*(.21-.00061*p[:,0])+.91*w*np.sin(4.6*t+lag*3)
    return q
def wind_tree(t):
    move_vertices(TRUNK,drift(wood0,ww,t))
    q=drift(spr0,ws,t)+PEAR
    for o,p in zip(TIPS,q.tolist()):o.location=p

# A folded horizon, then wet bamboo and deciduous crowns beyond the wall.
m=M('暝色 · 云气')
x,y,z=m.xyz('World')
v=m.noise(.0019,(1,1,2.95),6,'World',.64)
high=m.step(m.add(z,m.mul(m.sub(v,.5),623)),270,1230)
sky_c=m.mix(high,(.113,.175,.207),(.039,.068,.101))
sky_gain=m.val('天光',1.)
cloud_blue=m.val('入夜',0.)
sky_c=m.mix(cloud_blue,sky_c,(.64,.83,1.),'MULTIPLY')
sky_mat=m.out(m.n('Emission',{0:sky_c,1:sky_gain}).outputs[0])
sky_mat.cycles.emission_sampling='NONE'
sky_o=mesh([(-4000,3760,-800),(4000,3760,-800),(4000,3760,3000),(-4000,3760,3000)],[(0,1,2,3)],sky_mat)
sky_o.visible_shadow=sky_o.visible_diffuse=False
ridge_light=[]
for k,(yy,h0,slope) in enumerate([(3440,745,-.07),(3170,551,.18),(2900,432,-.07)]):
    r=np.random.default_rng(350+k)
    x=np.linspace(-2000,2000,1230)
    z=h0+fb(x/503,87+k,7)*151+fb(x/48,93+k,4)*16+slope*x
    b=Bag()
    u=np.linspace(0,1,9)[:,None]
    b.grid(np.stack([x+0*u,yy-132*u+0*x,z*(1-u**1.9)-2*u],-1))
    m=M('烟树 '+str(k))
    nv=m.noise(.025,(1.,1.,.36),4,'World')
    c=m.mix(nv,(.008,.019,.024),(.046,.069,.066))
    c=m.mix(.42-.14*k,c,(.098,.172,.212))
    ridge_light.append(m.val('暮气',.73))
    mt=m.out(m.n('Emission',{0:c,1:ridge_light[-1]}).outputs[0])
    mt.cycles.emission_sampling='NONE'
    if k==2:
        for j in range(560):
            xx=r.uniform(-960,960);zz=np.interp(xx,x,z)
            d=r.uniform(12.,48.)
            oval(b,(xx,yy-24.,zz-14.),(d*1.3,d,d*r.uniform(.7,2.3)),8,6)
    b.done(mt,True,'山下树色').visible_shadow=False

# Weathered planks. Grain and checks are on the timber, water stain in
# world space. The joints are tongued, the lower ends are eaten away.
def oldwood(horizontal=False):
    m=M('穿带 · 榆' if horizontal else '门身 · 雨脚')
    x,y,z=m.xyz('World')
    def grain(s,a,d=4,dist=.5):
        return m.noise(s,(a,1,1) if horizontal else (1,1,a),d,dist=dist)
    g=grain(.63,.069,3,.69)
    p=grain(3.2,.063,2,0.)
    l=grain(15,.082,1,0.)
    ch=m.step(m.add(m.mul(g,.66),m.mul(p,.34)),.55,.66)
    b=m.noise(.34,(1,1,.64),2,'World',.12)
    stain=m.step(m.add(z,m.add(m.mul(m.sub(b,.5),9.),m.mul(m.sub(g,.5),4))),7.3,1.2)
    ridge=m.add(m.mul(g,.58),m.add(m.mul(p,.25),m.mul(l,.17)))
    c=m.ramp(ridge,(.30,(.018,.012,.008)),(.45,(.04,.029,.022)),
        (.54,(.093,.071,.05)),(.68,(.18,.144,.101)))
    c=m.mix(m.mul(ch,.84),c,(.008,.0058,.0043))
    edge=m.step(m.add(m.mt('ABSOLUTE',x),m.mul(m.sub(b,.48),5.)),9.35,7.7)
    scuff=m.step(m.add(m.mul(g,.77),m.mul(p,.23)),.43,.68)
    c=m.mix(m.mul(scuff,m.mul(edge,.84)),c,(.24,.183,.124))
    c=m.mix(m.mul(stain,.71),c,(.021,.012,.009))
    c=m.mix(m.mul(m.n('ObjectInfo').outputs['Random'],.28),c,(.51,.54,.56),'MULTIPLY')
    
    # Tangential rings around buried knots and shrinkage checks which
    # fork with the grain. Dark end grain is exposed near the heel.
    knot=m.val('节眼',0.)
    if not horizontal:
        dist=m.n('VectorMath',{0:m.co('World'),1:(-10.41,.16,6.25)},operation='SUBTRACT').outputs[0]
        d=m.n('VectorMath',{0:dist,1:(1.,.61,.58)},operation='MULTIPLY').outputs[0]
        radius=m.n('VectorMath',{0:d},operation='LENGTH').outputs[1]
        rr=m.add(radius,m.mul(m.sub(b,.49),.75))
        knot=m.mul(m.step(rr,1.52,.43),m.step(m.mt('SINE',m.mul(rr,17)),.0,.8))
        c=m.mix(m.mul(.32,knot),c,(.023,.012,.006))
        c=m.mix(m.step(rr,.45,.17),c,(.018,.012,.008))
    c=m.mix(m.mul(.59,m.step(m.add(m.mul(p,.38),m.mul(b,.62)),.55,.68)),c,(.16,.117,.076))
    r=m.sub(m.add(.47,m.mul(l,.26)),m.add(m.mul(stain,.30),m.mul(edge,.124)))
    h=m.sub(m.add(ridge,m.mul(p,.81)),m.add(m.mul(ch,.36),m.mul(knot,.37)))
    return m.out(m.bsdf(c,r,m.bump(h,.57,.127),.31,
        **{'Coat Weight':m.mul(.44,stain),'Coat Roughness':.166,'Coat IOR':1.33}))
ELM=oldwood();CROSS=oldwood(True)
IRON=glaze('锻铁 · 锈蚀',(.018,.014,.011),(.125,.076,.042),3.1,.47,.052,gl=.09)
DARK=plain('卯隙',(.0025,.0015,.0012),(.016,.008,.005),.45,.84,.25,.036)
dr=np.random.default_rng(982)
# The joinery drawing is reduced to a 1.17 m clear opening. Vertical
# dimensions above the foot rail retain the 2.10 m door height.
JOINERY=.705
HALF=9.03*JOINERY
def block_one(mat,c,d,edge,name,pa=None,ang=0):
    b=Bag();b.box((0,0,0),d)
    obj=hang(b.done(mat,False,name),pa)
    obj.location=c;obj.rotation_euler[2]=ang
    if edge:bevel(obj,edge,3)
    return obj

# Small cracks follow the *actual* front face of the board. Water
# gathers on exposed fibres and occasionally breaks away from the heel.
m=M('沿门凝水')
n=m.n('NewGeometry').outputs['Normal']
nz=m.n('SeparateXYZ',{0:n}).outputs[2]
f=m.n('Fresnel',{'IOR':1.333}).outputs[0]
wet=m.n('BsdfGlossy',{'Color':(.62,.73,.79),'Roughness':.067}).outputs[0]
edge=m.mul(m.step(nz,-.27,-.94),m.add(.048,m.mul(.2,f)))
gleam=m.n('Emission',{0:(.48,.687,.87),1:edge}).outputs[0]
drip=m.n('AddShader',{0:m.mixsh(m.add(.13,m.mul(.74,f)),m.n('BsdfTransparent',{0:(.8,.88,.93)}).outputs[0],wet),
                       1:gleam}).outputs[0]
DEW=m.out(drip);DEW.cycles.emission_sampling='NONE'
weather_rng=np.random.default_rng(433)
hangdrops=[]
def checks(P,x0,y0,board,sg):
    cracks,beads=Bag(),Bag()
    r=weather_rng
    points=P[:76]+A([x0,y0,0.])
    def face_at(u,h):
        i=int(u)
        line=(1-u+i)*points[i]+(u-i)*points[i+1]
        return np.stack([np.interp(h,line[:,2],c) for c in line.T],-1)
    for j in range(23):
        start=r.uniform(1.79,10.33)
        size=r.uniform(.42,4.68)*(1.56 if j in (1,7) else 1.)
        q=r.uniform(.1,74.)
        u=np.linspace(0,1,22)
        p=face_at(q,start+size*u)
        p[:,0]+=.029*fb(u*4.8,371+j,3)+.16*u*r.normal()
        p[:,1]-=.012
        width=r.uniform(.009,.036)*np.sin(pi*u)**.71
        cracks.grid(np.stack([p+dots(width)*X,p-dots(width)*X],1))
    for j in range(86):
        q=r.uniform(.11,72.)
        w=r.uniform(.018,.088) if j>9 else r.uniform(.093,.162)
        h=2.37+r.exponential(1.04)
        p=face_at(q,h)
        if j%3==1:p[2]=points[int(q),0,2]+.01
        oval(beads,p,(w,w*.89,w*r.uniform(.93,1.65)),8,6)
    for j in range(18):
        k=r.integers(1,6);a=P[-k,r.integers(1,53)]+A([x0,y0,0.])
        w=r.uniform(.025,.105)
        oval(beads,a,(w*.9,w,w*r.uniform(1.,1.86)),9,6)
    hang(cracks.done(DARK,False,'细裂'),board);skin(beads,DEW,'雨脚碎珠',board)
    for k,phase,period in ((2,.12*sg,1.42+.13*sg),(31,.84+.27*sg,2.57)):
        p=points[k,0].copy()
        b=Bag();oval(b,(0,0,0),(1.,1.,1.),14,11)
        o=skin(b,DEW,'悬滴',board)
        hangdrops.append((o,p,phase,period))
def inrush(t):
    for o,p,ph,period in hangdrops:
        age=(t+ph)%period
        a=max(0.,age-(period-.073))
        w=.071+.108*sqrt(age/period)
        h=w*(1.+.86*e(period-.42,period-.061,age))
        o.scale=(w,w,h)
        o.location=p-Z*(.63*h+.5*GRAV*a*a)
        # Continue the tiny capillary wave after detachment.
        if age<.54:
            pt=o.parent.matrix_world@Vector(p)
            i=int((pt.x+48)*326/96);j=int((pt.y+46)*364/116)
            q=wet0[i-36:i+37,j-33:j+34]
            d=np.hypot(q[:,:,0]-pt.x,q[:,:,1]-pt.y+age*2.)-age*16.
            q[:,:,2]+=.031*e(.54,.03,age)*np.cos(5.9*d)*np.exp(-1.24*d*d)


def door_leaf(sg):
    leaf=root('左扉' if sg<0 else '右扉',(sg*HALF,.06*sg*JOINERY,0))
    leaf.scale=(JOINERY,)*3
    leaf.rotation_euler.z=sg*.067
    # c28, viewed from the reverse. The same three elm boards per leaf.
    widths=np.diff([.25,17.8,32.6,52.6] if sg<0 else [.26,16.7,34.1,52.6])/JOINERY
    y0=0.;run=0.
    for j,w in enumerate(widths):
        thick=dr.uniform(6.91,7.28)
        y0=dr.uniform(-.14,.105)
        foot=dr.uniform(1.68,2.18)
        u=np.linspace(0,1,76 if j<2 else 9)
        h=np.r_[0,.045,.12,.26,.48,.79,np.linspace(1.,5,19),np.linspace(5.32,33,88),45,80,118,160,208/JOINERY]
        # Walk once around a rounded rectangle. Each line follows a fibre.
        q=np.linspace(0,1,9)[1:-1]
        t=np.r_[u,np.ones_like(q),u[::-1],0*q]
        v=np.r_[u*0,q,u*0+1,1-q]
        ii=30+40*j+12*sg
        xw=sg*(t*(w-.049)+.014)
        yy=v*thick
        zz=foot+.09*fb(t*2,ii,4)+.066*fb(t*23,ii+1,4)+.036*dr.normal(0,1,len(t))
        if j==0:
            zz+=.46*(1-t)**9+.26*np.exp(-((t-.185)/.028)**2)
            zz+=.21*np.exp(-((t-.46)/.016)**2)
        score=(.073*fb(.68*t*w,ii+2,4)+.043*fb(t*w*1.8,ii+3,4))[:,None]
        H=h[None,:];T=t[:,None];V=v[:,None]
        weather=(np.exp(-H/.39)*(.12+.14*fb(T*12,ii+7,4))+
                 .038*fb(H*.21+T*1.4,ii+6,4))
        x=xw[:,None]+sg*(.021*fb(H*.32,ii+8)+
                    (1.-2*T)*weather+.047*fb(H*.73+V*1.2,ii+12,4)*
                    (1-T)**12)
        y=yy[:,None]+score+.045*fb(H*.063+T*5.,ii+9,4)+(1.-2*V)*weather
        z=zz[:,None]+H
        B=Bag();P=np.stack([x,y,z],-1)
        if j==0:checks(P,0.,y0,leaf,sg)
        if sg<0:P=P[::-1]
        B.grid(P,True);B.F.extend([tuple(range(0,B.n,len(h)))[::-1],tuple(range(len(h)-1,B.n,len(h)))])
        o=skin(B,ELM,'榆板 · '+str(j),leaf);o.location=(sg*run,y0,0)
        if j:block_one(DARK,(sg*run,1.95,104/JOINERY),(.63,1.1,202/JOINERY),0,'暗榫',leaf)
        run+=w
    # The lower through-rail is mortised into the meeting stile. Nails
    # are forged and then hammered shallow with an irregular square head.
    for zi in (15.8+sg*.61,97./JOINERY,187./JOINERY):
        rr=block_one(CROSS,(sg*(run+2.48)*.5,-1.43,zi),(run-2.48,3.3,7.63),.23,'穿带',leaf)
        rr.rotation_euler.y=.007
        for x1 in (6.46,21.3,35.1,54,69):
            stud=Bag();rad=dr.uniform(.55,.79)
            ax=np.linspace(0,tau,9,endpoint=False)[:,None]+dr.uniform(0,.96)
            rz=rad*A([.76,1.02,.97,.76,.29,.001])[None,:]*dr.uniform(.91,1.06,(9,1))
            zc=zi+dr.uniform(-.39,.39)-sg*x1*.007
            stud.grid(np.stack([sg*x1+rz*np.cos(ax),-2.96-A([0,.18,.32,.45,.58,.61])[None,:]+0*rz,
                                zc+rz*np.sin(ax)],-1),True)
            hang(stud.done(IRON,False,'方钉'),leaf)
    return leaf
LEAVES=[door_leaf(-1),door_leaf(1)]
# The room, the reveals and the deep eave shade the near side.
for sg in (-1,1):
    block_one(ELM,(sg*61.8,4.5,109),(11,17,218),.5,'门柱')
    block_one(wall,(sg*199,5.5,136),(265,22,272),.3,'房墙')
    block_one(ELM,(sg*336,-192,130),(16,414,270),0,'山墙内侧')
block_one(ELM,(0,-394,135),(700,15,270),0,'后壁')
block_one(ELM,(0,-150,234),(698,437,18),0,'檐底')
block_one(CROSS,(0,5.2,220),(181,16,19),.45,'上槛')


# A water surface above and between separate flagstones. The dressed sill
# has a shallow worn hollow down the middle. Its shoulders stand proud.
def stone_surface():
    m=M('湿青石 · 脚窝')
    t=m.noise(.39,d=3,dist=.35)
    k=m.noise(3.1,(1,1,1.6),2,dist=.0)
    f=m.noise(22.,d=1)
    c=m.ramp(m.add(m.mul(t,.61),m.mul(k,.39)),(.25,(.023,.026,.026)),
             (.49,(.095,.096,.082)),(.69,(.23,.217,.171)))
    x,y,z=m.xyz('World')
    damp=m.step(m.add(z,m.mul(m.sub(t,.5),.26)),.73,-.038)
    c=m.mix(m.mul(damp,.69),c,(.009,.019,.017))
    n=m.bump(m.add(t,m.add(m.mul(k,.63),m.mul(f,.24))),.53,.042)
    return m.out(m.bsdf(c,m.sub(.68,m.mul(damp,.32)),n,.33,
        **{'Coat Weight':m.mul(.64,damp),'Coat Roughness':.146,'Coat IOR':1.333}))
FLAG=stone_surface()
def sill_top(x,y):
    return (-.217+.84*ss(1.65,13.8,np.abs(x+1.18+.68*np.sin(.46*y+.11*x)))+
            .084*np.sin(.74*x+np.cos(y*.3))+.055*np.sin(3.58*x-.68*y)+.032*np.cos(5.*y+1.3*x))
x=np.linspace(-90,90,613)[:,None]
y=np.r_[-8.15,-8.13,-8.02,np.linspace(-7.73,8.9,112),9.16,9.35,9.4][None,:]
xx=x+.033*np.sin(2.7*y+x);yy=y+.094*np.cos(.8*x)+.028*np.sin(4*x)
zz=sill_top(xx,yy)-np.maximum(0,np.abs(y-.61)-8.09)**1.85*2.0
zz[:,0]=zz[:,-1]=-9.
gridmesh(np.stack([xx,yy,zz],-1),FLAG,name='磨低的石门限')
for j,(y0,y1) in enumerate([(-55,-8.32),(-109,-55.35),(9.63,48.),(48.51,104.),(104.4,175.)]):
    p=-218.+dr.uniform(-44,0)
    for i in range(8):
        w=dr.uniform(50,88)
        h=dr.uniform(.011,.072) if j>=2 else dr.uniform(-.083,.064)
        a=block_one(FLAG,(p+w/2,(y1+y0)/2,h-3.1),(w-.21,y1-y0,6.2),.19,'院石',ang=dr.uniform(-.0015,.0015))
        a.rotation_euler[0]=dr.uniform(-.002,.002);a.rotation_euler[1]=dr.uniform(-.002,.002)
        p+=w
block_one(stone,(0,-230,-6),(780,249,10),0,'堂地')
# Film of water: the same damp stone and low, broken gloss as in the court.
maps=[]
def puddle(name,near):
    m=M(name);x,y,z=m.xyz('World')
    s=1 if near else .23
    lake=m.noise(.094*s,(1.,1.6,1.),2,'World',.17)
    g=m.noise(1.31*s,(1.,1.3,1.),2,'World',0.)
    a=m.noise(.27*s,(1.42,.78,1.),2,'World',.12);maps.append((m.last,s))
    b=m.noise(.78*s,(.64,1.51,1.),2,'World',.0);maps.append((m.last,s*1.83))
    pool=m.step(m.add(m.mul(lake,.85),m.mul(g,.15)),.30,.55,.18,1.)
    c=m.mix(m.step(g,.25,.76),(.013,.022,.025),(.062,.067,.056))
    h=m.add(a,m.add(m.mul(b,.27),m.mul(g,.087)))
    n=m.bump(h,.47,(.076 if near else .054)/s)
    fr=m.n('Fresnel',{'IOR':1.333,'Normal':n}).outputs[0]
    wet=m.n('BsdfGlossy',{'Color':(.88,.945,.98),'Normal':n,
              'Roughness':m.sub(.158,m.mul(pool,.129))}).outputs[0]
    paver=m.bsdf(c,.50,m.bump(g,.49,.075/s),.14)
    mix=m.mul(m.add(.218,m.mul(fr,.83)),m.add(.65,m.mul(pool,.35)))
    sh=m.mixsh(mix,paver,wet)
    # Resolve the very small pair of lights as two finite-source lobes
    # of the wet specular BRDF. At this grazing angle a path tracer
    # at preview sampling density would only find isolated fireflies.
    # Each footprint uses the azimuth from the camera to its real
    # moving wick. The actual water normal and running wavelets break it.
    ex=m.val('eyeX');ey=m.val('eyeY');ez=m.val('eyeZ')
    reach=m.mt('MAXIMUM',m.sub(y,ey),1.)
    bearing=m.mt('DIVIDE',m.sub(x,ex),reach)
    el=m.mt('DIVIDE',m.sub(ez,z),reach)
    roll=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Normal']}).outputs[0]
    ripples=m.noise(.91*s,(.49,3.14,.2),2,'World',.15)
    maps.append((m.last,s*.7))
    skew=m.add(m.mul(m.sub(b,.5),.022),m.add(m.mul(m.sub(ripples,.5),.016),m.mul(roll,.061)))
    silver=m.add(m.mul(ripples,.64),m.add(m.mul(a,.21),m.mul(g,.15)))
    catch=m.add(.005,m.mul(m.step(silver,.464,.617),1.035))
    raking=m.add(.23,m.mul(.77,m.step(m.mt('ABSOLUTE',m.sub(el,.058)),.155,.012)))
    tide=m.mul(m.step(y,-3.1,1.1),m.step(y,958.,174.))
    filmval=m.mul(catch,m.mul(tide,raking))
    lit=0.
    for j in range(2):
        az=m.val('beam'+str(j))
        spill=m.val('flux'+str(j))
        err=m.mt('ABSOLUTE',m.add(m.sub(bearing,az),skew))
        lens=m.add(m.mul(.586,m.step(err,.00642,.00016)),m.mul(.039,m.step(err,.012,.0038)))
        lit=m.add(lit,m.mul(spill,m.mul(lens,filmval)))
    spec=m.n('Emission',{0:(1.,.484,.181),1:lit}).outputs[0]
    sh=m.n('AddShader',{0:sh,1:spec}).outputs[0]
    return m.out(sh if near else air(m,sh,FOG,.000078))
NEAR=puddle('过槛水',True);POOLS=puddle('院中水',False)
NEAR.cycles.emission_sampling=POOLS.cycles.emission_sampling='NONE'
def film(x,y,mat,z,name):
    x,y=np.meshgrid(x,y,indexing='ij')
    p=np.stack([x,y,x*0+z],-1).astype('f')
    if y.max()>1500:
        i,j=np.nonzero(bed_dist(x[:-1,:-1]/ORCH,y[:-1,:-1]/ORCH)>-14)
        w=y.shape[1]
        obj=mesh(p,(i*w+j)[:,None]+A([0,w,w+1,1]),mat,True,name=name)
    else:obj=gridmesh(p,mat,name=name)
    return p,obj
wet0,wetobj=film(np.linspace(-48,48,327),np.linspace(-46,70,365),NEAR,.078,'浅濑')
wet1,waterobj=film(np.linspace(-256,256,286),np.linspace(70,530,284),POOLS,.11,'檐前水')
wet2,farobj=film(np.linspace(-940,992,261),np.linspace(530,2030,241),POOLS,.11,'庭水')
water_x=wet0[:,:,0].copy()
water_y=wet0[:,:,1].copy()
flow_amp=ss(-28.,5.,water_y)*ss(15.,53.,water_y)+.21
phase0=.57*water_y+.23*water_x+np.sin(water_x*.85-water_y*.17)
phase1=water_y*1.7+.51*water_x
phase2=water_x*1.8+.19*water_y
water_height=.073+.029*ss(-9,7,water_y)
def stream(t):
    for mp,s in maps:mp.inputs['Location'].default_value=(.91*s*t,3.34*s*t,t*.22)
    wet0[:,:,2]=water_height+flow_amp*(.017*np.sin(phase0+3.3*t)
                +.008*np.sin(phase1+6.8*t)+.006*np.cos(phase2+1.5*t))
    inrush(t)
    wavelet(t)



# Integrate the travel of each drop over the open shutter. The width
# and the fade along the trail are evaluated before lens sampling.
def sq(m,x):return m.mul(x,x)
m=M('背光风雨')
u,v,_=m.xyz('UV')
cross=m.sub(1.,sq(m,m.sub(m.mul(u,2.),1.)))
trail=m.mul(m.step(v,0,.16),m.step(v,1.,.76))
gl=m.n('Attribute',attribute_name='glint').outputs['Fac']
raingain=m.val('雨势',1.)
g=m.mul(m.mul(cross,trail),m.mul(gl,raingain))
x,y,z=m.xyz('World')
sh=m.n('Emission',{0:(.55,.79,1.),1:g}).outputs[0]

RAINMAT=m.out(m.n('AddShader',{0:m.n('BsdfTransparent').outputs[0],1:sh}).outputs[0])
RAINMAT.cycles.emission_sampling='NONE'
def streaks(count,glint,name):
    ix=4*np.arange(count)[:,None];F=ix+np.arange(4)
    uv=np.tile(A([[0,0],[1,0],[1,1],[0,1]]),(count,1))
    o=mesh(np.zeros((count*4,3)),F,RAINMAT,False,uv,name)
    a=o.data.attributes.new(name='glint',type='FLOAT',domain='POINT')
    a.data.foreach_set('value',np.repeat(np.broadcast_to(glint,(count,)),4).astype('f'))
    o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
    o.visible_volume_scatter=o.visible_shadow=False
    return o
def ribbons(start,end,width):
    d=end-start
    w=dots(width)*unit(np.stack([-d[:,2],np.zeros(len(start)),d[:,0]],1))
    return np.stack([start-w,start+w,end+w,end-w],1)
class Shower:
    def __init__(self,y0,y1,count,strength,width,seed):
        r=np.random.default_rng(seed)
        self.y=r.uniform(y0,y1,count)
        self.w=(self.y+40)*(.95 if y0<121 else .74)
        self.h=(self.y+40)*.51+27
        self.az,self.phase=r.uniform(0,1,(2,count))
        self.vz=r.uniform(388,704,count)
        self.vx=-self.vz*r.normal(.207,.048,count)
        self.size=r.uniform(*width,count)
        gain=strength*(.28+1.17*r.random(count)**2)*(503/self.vz)
        self.obj=streaks(count,gain,'斜雨')
    def update(self,t):
        dx=self.vx*(t+.085*sin(2.81*t)+.028*sin(4.6*t+1))
        z=self.phase*self.h-self.vz*t
        n=np.floor(z/self.h)
        x=(self.az*self.w+dx-n*.382*self.w)%self.w-self.w*.43
        z=z-n*self.h-6
        vx=self.vx*(1.+.239*cos(2.81*t)+.129*cos(4.6*t+1))
        d=SHUTTER/(2*FPS)*np.stack([vx,-.058*self.vz,-self.vz],1)
        p=np.stack([x,self.y,z],1)
        a,b=p-d,p+d
        b[:,2]=np.maximum(.10,b[:,2])
        move_vertices(self.obj,ribbons(a,b,self.size*ss(.08,3.,a[:,2])))
RAIN=[Shower(49,138,148,.32,(.033,.080),310),Shower(138,351,248,.50,(.049,.114),311),
      Shower(351,783,442,.65,(.081,.186),312),Shower(783,1450,724,.55,(.109,.227),313),
      Shower(1450,1930,643,.57,(.127,.262),314)]

# Short local wave packets, independent timing and position for each strike.
# Scale the drop crown, then advance the detached beads ballistically.
m=M('檐滴溅起')
rim=m.n('LayerWeight').outputs['Facing']
foam=m.n('Emission',{0:(.37,.66,.86),1:m.add(.061,m.mul(.19,rim))}).outputs[0]
FOAM=m.out(m.n('AddShader',{0:foam,1:m.bsdf((.081,.124,.163),.14,spec=.48)}).outputs[0])
FOAM.cycles.emission_sampling='NONE'
class Hits:
    def __init__(self,grid,obj,n,seed,zone,k=1.):
        self.p,self.obj=grid,obj
        self.k=k
        x=grid[:,0,0];y=grid[0,:,1]
        r=np.random.default_rng(seed)
        self.age=r.uniform(.0,.95,n)
        self.period=r.uniform(.48,1.3,n)
        self.dx=r.uniform(-12.,-3.,n)
        self.size=r.uniform(.52,1.14,n)*k
        self.speed=r.uniform(17.,27.,n)
        self.id=np.arange(n)
        count=3+int(N/FPS/.48)
        dx,dy=x[1]-x[0],y[1]-y[0]
        e=int(13*k/dx);f=int(13*k/dy)
        a,b=np.mgrid[-e:e+1,-f:f+1]
        dist=np.hypot(a*dx,b*dy)
        mask=dist<13*k
        self.offset=(a[mask]*len(y)+b[mask])[None]
        d=dist[mask][None]/k-np.arange(323)[:,None]/20.
        self.profile=(.113*np.sin(d*2.26-.11*d*d)*np.exp(-.27*(d+.84)**2)).astype('f')
        v=r.uniform(*zone,(count,n));u=(v+38)*r.uniform(-.29,.39,(count,n))
        i=np.clip(np.rint((u-x[0])/dx).astype(int),e+2,len(x)-e-3)
        j=np.clip(np.rint((v-y[0])/dy).astype(int),f+2,len(y)-f-3)
        self.centres=grid[i,j].copy();self.origin=i*len(y)+j
        b=Bag();self.n=n
        self.angle=np.linspace(0,tau,12,endpoint=False)[None,:,None]+r.uniform(0,6,(n,1,1))
        for i in range(n):
            b.grid(np.zeros((12,3,3)),True)
            for j in range(4):b.grid(np.zeros((5,4,3)),True)
        self.drops=skin(b,FOAM,'落地碎珠');self.drops.visible_shadow=False
        self.bead=uvball(5,4)[None,None]
        self.v=r.uniform(-22.,22.,(n,4,3));self.v[:,:,2]=r.uniform(28.,63.,(n,4))
    def at(self,t):
        p=self.p
        dt=t+self.age
        age=dt%self.period
        ix=((dt//self.period).astype(int),self.id)
        cent=self.centres[ix]
        radius=age*self.speed
        alive=radius<12.
        strength=self.size*ss(.0,.041,age)*ss(12.,3.,radius)
        h=self.profile[np.rint(20.*radius[alive]).astype(int)]*strength[alive,None]
        idx=self.origin[ix][alive,None]+self.offset
        surface=p[:,:,2]
        surface+=np.bincount(idx.ravel(),weights=h.ravel(),minlength=surface.size).reshape(surface.shape)
        if self.obj is wetobj:move_vertices(self.obj,p)
        r=age[:,None,None]
        ph=self.angle;rad=self.size[:,None,None]*(.27+10.*r)*A([.44,.83,1.])
        hi=(.08+35*r-.5*GRAV*r*r)*(1+.32*np.sin(5*ph)+.23*np.cos(3*ph))*A([0.,.74,1.])
        c=cent[:,None,None]+dots(rad*np.cos(ph))*X+dots(rad*np.sin(ph))*Y+dots(hi-.057)*Z
        c[age>.09]=cent[age>.09,None,None]-1.0*Z
        q=cent[:,None]+self.v*age[:,None,None]-Z*dots(.5*GRAV*age[:,None]**2)
        q[q[:,:,2]<-.14]=-Z
        beads=q[:,:,None,None]+self.bead*A([.085,.095,.128])*self.size[:,None,None,None,None]
        move_vertices(self.drops,np.concatenate([c.reshape(self.n,-1,3),beads.reshape(self.n,-1,3)],1))
hits1=Hits(wet0,wetobj,20,478,(30.,62.),.80)
hits2=Hits(wet1,waterobj,103,491,(95.,450.),1.55)
def storm(t):
    for band in RAIN:band.update(t)
    raingain.default_value=.554-.12*e(3.,7.6,t)
    wet1[:,:,2]=.11
    hits1.at(t);hits2.at(t)



# Blown-in pear petals. Their ribs cup just above the water line. A
# cluster trails a soaked calyx, with two of the five petals torn short.
m=M('落梨 · 透湿的白')
noise=m.noise(2.3,d=4,dist=.34)
c=m.ramp(noise,(.26,(.246,.278,.237)),(.67,(.66,.70,.651)))
p=m.bsdf(c,.30,m.bump(noise,.37,.018),.34,**{'Coat Weight':.34,'Coat Roughness':.128})
PETAL=m.out(m.mixsh(.28,p,m.n('BsdfTranslucent',{'Color':c}).outputs[0]))
pr=np.random.default_rng(378)
def petal_mesh(index,bloom=False):
    bag=Bag()
    for j in range(5 if bloom else 1):
        ang=j*tau/5+pr.normal(0,.12)
        l=pr.uniform(1.81,2.46)*(.61 if bloom and j in (0,3) else 1.)
        u=np.linspace(.002,.999,18)[:,None];v=np.linspace(-1,1,11)[None,:]
        a=l*(u-.056*v*v*u**3+.022*np.sin(u*7.+index)*v)
        w=l*(.37+.08*u)*np.sin(pi*u**1.41)**.61*v
        z=(.008+.034*np.sin(u*5+index*.27)+.13*u**3+.079*v*v*u+
           .096*v*np.sin(4*u+index)+.089*np.sin(6.*v+index)*u**4)
        if bloom:z+=.054+.064*np.sin(1.+ang)*u
        bag.grid(np.stack([a*cos(ang)-w*sin(ang),a*sin(ang)+w*cos(ang),z],-1))
    o=skin(bag,PETAL,'揉湿花瓣');o.hide_render=True
    return o.data
PET=[petal_mesh(i) for i in range(7)]+[petal_mesh(7,True)]
# One petal is in the moving pool of light. Loose scraps wash up to the
# outer lip, but they are carried along the downstream gutter.
floaters=[]
for i,(x,y,v,angle,kind) in enumerate([
       (-4.89,10.8,.87,1.3,1),(3.2,24.7,1.54,-.25,7),
       (-2.8,36.,3.96,-2.,3),(-5.4,21.,2.21,-1.14,6),(-3.7,27.7,2.7,.94,1),
       (6.7,37.6,3.45,.33,2),(1.4,48.,3.44,-1.9,5)]):
    obj=put(PET[kind],(x,y,.14),angle,pr.uniform(.52,.72))
    floaters.append((obj,x,y,v,angle,pr.uniform(0,tau)))
    if kind==7:
        b=Bag();oval(b,(0,0,.127),(.34,.33,.166),10,6)
        b.tube([(0,0,.14),(-.23,-.38,.12),(-.54,-.55,.06)],(.105,.054,.036),6)
        skin(b,throat,'花心',obj)
for j in range(164):
    y=pr.uniform(51,1020);x=pr.uniform(-.38,.41)*y
    put(PET[pr.integers(0,8)],(x,y,.146),pr.uniform(-pi,pi),pr.uniform(.72,1.22))
def petals(t):
    for o,x,y,v,a,phase in floaters:
        q=v*(t+.066*sin(2.76*t+phase)+.16*sin(1.21*t))
        yy=y-q
        xx=x+.41*sin(phase+.35*q)+.16*sin(.174*q+2*phase)
        z=.107+.029*e(-9,7,yy)+.014*sin(.54*yy+3.26*t+.17*xx)
        if -8.2<yy<9.4:z=max(z,float(sill_top(xx,yy))+.023)
        o.location=(xx,yy,z)
        o.rotation_euler=(.037*sin(2.3*t+phase),.021*cos(.23*q+phase),a+.31*sin(phase+.45*q)+.084*q*cos(phase))
# A 15 mm pear petal with a fine cleft in the distal edge.
# The lower third just clings to the meniscus, the two lips curl clear.
def last_petal():
    m=M('槛内 · 一瓣')
    u,v,_=m.xyz('UV')
    wash=m.noise(2.1,d=4,dist=.43)
    rib=m.mt('ABSOLUTE',m.mt('SINE',m.add(m.mul(v,26.),m.mul(wash,1.32))))
    t=m.add(m.mul(wash,.42),m.mul(u,.47))
    c=m.ramp(t,(.13,(.186,.195,.112)),(.38,(.565,.626,.562)),(.72,(.83,.854,.799)))
    c=m.mix(m.mul(.096,rib),c,(.36,.391,.32))
    light_=m.val('掠过')
    edge=m.step(m.mt('ABSOLUTE',m.sub(v,.5)),.29,.5,.28,1.)
    p=m.bsdf(c,.38,m.bump(m.add(m.mul(rib,.14),wash),.32,.009),.31,
          **{'Coat Weight':.29,'Coat Roughness':.16})
    ivory=m.n('Emission',{0:(.407,.545,.606),1:m.mul(.086,m.add(.59,m.mul(edge,.72)))}).outputs[0]
    warmth=m.n('Emission',{0:(1.,.55,.24),1:m.mul(light_,m.add(.104,m.mul(edge,.71)))}).outputs[0]
    # Thin, translucent bloom, the lip carries a meniscus.
    p=m.mixsh(.39,p,m.n('BsdfTranslucent',{'Color':c}).outputs[0])
    p=m.mixsh(m.add(.16,m.mul(edge,.105)),p,m.n('BsdfTransparent').outputs[0])
    base=m.n('AddShader',{0:p,1:ivory}).outputs[0]
    mat=m.out(m.n('AddShader',{0:base,1:warmth}).outputs[0])
    mat.cycles.emission_sampling='NONE'
    s,v=np.meshgrid(np.linspace(0,1,35),np.linspace(-1.,1.,25),indexing='ij')
    w=(.013+.48*np.sin(pi*.997*s**1.22)**.61)*v
    x=1.538*(s-.53-.048*s**6*np.exp(-62*(v+.18)**2)-.033*v*v*s**3+.045*w*s)
    y=w+.115*np.sin(s*4)
    z=(.012+.125*s**3+.131*np.sin(6*s-.9)*w+.29*w*w+.128*s*w-.081*s*s*v
       +.059*np.sin(v*6+s)*s**3+.041*(.7+.4*v)*s*np.cos(9*s+v))
    z=np.maximum(.52*z,.005)
    return gridmesh(np.stack([x,y,z],-1),mat,np.stack([s,(v+1)*.5],-1),name='梨瓣 · 留在门内'),light_
white,glint=last_petal()
# Other petals hugged by wet stone, outside both strips of light.
for k,x,y,phi,sz in ((0,-5.12,1.76,-2.19,.565),(2,3.07,4.65,-.91,.507),(4,4.47,.16,1.08,.468)):
    z=max(.098,float(sill_top(x,y))+.008)
    put(PET[k],(x,y,z),phi,sz)

# -------------------------------------------------------------------------
# A flooded landing. The two leaves in the foreground belong to the
# house; the opening between the returns of the wall leads down to water.
# The edge of the last stone is intermittently submerged by the runoff.
reed_mat=leafy('汀草',(.018,.041,.025),(.107,.144,.071),.28,.33,.69,.00024)
reed_culm=plain('旧芦',(.047,.044,.03),(.182,.162,.101),.32,.65,.32,.062,fog=(FOG,.00021))
bank_rng=np.random.default_rng(689)
# A brighter low layer of rain behind the boat picks out the roofline.
def mist_bank():
    m=M('隔水雨烟')
    x,y,z=m.xyz('World')
    cloud=m.noise(.0056,(1.,1.,2.1),4,'World',.32)
    sheet=m.step(m.add(z,m.mul(m.sub(cloud,.5),116)),57,352,1.,.0)
    v=m.mix(cloud,(.040,.068,.078),(.113,.163,.175))
    mist=m.out(m.mixsh(sheet,m.n('BsdfTransparent').outputs[0],m.n('Emission',{0:v,1:.88}).outputs[0]))
    mist.cycles.emission_sampling='NONE'
    o=mesh([(-1800,1752,-6),(1800,1752,-6),(1800,1752,450),(-1800,1752,450)],[(0,1,2,3)],mist,name='水气')
    o.visible_shadow=o.visible_diffuse=False
mist_bank()
def other_side():
    m=M('隔岸 · 雨脚')
    rough=m.noise(.062,(.53,1.,1.),3,'World',.52)
    c=m.mix(rough,(.026,.042,.045),(.071,.115,.124))
    mt=m.out(m.n('Emission',{0:c,1:.78}).outputs[0])
    mt.cycles.emission_sampling='NONE'
    b=Bag()
    b.box((0.,1608.,7.),(2600.,23.,25.))
    r=np.random.default_rng(2217)
    for i in range(87):
        x=r.uniform(-512.,516.);z=r.uniform(1.,28.)
        b.box((x,1605.,z*.382),(r.uniform(16.,60.),16.,z))
        for j in range(4):
            p=x+r.uniform(-3.,13.)
            b.tube([(p,1594.,13.),(p-3.,1594.,z+12.),(p-6.,1594.,z+r.uniform(12.,31.))],(.93,.65,.21),4)
    skin(b,mt,'对岸芦线')
other_side()
bank_parts=set(S.objects)
def landing():
    rng=bank_rng
    for edge,side in ((-295.,-1),(62.85,1)):
        y=1224.+(317.-edge)*.035
        block_one(stone,(edge,y-7,12.4),(24,37,31.),1.43,'埠头 · 踏石')
        block_one(post,(edge,y-5,94.),(17.,23.,135),.71,'水门 · 旧柱')
        block_one(lintel,(edge,y-8,153.),(22,38,12.),.87,'水门 · 梁头')
        block_one(lintel,(edge+side*9,y-4,147.),(30,30,6.),.61,'斗口')
    # Mooring piles on the channel side of the steps.
    # Seams and wet rope follow the top of each pile.
    twine=plain('旧缆',(.038,.034,.021),(.148,.119,.072),.53,.56,.39,.12,fog=(FOG,.00021))
    for x0,y0,hh,rad in ((-139.,1258.,109.,6.7),(59.,1261.,98.,10.2)):
        b=Bag();b.tube([(x0,y0,-34),(x0,y0,hh*.42),(x0+1.4,y0+.86,hh)],(rad*1.1,rad,rad*.92),13,True)
        b.done(post,True,'湿木缆柱')
        b=Bag();a=np.linspace(0,7.9*pi,96)
        b.tube(np.stack([x0+1.1+rad*np.cos(a),y0+.49+rad*np.sin(a),hh-19.+a*.52+.42*np.sin(a)],1),1.78,6)
        b.done(twine,True,'旧缆三匝')
    x=-490.
    while x<788.:
        w=rng.uniform(31.,69.);h=rng.uniform(8.,16.)
        if -155<x+w/2<58:h*=.28
        block_one(stone,(x+w/2,1247.-.038*x,h-20),(w-.53,33.,40.),1.7,'驳岸石',ang=rng.uniform(-.055,.011))
        x+=w
    # Flagstones descend towards the channel. There is no sill across
    # its centre high enough to interrupt a grazing ray to the lamps.
    for i in range(3):
        block_one(FLAG,(-19,1241+21*i,-1.82-i*8),(155,21.,13.),1.04,'没水船阶')
    for x in (-165.,-188.,77.,109.,-212.,225.):
        y=1213.-.033*x
        for j in range(4):
            r=rng.uniform(3,7)
            block_one(stone,(x+rng.uniform(-31.,29.),y-13+rng.uniform(-4.,7.),r*.29),(r*3.6,r*2.,r*1.4),.86,'断石',ang=rng.uniform(-.41,.31))
    for x,y,num,ht in [(-118,1203,25,61.),(64,1207,29,78.),(-142,1206,28,82.),
                        (-210,1205,18,55.),(260,1181,18,52.),(157,1192,23,43.),(-106,1252,12,34.)]:
        le,st=Bag(),Bag()
        for j in range(num):
            base=A([x+rng.normal(0.,11.),y+rng.normal(0.,6.),-.2])
            h=ht*rng.uniform(.31,1.)
            top=base+h*Z+X*rng.normal(-.23,.27)*h+Y*rng.normal(0.,.13)*h
            t=np.linspace(0,1,9)
            line=cub(base,base+Z*h*.54,top-Z*h*.39+X*5,top,t)
            st.tube(line,np.linspace(.32,.09,9),4)
            side=rng.choice([-1.,1.])
            for k in (2,4,5):
                end=line[k]+X*side*rng.uniform(.14,.31)*h+Z*h*rng.uniform(.08,.32)
                p=cub(line[k],line[k]+Z*h*.17,end+Z*h*.16,end,t)
                w=(.15+np.sin(pi*t)**.62)*rng.uniform(.47,1.81)
                le.grid(np.stack([p+X*dots(w),p+Y*dots(w)*.77,p-X*dots(w)],1))
                side*=-1
        skin(le,reed_mat,'雨芦');skin(st,reed_culm,'芦梗')
    # Woven revetment screen. The wet upper lashings are irregular.
    rr=Bag();tie=Bag()
    def slope(x):
        return float(np.interp(x,[-187.,-164.,-127.,-111.,-83.,-72.],[43.,108.,108.,100.,71.,66.]))
    for x0 in np.linspace(-184,-74,89):
        h=slope(x0)+rng.uniform(.0,3.9)
        x=x0+rng.uniform(-.22,.22)
        y=1214.+rng.uniform(-.83,.91)
        rr.tube([(x,y,4.),(x+.97,y+.26,h*.48),(x+rng.uniform(-.23,.82),y+.48,h)],(1.08,.98,.96),5)
    for x0 in (-163.,-130.,-108.,-79.):
        hh=slope(x0)+5.2
        rr.tube([(x0,1210.,0.),(x0+.13,1209.,hh*.7),(x0-.036,1209.,hh)],(4.45,4.31,4.08),8,True)
    t=np.linspace(-181.,-74.,57)
    for j in range(3):
        tie.tube(np.stack([t,1206.+.43*np.sin(t*.6),[slope(i)-6.-18.*j for i in t]],1),1.19,6)
    skin(rr,post,'零落芦障')
    skin(tie,twine,'障上缆绳')
    for j in range(42):
        x=rng.uniform(-188.,-87.)
        y=rng.uniform(1193.,1207.)
        h=np.clip((-x-26.)*.90,0.,101.)*rng.uniform(.56,1.17)
        st=Bag();le=Bag()
        base=A([x,y,.0])
        top=base+h*Z+h*X*rng.uniform(-.23,.07)
        st.tube([base,base+(top-base)*.65+X*2,top],(.43,.37,.12),5)
        for side in [-1.,1.]:
            p=base+(top-base)*rng.uniform(.44,.79)
            q=p+X*side*rng.uniform(4,19)+Z*rng.uniform(7.,32.)
            t=np.linspace(0,1,10)
            arc=cub(p,p+Z*10.,q+Z*4.,q,t)
            ewide=dots(.1+np.sin(t*pi)**.81)*X*1.35
            le.grid(np.stack([arc-ewide,arc+Y*.67,arc+ewide],1))
        skin(le,reed_mat,'碧芦');skin(st,reed_culm,'雨苇')
landing()
land=root('临水埠头',(0,0,0))
for item in set(S.objects)-bank_parts-{land}:
    if item.parent is None:item.parent=land
land.scale=(DEEP,)*3
# c12's 5.60 m boat, in its original metre coordinates. Keep the
# camber and lap of each strake and the black woven mat. One length
# of the near skirt is reefed up to expose a gauze covered bay.
FERRY=root('离舟 · 复过',(0.,0.,.10))
FERRY.scale=(100.,)*3
def ferry():
    def aboard(o):
        return hang(o,FERRY)
    boat_fog=(FOG,.000147,.29,71.)
    hullm=wood('hull',(.020,.017,.015),(.088,.068,.052),0,5,.30,.8,(.150,.122,.095),fog=boat_fog);HX0,HX1,HWD,HTOP=-1.35,1.25,.66,1.27
    hb=lambda u:.70*np.clip(1-np.abs(u)**2.7,0,1)**.72;she=lambda u:.27+np.where(u<0,.24,.36)*np.abs(u)**2.6;B=Bag();u=np.linspace(-.955,.965,80)
    for sg in(-1,1):
        for k in range(4):                                       # strakes, each lapping the one below
            q=np.linspace(k/4,(k+1)/4+.03,5);U,Q=np.meshgrid(u,q,indexing='ij');b=hb(U)*(1-.42*Q**1.8)+.010*(1-(Q*4-k));z=she(U)*(1-Q)-.24*Q*(1-np.abs(U)**3);B.grid(np.stack([U*2.8,sg*b,z],-1))
        B.tube(np.stack([u*2.82,sg*(hb(u)+.012),she(u)+.012],1),.024,10)
    for ue in(-.955,.965):                                       # the ends are closed with a board
        q=np.linspace(0,1.0,12);b=hb(np.array(ue))*(1-.42*q**1.8)+.004;z=she(np.array(ue))*(1-q)-.24*q*(1-abs(ue)**3)+.0;B.add([(ue*2.8,b_,z_) for b_,z_ in zip(b,z)]+[(ue*2.8,-b_,z_) for b_,z_ in zip(b[::-1],z[::-1])],[tuple(range(24))])
    B.tube([(-2.12,.16,.60),(-2.62,.20,.475),(-3.25,.25,.20),(-3.70,.29,-.04)],np.array([.015,.019,.021,.018]),10);B.tube([(-3.55,.28,.04),(-3.9,.31,-.14),(-4.4,.35,-.38)],np.array([.024,.050,.040]),10)          # the sculling oar, shipped over the stern
    for x in(-2.60,2.60):B.box((x,0,float(she(np.array(x/2.8)))-.012),(.09,.36 if x<0 else .28,.045))
    B.box((0,0,.055),(3.0,.94,.030));HO=B.done(hullm,True,'离舟 · 搭接舷板');BOAT=[HO]
    m=M('weave');U_,V_2,_=m.n('SeparateXYZ',{0:m.co('UV')}).outputs;pu,pv=m.mul(U_,2.6/.021),m.mul(V_2,2.75/.021);par=m.mt('MODULO',m.add(m.mt('FLOOR',pu),m.mt('FLOOR',pv)),2.);fu,fv=m.mt('FRACT',pu),m.mt('FRACT',pv);su=m.mt('SINE',m.mul(fu,math.pi));sv=m.mt('SINE',m.mul(fv,math.pi))
    over=m.add(m.mul(par,m.mul(su,m.add(.55,m.mul(sv,.45)))),m.mul(m.sub(1.,par),m.mul(sv,m.add(.55,m.mul(su,.45)))));age=m.noise(2.2,d=4);fine=m.noise(60,d=5);c=m.ramp(m.add(m.mul(age,.5),m.add(m.mul(over,.28),m.mul(fine,.22))),(.30,(.012,.011,.010)),(.55,(.052,.045,.037)),(.75,(.120,.104,.082)));wv=m.step(over,.02,.16)
    s=m.bsdf(m.mix(wv,(.002,.002,.002),c),m.sub(.54,m.mul(age,.23)),m.bump(m.add(over,m.mul(fine,.25)),.85,.004),.42)
    # A cool, braided glint on the curved outer shoulder.
    a1=m.mt('SINE',m.mul(V_2,pi))
    shine=m.mul(m.step(a1,.48,.995),m.add(.36,m.mul(over,.8)))
    s=m.n('AddShader',{0:s,1:m.n('Emission',{0:(.047,.078,.091),1:shine}).outputs[0]}).outputs[0]
    HOODM=m.out(air(m,s,*boat_fog));HOODM.cycles.emission_sampling='NONE'
    def arch(a,k=0.):r=1+k;return HWD*np.cos(a)*r*np.where(np.abs(np.cos(a))>0,1,1),.30+(HTOP-.30)*np.sin(a)**.86*r
    for o in BOAT:aboard(o)
    # Along the waterline a slightly paler, polished rubbing strake.
    rubbing=Bag()
    for sg in (-1.,1.):
        rubbing.tube(np.stack([u*2.82,sg*(hb(u)+.011),she(u)-.012],1),.015,8)
    aboard(rubbing.done(wood('舷上一痕',(.081,.067,.042),(.21,.168,.127),0,7,.27,.42,fog=boat_fog),True,'湿舷'))
    m=M('湿舷上一线天光')
    linegain=m.step(m.noise(2.34,(1,2,2),3),.24,.61,.37,1.)
    line=m.out(air(m,m.n('Emission',{0:(.148,.193,.181),1:linegain}).outputs[0],*boat_fog))
    line.cycles.emission_sampling='NONE'
    accent=Bag()
    accent.tube(np.stack([u*2.82,hb(u)+.029,she(u)+.022],1),.0088,7)
    accent.tube([(-2.1,.17,.602),(-2.62,.21,.486),(-3.25,.26,.21),(-3.596,.30,.03)],.005,6)
    aboard(accent.done(line,True,'水脚银边'))
    # The two folds meet around the aft quarter. The open end is
    # behind the stern light, with a tapered side flap tied up along
    # one bamboo rib. Neither opening is circular in elevation.
    bam=wood('篷 · 弯篾',(.055,.039,.018),(.224,.157,.082),0,12,.33,.5,fog=boat_fog)
    rib=Bag()
    for x in (HX0,HX0+.054,-.286,.19,.69,1.18,HX1):
        a=np.linspace(.0001,pi-.0001,52)
        y_,z_=arch(a,.022)
        rib.tube(np.stack([0*a+x,y_,z_],1),.012 if x==HX0+.054 else .017,8)
    # Closed long slope toward the bow, lifted mat edge along
    # the side of the short, slant-cut gauze section at the stern.
    for left,right,reef in [(HX0,-.286,True),(-.286,HX1,False)]:
        xx,vv=np.meshgrid(np.linspace(left,right,63),np.linspace(0.,1.,39),indexing='ij')
        low=(1.12-.46*((xx-left)/(right-left))**1.9) if reef else .0001
        aa=low+(pi-.0001-low)*vv
        yy,zz=arch(aa)
        sag=.011*np.sin((xx-HX0)/.65*pi)**2
        skin_=np.stack([xx,yy*(1-sag),zz-sag],-1)
        aboard(gridmesh(skin_,HOODM,np.stack([(xx-HX0)/2.6,aa/pi],-1),name='黑篾雨篷'))
        rib.tube(skin_[:,0,:]+(0,.006,-.004),.026 if reef else .015,9,True)
    for angle in (1.16,1.58,2.53):
        y_,z_=arch(angle,.025)
        rib.tube([(HX0-.02,float(y_),float(z_)),(HX1+.02,float(y_),float(z_))],.012,8)
    rib.tube([(-1.324,.27,1.095),(-.87,.34,1.073),(-.284,.45,.882)],.019,9)
    # One short stern staff lashed to the gunwale. Its yard extends
    # aft, over the exposed deck, clear of the mat and gauze.
    rib.tube([(-1.427,.473,.304),(-1.442,.45,.915),(-1.43,.441,1.43)],(.031,.026,.024),9,True)
    rib.tube([(-1.34,.434,1.349),(-1.46,.44,1.36),(-1.78,.463,1.393),(-2.075,.47,1.422)],(.024,.025,.023,.021),9,True)
    rib.tube([(-1.437,.447,1.096),(-1.58,.455,1.258),(-1.717,.464,1.39)],.012,6)
    rib.tube([(-1.438,.449,.788),(-1.18,.575,.319)],.013,7)
    for zz in (.362,.392,.418,1.32,1.341,1.365,1.381):
        ang=np.linspace(0,tau,17)
        rib.tube(np.stack([-1.435+.034*np.cos(ang),.449+.034*np.sin(ang),zz+ang*.001],1),.0067,5)
    aboard(rib.done(bam,True,'篷弓与艄灯杆'))
    # A diffusing surface along the aft side of the bay. Two soft umbrae
    # on the linen, with separate head inclinations and low shoulders.
    # Evaluate in cloth coordinates; no visible figures, no faces.
    m=M('半幅旧纱 · 并影')
    x,y,z=m.xyz()
    x=m.add(x,.922)
    def oval_shadow(x0,z0,rx,rz,tilt=0):
        u=m.sub(x,x0);v=m.sub(z,z0)
        u=m.add(u,m.mul(v,tilt))
        d=m.add(sq(m,m.mul(u,1./rx)),sq(m,m.mul(v,1./rz)))
        return m.step(d,.34,1.6)
    terms=[oval_shadow(-.28,.325,.228,.311,-.39),oval_shadow(-.207,.536,.076,.164,-.38),
           oval_shadow(-.161,.704,.102,.116,-.36),oval_shadow(-.228,.801,.053,.051),
           oval_shadow(.17,.319,.243,.335,.31),oval_shadow(.124,.587,.076,.161,.25),
           oval_shadow(.085,.758,.103,.125,.23),oval_shadow(.119,.866,.069,.044)]
    lit=terms[0]
    for term in terms[1:]:lit=m.mt('MINIMUM',lit,term)
    grade=m.step(z,.1,.86,.24,1.)
    fluted=m.noise(8.9,(1.,1.,.12),3,dist=.24)
    thread=m.noise(128.,(1,1,.18),2)
    c=m.mix(lit,(.012,.016,.018),(.126,.101,.076))
    core=m.mul(grade,m.add(.44,m.add(m.mul(fluted,.53),m.mul(thread,.17))))
    edge=m.mul(m.step(x,-.427,-.278,.12,1.),m.step(x,.638,.311,.18,1.))
    # The muslin is visible most clearly through the gap between
    # the projecting bank and its near-side reeds.
    core=m.mul(m.val('linen',1.),m.mul(core,m.mul(edge,m.step(z,.26,.62,.23,1.))))
    sh=m.n('Emission',{0:c,1:core}).outputs[0]
    mat=m.out(air(m,sh,*boat_fog));mat.cycles.emission_sampling='NONE'
    u=np.linspace(0,1,91)[:,None]
    v=np.linspace(0,1,18)[None,:]
    def cloth(t):
        x=-1.322+1.046*u+.04*v*np.exp(-4.*u)
        y=.235+.221*u+.078*v+(.013*np.sin(u*34.+.6*np.sin(8.*u))+.005*np.sin(u*71.+2.))*(.30+.70*v)-.018*v*sin(t*1.3+.5)*np.sin(u*3.1)
        z=(1.123-.212*u*u)*(1-v)+.241*v+.012*np.sin(17*u)*v
        return np.stack([x,y,z],-1)
    veil=aboard(gridmesh(cloth(0),mat,name='一幅湿纱'))
    # The trailing part of the same gauze returns inward obliquely.
    # Leave half the stern open so the curve of the roof reads edge on.
    rr=Bag()
    f=np.linspace(0,1,33)[:,None];h=np.linspace(0,1,19)[None,:]
    q=.251-.664*f+.06*h
    zz=.267+(1.-h)*(.829-.135*f**2)
    xx=-1.316+.022*np.sin(15.*f+1.4*h)+.058*h
    rr.grid(np.stack([xx,q,zz],2))
    returnmat=plain('旧纱 · 回折',(.058,.049,.034),(.193,.164,.107),3.21,.71,.27,.002,fog=boat_fog)
    aboard(rr.done(returnmat,True,'回纱'))
    framewood=wood('乌漆小灯座',(.014,.008,.004),(.078,.046,.026),0,15.,.34,.45,fog=boat_fog)
    # The two unequal drops hang outside the canopy, from one yard.
    # The middle is warmer than the oiled paper at the rim. No open flame.
    hooks=[]
    for j,xx in enumerate((-1.533,-1.978)):
        top=(1.371,1.414)[j];yy=(.446,.468)[j]
        anchor=root('艄灯 · 竹钩',(xx,yy,top),FERRY)
        hooks.append(anchor)
        size=(.858,.727)[j];drop=(.261,.648)[j]
        hook=root('小竹钩',(0.,0.,-drop),anchor)
        hook.scale=(size,size,size)
        cord=Bag();cord.tube([(0.,0.,.015),(0.,0.,-drop-.012)],.0097,7,True)
        skin(cord,framewood,'垂绳',anchor)
        b=Bag()
        b.tube([(0,.011,.0),(0,-.016,.015),(0,-.012,-.055),(0,0,-.113)],.0061,7)
        for sign in (-1,1):
            b.tube([(0,0,-.083),(sign*.052,0,-.115)],.004,6)
        b.lathe([(.0,-.139),(.078,-.139),(.079,-.124),(.061,-.119),(.056,-.109),(0,-.109)],(0,0,0),21)
        b.lathe([(.0,-.37),(.054,-.368),(.065,-.354),(.073,-.351),(.072,-.338),(0,-.337)],(0,0,0),21)
        b.lathe([(0,-.391),(.014,-.388),(.021,-.365),(0,-.361)],(0,0,0),16)
        profile=np.array([(.058,-.136),(.079,-.161),(.089,-.202),(.087,-.282),(.078,-.321),(.062,-.34)])
        for a_ in np.linspace(0,tau,9,endpoint=False):
            rr=profile[:,0]*1.012
            b.tube(np.stack([rr*cos(a_),rr*sin(a_),profile[:,1]],1),.0029,5)
        skin(b,framewood,'木座细篾',hook)
        m=M('桐油纸 · 微黄 '+str(j))
        xx0,yy0,zz0=m.xyz()
        heat=m.add(sq(m,m.mul(xx0,9.8)),sq(m,m.mul(m.add(zz0,.239),8.9)))
        patch=m.mt('EXPONENT',m.mul(heat,-1.43))
        ref=m.mix(patch,(.59,.264,.091),(1.,.665,.341))
        strength=m.mul(m.add(.505,m.mul(patch,1.94)),1.-.147*j)
        shade=m.out(air(m,m.n('Emission',{0:ref,1:strength}).outputs[0],*boat_fog))
        shade.cycles.emission_sampling='NONE'
        b=Bag();b.lathe(prof(profile,3),(0,0,0),31)
        lamp=skin(b,shade,'有罩小灯',hook)
        lamp.visible_glossy=False
    return veil,cloth,hooks
veil,folds,hooks=ferry()
BOAT_YAW=pi-.187
heading=A((cos(BOAT_YAW),sin(BOAT_YAW),0.))
def mooring(t):
    # 50 cm/s along the reach for the entire 185-frame exposure.
    return A((-174.8,1205.,.112))+50.*(t-5.16)*heading
def carry(t):
    pos=mooring(t)
    FERRY.location=pos
    FERRY.rotation_euler=(.009*sin(1.66*t+.48),.0046*cos(2.04*t),BOAT_YAW)
    move_vertices(veil,folds(t))
    V_(veil.data.materials[0],'linen').default_value=.131+.869*e(2.54,3.67,t)*e(6.30,4.51,t)
    for i,hook in enumerate(hooks):
        hook.rotation_euler=(.022*sin(1.66*t)+.009*cos(4.3*t+2*i),
            (.109,.065)[i]*cos((3.32,2.47)[i]*t+1.03*i)+.028*sin(t*1.85+1.),.007*sin(t*2.31+i))
    E=A(CAM.location)
    for mt in (NEAR,POOLS):
        for k,v in zip('XYZ',E):V_(mt,'eye'+k).default_value=v
    lights=[]
    for j,hook in enumerate(hooks):
        off=A(hook.location)+A(hook.rotation_euler.to_matrix())@A((0.,0.,-(.261,.648)[j]-.239*(.858,.727)[j]))
        lp=pos+100.*(A(FERRY.rotation_euler.to_matrix())@off)
        az=float((lp[0]-E[0])/(lp[1]-E[1]))
        # Finite shade crossing the sloping reed screen and the far gate post.
        px=(E[0]+az*(1233.*DEEP-E[1]))/DEEP
        open_=e(-116.+34*j,-92.+32*j,px)*e(51.,29.,px)
        for mt in (NEAR,POOLS):
            V_(mt,'beam'+str(j)).default_value=az
            V_(mt,'flux'+str(j)).default_value=open_*(1.-.094*j)
        lights.append((az,open_))
    rock(t,E,lights)

# The leading rings in the flooded court are local capillary waves,
# already running under the door. The last packet tips the petal.
def wavelet(t):
    d=water_y-1.72+13.4*(t-6.944)+.117*(water_x+1.14)**2
    w=np.exp(-.152*d*d)*np.cos(d*2.47)*np.exp(-.079*(water_x+1.5)**2)
    wet0[:,:,2]+=.011*w*e(6.3,6.91,t)
def rock(t,E,lights):
    tail=e(6.54,6.93,t)*exp(-2.29*max(0.,t-6.93))
    eddy=sin(9.24*(t-6.84))
    x=-1.35-.032*t+.044*sin(2.41*t)+.089*tail*eddy
    y=2.17-.066*t+.083*cos(2.1*t)+.158*tail*eddy
    # Bilinear sampling of the same surface used to draw the ripple.
    i=(x+48.)*326./96.;j=(y+46.)*364./116.
    a,b=int(i),int(j);u,v=i-a,j-b
    q=wet0[a:a+2,b:b+2,2]
    h=float(A((1-u,u))@q@A((1-v,v)))
    white.location=(x,y,h+.001)
    white.rotation_euler=(.046*sin(t*2.13)+tail*.119*eddy,
                          .013+.024*cos(t*3.12)+tail*.056*cos(9.24*(t-6.84)),
                          -1.29+.087*sin(t*1.78)+.030*t+tail*.12*eddy)
    bearing=(x-E[0])/(y-E[1])
    glint.default_value=.135*sum(vis*exp(-((bearing-az)/.026)**2) for az,vis in lights)

# Light filtered through the upright gap and below the leaves.
skyworld=world((.297,.481,.675),(.041,.082,.129),.78,-.1,.69)
cool=[]
def cloud(pos,aim,power,col,size,label,shiny=False):
    o=light('AREA',pos,aim,power,col,size,label)
    o.data.shape='DISK';o.visible_glossy=shiny
    cool.append((o,power));return o
cloud((-140,793,249),(-113,1195,68),127000,(.49,.72,.804),292,'船头冷光')
moon=light('SUN',(-7,4,8),(0,0,0),1.28,(.62,.82,1.),.28,'雨隙')
cool.append((moon,1.28))
cloud(ORCH*(PEAR+(97,-347,533)),ORCH*(PEAR+(-66,0,204)),301000,(.66,.84,1.),252,'庭月')
cloud(DEEP*(GATE+(-161,-397,241)),DEEP*(GATE+(0,-23,88)),218000,(.84,.84,.785),186,'庭阴')
cloud((81,175,340),(0,35,11),144000,(.48,.69,1.),257,'檐外')
cloud((-43,-62,56),(-3,2,7),25200,(.35,.62,.95),48,'堂内的天光')
cloud((10,39,22),(0,0,2),5130,(.53,.76,1.),39,'门隙')
cloud((-21.6,-8,8.1),(1,-2,4),1150,(.38,.49,.669),16,'左壁反光')
cloud((16,-11,4.3),(9.2,-1,5.8),925,(.344,.52,.764),12,'地返')
cloud((-5.73,-4.07,1.81),(-7.6,0,3.6),132,(.43,.65,.95),6.8,'水天一缝')
cloud_colors=[A(o.data.color) for o,w in cool]
def twilight(t):
    k=e(-1.,8.8,t)
    level=1.-.27*k-.23*e(5.24,6.86,t)
    sky_gain.default_value=level
    for s in ridge_light:s.default_value=.73*level**.68
    skyworld.inputs[1].default_value=.78*level
    night=.33*k+.67*e(5.4,6.81,t)
    cloud_blue.default_value=night
    petal_gain.default_value=1.09-.298*night
    for (lamp,power),col in zip(cool,cloud_colors):
        lamp.data.energy=power*level
        lamp.data.color=col*(1.-.33*night,1.-.096*night,1.)
# Approach the worn hollow on a gentle diagonal. The final axis is
# just west of the trunk, through the high moonlit clusters.
K=[(-.30, -.18,-28.72,4.02, -3.42,85.,6.04,28.55,88.,.81),
   (2.52, -.72,-24.27,3.77, -2.97,85.,5.60,29.2,94.,.82),
   (4.19,-1.08,-21.42,3.42, -2.12,85.,5.15,30.1,101.,.88),
   (5.77,-1.56,-18.65,3.15, -1.56,85.,4.90,31.2,104.,.9),
   (7.88,-2.01,-15.34,2.91, -1.48,85.,4.88,31.6,88.,.83)]

CAM=camera(K,N,sm=.23,shutter=.31)
CAM.data.clip_end=7500.
def setup(f):
    start=time.perf_counter()
    t=f/FPS
    twilight(t)
    wind_tree(t)
    stream(t)
    storm(t)
    petals(t)
    move_vertices(waterobj,wet1)
    carry(t)
    print('SETUP',f,round(time.perf_counter()-start,5),flush=True)
print('VERTICES',sum(len(m.vertices) for m in bpy.data.meshes),
      'instanced',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH' and not o.hide_render),flush=True)
S.cycles.diffuse_bounces=0
S.cycles.glossy_bounces=1
S.cycles.caustics_reflective=False
S.cycles.caustics_refractive=False
run(setup,look='AgX - Medium High Contrast',expo=.08,glare=.14,bounces=1,clamp=3.,trans=10)

