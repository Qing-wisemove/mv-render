"""A town in which no two neighbours are alike. Eight ways of building (overhanging gable, hip-and-gable, hipped, stepped fire wall, thatch, lean-to, courtyard, open gallery),
four kinds of wall, and the life between: cloth drying, wine flags, boats, steps to the water, gardens. Needs lib.py, ye.py, town.py (townmats)."""
def fangmats():
    global WALL,TILE,EARTH,BRICK,STRAW,CLOTHS,OLDW,BAM_,TREEM,SOIL,VEG,GROUND
    fg=(FOG,FK,FLOW,FH)
    m=M('lime2');z=m.xyz()[2];o=m.n('ObjectInfo').outputs['Random'];t=m.noise(.8,(1,1,.35),7,'World');t2=m.noise(6,(1,1,.12),6,'World');c=m.ramp(m.add(m.mul(t,.5),m.mul(t2,.5)),(.30,(.42,.415,.39)),(.52,(.70,.69,.655)),(.72,(.80,.79,.75)))
    c=m.mix(.85,c,m.ramp(o,(.0,(.62,.62,.60)),(.25,(1.,.99,.96)),(.5,(.86,.80,.69)),(.75,(.96,.95,.92)),(1.,(.70,.68,.62))),'MULTIPLY');br_=m.step(m.add(m.noise(.9,d=7,kind='World',loc=(4,2,1)),m.mul(m.sub(o,.5),.16)),.60,.63);c=m.mix(m.mul(br_,.8),c,(.27,.215,.165));c=m.mix(m.mul(m.sub(1.,m.step(m.add(z,m.mul(m.sub(t2,.5),1.3)),.05,1.0)),.72),c,(.20,.215,.185));WALL=m.out(hazed(m,m.bsdf(c,.92,m.bump(m.add(t,t2),.25,.01),.1)))
    m=M('tile2');o=m.n('ObjectInfo').outputs['Random'];r1=m.n('NewGeometry').outputs['Random Per Island'];t=m.noise(1.1,d=6,kind='World');t2=m.noise(9,d=4,kind='World');c=m.ramp(m.add(m.mul(r1,.45),m.add(m.mul(t,.35),m.mul(t2,.2))),(.25,(.032,.038,.042)),(.55,(.066,.074,.078)),(.80,(.135,.140,.138)));c=m.mix(.9,c,m.ramp(o,(0.,(.72,.76,.80)),(.3,(1.25,1.18,1.08)),(.6,(.95,1.,1.05)),(.8,(1.75,1.60,1.42)),(1.,(1.1,1.0,.88))),'MULTIPLY');c=m.mix(m.mul(m.step(m.add(t,m.mul(m.sub(o,.5),.25)),.54,.70),.6),c,(.080,.095,.050));TILE=m.out(hazed(m,m.bsdf(c,.72,spec=.25)))
    EARTH=plain('earth',(.27,.185,.115),(.46,.345,.225),1.6,.95,.6,.02,fog=fg)
    m=M('brick');co=m.co();q=m.n('SeparateXYZ',{0:co}).outputs;v=m.n('CombineXYZ',{0:m.add(q[0],q[1]),1:q[2],2:0.}).outputs[0];b=m.n('TexBrick',{'Vector':v,'Color1':(.17,.175,.17),'Color2':(.27,.265,.25),'Mortar':(.40,.39,.36),'Scale':3.2,'Mortar Size':.018}).outputs[0];BRICK=m.out(hazed(m,m.bsdf(m.mix(m.mul(m.noise(1.2,d=7),.5),b,(.20,.19,.165)),.9,spec=.1)))
    m=M('straw');t=m.noise(7,(1,1,.22),7);t2=m.noise(38,(1,1,.10),5);STRAW=m.out(hazed(m,m.bsdf(m.ramp(m.add(m.mul(t,.5),m.mul(t2,.5)),(.32,(.12,.092,.060)),(.52,(.27,.215,.140)),(.70,(.44,.365,.245))),.97,m.bump(m.add(t,t2),.9,.05),.05)))
    m=M('oldwood');o=m.n('ObjectInfo').outputs['Random'];t=m.noise(3.,(1,1,.15),7,'World');c=m.ramp(t,(.3,(.060,.048,.038)),(.7,(.205,.165,.128)));c=m.mix(.9,c,m.ramp(o,(0.,(1.,.95,.88)),(.35,(1.05,.70,.48)),(.7,(.75,.72,.70)),(1.,(1.25,.98,.72))),'MULTIPLY');OLDW=m.out(hazed(m,m.bsdf(c,.75,spec=.15)))
    CLOTHS=[]
    for i,(a,b) in enumerate((((.020,.045,.105),(.055,.105,.20)),((.55,.54,.50),(.80,.79,.74)),((.24,.055,.040),(.40,.115,.080)),((.40,.27,.090),(.58,.42,.17)),((.10,.17,.135),(.20,.30,.235)))):
        m=M(f'cloth{i}');c=m.ramp(m.noise(1.4,(1,1,.4),5),(.35,a),(.65,b));CLOTHS.append(m.out(hazed(m,m.mixsh(.4,m.bsdf(c,.9,spec=.1),m.n('BsdfTranslucent',{'Color':c}).outputs[0]))))
    m=M('ground');t=m.noise(.35,d=8,kind='World');t2=m.noise(3.5,d=7,kind='World');c=m.ramp(t2,(.3,(.17,.145,.11)),(.7,(.33,.29,.225)));c=m.mix(m.mul(m.step(m.add(t,m.mul(m.sub(t2,.5),.3)),.50,.60),.85),c,m.ramp(t2,(.3,(.075,.105,.035)),(.7,(.17,.215,.075))));GROUND=m.out(hazed(m,m.bsdf(c,.95,m.bump(t2,.5,.03),.05)))
    TREEM=[leafy('tr0',(.045,.075,.025),(.16,.215,.070),1.2,.35),leafy('tr1',(.10,.15,.035),(.30,.37,.11),1.2,.45),leafy('tr2',(.085,.125,.045),(.24,.30,.13),1.2,.45)];SOIL=plain('soil',(.10,.075,.050),(.20,.155,.105),1.,.95,.6,.02,fog=fg);VEG=leafy('veg',(.10,.16,.035),(.27,.36,.09),2.,.4)
