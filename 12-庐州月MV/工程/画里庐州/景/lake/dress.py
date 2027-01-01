# fine building for the far shore and both ends of the bridge; runs inside the scene
rq=np.random.default_rng(77)
tile_=paint('tile',(.020,.030,.036),(.060,.078,.086),5,rough=.55,k=.0040);col_=paint('column',(.085,.030,.022),(.20,.070,.048),6,(3,3,.6),k=.0040);wall_=paint('limewall',(.30,.33,.33),(.50,.52,.50),1.1,k=.0040);trim=paint('trim',(.030,.034,.034),(.085,.080,.070),8,k=.0040)
ashlar=paint('ashlar',(.085,.098,.100),(.235,.250,.245),2.6,bump=.9,k=.0050);moss=paint('moss',(.030,.046,.026),(.085,.115,.055),5.,bump=.8);bush=paint('bush',(.030,.055,.032),(.090,.130,.065),2.,trans=.35,bump=0);far_leaf=paint('farleaf',(.022,.040,.036),(.060,.090,.070),1.2,trans=.3,bump=0,k=.0045)
def roof_old(o,k,a,b,c_,h,lift,ov=.0,rib=.30,mat=None):
    """hipped roof with a hollow slope, tile ribs, ridges and rising corners. a,b half sizes at the eave, c_ half ridge"""
    o=np.array(o,float);n=132;s=np.linspace(0,4,n,endpoint=False);X=np.zeros(n);Y=np.zeros(n)
    for i,q in enumerate(s):
        e_=int(q);f_=q-e_;X[i],Y[i]=[(-a+2*a*f_,-b),(a,-b+2*b*f_),(a-2*a*f_,b),(-a,b-2*b*f_)][e_]
    cr=(np.minimum(np.abs(X)/a,1)*np.minimum(np.abs(Y)/b,1))**5
    def P(x,y,cn,t):
        tx=np.clip(x,-c_,c_);return np.stack([x+(tx-x)*t+x/a*.10*a*cn*(1-t)**3,y*(1-t)+y/b*.10*b*cn*(1-t)**3,h*(.42*t+.58*t**2.1)+lift*cn*(1-t)**2.6],-1)
    T=np.linspace(0,1,15);S_=np.stack([P(X,Y,cr,t) for t in T],1);B=Bag();B.grid(o+S_*k,True);U=S_*1.;U[...,2]-=.10;B.grid(o+U[:,:5]*k,True);B.done(tile_,True)
    R_=Bag();per=[(x,-b) for x in np.arange(-a+.1,a,rib)]+[(x,b) for x in np.arange(-a+.1,a,rib)]+[(-a,y) for y in np.arange(-b+.1,b,rib)]+[(a,y) for y in np.arange(-b+.1,b,rib)]
    for x,y in per:
        cn=(min(abs(x)/a,1)*min(abs(y)/b,1))**5;L=np.stack([P(np.array(x),np.array(y),cn,t) for t in np.linspace(0,.985,9)]);L[:,2]+=.035;R_.tube(o+L*k,.050*k,5)
    for sx in(-1,1):
        for sy in(-1,1):L=np.stack([P(np.array(sx*a),np.array(sy*b),1.,t) for t in np.linspace(0,1,14)]);L[:,2]+=.09;L=np.concatenate([[L[0]+np.array([sx*.16,sy*.16,.16])],L]);R_.tube(o+L*k,np.linspace(.060,.105,15)*k,7)
    q=np.linspace(-1,1,17);R_.tube(o+np.stack([q*c_*1.03,0*q,h+.13+.16*np.abs(q)**5],1)*k,.125*k,8)
    for sx in(-1,1):R_.tube(o+np.array([(sx*c_,0,h+.1),(sx*(c_+.05),0,h+.42),(sx*(c_-.10),0,h+.62),(sx*(c_-.26),0,h+.56)])*k,np.array([.12,.11,.075,.03])*k,7)
    R_.done(tile_,True)
