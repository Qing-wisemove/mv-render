"""破画. c42, 192.4 s, f0..79 at 24 fps.
We are in the courtyard. The brush puts a small eye in wet, worn silk,
opens the warp and carries a few last threads back into the dark room.
Bake once with bake.py. Any frame can then be rendered in isolation.
"""
import os
root42=os.path.dirname(os.path.abspath(__file__))
def source42(file):
    with open(os.path.join(root42,file),encoding='utf-8') as src:
        return src.read()
exec(source42('c43.py').split('K=[(0.')[0])
N=80
exec(source42('silk_motion.py'))
exec(source42('silk_draw.py'))
with np.load(os.path.join(here,'silk.npz'),allow_pickle=False) as cache42:
    Q42=cache42['xyz']
    ALIVE=np.unpackbits(cache42['alive'],axis=1,count=SIDE*SIDE*2).astype(bool)
    TIP=cache42['tip'].astype(float)
    AX=cache42['axis'].astype(float)
    THREAD=cache42['threads']
    WIDTH=cache42['width']
    assert Q42.shape==(80,SIDE+1,SIDE+1,3) and len(TIP)==N
T42=np.concatenate(cells())
x42,z42=lattice()
UV42=np.stack([MU+x42/(SW*1000.),1-MV_+z42/(SH*1000.)],-1)
H=Vector(A0)
ORIGIN=np.array(H)+np.array([0.,base(0.,0.)*.001,.0008])
for o in (TW,FL):
    o.visible_camera=False
    o.visible_shadow=True
    o.scale=(1.,)*3
B42=H-SUN*1.05+Vector((.70,0,.34))
MB_.hide_render=True
cn.data.energy=0.
DAMP=silk_mat()
YARN=thread_mat()
replace_patch()
MARGIN=(cloth(0.)-ORIGIN)*1000.
PATCH=YARNS=None
# Round horn cap, old bamboo under brown lacquer and two flush collars.
def handle_geometry():
    m=M('Old water-dark buffalo horn')
    v=m.noise(640,(1.,1.,.37),4,dist=.33)
    c=m.ramp(v,(.27,(.019,.009,.0065)),(.52,(.044,.022,.014)),(.72,(.102,.056,.026)))
    horn=m.out(m.bsdf(c,.27,m.bump(v,.16,.000043),.32,**{'Coat Weight':.29,'Coat Roughness':.21}))
    m=M('Smoked bamboo, along the grain')
    fibre=m.noise(790,(1.,1.,.042),4,dist=.12)
    g=m.noise(97,(1.,1.,.091),3)
    c=m.ramp(m.add(m.mul(g,.70),m.mul(fibre,.30)),(.24,(.043,.016,.005)),
        (.47,(.145,.060,.021)),(.73,(.284,.153,.067)))
    cane=m.out(m.bsdf(c,.365,m.bump(fibre,.22,.000052),.28,**{'Coat Weight':.12}))
    obj=link(bpy.data.objects.new('brush from indoors',None))
    obj.rotation_mode='QUATERNION'
    def turn(profile,mat,name):
        b=Bag()
        b.lathe(np.array(profile)*.001,(0,0,0),64)
        o=b.done(mat,True,name)
        o.parent=obj
        return o
    a=np.linspace(0,np.pi/2,25)
    cap=[(0,-7.35),(3.78,-7.35),(4.0,-7.14),(4.12,-6.82)]
    cap+=list(zip(4.12*np.cos(a),-4.12+4.12*np.sin(a)))
    top=turn(cap,horn,'rounded butt')
    shaft=turn([(0,-189),(3.6,-189),(3.66,-131),(3.81,-45.7),
                (3.78,-32.),(3.95,-8.),(3.90,-7.13),(0,-7.13)],cane,'bamboo')
    a=turn([(3.87,-9.4),(3.99,-9.34),(4.02,-8.26),(4.,-8.16),(3.88,-8.1)],horn,'binding')
    b=turn([(3.86,-10.45),(3.99,-10.41),(3.99,-10.0),(3.86,-9.93)],horn,'worn band')
    return obj,[top,shaft,a,b]
