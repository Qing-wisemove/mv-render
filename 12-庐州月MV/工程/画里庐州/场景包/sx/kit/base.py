"""庐州月: an original lake scene built from nothing.  blender -b -t N -P lake.py -- out.png WIDTH SAMPLES SECONDS"""
import bpy,sys,math
import numpy as np
from mathutils import Vector
A=sys.argv[sys.argv.index('--')+1:];out,W,SPP,SEC=A[0],int(A[1]),int(A[2]),float(A[3])
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;R=np.random.default_rng(21)
MOON=Vector((60,400,84));FOG=(.150,.215,.240)
# ------------------------------------------------ materials, all with the same air in them
def nodes(n):
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree.nodes;L=m.node_tree.links;N.clear();return m,N,L
def mth(N,L,op,a,b=0.,c=None):
    k=N.new('ShaderNodeMath');k.operation=op
    for i,v in enumerate((a,b) if c is None else (a,b,c)):
        if isinstance(v,(int,float)):k.inputs[i].default_value=v
        else:L.new(v,k.inputs[i])
    return k.outputs[0]
def air(N,L,sh,k=.0085,low=.55):
    cd=N.new('ShaderNodeCameraData');g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0])
    d=mth(N,L,'MULTIPLY',cd.outputs['View Distance'],k);lo=mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',mth(N,L,'ABSOLUTE',s.outputs['Z']),-.75));d=mth(N,L,'MULTIPLY',d,mth(N,L,'ADD',1.,mth(N,L,'MULTIPLY',lo,low*4)));f=mth(N,L,'SUBTRACT',1.,mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',d,-1.)))
    e=N.new('ShaderNodeEmission');e.inputs[0].default_value=(*FOG,1);x=N.new('ShaderNodeMixShader');L.new(f,x.inputs[0]);L.new(sh,x.inputs[1]);L.new(e.outputs[0],x.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(x.outputs[0],o.inputs[0])
def noise(N,L,scale,stretch=(1,1,1),detail=6):
    g=N.new('ShaderNodeNewGeometry');mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=stretch;L.new(g.outputs['Position'],mp.inputs[0]);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=detail;L.new(mp.outputs[0],t.inputs[0]);return t.outputs[0]
def ramp(N,L,f,*st):
    r=N.new('ShaderNodeValToRGB');E=r.color_ramp.elements;E[0].position,E[0].color=st[0][0],(*st[0][1],1);E[1].position,E[1].color=st[-1][0],(*st[-1][1],1)
    for p,c in st[1:-1]:q=E.new(p);q.color=(*c,1)
    L.new(f,r.inputs[0]);return r.outputs[0]
def paint(n,a,b,scale=3.,stretch=(1,1,1),trans=0.,rough=.8,bump=.3,k=.0085):
    m,N,L=nodes(n);t=noise(N,L,scale,stretch);c=ramp(N,L,t,(.32,a),(.68,b));d=N.new('ShaderNodeBsdfPrincipled');L.new(c,d.inputs['Base Color']);d.inputs['Roughness'].default_value=rough;d.inputs['Specular IOR Level'].default_value=.25
    if bump:u=N.new('ShaderNodeBump');u.inputs['Strength'].default_value=bump;u.inputs['Distance'].default_value=.02;L.new(t,u.inputs['Height']);L.new(u.outputs[0],d.inputs['Normal'])
    sh=d.outputs[0]
    if trans:q=N.new('ShaderNodeBsdfTranslucent');L.new(c,q.inputs[0]);x=N.new('ShaderNodeMixShader');x.inputs[0].default_value=trans;L.new(sh,x.inputs[1]);L.new(q.outputs[0],x.inputs[2]);sh=x.outputs[0]
    air(N,L,sh,k);return m
def glow(n,c,e,k=.002):
    m,N,L=nodes(n);q=N.new('ShaderNodeEmission');q.inputs[0].default_value=(*c,1);q.inputs[1].default_value=e;air(N,L,q.outputs[0],k,.1);return m
lacquer=paint('lacquer',(.17,.030,.020),(.36,.075,.045),7,(1,1,1),rough=.5);plank=paint('plank',(.055,.045,.038),(.17,.140,.115),9,(8,1,1));post=paint('post',(.04,.034,.03),(.11,.092,.078),11,(6,6,1));bark=paint('bark',(.018,.016,.016),(.075,.066,.060),16,(1,1,.25),bump=.8)
leaf=paint('leaf',(.060,.100,.050),(.155,.215,.095),1.2,trans=.45,bump=0);petal=paint('petal',(.70,.75,.70),(.93,.94,.90),8,trans=.40,bump=0);stamen=paint('stamen',(.28,.09,.07),(.45,.22,.10),8,bump=0);reed=paint('reed',(.065,.075,.045),(.21,.19,.12),2.,trans=.3,bump=0)
stone=paint('stone',(.075,.085,.088),(.20,.215,.21),1.6,bump=.8);earth=paint('earth',(.022,.030,.022),(.075,.090,.055),2.4,bump=.7);roof=paint('roof',(.018,.024,.028),(.055,.066,.072),6,(1,6,1));plaster=paint('plaster',(.24,.27,.27),(.42,.44,.42),1.4);mat_=paint('mat',(.10,.075,.045),(.26,.20,.12),22,(1,7,1),bump=.8);robe=paint('robe',(.045,.075,.10),(.10,.15,.18),6,(4,4,1));gown=paint('gown',(.62,.68,.66),(.90,.92,.88),6,(4,4,1),trans=.25);hair=paint('hair',(.008,.008,.010),(.02,.02,.024),20)
lamp_=glow('lamp',(1,.50,.17),5.5);win=glow('win',(1,.52,.20),1.6)
# ------------------------------------------------ meshes
def mesh(V,F,m,smooth=False,name='o'):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]);me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    o=bpy.data.objects.new(name,me);S.collection.objects.link(o);return o
class Bag:
    def __init__(s):s.V=[];s.F=[];s.n=0
    def add(s,V,F):V=np.asarray(V,float).reshape(-1,3);s.V.append(V);s.F+=[tuple(i+s.n for i in f) for f in F];s.n+=len(V)
    def grid(s,P,wrap=False):
        a,b=P.shape[:2];s.add(P,[(i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+j+1,i*b+j+1) for i in range(a if wrap else a-1) for j in range(b-1)])
    def box(s,c,d,yaw=0.):
        x,y,z=np.array(d)/2;q=np.array([(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)],float);ca,sa=math.cos(yaw),math.sin(yaw);q=np.stack([q[:,0]*ca-q[:,1]*sa,q[:,0]*sa+q[:,1]*ca,q[:,2]],1);s.add(q+np.array(c),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    def tube(s,P,r,n=7):
        P=np.asarray(P,float);r=np.broadcast_to(r,(len(P),));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;u=np.cross(T,[.31,.17,.93]);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;v=np.cross(T,u);a=np.linspace(0,math.tau,n,endpoint=False)[:,None,None];s.grid(P[None]+(u[None]*np.cos(a)+v[None]*np.sin(a))*r[None,:,None],True)
    def lathe(s,pr,o,n=20,sq=(1,1)):
        pr=np.array(pr,float);a=np.linspace(0,math.tau,n,endpoint=False)[:,None];s.grid(np.stack([o[0]+pr[None,:,0]*np.cos(a)*sq[0],o[1]+pr[None,:,0]*np.sin(a)*sq[1],o[2]+np.broadcast_to(pr[None,:,1],(n,len(pr)))],-1),True)
    def done(s,m,smooth=False):return mesh(np.concatenate(s.V),s.F,m,smooth)
def fb(x,seed,o=6,h=.52):
    r=np.random.default_rng(seed);y=0*x
    for i in range(o):g=r.uniform(-1,1,4096);u=x*2.**i+r.uniform(0,900);k=np.floor(u).astype(int);f=u-k;f=f*f*(3-2*f);y=y+h**i*(g[k%4096]*(1-f)+g[(k+1)%4096]*f)
    return y
# ------------------------------------------------ sky: pigment let into wet paper
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;N.clear();tc=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],s.inputs[0]);z=s.outputs['Z'];base=ramp(N,L,z,(0.,(.150,.215,.240)),(.10,(.120,.190,.225)),(.30,(.045,.092,.128)),(.75,(.012,.030,.052)))
def wash(sc,st,d):mp=N.new('ShaderNodeMapping');mp.inputs['Scale'].default_value=st;L.new(tc.outputs['Generated'],mp.inputs[0]);t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=sc;t.inputs['Detail'].default_value=8;t.inputs['Distortion'].default_value=d;L.new(mp.outputs[0],t.inputs[0]);return t.outputs[0]
a=wash(2.6,(1,1,4.2),1.1);b=wash(6.5,(1,1,5.5),1.8);v=mth(N,L,'ADD',mth(N,L,'MULTIPLY',a,.68),mth(N,L,'MULTIPLY',b,.32));f=ramp(N,L,v,(.38,(.52,.60,.66)),(.50,(.95,.97,1.)),(.56,(1.30,1.26,1.18)),(.68,(1.85,1.75,1.58)))
x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;L.new(base,x.inputs['A']);L.new(f,x.inputs['B'])
nm=N.new('ShaderNodeVectorMath');nm.operation='DOT_PRODUCT';md=MOON.normalized();nm.inputs[1].default_value=md;L.new(tc.outputs['Generated'],nm.inputs[0]);ang=mth(N,L,'ARCCOSINE',mth(N,L,'MINIMUM',nm.outputs['Value'],.999999))
h=mth(N,L,'ADD',mth(N,L,'MULTIPLY',mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',ang,-13.)),.55),mth(N,L,'MULTIPLY',mth(N,L,'EXPONENT',mth(N,L,'MULTIPLY',ang,-3.4)),.20))
q=N.new('ShaderNodeMix');q.data_type='RGBA';q.blend_type='ADD';q.inputs['Factor'].default_value=1;hc=N.new('ShaderNodeMix');hc.data_type='RGBA';hc.inputs['A'].default_value=(0,0,0,1);hc.inputs['B'].default_value=(.80,.86,.74,1);L.new(h,hc.inputs['Factor']);L.new(x.outputs['Result'],q.inputs['A']);L.new(hc.outputs['Result'],q.inputs['B']);bg=N.new('ShaderNodeBackground');L.new(q.outputs['Result'],bg.inputs[0]);bg.inputs[1].default_value=1.;wo=N.new('ShaderNodeOutputWorld');L.new(bg.outputs[0],wo.inputs[0])
m,N,L=nodes('moon');g=N.new('ShaderNodeTexCoord');t=N.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=1.7;t.inputs['Detail'].default_value=7;t.inputs['Distortion'].default_value=.6;L.new(g.outputs['Object'],t.inputs[0]);c=ramp(N,L,t.outputs[0],(.40,(.62,.62,.52)),(.52,(.93,.91,.80)),(.62,(1.,.985,.90)));e=N.new('ShaderNodeEmission');L.new(c,e.inputs[0]);e.inputs[1].default_value=1.9;o=N.new('ShaderNodeOutputMaterial');L.new(e.outputs[0],o.inputs[0])
bpy.ops.mesh.primitive_circle_add(vertices=160,radius=1,fill_type='NGON',location=MOON);d=bpy.context.object;d.scale=(19,19,19);d.rotation_euler=(-md).to_track_quat('Z','Y').to_euler();d.data.materials.append(m)
# ------------------------------------------------ hills: ink, darkest on the ridge, dissolving downward
def hills(y,x0,x1,H,seed,f,ink,fade,peak=None):
    n=900;x=np.linspace(x0,x1,n);r=fb(x*f,seed)*.5+.5;r=np.clip(r,0,1.4)**1.5*H
    if peak:r=r*.55+peak[1]*np.exp(-np.abs((x-peak[0])/peak[2])**1.5)*(1+.16*fb(x*f*4,seed+1))
    r=np.maximum(r,.2);k=np.linspace(0,1,14);P=np.stack([np.broadcast_to(x[:,None],(n,14)),np.full((n,14),y),r[:,None]*k[None]],-1);B=Bag();B.grid(P);m,N,L=nodes('hill');g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);t=noise(N,L,7./H,(1,1,.55),9);hz=mth(N,L,'DIVIDE',s.outputs['Z'],H*fade)
    al=mth(N,L,'MULTIPLY',mth(N,L,'MINIMUM',hz,1.),mth(N,L,'ADD',.62,mth(N,L,'MULTIPLY',t,.70)),);al=mth(N,L,'MINIMUM',al,.97);e=N.new('ShaderNodeEmission');L.new(ramp(N,L,t,(.35,[v*.72 for v in ink]),(.65,[v*1.22 for v in ink])),e.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');L.new(al,mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e.outputs[0],mx.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(mx.outputs[0],o.inputs[0]);B.done(m)
hills(340,-330,330,46,3,.017,(.098,.150,.175),.85);hills(250,-250,250,30,9,.021,(.066,.112,.135),.9,(-95,44,46));hills(165,-170,170,11,14,.035,(.040,.074,.090),.95,(74,17,40))
# ------------------------------------------------ water
m,N,L=nodes('water');gl=N.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.045;gl.inputs[0].default_value=(.80,.88,.88,1);t1=noise(N,L,.9,(.34,1.5,1),4);t2=noise(N,L,5.5,(.30,1.6,1),3);cd=N.new('ShaderNodeCameraData');fa=mth(N,L,'DIVIDE',9.,mth(N,L,'ADD',cd.outputs['View Distance'],9.));u=N.new('ShaderNodeBump');u.inputs['Distance'].default_value=.10;L.new(mth(N,L,'MULTIPLY',fa,.62),u.inputs['Strength']);L.new(mth(N,L,'ADD',t1,mth(N,L,'MULTIPLY',t2,.22)),u.inputs['Height']);L.new(u.outputs[0],gl.inputs['Normal']);df=N.new('ShaderNodeBsdfDiffuse');df.inputs[0].default_value=(.010,.028,.034,1);fr=N.new('ShaderNodeLayerWeight');fr.inputs[0].default_value=.62;x=N.new('ShaderNodeMixShader');L.new(mth(N,L,'ADD',.30,mth(N,L,'MULTIPLY',fr.outputs['Facing'],.70)),x.inputs[0]);L.new(df.outputs[0],x.inputs[1]);L.new(gl.outputs[0],x.inputs[2]);air(N,L,x.outputs[0],.0016,.5);mesh([(-420,-30,0),(420,-30,0),(420,420,0),(-420,420,0)],[(0,1,2,3)],m)
# ------------------------------------------------ the red-railed bridge: long, low, of timber, a gentle rise
XB0,XB1,YB=-15.,24.,15.;deck=lambda x:1.15+1.75*np.sin(np.pi*np.clip((x-XB0)/(XB1-XB0),0,1))**1.25;by=lambda x:YB+1.6*np.sin((x-XB0)*.095)
D,Pp,Rl=Bag(),Bag(),Bag()
for x in np.arange(XB0,XB1,.24):sl=0;D.box((x,by(x),deck(x)+R.normal(0,.006)),(.215,2.3+R.uniform(-.05,.05),.075))
xs=np.linspace(XB0,XB1,90)
for e in(-.95,.95):Pp.tube(np.stack([xs,by(xs)+e,deck(xs)-.17],1),.13,8)
for x in np.arange(XB0+1.2,XB1,3.05):
    for e in(-1.02,1.02):Pp.tube([(x+.03,by(x)+e*1.16,-1.2),(x,by(x)+e,deck(x)-.08)],.125,9)
    Pp.box((x,by(x),deck(x)-.36),(.20,2.75,.22));Pp.tube([(x,by(x)-1.0,.35),(x,by(x)+1.0,deck(x)-.5)],.055,6)
for e in(-1.08,1.08):
    X=np.arange(XB0,XB1+.1,1.525)
    for i,x in enumerate(X):
        Rl.box((x,by(x)+e,deck(x)+.50),(.115,.115,1.08));Rl.lathe([(0,0),(.075,.02),(.085,.07),(.05,.13),(.0,.17)],(x,by(x)+e,deck(x)+1.04),10)
    for h_,r_ in((.93,.050),(.56,.030),(.20,.034)):Rl.tube(np.stack([xs,by(xs)+e,deck(xs)+h_],1),r_,7)
    for x in np.arange(XB0,XB1-.4,1.525):     # each bay: a square within crossing bars
        c=x+.7625;f_=lambda q,h_:(q,by(q)+e,deck(q)+h_)
        for q in(-.36,.36):Rl.tube([f_(c+q,.20),f_(c+q,.56)],.017,5)
        for h_ in(.32,.44):Rl.tube([f_(x,h_),f_(c-.36,h_)],.014,5);Rl.tube([f_(c+.36,h_),f_(x+1.525,h_)],.014,5)
        for q in np.linspace(-.6,.6,5):Rl.tube([f_(c+q,.57),f_(c+q,.92)],.013,5)
D.done(plank);Pp.done(post,True);Rl.done(lacquer)
# ------------------------------------------------ banks
def bank(cx,cy,rx,ry,h,seed):
    r=np.linspace(0,1,40);a=np.linspace(0,math.tau,140,endpoint=False);Q,Aa=np.meshgrid(r,a);rr=1+.16*fb(np.cos(a)*1.7+np.sin(a)*2.3+4,seed,4)[:,None];X=cx+rx*Q*np.cos(Aa)*rr;Y=cy+ry*Q*np.sin(Aa)*rr;Z=h*(1-Q**3.2)-.25*Q**9+.10*fb(X*.9+Y*1.7,seed+3,4)*(1-Q**6);B=Bag();B.grid(np.stack([X,Y,Z],-1),True);B.done(earth,True)
bank(-21.5,15.5,8.2,6.0,1.25,5);bank(29.,17,7.,6.,1.2,8)
def blades(cx,cy,sx,sy,n,h0,h1,z0=0.,m=reed,bend=.5):
    V=[];F=[]
    for i in range(n):
        p=np.array([cx+R.normal(0,sx),cy+R.normal(0,sy),z0]);h=R.uniform(h0,h1);a=R.uniform(0,math.tau);b=h*R.uniform(.12,bend);wd=.010+.007*R.random();s_=np.array([-math.sin(a),math.cos(a),0])*wd;k=len(V)
        for j in range(5):u=j/4;c=p+np.array([math.cos(a)*b*u*u,math.sin(a)*b*u*u,h*(u-.18*u**3)]);V+=[c-s_*(1-u*.92),c+s_*(1-u*.92)]
        F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(4)]
    mesh(V,F,m)
blades(-15.6,10.8,1.3,.5,420,.5,1.5);blades(-22,10.2,2.4,.6,480,.5,1.7);blades(25.5,11.5,2.2,.7,420,.6,1.7);blades(6.4,-6.3,.75,.45,230,.7,1.75,-.1)
# ------------------------------------------------ willows
def willow(o,H,seed,n,lean=0.,reach=1.):
    r=np.random.default_rng(seed);T=Bag();o=np.array(o,float);u=np.linspace(0,1,12);tr=o+np.stack([lean*u**1.4+.13*np.sin(u*5+seed),.12*np.sin(u*4+1),H*.60*u],1);T.tube(tr,np.linspace(.36,.17,12)*H/8,10);V=[];F=[];L_=Bag();ends=[]
    for i in range(15):
        a=i*2.4+r.uniform(-.3,.3);st=tr[r.integers(6,12)];l=H*r.uniform(.26,.46)*reach;p=st+np.stack([math.cos(a)*l*u,math.sin(a)*l*u*.85,H*.34*np.sin(u*1.75)*r.uniform(.8,1.12)],1)+np.cumsum(r.normal(0,.022*H/8,(12,3)),0);T.tube(p,np.linspace(.085,.016,12)*H/8,6);ends.append(p)
    for i in range(n):
        p=ends[r.integers(15)];s_=p[r.integers(4,12)]+r.normal(0,.16,3);l=min(r.uniform(.34,.74)*H,s_[2]-o[2]*0-.25);dx,dy=r.normal(.10,.10),r.normal(0,.09);k=np.linspace(0,1,10);q=s_+np.stack([dx*l*k**1.6+.05*np.sin(k*7+i),dy*l*k**1.6,-l*k+.10*np.sin(k*3.1)],1);L_.tube(q,np.linspace(.0085,.003,10),3)
        c=int(l*15)
        for j in range(c):
            t_=(j+r.random())/c;b=np.array([np.interp(t_,k,q[:,w_]) for w_ in range(3)]);a=r.uniform(0,math.tau);ln=r.uniform(.075,.15);d=np.array([math.cos(a)*.42,math.sin(a)*.42,-.9])*ln;sd=np.array([-math.sin(a),math.cos(a),0])*ln*.13;e=len(V);V+=[b,b+d*.45+sd,b+d,b+d*.45-sd];F.append((e,e+1,e+2,e+3))
    T.done(bark,True);L_.done(leaf);mesh(V,F,leaf)
willow((-17.6,13.4,1.0),9.4,4,430,1.5,1.15);willow((-23.5,16.5,1.1),8.0,7,300,-.4);willow((27.5,15.6,1.0),7.2,9,260,-1.0)
# ------------------------------------------------ people: small, seen from far, no faces
def person(p,yaw,h,cloth,girl):
    ca,sa=math.cos(yaw),math.sin(yaw);B=Bag();n=28;a=np.linspace(0,math.tau,n,endpoint=False)[:,None];pr=np.array([(.235,0),(.225,.10),(.185,.45),(.140,.80),(.118,.98),(.150,1.15),(.172,1.29),(.150,1.38),(.060,1.445),(.045,1.50)] if girl else [(.225,0),(.215,.10),(.195,.45),(.170,.80),(.150,1.0),(.180,1.18),(.205,1.33),(.180,1.42),(.065,1.475),(.050,1.53)]);u=np.linspace(0,9,64);r_=np.interp(u,range(10),pr[:,0]);z_=np.interp(u,range(10),pr[:,1]);f_=1+.075*np.sin(a*9+1.)*np.clip(1-z_/1.0,0,1);X=r_*np.cos(a)*f_;Y=r_*.66*np.sin(a)*f_;B.grid(np.stack([X,Y,np.broadcast_to(z_,X.shape)],-1),True)
    for e in(-1,1):
        q=np.array([(e*.17,0,1.33),(e*.235,-.03,1.10),(e*.20,-.12,.94),(e*.05,-.19,.95)]);k=np.linspace(0,3,14);c=np.stack([np.interp(k,range(4),q[:,i]) for i in range(3)],1);B.tube(c,np.linspace(.062,.115,14),9)
    if girl:
        for e in(-1,1):t_=np.linspace(0,1,16);B.tube(np.stack([e*(.05+.10*t_)+.10*t_**2,.10+.10*np.sin(t_*3),1.30-.95*t_],1),.018,5)
    M=lambda V:np.stack([p[0]+h*(V[:,0]*ca-V[:,1]*sa),p[1]+h*(V[:,0]*sa+V[:,1]*ca),p[2]+h*V[:,2]],1);B.V=[M(v) for v in B.V];B.done(cloth,True);K=Bag();K.lathe([(0,1.49),(.060,1.52),(.092,1.60),(.090,1.68),(.055,1.745),(0,1.76)],(0,.01,0),16,(1,1.08));K.lathe([(0,1.72),(.045,1.735),(.055,1.78),(.036,1.83),(0,1.845)] if not girl else [(0,1.73),(.062,1.745),(.072,1.79),(.04,1.84),(0,1.85)],(0,.035,0),12);K.V=[M(v) for v in K.V];K.done(hair,True)
gx=1.6;person((gx,by(gx)-.55,deck(gx)+.04),math.pi*.10,.98,gown,True)
# ------------------------------------------------ his boat: a slim lake sampan, a low mat hood, one lamp on a bent pole
def sampan(o,yaw):
    ca,sa=math.cos(yaw),math.sin(yaw);T=lambda V:np.stack([o[0]+V[...,0]*ca-V[...,1]*sa,o[1]+V[...,0]*sa+V[...,1]*ca,o[2]+V[...,2]],-1);u=np.linspace(-1,1,46);hb=.60*(1-np.abs(u)**3.4)**.7+.045;sh=.24+.42*np.abs(u)**3.2;v=np.linspace(-1,1,17);U,Vv=np.meshgrid(u,v,indexing='ij');P=np.stack([U*3.3,hb[:,None]*Vv,-.16+(sh[:,None]+.16)*np.abs(Vv)**2.6],-1);B=Bag();B.grid(T(P));B.grid(T(np.stack([U*3.12,hb[:,None]*.93*Vv,.10+.30*np.abs(U)**4],-1)));B.done(post,True)
    G=Bag()
    for e in(-1,1):G.tube(T(np.stack([u*3.3,e*hb,sh],-1)),.034,7)
    G.tube(T(np.array([(-3.0,.10,.75),(-3.9,.30,-.15),(-4.6,.42,-.7)])),.026,6);tp=np.linspace(0,1,14);pole=np.stack([2.35+.55*tp**2.2,0*tp,.35+1.42*np.sin(tp*1.75)],1);G.tube(T(pole),.017,6);G.done(plank,True)
    a=np.linspace(-.12,math.pi+.12,24);X=np.linspace(-1.75,.35,30);Xx,Aa=np.meshgrid(X,a,indexing='ij');H=Bag();H.grid(T(np.stack([Xx,.60*np.cos(Aa),.28+.74*np.sin(Aa)+.012*np.sin(Xx*24)],-1)));H.done(mat_,True);e_=T(pole[-1:])[0]+np.array([0,0,-.30]);Q=Bag();Q.lathe([(.02,-.15),(.07,-.14),(.105,-.05),(.105,.05),(.07,.14),(.02,.15)],e_,18);Q.done(lamp_,True);l=bpy.data.lights.new('l','POINT');l.energy=34;l.color=(1,.52,.20);l.shadow_soft_size=.11;q=bpy.data.objects.new('l',l);q.location=e_+np.array([0,0,-.02]);S.collection.objects.link(q);q.visible_camera=False;q.visible_glossy=False
    person(T(np.array([[1.15,0,.13]]))[0],yaw-math.pi/2+.5,1.,robe,False)
sampan((1.2,3.4,0),.16)
# ------------------------------------------------ the old town gate across the lake
def gate(o,k):
    B=Bag();o=np.array(o,float);B.box(o+(0,0,1.9*k),(34*k,3*k,3.8*k));B.box(o+(0,-.3*k,2.5*k),(9*k,4*k,5*k))
    for x in np.arange(-16.5,16.6,1.1):B.box(o+(x*k,-1.4*k,4.05*k),(.62*k,.4*k,.6*k))
    B.done(stone);C=Bag();C.box(o+(0,0,6.1*k),(6.4*k,2.6*k,2.2*k));C.box(o+(0,0,8.9*k),(4.6*k,2.*k,1.7*k));C.done(plaster);Wn=Bag();[Wn.box(o+(x*k,-1.33*k,6.1*k),(.62*k,.05,1.0*k)) for x in(-2.2,-1.1,0,1.1,2.2)];Wn.done(win);Q=Bag()
    for z,wx,wy,hh in((7.1,4.9,2.5,1.2),(9.7,3.7,2.1,1.7)):
        u=np.linspace(0,math.tau,81)[:-1];t_=np.linspace(0,1,14);cx=np.sign(np.cos(u))*np.minimum(1,np.abs(np.cos(u))*1.35)**.55;cy=np.sign(np.sin(u))*np.minimum(1,np.abs(np.sin(u))*1.35)**.55;co=np.clip(np.abs(cx*cy),0,1)**3;r_=1-t_;X=cx[:,None]*(wx*(.42+.58*r_));Y=cy[:,None]*wy*r_;Zz=hh*(1-r_**.62)+.48*co[:,None]*r_**4;Q.grid(o+np.stack([X*k,Y*k,(z+Zz)*k],-1),True);Q.tube([o+(-wx*.44*k,0,(z+hh+.05)*k),o+(0,0,(z+hh)*k),o+(wx*.44*k,0,(z+hh+.05)*k)],.12*k,6)
    Q.done(roof,True)
gate((-37,92,0),1.35)
# ------------------------------------------------ pear blossom close to the lens
def flower():
    B=Bag();u=np.linspace(0,1,7);v=np.linspace(-1,1,6);U,Vv=np.meshgrid(u,v,indexing='ij')
    for i in range(5):a=i*math.tau/5+.1*math.sin(i*3);wd=.40*np.sin(np.pi*np.clip(U*.86+.10,0,1))**.75;X=.14+U*.86;Y=Vv*wd;Z=.10+.34*U**1.7+.16*Vv**2*U-.05*np.sin(U*5+i);B.grid(np.stack([X*math.cos(a)-Y*math.sin(a),X*math.sin(a)+Y*math.cos(a),Z],-1))
    f_=B.done(petal,True);C=Bag()
    for i in range(13):a=i*2.4;r_=.10+.17*R.random();C.tube([(0,0,.08),(r_*math.cos(a)*.7,r_*math.sin(a)*.7,.28),(r_*math.cos(a),r_*math.sin(a),.42+.1*R.random())],.009,4);C.lathe([(0,-.02),(.026,0),(0,.026)],(r_*math.cos(a),r_*math.sin(a),.46),6)
    return f_,C.done(stamen)
f_,s_=flower();fm,sm_=f_.data,s_.data;bpy.data.objects.remove(f_);bpy.data.objects.remove(s_)
def bloom(p,n,k):
    q=Vector(n).to_track_quat('Z','Y')
    for me in(fm,sm_):o=bpy.data.objects.new('f',me);o.location=p;o.rotation_mode='QUATERNION';o.rotation_quaternion=q;o.scale=(k,)*3;S.collection.objects.link(o)
def branch(p,d,l,r0,lv,T,r,gnarl=.16):
    p=np.array(p,float);d=np.array(d,float);d/=np.linalg.norm(d);n=9;P=[p]
    for i in range(n):d=d+r.normal(0,gnarl,3)*(1,.8,1)+(0,0,.012 if lv<2 else -.01);d/=np.linalg.norm(d);P.append(P[-1]+d*l/n)
    P=np.array(P);T.tube(P,np.linspace(r0,r0*.42,n+1),7)
    if lv<3:
        for i in range(3,n+1):
            if r.random()<(.62 if lv==0 else .72):a=r.uniform(0,math.tau);sd=np.cross(d,[math.cos(a),math.sin(a),.3]);branch(P[i],(P[i]-P[i-1])/(l/n)*.7+sd*.9,l*r.uniform(.30,.52),r0*.45*(1-i/n*.4),lv+1,T,r,.2)
    if lv>=1:
        for i in range(2,n+1):
            if r.random()<(.30 if lv==1 else .62):
                c=P[i]
                for j in range(r.integers(2,6)):v_=r.normal(0,1,3);v_/=np.linalg.norm(v_);v_[1]-=.25;bloom(c+v_*r.uniform(.03,.065),v_,r.uniform(.024,.036))
T=Bag();r=np.random.default_rng(12);branch((-4.9,-7.0,5.15),(1,.10,-.20),4.6,.052,0,T,r,.13);branch((-4.6,-6.4,4.35),(1,.15,-.30),2.5,.034,0,T,r,.15);T.done(bark,True)
for i in range(130):v_=R.normal(0,1,3);v_/=np.linalg.norm(v_);o=bpy.data.objects.new('p',fm);o.location=(R.uniform(-7,8),R.uniform(-6.5,12),R.uniform(.1,5.2));o.rotation_mode='QUATERNION';o.rotation_quaternion=Vector(v_).to_track_quat('Z','Y');k=R.uniform(.012,.022);o.scale=(k,k*.55,k);S.collection.objects.link(o)
# ------------------------------------------------ light and lens
l=bpy.data.lights.new('sun','SUN');l.energy=1.55;l.color=(.74,.88,1.);l.angle=.05;o=bpy.data.objects.new('sun',l);o.rotation_euler=(MOON*-1+Vector((0,0,-60))).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
l=bpy.data.lights.new('fill','AREA');l.energy=420;l.size=14;l.color=(.60,.76,.86);o=bpy.data.objects.new('fill',l);o.location=(-9,-17,12);o.rotation_euler=(Vector((0,8,1.5))-o.location).to_track_quat('-Z','Y').to_euler();o.visible_glossy=False;S.collection.objects.link(o)
c=bpy.data.cameras.new('c');o=bpy.data.objects.new('c',c);S.collection.objects.link(o);o.location=(-.6,-11.2,1.75);o.rotation_euler=(Vector((1.6,15,3.55))-o.location).to_track_quat('-Z','Y').to_euler();c.lens=33;c.clip_end=900;c.dof.use_dof=True;c.dof.focus_distance=19;c.dof.aperture_fstop=.9;S.camera=o
Q=S.render;Q.engine='CYCLES';C=S.cycles;C.device='CPU';C.samples=SPP;C.time_limit=SEC;C.use_adaptive_sampling=True;C.adaptive_threshold=.02;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.transparent_max_bounces=12;C.sample_clamp_indirect=3;Q.resolution_x,Q.resolution_y=W,W*9//16;S.view_settings.view_transform='AgX';S.view_settings.look='AgX - Medium High Contrast';S.view_settings.exposure=.75
S.use_nodes=True;T=S.node_tree;rl=next(n for n in T.nodes if n.type=='R_LAYERS');co=next(n for n in T.nodes if n.type=='COMPOSITE');g=T.nodes.new('CompositorNodeGlare');g.glare_type='FOG_GLOW'
for k,v in(('Threshold',1.),('Strength',.45),('Size',.6)):
    if k in g.inputs:g.inputs[k].default_value=v
T.links.new(rl.outputs['Image'],g.inputs['Image']);T.links.new(g.outputs['Image'],co.inputs['Image']);Q.filepath=out;bpy.ops.render.render(write_still=True);print('DONE')
