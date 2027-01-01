"""画里庐州 · 笔过春生 — shadow and brush only, in the coordinates of the silk.
blender -b -t 3 -P bimao.py -- OUTDIR 640 12 0:52:1 CPU
All lengths in the brush model are in mouth diameters. No simulation cache.
"""
import os
import struct
import zlib
from mathutils import Matrix

folder = os.path.dirname(os.path.abspath(__file__))
for filename in ('lib.py', 'strokes.py', 'jiwei.py'):
    with open(os.path.join(folder, filename), encoding='utf-8') as src:
        exec(compile(src.read(), filename, 'exec'))

N = 52
OUT = os.path.abspath(OUT)
S.frame_start, S.frame_end = 0, N-1
S.render.fps, S.render.fps_base = FPS, 1.
D, L = .313, 2.235
Z = np.array([0., 0., 1.])
rad = math.radians


def unit(v):
    return v / np.maximum(1.e-10, np.linalg.norm(v, axis=-1, keepdims=True))


# The distance clock is shared with the painting pass.
def ez(u):
    v = min(1, max(0, u))
    return v*v*(3-2*v)*.62+v*.38


def curve(P, n=900):
    P = np.array(P, float)
    u = np.linspace(0, 1, n)
    ext = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]])
    i = np.minimum((u*(len(P)-1)).astype(int), len(P)-2)
    f = (u*(len(P)-1)-i)[:, None]
    a,b,c,d = ext[i],ext[i+1],ext[i+2],ext[i+3]
    return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)


CV = []
for P,w,t0,duration,_ in GREEN:
    c = curve(P)*[AS,-1.]
    distance = np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
    CV.append((c,distance,w,t0,duration))


def onpath(k,q):
    c,dist,*_ = CV[k]
    q = np.asarray(q,float)
    x,y = np.interp(q,dist,c[:,0]),np.interp(q,dist,c[:,1])
    d0,d1 = c[4]-c[0],c[-1]-c[-5]
    d0 /= np.linalg.norm(d0)
    d1 /= np.linalg.norm(d1)
    lo,hi = np.minimum(q,0),np.maximum(q-dist[-1],0)
    return np.stack([x+d0[0]*lo+d1[0]*hi,y+d0[1]*lo+d1[1]*hi],-1)


def distance_at(k,u):
    length = CV[k][1][-1]
    return ez(u)*length + (max(u-1,0)*.9+min(u,0)*.6)*length


def state(t):
    k = 0
    for j,(_,_,_,t0,_) in enumerate(CV):
        if t >= t0-.02:
            k = j
    _,_,w,t0,duration = CV[k]
    u = (t-t0)/duration
    return k,distance_at(k,u),w,u


def along(k, q):
    return unit(onpath(k, q+.013)-onpath(k, q-.013))


def grip(camera_data, ref, k, u, release, frame_time):
    # Perspective differential at the heel. Solve for the azimuth in the
    # plane of the desk while keeping the elevation of the arm independent.
    eye, f, r, up, lens = camera_data
    r, up, f = np.array(r), np.array(up), np.array(f)
    near = np.cross(r,Z)
    c = ref-eye
    xx, yy = (c@r)/(c@f), (c@up)/(c@f)
    initial = 25.*(1-e(.02,.27,u)) if k==0 else 0.
    down = rad((25,56,46)[k]+initial+3.2*math.sin(5.4*u+.55*k)+release*3)
    elevation = rad(45.32+.32*math.cos(8*u+1.9*k)+3.5*e(.95,1.85,frame_time))
    # dot(axis, film normal to the projected handle) = 0.
    h = r*math.sin(down)+up*math.cos(down)-f*(xx*math.sin(down)+yy*math.cos(down))
    a,b = h@r, h@near
    s = -h[2]*math.tan(elevation)/math.hypot(a,b)
    phi = math.asin(max(-.999,min(.999,s)))-math.atan2(b,a)
    az = min(rad(46),max(rad(-20),phi))
    return math.cos(elevation)*(math.sin(az)*r+math.cos(az)*near)+math.sin(elevation)*Z


