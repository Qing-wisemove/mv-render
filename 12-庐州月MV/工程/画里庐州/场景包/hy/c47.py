"""砚中月, 218.3-222.8 s. The moon that came through the silk lies in the ink of his round inkstone, whole. The brush comes down upright and touches it just where the moon is; rings run out, the moon breaks and comes together again.
He lifts it out with the ink. A cloud closes. The lens goes with the brush, over the edge of the table to the painting, and stands at the very place of c15 and c48: the ink that will draw her has the moon in it."""
import os
A_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c43.py'),encoding='utf-8').read()
b_="(.50,.485,.43),(.80,.79,.74)";assert A_src.count(b_)==1;A_src=A_src.replace(b_,"(.43,.415,.360),(.655,.635,.560)")
exec(A_src[:A_src.index("K=[(0.")]);N=110;exec(open(os.path.join(here,'bi15.py'),encoding='utf-8').read())
setco(SO,cloth(8.));FL=[q for q in S.objects if q.name.startswith('fill')];OV=[q for q in S.objects if q.name.startswith('over')];dawn=light('POINT',tuple(LAMP_),None,0.,(.82,.88,1.),.010,'dawn')
moon.visible_glossy=False;V_(SILK,'R0').default_value=1.60;V_(SILK,'R1').default_value=1.67;V_(SILK,'GOLD').default_value=0.
# ---- the inkstone, on the table to the right of the painting
IX,IY=.505,-.335;ZD=DZ-(-IY)*math.sin(TILT);IN=Vector((IX,IY,ZD+.0148));m=M('duan');t1=m.noise(38,d=7);t2=m.noise(210,d=5);c=m.ramp(m.add(m.mul(t1,.7),m.mul(t2,.3)),(.32,(.0085,.0080,.0085)),(.68,(.030,.027,.027)))
STN=m.out(m.bsdf(c,m.add(.58,m.mul(t2,.25)),m.bump(m.add(t1,m.mul(t2,.8)),.55,.0009),.22));B=Bag();B.lathe(prof([(0,.0040),(.0400,.0040),(.0455,.0075),(.0470,.0150),(.0480,.0186),(.0492,.0194),(.0560,.0194),(.0570,.0186),(.0573,.0170),(.0566,.0158),(.0566,.0060),(.0573,.0046),(.0570,.0020),(.0545,0),(0,0)],4),(0,0,0),128)
st_o=B.done(STN,True);st_o.location=(IX,IY,ZD);st_o.rotation_euler=(-TILT*0,0,0)
im=M('ink water');INKW=im.out(im.bsdf((.0022,.0025,.0032),.012,None,.60,**{'Coat Weight':.5,'Coat Roughness':.01}))
NA,NRr=192,72;ra=np.linspace(0,.0471,NRr)**1.;aa=np.linspace(0,math.tau,NA+1);RA,AA=np.meshgrid(ra,aa,indexing='ij')
def pool(t):
    z=np.zeros_like(RA)
    for t0,A in((1.30,.00011),(1.98,.00016)):
        s=t-t0
        if s>0:
            fr=.10*s+.004;rq=RA*(1+.035*np.sin(AA*2+1.1)+.018*np.sin(AA*5+.4));z+=A*np.exp(-s*1.9)*np.exp(-((rq-fr*.72)/(.009+.05*s))**2)*np.sin((rq-fr)*2*math.pi/.0125)*np.exp(-RA*8.)
    z+=.000012*np.sin(RA*np.cos(AA)*95+t*2.1)+.00010*np.exp(-((.0471-RA)/.0016))              # a breath of air, and the rim it climbs
    return np.stack([IN.x+RA*np.cos(AA),IN.y+RA*np.sin(AA),IN.z+z],-1)
