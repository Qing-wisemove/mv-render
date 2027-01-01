"""两处红莲灯, 206.8-210.9 s. That night, years ago, seen for the first time from her side. Half of her window is closed: on its paper the moon draws the bronze mirror that stands outside on the sill. The other half is open, and across the narrow water, lower down, is his.
A red cord runs from the mirror over the sill into the room; it tightens, and the shadow of the mirror turns from a line into a full round. The moon goes over the lane as one pale patch, slides down his wall and comes to rest on the little hole in his paper.
A red lotus lamp here, a red lotus lamp there. On her table a comb, and a lock of hair just cut, tied with the other piece of the same cord."""
import os
d_=os.path.dirname(os.path.abspath(__file__));exec(open(d_+'/lib.py',encoding='utf-8').read());FOG=(.030,.046,.062);FK,FLOW,FH=.012,.6,3.;exec(open(d_+'/ye.py',encoding='utf-8').read())
s2=open(d_+'/c02.py',encoding='utf-8').read();s7=open(d_+'/c07.py',encoding='utf-8').read();s12=open(d_+'/c12.py',encoding='utf-8').read();src=s2;from mathutils import Matrix
s7=s7.replace('((0,.06,.30),(2.1,.20,1.0)),((0,.06,3.0),(2.1,.20,1.84))','((0,.06,.30),(2.08,.20,1.0)),((0,.06,3.0),(2.08,.20,1.84))').replace('m.mul(fl,.85)','m.mul(fl,.36)')
# ---- his window first: the same two lattices as in c02, the hole new
exec("HX,HZ=.045,1.36");SUN=Vector((-.30,.80,-.52)).normalized();n0=set(S.collection.objects);exec(s2[s2.index('# ---- paper'):s2.index('# ---- the room')]);HISP=PAPER
for k_ in('WET','WET2','WET3','WET4'):V_(HISP,k_).default_value=.030
for k_ in('HOLE','HOLE2'):V_(HISP,k_).default_value=.0165
D_=Vector((.156,-.781,-.605)).normalized();ML=Vector((-.455,-.052,.9912));HOLE_W=ML+D_*7.5;TT_=HOLE_W-Vector((-.045,0,1.36));HIS=link(bpy.data.objects.new('his',None));HIS.rotation_euler=(0,0,math.pi);HIS.location=TT_
for o in [q for q in S.collection.objects if q not in n0 and q is not HIS]:o.parent=HIS
# ---- hers: c07 as it is, then the right half swung inwards
n1=set(S.collection.objects);exec(s7[s7.index('HX,HZ=-.225'):s7.index("moon=light('SUN'")]);SUN=Vector((-.30,.80,-.52)).normalized()
for o in(TW,FL):bpy.data.objects.remove(o)
lp.data.energy=0.;lp2.data.energy=0.;OPEN=[]
for o in [q for q in S.collection.objects if q not in n1 and q.type=='MESH']:
    me=o.data;V=np.array([v.co for v in me.vertices]);lo,hi=V.min(0),V.max(0)
    if lo[1]>.10 and hi[1]<.45 and lo[0]>.15 and hi[2]<2.2:o.hide_render=True;continue          # the vase of later years is not there yet
    if o in(MI,) or not(hi[0]-lo[0]>1.9 and hi[2]-lo[2]>.9 and hi[1]-lo[1]<.14 and lo[2]>.75):
        if hi[2]-lo[2]>2.5 and lo[1]>1.:o.hide_render=True                     # the back wall of c07 stands where the lens is
        if abs(lo[2]-.475)<.03 and hi[1]>2.:o.hide_render=True
        continue
    F=[tuple(p.vertices) for p in me.polygons]
    for sg in(-1,1):
        keep=[f for f in F if V[list(f),0].mean()*sg>(-.034 if sg<0 else .034)] if sg>0 else [f for f in F if V[list(f),0].mean()<=.034]
        ix=sorted({i for f in keep for i in f});mp={a:b for b,a in enumerate(ix)}
        if not keep:continue
        VV=V[ix].copy()
        if sg>0:VV[:,0]=np.maximum(VV[:,0],.036)
        else:VV[:,0]=np.minimum(VV[:,0],.034)
        n=mesh(VV,[tuple(mp[i] for i in f) for f in keep],me.materials[0],me.polygons[0].use_smooth)
        if len(o.modifiers):bevel(n,.0022,2)
        if sg>0:hx=Vector((1.02,.0,0));n.matrix_world=Matrix.Translation(hx)@Matrix.Rotation(math.radians(-98),4,'Z')@Matrix.Translation(-hx)
    bpy.data.objects.remove(o)