# The surface is indexed by wet lock and distance from the socket. Adjacent
# filaments can stop at different places. Consequently real gaps remain in
# the silhouette without mapping an opacity texture onto the receiver.
NC, NS = 288, 81
j = np.arange(2*NC+1)
angle = j[:,None]*(math.pi/NC)
a, b = np.cos(angle), np.sin(angle)
s = np.linspace(0.,1.,NS)[None,:]
rng = np.random.default_rng(8247)


def bands(n):
    v = rng.uniform(-1,1,n+1)
    return np.interp((a+1)*n/2,np.arange(n+1),v)


def around(n):
    v = rng.uniform(-1,1,n)
    return np.interp(j[:,None]*n/(2*NC),np.arange(n+1),np.r_[v,v[0]])


locks, comb, nap = bands(32), bands(99), bands(276)
root_grain = .006*around(63)+.0045*around(150)+.0025*around(394)
grain = .019*locks+.014*comb+.011*nap
# Seven uneven ridges in the wet pad. Three of their valleys continue
# right through the last fifth, with a fine fringe bridging the openings.
seams = np.array([-.744,-.452,-.24,-.041,.215,.461,.758])
split = [1,3,5]
fringe = .028*locks+.029*comb+.021*nap
waist, straight = .375, .226
lift_profile = np.interp(s,[0,.22,.32,.43,.55,.68,.81,.93,.98,1],
                           [.5,.503,.523,.528,.456,.319,.178,.089,.047,0.])
uv = np.broadcast_arrays(j[:,None]/(2.*NC),s)


