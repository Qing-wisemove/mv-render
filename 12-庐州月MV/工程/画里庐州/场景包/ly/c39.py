"""烙印、雨进窗, 170.8-181.8 s, one take. The painting is finished, as finished as it will ever be: a seal goes down in its corner and comes up again, 廬州. Then the flame bends, the latch gives, both leaves of the window fly open, and the rain comes in.
The first drop falls beside the seal; the red runs. The lens rises along the silk to the bare moon, where the water will begin (c40)."""
import os
A_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c40.py'),encoding='utf-8').read();SEALV=.935;SEALU=.875;SEALH=.0215                    # where the seal lies: the lower right corner; half its side
# the print, wet, and the single drops, in the material of the silk
PRINT_='''su=m.add(m.mul(m.sub(u,SEALU),SW/(2*SEALH)),.5);sv=m.add(m.mul(m.sub(v,1-SEALV),SH/(2*SEALH)),.5);yi=m.img('hua/yin.png',m.n('CombineXYZ',{0:su,1:sv}).outputs[0],'Non-Color').outputs[0];ptch=m.noise(420,(1,1,1),4,'UV');on=m.val('YIN',0.)
run_=m.n('TexNoise',{'Vector':m.n('Mapping',{'Vector':uv,'Scale':(1.,.10,1)}).outputs[0],'Scale':170.,'Detail':3.}).outputs[0];sv2=m.add(sv,m.mul(m.mul(m.val('RUN',0.),m.step(run_,.44,.62)),.75));y2=m.img('hua/yin.png',m.n('CombineXYZ',{0:su,1:sv2}).outputs[0],'Non-Color').outputs[0];smear=m.mul(m.mul(y2,m.val('RUN2',0.)),.55)
red=m.bsdf(m.mix(ptch,(.165,.014,.010),(.285,.030,.020)),m.sub(.50,m.mul(on,.12)),m.bump(m.add(yi,m.mul(ptch,.3)),.5,.00035),.35);s_=m.mixsh(m.mul(on,m.mt('MAXIMUM',m.mul(yi,m.step(ptch,.18,.40)),smear)),s,red)
dr=[];wetv=0.
for i in range(9):                                            # single drops: dark round stains that spread in the threads, with a bright skin at first
    rr=np.random.default_rng(40+i);cu,cv=((SEALU-.052,SEALV-.034) if i==0 else (rr.uniform(.45,.98),rr.uniform(.60,.97)));dx=m.mul(m.sub(u,cu),SW);dy=m.mul(m.sub(v,1-cv),SH);rd=m.mt('SQRT',m.add(m.mul(dx,dx),m.mul(dy,dy)));nz=m.mul(m.sub(m.noise(150,(1,1,1),5,'UV'),.5),.010);sp=m.val('D%d'%i,-1.);wetv=m.mt('MAXIMUM',wetv,m.sub(1.,m.step(m.sub(m.add(rd,nz),sp),-.0012,.0012)));dr.append((4.95+.0 if i==0 else 5.5+.34*i+rr.uniform(-.1,.1),rr.uniform(.007,.013)))
dkn=m.mixsh(m.mul(wetv,.42),s_,m.bsdf(m.mix(1.,base,(.42,.44,.48),'MULTIPLY'),.22,nor,.45));SILK=m.out(dkn)
# In the close-up there is no rain or run-off yet. Retain the silk,
# pigment map, thread normals and colour from c40. Mask the thin oil
# coat with the ink itself. There is no luminous or camera-facing decal.
DRY_SILK=SILK
oil=m.val('Fresh paste',0.)
grain=m.step(ptch,.35,.68)
glaze=m.mul(oil,m.add(.24,m.mul(.46,grain)))
pulp=m.add(yi,m.mul(ptch,.30))
skin=m.bump(pulp,.50,.00035)
# A slightly smoother skin on the ridges reflects the real lamp and window.
fresh_red=m.bsdf(m.mix(ptch,(.165,.014,.010),(.285,.030,.020)),
                 m.sub(.38,m.mul(glaze,.22)),skin,m.add(.35,m.mul(.18,glaze)),
                 **{'Coat Weight':glaze,'Coat Roughness':.29,
                    'Coat IOR':1.46,'Coat Normal':skin})
print_mask=m.mul(on,m.mul(yi,m.step(ptch,.18,.40)))
early=m.mixsh(print_mask,s,fresh_red)
output=next(n for n in m.N if n.type=='OUTPUT_MATERIAL')
# Keep the inherited graph for later frames intact. Isolate a copy of the
# pre-rain surface with no dependencies on the nine wet footprints.
early_node_name=early.node.name
EARLY_SILK=DRY_SILK.copy()
EARLY_SILK.name='Silk during impression'
tree=EARLY_SILK.node_tree
tree.links.new(tree.nodes[early_node_name].outputs[0],tree.nodes[output.name].inputs[0])

'''
assert A_src.count('SILK=m.out(s)')==1;A_src=A_src.replace('SILK=m.out(s)','exec(PRINT_)');exec(A_src[:A_src.index("K=[(0.")]);N=268
OUT=os.path.abspath(OUT)
SQ=place(SEALU,SEALV,-.062)
# the print, wet, in the material of the silk
# ---- the seal: a block of old soapstone; its upper part is out of the picture, so is whoever holds it
st=M('soap');q=st.noise(26,(1,1,.6),7,dist=.8);q2=st.noise(9,d=5);z_=st.xyz()[2];cs=st.ramp(st.add(st.mul(q,.6),st.mul(q2,.4)),(.32,(.090,.050,.028)),(.52,(.255,.170,.100)),(.72,(.420,.320,.210)));cs=st.mix(st.sub(1.,st.step(z_,.0006,.0042)),cs,(.30,.020,.014));SB=st.out(st.bsdf(cs,.26,st.bump(q,.2,.0008),.45,**{'Subsurface Weight':.12,'Subsurface Radius':(.006,.003,.002)}))
B=Bag();B.box((0,0,.052),(2*SEALH*.985,2*SEALH*.985,.104));SE=bevel(B.done(SB),.0011,3);SE.rotation_mode='XYZ'
pb=plain('paste box',(.36,.44,.40),(.52,.60,.54),14,.16,.1);B=Bag();pc=place(1.115,.90,-.062);pc=Vector((pc.x,pc.y,pc.z));B.lathe(prof([(0,.002),(.034,.002),(.040,.008),(.041,.020),(.0385,.0215),(.036,.012),(0,.011)],6),(pc.x,pc.y,DZ-(-pc.y)*math.sin(TILT)),46);B.done(pb,True);cp=plain('cinnabar paste',(.24,.012,.009),(.46,.034,.020),160,.5,.8,.0016);B=Bag();B.lathe(prof([(0,.0165),(.018,.0160),(.030,.0142),(.0362,.0122)],6),(pc.x,pc.y,DZ-(-pc.y)*math.sin(TILT)),46);B.done(cp,True)
SO.data.materials[0]=SILK;swing(1.5,-1.5);dl=[]
dm=M('fdrop');DMT=dm.out(dm.bsdf((.75,.85,.92),.03,spec=.6,**{'Transmission Weight':.92,'IOR':1.33}))
B=Bag();B.lathe(prof([(0,-1.),(.72,-.7),(1.,0),(.66,.72),(0,1.05)],4),(0,0,0),14);d0=B.done(DMT,True);d0.hide_render=True
for i,(td,rad) in enumerate(dr):o=link(bpy.data.objects.new('drop%d'%i,d0.data));o.visible_shadow=False;dl.append(o)
PTS=[place(SEALU-.052,SEALV-.034,-.062)]+[place(np.random.default_rng(40+i).uniform(.45,.98),0.,-.062) for i in range(1,9)]
for i in range(1,9):rr=np.random.default_rng(40+i);cu,cv=rr.uniform(.45,.98),rr.uniform(.60,.97);PTS[i]=place(cu,cv,-.062)
lp.location=(.60,-.40,1.03);lp.data.energy=6.5;
c1=lambda dx,dy,dz,tx=0,ty=0,tz=0:(SQ.x+dx,SQ.y+dy,SQ.z+dz,SQ.x+tx,SQ.y+ty,SQ.z+tz)
MO=at(.205,.545)
K=[(0.,*c1(-.085,-.225,.150,.0,.002,.016),58,.28,3.6),(1.5,*c1(-.080,-.215,.165,-.0,.002,.010),58,.28,3.6),(3.0,*c1(-.055,-.175,.205,-.004,.004,.0),58,.275,3.8),(4.2,*c1(-.07,-.20,.215,-.012,.012,.0),54,.29,3.8),(5.7,*c1(-.13,-.30,.30,-.09,.06,.02),46,.45,3.6),(7.5,-.02,-1.16,1.20,.02,-.12,1.03,30,1.15,4.2),(9.2,MO.x+.10,MO.y-.62,MO.z+.02,MO.x-.0,MO.y,MO.z-.02,42,.63,3.6),(11.0,MO.x+.12,MO.y-.40,MO.z+.02,MO.x,MO.y,MO.z,50,.42,3.4)]
V_(SILK,'CAN').default_value=0.
camera(K,N,sm=.36,shutter=.3)
W0=26.;print('YIN',tuple(round(q,3) for q in SQ),flush=True)
def wind_light(t):
    """One gust. The wick leans, then rises again in a quieter pool of light."""
    lean=e5(3.55,5.36,t)*(1.-e5(5.36,7.35,t))
    wick=1.-.225*e5(3.64,5.94,t)-.102*lean
    lp.data.energy=6.5*wick*(1.-e(8.2,8.7,t))
    lp.location=(.60-.010*lean,-.40-.025*lean,1.03-.005*lean)
    op=e(3.00,5.35,t)          # the wind takes more than two seconds to push the two leaves open
    w_.data.energy=W0*(.05+.95*op)
    tail=max(t-5.30,0.)
    wob=math.exp(-tail*1.7)*math.sin(tail*7.6)
    swing(1.5+56.5*op**1.15+1.8*wob,-1.5-99.5*op**1.2-2.4*wob)


