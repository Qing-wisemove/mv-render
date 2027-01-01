"""The descending lens, the light in the grain and the ascent over the dyke.
Times in the rail are on the 24 Hz c33 grid. 114 is also c34 frame zero.
The two cameras use the same positions, the same subframe handles and the
same shutter. In the long shot, do not touch the old keys from frame 37 on.
"""
JOIN = 114
# Similarity transformation from the bench in millimetres into the world of
# the lake. Surface z=0 is common. The aperture scales along with the set.
UNIT = .120
OFFSHORE = 3.22
CROSSING = 4.78
ORIGIN = np.array([-.38+OFFSHORE-UNIT*CROSSING,.40,8.5*UNIT])

def near_mark(f,x,h,w,iris,yaw=.086):
    lens = 68.
    D = w*lens/36.
    pitch = -.307
    view = np.array([math.sin(yaw),math.cos(yaw),0.])
    point = (np.array([x,0.,0.])+h*(math.sin(-pitch)*view+np.array([0.,0.,math.cos(pitch)])))
    eye = point-D*(math.cos(pitch)*view+np.array([0.,0.,math.sin(pitch)]))
    return (f,*(ORIGIN+UNIT*eye),pitch,yaw,lens,1./(D*UNIT),1./(iris*1.58*.004/UNIT),
            -.073+.036*e5(0,88,f))

def low_mark(f,x,y,z,pitch,yaw,lens,focus,iris,roll):
    # Carry the entire far end of the fret past frame left before ice and
    # ripples reach that side of the picture.
    x += CROSSING*e5(81.,100.,f)
    return (f,*(ORIGIN[:2]+UNIT*np.array([x,y])),UNIT*z,pitch,yaw,lens,1./(UNIT*focus),1./iris,roll)

def lake_mark(g,x,y,z,pitch,yaw,lens,focus,iris):
    return (g+JOIN,x,y,z,pitch,yaw,lens,1./focus,1./iris,0.)

def rise(cam,macro):
    if not macro and min(FR)>=37:
        return
    marks = [near_mark(-10,-2.1,-.59,61.,1.57),near_mark(0,0,-.79,59.4,1.55),
        near_mark(20,4.05,-1.15,56.65,1.50),near_mark(42,8.05,-1.45,52.96,1.52),
        near_mark(57,10.42,-1.51,50.0,1.59),
        near_mark(65,12.09,-1.81,47.74,1.62),
        low_mark(74,10.25,-71.,26.50,-.298,.086,67.7,73.3,.115,-.039),
        low_mark(82,17.30,-55.,18.05,-.269,.085,66.9,57.5,.27,-.035),
        low_mark(88,23.7,-41.,11.23,-.235,.082,65.,44.,.87,-.029),
        low_mark(94,28.4,-29.,7.03,-.207,.079,62.6,33.,1.83,-.021),
        low_mark(101,31.03,-21.1,4.92,-.198,.078,61.5,25.,3.35,-.010),
        low_mark(108,32.24,-16.75,4.21,-.199,.077,60.4,21.6,5.20,-.002),
        low_mark(114,32.77,-13.80,4.43,-.206,.075,58.8,22.2,5.80,0.),
        lake_mark(4,6.74,-1.01,.583,-.196,.071,56.7,3.4,5.7),
        lake_mark(8,6.24,-.702,.684,-.171,.061,53.7,4.6,5.25),
        lake_mark(16,4.15,-.08,1.005,-.095,.037,47.1,8.6,4.55),
        lake_mark(24,2.07,.338,1.393,-.017,.016,40.9,21.,4.40),
        lake_mark(29,1.39,.464,1.655,.013,.0085,38.05,43.,4.35)]
    # Sample the existing crane, including focus pulls, before touching any key.
    d = cam.data
    if not macro:
        for i in range(33,44):
            S.frame_set(i)
            vec = cam.rotation_quaternion @ Vector((0,0,-1))
            marks.append(lake_mark(i,*cam.location,math.asin(vec.z),math.atan2(vec.x,vec.y),
                                   d.lens,d.dof.focus_distance,d.dof.aperture_fstop))
    else:
        marks.append(lake_mark(36,1.25,.528,2.13,.022,.0046,37.05,55.,4.43))
    P = soft(np.array([rail(f,marks) for f in range(-12,JOIN+44)]),.085)
    qp = None
    rate = 0.
    for i in range(-2,121 if macro else 37):
        f = i if macro else i+JOIN
        x,y,z,pitch,yaw,lens,di,ap,roll = P[12+f]
        ray = Vector((math.sin(yaw)*math.cos(pitch),math.cos(yaw)*math.cos(pitch),math.sin(pitch)))
        q = ray.to_track_quat('-Z','Y') @ Quaternion((0.,0.,1.),roll)
        if qp is not None:
            q.make_compatible(qp)
            rate = max(rate,math.degrees((q @ qp.inverted()).angle)*24)
        qp = q.copy()
        S.frame_set(i)
        if not macro:
            k = e(32,37,i)
            cam.location = Vector((x,y,z)).lerp(cam.location,k)
            q.make_compatible(cam.rotation_quaternion)
            cam.rotation_quaternion = q.slerp(cam.rotation_quaternion,k)
            d.lens = lens + k*(d.lens-lens)
            d.dof.focus_distance = (1-k)/di+k*d.dof.focus_distance
            d.dof.aperture_fstop = (1-k)/ap+k*d.dof.aperture_fstop
        else:
            cam.location = (x,y,z)
            cam.rotation_quaternion = q
            d.lens = lens
            d.dof.focus_distance = 1/di
            d.dof.aperture_fstop = 1/ap
        for obj,key in ((cam,'location'),(cam,'rotation_quaternion'),(d,'lens'),
                        (d.dof,'focus_distance'),(d.dof,'aperture_fstop')):
            obj.keyframe_insert(key,frame=i)
    print('APPROACH max %.2f degrees/s'%rate,flush=True)