def ribbon(k,q,w,u,camdata):
    duration = CV[k][4]
    clock = u*duration*FPS
    # Returns overlap outside the gate. Pressure propagates from heel to
    # tip. At release the dry side rolls first, then the damp side lets go.
    touch = e(0.,4.,clock)
    end = (10.05,10.22,11.28)[k]
    turn = e(end-.7,end+4.4,clock)
    leave = e(end+1.,end+4.65,clock)
    wet = touch*(1-leave)
    beat = 6.9*u+.86*k
    sign = (1.,-1.,1.)[k]
    P = np.r_[onpath(k,q),0.]
    F = np.r_[along(k,q),0.]
    T, B = -F, np.cross(F,Z)
    # Only in free flight, carry the lifted brush around the outside of
    # the frame towards the next band. No offset while it marks the silk.
    if k < 2:
        P += D*leave*(.42*F-np.array([0.,.74,0.]))
    history = distance_at(k,u-.076/duration)
    ds = q-history
    prev = along(k,history)
    loading = F[0]*prev[1]-F[1]*prev[0]
    roll = (.088*math.sin(beat*1.7)+.39*loading
            +sign*(.73*turn-.29*leave)-.14*(1-touch))
    wring = (.045*math.sin(beat-.8)+.072*loading
             +sign*(.245*math.sin(math.pi*turn)-.109*turn))
    pressure = .53+.29*math.sin(beat-.54)+.15*math.cos(2.53*beat+.37)
    foot = ((.60,.572,.302)[k]+.061*math.sin(beat-.38))*F + (.362-.055*pressure)*Z
    foot += B*(.112*math.sin(beat+1.3)-.14*loading+(.036,-.175,.048)[k])
    hold = (.19+.81*touch)*e(.0,1.,touch)*(1-leave)
    lift = .20*(1-touch)**2+.46*leave**2
    loose_ref = (.15+.40*(1-hold))*F+.13*Z
    ref = P+D*(hold*foot+(1-hold)*loose_ref+lift*Z)
    # Parallel-transport the normal and cross axis to the round socket.
    ax = grip(camdata,ref,k,u,leave,CV[k][3]+duration*u)
    A = -ax
    M = (T+A)/(1+T@A)
    U,V = B-M*(A@B), Z-M*A[2]
    edge = .735+.013*math.sin(beat+1.6)+.012*loading
    lean = (.042*math.cos(beat*1.3)+.032*sign-.035*loading)
    # Lateral groups finish early instead of being steered into the axis.
    outer = np.abs(a+lean*.62)
    outside = .76*ss(edge-.073,edge+.096,outer)+.24*ss(edge+.046,1.03,outer)
    cuts, crease = 0., 0.
    for i,loc in enumerate(seams):
        mid = loc + .021*math.sin(beat+i*.78)+.019*loading
        mid += (.018,.006,-.016)[k]*math.sin(i+.72)
        d = abs(a-mid)
        crease += np.exp(-(d/(.021+.004*(i%3)))**2)
        if i in split:
            ix = split.index(i)
            width = (.061,.054,.072)[ix]*(.95+.265*math.sin(1.38*beat+i+roll))
            depth = (.157,.189,.17)[(ix+k)%3]+.017*math.sin(beat+2.2*ix)
            cuts += (1-ss(.34,1.02,d/width))*depth
    lip = (.994 + (.042*sign+.028*math.cos(beat))*a + fringe
           - .366*outside - cuts + .021*np.sin(7*a+beat+roll)
           + .015*np.sin(22*a+beat*.8))
    # Only a small tongue of the outermost fibres continues past 3/4.
    lip = np.minimum(lip,.732+.32*(1-ss(.717,.823,abs(a))))
    # Compress longitudinal sampling monotonically, even on the very
    # short outer locks. Their leading edge stays on the same arc mark.
    x = np.maximum(s-waist,0.)
    warp = x-.063*(1-np.exp(-x/.063))
    l = s+(lip-1)*(warp/warp[0,-1])*wet
    spread = .5*w/D
    taper = ss(.46,.85,l)
    wave = .011*np.sin(13*a+beat)+.006*comb
    cross = (a + (.019*(1-a*a)*math.sin(beat) + wave)*ss(.39,.7,l))
    # Drag follows past positions on the same arc. Sampling by arc length
    # avoids a rigid stamp on the two bends of the reverse stroke.
    drag = np.maximum(0.,l-waist)
    qback = q-D*L*drag*(.965+.067*ds/.4+.023*math.cos(beat))
    xy = onpath(k,qback)
    tangent = along(k,qback)
    flank = np.stack((tangent[...,1],-tangent[...,0]),-1)
    side = cross*spread*(1-.038*taper)+wring*taper
    side += .125*loading*taper + .042*np.sin(beat+1.6)*taper**2
    xy += (D*side)[...,None]*flank
    # Bottom pressed flat. The rolling shoulder sheds bulk into seven wet
    # locks. Termination is a ragged, vanishing thickness, never a cap.
    top = .318-.043*pressure-.059*ss(.40,.86,l)
    top = top*(1-.76*ss(.60,.975,l))*(1-.73*ss(.77,1.,s))*(1-ss(.94,1.,s))
    top = top*(1+.145*a*math.sin(beat)+.24*a*roll+grain-.076*crease*ss(.46,.79,l))
    oval = abs(b)**.65
    z = top*(np.maximum(b,0.)**.66+.14*(1-oval)*ss(.83,.98,abs(a)))
    z += .16*top*np.maximum(0.,abs(a)-.86)
    pad = np.concatenate([(xy-P[:2])/D,z[...,None]],axis=-1)
    # Small bow at the leading edge, vanishing at the registration point.
    pad += (.103*a*a*(1-ss(waist,.59,l)))[...,None]*T

    # A Bézier elbow between the last constrained round section and silk.
    # Its two boundary tangents are the shaft and the moving flat pad.
    r = .5+root_grain*ss(.01,.25,s)+.005*ss(.01,.22,s)
    tw = roll*(1-ss(.19,.54,s))
    ca,sa = a*np.cos(tw)-b*np.sin(tw),b*np.cos(tw)+a*np.sin(tw)
    rim = (ca[...,None]*U+sa[...,None]*V)*r[...,None]
    socket = foot + (.795-.025*pressure)*ax
    pole = socket + (s*L)[...,None]*A + rim
    elbow0 = socket+straight*L*A+rim
    elbow1 = elbow0+np.minimum(.258,.82*elbow0[...,2]/ax[2])[...,None]*A
    # The lower half reaches Z=0 exactly at q. The outer half travels
    # farther over the fold. Join the moving pad with its own tangent.
    end_s = waist+.116*np.maximum(0.,b)**.8
    alpha = np.clip((s-straight)/(end_s-straight),0,1)[...,None]
    idx = np.floor(end_s*(NS-1)).astype(int)
    row = np.arange(len(a))[:,None]
    sample = pad[row,idx]
    delta = (pad[row,idx+1]-sample)*(NS-1)
    shoulder = sample + delta*(end_s-idx/(NS-1))[...,None]
    elbow2 = shoulder-unit(delta)*(.245+.098*b)[...,None]
    elbow2[...,2] = np.maximum(0.,elbow2[...,2])
    bend = ((1-alpha)**3*elbow0+3*alpha*(1-alpha)**2*elbow1+
            3*alpha**2*(1-alpha)*elbow2+alpha**3*shoulder)
    bent = np.where((s<straight)[...,None],pole,
                    np.where((s<end_s)[...,None],bend,pad))
    bent[...,2] = np.maximum(0.,bent[...,2])

    # Unpressed, the same fibres form a plump cone. The tip follows the
    # wrist last; it does not close until there is daylight under the heel.
    loose = (.106*math.sin(beat)+sign*.27*math.sin(math.pi*turn))
    flex = (np.maximum(0.,(s-straight)/(1-straight))**2)[...,None]*(.09*T+loose*B-.075*Z)
    air_mouth = loose_ref+L*ax
    cone = air_mouth+(s*L)[...,None]*A+flex+2.*lift_profile[...,None]*rim
    pad_lag = .45*hold*(1-hold)*ss(.24,.98,s)
    h = (hold+pad_lag)[...,None]
    G = h*bent+(1-h)*cone
    G[...,2] += lift
    G[...,2] = np.maximum(G[...,2],0.)
    C = hold*socket+(1-hold)*air_mouth+lift*Z
    return P+D*G, P+D*C, ax, roll, wet