GU42,PARTS=handle_geometry()
# Key both ends of the rigid motion so the physical shutter sees the wrist
# travel. A frame in the middle has no dependency on the previous render.
def rod_keys():
    last=None
    pref=bpy.context.preferences.edit
    field='keyframe_new_interpolation_type'
    old=getattr(pref,field,None)
    if old is not None:setattr(pref,field,'LINEAR')
    for f in range(N):
        rot=Vector(AX[f]).to_track_quat('Z','Y')
        if last is not None:rot.make_compatible(last)
        last=rot.copy()
        GU42.location=ORIGIN+TIP[f]*.001
        GU42.rotation_quaternion=rot
        GU42.keyframe_insert('location',frame=f)
        GU42.keyframe_insert('rotation_quaternion',frame=f)
    if old is not None:setattr(pref,field,old)
rod_keys()
lp42=light('POINT',tuple(Vector(ORIGIN)+Vector((-.048,-.510,.031))),None,
           1.35,(1.,.54,.23),.021,'oil lamp')
lp42.visible_glossy=False
key42=light('AREA',(-.258,.158,1.235),tuple(H),.29,(.69,.83,1.),.195,'wet silk glint')
key42.data.shape='RECTANGLE'
key42.data.size_y=.039
# A long, cool reflection from the wet sill, below the eye.
sill42=light('AREA',(.124,.279,.948),tuple(H),.043,(.51,.72,1.),.32,'wet sill')
sill42.data.shape='RECTANGLE'
sill42.data.size_y=.026
dm=mesh([(-3,-2.7,-.5),(3,-2.7,-.5),(3,-2.7,3.5),(-3,-2.7,3.5),(-3,-2.7,-.02),
    (3,-2.7,-.02),(3,.02,-.02),(-3,.02,-.02),(-3,-2.7,2.95),(3,-2.7,2.95),
    (3,.02,2.95),(-3,.02,2.95)],[(0,1,2,3),(4,5,6,7),(8,9,10,11)],
    plain('roomdark',(.018,.018,.018),(.040,.038,.036),2.))
dm.visible_shadow=False

# Camera keys are in millimetres. From f58 the sightline approaches SUN.
elev=math.degrees(math.asin(-SUN.z))
azim=math.degrees(math.atan2(SUN.x,-SUN.y))
marks=[
# frame, mm, elevation, azimuth, x, z, lens, focus mm, f number
(-4,135,6.2,5.7, 1.6,1.,28,135,9.5),
(0,110,7.1,6.1, .8,.8,30.0,110,10.),
(3,104,8.3,6.3, .3,.7,33.,104,11.),
(7,130,9.5,6.6, .15,.8,37.5,130,10.),
(12,163,11.7,6.9, .5,.6,42.5,160,10.),
(17,163,13.8,7.,-.45,.1,44,158.,10.),
(21,150,15.1,6.6,-.6,.1,44,146.,11.),
(27,125,17.0,5.7,-1.1,.3,46,114.,13.),
(30,123,18.2,5.,-2.,3.2,46,108.,14.),
(35,148,20.5,3.95,-4.,4.1,45,137.,13.),
(42,180,24.6,1.7,-3.,.9,44,172.,11.),
(49,196,29.7,-.9,1.,.2,43,186.,10.),
(54,192,34.,-2.8,1.9,.9,42,184.,10.),
(58,174,38.0,-4.5,.8,.6,40,168.,10.),
(62,134,42.7,-6.4,.0,0.,38,133.,9.5),
(65,92,46.1,-7.8,0.,0.,36,98.,7.5),
(68,48,49.1,-8.95,0.,0.,34,163.,4.5),
(71,4,elev,azim,0.,0.,33,258.,3.6),
(74,-24,elev,azim,0.,0.,32,360.,3.45),
(79,-54,elev,azim,0.,0.,32,516.,3.4),
(84,-79,elev,azim,0.,0.,32,571.,3.4)]
keys=[]
for ff in range(-3,85):
    d,el,az,dx,dz,lens,fd,ap=rail(ff,marks)
    # A constant slow turn until parallel to the shaft of moonlight.
    k=min(1.,ff/70.)
    el=11.3+(elev-11.3)*k
    az=3.0+(azim-3.0)*k
    az,el=map(math.radians,(az,el))
    ap+=4.5*e(0.,14.,ff)*(1-e(57.,66.,ff))
    dr=Vector((math.cos(el)*math.sin(az),-math.cos(el)*math.cos(az),-math.sin(el)))
    dz+=6.8*e(35.,57.,ff)*(1.-e(60.,69.,ff))
    ap+=4.0*e(45.,59.,ff)*(1.-e(60.,65.,ff))
    aim=H+Vector((dx,-1.587,.8+dz))*.001
    eye=aim-dr*(d*.001)
    keys.append((ff/24.,*eye,*(eye+.5*dr),lens,fd*.001,ap))