exec(compile(open(os.path.join(here,'songwork.py'),encoding='utf-8').read(),'songwork','exec'))
def storey(o,k,w,d,h,bays,front=True,rail_=True,light=1.):
    """columns, sill walls, latticed windows lit from within, bracket band, a balcony rail"""
    o=np.array(o,float);C=Bag();Wl=Bag();G=Bag();M_=Bag();T_=Bag();xs_=np.linspace(-w,w,bays+1);p=lambda x,y,z:o+np.array([x,y,z])*k
    for x in xs_:
        for y in(-d,d):C.tube([p(x,y,0),p(x,y,h)],.095*k,9)
    for y in np.linspace(-d,d,4)[1:-1]:
        for x in(-w,w):C.tube([p(x,y,0),p(x,y,h)],.095*k,9)
    Wl.box(p(0,0,h/2),(1.90*w*k,1.72*d*k,h*k))
    for i in range(bays):
        x=(xs_[i]+xs_[i+1])/2;bw=(xs_[i+1]-xs_[i])*.40;z0,z1=h*.30,h*.84;y=-d*.90;G.box(p(x,y,(z0+z1)/2),(2*bw*k,.03*k,(z1-z0)*k))
        for q in np.linspace(-bw,bw,7):M_.box(p(x+q,y-.035,(z0+z1)/2),((.050 if abs(q)>bw*.99 or abs(q)<1e-6 else .020)*k,.04*k,(z1-z0)*k))
        for q in np.linspace(z0,z1,6):M_.box(p(x,y-.035,q),(2*bw*k,.04*k,(.050 if q in(z0,z1) else .020)*k))
        T_.box(p(x,y-.02,z0*.5),(2*bw*k,.05*k,z0*.8*k))
    for i,(z,e_) in enumerate(((h*.90,.05),(h*.955,.15),(h*1.0,.27))):T_.box(p(0,0,z),(2*(w+e_)*k,2*(d+e_)*k,h*.040*k))
    for x in np.arange(-w,w+.01,(2*w)/(bays*3)):T_.box(p(x,-d-.17,h*.955),(.085*k,.30*k,h*.085*k))
    if rail_:
        y=-d-.42;x1=w+.42;M_.tube([p(-x1,y,.52),p(x1,y,.52)],.032*k,6);M_.tube([p(-x1,y,.26),p(x1,y,.26)],.020*k,5);M_.tube([p(-x1,y,.10),p(x1,y,.10)],.020*k,5);T_.box(p(0,0,-.03),(2*(x1+.08)*k,2*(d+.50)*k,.09*k))
        for x in np.linspace(-x1,x1,bays*2+1):C.box(p(x,y,.30),(.07*k,.07*k,.66*k))
        for x in np.linspace(-x1,x1,bays*8+1):M_.tube([p(x,y,.10),p(x,y,.26)],.013*k,4)
    C.done(col_);Wl.done(wall_);G.done(win);M_.done(trim);T_.done(trim)
def crown(o,sz,n,seed,m=None,sq=.7):
    """a tree top far away: many small leaves on lumpy clumps"""
    r=np.random.default_rng(seed);c=r.normal(0,1,(11,3))*np.array([.55,.5,.33])*sz;q=c[r.integers(0,11,n)]+(lambda v:v/np.linalg.norm(v,axis=1)[:,None]*(r.random((n,1))**.33)*sz*.42*np.array([1,1,sq]))(r.normal(0,1,(n,3)))+np.array(o);a=r.normal(0,1,(n,3));a/=np.linalg.norm(a,axis=1)[:,None];b=np.cross(a,r.normal(0,1,(n,3)));b/=np.linalg.norm(b,axis=1)[:,None]+1e-9;s_=sz*.050*r.uniform(.6,1.3,(n,1));V=np.stack([q-a*s_,q+b*s_*.45,q+a*s_,q-b*s_*.45],1).reshape(-1,3);mesh(V,np.arange(4*n).reshape(-1,4),m or far_leaf)