def fleece():
    m = M("羊毫 | 头绿与二绿")
    _,v,_ = m.xyz('UV')
    coarse = m.noise(1.,(28,2.7,1),4,'UV',loc=(.73,3.,.19))
    clump = m.noise(1.,(87,2.9,1),3,'UV',loc=(1.3,.1,.48))
    grain = m.noise(1.,(369,5.8,1),2,'UV',loc=(.71,1.,.81))
    dust = m.noise(1.,(205,90,1),3,'UV')
    granules = m.noise(1.,(47,16,1),3,'UV',loc=(.4,6.,.2))
    tone = m.add(m.add(m.mul(coarse,.225),m.mul(clump,.20)),
                 m.add(m.mul(grain,.185),m.add(m.mul(dust,.20),m.mul(granules,.19))))
    edge = m.add(v,m.add(m.mul(m.sub(clump,.50),.265),
                          m.mul(m.sub(coarse,.5),.26)))
    load = m.step(edge,.246,.511)
    wool = m.ramp(tone,(.31,(.237,.202,.156)),(.50,(.593,.526,.406)),
                   (.68,(.88,.825,.716)))
    malachite = m.ramp(tone,(.31,(.058,.14,.088)),(.50,(.132,.277,.176)),
                       (.69,(.245,.414,.278)))
    rich = m.mul(m.step(v,.58,1.),.55)
    malachite = m.mix(rich,malachite,(.037,.115,.073))
    pigment = m.mix(load,wool,malachite)
    broken = m.noise(1.,(84,39,1),3,'UV',loc=(1.,1.,2.))
    waist_mask = m.mul(m.step(v,.24,.40),m.sub(1.,m.step(v,.52,.78)))
    gloss = m.mul(m.mul(waist_mask,m.step(broken,.492,.582)),.38)
    rough = m.add(.49,m.mul(load,.149))
    normal = m.bump(m.add(m.mul(grain,.41),m.mul(dust,.59)),.28,.0013)
    return m.out(m.bsdf(pigment,rough,normal,.19,**{
        'Coat Weight':gloss,'Coat Roughness':.195,
        'Coat Normal':m.bump(broken,.31,.0026),
        'Subsurface Weight':m.mul(m.sub(1.,load),.058),
        'Subsurface Scale':.006}))


def horn_material():
    m = M('乌角 | 磨砂')
    fiber = m.noise(1.,(27,27,4.8),5,dist=.55)
    cloud = m.noise(1.,(4,4,1.7),4,loc=(1.,7.1,1.9))
    pores = m.noise(103.,d=3)
    value = m.add(m.mul(fiber,.37),m.mul(cloud,.63))
    c = m.ramp(value,(.30,(.009,.006,.004)),(.50,(.033,.021,.014)),
               (.74,(.108,.061,.034)))
    return m.out(m.bsdf(c,m.add(.348,m.mul(pores,.095)),
                        m.bump(pores,.19,.0015),.29))