base_q=MI.rotation_quaternion.copy();nf=(D_-SUN).normalized();yaw_f=math.atan2(nf.x,-nf.y);print('MIRROR ends %.1f deg from square'%math.degrees(yaw_f),flush=True)
# ---- his house, the lane between, lamps on the water
W_=LIME;B=Bag();tx,ty,tz=TT_
for a,b in(((-2.6,.06,1.3),(3.12,.20,3.4)),((2.6,.06,1.3),(3.12,.20,3.4)),((0,.06,.0),(2.08,.20,1.6)),((0,.06,2.55),(2.08,.20,.95))):B.box(a,b)
o=B.done(W_);o.parent=HIS;B=Bag();B.box((0,-.105,.795),(2.32,.21,.055));o=bevel(B.done(sill),.006,3);o.parent=HIS
tilem=plain('hiseave',(.020,.026,.032),(.075,.088,.096),5,.62,.7,.006);B=Bag();rt=np.random.default_rng(4)
for x_ in np.arange(-4.2,4.2,.17):
    for j in range(16):y0=-.95+j*.20;B.tube([(x_+rt.normal(0,.006),y0,2.66+(j*.20)*.50+rt.normal(0,.004)),(x_+rt.normal(0,.006),y0+.23,2.66+(j*.20+.23)*.50+.012)],np.array([.066,.056]),9)
o=B.done(tilem,True);o.parent=HIS;B=Bag();B.box((0,-.40,2.70),(8.6,1.05,.04));o=B.done(sill);o.parent=HIS
WZ=tz-.95;stone=plain('bank',(.050,.058,.058),(.150,.165,.160),3,.6,.8,.012);B=Bag();rb=np.random.default_rng(8)
for k_ in range(3):
    x=-6.
    while x<7.:l=rb.uniform(.5,1.1);B.box((x+l/2,ty+.35+.25*k_+rb.normal(0,.01),WZ+.70-.26*k_),(l*.985,.9,.25));x+=l
bevel(B.done(stone),.02,2);LK=lakemat('lane',(.012,.024,.030),1.5,.004,.05,20.);mesh([(-40,-6.4,WZ),(40,-6.4,WZ),(40,.2,WZ),(-40,.2,WZ)],[(0,1,2,3)],LK)
exec(s12[s12.index("rl=np.random.default_rng(17)"):s12.index("LAMPS=[];tries=0")]);RL=[]
def lotus(p,k=1.,rot=0.,i=0):
    a_=put(LM[i%4],tuple(p),rot,k);b_=link(bpy.data.objects.new('lc',cm.data));b_.location=p;b_.scale=(k,)*3
    for q in(a_,b_):q.color=(1,1,1,1)
    return a_,b_
for i in range(16):p=Vector((rl.uniform(-3.4,3.6),rl.uniform(ty+1.3,-1.6),WZ));RL.append((*lotus(p,rl.uniform(.9,1.2),rl.uniform(0,6),i),p,rl.uniform(0,6.28)))
hl=HOLE_W+Vector((.62,.115,-.545));lotus(hl,1.05,.4,1);hlt=light('POINT',tuple(hl+Vector((0,.05,.13))),None,3.2,(1.,.42,.18),.05,'his lamp')
# ---- her table under the window: lamp, comb, the lock of hair
TZ=.790;tb=wood('table',(.024,.013,.010),(.110,.060,.038),0,7,.34,.5,(.15,.092,.060));B=Bag();[B.box((.25,.145+.17*i,TZ-.02),(2.0,.1685,.04)) for i in range(5)];bevel(B.done(tb),.003,3)
LX=Vector((.395,.315,TZ));near_=lotus(LX,1.0,.2,0)
for q in near_:q.color=(.42,.42,.42,1);q.visible_shadow=False
hlp=light('POINT',tuple(LX+Vector((0,0,.13))),None,4.6,(1.,.52,.26),.05,'her lamp');hlp.visible_glossy=False;NOL=bpy.data.collections.new('not the lamp itself')
for o in S.objects:
    if o.type=='MESH' and o not in near_:NOL.objects.link(o)
