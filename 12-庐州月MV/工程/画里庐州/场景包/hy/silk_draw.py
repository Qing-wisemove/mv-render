"""Blender 4.5 / 5.0 drawing helpers, evaluated in c42's namespace.
The large moving mesh and its yarns are rebuilt without Python per-face objects."""
def new_tri(name,v,f,uv=None,material=None,obj=None,shading=None):
    me=bpy.data.meshes.new(name)
    f=np.asarray(f,np.int32).reshape(-1,3)
    v=np.asarray(v,np.float32).reshape(-1,3)
    me.vertices.add(len(v));me.vertices.foreach_set('co',v.ravel())
    me.loops.add(f.size);me.loops.foreach_set('vertex_index',f.ravel())
    me.polygons.add(len(f));me.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
    me.polygons.foreach_set('use_smooth',np.ones(len(f),bool))
    me.update(calc_edges=True)
    if uv is not None:
        l=me.uv_layers.new()
        l.data.foreach_set('uv',np.asarray(uv,'f').reshape(-1,2)[f.ravel()].ravel())
    if shading is not None:
        a=me.attributes.new('backlight','FLOAT','POINT')
        a.data.foreach_set('value',np.asarray(shading,'f').ravel())
    if material:me.materials.append(material)
    if obj is None:return link(bpy.data.objects.new(name,me))
    old=obj.data
    obj.data=me
    if not old.users:bpy.data.meshes.remove(old)
    return obj
def silk_colour(m,uv):
    # The washed portion of c43 at R0=-.105. Only three textures are needed
    # in the hanging part above the fold. The UV never moves relative to a pick.
    u,v,_=m.n('SeparateXYZ',{0:uv}).outputs
    w0=m.img('hua/hua_xi.png',uv).outputs[0]
    ba=m.img('hua/bai.png',uv,'Non-Color').outputs[0]
    dk=m.mix(1.,w0,(.468,.526,.587),'MULTIPLY')
    c=m.mix(ba,dk,w0)
    c=m.mix(ba,c,(.254,.249,.215))
    du=m.mul(m.sub(u,MU),SW)
    dv=m.mul(m.sub(v,1-MV_),SH)
    return c,ba,du,dv
def silk_mat():
    m=M('Moon - washed open weave, damp gum')
    uv=m.co('UV')
    c,ba,du,dv=silk_colour(m,uv)
    wuv=m.n('CombineXYZ',{0:m.add(.5,m.mul(du,1000/SPAN)),
                    1:m.add(.5,m.mul(dv,1000/SPAN))}).outputs[0]
    tex=m.img('weave.png',wuv,'Non-Color','MIRROR')
    tex.interpolation='Linear'
    value,height,gap=m.n('SeparateColor',{0:tex.outputs[0]}).outputs
    # mm-scale yarn light, scattered and softened with distance
    occ=m.n('Attribute',attribute_name='backlight').outputs['Fac']
    fall=m.step(m.n('CameraData').outputs['View Distance'],.145,.42,1.,.14)
    gain=m.mul(fall,m.add(.39,m.mul(ba,.61)))
    yarn=m.add(.30,m.mul(value,1.08))
    c=m.mix(gain,c,m.mix(1.,c,yarn,'MULTIPLY'))
    shad=m.mul(m.sub(1.,occ),m.val('fire',1.))
    shad=m.mul(shad,m.add(.49,m.mul(ba,.51)))
    c=m.mix(m.mul(shad,.78),c,(.04,.045,.052))
    holes=m.mul(gain,gap)
    c=m.mix(m.mul(holes,.68),c,(.045,.045,.046))
    # Real relief and the wet facing of the threads. Keep a broad highlight
    # on raised folds without turning the unpainted silk white.
    normal=m.n('Bump',{'Strength':m.mul(gain,.62),'Distance':.000087,'Height':height}).outputs[0]
    b=m.bsdf(c,m.add(.28,m.mul(value,.22)),normal,.29,**{'Sheen Weight':.12,
        'Coat Weight':.12,'Coat Roughness':.23})
    # Integrate the tiny lamp over open pores. The distance and penumbra are
    # evaluated against the same capsule as the cloth, in projected space.
    lamp=m.mul(m.mul(occ,m.val('wick',1.)),m.add(.029,m.mul(holes,1.14)))
    # The turned-back, wet fringe occludes the wick.
    back=m.n('NewGeometry').outputs['Backfacing']
    lamp=m.mul(lamp,m.sub(1.,m.mul(back,.975)))
    # Through the slanting sides of a pulled fold the eye sees less of
    # the lamp. The membrane itself masks the far side of a curl.
    oblique=m.n('LayerWeight',{0:.47}).outputs['Facing']
    lamp=m.mul(lamp,m.step(oblique,.03,.68,1.,.28))
    lamp=m.add(m.mul(lamp,m.add(.11,m.mul(ba,.89))),.008)
    bounce=m.n('Emission',{0:(1.,.515,.204),1:lamp}).outputs[0]
    sh=m.n('AddShader',{0:b,1:bounce}).outputs[0]
    mat=m.out(sh);mat.cycles.emission_sampling='NONE'
    return mat