MATS=lambda k:{'lime':WALL,'earth':EARTH,'brick':BRICK,'tile':TILE,'wood':OLDW,'red':WOOD,'lit':LIT,'dark':DARKW,'stone':STONE,'straw':STRAW,'c0':CLOTHS[0],'c1':CLOTHS[1],'c2':CLOTHS[2],'c3':CLOTHS[3],'c4':CLOTHS[4],'bark':BARK,'t0':TREEM[0],'t1':TREEM[1],'t2':TREEM[2],'pear':PEARM,'soil':SOIL,'veg':VEG}[k]
class Kit:
    """bags by material; a part may be built at the origin and set down turned"""
    def __init__(s):s.b={}
    def __getitem__(s,k):return s.b.setdefault(k,Bag())
    def put(s,o,at=(0,0,0),rot=0.):
        c,n=math.cos(rot),math.sin(rot)
        for k,b in o.b.items():
            for V in b.V:V[:]=np.stack([V[:,0]*c-V[:,1]*n+at[0],V[:,0]*n+V[:,1]*c+at[1],V[:,2]+at[2]],1)
            q=s[k];q.F+=[tuple(i+q.n for i in f) for f in b.F];q.V+=b.V;q.n+=b.n
    def done(s):
        o=[]
        for k,b in s.b.items():
            if b.n:q=b.done(MATS(k),k in('straw','t0','t1','t2'));q.hide_render=True;o.append(q.data)
        return o
def rake(K,w,d,z,h,ov=.55,ox=.45,kind='xuan',cut=None,up=.32,rib=.22,mat='tile',seed=0):
    """a roof as real slopes with the Chinese sag; kind: xuan (two slopes past the gable), ying (two slopes flush), xie (hip and gable), wu (hipped), yan (a skirt round an upper storey, cut = how deep)"""
    T=K[mat];hip=kind in('xie','wu','yan');W_=w+(ov if hip else ox);D=d+ov;e_={'xie':.48*D,'wu':D,'yan':D}.get(kind,0.);cap=1. if cut is None else cut/D;Hh=lambda s:h*np.asarray(s)**(1.22 if kind!='yan' else 1.08);z0=z-float(Hh(min(ov/D,1.)))+.06;th=.07 if mat=='tile' else .26
    lf=lambda x,y:(up*np.clip(np.abs(x)/W_,0,1)**9*np.clip(np.abs(y)/D,0,1)**9 if hip else .10*np.clip(np.abs(x)/W_,0,1)**8*0);r=np.random.default_rng(seed);nz=lambda P:P+(r.normal(0,.018,P.shape) if mat=='straw' else 0)
    def sm(x):
        q=(W_-abs(x))/D
        if kind in('xuan','ying'):return 1.
        if kind=='xie':return 1. if abs(x)<=W_-e_ else max(q,0.)
        return min(cap,max(q,0.))
    n=9;u=np.linspace(0,1,n)
    def main(x,sg,s1,dz=0.):s=u*s1;y=sg*(1-s)*D;return np.stack([0*s+x,y,z0+Hh(s)+lf(x,y)+dz],1)
    def end(y,sg,dz=0.):s1=min(e_/D if kind=='xie' else cap,1-abs(y)/D);s=u*max(s1,0.);x=sg*(W_-s*D);return np.stack([x,0*s+y,z0+Hh(s)+lf(x,y)+dz],1)
    xc=W_-e_ if kind=='xie' else W_
    parts=[np.linspace(-xc,xc,18)] if not hip else ([np.linspace(-xc,xc,14),np.linspace(xc+1e-4,W_,8),np.linspace(-W_,-xc-1e-4,8)] if kind=='xie' else [np.linspace(-W_,W_,40)])
    for sg in(-1,1):
        for xs in parts:
            P=nz(np.stack([main(x,sg,sm(x)) for x in xs]));T.grid(P);T.grid(P-[0,0,th]);T.grid(np.stack([P[:,0],P[:,0]-[0,0,th]],1))
            if not hip:
                for q in(0,-1):T.grid(np.stack([P[q],P[q]-[0,0,th]],0))
        if hip:P=nz(np.stack([end(y,sg) for y in np.linspace(-D,D,26)]));T.grid(P);T.grid(P-[0,0,th]);T.grid(np.stack([P[:,0],P[:,0]-[0,0,th]],1))
    if mat=='tile':
        ra=np.array([.066,.054]*n)[:n]
        for sg in(-1,1):
            for x in np.arange(-W_+.08,W_-.04,rib):
                if sm(x)>.04:T.tube(main(x,sg,sm(x),.03),ra,6)
            if hip:
                for y in np.arange(-D+.1,D-.05,rib):
                    if min(e_/D,cap,1-abs(y)/D)>.04:T.tube(end(y,sg,.03),ra,6)
        zr=z0+h
        if kind!='yan':
            L=xc if kind!='wu' else max(W_-D,.15)
            T.box((0,0,zr+.06),(2*L+.06,.18,.18));T.box((0,0,zr+.19),(2*L+.12,.25,.05))
            for sg in(-1,1):T.tube([(sg*(L-.4),0,zr+.20),(sg*(L-.03),0,zr+.29),(sg*(L+.12),0,zr+.44 if not hip else zr+.62)],np.array([.085,.08,.03]),8)
        if hip:
            s=np.linspace(0,min(e_/D,cap),9)
            for a in(-1,1):
                for b in(-1,1):x=a*(W_-s*D);y=b*(D-s*D);T.tube(np.stack([x,y,z0+Hh(s)+lf(x,y)+.10],1),np.linspace(.085,.10,9),7)
        if kind=='xie':
            s=np.linspace(e_/D,1,8)
            for a in(-1,1):
                g=a*(xc-.10);zz=z0+Hh(s)-.05;Y=(1-s)*D;K['wood'].add([(g,-y_,q) for y_,q in zip(Y,zz)]+[(g,y_,q) for y_,q in zip(Y[::-1],zz[::-1])],[tuple(range(16))])
                for b in(-1,1):T.tube(np.stack([0*s+a*(xc-.04),b*(1-s)*D,z0+Hh(s)+.10],1),np.full(8,.085),7)
        if kind=='xuan':
            for a in(-1,1):
                for b in(-1,1):P=main(a*(W_+.02),b,1.);K['wood'].grid(np.stack([P-[0,0,.04],P-[0,0,.30]],0));K['wood'].grid(np.stack([P-[a*.05,0,.04],P-[a*.05,0,.30]],0))
    else:
        zr=z0+h;L=max(W_-e_,.3);T.tube([(q,0,zr+.02+.03*math.sin(q*7)) for q in np.linspace(-L,L,9)],.17,10,True)
        for q in np.arange(-L+.2,L,.55):K['wood'].tube([(q-.16,-.30,zr-.10),(q,0,zr+.20),(q+.16,.30,zr-.10)],.028,5)
        for _ in range(int((W_+D)*46)):
            if r.random()<W_/(W_+D):x=r.uniform(-W_,W_);y=r.choice([-1,1])*D
            else:x=r.choice([-1,1])*W_;y=r.uniform(-D,D)
            p=np.array([x,y,z0-th*.4+float(lf(x,y))]);K['straw'].tube([p,p+[r.normal(0,.05)+.05*np.sign(x)*(abs(x)==W_),r.normal(0,.05)+.05*np.sign(y)*(abs(y)==D),-r.uniform(.10,.26)]],.012,3)
    return z0
