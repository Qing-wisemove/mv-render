"""对岸的窗, 43.24-47.05 s. Her window, near: hemp paper lit from inside by one lamp, a spray in a vase as a shadow. The lamp goes out, and in the moonlight
the paper shows the same bough as the window of his childhood. An old bronze mirror leans on the sill."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read());src=open(d_+'/c02.py',encoding='utf-8').read();N=104
HX,HZ=-.225,1.36;SUN=Vector((-.30,.80,-.52)).normalized()
exec(src[src.index('# ---- paper'):src.index('# ---- the room')])
for k_ in('WET','WET2','WET3','WET4'):V_(PAPER,k_).default_value=-.05
for k_ in('HOLE','HOLE2'):V_(PAPER,k_).default_value=-.05          # the pierced hole is in HIS window; hers is whole
# ---- the wall round the window: lime plaster that has seen many rains, a worn sill, an eave above
m=M('oldlime');x,y,z=m.xyz();t=m.noise(1.3,(1,1,.5),8);st=m.noise(7,(1,1,.09),7);cr=m.n('TexVoronoi',{'Vector':m.co(),'Scale':5.5},feature='DISTANCE_TO_EDGE').outputs[0];t3=m.noise(26,d=7);c=m.ramp(m.add(m.mul(t,.45),m.add(m.mul(st,.35),m.mul(t3,.20))),(.30,(.17,.165,.150)),(.50,(.36,.35,.325)),(.70,(.50,.485,.45)));fl=m.step(m.add(m.noise(2.1,d=8,loc=(3,1,2)),m.mul(t3,.10)),.60,.625);c=m.mix(m.mul(fl,.85),c,(.20,.150,.110));c=m.mix(m.mul(m.step(m.noise(9,(1,1,.4),9,dist=1.2),.60,.72),.35),c,(.13,.12,.105))
LIME=m.out(m.bsdf(c,.93,m.bump(m.add(m.mul(t3,.4),m.add(m.mul(st,.5),m.mul(fl,-1.2))),.6,.006),.1));B=Bag()
for a,b in(((-2.6,.06,1.4),(3.12,.20,3.6)),((2.6,.06,1.4),(3.12,.20,3.6)),((0,.06,.30),(2.1,.20,1.0)),((0,.06,3.0),(2.1,.20,1.84))):B.box(a,b)
B.done(LIME);sill=wood('sill',(.020,.013,.010),(.085,.052,.036),0,9,.6,.8,(.14,.105,.080));B=Bag();B.box((0,-.105,.795),(2.32,.21,.055));bevel(B.done(sill),.006,3)
eav=plain('eavet',(.022,.026,.030),(.070,.078,.082),4,.75,.6,.006);B=Bag()
for x_ in np.arange(-3.2,3.2,.175):
    for j in range(5):B.tube([(x_,-1.05+j*.23,2.62+j*.125),(x_,-1.05+(j+1)*.23,2.62+(j+1)*.125+.02)],np.array([.060,.050]),10)
    B.lathe([(0,-.004),(.058,-.004),(.062,.004),(.050,.012),(0,.010)],(0,0,0),20) if False else None
B.box((0,-.45,2.80),(6.6,1.2,.035),0,0) if False else None;B.done(eav,True);B=Bag();B.box((0,-.48,2.72),(6.6,1.15,.03));o=B.done(sill);o.rotation_euler=(0,0,0)
# ---- inside: one lamp, a vase with a spray near the paper, a dim room
lp=light('POINT',(.27,.62,1.34),None,0.,(1.,.56,.24),.035,'lamp');lp2=light('AREA',(0,1.4,1.5),(0,0,1.4),0.,(1.,.50,.22),1.2,'room');dk_=plain('dark',(.30,.22,.15),(.42,.32,.22),3);B=Bag();B.box((0,2.4,1.5),(5,.1,3));B.box((0,1.2,.5),(5,2.4,.05));B.done(dk_);vs=plain('vase',(.05,.06,.06),(.09,.10,.10),6);B=Bag();B.lathe(prof([(0,0),(.034,0),(.050,.045),(.046,.095),(.022,.135),(.017,.165),(.024,.180),(.018,.180)],6),(.50,.20,1.02),48);B.done(vs,True);r=np.random.default_rng(12);B=Bag();F_=Bag()
def spray(p,d,l,r0,lv):
    P=[np.array(p,float)];d=np.array(d,float)
    for i in range(10):d=d+r.normal(0,.10,3)*(1,.3,1);d/=np.linalg.norm(d);P.append(P[-1]+d*l/10)
    P=np.array(P);B.tube(P,np.linspace(r0,r0*.4,11),8)
    for i in range(3,11):
        if lv<1 and r.random()<.55:spray(P[i],d+r.normal(0,.8,3)*(1,.3,1),l*r.uniform(.3,.5),r0*.5,lv+1)
        if r.random()<.55:
            for _ in range(r.integers(1,3)):
                c_=P[i]+r.normal(0,.010,3);a=r.normal(0,1,3);a/=np.linalg.norm(a);u=np.cross(a,[.3,.2,.9]);u/=np.linalg.norm(u);v=np.cross(a,u);s_=r.uniform(.010,.015)
                for j in range(5):ca,sa=math.cos(j*math.tau/5),math.sin(j*math.tau/5);w_=u*ca+v*sa;q=-u*sa+v*ca;F_.add([c_+(w_*r_+q*g_)*s_ for r_,g_ in((.05,0),(.28,.20),(.62,.36),(.90,.27),(1.,0),(.90,-.27),(.62,-.36),(.28,-.20))],[tuple(range(8))])
spray((.50,.20,1.19),(-.62,0,1),.42,.0040,0);spray((.50,.20,1.19),(.30,0,1),.30,.0034,0);B.done(vs,True);F_.done(vs)
# ---- the moon's bough, only as a shadow; and a real one close to the lens
a_=src.index('# ---- outside: a pear bough');b_=src.index('# things that fall past');exec(src[a_:b_])
pt=leaf_=None;m=M('pet');ti=m.n('NewGeometry').outputs['Random Per Island'];c=m.ramp(ti,(.2,(.66,.67,.68)),(.8,(.92,.91,.89)));PET=m.out(m.mixsh(.45,m.bsdf(c,.6,spec=.2),m.n('BsdfTranslucent',{'Color':c}).outputs[0]));bk=plain('bk',(.025,.021,.019),(.080,.068,.060),30,.9,.9,.002);r=np.random.default_rng(5);fb_=Bag();st_=Bag()
for a in range(5):ca,sa=math.cos(a*math.tau/5),math.sin(a*math.tau/5);U,Vv=np.meshgrid(np.linspace(0,1,7),np.linspace(-1,1,6),indexing='ij');wd=.42*np.sin(np.pi*np.clip(U*.86+.10,0,1))**.7;X_=.10+.9*U;Y_=Vv*wd;fb_.grid(np.stack([X_*ca-Y_*sa,X_*sa+Y_*ca,.10+.34*U**1.7+.16*Vv**2*U-.04*np.sin(U*5+a)],-1))
fo=fb_.done(PET,True);fo.hide_render=True;TB=Bag();NB=[]
def bg(p,d,l,r0,lv):
    P=[np.array(p,float)];d=np.array(d,float)
    for i in range(12):d=d+r.normal(0,.11,3);d/=np.linalg.norm(d);P.append(P[-1]+d*l/12)
    P=np.array(P);TB.tube(P,np.linspace(r0,r0*.35,13),9)
    for i in range(3,13):
        if lv<2 and r.random()<.55:bg(P[i],d+r.normal(0,.8,3),l*r.uniform(.3,.5),r0*.5,lv+1)
        if lv>=1 and r.random()<.7:NB.append(P[i])
bg((1.25,-1.45,2.02),(-1,.10,-.26),.85,.011,0);bg((1.3,-1.6,1.70),(-1,.15,-.10),.55,.008,0);BO=[(TB.done(bk,True),None)]
for c_ in NB:
    for _ in range(r.integers(2,5)):v_=r.normal(0,1,3);v_/=np.linalg.norm(v_);o=link(bpy.data.objects.new('nb',fo.data));o.location=c_+v_*r.uniform(.012,.03);o.rotation_euler=Vector(v_).to_track_quat('Z','Y').to_euler();o.scale=(r.uniform(.013,.018),)*3
# ---- the mirror: bronze gone brown and green at the rim, a disc polished by use, leaning in the corner of the sill, a red cord through its boss
m=M('bronzem');x,y,z=m.xyz();rr=m.mt('SQRT',m.add(m.mul(x,x),m.mul(y,y)));t=m.noise(40,d=7);t2=m.noise(9,d=6);pa=m.step(m.add(rr,m.mul(m.sub(t2,.5),.055)),.052,.074);c=m.mix(pa,(.62,.52,.36),m.ramp(t,(.4,(.05,.075,.055)),(.6,(.14,.12,.075))));MB=m.out(m.bsdf(c,m.add(.13,m.add(m.mul(pa,.5),m.mul(m.step(t2,.5,.7),.18))),m.bump(t,.25,.0006),.5,Metallic=m.sub(1.,m.mul(pa,.55))));B=Bag();na_=192;an=np.linspace(0,math.tau,na_,endpoint=False);lob=1-.050*np.abs(np.sin(an*4))**.55*1.0;lob=1-.055*(1-np.abs(np.cos(an*4))**.75)          # eight pointed lobes: a water-caltrop mirror
pr=prof([(0,.0008),(.72,.0008),(.80,.0010),(.835,.0034),(.875,.0036),(.90,.0020),(.945,.0024),(.97,.0050),(1.,.0048),(1.012,.0010),(1.0,-.0032),(.70,-.0040),(0,-.0040)],5);B.grid(np.stack([np.stack([.0775*q*np.cos(an)*(lob if q>.90 else 1-(1-lob)*max(0,(q-.55)/.35)**2 if q>.55 else 1+0*an),.0775*q*np.sin(an)*(lob if q>.90 else 1-(1-lob)*max(0,(q-.55)/.35)**2 if q>.55 else 1+0*an),0*an+z_],1) for q,z_ in pr],1),True)
hv=np.linspace(0,1,30);hw_=np.interp(hv,[0,.08,.18,.80,.90,1.],[.0150,.0105,.0088,.0092,.0118,.0095]);hy_=-.0715-.098*hv;v_=np.linspace(0,math.tau,17)[:-1];B.grid(np.stack([np.stack([hw_*np.sign(np.cos(q))*abs(np.cos(q))**.45,hy_,.0032*np.sign(np.sin(q))*abs(np.sin(q))**.45+0*hv],1) for q in v_],0),True);B.add([(-.0095,-.1695,-.003),(.0095,-.1695,-.003),(.0095,-.1695,.003),(-.0095,-.1695,.003)],[(0,1,2,3)])
MI=B.done(MB,True);MI.location=(-.455,-.052,.9912)          # it stands almost upright, its rim against the lattice, the foot of the handle held by a thin bead along the sill (the same pose in c07 and c19)
B=Bag();B.box((0,-.081,.8265),(2.06,.009,.009));bevel(B.done(sill),.002,2)
MI.rotation_mode='QUATERNION';nq=Vector((.0,-1.,.10)).normalized();ux=Vector((0,0,1)).cross(nq).normalized();uy=nq.cross(ux);from mathutils import Matrix;MI.rotation_quaternion=(Matrix((ux,uy,nq)).transposed().to_quaternion()@Quaternion((0,0,1),-.05))
rd=plain('redc',(.26,.012,.010),(.50,.030,.022),60,.7,.5,.0005);bpy.context.view_layer.update();ho_=MI.matrix_world@Vector((0,-.152,.004));B=Bag();B.lathe([(.0112,-.0022),(.0128,0),(.0112,.0022)],(0,0,0),20,(1,.55));lp_=B.done(rd,True);lp_.location=ho_;lp_.rotation_mode='QUATERNION';lp_.rotation_quaternion=(MI.rotation_quaternion@Quaternion((1,0,0),math.pi/2));B=Bag();a=np.linspace(0,1,50);P0=np.array(ho_)+[.010,-.008,-.001];P1=np.array([ho_.x+.075,-.200,.8235]);c_=P0*(1-a[:,None])+P1*a[:,None];c_[:,2]=np.maximum(.8237,P0[2]*(1-a)**2.2+.8237*(1-(1-a)**2.2))+.0012*np.abs(np.sin(a*15));c_[:,0]+=.010*np.sin(a*7);B.tube(c_,.0017,10)
dn=np.linspace(0,1,24);B.tube(np.stack([P1[0]+.002*np.sin(dn*4),P1[1]-.012*np.minimum(dn*5,1),.8237-.070*np.clip(dn-.10,0,1)],1),.0017,10);kn=np.array([P1[0]-.001,P1[1]-.012,.8237-.064]);B.lathe(prof([(0,.009),(.0055,.006),(.0065,0),(.0055,-.006),(0,-.009)],5),kn,20)
for q in range(46):
    rq=np.random.default_rng(q);a0=rq.uniform(0,6.28);r0=.0045*math.sqrt(rq.random());ln=rq.uniform(.052,.062);u=np.linspace(0,1,7);B.tube(np.stack([kn[0]+r0*math.cos(a0)*(.6+1.1*u),kn[1]+r0*math.sin(a0)*(.6+1.1*u),kn[2]-.007-ln*u],1),.00075,5)
B.done(rd,True)
moon=light('SUN',(0,0,5),None,2.5,(.66,.81,1.),.0085,'moon');moon.rotation_euler=SUN.to_track_quat('-Z','Y').to_euler();world((.018,.030,.055),(.034,.050,.080),1.2);light('AREA',(-.3,-2.2,2.6),(0,0,1.3),1.7,(.50,.66,1.),1.8,'fill').visible_glossy=False
moon.visible_glossy=False;eye_=Vector((-.78,-1.52,1.155));nm_=nq;C_=Vector(MI.location);vw=(C_-eye_).normalized();rf=(vw-2*vw.dot(nm_)*nm_).normalized();sd_=rf.cross(Vector((0,0,1))).normalized();up_=sd_.cross(rf);aim=(rf+sd_*.070+up_*.085).normalized();GLM=light('AREA',tuple(C_+aim*3.),tuple(C_),0.,(.80,.90,1.),.30,'gleam',shape='DISK');GLM.visible_diffuse=False;GLM.visible_camera=False;GLM.visible_transmission=False
K=[(0.,-.98,-1.92,1.10, .02,0,1.225, 37,2.1,1.6),(1.6,-.86,-1.70,1.13, .0,0,1.175, 39,1.9,1.9),(2.95,-.775,-1.50,1.165, -.055,0,1.135, 41,1.65,2.1),(3.45,-.585,-1.02,1.235, -.19,.10,1.250, 42,1.05,2.1),(3.85,-.400,-.36,1.335, -.255,.50,1.352, 43,.38,2.4),(4.10,-.343,-.075,1.360, -.300,.75,1.366, 44,.085,3.),(4.5,-.336,-.035,1.363, -.310,.80,1.368, 44,.050,3.)]      # up to one pane of the paper, until there is nothing but paper
camera(K,N,sm=.4,shutter=.3)
def setup(f):
    t=f/24;off=e(2.30,2.85,t);dip=(.5+.5*math.sin(t*23))*.35*e(1.95,2.3,t);k=(1-off)*(1-dip)*(1+.015*math.sin(t*5.1));lp.data.energy=13.*k;lp2.data.energy=3.0*k;lp.data.color=(1.,.56-.16*off,.24-.12*off);GLM.data.energy=.04+1.5*e(2.6,3.9,t);moon.data.energy=2.9*(.20+.80*e(2.2,3.3,t))
    for o in(TW,FL):o.rotation_euler=(.010*math.sin(t*1.3),.016*math.sin(t*1.05+.6)+.006*math.sin(t*2.7),.010*math.sin(t*.8))
run(setup,expo=1.0,glare=.25)