# ---- the far shore: a three-storey tower on its terrace, halls either side, a wall running off into the mist
def shore(o,k):
    o=np.array(o,float);A=Bag();p=lambda x,y,z:o+np.array([x,y,z])*k
    for i in range(6):A.box(p(0,0,.25+i*.42),((13.2-i*.24)*k,(6.6-i*.20)*k,.40*k))
    for sx in(-1,1):
        A.box(p(sx*17.5,.6,1.05),(22*k,2.2*k,2.1*k))
        for x in np.arange(7.2,28.4,.62):A.box(p(sx*x,-.42,2.27),(.36*k,.20*k,.36*k))
    for i in range(7):A.box(p(0,-3.5-i*.26,2.35-i*.36),(2.4*k,.30*k,.36*k))
    A.done(ashlar);z=2.72;storey(p(0,0,z),k,4.6,2.1,2.15,7);roof_(p(0,0,z+2.18),k,5.75,3.15,3.7,.95,.62);storey(p(0,0,z+2.85),k,3.55,1.60,1.75,5);roof_(p(0,0,z+4.63),k,4.60,2.55,2.75,.85,.56);storey(p(0,0,z+5.25),k,2.45,1.15,1.50,3);roof_(p(0,0,z+6.78),k,3.45,2.05,1.55,1.75,.60)
    for sx,x,s_ in((-1,11.6,.86),(1,12.6,.80),(1,20.5,.62)):storey(p(sx*x,.8,2.1),k*s_,3.0,1.5,1.7,5,rail_=False);roof_(p(sx*x,.8,2.1+1.72*s_),k*s_,3.9,2.35,2.5,1.35,.45)
    for i,(x,y,s_) in enumerate(((-7.8,1.8,2.1),(-16.5,1.5,2.6),(-21,1.8,2.2),(7.4,2.2,2.2),(16.4,1.9,2.5),(24.6,1.2,2.4),(29,1.4,2.0))):crown(p(x,y,2.3+s_*.75),s_*k,2600,60+i)
shore((-33,94,0),1.12)
# ---- both ends of the bridge
def rock(o,s_,seed,B,sq=.7):
    r=np.random.default_rng(seed);u=np.linspace(0,math.pi,22);v=np.linspace(0,math.tau,34,endpoint=False);V_,U_=np.meshgrid(v,u,indexing='ij');n_=np.stack([np.sin(U_)*np.cos(V_),np.sin(U_)*np.sin(V_),np.cos(U_)],-1);q=1+0*U_
    for i in range(9):d=r.normal(0,1,3);d/=np.linalg.norm(d);q=np.minimum(q,(.62+.34*r.random())/np.maximum(n_@d,.05))
    q=q*(1+.05*fb(n_[...,0]*3+n_[...,2]*5+seed,seed,4));B.grid(np.array(o)+n_*q[...,None]*np.array([1.15,.85,sq])*s_,True)
def shrub(o,sz,n,seed,m=None):crown(o,sz,n,seed,m or bush,.62)
def landing(x,sg,seed):
    r=np.random.default_rng(seed);y=float(by(x));z=float(deck(x));A=Bag();Mo=Bag()
    for i in range(8):                                               # coursed abutment, each stone its own
        h_=.215;w0=-1.75-i*0
        for j in range(5):yy=y-1.62+j*.81+(.20 if i%2 else 0);A.box((x+sg*(.95+r.normal(0,.012)),yy,z-.16-i*h_),(1.95,.79,h_-.014))
    for i in range(5):A.box((x+sg*(2.10+i*.36),y,z-.10-i*.095),(.42,2.7,.17))
    for i in range(9):A.box((x+sg*(3.95+i*.62),y+.10*math.sin(i*1.3),.90-.012*i),(.54+r.uniform(-.06,.06),1.35+r.uniform(-.2,.2),.10),r.uniform(-.10,.10))
    for e_ in(-1.30,1.30):                                           # stone newels with lotus caps, a low parapet
        for q in(.12,1.85):A.box((x+sg*q,y+e_,z+.46),(.24,.24,1.10));A.lathe([(0,0),(.155,.02),(.165,.06),(.10,.10),(.15,.17),(.16,.24),(.10,.33),(0,.40)],(x+sg*q,y+e_,z+1.0),14)
        A.box((x+sg*.98,y+e_,z+.36),(1.50,.13,.54));A.box((x+sg*.98,y+e_,z+.68),(1.55,.19,.09))
    for i in range(26):a=r.uniform(0,math.tau);rock((x+sg*(.7+3.6*abs(math.cos(a)))+r.normal(0,.2),y-2.2-.9*abs(math.sin(a))+r.normal(0,.25) if i%3 else y+2.3+r.normal(0,.3),.02+r.uniform(-.06,.16)),r.uniform(.16,.52),seed+i,Mo if i%4==0 else A)
    A.done(ashlar);Mo.done(moss,True)
    for i in range(9):shrub((x+sg*r.uniform(1.6,6.5),y+r.choice([-1,1])*r.uniform(2.0,2.9),1.0+r.uniform(-.1,.15)),r.uniform(.42,.85),900,seed+100+i)
    blades(x+sg*2.4,y-3.25,1.5,.28,520,.35,1.05,.0);blades(x+sg*5.0,y-2.4,1.6,.5,460,.18,.46,.85,bush)