def loom_shadow(V,f):
    """Finite pool of lamplight behind the warp. Project the two ends of
    the real rod, then integrate a soft, widening cast shadow along it."""
    lightpos=np.array([-48.,-510.,31.])
    top=TIP[f]-AX[f]*3.95
    bot=TIP[f]-AX[f]*176.
    y=V[...,1]
    def cast(p):
        v=p-lightpos
        k=(y-lightpos[1])/v[1]
        return lightpos[0]+k*v[0],lightpos[2]+k*v[2]
    a,c=cast(top);b,d=cast(bot)
    dx=b-a;dz=d-c
    u=np.clip(((V[...,0]-a)*dx+(V[...,2]-c)*dz)/(dx*dx+dz*dz+1e-10),0.,1.)
    rho=np.hypot(V[...,0]-a-u*dx,V[...,2]-c-u*dz)
    dist=np.maximum(0.,y-top[1]+u*(top[1]-bot[1]))
    sigma=.94+dist*.077+.77*smooth(10,0,f)
    halfwidth=4.10*(1+dist/500)
    shadow=smooth(halfwidth+sigma,halfwidth-sigma,rho)*np.minimum(1.,5.7/sigma)
    # soft umbra from scattering in wet silk
    shadow=.85*shadow+.15*np.exp(-.65*(rho/(sigma+4.4))**2)
    pen=smooth(42.,6.,np.hypot(V[...,0]+5.,V[...,2]-3.))
    return np.clip(1.-shadow*(.90+.08*pen),0,1)
def thread_mat():
    m=M('Wet filament')
    c=m.ramp(m.n('NewGeometry').outputs['Random Per Island'],(.01,(.205,.194,.155)),
                 (.60,(.395,.367,.282)),(.98,(.47,.435,.36)))
    sh=m.bsdf(c,.38,None,.38,**{'Sheen Weight':.22})
    sh=m.n('AddShader',{0:sh,1:m.n('Emission',{0:(.08,.097,.103),1:.34}).outputs[0]}).outputs[0]
    mat=m.out(sh);mat.cycles.emission_sampling='NONE'
    return mat
def shutter_keys(obj,f,p,v):
    # The centre sample alone determines topology. The shutter uses the
    # velocity through that sample, including the tip's contact velocity.
    if not 9<=f<=62:return
    if np.max(np.abs(v))<.000012:return
    obj.shape_key_add(name='mid exposure',from_mix=False)
    k=obj.shape_key_add(name='travel in one frame',from_mix=False)
    k.data.foreach_set('co',np.asarray(p+v,'f').ravel())
    k.slider_min=-1.
    pref=bpy.context.preferences.edit
    field='keyframe_new_interpolation_type'
    old=getattr(pref,field,None)
    if old is not None:setattr(pref,field,'LINEAR')
    for delta in (-1,0,1):
        k.value=float(delta)
        k.keyframe_insert('value',frame=f+delta)
    k.value=0.
    if old is not None:setattr(pref,field,old)

