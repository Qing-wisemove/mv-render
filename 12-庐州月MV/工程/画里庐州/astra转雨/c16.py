"""茶痕  |  100 exposures at 24 fps.  Blender 4.5 / 5, Cycles.

blender -b -t 3 -P c16.py -- OUTDIR 640 12 0:100:1 CPU
All water & paper calculations use millimetres.  The set and lens use metres.
"""
import os, time, math
import numpy as np

N = 100
DX = 1.30
gx = np.arange(-100,101,dtype='f')*DX
gy = np.arange(-80,81,dtype='f')*DX
X,Y = np.meshgrid(gx,gy)

def ease(a,b,v):
    t = np.clip((v-a)/(b-a),0.,1.)
    return t*t*(3.-2*t)

def field(x,y,sx,sy,seed):
    """C1 value noise attached to the fibres, common to model and render grids."""
    r = np.random.default_rng(seed)
    tab = r.standard_normal((128,128),dtype=np.float32)
    u,v = x/sx+53.33,y/sy+61.28
    i,j = np.floor(u).astype('i'),np.floor(v).astype('i')
    a,b = ease(0,1,u-i.astype('f')),ease(0,1,v-j.astype('f'))
    def k(s,t): return tab[(j+t)%128,(i+s)%128]
    return ((1-a)*k(0,0)+a*k(1,0))*(1-b)+((1-a)*k(0,1)+a*k(1,1))*b

def bed(x,y):
    # A depression along the sewn fold, with an uneven shoulder on each leaf.
    a = np.abs(x)
    return (.020*y+.006*x-1.23*np.exp(-a/7.2)-.34*np.exp(-a/1.7)
            +.0075*np.maximum(y-83,0)**2
            +.22*field(x,y,7,29,141)
            -.46*np.exp(-((x-32+.10*y)/4.1)**2-((y+15)/25)**2)
            +.51*np.exp(-((x-23+.23*y)/5.2)**2-((y+24)/20)**2)
            -.31*np.exp(-((x-56-.14*y)/6.2)**2-((y+13)/22)**2)+.10*field(x,y,4.1,11,142)
            -.00021*np.maximum(a-46,0)**2 + .13*field(x,y,24,36,81)
            +.055*field(x,y,9,15,100) +.024*field(x,y,3.8,8,101))

def blur(a,n=1):
    # Separable binomial filters with no wrap-around.
    for _ in range(n):
        p = a.copy()
        p[:,1:-1] = .25*(a[:,:-2]+a[:,2:])+.5*a[:,1:-1]
        a = p.copy()
        a[1:-1] = .25*(p[:-2]+p[2:])+.5*p[1:-1]
    return a

