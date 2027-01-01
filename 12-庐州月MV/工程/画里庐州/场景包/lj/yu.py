"""The two rain joins. Loaded into a shot after lib.py.

Only the wet surfaces and camera marks are shared. No images, render passes
or scene files from the other side of an edit are needed.
"""

def yu_coords(o, points):
    """Fixed topology. Write the position attribute in bulk and invalidate
    the evaluated mesh without rebuilding the edges of every rain ribbon.
    """
    me=o.data
    flat=np.ascontiguousarray(points,dtype='f').ravel()
    me.attributes['position'].data.foreach_set('vector',flat)
    me.update()


def yu_key(cam, f, eye, direction, lens, focus, stop):
    q = Vector(direction).to_track_quat('-Z', 'Y')
    cam.location = eye
    cam.rotation_quaternion = q
    c = cam.data
    c.lens = lens
    c.dof.focus_distance = focus
    c.dof.aperture_fstop = stop
    for owner, key in ((cam,'location'), (cam,'rotation_quaternion'),
                       (c,'lens'), (c.dof,'focus_distance'), (c.dof,'aperture_fstop')):
        owner.keyframe_insert(key, frame=f)


def yu_water(exposure, tea=False):
    """Specular image of the silk lamp and the opening under the eaves.

    The source is parametrised in *reflected directions*, like the high
    transom on the pool of tea. Its curvature, size and occlusion come from
    the actual meniscus. Keep the transmitted image except in the narrow
    cone occupied by the bright opening when the lens reaches the water.
    """
    m = M('一滴 · 纱灯与天光')
    sky = m.val('云隙')
    cool = m.val('雨色')
    beam = m.val('灯心')
    geo = m.n('NewGeometry').outputs
    def local(v):
        return m.n('VectorTransform', {0:v}, vector_type='VECTOR',
                   convert_from='WORLD', convert_to='CAMERA').outputs[0]
    def scale(v,k):
        return m.n('VectorMath',{0:v,'Scale':k},operation='SCALE').outputs[0]
    def add(a,b):
        return m.n('VectorMath',{0:a,1:b},operation='ADD').outputs[0]
    def sq(v):
        return m.mul(v,v)
    def bell(v):
        return m.mt('EXPONENT',m.mul(-1.,sq(v)))
    eye = geo['Incoming']
    normal = geo['Normal']
    rv = local(m.n('VectorMath',{0:scale(eye,-1.),1:normal},operation='REFLECT').outputs[0])
    x,y,z = m.n('SeparateXYZ',{0:rv}).outputs
    # A broken reflection of the garden above the low, dark window rail.
    def mist(s,d):
        return m.n('TexNoise',{'Vector':rv,'Scale':s,'Detail':d,'Roughness':.61}).outputs[0]
    clouds = mist(2.8,4.)
    leaves = mist(13.,3.)
    grain = m.add(m.mul(m.sub(clouds,.5),.58),m.mul(m.sub(leaves,.5),.16))
    h = m.add(m.add(y,m.mul(x,-.21)),m.mul(.64,grain))
    wash = m.step(h,-.32,.54)
    low = m.mix(cool,(.026,.010,.004),(.003,.014,.019))
    high = m.mix(cool,(.218,.101,.041),(.127,.292,.306))
    light = m.mix(wash,low,high)
    sill = m.mul(bell(m.mul(m.add(h,.29),9.)),m.step(x,.64,-.28))
    band = m.mul(bell(m.mul(m.add(h,.52),21.)),m.step(x,-.34,.86))
    light = add(light,scale((.37,.61,.64),m.add(m.mul(sill,.17),m.mul(band,.30))))
    # Oval silk shade, softer light outside it, a hot but small oil flame.
    u = m.add(m.sub(x,beam),m.mul(grain,.36))
    v = m.add(m.sub(y,.063),m.mul(grain,.27))
    r2 = m.add(sq(m.mul(u,4.9)),sq(m.mul(v,3.25)))
    aura = m.mt('EXPONENT',m.mul(r2,-.32))
    silk = m.step(r2,.46,1.36,1.,0.)
    wick = m.mul(bell(m.mul(m.add(u,m.mul(v,.13)),21.)),bell(m.mul(m.add(v,.042),6.)))
    colour = m.mix(cool,(1.,.455,.111),(.505,.87,.895))
    gold = m.add(m.mul(aura,.45),m.add(m.mul(silk,.79),m.mul(wick,1.13)))
    light = add(light,scale(colour,gold))
    # Secondary sliver of sky on the grazing edge, separated by dark water.
    slope=m.add(x,m.add(m.mul(y,.29),m.mul(grain,.11)))
    glint=m.mul(bell(m.mul(m.sub(slope,.82),42.)),bell(m.mul(m.sub(y,.24),4.6)))
    light = add(light,scale((.43,.81,.92),m.mul(1.32,glint)))
    reflected = m.n('Emission',{0:light,1:2.**(-exposure)}).outputs[0]
    glass = m.n('BsdfGlass',{'Color':(.902,.711,.433) if tea else (.962,.994,.996),
                             'Roughness':.018 if tea else .004,'IOR':1.334}).outputs[0]
    ray = m.n('LightPath').outputs
    # Outside the reflection of the silk, the wet lip is mostly transparent.
    # At the edge the actual room and the shadow of the crease show through.
    shade_mask=m.add(m.mul(.45,aura),m.mul(.55,silk))
    cone=m.add(sky,m.mul(m.sub(1.,sky),m.mul(.78,shade_mask))) if tea else sky
    film = m.mixsh(m.mul(cone,ray['Is Camera Ray']),glass,reflected)
    shade = m.n('BsdfTransparent',{0:(.63,.69,.72)}).outputs[0]
    mat = m.out(m.mixsh(ray['Is Shadow Ray'],film,shade))
    mat.cycles.emission_sampling='NONE'
    def at(f):
        # Signed exposure relative to c17:0. One continuous pass of the
        # highlight, including the four exposures inside the water.
        cool.default_value = e(-4.6,2.35,f)
        beam.default_value = -.08-.023*min(6,max(-8,f))
        sky.default_value = (.052+.948*e(-5.95,-2.1,f))*(1-e(1,5.9,f))
    return mat,at