def silk_velocity(pos,vel,f):
    # Oscillating thread ends and new cuts should not smear a whole frame.
    speed=np.linalg.norm(vel,axis=-1,keepdims=True)
    v=vel*np.minimum(1.,4.8/(speed+.0001))
    delta=(TIP[f+1]-TIP[f-1])*.5
    n,depth=capsule(pos,TIP[f],AX[f],r=6.0)
    c=smooth(.03,1.24,depth)
    return .001*(v*(1.-c)+c*delta)

def draw_yarn(f,prev):
    valid=WIDTH[f]>.005
    if not np.any(valid):
        if prev is not None:prev.hide_render=True
        return prev
    L=THREAD[f,valid].astype(float)*.005
    count,n_steps=L.shape[:2];sides=5
    radius=WIDTH[f,valid,None]*(1-.56*np.linspace(0,1,n_steps)**3)[None,:]
    T=np.gradient(L,axis=1)
    def norm(x):
        return x/np.maximum(np.sqrt((x*x).sum(-1,keepdims=True)),1.e-7)
    T=norm(T)
    U=np.empty_like(T)
    U[:,0]=norm(np.cross(T[:,0],[.117,.973,.28]))
    for i in range(1,n_steps):
        U[:,i]=norm(U[:,i-1]-T[:,i]*(U[:,i-1]*T[:,i]).sum(-1,keepdims=True))
    V=np.cross(T,U)
    a=(np.arange(sides)*math.tau/sides)[None,None,:,None]
    P=L[:,:,None,:]+radius[:,:,None,None]*(np.cos(a)*U[:,:,None,:]+np.sin(a)*V[:,:,None,:])
    ix=np.arange(P.size//3,dtype='i').reshape(count,n_steps,sides)[:,:-1,:]
    j=np.roll(ix,-1,axis=-1)
    faces=np.stack([ix,j,j+sides,j+sides,ix+sides,ix],-1).reshape(-1,3)
    o=new_tri('warp, weft and pulled ends',P*.001+ORIGIN,faces,None,YARN,prev)
    if 26<=f<=62:
        d=(THREAD[f+1,valid].astype(float)-THREAD[f-1,valid].astype(float))*.0025
        vel=silk_velocity(L,d,f)
        shutter_keys(o,f,P*.001+ORIGIN,vel[:,:,None,:])
    o.hide_render=False
    return o
def replace_patch():
    """Join at all 4 x 144 sides of the fixed perimeter without a T-junction.
    The rest of this very same painting still hangs and lies on c43's desk."""
    global gu,gv,SLK
    x0=MU-.0005*SPAN/SW
    x1=MU+.0005*SPAN/SW
    z0=MV_-.0005*SPAN/SH
    z1=MV_+.0005*SPAN/SH
    U=np.r_[np.linspace(0,x0,31,endpoint=False),np.linspace(x0,x1,SIDE+1),np.linspace(x1,1,27)[1:]]
    V=np.r_[np.linspace(0,z0,20,endpoint=False),np.linspace(z0,z1,SIDE+1),np.linspace(z1,1,154)[1:]]
    gu,gv=np.meshgrid(U,V,indexing='ij')
    SLK=ss(.36,.60,gv)
    i,j=np.indices((len(U)-1,len(V)-1))
    sel=(i<31)|(i>=31+SIDE)|(j<20)|(j>=20+SIDE)
    n=len(V)
    k=(i[sel]*n+j[sel])
    tri=np.stack((k,k+n,k+n+1,k,k+n+1,k+1),-1)
    v=cloth(0.)
    # the warm backing falls off at the edge of the bare moon
    shade=np.ones_like(gu)
    obj=new_tri('washed scroll',v,tri,np.stack([gu,1-gv],-1),DAMP,SO,shade)
    # Keep the complete c43 painting on the part lying on the desk.
    obj.data.materials.append(SILK)
    obj.data.polygons.foreach_set('material_index',np.repeat(np.int32(V[j[sel]]>.34),2))
    return obj