def solve(frames):
    """Damped shallow flow on a staggered grid. Save only requested exposures.
    h in mm water, w in mm absorbed water equivalent. u/v live on cell faces.
    The nonlinear wetting potential gives the front a finite contact angle.
    """
    begin = time.perf_counter()
    steps = 14
    dt = 1./(24*steps)
    gravity = 3530.
    B = bed(X,Y)
    grain = field(X,Y,6,10,21)
    felt = np.clip(.98+.18*grain+.18*field(X,Y,2,3,33),.40,1.6)
    pin = np.clip(.67+.17*grain+.16*field(X,Y,4,6,23)+.06*field(X,Y,1.5,3.4,22),.27,1.17)
    def drop(cx,cy,r,s,z,slant=0.):
        d = ((X-cx+slant*(Y-cy))/r)**2+((Y-cy)/s)**2
        return z*ease(1.05,.30,d)
    # The spill has just landed. Overlapping lobes and a few detached splashes.
    h = (drop(29,61,34,26,4.55,-.24)+drop(62,63,14.5,8.1,2.1,-.41)+drop(7,47,13,24,2.75,-.44)
         +drop(50,40,14,14,2.45)+drop(26,38,9,20,2.45,-.26)
         +drop(23,9,4.1,4.7,1.65)+drop(3,9,3.1,3.7,1.45)+drop(63,26,2.1,2.2,.98)
         +drop(14,-23,3.8,3.25,1.82)+drop(48,-16,3.1,3.6,1.74)
         +drop(54,-24,2.0,1.7,1.38)+drop(-21,-5,2.8,2.4,1.27))
    source = drop(42,65,22,17,1.,-.23)
    source *= 9400./(source.sum()*DX**2)
    w = np.zeros_like(h)
    age = np.zeros_like(h)
    peak = h.copy()
    u = -57*ease(.2,2.,h[:,:-1])
    v = -76*ease(.2,2.,h[:-1])
    saved = {}
    # Finite-volume fluxes. Limit the total outflow to the donor's inventory.
    def face(q,ha,hb,pa,pb):
        d = .5*(ha+hb)
        grad = pa-pb
        q += (dt*gravity/DX)*np.sign(grad)*np.maximum(np.abs(grad)-yield_stress,0.)
        q /= 1.+dt*(4.1+10./(.36+d*d)+.034*np.abs(q))
        np.clip(q,-130,130,out=q)
        return (dt/DX)*q*np.where(q>0,ha,hb)
    for f in range(max(frames)+1):
        if f in frames:
            saved[f] = (h.copy(),w.copy(),age.copy(),peak.copy())
        if f == max(frames): break
        soaked = float(w.sum())*DX**2*.001
        # Connected wet fibres pin the receding perimeter. Critical saturation
        # is expressed as retained water, independent of shot timing.
        mobility = float(ease(6.05,5.44,soaked))
        for sub in range(steps):
            t = (f+sub/steps)/24.
            if t<1.10:
                h += source*(dt/1.10)*(1.+math.cos(math.pi*t/1.10))
            # Hydraulic head and Young-Laplace pressure on the free surface.
            yield_stress = .009+.145*max(0.,min(1.,(soaked-4.26)/2.07))**3
            z = B+h
            p = z+.64*(z-blur(z))+pin*np.maximum(1.-h/.62,0.)**2
            fx = mobility*face(u,h[:,:-1],h[:,1:],p[:,:-1],p[:,1:])
            fy = mobility*face(v,h[:-1],h[1:],p[:-1],p[1:])
            out = np.zeros_like(h)
            out[:,:-1] += np.maximum(fx,0.)
            out[:,1:] -= np.minimum(fx,0.)
            out[:-1] += np.maximum(fy,0.)
            out[1:] -= np.minimum(fy,0.)
            k = np.minimum(1.,.97*h/(out+1.e-7))
            fx *= np.where(fx>0,k[:,:-1],k[:,1:])
            fy *= np.where(fy>0,k[:-1],k[1:])
            h[:,:-1] -= fx
            h[:,1:] += fx
            h[:-1] -= fy
            h[1:] += fy
            # Finite pore volume, uptake slows as the mulberry paper wets.
            take = np.minimum(h,dt*.46*(.03+.97*mobility)*felt*np.maximum(.0,1.-w/.43)*np.minimum(h*24.,1.))
            h -= take
            w += take
            age += dt*np.minimum(h*6.,1.)
            np.maximum(peak,h,out=peak)
        w += (.025+.043*mobility)*(blur(w)-w)
    print('SOLVE %.2fs'%(time.perf_counter()-begin),flush=True)
    return saved

# ------------------------------------------------------------------ Blender
if __name__ == '__main__':
    exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'lib.py'),encoding='utf-8').read())
    exec(open(os.path.join(here,'yu.py'),encoding='utf-8').read())

def vector(m,*xyz):
    return m.n('CombineXYZ',dict(enumerate(xyz))).outputs[0]

def mulcol(m,c,k):
    return m.n('VectorMath',{0:c,'Scale':k},operation='SCALE').outputs[0]

def attribute(m,name):
    return m.n('Attribute',attribute_name=name).outputs['Fac']

def expfall(m,x,k):
    return m.mt('EXPONENT',m.mul(-k,x))

def page_material():
    m = M('棉连纸 · 月出 / 关雎')
    x,y,z = m.xyz()
    u,v,_ = m.xyz('UV')
    q = vector(m,m.mt('FRACT',u),v,0.)
    a = m.img('ye0.png',q,'Non-Color').outputs[0]
    b = m.img('ye2.png',q,'Non-Color').outputs[0]
    ink = m.mix(m.mt('GREATER_THAN',u,1.),a,b)
    # Long bast fibres, laid lines, shives and a little foxing.
    broad = m.noise(39,d=5,dist=.3)
    fibre = m.noise(680,(1,.29,.6),4,dist=.32)
    cross = m.noise(1450,(.42,1,1),3,loc=(0,4,0))
    ground = m.add(m.mul(broad,.54),m.mul(fibre,.46))
    col = m.ramp(ground,(.32,(.425,.337,.201)),(.49,(.58,.47,.292)),(.69,(.713,.646,.50)))
    fleck = m.step(m.add(m.mul(m.noise(160,d=5,dist=1.1),.70),m.mul(cross,.3)),.607,.75)
    col = m.mix(m.mul(.52,fleck),col,(.22,.101,.032))
    water = attribute(m,'sizing')
    tideline = attribute(m,'leaves')
    # Tannin collects preferentially at the pinned, evaporating contact line.
    dry = m.step(m.add(tideline,m.mul(m.sub(cross,.50),.36)),.01,.77)
    col = m.mix(water,col,m.mix(.76,col,(.31,.205,.093)))
    col = m.mix(dry,col,(.159,.062,.015))
    # A narrow brown shadow where the two gatherings fold under the stitches.
    crease = m.step(m.mt('ABSOLUTE',x),.00010,.00165,.63,0.)
    col = m.mix(crease,col,(.079,.047,.025))
    inkc = m.ramp(cross,(.30,(.010,.009,.008)),(.69,(.049,.041,.029)))
    col = m.mix(m.mul(ink,.963),col,inkc)
    grain = m.add(m.add(fibre,m.mul(cross,.6)),m.mul(broad,1.8))
    n = m.bump(m.sub(grain,m.mul(.42,ink)),.29,.00015)
    return m.out(m.bsdf(col,m.sub(.87,m.mul(water,.38)),n,.19))

