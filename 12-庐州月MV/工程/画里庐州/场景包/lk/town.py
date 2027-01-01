"""The home town: white walls, black tiles, stepped gables, wooden upper storeys over the canal. Needs lib.py, ye.py."""
def townmats(day=True):
    global TILE,WALL,WOOD,LIT,DARKW,STONE,PEARM,WIL,BARK
    m=M('tile');r1=m.n('NewGeometry').outputs['Random Per Island'];t=m.noise(1.1,d=6,kind='World');t2=m.noise(9,d=4,kind='World');c=m.ramp(m.add(m.mul(r1,.45),m.add(m.mul(t,.35),m.mul(t2,.2))),(.25,(.030,.036,.040)),(.55,(.062,.070,.074)),(.80,(.125,.132,.130)));c=m.mix(m.mul(m.step(t,.56,.70),.5),c,(.075,.090,.055));TILE=m.out(hazed(m,m.bsdf(c,.72,spec=.25)))
    m=M('wallw');z=m.xyz()[2];t=m.noise(.8,(1,1,.35),7,'World');t2=m.noise(6,(1,1,.12),6,'World');c=m.ramp(m.add(m.mul(t,.5),m.mul(t2,.5)),(.30,(.46,.455,.43)),(.52,(.70,.69,.655)),(.72,(.80,.79,.75)));c=m.mix(m.mul(m.sub(1.,m.step(m.add(z,m.mul(m.sub(t2,.5),1.3)),.05,1.0)),.72),c,(.20,.215,.185));WALL=m.out(hazed(m,m.bsdf(c,.92,m.bump(m.add(t,t2),.25,.01),.1)))
    m=M('woodw');t=m.noise(3.,(1,1,.15),7,'World');c=m.ramp(t,(.3,(.050,.030,.021)),(.7,(.165,.098,.064)));WOOD=m.out(hazed(m,m.bsdf(c,.65,spec=.2)))
    m=M('litw');rn=m.n('ObjectInfo').outputs['Random'];LIT=m.out(hazed(m,m.n('Emission',{0:(1.,.60,.26),1:m.mul(m.val('E',0. if day else 1.5),m.step(rn,.35,.5))}).outputs[0]));DARKW=plain('darkw',(.05,.055,.055),(.13,.13,.12),4,.8,.2,fog=(FOG,FK,FLOW,FH)) if day else plain('darkw',(.012,.014,.016),(.03,.032,.035),4,.6,.2,fog=(FOG,FK,FLOW,FH))
    m=M('stonew');t=m.noise(2.2,d=8,kind='World');t2=m.noise(14,d=5,kind='World');c=m.ramp(m.add(m.mul(t,.55),m.mul(t2,.45)),(.32,(.13,.135,.125)),(.66,(.36,.36,.335)));STONE=m.out(hazed(m,m.bsdf(c,.85,m.bump(t2,.5,.01),.2)))
    PEARM=leafy('pearm',(.72,.70,.68),(.95,.93,.90),3.,.5);WIL=leafy('wil',(.16,.22,.045),(.40,.47,.13),1.2,.5);BARK=plain('barkw',(.030,.026,.022),(.095,.082,.070),6,.9,.8,.01,fog=(FOG,FK,FLOW,FH))
def roofpair(T,w,d,z,h,ov=.45,rib=.21,up=.10):
    """two tiled slopes, a slight sag, each rib a row of overlapping tiles; ridge along x"""
    n=int(2*(w+.0)/rib);xs=np.linspace(-w,w,n);u=np.linspace(0,1,8);D=d+ov
    for sg in(-1,1):
        y=sg*(1-u)*D;zz=z+h*(u**1.12)-ov*h/D*.25;S_=np.stack([np.stack([0*u+x,y,zz],1) for x in(-w,w)]);U=np.linspace(-w,w,14);P=np.stack([np.stack([0*u+x,y,zz+up*(abs(x)/w)**6*(1-u)*.0],1) for x in U]);T.grid(P);T.grid(P-[0,0,.07])
        for i,x in enumerate(xs):
            for j in range(7):a,b=np.array([x,y[j],zz[j]+.035]),np.array([x,y[j+1],zz[j+1]+.022]);T.tube([a,b],np.array([.062,.054]),6)
    T.box((0,0,z+h+.05),(2*w+.1,.17,.17));T.box((0,0,z+h+.17),(2*w+.16,.24,.05))
    for sg in(-1,1):T.tube([(sg*(w-.35),0,z+h+.20),(sg*(w-.02),0,z+h+.27),(sg*(w+.20),0,z+h+.44)],np.array([.085,.07,.025]),8)
