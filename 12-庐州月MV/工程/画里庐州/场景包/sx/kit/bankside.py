# the west bank of the river and the way on to the pavilion: shared by the first shot and the last night, so that both are the same place
BKP=np.array([(-30.,-13.4),(-14.,-13.0),(-3.,-12.5),(2.6,-12.1),(5.2,-9.8),(7.6,-7.6),(11.,-7.5),(16.,-8.4),(22.,-10.3),(29.,-10.5),(36.,-10.1),(42.,-9.6),(50.,-8.2),(57.,-6.6),(66.,-4.2),(76.,-1.8),(92.,1.)]);rb=np.random.default_rng(71)
def bankx(y):y=np.asarray(y,float);return np.interp(y,BKP[:,0],BKP[:,1])+.16*np.sin(y*.9)*np.clip((y-8)/6,0,1)
def onbank(x,y,m=.7):return x<bankx(y)+m
def way():
    Q=Bag();Cp=Bag();ys=np.arange(-26.,80.,.52);X=bankx(ys);u=np.linspace(-.7,1.02,9);U,Yy=np.meshgrid(u,np.linspace(-26,80,420),indexing='ij');Q.grid(np.stack([bankx(Yy)+.03*np.sin(Yy*7+U*5),Yy,U],-1))
    pt=np.stack([bankx(np.linspace(-26,80,400)),np.linspace(-26,80,400)],1);d=np.r_[0,np.cumsum(np.hypot(*np.diff(pt,axis=0).T))]
    for i,s in enumerate(np.arange(.4,d[-1]-.4,.92)):                 # coursed face and a coping stone, following the bend
        x,y=np.interp(s,d,pt[:,0]),np.interp(s,d,pt[:,1]);x2,y2=np.interp(s+.3,d,pt[:,0]),np.interp(s+.3,d,pt[:,1]);yw=math.atan2(y2-y,x2-x);n_=np.array([math.sin(yw),-math.cos(yw)])
        if y>34:continue
        for j in range(5):sh=.44*(j%2);a_,b_y=np.interp(s+sh,d,pt[:,0]),np.interp(s+sh,d,pt[:,1]);Cp.box((a_-n_[0]*.10+rb.normal(0,.010),b_y-n_[1]*.10,-.02+j*.205),(.905,.34,.196),yw)
        Cp.box((x-n_[0]*.22,y-n_[1]*.22,1.03),(.905,.66,.12),yw)
    Q.done(ashlar,True);bev(Cp.done(ashlar),.016,2);G=Bag();yy=np.linspace(-26,92,240);tt=np.linspace(0,1,26);T_,Yy=np.meshgrid(tt,yy,indexing='ij');G.grid(np.stack([bankx(Yy)-.45-46*T_**1.6,Yy,1.02+.10*np.sin(Yy*.7+T_*9)*np.minimum(1,T_*9)+1.3*T_**1.5],-1)[::-1]);G.done(earth,True)
    n=5200;y=rb.uniform(-10,34,n);x=bankx(y)-.75-rb.gamma(1.5,2.2,n);k=(np.abs(y-1.35)>1.05)|(x>-12.6);x,y=x[k],y[k];n=len(x);h=rb.uniform(.07,.26,n);a=rb.uniform(0,math.tau,n);w_=.0055;V=[];P_=np.stack([x,y,np.full(n,1.04)],1);t_=np.array([0,.45,1.])[None];c_=np.stack([P_[:,:1]+np.cos(a)[:,None]*h[:,None]*.5*t_**2,P_[:,1:2]+np.sin(a)[:,None]*h[:,None]*.5*t_**2,P_[:,2:]+h[:,None]*t_],-1);s_=np.stack([-np.sin(a),np.cos(a),0*a],1)[:,None]*(w_*(1-t_*.85))[...,None];V=np.stack([c_-s_,c_+s_],2).reshape(-1,3);k=np.arange(n)[:,None]*6+np.arange(2)[None]*2;mesh(V,np.stack([k,k+1,k+3,k+2],-1).reshape(-1,4),reed)
    # a stone way across the water to the open side of the pavilion: piers, slabs, a low rail with capped posts, a lamp at each end
    A=np.array([-9.12,1.71]);B_=np.array([-12.75,1.13]);dr=B_-A;L_=np.linalg.norm(dr);dr/=L_;nr=np.array([-dr[1],dr[0]]);yw=math.atan2(dr[1],dr[0]);S1=Bag();Cq=Bag();f=lambda s,o,z:(A[0]+dr[0]*s+nr[0]*o,A[1]+dr[1]*s+nr[1]*o,z);hh=lambda s:1.04+.16*math.sin(math.pi*min(1,max(0,s/L_)))
    for s in np.arange(.14,L_,.285):S1.box(f(s,0,hh(s)),(.275,1.62,.13),yw)
    for s in(.9,2.25):
        for o in(-.52,.52):S1.box(f(s,o,.35),(.30,.30,1.35),yw)
        S1.box(f(s,0,.90),(.40,1.70,.17),yw)
    for o in(-.74,.74):
        P2=np.linspace(.12,L_-.12,4)
        for s in P2:S1.box(f(s,o,hh(s)+.36),(.15,.15,.62),yw);Cq.lathe([(0,0),(.090,.0),(.100,.02),(.062,.055),(.092,.10),(.098,.135),(.06,.19),(0,.215)],f(s,o,hh(s)+.66),26)
        for s0,s1 in zip(P2,P2[1:]):
            for z in(.24,.50):S1.tube([f(s0,o,hh(s0)+z),f((s0+s1)/2,o,hh((s0+s1)/2)+z),f(s1,o,hh(s1)+z)],.040,8)
    bev(S1.done(ashlar),.012,2);Cq.done(ashlar,True);Pw=Bag()                       # flagstones on into the garden, a low wall with a moon gate beyond
    for i in range(16):s=L_+.1+i*.58;Pw.box((A[0]+dr[0]*s,A[1]+dr[1]*s-.012*i*i*.4,1.09+.012*i),(.54,1.25+rb.uniform(-.15,.15),.10),yw+rb.normal(0,.05))
    bev(Pw.done(ashlar),.014,2)
    W_=Bag();Tl=Bag();xw=-19.2
    for y0,y1 in((-13.,-1.55),(1.35,13.5)):
        W_.box((xw,(y0+y1)/2,2.35),(.26,y1-y0,2.5));Tl.box((xw,(y0+y1)/2,3.63),(.58,y1-y0+.1,.06))
        for y in np.arange(y0,y1,.21):Tl.tube([(xw-.32,y,3.62),(xw,y,3.80),(xw+.32,y,3.62)],.055,6)
    g_=np.linspace(0,math.tau,72);yc,zc,R0=-.10,2.42,1.22;Y_=np.linspace(-1.55,1.35,60)
    for lo in(0,1):
        zc_=np.sqrt(np.maximum(R0**2-(Y_-yc)**2,0));z0=np.where(lo,zc+zc_,1.05);z1=np.where(lo,3.62,np.maximum(zc-zc_,1.10))
        for dx in(-.13,.13):W_.grid(np.stack([np.stack([0*Y_+xw+dx,Y_,z0],1),np.stack([0*Y_+xw+dx,Y_,z1],1)],1))
    Rg=Bag();Rg.grid(np.stack([np.stack([0*g_+xw+dx,yc+R0*np.cos(g_),zc+R0*np.sin(g_)],1) for dx in(-.17,.17)],0));Rg.done(ashlar,True);Tl.box((xw,-.10,3.63),(.58,3.0,.06))
    for y in np.arange(-1.55,1.35,.21):Tl.tube([(xw-.32,y,3.62),(xw,y,3.80),(xw+.32,y,3.62)],.055,6)
    Tl.tube([(xw,-13,3.86),(xw,13.5,3.86)],.085,8);W_.done(wall_);Tl.done(tile_)
way();lantern((-12.95,2.05,2.35),.86,True,12.);lantern((-12.95,.18,2.35),.86,True,0.)
Lp_=Bag()
for y in(2.05,.18):Lp_.tube([(-13.35,y,1.0),(-13.35,y,2.95)],.040,9);Lp_.tube([(-13.35,y,2.86),(-13.10,y,2.95),(-12.95,y,2.80)],.018,7)
Lp_.done(trim,True)
