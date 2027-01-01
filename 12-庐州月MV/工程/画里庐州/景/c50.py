"""天亮  /  04:00:00 — 04:06:16, 24 fps.  The light stays put.
blender -b -t 4 -P c50.py -- OUTDIR WIDTH SAMPLES 0:160:1 CPU
"""
import os
from mathutils import Matrix


def source(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name + '.py'),
              encoding='utf-8') as fh:
        return fh.read()


exec(source('lib'))
OUT = os.path.abspath(OUT)
N = 160
S.render.fps = FPS
S.frame_start, S.frame_end = 0, N - 1
PI, TAU = math.pi, math.tau
sin, cos = np.sin, np.cos

# c02 up to (but not including) the open book. Retain its actual bowed
# paper, the window's joinery, plaster, desk and floor. Last night's desk
# is still pushed up to the window. The shutters are shut again.
room = source('c02')
exec(room[room.index('HX,HZ='):room.index('# ---- the book:')])
H = Vector((HX, 0., HZ))
for key in ('WET', 'WET2', 'WET3', 'WET4'):
    V_(PAPER, key).default_value = .034
for key in ('HOLE', 'HOLE2'):
    V_(PAPER, key).default_value = .0165

# The old size has dried into a brown ring. In c02 the fresh wetting
# increased transmission. At dawn that would almost erase the tide line.
# Keep the old noise and radii but let dry sizing absorb the warmer light.
def sizing(m):
    orig=tr.node.inputs[0].links[0].from_socket
    x,_,z=m.xyz()
    grain=m.noise(108,(1.,1.,.34),5,dist=.6)
    cloud=m.noise(3.6,(1.,1.,.8),6,dist=.33)
    field=m.add(m.mul(.50,cloud),m.mul(.5,grain))
    pearl=m.ramp(field,(.22,(.32,.28,.225)),(.54,(.8,.75,.64)),(.81,(.96,.94,.89)))
    dye=m.mul(m.add(m.mul(wet,.76),m.mul(rim,.38)),m.step(grain,.21,.71,.86,1.))
    pearl=m.mix(dye,pearl,(.31,.21,.133))
    ax=m.sub(x,.12)
    az=m.mul(m.sub(z,1.43),1.32)
    off=m.add(m.mul(ax,ax),m.mul(az,az))
    shade=m.step(m.add(off,m.mul(m.sub(cloud,.5),.77)),.02,1.4,.01,.78)
    pearl=m.mix(shade,pearl,(.088,.136,.184))
    m.put(tr.node.inputs[0],m.mix(1.,orig,pearl,'MULTIPLY'))


sizing(m)
for ob in S.objects:
    if ob.type == 'MESH' and ob.active_material == desk:
        ob.location.y -= .365
        ob.name = '窗下旧案' if ob.modifiers else '案足'