hlp.light_linking.receiver_collection=NOL
cb=wood('comb',(.060,.028,.014),(.21,.110,.055),0,20,.34,.3);B=Bag();an=np.linspace(0,math.pi,40);C_=Vector((.085,.395,TZ+.006));ca,sa=math.cos(-.35),math.sin(-.35);rot=lambda x,y,z:(C_.x+x*ca-y*sa,C_.y+x*sa+y*ca,C_.z+z)
B.grid(np.stack([[rot(r_*1.0*math.cos(a),r_*.78*math.sin(a)+.018,z_) for a in an] for r_,z_ in((.026,.0035),(.050,.0040),(.055,.0025),(.055,-.0025),(.050,-.0040),(.026,-.0035),(.026,.0035))]))
for x in np.linspace(-.047,.047,30):B.tube([rot(x,.045*(1-(x/.06)**2)+.010,0),rot(x,-.028+.010*(x/.05)**2,0)],np.array([.00105,.00055]),5)
B.done(cb,True)
hr=M('hair45');q=hr.noise(900,(1,1,1),2);HRM=hr.out(hr.bsdf(hr.ramp(q,(.3,(.006,.006,.008)),(.7,(.022,.020,.024))),.34,spec=.5));B=Bag();rh=np.random.default_rng(12);k=np.linspace(0,1,22);Lh=.185;P0h=np.array([.300,.468,TZ+.007]);cen=np.stack([P0h[0]-Lh*k,P0h[1]+.030*np.sin(k*3.3-.4)+.010*k,0*k+P0h[2]],1)
for i in range(420):
    a,rr=rh.uniform(0,6.28),math.sqrt(rh.random());w_=(.0062*(1-.62*np.exp(-((k-.16)/.05)**2)))*(1+.9*k**2.2);off=np.stack([0*k,rr*math.cos(a)*w_*1.3+.0011*np.sin(k*9+a*3)*k,np.maximum(rr*math.sin(a)*w_*.75,-.0062)],1);e_=rh.uniform(.90,1.) ;B.tube((cen+off)[:max(int(22*e_),6)],.00016,4)
B.done(HRM,True);rdc=plain('redc45',(.26,.012,.010),(.50,.030,.022),60,.7,.5,.0005);B=Bag();c0=cen[int(.16*21)]
for j in range(4):a=np.linspace(0,math.tau,26);B.tube(np.stack([c0[0]+.0022*(j-1.5)+.0010*np.sin(a),c0[1]+.0052*np.cos(a),c0[2]+.0010+.0050*np.sin(a)],1),.00095,6)
for sg,ln in((1,.050),(-1,.038)):u=np.linspace(0,1,16);B.tube(np.stack([c0[0]+.004+sg*.012*u+.006*np.sin(u*4),c0[1]+.004+ln*u*(.85),TZ+.0022+.0075*np.exp(-u*7)],1),.00095,6)
B.done(rdc,True)
# ---- the cord from the mirror over the sill into the room
foot=Vector((-.455,-.069,.8265));E1=Vector((.055,-.040,.8245));E2=Vector((.150,.16,TZ+.004));E3=Vector((.62,.80,TZ+.02));CO=mesh(np.zeros((90*7,3)),[(i*7+j,i*7+(j+1)%7,(i+1)*7+(j+1)%7,(i+1)*7+j) for i in range(89) for j in range(7)],rdc,True)
HT={}
def drape(P):
    """the cord lies ON what is under it: sill, edge of the wall, table. It went through the edge and was seen cut in two"""
    if 'h' not in HT:
        CO.hide_set(True);CO.hide_viewport=True;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();h=[]
        for p in P:
            z=0.
            for dx in(-.0015,0,.0015):
                r=S.ray_cast(dg,Vector((p[0]+dx,p[1],.905)),Vector((0,0,-1)))
                if r[0]:z=max(z,r[1].z)
            h.append(z)
        CO.hide_viewport=False;CO.hide_set(False);bpy.context.view_layer.update();h=np.array(h);HT['h']=h;print('DRAPE',[(round(float(p[1]),3),round(float(p[2]),4),round(float(q),4)) for p,q in zip(P,h)][24:66],flush=True)
    P=P.copy();h=HT['h'];d=np.r_[0,np.cumsum(np.hypot(*np.diff(P[:,:2],axis=0).T))];g=np.linspace(0,d[-1],900);hh=np.interp(g,d,np.where(np.abs(h-P[:,2])<.03,h,P[:,2]-.002))+.0018
    z=np.maximum(np.interp(g,d,P[:,2]),hh)
    top=[0]                                                           # a taut thread over the edges: upper hull within a hand's breadth
    w=int(.030/(g[1]-g[0]));zz=np.array([max(z[max(0,i-w):i+1].max()-0,z[i]) if False else z[i] for i in range(900)])
    for _ in range(60):zz=np.maximum(z,np.convolve(np.pad(zz,4,'edge'),np.ones(9)/9,'valid'))
    n=len(P);gi=np.linspace(0,d[-1],n);return np.stack([np.interp(gi,d,P[:,0]),np.interp(gi,d,P[:,1]),np.interp(gi,g,zz)],1)