def bamboo():
    m = M('湘妃竹 | 经年')
    stain = m.noise(1.,(4.5,4.5,3.2),4,dist=.35)
    fiber = m.noise(1.,(93,93,2.9),3,loc=(.3,1.,2.))
    pit = m.noise(1.,(261,261,11.6),2,loc=(.3,1.,2.))
    shade = m.add(m.mul(fiber,.56),m.mul(pit,.44))
    c = m.ramp(shade,(.31,(.098,.037,.013)),(.49,(.226,.108,.036)),
               (.68,(.343,.191,.072)))
    c = m.mix(m.mul(.49,m.step(stain,.553,.697)),c,(.079,.027,.008))
    z = m.xyz()[2]
    joint = m.mt('ABSOLUTE',m.sub(m.mt('FLOORED_MODULO',m.add(z,.87),2.86),.71))
    c = m.mix(m.mul(.68,m.sub(1.,m.step(joint,.009,.048))),c,(.074,.029,.009))
    c = m.mix(m.mul(.35,m.sub(1.,m.step(z,1.01,1.135))),c,(.035,.014,.005))
    return m.out(m.bsdf(c,.486,m.bump(pit,.3,.0011),.29))


data0 = lens_at(.32)
P0 = ribbon(*state(.32), data0)[0]
fleece_mat = fleece()
body = gridmesh(P0,fleece_mat,np.stack(uv,-1),name='羊毫 | 七绺')

# Short guard hairs emerge from the damp skin and fall back into it.
# The last ones run a few millimetres beyond their particular lock. Use
# the same material coordinates as the underlying surface, including at
# the colour change. This is fixed grooming, not fresh noise each frame.
nf, nsides, knots = 205, 4, 27
frayed = np.arange(nf)[:,None] < 131
indices = rng.integers(1,NC,(nf,1))
indices[-30:] = rng.choice(np.r_[1:31,NC-31:NC],(30,1))
progress = np.linspace(0.,1.,knots)[None,:]
t0 = np.where(frayed,rng.uniform(.52,.8,(nf,1)),rng.uniform(.014,.35,(nf,1)))
t1 = np.where(frayed,1.,rng.uniform(.48,.94,(nf,1)))
sample_s = t0+(t1-t0)*progress
ich = sample_s*(NS-1)
lo = np.minimum(ich.astype(int),NS-2)
mix_s = (ich-lo)[...,None]
theta = (np.arange(nsides)*math.tau/nsides)[None,None,:,None]
whisker = np.where(frayed,rng.uniform(.002,.026,(nf,1)),0.)*progress**4
proud = rng.uniform(.0004,.0026,(nf,1))*np.sin(math.pi*progress)**.8
proud += np.where(frayed,.00042,-.0015)*progress**4-.001*(1-progress)**3
radius = rng.uniform(.00043,.00113,(nf,1))*(1.-.941*progress**3)
silk_uv = np.stack(np.broadcast_arrays(indices/(2*NC),sample_s),axis=-1)
silk_uv = np.repeat(silk_uv[:,:,None,:],nsides,axis=2)


def loose_ends(surface):
    def traces(ix):
        return surface[ix,lo]*(1-mix_s)+surface[ix,lo+1]*mix_s
    core = traces(indices)
    t = unit(np.gradient(core,axis=1))
    n = unit(np.cross(traces(indices+1)-traces(indices-1),t))
    h = np.cross(t,n)
    core += n*proud[...,None] + t*whisker[...,None]
    fibres = core[:,:,None,:]+radius[...,None,None]*(
        np.cos(theta)*n[:,:,None,:]+np.sin(theta)*h[:,:,None,:])
    fibres[...,2] = np.maximum(.00008,fibres[...,2])
    return fibres


ix = np.arange(nf*knots*nsides).reshape(nf,knots,nsides)[:,:-1]
iy = np.roll(ix,-1,axis=2)
quads = np.stack((ix,iy,iy+nsides,ix+nsides),-1).reshape(-1,4)
guards = mesh(loose_ends(P0),quads,fleece_mat,True,silk_uv,'浮毫 | 破锋')
grip_obj = link(bpy.data.objects.new('执笔',None))
grip_obj.rotation_mode = 'QUATERNION'
grip_obj.scale = (D,D,D)