# The nearest drifting flecks come out of the storm of fine powder. On the
# open water the same, sparse glints are snow. All are small tumbling solids,
# and a particle cuts the surface at its own time. Both shutters sample a
# common world trajectory; no billboard is tied to the camera.
def fall(macro):
    group=[]
    if (macro and max(FR)<55) or (not macro and min(FR)>=35):
        return group
    r = np.random.default_rng(35732)
    m = M('照见微尘 · 初雪')
    k = m.n('ObjectInfo').outputs['Random']
    c = m.mix(k,(.51,.54,.54),(.69,.84,.99))
    rim = m.n('LayerWeight',{0:.43}).outputs['Facing']
    lum = m.mul(m.add(.76,m.mul(k,1.18)),m.add(.46,m.mul(rim,.43)))
    mat = m.out(m.n('Emission',{0:c,1:lum}).outputs[0])
    mat.cycles.emission_sampling = 'NONE'
    proto = []
    for j in range(6):
        a = np.arange(8.)*math.pi*.25
        b = r.uniform(.67,1.18,8)
        p = np.stack([b*np.cos(a),b*np.sin(a),r.uniform(-.15,.16,8)],1)
        v = np.vstack((p,[0,0,.49],[0,0,-.40]))
        o = mesh(v,[(8,i,(i+1)%8) for i in range(8)]+[(9,(i+1)%8,i) for i in range(8)],mat)
        o.hide_render=True
        proto.append(o.data)
    n=486
    y = r.uniform(-1.36,4.96,n)
    x = OFFSHORE+3.55+r.uniform(-.49,.48,n)*(y+2.23)
    z = r.uniform(-.35,1.56,n)
    radius = np.clip(r.lognormal(-5.82,.44,n),.00098,.00635)*np.sqrt(1.+.36*y)
    phase = r.uniform(0,6.283,(3,n))
    v = r.uniform(.165,.382,n)+24.*radius
    spin = r.uniform(-2.,2.,(3,n))
    for i in range(n):
        ob=link(bpy.data.objects.new('寒夜 · 雪屑',proto[i%6]))
        ob.visible_diffuse=ob.visible_glossy=ob.visible_shadow=False
        group.append(ob)
    for g in range(-69 if macro else -6,10 if macro else 41,3):
        t = g/24
        X=x+.065*t+.055*np.sin(t*1.56+phase[0])
        Y=y+.044*t+.048*np.sin(t*1.8+phase[1])
        Z=z-v*t+.026*np.sin(t*2.4+phase[2])
        size=radius*ss(-59.,-23.,g)*ss(.0,.052,Z)*ss(1.90,1.51,Z)*ss(17.,-.5,g)
        for i,o in enumerate(group):
            o.location=(X[i],Y[i],Z[i])
            o.rotation_euler=tuple(phase[:,i]+spin[:,i]*t)
            o.scale=(size[i],)*3
            for prop in ('location','scale','rotation_euler'):
                o.keyframe_insert(prop,frame=g+(JOIN if macro else 0))
    return group