PO_=gridmesh(pool(0.),INKW)
# ---- the moon: it stands where it stood in c43, high beyond the window; the ink sees it
UP=(-SUN).normalized();q_=M('moon seen by the ink');u2,v2,_=q_.xyz();rr2=q_.mt('SQRT',q_.add(q_.mul(u2,u2),q_.mul(v2,v2)));mo2=q_.noise(26.,d=6);ed2=q_.sub(1.,q_.step(rr2,.0222,.0236));cl=q_.noise(16.,d=5,loc=(1.3,.2,.7));sh2=q_.step(q_.add(q_.mul(u2,20.),q_.mul(q_.sub(cl,.5),1.3)),q_.val('CLOUD',-3.),q_.add(q_.val('CLOUD2',-3.),.45))
MN=q_.out(q_.mixsh(q_.sub(1.,ed2),q_.n('Emission',{0:q_.ramp(mo2,(.36,(.60,.68,.74)),(.62,(.97,.985,1.))),1:q_.mul(q_.val('GM',2.6),q_.add(.03,q_.mul(sh2,.97)))}).outputs[0],q_.n('BsdfTransparent').outputs[0]));MN.cycles.emission_sampling='NONE'
_a=np.linspace(0,math.tau,72,endpoint=False);md_=mesh(np.stack([.026*np.cos(_a),.026*np.sin(_a),0*_a],1),[tuple(range(72))],MN);md_.location=IN+UP*.40;md_.rotation_mode='QUATERNION';md_.rotation_quaternion=(-UP).to_track_quat('Z','Y');md_.visible_camera=md_.visible_diffuse=md_.visible_shadow=md_.visible_transmission=False
EY=Vector((-UP.x,-UP.y,UP.z)).normalized();on=lambda L,ox=0.,oy=0.:(IN.x+EY.x*L+ox,IN.y+EY.y*L+oy,IN.z+EY.z*L)
light('AREA',(IX+.5,IY-.9,1.75),tuple(IN),.42,(.58,.72,1.),.9,'desk').visible_glossy=False
K=[(-.1,*on(.060),*IN,50,.46,4.),(.10,*on(.075),*IN,50,.48,4.),(1.00,*on(.215),IN.x-.002,IN.y+.004,IN.z,50,.30,3.6),(2.15,*on(.250),IN.x-.006,IN.y+.006,IN.z+.004,50,.25,3.6),(3.05,(IN.x+EYE_[0])*.5+.02,-.60,1.12, IN.x-.16,IN.y+.03,IN.z+.02, 60,.50,4.2),(4.05,*EYE_,*TGT_,84,.65,5.),(5.,*EYE_,*TGT_,84,.65,5.)]
camera(K,N,sm=.30,shutter=.35);HOV=SHOULDER+HOFF;P1=IN+Vector((.0008,.0012,-.0026))
def setup(f):
    t=f/24;dn=e5(.45,1.32,t);lf=e(1.92,2.62,t);go=e5(2.35,4.15,t);tw=.0022*math.sin(max(0,min(1,(t-1.32)/.6))*math.tau)
    p=P1+Vector((.055,.050,.150))*(1-dn)+Vector((tw,.5*tw,0));p=p+Vector((0,0,.075))*lf;p=p.lerp(HOV+Vector((.070,.060,.120)),go)+Vector((0,0,.050*math.sin(math.pi*go)))
    br.location=p+HOLD(t)*.7;pr=.30*e(1.26,1.42,t)*(1-e(1.85,2.02,t));hair((1.,.25),max(pr,.02));drop(p,0.)
    for o in HND+[TF]:o.hide_render=False
    setco(PO_,pool(t));cl_=-2.2+3.6*e(2.25,3.7,t);V_(MN,'CLOUD').default_value=cl_;V_(MN,'CLOUD2').default_value=cl_
    c=e(2.2,3.6,t);moon.data.energy=4.2*(1-c)**1.6+.12*c;moon.data.angle=.0085+.16*c;cn.data.energy=0.;dawn.data.energy=7.6*e(2.9,4.2,t)
    for q in FL:q.data.energy=5.6*(1-.35*math.sin(math.pi*c))+.4*c
    for q in OV:q.data.energy=.9+.4*c
    setco(SO,cloth(8.))
run(setup,expo=.95,glare=.16)
