"""The chart at the foot of the door. The silk stays on the image side of
the threshold while the real grass, stone and paint come into focus.
No rendered plates of either adjacent scene are loaded.
"""
def courtyard():
    before=set(S.objects)
    ns=dict(globals())
    for q in read_shot('c28.py'):
        if call(q,'camera','integrate','motes','print'):continue
        if isinstance(q,ast.If) and 'MASK' in ast.unparse(q.test):continue
        one(q,ns,'c28.py')
    objs=[o for o in S.objects if o not in before]
    return ns,objs,S.world
YARD,yard,door_world=courtyard()
inactive={o for o in yard if o.hide_render}
# The parent is the change of basis from a horizontal painting to its
# vertical subject. Physical heading in the chart is continuous.
basis=Quaternion((1.,0.,0.),math.pi/2.)
door_frame=link(bpy.data.objects.new('绢上的门框',None))
door_frame.rotation_mode='QUATERNION'
door_frame.rotation_quaternion=basis
# The surface sits on the camera side of the nearest grass. Ray projection
# in the shader places each thread exactly in the plane of the meeting stiles.
if min(FR)<95:
    veil=fabric(True)
    window=mesh([(-8,-.637,-6.),(8,-.637,-6.),(8,-.637,6.),(-8,-.637,6.)],
                [(0,1,2,3)],veil,name='由绢入木')
    for v in ('shadow','diffuse','glossy','transmission','volume_scatter'):
        setattr(window,'visible_'+v,False)
    yard.append(window)
# Reconstruct the first smoothed camera mark of c28, not the first raw
# position. A few subframes either side keep the real shutter moving.
orig=soft(np.array([rail(f/24,YARD['K']) for f in range(-2,YARD['N']+3)]),.18)
def key28(f):
    k=max(-2,min(f-99.,2.))
    j=int(math.floor(k))
    v=orig[j+2]*(1.-k+j)+orig[j+3]*(k-j)
    a,b=Vector(v[:3]),Vector(v[3:6])
    q=basis.inverted()@(b-a).to_track_quat('-Z','Y')
    return basis.inverted()@a,q,v[6],v[7],v[8]
def door_pose(f,center,d,q,mm,focus,ap):
    goal=Vector(((center.x-DX-GX)/SCALE,(center.y-DY-GY)/SCALE,0))
    eye=goal+q@Vector((0,0,d/SCALE))
    A,B,ml,fd,fs=key28(f)
    B.make_compatible(q)
    # Use a single basis throughout the magnification change. At high
    # magnification, complete the track in the geometry of the actual set.
    t=e(93.,99.,f)
    up=e(85.,99.,f)
    focus=(d+focus)/SCALE
    return (eye.lerp(A,t),q.slerp(B,up),mm*(1.-t)+ml*t,
            focus*(1.-t)+t*fd,(ap*.001/SCALE+6.3)*(1.-t)+t*fs)
def yard_at(f):
    # Open first in the grooves between the boards. Nothing is left of the
    # silk by the time the camera reaches the layer of leaves in the yard.
    if 'window' in globals():
        window.hide_render=f>=95
        window.location.y=-max(0.,min(1.46,(86-f)*.55+.97))
        V_(veil,'入巷').default_value=float(rail(f,[
          (80,.0),(83,.35),(86,.91),(89,1.32),(92,1.75),(94,2.32),(95,2.7)])[0])
    S.view_settings.exposure=.30+.55*e(83,95,f)
    YARD['setup'](min(0.,f-99.))

