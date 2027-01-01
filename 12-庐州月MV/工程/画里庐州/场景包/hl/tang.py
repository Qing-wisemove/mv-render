"""窗下。The same wet drawing, cloth and transparent tear as c43 / c48.
No brush, lamp pendant, hands or painted stroke in the reserve yet.
"""
import os, math
from math import sin,cos,radians,pi
BASE=os.path.dirname(os.path.abspath(__file__))
def localtext(n):
    with open(os.path.join(BASE,n+'.py'),encoding='utf-8-sig') as fp:return fp.read()

# c48 uses this exact part of c43, changing the colour of the reserved silk.
# Allow the red to return all the way to BOTH abutments. Do not accidentally
# restore the clear (pre-rain) sky from hua_hong over the old runs of pigment.
s43=localtext('c43').split('K=[(0.')[0]
s43=s43.replace('(.50,.485,.43),(.80,.79,.74)','(.43,.415,.360),(.655,.635,.560)')
s43=s43.replace("c=m.mix(m.mul(back,.86),w0,c1)",'''red,green,blue=m.n('SeparateColor',{0:c1}).outputs[:3]
    rc=m.sub(red,m.mt('MAXIMUM',green,blue))
    band=m.mul(m.step(v,.224,.245),m.step(v,.321,.307))
    vermilion=m.mul(band,m.step(rc,.004,.025))
    c=m.mix(m.mul(back,.86),w0,m.mix(vermilion,w0,c1))''')
exec(compile(s43,'c43.py','exec'))
A=lambda v:np.array(v,dtype=float)
Z=A([0.,0.,1.]);Y=A([0.,1.,0.]);X=A([1.,0.,0.])
N=185
exec(compile(localtext('lu'),'lu.py','exec'))
FOCUS46=outer_path()
exec(compile(localtext('zhou'),'zhou.py','exec'))
N=185
S.render.fps=24
S.frame_start=0; S.frame_end=N-1
OUT=os.path.abspath(OUT)
V_(SILK,'R0').default_value=1.60
V_(SILK,'R1').default_value=1.67
V_(SILK,'GOLD').default_value=0.
setco(SO,cloth(8.))
SO.name='挂窗落案 · 旧绢'
# Bring the plank tops up to the back of the cloth. Keep the old painting's
# positions fixed and let the last few tiny buckles clear the planks.
py0,pz0,_=path(.86)
rest=float(pz0-(DZ-.001+py0*math.tan(TILT)))-.00042
for ob in S.objects:
    if ob.type=='MESH' and ob.data.materials and ob.data.materials[0].name=='desk':
        ob.location.z=rest
# The same inkstone on the right, before its match cut. No brush.
IX,IY=.505,-.335
ZD=DZ+IY*math.tan(TILT)+rest-.00097
m=M('端石')
t=m.noise(42,d=5);p=m.noise(195,d=3)
stone=m.out(m.bsdf(m.ramp(t,(.32,(.0085,.0080,.0085)),(.68,(.030,.027,.027))),.58,m.bump(m.add(t,m.mul(p,.24)),.42,.00065),.22))
B=Bag()
B.lathe(prof([(0,.0040),(.04,.0040),(.0455,.0075),(.047,.015),(.048,.0186),(.0492,.0194),(.056,.0194),(.057,.0186),(.0573,.017),(.0566,.0158),(.0566,.006),(.0573,.0046),(.057,.002),(.0545,0),(0,0)],4),(0,0,0),112)
baseink=B.done(stone,True,'砚')
baseink.location=(IX,IY,ZD);baseink.rotation_euler.x=TILT
m=M('砚水')
poolmat=m.out(m.bsdf((.0022,.0025,.0032),.024,None,.60,**{'Coat Weight':.5,'Coat Roughness':.01}))
B=Bag()
# Free surface is horizontal, despite the desk slope, with a small meniscus.
a=np.linspace(0,2*pi,112,endpoint=False)
rr=.0468+.0010*np.sin(-a)
B.grid(np.stack((np.stack([0*a+IX,0*a+IY,0*a+ZD+.0146],1),
                 np.stack([IX+.99*rr*np.cos(a),IY+.99*rr*np.sin(a),0*a+ZD+.0146],1),
                 np.stack([IX+rr*np.cos(a),IY+rr*np.sin(a),0*a+ZD+.0149],1)),1),True)