# A rigid, lapped working face. The upper arrises retain the original worn
# radius. A fine radius on the last tenth of a millimetre keeps the entire
# 504/512-wide border of yin.png inside the bearing surface.
def make_foot():
    rings = [
        (0.,      .021430, .00018),
        (.000025, .021480, .00022),
        (.00009,  .021500, .00024),
        (.00045,  .021488, .00032),
        (.00112,  .021300, .00072),
        (.00200,  .0211775,.00110),
        (.10290,  .0211775,.00110),
        (.10345,  .021030, .00095),
        (.10386,  .020630, .00055),
        (.10400,  .020150, .00008),
    ]
    verts, faces = [], []
    count = 16
    for z,half,r in rings:
        for j in range(4):
            a = j*math.pi/2
            x = (half-r)*(1 if j in (0,3) else -1)
            y = (half-r)*(1 if j in (0,1) else -1)
            for k in range(4):
                b = a + k*math.pi/6
                verts.append((x+r*math.cos(b), y+r*math.sin(b), z))
    for j in range(len(rings)-1):
        for k in range(count):
            a, b = j*count+k, j*count+(k+1)%count
            faces.append((a,b,b+count,a+count))
    faces.append(tuple(range(count-1,-1,-1)))
    faces.append(tuple(range(len(verts)-count,len(verts))))
    return mesh(verts,faces,SB,name='Lapped seal')

