"""一掌故乡 · 100 pictures, 24/s.  blender -b -t 4 -P c27.py -- test 640 12 0:100:1 CPU"""
import ast, os, math, time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
exec((ROOT/'lib.py').read_text(encoding='utf8'))
OUT=os.path.abspath(OUT)
N=100
assert all(0<=f<N for f in FR)
S.render.fps=FPS
S.unit_settings.system='METRIC'
S.cycles.caustics_reflective=False
S.cycles.caustics_refractive=False
S.cycles.use_animated_seed=False
S.cycles.diffuse_bounces=1
S.cycles.glossy_bounces=1
S.cycles.transmission_bounces=3
# Coordinate charts. The drawing is measured in mm. The threshold is at the
# origin of c28. One metre there subtends 2.36 mm in the handscroll.
DX,DY=4.3,61.
GX,GY=4.,29.
SCALE=2.36
JOIN=81

def read_shot(name):
    # Parse the local source, keeping definitions, determinism and seed order.
    # Do not run a second factory reset or the shot's output loop.
    parsed=ast.parse((ROOT/name).read_text(encoding='utf8'))
    return [q for q in parsed.body if not call(q,'exec','run')]
def call(q,*names):
    return (isinstance(q,ast.Expr) and isinstance(q.value,ast.Call)
            and isinstance(q.value.func,ast.Name) and q.value.func.id in names)
def assignment(q,*names):
    return isinstance(q,ast.Assign) and any(isinstance(t,ast.Name) and t.id in names for t in q.targets)
def one(q,ns,fn):
    exec(compile(ast.Module(body=[q],type_ignores=[]),fn,'exec'),ns)
def include(name):
    exec(compile((ROOT/name).read_text(encoding='utf8'),name,'exec'),globals())
images={}
def sequence(folder,count):
    if folder in images:return images[folder]
    path=ROOT/'fen27'/folder
    for i in range(count):
        if not (path/f'f{i:04d}.png').is_file():
            raise FileNotFoundError(f'{folder} frame {i}. Run xi27.py to rebuild fen27.')
    im=bpy.data.images.load(str(path/'f0000.png'))
    im.source='SEQUENCE'
    im.colorspace_settings.name='Non-Color'
    im.use_fake_user=True
    images[folder]=im
    return im
def texseq(m,folder,count,uv):
    q=m.n('TexImage',{'Vector':uv})
    q.image=sequence(folder,count)
    q.interpolation='Linear'
    q.extension='CLIP'
    u=q.image_user
    u.frame_duration=count
    u.frame_start=0
    u.frame_offset=-1
    u.use_auto_refresh=True
    return q.outputs[0]

if min(FR)<JOIN:include('wan27.py')
include('juan27.py')
if min(FR)<JOIN:
    landing=impact_mesh()
    if max(FR)>=29:include('xu27.py')
    desk_world=S.world
    desk=[o for o in S.objects if o.type!='CAMERA']
if max(FR)>=JOIN:
    include('men27.py')
S.frame_start,S.frame_end=0,N-1

# x,y,height and horizontal gate in millimetres. Orientation is keyed in
# the continuous tangent frame of the painting, never using a look-at
# singularity as the lens crosses the vertical.
track=[
# f      x      y     z     width  roll  tilt   yaw    lens   focus below   aperture
 (-3,  -.09, 20.40,  9.0,  73.0, 3.82,  .0,   .0,    61.,    1.58,  13.7),
 (0,  .040425,21.86489,9.,66.66499,4.057734,.0,.0,   61.,  1.51739, 14.63724),
 (4,    .64, 27.34,  9.5,  59.2, 4.28, -1.0,  .0,    61.,    1.1,   17.2),
 (9,   2.24, 43.25, 12.5,  48.0, 4.16, -3.48, .0,   60.,   -.9,    26.),
 (14,  3.75, 53.80, 16.1,  39.4, 3.74, -6.0,  .0,    59.,  -1.45,   51.),
 (18,  4.36, 57.50, 16.4,  37.6, 3.14, -7.95, .0,    58.,  -1.28,   58.),
 (22,  4.54, 61.40, 10.0,  41.2, 2.06, -9.58, .0,    57.,   -1.1,   95.),
 (26,  4.08, 69.75,  2.6,  48.0,  .71,-10.09, .0,    56.,    1.65,  57.),
 (33,  2.13, 78.20,   .4,  56.2,-1.46, -8.2,  .0,    54.,     .12,  32.),
 (43,   .48, 84.69,   .4,  62.8,-3.41, -4.65, .0,    52.,     .0,   24.),
 (54,  1.10, 86.17,   .4,  61.3,-3.18, -2.27, .0,    52.,     .0,   22.),
 (64,  2.73, 86.88,   .4,  55.2,-1.84, -2.46, .0,    52.,     .0,   24.),
 (69,  4.10, 87.75,   .4,  50.0,-1.02, -2.85,-1.,    52.,     .0,   27.),
 (75,  6.99, 89.54,   .4,  29.4, -.33, -3.70,-3.7,   49.,     .0,   47.),
 (81,  8.19, 91.49,   .4,  11.4,  .00, -4.70,-6.3,   45.,     .0,   88.),
 (86,  8.23, 91.76,   .4,   5.37, .00, -5.75,-8.4,   41.,     .0,  160.),
 (92,  8.23, 90.55,   .4,   2.64, .00, -6.78,-10.,   38.,     .0,  320.),
 (96,  8.25, 90.16,   .4,   2.04, .00, -7.81,-11.,   38.,     .0,  400.),
 (99,  8.25, 90.185,  .4,   1.97, .00, -8.16,-11.01, 38.,     .0,  400.),
 (103, 8.25, 90.26,   .4,   2.02, .00, -8.38,-10.21, 38.,     .0,  400.)]
