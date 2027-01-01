"""c18 · 87.0-91.0 s. From his dark room, through rain and a wet bamboo blind, up to her window across the water: one warm lamp behind the paper. A second comes from within the room, nearer and nearer, until the two lights lie one in the other. Then the blind goes down. Nobody is seen, and nothing is explained."""
import os
C19=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'c19.py'),encoding='utf-8').read()
loft=C19[:C19.index("al=lambda d,off=(0,0,0),k=1.:")]
# Both lattice windows reuse the paper shader in c02. Resolve the name
# before c07 and c19 extract that shader, without changing the shared sets.
exec(loft)
N=98
OUT=os.path.abspath(OUT)
exec(open(os.path.join(here,'yu.py'),encoding='utf-8').read())
for n_ in HERSP.node_tree.nodes:
    if n_.type=='BSDF_TRANSLUCENT':n_.inputs[0].default_value=(.92,.86,.74,1)
for o in list(S.collection.objects):                          # his own window is open; what stood in its place is out of sight
    if o.type=='MESH' and o not in HERS and o.parent is None and o is not bo_:
        V=np.array([v.co for v in o.data.vertices]) if len(o.data.vertices) else np.zeros((1,3));w=np.array([o.matrix_world@Vector(v) for v in V[::max(1,len(V)//40)]])
        if w[:,1].max()>-1.6:o.hide_render=True
for o in(TW,FL):o.hide_render=True
BLZ.node_tree.nodes['GL'].outputs[0].default_value=.03;moon.data.energy=0.;spot.data.energy=0.;bounce.data.energy=0.;ml.data.energy=.10
loc=lambda x,y,z:E_.matrix_world@Vector((x,y,z));bpy.context.view_layer.update()
la=light('POINT',tuple(loc(.34,.17,1.22)),None,2.6,(1.,.56,.24),.021,'first');lb_=light('POINT',tuple(loc(-.9,2.2,1.5)),None,0.,(1.,.60,.28),.021,'second');rm_=light('AREA',tuple(loc(0,1.5,1.7)),tuple(loc(0,0,1.4)),1.1,(1.,.50,.22),1.3,'her room');rm_.data.energy=.30
# ---- rain between the houses
rm=M('rain');RN=rm.out(rm.mixsh(.72,rm.n('Emission',{0:(.42,.56,.66),1:.36}).outputs[0],rm.n('BsdfTransparent').outputs[0]));RN.cycles.emission_sampling='NONE';r=np.random.default_rng(3);RD=[(r.uniform(-1.4,2.6)*(1-.30*y),y,r.uniform(0,7),r.uniform(6.2,7.6),r.uniform(.16,.34),r.uniform(.0005,.0010)*(.6-.25*y)) for y in -(.25+5.2*r.random(1100)**.8)]
def rain(t):
    V=[]
    for x,y,p,sp,l,w in RD:z=8.-((p+sp*t)%7.);x_=x+.09*(8-z);V+=[(x_-w,y,z),(x_+w,y,z),(x_+w+.09*l,y,z-l),(x_-w+.09*l,y,z-l)]
    return V
RO_=mesh(rain(0.),[(4*i,4*i+1,4*i+2,4*i+3) for i in range(len(RD))],RN);RO_.visible_shadow=False
# ---- the blind: split bamboo on four cords, still wet; it hangs inside the opening of his window
bm_=wood('blind',(.034,.024,.013),(.135,.098,.056),0,20,.30,.4);B=Bag();NB=190;rb=np.random.default_rng(6)
for i in range(NB):z=i*.0076+rb.normal(0,.0004);u=np.linspace(-.95,.95,9);B.tube(np.stack([u,0*u+rb.normal(0,.0006),0*u+z+.0010*np.sin(u*3+i)],1),.0019,6)
B.tube([(-.97,0,-.012),(.97,0,-.012)],.0105,14,True);BL=B.done(bm_,True);B=Bag()
for x in(-.62,-.20,.24,.66):
    for sg in(-1,1):B.tube([(x,sg*.0028,-.02),(x+.002,sg*.0028,NB*.0076)],.0009,5)
BC=B.done(plain('bcord',(.16,.13,.09),(.30,.25,.18),60,.9,.3));dm=M('bdrop');DM=dm.out(dm.bsdf((.62,.72,.78),.03,spec=.6,**{'Transmission Weight':.9,'IOR':1.33}));B=Bag()
for i in range(34):x=rb.uniform(-.9,.9);s_=rb.uniform(.0014,.0030);B.lathe(prof([(0,-1.3*s_),(.75*s_,-.7*s_),(.9*s_,0),(.45*s_,.8*s_),(0,1.1*s_)],3),(x,-.002,-.0245-s_),10)
BD=B.done(DM,True)
light('AREA',(.6,-1.2,2.6),(0,-.1,1.4),2.2,(.50,.68,1.),.9,'wet sky').visible_glossy=True
WC=loc(.02,0,1.36)
K=[(0.,.18,.66,1.18, WC.x-.05,WC.y,WC.z-.45, 62,7.6,2.6),(2.6,.13,.60,1.20, WC.x-.02,WC.y,WC.z-.30, 68,7.5,2.6),(3.35,.12,.59,1.203, WC.x-.01,WC.y,WC.z-.29, 69,7.5,2.6),(4.2,.11,.58,1.205, WC.x-.01,WC.y,WC.z-.28, 70,.62,2.6)]
CAM=camera(K,N,sm=.4,shutter=.3)
def beyond_eave():
    # Keep the original smoothed trajectory and all of its derivatives at 24.
    # Parallel translation first, then a slow descent to the low window view.
    P=soft(np.array([rail(f/FPS,K) for f in range(-2,N+3)]),.4)
    up=Vector((0,0,1))
    v0=Vector(P[6,3:6]-P[6,:3])
    right=v0.cross(up).normalized()
    # The rolled blind is at z=1.93. Stay below the lower rail even at the
    # top of the field of view as the house comes clear of the post.
    rise=.185
    across=(v0-rise*up-.18*right).normalized()
    along=across.cross(up).normalized()
    yaw=math.atan2(along.y,along.x)
    anchor=Vector(P[6,:3])-.27*along+rise*up
    dist=float(.1592*P[6,6]/36.)
    corner=YuEave(anchor+dist*across+.006*up,yaw,1.,1.15)
    for f in range(-2,22):
        p=P[f+2]
        a=e(22.,8.,f)
        # x = 21 mm per exposure through the two completely covered keys.
        x=.021*(f-4.5)
        if f>11:
            u=(f-11)/11.
            x=.27-.1335*(1-u)**2*(1+2*u)+.231*u*(1-u)**2
        eye=anchor+x*along+Vector(p[:3]-P[6,:3])*(1-a)-up*(rise*(1-a))
        direction=Vector(p[3:6]-p[:3])-a*(rise*up+.18*right)
        # A focus pull in dioptres picks up the rain in front of the paper.
        k=e5(6.,13.75,f)
        focus=1./((1.-k)/(dist-.0015)+k/p[7])
        yu_key(CAM,f,eye,direction,p[6],focus,10.5*(1.-k)+k*p[8])
    return corner

GALLERY=beyond_eave()
print('VERTICES',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),flush=True)
def setup(f):
    start=time.perf_counter()
    GALLERY.at(f+91,f<23)
    t=f/24;setco(RO_,rain(t))
    # The two oil lamps are separated by three nine-centimetre pitches.
    # Give the visitor fourteen exposures on the far side of the stile.
    approach=e5(13,34,f); meet=e5(47,65,f)
    p=Vector((-.92,2.30,1.52)).lerp(Vector((-.126,.043,1.254)),approach)
    p.x+=.252*meet
    p.y+=.064*meet
    p.z+=.014*math.sin(t*10.7)*(1-approach)*e(.7,1.,t)-.056*meet
    lb_.location=loc(*p)
    lb_.data.energy=(.288*(1+2.75*meet)+2.82*(1-approach))*e(.55,1.1,t)*(1+.05*math.sin(t*9.1))
    la.location=loc(.144,.045,1.195)
    la.data.energy=.305*(1+.045*math.sin(t*5.7)+.03*math.sin(t*12.3))
    # The visible 10 cm of the travel are the part against the paper.
    # Ease into that interval and ease out below the sill.
    s0=e5(52.,68.,f);s1=e5(80.,96.,f)
    line=1.648-.00945*(f-69.)
    z=((1.-s0)*1.93+s0*line)*(1.-s1)+s1*1.00
    dn=(1.93-z)/.93
    z-=.008*math.exp(-max(t-3.96,0)*5)*math.sin(max(t-3.96,0)*19)*(t>3.96)
    if 62<=f<=84:
        eye=CAM.matrix_world.translation
        lo=loc(0,0,.86);hi=loc(0,0,2.02)
        def sight(p):return eye.z+(.11-eye.y)*(p.z-eye.z)/(p.y-eye.y)
        print('SWEEP',f,'at paper',round((z-.012-sight(lo))/(sight(hi)-sight(lo)),3),'blind',round(z,4),flush=True)
    for o in(BL,BC,BD):o.location=(0,.11,z);o.rotation_euler=(.018*math.sin(t*1.9)*(1+1.8*dn*(1-dn)*4),0,0)
    print('SETUP',f,round(time.perf_counter()-start,5),flush=True)
run(setup,expo=1.15,glare=.42)

