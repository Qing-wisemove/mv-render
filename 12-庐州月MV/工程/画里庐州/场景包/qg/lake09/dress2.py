# fine building for the far shore and both ends of the bridge; runs inside the scene
rq=np.random.default_rng(77)
winoff=paint('winoff',(.060,.056,.046),(.105,.098,.080),9,bump=.1,k=.0040);tile_=paint('tile',(.020,.030,.036),(.060,.078,.086),5,rough=.55,k=.0040);col_=paint('column',(.085,.030,.022),(.20,.070,.048),6,(3,3,.6),k=.0040);wall_=paint('limewall',(.30,.33,.33),(.50,.52,.50),1.1,k=.0040);trim=paint('trim',(.030,.034,.034),(.085,.080,.070),8,k=.0040)
ashlar=paint('ashlar',(.085,.098,.100),(.235,.250,.245),2.6,bump=.9,k=.0050);moss=paint('moss',(.030,.046,.026),(.085,.115,.055),5.,bump=.8);bush=paint('bush',(.030,.055,.032),(.090,.130,.065),2.,trans=.35,bump=0);far_leaf=paint('farleaf',(.022,.040,.036),(.060,.090,.070),1.2,trans=.3,bump=0,k=.0045)
def roof_old(o,k,a,b,c_,h,lift,ov=.0,rib=.30,mat=None,orn=1.):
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
    for sx in(-1,1):R_.tube(o+np.array([(sx*c_,0,h+.1),(sx*(c_+.05*orn),0,h+.1+.32*orn),(sx*(c_-.10*orn),0,h+.1+.52*orn),(sx*(c_-.26*orn),0,h+.1+.46*orn)])*k,np.array([.12,.11,.075,.03])*k*(.35+.65*orn),9)
    R_.done(tile_,True)
exec(compile(open(os.path.join(here,'songwork.py'),encoding='utf-8').read(),'songwork','exec'))
def storey(o,k,w,d,h,bays,front=True,rail_=True,light=1.):
    """columns, sill walls, latticed windows lit from within, bracket band, a balcony rail"""
    o=np.array(o,float);C=Bag();Wl=Bag();G=Bag();G2=Bag();M_=Bag();T_=Bag();lit_=globals().get('WLIT');xs_=np.linspace(-w,w,bays+1);p=lambda x,y,z:o+np.array([x,y,z])*k
    for x in xs_:
        for y in(-d,d):C.tube([p(x,y,0),p(x,y,h)],.095*k,9)
    for y in np.linspace(-d,d,4)[1:-1]:
        for x in(-w,w):C.tube([p(x,y,0),p(x,y,h)],.095*k,9)
    Wl.box(p(0,0,h/2),(1.90*w*k,1.72*d*k,h*k))
    for i in range(bays):
        x=(xs_[i]+xs_[i+1])/2;bw=(xs_[i+1]-xs_[i])*.40;z0,z1=h*.30,h*.84;y=-d*.90;(G if lit_ is None or lit_[i%len(lit_)] else G2).box(p(x,y,(z0+z1)/2),(2*bw*k,.03*k,(z1-z0)*k))
        for q in np.linspace(-bw,bw,7):M_.box(p(x+q,y-.035,(z0+z1)/2),((.050 if abs(q)>bw*.99 or abs(q)<1e-6 else .020)*k,.04*k,(z1-z0)*k))
        for q in np.linspace(z0,z1,6):M_.box(p(x,y-.035,q),(2*bw*k,.04*k,(.050 if q in(z0,z1) else .020)*k))
        T_.box(p(x,y-.02,z0*.5),(2*bw*k,.05*k,z0*.8*k))
    for i,(z,e_) in enumerate(((h*.90,.05),(h*.955,.15),(h*1.0,.27))):T_.box(p(0,0,z),(2*(w+e_)*k,2*(d+e_)*k,h*.040*k))
    for x in np.arange(-w,w+.01,(2*w)/(bays*3)):T_.box(p(x,-d-.17,h*.955),(.085*k,.30*k,h*.085*k))
    if rail_:
        y=-d-.42;x1=w+.42;M_.tube([p(-x1,y,.52),p(x1,y,.52)],.032*k,6);M_.tube([p(-x1,y,.26),p(x1,y,.26)],.020*k,5);M_.tube([p(-x1,y,.10),p(x1,y,.10)],.020*k,5);T_.box(p(0,0,-.03),(2*(x1+.08)*k,2*(d+.50)*k,.09*k))
        for x in np.linspace(-x1,x1,bays*2+1):C.box(p(x,y,.30),(.07*k,.07*k,.66*k))
        for x in np.linspace(-x1,x1,bays*8+1):M_.tube([p(x,y,.10),p(x,y,.26)],.013*k,4)
    C.done(col_);Wl.done(wall_);M_.done(trim);T_.done(trim)
    if G.V:G.done(win)
    if G2.V:G2.done(winoff)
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
    A.done(ashlar);z=2.72
    storey(p(0,0,z),k,4.6,2.1,2.15,7);roof_(p(0,0,z+2.18),k,5.75,3.15,3.7,.95,.62)
    # From the low lens this water gate is a one-storey hall. The upper
    # pavilion of the scroll stands on the terrace just behind the wall.
    if globals().get('INK_LAKE',False):before=set(S.objects)
    storey(p(0,0,z+2.85),k,3.55,1.60,1.75,5);roof_(p(0,0,z+4.63),k,4.60,2.55,2.75,.85,.56);storey(p(0,0,z+5.25),k,2.45,1.15,1.50,3);roof_(p(0,0,z+6.78),k,3.45,2.05,1.55,1.75,.60)
    if globals().get('INK_LAKE',False):
        global gate_lights09
        gate_lights09=[ob for ob in S.objects if ob not in before]
        for ob in gate_lights09:
            ob.visible_camera=ob.visible_shadow=ob.visible_diffuse=False
    for sx,x,s_ in((-1,11.6,.86),(1,12.6,.80),(1,20.5,.62)):storey(p(sx*x,.8,2.1),k*s_,3.0,1.5,1.7,5,rail_=False);roof_(p(sx*x,.8,2.1+1.72*s_),k*s_,3.9,2.35,2.5,1.35,.45)
    for i,(x,y,s_) in enumerate(((-7.8,1.8,2.1),(-16.5,1.5,2.6),(-21,1.8,2.2),(7.4,2.2,2.2),(16.4,1.9,2.5),(24.6,1.2,2.4),(29,1.4,2.0))):crown(p(x,y,2.3+s_*.75),s_*k,2600,60+i)
