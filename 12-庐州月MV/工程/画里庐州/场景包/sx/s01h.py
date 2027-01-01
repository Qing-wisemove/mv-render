"""Shared river set for c00 and c49. Running this file directly selects the opening."""
import os,sys,math
SET=os.path.dirname(os.path.abspath(__file__))
IS_EXIT=globals().get('IS_EXIT',False)
KIT=os.path.join(SET,'kit')
A_=sys.argv[sys.argv.index('--')+1:]
OUT=os.path.abspath(A_[0])
W_,SP_=int(A_[1]),int(A_[2])
LIST_=[int(v) for v in A_[3].split(',')] if ':' not in A_[3] else list(range(*map(int,A_[3].split(':'))))
AR=['CPU'] if 'CPU' in A_ else ['GPU']
os.makedirs(OUT,exist_ok=True)
STRS=(0,1,3)
here=KIT
b_=lambda a,b:os.path.join(here,a) if os.path.exists(os.path.join(here,a)) else os.path.join(here,b)
src=open(b_('base.py','长桥-定稿.py'),encoding='utf-8').read().replace("A=sys.argv[sys.argv.index('--')+1:];","A=['x','960','8','9'];");H_='# ------------------------------------------------ ';src=src.replace('a=wash(2.6,(1,1,4.2),1.1);b=wash(6.5,(1,1,5.5),1.8)','a=wash(1.35,(1,1,5.2),.55);b=wash(3.3,(1,1,8.5),.9)').replace('(.38,(.52,.60,.66)),(.50,(.95,.97,1.)),(.56,(1.30,1.26,1.18)),(.68,(1.85,1.75,1.58))','(.34,(.70,.77,.83)),(.48,(.96,.98,1.)),(.57,(1.22,1.19,1.13)),(.70,(1.55,1.49,1.38))').replace('FOG=(.150,.215,.240)','FOG=(.092,.136,.162)').replace('(.098,.150,.175)','(.050,.080,.100)').replace('(.066,.112,.135)','(.034,.060,.078)').replace('(.040,.074,.090)','(.020,.040,.054)');seg=src.split(H_)
exec(compile(H_.join(s for s in seg if s.startswith(('"""','import'))or s.split('\n')[0].startswith(('materials','meshes','sky','hills','water'))),'base','exec'))
for n_ in w.node_tree.nodes:
    if n_.type=='BACKGROUND':n_.inputs[1].default_value=.61
dr=open(os.path.join(here,'dress.py'),encoding='utf-8').read().replace('k=.0040','k=.0092').replace('k=.0050','k=.0085').replace('k=.0045','k=.0090').replace('h+.13+.16*np.abs(q)**5','h+.065+.16*np.abs(q)**5').replace('.125*k,8)','.150*k,10)');exec(compile(dr[:dr.index('shore((')],'dress','exec'));exec(compile(dr[dr.index('def pear('):dr.index('PEAR=[]')],'pear','exec'));PEAR=[]
sw=src[src.index('def willow('):];exec(compile(sw[:sw.index('\nwillow((')],'willow','exec'));sb=src[src.index('def blades('):];exec(compile(sb[:sb.index('\nblades(')],'blades','exec'));sk=src[src.index('def rock('):] if 'def rock(' in src else dr[dr.index('def rock('):];exec(compile(sk[:sk.index('\ndef shrub')],'rock','exec'))
Z0=1.10;R=np.random.default_rng(4)     # floor of the room above the water
wood_=paint('desk',(.030,.014,.009),(.105,.050,.028),4.,(1.2,11,11),rough=.32,bump=.35);frame=paint('frame',(.030,.014,.010),(.082,.038,.025),3.2,(1.4,9,9),rough=.38,bump=.18);stone_=paint('ink',(.009,.009,.009),(.026,.027,.028),25,rough=.63,bump=.04);clay=paint('celadon',(.20,.30,.26),(.34,.45,.39),3,rough=.12,bump=0);bronze=paint('bronze',(.030,.026,.018),(.10,.080,.045),12,rough=.35);bamboo=paint('bamboo',(.11,.055,.020),(.27,.150,.060),7,(.6,9,9),rough=.35);wall_in=paint('inner',(.16,.14,.12),(.25,.225,.195),1.5);wax=paint('wax',(.55,.20,.12),(.70,.30,.18),6,trans=.4,rough=.4,bump=0);felt=paint('felt',(.030,.045,.050),(.060,.080,.085),60)
def P(x,y,z):return np.array([x,y,z+Z0],float)
def bev(o,w=.004,n=3):m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=n;m.limit_method='ANGLE';return o

def group(fn,loc,yaw=0.,k=1.):
    a=set(S.collection.objects);fn()
    for o in [o for o in S.collection.objects if o not in a]:
        q=o.location.copy();ca,sa=math.cos(yaw),math.sin(yaw);o.location=(loc[0]+k*(q.x*ca-q.y*sa),loc[1]+k*(q.x*sa+q.y*ca),loc[2]+k*q.z);o.rotation_euler.z+=yaw;o.scale=[v*k for v in o.scale]
