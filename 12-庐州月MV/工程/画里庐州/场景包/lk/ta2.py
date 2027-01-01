"""A pagoda of the Song in the country round the Huai: brick core, timber galleries. Eight sides, seven storeys, each lower and narrower than the one below; walls lean in; brackets under every eave,
eaves thin with lifted corners and hips, a gallery with a rail on each storey, doors and blind lattice windows on alternate faces; a pointed roof and an iron spire. pagoda(loc,k) replaces the one of town.py."""
def pagoda(loc,k=1.,n=7,turn=.12):
    Wm=M('ta_wall');x,y,z=Wm.xyz('World');t=Wm.noise(.55,(1,1,.35),7,'World');st=Wm.noise(1.9,(1,1,.10),6,'World');c=Wm.ramp(Wm.add(Wm.mul(t,.55),Wm.mul(st,.45)),(.30,(.34,.30,.25)),(.50,(.52,.47,.40)),(.70,(.64,.59,.51)));wall=Wm.out(hazed(Wm,Wm.bsdf(c,.92,spec=.05)))
    wood_=plain('ta_wood',(.085,.045,.032),(.19,.105,.072),1.2,.75,.2,.01);tm=M('ta_wood2');q=tm.noise(1.4,d=5,kind='World');wood_=tm.out(hazed(tm,tm.bsdf(tm.ramp(q,(.35,(.075,.040,.029)),(.65,(.175,.098,.068))),.75,spec=.1)))
    rm=M('ta_tile');u,v,_=rm.n('SeparateXYZ',{0:rm.co('UV')}).outputs;q=rm.noise(.9,d=6,kind='World');ribs=rm.mt('ABSOLUTE',rm.mt('SINE',rm.mul(u,math.pi*1.)));rc=rm.ramp(rm.add(rm.mul(q,.8),rm.mul(ribs,.22)),(.30,(.034,.040,.044)),(.60,(.085,.094,.098)),(.80,(.150,.158,.152)));roof_=rm.out(hazed(rm,rm.bsdf(rc,.7,rm.bump(ribs,.7,.05),.15)))
    dk=M('ta_dark');dark_=dk.out(hazed(dk,dk.bsdf((.030,.022,.018),.9,spec=.02)));irm=M('ta_iron');iron=irm.out(hazed(irm,irm.bsdf((.045,.042,.040),.5,spec=.3)))
    W,T,D,I=Bag(),Bag(),Bag(),Bag();RF=[];an=np.arange(9)*math.tau/8+turn+math.pi/8
    ring=lambda r,z:np.stack([r*np.cos(an),r*np.sin(an),0*an+z],1)
    def band(b,rs):b.grid(np.stack([ring(r,z) for r,z in rs],1))
    def face(i,a_,b_,r,z):                                                    # a point on face i: a_ -1..1 along it, b_ outwards
        p,q=ring(r,z)[i],ring(r,z)[i+1];m_=(p+q)/2;nrm=m_*[1,1,0];nrm=nrm/np.linalg.norm(nrm);return m_+(q-p)/2*a_+nrm*b_
    def slab(b,i,a0,a1,z0,z1,r,o0,o1):b.add([face(i,a,o,r,z) for a in(a0,a1) for o in(o0,o1) for z in(z0,z1)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)])
    band(W,[(5.6,-1.),(5.6,.55),(5.35,.62),(5.35,1.05),(0,1.05)]);z=1.05
    def eave(z,r,out,rise,lift,tn):
        """eight curved roof planes: hollow in the slope, the edge drawn up towards the corners"""
        s=np.linspace(0,1,7);a=np.linspace(-1,1,13);V=[];F=[];UV=[];nv=0
        for i in range(8):
            P=np.zeros((7,13,3))
            for j,q in enumerate(s):
                rr=r+out*(1-q);zz=z+rise*(q**1.55)
                for l,x_ in enumerate(a):c_=(abs(x_)**3.2)*(1-q)**1.4;p=face(i,x_,0,rr,zz+lift*c_);d_=p*[1,1,0];P[j,l]=p+d_/np.linalg.norm(d_)*lift*.55*c_
            V.append(P.reshape(-1,3));UV+=[(l/12*tn,j/6) for j in range(7) for l in range(13)];F+=[(nv+j*13+l,nv+j*13+l+1,nv+(j+1)*13+l+1,nv+(j+1)*13+l) for j in range(6) for l in range(12)];nv+=91
            T.tube(P[:,0]+[0,0,.05],np.linspace(.10,.07,7),6);T.grid(np.stack([P[0]-[0,0,.02],P[0]-[0,0,.20]],0));W2=P[0]*np.array([.93,.93,1])-[0,0,.24];T.grid(np.stack([P[0]-[0,0,.20],W2],0))
        RF.append(mesh(np.concatenate(V),F,roof_,True,np.array(UV)))
    for s_ in range(n):
        f=s_/(n-1);r=4.55*(1-.40*f**1.05);h=3.45*(1-.36*f);r1=r*.965
        band(W,[(r,z),(r1,z+h)])
        for i in range(8):
            p,q=ring(r,z)[i],ring(r1,z+h)[i];T.tube([p,q],.15*(1-.3*f),7)                                             # round columns at the corners
            slab(T,i,-1,1,z+h-.30,z+h-.08,r1,-.02,.10);slab(T,i,-1,1,z+h*.60,z+h*.60+.10,r*.98,-.02,.05)
            if (i+s_)%2==0:slab(D,i,-.24,.24,z+.10,z+h*.56,r*.985,-.10,.03);slab(T,i,-.29,-.24,z+.05,z+h*.58,r*.985,-.05,.08);slab(T,i,.24,.29,z+.05,z+h*.58,r*.985,-.05,.08)
            else:
                slab(D,i,-.30,.30,z+h*.22,z+h*.54,r*.985,-.10,.015)
                for g in np.linspace(-.27,.27,7):slab(T,i,g-.012,g+.012,z+h*.22,z+h*.54,r*.985,.0,.05)
            for g in(-1.,-.5,0.,.5):                                             # bracket sets, two steps out
                for st_ in(0,1,2):w_=.055+.045*st_;slab(T,i,g-w_,g+w_,z+h-.08+.15*st_,z+h+.05+.15*st_,r1,-.05,.16+.24*st_)
        z+=h;out=1.55*(1-.25*f);last=s_==n-1
        if not last:
            eave(z+.36,r1*.97,out,.92*(1-.2*f),.46,9);z+=.36+.70*(1-.2*f);r2=4.55*(1-.40*((s_+1)/(n-1))**1.05)
            band(T,[(r1*.90,z-.10),(r2+.78,z-.02),(r2+.78,z+.14),(r2-.1,z+.14)]);z+=.14                                       # the gallery and its rail
            for i in range(8):
                for zz in(.30,.72):slab(T,i,-1,1,z+zz,z+zz+.06,r2+.70,-.03,.03)
                for g in np.linspace(-1,1,6)[:-1]:slab(T,i,g-.02,g+.02,z,z+.80,r2+.70,-.035,.035)
        else:
            eave(z+.36,.16,r1+out-.16,4.1,.50,9);zt=z+.36+4.1
            I.lathe(prof([(.55,-.35),(.62,.0),(.50,.35),(.30,.55),(.22,.62)],5),(0,0,zt),20)
            for q in range(7):R_=.44*(1-.09*q);I.lathe([(R_-.12,-.05),(R_,-.03),(R_,.05),(R_-.12,.06)],(0,0,zt+.95+.36*q),18)
            I.tube([(0,0,zt),(0,0,zt+4.6)],np.array([.09,.045]),8);I.lathe(prof([(0,-.26),(.20,-.10),(.17,.10),(0,.36)],6),(0,0,zt+4.35),16)
            for i in range(8):I.tube([ring(r1+out,z+.36+.50)[i]*.985,(0,0,zt+3.2)],.018,4)
    O=[W.done(wall),T.done(wood_),D.done(dark_),I.done(iron,True)]+RF
    e_=link(bpy.data.objects.new('ta',None));e_.location=loc;e_.scale=(k,)*3
    for o in O:o.parent=e_
    return e_