def gable(W_,T,x,d,z0,z,h,th=.26):
    """马头墙: the wall steps up over the roof, every step with its own little cap"""
    st=[(d+.42,z+.20),(d*.68,z+h*.46+.25),(d*.34,z+h*.86+.35)];yp=d+.42
    W_.box((x,0,(z0+st[0][1])/2),(th,2*st[0][0],st[0][1]-z0))
    for (y1,t1),(y0,t0) in zip(st[1:],st):W_.box((x,0,(t0+t1)/2),(th,2*y1,t1-t0))
    for i,(y1,t1) in enumerate(st):
        ins=st[i+1][0] if i<2 else 0.
        for sg in(-1,1):
            a,b=ins,y1+.16
            T.box((x,sg*(a+b)/2,t1+.05),(th+.26,b-a,.07));T.box((x,sg*(a+b)/2,t1+.13),(th+.08,b-a,.10));T.tube([(x,sg*(b-.22),t1+.20),(x,sg*b,t1+.25),(x,sg*(b+.16),t1+.40)],np.array([.075,.06,.02]),7)
            for y in np.arange(a+.1,b,.20):
                for s2 in(-1,1):T.tube([(x+s2*.02,sg*y,t1+.16),(x+s2*(th/2+.15),sg*y,t1+.08)],.045,5)
def lattice(B,P,x0,x1,z0,z1,y,nx=6,nz=5,t=.022):
    for q in np.linspace(x0,x1,nx+1):B.box((q,y,(z0+z1)/2),(t,.03,z1-z0))
    for q in np.linspace(z0,z1,nz+1):B.box(((x0+x1)/2,y,q),(x1-x0,.03,t))
    for q in(x0,x1):B.box((q,y,(z0+z1)/2),(.06,.05,z1-z0+.06))
    for q in(z0,z1):B.box(((x0+x1)/2,y,q),(x1-x0+.06,.05,.06))
    P.add([(x0,y+.03,z0),(x1,y+.03,z0),(x1,y+.03,z1),(x0,y+.03,z1)],[(0,1,2,3)])
def smallwin(O,Q,T,S_,c,nrm,w,h,r):
    """a small high window in a plain wall: carved stone frame, dark lattice, a brow of tiles over it. nrm = 'x+','x-','y+'"""
    x,y,z=c;ax=nrm[0]=='x';sg=1 if nrm[1]=='+' else -1
    def bx(B,du,dn,dz,su,sn,sz):B.box((x+sg*dn,y+du,z+dz) if ax else (x+du,y+sg*dn,z+dz),(sn,su,sz) if ax else (su,sn,sz))
    bx(Q,0,.012,0,w,.02,h)
    for u in np.linspace(-w/2,w/2,5)[1:-1]:bx(O,u,.035,0,.022,.03,h)
    for v in np.linspace(-h/2,h/2,5)[1:-1]:bx(O,0,.035,v,w,.03,.022)
    for u in(-w/2-.045,w/2+.045):bx(S_,u,.03,0,.09,.09,h+.18)
    for v in(-h/2-.045,h/2+.045):bx(S_,0,.03,v,w+.18,.09,.09)
    bx(S_,0,.06,-h/2-.13,w+.34,.16,.06);bx(T,0,.16,h/2+.20,w+.50,.34,.05);bx(T,0,.05,h/2+.33,w+.40,.13,.10)
    for u in np.arange(-w/2-.20,w/2+.21,.135):
        a,b=(.05,h/2+.32),(.35,h/2+.215);T.tube([(x+sg*n_,y+u,z+k_) if ax else (x+u,y+sg*n_,z+k_) for n_,k_ in(a,b)],.042,6)
