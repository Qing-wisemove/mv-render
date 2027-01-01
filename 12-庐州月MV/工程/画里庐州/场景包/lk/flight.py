"""flight · 39.30-44.05 s, one flight. Out of the willow tresses, the air full of lit down; the town below; the lens picks one house out of all of them and dives to its window,
and on the way down it gets night. The house carries the very window of c07.py, so the arrival and the opening of c07 share the lattice, bronze mirror, sill and timberwork."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read())
FOG=(1.02,.71,.54);FK,FLOW,FH=.0030,1.3,4.;FST=16.;exec(open(d_+'/ye.py',encoding='utf-8').read().replace('BsdfGlossy','BsdfAnisotropic'));exec(open(d_+'/town.py',encoding='utf-8').read());exec(open(d_+'/fang.py',encoding='utf-8').read());exec(open(d_+'/ta2.py',encoding='utf-8').read());N=104
townmats(True);fangmats();cx,DS,PD,WD=town2();_town_objects=list(S.objects);lk=lakemat(tint=(.039,.093,.112),sc=.87,k=.0019,rough=.035);lake=mesh([(-600,-340,0),(600,-340,0),(600,580,0),(-600,580,0)],[(0,1,2,3)],lk)
hm=hillmat('hm',(.085,.120,.110),(.18,.21,.16),k=.0013)
for a in((-150,430,190,110,60,1),(70,480,230,120,80,2),(270,430,190,110,54,3),(-330,560,230,130,90,4),(20,800,420,160,125,5),(480,470,210,110,58,7),(640,620,260,130,84,8),(-480,500,220,120,70,9)):hill(*a,hm)
W1=leafy('w1',(.20,.27,.05),(.50,.58,.15),20,.55,k=0.);st=plain('st',(.10,.09,.04),(.20,.19,.08),40);FD=[frond(W1,st,L,i) for i,L in enumerate((3.0,3.5,2.6,3.2))];r=np.random.default_rng(6);HG=[]
E0=np.array([cx(-24)+1.,-30.,17.0])
for i in range(170):
    y=E0[1]+r.uniform(1.4,4.2) if i<120 else E0[1]+r.uniform(2.3,3.6);x=E0[0]+r.uniform(-2.7,2.9);p=(x,y,E0[2]+r.uniform(1.75,2.6));k=r.uniform(.8,1.15);os_=[put(q,p,r.uniform(0,6.28),k) for q in FD[i%4]];HG.append((os_,x-E0[0],y,r.uniform(0,6.28),r.uniform(.8,1.2)))
sun=light('SUN',(0,0,9),None,7.6,(1.,.74,.46),.02);sun.rotation_euler=Vector((.95,-.75,-.42)).to_track_quat('-Z','Y').to_euler();world((.27,.39,.53),(1.44,1.00,.75),.72,-.03,.55)
DN=Catkins(260,(E0[0]-3.4,E0[1]+.35,E0[2]-1.8),(E0[0]+3.4,E0[1]+7.,E0[2]+1.7),3,(.006,.013),e_=2.3);D2=Catkins(900,(E0[0]-22,E0[1]+8,3.),(E0[0]+22,E0[1]+60,19.),4,(.014,.030),e_=2.3)

x0=E0[0]
# ---------------------------------------------------------------- one house of the town is hers
from mathutils import Matrix
OLD=set(S.objects);s7=open(d_+'/c07.py',encoding='utf-8').read();ns=dict(globals());a_=s7.index("src=open(d_+'/c02.py'");body=s7[a_:s7.index("K=[(0.,-.98")];exec(compile(body,'c07','exec'),ns)
HERS=[o for o in S.objects if o not in OLD];PHI=math.radians(35.);HW=Vector((cx(24.)-7.5,24.,4.05));E_=link(bpy.data.objects.new('her house',None));E_.location=HW;E_.rotation_euler=(0,0,PHI);bpy.context.view_layer.update()
for o in HERS:
    if o.parent is None:o.parent=E_
loc=lambda x,y,z:HW+Matrix.Rotation(PHI,3,'Z')@Vector((x,y,z))
LJ=ns['LJ']
WZ=HW.z+LJ['HIS_ZERO'].z-.53
TIDE=WZ-.12
lake.location.z=WZ
HIS=LJ['at'](LJ['ode']('对岸旧窗'),E_,LJ['HIS_ZERO'],math.pi)
bpy.context.view_layer.update()
tear=HIS.matrix_world@Vector(LJ['PIERCE'])
mirror=ns['MI'].matrix_world.translation
assert abs((tear-mirror).length-7.5)<.00001
print('LJ mirror to paper hole',round((tear-mirror).length,6),'water',round(WZ,4),flush=True)
work=dict(globals())
for part_ in ('quay.py','waterside.py','scholar.py'):
    with open(os.path.join(d_,part_),encoding='utf-8') as f_:
        exec(compile(f_.read(),part_,'exec'),work)
work['set_banks']()
their_side=work['their_side']
print('Total unique mesh vertices:',sum(len(me.vertices) for me in bpy.data.meshes),flush=True)
HC=bpy.data.collections.new('hers')
for o in HERS:
    if o.type=='MESH':HC.objects.link(o)
ns['moon'].light_linking.receiver_collection=HC
world((.27,.39,.53),(1.44,1.00,.75),.72,-.03,.55);WN=S.world.node_tree.nodes;WX_=next(n for n in WN if n.type=='MIX');WB=next(n for n in WN if n.type=='BACKGROUND')
# mist and far hills shine by themselves; at night they must go out with the day
hm_=set(q.name for o in HERS if o.type=='MESH' for q in o.data.materials if q);GLO=[]
for q in bpy.data.materials:
    if (q.name in hm_ and q not in(WALL,WOOD,TILE) and not q.name.startswith('quay_')) or not q.use_nodes:continue
    for n in q.node_tree.nodes:
        if n.type=='EMISSION' and not n.inputs[1].is_linked:GLO.append((n.inputs[1],n.inputs[1].default_value))
        elif n.type=='EMISSION':
            k_=q.node_tree.nodes.new('ShaderNodeMath');k_.operation='MULTIPLY';l_=n.inputs[1].links[0];q.node_tree.links.new(l_.from_socket,k_.inputs[0]);k_.inputs[1].default_value=1.;q.node_tree.links.new(k_.outputs[0],n.inputs[1]);GLO.append((k_.inputs[1],1.))
GLO.extend(work['shelter_mist']())
GLO.extend(work['river_sky']())
print('glowing nodes',len(GLO),flush=True)
# ---------------------------------------------------------------- the flight
N=116;T7=3.96                                                  # c07 begins its own time here: frame n of this shot = c07 at n/24-T7
K7=[(0.,-.98,-1.92,1.10, .02,0,1.225, 37,2.1,1.6),(1.6,-.86,-1.70,1.13, .0,0,1.175, 39,1.9,1.9),(4.4,-.70,-1.36,1.18, -.09,0,1.115, 42,1.5,2.2)]
P7=soft(np.array([rail(f/24,K7) for f in range(-2,40)]),.4)     # the very path of c07
def w7(t7):
    v=P7[int(round(t7*24))+2];return (*loc(*v[0:3]),*loc(*v[3:6]),v[6],v[7],v[8])
def F(t):return rail(t,K)
hx,hy=HW.x,HW.y;tg=loc(0,0,1.25)
K=[(-.1,x0+.25,-28.6,17.35, x0+.1,-14.,16.2, 30,1.2,1.6),(.55,x0+.10,-26.9,17.1, x0,-8.,14.6, 30,3.,1.8),(1.35,x0-.1,-23.2,15.2, cx(10)+.3,22.,8.2, 30,22.,2.2),(2.15,x0-.3,-17.6,13.0, cx(14)-1.0,24.,7.2, 30,38.,2.4),(2.85,cx(-9)+.2,-8.6,10.6, tg.x+.7,tg.y,tg.z+.6, 31,32.,2.4),(3.45,cx(4)-1.0,4.6,7.9, tg.x+.15,tg.y,tg.z+.2, 33,18.,2.2),(4.05,(cx(4)-1.0)*.28+(w7(.0)[0])*.72,16.2,5.95, tg.x,tg.y,tg.z, 35.5,6.2,1.9)]
P=np.array([rail(f/24,K) for f in range(-2,N+3)]);P=soft(P,.20)
for j,f in enumerate(range(-2,N+3)):                            # it is caught by the path of c07 and slows into it
    t7=f/24-T7
    if t7>-.55:
        v=np.array(w7(max(t7,0.))) if t7>=0 else np.array(w7(0.))+(np.array(w7(1/24))-np.array(w7(0.)))*24*t7
        k=ss(-.55,.46,t7);k=k*k*(3-2*k) if False else k;P[j]=P[j]*(1-k)+v*k
cd_=bpy.data.cameras.new('c');cam=link(bpy.data.objects.new('c',cd_));S.camera=cam;cd_.clip_start=.004;cd_.clip_end=2000;cd_.dof.use_dof=True;qp=None;wm=0;cam.rotation_mode='QUATERNION'
for j,p in enumerate(P):
    f=j-2;q=(Vector(p[3:6])-Vector(p[:3])).to_track_quat('-Z','Y')
    if qp:q.make_compatible(qp);wm=max(wm,math.degrees(q.rotation_difference(qp).angle)*24)
    qp=q;cam.location=p[:3];cam.rotation_quaternion=q;cd_.lens=p[6]
    # Re-centre the film gate progressively around the west bank.
    # Keyed with the original rail so motion blur sees the same transform.
    k_,dx_,dy_=work['gate'](f)
    cd_.sensor_width=36./k_
    cd_.shift_x=-dx_/480.;cd_.shift_y=dy_/480.
    for prop_ in ('sensor_width','shift_x','shift_y'):cd_.keyframe_insert(prop_,frame=f)
    cd_.dof.focus_distance=p[7];cd_.dof.aperture_fstop=p[8]
    for d,k in((cam,'location'),(cam,'rotation_quaternion'),(cd_,'lens'),(cd_.dof,'focus_distance'),(cd_.dof,'aperture_fstop')):d.keyframe_insert(k,frame=f)
v_=np.linalg.norm(np.diff(P[:,:3],axis=0),axis=1)*24;print('CAMERA fastest turn %.1f deg/s, fastest %.1f m/s, end %.2f m/s'%(wm,v_.max(),v_[-3]),flush=True);S.render.use_motion_blur=True;S.render.motion_blur_shutter=.45
# the bird of c05 flies on: the same place before the lens, then through the willow and away over the roofs
CP=P[:,:3]
def on_cam(M_):
    def g(t):c_=np.array([np.interp(t*24,np.arange(-2,N+3),CP[:,q]) for q in range(3)]);return c_+rail(t,M_)
    return g
_d=4.41-.18
ORI=Oriole(1.05);ORI.bake(on_cam([(-1.,.42,-1.9,-.42),(4.0-_d,.18,-.42,-.17),(4.24-_d,.05,-.02,-.095),(4.33-_d,.014,.036,-.018),(4.41-_d,.004,.047,.011),(4.50-_d,.003,.088,.010),(4.66-_d,.0,.36,.02),(1.0,-.05,1.7,-.10),(1.8,.5,6.5,-1.2),(2.8,2.2,17.,-2.6),(4.9,5.,40.,-2.)]),N,5.6,.15)
# seen straight from behind it was a ball: past the lens it leans into a turn to the left with the head up, so that back, wings and tail are seen
AT=link(bpy.data.objects.new('att',None));AT.rotation_mode='XYZ'
for o_ in list(ORI.root.children):o_.parent=AT
AT.parent=ORI.root
for f in range(-2,N+3):
    t=f/24;u_=e(.20,.42,t)*(1-e(.95,2.0,t));AT.rotation_euler=(.42*u_,-.62*u_,.58*u_);AT.keyframe_insert('rotation_euler',frame=f)
Oriole(1.).bake(on_cam([(-1.,-.9,2.2,.1),(.2,-.55,2.6,.05),(1.0,-.35,4.6,-.35),(1.9,-1.2,12.,-1.9),(2.9,-1.,26.,-2.8),(4.9,1.,55.,-1.5)]),N,5.0,.5)
moon7,lp7,lq7,gl7,TW7,FL7=(ns[k] for k in('moon','lp','lp2','GLM','TW','FL'));fl7=[o for o in HERS if o.type=='LIGHT' and o.name.startswith('fill')]
mixc=lambda a,b,k:tuple(np.array(a)*(1-k)+np.array(b)*k)+(1.,)
def setup(f):
    t=f/24;flow(lk,t);DN.at(t,(.62,-.22,-.05));D2.at(t,(.9,-.3,-.12));nt=e(2.05,3.75,t);t7=t-T7
    for os_,x,y,h,k in HG:
        op=e(.25,1.9,t);sw=.07*math.sin(t*1.35*k+h)+.04*math.sin(t*2.3+h*2);a=(1 if x>=0 else -1)*(.06+.62*op)*(1-.18*abs(x))
        for o in os_:o.rotation_euler[1]=-(a+sw);o.rotation_euler[0]=.05*math.sin(t*1.1+h);o.location.x=x0+x+(1 if x>=0 else -1)*1.5*op
    work['daylight'](f,nt)
    sun.data.energy=7.6*(1-nt)**1.4;WX_.inputs[6].default_value=mixc((1.44,1.00,.75),(.034,.050,.080),nt);WX_.inputs[7].default_value=mixc((.27,.39,.53),(.018,.030,.055),nt);WB.inputs[1].default_value=.72*(1-nt)+1.2*nt
    for s_,v0 in GLO:s_.default_value=v0*(1-nt)+v0*.045*nt
    S.view_settings.exposure=-.15+1.15*nt
    k=1+.015*math.sin(t7*5.1);lp7.data.energy=13.*k*(.10+.90*nt);lq7.data.energy=3.*k*(.10+.90*nt);gl7.data.energy=.04*nt;moon7.data.energy=2.9*.20*nt
    for o in fl7:o.data.energy=1.7*nt
    for o in(TW7,FL7):o.rotation_euler=(.010*math.sin(t7*1.3),.016*math.sin(t7*1.05+.6)+.006*math.sin(t7*2.7),.010*math.sin(t7*.8))
run(setup,expo=-.15,glare=.35,bounces=5)
