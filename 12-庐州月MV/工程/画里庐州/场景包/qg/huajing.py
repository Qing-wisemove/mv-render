"""Re-stage the scroll's actual scenery for the lower camera, once at build
time. The bridge, frame path and the camera's focus are never transformed.
Loaded by c09.py only for the lake before the planted bank."""
def frame09(eye, target):
    f = np.subtract(target, eye, dtype=float)
    f /= np.linalg.norm(f)
    r = np.cross(f, (0.,0.,1.))
    r /= np.linalg.norm(r)
    return np.array([r,np.cross(r,f),f])

def set_scroll09():
    # c01c's opening lens, then c09's. Match the sight lines of a 28 mm
    # lens in a 30 mm picture. This is a static change of the 3D set.
    old = np.array((3.95,-12.3,3.62))
    eye = np.array((1.,-11.2,2.2))
    A = frame09(old,(1.4,15.,3.78))
    B = frame09(eye,(1.3,15.,3.55))
    scale = 28./30.
    T = B.T @ np.diag((scale,scale,1.)) @ A
    def place(x):
        return eye + (x-old) @ T.T

    # The high ridges are the same five seeded, round, eroded meshes as
    # c01c/c13. Run their skirts down into the lake below the sightline.
    for spec in ((-150,330,170,100,70,1),(-40,430,190,110,52,2),
                 (150,360,150,90,46,3),(270,420,190,110,64,4),
                 (-330,430,200,110,74,6)):
        hill = ns['hill'](*spec,hm)
        ar = np.empty((len(hill.data.vertices),3),'f')
        hill.data.vertices.foreach_get('co',ar.ravel())
        v = place(ar)
        k = ns['ss'](0.,5.5,ar[:,2])
        v[:,2] = ar[:,2]+(v[:,2]-ar[:,2])*k
        ns['setco'](hill, v)

    # The willow used to bisect the picture here. The foreground comes
    # from the two seed-12 flowering limbs in the opening scroll instead.
    for o,_,_ in SWAY:
        o.hide_render=True
    SWAY.clear()
    for ob in S.collection.objects:
        if ob.type!='MESH' or not ob.data.materials:continue
        mat = ob.data.materials[0]
        if not mat:continue
        if mat.name=='bark' and ob not in BOUGH and len(ob.data.vertices):
            p=ob.data.vertices[0].co
            if p.y>11 and (p.x < -16. or p.x>25.):ob.hide_render=True
    for ob in BOUGH:
        ar = np.empty((len(ob.data.vertices),3),'f')
        ob.data.vertices.foreach_get('co',ar.ravel())
        ns['setco'](ob,place(ar))
        ob.hide_render=False
        ob.visible_shadow=False
    from mathutils import Matrix
    turn=Matrix((B.T@A).tolist()).to_quaternion()
    for ob,k,_ in BL:
        p=np.array(ob.location)
        r,u,d=A @ (p-old)
        if d<.01 or r/d<-.66 or u/d>.39 or ob.data==sm_:continue
        ob.location=place(p)
        ob.rotation_quaternion=turn @ ob.rotation_quaternion
        ob.scale=(k*scale,)*3
        ob.hide_render=False
        ob.visible_shadow=False
    # Already in flower on the silk. No simulation, shedding or regrowth.
    lake.b=-60.
    hidden=[o for o,*_ in BL if o.hide_render]
    BL[:]=[meta for meta in BL if not meta[0].hide_render]
    if hidden:bpy.data.batch_remove(hidden)

    # The disc is a distant surface in real perspective. Give it c01c's
    # angular size and measure its centre in the opening frame (mo.MOON1).
    pos=eye+B.T @ (np.array([(.6805-.5)*36./30.,(.5-.2335)*20.25/30.,1.])*415.)
    moon=next(o for o in S.objects if o.type=='MESH' and o.data.materials
              and o.data.materials[0] and o.data.materials[0].name=='moon')
    moon.location=pos
    moon.rotation_euler=Vector(-B[2]).to_track_quat('Z','Y').to_euler()
    moon.scale=(415.*.0375*36./30.,)*3
    moon.hide_render=False
    moon.visible_shadow=False
    moon.visible_diffuse=False
    # A nearly even, very pale moon. No self-lit rim or hard cast light.
    for n in moon.data.materials[0].node_tree.nodes:
        if n.type=='VALTORGB':
            for pt,col in zip(n.color_ramp.elements,((.85,.84,.78),(.92,.91,.84),(.955,.95,.89))):
                pt.color=(*col,1.)
    # Air softens the edge of the physical disc. Fade the reflection
    # through the low haze as the line of sight comes down to water level.
    m=ns['M']('mist outside moon')
    m.N=moon.data.materials[0].node_tree.nodes
    m.L=moon.data.materials[0].node_tree.links
    out=next(n for n in m.N if n.type=='OUTPUT_MATERIAL')
    radius=m.n('VectorMath',{0:m.co('Object')},operation='LENGTH').outputs['Value']
    soft=m.step(m.add(radius,m.mul(m.sub(m.noise(3.,d=4),.5),.044)),.707,.999,1.,0.)
    visibility=m.val('Haze',1.)
    slope=m.n('LightPath').outputs['Is Glossy Ray']
    transmission=m.sub(1.,m.mul(slope,m.sub(1.,visibility)))
    cover=m.mul(soft,transmission)
    # A continuous thin veil, rather than stochastic alpha at the limb:
    # every path samples the same radiance plus transmitted background.
    transmitted=m.n('BsdfTransparent',{0:m.mix(cover,(1.,1.,1.),(0.,0.,0.))}).outputs[0]
    m.L.new(m.mul(cover,.51),MOONE.inputs[1])
    both=m.n('AddShader',{0:transmitted,1:MOONE.outputs[0]}).outputs[0]
    m.L.new(both,out.inputs[0])
    moon.scale=tuple(1.135*x for x in moon.scale)
    wd=S.world.node_tree
    halo=next(n for n in wd.nodes if n.type=='VECT_MATH' and n.operation=='DOT_PRODUCT')
    halo.inputs[1].default_value=Vector(pos-eye).normalized()

    # Brush a broad bank of cool cloud across the sky. Position is in
    # the world, so both the surface of the lake and the lens see it.
    m.N=wd.nodes
    m.L=wd.links
    m._p={}
    dsky=halo.outputs['Value']
    # The edge of the wider bank is broken up by the existing cloud noise.
    wpos=halo.inputs[0].links[0].from_socket
    coords=m.n('VectorMath',{0:wpos,1:(1.,1.,2.7)},operation='MULTIPLY').outputs[0]
    haze=m.n('TexNoise',{'Vector':coords,'Scale':5.8,'Detail':5.,'Distortion':.4}).outputs[0]
    centre=m.step(m.add(dsky,m.mul(m.sub(haze,.5),.036)),.935,.999)
    centre=m.mt('POWER',centre,1.8)
    weight=m.val('Wash',1.)
    clouds=next(n for n in wd.nodes if n.type=='TEX_NOISE')
    edge=m.step(clouds.outputs[0],.30,.67,.66,1.3)
    sheen=m.n('LightPath').outputs['Is Glossy Ray']
    strength=m.mul(weight,m.sub(1.,m.mul(sheen,.85)))
    wisps=m.step(haze,.19,.79,.78,1.18)
    density=m.mul(m.mul(m.mul(centre,edge),wisps),strength)
    # A thinner, lower wisp catches the brighter light at the bottom of
    # the moon. It lets paint() reserve the silk on all four quadrants.
    elev=m.n('SeparateXYZ',{0:wpos}).outputs[2]
    under=m.step(elev,.157,.285,.375,.045)
    local=m.step(m.add(dsky,m.mul(m.sub(haze,.5),.004)),.988,.9998)
    density=m.add(density,m.mul(strength,m.mul(under,local)))
    background=SKY.inputs[0].links[0].from_socket
    new_col=m.mix(density,background,(.065,.086,.102))
    m.L.new(new_col,SKY.inputs[0])
    # The broader, dusk-blue wash behind the bare light. Use the original
    # sky colours at the waterline and when looking down into the water.
    sky=next(n for n in wd.nodes if n.type=='VALTORGB' and len(n.color_ramp.elements)==4
             and n.color_ramp.elements[0].position<.01)
    stops=sky.color_ramp.elements
    keep=[tuple(q.color) for q in stops]
    blue=[(.60,.34,.20,1.),(.355,.275,.25,1.),(.077,.122,.153,1.),(.037,.066,.109,1.)]
    print('SCROLL',len(BOUGH),'boughs,',sum(not o.hide_render for o,*_ in BL),
          'blossoms, moon',tuple(moon.location),flush=True)
    # The original shallow-angle reflections must be back before the
    # camera reaches the bank. Use the kit's own upper windows for the
    # reflection rays only, like the two lanterns in the unmodified tail.
    # The camera still sees a single, fixed pavilion and the lower gate.
    # The low veil over the water progressively masks the further return.
    def return_in_mist(parts, passer=False):
        factors=[]
        copies={}
        for obj in parts:
            if obj.type!='MESH' or not obj.data.materials: continue
            oldmat=obj.data.materials[0]
            if oldmat not in copies:
                tmp=oldmat.copy()
                copies[oldmat]=tmp
                m.N,m.L=tmp.node_tree.nodes,tmp.node_tree.links
                port=next(n for n in m.N if n.type=='OUTPUT_MATERIAL').inputs[0]
                shader=port.links[0].from_socket
                strength=m.val('WaterMist',0.)
                factors.append(strength)
                al=strength if passer else m.mul(strength,m.n('LightPath').outputs['Is Glossy Ray'])
                m.L.new(m.mixsh(al,shader,m.n('BsdfTransparent').outputs[0]),port)
            if passer:
                slot=obj.material_slots[0]
                slot.link='OBJECT'
                slot.material=copies[oldmat]
            else:
                obj.data.materials[0]=copies[oldmat]
        return factors
    west=return_in_mist(gate_lights09)
    east=return_in_mist(pavilion09)
    # Follow the same pair as the bank. Passing through the shallow
    # mist, the dark return appears gradually, before the lamps are lit.
    reflections=[]
    for _,_,pair,_,_ in PEO:
        for body,stick in pair:
            reflections.extend(body)
            reflections.append(stick)
    sleeves=return_in_mist(reflections,passer=True)
    # The camera positions themselves are those of the approved lake.
    # Bake handles for Cycles so the near blossoms really pass the lens
    # in the shutter interval. The still used to make the ink has no blur.
    for keyframe in range(51):
        look(keyframe/24.,K,3.4)
        for obj,attr in ((cam,'location'),(cam,'rotation_euler'),
                         (cam.data,'lens'),(cam.data.dof,'focus_distance')):
            obj.keyframe_insert(attr,frame=keyframe)
    look(0.,K,3.4)
    def dusk(f):
        S.render.use_motion_blur=f>3
        S.render.motion_blur_shutter=.42*e(3.,27.,f)
        for s in sleeves:s.default_value=1.-e(39.,48.,f)**2
        veiling=e(26.,46.,f)
        for o in gate_lights09:o.visible_glossy=veiling>0.
        for o in pavilion09:o.visible_glossy=veiling<1.
        for s in west:s.default_value=1.-veiling
        for s in east:s.default_value=veiling
        k=1.-e(20,46,f)
        for pt,original,tint in zip(stops,keep,blue):
            pt.color=tuple(a+(b-a)*k for a,b in zip(original,tint))
        halo.inputs[1].default_value=Vector(MOON).normalized().lerp(Vector(pos-eye).normalized(),k).normalized()
        HALO.outputs[0].default_value=1.-.87*k
        weight.default_value=(.445-.265*e(12.,29.,f))*k
        visibility.default_value=.265*(1.-e(22.,42.,f))
    S.world.cycles.sampling_method='NONE'
    S.cycles.diffuse_bounces=1
    S.cycles.glossy_bounces=1
    S.cycles.min_light_bounces=0
    print('VISIBLE',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH' and not o.hide_render))
    return dusk

dusk09=set_scroll09()
