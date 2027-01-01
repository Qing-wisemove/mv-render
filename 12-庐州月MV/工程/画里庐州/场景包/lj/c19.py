"""旧窗洞, 90.5-95.58 s. The old room, years later: nothing but lime wall, shadow, and one beam still coming through the old hole. The lens goes back up the beam, through the tear,
and sees where it always came from: her loft across the narrow water, the bronze mirror on her sill holding the moon."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read());s2=open(d_+'/c02.py',encoding='utf-8').read();s7=open(d_+'/c07.py',encoding='utf-8').read()
# ---- her window: the very set of c07, turned to face us, on the upper floor over the lane
LJ_ALLEY=True
s2=s2.replace('BsdfGlossy','BsdfAnisotropic');src=s2;exec(s7[s7.index('HX,HZ=-.225'):s7.index("moon=light('SUN'")]);HERSP=PAPER
for o in(TW,FL):bpy.data.objects.remove(o)
lp.data.energy,lp2.data.energy=.55,.12;HERS=list(S.collection.objects);ML=Vector(MI.location)
# Retain the c02 room and the actual torn paper; replace only the
# four outer wall blocks around the aperture by the c45 elevation.
room=s2[s2.index('HX,HZ='):s2.index('# ---- the move')]
room=room[:room.index('((-2.4,-.03,1.0)')]+room[room.index('((0,3.4,1.2)'):]
exec(room)
N=122;H=Vector((HX,0,HZ));FAR=LJ['LENGTH'];MW=H-SUN*FAR
E_=link(bpy.data.objects.new('loft',None));E_.rotation_euler=(0,0,math.pi);E_.location=LJ['across'](HX,HZ,SUN,ML)
TWG=[o for o in HERS if o.type=='MESH' and o.data.materials and (o.data.materials[0].name.split('.')[0]=='bk' or o.name.startswith('nb'))]          # the near twig of c07 has no business here: it hung in the rim light
print('twig parts taken away',len(TWG),flush=True);HERS=[o for o in HERS if o not in TWG]
for o in TWG:bpy.data.objects.remove(o)
for o in HERS:
    if o.parent is None:o.parent=E_
    o.visible_shadow=False
# ---- The opening in front of us is the low one across the canal.
HIS_SHELL=LJ['his_front']()
assert (H-Vector(LJ['PIERCE'])).length<1.e-5
assert abs((MW-H).length-7.50)<1.e-5
print('LJ line of sight (metres)',round((MW-H).length,5),flush=True)
# ---- the mirror holds the moon: a soft blaze that is brightest where the disc is polished, seen only from the line of the beam
gm=M('blaze');x,y,_=gm.xyz();rr=gm.mt('SQRT',gm.add(gm.mul(x,x),gm.mul(y,y)));t_=gm.noise(26,d=6);BLZ=gm.out(gm.n('AddShader',{0:gm.n('BsdfTransparent').outputs[0],1:gm.n('Emission',{0:(.80,.90,1.),1:gm.mul(gm.mul(gm.sub(1.,gm.step(gm.add(rr,gm.mul(gm.sub(t_,.5),.018)),.040,.0585)),gm.add(.35,gm.mul(gm.step(t_,.35,.65),1.0))),gm.val('GL',0.))}).outputs[0]}).outputs[0])
a=np.linspace(0,math.tau,64,endpoint=False);bo_=mesh(np.stack([.0585*np.cos(a),.0585*np.sin(a),0*a+.0022],1),[tuple(range(64))],BLZ);bo_.parent=E_;bo_.rotation_mode='QUATERNION';bo_.location=ML;bo_.rotation_quaternion=MI.rotation_quaternion;bo_.visible_shadow=False
for n_ in HERSP.node_tree.nodes:                             # her room is dark: nothing shines through the paper from behind
    if n_.type=='BSDF_TRANSLUCENT':
        for l_ in list(n_.inputs[0].links):HERSP.node_tree.links.remove(l_)
        n_.inputs[0].default_value=(.10,.085,.065,1)
# ---- the paper has aged: the old stain round the tear, browner
for k_ in('WET','WET2','WET3','WET4'):V_(PAPER,k_).default_value=.034
for k_ in('HOLE','HOLE2'):V_(PAPER,k_).default_value=.0165
for _,_,L_,_ in FALLS:
    for q in L_:q[0].hide_render=True
for o in(TW,FL):o.visible_camera=True
moon.data.energy=1.55;moon.data.color=(.56,.76,1.);fill.data.energy=.5;wp.data.energy=5.;spot.data.energy=118.;bounce.data.energy=.10;V_(BEAM,'B').default_value=.20
ml=light('SUN',(0,9,9),None,.27,(.50,.72,1.),.0085,'moonfront');world((.006,.012,.026),(.014,.026,.046),1.);ml.rotation_euler=Vector((-.25,-.72,-.64)).to_track_quat('-Z','Y').to_euler()          # the moon stands behind his own roof and shines on her wall
LK_=bpy.data.collections.new('his side')                      # the moon that lights his paper stands behind her house: it must not touch her window
for o in S.collection.objects:
    if o.type=='MESH' and o not in HERS:LK_.objects.link(o)
bpy.context.view_layer.update()
for o in list(LK_.objects):                                  # the lattice and the bough still throw their shadows on the paper, but do not blaze when the lens passes close by
    ys=[(o.matrix_world@Vector(c)).y for c in o.bound_box]
    if o in(TW,FL) or (o is not PO and min(ys)>-.12 and max(ys)<.6):LK_.objects.unlink(o)
moon.light_linking.receiver_collection=LK_
rl_=light('AREA',tuple(MW+Vector((-.9,1.6,.7))),tuple(MW),1.1,(.62,.80,1.),.5,'rimlight');rl_.visible_glossy=True;RK_=bpy.data.collections.new('not the bough')
for o in S.collection.objects:
    if o.type=='MESH' and o not in(TW,FL):RK_.objects.link(o)
rl_.light_linking.receiver_collection=RK_
al=lambda d,off=(0,0,0),k=1.:(*(H+SUN*d+Vector(off)),*(H-SUN*k))
K=[(0.,*al(.93,(.17,.10,.10),.15),27,.95,2.6),(1.2,*al(.70,(.10,.05,.07),.15),28,.72,2.6),(2.3,*al(.25,(.018,0,.016),.8),31,.27,2.8),(2.95,*al(.030,(0,0,0),2.),36,1.2,3.2),(3.5,*al(-.09,(0,0,0),4.),50,FAR,3.4),(4.05,*al(-2.5,(0,0,0),FAR),66,5.,3.6),(4.55,*al(-6.15,(0,0,0),FAR+.5),74,1.35,4.),(4.90,*al(-7.22,(0,0,0),FAR+.5),74,.28,5.),(5.3,*al(-7.36,(0,0,0),FAR+.5),74,.14,5.)]      # right up to the mirror: the moon in it fills the picture
camera(K,N,sm=.22,shutter=.4)
def setup(f):
    t=f/24;V_(BLZ,'GL').default_value=2.4+2.2*math.exp(-((t-3.75)/.28)**2)+1.1*e(4.4,4.85,t);V_(BEAM,'B').default_value=.62*(1-.93*e(1.9,2.8,t))
    k_=1-e(1.9,2.5,t);spot.data.energy=118.*k_;bounce.data.energy=.10*k_                     # the lamp of the beam must be out before the lens passes it, or it burns on the bar beside the hole
    for o in(TW,FL):o.rotation_euler=(.010*math.sin(t*1.3),.016*math.sin(t*1.05+.6)+.006*math.sin(t*2.7),.010*math.sin(t*.8))
    for o,d,a0,r_,s_,k_ in MO:
        d1=(d-.012*t*k_)%LEN;a1=a0+.25*t*k_;p=H+SUN*d1+Vector(uu*math.cos(a1)*r_+vv*math.sin(a1)*r_);o.location=p;o.scale=(s_*.55,)*3
OUT=os.path.abspath(OUT)
print('VERTICES',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),flush=True)
run(setup,expo=1.25,glare=.42)