def tea_material():
    """Single air/tea interface over the actual (opaque) undulating paper.
    Beer attenuation is per traversed thickness, with clear shadow rays.
    """
    m = M('隔水看字 · 红茶')
    h = attribute(m,'depth_mm')
    geo = m.n('NewGeometry').outputs
    normal = geo['Normal']
    inc = geo['Incoming']
    cosine = m.n('VectorMath',{0:inc,1:normal},operation='DOT_PRODUCT').outputs['Value']
    path = m.mt('DIVIDE',h,m.mt('SQRT',m.add(.442,m.mul(.558,m.mul(cosine,cosine)))))
    tint = vector(m,expfall(m,path,.075),expfall(m,path,.357),expfall(m,path,.98))
    through = m.n('BsdfRefraction',{'Color':tint,'Roughness':0.,'IOR':1.335,'Normal':normal}).outputs[0]
    F = m.n('Fresnel',{'IOR':1.335,'Normal':normal}).outputs[0]
    mirror = m.n('BsdfAnisotropic',{'Color':(.99,.995,1.),'Roughness':.047,'Normal':normal}).outputs[0]
    sh = m.mixsh(F,through,mirror)
    # Angular radiance of the high transom and the silk on the opposite side.
    # Integrate their soft edges directly in the specular direction, so a thin
    # glancing highlight doesn't flicker at 12 spp. The moon, cup and lamp are
    # still ray-traced geometry, including self-occlusion and depth of field.
    reflected = m.n('VectorMath',{0:mulcol(m,inc,-1.),1:normal},operation='REFLECT').outputs[0]
    rx,ry,rz = m.n('SeparateXYZ',{0:reflected}).outputs
    def lobe(x,mu,w):
        d = m.mul(m.sub(x,mu),1./w)
        return expfall(m,m.mul(d,d),1.)
    left = m.step(rx,-.42,.17,1.,0.)
    right = m.step(rx,-.16,.5)
    high = m.step(rz,.36,.71)
    v = m.add(ry,m.mul(.22,rx))
    blue = m.mul(m.add(.27,m.mul(1.3,right)),m.add(m.mul(22.,lobe(v,.22,.12)),
                     m.add(m.mul(9.,lobe(v,.52,.052)),m.mul(3.,lobe(v,.30,.46)))))
    yellow = m.mul(left,m.add(m.mul(24.,lobe(m.sub(ry,m.mul(.37,rx)),.08,.14)),
                              m.mul(13.,lobe(rx,-.68,.093))))
    color = m.n('VectorMath',{0:mulcol(m,(.51,.78,1.),blue),
                              1:mulcol(m,(1.,.607,.26),yellow)},operation='ADD').outputs[0]
    reflected_silk = m.n('Emission',{0:color,1:m.mul(.59,m.mul(F,high))}).outputs[0]
    sh = m.n('AddShader',{0:sh,1:reflected_silk}).outputs[0]
    m.m.cycles.emission_sampling = 'NONE'
    invisible = m.n('BsdfTransparent',{'Color':(1.,1.,1.)}).outputs[0]
    ray = m.n('LightPath').outputs
    return m.out(m.mixsh(m.mt('MAXIMUM',ray['Is Shadow Ray'],ray['Is Diffuse Ray']),sh,invisible))