shore((-33,94,0),1.12)
if globals().get('INK_LAKE',False):
    def ink_pavilion():
        k=1.10
        p=lambda x,y,z:np.array((-24.6,102.4,0.))+np.array((x,y,z))*k
        # Stone terrace, battered slightly inwards with each course.
        z=6.65
        B=Bag()
        for i in range(18):
            B.box(p(0,0,-.19+.38*i),((14.2-.16*i)*k,(8.1-.1*i)*k,.393*k))
        for i in range(23):
            B.box(p(5.56+i*.287,0,6.10-.284*i),(.307*k,2.54*k,.331*k))
        B.done(ashlar)
        storey(p(0,0,z),k,4.6,2.1,2.15,7);roof_(p(0,0,z+2.18),k,5.75,3.15,3.7,.95,.62);storey(p(0,0,z+2.85),k,3.55,1.60,1.75,5);roof_(p(0,0,z+4.63),k,4.60,2.55,2.75,.85,.56);storey(p(0,0,z+5.25),k,2.45,1.15,1.50,3);roof_(p(0,0,z+6.78),k,3.45,2.05,1.55,1.75,.60)
    before_pavilion=set(S.objects)
    ink_pavilion()
    pavilion09=[ob for ob in S.objects if ob not in before_pavilion]
    isle(-24.,102.,19.,9.,1.28,728,0)