landing(XB0,-1,310);landing(XB1,1,410)
def pavilion(o,k):
    """a little open pavilion where the bridge meets the land"""
    o=np.array(o,float);C=Bag();T_=Bag();A=Bag();p=lambda x,y,z:o+np.array([x,y,z])*k
    for i in range(3):A.box(p(0,0,.06+i*.13),((4.3-i*.3)*k,(4.3-i*.3)*k,.125*k))
    for x in(-1.45,1.45):
        for y in(-1.45,1.45):C.tube([p(x,y,.42),p(x,y,2.75)],.095*k,12);A.lathe([(0,0),(.17*k,0),(.19*k,.07*k),(.12*k,.13*k),(0,.13*k)],p(x,y,.38),14)
    for y in(-1.45,1.45):
        T_.box(p(0,y,2.62),(3.0*k,.09*k,.16*k));T_.box(p(0,y,2.28),(2.8*k,.06*k,.07*k));T_.box(p(y,0,2.62),(.09*k,3.0*k,.16*k));T_.box(p(y,0,2.28),(.06*k,2.8*k,.07*k))
        for x in np.linspace(-1.3,1.3,14):T_.box(p(x,y,2.44),(.030*k,.035*k,.28*k));T_.box(p(y,x,2.44),(.035*k,.030*k,.28*k))
    for y in(1.45,):
        C.box(p(0,y,.86),(2.8*k,.36*k,.07*k));[C.tube([p(x,y+.16,.88),p(x,y+.34,1.32)],.022*k,5) for x in np.linspace(-1.3,1.3,15)];C.tube([p(-1.35,y+.35,1.33),p(1.35,y+.35,1.33)],.035*k,7)
    C.done(col_,True);T_.done(trim);A.done(ashlar);roof_(p(0,0,2.74),k,2.25,2.25,.10,1.45,.55,rib=.17)
    q=p(0,-.0,2.06);Q_=Bag();Q_.lathe([(.02,-.17),(.08,-.16),(.12,-.05),(.12,.06),(.08,.16),(.02,.17)],q,18);Q_.done(lamp_,True);l_=bpy.data.lights.new('l','POINT');l_.energy=30;l_.color=(1,.55,.24);l_.shadow_soft_size=.12;h_=bpy.data.objects.new('l',l_);h_.location=q;h_.visible_glossy=False;S.collection.objects.link(h_)