# Use the exact opening geometry and shader at the head of the original take.
# All subsequent frames use the same solid from the air to the peel and exit.
OPENING = SE
SE = make_foot()
SE.rotation_mode='QUATERNION'
HX_FOOT=.02143
# Best-fit shallow tangent of the silk *under load*. The desk rises towards
# the far edge (+Y). The extra slope follows the broad undulation of cloth().
AX, AY = -.012, math.tan(TILT)+.020
NORMAL = Vector((-AX,-AY,1.)).normalized()
SIDE = Vector((1.,0.,AX)).normalized()
BACK = NORMAL.cross(SIDE)
BASIS = Matrix((SIDE,BACK,NORMAL)).transposed()
SEATED = BASIS.to_quaternion()
REST = cloth(0.)
DX = REST[...,0]-SQ.x
DY = REST[...,1]-SQ.y
# Even the four vertices of every triangle crossed by the rim are coplanar.
# Beyond them the compression feathers out over the fibres, in metres.
PAD = (1.-ss(.0295,.048,abs(DX)))*(1.-ss(.0265,.043,abs(DY)))
def pressure(f):
    landing = e(12.75,15.,f)
    load = e5(15.,23.,f) - .10*e5(25.,38.,f)
    return .0012-.00068*landing-.00064*load