def shell(K,w,d,z,h,wall,r,front='lat',gabz=None,sides=True,red=False,bay=1.35,back=True):
    """four walls of one storey from z to z+h; gabz(y) = height of the gable over the side walls"""
    Wd=K['red' if red else 'wood'];nb=max(2,int(round(2*w/bay)));bx=np.linspace(-w,w,nb+1);wl=K[wall] if wall not in('frame','board') else K['lime' if wall=='frame' else 'wood']
    if back:wl.box((0,d-.07,z+h/2),(2*w,.12,h))
    for sg in(-1,1):
        wl.box((sg*(w-.07),0,z+h/2),(.12,2*d,h))
        if gabz:
            ys=np.linspace(-d,d,13);g=np.array([gabz(y) for y in ys])
            for dx in(0,.12):wl.grid(np.stack([np.stack([0*ys+sg*(w-.13+dx),ys,0*ys+z+h-.02],1),np.stack([0*ys+sg*(w-.13+dx),ys,g],1)],0))
        if wall=='frame':
            for y in np.linspace(-d,d,4 if d<2.6 else 5):Wd.tube([(sg*w,y,z),(sg*w,y,(gabz(y) if gabz else z+h))],.075,8)
            for q in(.08,h*.42,h-.10):Wd.box((sg*w,0,z+q),(.10,2*d,.13))
            if gabz:
                for f in(.38,.70):t=gabz(0)-(z+h);yy=d*(1-f);Wd.box((sg*w,0,z+h+t*f*.86),(.09,2*yy,.11))
        if wall=='board':
            for y in np.arange(-d+.12,d,.24):Wd.box((sg*(w+.005),y,z+h/2),(.03,.035,h))
        if sides:
            for u in((-d*.45,d*.45) if r.random()<.5 else (r.uniform(-.4,.4)*d,)):
                if r.random()<.7:smallwin(K['wood'],K['dark'],K['tile'],K['stone'],(sg*(w+.02),u,z+h*r.uniform(.58,.68)),'x+' if sg>0 else 'x-',r.uniform(.45,.8),r.uniform(.55,.95),r)
    if wall=='frame' and back:
        for x in bx:Wd.tube([(x,d,z),(x,d,z+h)],.075,8)
        for q in(.08,h*.45,h-.10):Wd.box((0,d,z+q),(2*w,.10,.13))
    if back:
        for x in(bx[:-1]+bx[1:])/2:
            if r.random()<.45:smallwin(K['wood'],K['dark'],K['tile'],K['stone'],(x,d+.01,z+h*.64),'y+',r.uniform(.5,.75),r.uniform(.6,.95),r)
    if front is None:return
    if front=='plain':
        wl.box((0,-d+.07,z+h/2),(2*w,.12,h));dr=int(r.integers(nb))
        for i,x in enumerate((bx[:-1]+bx[1:])/2):
            if i==dr:K['dark'].box((x,-d+.0,z+1.),(.95,.05,2.));Wd.box((x,-d-.02,z+2.06),(1.2,.10,.14));[Wd.box((x+q,-d-.02,z+1.),(.10,.10,2.05)) for q in(-.52,.52)];Wd.box((x,-d-.03,z+1.),(.035,.05,2.))
            elif r.random()<.85:lattice(K['wood'],K['lit'],x-.42,x+.42,z+h*.44,z+h*.44+.85,-d-.01,5,4)
        return
    for x in bx:Wd.tube([(x,-d,z),(x,-d,z+h)],.085,10)
    Wd.box((0,-d,z+h-.14),(2*w+.1,.15,.24));dr=int(r.integers(nb))
    for i in range(nb):
        a,b=bx[i]+.10,bx[i+1]-.10;c=(a+b)/2
        if front=='shop':
            K['dark'].box((c,-d+.75,z+h/2),(b-a+.2,.05,h));Wd.box((c,-d+.05,z+.42),(b-a,.45,.80)) if i!=dr else None
            for q in range(3):K[('c0','c3','c1','c2')[int(r.integers(4))]].box((a+(b-a)*(q+.5)/3,-d+.35,z+h-.62+r.uniform(-.1,.1)),((b-a)/3*.86,.02,.62)) if r.random()<.55 else None
        elif i==dr:K['dark'].box((c,-d+.05,z+1.05),(b-a,.05,2.1));Wd.box((c,-d+.02,z+1.05),(.035,.06,2.1));Wd.box((c,-d,z+2.14),(b-a,.1,.10))
        elif front=='prop':                                  # a window held open on a stick
            wl.box((c,-d+.03,z+.45),(b-a,.08,.9));K['dark'].box((c,-d+.06,z+1.55),(b-a,.04,1.2));P=np.array([[(a,-d-.02,z+2.18),(b,-d-.02,z+2.18)],[(a,-d-.68,z+1.62),(b,-d-.68,z+1.62)]]);Wd.grid(P);Wd.grid(P-[0,0,.03])
            for q in np.linspace(a,b,6):Wd.tube([(q,-d-.02,z+2.20),(q,-d-.68,z+1.64)],.02,4)
            Wd.tube([(c,-d,z+.95),(c,-d-.62,z+1.64)],.018,5)
        elif front=='board':
            for q in np.arange(a+.09,b,.19):Wd.box((q,-d+r.uniform(-.01,.02),z+h*.44),(.17,.045,h*.86))
        else:
            q0=.10 if front=='door' else .92;lattice(Wd,K['lit'],a,b,z+q0+(.55 if front=='door' else 0),z+min(2.3,h-.3),-d,int(r.integers(4,7)),int(r.integers(3,8)));Wd.box((c,-d+.02,z+(q0+(.5 if front=='door' else 0))/2),(b-a,.05,q0+(.45 if front=='door' else -.08)))