def dynamic_grid(name,x,y,material,names,page=False):
    """Shared vertices (no split seams inside the refractive surface)."""
    xx,yy = np.meshgrid(x,y)
    ny,nx = xx.shape
    n = nx*ny
    xyz = np.stack((xx*.001,yy*.001,np.zeros_like(xx)),axis=-1)
    a = np.arange(n,dtype='i').reshape(ny,nx)[:-1,:-1].ravel()
    idx = np.stack([a,a+1,a+nx+1,a+nx],-1).ravel()
    me = bpy.data.meshes.new(name)
    me.vertices.add(n)
    me.vertices.foreach_set('co',xyz.ravel())
    me.loops.add(idx.size)
    me.loops.foreach_set('vertex_index',idx)
    me.polygons.add(a.size)
    me.polygons.foreach_set('loop_start',np.arange(0,len(idx),4,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(a.size,bool))
    me.materials.append(material)
    me.update(calc_edges=True)
    if page:
        uv = np.stack((1.+xx/142.,.5+yy/208.),axis=-1)
        me.uv_layers.new().data.foreach_set('uv',uv.reshape(-1,2)[idx].ravel())
    for nm in names: me.attributes.new(nm,'FLOAT','POINT')
    obj = link(bpy.data.objects.new(name,me))
    # Indices for separable interpolation in the staggered solver's cell centres.
    def weights(v,grid):
        u = np.clip((v-grid[0])/DX,0.,len(grid)-1.0001)
        i = u.astype('i')
        return i,u-i.astype('f')
    i,u = weights(x,gx)
    j,v = weights(y[:,None],gy)
    j = j[:,0]
    def lift(q):
        z = q[:,i]*(1-u)+q[:,i+1]*u
        return z[j,:]*(1-v)+z[j+1,:]*v
    def update(z,*attrs):
        xyz[...,2] = z*.001
        me.attributes['position'].data.foreach_set('vector',xyz.ravel())
        for nm,q in zip(names,attrs):
            me.attributes[nm].data.foreach_set('value',np.asarray(q,'f').ravel())
        # Fixed tessellation. Only positions and point attributes changed.
        me.update()
    return obj,xx,yy,lift,update

def open_book():
    B = Bag()
    B.box((0,0,-.0156),(.292,.214,.0018))
    cover = plain('旧蓝布',(.011,.026,.039),(.061,.086,.096),130,.8,.25,.0003)
    bevel(B.done(cover,name='书衣'),.00072,3)
    # Sewn stacks. The trimmed edges differ by a fraction of a millimetre.
    A = Bag()
    for i in range(20):
        for sign in (-1,1):
            x = np.linspace(0,sign*(142+R.uniform(-.4,.4)),24,dtype='f')
            y = np.linspace(-104-R.uniform(-.42,.19),104+R.uniform(-.25,.3),24,dtype='f')
            xx,yy = np.meshgrid(x,y,indexing='ij')
            amp = (i+1)/20.
            zz = -14.7+amp*(14.27+bed(xx,yy))+.043*np.sin(xx*.17+yy*.14+i)
            A.grid(np.stack((xx,yy,zz),axis=-1)*.001)
    A.done(plain('书口',(.25,.16,.08),(.59,.49,.33),120,.78,.2,.0004),True,'叠页')
    B = Bag()
    for v in ():                                                # a butterfly-bound Song book is pasted, no stitch crosses the fold
        for off in (-.17,.17):
            s = np.linspace(-1,1,31,dtype='f')
            x = 2.05*s
            y = v+.16*s+.15*np.sin(3*s)+off
            z = bed(x,y)+.17+.21*(1-s*s)-1.7*s**18
            B.tube(np.stack([x,y,z],-1)*.001,.000186,9)
    if B.n: B.done(plain('麻丝',(.215,.147,.085),(.44,.31,.17),780,.81,.3,.0002),True,'缝线')
    page = dynamic_grid('摊开的诗经',np.linspace(-142,142,441,dtype='f'),
                         np.linspace(-104,104,321,dtype='f'),page_material(),('sizing','leaves'),True)
    tea = dynamic_grid('茶汤',np.arange(-184,369,dtype='f')*(DX/4),
                         np.arange(-244,313,dtype='f')*(DX/4),tea_material(),('depth_mm',))
    tea[0].visible_shadow = False
    return page,tea

def spatter(material):
    # Sub-grid satellite drops: pinned spherical caps. Meniscus height declines
    # as a small amount of tea enters the sizing. The main flood submerges them.
    drops = [(19.2,-32.8,1.38,1.09),(20.9,-35.8,.32,.27),(21.8,-36.1,.18,.16),
             (25.8,-24.4,.52,.39),(52.3,-31.4,.87,.69),(51.1,-31.1,.21,.19),
             (67.2,-18.3,.4,.31),(-15.4,-26.7,.69,.45),(-14.8,-28.1,.26,.2),
             (30.6,-1.1,.59,.5),(-16.6,18.2,.57,.43)]
    a,r = np.meshgrid(np.linspace(0,math.tau,28,endpoint=False,dtype='f'),
                      np.linspace(1.055,.001,13,dtype='f'),indexing='ij')
    b = Bag()
    H = []
    for x,y,rad,height in drops:
        xx = x+rad*r*np.cos(a)
        yy = y+rad*r*np.sin(a)*1.03
        R0 = .5*(rad*rad/height+height)
        dz = np.sqrt(np.maximum(R0*R0-(r*rad)**2,.0))-(R0-height)
        z = bed(xx,yy)-.025
        b.grid(.001*np.stack((xx,yy,z),axis=-1),True)
        H.append(dz.ravel())
    obj = b.done(material,True,'飞沫')
    obj.visible_shadow = False
    pos = np.concatenate(b.V).astype('f')
    dry = pos[:,2].copy()
    h = np.concatenate(H)
    data = obj.data.attributes.new('depth_mm','FLOAT','POINT')
    def at(t):
        q = h/(1.+.103*t)
        pos[:,2] = dry+.001*q
        data.data.foreach_set('value',np.maximum(q,0.))
        setco(obj,pos)
    return at

def animate(page,tea,data):
    _,px,py,P,update_page = page
    _,xx,yy,T,update_tea = tea
    beads = spatter(tea[0].data.materials[0])
    paper = bed(px,py)
    base = bed(X,Y)
    bump = (.085+.084*field(X,Y,5,11,12)+.073*field(X,Y,2.5,6,17)
                   +.17*field(X,Y,9,17,2))
    warp = .031*field(xx,yy,1.7,1.7,78)+.022*field(xx,yy,.79,1.1,41)
    tooth = .044*field(px,py,1.24,1.7,52)+.019*field(px,py,.57,.94,61)
    curl = np.hypot(X-21.,Y-35.)
    pond = np.hypot(X+4.,Y-6.)
    fine = bed(xx,yy)
    def fields(f):
        t = f/24
        h,w,age,peak = data[f]
        sat = blur(w)
        wet = ease(.002,.233,sat)
        # Delayed hygroscopic expansion. Dry neighbourhood restrains each buckle.
        swell = blur(wet*bump*ease(.01,1.18,age))
        mark = blur(ease(.03,.34,peak),1)
        edge = 4*mark*(1.-mark)*ease(.001,.14,sat)
        wick = blur(w,2)
        tide = np.exp(-((wick-.038)/.029)**2)*ease(.004,.022,wick)
        ridge = edge*(.20+.46*ease(.21,1.28,age))+.26*wet*ease(.31,.018,h)
        ridge += tide*(.16+.96*ease(.04,.34,blur(age,3)))
        # A narrow deposit on the outermost wetted fibres survives recession.
        # Its distance is measured from accumulated uptake, never a keyed shape.
        stained = P(blur(peak,2))
        fix = P(ease(.08,.72,blur(age,6)))
        rim = np.exp(-((stained+tooth-.155)/.108)**2)*ease(.005,.076,stained)
        sizing = P(wet)
        leaves = P(ridge)+.76*rim*fix
        if f>=61:
            # The cap is smaller than a solver cell when it first emerges.
            # Its contact patch wicks into the paper on the finer print grid.
            # Only the neighbourhood of the advancing tip needs resampling.
            patch = np.s_[49:86,207:233]
            (cx,cy,_),r = tea_tip(f)
            taper=1.+.23*(1-e(78.,91.,f))
            ax=(px[patch]-cx)/taper
            ay=py[patch]-cy
            rho=np.hypot(ax,ay*(1.-.32*ease(.0,1.9,ay)))+.86*tooth[patch]
            contact=ease(1.27*r+.34,.95*r,rho)*e(60.,71.,f)
            sizing[patch]=np.maximum(sizing[patch],contact)
            leaves[patch]+=.71*contact*ease(1.44*r,.93*r,rho)
        page_z = paper+P(swell)
        # Reconstruct a sub-cell circular meniscus at the mobile contact line.
        # Flat parts of the free surface remain level over the rising fibres.
        hh = .26*blur(h)+.74*blur(h,2)
        z = blur(base+h,5)
        signal = T(hh)+warp*.48
        # Lower contact angle as the rim drains into the sheet. A drier,
        # non-reflecting tannin line is revealed ahead of the resting meniscus.
        bound = T(ease(.11,.34,blur(w,4)))
        foot = ease(.148+.082*bound,.52+.178*bound,signal)
        crown = np.sqrt(np.maximum(0.,foot*(2.-foot)))
        # Dispersing capillary wave packets from the spill and first merger.
        wave = (.035*np.sin(curl*.45-18*t+.7)*np.exp(-((curl-24*t)/29)**2)
               +.027*np.sin(.68*pond-13*t)*np.exp(-((pond-17*t)/22)**2)
               +.012*np.sin(.26*X+.19*Y-8*t))*math.exp(-.74*t)
        liquid = T(z+wave)
        under = fine+T(swell)
        depth = liquid-under
        minimum = .79-.216*bound
        rise = depth-minimum
        d = -.19*(1.-crown)+crown*(minimum+.5*(rise+np.sqrt(rise*rise+.032))*foot)
        d += (.27*crown*(1.-foot)+.12*crown*(1.-ease(.38,.88,signal)))*(1.-.57*bound)
        return ((page_z,sizing,leaves),(under+d,np.maximum(d,0.)))

    # Finish the water solve before submitting frames to Cycles. Only keep
    # the affected rectangle of each float grid. The untouched area is the
    # same on every exposure, even for disordered frame requests.
    dry_page=(paper,np.zeros_like(paper),np.zeros_like(paper))
    dry_tea=(fine-.19,np.zeros_like(fine))
    def pack(values,dry):
        active=np.zeros_like(values[0],bool)
        for a,b in zip(values,dry):active|=a!=b
        i,=np.nonzero(active.any(axis=1))
        j,=np.nonzero(active.any(axis=0))
        sl=np.s_[i[0]:i[-1]+1,j[0]:j[-1]+1] if i.size else np.s_[:0,:0]
        return sl,tuple(np.array(q[sl],dtype='f',order='C',copy=True) for q in values)
    begin=time.perf_counter()
    for f in data:
        a,b=fields(f)
        data[f]=pack(a,dry_page),pack(b,dry_tea)
    print('BAKED paper/tea %.3fs for %d exposures'%
          (time.perf_counter()-begin,len(data)),flush=True)
    def expand(dry,crop):
        sl,values=crop
        out=[q.copy() for q in dry]
        for a,b in zip(out,values):a[sl]=b
        return out
    def setup(f):
        beads(f/FPS)
        page_crop,tea_crop=data[f]
        update_page(*expand(dry_page,page_crop))
        update_tea(*expand(dry_tea,tea_crop))
    return setup


def porcelain():
    m = M('青瓷 · 开片')
    n = m.noise(49,d=5)
    seed = m.noise(150,d=5,dist=.27)
    p = m.n('VectorMath',{0:m.co(),1:vector(m,m.mul(seed,.0016),m.mul(n,.0022),0.)},operation='ADD').outputs[0]
    cr = m.n('TexVoronoi',{'Vector':p,'Scale':155.},feature='DISTANCE_TO_EDGE').outputs[0]
    c = m.ramp(n,(.21,(.108,.248,.19)),(.71,(.293,.52,.442)))
    c = m.mix(m.step(cr,.001,.015,.25,0.),c,(.053,.080,.055))
    return m.out(m.bsdf(c,.21,m.bump(seed,.24,.00011),.46,
                  **{'Coat Weight':.45,'Coat Roughness':.105}))

def cup():
    # Local z runs from the foot to the lip. One unbroken inner and outer profile.
    cel = porcelain()
    shape = [(0,.003),(.013,.003),(.014,.0023),(.0147,.00025),(.0156,0),
             (.0166,.00055),(.0167,.0035),(.019,.0056),(.0235,.009),(.0268,.0134),
             (.0298,.0206),(.0319,.0305),(.0338,.0388),(.034,.0408),(.03335,.04135),
             (.03255,.0409),(.0319,.039),(.0296,.031),(.0274,.0218),(.0231,.0144),
             (.017,.0096),(.012,.008),(0,.0078)]
    b = Bag()
    b.lathe(prof(shape,6),(0,0,0),136)
    shell = b.done(cel,True,'倾杯')
    b = Bag()
    b.lathe([(.03396,.0404),(.0338,.041),(.03335,.04139),(.03294,.04131),(.03252,.04095)],(0,0,0),136)
    rim = b.done(plain('薄釉口沿',(.235,.148,.066),(.46,.39,.236),700,.22,.1,.00003),True)
    axis = Vector((-.84,-.53,.36)).normalized()
    origin = Vector((.080,.068,.0359))-axis*.041
    for ob in (shell,rim):
        ob.location = origin
        ob.rotation_mode = 'QUATERNION'
        ob.rotation_quaternion = axis.to_track_quat('Z','Y')

def room():
    b = Bag()
    for i in range(-2,4):
        b.box((0,.11*i,-.031),(.94,.1098,.029))
    bevel(b.done(wood('桐木案',(.011,.008,.007),(.083,.046,.024),0,15.,.39,.22)),.001)
    cup()
    world((.012,.026,.048),(.148,.264,.335),.40,z0=.005,z1=.52)
    # A bank of luminous mist outside the study, visible in glossy paths.
    nt = S.world.node_tree
    bg = next(n for n in nt.nodes if n.type=='BACKGROUND')
    links = nt.links
    sky = bg.inputs[0].links[0].from_socket
    rays = nt.nodes.new('ShaderNodeLightPath')
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs[7].default_value = (3.0,3.5,4.25,1.)
    links.new(rays.outputs['Is Glossy Ray'],mix.inputs[0])
    links.new(sky,mix.inputs[6])
    links.new(mix.outputs[2],bg.inputs[0])
    # Both objects are in the set, hence reflected in the actual liquid normals.
    direction = Vector((.097,.964,.227)).normalized()
    b = Bag()
    u = direction.cross(Vector((0,0,1))).normalized()
    v = direction.cross(u)
    b.add([tuple(85*direction+(u*math.cos(q)+v*math.sin(q))*3.28)
           for q in np.linspace(0,math.tau,128,endpoint=False)],[tuple(range(128))])
    moon = b.done(glowm('望月',(.825,.906,1.),7.4),name='月')
    moon.visible_shadow = False
    moon.visible_diffuse = False
    moon.data.materials[0].cycles.emission_sampling = 'NONE'
    x,y = -.002,.141
    shade = glowm('纱灯',(1.,.555,.236),5.5)
    shade.cycles.emission_sampling = 'NONE'
    b = Bag()
    b.lathe(prof([(0,.025),(.0038,.025),(.0057,.028),(.00575,.034),(.0038,.037),(0,.037)]),
            (x,y,0),64)
    o = b.done(shade,True,'小灯')
    o.visible_shadow = False
    o.visible_camera = False
    b = Bag()
    b.lathe([(0,-.0165),(.012,-.0165),(.011,-.014),(.005,-.011),
             (.0017,-.008),(.0014,.024),(.0042,.0245),(.0042,.025),(0,.025)],(x,y,0))
    stand = b.done(plain('灯座',(.036,.016,.009),(.126,.059,.021),60,.33),True)
    stand.visible_camera = stand.visible_shadow = False
    lamp = light('AREA',(-.105,.050,.065),(-.045,.007,0),.195,(1.,.556,.258),.057,'灯影')
    lamp.visible_glossy = False
    cool = light('AREA',(.134,.087,.098),(.024,0.,0.),.37,(.308,.677,1.),.068,'窗光')
    cool.visible_glossy = False
    top = light('AREA',(-.045,-.12,.21),(.003,0.,0.),.035,(.52,.69,.93),.21,'夜色')
    top.visible_glossy = False
    bounce = light('AREA',(.01,-.064,.114),(.081,.063,.032),.071,(.52,.82,1.),.092,'杯上返光')
    bounce.visible_glossy = False
    # The deep sill trims the warm pool. Broken window shadow from the right.
    b = Bag()
    b.box((-.081,-.029,.034),(.19,.050,.003),.37)
    b.box((.084,.044,.048),(.012,.23,.005),-.53)
    b.box((.121,.033,.048),(.004,.19,.005),-.53)
    flag = b.done(plain('窗外',(.002,.002,.002),(.004,.004,.004),1.))
    flag.visible_camera = flag.visible_glossy = flag.visible_diffuse = False

def tea_tip(f):
    # Millimetres. The last tongue in the gutter reaches y=-59.8. The
    # foot follows it downhill, the back of the cap still feeding from it.
    u = e(60.,92.,f)
    r = .27+2.48*u**.74
    return np.array([-.12+.23*u,-56.48-4.66*u,-2.86+.43*u]), r

def meniscus():
    mat,light_at = yu_water(-.55,True)
    a = np.arange(128)[:,None]*(math.tau/128)
    b = np.linspace(-math.pi/2,math.pi/2,83)
    x,y,z = np.cos(a)*np.cos(b),np.sin(a)*np.cos(b),np.sin(b)+0*a
    # The portion towards the cup flattens into the film. The leading
    # face stays round above the crease, and is clipped by the real leaves.
    back = np.maximum(0.,y)**1.6
    foot = 1.-ease(-.25,.42,z)
    xyz = np.stack([x*(1.+.29*back+.154*foot)+.14*back,
                    y+1.37*back-.058*foot*(1.+np.sin(4*a)),
                    z-.405*back-.049*foot*np.cos(3*a)],-1)
    b = Bag()
    b.grid(xyz,True)
    o = b.done(mat,True,'茶头 · 折痕上的灯')
    o.visible_shadow=False
    for f in range(58,N+3):
        p,r = tea_tip(f)
        o.location=p*.001
        o.scale=(r*.001*(1.+.23*(1-e(78,91,f))),r*.001,
                 r*.001*(.54+.46*e(72,91,f)))
        o.keyframe_insert('location',frame=f)
        o.keyframe_insert('scale',frame=f)
    def at(f):
        o.hide_render = f<61
        light_at(f-94)
    return at

def lens():
    def mark(t,x,y,az,el,d,f,stop,shift=0.):
        a,b = math.radians(az),math.radians(el)
        eye = np.array([x-d*math.sin(a)*math.cos(b),y-d*math.cos(a)*math.cos(b),d*math.sin(b)])
        return (t,*(eye*.001),x*.001,y*.001,0.,f,(d+shift)*.001,stop)
    K = [mark(-.28,-19,-14,17,34,305,49.5,44,1),
         mark(.68,-13,-17.5,16,33.5,291,48,48,0),
         mark(1.05,-9,-18,15.4,32.8,279,47.5,47,-1),
         mark(1.90,4,-14,13.,27.2,215,49,33,-3),
         mark(2.80,15,-19,10.,19.6,159,52,24,-5),
         mark(3.52,24,-23,7.,15.7,137,54,29,0),
         mark(4.40,35,-24,4.,14,122,57,29,2.5)]
    cam = camera(K,N,sm=.205,shutter=.36)
    cam.data.clip_start=.00008
    P = soft(np.array([rail(f/FPS,K) for f in range(-2,N+3)]),.205)
    # Aim and travel are separate: the camera goes down the fold, never
    # pitches abruptly at the very end. Continue into the unused handles.
    track = []
    for f in (59,60):
        p = P[f+2]
        v = (p[3:6]-p[:3])*1000.
        d = np.linalg.norm(v)
        track.append((f,*(p[3:6]*1000.),math.degrees(math.atan2(v[0],v[1])),
                      -math.degrees(math.asin(v[2]/d)),d,p[6],p[7]*1000,p[8]))
    track += [(68,10.4,-32.,-.68,10.25,21.,140.,53.,144.,32.),
              (75,4.2,-49.,-1.57,8.5,21.8,92.,56.,93.,44.),
              (81,1.47,-57.4,-1.86,7.4,23.,52.,60.,51.,61.),
              (85,.58,-59.9,-1.94,6.7,23.6,30.,65.,28.4,82.),
              (88,.16,-60.8,-2.01,6.28,24.,18.5,70.,16.48,105.),
              (90,-.12,-61.,-2.13,6.,24.2,12.72,72.7,10.56,118.),
              (91,-.29,-61.06,-2.27,5.89,24.27,10.57,73.5,8.26,124.),
              (92,-.33,-61.1,-2.39,5.78,24.34,8.42,73.8,6.03,128.),
              (93,-.04,-61.13,-2.43,5.67,24.41,6.99,73.8,4.59,128.),
              (94,.25,-61.16,-2.46,5.56,24.48,5.94,73.8,3.51,128.),
              (98,.95,-61.23,-2.53,5.16,24.77,4.58,73.8,2.11,128.),
              (103,1.21,-61.29,-2.58,4.69,25.1,4.12,73.8,1.66,128.)]
    for f in range(61,N+3):
        x,y,z,az,el,d,lens,focus,stop = rail(f,track)
        a,b = math.radians(az),math.radians(el)
        v = np.array([math.sin(a)*math.cos(b),math.cos(a)*math.cos(b),-math.sin(b)])
        yu_key(cam,f,(np.array([x,y,z])-v*d)*.001,v,lens,focus*.001,stop)
    return cam

def main():
    global OUT
    OUT = os.path.abspath(OUT)
    todo = set(f for f in FR if not os.path.isfile(os.path.join(OUT,'f%04d.png'%f)))
    if not todo: return
    data = solve(todo)
    page,tea = open_book()
    room()
    lens()
    paper_at = animate(page,tea,data)
    tip_at = meniscus()
    def setup(f):
        start=time.perf_counter()
        paper_at(f)
        tip_at(f)
        print('SETUP %03d %.4fs'%(f,time.perf_counter()-start),flush=True)
    print('VERTICES',sum(len(o.data.vertices) for o in S.objects if o.type=='MESH'),flush=True)
    S.cycles.diffuse_bounces = 1
    S.cycles.glossy_bounces = 2
    S.cycles.transmission_bounces = 3
    run(setup,look='AgX - Medium High Contrast',expo=-.55,bounces=5,glare=.22,clamp=8.)

if __name__ == '__main__':
    main()

