"""A single rail and a single moving volume for the two sets.

Loaded after lib.py. The coordinates on the rail are relative to the glowing
coal. Change of set is a similarity, applied equally to the eye and the gas.
"""

COAL = Vector((-.100,-.365,.9135))
OFFSET = 128
MAG = 2.


def view_rotation(yaw, dip):
    return Quaternion((0,0,1), math.radians(-yaw)) @ Quaternion((1,0,0), math.radians(90-dip))


# f, x, depth to incense, height, yaw, depression, lens, focus, T-stop
APPROACH = [
    (89,-.257,.914,.229, 8.5,11.35, 41.35,.970,2.65),
    (99,-.204,.862,.229, 7.72,8.95, 42.5,.892,2.6),
    (106,-.148,.774,.229, 7.08,9.35, 43,.787,2.9),
    (111,-.098,.647,.222, 6.44,10.8, 43,.661,3.6),
    (116,-.051,.450,.211, 5.84,13.12, 42,.471,4.7),
    (120,-.023,.289,.198, 5.42,14.97, 40,.300,6.5),
    (124,-.006,.152,.180, 5.02,16.61, 38,.146,15.),
    (128,.009,.076,.160, 4.75,18., 36,.062,29.),
    (132,.020,.030,.146, 4.53,19.36, 34,.035,33.),
    (136,.029,-.007,.135, 4.32,20.68, 32,.035,32.),
    (141,.036,-.046,.125, 4.1,22.3, 31,.026,19.),
    (147,.041,-.078,.120, 3.85,24.1, 30,.023,18.),
]


def in_plume(f):
    x,d,z,a,b,l,focus,stop = rail(f,APPROACH)
    return Vector((x,-d,z)),view_rotation(a,b),l,focus,stop


PAPER_EYE = Vector((.193,-.650,.947))
PAPER_ROT = view_rotation(-6.9,55.2) @ in_plume(OFFSET)[1].inverted()
PAPER_ORIGIN = PAPER_EYE - PAPER_ROT @ (in_plume(OFFSET)[0]*MAG)


def first_rail(f,K):
    if f < 100:
        p = rail(f/24,K)
        eye = Vector(p[:3])
        a,b = rail(f,[(-4,-15.95,42.2),(5,-15.84,42.25),
                      (21,-11.06,36.63),(51,.37,24.37),(75,8.45,14.33),
                      (85,8.8,11.64),(99,7.72,8.95),(106,7.08,9.35)])
        rot = view_rotation(a,b)
        l,focus,stop = p[6:9]
        if f<85:
            return eye,rot,l,focus,stop
        u = e5(85,99,f)
        v,q,ln,fd,fs = in_plume(f)
        return (eye.lerp(COAL+v,u),rot.slerp(q,u),l*(1-u)+ln*u,
                focus*(1-u)+fd*u,stop*(1-u)+fs*u)
    v,q,l,fd,fs = in_plume(f)
    return COAL+v,q,l,fd,fs


def second_rail(f,K):
    v,q,l,fd,fs = in_plume(f+OFFSET)
    v = PAPER_ORIGIN + PAPER_ROT @ (v*MAG)
    q = PAPER_ROT @ q
    if f<4:
        return v,q,l,fd*MAG,fs/MAG
    a,b = rail(f,[(0,-6.9,55.2),(6,-7.14,57.23),(14,-7.42,60.68),
                  (40,-6.9,67.5),(58,-5.3,76.7),(80,-3.65,84.99)])
    x,y,z,ln,focus,stop = rail(f,[
        (3,.203,-.620,.885,34.5,.125,12.),
        (6,.210,-.598,.860,32.,.49,10.),
        (12,.190,-.613,.959,30.5,1.10,7.8),
        (19,.176,-.592,1.010,30.6,1.16,6.5),
        (40,.125,-.468,1.155,32.0,1.25,5.),
        (58,.066,-.262,1.350,37.5,1.38,4.6),
        (80,0,-.049,1.54,46.,1.54,5.)])
    k = e5(5,13,f)*(1-e5(50,74,f))          # the words stay clear of the sung line at the foot of the picture
    b += 2.3*k; ln *= 1-.145*k
    u = e5(3,8,f)
    return (v.lerp(Vector((x,y,z)),u),q.slerp(view_rotation(a,b),u),
            (1-u)*l+u*ln,fd*MAG*(1-u)+focus*u,(1-u)*fs/MAG+stop*u)


