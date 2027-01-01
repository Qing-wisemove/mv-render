"""c09 · 51.20 s, 0..95. The bridge reflected in the water meets
the planted bank at song frame 1314. The dusk drawing gives way to the old bank rig at frame 48.
blender -b -t 2 -P c09.py -- OUTDIR WIDTH SAMPLES 0,47,75,84,95 CPU
"""
import os, sys
ROOT09 = os.path.dirname(os.path.abspath(__file__))
ARGS09 = sys.argv[sys.argv.index('--')+1:]
OUT09 = os.path.abspath(ARGS09[0])
os.makedirs(OUT09,exist_ok=True)
def frames09(s):
    return list(range(*map(int,s.split(':')))) if ':' in s else list(map(int,s.split(',')))
def source09(file):
    with open(os.path.join(ROOT09,file),encoding='utf-8') as fp:
        return fp.read()
def select09(frames,kit):
    args = [OUT09,*ARGS09[1:3]]
    numbers = ','.join(map(str,frames))
    if kit:
        args += ['0','1','1','frames='+numbers]
        if 'CPU' not in ARGS09: args.append('GPU')
    else: args += [numbers,*ARGS09[4:]]
    sys.argv = sys.argv[:sys.argv.index('--')+1]+args

# Run the full lake first. Once the corolla has eclipsed the lens, the
# outgoing handles share the night rig and frame numbers with c10.
requested09 = frames09(ARGS09[3])
plate09 = [f for f in requested09 if f<48]
bank09 = [f for f in requested09 if 48<=f<84]
late09 = [f for f in requested09 if f>=84]
for planted, batch09 in ((False,plate09),(True,bank09)):
    if not batch09: continue
    select09(batch09,True)
    MODE='dusk'
    NOBOUGH=True
    INK_LAKE=not planted
    KIT=os.path.join(ROOT09,'lake09')
    exec(compile(source09('lake09/kit_lake.py'),'kit_lake.py','exec'))
    BUMP.inputs['Distance'].default_value=.040
    for o in S.collection.objects:                               # nothing left over from other shots between the lens and the bridge
        if o.type=='MESH' and len(o.data.vertices)<60000 and not o.hide_render and o.data.materials and o.data.materials[0] and not o.data.materials[0].name.startswith(('water','veil','moon')):
            c_=[o.matrix_world@Vector(v) for v in o.bound_box];ys=[v.y for v in c_];xs=[v.x for v in c_]
            if min(ys)>-11.5 and max(ys)<9.5 and min(xs)>-9 and max(xs)<12:o.hide_render=True
    # The reflection comes from exactly the same passing pair on both
    # sets. Otherwise ten extra shadows appear only on the old frame 47.
    PR=[(-1.96,1)]
    PEO=[]
    for i,(x0,sg) in enumerate(PR):
        w=(walker(False),walker(True));lp=(lanternpair(),lanternpair());li=lamp_l((0,0,0),7.,(1,.42,.15),.09);PEO.append((x0,sg,w,lp,li))
    def unseen(o):
        o.visible_camera=False
        for c in o.children:unseen(c)
    L_,Y_=source09('lib.py'),source09('ye.py')
    ns=dict(bpy=bpy,np=np,math=math,os=os,S=S,Vector=Vector,here=ROOT09,R=np.random.default_rng(7),FPS=24);exec(L_[L_.index('def e(a,b,t)'):L_.index('# ---------------------------------------------------------------- camera')],ns);ns.update(FOG=(.285,.225,.215),FK=.0022,FLOW=2.6,FH=9.);exec(Y_,ns)
    for o in S.collection.objects:
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('hill'):o.hide_render=True
    hm=ns['hillmat']('mt',(.040,.058,.062),(.105,.125,.120))
    if planted:
        for a in((-150,330,170,100,64,1),(-40,420,190,110,58,2),(110,340,150,90,48,3),(250,400,190,110,66,4),(-330,430,200,110,70,6)):ns['hill'](*a,hm)
    for o in S.collection.objects:
        if len(WALK)>2 and o.type=='MESH' and o.data==WALK[2] and not o.name.startswith('wkst'):o.hide_render=True
    for x0,sg,w,lp,li in PEO:
        for q in w:
            for o in q[0]:unseen(o)
            unseen(q[1])
        for o in lp:unseen(o)
    K=[(0.,1.0,-11.2,2.2, 1.3,15.,3.55, 30,26.),(.45,1.0,-10.9,2.2, 1.3,15.,3.45, 30,26.),(1.35,.9,-7.4,2.0, 1.25,9.,.75, 35,16.),(2.3,.8,-4.6,1.75, 1.2,4.0,-.05, 46,18.),(4.3,.75,-4.0,1.70, 1.2,4.0,-.10, 50,18.)]
    GAIT=1.62                                                    # steps a second; one step = .42 m, so the way gone and the feet agree
    for q in [n for m_ in bpy.data.materials if m_.name.startswith('plamp') for n in m_.node_tree.nodes if n.name=='PW']:q.inputs[1].default_value=5.0
    LQ=[n for m_ in bpy.data.materials if m_.name.startswith('plamp') for n in m_.node_tree.nodes if n.name=='PW']

    for m in bpy.data.materials:
        if m.name.startswith(('walk1','walk2','hat')):
            for node in m.node_tree.nodes:
                if node.type=='BSDF_PRINCIPLED':
                    col=node.inputs['Base Color']
                    for lk in list(col.links): m.node_tree.links.remove(lk)
                    col.default_value=(.014,.011,.020,1.) if m.name!='walk2' else (.042,.018,.026,1.)
                    node.inputs['Specular IOR Level'].default_value=.10
    if planted:
        from mathutils import Quaternion
        ns.update(Quaternion=Quaternion,DUSK=True)
        exec(L_[L_.index('def rail(t,K)'):L_.index('def camera(K,')],ns)
        exec(compile(source09('rail09.py'),'rail09.py','exec'),ns)
        before09 = set(S.objects)
        exec(compile(source09('bank.py'),'bank.py','exec'),ns)
        origin = ns['ORIGIN']
        anchors09 = list(set(S.objects)-before09)
        for ob in anchors09:
            if ob.parent is None: ob.location+=Vector(origin)
        ns['edge_light'](origin)
        # The evening sky has the same two soft returns as the night set.
        fill09=ns['light']('AREA',Vector(origin)+Vector((-1.15,-.68,2.08)),
                           Vector(origin)+Vector((-.15,1.18,.5)),13.,(.72,.85,1.),2.6,'天光')
        rim09=ns['light']('AREA',Vector(origin)+Vector((1.22,2.65,1.82)),
                          Vector(origin)+Vector((-.28,1.,.45)),24.,(.70,.83,1.),1.75,'水光')
        moon09=ns['light']('SUN',(0.,1.,5.),None,0.,(.94,.962,1.),.054,'初月')
        moon09.visible_glossy=False
        lens09=ns['track'](85,origin)
        print('Visible vertices with instances',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH' and not o.hide_render),flush=True)
        S.world.cycles.sampling_method='NONE'
        spec09=next(n for n in bpy.data.materials['water'].node_tree.nodes if 'Roughness' in n.inputs and n.type!='BSDF_DIFFUSE')
        # All boats, falling flowers and the far-off willow are out of shot.
        # Initialise that part of the kit once, then only animate visible things.
        lake(2.,F=50.,g=.67,petals=0.,bloom_=-60.,boat=FAR,flow=.45,ring=0.)
        S.cycles.diffuse_bounces=1
        S.cycles.glossy_bounces=1
        S.cycles.min_light_bounces=0
    else:
        # Zero-size petals, unlit blossom clusters and the boat parked 170 m
        # behind this take have no animated contribution. Place them just once.
        lake(0.,F=-60.,g=.95,petals=0.,bloom_=-60.,boat=FAR,flow=.45,ring=0.)
        DR.clear()
        PEAR.clear()
        B0.clear()
        look(0.,K,3.4)  # build the original smoothed path once
        exec(compile(source09('huajing.py'),'huajing.py','exec'))
    S.frame_start,S.frame_end,S.render.fps=0,95,24

    def setup(f):
        t=f/24.
        if not planted:
            # Keep the original rail, shutter and camera timing.
            look(t,K,3.4)
            lake(t,F=-60.+110.*e(.1,1.2,t),g=.95-.38*e(.6,3.0,t),petals=0.,bloom_=-60.,boat=FAR,flow=.45,ring=0.)
            dusk09(f)
        else:
            ns['stir']((f-85)/24.)
            for node in WAVE: node.inputs['Location'].default_value=(.10*t,-.42*t*.45,.12*t)
            for idx,node in enumerate(MIST): node.inputs['Location'].default_value=(t*(.55-.12*idx),0,.05*t)
            BUMP.inputs['Distance'].default_value=.040-.024*e(48,64,f)
            spec09.inputs['Roughness'].default_value=.045-.023*e(48.,61.,f)
            k=e(56.,84.,f)
            g=.95-.38*e(.6,3.,t)
            SUN.energy=1.5*g*(1.-.62*k)
            FILL.energy=900*g*(1.-.26*k)
            SKY.inputs[1].default_value=g*(1.-.36*k)
            # The petals pick up the same blue key as in c10 as the sky dims.
            u=(f-85)/95.
            az=math.radians(-161.+180.*(u+.50*u*(1.-u)))
            alt=math.radians(6.25+31.0*(1.-u)**1.58)
            d=Vector((math.sin(az)*math.cos(alt),math.cos(az)*math.cos(alt),math.sin(alt)))
            moon09.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler()
            moon09.data.energy=2.08*e(76.,84.,f)
            for j in range(0,len(RL),2):
                setrow(RL,j,.77*e(74.+.18*j,85.,f))
        for i,(x0,sg,w,lp,li) in enumerate(PEO):
            v=GAIT*.42;x=x0+sg*v*t;on=e(1.95,2.5,t);u=1. if -14.4<x<23.4 and on>0 else 1e-4
            # The water picks up the robes before the lamps emerge.
            body_scale=1. if not planted and f>39 else u
            for j in(0,1):
                dy,dx=((-.47,0.),(-.18,-sg*1.08))[j]
                p=walkset(w[j],x+dx,sg,dy,0.,body_scale,0.);ph=math.pi*GAIT*(t+j*.17+i*.31);b=.022*abs(math.sin(ph));ro=.022*math.sin(ph)
                for o in w[j][0]:o.location.z+=b;o.rotation_euler=(sg*.0+ro*.4,.0+ro,o.rotation_euler.z)
                if j:
                    # The small second light hangs back on the outside, so the
                    # two heads read separately between the moving pools of gold.
                    w[j][1].location.x-=.36
                    w[j][1].rotation_euler.z=math.pi
                    p.x-=1.28
                lp[j].location=p+Vector((.012*math.sin(ph+.6),0,b));lp[j].rotation_euler=(.05*math.sin(ph*.5+i),.07*math.sin(ph+.6),0);lp[j].scale=(u,)*3
            li.location=(x,float(by(x))+.2,float(deck(x))+1.3);li.data.energy=7.*u*on
        for q in LQ:q.inputs[1].default_value=5.*e(1.95,2.5,t)
    run(setup)

if late09:
    select09(late09,False)
    night09=os.path.join(ROOT09,'c10.py')
    exec(compile(source09('c10.py'),night09,'exec'),dict(__file__=night09,FIRST=85))
