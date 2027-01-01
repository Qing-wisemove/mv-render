"""c03 · 27.05-32.4 s. A veil of red gauze breathing before a lamp; a celadon censer; the shadow of a sleeve comes, adds incense, and goes."""
import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py'),encoding='utf-8').read())
N=144;FOG=(.105,.158,.185);FK,FLOW,FH=.0030,2.4,3.2;exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'ye.py'),encoding='utf-8').read())
def gauze(name,c,op,thr=1500.):
    """woven silk gauze: threads up and down, open between them; light passes, folds seen edge-on grow dense"""
    m=M(name);u,v,_=m.n('SeparateXYZ',{0:m.co('UV')}).outputs;slub=m.noise(420,(1,.02,1),3,'UV');slub2=m.noise(420,(.02,1,1),3,'UV',loc=(2,1,0));lw=m.n('LayerWeight',{0:.5}).outputs['Facing'];den=m.mt('MINIMUM',m.add(op,m.add(m.mul(m.mt('POWER',lw,2.4),.75),m.mul(m.sub(m.add(slub,slub2),1.),.10))),.97);col=m.mix(m.mul(slub,.6),c,[q*1.5 for q in c])
    tr=m.n('BsdfTranslucent',{'Color':[min(1,q*1.25) for q in c]}).outputs[0];df=m.n('BsdfPrincipled',{'Base Color':col,'Roughness':.55,'Sheen Weight':.35,'Sheen Roughness':.4}).outputs[0];return m.out(m.mixsh(den,m.n('BsdfTransparent',{0:(1.,.93,.90)}).outputs[0],m.mixsh(.62,df,tr)))
def drape(x0,x1,y,z0,z1,mat,seed,pl=15,amp=.030,nu=420,nv=90):
    u=np.linspace(0,1,nu);v=np.linspace(0,1,nv);U,Vv=np.meshgrid(u,v,indexing='ij');r=np.random.default_rng(seed);ph=r.uniform(0,6.3,6);G=np.zeros((nu,nv,3));o=gridmesh(np.stack([U,0*U,Vv],-1),mat,np.stack([U*(x1-x0),Vv*(z1-z0)],-1))
    base=U*pl*math.tau+1.6*fb(U*4,seed,3);thread=fb(U*9,seed+2,3)
    def at(t):
        d=1-Vv;s=.45+.75*d;w=.030*d**1.6*np.sin(1.15*t+U*5.2+ph[0]+d*1.6)+.016*d**1.4*np.sin(1.9*t+U*9.7+ph[1]+d*2.7)+.040*d**2*np.sin(.62*t+ph[2]+U*2.1);wa=np.sin(base+.9*d*np.sin(.55*t+U*7+ph[3])+.35*d*thread);wa=wa+.28*np.sin(2*base+ph[4]);x=x0+(x1-x0)*U+.010*s*np.cos(base)+.05*d**2*np.sin(.62*t+ph[2]);return np.stack([x,y+amp*s*wa+w,z0+(z1-z0)*Vv+.006*d*np.sin(U*40+seed)],-1)
    return o,at
