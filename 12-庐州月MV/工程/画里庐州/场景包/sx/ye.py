"""Out of doors: hills with body, water, grass, willow, birds, catkins. Needs lib.py."""
def hazed(m,sh,k=None,low=None):return air(m,sh,FOG,FK if k is None else k,FLOW if low is None else low,FH,globals().get('FST',0.))
def leafy(name,a,b,sc=2.,tr=.45,rough=.6,k=None):
    m=M(name);t=m.noise(sc,d=4,kind='World');rnd=m.n('ObjectInfo').outputs['Random'];isl=m.n('NewGeometry').outputs['Random Per Island'];c=m.ramp(m.add(m.mul(t,.5),m.add(m.mul(isl,.35),m.mul(rnd,.15))),(.25,a),(.75,b));return m.out(hazed(m,m.mixsh(tr,m.bsdf(c,rough,spec=.2),m.n('BsdfTranslucent',{'Color':m.mix(.5,c,[min(1,q*1.7) for q in b])}).outputs[0]),k))
def hill(cx,cy,wx,wy,H,seed,mat,n=260,rough=1.):
    """a mountain that is really there: ridges and gullies, not a cut-out"""
    x=np.linspace(-1,1,n);X,Y=np.meshgrid(x,x*.8,indexing='ij');r=np.random.default_rng(seed)
    def vn(px,py,s):
        g=np.random.default_rng(s).uniform(0,1,(64,64));i=np.floor(px).astype(int);j=np.floor(py).astype(int);u=px-i;v=py-j;u=u*u*(3-2*u);v=v*v*(3-2*v);f=lambda a,b:g[a%64,b%64];return (f(i,j)*(1-u)+f(i+1,j)*u)*(1-v)+(f(i,j+1)*(1-u)+f(i+1,j+1)*u)*v
    z=0*X;a=1.;w=1.;f=1.7
    wxp,wyp=X+.22*vn(X*2.1+9,Y*2.1,seed+50),Y+.22*vn(X*2.1,Y*2.1+5,seed+51)
    for i in range(8):q=1-np.abs(2*vn(wxp*f+31,wyp*f+17,seed+i)-1);q=q*q*w;z+=a*q;w=np.clip(q*1.6,0,1);a*=.5;f*=2.05
    env=np.zeros_like(X)
    for _ in range(4):px,py=r.uniform(-.55,.55),r.uniform(-.3,.3);env=np.maximum(env,r.uniform(.55,1.)*np.exp(-(((X-px)/r.uniform(.22,.40))**2+((Y-py)/r.uniform(.20,.34))**2)))
    env=np.maximum(env,np.exp(-((X/.34)**2+(Y/.3)**2)));z=H*env**1.05*(.42+.42*z*rough)*ss(1.,.72,np.hypot(X,Y/.8));return gridmesh(np.stack([cx+X*wx,cy+Y*wy,z-.02*H],-1),mat)
def hillmat(name,a,b,snow=0.,k=None):
    m=M(name);nz=m.n('SeparateXYZ',{0:m.n('NewGeometry').outputs['Normal']}).outputs[2];t=m.noise(.05,(1,1,1.6),8,'World');t2=m.noise(.35,(1,1,.6),6,'World');c=m.ramp(m.add(m.mul(t,.55),m.mul(t2,.45)),(.36,a),(.64,b));c=m.mix(m.step(nz,.35,.80),[q*.55 for q in a],c)
    if snow:c=m.mix(m.mul(m.step(m.add(nz,m.mul(m.sub(t2,.5),.5)),.52,.78),snow),c,(.72,.77,.82))
    return m.out(hazed(m,m.bsdf(c,.95,spec=.05),k))