def balcony(K,w,d,z,dep=.8,red=False,all_=False):
    Wd=K['red' if red else 'wood'];S_=[((-w,-d-dep),(w,-d-dep))]
    if all_:S_+=[((-w-dep,-d-dep),(-w-dep,d+dep)),((w+dep,-d-dep),(w+dep,d+dep)),((-w-dep,d+dep),(w+dep,d+dep)),((-w-dep,-d-dep),(w+dep,-d-dep))];S_=S_[1:]
    Wd.box((0,-d-dep/2,z-.05) if not all_ else (0,0,z-.05),(2*w,dep,.10) if not all_ else (2*(w+dep),2*(d+dep),.10))
    for (a,b),(c,e_) in S_:
        L=math.hypot(c-a,e_-b);n=max(3,int(L/.28));yw=math.atan2(e_-b,c-a)
        for i in range(n+1):x,y=a+(c-a)*i/n,b+(e_-b)*i/n;Wd.box((x,y,z+.40),(.035,.035,.72)) if i%5 else Wd.box((x,y,z+.46),(.08,.08,.92))
        for q in(.16,.46,.80):Wd.box(((a+c)/2,(b+e_)/2,z+q),(L,.05,.055),yw)
def gz(w,d,z,h,ov):
    D=d+ov;Hh=lambda s:h*s**1.22;z0=z-Hh(ov/D)+.06;return lambda y:z0+float(Hh(1-abs(y)/D))-.05
def base(K,w,d,h=.30):K['stone'].box((0,0,h/2-.15),(2*w+.5,2*d+.6,h+.3))
def wing(w,d,fl=1,roof='xuan',wall='lime',front='lat',front2='lat',fh=2.75,rise=.62,bal=False,red=False,seed=0,ov=.55,sides=True,back=True,bs=.25):
    """one plain range"""
    K=Kit();r=np.random.default_rng(seed);base(K,w,d,bs);z=bs;h=d*rise*(1.12 if roof in('xie','wu') else 1.)
    for f in range(fl):
        top=f==fl-1;zt=z+fh;g=gz(w,d,zt,h,ov) if top and roof in('xuan','ying','cao') else None
        shell(K,w,d,z,fh,wall,r,front if f==0 else front2,g,sides,red,back=back)
        if f and bal:balcony(K,w,d,z,.75,red)
        z=zt+(0 if top else .12)
        if not top:K['red' if red else 'wood'].box((0,-d-.02,z-.06),(2*w+.1,.16,.2))
    if roof=='ma':
        for sg in(-1,1):gable(K['lime' if wall!='brick' else 'brick'],K['tile'],sg*(w+.10),d,0.,z,h)
        rake(K,w,d,z,h,.45,0.,'ying')
    elif roof=='cao':rake(K,w,d,z,h*1.25,.60,.35,'wu',mat='straw',up=0.,seed=seed)
    else:rake(K,w,d,z,h,ov,.55 if roof=='xuan' else .06,roof)
    return K,z+h
def pi_(w,d,z,h,wall,seed,front='plain'):
    """a lean-to against something taller at +y"""
    K=Kit();r=np.random.default_rng(seed);base(K,w,d,.2);shell(K,w,d,.2,z,wall,r,front,None,False,back=False);T=K['tile'];u=np.linspace(0,1,7);D=2*d+.45
    f=lambda x,dz=0.:np.stack([0*u+x,-d-.45+u*D,z+.12+h*u**1.1+dz],1)
    P=np.stack([f(x) for x in np.linspace(-w-.2,w+.2,8)]);T.grid(P);T.grid(P-[0,0,.07]);T.grid(np.stack([P[:,0],P[:,0]-[0,0,.07]],1))
    for x in np.arange(-w-.15,w+.2,.22):T.tube(f(x,.03),np.array([.066,.054]*4)[:7],6)
    for sg in(-1,1):K['lime' if wall in('lime','frame') else wall if wall!='board' else 'wood'].add([(sg*(w-.07),-d,z+.1),(sg*(w-.07),d,z+.1),(sg*(w-.07),d,z+h)],[(0,1,2)])
    return K