RED=gauze('red',(.36,.055,.048),.20);RED2=gauze('red2',(.30,.050,.046),.16);D=[drape(.13,1.5,.02,.55,2.7,RED,1,6,.050),drape(.42,1.9,.20,.55,2.7,RED2,2,7,.055)]
# ---- low table with the censer; the lamp stands behind the gauze
lac=wood('lacq',(.016,.012,.011),(.060,.040,.032),0,6,.30,.45);B=Bag();B.box((0,-.36,.80),(2.6,.62,.045));B.box((0,-.36,.755),(2.5,.56,.05));bevel(B.done(lac),.006,4)
cel=M('cel');n_=cel.noise(3,d=5);cr=cel.n('TexVoronoi',{'Vector':cel.co(),'Scale':85.},feature='DISTANCE_TO_EDGE').outputs[0];c=cel.ramp(n_,(.35,(.20,.33,.275)),(.65,(.34,.48,.40)));c=cel.mix(cel.mul(cel.sub(1.,cel.step(cr,.0,.018)),.28),c,(.12,.19,.15));CEL=cel.out(cel.bsdf(c,.16,spec=.55,**{'Coat Weight':.6,'Coat Roughness':.05}))
CX,CY,CZ=-.100,-.365,.8225;B=Bag();B.lathe(prof([(0,.024),(.034,.024),(.052,.031),(.0615,.048),(.0605,.062),(.052,.074),(.047,.082),(.0485,.090),(.055,.097),(.0555,.100),(.052,.1005),(.046,.094),(.043,.084),(.045,.076),(.040,.070),(0,.068)]),(CX,CY,CZ),96);B.done(CEL,True);B=Bag()
for i in range(3):a=i*math.tau/3+.5;B.lathe(prof([(0,.034),(.012,.032),(.0135,.024),(.010,.010),(.011,.002),(.0085,0),(0,0)],6),(CX+.036*math.cos(a),CY+.036*math.sin(a),CZ),24)
for sg in(-1,1):a=np.linspace(-.3,math.pi+.3,24);B.tube(np.stack([CX+sg*(.0535+.004*np.sin(a)),CY+.0105*np.cos(a),CZ+.098+.018*np.sin(a)],1) if False else np.stack([CX+sg*.0535+0*a,CY+.0105*np.cos(a),CZ+.098+.020*np.sin(a)],1),.0026,12)
B.done(CEL,True)
ash=plain('ash',(.20,.185,.17),(.42,.40,.37),60,.95,.9,.002);B=Bag();q=np.linspace(0,1,12);B.lathe([(.0445*(1-k_),.074+.010*k_**1.5) for k_ in q],(CX,CY,CZ),40);B.done(ash,True);EM=glowm('ember',(1.,.22,.04),0.);B=Bag();B.lathe([(0,.084),(.004,.0845),(.0045,.088),(.003,.0905),(0,.091)],(CX,CY,CZ),16);B.done(EM,True)
B=Bag();B.lathe(prof([(0,0),(.028,0),(.033,.003),(.0345,.016),(.034,.030),(.029,.035),(0,.0375)]),(CX+.20,CY+.05,CZ),64);B.lathe([(0,.036),(.0035,.037),(.006,.042),(.004,.047),(0,.048)],(CX+.20,CY+.05,CZ),24);B.done(CEL,True)      # incense box
# ---- the old book of his childhood, open at the same page, now wholly in lamplight
exec(open(os.path.join(here,'zhi.py'),encoding='utf-8').read())
def pagem(name,png):m=M(name);i=int(png[2]);return m.out(oldpage(m,png,None,'ye3.png',True,i*3.1))
BKX,BKY,BKA=-.315,-.50,.16;ca,sa=math.cos(BKA),math.sin(BKA)
def leafg(sg,h_,wf=1.,ck=(0.,1.)):s=np.linspace(0,1,36);x=sg*s*.14086*wf;z=h_*(1-np.exp(-s*9))*(1-.10*s)+.0035*np.sin(np.pi*s);v=np.linspace(-.5,.5,44)*.208;X_=np.broadcast_to(x[:,None],(36,44));Y_=np.broadcast_to(v[None],(36,44));return np.stack([BKX+X_*ca-Y_*sa,BKY+X_*sa+Y_*ca,CZ+.004+z[:,None]+cockle(s[:,None],v[None]/.208,ck[0],ck[1])],-1)
u_,v_=np.meshgrid(np.linspace(0,1,36),np.linspace(0,1,44),indexing='ij');gridmesh(leafg(-1,.0145),pagem('pl','ye0.png'),np.stack([1-u_,v_],-1));gridmesh(leafg(1,.0155),pagem('pr','ye2.png'),np.stack([u_,v_],-1));B=Bag()
for sg in(-1,1):
    for i in range(16):B.grid(leafg(sg,.0146*(i+.3)/17.0-.0003,1+np.random.default_rng(i*2+(sg>0)).normal(0,.0045),(0.,.90+.05*i/16)))