def lakemat(name='lake',tint=(.03,.055,.052),sc=1.,k=None,rough=.03,far=60.):
    m=M(name);v=m.n('CameraData').outputs['View Distance'];fade=m.n('Math',{0:far,1:m.add(v,far)},operation='DIVIDE').outputs[0];a=m.noise(.55*sc,(1,1.9,1),3,'World',dist=.4);m.w1=m.last;b=m.noise(2.6*sc,(1,2.2,1),4,'World',dist=.6);m.w2=m.last;c=m.noise(11*sc,(1,1.8,1),3,'World');m.w3=m.last;h=m.add(m.mul(a,1.),m.add(m.mul(b,.30),m.mul(c,.045)));m.h=h;n=m.n('Bump',{'Height':h,'Strength':m.mul(fade,.55),'Distance':.12}).outputs[0]
    fr=m.n('Fresnel',{'IOR':1.33,'Normal':n}).outputs[0];g=m.n('BsdfGlossy',{'Color':(.95,.97,.98),'Roughness':rough,'Normal':n}).outputs[0];d=m.n('BsdfDiffuse',{'Color':tint}).outputs[0];mat=m.out(hazed(m,m.mixsh(m.mt('MINIMUM',m.add(m.mul(fr,1.25),.05),1.),d,g),k));mat['w']=[m.w1.name,m.w2.name,m.w3.name];return mat
def flow(mat,t,v=(.05,.10)):
    for i,n in enumerate(mat['w']):mat.node_tree.nodes[n].inputs['Location'].default_value=(v[0]*t*(1+i*.6),v[1]*t*(1+i*.8),.16*t*(1+i*.5))
def tuft(mat,n,h0,h1,rad,seed,wd=.006,lean=.45,seg=6):
    r=np.random.default_rng(seed);V=[];F=[]
    for i in range(n):
        a=r.uniform(0,math.tau);q=rad*math.sqrt(r.random());p=np.array([q*math.cos(a),q*math.sin(a),0]);h=r.uniform(h0,h1);d=r.uniform(0,math.tau);b=h*r.uniform(.08,lean);fold=r.uniform(.6,1.);s_=np.array([-math.sin(d),math.cos(d),0])*wd*r.uniform(.7,1.3);k=len(V)
        for j in range(seg):u=j/(seg-1);c=p+np.array([math.cos(d)*b*u**2.2,math.sin(d)*b*u**2.2,h*(u-.22*fold*u**4)]);w=(1-u**2.4)*(1-.25*(1-u))+.03;V+=[c-s_*w,c+s_*w]
        F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(seg-1)]
    o=mesh(V,F,mat);o.hide_render=True;return o.data
def put(me,loc,rot=0.,k=1.,tilt=(0,0)):o=link(bpy.data.objects.new('i',me));o.location=loc;o.rotation_euler=(tilt[0],tilt[1],rot);o.scale=(k,)*3 if np.isscalar(k) else k;return o
def frond(mat,stem,L,seed,seg=26,dens=34):
    """one willow tress: a thread, and narrow leaves hanging from it in pairs"""
    r=np.random.default_rng(seed);u=np.linspace(0,1,seg);B=Bag();P=np.stack([.05*L*np.sin(u*2.2+seed)*u,.04*L*np.sin(u*1.7+seed*2)*u,-L*u],1);B.tube(P,np.linspace(.0042,.0012,seg),5);o=B.done(stem,True);V=[];F=[]
    for i in range(int(L*dens)):
        q=(i+r.random())/(L*dens);b=np.array([np.interp(q,u,P[:,c]) for c in range(3)]);a=r.uniform(0,math.tau);l=r.uniform(.050,.085)*(1-.35*q);d=np.array([math.cos(a)*.42,math.sin(a)*.42,-.9]);s_=np.array([-math.sin(a),math.cos(a),0])*l*.085;k=len(V)
        for g,w in((0,.15),(.25,.9),(.55,1.),(.8,.55),(1.,.03)):c=b+d*l*g+np.array([math.cos(a),math.sin(a),0])*(.10*l*math.sin(g*3.1));V+=[c-s_*w,c+s_*w]
        F+=[(k+2*j,k+2*j+1,k+2*j+3,k+2*j+2) for j in range(4)]
    o2=mesh(V,F,mat);o.hide_render=o2.hide_render=True;return o.data,o2.data