def turned(name,mat,profile):
    b = Bag()
    b.lathe(prof(profile,4),(0.,0.,0.),112)
    ob = b.done(mat,True,name)
    ob.parent = grip_obj
    return ob


cup = turned('牛角 | 斗',horn_material(),[
    (.474,.043),(.486,.009),(.498,-.009),(.517,-.016),(.535,-.011),
    (.549,.003),(.553,.027),(.552,.059),(.547,.073),(.542,.081),
    (.544,.097),(.543,.147),(.537,.158),(.537,.172),(.542,.186),
    (.533,.368),(.518,.52),(.493,.64),(.45,.741),(.397,.817),
    (.355,.904),(.345,.947),(.353,.963),(.355,.996),(.342,1.017),
    (.308,1.029),(.284,1.013)])
stem = turned('斑竹 | 管',bamboo(),[
    (.302,.978),(.302,1.061),(.300,1.35),(.286,2.34),
    (.288,2.52),(.295,2.623),(.303,2.665),(.304,2.702),
    (.298,2.725),(.296,2.757),(.288,2.829),(.281,3.17),(.276,4.9),
    (.284,5.39),(.291,5.512),(.292,5.55),(.288,5.59),(.282,5.68),
    (.272,6.22),(.267,8.20),(.282,8.39),(.283,8.44),(.275,8.5),(.262,12.)])

ground = M('绢 | 只接影')
ground.out(ground.n('BsdfDiffuse',{'Color':(.63,.553,.424),'Roughness':.8}).outputs[0])
silk = mesh([(-5,-5,0),(6,-5,0),(6,5,0),(-5,5,0)],[(0,1,2,3)],ground.m,name='接影')
silk.is_shadow_catcher = True
S.render.film_transparent = True
S.render.image_settings.color_mode = 'RGBA'
S.render.image_settings.color_depth = '8'
S.cycles.diffuse_bounces = 1
S.cycles.glossy_bounces = 2
sun = light('SUN',(-.52,.61,1.),(0,0,0),2.24,(1.,.962,.891),rad(24),'天光 | 左上')
world((.39,.432,.468),(.48,.443,.398),1.)
camera_data = bpy.data.cameras.new('案上')
cam = link(bpy.data.objects.new('机位',camera_data))
S.camera = cam
camera_data.sensor_width = 36.
camera_data.sensor_fit = 'HORIZONTAL'
camera_data.clip_start = .005
camera_data.dof.use_dof = True
camera_data.dof.aperture_fstop = 4.
S.render.use_motion_blur = False


def matte_node():
    # lib.run creates the compositor. Retain its film and catcher in one
    # associated layer, without bloom or the remote, noisy sky occlusion.
    tree = S.compositing_node_group if bpy.app.version >= (5,0,0) else S.node_tree
    if '压底' in tree.nodes:
        return tree.nodes['压底']
    image = next(n for n in tree.nodes if n.type=='R_LAYERS')
    final = next(n for n in tree.nodes if n.type in ('GROUP_OUTPUT','COMPOSITE'))
    math_type = 'CompositorNodeMath' if hasattr(bpy.types,'CompositorNodeMath') else 'ShaderNodeMath'
    roll = tree.nodes.new(math_type)
    roll.name = '压底'
    roll.operation = 'MULTIPLY_ADD'
    roll.use_clamp = True
    roll.inputs[1].default_value = 15.
    roll.inputs[2].default_value = -.65
    tree.links.new(image.outputs['Alpha'],roll.inputs[0])
    out = tree.nodes.new('CompositorNodeSetAlpha')
    if hasattr(out,'mode'):
        out.mode = 'APPLY'
    else:                                  # Blender 5 keeps this choice in a socket
        k_ = next(q for q in out.inputs if q.type=='MENU')
        for w_ in ('Apply Mask','APPLY','Apply'):
            try:
                k_.default_value = w_
                break
            except TypeError:
                pass
    tree.links.new(image.outputs['Image'],out.inputs['Image'])
    tree.links.new(roll.outputs[0],out.inputs['Alpha'])
    tree.links.new(out.outputs['Image'],final.inputs[0])
    return roll