pavilion((XB0-5.6,float(by(XB0))+.2,.92),1.02);pavilion((XB1+5.4,float(by(XB1))+.2,.90),.96)
# pear trees in flower on both banks, all blossom in one mesh
def pear(o,H,seed,n):
    r=np.random.default_rng(seed);o=np.array(o,float);T_=Bag();tips=[]
    def grow(p,d,l,r0,lv):
        P_=[p]
        for i in range(7):d=d+r.normal(0,.15,3)+np.array([0,0,.05]);d/=np.linalg.norm(d);P_.append(P_[-1]+d*l/7)
        P_=np.array(P_);T_.tube(P_,np.linspace(r0,r0*.5,8),7)
        if lv>=2:tips.extend(P_[2:])
        if lv<4:
            for i in range(3 if lv else 5):a=r.uniform(0,math.tau);j=r.integers(4,8);grow(P_[j],d*.55+np.array([math.cos(a),math.sin(a),.35])*.75,l*r.uniform(.55,.78),r0*.52,lv+1)
    grow(o,np.array([.08,0,1.]),H*.30,.125*H/5,0);T_.done(bark,True);tp=np.array(tips);c=tp[r.integers(0,len(tp),n)]+r.normal(0,.085*H/5,(n,3));V=[];F=[]
    a=r.normal(0,1,(n,3));a/=np.linalg.norm(a,axis=1)[:,None];u=np.cross(a,[.3,.5,.8]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(a,u);s_=r.uniform(.024,.040,n)*H/5
    for i in range(5):g=i*math.tau/5;d1=u*math.cos(g)+v*math.sin(g);d2=-u*math.sin(g)+v*math.cos(g);V.append(np.stack([c,c+(d1*.62+d2*.42+a*.22)*s_[:,None],c+(d1*1.05+a*.36)*s_[:,None],c+(d1*.62-d2*.42+a*.22)*s_[:,None]],1))
    V=np.concatenate(V).reshape(-1,3);PEAR.append((mesh(V,np.arange(len(V)).reshape(-1,4),petal),o))
PEAR=[]
for x_,y_,h_,s_,n_ in((XB0-2.6,3.2,7.4,5,15000),(XB0-7.6,1.0,6.2,15,11000),(XB0-3.4,-2.6,5.2,23,9000),(XB1+1.2,3.4,7.0,8,14000),(XB1+5.6,.6,6.0,31,10000),(XB1+1.0,-3.0,4.8,37,8000)):pear((x_,float(by(XB0 if x_<0 else XB1))+y_,.85),h_,s_,n_)
# ---- the bridge itself: a scalloped fascia, carved beam ends, stone feet under the posts
Fa=Bag();Ft=Bag();X_=np.linspace(XB0,XB1,900)
for e_ in(-1.19,1.19):
    lo=-.17-.055*np.abs(np.sin((X_-XB0)*math.pi/.38));V=np.stack([np.stack([X_,by(X_)+e_,deck(X_)+.035],1),np.stack([X_,by(X_)+e_,deck(X_)+lo],1)],1);Fa.grid(V);V2=V.copy();V2[...,1]+=.03*np.sign(e_);Fa.grid(V2);Fa.tube(np.stack([X_[::12],by(X_[::12])+e_*1.012,deck(X_[::12])+.035],1),.030,6)
for x in np.arange(XB0+1.2,XB1,3.05):
    for e_ in(-1.02,1.02):Ft.lathe([(.05,-.6),(.40,-.6),(.36,.02),(.27,.12),(.24,.20),(.13,.24)],(x+.025,by(x)+e_*1.14,0),16)
    for e_ in(-1.46,1.46):Fa.lathe([(0,-.11),(.09,-.09),(.115,0),(.09,.09),(0,.11)],(x,by(x)+e_,deck(x)-.36),10)
Fa.done(lacquer);Ft.done(ashlar,True)
# ---- sheets of mist drifting over the lake
def veil(y,z1,a_,seed,sc):
    m,N,L=nodes('veil');g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);t=noise(N,L,sc,(1,1,3.2),5);MIST.append([q for q in N if q.type=='MAPPING'][-1]);u=mth(N,L,'DIVIDE',s.outputs['Z'],z1);fall=mth(N,L,'MULTIPLY',mth(N,L,'MAXIMUM',mth(N,L,'SUBTRACT',1.,u),0.),mth(N,L,'MINIMUM',mth(N,L,'MULTIPLY',u,9.),1.));q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs['From Min'].default_value=.36;q.inputs['From Max'].default_value=.72;L.new(t,q.inputs['Value']);al=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',q.outputs[0],fall),a_)
    e_=N.new('ShaderNodeEmission');L.new(mixc(N,L,lit(N,L),[v*.80 for v in FOG],[v*1.62 for v in FOG]),e_.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');L.new(al,mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e_.outputs[0],mx.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(mx.outputs[0],o.inputs[0]);ob=mesh([(-160,y,0),(200,y,0),(200,y,z1),(-160,y,z1)],[(0,1,2,3)],m);ob.visible_shadow=False
MIST=[];veil(22,3.0,.62,1,.085);veil(46,7.5,.75,2,.045);veil(128,17,.80,3,.018)