def treedata(kind,H,seed):
    r=np.random.default_rng(seed);K=Kit();E=[]
    if kind=='bam':
        for i in range(46):
            p=r.normal(0,.55*H/5,2);L=H*r.uniform(.75,1.1);a=r.uniform(0,6.28);b=r.uniform(.12,.30)*L;v=np.linspace(0,1,9);P=np.stack([p[0]+b*np.cos(a)*v**2.4,p[1]+b*np.sin(a)*v**2.4,L*v*(1-.10*v**3)],1);K['t1'].tube(P,np.linspace(.035,.008,9),5);E+=[P[j]+r.normal(0,.20,3) for j in range(3,9) for _ in range(5)]
        E=np.array(E);n=6;s_=(.16,.022);mk='t1';dn=-.5
    else:
        T=K['bark']
        def br(p,d,l,r0,lv):
            P=[np.array(p,float)];d=np.array(d,float)
            for i in range(7):d=d+r.normal(0,.15,3)+(0,0,.04);d/=np.linalg.norm(d);P.append(P[-1]+d*l/7)
            P=np.array(P);T.tube(P,np.linspace(r0,r0*.5,8),7)
            if lv<3:
                for i in range(3,8):
                    if r.random()<.85:a=r.uniform(0,6.28);br(P[i],d*.45+np.array([math.cos(a),math.sin(a),r.uniform(.0,.6)]),l*r.uniform(.42,.66),r0*.5,lv+1)
            if lv>=2:E.extend(P[2:])
        br((0,0,0),(r.normal(0,.08),r.normal(0,.08),1),H*.42,.035*H,0);E=np.array(E);n=9;s_=(.17,.075);mk='t0' if kind=='camphor' else 't2';dn=-.1
    m_=max(1,int(15000/len(E)/1));C=np.repeat(E,min(n*2,m_),0);C=C+r.normal(0,.10*H/5,C.shape)*[1,1,.7];k=len(C);d=r.normal(0,1,(k,3))+[0,0,dn];d/=np.linalg.norm(d,axis=1)[:,None];q=np.cross(d,r.normal(0,1,(k,3)));q/=np.linalg.norm(q,axis=1)[:,None];L=s_[0]*r.uniform(.7,1.3,(k,1));V=np.stack([C,C+d*L*.45+q*s_[1]*.9,C+d*L,C+d*L*.45-q*s_[1]*.9],1).reshape(-1,3);K[mk].add(V,[(4*i,4*i+1,4*i+2,4*i+3) for i in range(k)]);return K.done()
def dyeyard(seed):
    """tall poles, long strips of new cloth hung to dry"""
    K=Kit();r=np.random.default_rng(seed)
    for j in range(3):
        y=(j-1)*1.5
        for x in(-2.4,2.4):K['wood'].tube([(x,y,0),(x+.02,y,3.9)],.05,7)
        K['wood'].tube([(-2.6,y,3.85),(2.6,y,3.85)],.035,6);x=-2.25
        while x<2.0:
            w_=r.uniform(.5,.75);k=('c0','c0','c1','c3','c2','c4')[int(r.integers(6))];L=r.uniform(2.5,3.4);v=np.linspace(0,1,12);u=np.linspace(0,1,6);K[k].grid(np.stack([np.stack([x+w_*u+.03*np.sin(q*5+x),y+.10*np.sin(q*3.+x*2)*q+.03*np.sin(u*9+q*4),0*u+3.86-L*q],1) for q in v]));x+=w_+r.uniform(.05,.3)
    return K.done()
def flag(K,x,y,z,k='c0'):K['wood'].tube([(x,y,z),(x,y-1.25,z+.75)],.03,6);u=np.linspace(0,1,8);K[k].grid(np.stack([np.stack([x+.05*np.sin(u*5),0*u+y-q,z+.10+.55*q-1.7*u*1.],1) for q in(.55,1.15)]));K['c1'].grid(np.stack([np.stack([x+.05*np.sin(u*5)+.004,0*u+y-q,z+.10+.55*q-1.7*u],1) for q in(1.05,1.15)]))
def boat(L=5.2,seed=0,mat_=True):
    K=Kit();v=np.linspace(-1,1,26);u=np.linspace(-1,1,11);w=.62*(1-np.abs(v)**3.2*.62);zt=.40+.34*np.abs(v)**3;P=np.stack([np.stack([0*u+v_*L/2,u*w_,z_-.52*(1-np.abs(u)**2.6)],1) for v_,w_,z_ in zip(v,w,zt)]);K['wood'].grid(P);K['wood'].grid(P*[.985,.93,1]+[0,0,.045])
    for sg in(0,-1):K['wood'].tube(P[:,sg],.035,6)
    for q in(-.72,-.45,.48,.74):K['wood'].box((q*L/2,0,.36),(.34,1.05,.04))
    if mat_:a=np.linspace(0,math.pi,14);G=np.stack([np.stack([0*a+x,.60*np.cos(a),.40+.88*np.sin(a)],1) for x in np.linspace(-.95,1.0,9)]);K['straw'].grid(G);K['straw'].grid(G*[1,.95,.96]);[K['wood'].tube(np.stack([0*a+x,.61*np.cos(a),.40+.89*np.sin(a)],1),.022,5) for x in(-.95,-.3,.35,1.)]
    K['wood'].tube([(1.6,.35,.5),(-L*.5+.2,-.25,.72)],.022,5);return K.done()
def garden(seed):
    K=Kit();r=np.random.default_rng(seed);K['soil'].box((0,0,.02),(4.2,3.4,.14))
    for y in np.arange(-1.4,1.5,.55):
        for x in np.arange(-1.9,2.,.22):
            for _ in range(7):a=r.uniform(0,6.28);l=r.uniform(.08,.2);K['veg'].add([(x,y,.08),(x+l*math.cos(a)-.04*math.sin(a),y+l*math.sin(a)+.04*math.cos(a),.12+l*.8),(x+1.5*l*math.cos(a),y+1.5*l*math.sin(a),.12+l)],[(0,1,2)])
    for x in np.arange(-2.2,2.25,.2):
        for y in(-1.75,1.75):K['wood'].tube([(x,y,0),(x+r.normal(0,.03),y,r.uniform(.6,.8))],.014,4)
    for y in(-1.75,1.75):K['wood'].tube([(-2.2,y,.45),(2.2,y,.48)],.016,4)
    return K.done()