def wetstone():
    m,N,L=nodes('wetstone');n1=noise(N,L,2.6);n2=noise(N,L,11.,(1,1,1),8);n3=noise(N,L,.9,(1,1,.4),5);g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs['From Min'].default_value=.16;q.inputs['From Max'].default_value=.46;L.new(mth(N,L,'ADD',s.outputs['Z'],mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',n3,.5),-.55)),q.inputs['Value']);dry=q.outputs[0]
    c=ramp(N,L,mth(N,L,'ADD',mth(N,L,'MULTIPLY',n1,.6),mth(N,L,'MULTIPLY',n2,.4)),(.34,(.105,.115,.114)),(.52,(.190,.200,.192)),(.68,(.300,.305,.285)));x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs['A'].default_value=(.017,.024,.022,1);L.new(c,x.inputs['B']);L.new(mth(N,L,'ADD',.10,mth(N,L,'MULTIPLY',dry,.90)),x.inputs['Factor'])
    mo=ramp(N,L,mth(N,L,'MULTIPLY',n3,mth(N,L,'SUBTRACT',1.35,dry)),(.42,(0,0,0)),(.66,(1,1,1)));hv=N.new('ShaderNodeHueSaturation');L.new(x.outputs['Result'],hv.inputs['Color']);L.new(mth(N,L,'ADD',.80,mth(N,L,'MULTIPLY',g.outputs['Random Per Island'],.40)),hv.inputs['Value']);y=N.new('ShaderNodeMix');y.data_type='RGBA';y.inputs['B'].default_value=(.030,.046,.020,1);L.new(hv.outputs[0],y.inputs['A']);L.new(mth(N,L,'MULTIPLY',mo,.75),y.inputs['Factor']);b=N.new('ShaderNodeBsdfPrincipled');L.new(y.outputs['Result'],b.inputs['Base Color']);L.new(mth(N,L,'ADD',.24,mth(N,L,'MULTIPLY',dry,.54)),b.inputs['Roughness']);u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.75;u.inputs['Distance'].default_value=.03;L.new(mth(N,L,'ADD',n2,n1),u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal']);air(N,L,b.outputs[0],.0080,.20);return m
ashlar=wetstone()
brick_=paint('brick',(.075,.080,.080),(.185,.190,.182),3.1,rough=.42,bump=.35)
desk_='''
# desk
D=Bag()
for i in range(3):D.box(P(0,.10+i*.262,.735),(2.10,.259,.036))
for x in(-1.0,1.0):D.box(P(x,.36,.747),(.055,.80,.040))
D.box(P(0,-.02,.665),(1.95,.022,.075));[D.box(P(x,y,.23),(.058,.058,1.0)) for x in(-.93,.93) for y in(.03,.69)];[D.box(P(x,.36,.17),(.036,.66,.036)) for x in(-.93,.93)];bev(D.done(wood_),.005)
F_=Bag();F_.box(P(.02,.27,.75575),(1.02,.50,.0055));bev(F_.done(felt),.002)
# paper: curls a little at the free ends, two older sheets under it
m,N,L=nodes('page');im=bpy.data.images.load(os.path.join(SET,'score.png'));g=N.new('ShaderNodeTexImage');g.image=im;g.interpolation='Cubic';t=noise(N,L,55,(1,1,1),6);c=ramp(N,L,t,(.35,(.56,.48,.35)),(.65,(.66,.58,.44)));q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='MULTIPLY';q.inputs['Factor'].default_value=.988;L.new(c,q.inputs['A']);L.new(g.outputs[0],q.inputs['B']);d=N.new('ShaderNodeBsdfDiffuse');L.new(q.outputs['Result'],d.inputs[0]);tr=N.new('ShaderNodeBsdfTranslucent');L.new(q.outputs['Result'],tr.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.22;L.new(d.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2]);air(N,L,x.outputs[0]);blank=paint('blank',(.52,.45,.33),(.62,.55,.42),50,bump=.1)
def sheet(cx,cy,w,h,rot,z,mt,curl,uv=True):
    n,k=90,60;U,V=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,k),indexing='ij');X=(U-.5)*w;Y=(V-.5)*h;Zz=curl*(np.clip((U-.80)/.20,0,1)**2.2+.0*U)+.00038*np.sin(U*9+V*4)+.00022*np.sin(V*13);ca,sa=math.cos(rot),math.sin(rot);V3_=np.stack([cx+X*ca-Y*sa,cy+X*sa+Y*ca,z+Zz+Z0],-1);B=Bag();B.grid(V3_);o=B.done(mt,True)
    if uv:
        me=o.data;l=me.uv_layers.new();co=np.stack([U,V],-1).reshape(-1,2);ix=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ix);l.data.foreach_set('uv',co[ix].astype('f').ravel())
sheet(.050,.300,.60,.42,-.045,.7591,blank,.0,False);sheet(.0,.262,.60,.42,.035,.76065,m,.010)
for (x,y,r_) in((-.275,.170,.02),):W=Bag();W.box(P(x,y,.7715),(.035,.21,.022),r_);bev(W.done(stone_),.005)      # paperweight
# inkstone: carved lip, dry, dark recess
K=Bag();n=96;a=np.linspace(0,math.tau,n,endpoint=False);sq=lambda e:(np.sign(np.cos(a))*np.abs(np.cos(a))**e,np.sign(np.sin(a))*np.abs(np.sin(a))**e);sx,sy=sq(.42);pr=[(0,.0),(1.,.0),(1.02,.010),(1.02,.026),(.99,.031),(.90,.031),(.87,.028),(.84,.0235),(.60,.0225),(.0,.0225)];K.grid(np.stack([np.stack([.445+.072*r_*sx,.300+.105*r_*sy,np.full(n,.7585+z_+Z0)],-1) for r_,z_ in pr],1),True);K.done(stone_,True)
# Only the empty, dry stone on the felt. No pen, nib, drop or wet pool.
def stick(p,q,r_,mt,k=14):
    B=Bag();p,q=np.array(p,float),np.array(q,float);u=np.linspace(0,1,len(r_))[:,None];B.tube(p+(q-p)*u,np.array(r_),k);B.done(mt,True)
# two cups, the second turned down
def cup(x,y,up=True):
    B=Bag();pr=[(.0,.0),(.017,.0),(.018,.005),(.016,.008),(.026,.020),(.034,.036),(.0375,.050),(.0360,.0505),(.032,.036),(.022,.018),(.0,.013)];B.lathe(pr if up else [(r_,.0505-z_) for r_,z_ in pr],P(x,y,.7585 if up else .7530),56);o=B.done(clay,True)
cup(-.363,.318);cup(-.552,.411,False);T_=Bag();T_.lathe([(0,.0),(.0335,.0)],P(-.363,.318,.7585+.040),48);T_.done(paint('tea',(.05,.035,.012),(.09,.065,.022),4,rough=.05,bump=0))
# xiao flute on the desk
stick(P(-.369,.048,.7705),P(.186,.001,.7705),[.0112]*20,bamboo,20)
for q in(.16,.34,.47,.58,.70,.82):p=np.array(P(-.369,.048,.7705))*(1-q)+np.array(P(.186,.001,.7705))*q;B=Bag();B.lathe([(0,0),(.0030,0)],p+np.array([0,-.0005,.01125]),14);B.done(hair)
for q in(.0,.26,.52,.77,.985):p=np.array(P(-.369,.048,.7705))*(1-q)+np.array(P(.186,.001,.7705))*q;stick(p,p+np.array([.006,-.00051,0]),[.0112,.0122,.0122,.0112],bamboo,20)
# candle on a bronze stand, incense burner
B=Bag();B.lathe([(0,0),(.052,0),(.054,.005),(.040,.012),(.013,.020),(.0105,.060),(.015,.068),(.0105,.078),(.010,.128),(.030,.137),(.0355,.144),(.030,.146),(.0,.143)],P(.655,.475,.7535),56);B.done(bronze,True);B=Bag();u=np.linspace(0,1,14);B.lathe(np.concatenate([[(0,0)],np.stack([.0135+.0006*np.sin(u*20),u*.088],1),[(.0100,.092),(.0062,.0895),(0,.0890)]]),P(.655,.475,.8965),40)
for i in range(5):a0=i*1.3+.4;h_=R.uniform(.025,.060);B.tube([P(.655+.0145*math.cos(a0),.475+.0145*math.sin(a0),.984-h_*q) for q in np.linspace(0,1,6)],[.0010,.0016,.0018,.0020,.0026,.0014],7)
B.done(wax,True);fz=.8965+.0895
m,N,L=nodes('flame');g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);h=mth(N,L,'DIVIDE',mth(N,L,'SUBTRACT',s.outputs['Z'],fz+Z0),.052);e=N.new('ShaderNodeEmission');L.new(ramp(N,L,h,(.04,(.10,.12,.40)),(.22,(1,.42,.10)),(.50,(1,.66,.26)),(1.,(1,.46,.10))),e.inputs[0]);L.new(ramp(N,L,h,(.02,(.03,)*3),(.35,(1,)*3),(1.,(.42,)*3)),e.inputs[1]);k_=N.new('ShaderNodeMath');k_.operation='MULTIPLY';k_.inputs[1].default_value=13.;L.new(e.inputs[1].links[0].from_socket,k_.inputs[0]);L.new(k_.outputs[0],e.inputs[1]);lw=N.new('ShaderNodeLayerWeight');lw.inputs[0].default_value=.35;tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');L.new(lw.outputs['Facing'],x.inputs[0]);L.new(e.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(x.outputs[0],o.inputs[0]);B=Bag();B.lathe([(0,.0),(.0034,.004),(.0058,.012),(.0062,.019),(.0048,.030),(.0024,.042),(0,.052)],P(.655,.475,fz),24);fl=B.done(m,True);fl.visible_shadow=False;stick(P(.655,.475,fz-.004),P(.655,.475,fz+.009),[.0009]*4,hair)
def lamp_l(p,w,col,size,g_=False):
    l=bpy.data.lights.new('l','POINT');l.energy=w;l.color=col;l.shadow_soft_size=size;o=bpy.data.objects.new('l',l);o.location=p;o.visible_glossy=g_;S.collection.objects.link(o);return o
lamp_l(P(.655,.475,fz+.026),20.,(1,.55,.23),.012)
B=Bag();B.lathe([(0,0),(.030,0),(.034,.006),(.050,.022),(.054,.040),(.047,.054),(.040,.058),(.044,.064),(.041,.066),(.034,.058),(0,.050)],P(-.745,.505,.7600),48)
for i in range(3):q=i*math.tau/3+.5;B.tube([P(-.745+.040*math.cos(q),.505+.040*math.sin(q),.778),P(-.745+.046*math.cos(q),.505+.046*math.sin(q),.7545)],[.008,.005],9)
B.lathe([(.040,.062),(.034,.074),(.018,.084),(.008,.088),(.010,.095),(0,.101)],P(-.745,.505,.7600),48);B.done(bronze,True)
'''
before_desk=set(S.collection.objects)
group(lambda:exec(compile(desk_,'desk','exec'),globals()),(-6.10,1.75,0),.16)
if IS_EXIT:
    for obj in S.collection.objects:
        if obj not in before_desk and obj.type=='MESH' and obj.data.materials[0]!=wood_:
            obj.hide_render=True
# the river of lamps: folded paper lotuses, no two alike
m,N,L=nodes('paperlotus');g=N.new('ShaderNodeVertexColor');g.layer_name='Col';sc=N.new('ShaderNodeSeparateColor');L.new(g.outputs[0],sc.inputs[0]);oi=N.new('ShaderNodeObjectInfo');f=mth(N,L,'ADD',sc.outputs[0],mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',oi.outputs['Random'],.5),.16));e=N.new('ShaderNodeEmission');L.new(ramp(N,L,f,(.0,(1.,.74,.36)),(.03,(1.,.46,.17)),(.30,(.86,.200,.070)),(.62,(.44,.055,.030)),(1.,(.170,.018,.016))),e.inputs[0]);L.new(ramp(N,L,sc.outputs[0],(.0,(1,1,1)),(.02,(.21,)*3),(.34,(.185,)*3),(1.,(.085,)*3)),e.inputs[1]);k_=N.new('ShaderNodeMath');k_.operation='MULTIPLY';k_.inputs[1].default_value=5.2;ob_=mth(N,L,'ADD',.45,mth(N,L,'MULTIPLY',oi.outputs['Random'],.75));L.new(e.inputs[1].links[0].from_socket,k_.inputs[0]);L.new(mth(N,L,'MULTIPLY',k_.outputs[0],ob_),e.inputs[1]);air(N,L,e.outputs[0],.0060,.25)
def lotus(seed):
    rr=np.random.default_rng(seed);B=Bag();C=[]
    for ring,(n_,r0,h_,op,wd) in enumerate(((9,.055,.105,(1.12,.80,1.20)[seed%3],.046),(8,.045,.120,(.74,.46,.86)[seed%3],.044),(6,.032,.115,(.38,.20,.46)[seed%3],.036))):
        for i in range(n_):
            a_=i*math.tau/n_+ring*.35+rr.normal(0,.05);u=np.linspace(0,1,9);v=np.linspace(-1,1,7);U,V=np.meshgrid(u,v,indexing='ij');w_=wd*np.sin(np.pi*np.clip(U*.90+.07,0,1))**.72*(1-.25*U);o_=op+rr.normal(0,.11)+(.42*max(0,math.cos(a_-1.)) if seed%3==2 else 0);r_=r0+h_*np.sin(o_)*U**.9+.018*V**2*-1*np.sin(o_)+.012*U**3;z_=h_*np.cos(o_)*U**1.15+.018*V**2+.010*U**4;X=r_*math.cos(a_)-V*w_*math.sin(a_);Y=r_*math.sin(a_)+V*w_*math.cos(a_);B.grid(np.stack([X,Y,z_+.018],-1));C.append(np.clip(U*.92+.10*np.abs(V),0,1).reshape(-1))
    n0=B.n;B.lathe([(0,.030),(.0045,.034),(.0075,.046),(.0055,.062),(.0018,.078),(0,.080)],(0,0,.0),10);C.append(np.full(B.n-n0,-1.));o=B.done(m,True);c=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');q=np.concatenate(C);c.data.foreach_set('color',np.stack([q,q,q,np.ones(len(q))],1).astype('f').ravel());me=o.data;bpy.data.objects.remove(o);return me
LT=[lotus(i) for i in range(6)]
def paperlamp(n,mid,end,e_):
    m,N,L=nodes(n);g=N.new('ShaderNodeVertexColor');g.layer_name='Col';sc=N.new('ShaderNodeSeparateColor');L.new(g.outputs[0],sc.inputs[0]);t_=noise(N,L,9.);e=N.new('ShaderNodeEmission');L.new(ramp(N,L,sc.outputs[0],(.0,mid),(1.,end)),e.inputs[0]);L.new(mth(N,L,'MULTIPLY',mth(N,L,'SUBTRACT',1.,mth(N,L,'MULTIPLY',sc.outputs[0],.70)),mth(N,L,'MULTIPLY',mth(N,L,'ADD',.80,mth(N,L,'MULTIPLY',t_,.40)),e_)),e.inputs[1]);air(N,L,e.outputs[0],.0060,.2);return m
gauze=paperlamp('gauze',(1.,.235,.060),(.62,.050,.014),1.25);gauze2=paperlamp('gauze2',(1.,.47,.15),(.70,.20,.05),1.15);cord=paint('cord',(.05,.02,.012),(.12,.04,.02),20)
def lantern(p,s_=1.,red=True,w=0.):
    p=np.array(p,float);G=Bag();u=np.linspace(0,1,15);pr=np.stack([(.062+.098*np.sin(np.pi*u)**.62)*s_,(-.155+.31*u)*s_],1);G.lathe(pr,p,24);g_=G.done(gauze if red else gauze2,True);g_.visible_shadow=False;q_=np.tile(np.abs(2*u-1)**1.7,24);c_=g_.data.color_attributes.new('Col','FLOAT_COLOR','POINT');c_.data.foreach_set('color',np.stack([q_,q_,q_,np.ones(len(q_))],1).astype('f').ravel());C=Bag()
    for i in range(12):a=i*math.tau/12;C.tube([p+np.array([r_*1.012*math.cos(a),r_*1.012*math.sin(a),z_]) for r_,z_ in pr[::2]],.0032*s_,4)
    for z_ in(-.165,.165):C.lathe([(0,-.014*s_),(.070*s_,-.014*s_),(.070*s_,.014*s_),(0,.014*s_)],p+np.array([0,0,z_*s_]),18)
    C.tube([p+np.array([0,0,.17*s_]),p+np.array([0,0,.42*s_])],.004*s_,5)
    for i in range(9):a=i*math.tau/9;C.tube([p+np.array([.012*math.cos(a),.012*math.sin(a),-.17])*s_,p+np.array([.024*math.cos(a),.024*math.sin(a),-.36])*s_],.0026*s_,4)
    C.done(cord,True)
    if w:lamp_l(p,w,(1,.45,.17),.13*s_)
def wordpanel(P_,png,kind,name):
    """a gridded surface that carries writing: 'carved' gilt in black lacquer, 'silk' ink on thin silk"""
    n,k=P_.shape[:2];U,V=np.meshgrid(np.linspace(0,1,n),np.linspace(0,1,k),indexing='ij');B=Bag();B.grid(P_);m,N,L=nodes(name);g=N.new('ShaderNodeTexImage');g.image=bpy.data.images.load(os.path.join(here,png));g.image.colorspace_settings.name='Non-Color';g.extension='CLIP';ink=g.outputs[0]
    if kind=='carved':
        t=noise(N,L,7.,(1,1,.25),6);t2=noise(N,L,34.);c=N.new('ShaderNodeMix');c.data_type='RGBA';L.new(ramp(N,L,t,(.35,(.010,.008,.007)),(.68,(.030,.020,.015))),c.inputs['A']);L.new(ramp(N,L,t2,(.34,(.30,.165,.045)),(.62,(.74,.47,.16))),c.inputs['B']);L.new(ink,c.inputs['Factor']);b=N.new('ShaderNodeBsdfPrincipled');L.new(c.outputs['Result'],b.inputs['Base Color']);L.new(mth(N,L,'MULTIPLY',ink,.70),b.inputs['Metallic']);b.inputs['Roughness'].default_value=.36;u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=.9;u.inputs['Distance'].default_value=.010;u.invert=True;L.new(ink,u.inputs['Height']);L.new(u.outputs[0],b.inputs['Normal']);e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(1.,.55,.18,1);L.new(mth(N,L,'MULTIPLY',ink,.055),e.inputs[1]);ad=N.new('ShaderNodeAddShader');L.new(b.outputs[0],ad.inputs[0]);L.new(e.outputs[0],ad.inputs[1]);sh=ad.outputs[0]
    else:
        t=noise(N,L,230.,(1,1,.10),3);t2=noise(N,L,230.,(.10,.10,1),3);w_=mth(N,L,'MULTIPLY',mth(N,L,'ADD',t,t2),.5);c=N.new('ShaderNodeMix');c.data_type='RGBA';L.new(ramp(N,L,w_,(.38,(.74,.74,.67)),(.62,(.93,.92,.84))),c.inputs['A']);c.inputs['B'].default_value=(.012,.013,.016,1);L.new(ink,c.inputs['Factor']);tr=N.new('ShaderNodeBsdfTranslucent');L.new(c.outputs['Result'],tr.inputs[0]);df=N.new('ShaderNodeBsdfDiffuse');L.new(c.outputs['Result'],df.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=.80;L.new(df.outputs[0],x.inputs[1]);L.new(tr.outputs[0],x.inputs[2]);tp=N.new('ShaderNodeBsdfTransparent');y=N.new('ShaderNodeMixShader');L.new(mth(N,L,'MINIMUM',mth(N,L,'ADD',.50,mth(N,L,'MULTIPLY',ink,.50)),1.),y.inputs[0]);L.new(tp.outputs[0],y.inputs[1]);L.new(x.outputs[0],y.inputs[2]);sh=y.outputs[0]
    air(N,L,sh,.0060,.2);o=B.done(m,True);me=o.data;l=me.uv_layers.new();co=np.stack([U,V],-1).reshape(-1,2);ix=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ix);l.data.foreach_set('uv',co[ix].astype('f').ravel());return o
# ---- the pavilion by the water
_local_lib=open(os.path.join(SET,'lib.py'),encoding='utf-8').read()
_join=dict(bpy=bpy,os=os,math=math,np=np,Vector=Vector,S=S,here=SET)
exec(_local_lib[_local_lib.index('class M:'):_local_lib.index('def V_(')],_join)
M=_join['M']
exec(compile(open(os.path.join(SET,'joinery.py'),encoding='utf-8').read(),'joinery.py','exec'),_join)

def pav():
    A=Bag();C=Bag();T_=Bag();rr=np.random.default_rng(3)
    for i in range(6):
        for sg,ax_,lo,hi in((-1,0,-2.83,2.83),(1,1,-2.41,2.66),(-1,1,-2.41,2.66)):            # courses bonded at the corners, faces flush
            e_=np.linspace(lo,hi,10 if ax_==0 else 9);e_[1:-1]+=.15*(1 if i%2 else -1)*.5
            for p_,q_ in zip(e_,e_[1:]):A.box(((p_+q_)/2,-2.62,-.12+i*.205) if ax_==0 else (sg*2.62,(p_+q_)/2,-.12+i*.205),(q_-p_-.012,.42,.196) if ax_==0 else (.42,q_-p_-.012,.196))
    A.box((0,0,.42),(5.0,4.8,1.05));A.box((0,0,1.045),(5.75,5.45,.11))
    for i in range(6):A.box((1.35,-2.98-i*.28,.93-i*.175-.35),(1.42,.295,.86))                       # water stairs, solid to the bottom, cheek stones either side, a post to tie a boat to
    for x in(.555,2.145):
        for i in range(6):A.box((x,-2.98-i*.28,1.00-i*.175-.40),(.17,.300,1.02))
    A.box((1.35,-4.72,-.20),(1.76,.55,.30))
    for sg in(-1,1):                                        # coping all round, a hand's breadth over the wall
        for u,v in zip(np.linspace(-2.94,2.94,8),np.linspace(-2.94,2.94,8)[1:]):A.box(((u+v)/2,sg*2.76,1.045),(v-u-.012,.34,.13))
        for u,v in zip(np.linspace(-2.58,2.58,7),np.linspace(-2.58,2.58,7)[1:]):A.box((sg*2.90,(u+v)/2,1.045),(.34,v-u-.012,.13))
    o_=A.done(ashlar);bev(o_,.014,2);xs=(-2.35,-.8,.8,2.35);ys=(-2.1,0.,2.1);S1=Bag();S2=Bag()
    for x in xs:
        for y in ys:
            if y==0 and abs(x)<1:continue
            ds=[]
            if abs(y)>1:ds+=[((0,y),.62),((0,-y),.46)]
            if abs(x)>2:ds+=[((x,0),.62),((-x,0),.46)]
            else:ds+=[((1,0),.46),((-1,0),.46)]
            dougong(T_,(x,y,3.40),ds,.62)
    _join['build'](globals())
    for x in(-1.57,0.,1.57):                                # one bearing set between columns on the long sides
        for y in(-2.1,2.1):dougong(T_,(x,y,3.40),[((0,y),.60),((1,0),.40),((-1,0),.40)],.56)
    for y in(-1.05,1.05):
        for x in(-2.35,2.35):dougong(T_,(x,y,3.40),[((x,0),.60),((0,1),.40),((0,-1),.40)],.56)
    for x in(-1.57,1.57):beamq(T_,(x,-2.05,3.66),(x,2.05,3.66),.16,.24)
    Ce=Bag()                                                # boards over the room, set back between the beams
    for i in range(20):Ce.box((-2.23+i*.2345,0,3.80),(.226,4.3,.03))
    Ce.done(trim)
    Fl=Bag();rf=np.random.default_rng(6)                # square grey bricks, worn unevenly
    paving(Fl,-2.72,2.72,-2.58,2.58,1.062,.50,rf)
    bev(Fl.done(brick_),.006,2)
    bev(T_.done(trim),.0025,2);roof_((0,0,3.80),1.,3.50,3.20,1.55,1.70,.55,rib=.20)
    for x in(-1.55,1.55):lantern((x,-2.35,2.72),1.12,True,34. if x>-1. else 14.)
    lantern((2.62,1.05,2.72),1.05,True,30.)
    B_=Bag()                                            # bamboo blinds, half rolled
    for x in(-1.57,):
        for z in np.arange(2.42,3.10,.021):B_.tube([(x-.68,2.06,z),(x+.68,2.06,z)],.0072,5)
        B_.tube([(x-.70,2.06,2.38),(x+.70,2.06,2.38)],.050,10)
    B_.done(bamboo,True)
def verses():                                           # two lines of Jiang Kui, carved and gilt, on the front posts; the first on the right
    Fr=Bag()
    for x,png in((.80,'w_lian1.png'),(-.80,'w_lian2.png')):
        w_,z0_,z1_=.118,1.36,3.05;u=np.linspace(-1,1,15);v=np.linspace(0,1,40);U,V=np.meshgrid(u,v,indexing='ij');y_=-2.1-.150+.030*U**2;wordpanel(np.stack([x+U*w_,y_,z0_+(z1_-z0_)*V],-1),png,'carved','lian'+str(x))
        for sg in(-1,1):Fr.tube([(x+sg*w_,-2.222,z0_),(x+sg*w_,-2.222,z1_)],.011,7)
        for z_ in(z0_,z1_):Fr.tube([(x+q*w_,-2.252+.030*q*q,z_) for q in np.linspace(-1,1,9)],.012,7)
    Fr.done(bronze_ if 'bronze_' in globals() else trim,True)
group(verses,(-6.4,2.15,0),.16)
exec(compile(open(os.path.join(here,'unroll.py') if os.path.exists(os.path.join(here,'unroll.py')) else os.path.join(here,'展卷.py'),encoding='utf-8').read().split("if __name__=='__main__'")[0],'unroll','exec'),UNR:={})
length,swing,ripple,radius,LMAX,LTIED=(UNR[k] for k in('length','swing','ripple','radius','LMAX','L0'))
SW=.74;NU,NV=17,150;_bx=-6.4+(-.17)*math.cos(.16)-1.93*math.sin(.16);_by=2.15+(-.17)*math.sin(.16)+1.93*math.cos(.16)
def scrollmat(back):
    m,N,L=nodes('scrollback' if back else 'scroll');w_=mth(N,L,'MULTIPLY',mth(N,L,'ADD',noise(N,L,260.,(1,1,.08),3),noise(N,L,260.,(.08,.08,1),3)),.5)
    if back:col=ramp(N,L,w_,(.38,(.30,.29,.24)),(.62,(.42,.41,.34)))
    else:g=N.new('ShaderNodeTexImage');g.image=bpy.data.images.load(os.path.join(SET,'w_scroll.png'));g.interpolation='Cubic';x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;L.new(g.outputs[0],x.inputs['A']);L.new(ramp(N,L,w_,(.36,(.90,.90,.90)),(.64,(1.,1.,1.))),x.inputs['B']);col=x.outputs['Result']
    d_=N.new('ShaderNodeBsdfDiffuse');L.new(col,d_.inputs[0]);r_=N.new('ShaderNodeBsdfTranslucent');L.new(col,r_.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=0. if back else .50;L.new(d_.outputs[0],x.inputs[1]);L.new(r_.outputs[0],x.inputs[2]);air(N,L,x.outputs[0],.0060,.2);return m
_U,_V=np.meshgrid(np.linspace(-1,1,NU),np.linspace(0,1,NV),indexing='ij');_B=Bag();_B.grid(np.stack([_U*SW/2,0*_U,-_V*LMAX],-1));SCR=_B.done(scrollmat(False),True);_l=SCR.data.uv_layers.new();_c=np.stack([(_U+1)/2,1-_V],-1).reshape(-1,2);_i=np.empty(len(SCR.data.loops),'i');SCR.data.loops.foreach_get('vertex_index',_i);_l.data.foreach_set('uv',_c[_i].astype('f').ravel())
_B=Bag();_B.lathe([(0,-SW/2-.001),(1.,-SW/2-.001),(1.,SW/2+.001),(0,SW/2+.001)],(0,0,0),40);ROLL=_B.done(scrollmat(True),True);knob=paint('knob',(.028,.012,.008),(.080,.034,.020),9,rough=.24)
_B=Bag();[_B.lathe([(0,sg*(SW/2)),(.0118,sg*(SW/2)),(.0118,sg*(SW/2+.012)),(.0165,sg*(SW/2+.016)),(.0175,sg*(SW/2+.030)),(.0140,sg*(SW/2+.042)),(0,sg*(SW/2+.044))],(0,0,0),22) for sg in(-1,1)];KNOB=_B.done(knob,True)
_B=Bag();_B.tube([(-SW/2-.016,0,.004),(SW/2+.016,0,.004)],.0085,10);[_B.tube([(sg*SW*.30,0,.010),(0,.0,.115)],.0026,5) for sg in(-1,1)];_B.tube([(0,0,.115),(0,0,.150)],.004,6);TOP=_B.done(frame if 'frame' in globals() else trim,True)
for o in(SCR,TOP):o.location=(_bx,_by,3.085);o.rotation_euler=(0,0,.16)
mount=Bag()
mount.box((0,.055,3.229),(.547,.133,.061))
for sg in (-1,1):mount.box((sg*.21,.004,3.203),(.029,.033,.025))
mount_object=bev(mount.done(frame),.004,3)
mount_object.location=(_bx,_by,0);mount_object.rotation_euler.z=.16
T_REL=.38+4*240/63                                    # let go on the downbeat of bar 4; it snaps taut on the next beat
def openscroll(t):
    u=t-T_REL;L=length(u);an=swing(u)+.0045*math.sin(t*1.25);r_=radius(L);s=_V*LMAX;out=np.minimum(s,L);y=out*math.sin(an)+ripple(u,out)*(1-.35*_U**2)+.0022*np.sin(_U*2.6+t*.8)*out/LMAX;z=-out*math.cos(an)
    lip=np.clip((s-L)/.004,0,1);y=y-lip*.0012;SCR.data.vertices.foreach_set('co',np.stack([_U*SW/2,y,z],-1).astype('f').ravel());SCR.data.update()
    ca,sa=math.cos(.16),math.sin(.16);yc=L*math.sin(an)-r_;zc=-L*math.cos(an);turn=(L-LTIED)/max(r_,.001)
    for o,k in((ROLL,r_),(KNOB,1.)):o.location=(_bx-yc*sa,_by+yc*ca,3.085+zc);o.scale=(k,k,1.);o.rotation_euler=(Matrix.Rotation(.16,3,'Z')@Matrix.Rotation(math.pi/2,3,'Y')@Matrix.Rotation(turn,3,'Z')).to_euler()
from mathutils import Matrix
lamp_l((_bx-.25,_by-1.55,2.95),15.,(1,.80,.60),.30)
group(pav,(-6.4,2.15,0),.16);lamp_l((-6.2,.9,2.35),9.,(1,.58,.30),.30);lamp_l((-6.0,3.2,2.5),7.,(1,.58,.30),.30)
def seat():
    B=Bag()
    for x in(-.27,.27):
        B.tube([(x,.24,0),(x,.245,.50),(x*.98,.27,.80),(x*.92,.30,1.08)],.019,9);B.tube([(x,-.24,0),(x,-.235,.50),(x,-.225,.74)],.018,9);B.tube([(x,.25,.76),(x*1.05,.02,.755),(x*1.0,-.235,.735)],.016,8)
    B.box((0,0,.50),(.60,.53,.035));B.tube([(-.31,.305,1.085),(-.15,.318,1.115),(0,.322,1.122),(.15,.318,1.115),(.31,.305,1.085)],.022,9);B.box((0,.285,.80),(.15,.016,.58))
    for z,y in((.12,-.24),(.17,.24)):B.tube([(-.27,y,z),(.27,y,z)],.013,7)
    for x in(-.27,.27):B.tube([(x,-.24,.15),(x,.24,.15)],.013,7)
    B.done(frame,True)
group(seat,(-4.93,1.18,1.11),2.75)                          # pushed back from the desk, as he left it
Cn=Bag();Cn.tube([(-4.33,2.62,1.12),(-4.17,2.71,1.95),(-4.13,2.735,2.12),(-4.17,2.74,2.20),(-4.25,2.72,2.21)],np.array([.0125,.0145,.0155,.015,.013]),10);Cn.done(bamboo,True)     # an old man's stick
BS_=open(os.path.join(here,'bankside.py'),encoding='utf-8').read();exec(compile(BS_[:BS_.index('def way():')],'bankedge','exec'))
# ---- the river of lamps
pos=[]
xq=lambda y:9.0+.115*y+.0026*y*y
road=lambda y:-.2+.148*(y+10.6)
def put(x,y,gap):
    if abs(x-road(y))<.62+.016*(y+10) or (y<5.4 and x<-3.1+.10*y) or x>xq(y)-.75 or (2.6<y<11.6 and x>xq(y)-4.6):return
    if all((x-p[0])**2+((y-p[1])*.9)**2>(gap+.003*max(y,0))**2 for p in pos):pos.append((x,y))
for sd in(-1,1):
    y=-5.6 if sd<0 else -4.4
    while y<82:
        w_=1.9+.050*(y+6)+1.1*math.sin(y*.21+sd);cx=road(y)+sd*w_+R.normal(0,.35+.012*y);n_=int(R.integers(3,8)) if R.random()<.74 else 1
        for q in range(n_):put(cx+R.normal(0,.40+.010*max(y,0)),y+R.normal(0,.46+.018*max(y,0)),.27)
        y+=R.uniform(1.0,3.6)+.045*max(y,0)
LAMPS=[]
for x,y in pos:o=bpy.data.objects.new('lt',LT[R.integers(6)]);LAMPS.append(o);land_=any(onbank(x+.045*q_,y+.155*q_) for q_ in(0,8,16,20));o['land']=int(land_);k=R.uniform(.74,1.18);o.location=(x,y,-.010*k);o.rotation_euler=(R.normal(0,.075),R.normal(0,.075),R.uniform(0,6.28));o.scale=(k,k,k*R.uniform(.92,1.1));S.collection.objects.link(o)
for x,y in sorted(pos,key=lambda p:p[1])[:40]:lamp_l((x,y,.150),R.uniform(.22,.62),(1,.45,.17),.035)
for o in S.collection.objects:
    if o.type=='LIGHT' and abs(o.data.shadow_soft_size-.035)<1e-4 and onbank(o.location.x,o.location.y+1.5,.9):o.data.energy=0.
# ---- houses along the bend, every one different, each turned a little with the river
def winmat(n,c_,e_):
    m,N,L=nodes(n);g=N.new('ShaderNodeNewGeometry');v=g.outputs['Random Per Island'];on=N.new('ShaderNodeMapRange');on.inputs['From Min'].default_value=.36;on.inputs['From Max'].default_value=.40;L.new(v,on.inputs['Value']);t_=noise(N,L,2.2);lv=mth(N,L,'ADD',.07,mth(N,L,'MULTIPLY',on.outputs[0],mth(N,L,'ADD',.40,mth(N,L,'MULTIPLY',v,.95))));e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*c_,1);L.new(mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',lv,mth(N,L,'ADD',.55,mth(N,L,'MULTIPLY',t_,.9))),e_*1.35),e.inputs[1]);air(N,L,e.outputs[0],.0078,.3);return m
wins=[winmat('w%d'%i,c_,e_) for i,(c_,e_) in enumerate((((1,.36,.095),.72),((1,.31,.075),.40),((1,.42,.13),.55),((.30,.22,.16),.07)))]
def house(seed,k,fl,w_,yard=True):
    rr=np.random.default_rng(seed)
    def f():
        global win
        z=1.15;A=Bag()
        for i in range(5):
            for j in range(int(w_*2.6)):A.box((-w_*1.25+j*.96+(.2 if i%2 else 0),-2.75,-.10+i*.25),(.94,.40,.24))
        A.box((0,0,.52),(w_*2.6,5.2,1.26));A.done(ashlar);w=w_;d=1.55
        for q in range(fl):
            win=wins[rr.choice(4,p=(.36,.30,.18,.16))];h=2.15-.25*q;storey((0,0,z),1.,w,d,h,int(3+w-q),rail_=q>0 or rr.random()<.4);z+=h+.02;top=q==fl-1;roof_((0,0,z),1.,w+1.0,d+1.0,(w-.4) if not top else max(w-.9,.5),1.5 if top else .62,.48 if top else .34,rib=.27);z+=.52;w-=.62;d-=.22
        for x in np.linspace(-w_*.8,w_*.8,3):
            if rr.random()<.8:lantern((x,-2.35,2.62),1.25,rr.random()<.7)
        S_=Bag()
        for i in range(5):S_.box((w_*.55,-3.05-i*.30,.92-i*.21),(1.5,.33,.20))
        S_.done(ashlar)
    return f
for i,(x,y,k,fl,w_,yw) in enumerate(((xq(9.5)+4.0,9.5,.96,1,2.7,-1.42),(xq(18)+3.9,18.,1.0,2,2.5,-1.36),(xq(27)+4.1,27.,1.0,1,3.0,-1.30),(xq(36.5)+4.2,36.5,1.05,3,2.7,-1.23),(xq(47)+4.4,47.,1.05,2,2.8,-1.16),(xq(58)+4.6,58.,1.1,1,2.6,-1.08),(xq(69)+5.,69.,1.15,2,2.8,-1.0),(-17.5,22.,1.0,2,2.8,1.20),(-14.5,29.,1.05,1,2.9,1.38),(-13.2,42.,1.1,2,2.7,1.45),(-10.5,57.,1.15,1,3.,1.35),(-6.,72.,1.2,2,2.8,1.2))):group(house(40+i,k,fl,w_),(x,y,0),yw,k)
win=wins[1];shore((9.5,118,0),1.25)
exec(compile(BS_[BS_.index('def way():'):],'bankside','exec'))
_pear=pear
def pear(o,H,seed,n):
    global R
    r=np.random.default_rng(seed);a=set(S.collection.objects);k=len(PEAR);_pear(o,H,seed,n);ob=PEAR[-1][0];me=ob.data;q=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',q);V=q.reshape(5,n,4,3);c=V[0,:,0].copy();m_=max(10,int(n/330));cen=c[r.integers(0,n,m_)];big=r.random(m_)<.45;i_=r.integers(0,m_,n);sp=np.where(big,.150,.062)[i_]*H/5;loose=r.random(n)<.07;tgt=np.where(loose[:,None],c,cen[i_]+r.normal(0,1,(n,3))*np.array([1,1,.72])*sp[:,None]);V+=(tgt-c)[None,:,None];me.vertices.foreach_set('co',V.astype('f').ravel());me.update()
# ---- trees: pear in flower and willow between the houses, ink-grey woods behind
for x,y,z,h,s_,n_ in((xq(13.8)+2.0,13.8,1.1,5.6,62,7000),(xq(23)+2.2,22.8,1.1,5.8,63,6000),(-10.6,8.2,.8,6.6,64,12000),(-12.2,23.,.9,6.,65,7000)):pear((x,y,z),h,s_,n_)
willow((xq(32)+1.7,32.,1.1),7.4,71,460,-1.7,1.1);willow((xq(5.2)+3.3,5.4,1.1),7.0,78,300,-.9,.92);willow((-11.6,35.5,.9),7.6,72,420,1.5,1.1)
G_=Bag();rk=np.random.default_rng(9)
for i in range(34):rock((7.5+rk.normal(0,.55)+(i//17)*1.0,-2.9+rk.normal(0,.7)+(i//17)*2.2,.02+rk.uniform(-.05,.2)),rk.uniform(.18,.62),500+i,G_)
G_.done(ashlar,True)
for i,(x,y,s_) in enumerate(((18,9,3.2),(20,20,3.6),(23,31,3.9),(28,43,4.2),(34,56,4.6),(-21,16,3.3),(-20,30,3.7),(-19,45,4.),(-15.,62,4.4),(1.5,92,4.),(-7,90,4.6),(20,92,4.8),(27,97,5.2))):crown((x,y,2.2+s_*.62),s_,4200,300+i)
hills(150,-260,260,15,83,.040,(.024,.044,.056),.95)
for x,y,z,w_ in((xq(18)+.9,18.,2.5,22.),(xq(27)+.9,27.,2.5,20.)):lamp_l((x,y,z),w_,(1,.50,.22),.35)
for x,y,z,h,s_,n_ in((6.75,-3.3,.05,7.8,81,9500),(-11.4,7.5,.9,6.2,83,9000)):pear((x,y,z),h,s_,n_)
bpy.ops.object.select_all(action='DESELECT') if bpy.ops.object.select_all.poll() else None
B=Bag();rp_=np.random.default_rng(12)
for i in range(420):
    air_=False;c_=np.array([rp_.uniform(-6,8),rp_.uniform(-8,16),rp_.uniform(.3,5.4)]) if air_ else np.array([rp_.normal(4.6,1.9),rp_.uniform(-6,9),.006]);a_=rp_.normal(0,1,3) if air_ else np.array([rp_.normal(0,.08),rp_.normal(0,.08),1.]);a_/=np.linalg.norm(a_);u=np.cross(a_,[.3,.8,.5]);u/=np.linalg.norm(u);v=np.cross(a_,u);s_=rp_.uniform(.022,.036)
    B.add([c_-u*s_,c_-u*s_*.2+v*s_*.62+a_*s_*.18,c_+u*s_,c_-u*s_*.2-v*s_*.62+a_*s_*.18],[(0,1,2,3)])
B.done(petal)
rq_=np.random.default_rng(23);Quay_=Bag();Rl_=Bag()
y=-1.0
while y<74:
    l_=.98;yw=math.pi/2-math.atan(.115+.0052*y);x=xq(y)
    for i in range(6):Quay_.box((x+.02*i+rq_.normal(0,.012),y+(.42 if i%2 else 0),-.14+i*.205),(l_*.985,.46,.194),yw)
    Quay_.box((x+.62,y,1.10),(l_*1.002,1.75,.10),yw);y+=l_
for y in np.arange(-.6,72,1.9):
    if 6.2<y<9.2:continue
    x=xq(y)+.10;yw=math.pi/2-math.atan(.115+.0052*y);Quay_.box((x,y,1.46),(.17,.17,.66),yw);Quay_.lathe([(0,0),(.10,.01),(.11,.05),(.07,.08),(.10,.13),(.07,.20),(0,.23)],(x,y,1.78),12)
    if not 4.4<y<9.:x2=xq(y+1.9)+.10;Quay_.tube([(x,y,1.62),(x2,y+1.9,1.62)],.052,7);Quay_.tube([(x,y,1.36),(x2,y+1.9,1.36)],.036,6)
for i in range(8):Quay_.box((xq(7.7)-.22-i*.27,7.7,1.02-i*.165),(.30,2.4,.17))                       # steps down to the water
for yy in(6.35,9.05):Quay_.box((xq(7.7)-1.0,yy,.42),(2.2,.20,.62),0)
bev(Quay_.done(ashlar),.018,2)
Pl=Bag();spots=[(y,xq(y)+.62) for y in(1.6,5.6,13.6,22.6,32.,42.,53.)]
for k_,(y,x) in enumerate(spots):Pl.tube([(x,y,1.1),(x,y,3.55)],.045,9);Pl.tube([(x,y,3.42),(x-.42,y,3.50),(x-.60,y,3.40)],.026,7);lantern((x-.60,y,2.98),1.05,True,44. if k_<4 else 0.)
for yy in(6.35,9.05):Pl.tube([(xq(7.7)-1.75,yy,-.6),(xq(7.7)-1.75,yy,1.25)],.075,9)
Pl.done(trim,True)
sm=src[src.index('def sampan('):];sm=sm[:sm.index('\nsampan((')].replace("person(T(np.array([[1.15,0,.13]]))[0],yaw-math.pi/2+.5,1.,robe,False)","exec(compile(open(os.path.join(here,'hood.py'),encoding='utf-8').read(),'hood','exec'),dict(globals(),**locals()))").replace("Q.done(lamp_,True)","Q.done(glow('boatlamp',(1,.36,.10),1.15),True)");exec(compile(sm,'sampan','exec'))
sampan((xq(7.0)-3.45,6.4,0),math.pi/2+.16)
Rp=Bag();Rp.tube([(xq(9)-1.75,9.05,1.0),(xq(9)-2.6,9.35,.42),(xq(9)-3.75,9.55,.60)],.018,6);Rp.done(plank,True)
sampan((xq(29)-1.5,28.5,0),math.pi/2-.30)
for o_ in S.collection.objects:
    if o_.type=='LIGHT' and o_.data.name.startswith('in') or o_.type=='LIGHT' and abs(o_.data.energy-34)<.01 and o_.location.z<2.2:o_.data.energy*=.42
blades(6.9,-2.6,.55,.40,260,.6,1.5,-.05,reed);blades(8.4,.6,.5,.5,220,.5,1.3,-.05,reed)
# ---- mist lying on the river
def veil_(y,z1_,a_,sc,seed,xs=(-190,230)):
    m,N,L=nodes('veil');g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);t=noise(N,L,sc,(1,1,3.4),5);u=mth(N,L,'DIVIDE',s.outputs['Z'],z1_);fall=mth(N,L,'MULTIPLY',mth(N,L,'POWER',mth(N,L,'MAXIMUM',mth(N,L,'SUBTRACT',1.,u),0.),1.6),mth(N,L,'MINIMUM',mth(N,L,'MULTIPLY',u,7.),1.));q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs['From Min'].default_value=.34;q.inputs['From Max'].default_value=.74;L.new(t,q.inputs['Value']);al=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',q.outputs[0],fall),a_)
    e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(.090,.135,.160,1);tr=N.new('ShaderNodeBsdfTransparent');x=N.new('ShaderNodeMixShader');L.new(al,x.inputs[0]);L.new(tr.outputs[0],x.inputs[1]);L.new(e.outputs[0],x.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(x.outputs[0],o.inputs[0]);ob=mesh([(xs[0],y,0),(xs[1],y,0),(xs[1],y,z1_),(xs[0],y,z1_)],[(0,1,2,3)],m);ob.visible_shadow=False
veil_(9,1.4,.34,.20,6);veil_(20,3.4,.55,.11,7);veil_(13,2.4,.50,.16,1);veil_(31,4.6,.66,.070,2);veil_(52,7.5,.78,.040,3);veil_(80,12.,.86,.024,4);veil_(112,17.,.88,.018,5)

l=bpy.data.lights.new('sun','SUN');l.energy=1.75;l.color=(.68,.83,1.);l.angle=.05;o=bpy.data.objects.new('sun',l);o.rotation_euler=(MOON*-1).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
l=bpy.data.lights.new('f','AREA');l.energy=330;l.size=12.;l.color=(.52,.68,.82);o=bpy.data.objects.new('f',l);o.location=(3,-18,11);o.rotation_euler=(Vector((-1,4,1.5))-o.location).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False;S.collection.objects.link(o)
c=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',c);S.collection.objects.link(cam);cam.location=(-.2,-10.6,2.60);cam.rotation_euler=(Vector((1.25,14,4.05))-cam.location).to_track_quat('-Z','Y').to_euler();c.lens=27;c.clip_start=.05;c.clip_end=900;c.dof.use_dof=True;c.dof.focus_distance=19.;c.dof.aperture_fstop=.80;S.camera=cam

# ================================================= the move: bars 0-5, 0.00-19.43 s, one unbroken take
import time
FPS=24
def e(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def rail(t,K):
    T=[k[0] for k in K];V=np.array([k[1:] for k in K],float);t=min(max(t,T[0]),T[-1]);i=min(max(int(np.searchsorted(T,t))-1,0),len(T)-2);h=T[i+1]-T[i];u=(t-T[i])/h
    def m(j):
        if j in(0,len(T)-1):return V[0]*0
        a=(V[j]-V[j-1])/(T[j]-T[j-1]);b=(V[j+1]-V[j])/(T[j+1]-T[j]);w=(T[j+1]-T[j])/(T[j+1]-T[j-1]);m_=a*w+b*(1-w);lo_=np.minimum(np.abs(a),np.abs(b))*2.2;return np.where(a*b<=0,0.,np.sign(m_)*np.minimum(np.abs(m_),lo_))    # never past the mark
    m0,m1=m(i),m(i+1)
    if i==0:m0=(V[1]-V[0])/h*.9
    return V[i]*(2*u**3-3*u*u+1)+m0*h*(u**3-2*u*u+u)+V[i+1]*(3*u*u-2*u**3)+m1*h*(u**3-u*u)
exec(compile(open(os.path.join(here,'steady.py'),encoding='utf-8').read(),'steady','exec'))
K=[(0.,.75,-10.2,.62, -4.0,4.,1.05, 26,3.4),(2.5,.25,-10.2,1.05, -5.0,8.,1.75, 26,4.2),(4.8,-.9,-9.8,1.85, -6.6,12.,2.30, 26,12.),(7.0,-2.7,-7.6,2.40, -6.9,7.,1.60, 27,8.5),(9.2,-4.9,-3.7,2.62, -6.0,5.,2.10, 28,6.),(10.9,-6.02,-.55,2.56, -6.2,2.1,1.92, 33,2.6),(12.2,-6.31,1.17,2.30, -6.255,1.875,1.865, 41,.84),(13.7,-6.33,1.20,2.29, -6.275,1.88,1.865, 42,.80),(15.3,-6.41,1.00,2.20, -6.62,4.2,2.44, 29,3.1),(16.5,-6.52,1.42,2.27, -6.9888,4.0099,2.43, 31,2.62),(17.5,-6.8706,3.2770,2.3711, -6.9888,4.0099,2.3711, 42,0.7425),(18.2,-6.8706,3.2770,2.3711, -6.9888,4.0099,2.3711, 42,0.7425),(19.5,-6.8706,3.2770,2.3711, -6.9888,4.0099,2.3711, 42,0.7425)]
# Keep the shift used to clear the jamb in the released wide shot.
K=[(k[0],k[1]+.1135*(q:=min(1,max(0,(k[0]-14.0)/2.4))),k[2]+.0183*q,k[3],k[4]+.1135*q,k[5]+.0183*q,*k[6:]) for k in K]
hero=bpy.data.objects.new('hero',LT[1]);S.collection.objects.link(hero);hl=lamp_l((0,0,.15),1.5,(1,.45,.17),.035)
H=[(0.,-1.05,-6.35),(3.,-1.50,-5.0),(6.,-2.60,-2.35),(8.,-3.08,-1.05),(10.2,-3.13,-.90),(13.,-2.2,.3),(19.5,0.,4.6)]
L0=[(o,o.location.copy(),o.rotation_euler.copy(),R.uniform(0,6.28),R.uniform(.75,1.25)) for o in LAMPS];PL=[]
for o in S.collection.objects:
    if o.type=='LIGHT' and abs(o.data.shadow_soft_size-.035)<1e-4 and o is not hl:
        j=min(range(len(L0)),key=lambda k:(L0[k][1].x-o.location.x)**2+(L0[k][1].y-o.location.y)**2);PL.append((o,j))
pm=bpy.data.meshes.new('pt');pm.from_pydata([(-1,0,0),(-.2,.62,.18),(1,0,0),(-.2,-.62,.18)],[],[(0,1,2,3)]);pm.materials.append(petal);AP=[]
for i in range(130):o=bpy.data.objects.new('pt',pm);o.scale=(R.uniform(.018,.030),)*3;S.collection.objects.link(o);AP.append((o,np.array([R.uniform(-9,9),R.uniform(-8.,15),R.uniform(0,6)]),R.uniform(.22,.45),R.uniform(0,6.28)))
WV=[q for q in bpy.data.materials['water'].node_tree.nodes if q.type=='MAPPING'];MS=[(q,1+.25*k) for k,m in enumerate(m for m in bpy.data.materials if m.name.startswith('veil')) for q in m.node_tree.nodes if q.type=='MAPPING']
for o in LAMPS:
    if o['land']:o.scale=(1e-4,)*3
MOTION={}
exec(compile(open(os.path.join(SET,'move.py'),encoding='utf-8').read(),'move.py','exec'),MOTION)
L_=open(os.path.join(SET,'lib.py'),encoding='utf-8').read();Y_=open(os.path.join(SET,'ye.py'),encoding='utf-8').read();ns=dict(bpy=bpy,np=np,math=math,os=os,S=S,Vector=Vector,here=SET,R=np.random.default_rng(7),FPS=24);exec(L_[L_.index('def e(a,b,t)'):L_.index('# ---------------------------------------------------------------- camera')],ns);ns.update(FOG=(.150,.215,.240),FK=.0011,FLOW=2.6,FH=9.);exec(Y_,ns)
for o in S.collection.objects:
    if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('hill'):o.hide_render=True
hm=ns['hillmat']('mt',(.016,.030,.038),(.050,.074,.086))
for a in((-170,330,190,100,40,1),(-40,430,210,110,38,2),(120,350,170,90,34,3),(270,420,210,110,48,4),(-360,430,220,110,54,6),(420,380,190,100,44,8)):ns['hill'](*a,hm)

if IS_EXIT:
    for o in(SCR,ROLL,KNOB,TOP):o.hide_render=True
    hk=paint('hook',(.030,.026,.020),(.085,.070,.048),12,rough=.4);B=Bag()
    for sg in(-1,1):B.tube([(sg*.21,0,3.20),(sg*.21,0,3.115),(sg*.21,-.022,3.090),(sg*.21,-.040,3.104),(sg*.21,-.040,3.120)],.0050,8)
    HK=B.done(hk,True);HK.location=(_bx,_by,0);HK.rotation_euler=(0,0,.16);rdc=paint('redc49',(.26,.012,.010),(.50,.030,.022),60);CDS=[]
    for sg,ln in((-1,.46),(1,.30)):
        B=Bag();u=np.linspace(0,1,26);B.tube(np.stack([.006*np.sin(u*5),.004*np.sin(u*4+1),-ln*u],1),.0026,7);B.lathe([(0,-.010),(.0062,-.004),(.0062,.004),(0,.010)],(0,0,-ln),12)
        for k_ in range(26):a_=k_*2.4;B.tube([(.002*math.cos(a_),.002*math.sin(a_),-ln-.004),(.0065*math.cos(a_),.0065*math.sin(a_),-ln-.060)],.0008,4)
        o=B.done(rdc,True);o.location=(_bx+sg*.21*math.cos(.16)+.040*math.sin(.16),_by+sg*.21*math.sin(.16)-.040*math.cos(.16),3.106);CDS.append((o,ln))
    OX,OY=_bx,_by
    K=[(0.,OX+.55,OY-1.05,2.52, OX-.02,OY+.10,2.84, 46,1.25),(3.2,OX+.42,OY-1.55,2.36, OX+.10,OY+.6,2.60, 38,1.8),(6.6,OX+.62,OY-2.05,2.22, OX+1.35,OY+4.,2.10, 30,9.),(9.4,OX+.98,OY-1.35,2.26, OX+2.6,OY+8.,1.95, 30,20.),(12.2,OX+1.25,OY-.70,2.30, OX+3.4,OY+9.,1.95, 32,24.)]
def pose(f):
    tt=f/FPS
    t=tt+(34. if IS_EXIT else 0.)
    v=rail(tt,K)
    E,D=steady(K,rail,tt)
    E=np.asarray(E,dtype=float).copy()
    if IS_EXIT:
        e1,d1,lens,fd,ap=MOTION['leave'](f,E,D,v[6],v[7],2.8)
    else:
        bob=.018*math.sin(t*1.2)*(1-e(8,11,t))
        E[2]+=bob
        D=np.asarray(D);D[2]-=bob
        D=D/np.linalg.norm(D)
        e1,d1,lens,fd,ap=MOTION['enter'](f,E,D,v[6],v[7],1.1+2.6*e(9.5,11.8,t),_bx,_by,swing,t-T_REL)
    return e1,Vector(d1).to_track_quat('-Z','Y'),lens,fd,ap

def setcamera(f):
    eye,rot,lens,focus,stop=pose(f)
    cam.location=eye
    cam.rotation_quaternion=rot
    c.lens=lens
    c.dof.focus_distance=focus
    c.dof.aperture_fstop=stop

cam.rotation_mode='QUATERNION'
def expose():
    # Only the camera is animated in the shutter interval. The scene including
    # the cords and the water is evaluated independently at the centre of f.
    n=280 if IS_EXIT else 478
    last=None
    for i in range(-1,n+1):
        setcamera(i)
        q=cam.rotation_quaternion.copy()
        if last is not None:q.make_compatible(last)
        cam.rotation_quaternion=q
        last=q
        for ob,prop in ((cam,'location'),(cam,'rotation_quaternion'),(c,'lens'),
                          (c.dof,'focus_distance'),(c.dof,'aperture_fstop')):
            ob.keyframe_insert(data_path=prop,frame=i)
    S.frame_start=0
    S.frame_end=n-1
    S.render.use_motion_blur=True

def setup(f):
    tt=f/FPS
    t=tt+(34. if IS_EXIT else 0.)
    setcamera(f)
    if IS_EXIT:
        for ob,ln in CDS:
            w0=math.sqrt(9.81/(ln*.8))
            ob.rotation_euler=(.060*math.exp(-tt*.16)*math.sin(tt*w0+ln*9),
                               .045*math.exp(-tt*.12)*math.cos(tt*w0+1),.16)
    # everything on the water goes slowly down the stream, each lamp rocking in its own time
    for o,p,q,ph,k in L0:
        dx=.045*k*t;dy=.155*k*t;o.location=(p.x+dx+.03*math.sin(t*.5+ph),p.y+dy,p.z+.007*math.sin(t*1.5+ph));o.rotation_euler=(q.x+.045*math.sin(t*1.25+ph),q.y+.045*math.cos(t*1.05+ph),q.z+.05*t*(k-1)*4)
    for o,j in PL:o.location=L0[j][0].location+Vector((0,0,.15))
    h=rail(t,H);hero.location=(h[0],h[1],-.006+.008*math.sin(t*1.4));hero.rotation_euler=(.045*math.sin(t*1.2),.045*math.cos(t*.95),.16*t);hl.location=hero.location+Vector((0,0,.15))
    if not IS_EXIT:openscroll(t)
    for o,p,vv,ph in AP:z=(p[2]-vv*t)%6;o.location=(p[0]+.30*math.sin(t*.9+ph)+.16*t,p[1]+.12*math.cos(t*.7+ph),z+.03);o.rotation_euler=(t*1.1+ph,.8*math.sin(t*1.4+ph),t*.7)
    for q in WV:q.inputs['Location'].default_value=(.05*t,-.30*t,.11*t)
    for q,k in MS:q.inputs['Location'].default_value=(.16*k*t,0,.03*t)
Q=S.render;Q.engine='CYCLES';C=S.cycles
if 'GPU' in AR:
    pf=bpy.context.preferences.addons['cycles'].preferences;pf.compute_device_type='OPTIX';pf.get_devices()
    for d_ in pf.devices:d_.use=d_.type=='OPTIX'
    C.device='GPU'
C.samples=SP_;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=6;C.transparent_max_bounces=12;C.sample_clamp_indirect=3;Q.resolution_x,Q.resolution_y=W_,W_*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=1.05
if bpy.app.version>=(5,0,0):T=bpy.data.node_groups.new('comp','CompositorNodeTree');T.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');S.compositing_node_group=T;rl=T.nodes.new('CompositorNodeRLayers');co=T.nodes.new('NodeGroupOutput')
else:S.use_nodes=True;T=S.node_tree;rl=next(n for n in T.nodes if n.type=='R_LAYERS');co=next(n for n in T.nodes if n.type=='COMPOSITE')
gg=T.nodes.new('CompositorNodeGlare')
if 'Type' in gg.inputs:gg.inputs['Type'].default_value='Fog Glow'
else:gg.glare_type='FOG_GLOW'
for k,v in(('Threshold',1.),('Strength',.40),('Size',.6)):
    if k in gg.inputs:gg.inputs[k].default_value=v
T.links.new(rl.outputs['Image'],gg.inputs['Image']);T.links.new(gg.outputs['Image'],co.inputs[0]);C.seed=3;Q.use_persistent_data=True;C.denoising_use_gpu='GPU' in AR
for m_ in bpy.data.materials:m_.cycles.emission_sampling='NONE'
Q.image_settings.compression=8
Q.fps=24
if 'CROP' in A_:
    Q.use_border=True;Q.use_crop_to_border=True
    k=A_.index('CROP')
    Q.border_min_x,Q.border_max_x,Q.border_min_y,Q.border_max_y=map(float,A_[k+1].split(','))

# Optional low-bounce contact-sheet pass. The production invocation uses full Cycles.
w.cycles.sampling_method='MANUAL'
w.cycles.sample_map_resolution=256
if 'PREVIEW' in A_:
    C.max_bounces=2;C.diffuse_bounces=1;C.glossy_bounces=1
    C.use_adaptive_sampling=True;C.adaptive_min_samples=1;C.adaptive_threshold=.26
    C.light_sampling_threshold=.04
    Q.image_settings.color_mode='RGB'
print('VERTICES',sum(len(obj.data.vertices) for obj in S.objects if obj.type=='MESH' and not obj.hide_render),flush=True)
print('UNIQUE',sum(len(me.vertices) for me in bpy.data.meshes if me.users),flush=True)
# Full production uses a short centred shutter. The low-bounce preview uses
# instantaneous exposures so that adjacent samples can be compared directly.
if 'PREVIEW' not in A_:expose()
for f in LIST_:
    p=f'{OUT}/f{f:04d}.png'
    if os.path.exists(p):continue
    a=time.time()
    if Q.use_motion_blur:
        S.frame_set(f)
        # Faster relative motion at the near post. Keep the grain legible,
        # then let the shutter open again as the lens clears the rail.
        if IS_EXIT:
            ease=MOTION['smooth']
            close=ease(171,226,f)*(1.-ease(249,276,f))
            Q.motion_blur_shutter=(.28-.188*close)*ease(24,45,f)
        else:
            Q.motion_blur_shutter=.32
    setup(f)
    Q.filepath=p+'.tmp.png'
    bpy.ops.render.render(write_still=True)
    os.replace(p+'.tmp.png',p)
    print('FRAME',f,'%.1fs'%(time.time()-a),flush=True)
print('DONE')