def housedata(w,d,floors,gab,seed,front=True):
    r=np.random.default_rng(seed);W_,T,O,P,Q=Bag(),Bag(),Bag(),Bag(),Bag();h=2.55*floors+(.25 if floors>1 else 0.);rh=d*.62
    W_.box((0,d-.06,h/2),(2*w,.14,h))
    for sg in(-1,1):W_.box((sg*(w-.06),0,h/2),(.14,2*d,h))
    if front:
        nb=max(3,int(round(2*w/1.35)));bx=np.linspace(-w+.12,w-.12,nb+1)
        for f in range(floors):
            z0=f*2.75;O.box((0,-d+.02,z0+2.42),(2*w,.16,.26))
            for x in bx:O.tube([(x,-d,z0),(x,-d,z0+2.55)],.075,10)
            for i in range(nb):
                a,b=bx[i]+.12,bx[i+1]-.12
                if f==0 and i==nb//2:Q.box(((a+b)/2,-d+.05,z0+1.05),(b-a,.05,2.1));O.box(((a+b)/2,-d+.01,z0+1.05),(.035,.05,2.1));continue
                lattice(O,P,a,b,z0+.95,z0+2.2,-d);O.box(((a+b)/2,-d+.01,z0+.46),(b-a,.05,.86));O.box(((a+b)/2,-d-.02,z0+.46),((b-a)*.74,.04,.5))
        if floors>1:
            O.box((0,-d-.30,2.72),(2*w+.1,.75,.09))
            for x in np.linspace(-w+.1,w-.1,nb*4+1):O.box((x,-d-.62,3.12),(.045,.045,.74))
            O.box((0,-d-.62,3.50),(2*w,.08,.07));O.box((0,-d-.62,2.92),(2*w,.05,.05))
    else:W_.box((0,-d+.06,h/2),(2*w,.14,h));lattice(O,P,-.5,.5,h-1.6,h-.7,-d-.02,5,4)
    S_=Bag()                                                 # windows on the plain sides too, never quite the same
    for f in range(floors):
        zc=f*2.75+1.72;nn=max(2,int(round(2*w/2.4)))
        for u in np.linspace(-w,w,nn+2)[1:-1]:
            if r.random()<.86:smallwin(O,Q,T,S_,(u+r.normal(0,.08),d+.01,zc+r.normal(0,.03)),'y+',r.uniform(.62,.80),r.uniform(.78,1.0),r)
        for sg in(-1,1):
            for u in((-d*.42,d*.42) if f==0 or r.random()<.6 else (0.,)):
                if r.random()<.82:smallwin(O,Q,T,S_,(sg*(w+(.23 if gab else .01)),u,zc+.05),'x+' if sg>0 else 'x-',r.uniform(.50,.66),r.uniform(.66,.85),r)
    if gab:
        for sg in(-1,1):gable(W_,T,sg*(w+.10),d,0.,h,rh)
    else:
        for sg in(-1,1):W_.add([(sg*(w-.06)+dx,y,zz) for dx in(-.07,.07) for y,zz in((-d,h-.02),(d,h-.02),(0,h+rh-.06))],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)])
    roofpair(T,w+(.0 if gab else .32),d,h,rh);o=[]
    for b,mt,sm in((W_,WALL,False),(T,TILE,False),(O,WOOD,False),(S_,STONE,False),(P,LIT,False),(Q,DARKW,False)):
        if b.n:q=b.done(mt,sm);q.hide_render=True;o.append(q.data)
    return o
def place(ds,loc,rot,k=1.):
    for d in ds:put(d,loc,rot,k)