def pose(f,chart=None):
    x,y,z,w,roll,pitch,yaw,lens,focus,stop=rail(f,track)
    q=(Quaternion((0,0,1),math.radians(roll))@
       Quaternion((0,1,0),math.radians(yaw))@Quaternion((1,0,0),math.radians(pitch)))
    d=w*lens/36.
    center=Vector((x,y,z))
    if (f>=JOIN if chart is None else chart) and 'door_pose' in globals():
        return door_pose(f,center,d,q,lens,focus,stop)
    return (center+q@Vector((0,0,d)))*.001,q,lens,(d+focus)*.001,stop

def bake_camera(local):
    data=bpy.data.cameras.new('隔水' if local else '归巷')
    o=link(bpy.data.objects.new(data.name,data))
    o.rotation_mode='QUATERNION'
    if not local:
        o.parent=door_frame
    data.clip_start=.00012 if local else .003
    data.clip_end=50.
    data.dof.use_dof=True
    for f in (range(-2,JOIN+3) if local else range(JOIN-3,N+3)):
        eye,q,lens,dist,ap=pose(f,not local)
        o.location=eye
        o.rotation_quaternion=q
        data.lens=lens
        data.dof.focus_distance=dist
        data.dof.aperture_fstop=ap
        for a,b in [(o,'location'),(o,'rotation_quaternion'),(data,'lens'),
                    (data.dof,'focus_distance'),(data.dof,'aperture_fstop')]:
            a.keyframe_insert(b,frame=f)
    return o
macro=bake_camera(True) if min(FR)<JOIN else None
outside=bake_camera(False) if max(FR)>=JOIN else None
S.camera=macro or outside
S.render.use_motion_blur=True
S.render.motion_blur_shutter=.29
def turn():
    speed=[]
    for f in np.arange(0.,99.,.125):
        a,b=[np.array(pose(k)[1],float) for k in (f,f+.125)]
        dot=abs(np.dot(a,b))/np.linalg.norm(a)/np.linalg.norm(b)
        speed.append(math.degrees(2*math.acos(min(1,dot)))*24*8)
    print('TURN %.3f deg/s at %.2f'%(max(speed),np.argmax(speed)/8),flush=True)
turn()
def setup(f):
    t0=time.perf_counter()
    side=f<JOIN
    S.render.motion_blur_shutter=.26-.14*e(63,73,f)+.17*e(93,99,f)+.08*e(5,0,f)-.103*e(18,23,f)*e(36,28,f)
    if macro and outside:
        for o in desk:o.hide_render=not side
        for o in yard:o.hide_render=side or o in inactive
    if side:
        S.cycles.blur_glossy=.5
        S.cycles.diffuse_bounces=1
        S.cycles.glossy_bounces=1
        S.cycles.transmission_bounces=3
        S.view_settings.exposure=.30
        S.camera=macro
        S.world=desk_world
        bowl_at(f)
        silk_at(f)
    else:
        S.cycles.blur_glossy=1.
        S.cycles.diffuse_bounces=2
        S.cycles.glossy_bounces=3
        S.cycles.transmission_bounces=2
        S.world=door_world
        S.camera=outside
        yard_at(f)
    print('SETUP',f,'%.4fs'%(time.perf_counter()-t0),flush=True)

def check_motion():
    """Verify the evaluated camera curves as well as the analytic rail.
    No Cycles work is needed for this diagnostic."""
    assert FR==list(range(N))
    orientations=[]
    timings=[]
    for f in FR:
        S.frame_set(f)
        t=time.perf_counter()
        setup(f)
        timings.append(time.perf_counter()-t)
        for j in range(8 if f<N-1 else 1):
            S.frame_set(f,subframe=j/8)
            c=S.camera
            q=np.array(c.rotation_quaternion,'d')
            orientations.append(q/np.linalg.norm(q))
            assert c.data.dof.focus_distance>c.data.clip_start
            assert c.data.lens>0
    a=np.array(orientations)
    dots=np.abs((a[1:]*a[:-1]).sum(axis=1))
    speeds=24*8*2*np.rad2deg(np.arccos(np.minimum(1.,dots)))
    print('EVALUATED max %.4f deg/s at f%.3f | setup min %.5f max %.5f | %d frames'%
        (max(speeds),speeds.argmax()/8,min(timings),max(timings),len(timings)),flush=True)
    assert max(speeds)<15.
    assert verts<6_000_000

verts=sum(len(m.vertices) for m in bpy.data.meshes)
print('c27 MESH VERTICES',verts,flush=True)
if 'CHECK' in AR:check_motion()
else:run(setup,expo=.30,bounces=4,glare=.15,clamp=3.5,trans=12)