isle(3.5,92,10,4.2,2.3,501,5,(3.,5.5));isle(-70,92,11,4.5,2.4,502,6,(3.,5.5));isle(-33,88.5,34,1.6,.9,503,0)
farring(520,15,71,.80,2.2,'farring');farring(330,7.5,75,.66,.0,'farring2')
for q_ in((120,46,17,5,1.6,511,6),(152,98,24,7,2.2,512,8),(92,132,15,5,1.8,513,5),(-108,34,16,5,1.7,514,6),(-142,74,26,7,2.4,515,8),(-98,-12,13,4,1.5,516,4),(205,30,30,8,2.6,517,8),(-190,10,30,8,2.8,518,8)):isle(*q_)
# ---- both ends of the bridge
def rock_old(o,s_,seed,B,sq=.7):
    r=np.random.default_rng(seed);u=np.linspace(0,math.pi,22);v=np.linspace(0,math.tau,34,endpoint=False);V_,U_=np.meshgrid(v,u,indexing='ij');n_=np.stack([np.sin(U_)*np.cos(V_),np.sin(U_)*np.sin(V_),np.cos(U_)],-1);q=1+0*U_
    for i in range(9):d=r.normal(0,1,3);d/=np.linalg.norm(d);q=np.minimum(q,(.62+.34*r.random())/np.maximum(n_@d,.05))
    q=q*(1+.05*fb(n_[...,0]*3+n_[...,2]*5+seed,seed,4));B.grid(np.array(o)+n_*q[...,None]*np.array([1.15,.85,sq])*s_,True)
def shrub(o,sz,n,seed,m=None):
    """a low bush: twigs from one root, small leaves set along them"""
    r=np.random.default_rng(seed);B=Bag();V=[];o=np.array(o,float)-np.array([0,0,sz*.25]);K_=16
    for i in range(K_):
        a=r.uniform(0,math.tau);q=np.linspace(0,1,12);l=sz*r.uniform(.45,.85);h=sz*r.uniform(.45,.95);P_=o+np.stack([math.cos(a)*l*q**1.2,math.sin(a)*l*q**1.2,h*np.sin(q*1.7)],1)+np.cumsum(r.normal(0,.014*sz,(12,3)),0);B.tube(P_,np.linspace(.011,.002,12)*max(sz,.4),5);k=int(n*2.6/K_);t=.18+.82*r.random(k)**.7;c=np.stack([np.interp(t,q,P_[:,j]) for j in range(3)],1)+r.normal(0,.075*sz,(k,3))*np.array([1,1,.8]);d=r.normal(0,1,(k,3));d[:,2]+=.3;d/=np.linalg.norm(d,axis=1)[:,None];b=np.cross(d,r.normal(0,1,(k,3))+np.array([0,0,1.6]));b/=np.linalg.norm(b,axis=1)[:,None]+1e-9;s_=r.uniform(.014,.030,(k,1));V.append(np.stack([c,c+d*s_*.55+b*s_*.40,c+d*s_*1.4,c+d*s_*.55-b*s_*.40],1).reshape(-1,3))
    B.done(bark,True);V=np.concatenate(V);mesh(V,np.arange(len(V)).reshape(-1,4),m or bush)
def bev2(o,w=.012):m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=2;m.limit_method='ANGLE';m.angle_limit=.9;return o
def landing(x,sg,seed):
    r=np.random.default_rng(seed);y=float(by(x));z=float(deck(x));A=Bag();Cq=Bag();Mo=Bag()
    for i in range(8):                                               # coursed abutment, each stone its own
        h_=.215;w0=-1.75-i*0
        b_=np.linspace(-2.025,2.025,6);b_[1:-1]+=.2*(i%2)
        for j in range(5):A.box((x+sg*(.95+r.normal(0,.010)),y+(b_[j]+b_[j+1])/2,z-.16-i*h_),(1.95,b_[j+1]-b_[j]-.016,h_-.014))
    A.box((x+sg*2.0,y,z-.42),(.42,2.9,.88));A.box((x+sg*2.36,y,z-.40),(.36,2.5,.88))
    for i in range(2):A.box((x+sg*(2.85+i*.62),y+.10*math.sin(i*1.3),z-.20+.010*i+r.normal(0,.006)),(.57+r.uniform(-.04,.03),1.45+r.uniform(-.2,.2),.50),r.uniform(-.10,.10))
    for e_ in(-1.30,1.30):stonerail(A,Cq,(x+sg*.12,y+e_,z-.055),(x+sg*1.88,y+e_,z-.055),1)
    Sr=Bag()
    for i in range(26):
        a=r.uniform(0,math.tau);x_=x+sg*(.7+3.6*abs(math.cos(a)))+r.normal(0,.2);y_=y-2.2-.9*abs(math.sin(a))+r.normal(0,.25) if i%3 else y+2.3+r.normal(0,.3);z_=.02+r.uniform(-.06,.16);s0=r.uniform(.16,.52)
        if abs(x_-x)>1.35:continue                           # only where the bank runs down into the water
        rock((x_,y_,z_-.12),s0,seed+i,Mo if i%4==0 else Sr)
    if Sr.V:Sr.done(shorestone,True)
    bev2(A.done(ashlar));Cq.done(ashlar,True)
    if Mo.V:Mo.done(moss,True)
    for i in range(9):
        sx_,sy_,sd_=x+sg*r.uniform(1.6,6.5),r.choice([-1,1])*r.uniform(2.0,2.9),r.uniform(.42,.85)
        if sg<0 and sy_<0 and sx_>-19.6:sy_=-sy_                     # keep the stone and the flower clear
        if abs(abs(sx_-x)-5.5)<2.5+sd_*.5:sy_=math.copysign(3.05+sd_*.3,sy_)
        shrub((sx_,y+sy_,.95),sd_,900,seed+100+i)
    blades(x+sg*2.4,y-3.25,1.5,.28,520,.35,1.05,.0);blades(x+sg*5.0,y-2.4,1.6,.5,460,.18,.46,.85,bush)