class Catkins:
    """willow down: soft light balls of hair, each on its own way through the air"""
    def __init__(s,n,lo,hi,seed=5,size=(.006,.013),col=(1.,.97,.90),e_=.9):
        m=M('down');lw=m.n('LayerWeight',{0:.5}).outputs['Facing'];nz=m.noise(3.2,d=5);f=m.mul(m.mt('POWER',m.sub(1.,lw),1.7),m.add(.35,m.mul(nz,1.1)));sh=m.n('AddShader',{0:m.n('BsdfTranslucent',{'Color':col}).outputs[0],1:m.n('Emission',{0:col,1:e_*.25}).outputs[0]}).outputs[0];mat=m.out(m.mixsh(m.mt('MINIMUM',f,.85),m.n('BsdfTransparent').outputs[0],sh));r=np.random.default_rng(seed);ms=[]
        for i in range(5):
            a=np.linspace(0,math.pi,13);b=np.linspace(0,math.tau,18,endpoint=False);A,Bb=np.meshgrid(b,a,indexing='ij');q=1+.30*np.sin(A*2+i)*np.sin(Bb*2+i*2)+.16*np.sin(A*5+i*3)*np.sin(Bb*4);P=np.stack([q*np.sin(Bb)*np.cos(A),q*np.sin(Bb)*np.sin(A)*.8,q*np.cos(Bb)*.72],-1);g=Bag();g.grid(P,True);o=g.done(mat,True);o.hide_render=True;ms.append(o.data)
        s.lo,s.hi=np.array(lo,float),np.array(hi,float);s.O=[];s.p=r.uniform(0,1,(n,3));s.f=r.uniform(.6,1.4,(n,4));s.h=r.uniform(0,6.28,(n,4))
        for i in range(n):o=link(bpy.data.objects.new('dn',ms[i%5]));k=r.uniform(*size)*(1.6 if r.random()<.07 else 1);o.scale=(k,k,k);o.rotation_euler=tuple(r.uniform(0,6,3));o.visible_shadow=False;s.O.append(o)
    def at(s,t,wind=(.55,.12,-.10),k=1.):
        f,h=s.f,s.h;d=np.stack([wind[0]*t*f[:,0]+.22*np.sin(t*.8*f[:,1]+h[:,0]),wind[1]*t*f[:,1]+.20*np.sin(t*.65*f[:,2]+h[:,1]),wind[2]*t*f[:,2]+.13*np.sin(t*1.1*f[:,3]+h[:,2])],1)*k;q=s.lo+((s.p*(s.hi-s.lo)+d)%(s.hi-s.lo))
        for o,c in zip(s.O,q):o.location=c