def court(w,d,seed,roof='xuan',wall='lime',tree='pear'):
    """four ranges round a small open court with one tree; the front one is the lowest"""
    K=Kit();r=np.random.default_rng(seed);a,_=wing(w,1.7,2 if seed%2 else 1,roof,wall,'lat','lat',2.7,.66,True,seed=seed);K.put(a,(0,d-1.7,0));a,_=wing(w*.98,1.25,1,'xuan',wall,'plain','lat',2.35,.62,seed=seed+1);K.put(a,(0,-d+1.25,0));L=(2*d-5.9)/2-.05
    for sg in(-1,1):a,_=wing(max(L,.9),1.15,1,'ying',wall,'lat','lat',2.35,.60,seed=seed+2+sg,sides=False);K.put(a,(sg*(w-1.25),-.45,0),sg*math.pi/2*-1)
    K['stone'].box((0,-.4,.05),(2*w-4.6,2*d-5.8,.12));return K
def compounds():
    """every building type once or several times, with its half width, half depth and what it is good for"""
    A={};add=lambda n,K,w,d,use:A.__setitem__(n,(K.done(),w,d,use))
    for i,(w,d,fl,rf,wl,f1,f2,b) in enumerate((
        (3.4,2.3,2,'xuan','frame','shop','lat',True),(2.6,2.4,2,'xuan','lime','lat','lat',True),(4.4,2.2,1,'xuan','frame','prop','lat',False),(3.0,2.5,2,'xuan','board','board','prop',False),
        (2.2,2.1,2,'ying','brick','shop','lat',False),(5.0,2.4,1,'xie','lime','door','lat',False),(3.6,2.0,1,'xuan','earth','plain','lat',False),(2.9,2.6,2,'xie','frame','shop','lat',True))):
        K,z=wing(w,d,fl,rf,wl,f1,f2,seed=20+i,bal=b,fh=(2.75,2.6,2.55,2.85,2.65,2.9,2.4,2.8)[i],rise=(.62,.66,.70,.58,.60,.62,.74,.66)[i])
        if i in(0,4,7):flag(K,w*.7*(1 if i else -1),-d-.2,2.6 if fl==1 else 5.1,('c0','c2','c3')[i%3])
        add(f'h{i}',K,w+.45,d+.5,'front')
    for i,(w,d,wl) in enumerate(((2.9,1.9,'earth'),(3.7,2.1,'earth'),(2.4,1.8,'board'))):
        K,z=wing(w,d,1,'cao',wl,'plain','lat',2.15,.80,seed=40+i,sides=False);add(f'cao{i}',K,w+.6,d+.6,'edge')
    K,z=wing(3.3,2.3,1,'xuan','lime','lat','lat',2.7,.64,seed=50);K.put(wing(1.6,2.6,1,'xuan','lime','lat','lat',2.5,.62,seed=51,sides=False)[0],(-4.6,-1.6,0),0);K.put(pi_(1.9,1.0,1.75,.75,'board',52),(1.2,-3.1,0));add('L0',K,6.3,4.2,'back')
    K,z=wing(2.6,2.4,2,'ying','lime','plain','lat',2.7,.62,seed=53);K.put(wing(2.3,1.9,1,'xuan','frame','prop','lat',2.5,.66,seed=54)[0],(5.0,-.3,0));add('L1',K,7.5,3.,'back')
    K,z=wing(4.0,2.2,1,'xuan','frame','lat','lat',2.7,.68,seed=55);K.put(wing(1.7,1.7,2,'xie','frame','lat','lat',2.5,.70,seed=56)[0],(-5.4,.2,0));add('L2',K,7.4,3.,'back')
    for i,(w,d,rf,wl,tr) in enumerate(((5.2,5.6,'xuan','lime','pear'),(4.4,5.2,'ying','brick','x'),(5.8,6.0,'xie','frame','pear'))):add(f'ct{i}',court(w,d,60+i,rf,wl,tr),w+.6,d+.4,'back')
    for i,(w,wl) in enumerate(((2.4,'lime'),(3.0,'frame'),(1.9,'brick'))):K,z=wing(w,1.25,1,'ying',wl,'lat' if i<2 else 'plain','lat',2.35,.62,seed=80+i,sides=False);add(f'x{i}',K,w+.05,1.7,'side')
    for i,(L,h) in enumerate(((2.4,2.3),(3.6,2.0),(1.5,2.5))):
        K=Kit();K['lime'].box((0,0,h/2),(2*L,.26,h));T=K['tile']
        for sg in(-1,1):P=np.array([[(-L-.05,sg*.34,h-.02),(L+.05,sg*.34,h-.02)],[(-L-.05,0,h+.17),(L+.05,0,h+.17)]]);T.grid(P);T.grid(P-[0,0,.05]);[T.tube([(x,sg*.35,h+.01),(x,0,h+.20)],.045,5) for x in np.arange(-L,L,.2)]
        T.box((0,0,h+.22),(2*L+.1,.13,.10));add(f'q{i}',K,L,.2,'wall')
    # the great tea house: two storeys, a skirt roof between them, galleries all round, hip and gable on top
    K=Kit();r=np.random.default_rng(70);base(K,4.6,3.5,.45);shell(K,4.4,3.3,.45,3.,'frame',r,'door',None,True,True);rake(K,4.4,3.3,3.45,.95,.95,.9,'yan',cut=1.75);shell(K,3.6,2.5,4.55,2.7,'frame',r,'lat',None,True,True);balcony(K,3.6,2.5,4.60,.62,True,True);rake(K,3.6,2.5,7.25,2.05,1.05,1.,'xie',up=.55);flag(K,-3.2,-3.8,4.0,'c0');flag(K,3.2,-3.8,4.0,'c0');add('lou',K,5.5,4.4,'mark')
    K=Kit();base(K,3.2,3.2,.6);shell(K,2.9,2.9,.6,3.,'lime',r,'door',None,True,True);rake(K,2.9,2.9,3.6,.80,.85,.8,'yan',cut=1.45);shell(K,2.2,2.2,4.45,1.5,'board',r,'lat',None,False,True);rake(K,2.2,2.2,5.95,2.2,.9,.9,'wu',up=.5);add('ge',K,3.9,3.9,'mark')
    K,z=wing(6.2,3.0,1,'xie','lime','door','lat',3.3,.72,red=True,seed=72,bs=.6);add('dian',K,7.,3.7,'mark')
    # a roofed gallery along the quay, open to the water
    K=Kit();base(K,4.,1.,.12)
    for x in np.linspace(-3.9,3.9,5):[K['wood'].tube([(x,y,0),(x,y,2.5)],.07,8) for y in(-.85,.85)]
    K['wood'].box((0,-.85,2.45),(8.,.1,.16));K['wood'].box((0,.85,2.45),(8.,.1,.16));rake(K,4.,.95,2.5,.62,.45,.3,'xuan');[K['wood'].box((x,-.72,.45),(1.7,.28,.05)) for x in(-2.9,-.97,.97,2.9)];add('lang',K,4.3,1.3,'quay')
    return A
