"""c33 · 118 frames at 24 fps, zero at 142.30 s.
blender -b -t 2 -P c33.py -- out33 480 8 0:118:6 CPU

A 3D plucked silk cord integrated over the open shutter, the carved fret,
the old lacquer and the moon. c34 builds the common night, camera and lake.
"""
import os
import tempfile

def build_instrument():
    os.makedirs(os.path.abspath(OUT),exist_ok=True)
    # Dimensions below are in mm.  A constant change of scale makes it possible
    # to work at macro distances with the standard clip planes in lib.camera.
    mm = .004
    angle = .307
    ca, sa = math.cos(angle), math.sin(angle)
    eye = np.array([0., -ca, sa])


    shutter = .44
    key_pos = np.array([6., 38., 36.])
    key_col = (.647, .806, 1.)
    key = light('AREA', mm*key_pos, (0., 0., -.012), .87, key_col,
                25.*mm, '月 · 一扇高窗')
    key.data.shape = 'RECTANGLE'
    key.data.size_y = 14.*mm
    world((.046, .071, .091), (.062, .093, .118), .76)




    def tube_grid(p, material, name):
        # p[azimuth,longitudinal station,xyz], outward wound. Avoid Python loops
        # over the many faces of the fine cabled silk.
        a,b = p.shape[:2]
        me = bpy.data.meshes.new(name)
        me.vertices.add(a*b)
        me.vertices.foreach_set('co', np.ascontiguousarray(mm*p, 'f').ravel())
        i = np.arange(a*b,dtype='i').reshape(a,b)[:,:-1].ravel()
        j = (i+b)%(a*b)
        face = np.stack([i,j,j+1,i+1],-1)
        me.loops.add(face.size)
        me.loops.foreach_set('vertex_index',face.ravel())
        me.polygons.add(len(i))
        me.polygons.foreach_set('loop_start', np.arange(0,face.size,4,dtype='i'))
        me.polygons.foreach_set('use_smooth', np.ones(len(i),bool))
        me.materials.append(material)
        me.update()
        return link(bpy.data.objects.new(name,me))


    # --------------------- The actual, unexposed thread -----------------------
    def silk(name, shade):
        m = M(name)
        mottling = m.noise(730, (.13,1,1), 4, dist=.28)
        fil = m.noise(6500,(.16,1,1),3,dist=.14)
        c = m.ramp(m.add(m.mul(mottling,.57),m.mul(fil,.43)),
                   (.21,(.42,.356,.269)),(.47,(.77,.694,.574)),(.73,(.98,.92,.81)))
        normal = m.bump(fil,.31,.000021)
        lobe = m.bsdf(c,.34,normal,.46,**{'Sheen Weight':.24,'Sheen Roughness':.42})
        trans = m.n('BsdfTranslucent',{'Color':c,'Normal':normal}).outputs[0]
        return m.out(m.mixsh(shade,lobe,trans))


    def make_silk():
        # Four compacted plies laid together. The lay varies a little under
        # tension. Very fine filaments wind the opposite way inside each ply.
        mats = [silk('熟丝 · %s'%i,k) for i,k in enumerate((.43,.53,.47,.56))]
        fluff = silk('丝衣',.62)
        rng = np.random.default_rng(339)
        xs = np.linspace(-43,43,2561)
        phase = math.tau*xs/5.07 + .48*fb(xs*.155,26,4) + .071*fb(xs*.82,25,3)
        out = []
        fuzz = Bag()
        for i in range(4):
            a = phase+i*math.pi*.5+.034*fb(xs*.63,100+i,4)
            radial = .145 + .006*fb(xs*.51,11+i,4)
            yy,zz = radial*np.cos(a),radial*np.sin(a)
            r = .167 + .008*fb(xs*.26,185+i,4)
            b = np.linspace(0,math.tau,40,endpoint=False)[:,None] + a
            ribs = 10*(b+.57*xs)+.48*fb(xs*.85,56+i,3)
            rr = r*(1+.018*np.cos(ribs)+.009*np.sin(ribs*2))
            p = np.stack([np.broadcast_to(xs,b.shape),yy+rr*np.cos(b),zz+rr*np.sin(b)],-1)
            out.append(tube_grid(p,mats[i],'绞股 %s'%(i+1)))
            # Catch lights on uneven runs of filaments, with occasional lifted
            # ends. Cross sections taper to well under one pixel.
            for j in range(75):
                x0 = rng.uniform(-40,39)
                x = np.linspace(x0,x0+rng.uniform(.63,5.4),33)
                theta = np.interp(x,xs,a) + rng.uniform(-1.36,1.36) - (x-x0)*rng.uniform(.1,.74)
                w = np.sin(np.linspace(0,math.pi,len(x)))**1.2
                fray = rng.random()<.18
                lift = rng.uniform(.049,.177) if fray else rng.uniform(.006,.026)
                h = np.interp(x,xs,r)-.009 + lift*w
                q = np.stack([x,np.interp(x,xs,yy)+h*np.cos(theta),
                                np.interp(x,xs,zz)+h*np.sin(theta)],1)
                fuzz.tube(q*mm,(.001+.011*w)*mm,5)
        out.append(fuzz.done(fluff,True,'单丝与毛羽'))
        for obj in out:
            # A filament transmits the incident beam through adjacent filaments.
            obj.visible_shadow = False
        return out


    # A narrow, linear Cycles light-field sample of the four plies. Both its RGB
    # and its coverage must be convolved: blurring unassociated colour makes a
    # dark halo. The temporary EXR is deleted immediately after reading.
    NX = 2048 if W<=960 else 3072
    span = 84.
    dx = span/NX
    rows = 36 if NX==2048 else 54
    NZ = 288 if NX==2048 else 432


    def photograph():
        yarn = make_silk()
        camera_data = bpy.data.cameras.new('丝 · 线性光采样')
        camera_data.type = 'ORTHO'
        camera_data.ortho_scale = span*mm
        ob = link(bpy.data.objects.new('丝 · 正交',camera_data))
        ob.location = tuple(eye*.48)
        ob.rotation_euler = Vector(-eye).to_track_quat('-Z','Y').to_euler()
        S.camera = ob
        Q = S.render
        Q.engine = 'CYCLES'
        Q.resolution_percentage = 100
        Q.resolution_x, Q.resolution_y = NX,rows
        Q.film_transparent = True
        Q.image_settings.file_format = 'OPEN_EXR'
        Q.image_settings.color_mode = 'RGBA'
        Q.image_settings.color_depth = '32'
        S.cycles.samples = min(12,SPP) if CPU else 16
        S.cycles.use_adaptive_sampling = False
        S.cycles.use_denoising = False
        S.cycles.max_bounces = 2
        S.cycles.sample_clamp_indirect = 1.8
        S.cycles.seed = 233
        with tempfile.TemporaryDirectory(prefix='silk_',dir=os.path.abspath(OUT)) as tmp:
            Q.filepath = os.path.join(tmp,'silk.exr')
            bpy.ops.render.render(write_still=True)
            img = bpy.data.images.load(Q.filepath,check_existing=False)
            data = np.empty(NX*rows*4,'f')
            img.pixels.foreach_get(data)
            data = data.reshape(rows,NX,4)
            bpy.data.images.remove(img)
        for obj in yarn:
            obj.hide_render = True
        bpy.data.objects.remove(ob,do_unlink=True)
        Q.film_transparent = False
        Q.image_settings.file_format = 'PNG'
        Q.image_settings.color_depth = '8'
        Q.image_settings.color_mode = 'RGBA'
        # Camera response to the silk. Preserve narrow specular highlights,
        # without carrying individual path noise into the vibration integral.
        y = data[...,0]*.27+data[...,1]*.62+data[...,2]*.11
        y = .54*y + .115*(np.roll(y,1,1)+np.roll(y,-1,1)+np.roll(y,1,0)+np.roll(y,-1,0))
        y = np.clip(y/(np.median(y[data[...,3]>.95])+1.e-6),0,5)
        print('SILK', int(sum(len(o.data.vertices) for o in yarn)), 'vertices,',
              np.round(np.quantile(y[data[...,3]>.95],[.1,.5,.9,.99]),2), flush=True)
        # Pack radiance and coverage together for a single complex convolution.
        # A raised, glancing filament scatters more strongly than the grey core.
        alpha = data[...,3]
        lightness = .050*alpha+1.19*y**2.24
        return (np.minimum(lightness,6.5*alpha)+1j*alpha).T.astype('complex64')


    profile = photograph()


    # ------------------------- A released string ------------------------------
    # Local span between two nodes of the photographed lobe. Time is absolute
    # from release; no dependence on frame order, and no sub-frame keyframes
    # at the alias frequency. Each term solves q''+2g q'+(w^2+g^2)q=0.
    NM = 12
    harm = np.arange(1,NM+1,dtype='d')
    pluck = .397
    amplitude = 4.18
    an = 2*amplitude*np.sin(math.pi*harm*pluck)/(math.pi**2*harm**2*pluck*(1-pluck))
    an *= np.array([1.,1.19,1.67,1.53,1.,1.52,1.31,1.30,1.,1.,1.,1.])
    gamma = 1.33+.112*(harm-1)+.027*(harm-1)**2
    omega = math.tau*120.56*harm*np.sqrt(1+.00089*(harm**2-1))
    attack = -.102*harm**1.16
    lo,hi = -30.8,32.45
    sx = (np.arange(NX)+.5-NX*.5)*dx
    knots = np.linspace(-span*.5,span*.5,329)
    mode = np.sin(math.pi*harm[:,None]*(knots-lo)/(hi-lo))
    stepx = (sx/span+.5)*(len(knots)-1)
    left = stepx.astype('i')
    frac = (stepx-left).astype('f')[:,None]
    nt = 816 if W<=640 else 1728
    times = (np.arange(nt)+.5)*(shutter/FPS/nt)
    bins = (np.arange(len(knots),dtype='i')*NZ)[:,None]
    plate = np.zeros((NX,NZ),'complex64')
    plate[:,:rows//2] = profile[:,rows//2:]
    plate[:,-rows//2:] = profile[:,:rows//2]
    FT = np.fft.fft(plate,axis=1)
    del plate
    # The silky highlights roll around the cord as it twists in release. Average
    # their axial power over the lay for broad sweeps. Retain the entire measured
    # cross-section (including the gaps and hair) as the motion approaches zero.
    power = profile.real.sum(axis=1)
    win = np.exp(-.5*(np.arange(-112,113)*dx/1.24)**2)
    local = np.convolve(np.pad(power,112,mode='edge'),win/win.sum(),mode='valid')
    balance = local/(power+.0001)


    def displacement(t):
        t = np.asarray(t)[None,:]
        osc = an[:,None]*np.exp(-gamma[:,None]*t)*np.cos(omega[:,None]*t+attack[:,None])
        # Small fixed modal basis; avoid spawning a BLAS pool per frame.
        return np.einsum('nk,nt->kt',mode,osc,optimize=False)


    def expose(frame):
        # Open shutter, midpoint quadrature over ~2.4 complete periods of the
        # fundamental. Splat each displacement between neighbouring bins. This
        # retains the bright turning points AND the moving caustics of the partials.
        d = displacement(frame/FPS+times)
        u = (d/dx+NZ//2).astype('f')
        iz = u.astype('i')
        fz = u-iz
        address = iz+bins
        h = np.bincount(address.ravel(),(1.-fz).ravel(),minlength=NZ*len(knots))
        h += np.bincount(address.ravel()+1,fz.ravel(),minlength=NZ*len(knots))
        h = (h.reshape(len(knots),NZ)/nt).astype('f')
        dens = h[left]*(1.-frac)+h[left+1]*frac
        flux = np.fft.ifft(FT*np.fft.fft(dens,axis=1),axis=1)
        return flux.real.T, np.clip(flux.imag.T,0.,1.),np.max(np.abs(d),axis=1)


    # Swept cross-sections in 3D. A ray crossing the near wall sees the time-
    # integrated flux plus the background times the uncovered shutter fraction.
    # There is no stack of ghost strings and no screen-space Gaussian blur.
    lut = bpy.data.images.new('丝 · 快门积分',width=NX,height=NZ,alpha=True,
                              float_buffer=True,is_data=True)
    lut.alpha_mode = 'CHANNEL_PACKED'
    rgba = np.zeros((NZ,NX,4),'f')
    mat = M('丝 · 曝光')
    x_,y_,z_ = mat.xyz()
    uc = mat.add(.5,mat.mul(x_,1./(span*mm)))
    vc = mat.add(.5,mat.mul(z_,1./(NZ*dx*mm)))
    coord = mat.n('CombineXYZ',{0:uc,1:vc}).outputs[0]
    im = mat.n('TexImage',{'Vector':coord},interpolation='Linear',extension='CLIP')
    im.image = lut
    lost = mat.sub(1.,im.outputs['Alpha'])
    beam = mat.n('Emission',{0:im.outputs['Color'],1:1.}).outputs[0]
    clear = mat.n('BsdfTransparent',{0:lost}).outputs[0]
    both = mat.n('AddShader',{0:clear,1:beam}).outputs[0]
    back = mat.n('NewGeometry').outputs['Backfacing']
    silk_mat = mat.out(mat.mixsh(back,both,mat.n('BsdfTransparent').outputs[0]))
    silk_mat.cycles.emission_sampling = 'NONE'
    ph = np.linspace(0,math.tau,24,endpoint=False)[:,None]


    def section(env):
        p = np.empty((len(ph),len(knots),3))
        p[...,0] = knots
        p[...,1] = .27*np.cos(ph)
        p[...,2] = (.62+env)*np.sin(ph)
        return p


    hero = tube_grid(section(0.),silk_mat,'第一弦 · 光的包络')
    hero.rotation_euler.x = -angle
    hero.visible_diffuse = hero.visible_glossy = hero.visible_shadow = False
    hero.visible_transmission = False


    def silk_at(frame):
        lightness,coverage,env = expose(frame)
        sweep = ss(.08,.6,np.interp(sx,knots,env))
        level = (1.+(balance-1.)*sweep)*(.93+.29*math.exp(-frame*.085))
        level *= 1.-.24*sweep
        # Slight compensation at the far end of the lamp's penumbra. Keep
        # detail at the centre when the exposure collapses onto one cord.
        level *= 1.-.16*np.exp(-((sx-6.)/14.)**2)+.28*ss(20.,36.,sx)

        level *= .53-.221*e(45.,87.,frame)
        rgba[...,0] = lightness*(.814*level)
        rgba[...,1] = lightness*(.908*level)
        rgba[...,2] = lightness*level
        rgba[...,3] = coverage
        lut.pixels.foreach_set(rgba.ravel())
        lut.update()
        setco(hero,section(env)*mm)



    def bamboo():
        # A radial split of seasoned bamboo. The denser enamel at the narrow
        # crown is burnished by silk. Split fibres continue into the foot.
        m = M('旧竹品 · 磨口和竹肌')
        x,y,z = m.xyz()
        fine = m.noise(1620.,(1.,.056,.88),3,dist=.32)
        ray = m.noise(408.,(1.,.079,.92),4,dist=.21)
        fleck = m.noise(108.,(.86,.34,1.12),4,dist=.23)
        stain = m.add(m.mul(.50,fleck),m.add(m.mul(.27,ray),m.mul(.23,fine)))
        tan = m.ramp(stain,(.245,(.112,.051,.021)),(.455,(.362,.246,.130)),
                     (.59,(.577,.453,.283)),(.73,(.71,.606,.40)))
        end = m.step(y,-6.68*mm,-6.15*mm,1.,0.)
        pore = m.step(fine,.593,.697)
        top = m.step(z,-4.0*mm,-3.15*mm)
        root = m.step(z,-8.6*mm,-7.12*mm,1.,0.)
        c = m.mix(m.mul(pore,m.add(.28,m.mul(.38,end))),tan,(.061,.041,.021))
        c = m.mix(m.mul(root,.71),c,(.087,.031,.013))
        c = m.mix(m.mul(top,.55),c,(.72,.604,.402))
        # The cut end shows the denser outer wall just below the string seat.
        band = m.step(z,-4.39*mm,-4.31*mm)
        band = m.mul(band,m.step(z,-4.18*mm,-4.08*mm,1.,0.))
        c = m.mix(m.mul(.41,band),c,(.158,.080,.036))
        rim = m.step(z,-7.02*mm,-5.18*mm)
        c = m.mix(m.mul(m.mul(end,rim),.176),c,(.71,.52,.315))
        h = m.add(m.mul(fine,.72),m.mul(ray,.53))
        nor = m.bump(h,.34,.000057)
        sh = m.bsdf(c,m.sub(.49,m.mul(top,.19)),nor,.22,
                     **{'Coat Weight':.11,'Coat Roughness':.24})
        wax = m.n('BsdfTranslucent',{'Color':c,'Normal':nor}).outputs[0]
        return m.out(m.mixsh(.155,sh,wax))


    def fret(cx):
        # The top and sole are parallel, the long flanks are pared flat. All
        # sections end inside the joint. The little front bevel is cut across
        # the fibres, including the sloping shoulder at either end of the fret.
        stock = bamboo()
        dark = wood('乌木 · 压脚',(.012,.005,.002),(.067,.028,.008),1,425.,.38,.12)
        glue = plain('鱼胶 · 琴面上的细线',(.006,.004,.002),(.048,.025,.011),270.,.37,.08,.00009)
        def sweep(outline,mat,name,radius,low=-6.60,high=36.10,shave=True):
            V,F = [],[]
            y = np.r_[low,low+.09,low+.20,np.linspace(low+.56,high-.56,198),high-.2,high-.09,high]
            n = len(outline)
            for i,d in enumerate(y):
                end = max(0.,1.-min(d-low,high-d)/.57)
                for j,(x,z) in enumerate(outline):
                    x *= 1.-.060*end**3
                    if shave:
                        s = max(0.,(z+8.48)/5.36)
                        z += .021*math.sin(d*1.64)*s
                        z -= (.30*end+.26*end**3)*s
                        # Worn seats under the four vibrating strings.
                        z -= .084*sum(math.exp(-((d-v)/.46)**2) for v in (0.,10.45,21.16,31.94))*s**7
                        x += .018*math.sin(d*.53)*s
                    V.append((x+cx-.021*d,d,z))
                    a=i*n+j
                    b=i*n+(j+1)%n
                    if i>0: F.append((a-n,b-n,b,a))
            F.extend([tuple(range(n))[::-1],tuple(range(len(V)-n,len(V)))])
            ob = mesh(np.array(V)*mm,F,mat,False,name=name)
            bevel(ob,radius*mm,4)
            ob.modifiers.new('切面与倒角','WEIGHTED_NORMAL').keep_sharp=True
            return ob
        sweep([(-2.82,-8.61),(-2.82,-8.46),(-2.68,-8.37),(2.68,-8.37),(2.82,-8.46),(2.82,-8.61)],
              glue,'品脚 · 胶缝',.041,-6.97,36.43,False)
        sweep([(-2.69,-8.45),(-2.69,-8.27),(-2.42,-8.08),(2.42,-8.08),(2.69,-8.27),(2.69,-8.45)],
              dark,'品脚 · 薄底',.059,-6.89,36.37,False)
        sweep([(-2.38,-8.17),(-2.38,-7.84),(-2.07,-7.70),(-1.84,-7.49),(-1.72,-7.16),(-.86,-3.92),
               (-.48,-3.38),(-.22,-3.18),(.188,-3.18),(.60,-3.60),(1.66,-7.40),
               (1.92,-7.67),(2.28,-7.82),(2.28,-8.17)], stock,'竹品 · 斜削两肩',.086)
        # One dark rubbed line follows the chamfer around the foot.
        sweep([(-2.34,-7.84),(-2.31,-7.77),(2.22,-7.77),(2.26,-7.84)],dark,
              '底脚旧色',.012,-6.608,36.107,False)

    fret(18.5)
    def receding_silk():
        # Three independent strings with progressively lighter gauges. Their
        # softness is the actual aperture, including its variation with depth.
        mat = M('二三四弦 · 旧丝')
        mottled = mat.noise(111,(.27,1,1),4)
        c = mat.ramp(mottled,(.22,(.206,.156,.104)),(.74,(.48,.406,.295)))
        sh = mat.mixsh(.24,mat.bsdf(c,.42,spec=.32,**{'Sheen Weight':.26}),
                       mat.n('BsdfTranslucent',{'Color':c}).outputs[0])
        m = mat.out(sh)
        x = np.linspace(-100,100,657)
        for i,(y,z,r) in enumerate(((10.45,.09,.266),(21.16,.0,.223),(31.94,-.21,.181))):
            a = np.linspace(0,math.tau,24,endpoint=False)[:,None]
            b = 4*(a-x*(1.26+.19*i))
            rr = r*(1+.059*np.cos(b)+.021*np.sin(b*2))
            p = np.stack([np.broadcast_to(x,b.shape),y+rr*np.cos(a),z+rr*np.sin(a)],-1)
            tube_grid(p,m,'余弦 %s'%(i+2)).visible_glossy = False


    receding_silk()


    # ---------------------- 松香 · a little puff of dust ---------------------
    def motes():
        rng = np.random.default_rng(33821)
        m = M('松香 · 散光')
        obinfo = m.n('ObjectInfo')
        ir = obinfo.outputs['Random']
        col = m.ramp(ir,(0,(.87,.644,.36)),(.37,(.93,.864,.705)),(1,(.72,.84,.92)))
        sparkle = m.n('LayerWeight',{0:.43}).outputs['Facing']
        scatter = m.add(.27,m.mul(.89,sparkle))
        value = m.mul(scatter,m.add(.50,m.mul(2.35,ir)))
        sh = m.n('Emission',{0:col,1:value}).outputs[0]
        sh = m.n('AddShader',{0:sh,1:m.bsdf(col,.32,spec=.36)}).outputs[0]
        resin = m.out(sh)
        resin.cycles.emission_sampling = "NONE"
        shapes = []
        for q in range(5):
            B = Bag()
            B.lathe([(0,-.82),(.76,-.45),(1.,.13),(.65,.58),(0,.92)],
                    (0,0,0),6,sq=(1.,rng.uniform(.58,.97)))
            B.V[0] *= rng.uniform(.78,1.21,B.V[0].shape)
            o = B.done(resin,False,name='松脂屑')
            o.hide_render = True
            shapes.append(o.data)

        count = 235
        site = lo+pluck*(hi-lo)
        # Several tiny clumps, fewer caught further from the plucking point.
        centers = rng.choice([site-2.4,site+.25,site+2.3,site+7.8,site-8.,13.8],
                             count,p=[.14,.37,.18,.105,.12,.085])
        x0 = centers+rng.normal(0,2.6,count)
        radius = np.clip(rng.lognormal(-3.27,.51,count),.017,.132)
        vx = rng.normal(9,47,count)
        vy = rng.normal(-4,61,count)
        vz = rng.normal(74,45,count)
        vz[rng.random(count)<.23] *= -.61
        drag = rng.uniform(.042,.147,count)
        terminal = rng.uniform(.75,3.7,count)+radius**2*520.
        clock = rng.uniform(-.004,.033,count)
        spin = rng.uniform(.5,2.6,count)
        phi = rng.uniform(0,math.tau,(3,count))
        # Each particle inherits the displacement of its own point of release.
        # A speck of resin can come free on either stroke of the first few cycles.
        modes_at_dust = np.sin(math.pi*harm[:,None]*(x0-lo)/(hi-lo))
        start = np.sum(an[:,None]*modes_at_dust*
                       np.cos(attack[:,None]-omega[:,None]*clock),axis=0)
        start += rng.uniform(-.24,.24,count)
        drift = rng.uniform(.6,1.5,count)
        objects = []
        for i in range(count):
            o = link(bpy.data.objects.new('尘',shapes[i%len(shapes)]))
            o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
            objects.append(o)
        # Exact solution for linear drag followed by a small curl in the air.
        # Keyframe the ballistic part closely enough for Cycles to integrate the
        # first few streaks across the same shutter as the moving lens.
        for frame in (-2,-1,0,1,2,3,4,5,6,8,11,15,20,26,33,41,49,58,67,77,87,94,101,108,116,122):
            t = np.maximum(0,(frame+shutter*.5)/FPS+clock)
            fly = drag*(1.-np.exp(-t/drag))
            air = t-fly
            x = x0+vx*fly+air*drift*2.29+1.35*(np.sin(air*1.43+phi[0])-np.sin(phi[0]))
            y = vy*fly+air*drift*.47+1.6*(np.sin(air*1.24+phi[1])-np.sin(phi[1]))
            z = start+vz*fly-terminal*air+1.03*(np.sin(air*1.65+phi[2])-np.sin(phi[2]))
            k = radius*mm*ss(0,.016,t)*ss(-8.5,-8.1,z)*ss(27.,12.,np.abs(y))
            for i,o in enumerate(objects):
                o.location = (x[i]*mm,y[i]*mm,z[i]*mm)
                o.scale = (k[i],k[i],k[i])
                o.rotation_euler = tuple(phi[:,i]+spin[i]*t[i]*np.array([1.,.43,.79]))
                for prop in ('location','scale','rotation_euler'):
                    o.keyframe_insert(prop,frame=frame)



    motes()

    # The long polished face and the water share z=0. The camera rides along
    # the grain into a patch of burnished lacquer. The normal of the reflected
    # sky takes on longer, wind driven waves before the horizon can be seen.
    # Nothing projects onto the film plane. Every reflection uses the night sky.
    stand = link(bpy.data.objects.new('弦与琴面的共同尺度',None))
    stand.location = ORIGIN
    stand.scale = (UNIT/mm,)*3
    key.data.energy = .74*(UNIT/mm)**2
    key.visible_glossy = False
    bounce = light('AREA',ORIGIN+UNIT*np.array([6.,-24.,10.]),ORIGIN+UNIT*np.array([18.,1.,3.]),
                   .066*(UNIT/mm)**2,(1.,.755,.55),UNIT*19.,'竹品 · 临水的回光')
    bounce.visible_glossy = False
    bounce.visible_transmission = False
    for ob in list(S.objects):
        if ob not in (stand,bounce):
            ob.parent=stand
    group = set(S.objects)
    visible = [o for o in group if not o.hide_render]
    ctl = {}
    def lacquer(m,wx,wy):
        m.m.name = '玄漆 · 桐木丝理与水纹'
        # Work in millimetres here. The lake's slopes wx and wy are measured
        # in metres, in the very same space they occupy in the following shot.
        pos = m.n('VectorMath',{0:m.co('World'),1:tuple(ORIGIN)},operation='SUBTRACT').outputs[0]
        p = m.n('VectorMath',{0:pos,3:1/UNIT},operation='SCALE').outputs[0]
        x,y = m.n('SeparateXYZ',{0:p}).outputs[:2]
        def grain(scale,along,cross,octaves,dist=.0):
            v = m.n('VectorMath',{0:p,1:(along,cross,1.)},operation='MULTIPLY').outputs[0]
            return m.n('TexNoise',{'Vector':v,'Scale':scale,'Detail':octaves,'Roughness':.543,
                                   'Distortion':dist}).outputs[0]
        def lerp(k,a,b):
            return m.add(a,m.mul(k,m.sub(b,a)))
        def bell(a,r):
            b = m.mul(a,1/r)
            return m.mt('EXPONENT',m.mul(b,m.mul(-1.,b)))
        tide = ctl['tide'] = m.val('水纹',0.)
        sill = ctl['sill'] = m.val('窗下',0.)
        ray = grain(.26,.120,1.,4,.34)
        thread = grain(1.82,.063,1.,3,.24)
        pore = grain(6.74,.138,1.,2,.21)
        stain = grain(.065,.32,1.,4,.4)
        stain2 = grain(.13,.98,.75,4)
        split = m.step(pore,.563,.735)
        f = m.add(m.mul(.49,ray),m.add(m.mul(.36,thread),m.mul(.15,pore)))
        lacquer_col = m.ramp(f,(.241,(.004,.002,.001)),(.37,(.013,.004,.0025)),
                             (.504,(.035,.013,.006)),(.622,(.085,.030,.013)),(.770,(.20,.082,.038)))
        lacquer_col = m.mix(m.mul(split,.72),lacquer_col,(.006,.004,.002))
        lacquer_col = m.mix(m.step(stain,.31,.73,.17,.67),lacquer_col,(.003,.008,.011))
        # The thickness of the dark varnish changes with use. A dry rim and
        # a warm incised edging run out of sight when we move onto the belly.
        cheek = m.step(x,9.,39.)
        lip = m.add(y,m.add(15.6,m.mul(cheek,10.)))
        binding = m.step(lip,-1.0,.81,.15,1.)
        rim = m.mul(bell(m.sub(lip,.18),.25),m.step(ray,.26,.72))
        lacquer_col = m.mix(binding,(.003,.003,.004),lacquer_col)
        lacquer_col = m.mix(m.mul(rim,.78),lacquer_col,(.129,.057,.022))
        # More mirror on the smooth old lacquer, less across the dry shoulder.
        distance = m.sub(y,m.mul(cheek,21.))
        cool = m.step(distance,18.,46.)
        frosted = m.add(m.mul(ray,.66),m.mul(thread,.34))
        polished = m.add(m.mul(stain2,.29),m.mul(frosted,.71))
        gloss = m.mul(binding,m.step(polished,.192,.813,.31,.83))
        lightwell = m.mul( m.step(y,-14.,-2.), m.step(distance,17.,53.,1.,.105))
        varnish = m.mul(gloss,m.add(.08,m.mul(.92,lightwell)))
        glint = m.mul(varnish,lerp(sill,.105,.68))
        # Pores are progressively too fine to see. Only the long, very slight
        # shear of the glancing reflection survives as it passes into the lake.
        dx = m.mul(m.sub(stain2,.5),.010)
        dy = m.add(m.mul(m.sub(frosted,.50),.048),m.mul(m.sub(split,.39),.0043))
        dx = lerp(tide,dx,wx)
        dy = lerp(tide,dy,wy)
        nv = m.n('CombineXYZ',{0:dx,1:dy,2:1.}).outputs[0]
        n = m.n('VectorMath',{0:nv},operation='NORMALIZE').outputs[0]
        fr = m.n('Fresnel',{'IOR':1.333,'Normal':n}).outputs[0]
        dry = m.add(.143,m.mul(m.sub(1.,polished),.192))
        fine = m.add(.034,m.mul(split,.028))
        rough = lerp(tide,lerp(sill,dry,fine),.044)
        base_col = m.mix(tide,lacquer_col,(.012,.043,.072))
        diffuse = m.n('BsdfDiffuse',{'Color':base_col}).outputs[0]
        mirror = m.n('BsdfGlossy',{'Color':(.80,.90,.96),'Roughness':rough,'Normal':n}).outputs[0]
        coeff = m.mt('MINIMUM',1.,m.add(.071,m.mul(fr,1.04)))
        spec = lerp(tide,glint,coeff)
        sh = m.mixsh(spec,diffuse,mirror)
        # A soft off-axis reflection from the window at the far edge. It sits
        # in the same varnish and is occluded by the strings and their fret.
        glow = m.mul(m.sub(1.,tide),m.mul(cool,m.step(stain,.29,.68,.10,.44)))
        sh = m.n('AddShader',{0:sh,1:m.n('Emission',{0:(.054,.112,.144),1:glow}).outputs[0]}).outputs[0]
        mat = m.out(veil(m,sh,m.mul(tide,.81),True))
        mat.cycles.emission_sampling = 'NONE'
        return mat

    def play(f):
        S.render.use_persistent_data = f>=93
        key.data.energy = (.74-.41*e(63,92,f))*(UNIT/mm)**2*(1.-e(90,102,f))
        bounce.data.energy = .050*(UNIT/mm)**2*(1.-e(79,101,f))
        ctl['tide'].default_value = e5(89,108,f)
        ctl['sill'].default_value = e5(63,94,f)
        if f<93:
            silk_at(f)
        for ob in visible:
            if ob.hide_render != (f>=113):
                ob.hide_render = f>=113
        hero.hide_render = f>=93
        return
    return play,lacquer,group

# Enter the shared set with the instrument installed. In c34 itself only
# the unaltered winter landscape and the entrance rail are required.
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'c34.py'),
          encoding='utf-8') as source:
    exec(compile(source.read(),source.name,'exec'))
