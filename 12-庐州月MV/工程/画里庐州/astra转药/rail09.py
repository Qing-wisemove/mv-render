"""One camera, measured in frames from song frame 1314, on both sets."""
import math
from mathutils import Quaternion

ORIGIN = (-1.27,-3.68,0.)
JOIN = 85
# frame, eye on the bank, azimuth, down angle, focal length (mm),
# distance to the focal plane, aperture. Pull focus in dioptres.
MARKS = [
    (-42,2.119,-2.230,1.880,1.85,8.09,40.5,16.89,3.4),
    (-38,2.103,-1.748,1.838,2.11,9.37,42.81,17.41,3.4),
    (-37,2.099,-1.644,1.828,2.17,9.66,43.33,17.53,3.4),
    (-36,2.091,-1.545,1.816,2.21,9.92,43.84,17.65,3.4),
    (-29,1.853,-.932,1.628,1.35,11.98,52.,19.2,3.9),
    (-20,1.196,-.372,1.210,.32,12.98,63.,20.1,4.7),
    (-14,.704,-.140,.915,.84,12.17,61.,20.,5.1),
    (-10,.398,-.051,.763,1.77,10.99,54.5,19.,5.4),
    ( -8,.246,-.023,.709,2.42,10.04,49.0,17.,5.4),
    ( -6,.137,-.011,.678,3.04,9.03,43.5,1.16,6.2),
    ( -4,.076,-.006,.664,3.60,7.99,41.,.216,8.9),
    ( -2,.037,-.003,.659,4.07,6.90,39.5,.135,12.),
    (  0,.000,.000,.657,4.60,5.81,39.,.125,13.),
    (  2,-.037,.003,.656,5.10,4.81,38.5,.135,12.),
    (  4,-.074,.009,.657,5.70,3.88,38.,.184,9.7),
    (  8,-.141,.038,.660,7.07,2.76,37.,.435,7.3),
    ( 13,-.210,.111,.661,9.26,2.56,37.,.505,7.5),
    ( 19,-.242,.242,.659,11.57,3.25,37.,.380,6.8),
    ( 25,-.213,.409,.655,11.89,4.44,36.5,.518,5.6),
    ( 31.2,-.183,.531,.654,11.,4.70,36.,.502,5.5),
    ( 48.,-.075,.834,.659,8.1,5.4,34.,.631,5.6),
    ( 60.72,.018,1.059,.68,4.8,7.7,31.,.501,5.8),
    ( 75.60,.119,1.336,.707,.4,8.27,24.65,.806,5.6),
    ( 87.84,.180,1.555,.751,-3.5,8.53,21.68,1.49,6.4),
    ( 99.84,.236,1.723,.780,-6.8,10.26,20.38,1.61,7.1)]
def track(first,offset=(0.,0.,0.)):
    c = bpy.data.cameras.new('桥边 · 贴水')
    ob = link(bpy.data.objects.new(c.name,c))
    ob.rotation_mode = 'QUATERNION'
    S.camera = ob
    c.clip_start,c.clip_end = .004,1100.
    c.dof.use_dof = True
    keys = [(*p[:7],1./p[7],p[8]) for p in MARKS]
    path = np.array([rail(i,keys) for i in range(-45,108)])
    # Mild damping at the bloom, wider smoothing for the long move to
    # the falling petal. The overlap has the very same shutter handles.
    a = soft(path,.035)
    b = soft(path,.206)
    last = None
    speed = 0.
    for f in range(-39,99):
        i = f+45
        d = e(13.,32.,f)
        p = a[i]+d*(b[i]-a[i])
        az,dip = np.radians(p[3:5])
        ob.location = Vector(p[:3])+Vector(offset)
        q = Quaternion((0,0,1),-az) @ Quaternion((1,0,0),math.pi/2-dip)
        ob.rotation_quaternion = q
        if last is not None:
            speed=max(speed,math.degrees(last.rotation_difference(q).angle)*24)
        last=q
        c.lens,c.dof.focus_distance,c.dof.aperture_fstop = p[5],1./p[6],p[7]
        for obj,prop in ((ob,'location'),(ob,'rotation_quaternion'),(c,'lens'),
                         (c.dof,'focus_distance'),(c.dof,'aperture_fstop')):
            obj.keyframe_insert(prop,frame=first+f)
    print('CAMERA fastest turn %.2f deg/s'%speed,flush=True)
    S.render.use_motion_blur=True
    S.render.motion_blur_shutter=.42
    return ob

def edge_light(offset):
    # Narrow reflection of the last warm strip of sky in the wet folds.
    pos = Vector(offset)
    key = light('AREA',pos+Vector((-.37,.016,1.17)),pos+Vector((.02,.2,.62)),
                2.6,(1.,.61,.45),.45,'晚照')
    key.data.shape='RECTANGLE'
    key.data.size_y=.115
    light('AREA',pos+Vector((.38,-.21,1.25)),pos+Vector((.04,.26,.60)),
          3.2,(.86,.87,1.),.70,'水天')
    return key