def travel(K,n,paper=False):
    marks = []
    for f in range(-4,n+5):
        eye,q,l,fd,fs = (second_rail if paper else first_rail)(f,K)
        aim = eye + q @ Vector((0,0,-1))
        marks.append((f/24,*eye,*aim,l,fd,fs))
    o = camera(marks,n,sm=.052,shutter=.44)
    o.data.clip_start=.001
    return o



def grounding(rows,cols):
    """Destination of four contiguous branches of the last turn of smoke.
    Cubic centrelines in the supplied 1920 x 1080 mask. The wide returning
    stroke in the right column and the hook in the left are convenient registration marks.
    """
    arcs=np.array([
        [(1170,670),(1229,685),(1208,748),(1167,715)],
        [(858,309),(884,329),(871,387),(838,377)],
        [(1169,431),(1151,513),(1278,503),(1257,452)],
        [(1145,254),(1181,295),(1260,300),(1214,266)]],dtype='f')
    r=np.arange(rows)
    band=rows//4
    i=r//band
    t=((r%band)/(band-1)).astype('f')[:,None]
    a,b,c,d=arcs[i].transpose(1,0,2)
    p=a*(1-t)**3+3*b*t*(1-t)**2+3*c*t*t*(1-t)+d*t**3
    tangent=(b-a)*(1-t)**2+2*(c-b)*t*(1-t)+(d-c)*t*t
    normal=tangent[:,::-1]*np.array([1.,-1.])
    normal/=np.linalg.norm(normal,axis=1)[:,None]
    u=np.linspace(-1,1,cols,dtype='f')[None,None,:]
    width=(np.sin(np.pi*t).clip(0,1)**.56*6.8)[:,:,None]
    xy=p[:,None,None,:]+normal[:,None,None,:]*(u*width)[...,None]
    goal=np.zeros((rows,1,cols,3),'f')
    goal[...,:2]=(xy-(960,540))*[1/1200,-1/1200]
    goal[...,2]=.0012
    goal=(goal-np.array(PAPER_ORIGIN,dtype='f'))@np.array(PAPER_ROT.to_matrix(),dtype='f')/MAG
    margin=ss(0.,.12,np.minimum(t,1-t))[:,:,None]
    rate=(.4*np.sin(i*2.4)+.42*t[:,0])[:,None,None].astype('f')
    return goal,margin,rate


def settle(P,depth,f,anchors):
    # Follow the same material points all the way to the fibres. Each
    # branch retains its local eddies as its leading end meets the ink.
    goal,margin,rate=anchors
    u=ss(3.55,11.85,f+rate)
    fold=P-P.mean(axis=2,keepdims=True)
    q=u[...,None]
    # While the plume expands into the much larger paper set, preserve
    # the translucent edges. Soot collects at the spine of each stroke.
    wet=e(5.25,7.7,f)*e(10.,8.,f)
    span=np.linspace(-1,1,P.shape[2],dtype='f')[None,None,:]
    transfer=(1.-.67*wet)*(1.-.96*wet*ss(.34,1.,np.abs(span)))
    dest=P*(1.-q)+goal*q+fold*((7.-1.35*wet)*q*(1.-q))
    density=depth*(1.-.72*u)*(1.-.52*wet)+.027*transfer*margin*(u*(1.-u))*4
    density*=1.-e(3.,4.,f)*(1.-margin)
    density*=1.-e(10.,12.,f)
    return dest,density