def bake_pose(f):
    # The plate can be requested in any order. Keep only float32 vertex
    # buffers for the requested frames, independent of timeline playback.
    t = f/24.
    c = lens_at(t)
    eye, forward, right, up, lens = c
    pose = state(t)
    P,C,axis,spin,wet = ribbon(*pose,c)
    focal = np.r_[onpath(pose[0],pose[1]),D*.38]
    xyz = P.reshape(-1,3)-eye
    film = xyz@np.array([right,up,forward]).T
    xy = film[:,:2]*(lens/36.)/film[:,2:]
    limits = np.array([.5,.28125])
    outside = not bool(np.any(np.all(abs(xy)<=limits,axis=1)))
    buffers = None if outside else (P.astype('f'),loose_ends(P).astype('f'))
    return buffers,C,axis,spin,float((focal-eye)@np.array(forward))


def setup(f):
    start = time.perf_counter()
    eye, forward, right, up, lens = lens_at(f/24.)
    cam.matrix_world = Matrix((right,up,tuple(-x for x in forward))).transposed().to_4x4()
    cam.location = eye
    camera_data.lens = lens
    buffers,C,axis,spin,focus = poses[f] if f in poses else bake_pose(f)
    camera_data.dof.focus_distance = focus
    outside = buffers is None
    if not outside:
        setco(body,buffers[0])
        setco(guards,buffers[1])
    grip_obj.location = C
    grip_obj.rotation_quaternion = Vector(axis).to_track_quat('Z','Y') @ Quaternion((0.,0.,1.),spin)
    matte_node().inputs[1].default_value = 0. if outside else 15.
    for ob in (silk,body,guards,cup,stem):
        ob.hide_render = outside
    S.cycles.use_denoising = not outside
    print('POSE %02d %.2f ms, %s'%(f,1.e3*(time.perf_counter()-start),
                                   'empty' if outside else 'in'),flush=True)


def associated_png(path):
    """Blender unassociates on PNG export. Reassociate the display RGB
    samples after AgX, once, before handing this layer to the joiner."""
    im = bpy.data.images.load(os.path.abspath(path),check_existing=False)
    try:
        im.alpha_mode = 'CHANNEL_PACKED'
        im.colorspace_settings.name = 'Non-Color'
        x,y = im.size
        pixels = np.empty(x*y*4,np.float32)
        im.pixels.foreach_get(pixels)
        rgba = pixels.reshape(y,x,4)[::-1]
        rgba[...,:3] *= rgba[...,3:]
        rows = np.zeros((y,x*4+1),np.uint8)
        rows[:,1:] = np.rint(255.*np.clip(rgba,0.,1.)).reshape(y,-1)
    finally:
        bpy.data.images.remove(im)

    def chunk(tag,data):
        return (struct.pack('>I',len(data))+tag+data+
                struct.pack('>I',zlib.crc32(tag+data)))
    with open(path+'.part','wb') as out:
        out.write(b'\x89PNG\r\n\x1a\n')
        out.write(chunk(b'IHDR',struct.pack('>IIBBBBB',x,y,8,6,0,0,0)))
        out.write(chunk(b'sRGB',b'\0'))
        out.write(chunk(b'tEXt',b'Alpha\0Premultiplied RGB'))
        out.write(chunk(b'IDAT',zlib.compress(rows.tobytes(),3)))
        out.write(chunk(b'IEND',b''))
    os.replace(path+'.part',path)


def register_plate(scene,*args):
    path = scene.render.filepath
    if path.endswith('.tmp.png') and os.path.isfile(path):
        associated_png(path)


t_bake = time.perf_counter()
poses = {f:bake_pose(f) for f in dict.fromkeys(FR)
         if not os.path.exists(os.path.join(OUT,'f%04d.png'%f))}
print('CACHE %d poses in %.3fs, %d vertices' % (
    len(poses),time.perf_counter()-t_bake,
    sum(len(ob.data.vertices) for ob in (body,guards,cup,stem,silk))),flush=True)
bpy.app.handlers.render_write.append(register_plate)
try:
    run(setup,look='AgX - Base Contrast',expo=.20,bounces=2,glare=0.)
finally:
    bpy.app.handlers.render_write.remove(register_plate)