def bridge_(x,y,rot,span=6.4,rise=2.3,wd=2.6,z0=.9):
    A=Bag();C=Bag();L_=span*.95;X=np.linspace(-L_,L_,120);hz=lambda q:z0+rise*np.cos(np.pi/2*np.clip(np.abs(q)/L_,0,1))**1.2;ri=span*.42;zb=np.where(np.abs(X)<ri,np.sqrt(np.maximum(ri**2-X**2,0))*(rise+z0-.55)/ri,-.6);U=np.linspace(0,1,7)
    for s in(-1,1):A.grid(np.stack([np.stack([X,0*X+s*wd/2,zb+(hz(X)-zb)*u],1) for u in U],1))
    a=np.linspace(0,math.pi,40);A.grid(np.stack([np.stack([ri*np.cos(a),0*a+v,ri*np.sin(a)*(rise+z0-.55)/ri],1) for v in np.linspace(-wd/2,wd/2,6)],1));k=(rise+z0-.55)/ri
    for i in range(23):
        q=(i+.5)*math.pi/23
        for s in(-1,1):C.box((math.cos(q)*(ri+.17),s*(wd/2+.03),math.sin(q)*(ri+.17)*k),(.34,.10,ri*math.pi/23*.93),0.,q-0.)
    for q in np.arange(-L_,L_+.01,.30):C.box((q,0,float(hz(q))-.07),(.32,wd+.14,.18))
    ps=np.arange(-L_+.3,L_,1.15)
    for s in(-1,1):
        for q in ps:C.box((q,s*(wd/2-.06),float(hz(q))+.42),(.15,.15,.95));C.lathe([(0,0),(.08,.01),(.09,.06),(.05,.10),(.075,.16),(.05,.23),(0,.26)],(q,s*(wd/2-.06),float(hz(q))+.88),12)
        for a_,b_ in zip(ps,ps[1:]):
            for h_ in(.68,.36):C.tube([(a_,s*(wd/2-.06),float(hz(a_))+h_),(b_,s*(wd/2-.06),float(hz(b_))+h_)],.045,7)
            C.box(((a_+b_)/2,s*(wd/2-.06),float(hz((a_+b_)/2))+.20),(.95,.07,.24),0.,math.atan2(float(hz(b_)-hz(a_)),b_-a_))
    for b in(A,C):o=b.done(STONE,False);o.location=(x,y,0);o.rotation_euler=(0,0,rot)