def cord(slack,t):
    P=[]
    for a,b,n_,sg in((foot,E1,30,1.),(E1,E2,24,.35),(E2,E3,36,1.)):
        for q in np.linspace(0,1,n_,endpoint=b is E3):p=a.lerp(b,q);w_=slack*sg*math.sin(math.pi*q);P.append((p.x+.10*w_*math.sin(q*7),p.y+(.05*w_*math.sin(q*9) if a is not foot else -.10*w_),max(p.z,(.8235 if p.y<.10 else TZ)+.0018)))
    P=drape(np.array(P));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;u_=np.cross(T,[.1,.2,.97]);u_/=np.linalg.norm(u_,axis=1)[:,None]+1e-9;v_=np.cross(T,u_);return np.concatenate([(P[i]+(u_[i]*np.cos(a)[:,None]+v_[i]*np.sin(a)[:,None])*.0014) for a in[np.arange(7)*math.tau/7] for i in range(90)])
# ---- light: the moon stands over his roof; what the mirror throws is one narrow beam
moon=light('SUN',(0,0,5),None,2.6,(.62,.79,1.),.0085,'moon');moon.rotation_euler=SUN.to_track_quat('-Z','Y').to_euler();ROOMC=bpy.data.collections.new('hers')
for o in S.collection.objects:
    if o.type=='MESH' and o.parent is not HIS:ROOMC.objects.link(o)
moon.light_linking.receiver_collection=ROOMC
m2=light('SUN',(0,0,5),None,.20,(.55,.74,1.),.02,'far');m2.rotation_euler=Vector((.35,-.62,-.70)).to_track_quat('-Z','Y').to_euler()
world((.007,.013,.025),(.022,.036,.054),1.);light('AREA',(1.2,1.6,2.3),(.1,.2,.9),1.6,(.55,.68,1.),1.2,'room').visible_glossy=False
beam=light('SPOT',tuple(ML),tuple(HOLE_W),0.,(.80,.90,1.),.012,'mirrored',spot_size=.031,spot_blend=.35);MI.visible_shadow=True;NB_=bpy.data.collections.new('beam')
for o in HIS.children:
    if o.type=='MESH':NB_.objects.link(o)
beam.light_linking.receiver_collection=NB_
glow=light('POINT',tuple(HOLE_W+Vector((0,-.10,-.02))),None,0.,(.80,.90,1.),.03,'inside')
K=[(0.,.33,1.10,1.40, .205,.470,.80, 47,.88,3.4),(.95,.35,1.12,1.45, .190,.455,.80, 46,.95,3.4),(1.75,.52,1.17,1.80, -.10,.02,1.02, 37,1.50,3.2),(2.35,.58,1.16,1.87, .03,-.25,.88, 37,1.9,3.2),(3.3,.64,1.10,1.91, .545,.40,1.215, 39,7.6,3.4),(4.3,.65,1.04,1.91, .565,.34,1.235, 43,8.2,3.4)]
camera(K,N:=100,sm=.40,shutter=.3)
def setup(f):
    t=f/24;tq=e5(1.10,2.30,t);yw=yaw_f;MI.rotation_quaternion=Matrix.Rotation(yw,3,'Z').to_quaternion()@base_q
    nn=Vector((math.sin(yw),-math.cos(yw),-.05)).normalized();d=(SUN-2*SUN.dot(nn)*nn);beam.rotation_euler=d.to_track_quat('-Z','Y').to_euler();face=max(-SUN.dot(nn),0.);beam.data.energy=5200.*face;glow.data.energy=1.6
    sl=.37;setco(CO,cord(sl,t));flow(LK,t+3,(.03,.05))
    for a_,b_,p,ph in RL:q=p+Vector((.10*t,0,.006*math.sin(t*1.7+ph)));a_.location=q;b_.location=q
    hlp.data.energy=4.6*(1+.06*math.sin(t*6.1)+.04*math.sin(t*11.7));hlt.data.energy=3.2*(1+.06*math.sin(t*5.3+1))
run(setup,expo=.95,glare=.40)
