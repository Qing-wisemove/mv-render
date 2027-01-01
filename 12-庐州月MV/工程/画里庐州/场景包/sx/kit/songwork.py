"""Building in the Song manner, one set of parts for the whole film: roofs whose tiles meet a closed ridge, rafters under the eaves, bracket arms that
carry them, overturned-basin column bases, timber and stone railings with sill, panel and handrail, seats that stand on their own feet."""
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
def colbase(S1,S2,p,s_=1.,r_=None):
    """square plinth sunk to the paving, an overturned basin on it"""
    p=np.array(p,float);S1.box(p+[0,0,.030*s_],(.50*s_,.50*s_,.09*s_));S2.lathe(np.array([(0,.06),(.225,.06),(.228,.078),(.215,.105),(.182,.135),(.150,.150),(.138,.156),(.140,.178),(.124,.186),(0,.186)])*s_,p,48)
def dougong(B,p,dirs,s_=1.):
    """a bearing block on the column head, one arm along each direction given, a small block at every arm's end"""
    p=np.array(p,float)
    def block(c,w,h):B.add([c+np.array([x*w*q/2,y*w*q/2,z]) for z,q in((0,.70),(h*.42,1.),(h,1.)) for x,y in((-1,-1),(1,-1),(1,1),(-1,1))],[(0,3,2,1),(8,9,10,11)]+[(j*4+i,j*4+(i+1)%4,j*4+4+(i+1)%4,j*4+4+i) for j in range(2) for i in range(4)])
    block(p,.31*s_,.20*s_)
    for d,l in dirs:
        d=np.array([d[0],d[1],0.])/np.hypot(*d[:2]);e_=np.array([-d[1],d[0],0.]);out=bez([(-.10,0),(l*.72,0),(l*.92,.055),(l,.125),(l,.165),(-.10,.165)],3)*s_ if l else [];plate(B,out,p+[0,0,.115*s_],d,[0,0,1.],e_,.105*s_);block(p+d*(l-.085)*s_+[0,0,.270*s_],.175*s_,.115*s_)
def seatrail(W_,p,q,out=(0,0),h=.44,back=True):
    """坐槛: a plank seat on feet with an apron, its back leaning outward, rails that run into a post at each end"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;l=np.linalg.norm(d);d/=l;n_=np.array([out[0],out[1],0.]);z=np.array([0,0,1.]);beamq(W_,p+z*h,q+z*h,.34,.060);beamq(W_,p+z*(h-.075)-n_*.12,q+z*(h-.075)-n_*.12,.035,.085);beamq(W_,p+z*(h-.075)+n_*.12,q+z*(h-.075)+n_*.12,.035,.085);beamq(W_,p+z*.045,q+z*.045,.12,.09)
    for s in np.linspace(.12,l-.12,max(2,int(l/.72)+1)):
        for o in(-.11,.11):beamq(W_,p+d*s+n_*o+z*.02,p+d*s+n_*o+z*(h-.02),.055,.055)
    if not back:return
    c=lambda s,a:p+d*s+n_*(.135+.055*a+.16*a*a)+z*(h+.03+.45*a)
    for s in np.linspace(.055,l-.055,max(3,int(l/.165)+1)):W_.tube([c(s,a) for a in(0,.35,.7,1.)],.0175,8)
    for s in(.025,l-.025):W_.tube([c(s,a) for a in(0,.35,.7,1.05)],.030,10)
    W_.tube([c(-.02,1.03),c(l+.02,1.03)],.036,12);W_.tube([c(0,.46),c(l,.46)],.019,8)
def budcap(B,p,s_=1.):B.lathe(np.array([(0,-.012),(.072,-.012),(.076,.0),(.060,.016),(.052,.028),(.070,.050),(.080,.078),(.076,.108),(.056,.138),(.028,.158),(0,.164)])*s_,p,32)
def stonerail(A,C2,p,q,n=2,h=.80,s_=1.):
    """石勾栏: posts with a lotus bud, sill, framed panel set back, cloud blocks, round handrail"""
    p,q=np.array(p,float),np.array(q,float);d=q-p;L_=np.linalg.norm(d);d/=L_;z=np.array([0,0,1.]);yw=math.atan2(d[1],d[0])
    for i in range(n+1):
        c=p+d*L_*i/n;A.box(c+z*(h*.5+.02),(.185*s_,.185*s_,h+.10),yw);C2.lathe(np.array([(0,0),(.098,0),(.104,.018),(.082,.040),(.070,.055),(.092,.082),(.104,.120),(.098,.160),(.072,.198),(.036,.224),(0,.232)])*s_,c+z*(h+.065),36)
        if i==n:break
        a,b=c+d*.09*s_,p+d*L_*(i+1)/n-d*.09*s_;w=np.linalg.norm(b-a);m_=(a+b)/2;A.box(m_+z*.065,(w+.02,.200*s_,.150),yw);A.box(m_+z*.335,(w+.02,.075,.40),yw);A.box(m_+z*.530,(w+.02,.150,.070),yw)
        for e_ in(-1,1):A.box(m_+d*e_*(w/2-.045)+z*.33,(.075,.105,.36),yw)
        A.box(m_+z*.175,(w,.105,.055),yw);k=max(1,int(round(w/.62)))
        for j in range(k):s0=a+d*w*(j+.5)/k;C2.lathe([(0,.56),(.050,.56),(.058,.585),(.036,.615),(.050,.650),(.060,.675),(0,.68)],s0,20)
        C2.tube([a-d*.02+z*(h-.075),b+d*.02+z*(h-.075)],.062*s_,16)
def qiuwen(B,f,u0,u1,v0,v1,s_,r_=.0125):
    """毬文格眼: interlocking circles, each the same, cut off by the frame"""
    w,h=u1-u0,v1-v0;nx,ny=max(2,round(w/s_)),max(2,round(h/s_));sx,sy=w/nx,h/ny;R0=min(sx,sy)*.7071;g=np.linspace(0,math.tau,49)
    for i in range(nx+1):
        for j in range(ny+1):
            x=u0+i*sx+R0*np.cos(g);y=v0+j*sy+R0*np.sin(g);ok=(x>u0-.002)&(x<u1+.002)&(y>v0-.002)&(y<v1+.002);run=[]
            for q in list(range(49))+[-1]:
                if q>=0 and ok[q]:run.append((x[q],y[q]));continue
                if len(run)>2:B.tube([f(a,b) for a,b in run],r_,6)
                run=[]
def paving(B,x0,x1,y0,y1,z,s_=.62,rg=None,gap=.007):
    rg=rg or np.random.default_rng(3);ny=max(1,round((y1-y0)/s_));dy=(y1-y0)/ny
    for j in range(ny):
        xs_=[x0]
        while xs_[-1]<x1-.25:xs_.append(min(x1,xs_[-1]+s_*rg.uniform(.85,1.45)))
        xs_[-1]=x1
        for p,q in zip(xs_,xs_[1:]):B.box(((p+q)/2,y0+dy*(j+.5),z+rg.normal(0,.0016)),(q-p-gap,dy-gap,.10))