class YuEave:
    """One corner of the near gallery. Local +Y looks out of the house.
    All joinery and flowing water in metres, even in the centimetre set.
    The camera crosses x=0 halfway between exposures 95 and 96.
    """
    def __init__(self, origin, yaw, units, expo):
        self.root=link(bpy.data.objects.new('雨廊 · 柱上水痕',None))
        self.root.location=origin
        self.root.rotation_euler.z=yaw
        self.root.scale=(units,)*3
        self.parts=[]
        def attach(o):
            o.parent=self.root
            self.parts.append(o)
            return o
        rng=np.random.default_rng(418)
        def heartwood(horizontal=False):
            m=M('雨檐 · 枋' if horizontal else '雨檐 · 湿杉')
            axis=(.078,1.,1.) if horizontal else (1.,1.,.078)
            ring=m.noise(37,axis,5,dist=.37)
            pores=m.noise(365,axis,3,dist=.12)
            wet=m.noise(18,axis,4,dist=.73,loc=(5,7,2))
            fibre=m.add(m.mul(.62,ring),m.mul(.38,pores))
            c=m.ramp(fibre,(.28,(.005,.003,.002)),(.47,(.022,.011,.008)),
                     (.56,(.045,.023,.015)),(.69,(.085,.052,.031)))
            # Old oil is mostly gone from the ridges. The soaked grooves
            # still catch the thin slit of sky between the roofs.
            polish=m.step(wet,.38,.62)
            n=m.bump(m.add(ring,m.mul(pores,.49)),.53,.00053*units)
            diffuse=m.bsdf(c,m.sub(.54,m.mul(.35,polish)),n,.20,
                           **{'Coat Weight':m.mul(.195,polish),'Coat Roughness':.20,'Coat IOR':1.334})
            light=m.n('Emission',{0:m.mix(polish,c,(.014,.024,.028)),
                                  1:m.mul(m.add(.12,m.mul(fibre,.43)),2**(-expo))}).outputs[0]
            wet_wood=m.n('AddShader',{0:light,1:diffuse}).outputs[0]
            if units==1.:
                # The return is under the roof, screened from the wet sky
                # softbox used for the split bamboo in the window set.
                norm=m.n('VectorTransform',{0:m.n('NewGeometry').outputs['True Normal']},
                         vector_type='NORMAL',convert_from='WORLD',convert_to='OBJECT').outputs[0]
                side=m.n('SeparateXYZ',{0:norm}).outputs[0]
                wet_wood=m.mixsh(m.step(side,.22,.82,0.,.96),wet_wood,light)
            mat=m.out(wet_wood)
            mat.cycles.emission_sampling='NONE'
            return mat
        post,beam=heartwood(),heartwood(True)
        b=Bag()
        b.box((0,.09,-.946),(.236,.18,2.028))
        attach(bevel(b.done(post,name='檐柱 · 落在石础上'),.0085,5))
        b=Bag()
        b.box((0,.09,-1.992),(.285,.247,.077))
        attach(bevel(b.done(plain('柱础 · 石',(.025,.033,.036),(.095,.108,.103),29),
                            name='柱础'),.004,2))
        b=Bag()
        b.box((-.46,.074,.111),(1.23,.198,.092))
        b.box((-.003,.083,.052),(.293,.194,.027))
        b.box((0,.083,.0355),(.262,.178,.010))
        b.box((-.464,-.032,.136),(1.24,.034,.081))
        b.box((-.462,-.049,.102),(1.246,.013,.014))
        # The two short stepped corbels have separate end grain and arrises.
        for j in range(2):
            b.box((-.089-j*.028,.065,.03-.019*j),(.183-j*.064,.138,.019))
        attach(bevel(b.done(beam,name='挑檐 · 柱头与承枋'),.0026,3))
        # Several pan ends with a shallow upturn and real, rolled tile lips.
        b=Bag()
        for j in range(9):
            x=.087-.139*j+rng.uniform(-.003,.003)
            a=np.linspace(-1.,1.,23)
            t=np.linspace(0.,1.,8)[:,None]
            y=-.083+.29*t+.0037*np.sin(3*a+j)+rng.uniform(-.004,.004)
            z=.175+.025*a*a+.095*t+.0017*np.sin(4*a+2*j)
            top=np.stack([x+a*.0698+0*t,y,z],-1)
            b.grid(np.concatenate([top,top[::-1]-(0,0,.008)]),True)
            b.tube(top[0]-(0,0,.003),.005,9)
        attach(b.done(plain('滴水青瓦',(.01,.015,.016),(.043,.054,.055),39,.39,.23,.001*units),
                      True,'近檐 · 瓦口'))

        # A reflected strip of broken skylight on the actual curved water.
        # Keeping the sky in the local frame also keeps the two sets' different
        # world units and exposure offsets out of the specular highlight.
        m=M('沿柱走水')
        n=m.n('NewGeometry').outputs['Normal']
        nn=m.n('VectorTransform',{0:n},vector_type='NORMAL',
               convert_from='WORLD',convert_to='OBJECT').outputs[0]
        nx,ny,nz=m.n('SeparateXYZ',{0:nn}).outputs
        soft=m.noise(78,(.83,.91,.44),3)
        def strip(x,w):
            v=m.mul(m.sub(m.add(nx,m.mul(nz,.39)),x),1./w)
            return m.mt('EXPONENT',m.mul(-1.,m.mul(v,v)))
        spec=m.add(m.mul(strip(-.56,.18),.57),m.mul(strip(.72,.09),.97))
        streak=m.mul(m.add(.052,spec),m.add(.075,m.mul(m.step(soft,.32,.69),.67)))
        c=m.mix(m.step(nx,.42,.96),(.26,.51,.61),(.62,.48,.31))
        shine=m.n('Emission',{0:c,1:m.mul(streak,2.**(-expo))}).outputs[0]
        clear=m.n('BsdfGlass',{'Color':(.81,.91,.95),'Roughness':.045,'IOR':1.333}).outputs[0]
        mat=m.out(m.n('AddShader',{0:clear,1:shine}).outputs[0])
        mat.cycles.emission_sampling='NONE'

        # Unequal rivulets are guided by the same grooves throughout the
        # passage. A pulse thickens the thread, then runs down and thins.
        self.z=np.linspace(.049,-.38,157)[None,:]
        self.a=np.linspace(0,math.tau,11,endpoint=False)[None,:,None]
        lanes=np.array([-.111,-.095,-.088,-.069,-.047,-.042,-.035,-.018,
                        .002,.016,.021,.041,.057,.073,.079,.102,.112])
        m=len(lanes)
        self.ph=rng.uniform(0,6.28,(m,1))
        self.width=rng.uniform(.00045,.0023,(m,1))
        self.width[[3,6,10,13]]=np.array([[.0039],[.0031],[.0043],[.0035]])
        self.speed=rng.uniform(.166,.41,(m,1))
        z,p=self.z,self.ph
        self.xx=lanes[:,None]+.0022*np.sin(34*z+p)+.00125*np.sin(81*z+2*p)+.00031*np.cos(251*z-p)
        b=Bag()
        for _ in lanes:b.grid(np.zeros((self.a.shape[1],z.size,3)),True)
        self.water=attach(b.done(mat,True,'雨线 · 随纹理流下'))
        self.water.visible_shadow=False
        b=Bag()
        for i in range(173):
            x=rng.uniform(-.109,.109)
            z=rng.uniform(-.185,.029)
            r=rng.uniform(.00032,.00193)
            b.lathe([(0.,-r),(.74*r,-.74*r),(r,-.12*r),(.87*r,.77*r),
                     (.30*r,1.38*r),(0.,1.62*r)],(x,.00002,z),9,(1.,.68))
        attach(b.done(mat,True,'木上碎珠')).visible_shadow=False
        # A few free threads fall off the projecting lip. Their centres
        # accelerate under gravity and separate before reaching the sill.
        self.outlets=np.array([-.237,-.191,-.155,-.129,-.061,.029,.097,.151])[:,None]
        self.phase=rng.uniform(0,6.28,self.outlets.shape)
        self.age=np.linspace(0,.33,100)[None,:]
        b=Bag()
        for _ in self.outlets:b.grid(np.zeros((self.a.shape[1],self.age.size,3)),True)
        self.drips=attach(b.done(mat,True,'瓦唇下 · 断续的水'))
        self.drips.visible_shadow=False

    def at(self,frame,show):
        for o in self.parts:
            if o.hide_render==show:o.hide_render=not show
        if not show:return
        t=(frame-95.5)/24.
        z,p,a=self.z,self.ph,self.a
        phase=z+self.speed*t
        r=self.width*(.58+.27*np.sin(83*phase+p)+.23*np.sin(169*phase-2*p)
                      +.89*np.maximum(0.,np.sin(54*phase+p))**9)
        r=np.maximum(.000035,r+.00015*np.cos(357*z+p))
        x=self.xx+.00042*np.sin(49*phase+2*p)
        def flow(obj,x,y,z,rx,ry):
            xx=x[:,None]+rx[:,None]*np.cos(a)
            yy=y[:,None]+ry[:,None]*np.sin(a)
            yu_coords(obj,np.stack([xx,yy,np.broadcast_to(z[:,None],xx.shape)],-1))
        flow(self.water,x,r*.055,z,r,.63*r)
        g=self.age
        ph=self.phase+58*(t-g)
        fall=.18*g+4.905*g*g
        x=self.outlets+.035*g*g+.0013*np.sin(ph)*g
        y=-.051-.045*g+.00097*np.cos(ph*.62)
        r=.0018*(.8+.21*np.sin(ph)+.22*np.sin(2.13*ph))*np.sqrt(.18/(.18+9.81*g))
        r*=.02+.98*ss(-.73,-.13,np.sin(ph*2.6)+.9-g*6)
        flow(self.drips,x,y,.103-fall,r,r)