B.done(poolmat,True,'墨')
# The frayed aperture is transparent. A source several centimetres behind
# it is visible only THROUGH it. The sun itself passes through the hole and
# strikes the bridge; no composited spot on the lower half.
MB_.hide_render=True
m=M('云后微光')
px,py,pz=m.xyz()
r=m.mt('SQRT',m.add(m.mul(px,px),m.mul(pz,pz)))
n=m.noise(31.,(1.,.53,.74),4,dist=.32)
l=m.mix(m.step(n,.31,.68),(.605,.704,.761),(.92,.954,.936))
c=m.mix(m.step(r,.020,.135),l,(.17,.245,.30))
trans=m.val('SILVER',1.)
gl=m.out(m.n('Emission',{0:c,1:trans}).outputs[0])
gl.cycles.emission_sampling='NONE'
after=mesh([(-.12,0,-.135),(.12,0,-.135),(.12,0,.136),(-.12,0,.136)],[(0,1,2,3)],gl,name='洞后清辉')
after.location=A0+Vector((.001,.037,-.058))
after.visible_shadow=after.visible_diffuse=after.visible_glossy=False
# Gentle reflected light from the lake and the old wood, with the moon
# as the only key. Stain edges and the red rail have to read together.
fill=next(q for q in S.objects if q.type=='LIGHT' and q.name=='fill')
over=next(q for q in S.objects if q.type=='LIGHT' and q.name=='over')
side=light('AREA',(-.55,-.52,1.72),(-.04,-.22,.83),2.75,(.89,.80,.67),.48,'隔窗残灯')
side.visible_glossy=False
toplight=light('AREA',(.44,-.86,1.83),(.01,-.10,.965),3.55,(.59,.77,.90),.73,'绢上天光')
toplight.visible_glossy=False
# The opposite wooden gallery across the water. It also closes the sky
# near the sill. Everything belongs outside the two open window leaves.
B=Bag();WALL=Bag();GLOW=Bag()
for i in range(-4,4):
    x0=i*1.04
    B.box((x0,3.94,1.55),(.111,.126,3.25))
    for z in (.59,.72,.90,1.68,1.85,2.06):B.box((x0+.52,3.94,z),(1.05,.132,.072))
    for j in range(1,8):B.box((x0+.13*j,3.94,1.306),(.022,.057,.802))
    if i in (-2,1,3):GLOW.box((x0+.52,4.,1.294),(.99,.03,.802))
    else:WALL.box((x0+.52,4.,1.294),(1.01,.047,.817))
WALL.box((0,4.03,.27),(8.32,.18,1.20))
B.box((0,3.88,2.072),(8.41,.68,.198))
B.done(wood('远窗木',(.008,.006,.005),(.042,.029,.023),2,12),False)
WALL.done(plain('对岸粉墙',(.053,.079,.083),(.097,.121,.139),1.6),False)
amber=glowm('远窗灯',(.89,.49,.214),.077)
amber.cycles.emission_sampling='NONE'
GLOW.done(amber)
for ob in (TW,FL):
    ob.visible_shadow=False
    q=link(bpy.data.objects.new('窗外梨',ob.data))
    q.location=(1.71,1.69,1.23);q.scale=(-1.15,1.15,1.15)
    q.visible_shadow=False
# The glint is seen in the ink only in c47. Keep the current moon beam
# near her shoulder, dimmer than the opening on the hanging silk.
moon.visible_glossy=False
K=[]
for f in range(92,N+5):
    p,d,h,ln,D_,ap=room_marks(f)
    K.append((f/24,*p,*(p+d),ln,D_,ap))
cam=camera(K,N,sm=.036,shutter=.41)
cam.data.clip_start=.003
S.cycles.diffuse_bounces=1
S.cycles.glossy_bounces=2
def stage(f):
    q=e5(163.,182.,f)
    # As the lens runs under the deep shadow of the lintel, only the
    # transmitted light is left in focus. Nothing in the room moves.
    moon.data.energy=2.35
    cn.data.energy=.023
    fill.data.energy=6.20*(1.-.89*q)
    over.data.energy=1.60*(1.-.89*q)
    side.data.energy=2.75*(1.-.96*q)
    toplight.data.energy=3.55*(1.-.94*q)
    V_(gl,'SILVER').default_value=.91-.48*q
    cam.data.dof.focus_distance=room_marks(f)[4]+.060*q
print('C46 CLOTH',len(S.objects),'VERTICES',sum(len(me.vertices) for me in bpy.data.meshes),'REST',rest,flush=True)
if not globals().get('DEFER',False):
    run(stage,expo=.90,glare=.19,bounces=3,clamp=4.)

