"""偷月光, 19.43-27.05 s. Outside, night: hemp paper on a lattice, the shadow of a pear bough on it. A damp spot, a swelling, a small tear;
the lens follows the light in and down on to an open book, and stays there while the years turn the pages."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py'),encoding='utf-8').read())
N=195;HX,HZ=.045,1.36                                      # the hole: x, z on the paper (y = 0)
SUN=Vector((-.16,.80,-.62)).normalized();LEN=.905          # way of the moonlight; where it meets the page
HIT=Vector((HX,0,HZ))+SUN*LEN;TOP=HIT.z
# ---- paper
m=M('paper');x,y,z=m.xyz();f1=m.noise(34,(1,1,.16),7,dist=1.2);f2=m.noise(34,(.16,1,1),7,dist=1.2,loc=(3,0,1));cl=m.noise(5.,d=5);fib=m.mt('MAXIMUM',m.step(f1,.55,.74),m.step(f2,.56,.75));st=m.step(m.noise(1.7,d=4,loc=(5,2,0)),.52,.74)
c=m.mix(m.mul(fib,.55),(.66,.62,.53),(.86,.83,.74));c=m.mix(m.mul(st,.30),c,(.50,.42,.30));c=m.mix(m.mul(m.step(cl,.4,.7),.25),c,(.58,.55,.48))
dx=m.sub(x,HX);dz=m.sub(z,HZ);rd=m.mt('SQRT',m.add(m.mul(dx,dx),m.mul(dz,dz)));wob=m.mul(m.sub(m.noise(42,d=6,loc=(1,1,1)),.5),.020);wob2=m.mul(m.sub(m.noise(120,d=5),.5),.0075)
wet=m.sub(1.,m.step(m.add(rd,wob),m.sub(m.val('WET'),.003),m.add(m.val('WET2'),.0015)));rim=m.mul(m.step(m.add(rd,wob),m.sub(m.val('WET3'),.005),m.val('WET4')),wet)
c=m.mix(m.mul(wet,.62),c,(.30,.27,.21));c=m.mix(m.mul(rim,.35),c,(.22,.19,.14))
h=m.add(m.mul(fib,.5),m.add(f1,m.mul(cl,1.5)));nor=m.bump(h,.5,.0009)
df=m.n('BsdfDiffuse',{'Color':c,'Normal':nor}).outputs[0];tr=m.n('BsdfTranslucent',{'Color':m.mix(.6,c,(.95,.93,.86)),'Normal':nor}).outputs[0];gl=m.n('BsdfGlossy',{'Color':(.6,.65,.7),'Roughness':.32,'Normal':nor}).outputs[0]
sh=m.mixsh(m.add(.42,m.mul(wet,.22)),df,tr);sh=m.mixsh(m.mul(wet,.025),sh,gl);edge=m.add(rd,m.add(m.mul(wob,.45),wob2));hole=m.step(m.sub(edge,m.val('HOLE',-.02)),-.0002,.0002);lip=m.sub(1.,m.step(m.sub(edge,m.val('HOLE2',-.02)),0.,.0022))
sh=m.mixsh(m.mul(lip,.55),sh,m.n('BsdfTranslucent',{'Color':(1.,.98,.92)}).outputs[0]);PAPER=m.out(m.mixsh(hole,m.n('BsdfTransparent').outputs[0],sh))
# ---- lattice: upright bars with three pairs of cross bars, bevelled, old
oak=wood('lattice',(.014,.0095,.008),(.056,.037,.028),2,22,.5,.7,(.072,.054,.043));oakh=wood('latticeh',(.012,.0085,.0075),(.044,.028,.021),0,16,.5,.7,(.072,.054,.043));CX,X0,X1,Z0,Z1=.090,-.99,.99,.86,2.02
B,H=Bag(),Bag();xs=np.arange(X0,X1+.001,CX)
for q in xs:B.box((q,-.020,(Z0+Z1)/2),(.0145,.030,Z1-Z0))
ZS=[.93,1.03,1.315-.014,1.425,1.70,1.80,1.95]
for q in ZS:H.box((0,-.021,q),(X1-X0,.026,.0135))
for q in(X0-.035,0,X1+.035):B.box((q,-.022,(Z0+Z1)/2),(.062,.052,Z1-Z0+.1))
for q in(Z0-.03,Z1+.03):H.box((0,-.022,q),(X1-X0+.12,.058,.066))
bevel(B.done(oak),.0022,3);bevel(H.done(oakh),.0022,3)
gx=np.linspace(X0,X1,397);gz=np.linspace(Z0,Z1,233);GX,GZ=np.meshgrid(gx,gz,indexing='ij');cell=np.abs(np.sin(np.pi*(GX-X0)/CX))**.6;zz=np.sort(np.array([Z0]+ZS+[Z1]));k=np.clip(np.searchsorted(zz,GZ)-1,0,len(zz)-2);cz=np.sin(np.pi*np.clip((GZ-zz[k])/(zz[k+1]-zz[k]),0,1))**.6;r1=np.random.default_rng(3);amp=r1.normal(.0010,.0011,(60,12))[np.clip(((GX-X0)/CX).astype(int),0,59),k];GY=amp*cell*cz+.0006*fb(GX*9+GZ*13,4,4)*cell*cz
PO=gridmesh(np.stack([GX,GY,GZ],-1),PAPER);PV=np.stack([GX,GY,GZ],-1).reshape(-1,3)
# ---- the room: only what the moon touches. lime wall, floor boards, a desk
lime=plain('lime',(.36,.36,.34),(.55,.54,.50),1.6,.9,.5,.004);desk=wood('desk',(.028,.015,.010),(.120,.066,.040),0,7,.34,.5,(.17,.105,.068));B=Bag()
for a,b in(((-2.4,-.03,1.0),(2.72,.10,4.)),((2.4,-.03,1.0),(2.72,.10,4.)),((0,-.03,.36),(2.1,.10,.86)),((0,-.03,2.62),(2.1,.10,1.05)),((0,3.4,1.2),(6.,.1,4.)),((-2.6,1.7,1.2),(.1,3.6,4.)),((2.6,1.7,1.2),(.1,3.6,4.)),((0,1.7,3.05),(6,3.8,.1))):B.box(a,b)
B.done(lime);DZ=TOP-.0205
B=Bag();[B.box((-.12,.70+i*.196,DZ-.021),(1.66,.1945,.042)) for i in range(-1,3)];bevel(B.done(desk),.003,3);B=Bag();[B.box((-.12+sx*.72,.80+sy*.27,(DZ-.04)/2),(.06,.06,DZ-.04)) for sx in(-1,1) for sy in(-1,1)];B.done(desk);B=Bag();B.box((0,1.7,-.02),(6,4,.04));B.done(wood('floor',(.02,.012,.009),(.07,.042,.03),0,4,.5,.4))
# ---- the book: two curved heaps of leaves, printed; loose pages that turn
exec(open(os.path.join(here,'zhi.py'),encoding='utf-8').read())
def pagemat(name,png,back='ye3.png',seed=0.):m=M(name);return m.out(oldpage(m,png,None,back,True,seed))
def leafmat(name,pl,pr,seed=0.):
    m=M(name);u,v,_=m.n('SeparateXYZ',{0:m.co('UV')}).outputs;bf=m.n('NewGeometry').outputs['Backfacing'];uL=m.n('CombineXYZ',{0:m.sub(1.,u),1:v}).outputs[0];return m.out(m.mixsh(bf,oldpage(m,pr,None,pl,False,seed),oldpage(m,pl,uL,pr,False,seed)))
YE=[pagemat(f'ye{i}',f'ye{i}.png','ye3.png' if i!=3 else 'ye1.png',i*3.1) for i in range(4)];PW_,PH_=.142,.208;BY=HIT.y-.050;BX=HIT.x-.059;NP=40    # so that the light falls on 月出皎兮 (first full column of the left page)
def curve(phi,bend,s=None):
    """a page as a bent strip: leaves the spine at angle phi, bends by `bend` along its width; returns x,z along it"""
    s=np.linspace(0,1,NP);a=phi+bend*np.sin(np.pi*np.clip(s*1.02,0,1))*(.6)-bend*.35*s;ds=PW_/(NP-1);return np.concatenate([[0],np.cumsum(np.cos((a[1:]+a[:-1])/2))*ds]),np.concatenate([[0],np.cumsum(np.sin((a[1:]+a[:-1])/2))*ds])
def rest(sg,h):
    s=np.linspace(0,1,NP);z=h*(1-np.exp(-s*9))*(1-.10*s)+.0035*np.sin(np.pi*s);return sg*s*PW_*.992,z-.002
NVP=44;CK=[0.,1.]
def pagegrid(x,z,sk=0.):
    v=np.linspace(-.5,.5,NVP);return np.stack([np.broadcast_to(x[:,None],(NP,NVP)),BY+v[None]*PH_+sk*np.sin(np.pi*np.linspace(0,1,NP))[:,None]*v[None],DZ+.004+z[:,None]+cockle(np.linspace(0,1,NP)[:,None],v[None],CK[0],CK[1])],-1)+np.array([BX+PW_*.5+.035,0,0])
def uvp(left):s=np.linspace(0,1,NP);v=np.linspace(0,1,NVP);U,Vv=np.meshgrid(1-s if left else s,v,indexing='ij');return np.stack([U,Vv],-1)
hl,hr=.0145,.0155;x,z=rest(-1,hl);gridmesh(pagegrid(x,z),YE[0],uvp(True));x,z=rest(1,hr);gridmesh(pagegrid(x,z),YE[2],uvp(False))
B=Bag()                                                     # the edges of the leaves underneath
for sg,h_ in((-1,hl),(1,hr)):
    for i in range(17):                                   # every leaf its own edge: a little shorter, longer, lifted
        x,z=rest(sg,h_*(i+.35)/17.9-.0003);q_=np.random.default_rng(i*2+(sg>0));CK[:]=[0.,.90+.05*i/17];P=pagegrid(x*(1+q_.normal(0,.0045)),z);P[...,1]=BY+(P[...,1]-BY)*(1+q_.normal(0,.0022))+q_.normal(0,.0003);B.grid(P)
CK[:]=[0.,1.]
B.done(plain('leaves',(.27,.205,.120),(.50,.41,.27),45,.95,.4,.0006),True);B=Bag();B.box((BX+PW_*.5+.035,BY,DZ+.0012),(PW_*2+.012,PH_+.010,.0024));bevel(B.done(plain('cover',(.030,.040,.050),(.062,.076,.088),90,.8,.4,.0006)),.001,2)
TURN=[(4.95,.95,0,1),(5.60,.90,3,2),(6.22,.90,1,2)];TP=[]      # start, length, print on the left side, print on the right side
for i,(t0,l,p,q) in enumerate(TURN):TP.append((gridmesh(pagegrid(*rest(-1,hl+.0004*(3-i))),leafmat(f'leaf{i}',f'ye{p}.png',f'ye{q}.png'),uvp(False)),t0,l))
def turn(o,t0,l,t,i):
    """old thread-bound books open from the right: a leaf goes from the left heap over to the right one"""
    u=e(t0,t0+l,t)
    if u<=0:x,z=rest(-1,hl+.0004*(3-i));P=pagegrid(x,z)
    elif u>=1:x,z=rest(1,hr+.0005*(i+1));P=pagegrid(x,z)
    else:
        phi=math.pi*(.96-.92*u);b=1.5*math.sin(math.pi*u)*(1 if u<.62 else 1-(u-.62)/.38*1.5);x,z=curve(phi,b);z=z+hr*.9;w=ss(0,.10,u)*(1-ss(.90,1,u));x0,z0=rest(-1 if u<.5 else 1,hr);x=x*w+x0*(1-w);z=np.maximum(z*w+z0*(1-w),.012*np.minimum(1,np.linspace(0,6,NP)));P=pagegrid(x,z,.02*math.sin(math.pi*u))
    setco(o,P)
# ---- what else lies there: an inkstone worn hollow, a brush, two more books
m=M('duan');x,y,z=m.xyz();t=m.noise(18,d=9);t2=m.noise(70,d=6);ve=m.noise(11,(1,.25,1),7,dist=1.6);c=m.ramp(m.add(m.mul(t,.55),m.mul(t2,.45)),(.33,(.030,.026,.027)),(.52,(.060,.051,.051)),(.68,(.105,.090,.086)));c=m.mix(m.mul(m.step(ve,.56,.60),.45),c,(.125,.105,.090));ux=m.mul(m.sub(x,BX-.17),1/.052);uy=m.mul(m.sub(y,BY-.01),1/.075);ra=m.mt('SQRT',m.add(m.mul(ux,ux),m.mul(uy,uy)));ik=m.sub(1.,m.step(m.add(ra,m.mul(m.sub(m.noise(30,d=6),.5),.30)),.44,.66));c=m.mix(m.mul(ik,.94),c,(.007,.007,.009));SLM=m.out(m.bsdf(c,m.sub(.56,m.mul(ik,.36)),m.bump(m.add(t2,m.mul(t,.6)),m.sub(.5,m.mul(ik,.35)),.0007),.42))
B=Bag();na=160;a=np.linspace(0,math.tau,na,endpoint=False);cs=np.sign(np.cos(a))*np.abs(np.cos(a))**.72;sn=np.sign(np.sin(a))*np.abs(np.sin(a))**.72;pr=prof([(.0,.0118),(.25,.0120),(.48,.0128),(.66,.0160),(.755,.0212),(.80,.0238),(.835,.0236),(.86,.0222),(.885,.0222),(.905,.0238),(.94,.0248),(.975,.0236),(1.,.0205),(1.012,.012),(.995,.002),(.96,.0)],5);P=np.stack([np.stack([.052*r_*cs,.075*r_*sn,0*a+z_-(.0062*np.exp(-((r_*sn-.60)**2/.10+(r_*cs)**2/.22)) if r_<.80 else 0)+(.0006*np.sin(a*26)*np.exp(-((r_-.872)/.016)**2))],-1) for r_,z_ in pr],1);B.grid(P+np.array([BX-.17,BY-.01,DZ]),True);B.done(SLM,True)
bam=wood('bamboo',(.12,.065,.026),(.30,.180,.080),0,14,.35,.15);B=Bag();p0=np.array([BX-.245,BY-.135,DZ+.0052]);p1=np.array([BX-.085,BY-.128,DZ+.0052]);B.tube([p0,p0*.5+p1*.5,p1],.0046,18,True);B.done(bam,True);B=Bag();k_=np.linspace(0,1,14);B.tube(p1+np.stack([.034*k_,.002*k_,-.0006*k_],1),.0052*np.sqrt(np.clip(1-k_**2.2,0,1))*(1+.22*np.sin(np.pi*k_))+.0002,18,True);B.done(plain('hair',(.020,.016,.013),(.075,.060,.046),200,.6,.5,.0004),True)
B=Bag();ed=Bag();th_=Bag();r2=np.random.default_rng(9);NBK=4                                  # thread-bound books: soft corners, four stitches, a title slip on the top one
def turned(q,c_,yw):q=np.asarray(q,float);ca,sa=math.cos(yw),math.sin(yw);return np.stack([c_[0]+q[...,0]*ca-q[...,1]*sa,c_[1]+q[...,0]*sa+q[...,1]*ca,c_[2]+q[...,2]],-1)
for i in range(NBK):
    c_=np.array([BX+.40+r2.normal(0,.006),BY-.005+r2.normal(0,.006),DZ+.010+i*.0186]);yw=r2.normal(.05,.05)
    for j in range(9):ed.box(c_+(0,0,(j-4)*.0018),(.1455+r2.normal(0,.0006),.2095+r2.normal(0,.0006),.0016),yw)
    for sg in(-1,1):B.box(c_+(0,0,sg*.0086),(.149,.213,.0011),yw)
    for sg in(-1,1):th_.tube(turned([(.0615,-.1066,sg*.0094),(.0615,.1066,sg*.0094)],c_,yw),.00045,6)
    for v_ in(-.088,-.032,.032,.088):th_.tube(turned([(.0615,v_,.0094),(.0752,v_,.0094),(.0756,v_,0),(.0752,v_,-.0094),(.0615,v_,-.0094)],c_,yw),.00045,6)
    if i==NBK-1:tc_,ty_=c_,yw
cv=M('cloth');u_,v_2,_=cv.xyz();wv=cv.mt('MAXIMUM',cv.mt('SINE',cv.mul(u_,5200.)),cv.mt('SINE',cv.mul(v_2,5200.)));t=cv.noise(8,d=7);wr=cv.step(cv.noise(14,d=8,loc=(2,1,0)),.56,.70);c=cv.ramp(t,(.35,(.024,.036,.050)),(.65,(.050,.068,.086)));c=cv.mix(cv.mul(wr,.45),c,(.115,.128,.135));CLM=cv.out(cv.bsdf(c,.86,cv.bump(cv.add(cv.mul(wv,.5),t),.35,.0003),.15,**{'Sheen Weight':.2}));bevel(B.done(CLM),.0006,2);ed.done(plain('leaves2',(.26,.20,.120),(.47,.385,.255),70,.9,.3,.0004));th_.done(plain('thread',(.45,.42,.36),(.62,.58,.50),300,.8,.1),True)
tm=M('slip');g_=tm.img('tiqian.png');TMt=tm.out(tm.bsdf(tm.mix(tm.mul(tm.noise(30,d=6),.35),g_.outputs[0],(.42,.36,.26)),.85));w2,h2=.0125,.068;mesh(turned([(-.060-w2,.030-h2,.00925),(-.060+w2,.030-h2,.00925),(-.060+w2,.030+h2,.00925),(-.060-w2,.030+h2,.00925)],tc_,ty_),[(0,1,2,3)],TMt,uv=[(0,0),(1,0),(1,1),(0,1)])
# ---- outside: a pear bough between moon and window; its shadow is the picture on the paper
tw=plain('twig',(.02,.018,.016),(.06,.05,.045),30);B=Bag();fl=Bag();r3=np.random.default_rng(11);UP=-SUN*1.15
def bough(p,d,l,r0,lv):
    n=12;P=[np.array(p,float)];d=np.array(d,float)
    for i in range(n):d=d+r3.normal(0,.13,3)*(1,.3,1);d/=np.linalg.norm(d);P.append(P[-1]+d*l/n)
    P=np.array(P);B.tube(P,np.linspace(r0,r0*.35,n+1),8)
    for i in range(3,n+1):
        if lv<2 and r3.random()<.55:bough(P[i],d+r3.normal(0,.9,3)*(1,.3,1),l*r3.uniform(.28,.5),r0*.45,lv+1)
        if lv>=1 and r3.random()<.55:
            for _ in range(r3.integers(1,4)):
                c_=P[i]+r3.normal(0,.016,3);ax=r3.normal(0,1,3);ax/=np.linalg.norm(ax);u=np.cross(ax,[.3,.2,.9]);u/=np.linalg.norm(u);v=np.cross(ax,u);s_=r3.uniform(.011,.016)
                for j in range(5):a0=j*math.tau/5;ca,sa=math.cos(a0),math.sin(a0);w_=u*ca+v*sa;q=-u*sa+v*ca;fl.add([c_+(w_*r_+q*g_)*s_+ax*s_*.2*r_ for r_,g_ in((.05,0),(.28,.20),(.62,.36),(.90,.27),(1.,0),(.90,-.27),(.62,-.36),(.28,-.20))],[tuple(range(8))])
o0=np.array([-.95,-.9,2.35]);bough(o0,(1,0,-.12),1.5,.012,0);bough(o0+(.3,.1,.35),(1,0,-.38),1.1,.009,0);bough(o0+(1.75,.05,.45),(-.7,0,-.30),.8,.008,0)
TW=B.done(tw,True);FL=fl.done(plain('fl',(.7,.72,.7),(.9,.9,.88),10,**{}));PIV=Vector(o0)
for o in(TW,FL):o.visible_camera=False;o.data.transform(__import__('mathutils').Matrix.Translation(-PIV));o.location=PIV
# things that fall past the hole through ten years: petals, leaves, snow. Only their shadows are seen.
def flake(n,s_,sd,squash=.6):
    r=np.random.default_rng(sd);out=[]
    for i in range(n):
        a=np.linspace(0,math.tau,9,endpoint=False);rr=s_*r.uniform(.6,1.2)*(1+.25*np.sin(a*2+r.uniform(0,6)));B=Bag();B.add(np.stack([rr*np.cos(a),.0*a,rr*squash*np.sin(a)],1),[tuple(range(9))]);o=B.done(tw);o.visible_camera=False;out.append((o,r.uniform(-.05,.05),r.uniform(0,1),r.uniform(0,6.3),r.uniform(.8,1.3)))
    return out
FALLS=[(4.6,5.75,flake(7,.006,1),.35),(5.5,6.6,flake(6,.011,2,.45),.30),(6.35,8.2,flake(26,.0026,3,.9),.22)]
# ---- light
moon=light('SUN',(0,-3,4),(0,-3,4),3.1,(.70,.84,1.),.0085,'moon');moon.rotation_euler=SUN.to_track_quat('-Z','Y').to_euler();moon.data.use_shadow=True
world((.020,.034,.058),(.034,.052,.078),1.6)
fill=light('AREA',(.5,-1.8,1.9),(0,0,1.4),1.5,(.55,.70,1.),1.6,'fill');wp=light('AREA',(0,.06,1.45),(0,3.,1.40),12.,(.42,.60,.95),1.3,'winglow');wp.data.size=1.7;wp.visible_camera=False
spot=light('SPOT',tuple(Vector((HX,0,HZ))+SUN*.004),tuple(HIT),0.,(.74,.87,1.),.004,'coinlight',spot_size=.0425,spot_blend=.05);bounce=light('POINT',tuple(HIT+Vector((0,-.01,.05))),None,.0,(.80,.86,.92),.03,'coin')
# the beam itself: thin air with dust in it
bm=M('beam');X=bm.xyz();lw=bm.n('LayerWeight',{0:.5}).outputs['Facing'];dust=bm.noise(16,(1,1,1),5);beam=bm.mul(bm.mul(bm.mt('POWER',bm.sub(1.,lw),3.2),bm.val('B',0.)),bm.add(.55,bm.mul(dust,.9)));BEAM=bm.out(bm.n('AddShader',{0:bm.n('BsdfTransparent').outputs[0],1:bm.n('Emission',{0:(.62,.78,1.),1:beam}).outputs[0]}).outputs[0])
uu=np.array(SUN.cross(Vector((0,0,1))).normalized());vv=np.array(Vector(uu).cross(SUN).normalized());a=np.linspace(0,math.tau,65);d_=np.linspace(.002,LEN,30);bo=gridmesh(np.stack([np.array([HX,0,HZ])+np.array(SUN)*q+(uu*np.cos(a)[:,None]+vv*np.sin(a)[:,None])*(.0165+.004*q) for q in d_],1),BEAM);bo.visible_shadow=False;bo.visible_diffuse=False
mot=glowm('mote',(.80,.90,1.),1.);B=Bag();B.lathe([(0,-1),(.6,-.7),(1,0),(.6,.7),(0,1)],(0,0,0),8);m0=B.done(mot,True);MO=[]
for i in range(150):o=link(bpy.data.objects.new('mt',m0.data));o.visible_shadow=False;MO.append((o,R.uniform(.03,LEN-.03),R.uniform(0,6.28),math.sqrt(R.random())*.0165,R.uniform(.00018,.00055),R.uniform(.5,1.5)))
m0.hide_render=True
# ---- the move: in front of the paper, through the tear, down the beam, over the page
H=Vector((HX,0,HZ));up=lambda q,k:tuple(H+SUN*q+Vector((0,0,k)));T_=tuple(HIT+Vector((.004,.004,0)))
al=lambda d,ahead=.5:(*(H+SUN*d),*(H+SUN*(d+ahead)))
K=[(0.,.42,-1.05,1.50, .12,0,1.44, 38,1.08,2.0),(1.2,.26,-.64,1.47, .065,.05,1.375, 42,.68,2.0),(2.2,.115,-.30,1.50, HX,.08,1.31, 44,.33,2.6),(2.85,*al(-.135),38,.14,3.6),(3.35,*al(-.045),34,.20,3.6),(3.85,*al(.07),32,.70,3.4),(4.7,*(H+SUN*.27+Vector((0,-.01,.035))),*T_,34,.66,3.2),(5.9,*(H+SUN*.46+Vector((-.01,-.03,.07))),*T_,37,.47,3.8),(7.7,*(H+SUN*.52+Vector((-.015,-.05,.085))),T_[0]+.004,T_[1]-.004,T_[2],39,.41,3.8)]
camera(K,N,sm=.17,shutter=.4)
def setup(f):
    t=f/24;w=.004+.030*e(.75,2.35,t)**.8;w=-.02 if t<.7 else w
    for k_,q in(('WET',w),('WET2',w),('WET3',w),('WET4',w)):V_(PAPER,k_).default_value=q
    h=-.02+.0215*e(2.18,2.30,t)+.0150*e(2.26,2.95,t)
    if t<2.18:h=-.02
    for k_ in('HOLE','HOLE2'):V_(PAPER,k_).default_value=h
    push=.0105*e(1.55,2.22,t)*(1-.55*e(2.2,2.7,t))+.0012*math.sin(t*9)*e(1.6,1.9,t)*(1-e(2.1,2.3,t));d2=(PV[:,0]-HX)**2+(PV[:,2]-HZ)**2;q=PV.copy();q[:,1]-=push*np.exp(-d2/(2*.0135**2))*np.clip(1-d2/.0021,0,1);setco(PO,q)
    V_(BEAM,'B').default_value=(.16*e(2.25,3.1,t))*(1-.85*e(2.9,3.2,t)*(1-e(3.9,4.8,t)));bounce.data.energy=.10*e(2.3,3.1,t);spot.data.energy=118.*e(2.2,2.9,t)
    for o in(TW,FL):o.rotation_euler=(.010*math.sin(t*1.3),.016*math.sin(t*1.05+.6)+.006*math.sin(t*2.7),.010*math.sin(t*.8))
    for i,(o,t0,l) in enumerate(TP):turn(o,t0,l,t,i)
    for a0,a1,L_,v in FALLS:
        for o,dx_,ph,q_,k_ in L_:
            u=(t-a0)/(a1-a0);c_=H+SUN*.30;z_=(.16-(u+ph*.9-.45)*.36*k_)*.33;o.location=c_+Vector(((dx_+.012*math.sin(t*3+q_))*.33,0,z_));o.scale=(.36,)*3;o.rotation_euler=(t*2*k_+q_,t*1.4+q_,0);o.hide_render=not 0<=u<=1.35
    for o,d,a0,r_,s_,k_ in MO:
        d1=(d+.012*t*k_)%LEN;a1=a0+.25*t*k_;p=H+SUN*d1+Vector(uu*math.cos(a1)*r_+vv*math.sin(a1)*r_);p.z-=.004*math.sin(t*k_+a0);o.location=p;o.scale=(s_*e(2.4,3.2,t)+1e-6,)*3
run(setup,expo=1.25,glare=.18)
