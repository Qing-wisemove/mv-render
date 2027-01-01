"""c12 · 62.2-67.3 s. From the bank. A covered boat is already leaving, a lamp inside, the bent neck and the shoulder of a pipa in the light, all of it, and whoever holds it, behind one length of plain gauze.
Willow tresses of the bank still lie on the hood; the boat goes on, they are drawn along the bamboo, bend, and on the word 离 the last leaves slip off the end hoop: the boat goes forward, the willow swings back, and grey water opens between them.
The tresses are chains worked out with gravity, air and friction on the moving hood."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read());FOG=(.050,.070,.083);FK,FLOW,FH=.0105,1.4,3.0;exec(open(d_+'/ye.py',encoding='utf-8').read());N=128
YAW=math.radians(23.);HD=np.array([math.cos(YAW),math.sin(YAW),0]);SD=np.array([-math.sin(YAW),math.cos(YAW),0]);V0=.50;C0=np.array([.62,.55,0.])
bpos=lambda t:C0+HD*(V0*t);bob=lambda t:.012*math.sin(t*1.5+.4)
# ---- the boat: 5.6 m, dark wet planks; hood of split bamboo on hoops, 2.6 m long, just high enough to sit under
wet=lambda *a,**k:plain(*a,fog=(FOG,FK*.6,FLOW,FH),**k)
hullm=wood('hull',(.020,.017,.015),(.088,.068,.052),0,5,.30,.8,(.150,.122,.095),fog=(FOG,FK*.6,FLOW,FH));HX0,HX1,HWD,HTOP=-1.35,1.25,.66,1.27
hb=lambda u:.70*np.clip(1-np.abs(u)**2.7,0,1)**.72;she=lambda u:.27+np.where(u<0,.24,.36)*np.abs(u)**2.6;B=Bag();u=np.linspace(-.955,.965,80)
for sg in(-1,1):
    for k in range(4):                                       # strakes, each lapping the one below
        q=np.linspace(k/4,(k+1)/4+.03,5);U,Q=np.meshgrid(u,q,indexing='ij');b=hb(U)*(1-.42*Q**1.8)+.010*(1-(Q*4-k));z=she(U)*(1-Q)-.24*Q*(1-np.abs(U)**3);B.grid(np.stack([U*2.8,sg*b,z],-1))
    B.tube(np.stack([u*2.82,sg*(hb(u)+.012),she(u)+.012],1),.024,10)
for ue in(-.955,.965):                                       # the ends are closed with a board
    q=np.linspace(0,1.0,12);b=hb(np.array(ue))*(1-.42*q**1.8)+.004;z=she(np.array(ue))*(1-q)-.24*q*(1-abs(ue)**3)+.0;B.add([(ue*2.8,b_,z_) for b_,z_ in zip(b,z)]+[(ue*2.8,-b_,z_) for b_,z_ in zip(b[::-1],z[::-1])],[tuple(range(24))])
B.tube([(-2.12,.16,.60),(-2.62,.20,.475),(-3.25,.25,.20),(-3.70,.29,-.04)],np.array([.015,.019,.021,.018]),10);B.tube([(-3.55,.28,.04),(-3.9,.31,-.14),(-4.4,.35,-.38)],np.array([.024,.050,.040]),10)          # the sculling oar, shipped over the stern
for x in(-2.60,2.60):B.box((x,0,float(she(np.array(x/2.8)))-.012),(.09,.36 if x<0 else .28,.045))
B.box((0,0,.055),(3.0,.94,.030));HO=B.done(hullm,True);BOAT=[HO]
m=M('weave');U_,V_2,_=m.n('SeparateXYZ',{0:m.co('UV')}).outputs;pu,pv=m.mul(U_,2.6/.021),m.mul(V_2,2.75/.021);par=m.mt('MODULO',m.add(m.mt('FLOOR',pu),m.mt('FLOOR',pv)),2.);fu,fv=m.mt('FRACT',pu),m.mt('FRACT',pv);su=m.mt('SINE',m.mul(fu,math.pi));sv=m.mt('SINE',m.mul(fv,math.pi))
over=m.add(m.mul(par,m.mul(su,m.add(.55,m.mul(sv,.45)))),m.mul(m.sub(1.,par),m.mul(sv,m.add(.55,m.mul(su,.45)))));age=m.noise(2.2,d=7);fine=m.noise(60,d=5);c=m.ramp(m.add(m.mul(age,.5),m.add(m.mul(over,.28),m.mul(fine,.22))),(.30,(.012,.011,.010)),(.55,(.052,.045,.037)),(.75,(.120,.104,.082)));wv=m.step(over,.02,.16)
s=m.bsdf(m.mix(wv,(.002,.002,.002),c),m.sub(.62,m.mul(age,.22)),m.bump(m.add(over,m.mul(fine,.25)),.85,.004),.42);HOODM=m.out(hazed(m,s,FK*.6))
def arch(a,k=0.):r=1+k;return HWD*np.cos(a)*r*np.where(np.abs(np.cos(a))>0,1,1),.30+(HTOP-.30)*np.sin(a)**.86*r
A=np.linspace(.0,math.pi,60);xs=np.linspace(HX0,HX1,50);XX,AA=np.meshgrid(xs,A,indexing='ij');yy,zz=arch(np.clip(AA,1e-4,math.pi-1e-4));sag=.012*np.sin((XX-HX0)/.65*math.pi)**2;g_=np.stack([XX,yy*(1-sag),zz-sag*1.0],-1)
BOAT.append(gridmesh(g_,HOODM,np.stack(np.meshgrid(np.linspace(0,1,50),np.linspace(0,1,60),indexing='ij'),-1)));inn=wood('inner',(.040,.026,.014),(.15,.10,.055),0,18,.6,.6);BOAT.append(gridmesh(g_*np.array([1,.972,.985])+np.array([0,0,.002]),inn,np.stack(np.meshgrid(np.linspace(0,1,50),np.linspace(0,1,60),indexing='ij'),-1)))
B=Bag();bam=wood('hoop',(.030,.021,.012),(.12,.088,.050),0,12,.38,.4,fog=(FOG,FK*.6,FLOW,FH));a=np.linspace(1e-4,math.pi-1e-4,60)
for x in(HX0,HX0+.055,-.70,-.05,.60,HX1):y_,z_=arch(a,.022);B.tube(np.stack([0*a+x,y_,z_],1),.016 if x not in(HX0+.055,) else .011,9)
for q in(.55,1.05,math.pi/2,2.10,2.6):y_,z_=arch(np.array([q]),.030);B.tube([(HX0-.02,float(y_[0]),float(z_[0])),(HX1+.02,float(y_[0]),float(z_[0]))],.0105,8)
BOAT.append(B.done(bam,True))
# ---- inside: a small oil lamp on a bracket, the pipa, a gauze over half the mouth: whoever plays sits close behind it, inside the line of sight along its edge, so that nothing of the person can ever be seen past it
KP=.76;P0=np.array([-1.195,.180,.31]);ax_=np.array([.03,-.60,.80]);ax_/=np.linalg.norm(ax_);nr=np.array([-1.,-.04,.05]);nr-=ax_*nr.dot(ax_);nr/=np.linalg.norm(nr);sd=np.cross(nr,ax_);pp=lambda l,s_,h:P0+(ax_*l+sd*s_+nr*h)*KP
face=wood('tong',(.20,.125,.060),(.46,.31,.165),1,9,.42,.3);dark=wood('zitan',(.020,.010,.007),(.085,.040,.024),1,14,.30,.3);ivory=plain('ivory',(.52,.46,.34),(.74,.68,.54),30,.4,.2);L_=np.linspace(0,1,44);wdt=lambda q:.150*np.sin(np.pi*np.clip(q*.80+.14,0,1)**.92)**.8*(1-ss(.50,1.0,q)*.86)+.017*ss(.4,1.,q)
B=Bag();q_=np.linspace(-1,1,17);B.grid(np.stack([[pp(l*.70,s_*wdt(l),.020+.004*(1-s_*s_)) for s_ in q_] for l in L_]));pf=B.done(face,True);BOAT.append(pf)
B=Bag();B.grid(np.stack([[pp(l*.70,s_*wdt(l),.020-.040*(1-s_**4)**.5*(1-.45*l)) for s_ in q_] for l in L_]));t_=np.linspace(0,1,14);hd_=[pp(.70,0,.004)*(1-0)+(ax_*(.150*math.sin(k*1.35))-nr*(.120*k*k))*KP for k in t_];B.tube(hd_,np.linspace(.0150,.0100,14),10)     # the head bends sharply back
for i in range(4):c_=hd_[3+i*3];sg=-1 if i%2 else 1;B.tube([c_-sd*sg*.010,c_+sd*sg*.024,c_+sd*sg*.050],np.array([.0036,.0046,.0074]),9)
B.tube([pp(.105,-.045,.030),pp(.105,.045,.030)],.0065,8);BOAT.append(B.done(dark,True));B=Bag()
for i in range(4):B.tube([pp(.52+.042*i,-.024,.026),pp(.52+.042*i,.024,.026)],.0055,7)
BOAT.append(B.done(ivory,True));B=Bag()
for i in range(4):B.tube([pp(.105,-.027+.018*i,.037),pp(.700,-.012+.008*i,.030)],.0011,5)
BOAT.append(B.done(ivory));dish=plain('dish',(.012,.010,.009),(.034,.028,.023),20,.45,.3);B=Bag();B.lathe(prof([(0,0),(.05,0),(.058,.012),(.040,.020),(.012,.024),(.012,.060),(.050,.075),(.054,.086),(.046,.084),(0,.078)],5),(.66,.36,.60),30);B.box((.66,.47,.585),(.13,.26,.014));BOAT.append(B.done(dish,True))
fl=glowm('flame',(1.,.52,.18),26.);B=Bag();B.lathe(prof([(0,.0),(.0065,.008),(.0075,.018),(.003,.034),(0,.046)],6),(.66,.31,.684),14);BOAT.append(B.done(fl,True));LP=light('POINT',(0,0,0),None,46.,(1.,.64,.34),.12,'oil');LPO=np.array([.62,.10,.80])
robe=plain('robe',(.030,.034,.038),(.070,.076,.080),20,.9,.4);B=Bag();B.lathe(prof([(0,0),(.25,.0),(.26,.10),(.185,.30),(.150,.42),(.128,.49),(.050,.545),(.036,.585)],7),(-1.02,.365,.075),30,(.52,.86));B.lathe(prof([(0,-.092),(.045,-.080),(.064,-.03),(.064,.03),(.042,.074),(0,.090)],6),(-1.03,.330,.735),24);B.lathe(prof([(0,-.036),(.036,-.015),(.036,.016),(0,.036)],5),(-1.02,.397,.770),16)          # head bowed towards the strings, hair in a low knot
ROBE_=B.done(robe,True);BOAT.append(ROBE_)
cl=M('gauze');gu_,gv_,_=cl.n('SeparateXYZ',{0:cl.co('UV')}).outputs;t1=cl.noise(120,(1,1,.05),4);t2=cl.noise(120,(1,.05,1),4);tt=cl.add(cl.mul(t1,.6),cl.mul(t2,.4));cc=cl.ramp(tt,(.30,(.80,.84,.86)),(.70,(.90,.93,.94)));LIN=cl.out(cl.mixsh(cl.sub(.24,cl.mul(tt,.10)),cl.mixsh(.74,cl.bsdf(cc,.9,spec=.05),cl.n('BsdfTranslucent',{'Color':cc}).outputs[0]),cl.n('BsdfTransparent').outputs[0]));cy=np.linspace(0,1,150);cz=np.linspace(0,1,30);CYY,CZZ=np.meshgrid(cy,cz,indexing='ij')
def curtain(t):
    y=.615-(.752-.012*np.sin(CZZ*3.4+t*.9)*CZZ)*CYY;top=np.asarray(arch(np.arccos(np.clip(y/HWD,-.999,.999)))[1])-.030;bot=.10+.19*ss(.40,.55,np.abs(y));top=np.maximum(top,bot+.02);z=top*(1-CZZ)+bot*CZZ;x=HX0+.050+(.009*np.sin(CYY*33+.6*np.sin(CYY*9))+.005*np.sin(CYY*71+2))*(.30+.70*CZZ)-.014*CZZ*math.sin(t*1.3+.5+0)*np.sin(CYY*3.1);return np.stack([x,y,z],-1)
CU=gridmesh(curtain(0),LIN,np.stack([CYY,CZZ],-1));BOAT.append(CU);ROOT=link(bpy.data.objects.new('boat',None))
for o in BOAT+[LP]:o.parent=ROOT
LP.location=LPO
# ---- the tresses: chains of 26 links, worked out at 240 steps a second against the moving hood
NS,NK=15,26;r=np.random.default_rng(21);DT=1/240;PRE=2.6;edge0=C0+HD*HX0
S0=r.uniform(.16,.70,NS);LAT=np.linspace(-.40,.42,NS)+r.normal(0,.03,NS);ZR=r.uniform(2.75,3.15,NS);LEN=(ZR-1.27)+r.uniform(.34,.62,NS);RT_=np.stack([edge0+HD*S0[i]+SD*LAT[i]+np.array([0,0,ZR[i]]) for i in range(NS)]);SEG=(LEN/(NK-1))[:,None]
def wind(t):return .16*math.sin(t*.9+1)+.10*math.sin(t*2.1)
def surf(P,t,pad=.014):
    """where is the hood under these points: push out, return mask"""
    c=bpos(t);d=P-c;xl=d@HD;yl=d@SD;z=P[...,2]-bob(t);ins=(xl>HX0-.02)&(xl<HX1)&(np.abs(yl)<HWD*.985);ca=np.clip(yl/(HWD*1.03),-.98,.98);h=.30+(HTOP-.30)*np.sin(np.arccos(ca))**.86*1.03+pad;hit=ins&(z<h)&(z>.35);return hit,h+bob(t)
if True:
    P=RT_[:,None,:]+np.linspace(0,1,NK)[None,:,None]*np.array([0,0,-1.])*LEN[:,None,None];t=-PRE
    hit,h=surf(P,t);P[...,2]=np.where(hit,h,P[...,2]);Q=P.copy();REC=[];w=1/np.linspace(1.3,.55,NK)[None,:,None]
    n_st=int(round((PRE+(N+3)/24)/DT))
    for k in range(n_st):
        t=-PRE+k*DT;vel=(P-Q)*(1-1.35*DT);Q=P.copy();P=P+vel;P[...,2]-=9.81*DT*DT;P[...,0]+=wind(t+np.pi)*DT*DT*(.6);P[...,1]+=.4*wind(t*1.2)*DT*DT
        for it in range(10):
            for od in(0,1):
                a_,b_=P[:,od:-1:2],P[:,od+1::2];n_=min(a_.shape[1],b_.shape[1]);a_,b_=a_[:,:n_],b_[:,:n_];d=b_-a_;l=np.linalg.norm(d,axis=2,keepdims=True)+1e-9;c_=d*(1-SEG[:,None]/l)*.5;P[:,od:od+2*n_:2]+=c_;P[:,od+1:od+1+2*n_:2]-=c_
            P[:,0]=RT_
        hit,h=surf(P,t);up=h-P[...,2];P[...,2]=np.where(hit&(up<.30),h,P[...,2]);bv=(bpos(t)-bpos(t-DT));mu=.055                       # the leaves are dragged along by the bamboo, but slide on it
        rel=(P-Q)-bv;P=np.where(hit[...,None],Q+bv+rel*np.array([1-mu,1-mu,.5]),P);P[:,0]=RT_
        if k>=int(round((PRE-2/24)/DT)) and (k-int(round((PRE-2/24)/DT)))%10==0:REC.append((P.copy(),hit.any(1).copy()))
    on=np.array([q[1] for q in REC]);last=[int(np.max(np.where(on[:,i])[0]))-2 if on[:,i].any() else -9 for i in range(NS)];print('TRESSES leave the hood at',sorted([round(x/24,2) for x in last]),flush=True)
LEAF=leafy('wl',(.070,.108,.056),(.190,.250,.115),1.5,.48,.5,FK*.6);stem=plain('wstem',(.045,.045,.028),(.11,.105,.060),30,.6,.4)
LV=[]
for i in range(NS):
    n=int(LEN[i]*30);LV.append((np.sort(r.uniform(.12,1.,n)),r.uniform(0,math.tau,n),r.uniform(.060,.105,n),r.uniform(.25,.75,n)))
def tress(i,P,t):
    s=np.linspace(0,1,NK);u,az,ln,sp=LV[i];b=np.stack([np.interp(u,s,P[:,k]) for k in range(3)],1);b2=np.stack([np.interp(np.minimum(u+.03,1),s,P[:,k]) for k in range(3)],1);b1=np.stack([np.interp(np.maximum(u-.03,0),s,P[:,k]) for k in range(3)],1);T=b2-b1;T/=np.linalg.norm(T,axis=1)[:,None]+1e-9
    o=np.stack([np.cos(az),np.sin(az),0*az],1);o-=T*(o*T).sum(1)[:,None];o/=np.linalg.norm(o,axis=1)[:,None]+1e-9;d=T*.80+o*sp[:,None]+np.array([0,0,-.30]);d/=np.linalg.norm(d,axis=1)[:,None];side=np.cross(d,o);side/=np.linalg.norm(side,axis=1)[:,None]+1e-9
    V=[]
    for g,wd in((0,.10),(.22,.85),(.50,1.),(.78,.60),(1.,.03)):
        c=b+d*(ln*g)[:,None]+o*(.12*ln*math.sin(g*3.1))[:,None];V+=[c-side*(ln*.080*wd)[:,None],c+side*(ln*.080*wd)[:,None]]
    V=np.stack(V,1);hit,h=surf(V,t,.004);V[...,2]=np.where(hit&(h-V[...,2]<.25),h,V[...,2]);return V.reshape(-1,3)
def stems(P):
    out=[]
    for i in range(NS):
        T=np.gradient(P[i],axis=0);T/=np.linalg.norm(T,axis=1)[:,None];a1=np.cross(T,[.3,.9,.1]);a1/=np.linalg.norm(a1,axis=1)[:,None];a2=np.cross(T,a1);rr=np.linspace(.0036,.0010,NK)[:,None];out.append(np.stack([P[i]+(a1*math.cos(q)+a2*math.sin(q))*rr for q in np.arange(5)*math.tau/5],0).reshape(-1,3))
    return np.concatenate(out)
F=[];nv=0
for i in range(NS):
    for j in range(len(LV[i][0])):F+=[(nv+10*j+2*k,nv+10*j+2*k+1,nv+10*j+2*k+3,nv+10*j+2*k+2) for k in range(4)]
    nv+=10*len(LV[i][0])
allv=lambda f:np.concatenate([tress(i,REC[f+2][0][i],f/24) for i in range(NS)])
TL=mesh(allv(0),F,LEAF);Fs=[(i*5*NK+((a+1)%5)*NK+b,i*5*NK+a*NK+b,i*5*NK+a*NK+b+1,i*5*NK+((a+1)%5)*NK+b+1) for i in range(NS) for a in range(5) for b in range(NK-1)];TS=mesh(stems(REC[2][0]),Fs,stem,True)
r2=np.random.default_rng(4);FR_=[frond(LEAF,stem,2.1+.25*i,60+i) for i in range(5)];HANG=[]                    # the rest of the tree, further along the bank to the left
for i in range(34):
    q=RT_.mean(0)+np.array([-1.25-abs(r2.normal(0,.9)),max(-.25,r2.normal(.15,.65)),r2.uniform(.0,.5)]);ph=r2.uniform(0,6)
    ro_,sc_=r2.uniform(0,6),r2.uniform(.85,1.2)
    for me in FR_[i%5]:HANG.append((put(me,tuple(q),ro_,sc_),ph))
# ---- red lotus lamps on the water, the lamps of the first scene: the boat goes out through them, its wave moves them aside
rl=np.random.default_rng(17);lm=M('lotus');u_l,v_l,_=lm.n('SeparateXYZ',{0:lm.co('UV')}).outputs;q_l=lm.noise(9,(1,1,.4),4);rn=lm.n('ObjectInfo').outputs['Random']
cl_=lm.ramp(v_l,(.0,(1.,.56,.24)),(.38,(.86,.215,.105)),(1.,(.40,.050,.050)));el=lm.mul(lm.mul(lm.add(.55,lm.mul(q_l,.8)),lm.add(.28,lm.mul(lm.mul(rn,rn),1.0))),lm.ramp(v_l,(0.,(4.3,)*3),(.42,(1.45,)*3),(1.,(.36,)*3)));lit_=lm.n('SeparateColor',{0:lm.n('ObjectInfo').outputs['Color']}).outputs[0];el=lm.mul(el,lit_);LOT=lm.out(hazed(lm,lm.n('AddShader',{0:lm.bsdf(cl_,.7,spec=.1),1:lm.n('Emission',{0:cl_,1:el}).outputs[0]}).outputs[0],FK*.6))
lcm=M('lcore');lc=lcm.out(lcm.n('Emission',{0:(1.,.66,.30),1:lcm.mul(9.,lcm.n('SeparateColor',{0:lcm.n('ObjectInfo').outputs['Color']}).outputs[0])}).outputs[0]);LM=[]
for k_ in range(4):
    V=[];F_=[];UV=[];nv_=0
    for ring_,(n_,op,ln_,wd_) in enumerate(((9,1.12,.125,.040),(8,.72,.112,.036),(6,.36,.092,.030))):
        for j in range(n_):
            a=(j+.5*ring_)*math.tau/n_+rl.normal(0,.06);o_=op+rl.normal(0,.07);uu_,vv_=np.meshgrid(np.linspace(0,1,8),np.linspace(-1,1,5),indexing='ij');w_=wd_*np.sin(np.pi*np.clip(uu_*.84+.10,0,1))**.75*vv_;bend=o_*(1-.45*uu_);rad=.018+np.cumsum(np.sin(bend),0)*ln_/8;h_=np.cumsum(np.cos(bend),0)*ln_/8+.018*vv_**2
            V.append(np.stack([rad*math.cos(a)-w_*math.sin(a),rad*math.sin(a)+w_*math.cos(a),h_+.012],-1).reshape(-1,3));UV+=[(float(q)*.5+.5,float(p)) for p,q in zip(uu_.ravel(),vv_.ravel())];F_+=[(nv_+i*5+l,nv_+(i+1)*5+l,nv_+(i+1)*5+l+1,nv_+i*5+l+1) for i in range(7) for l in range(4)];nv_+=40
    o=mesh(np.concatenate(V),F_,LOT,True,np.array(UV));o.hide_render=True;LM.append(o.data)
B=Bag();B.lathe([(0,.0),(.012,.012),(.010,.035),(0,.055)],(0,0,.012),10);cm=B.done(lc,True);cm.hide_render=True;LAMPS=[];tries=0
while len(LAMPS)<250 and tries<20000:
    tries+=1;far=rl.random();y=.15+62*far**1.9;x=rl.normal(1.8+.35*y,1.6+.42*y);p=np.array([x,y,0.]);d=p-C0;xl,yl=d@HD,d@SD
    if any(np.hypot(*(p-q[2])[:2])<.30+.012*y for q in LAMPS):continue
    if abs(yl)<.95 and xl>-3.4 and xl<2.95:continue                          # not under the boat where it lies now; what lies in its way it pushes aside
    if y<1.0 and x>-.9 and x<1.1 and rl.random()<.8:continue
    LAMPS.append((put(LM[len(LAMPS)%4],tuple(p),rl.uniform(0,6),rl.uniform(.85,1.2)),link(bpy.data.objects.new('lc',cm.data)),p,rl.uniform(0,6.28),rl.uniform(.7,1.2)))
EYE=np.array([C0[0]+HD[0]*HX0-1.62,C0[1]+HD[1]*HX0-3.35]);tries=0;n_near=len(LAMPS)+26                      # those that were set down here, by the bank
while len(LAMPS)<n_near and tries<6000:
    tries+=1;dd,aa=rl.uniform(3.3,9.),rl.uniform(math.radians(8),math.radians(40));p=np.array([EYE[0]+dd*math.sin(aa),EYE[1]+dd*math.cos(aa),0.]);d=p-C0;xl,yl=d@HD,d@SD
    if any(np.hypot(*(p-q[2])[:2])<.34 for q in LAMPS):continue
    if abs(yl)<.95 and xl>-3.2:continue
    LAMPS.append((put(LM[len(LAMPS)%4],tuple(p),rl.uniform(0,6),rl.uniform(.85,1.2)),link(bpy.data.objects.new('lc',cm.data)),p,rl.uniform(0,6.28),rl.uniform(.25,.6)))
near=sorted(range(len(LAMPS)),key=lambda i:np.hypot(*(LAMPS[i][2]-np.array([.8,.4,0]))[:2]))[:12];LLT={i:light('POINT',(0,0,0),None,1.5,(1.,.40,.17),.05,'ll') for i in near}
HERO=np.array([EYE[0]+1.50,EYE[1]+3.92,0.])
i0=min(range(len(LAMPS)),key=lambda i:np.hypot(*(LAMPS[i][2]-HERO)[:2]));LAMPS[i0]=(LAMPS[i0][0],LAMPS[i0][1],HERO,.4,.0);
if i0 not in LLT:LLT[i0]=light('POINT',(0,0,0),None,1.5,(1.,.40,.17),.05,'ll')
for l_ in LLT.values():l_.visible_glossy=False                             # what is mirrored in the water is the lamp itself
order=sorted([i for i in range(len(LAMPS)) if i!=i0 and np.hypot(*(LAMPS[i][2][:2]-EYE))<9.2 and (math.atan2(LAMPS[i][2][0]-EYE[0],LAMPS[i][2][1]-EYE[1])<math.radians(41) or np.hypot(*(LAMPS[i][2][:2]-EYE))<7.2)],key=lambda i:np.hypot(*(LAMPS[i][2][:2]-EYE)));OUTT={i:2.35+1.15*(k+.5)/max(len(order),1) for k,i in enumerate(order)};OUTT[i0]=4.15;print('LAMPS',len(LAMPS),'go out near the bank',len(OUTT),flush=True)
def burn(i,t,ph,k_):
    """a candle in the wind; near the bank they go out one after another, the one under the willow last"""
    f=1+.07*math.sin(t*6.1*k_+ph)+.05*math.sin(t*11.3+ph*2)
    if i in OUTT:
        d=t-OUTT[i]
        if d>-.45:f*=1-.45*e(-.45,-.15,d)*(1+.6*math.sin(d*31))
        f*=1-.985*e(-.05,.55 if i==i0 else .32,d)
    return max(f,.0)
def lamps(t):
    c=bpos(t)
    for i,(o,cr,p,ph,k_) in enumerate(LAMPS):
        q=p+HD*(.13*t*k_) if i!=i0 else p+np.array([.02*math.sin(t),.0,0]);d=q-c;xl,yl=d@HD,d@SD;hull=.70+.30;inside=np.clip((3.2-abs(xl))/.9,0,1);sg=1. if yl>=0 else -1.
        gap=hull*inside*np.clip(1-(max(xl,0)/3.2)**3,0,1);yl2=sg*np.sqrt(yl*yl+gap*gap) if gap>0 else yl;w_=.030*math.exp(-max(abs(yl2)-.9,0)/.9)*np.clip((2.6-xl)/2.,0,1)
        q=c*[1,1,0]+HD*xl+SD*yl2;z=.006*math.sin(t*1.7*k_+ph)+w_*math.sin(t*5.2+ph-xl*2.);o.location=(q[0],q[1],z);tl=(.05*math.sin(t*1.5*k_+ph)+w_*4*math.cos(t*5.2+ph),.05*math.cos(t*1.2*k_+ph),ph+.10*t*k_);o.rotation_euler=tl;cr.location=o.location;cr.rotation_euler=tl
        b_=burn(i,t,ph,k_);o.color=(b_,b_,b_,1);cr.color=(b_,b_,b_,1)
        if i in LLT:LLT[i].location=(q[0],q[1],z+.12);LLT[i].data.energy=1.7*b_
# pear petals coming down over the water
PTL=[];pm_=plain('ppet',(.62,.64,.64),(.86,.87,.85),20,.6,.1);U5,V5=np.meshgrid(np.linspace(0,1,5),np.linspace(-1,1,4),indexing='ij');pg=gridmesh(np.stack([(U5-.5)*.026,V5*.010*np.sin(np.pi*np.clip(U5*.85+.1,0,1))**.7,.005*V5**2+.004*U5**2],-1),pm_);pg.hide_render=True
for i in range(70):PTL.append((put(pg.data,(0,0,0),0.),rl.uniform(-2.2,5.5),rl.uniform(-1.6,7.),rl.uniform(0,3.4),rl.uniform(.24,.42),rl.uniform(0,6.28)))
def petals(t):
    for o,x,y,z,v,ph in PTL:
        zz=(z-v*t)%3.4;o.location=(x+.34*t+.16*math.sin(t*1.4+ph),y+.10*math.sin(t*1.1+ph*2),max(zz,.006));o.rotation_euler=(t*1.9+ph,t*1.3+ph*2,ph) if zz>.02 else (0,0,ph)
# ---- the water, the far hills of this place
LK=lakemat('lk',(.020,.034,.038),1.,FK,.045,34.);wo=mesh([(-300,-20,0),(300,-20,0),(300,700,0),(-300,700,0)],[(0,1,2,3)],LK);MO_=glowm('moonglit',(.80,.90,1.),3.2);MO_.cycles.emission_sampling='NONE';mo_=mesh([(95+34*math.cos(a),560,205+34*math.sin(a)) for a in np.linspace(0,math.tau,40,endpoint=False)],[tuple(range(40))],MO_);mo_.visible_diffuse=mo_.visible_shadow=False;hm=hillmat('hm',(.020,.032,.038),(.055,.075,.084),k=.0024)
for a_ in((-160,470,240,120,46,1),(60,520,260,120,38,2),(300,560,260,130,56,3),(-20,820,520,180,84,4)):hill(*a_,hm)
w=world((.009,.018,.029),(.054,.077,.092),1.,-.03,.55);light('SUN',(6,8,9),(0,0,0),1.15,(.70,.84,1.),.10,'moon').visible_glossy=False;light('AREA',(-3.5,-4.5,3.6),(0,.4,.8),74.,(.62,.78,.95),3.4,'sky').visible_glossy=False
M0=C0+HD*HX0;E0=np.array([M0[0]-1.62,M0[1]-3.35,.72]);T1=np.array([M0[0]+.95,M0[1]+.42,.92])
SGN=np.sign((E0-M0)@SD);NRM=SD*SGN                             # at the end the lens slides along the hull, and the dark mat of the canopy goes by before it
MAT=lambda t,h,d:M0+HD*(.5*t+1.05)+NRM*d+np.array([0,0,h])
K=[(0.,*E0,T1[0]-.25,T1[1]-.6,.30,37,3.9,2.4),(.35,*E0,T1[0]-.25,T1[1]-.6,.34,37,3.9,2.4),(1.35,*(E0+[.02,.02,.02]),*T1,37,3.95,2.4),(3.0,*(E0+[.05,.05,.03]),T1[0]+.10,T1[1],T1[2]+.05,38,3.9,2.4),(3.55,*(E0+[.06,.06,.033]),T1[0]+.12,T1[1],T1[2]+.06,38,3.85,2.4),(4.45,*(E0*.52+MAT(4.6,.95,1.6)*.48),*(MAT(4.45,.95,.0)*.8+np.array([T1[0],T1[1],.95])*.2),38,2.1,2.4),(5.02,*MAT(5.05,.95,1.02),*MAT(5.25,.95,-.6),38,.5,2.6),(5.5,*MAT(6.0,.95,.88),*MAT(6.4,.95,-.6),38,.32,2.6)]
camera(K,N,sm=.28,shutter=.4)
def setup(f):
    ROBE_.visible_camera=f<102                                   # from here the lens would see past the edge of the gauze: only the shadow on it may be seen, never the person
    t=f/24;c=bpos(t);lamps(t);petals(t);ROOT.location=(c[0],c[1],bob(t));ROOT.rotation_euler=(.012*math.sin(t*1.2),.005*math.sin(t*1.5),YAW);setco(CU,curtain(t));LP.data.energy=46.*(1+.05*math.sin(t*5.3)+.03*math.sin(t*11.));flow(LK,t+5,(.05,.07));setco(TL,allv(f));setco(TS,stems(REC[f+2][0]))
    for o,ph in HANG:o.rotation_euler[0]=.035*math.sin(t*1.1+ph);o.rotation_euler[1]=.045*math.sin(t*.9+ph*1.3)
PE=np.concatenate([[(-1.02+.52*r_*math.cos(q),.365+.86*r_*math.sin(q),.075+z_) for q in np.linspace(0,math.tau,40) for r_,z_ in((.26,.10),(.185,.30),(.150,.42),(.128,.49),(.050,.56))],[(-1.03+.066*math.cos(q)*math.cos(p_),.330+.066*math.sin(q)*math.cos(p_),.735+.09*math.sin(p_)) for q in np.linspace(0,math.tau,24) for p_ in np.linspace(-1.5,1.5,9)],[(-1.02+.037*math.cos(q),.397+.037*math.sin(q),.77) for q in np.linspace(0,math.tau,12)]]);worst=9.
for f in range(N):
    S.frame_set(f);c=bpos(f/24);d=np.array(S.camera.location)-c;cx_,cy_=d@HD,d@SD;k_=(HX0+.05-PE[:,0])/(cx_-PE[:,0]);now_=(float((PE[:,1]+(cy_-PE[:,1])*k_).min()));worst=min(worst,now_) if cx_<HX0-.02 else worst;print('LOOK',f,'%.3f'%now_,'past the opening' if cx_>=HX0-.02 else '',flush=True) if f>=84 and f%5==0 else None
print('PERSON nearest to the open side %.3f m, edge of the gauze %.3f m, hidden: %s'%(worst,.615-.752,worst>-.137+.015),flush=True)
run(setup,expo=.36,glare=.90)