def torn_hemp():
    """The camera gets within a few millimetres. Replace just the cells
    meeting the tear with a curled edge, sewn back onto c02's 5 mm grid."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(PO.data)
    remove = [f for f in bm.faces if abs(f.calc_center_median().x-HX)<.030
              and abs(f.calc_center_median().z-HZ)<.030]
    bmesh.ops.delete(bm,geom=remove,context='FACES')
    bm.to_mesh(PO.data)
    bm.free()
    PO.data.update()
    rng = np.random.default_rng(192050)
    side = np.linspace(-.03, .03, 144, endpoint=False)
    a = np.concatenate([np.arctan2(side,.03)+i*PI/2 for i in range(4)])
    ct,st = cos(a),sin(a)
    end = .03/np.maximum(abs(ct), abs(st))
    def wav(frequencies,amp):
        return sum(k*sin(a*f+rng.uniform(0,TAU)) for f,k in zip(frequencies,amp))
    fray = wav([2,3,6,9,16,24,39,61,94,137],
               [.62,.88,.52,.39,.22,.18,.13,.095,.058,.038])
    radius = .0165 + .001*(fray+rng.normal(0,.077,len(a)))
    # The pasted margin at the post holds. A free tear here would continue
    # behind the 62 mm stile and give the hole a dead straight cut.
    radius -= .00365*np.maximum(0.,-ct)**8
    lift = .001*(.4 + wav([3,5,8,11,20,37],[.71,.40,.50,.26,.14,.072]))
    v = np.linspace(0,1,27)[None,:]**1.64
    r = radius[:,None]*(1-v)+end[:,None]*v
    x = HX+r*ct[:,None]
    z = HZ+r*st[:,None]
    # Bilinear height at the boundary, including every original vertex.
    ii,jj = (x-X0)/.005, (z-Z0)/.005
    i,j = ii.astype(int), jj.astype(int)
    u,w = ii-i, jj-j
    y = (1-u)*(GY[i,j]*(1-w)+GY[i,j+1]*w)+u*(GY[i+1,j]*(1-w)+GY[i+1,j+1]*w)
    y += lift[:,None]*(1-v)**10 + .000108*sin(a[:,None]*59+v*7)*(1-v)**16
    points = np.stack((x,y,z),-1)
    # Use the original four-ring stain, with a geometric opening in place
    # of the transparency threshold in the small insert only.
    hem = PAPER.copy()
    hem.name = '破纸 · 旧晕'
    nt=hem.node_tree
    out=next(o for o in nt.nodes if o.type=='OUTPUT_MATERIAL')
    outer=out.inputs[0].links[0].from_node
    nt.links.remove(outer.inputs[0].links[0])
    outer.inputs[0].default_value=1.
    b = Bag()
    b.grid(points, True)
    lip=b.done(hem,True,'卷边')
    # The last debonded millimetre has lost its sizing. Use the actual
    # distance to the ragged edge, not a second clean circular halo.
    attr=lip.data.attributes.new('thin','FLOAT','POINT')
    edge_light=(np.exp(-((r-radius[:,None])/.00115)**1.25)*
                (.65+.55*rng.random(r.shape))).astype('f')
    attr.data.foreach_set('value',edge_light.ravel())
    sh=nt.nodes.new('ShaderNodeAttribute')
    sh.attribute_name='thin'
    edge_glow=nt.nodes.new('ShaderNodeEmission')
    edge_glow.inputs[0].default_value=(1.,.678,.34,1.)
    nt.links.new(sh.outputs['Fac'],edge_glow.inputs[1])
    add=nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(outer.outputs[0],add.inputs[0])
    nt.links.new(edge_glow.outputs[0],add.inputs[1])
    nt.links.new(add.outputs[0],out.inputs[0])
    hem.cycles.emission_sampling='NONE'
    m=M('破纸毛边 · 透日')
    t=m.noise(720,d=3,dist=.55)
    c=m.mix(t,(.48,.31,.137),(.92,.78,.44))
    thin=m.mixsh(.68,m.bsdf(c,.79,spec=.12),
                 m.n('BsdfTranslucent',{'Color':c}).outputs[0])
    island=m.n('NewGeometry').outputs['Random Per Island']
    glow=m.n('Emission',{0:(1.,.72,.39),1:m.add(.23,m.mul(1.69,island))}).outputs[0]
    mat=m.out(m.n('AddShader',{0:thin,1:glow}).outputs[0])
    mat.cycles.emission_sampling='NONE'
    flax=Bag()
    # The fibres tear in small sheaves. Some curl into the aperture,
    # others lie back across the water stain. Each starts on the lip.
    for j in range(len(a)):
        l = .00014+.00205*rng.random()**3
        if rng.random()<.039:
            l *= 2.75
        side = np.array([-st[j],0,ct[j]])
        d = np.array([-ct[j],rng.normal(-.33,.46),-st[j]])+side*rng.normal(0,.65)
        for _ in range(1+int(rng.random()<.36)):
            q = np.linspace(0,1,6)[:,None]
            vec = d+side*rng.uniform(-.34,.34)
            arc = side*rng.normal(0,.28)+[0,rng.normal(0,.25),0]
            path_ = points[j,0]+l*(vec*q+arc*q*q)+rng.normal(0,.000026,(6,3))*q
            flax.tube(path_, np.linspace(rng.uniform(.000021,.000070),.000007,6),4)
    flax.done(mat,True,'窗麻 · 纤维')


torn_hemp()

# c29's workshop, in a separate namespace so it cannot reset the scene,
# play the night shot or bring its box, brush and lighting into this room.
work = dict(globals(), __name__='workshop29')
src = source('c29')
old = set(S.objects)
exec(compile(src[src.index('pi, tau ='):src.index('# ---------- Fitted brocade')],
             os.path.join(here, 'c29.py'), 'exec'), work)
roll = link(bpy.data.objects.new('画成 · 天明', None))
for ob in list(S.objects):
    if ob in old or ob == roll:
        continue
    if ob.name == '大案':
        ob.hide_render = True
        continue
    ob.parent = roll
    # The other pin, indigo edging and wound paper were out of view in c29.
    # The pin centres are symmetric about +69 mm. Share the original meshes.
    if ob.name.startswith(('轴头', '嵌线', '三十三层', '纸缝', '镶边', '织边')):
        twin = link(ob.copy())
        twin.name = '远端 · ' + ob.name
        twin.matrix_basis = (Matrix.Translation((.138, 0, 0)) @
                             Matrix.Diagonal((-1., 1., 1., 1.)) @ ob.matrix_basis)

# The weight rests on the binding and the far welt. Tilt by the difference
# between their radii. All measurements below the Empty are c29 millimetres.
roll.rotation_euler = (-.547, .00625, PI + .544)
rot = roll.rotation_euler.to_matrix()
axis_origin = Vector((-.018, .369, DZ + .02757))
roll.location = axis_origin - rot @ Vector((0, 0, .027))


def on_roll(x, y, z):
    """Axes on the table, in mm. Positive y points away from the viewer."""
    a = roll.rotation_euler.z
    return Vector((axis_origin.x + .001*(x*cos(a)-y*sin(a)),
                   axis_origin.y + .001*(x*sin(a)+y*cos(a)), DZ + .001*z))


def strand(x, lift):
    return roll.location + rot @ Vector(work['polar'](x, work['center'](x), lift)*.001)


KNOT = strand(0., 8.1)
HIT = strand(-3., .5) + Vector((0,-.0042,-.0015))
SUN = (HIT-H).normalized()
LEN = (HIT-H).length
print('c50 | desk %.4f, opening %s, silk %s, shaft %.4f m' % (DZ, H, HIT, LEN), flush=True)

# Desiccated bloom in the grain. One retreating pool, a second broken
# strand just inside the first and the fine deposit on the *dry* side.
# Both colour and roughness are part of the wood, no second shiny surface.
def last_night():
    m = M('水退 · raised grain')
    x, y, z = m.xyz('World')
    g = m.noise(12, (.081, 1, 1), 7, dist=.67)
    fine = m.noise(154, (.045, 1, 1), 4, dist=.30)
    pores = m.noise(800, (.042, 1, 1), 3, dist=.31)
    seed = m.noise(5., d=5, kind='World')
    v = m.add(m.mul(.46, g), m.add(m.mul(.35, fine), m.mul(.19, pores)))
    colour = m.ramp(v, (.33, (.024, .012, .008)), (.51, (.084, .043, .021)),
                    (.67, (.155, .087, .050)))
    rough = m.add(.292, m.mul(.214, fine))
    broken = m.noise(83, (.42, 1., 1.), 5, 'World', .62)
    tide = m.noise(24., (1, 1.25, 1), 5, 'World', .54)
    rag = m.add(m.mul(.021, m.sub(tide, .5)), m.mul(.0022, m.sub(pores, .5)))

    def pool(cx, cy, rx, ry):
        dx, dy = m.mul(m.sub(x, cx), 1/rx), m.mul(m.sub(y, cy), 1/ry)
        return m.mul(ry, m.sub(m.mt('SQRT', m.add(m.mul(dx, dx), m.mul(dy, dy))), 1.))

    p0 = on_roll(-68, -23, 0)
    r0 = pool(p0.x, p0.y, .100, .051)
    for a, b, rx, ry in [(20, -41, .040, .022), (1, 33, .072, .048),
                         (57, 69, .123, .037), (-140, -93, .021, .012),
                         (-39, -76, .009, .006), (-18, -72, .004, .003)]:
        p = on_roll(a, b, 0)
        r0 = m.mt('SMOOTH_MIN', r0, pool(p.x, p.y, rx, ry), min(.013, ry*.67))
    r = m.add(r0, rag)
    weight = m.step(broken, .28, .68, .19, 1.)
    bloom = m.mul(m.step(r, -.002, .001, 1., 0.), m.step(seed, .31, .72, .13, .45))
    chalk = m.mul(m.step(m.mt('ABSOLUTE', r), .0001, .0026, 1., 0.), weight)
    eddy = m.add(r, m.add(.0058, m.mul(m.sub(tide, .5), .021)))
    line = m.step(m.mt('ABSOLUTE', eddy), .0002, .0017, .61, 0.)
    stain = m.add(chalk, m.mul(line, weight))
    colour = m.mix(bloom, colour, (.121, .073, .042))
    colour = m.mix(m.mul(.87, stain), colour, (.255, .166, .092))
    dark = m.step(m.mt('ABSOLUTE', m.sub(r, .0016)), .0001, .0012, .55, 0.)
    colour = m.mix(m.mul(weight, dark), colour, (.020, .009, .005))
    rough = m.add(rough, m.add(m.mul(stain, .23), m.mul(bloom, .33)))
    h = m.add(fine, m.add(m.mul(.58, pores), m.mul(.23, stain)))
    mat = m.out(m.bsdf(colour, rough, m.bump(h, .38, .00045), .33))
    for ob in S.objects:
        if ob.name == '窗下旧案':
            ob.data.materials[0] = mat


last_night()


def fallen():
    # Turn and cup each blade, then find its lowest rib before laying it down.
    m = M('昨夜的梨花')
    u, v, _ = m.xyz('UV')
    tissue = m.noise(170, (.26, 1., 1.), 3, 'UV', dist=.25)
    colour = m.mix(m.step(u, .01, .57), (.31, .176, .058), (.71, .65, .50))
    rib=m.mt('ABSOLUTE',m.mt('SINE',m.add(m.mul(19.6,v),m.mul(1.2,u))))
    veins=m.mul(m.step(rib,.0,.26,1.,0.),m.step(u,.14,.92,.43,.025))
    colour = m.mix(m.add(veins,m.step(tissue,.42,.74,0.,.17)),colour,(.38,.29,.153))
    mat = m.out(m.mixsh(.28, m.bsdf(colour, .62, m.bump(m.add(tissue,veins), .17, .00006), .17),
                        m.n('BsdfTranslucent', {'Color':colour}).outputs[0]))
    u, v = np.meshgrid(np.linspace(0, 1, 33), np.linspace(-1, 1, 19), indexing='ij')
    for i, (x,y,ang,L,W,curl) in enumerate([
            (-93,-67,.44,16,6.6, 2.9), (-58,-56,2.1,13.8,5.3,-2.2),
            (-46,-86,4.5,11.7,5.8, 3.5), (-2,-43,-.9,14.1,5.2,1.6),
            (98,64,-2.3,13.,6.,1.3), (147,67,2.67,13.5,5.,-1.4),
            (-162,29,1.77,14.3,5.2,1.65)]):
        w = (.075+sin(PI*u**(1.27+.18*cos(3*i)))**.50)*(.54+.68*u)
        w *= 1+.10*v*sin(3*u+i)+.042*sin(13*u+2*i)
        a = (u-.5)*L-.72*w*v**2+.39*w*cos(13*v+2*i)*u**3
        b = W*w*v + .76*sin(u*4.1+i)
        h = (curl*(w*v)**2*.54 + 1.1*(u-.5)**2 + curl*.6*u**5 +
             .61*sin(u*3+i)*v*w+.16*w*sin(9*v+u*3)+.17*v*u)
        h += .45*sin(u*3.4+i)*w*v*v+.77*sin(i*4.1+.2)*w*v
        if i in (1,4):
            h += 1.42*w*(1-abs(v)**.72)
            b *= .82
        h -= h.min()-.012
        pos = np.array(on_roll(x,y,0)) + .001*np.stack(
            (a*cos(ang)-b*sin(ang), a*sin(ang)+b*cos(ang), h), -1)
        gridmesh(pos, mat, np.stack((u, v*.5+.5), -1), name='留在案上的梨瓣')


fallen()

# One branch, actually between the sun and the paper. Draw the principal
# forks in projection, then grow the fruiting spurs and leaves in 3D.
def tree():
    twig = plain('梨枝', (.033,.022,.012), (.091,.064,.036), 42)
    green = plain('新叶', (.045,.068,.025), (.15,.18,.069), 87)
    white = plain('残花', (.51,.44,.31), (.74,.68,.56), 103)
    wood_b, flower_b, leaf_b = Bag(), Bag(), Bag()
    rng = np.random.default_rng(50047)
    root = link(bpy.data.objects.new('隔纸一枝梨', None))
    root.location = Vector((1.12,0,1.94))-SUN*.64

    def grow(p, d, length, radius, level):
        d = Vector(d).normalized()
        line = [p]
        for j in range(9):
            d = (d + Vector(rng.normal(0,.15,3)*(.91,.55,1.))).normalized()
            line.append(line[-1] + d*length/9)
        wood_b.tube(line, np.linspace(radius, radius*.26, 10), 7)
        for j in range(2, 10):
            if level < 2 and rng.random() < (.58 if level == 0 else .46):
                grow(line[j], d*.51+Vector(rng.normal(0,.75,3)*[1,.6,1]),
                     length*rng.uniform(.24,.47), radius*.43, level+1)
            if level and rng.random()<.61:
                where = line[j]
                axis = Vector(rng.normal(0,1,3)).normalized()
                ray = axis.orthogonal().normalized()
                for k in range(int(rng.integers(1,4))):
                    a = k*2.40+rng.normal(0,.33)
                    along = (ray*cos(a)+axis.cross(ray)*sin(a)+axis*.48).normalized()
                    base = where + along*rng.uniform(.005,.013)
                    wood_b.tube([where,base], .00054, 4)
                    side = along.cross(axis).normalized()
                    if rng.random()<.61:
                        L = rng.uniform(.025,.057)
                        forw = np.linspace(0.,1,10)[:,None,None]
                        v = np.array([-1,0,1])[None,:,None]
                        leaf_b.grid(np.array(base)+L*(forw*np.array(along)+
                            .235*v*sin(PI*forw)**.82*np.array(side)+
                            (.09*sin(forw*PI)+.043*v*v)*np.array(axis)-
                            .21*forw**2*np.array([0,0,1])))
                    else:
                        u = side
                        v = along.cross(side)
                        L = rng.uniform(.011,.017)
                        for h in range(5):
                            q = h*TAU/5+rng.normal(0,.08)
                            a1, a2 = u*cos(q)+v*sin(q), v*cos(q)-u*sin(q)
                            flower_b.add([base+L*(a1*s+a2*sw+along*(.42*s*s))
                                for s,sw in [(0,0),(.28,.22),(.65,.36),(.94,.26),(1,0),
                                              (.92,-.28),(.68,-.37),(.28,-.22)]],
                                         [tuple(range(8))])

    grow(Vector((0.,0.,.145)), (-1.,.05,-.26), 1.64, .016, 0)
    grow(Vector((-.15,-.08,.395)), (-1.,.13,-.21), 1.46, .011, 0)
    grow(Vector((-2.25,.12,-.34)), (1.,-.05,.44), .85, .009, 0)

    # A lower spur is much closer to the paper, with a shorter penumbra.
    # Its blossoms are seen between, rather than behind, the mullions.
    def project(x,z,d):
        return np.array(Vector((x,0,z))-SUN*d-root.location)
    def fork(pts,r0,r1):
        path=work['path']([project(*p) for p in pts],5)
        wood_b.tube(path,np.linspace(r0,r1,len(path)),7)
    fork([(1.12,2.085,.64),(.845,1.86,.48),(.603,1.735,.34),
          (.46,1.563,.26),(.322,1.516,.237),(.227,1.435,.211),
          (.164,1.426,.194),(.115,1.375,.193)],.010,.0012)
    fork([(.46,1.563,.26),(.32,1.616,.26),(.263,1.686,.271),
          (.201,1.716,.285)],.004,.001)
    fork([(.322,1.516,.237),(.306,1.438,.24),(.268,1.368,.247),
          (.251,1.314,.254)],.0036,.0012)
    fork([(.115,1.375,.193),(.125,1.367,.193),(.132,1.36,.19)],.0013,.00068)
    fork([(.164,1.426,.194),(.14,1.46,.193),(.131,1.476,.20)],.0014,.00084)
    for x,z,d,angles0 in [(.115,1.375,.193,[.07,1.74]),(.164,1.426,.194,[1.82,2.7,-.82]),
                    (.227,1.435,.211,[-1.69,1.01]),(.322,1.516,.237,[.84,2.64,-.61]),
                    (.251,1.314,.254,[-.71,-1.63]),(.263,1.686,.271,[.57,-1.62,2.83]),
                    (.46,1.563,.26,[.47,-1.37]),(.201,1.716,.285,[.13,2.37,-2.41]),
                    (.132,1.36,.19,[-1.68]),(.131,1.476,.2,[1.71,.73])]:
        for k,ang in enumerate(angles0):
            stem=project(x,z,d)
            sx,sz=x+.017*cos(ang),z+.017*sin(ang)
            c=project(sx,sz,d+rng.uniform(-.01,.012))
            wood_b.tube([stem,c],np.array([.00088,.00051]),5)
            if k==0 or (k==2 and z>1.48):
                L=rng.uniform(.0125,.0164)
                for j in range(5):
                    th=j*TAU/5+ang+rng.normal(0,.081)
                    blade=Vector((cos(th),.11,sin(th)))
                    side=Vector((-sin(th),.04,cos(th)))
                    blossom=[c+L*np.array(blade*a+side*b) for a,b in
                            ((0,0),(.35,.18),(.68,.35),(.95,.23),(1,0),
                             (.91,-.31),(.58,-.32),(.26,-.18))]
                    flower_b.add(blossom,[tuple(range(8))])
            else:
                L=rng.uniform(.029,.055)
                u=np.linspace(0.,1.,10)[:,None]
                v=np.array([-1.,0.,1.])[None,:]
                across=L*.24*v*sin(PI*u)**.83
                blade=np.stack((L*u*cos(ang)-across*sin(ang),
                                -.008*sin(PI*u)+.0024*v*v,
                                L*u*sin(ang)+across*cos(ang)-.012*u**2),-1)
                leaf_b.grid(c+blade)
    for b, mat in ((wood_b,twig),(flower_b,white),(leaf_b,green)):
        o = b.done(mat,True,mat.name)
        o.parent=root
    return root


PEAR = tree()

# All direct light casting the coin goes through the opening. A cool,
# broad sky reflection and a low return from the room fill the black hair.
sun = light('SUN', (0,-2,3), None, 8., (1.,.648,.335), .011, '初日')
sun.rotation_euler = SUN.to_track_quat('-Z','Y').to_euler()
sky = light('AREA', (.3,.045,1.39), (.3,1.,1.39), 4.3, (.40,.65,1.), 1.28,
            '晓色', shape='RECTANGLE',size_y=.85)
rim = light('AREA', (-.72,.59,1.69), tuple(HIT), 1.23, (1.,.80,.56), .69,
            '墙上回光',shape='RECTANGLE',size_y=.40)
ceiling = light('AREA', (.03,1.68,2.12), (0,.48,.83), 2.35, (.51,.72,1.),
                1.6,'室内散光')
for panel in (sky,rim,ceiling):
    panel.visible_camera=False
world((.33,.44,.60),(.50,.56,.61),.39)

# Same small cone as c20, centred on the direct sun. It models the warm
# penumbra in the mist. Its foot and the shadow on the silk stay fixed.
cone = light('SPOT', H+SUN*.040, HIT, 13., (1.,.65,.31), .006, '同一枚光',
             spot_size=.060, spot_blend=.36)
# Constrain the extra soft return to the silk and its tie. The desk is
# already receiving all direct sunlight that physically clears the roll.
bundle=bpy.data.collections.new('包首与青丝')
for ob in S.objects:
    if ob.parent == roll:
        bundle.objects.link(ob)
cone.light_linking.receiver_collection=bundle
return_light = light('POINT', on_roll(0,-16,78), None, .0058,(1.,.625,.33),
                     .016, '包首返照')

# Small-angle scattering in the damask under the hair. Keep the woven
# pattern, and let most of the energy still come from the direct light.
def silk_scatter():
    mat=work['silk']
    m=M.__new__(M)
    m.m,m.N,m.L,m._p=mat,mat.node_tree.nodes,mat.node_tree.links,{}
    # Limit the return to a disc of fibres on the upper surface. Continuing
    # the light vector through the core would also light the underside.
    foot=strand(-2.,.3)+Vector((-.0015,.0029,0.))
    r=m.n('VectorMath',{0:m.co('World'),1:foot},operation='DISTANCE').outputs['Value']
    f=m.step(r,.012,.019,.385,0.)
    bs=next(node for node in m.N if node.type=='BSDF_PRINCIPLED')
    col=bs.inputs['Base Color'].links[0].from_socket
    m.put(bs.inputs['Emission Color'],m.mix(1.,col,(1.,.69,.34),'MULTIPLY'))
    m.put(bs.inputs['Emission Strength'],f)
    mat.cycles.emission_sampling='NONE'


silk_scatter()

# A narrow return from the pale silk at the crossing. A cylindrical hair
# reflects it even on the side in shade. Keep the diffuse shadow intact.
glints = bpy.data.collections.new('丝与绦')
for ob in S.objects:
    if ob.parent == roll and ob.name.startswith(('一缕','松丝','风过','同心','束画','线头')):
        glints.objects.link(ob)
for name, p, aim, watts, hue, w, h, spread in [
        ('绢上金光', (26,-78,151),(-2,-3,57),.00142,(1.,.57,.29),.019,.053,17.),
        ('发上窗色', (-9,-136,247),(-25,-5,53),.00365,(.54,.73,1.),.048,.139,41.)]:
    lamp=light('AREA',on_roll(*p),on_roll(*aim),watts,hue,w,name,shape='RECTANGLE',
               size_y=h,spread=math.radians(spread))
    lamp.visible_camera=lamp.visible_diffuse=False
    lamp.light_linking.receiver_collection=glints
hair = work['black'].node_tree
for node in hair.nodes:
    if node.type == 'VALTORGB':
        for el in node.color_ramp.elements:
            r,g,b,_ = el.color
            el.color = (r*1.68, g*1.13, b*.89, 1.)

# Thin sunlit vapour outside. Only camera rays see the bright bank,
# so it cannot illuminate the wood twice or swallow the pear shadow.
def morning():
    m=M('雾里天光')
    x,y,z=m.xyz('World')
    air=m.noise(.86,(.46,.58,1.7),4,'World',.37)
    high=m.step(z,.2,3.6)
    grad=m.add(m.mul(high,.71),m.mul(air,.29))
    hue=m.mix(grad,(1.,.54,.205),(1.,.87,.606))
    glow=m.add(m.mul(grad,2.8),1.32)
    mat=m.out(m.n('Emission',{0:hue,1:glow}).outputs[0])
    mat.cycles.emission_sampling='NONE'
    mist=mesh([(-15,-3,-6),(15,-3,-6),(15,-3,11),(-15,-3,11)],
              [(0,1,2,3)],mat,name='远雾')
    mist.visible_glossy=mist.visible_diffuse=mist.visible_shadow=False
    mist.visible_transmission=False
morning()


def air_only(ob):
    ob.visible_shadow=ob.visible_glossy=ob.visible_diffuse=False
    ob.visible_transmission=False
    ob.visible_volume_scatter=False


def shaft():
    """Optically thin single scattering. Trace the chord through a slightly
    divergent pencil of light as in c02, with soft fades at both ends."""
    a=SUN.cross(Vector((0,0,1))).normalized()
    b=a.cross(SUN).normalized()
    m=M('初阳 · 光中尘')
    inc=m.n('NewGeometry').outputs['Incoming']
    p=m.n('VectorMath',{0:m.co('World'),1:H},operation='SUBTRACT').outputs[0]
    arm=m.n('VectorMath',{0:inc,1:SUN},operation='CROSS_PRODUCT').outputs[0]
    perp=m.n('VectorMath',{0:arm},operation='NORMALIZE').outputs[0]
    offset=m.n('VectorMath',{0:p,1:perp},operation='DOT_PRODUCT').outputs['Value']
    d=m.mul(offset,offset)
    core=m.mt('EXPONENT',m.mul(d,-7210.))
    air=m.mt('EXPONENT',m.mul(d,-2000.))
    chord=m.add(m.mul(.8,core),m.mul(.2,air))
    q=m.n('VectorMath',{0:p,1:SUN},operation='DOT_PRODUCT').outputs['Value']
    depth=m.mul(m.step(q,.0,.068),m.step(q,LEN-.045,LEN+.01,1.,0.))
    variation=m.noise(10.,d=4,kind='World')
    power=m.mul(m.mul(chord,depth),m.add(.008,m.mul(variation,.035)))
    add=m.n('Emission',{0:(1.,.785,.52),1:power}).outputs[0]
    mat=m.out(m.n('AddShader',{0:m.n('BsdfTransparent').outputs[0],1:add}).outputs[0])
    mat.cycles.emission_sampling='NONE'
    az=np.linspace(0.,TAU,48,endpoint=False)[:,None,None]
    t=np.linspace(.002,LEN,9)[None,:,None]
    # Oblique section of the round puncture, expanded by the angular sun.
    rad=.041+.006*t
    shape=cos(az)*np.array(a)+sin(az)*np.array(b)
    cloud=Bag()
    cloud.grid(np.array(H)+t*np.array(SUN)+shape*rad,True)
    air_only(cloud.done(mat,True,'晨光'))
    m=M('游尘')
    variance=m.n('ObjectInfo').outputs['Random']
    col=m.mix(variance,(1.,.74,.48),(1.,.88,.66))
    # Keep the closest specks translucent in the bright approach. A larger,
    # dimmer footprint also avoids a single white sample winking on and off.
    distance=m.n('CameraData').outputs['View Distance']
    strength=m.mul(m.add(.48,m.mul(variance,1.87)),m.step(distance,.045,.46,.38,1.))
    sh=m.n('Emission',{0:col,1:strength}).outputs[0]
    dust=m.out(sh)
    dust.cycles.emission_sampling='NONE'
    bag=Bag()
    bag.lathe([(0,-.86),(.78,-.44),(1.,.05),(.69,.44),(0,.79)],(0,0,0),6)
    seed=bag.done(dust,True,'尘种')
    seed.hide_render=True
    count=258
    rng=np.random.default_rng(7353)
    parts=[link(bpy.data.objects.new('微末',seed.data)) for i in range(count)]
    for ob in parts:
        air_only(ob)
    start=rng.uniform([.009,-.025,-.021],[LEN-.01,.025,.021],(count,3))
    phase=rng.uniform(0.,TAU,(count,3))
    v=rng.uniform([-.003,-.0055,-.001],[.004,.005,.002],(count,3))
    size=rng.uniform(.00021,.00074,count)
    scale=np.stack((SUN,a,b))

    def drift(t):
        r=start+(t-3.55)*v+np.sin(t*.83+phase)*[.003,.002,.0022]
        pos=np.array(H)+r@scale
        ratio=np.hypot(r[:,1],r[:,2]/SUN.y)
        k=ss(.024,.009,ratio)*ss(.0,.04,r[:,0])*ss(LEN,LEN-.037,r[:,0])
        sz=size*(.82+.22*sin(phase[:,0]+t*1.41))*k
        for ob,p,q in zip(parts,pos,sz):
            ob.location=p
            ob.scale=(max(q,.000001),)*3
    return drift


drift=shaft()


# Camera marks refer to the height in the frame, not the height of the
# lens. Keep the attitude independent of the rapid change of subject scale.
# t, azimuth, elevation, gate width via lens, f-stop
angles = [
    (-.5,15.3,-51.,58.,9.), (0.,14.5,-49.5,59.,9.),
    (.95,12.8,-46.,63.,9.), (1.85,10.3,-42.2,71.,9.),
    (2.56,6.7,-36.,73.,11.), (2.94,4.8,-31.2,63.,8.),
    (3.59,1.4,-22.6,36.,5.5), (4.33,-2.5,-12.9,25.6,5.8),
    (4.78,-4.1,-6.9,25.,6.7), (5.48,-1.5,2.1,32.5,7.8),
    (6.02,1.7,8.8,41.,16.), (6.6,5.25,14.7,38.,23.), (7.,6.1,17.,36.,19.)]


def axes(yaw, pitch):
    a,b = np.radians([yaw, pitch])
    d = Vector((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    right = Vector((-cos(a),-sin(a),0))
    return d, right, right.cross(d).normalized()


# Climb onto the silk. The first focus lies on a petal, the second on
# individual strands, the third at the upper crossing of the red thread.
# time, target on the tabletop frame, reach, downward shift, focus xyz
near = [
    (-.5,-115,-67,3,.337,0, -109,-74,1),
    (0.,-90,-57,13,.319,0, -92,-66,1),
    (.55,-66,-41,19,.291,0, -56,-55,2),
    (1.16,-41,-14,43,.252,0, -35,1,58),
    (1.80,-19,-5,54,.214,0, -21,-1,57),
    (2.35,-7,-3,56,.191,0, -1,-3,60.5),
    (2.62,-3,-2,56,.201,.002, 0,-3,60.5),
    (2.95,-1,-2,54,.27,.019, 0,-3,60),
    (3.31,9,-1,54,.438,.075, 0,-3,58),
    (3.75,27,-1,54,.732,.148, 12,-4,54),
    (4.26,36,0,54,1.072,.227, 20,-3,54),
    (4.52,35,0,54,1.137,.273, 20,-3,54),
    (4.90,37,0,54,1.022,.353, 20,-3,54),
    (5.32,38,0,54,.634,.49, 20,-3,54)]
# Last approach. Frame position of the tear in fractions of the film gate.
# time, axial distance, horizontal and vertical offsets of hole, focus
far = [(4.14,1.424,-.058,.258,1.15), (4.55,1.408,-.067,.227,1.24),
       (4.88,1.299,-.056,.151,1.29), (5.35,.846,-.028,.046,.851),
       (5.74,.381,-.041,.013,.384), (6.02,.158,-.063,.004,.158),
       (6.23,.074,-.044,0,.074), (6.43,.008,0,0,.022),
       (6.65,-.063,0,0,.071), (6.98,-.15,0,0,.15)]


def pose(t):
    yaw, pitch, lens, stop = map(float, rail(t,angles))
    d, right, up = axes(yaw,pitch)
    x,y,z,reach,shift,fx,fy,fz = map(float, rail(t,near))
    eye = on_roll(x,y,z)-reach*d+up*(reach*20.25/lens*shift)
    focus = (on_roll(fx,fy,fz)-eye).dot(d)
    dist, dx, dy, f2 = map(float, rail(t, far))
    through = H - dist*(d+right*(dx*36/lens)+up*(dy*20.25/lens))
    a = e5(4.38,5.08,t)
    eye = eye.lerp(through, a)
    focus = (1-a)*focus+a*f2
    return (t,*eye,*(eye+d),lens,focus,stop)


K = [pose(f/FPS) for f in range(-6,N+8)]
cam = camera(K, N, sm=.098, shutter=.32)
cam.data.dof.aperture_blades=9
cam.data.clip_start=.00055
S.cycles.diffuse_bounces = 1
S.cycles.glossy_bounces = 2
S.cycles.transmission_bounces = 2


def setup(f):
    start = time.perf_counter()
    t = f/FPS
    PEAR.rotation_euler = (.003*sin(t*1.32), .006*sin(t*1.16+.44)+.0016*sin(t*2.1),
                           .004*sin(t*.86))
    work['draught'](t*.47)
    work['breathe'](t*.47)
    drift(t)
    S.render.motion_blur_shutter=.32-.205*e(5.45,6.06,t)
    print('setup', f, '%.5fs'%(time.perf_counter()-start), flush=True)


if __name__ == '__main__':
    print('geometry',sum(len(m.vertices) for m in bpy.data.meshes),'mesh vertices,',
          sum(len(d.points) for d in bpy.data.hair_curves),'curve keys', flush=True)
    run(setup, expo=.85, glare=.155, bounces=3, clamp=2.8)