landing(XB0,-1,310);landing(XB1,1,410)
def pavilion(o,k):
    """a little open pavilion where the bridge meets the land"""
    o=np.array(o,float);C=Bag();T_=Bag();A=Bag();Cq=Bag();p=lambda x,y,z:o+np.array([x,y,z])*k;rg=np.random.default_rng(int(abs(o[0])*10))
    for i in range(4):                                      # a bonded stone platform that goes down into the ground, a coping round the top, two steps on the open side
        for sg in(-1,1):
            e_=np.linspace(-2.02,2.02,7);e_[1:-1]+=.14*(i%2-.5)
            for u,v in zip(e_,e_[1:]):A.box(p((u+v)/2,sg*1.86,.225-i*.205),((v-u-.012)*k,.32*k,.196*k));A.box(p(sg*1.86,(u+v)/2,.225-i*.205),(.32*k,(v-u-.012)*k if abs(u+v)<3.4 else (v-u-.33)*k,.196*k))
    for sg in(-1,1):
        for u,v in zip(np.linspace(-2.11,2.11,6),np.linspace(-2.11,2.11,6)[1:]):A.box(p((u+v)/2,sg*1.955,.375),((v-u-.010)*k,.31*k,.105*k))
        for u,v in zip(np.linspace(-1.80,1.80,5),np.linspace(-1.80,1.80,5)[1:]):A.box(p(sg*1.955,(u+v)/2,.375),(.31*k,(v-u-.010)*k,.105*k))
    A.box(p(0,0,.0),(3.6*k,3.6*k,.66*k));F_=Bag();paving(F_,-1.80,1.80,-1.80,1.80,0.,.60,rg);F_.V=[o+(v+np.array([0,0,.378]))*k for v in F_.V];A.V+=F_.V;A.F+=[tuple(i+A.n for i in f) for f in F_.F];A.n+=F_.n
    for i in range(2):A.box(p(0,-2.26-i*.33,.215-i*.15-.35),(1.55*k,.335*k,.86*k))
    for x in(-1.45,1.45):
        for y in(-1.45,1.45):C.tube([p(x,y,.56),p(x,y,1.5),p(x,y,2.62)],np.array([.108,.106,.094])*k,28);colbase(A,Cq,p(x,y,.42),k*.86);dougong(T_,p(x,y,2.60),((( x,0),.62),((0,y),.62),((-x,0),.50),((0,-y),.50)),.62*k)
    for y in(-1.45,1.45):
        beamq(T_,p(-1.45,y,2.50),p(1.45,y,2.50),.105*k,.20*k);beamq(T_,p(y,-1.45,2.50),p(y,1.45,2.50),.105*k,.20*k);beamq(T_,p(-2.0,y*1.27,2.80),p(2.0,y*1.27,2.80),.09*k,.11*k);beamq(T_,p(y*1.27,-2.0,2.80),p(y*1.27,2.0,2.80),.09*k,.11*k);beamq(T_,p(-1.75,y,2.79),p(1.75,y,2.79),.11*k,.13*k);beamq(T_,p(y,-1.75,2.79),p(y,1.75,2.79),.11*k,.13*k);dougong(T_,p(0,y,2.60),(((0,y),.50),),.50*k);dougong(T_,p(y,0,2.60),(((y,0),.50),),.50*k)
    seatrail(C,p(-1.35,1.45,.42),p(1.35,1.45,.42),(0,1),.43*k)
    C.done(col_,True);bev2(T_.done(trim),.006);bev2(A.done(ashlar),.010);Cq.done(ashlar,True);roof_(p(0,0,2.80),k,2.30,2.30,.10,1.50,.50,rib=.19,orn=.45)
    q=p(0,-.0,2.06);lamp3(q,pavglow,3.6,True);l_=bpy.data.lights.new('l','POINT');l_.energy=30;l_.color=(1,.55,.24);l_.shadow_soft_size=.12;h_=bpy.data.objects.new('l',l_);h_.location=q;h_.visible_glossy=False;S.collection.objects.link(h_)
