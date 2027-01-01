"""Shared tools for 画里庐州. A shot file does: exec(open('lib.py').read()); builds its set; defines setup(f) and K; calls run(setup,n)."""
import bpy,sys,os,math,time
import numpy as np
from mathutils import Vector,Euler,Quaternion
here=os.path.dirname(os.path.abspath(__file__));AR=sys.argv[sys.argv.index('--')+1:];OUT,W,SPP=AR[0],int(AR[1]),int(AR[2])
FR=[int(x) for x in AR[3].split(',')] if ':' not in AR[3] else list(range(*map(int,AR[3].split(':'))))
CPU='CPU' in AR;FPS=24
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene;R=np.random.default_rng(7)
def e(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*(3-2*x)
def e5(a,b,t):x=min(1,max(0,(t-a)/(b-a)));return x*x*x*(x*(6*x-15)+10)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def fb(x,seed,o=6,h=.52):
    r=np.random.default_rng(seed);x=np.asarray(x,float);y=0*x
    for i in range(o):g=r.uniform(-1,1,4096);u=x*2.**i+r.uniform(0,900);k=np.floor(u).astype(int);f=u-k;f=f*f*(3-2*f);y=y+h**i*(g[k%4096]*(1-f)+g[(k+1)%4096]*f)
    return y
# ---------------------------------------------------------------- materials
class M:
    """a small hand for node trees: m.n('BsdfPrincipled',{'Roughness':.5}); sockets and numbers may be mixed freely"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name);s.m.use_nodes=True;s.N=s.m.node_tree.nodes;s.L=s.m.node_tree.links;s.N.clear();s._p={}
    def put(s,i,v):
        if hasattr(v,'node'):s.L.new(v,i)
        elif isinstance(v,(tuple,list)) and i.type=='RGBA':i.default_value=(*v[:3],1)
        else:i.default_value=v
    def n(s,t,inp=None,**a):
        q=s.N.new('ShaderNode'+t)
        for k,v in a.items():setattr(q,k,v)
        for k,v in (inp or {}).items():s.put(q.inputs[k],v)
        return q
    def mt(s,op,a,b=0.,c=None):
        q=s.N.new('ShaderNodeMath');q.operation=op
        for i,v in enumerate((a,b) if c is None else (a,b,c)):s.put(q.inputs[i],v)
        return q.outputs[0]
    def add(s,a,b):return s.mt('ADD',a,b)
    def sub(s,a,b):return s.mt('SUBTRACT',a,b)
    def mul(s,a,b):return s.mt('MULTIPLY',a,b)
    def step(s,v,a,b,lo=0.,hi=1.):
        q=s.n('MapRange',interpolation_type='SMOOTHSTEP');s.put(q.inputs['Value'],v)
        for k,x in(('From Min',a),('From Max',b),('To Min',lo),('To Max',hi)):s.put(q.inputs[k],x)
        return q.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        q=s.n('Mix',data_type='RGBA',blend_type=mode);s.put(q.inputs['Factor'],f)
        for k,v in(('A',a),('B',b)):s.put(next(i for i in q.inputs if i.name==k and i.type=='RGBA'),v)
        return next(o for o in q.outputs if o.type=='RGBA')
    def co(s,kind='Object'):
        if kind not in s._p:s._p[kind]=s.n('NewGeometry').outputs['Position'] if kind=='World' else s.n('TexCoord').outputs[kind]
        return s._p[kind]
    def xyz(s,kind='Object'):q=s.n('SeparateXYZ',{0:s.co(kind)});return q.outputs
    def noise(s,scale,st=(1,1,1),d=6,kind='Object',dist=0.,rough=.5,loc=(0,0,0)):
        mp=s.n('Mapping',{'Vector':s.co(kind)});mp.inputs['Scale'].default_value=st;mp.inputs['Location'].default_value=loc;t=s.n('TexNoise',{'Vector':mp.outputs[0],'Scale':scale,'Detail':d,'Distortion':dist,'Roughness':rough});t['map']=mp.name;s.last=mp;return t.outputs[0]
    def ramp(s,f,*st):
        q=s.n('ValToRGB',{0:f});E=q.color_ramp.elements;E[0].position,E[0].color=st[0][0],(*st[0][1],1);E[1].position,E[1].color=st[-1][0],(*st[-1][1],1)
        for p,c in st[1:-1]:x=E.new(p);x.color=(*c,1)
        return q.outputs[0]
    def img(s,file,uv=None,cs='sRGB',ext='CLIP',seq=None):
        q=s.n('TexImage');q.image=bpy.data.images.load(file if os.path.isabs(file) else os.path.join(here,file));q.image.colorspace_settings.name=cs;q.extension=ext;q.interpolation='Cubic'
        s.L.new(uv or s.co('UV'),q.inputs[0]);return q
    def val(s,name,v=0.):q=s.n('Value');q.name=name;q.outputs[0].default_value=v;return q.outputs[0]
    def bump(s,h,k=.3,d=.002):return s.n('Bump',{'Height':h,'Strength':k,'Distance':d}).outputs[0]
    def out(s,sh,vol=None):o=s.n('OutputMaterial');s.L.new(sh,o.inputs[0]);return s.m
    def bsdf(s,c,rough=.6,nor=None,spec=.3,**k):
        i={'Base Color':c,'Roughness':rough,'Specular IOR Level':spec};i.update(k)
        if nor:i['Normal']=nor
        return s.n('BsdfPrincipled',i).outputs[0]
    def mixsh(s,f,a,b):q=s.n('MixShader',{0:f});s.L.new(a,q.inputs[1]);s.L.new(b,q.inputs[2]);return q.outputs[0]
def V_(mat,name):return mat.node_tree.nodes[name].outputs[0]
AIRS=[]
def air(m,sh,fog,k,low=0.,h=1.5,start=0.):
    """distance haze, thicker near the ground, coloured by the shot"""
    d=m.mt('MAXIMUM',m.sub(m.n('CameraData').outputs['View Distance'],start),0.);z=m.xyz('World')[2];d=m.mul(m.mul(d,k),m.add(1.,m.mul(low,m.mt('EXPONENT',m.mul(m.mt('MAXIMUM',z,0.),-1./h)))));f=m.sub(1.,m.mt('EXPONENT',m.mul(d,-1.)));q=m.n('Emission',{0:fog,1:1.});return m.mixsh(f,sh,q.outputs[0])
def wood(name,a,b,ax=0,sc=9.,rough=.45,bump=.5,worn=None,fog=None):
    """real grain: long fibres, darker pores, a little wear on the upper faces; ax = the axis the grain runs along"""
    m=M(name);st=[1.,1.,1.];st[ax]=.07;g=m.noise(sc,st,8,dist=.6);p=m.noise(sc*9,[q*(1 if i!=ax else .35) for i,q in enumerate(st)],4);c=m.ramp(m.add(m.mul(g,.72),m.mul(p,.28)),(.34,a),(.52,[(x+y)/2 for x,y in zip(a,b)]),(.66,b))
    if worn:c=m.mix(m.mul(m.step(m.noise(3.2,d=5),.50,.72),.55),c,worn)
    s=m.bsdf(c,m.add(rough-.08,m.mul(p,.2)),m.bump(m.add(g,m.mul(p,.6)),bump,.0012));return m.out(air(m,s,*fog) if fog else s)
def plain(name,a,b,sc=3.,rough=.7,bump=.3,d=.004,fog=None,**k):
    m=M(name);t=m.noise(sc,d=8);t2=m.noise(sc*7,d=5);c=m.ramp(m.add(m.mul(t,.6),m.mul(t2,.4)),(.35,a),(.65,b));s=m.bsdf(c,rough,m.bump(m.add(t,m.mul(t2,.5)),bump,d),**k);return m.out(air(m,s,*fog) if fog else s)
def glowm(name,c,s_):m=M(name);return m.out(m.n('Emission',{0:c,1:m.val('E',s_)}).outputs[0])
# ---------------------------------------------------------------- meshes
def link(o):S.collection.objects.link(o);return o
def mesh(V,F,m=None,smooth=False,uv=None,name='o'):
    me=bpy.data.meshes.new(name);V=np.asarray(V,float).reshape(-1,3);me.from_pydata(V.tolist(),[],[tuple(int(i) for i in f) for f in F])
    if m:me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool))
    if uv is not None:l=me.uv_layers.new();ix=np.empty(len(me.loops),'i');me.loops.foreach_get('vertex_index',ix);l.data.foreach_set('uv',np.asarray(uv,'f').reshape(-1,2)[ix].ravel())
    return link(bpy.data.objects.new(name,me))
def setco(o,V):o.data.vertices.foreach_set('co',np.asarray(V,'f').ravel());o.data.update()
class Bag:
    def __init__(s):s.V=[];s.F=[];s.n=0
    def add(s,V,F):V=np.asarray(V,float).reshape(-1,3);s.V.append(V);s.F+=[tuple(i+s.n for i in f) for f in F];s.n+=len(V)
    def grid(s,P,wrap=False):a,b=P.shape[:2];s.add(P,[(i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+j+1,i*b+j+1) for i in range(a if wrap else a-1) for j in range(b-1)])
    def box(s,c,d,yaw=0.,tilt=0.):
        x,y,z=np.array(d)/2;q=np.array([(i*x,j*y,k*z) for i in(-1,1) for j in(-1,1) for k in(-1,1)],float)
        if tilt:ct,st=math.cos(tilt),math.sin(tilt);q=np.stack([q[:,0]*ct-q[:,2]*st,q[:,1],q[:,0]*st+q[:,2]*ct],1)
        ca,sa=math.cos(yaw),math.sin(yaw);q=np.stack([q[:,0]*ca-q[:,1]*sa,q[:,0]*sa+q[:,1]*ca,q[:,2]],1);s.add(q+np.array(c),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    def tube(s,P,r,n=8,cap=False):
        P=np.asarray(P,float);r=np.broadcast_to(r,(len(P),));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;u=np.cross(T,[.31,.17,.93]);u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;v=np.cross(T,u);a=np.linspace(0,math.tau,n,endpoint=False)[:,None,None];G=P[None]+(u[None]*np.cos(a)+v[None]*np.sin(a))*r[None,:,None]
        if cap:G=np.concatenate([np.broadcast_to(P[:1][None],(n,1,3)),G,np.broadcast_to(P[-1:][None],(n,1,3))],1)
        s.grid(G,True)
    def lathe(s,pr,o,n=48,sq=(1,1)):pr=np.array(pr,float);a=np.linspace(0,math.tau,n,endpoint=False)[:,None];s.grid(np.stack([o[0]+pr[None,:,0]*np.cos(a)*sq[0],o[1]+pr[None,:,0]*np.sin(a)*sq[1],o[2]+np.broadcast_to(pr[None,:,1],(n,len(pr)))],-1),True)
    def done(s,m,smooth=False,name='o'):return mesh(np.concatenate(s.V),s.F,m,smooth,None,name)
def prof(P,n=9):
    """a turned profile drawn as one smooth line"""
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(len(P)-1):
        a,b,c,d=Q[i:i+4];f=np.linspace(0,1,n,endpoint=False)[:,None];o.append(.5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3))
    return np.vstack(o+[P[-1:]])*[1,1]
def bevel(o,w=.002,n=3):q=o.modifiers.new('b','BEVEL');q.width=w;q.segments=n;q.limit_method='ANGLE';q.harden_normals=False;return o
def gridmesh(P,m,uv=None,smooth=True,name='g'):a,b=P.shape[:2];return mesh(P,[(i*b+j,(i+1)*b+j,(i+1)*b+j+1,i*b+j+1) for i in range(a-1) for j in range(b-1)],m,smooth,uv,name)
def light(kind,loc,to=None,energy=10.,col=(1,1,1),size=.1,name='l',**k):
    l=bpy.data.lights.new(name,kind);l.energy=energy;l.color=col
    if kind=='SUN':l.angle=size
    elif kind=='AREA':l.size=size
    else:l.shadow_soft_size=size
    for a,v in k.items():setattr(l,a,v)
    o=link(bpy.data.objects.new(name,l));o.location=loc
    if to is not None:o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
def world(top,hor,k=1.,z0=0.,z1=.6):
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;N=w.node_tree.nodes;L=w.node_tree.links;N.clear();tc=N.new('ShaderNodeTexCoord');s=N.new('ShaderNodeSeparateXYZ');L.new(tc.outputs['Generated'],s.inputs[0]);r=N.new('ShaderNodeMapRange');r.interpolation_type='SMOOTHSTEP';r.inputs['From Min'].default_value=z0;r.inputs['From Max'].default_value=z1;L.new(s.outputs['Z'],r.inputs['Value']);x=N.new('ShaderNodeMix');x.data_type='RGBA';x.inputs[6].default_value=(*hor,1);x.inputs[7].default_value=(*top,1);L.new(r.outputs[0],x.inputs['Factor']);b=N.new('ShaderNodeBackground');L.new(x.outputs[2],b.inputs[0]);b.inputs[1].default_value=k;o=N.new('ShaderNodeOutputWorld');L.new(b.outputs[0],o.inputs[0]);return b
# ---------------------------------------------------------------- camera: smooth curve through marks, turning limited, baked so that it blurs truly
def rail(t,K):
    T=[k[0] for k in K];V=np.array([k[1:] for k in K],float);t=min(max(t,T[0]),T[-1]);i=min(max(int(np.searchsorted(T,t))-1,0),len(T)-2);h=T[i+1]-T[i];u=(t-T[i])/h
    def m(j):
        if j==0:return (V[1]-V[0])/(T[1]-T[0])*.8
        if j==len(T)-1:return (V[-1]-V[-2])/(T[-1]-T[-2])*.6
        a=(V[j]-V[j-1])/(T[j]-T[j-1]);b=(V[j+1]-V[j])/(T[j+1]-T[j]);w=(T[j+1]-T[j])/(T[j+1]-T[j-1]);m_=a*w+b*(1-w);lo=np.minimum(np.abs(a),np.abs(b))*2.2;return np.where(a*b<=0,0.,np.sign(m_)*np.minimum(np.abs(m_),lo))
    return V[i]*(2*u**3-3*u*u+1)+m(i)*h*(u**3-2*u*u+u)+V[i+1]*(3*u*u-2*u**3)+m(i+1)*h*(u**3-u*u)
def soft(x,s):
    n=int(3*s*24)+1;k=np.exp(-.5*(np.arange(-n,n+1)/(s*24))**2);k/=k.sum();p=np.pad(x,((n,n),(0,0)),'reflect',reflect_type='odd');return np.stack([np.convolve(p[:,i],k,'valid') for i in range(x.shape[1])],1)
def camera(K,n,fstop=2.8,sm=.25,shutter=.45,roll=None):
    """marks: t, eye xyz, target xyz, lens, focus distance [, fstop]"""
    c=bpy.data.cameras.new('c');o=link(bpy.data.objects.new('c',c));S.camera=o;c.clip_start=.004;c.clip_end=2000;c.dof.use_dof=True;P=soft(np.array([rail(f/24,K) for f in range(-2,n+3)]),sm);qp=None;w=0;pd=None
    for i,p in enumerate(P):
        f=i-2;E,T=Vector(p[:3]),Vector(p[3:6]);q=(T-E).to_track_quat('-Z','Y')
        if roll:q=q@Quaternion((0,0,1),roll(f/24))
        if qp:q.make_compatible(qp);w=max(w,math.degrees(q.rotation_difference(qp).angle)*24)
        qp=q;o.rotation_mode='QUATERNION';o.location=E;o.rotation_quaternion=q;c.lens=p[6];c.dof.focus_distance=max(.02,p[7]);c.dof.aperture_fstop=p[8] if len(p)>8 else fstop
        for d,k in((o,'location'),(o,'rotation_quaternion'),(c,'lens'),(c.dof,'focus_distance'),(c.dof,'aperture_fstop')):d.keyframe_insert(k,frame=f)
    print('CAMERA fastest turn %.1f deg/s'%w,flush=True);S.render.use_motion_blur=shutter>0;S.render.motion_blur_shutter=shutter;return o
def run(setup,look='AgX - Medium High Contrast',expo=0.,bounces=6,glare=.35,clamp=4.,trans=16):
    Q=S.render;Q.engine='CYCLES';C=S.cycles
    if not CPU:
        pf=bpy.context.preferences.addons['cycles'].preferences;pf.compute_device_type='OPTIX';pf.get_devices()
        for d in pf.devices:d.use=d.type=='OPTIX'
        C.device='GPU'
    C.samples=SPP;C.use_adaptive_sampling=False;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=bounces;C.transparent_max_bounces=trans;C.sample_clamp_indirect=clamp;C.seed=3;Q.use_persistent_data=True;Q.resolution_x,Q.resolution_y=W,W*9//16;S.view_settings.view_transform='AgX';S.view_settings.look=look;S.view_settings.exposure=expo
    if not CPU:C.denoising_use_gpu=True
    if bpy.app.version>=(5,0,0):T=bpy.data.node_groups.new('comp','CompositorNodeTree');T.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor');S.compositing_node_group=T;rl=T.nodes.new('CompositorNodeRLayers');co=T.nodes.new('NodeGroupOutput')
    else:S.use_nodes=True;T=S.node_tree;rl=next(n for n in T.nodes if n.type=='R_LAYERS');co=next(n for n in T.nodes if n.type=='COMPOSITE')
    g=T.nodes.new('CompositorNodeGlare')
    if 'Type' in g.inputs:g.inputs['Type'].default_value='Fog Glow'
    else:g.glare_type='FOG_GLOW'
    for k,v in(('Threshold',1.),('Strength',glare),('Size',.6)):
        if k in g.inputs:g.inputs[k].default_value=v
    T.links.new(rl.outputs['Image'],g.inputs['Image']);T.links.new(g.outputs['Image'],co.inputs[0]);Q.image_settings.compression=8;os.makedirs(OUT,exist_ok=True)
    for f in FR:
        p=f'{OUT}/f{f:04d}.png'
        if os.path.exists(p):continue
        a=time.time();S.frame_set(f);setup(f);bpy.context.view_layer.update();Q.filepath=p+'.tmp.png';bpy.ops.render.render(write_still=True);os.replace(p+'.tmp.png',p);print('FRAME',f,'%.1fs'%(time.time()-a),flush=True)
    print('DONE',flush=True)