def seal_motion(f):
    t=f/FPS
    down=e5(.10,.62,t)
    lift=e5(1.90,2.75,t)
    angle=.13*e5(1.62,1.95,t)*(1.-.4*lift)
    height=pressure(f)+.045*(1.-down)
    return down,lift,angle,height
def pose(f):
    down,lift,angle,height=seal_motion(f)
    align=e5(2.,13.,f)
    approach=Euler((-TILT+.012*(1.-down),0.,.02*(1.-down)),'XYZ').to_quaternion()
    # Rotate about the left contact line, never about the centre of the stamp.
    q=approach.slerp(SEATED,align) @ Quaternion((0.,1.,0.),-angle)
    pivot=Vector((-HX_FOOT,0.,0.))
    p=Vector((SQ.x,SQ.y,SQ.z+height))
    if angle>0.:
        p+=BASIS @ pivot-q @ pivot
    p+=Vector((.030,-.020,.17))*lift
    return p,q
def depress(V,f):
    if f<13 or f>55:
        return
    down,lift,angle,height=seal_motion(f)
    plane=SQ.z+height+AX*DX+AY*DY
    rest=V[...,2]
    # The high threads touch first. Once down, the entire face bears on silk.
    contact=np.minimum(rest,plane)
    contact+=e(13.,15.,f)*(plane-contact)
    # Each strip can spring back only after the corresponding part is clear.
    # Leave one mesh cell at the hinge to support its low corner.
    clearance=np.maximum(0.,DX+HX_FOOT-.008)*math.tan(angle)+.165*lift
    recovery=ss(.00014,.0042,clearance)*e(38.9,48.5,f)
    V[...,2]=rest+PAD*(1.-recovery)*(contact-rest)

# Bake the rigid transform using absolute frame times for Cycles shutter
# samples. The cloth, ink and illumination are evaluated independently.
for key in range(-2,73):
    SE.location,SE.rotation_quaternion=pose(key)
    SE.keyframe_insert('location',frame=key)
    SE.keyframe_insert('rotation_quaternion',frame=key)
OPENING.location=(SQ.x,SQ.y,SQ.z+.0012+.045)
OPENING.rotation_euler=(-TILT+.012,0.,.02)

def setup(f):
    t=f/FPS
    OPENING.hide_render=f!=0
    SE.hide_render=(f==0 or t>2.9)
    mat=EARLY_SILK if 0<f<90 else DRY_SILK
    if SO.data.materials[0]!=mat:
        SO.data.materials[0]=mat
    # Transfer is complete while the print is still hidden by the solid.
    # The reveal is geometric; there is no timed opacity change on the lift.
    V_(mat,'YIN').default_value=e5(15.,20.,f)
    V_(EARLY_SILK,'Fresh paste').default_value=e(15.,21.,f)*(1.-e5(54.,88.,f))
    V_(mat,'CAN').default_value=0.
    V_(DRY_SILK,'RUN').default_value=.9*e(5.2,8.4,t)
    V_(DRY_SILK,'RUN2').default_value=e(5.1,6.6,t)
    wind_light(t)
    V=REST.copy()
    depress(V,f)
    V[...,1]-=(.030*math.exp(-max(t-4.7,0)*.9)*np.sin(np.clip((t-4.7)*5.5-(1-gv)*2.2,0,20))*(t>4.7))*ss(.46,.10,gv)*(.55+.45*np.sin(gu*3+t))
    setco(SO,V)
    R_=rain(t);setco(RO_,R_);RO_.hide_render=t<4.6
    for i,((td,rad),o,p) in enumerate(zip(dr,dl,PTS)):
        h=t-td;V_(SILK,'D%d'%i).default_value=-1. if h<0 else rad*(.55+.45*e(0,1.4,h))*(1-math.exp(-h*22));o.hide_render=not(-.30<h<0);zq=p.z+.5*9.8*h*h+1.6*(-h) if h<0 else p.z;o.location=(p.x+.5*h,p.y-.9*(-h)*-1,zq);k_=.0027;o.scale=(k_*.9,k_*.9,k_*1.5)
    for k,im in IM.items():
        if f==0:im.filepath=os.path.join(here,'xi','%s0000.%s'%(k,'png' if k=='h' else 'jpg'));im.reload()
run(setup,expo=.80,glare=.18,bounces=5)