B.done(plain('leaves',(.27,.205,.120),(.50,.41,.27),45,.95,.4,.0006));B=Bag();B.box((BKX,BKY,CZ+.0012),(.292,.216,.0024),BKA);B.done(plain('cover',(.030,.040,.050),(.062,.076,.088),90,.8,.4,.0006))
light('SPOT',(LX_:=.10,-.10,1.62),(BKX,BKY,CZ),4.4,(1.,.62,.32),.06,'booklight',spot_size=.55,spot_blend=.9)
# ---- lamp behind: an oil lamp on a bronze stand, its shade of silk
LX,LY,LZ=-.535,-.27,CZ;fw=wood('lampframe',(.020,.011,.008),(.078,.042,.028),2,40,.42,.4)      # a six-sided paper lamp on low curved feet, Song fashion: thin wooden ribs, silk paper behind them
B=Bag();RL_=.058;Z0_,Z1_=LZ+.030,LZ+.176;c6=[np.array([math.cos(q*math.pi/3+.26),math.sin(q*math.pi/3+.26)]) for q in range(6)];at_=lambda q,r_,z:(LX+c6[q%6][0]*r_,LY+c6[q%6][1]*r_,z)
for q in range(6):
    B.tube([at_(q,RL_*.98,Z0_-.004),at_(q,RL_*1.05,(Z0_+Z1_)/2),at_(q,RL_*.98,Z1_+.004)],.0028,12);B.tube([at_(q,RL_*.98,Z0_),at_(q,RL_*1.02,LZ+.016),at_(q,RL_*1.20,LZ+.004),at_(q,RL_*1.27,LZ+.0015)],np.array([.0034,.0034,.0030,.0022]),12)
    for z_,rr in((Z0_,.0030),(Z1_,.0030),(Z0_+.022,.0015),(Z1_-.022,.0015)):f_=.98 if z_ in(Z0_,Z1_) else 1.0;B.tube([at_(q,RL_*f_,z_),at_(q+1,RL_*f_,z_)],rr,10)
    p0,p1=np.array(at_(q,RL_*1.0,0.)),np.array(at_(q+1,RL_*1.0,0.))
    for w_ in(.36,.64):m_=p0*(1-w_)+p1*w_;B.tube([(*m_[:2],Z0_),(*m_[:2],Z0_+.022)],.0012,8);B.tube([(*m_[:2],Z1_-.022),(*m_[:2],Z1_)],.0012,8)
    B.tube([at_(q,RL_*.98,Z1_+.002),at_(q,RL_*.45,Z1_+.012)],.0022,8)
B.tube([(LX,LY,LZ+.034),(LX,LY,LZ+.040)],.030,40,True);B.done(fw,True);B=Bag();B.lathe(prof([(0,Z1_+.012),(.022,Z1_+.012),(.025,Z1_+.015),(.020,Z1_+.019),(.006,Z1_+.022),(.0075,Z1_+.029),(0,Z1_+.034)],6),(LX,LY,0),36);B.done(fw,True)
sh=M('shade');k=sh.noise(70,(1,1,.10),5);k2=sh.noise(14,d=5);x_,y_,z_=sh.xyz();gl=sh.mul(sh.sub(z_,LZ+.082),1/.060);fall=sh.mt('EXPONENT',sh.mul(sh.mul(gl,gl),-.80));SHD=sh.out(sh.n('Emission',{0:sh.ramp(fall,(.15,(.62,.22,.075)),(.55,(.95,.46,.19)),(1.,(1.,.70,.40))),1:sh.mul(fall,sh.add(.72,sh.add(sh.mul(k,.42),sh.mul(k2,.30))))}).outputs[0]);B=Bag()
for q in range(6):
    u_=np.linspace(0,1,9);v_=np.linspace(0,1,12);U,V2=np.meshgrid(u_,v_,indexing='ij');a0,a1=np.array(at_(q,RL_*.965,0)),np.array(at_(q+1,RL_*.965,0));P=a0*(1-U[...,None])+a1*U[...,None];P[...,2]=Z0_+(Z1_-Z0_)*V2;B.grid(P)