pavilion((XB0-5.6,float(by(XB0))+.2,.92),1.02);pavilion((XB1+5.4,float(by(XB1))+.2,.90),.96)
# pear trees in flower on both banks, all blossom in one mesh
def pear(o,H,seed,n,mt=None,sz=1.,sp=1.,keep=True):
    r=np.random.default_rng(seed);o=np.array(o,float);T_=Bag();tips=[]
    def grow(p,d,l,r0,lv):
        P_=[p]
        for i in range(7):d=d+r.normal(0,.15,3)+np.array([0,0,.05]);d/=np.linalg.norm(d);P_.append(P_[-1]+d*l/7)
        P_=np.array(P_)
        if lv<3:                                            # a rounder line through the same points, thicker where it leaves the parent
            q=np.linspace(0,7,29);i_=np.clip(q.astype(int),0,6);f_=(q-i_)[:,None];E2=np.concatenate([[2*P_[0]-P_[1]],P_,[2*P_[-1]-P_[-2]]]);A0,A1,A2,A3=E2[i_],E2[i_+1],E2[i_+2],E2[i_+3];C2_=.5*(2*A1+(A2-A0)*f_+(2*A0-5*A1+4*A2-A3)*f_**2+(3*A1-A0-3*A2+A3)*f_**3);w_=np.linspace(0,1,29);rad=r0*(1-.5*w_)*(1+(.85 if lv else .75)*np.exp(-w_*(11 if lv else 9)))*(1+.05*np.sin(w_*17+lv*2+r0*90))
            if lv:C2_=np.concatenate([[C2_[0]-(C2_[1]-C2_[0])*1.5],C2_]);rad=np.concatenate([[rad[0]*.7],rad])
            T_.tube(C2_,rad,(20,14,9)[lv])
        else:T_.tube(P_,np.linspace(r0,r0*.5,8),(6,5)[min(lv-3,1)])
        if lv>=2:tips.extend(P_[2:])
        if lv<4:
            for i in range(3 if lv else 5):a=r.uniform(0,math.tau);j=r.integers(4,8);grow(P_[j],d*.55+np.array([math.cos(a),math.sin(a),.35])*.75,l*r.uniform(.55,.78),r0*.52,lv+1)
    grow(o,np.array([.08,0,1.]),H*.30,.125*H/5,0);T_.done(bark,True);tp=np.array(tips);c=tp[r.integers(0,len(tp),n)]+r.normal(0,.085*H/5*sp,(n,3));V=[];F=[]
    a=r.normal(0,1,(n,3));a/=np.linalg.norm(a,axis=1)[:,None];u=np.cross(a,[.3,.5,.8]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(a,u);s_=r.uniform(.024,.040,n)*H/5*sz
    for i in range(5):g=i*math.tau/5;d1=u*math.cos(g)+v*math.sin(g);d2=-u*math.sin(g)+v*math.cos(g);V.append(np.stack([c,c+(d1*.62+d2*.42+a*.22)*s_[:,None],c+(d1*1.05+a*.36)*s_[:,None],c+(d1*.62-d2*.42+a*.22)*s_[:,None]],1))
    V=np.concatenate(V).reshape(-1,3);ob_=mesh(V,np.arange(len(V)).reshape(-1,4),mt or petal)
    if keep:PEAR.append((ob_,o))
PEAR=[]
for x_,y_,h_,s_,n_ in((XB0-4.4,4.5,7.4,5,15000),(XB0-10.8,-3.5,5.6,15,11000),(XB0-3.6,-2.75,5.2,23,9000),(XB1+4.6,5.2,7.0,8,14000),(XB1+9.6,-1.0,6.0,31,10000),(XB1+1.0,-3.0,4.8,37,8000)):pear((x_,float(by(XB0 if x_<0 else XB1))+y_,.62),h_,s_,n_)
# ---- the bridge itself: a scalloped fascia, carved beam ends, stone feet under the posts
Fa=Bag();Br=Bag();XP=np.arange(XB0+1.2,XB1,3.05);XJ=np.r_[XB0,XP,XB1]
for e_ in(-1.17,1.17):
    for x0,x1 in zip(XJ,XJ[1:]):beamq(Fa,(x0+.006,float(by(x0))+e_,float(deck(x0))-.105),(x1-.006,float(by(x1))+e_,float(deck(x1))-.105),.070,.250)
    Fa.tube(np.stack([X_:=np.linspace(XB0,XB1,90),by(X_)+e_,deck(X_)+.030],1),.036,8)
for x in XP:
    y=float(by(x));d_=float(deck(x));plate(Br,[(-.52,.075),(.52,.075),(.52,.02),(.34,-.075),(-.34,-.075),(-.52,.02)],(x,y-.98,d_-.27),(1,0,0),(0,0,1),(0,1,0),.16);plate(Br,[(-.52,.075),(.52,.075),(.52,.02),(.34,-.075),(-.34,-.075),(-.52,.02)],(x,y+.98,d_-.27),(1,0,0),(0,0,1),(0,1,0),.16)
    beamq(Br,(x,y-1.52,d_-.43),(x,y+1.52,d_-.43),.21,.20);beamq(Br,(x+.13,y-1.30,.62),(x+.13,y+1.30,.62),.075,.15)
    if d_>1.9:beamq(Br,(x-.13,y-1.10,.72),(x-.13,y+1.02,d_-.62),.070,.125);beamq(Br,(x+.13,y+1.10,.72),(x+.13,y-1.02,d_-.62),.070,.125)
    for e_ in(-1,1):Br.tube([(x-.19,y+e_*1.13,.62),(x+.21,y+e_*1.13,.62)],.020,10)
for e_ in(-1.08,1.08):                                              # the rail ends in a post of its own at the stone
    x=XB1-.07;Fa.box((x,by(x)+e_,deck(x)+.50),(.145,.145,1.06));budcap(Fa,(x,by(x)+e_,deck(x)+1.035))
bev2(Fa.done(lacquer),.007);bev2(Br.done(post),.010)
# ---- sheets of mist drifting over the lake
def veil(y,z1,a_,seed,sc):
    m,N,L=nodes('veil');g=N.new('ShaderNodeNewGeometry');s=N.new('ShaderNodeSeparateXYZ');L.new(g.outputs['Position'],s.inputs[0]);t=noise(N,L,sc,(1,1,3.2),5);MIST.append([q for q in N if q.type=='MAPPING'][-1]);u=mth(N,L,'DIVIDE',s.outputs['Z'],z1);fall=mth(N,L,'MULTIPLY',mth(N,L,'MAXIMUM',mth(N,L,'SUBTRACT',1.,u),0.),mth(N,L,'MINIMUM',mth(N,L,'MULTIPLY',u,9.),1.));q=N.new('ShaderNodeMapRange');q.interpolation_type='SMOOTHSTEP';q.inputs['From Min'].default_value=.36;q.inputs['From Max'].default_value=.72;L.new(t,q.inputs['Value']);al=mth(N,L,'MULTIPLY',mth(N,L,'MULTIPLY',q.outputs[0],fall),a_)
    e_=N.new('ShaderNodeEmission');L.new(mixc(N,L,lit(N,L),[v*.80 for v in FOG],[v*1.62 for v in FOG]),e_.inputs[0]);tr=N.new('ShaderNodeBsdfTransparent');mx=N.new('ShaderNodeMixShader');L.new(al,mx.inputs[0]);L.new(tr.outputs[0],mx.inputs[1]);L.new(e_.outputs[0],mx.inputs[2]);o=N.new('ShaderNodeOutputMaterial');L.new(mx.outputs[0],o.inputs[0]);ob=mesh([(-700,y,0),(700,y,0),(700,y,z1),(-700,y,z1)],[(0,1,2,3)],m);ob.visible_shadow=False
MIST=[];veil(22,3.0,.62,1,.085);veil(46,7.5,.75,2,.045);veil(128,17,.80,3,.018)