cam42=camera(keys,N,sm=.105,shutter=.225)
cam42.data.clip_start=.001
# Match the two cropped arcs of c40 at film frames 4618 and 4619. The
# editorial 'settle' measures area, not the radius of the hidden circle.
# Match the residual vertical displacement in real space over eight frames.
for ff in range(-2,9):
    S.frame_set(ff)
    shift42=-.0071*max(0,1-ff/8.)**1.62
    cam42.location+=cam42.rotation_quaternion @ Vector((0,shift42,0))
    cam42.keyframe_insert('location',frame=ff)
    cam42.data.lens*=float(np.interp(ff,[-2,-1,0,1,2,3],[.796,.852,.916,.978,.999,1.]))
    cam42.data.keyframe_insert('lens',frame=ff)
# Let the lens ease a few millimetres down and back with the brush.
# At the bottom of the arc the wet tips clear the lower gate, even at f42.
def hem_follow(f):
    return math.sin(math.pi*(f-33.)/18.)**2 if 33<f<51 else 0.
for ff in range(34,51):
    S.frame_set(ff)
    weight=hem_follow(ff)
    cam42.location+=cam42.rotation_quaternion @ Vector((0.,-.00455*weight,.0082*weight))
    cam42.keyframe_insert('location',frame=ff)
    cam42.data.dof.focus_distance+=.0082*weight
    cam42.data.dof.keyframe_insert('focus_distance',frame=ff)
def setup(f):
    global PATCH,YARNS
    t=f/24
    q=Q42[f].astype(float)*.005
    # The penumbra continues past the fine patch onto the inked silk.
    shade=loom_shadow(MARGIN,f)
    SO.data.attributes['backlight'].data.foreach_set('value',np.asarray(shade,'f').ravel())
    SO.data.update()
    PATCH=new_tri('moon, 0.70 mm yarn crossings',q*.001+ORIGIN,T42[ALIVE[f]],UV42,
                  DAMP,PATCH,loom_shadow(q,f))
    if 9<=f<=62:
        d=(Q42[f+1].astype(float)-Q42[f-1].astype(float))*.0025
        shutter_keys(PATCH,f,q*.001+ORIGIN,silk_velocity(q,d,f))
    YARNS=draw_yarn(f,YARNS)
    # Position and axis are evaluated by the shutter's keyframes.
    for obj in PARTS:obj.hide_render=(f>68)
    light_out=(1.-e(29.,41.5,f))*(.98+.023*math.sin(f*.29)+.02*math.sin(f*.52)
               +.14*math.sin((f-30.)*.86)*e(29.,35.,f))
    lp42.data.energy=1.35*light_out
    V_(DAMP,'fire').default_value=light_out
    V_(DAMP,'wick').default_value=light_out*(1.-.80*e(25.5,33.,f))
    for o in (TW,FL):
        o.location=B42
        o.rotation_euler=(.010*math.sin(t*1.3),.016*math.sin(t*1.05+.6)+.006*math.sin(t*2.7),math.pi+.010*math.sin(t*.8))
    if f==FR[0]:
        print('CHECK vertices',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),
              'eye',tuple(cam42.location),'distance',np.linalg.norm(np.array(cam42.location)-ORIGIN),flush=True)
S.cycles.diffuse_bounces=1
S.cycles.glossy_bounces=1
run(setup,expo=.82,glare=.18,bounces=0,clamp=2.8)