def town2(seed=4,L=226,half=100,canal=4.6):
    r=np.random.default_rng(seed);A=compounds();cx=lambda y:9*math.sin(y*.026)+3.5*math.sin(y*.061+1);an=lambda y:math.atan2(cx(y+1)-cx(y-1),2.)
    WD=[willowdata(7.,70+i) for i in range(2)];PD=[peardata(5.4,60+i) for i in range(2)];CD=[treedata('camphor',7.5,80),treedata('camphor',6.,81)];EL=[treedata('elm',6.5,82),treedata('elm',5.2,83)];BA=[treedata('bam',5.5,84)];DY=[dyeyard(90),dyeyard(91)];GA=[garden(92),garden(93)];BO=[boat(5.2,1),boat(4.6,2,False)]
    YB=(6.,58.,112.,170.);SC=34.;QW=3.0;G=Bag();E_=Bag();ys=np.linspace(-44,L,140)                       # YB bridges; SC a side canal leaving to the right, crossed by a flat bridge on the quay
    for sg in(-1,1):
        for y0,y1 in(((-44,SC-2.3),(SC+2.3,L)) if sg>0 else ((-44,L),)):
            yy=np.linspace(y0,y1,120);G.grid(np.array([[(cx(y)+sg*canal,y,-.7),(cx(y)+sg*canal,y,.88),(cx(y)+sg*(canal+.02),y,.9),(cx(y)+sg*(canal+QW+.6),y,.9)] for y in yy]));E_.grid(np.array([[(cx(y)+sg*(canal+QW+.6),y,.9),(cx(y)+sg*(canal+140),y,.9)] for y in yy]))
            for y in np.arange(y0+.7,y1-.6,1.5):G.box((cx(y)+sg*(canal+.28),y,.93),(.62,1.46,.14),-an(y))
    for q in(-2.3,2.3):G.grid(np.stack([np.stack([np.linspace(cx(SC)+canal,cx(SC)+canal+140,9),0*np.arange(9.)+SC+q,0*np.arange(9.)+z],1) for z in(-.7,.92)]))
    for x,w_ in((cx(SC)+canal+1.4,2.2),(cx(SC)+canal+26,1.8),(cx(SC)+canal+52,1.8)):
        for j in(-1,0,1):G.box((x+j*w_/3,SC,1.02+.0*j),(w_/3-.03,5.4,.22))
        for j in(-1,1):G.box((x+j*(w_/2),SC,1.34),(.14,5.2,.42))
        for q in(-.8,.8):G.box((x,SC+q,.2),(w_,.35,1.5))
    cell=.5;X0,Y0=-140.,-46.;OC=np.zeros((560,560),bool)
    gx,gy=np.meshgrid(X0+cell*(np.arange(560)+.5),Y0+cell*(np.arange(560)+.5),indexing='ij');CX=9*np.sin(gy*.026)+3.5*np.sin(gy*.061+1);u_=np.abs(gx-CX);OC|=u_<canal+QW;OC|=(np.abs(gy-SC)<3.4)&(gx>CX)
    for y in YB:OC|=(np.abs(gy-y)<2.5)&(u_<canal+30)                                    # a landing and a lane at both ends of every bridge
    for q in(24.,52.):OC|=np.abs(np.abs(gx-CX)-(canal+q)-2.5*np.sin(gy*.05+q))<1.5            # back streets
    for y in(-14.,32.,84.,140.,198.):OC|=(np.abs(gy-y-3*np.sin(gx*.05))<1.2)&(u_>canal)       # cross lanes
    OC|=(np.abs(gx-34)<9)&(np.abs(gy-150)<9)                                              # the pagoda's own ground
    def fits(x,y,w,d,a,mark=True,gap=.25):
        c,s=math.cos(a),math.sin(a);R_=math.hypot(w,d)+1;i0,i1=max(0,int((x-R_-X0)/cell)),min(560,int((x+R_-X0)/cell)+1);j0,j1=max(0,int((y-R_-Y0)/cell)),min(560,int((y+R_-Y0)/cell)+1)
        if i1<=i0 or j1<=j0:return False
        dx,dy=gx[i0:i1,j0:j1]-x,gy[i0:i1,j0:j1]-y;I=(np.abs(dx*c+dy*s)<w+gap)&(np.abs(-dx*s+dy*c)<d+gap)
        if (OC[i0:i1,j0:j1]&I).any():return False
        if mark:OC[i0:i1,j0:j1]|=I
        return True
    fr=[k for k in A if A[k][3]=='front'];bk=[k for k in A if A[k][3]=='back'];last=[None]*4;cnt={}
    def setd(k,x,y,a,s=1.):place(A[k][0],(x,y,.9),a,s);cnt[k]=cnt.get(k,0)+1
    # marks first, so that the eye has somewhere to rest: the tea house at the first bridge, a hall, a pavilion
    for k,sg,y,o in(('lou',1,13.2,0.),('ge',-1,-1.6,0.),('dian',-1,44.,9.),('lou',-1,66.,0.),('ge',1,68.,0.),('dian',1,100.,6.),('lou',1,122.,0.),('ge',-1,132.,0.)):
        w,d=A[k][1:3];x=cx(y)+sg*(canal+QW+.1+d+o);a=-sg*(math.pi/2)*-1-an(y) if False else -an(y)+(math.pi/2 if sg>0 else -math.pi/2)*-1
        a=-an(y)+(-math.pi/2 if sg>0 else math.pi/2)
        if fits(x,y,w,d,a,gap=-.1):setd(k,x,y,a)
    # rows of houses shoulder to shoulder along every street, both sides of it, no roof as high as the next; yards behind them
    SM=['h0','h1','h2','h3','h4','h6','h7'];BIG=['h5','L1','L2','dian'];W0=dict(h0=1.2,h1=1.2,h2=1.2,h3=.7,h4=.9,h6=.8,h7=.7,h5=.7,L1=.0,L2=.0,dian=.12)
    def row(sg,off,face,wt=W0,y0=-40.):
        y=y0+r.uniform(0,3);prev=[None,None]
        while y<L-6:
            c=[k for k in SM+BIG if k not in prev and wt.get(k,0)>0];p=np.array([wt[k] for k in c]);k=c[int(r.choice(len(c),p=p/p.sum()))];w,d=A[k][1:3];w-=.22;s=r.uniform(.93,1.10);yy=y+w*s;a=-an(yy)+(-math.pi/2 if sg*face>0 else math.pi/2);x=cx(yy)+sg*(off+face*(d*s-.25)+r.choice([0,0,.0,.35,.7])*face)
            if fits(x,yy,w*s,(d-.35)*s,a,gap=-.45):
                for q in A[k][0]:put(q,(x,yy,.9-r.uniform(0,.12)),a+r.normal(0,.012),s)
                cnt[k]=cnt.get(k,0)+1;prev=prev[1:]+[k];y=yy+w*s+(r.uniform(1.0,1.6) if r.random()<.10 else r.uniform(-.05,.10))
            else:y+=.7
    ST=[(canal+QW+.1,canal+22.3),(canal+25.7,canal+50.3),(canal+53.7,canal+78.),(canal+81.,canal+105.)]
    for sg in(-1,1):
        for n_,(a0,b0) in enumerate(ST):
            row(sg,a0,1);row(sg,b0,-1)
            if n_:row(sg,(a0+b0)/2-2.6,1)
    # yards: side ranges, walls, then a tree or a garden in what is left
    for sg in(-1,1):
        for a0,b0 in ST:
            for _ in range(620):
                y=r.uniform(-38,L-8);u=r.uniform(a0+4.5,b0-4.5);k=('x0','x1','x2')[int(r.integers(3))];w,d=A[k][1:3];a=-an(y)+(0 if r.random()<.8 else math.pi/2)+(math.pi if r.random()<.5 else 0);x=cx(y)+sg*u
                if fits(x,y,w,d-.4,a,gap=-.15):place(A[k][0],(x,y,.9),a);cnt[k]=cnt.get(k,0)+1
            for _ in range(700):
                y=r.uniform(-38,L-8);u=r.uniform(a0+3.5,b0-3.5);k=('q0','q1','q2')[int(r.integers(3))];a=-an(y)+(0 if r.random()<.6 else math.pi/2);x=cx(y)+sg*u
                if fits(x,y,A[k][1],.15,a,gap=0.):place(A[k][0],(x,y,.88),a);cnt[k]=cnt.get(k,0)+1
    for sg in(-1,1):
        LG=(24.,76.,128.) if sg<0 else (43.,92.,150.)
        for y in LG:
            if True:yy=y+(7 if sg>0 else 0);place(A['lang'][0],(cx(yy)+sg*(canal+QW-1.2),yy,.9),-an(yy)+(-math.pi/2 if sg>0 else math.pi/2))
        y=-36.+3*sg;W3=[willowdata(6.4,170+i,300) for i in range(3)] if sg<0 else W3            # 唯柳色夹道: willows all along both banks, their tresses over the water
        while y<L-4:
            if min(abs(y-b) for b in YB)>4.6 and abs(y-SC)>5. and not any(abs(y-(q+(7 if sg>0 else 0)))<5.2 for q in LG):place(W3[int(r.integers(3))],(cx(y)+sg*(canal+.85),y,.9),r.uniform(0,6),r.uniform(.72,1.05))
            y+=r.uniform(6.2,10.5)
        for y in(-9.,18.,41.,71.,97.,120.,144.):                                             # steps down to the water
            yy=y+(4 if sg>0 else 0)
            for j in range(6):G.box((cx(yy+j*.34)+sg*(canal-.55),yy+j*.34,.80-j*.19),(1.15,.40,.20),-an(yy))
    fill=None
    for _ in range(7000):                                                                    # trees and yards take what is left
        x,y=r.uniform(-half-20,half+20),r.uniform(-40,L-6);q=r.random()
        if q<.10:
            if fits(x,y,2.7,2.4,0.):place(DY[int(r.integers(2))],(x,y,.9),r.choice([0,math.pi/2]))
        elif q<.26:
            if fits(x,y,2.3,1.9,0.):place(GA[int(r.integers(2))],(x,y,.9),r.normal(0,.1))
        else:
            t=(CD,EL,PD,BA,WD)[int(r.choice(5,p=[.25,.27,.14,.16,.18]))]
            if fits(x,y,.7,.7,0.,gap=0.):place(t[int(r.integers(len(t)))],(x,y,.9),r.uniform(0,6),r.uniform(.65,1.1))
    for y,o,i,a in((-6.,-2.9,0,.05),(14.5,2.6,1,-.1),(21.,-3.2,0,.0),(28.,3.1,0,.08),(44.,-2.8,1,.1),(47.,2.7,0,-.05),(70.,3.,0,0.),(86.,-3.,0,.1),(SC,16.,0,1.57),(SC+.6,38.,1,1.5)):place(BO[i],(cx(y)+o,y,.02),math.pi/2-an(y)+a if o<10 else a-1.57)
    G.done(STONE);E_.done(GROUND)
    for y in YB:bridge_(cx(y),y,-an(y),span=canal*1.75,rise=(2.5,2.1,2.7,2.3)[YB.index(y)])
    print('TOWN',sum(cnt.values()),cnt,flush=True);return cx,A,PD,WD