def plume(paper=False):
    """Resolve the thin layers analytically and the mixed aerosol as a VDB.
    For optical depth d, transmitted and scattered radiance are respectively
    exp(-d) and Li * (1-exp(-d)). Both terms are evaluated on the same ray.
    """
    def place(o):
        if paper:
            o.location=PAPER_ORIGIN
            o.rotation_mode='QUATERNION'
            o.rotation_quaternion=PAPER_ROT
            o.scale=(MAG,)*3
        else:
            o.location=COAL
        o.visible_shadow=False
        o.visible_diffuse=False
        o.visible_glossy=False

    vol=bpy.data.volumes.new('Incense | dispersed grains')
    fog=link(bpy.data.objects.new('Incense | mixing',vol))
    place(fog)
    drift=Vector((.001,.022,.004))
    fog.location+=(PAPER_ROT @ (drift*MAG) if paper else drift)
    vol.render.space='OBJECT'
    vol.render.step_size=.006
    m=M('Incense | light through the core')
    rho=m.n('VolumeInfo').outputs['Density']
    sigma=m.mul(rho,m.val('mass'))
    geo=m.n('VectorTransform',{0:m.co('World')},vector_type='POINT',
            convert_from='WORLD',convert_to='OBJECT').outputs[0]
    x,y,z=m.n('SeparateXYZ',{0:geo}).outputs
    side=m.step(m.add(x,m.mul(y,.41)),-.024,.023)
    col=m.mix(side,(.415,.222,.107),(.041,.142,.224))
    col=m.mix(m.val('tint'),col,(.063,.035,.019))
    k=m.mul(m.add(.255,m.mul(.96,m.step(rho,.048,.74))),2**(.5 if paper else 0))
    absorb=m.n('VolumeAbsorption',{'Color':(0.,0.,0.),'Density':sigma})
    src=m.n('Emission',{0:col,1:m.mul(sigma,k)})
    m.n('OutputMaterial',{'Volume':m.n('AddShader',{0:absorb.outputs[0],1:src.outputs[0]}).outputs[0]})
    vol.materials.append(m.m)
    # The fine fraction: thin limit of the same simulation. Keep both
    # sides of every fold, including the parts behind the lamp-lit edge.
    s=M('Incense | folded laminae')
    geo=s.n('NewGeometry').outputs
    cos=s.n('VectorMath',{0:geo['Normal'],1:geo['Incoming']},operation='DOT_PRODUCT').outputs['Value']
    cos=s.mt('MAXIMUM',s.mt('ABSOLUTE',cos),.105)
    raw=s.n('Attribute',attribute_name='depth').outputs['Fac']
    tau=s.mt('DIVIDE',s.mul(raw,s.val('thickness')),cos)
    trans=s.mt('EXPONENT',s.mul(tau,-1.))
    light=s.n('Attribute',attribute_name='incident').outputs['Color']
    light=s.mix(s.val('ink'),light,(.008,.005,.004))
    lit=s.n('Emission',{0:light,1:2**(.50 if paper else 0.)}).outputs[0]
    mat=s.out(s.mixsh(trans,lit,s.n('BsdfTransparent').outputs[0]))
    mat.cycles.emission_sampling='NONE'
    flow=np.load(os.path.join(here,'plume','tracers.npy'),allow_pickle=False)
    rows,layers,cols=flow.shape[1:]
    anchors=grounding(rows,cols)
    F=[]
    for j in range(rows-1):
        for i in range(layers):
            for k in range(cols-1):
                q=(j*layers+i)*cols+k
                F.append((q,q+1,q+1+cols*layers,q+cols*layers))
    sheet=mesh(np.zeros((rows*layers*cols,3)),F,mat,True,name='Incense | transported sheets')
    place(sheet)
    me=sheet.data
    me.attributes.new('depth','FLOAT','POINT')
    me.attributes.new('incident','FLOAT_COLOR','POINT')
    # Cycles samples the actual transported surface during the shutter.
    base=sheet.shape_key_add(name='Position')
    delta=sheet.shape_key_add(name='Advect')
    delta.slider_min=-1
    for f in range(-1,17 if paper else 146):
        for df in (-.23,0.,.23):
            delta.value=df/.23
            delta.keyframe_insert('value',frame=f+df)
    delta.value=0
    def coords(a):
        p=a['p'].astype('f')*(1./80000)
        p[...,2]+=.15
        return p
    def update(frame):
        start=time.perf_counter()
        f=frame+(OFFSET if paper else 0)
        fog.hide_render=not (124<=f<=133)
        sheet.hide_render=f>=140
        if f>=140:
            return
        if not fog.hide_render:
            vol.filepath=os.path.join(here,'plume','smoke_%03d.vdb'%f)
            if not os.path.isfile(vol.filepath):
                raise FileNotFoundError(vol.filepath)
            mass=rail(f,[(121,0),(124,2.),(126,17.),(128,460.),(130,575.),
                         (131,410.),(132,86.),(134,6.),(137,0.)])[0]
            V_(m.m,'mass').default_value=mass
            V_(m.m,'tint').default_value=e(130,137,f)
        a=flow[f]
        P=coords(a)
        depth=a['thickness'].astype('f')
        warm=a['lamp'].astype('f')/240
        cool=a['moon'].astype('f')/240
        vel=np.zeros_like(P)
        vel[:-6]=coords(flow[f+1])[6:]-P[:-6]
        vel*=ss(.005,.044,P[...,2])[...,None]*.23
        z=P[...,2]
        depth*=.092+.64*ss(.014,.101,z)
        depth*=ss(rows-2,rows-38,np.arange(rows))[:,None,None]
        depth*=ss(.015,.005,np.linalg.norm(np.gradient(P,axis=0),axis=3))
        depth=np.minimum(depth,.055)
        depth*=1.-.68*ss(.102,.21,z)
        u=np.linspace(-1.,1.,cols,dtype='f')[None,None,:]
        born=(f-128)/24.-np.arange(rows,dtype='f')[:,None,None]/144.
        # Uneven feed along neighbouring streamlines. Labelled by birth
        # time: the finer striations are transported, never sliding on UV.
        grain=u+.044*np.sin(13*born+3*u)+.016*np.sin(21*born-7*u)
        density=.81+.19*np.cos(11*grain+3*born)+.13*np.cos(28*grain+8*born)+.08*np.sin(44*grain-8*born)
        depth*=density*ss(1.,.62,np.abs(u))
        if f>131:
            landing,newdepth=settle(P,depth,f-OFFSET,anchors)
            after,_=settle(P+vel,depth,f-OFFSET+.23,anchors)
            P,vel,depth=landing,after-landing,newdepth
        # Near the coal the filaments are sub-pixel. Resolve the second
        # lamina only for the macro pass. Do not leave zero-opacity faces
        # in the light path once this fraction has mixed into the plume.
        edge=e5(123,127,f)*e5(134,130,f)
        if not edge:
            P[:,1]=0.
            vel[:,1]=0.
        depth[:,1]*=.54*edge
        base.data.foreach_set('co',P.ravel())
        delta.data.foreach_set('co',(P+vel).ravel())
        me.vertices.foreach_set('co',P.ravel())
        rgba=np.empty((*z.shape,4),'f')
        rgba[...,0]=.019+.89*warm+.147*cool
        rgba[...,1]=.028+.455*warm+.339*cool
        rgba[...,2]=.037+.178*warm+.506*cool
        rgba[:,1,:,:3]*=np.array([.80,.983,1.22],dtype='f')
        rgba[...,3]=1.
        me.attributes['depth'].data.foreach_set('value',depth.ravel())
        me.attributes['incident'].data.foreach_set('color',rgba.ravel())
        me.update()
        me.shape_keys.update_tag()
        thick=rail(f,[(0,5.7),(101,6.),(111,7.),(120,9.5),(125,15.),
                      (129,26.),(132,19.),(136,12.),(140,5.),(144,0.)])[0]
        V_(mat,'thickness').default_value=thick
        V_(mat,'ink').default_value=e(131,135.9,f)
        print('INCENSE %3d %.4fs'%(frame,time.perf_counter()-start),flush=True)
    return update