class Oriole:
    """黑枕黄鹂: golden, a black band through the eye and round the nape, black in wing and tail, a rose-coloured bill"""
    def __init__(s,k=1.):
        gold=leafy('gold',(.62,.36,.012),(.88,.60,.035),30,.12,.55,0.);blk=plain('blk',(.010,.010,.012),(.03,.03,.034),40,.5,.1);bill=plain('bill',(.55,.16,.10),(.70,.26,.16),40,.35,.1);s.root=link(bpy.data.objects.new('bird',None));s.root.scale=(k,)*3;s.root.rotation_mode='XYZ'
        def ad(o,loc=(0,0,0)):o.parent=s.root;o.location=loc;return o
        B=Bag();y=np.linspace(0,1,34);rr=np.interp(y,[0,.05,.15,.30,.48,.62,.74,.84,.93,1],[.002,.010,.020,.033,.038,.033,.024,.0235,.017,.002]);zz=np.interp(y,[0,.3,.6,.8,1],[.004,-.004,.0,.010,.010]);a=np.linspace(0,math.tau,28,endpoint=False)[:,None];rr=np.convolve(np.pad(rr,2,'edge'),np.ones(5)/5,'valid');B.grid(np.stack([rr*np.cos(a),np.broadcast_to(-.085+.205*y,(28,34)),zz+rr*np.sin(a)*.95],-1),True);ad(B.done(gold,True));B=Bag();B.lathe(prof([(0,0),(.0075,.0),(.006,.012),(.0035,.024),(0,.032)],5),(0,0,0),20);o=ad(B.done(bill,True),(0,.116,.009));o.rotation_euler=(-math.pi/2-.10,0,0);B=Bag()
        for sg in(-1,1):t_=np.linspace(0,1,14);B.tube(np.stack([sg*(.0225*np.sin(np.pi*(.18+.42*t_))+.0015),.108-.062*t_,.013+.008*t_],1),.0044*np.sin(np.pi*np.clip(t_*.9+.08,0,1))**.6,8);B.lathe([(0,-.0028),(.0028,0),(0,.0028)],(sg*.0215,.092,.0165),12)
        ad(B.done(blk,True));T=Bag();T2=Bag()
        def feather(bag,p,d,l,w,up=np.array([0,0,1.]),cup=.10):
            u=np.linspace(0,1,9);v=np.linspace(-1,1,5);d=d/np.linalg.norm(d);sd=np.cross(d,up);sd/=np.linalg.norm(sd);U,Vv=np.meshgrid(u,v,indexing='ij');wd=w*(np.sin(np.pi*np.clip(U*.86+.10,0,1))**.55)*(1-.25*U);bag.grid(p+d*(U*l)[...,None]+sd*(wd*Vv)[...,None]+up*(-cup*l*U**2-.10*w*Vv**2)[...,None])
        for i in range(-4,5):feather(T if abs(i)>1 else T2,np.array([i*.0022,-.078,.004]),np.array([i*.050,-1,.02]),.088-abs(i)*.004,.0085)
        ad(T.done(blk,True));ad(T2.done(blk,True));s.W=[]
        WR=np.array([.060,.030,.0]);s.tailw=[]
        for sg in(-1,1):                                    # each wing in two parts joined at the wrist, so that the hand can lag behind the arm and fold
            sh=link(bpy.data.objects.new('sh',None));ad(sh,(sg*.013,.010,.016));wr=link(bpy.data.objects.new('wr',None));wr.parent=sh;wr.location=(sg*WR[0],WR[1],WR[2]);Ib,Ig,Ob,Og=Bag(),Bag(),Bag(),Bag()
            for i in range(9):q=i/8;p=np.array([sg*(.004+.056*q),.016+.012*q,-.0004*i]);an=math.radians(2+16*q);feather(Ib,p,np.array([sg*math.sin(an),-math.cos(an),0]),.060+.004*q,.0100,cup=.10)
            for i in range(9):q=i/8;p=np.array([sg*(.002+.058*q),.022+.011*q,.0022]);an=math.radians(3+20*q);feather(Ig,p,np.array([sg*math.sin(an),-math.cos(an),.03]),.040,.0100,cup=.08)
            for i in range(10):q=i/9;p=np.array([sg*(.002+.030*q),-.002+.004*q,-.0004*i]);an=math.radians(18+66*q**1.1);feather(Ob,p,np.array([sg*math.sin(an),-math.cos(an),0]),.070+.030*math.sin(math.pi*min(1,.25+q*.62)),.0092,cup=.09)
            for i in range(6):q=i/5;p=np.array([sg*(.001+.022*q),.002+.002*q,.0022]);an=math.radians(20+56*q);feather(Og,p,np.array([sg*math.sin(an),-math.cos(an),.03]),.034,.0092,cup=.08)
            A1=Bag();A1.tube([(0,0,0),(sg*.028,.020,.002),(sg*WR[0],WR[1],0)],np.array([.0090,.0070,.0048]),12);A2=Bag();A2.tube([(0,0,0),(sg*.018,.004,.001),(sg*.036,.001,0)],np.array([.0048,.0036,.0014]),10)
            for bag,mt,pa in((Ib,blk,sh),(Ig,gold,sh),(A1,gold,sh),(Ob,blk,wr),(Og,gold,wr),(A2,gold,wr)):o=bag.done(mt,True);o.parent=pa
            s.W.append((sg,sh,wr))
    def bake(s,path,n,beat=5.6,ph=0.):
        """path(t)->xyz. A long firm downstroke with the wing spread, a quick upstroke with the wrist folded; a burst of beats, a short glide; the body rises and sinks with it."""
        sm=lambda x:x*x*(3-2*x);SUB=4;fr=np.arange(-SUB*2,(n+3)*SUB)/SUB;T=fr/24;P=np.array([path(t) for t in T],float);k=np.exp(-.5*(np.arange(-24,25)/9.)**2);k/=k.sum();sf=lambda x:np.convolve(np.pad(x,24,'reflect',reflect_type='odd'),k,'valid');P=np.stack([sf(P[:,i]) for i in range(3)],1);dt=1/24/SUB;V=np.gradient(P,dt,axis=0);Ac=np.gradient(V,dt,axis=0);sp=np.linalg.norm(V,axis=1)+1e-6
            # effort: beats come in bursts, never cut off in the middle of a stroke; more of them where the bird climbs or gathers speed
        climb=sf(V[:,2])/sp;eff=np.array([sm(min(1,max(0,.62+.75*math.sin(t*2.3+ph)+2.2*c)))for t,c in zip(T,climb)]);eff=sf(eff);cyc=np.cumsum(beat*(.80+.26*eff))*dt+ph;bank=sf(np.clip((Ac[:,0]*V[:,1]-Ac[:,1]*V[:,0])/sp/9.81,-.9,.9))
        for i,f in enumerate(fr):
            c=cyc[i]%1.;dn=.58;x=c/dn if c<dn else (c-dn)/(1-dn);w=math.cos(math.pi*sm(x)*.55+math.pi*x*.45)*(1 if c<dn else -1);cl=(cyc[i]-.13)%1.;xl=cl/dn if cl<dn else (cl-dn)/(1-dn);wl=math.cos(math.pi*sm(xl)*.5+math.pi*xl*.5)*(1 if cl<dn else -1);up=math.sin(math.pi*x) if c>=dn else 0.;E_=float(eff[i]);arm=(.10+.78*w)*E_+(1-E_)*.13;hand=(.52*(wl-w)-.42*up)*E_-(1-E_)*.10;fold=(.95*up+.08)*E_+(1-E_)*.22;tw=(-.22*math.sin(math.pi*x) if c<dn else .30*up)*E_
            if f==int(f):
                s.root.location=Vector(P[i])+Vector((0,0,(.010*math.sin(2*math.pi*(c-.08)))*E_));s.root.rotation_euler=(math.asin(max(-1,min(1,V[i,2]/sp[i])))*.8+.10+.045*math.sin(2*math.pi*(c-.2))*E_,max(-.8,min(.8,float(bank[i])*.9)),math.atan2(-V[i,0],V[i,1]))
                if i and f>-2:s.root.rotation_euler.z=s._z+((s.root.rotation_euler.z-s._z+math.pi)%math.tau-math.pi)
                s._z=s.root.rotation_euler.z;s.root.keyframe_insert('location',frame=int(f));s.root.keyframe_insert('rotation_euler',frame=int(f))
            for sg,sh,wr in s.W:sh.rotation_euler=(tw,-sg*arm,sg*(-.10-.20*up*E_));wr.rotation_euler=(0,-sg*hand,-sg*fold);sh.keyframe_insert('rotation_euler',frame=float(f));wr.keyframe_insert('rotation_euler',frame=float(f))