def peardata(H,seed,n=9000):
    r=np.random.default_rng(seed);T=Bag();E=[]
    def br(p,d,l,r0,lv):
        m_=9;P=[np.array(p,float)];d=np.array(d,float)
        for i in range(m_):d=d+r.normal(0,.16,3)+(0,0,.05);d/=np.linalg.norm(d);P.append(P[-1]+d*l/m_)
        P=np.array(P);T.tube(P,np.linspace(r0,r0*.45,m_+1),7)
        if lv<3:
            for i in range(3,m_+1):
                if r.random()<(.75 if lv else .85):a=r.uniform(0,6.28);br(P[i],d*.5+np.array([math.cos(a),math.sin(a),r.uniform(.0,.7)]),l*r.uniform(.38,.62),r0*.5*(1-i/m_*.35),lv+1)
        if lv>=2:E.extend(P[2:])
    br((0,0,0),(r.normal(0,.1),r.normal(0,.1),1),H*.40,.052*H/2.4,0);E=np.array(E);i=r.integers(0,len(E),n//14);C=np.repeat(E[i],14,0)+r.normal(0,.055*H/5,(len(i)*14,3))*[1,1,.8];m_=len(C);a=r.normal(0,1,(m_,3));a/=np.linalg.norm(a,axis=1)[:,None];u=np.cross(a,[.3,.8,.5]);u/=np.linalg.norm(u,axis=1)[:,None];v=np.cross(a,u);s_=r.uniform(.026,.044,(m_,1))*H/5;ang=np.arange(5)*math.tau/5;V=np.stack([C+u*s_*math.cos(q)+v*s_*math.sin(q)+a*s_*.25 for q in ang],1).reshape(-1,3);F=[tuple(range(5*j,5*j+5)) for j in range(m_)];o=T.done(BARK,True);o2=mesh(V,F,PEARM);o.hide_render=o2.hide_render=True;return [o.data,o2.data]
def willowdata(H,seed,nf=420):
    """weeping willow: a leaning, furrowed trunk that divides low, boughs that rise and arch over and are never seen bare, and everywhere long fine tresses reaching nearly to the ground"""
    r=np.random.default_rng(seed);T=Bag();u=np.linspace(0,1,14);sg=r.choice([-1,1]);tr=np.stack([sg*.13*H*u**1.6+.025*H*np.sin(u*5+seed),.035*H*np.sin(u*4+1),H*.50*u],1);T.tube(tr,np.linspace(.040,.022,14)*H*(1+.10*np.sin(u*17)),14);tips=[]
    def bough(p,a,l,rise,r0,lv):
        m_=16;v=np.linspace(0,1,m_);w=r.uniform(-.5,.5);P=np.stack([p[0]+l*np.cos(a+w*v)*v,p[1]+l*np.sin(a+w*v)*v,p[2]+rise*np.sin(v*2.15)*1.05+0*v],1)+np.cumsum(r.normal(0,.0035*H,(m_,3)),0);T.tube(P,np.linspace(r0,r0*.18,m_),7);tips.append(P)
        if lv<2:
            for _ in range(5 if lv==0 else 3):i=r.integers(5,m_-2);bough(P[i],a+r.normal(0,.85),l*r.uniform(.38,.62),rise*r.uniform(.30,.60),r0*.42,lv+1)
    for i in range(9):bough(tr[r.integers(7,14)],i*2.4+r.uniform(-.3,.3),H*r.uniform(.24,.40),H*r.uniform(.30,.46),.0095*H,0)
    V=[];F=[];TH=Bag()
    for j in range(nf):
        P=tips[r.integers(len(tips))];q=P[r.integers(3,16)]+r.normal(0,.012*H,3)*[1,1,.5];ln=max(.35,min(r.uniform(.42,.98)*(q[2]-.10),.80*H));bx,by=r.normal(0,.05*ln),r.normal(0,.05*ln);out_=np.array([q[0]-tr[-1,0],q[1]-tr[-1,1]]);out_/=np.linalg.norm(out_)+1e-6;ph=r.uniform(0,6.3);cv=lambda f:q+np.array([out_[0]*.055*ln*np.sin(min(f*5,1.57))+bx*f**1.6+.012*ln*math.sin(f*6+ph),out_[1]*.055*ln*np.sin(min(f*5,1.57))+by*f**1.6,.03*ln*math.sin(min(f*6,3.14))-ln*f]);c=int(ln*21)
        TH.tube(np.array([cv(f) for f in np.linspace(0,1,7)]),np.linspace(.0045,.0016,7),3)
        for g in range(c):f=(g+r.random())/c;b=cv(f);w=r.uniform(0,6.28);k=len(V);le=r.uniform(.075,.135)*(1-.35*f);d=np.array([math.cos(w)*.40,math.sin(w)*.40,-.9])*le;sd=np.array([-math.sin(w),math.cos(w),0])*le*.095;V+=[b,b+d*.42+sd,b+d,b+d*.42-sd];F.append((k,k+1,k+2,k+3))
    for P in tips:                                               # the boughs themselves are in leaf, so the crown is not bare from above
        for _ in range(46):
            b=P[r.integers(3,16)]+r.normal(0,.022*H,3);le=r.uniform(.09,.17);d=r.normal(0,1,3)+[0,0,-.5];d*=le/np.linalg.norm(d);sd=np.cross(d,r.normal(0,1,3));sd*=le*.11/(np.linalg.norm(sd)+1e-9);k=len(V);V+=[b,b+d*.45+sd,b+d,b+d*.45-sd];F.append((k,k+1,k+2,k+3))
    o=T.done(BARK,True);o2=mesh(V,F,WIL);o3=TH.done(WIL);o.hide_render=o2.hide_render=o3.hide_render=True;return [o.data,o2.data,o3.data]
def pagoda(loc,k=1.,n=7):
    T,W_,O=Bag(),Bag(),Bag();z=1.0;W_.lathe([(5.2,0),(5.2,1.),(0,1.)],(0,0,0),8);a8=np.arange(8)*math.tau/8
    for i in range(n):
        q=3.3-.26*i;h=3.1-.17*i;W_.lathe([(q,z),(q,z+h),(0,z+h)],(0,0,0),8);R_=q+1.35-.05*i;u=np.linspace(0,1,6)
        P=np.stack([np.stack([(R_*(1-t)+q*.82*t)*np.cos(np.linspace(0,math.tau,65)),(R_*(1-t)+q*.82*t)*np.sin(np.linspace(0,math.tau,65)),0*np.linspace(0,1,65)+z+h-.12+.95*t**1.5+.38*(1-t)**3*np.abs(np.cos(np.linspace(0,math.tau,65)*4))**8],1) for t in u],1);T.grid(P);T.grid(P-[0,0,.13])
        for s in np.linspace(0,math.tau,65)[:-1]:T.tube([((R_)*math.cos(s),R_*math.sin(s),z+h-.08+.38*abs(math.cos(s*4))**8),(q*.85*math.cos(s),q*.85*math.sin(s),z+h+.80)],.055,5)
        for s in a8+math.pi/8:O.box((q*.94*math.cos(s),q*.94*math.sin(s),z+h*.45),(.10,.95,1.7),s)
        z+=h+.62
    T.lathe(prof([(.5,z-.5),(.42,z),(.16,z+.5),(.30,z+1.),(.12,z+1.5),(.22,z+2.),(.05,z+2.6),(0,z+3.6)],5),(0,0,0),20)
    for b,mt in((W_,WALL),(T,TILE),(O,WOOD)):o=b.done(mt);o.location=loc;o.scale=(k,)*3
def town(seed=4,L=230,half=95,canal=4.6,water=None):
    """streets of houses on both sides of a canal that runs along y and bends"""
    r=np.random.default_rng(seed);DS=[housedata(w,d,f,g,i) for i,(w,d,f,g) in enumerate(((3.6,2.7,2,True),(4.6,3.0,2,False),(3.0,2.6,2,True),(5.2,3.2,1,True),(3.8,2.8,1,False),(4.2,3.0,2,True)))];PD=[peardata(5.4,60+i) for i in range(3)];WD=[willowdata(7.5,70+i) for i in range(2)];cx=lambda y:9*math.sin(y*.026)+3.5*math.sin(y*.061+1);G=Bag()
    ys=np.linspace(-40,L,120);YB=(6.,58.,112.,170.);LANE=2.6          # nothing is built where a bridge comes down: a paved landing, and a lane leading off between the houses
    lane=lambda y,h:any(abs(y-b)<LANE+h for b in YB)
    for sg in(-1,1):
        P=np.array([[(cx(y)+sg*canal,y,-.7),(cx(y)+sg*canal,y,.88),(cx(y)+sg*(canal+.02),y,.9),(cx(y)+sg*(canal+130),y,.9)] for y in ys]);G.grid(P)
        for y in np.arange(-38,L-2,1.5):a=math.atan2(cx(y+.5)-cx(y-.5),1.);G.box((cx(y)+sg*(canal+.28),y,.93),(.62,1.46,.14),-a)
        y=-34.
        while y<L-8:
            i=int(r.choice([0,1,2,5]));w=[3.6,4.6,3.0,5.2,3.8,4.2][i];d=[2.7,3.0,2.6,3.2,2.8,3.0][i];y+=w+.35;a=math.atan2(cx(y+1)-cx(y-1),2.)
            if lane(y,w):y=max(b for b in YB if abs(y-b)<LANE+w)+LANE+.1;continue
            if r.random()<.13:t_=PD[r.integers(3)] if r.random()<.6 else WD[r.integers(2)];place(t_,(cx(y)+sg*(canal+2.2),y,.9),r.uniform(0,6),r.uniform(.85,1.2));y+=1.2;continue
            place(DS[i],(cx(y)+sg*(canal+1.75+d),y,.95),-sg*(math.pi/2)-a,r.uniform(.94,1.05));y+=w+.35
        for row in range(1,10):
            y=-34+r.uniform(0,5)
            while y<L-8:
                x=cx(y)+sg*(canal+6+row*8.6+r.normal(0,.8));i=int(r.integers(6));y+=4.7
                if abs(x)>half+30:break
                if row<4 and lane(y,3.2):y+=1.5;continue
                if r.random()<.14:t_=PD[r.integers(3)] if r.random()<.75 else WD[r.integers(2)];place(t_,(x,y,.9),r.uniform(0,6),r.uniform(.8,1.25))
                else:place(DS[i],(x,y,.95),(0 if r.random()<.62 else math.pi/2)+(math.pi if r.random()<.5 else 0)+r.normal(0,.03),r.uniform(.88,1.06))
                y+=r.uniform(3.6,5.0)
    G.done(STONE)
    for y in YB:a=math.atan2(cx(y+1)-cx(y-1),2.);bridge_(cx(y),y,-a,span=canal*1.75,rise=2.5)
    return cx,DS,PD,WD
