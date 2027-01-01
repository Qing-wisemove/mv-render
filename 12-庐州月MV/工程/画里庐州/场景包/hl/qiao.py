"""The c13 set, cut down to what the roof shot sees.
Geometry blocks taken from the patched kit_lake/base, dress2, fine, songwork.
Run in a local namespace by he.py; axes and metre scale are exactly those of c13.
"""
def bv(o,w=.008,n=2,a=.7):m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=n;m.limit_method='ANGLE';m.angle_limit=a;return o
def beamq(B,p,q,w,h):
    """a squared timber from p to q, w across and h deep"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;l=np.linalg.norm(d);d/=l;s_=np.cross(d,[0,0,1.]);n_=np.linalg.norm(s_);s_=s_/n_ if n_>1e-6 else np.array([1.,0,0]);u_=np.cross(s_,d);V=[c+s_*a*w/2+u_*b*h/2 for c in(p,q) for a in(-1,1) for b in(-1,1)];B.add(V,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
def plate(B,pts,axis_o,ex,ez,ey,th):
    """a flat outline (x,z pairs) given thickness: ridge-end ornaments, corbels"""
    pts=np.array(pts,float);n=len(pts);o=np.array(axis_o,float);ex,ey,ez=np.array(ex,float),np.array(ey,float),np.array(ez,float);A_=[o+ex*x+ez*z-ey*th/2 for x,z in pts];C_=[o+ex*x+ez*z+ey*th/2 for x,z in pts];B.add(A_+C_,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)])
def bez(P,n=6):
    """round a coarse outline"""
    P=np.array(P,float);out=[]
    for i in range(len(P)):
        a,b,c=P[i-1],P[i],P[(i+1)%len(P)];p,q=(a+b*3)/4 if np.linalg.norm(b-a)>1e-6 else b,(c+b*3)/4
        for t in np.linspace(0,1,n):out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return np.array(out)
CHIWEI=bez([(0,0),(.46,0),(.47,.13),(.36,.19),(.29,.30),(.30,.43),(.40,.52),(.46,.60),(.38,.70),(.22,.68),(.07,.55),(-.03,.34),(-.04,.13)],4)
def roof_(o,k,a,b,c_,h,lift,ov=.0,rib=.30,mat=None,orn=1.):
    o=np.array(o,float);n=176;lift=lift*.66;rib=max(.165,rib*.80);s=np.linspace(0,4,n,endpoint=False);X=np.zeros(n);Y=np.zeros(n);gab=c_>a*.93
    for i,q in enumerate(s):e_=int(q);f_=q-e_;X[i],Y[i]=[(-a+2*a*f_,-b),(a,-b+2*b*f_),(a-2*a*f_,b),(-a,b-2*b*f_)][e_]
    cr=(np.minimum(np.abs(X)/a,1)*np.minimum(np.abs(Y)/b,1))**6*(0. if gab else 1.)
    def P(x,y,cn,t):tx=np.clip(x,-c_,c_);return np.stack([x+(tx-x)*t+x/a*.07*a*cn*(1-t)**3,y*(1-t)+y/b*.07*b*cn*(1-t)**3,h*(.42*t+.58*t**2.1)+lift*cn*(1-t)**2.6],-1)
    T=np.linspace(0,1,19);S_=np.stack([P(X,Y,cr,t) for t in T],1);B=Bag();B.grid(o+S_*k,True);U=S_*1.;U[...,2]-=.085;B.grid(o+U[:,:9]*k,True);B.grid(o+np.stack([S_[:,0],U[:,0]],1)*k,True);B.done(tile_,True);R_=Bag();E_=Bag()
    per=[(x,-b) for x in np.arange(-a+rib*.5,a,rib)]+[(x,b) for x in np.arange(-a+rib*.5,a,rib)]+([] if gab else [(-a,y) for y in np.arange(-b+rib*.5,b,rib)]+[(a,y) for y in np.arange(-b+rib*.5,b,rib)]);m_=int(max(12,min(30,b/.17)))
    for x,y in per:                                         # cover tiles, each lapping the one below, a round end tile at the eave
        cn=(min(abs(x)/a,1)*min(abs(y)/b,1))**6*(0. if gab else 1.);tt=np.linspace(0,.985,m_*2);L=np.stack([P(np.array(x),np.array(y),cn,t) for t in tt]);L[:,2]+=.026;R_.tube(o+L*k,(.036+.0085*(np.arange(m_*2)%2))*k,6);d=L[0]-L[1];d/=np.linalg.norm(d)+1e-9;R_.tube([o+(L[0]-d*.02)*k,o+(L[0]+d*.018)*k,o+(L[0]+d*.026)*k],np.array([.052,.052,.012])*k,10)
    for sg in(0,):                                          # eave board, then round rafters
        ring=np.concatenate([S_[:,0],S_[:1,0]]);ring2=ring.copy();ring2[:,2]-=.115;ring2[:,:2]*=.985;E_.tube(o+ring2*k,.030*k,6)
    st=.21;pr=[(x,-b) for x in np.arange(-a+.12,a-.05,st)]+[(x,b) for x in np.arange(-a+.12,a-.05,st)]+([] if gab else [(-a,y) for y in np.arange(-b+.12,b-.05,st)]+[(a,y) for y in np.arange(-b+.12,b-.05,st)])
    for x,y in pr:
        cn=(min(abs(x)/a,1)*min(abs(y)/b,1))**6*(0. if gab else 1.);p0,p1=P(np.array(x),np.array(y),cn,.030),P(np.array(x),np.array(y),cn,.40)
        E_.tube([o+(p0-[0,0,.150])*k,o+(p1-[0,0,.150])*k],.031*k,7)
    if not gab:
        for sx in(-1,1):
            for sy in(-1,1):
                L=np.stack([P(np.array(sx*a),np.array(sy*b),1.,t) for t in np.linspace(0,.992,20)]);L[:,2]+=.045;d=(L[0]-L[1])/np.linalg.norm(L[0]-L[1]);tip=np.stack([L[0]+d*.05+[0,0,.012],L[0]+d*.10+[0,0,.040]])[::-1];L=np.concatenate([tip,L]);R_.tube(o+L*k,np.r_[.030,.052,np.linspace(.062,.080,20)]*k,9);L2=L[2:].copy();L2[:,2]+=.070;R_.tube(o+L2[1:]*k,np.linspace(.040,.050,19)*k,8);q0,q1=P(np.array(sx*a),np.array(sy*b),1.,.0)-[0,0,.17],P(np.array(sx*a),np.array(sy*b),1.,.42)-[0,0,.18];beamq(E_,o+q0*k,o+q1*k,.11*k,.15*k)
    Rg=Bag()
    if c_>.42:                                              # closed ridge: seat, courses, a round cap; chiwei at the ends
        Rg.box(o+np.array([0,0,h+.02])*k,(2*(c_+.05)*k,.215*k,.24*k));Rg.box(o+np.array([0,0,h+.185])*k,(2*(c_+.03)*k,.145*k,.11*k));q=np.linspace(-1,1,21);R_.tube(o+np.stack([q*(c_+.02),0*q,h+.262+.05*orn*np.abs(q)**5],1)*k,.062*k,10)
        for z in(.085,.135,.235):
            for y in(-1,1):R_.tube(o+np.stack([q*(c_+.035),0*q+y*(.112 if z<.14 else .076),0*q+h+z],1)*k,.013*k,6)
        so=.62+.38*orn
        for sx in(-1,1):plate(Rg,CHIWEI*so*[1.,1.05],o+np.array([sx*(c_+.10),0,h-.03])*k,[-sx*k,0,0],[0,0,k],[0,1.,0],.135*k*so)
        if gab:
            for sx in(-1,1):
                for sy in(-1,1):
                    L=np.stack([P(np.array(sx*a),np.array(sy*b),0.,t) for t in np.linspace(0,1,12)])
                    for u0,u1 in zip(L,L[1:]):beamq(E_,o+(u0-[0,0,.10])*k,o+(u1-[0,0,.10])*k,.045*k,.21*k)
                    R_.tube(o+(L+[0,0,.05])*k,.058*k,9)
    else:                                                   # four slopes to a point: a stone bud on a lotus seat
        R_.lathe(np.array([(0,h-.10),(.30,h-.09),(.31,h-.02),(.24,h+.05),(.17,h+.09),(.20,h+.13),(.215,h+.18),(.15,h+.225),(.115,h+.25),(.165,h+.31),(.185,h+.38),(.160,h+.46),(.095,h+.54),(.035,h+.61),(0,h+.63)])*k,o,30)
    R_.done(tile_,True);E_.done(trim,True)
    if Rg.V:bv(Rg.done(tile_),.012*k,2)

def budcap(B,p,s_=1.):B.lathe(np.array([(0,-.012),(.072,-.012),(.076,.0),(.060,.016),(.052,.028),(.070,.050),(.080,.078),(.076,.108),(.056,.138),(.028,.158),(0,.164)])*s_,p,32)
XB0,XB1,YB=-15.,24.,15.;deck=lambda x:1.15+1.75*np.sin(np.pi*np.clip((x-XB0)/(XB1-XB0),0,1))**1.25;by=lambda x:YB+1.6*np.sin((x-XB0)*.095)
D,Pp,Rl=Bag(),Bag(),Bag();Cp_=Bag()
for x in np.arange(XB0,XB1,.24):sl=0;D.box((x,by(x),deck(x)+R.normal(0,.006)),(.215,2.3+R.uniform(-.05,.05),.075))
xs=np.linspace(XB0,XB1,90)
for e in(-.95,.95):Pp.tube(np.stack([xs,by(xs)+e,deck(xs)-.17],1),.13,8)
for x in np.arange(XB0+1.2,XB1,3.05):
    for e in(-1.02,1.02):Pp.tube([(x+.03,by(x)+e*1.16,-1.4),(x+.02,by(x)+e*1.10,.2),(x,by(x)+e,deck(x)-.30)],np.array([.172,.158,.134]),22)
for e in(-1.08,1.08):
    X=np.arange(XB0,XB1+.1,1.525)
    for i,x in enumerate(X):
        Rl.box((x,by(x)+e,deck(x)+.50),(.138,.138,1.06));Cp_.lathe([(0,-.012),(.072,-.012),(.076,.0),(.060,.016),(.052,.028),(.070,.050),(.080,.078),(.076,.108),(.056,.138),(.028,.158),(0,.164)],(x,by(x)+e,deck(x)+1.035),30)
    for h_,r_ in((.925,.053),(.625,.036),(.085,.048)):Rl.tube(np.stack([xs,by(xs)+e,deck(xs)+h_],1),r_,12)
    for x in np.arange(XB0,XB1-.4,1.525):     # each bay: a square within crossing bars
        c=x+.7625;f_=lambda q,h_:(q,by(q)+e,deck(q)+h_)
        for q in(-.36,.36):Rl.tube([f_(c+q,.10),f_(c+q,.61)],.022,8)
        for h_ in(.27,.44):Rl.tube([f_(x,h_),f_(c-.36,h_)],.0185,8);Rl.tube([f_(c+.36,h_),f_(x+1.525,h_)],.0185,8)
        Rl.tube([f_(c-.36,.355),f_(c+.36,.355)],.0185,8)
        for q in(-.38,.38):Cp_.lathe([(0,.63),(.052,.63),(.060,.665),(.036,.700),(.034,.745),(.058,.800),(.074,.845),(.060,.885),(0,.89)],(c+q,by(c+q)+e,deck(c+q)),22)
D.done(plank);Pp.done(post,True);Rl.done(lacquer);Cp_.done(lacquer,True)
def bev2(o,w=.012):m=o.modifiers.new('b','BEVEL');m.width=w;m.segments=2;m.limit_method='ANGLE';m.angle_limit=.9;return o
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
def shape_(cx,cy,rx,ry,seed,a):return 1+.16*fb(np.cos(a)*1.7+np.sin(a)*2.3+4,seed,4)+.095*fb(np.cos(a)*4.6-np.sin(a)*5.3+9,seed+7,4)
def isle(cx,cy,rx,ry,h,seed,nt=6,ht=(2.6,5.2),fringe=True):
    r=np.random.default_rng(seed);a=np.linspace(0,math.tau,120,endpoint=False);q=np.linspace(0,1,22);Q,Aa=np.meshgrid(q,a);rr=shape_(0,0,1,1,seed,a)[:,None];X=cx+rx*Q*np.cos(Aa)*rr;Y=cy+ry*Q*np.sin(Aa)*rr;Z=h*(1-Q**1.7)*(1+.5*fb(X*.12+seed,seed+2,4))-.25*Q**8;B=Bag();B.grid(np.stack([X,Y,Z],-1),True);B.done(isoil,True);T_=Bag()
    for i in range(nt):
        x=cx+rx*np.clip(r.normal(0,.42),-.8,.8);y=cy+ry*r.uniform(-.4,.5);H_=r.uniform(*ht);z=h*.55;ln=r.normal(0,.5);T_.tube([(x,y,z-.4),(x+ln*.3,y,z+H_*.35),(x+ln,y,z+H_*.72)],[.13,.10,.05],6)
        for j in range(3):crown((x+ln*(.6+.3*j)+r.normal(0,.5),y,z+H_*(.52+.20*j)),H_*r.uniform(.20,.32)*(1.15-.2*j),420,seed*31+i*5+j,ileaf,.62)
    if nt:T_.done(itrunk,True)
    if fringe:
        n=int(rx*38);aa=r.uniform(0,math.tau,n);kp=fb(aa*5,seed+4,4)>-.05;aa=aa[kp];rj=np.interp(aa,a,rr[:,0]);blades2(np.stack([cx+rx*1.0*np.cos(aa)*rj+r.normal(0,.3,len(aa)),cy+ry*1.0*np.sin(aa)*rj+r.normal(0,.3,len(aa)),0*aa-.05],1),.5,1.5,ireed,.45,.030,seed)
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
    A.done(ashlar);z=2.72;storey(p(0,0,z),k,4.6,2.1,2.15,7);roof_(p(0,0,z+2.18),k,5.75,3.15,3.7,.95,.62);storey(p(0,0,z+2.85),k,3.55,1.60,1.75,5);roof_(p(0,0,z+4.63),k,4.60,2.55,2.75,.85,.56);storey(p(0,0,z+5.25),k,2.45,1.15,1.50,3);roof_(p(0,0,z+6.78),k,3.45,2.05,1.55,1.75,.60)
    for sx,x,s_ in((-1,11.6,.86),(1,12.6,.80),(1,20.5,.62)):storey(p(sx*x,.8,2.1),k*s_,3.0,1.5,1.7,5,rail_=False);roof_(p(sx*x,.8,2.1+1.72*s_),k*s_,3.9,2.35,2.5,1.35,.45)
    for i,(x,y,s_) in enumerate(((-7.8,1.8,2.1),(-16.5,1.5,2.6),(-21,1.8,2.2),(7.4,2.2,2.2),(16.4,1.9,2.5),(24.6,1.2,2.4),(29,1.4,2.0))):crown(p(x,y,2.3+s_*.75),s_*k,2600,60+i)
shore((-33,94,0),1.12)
isle(3.5,92,10,4.2,2.3,501,5,(3.,5.5),False);isle(-70,92,11,4.5,2.4,502,6,(3.,5.5),False);isle(-33,88.5,34,1.6,.9,503,0,fringe=False)

# c13 has thousands of identical bloom objects. Batch the small flower
# cups, preserving the unmodified shoot recursion and seed 12.
petals=[]
def bloom(p,n,k):petals.append((p,n,k))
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
T=Bag();q_=np.linspace(0,1,16)[:,None];c_=lambda a,b,c:(1-q_)**2*np.array(a)+2*q_*(1-q_)*np.array(b)+q_**2*np.array(c);T.tube(c_((-8.6,-6.7,6.96),(-6.3,-6.9,6.68),(-4.02,-7.,5.14)),np.linspace(.125,.051,16),10);T.tube(c_((-6.7,-6.8,6.51),(-5.3,-6.5,4.95),(-3.72,-6.4,4.34)),np.linspace(.070,.033,16),9);r=np.random.default_rng(12);branch((-4.1,-7.0,5.15),(1,.10,-.20),4.6,.052,0,T,r,.13);branch((-3.8,-6.4,4.35),(1,.15,-.30),2.5,.034,0,T,r,.15);branch((-8.61,-6.7,6.96),(.8,.25,.47),2.31,.043,0,T,r,.16)
branch((-8.72,-6.84,7.91),(-.06,-.3,.95),1.25,.018,0,T,r,.22)
branch((-11.8,-6.4,7.67),(-.55,-.07,.69),1.57,.028,0,T,r,.19)
T.done(bark,True)
PX,PY,PZ=1.08,float(by(1.08))-.45,float(deck(1.08));HB=1.62
for poly in renying():
    o=mesh([(PX+x*HB,PY+k*.0004,PZ+z*HB) for k,(x,z) in enumerate(poly)],[tuple(range(len(poly)))],BARE,name='bare');o.visible_glossy=o.visible_shadow=o.visible_diffuse=False