B.done(SHD,True).visible_shadow=False
lp=light('POINT',(LX,LY,LZ+.085),None,1.5,(1.,.54,.24),.030,'lamp')
# ---- open to the lake: no wall behind, the night of the whole film
lk=lakemat(tint=(.012,.028,.034),sc=.55,rough=.03);mesh([(-900,1.2,-1.5),(900,1.2,-1.5),(900,1600,-1.5),(-900,1600,-1.5)],[(0,1,2,3)],lk);hm=hillmat('hm',(.016,.030,.038),(.050,.074,.086))
for a in((-95,300,150,90,40,1),(40,360,170,100,46,2),(150,330,150,90,36,3),(-230,380,180,100,54,4),(-20,560,300,130,78,6)):hill(*a,hm)
MD=Vector((-.205,1.,.250)).normalized();mn=glowm('moon',(.93,.92,.84),1.35);B=Bag();a=np.linspace(0,math.tau,96,endpoint=False);u=MD.cross(Vector((0,0,1))).normalized();v=u.cross(MD);B.add([tuple(MD*900+(u*math.cos(q)+v*math.sin(q))*36) for q in a],[tuple(range(96))]);B.done(mn)
w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;q=w.node_tree;NN=q.nodes;LL=q.links;NN.clear();tc=NN.new('ShaderNodeTexCoord');sp=NN.new('ShaderNodeSeparateXYZ');LL.new(tc.outputs['Generated'],sp.inputs[0]);cr=NN.new('ShaderNodeValToRGB');E_=cr.color_ramp.elements;E_[0].position,E_[0].color=0.,(.105,.158,.185,1);E_[1].position,E_[1].color=.7,(.012,.030,.050,1);c1=E_.new(.12);c1.color=(.088,.142,.172,1);c2=E_.new(.32);c2.color=(.036,.072,.100,1);LL.new(sp.outputs['Z'],cr.inputs[0]);dt=NN.new('ShaderNodeVectorMath');dt.operation='DOT_PRODUCT';dt.inputs[1].default_value=MD;LL.new(tc.outputs['Generated'],dt.inputs[0]);pw=NN.new('ShaderNodeMath');pw.operation='POWER';mx=NN.new('ShaderNodeMath');mx.operation='MAXIMUM';LL.new(dt.outputs['Value'],mx.inputs[0]);mx.inputs[1].default_value=0;LL.new(mx.outputs[0],pw.inputs[0]);pw.inputs[1].default_value=60;hz=NN.new('ShaderNodeMix');hz.data_type='RGBA';hz.blend_type='ADD';hz.inputs[6].default_value=(0,0,0,1);LL.new(cr.outputs[0],hz.inputs[6]);hz.inputs[7].default_value=(.20,.25,.25,1);LL.new(pw.outputs[0],hz.inputs[0]);bg=NN.new('ShaderNodeBackground');LL.new(hz.outputs[2],bg.inputs[0]);wo=NN.new('ShaderNodeOutputWorld');LL.new(bg.outputs[0],wo.inputs[0])
sn=light('SUN',(0,0,5),None,1.0,(.66,.82,1.),.02,'moonl');sn.rotation_euler=(-MD).to_track_quat('-Z','Y').to_euler();sn.visible_glossy=False
# ---- Ember and paper share the same drifting plume.
OUT=os.path.abspath(OUT)
exec(open(os.path.join(here,'incense.py'),encoding='utf-8').read())
incense_update=plume()
light('AREA',(-1.5,-1.9,2.3),(CX,CY,.9),5.0,(.50,.68,.92),1.6,'cool').visible_glossy=False
# it begins exactly over the page where the shot before ended; only the light is another; then the lens draws back and ten years have gone
K=[(0.,-.269,-.797,1.160, -.365,-.461,.843, 39,.44,3.8),(.75,-.272,-.806,1.163, -.363,-.461,.844, 39,.45,3.8),(2.7,-.45,-1.30,1.195, -.285,-.37,.885, 40,.98,2.6),(4.3,-.29,-1.21,1.12, -.17,-.23,1.02, 43,.90,2.1),(6.0,-.14,-1.13,1.16, -.10,-.2,1.19, 46,.76,2.0)]
travel(K,N)
def setup(f):
    t=f/24;flow(lk,t,(.03,-.05))
    for o,at in D:setco(o,at(t+3.))
    incense_update(f)
    V_(EM,'E').default_value=2.2+3.*e(1.9,2.4,t)*(1-e(2.6,3.6,t));lp.data.energy=1.5*(1+.012*math.sin(t*5.1)+.008*math.sin(t*8.3))
run(setup,trans=256,expo=1.05,glare=.35)
