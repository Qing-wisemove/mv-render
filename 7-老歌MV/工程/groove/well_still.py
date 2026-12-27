# -*- coding: utf-8 -*-
"""Push the window open and look down: a round tenement, floor under floor, every household cooking on the gallery.
The rings of light are the grooves of the record.  --look then / now  (now: dark, snow, one window still lit - it was lit the first time too)"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
exec(open(os.path.join(HERE, 'relief_still.py'), encoding='utf-8').read().split('# ---------- the food street ----------')[0])       # materials, box / cyl / ball / steam / flush
NOW = A.look == 'now'; MORPH = A.look == 'morph'; WEB = A.look == 'web'; BLOOM = A.look == 'bloom'; tau = math.tau; q = np.random.default_rng(11); BOX.clear(); LINES.clear()

def paint(name, col, rough=.75, var=.35, scale=1.6, metal=0., snow=0.):
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .65; L.new(g.outputs['Position'], n.inputs[0]); r_ = N.new('ShaderNodeValToRGB'); r_.color_ramp.elements[0].position = .32; r_.color_ramp.elements[1].position = .68; r_.color_ramp.elements[0].color = (*[c*(1-var) for c in col], 1); r_.color_ramp.elements[1].color = (*[min(1, c*(1+var*.5)) for c in col], 1); L.new(n.outputs[0], r_.inputs[0]); out = r_.outputs[0]
    if snow:
        s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['True Normal'], s.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.use_clamp = True; L.new(s.outputs[2], k.inputs[0]); k.inputs[1].default_value = 3.2*snow; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(n.outputs[0], a.inputs[0]); a.inputs[1].default_value = 3.; a.inputs[2].default_value = -3.45; L.new(a.outputs[0], k.inputs[2]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(k.outputs[0], x.inputs[0]); L.new(out, x.inputs[6]); x.inputs[7].default_value = (.72, .78, .86, 1); out = x.outputs[2]
    L.new(out, b.inputs['Base Color']); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .25; u.inputs['Distance'].default_value = .02; L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); return m
sn = 1. if NOW else 0.
MAT['chrome'] = paint('chrome', (.72, .70, .67), .20, .05, 4, 1.); MAT.update(wall=paint('wall', (.42, .36, .27)), dado=paint('dado', (.05, .17, .15)), slab=paint('slab', (.25, .22, .19), .8, .45, 2.4, 0, sn), rail=paint('rail', (.045, .13, .12), .5, .3, 6, .2, sn), wood=paint('wood', (.15, .055, .025), .6, .4, 5, 0, sn*.8), iron=paint('iron', (.035, .034, .035), .45, .3, 8, .6, sn), clay=paint('clay', (.36, .13, .06), .8, .3, 6, 0, sn), leaf=paint('leaf', (.035, .12, .025), .6, .5, 9, 0, sn*.8), enamel=paint('enamel', (.62, .60, .54), .3, .1, 4, 0, sn), white=paint('white', (.70, .67, .60), .85, .12, 3), c1=paint('c1', (.50, .035, .03), .9, .2, 3), c2=paint('c2', (.06, .14, .36), .9, .2, 3), c3=paint('c3', (.62, .36, .08), .9, .2, 3), c4=paint('c4', (.55, .20, .26), .9, .2, 3), c5=paint('c5', (.12, .30, .24), .9, .2, 3), yard=paint('yard', (.17, .145, .12), .7, .4, 1.2, 0, sn), fire=glow('fire', (1, .26, .05), 14), lamp=glow('lamp', (1, .60, .26), 34), winw=glow('winw', (1, .56, .22), 5.), wind=glow('wind', (1, .46, .14), 2.2), desk=glow('desk', (1, .66, .32), 11), glassd=paint('glassd', (.012, .016, .022), .12, .1))
CL = ['c1', 'c2', 'c3', 'c4', 'c5', 'white', 'white']
NF, FH, NB = 13, 3.0, 22
def RAD(f): return 11.2-5.4*(f/(NF-1))**.85            # the well narrows, so every gallery stays visible from above
def ringgrid(mat, r0, r1, z0, z1, n=264):
    a = np.linspace(0, tau, n); P = np.stack([np.stack([r*np.sin(a), r*np.cos(a), 0*a+z], -1) for r, z in ((r0, z0), (r1, z1))]); e.grid(mat, P, MAT[mat])
def bay(f, j): R = RAD(f); return frame(R, (j+.5)/NB*tau*R, f*FH)          # x along the gallery, y away from the well, z up from the gallery floor
SP = (4, 3)                                            # the window that is always lit: fifth floor from the top
LAMPS = []
for f in range(NF):
    NOW = A.look == 'now' or (WEB and f < 8)              # the thread has already asked on these floors
    R = RAD(f); z = -f*FH; D_ = 1.9; w = tau*(R+D_)/NB; wi = tau*R/NB; ringgrid('slab', R-.06, R+D_+.1, z, z); ringgrid('slab', R-.06, R-.06, z, z-.24); ringgrid('wall', R+D_, R+D_, z+1.15, z+FH-.1); ringgrid('dado', R+D_, R+D_, z, z+1.15); ringgrid('wall', R-.06, R+D_, z-.24, z-.24)
    a = np.linspace(0, tau, 193)
    for h, r_, m in ((1.06, .038, 'rail'), (.56, .014, 'rail'), (.10, .018, 'rail')):
        P = np.stack([R*np.sin(a), R*np.cos(a), 0*a+z+h], -1); T = np.stack([np.cos(a), -np.sin(a), 0*a], -1); c = np.arange(8)/8*tau; V = P[:, None]+r_*(np.cos(c)[None, :, None]*np.stack([np.sin(a), np.cos(a), 0*a], -1)[:, None]+np.sin(c)[None, :, None]*np.array([0, 0, 1.])); V = np.concatenate([V, V[:, :1]], 1); e.grid('rail', V, MAT[m])
    for i in range(NB*(9 if f < 7 else 6)): M = frame(R, i/(NB*(9 if f < 7 else 6))*tau*R, f*FH); box(M, 'rail', (0, 0, .56), (.022, .022, .98))
    for j in range(NB):
        M = bay(f, j); me = (f, j) == SP; W2 = w*.98; lit = (not NOW and q.random() < .80) or me; box(M, 'wall', (-W2/2, D_-.10, FH/2-.12), (.20, .24, FH-.24)); box(M, 'slab', (wi/2, .02, FH/2-.12), (.16, .16, FH-.24))
        dx, wx = -W2*.25, W2*.20                       # door and window
        op = not NOW and q.random() < .38; box(M, 'wood', (dx, D_-.04, 1.02), (.92, .08, 2.08)); box(M, 'wind' if op else 'wood', (dx, D_-.09, 1.0), (.78, .03, 1.94))
        if op: box(M, 'wood', (dx-.40, D_-.45, 1.0), (.05, .74, 1.92), rz=.25)
        else: box(M, 'enamel', (dx+.26, D_-.13, 1.0), (.05, .05, .05))
        box(M, 'wood', (wx, D_-.05, 1.62), (1.26, .10, 1.24)); box(M, 'desk' if me else ('winw' if q.random() < .5 else 'wind') if lit else 'glassd', (wx, D_-.105, 1.62), (1.10, .02, 1.08)); [box(M, 'wood', (wx+k, D_-.125, 1.62), (.045, .03, 1.10)) for k in (-.27, 0, .27)]; box(M, 'wood', (wx, D_-.125, 1.80), (1.10, .03, .04)); box(M, 'slab', (wx, D_-.18, .97), (1.40, .24, .07))
        if me: LAMPS.append((at_ := (M[:3, :3]@np.array([wx, D_-.55, 1.5])+M[:3, 3]), (240 if NOW else 40), (1, .62, .28)))
        k = q.random()                                 # what each family keeps on the gallery
        if k < .62:                                    # the stove, the wok, the supper
            sx = wx+q.uniform(-.2, .2); box(M, 'enamel' if q.random() < .4 else 'iron', (sx, 1.30, .38), (1.05, .52, .76)); cyl(M, 'iron', (sx-.22, 1.28, .76), (sx-.22, 1.28, .80), .20, n=20)
            if not NOW: cyl(M, 'fire', (sx-.22, 1.28, .80), (sx-.22, 1.28, .815), .17, n=20); LAMPS.append((M[:3, :3]@np.array([sx-.22, 1.0, 1.05])+M[:3, 3], 13, (1, .28, .06)))
            cyl(M, 'iron', (sx-.22, 1.28, .83), (sx-.22, 1.28, .97), .13, .30, 24); cyl(M, 'c3' if q.random() < .5 else 'leaf', (sx-.22, 1.28, .925), (sx-.22, 1.28, .935), .25, n=20) if not NOW else None; cyl(M, 'wood', (sx-.02, 1.10, .95), (sx+.25, .86, 1.05), .018, n=8); cyl(M, 'enamel', (sx+.28, 1.30, .76), (sx+.28, 1.30, .98), .13, .14, 20); cyl(M, 'enamel', (sx+.28, 1.30, .98), (sx+.28, 1.30, 1.02), .15, .05, 20); [cyl(M, 'white', (sx+.10+.02*i, 1.12, .76+.035*i), (sx+.10+.02*i, 1.12, .79+.035*i), .05, .09, 14) for i in range(3)]
            if not NOW and q.random() < .42: G_ = M[:3, :3]@np.array([sx-.22, 1.0, 1.2])+M[:3, 3]; LAMPS.append(('steam', G_, q.uniform(1.1, 2.0)))
        if not NOW and q.random() < .62: x = dx+.62; cyl(M, 'iron', (x, D_-.02, 2.30), (x, D_-.40, 2.36), .012, n=6); cyl(M, 'enamel', (x, D_-.40, 2.33), (x, D_-.40, 2.27), .05, .20, 18); ball(M, 'lamp', (x, D_-.40, 2.22), .055); LAMPS.append((M[:3, :3]@np.array([x, D_-.62, 2.05])+M[:3, 3], 17*q.uniform(.5, 1.6), (1, .50, .17)))
        if not NOW:                                    # a bead of light on every span of the rail: the glowing groove
            for u in (-.25, .25): cyl(M, 'iron', (u*wi*2*.5, -.13, 1.02), (u*wi*2*.5, -.13, 1.10), .012, n=5); ball(M, 'lamp', (u*wi*2*.5, -.13, .97), .040, n=8)
        k = q.random()
        if k < .40:                                    # pots of plants along the rail
            for i in range(int(q.integers(2, 5))): x = q.uniform(-wi*.42, wi*.42); r_ = q.uniform(.09, .15); cyl(M, 'clay', (x, .24, 0), (x, .24, r_*1.8), r_*.75, r_, 14); [ball(M, 'leaf', (x+q.normal(0, r_*.6), .22+q.normal(0, r_*.5), r_*1.9+q.uniform(.02, r_*2.0)), r_*q.uniform(.5, .9), q.uniform(.5, 1.), 7) for _ in range(7)]
        elif k < .66 and not NOW:                      # a quilt over the rail
            x = q.uniform(-.3, .3); ww = q.uniform(1.0, 1.5); c = CL[int(q.integers(0, 7))]; c2 = CL[int(q.integers(0, 7))]; box(M, c, (x, -.050, .72), (ww, .035, .74)); box(M, c, (x, .050, .78), (ww, .035, .60)); box(M, c, (x, 0, 1.105), (ww, .13, .035)); [box(M, c2, (x+o*ww*.30, -.070, .72), (ww*.10, .012, .74)) for o in (-1, 0, 1)]
        if q.random() < .22: x = q.uniform(-.5, .5); cyl(M, 'wood', (x, .75, .42), (x, .75, .46), .17, n=16); [cyl(M, 'wood', (x+.1*u, .75+.1*v, .42), (x+.14*u, .75+.14*v, 0), .014, n=5) for u in (-1, 1) for v in (-1, 1)]
        if q.random() < .07: x = q.uniform(-.6, .6); cyl(M, CL[int(q.integers(0, 5))], (x, .55, 0), (x, .55, .13), .22, .27, 22)
        if q.random() < .30: box(M, 'wood', (-W2*.02, D_-.35, .30), (.5, .42, .6)); box(M, CL[int(q.integers(0, 7))], (-W2*.02, D_-.35, .63), (.42, .34, .07))
NOW = A.look in ('now', 'web')
def cloth(P, u, v, w, h, m, sway):                     # a hanging sheet with folds; P hook point, u along the line
    a, b = np.meshgrid(np.linspace(0, 1, 15), np.linspace(0, 1, 9)); n = np.array([-u[1], u[0], 0]); X = P+(a[..., None]-.5)*w*u-np.array([0, 0, 1.])*(b*h)[..., None]+n*((np.sin(a*9+sway)*.045+np.sin(a*4+sway*2)*.05+.16*np.sin(sway))*b)[..., None]; e.grid('cloth', X, MAT[m])
for f, a0, off in ((1, .55, 5.6), (4, 1.30, 5.6), (7, .30, 4.4)):      # washing lines cross the well near its edge, never through the middle
    R = RAD(f)-.05; u = np.array([math.cos(a0), math.sin(a0), 0]); n = np.array([-u[1], u[0], 0]); hl = math.sqrt(max(.1, R*R-off*off)); z = -f*FH+1.9; I = np.eye(4); p0, p1 = n*off-u*hl+[0, 0, z], n*off+u*hl+[0, 0, z]; P = wire(I, p0, p1, .35, .010, [.05, .05, .05])
    if not NOW:
        s = -hl+.8
        while s < hl-.7:
            w = q.uniform(.45, 1.3); t = (s+w/2+hl)/(2*hl); pt = p0*(1-t)+p1*t-[0, 0, .35*4*t*(1-t)]
            if q.random() < .86: cloth(pt, u, None, w, q.uniform(.6, 1.35), ['white', 'white', 'c2', 'white', 'c1'][int(q.integers(0, 5))], q.uniform(0, 6))
            s += w+q.uniform(.05, .22)
NOW = A.look == 'now'
# the yard at the bottom: round tables, and a round well in the very middle, where the label would be
zb = -(NF-1)*FH-3.4; Rb = RAD(NF-1); I = np.eye(4); t_ = np.linspace(0, tau, 97); g, a = np.meshgrid(np.linspace(0, Rb+2.2, 12), t_, indexing='ij'); e.grid('yard', np.stack([g*np.sin(a), g*np.cos(a), 0*g+zb], -1), MAT['yard']); ringgrid('wall', Rb+2.0, Rb+2.0, zb, zb+3.4); cyl(I, 'slab', (0, 0, zb), (0, 0, zb+.55), 1.25, 1.15, 48); cyl(I, 'glassd', (0, 0, zb+.55), (0, 0, zb+.56), .80, n=48)
for i in range(6):
    a = i/6*tau+.3; c = np.array([3.45*math.cos(a), 3.45*math.sin(a), zb]); cyl(I, 'c1' if i % 2 else 'wood', c+[0, 0, .72], c+[0, 0, .77], .78, n=36); cyl(I, 'iron', c, c+[0, 0, .72], .06); [cyl(I, 'wood', c+[1.12*math.cos(b), 1.12*math.sin(b), .42], c+[1.12*math.cos(b), 1.12*math.sin(b), .46], .19, n=16) for b in np.arange(6)/6*tau+i]
    if not NOW: [cyl(I, 'white', c+[.42*math.cos(b), .42*math.sin(b), .77], c+[.42*math.cos(b), .42*math.sin(b), .82], .08, .15, 18) for b in np.arange(5)/5*tau]; cyl(I, 'c3', c+[0, 0, .77], c+[0, 0, .86], .14, .24, 20); LAMPS.append((c+[0, 0, 2.4], 75, (1, .56, .22))); ball(I, 'lamp', c+[0, 0, 2.6], .10); LAMPS.append(('steam', c+[0, 0, 1.2], 1.6))
flush(.008)

if not NOW:                                            # heat climbs toward the open window
    me = MAT['steam']; em = next(n for n in me.node_tree.nodes if n.type == 'EMISSION'); em.inputs[0].default_value = (1, .60, .30, 1); em.inputs[1].default_value = .22; CAMP = np.array([0, -1.6, 5.2])
    for L in [x for x in LAMPS if isinstance(x[0], str)]:
        p = np.array(L[1]); inw = -p*[1, 1, 0]; inw /= np.linalg.norm(inw)+1e-6
        for h in (.4, 1.3):
            c = p+[0, 0, h]+inw*(.25+.32*h); d = CAMP-c; d /= np.linalg.norm(d); u = np.cross(d, [0, 1, .1]); u /= np.linalg.norm(u); v = np.cross(d, u); s = L[2]*(.34+.26*h); m_ = D.meshes.new('pf'); m_.from_pydata([tuple(c+(x*u+y*v)*s) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); uv = m_.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); m_.materials.append(me); o = D.objects.new('pf', m_); S.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False
for L in LAMPS:
    if not isinstance(L[0], str): l = e.light('POINT', tuple(L[0]), (0, 0, 0), L[1], L[2], .12); l.visible_glossy = False
# the window we lean out of: one blue pane swings open beside us, a pot on the sill
CP = np.array([-.35, -1.75, 5.2] if not NOW else [-.35, -1.75, 5.2]); TG = np.array([0, .35, -30.])
fw = (TG-CP)/np.linalg.norm(TG-CP); rt = np.cross(fw, [0, 1, 0]); rt /= np.linalg.norm(rt); upv = np.cross(rt, fw); W3 = lambda x, y, z: CP+rt*x+upv*y+fw*z
bl = D.materials.new('pane'); bl.use_nodes = True; N_, L_ = bl.node_tree.nodes, bl.node_tree.links; N_.remove(N_['Principled BSDF']); tr = N_.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.10, .30, .95, 1); gs = N_.new('ShaderNodeBsdfGlossy'); gs.inputs[0].default_value = (.5, .7, 1, 1); gs.inputs[1].default_value = .04; em = N_.new('ShaderNodeEmission'); em.inputs[0].default_value = (.02, .10, .55, 1); em.inputs[1].default_value = .16 if not NOW else .03; mx = N_.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .10; ad = N_.new('ShaderNodeAddShader'); L_.new(tr.outputs[0], mx.inputs[1]); L_.new(gs.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], ad.inputs[0]); L_.new(em.outputs[0], ad.inputs[1]); L_.new(ad.outputs[0], N_['Material Output'].inputs[0])
def bar(p, q_, r_, m): cyl(np.eye(4), m, p, q_, r_, n=4)
xa, xb, za, zb_ = -1.02, -1.30, 1.05, 2.0; ya, yb = -.95, .62
c4 = [W3(xa, ya, za), W3(xa, yb, za), W3(xb, yb, zb_), W3(xb, ya, zb_)]; m_ = D.meshes.new('pane'); m_.from_pydata([tuple(p) for p in c4], [], [(0, 1, 2, 3)]); m_.materials.append(bl); o = D.objects.new('pane', m_); S.collection.objects.link(o); o.visible_shadow = False
BOX.clear(); LINES.clear(); not MORPH and [bar(c4[i], c4[(i+1) % 4], .034, 'wood') for i in range(4)]; not MORPH and bar((c4[0]+c4[1])/2, (c4[2]+c4[3])/2, .020, 'wood'); flush(0)
if MORPH: [D.objects.remove(o) for o in list(S.objects) if o.name.startswith('pane')]
# the arm of the record player and the pole out of the window are the same line in the picture
D0 = 11.5; NEED = math.radians(62); cx, cy = CP[0]*(1-D0/40.), CP[1]*(1-D0/40.); zc = CP[2]-D0+.03; hd = np.array([cx+5.0*math.sin(NEED), cy+5.0*math.cos(NEED), zc]); out_ = np.array([math.sin(NEED+.55), math.cos(NEED+.55), 0])
if not MORPH:
    BOX.clear(); p0 = hd+[0, 0, 1.15]; t1 = next(t for t in np.arange(0, 12, .05) if np.hypot(*(p0+out_*t)[:2]) > RAD(2)+.6); p1 = p0+out_*t1; I = np.eye(4); cyl(I, 'c3' if not NOW else 'wood', p1, p0, .055, .035, 14); [cyl(I, 'wood', p0+(p1-p0)*k-out_*.02, p0+(p1-p0)*k+out_*.02, .055, n=14) for k in (.16, .33, .5, .67, .84)]; cyl(I, 'iron', p0+out_*.05, p0+out_*.05-[0, 0, .30], .010, n=6); ball(I, 'lamp' if not NOW else 'glassd', p0-out_*.10-[0, 0, .10], .15); flush(.004)
    if not NOW and not WEB and not BLOOM:
        e.light('POINT', tuple(p0-[0, 0, .75]), (0, 0, 0), 60, (1, .56, .22), .1)
        for k, w, h, m in ((1.0, .95, .85, 'white'), (2.05, .8, 1.0, 'c2'), (3.0, .75, .7, 'white'), (3.85, .6, .9, 'c1')): cloth(p0+out_*k, out_, None, w, h, m, k*2.3)


SILK = np.array([.80, .88, 1.])
if WEB:                                                # longing: one thread, from my pole to every door, until it holds the whole house
    I = np.eye(4); aw = (SP[1]+.5)/NB*tau; zw = -3*FH+1.06; Rw = RAD(3)-.04; hub = np.array([5.9*math.sin(aw), 5.9*math.cos(aw), zw-.25]); ns = 46; an = np.arange(ns)/ns*tau+.03; rim = np.stack([Rw*np.sin(an), Rw*np.cos(an), 0*an+zw], 1); u = np.linspace(0, 1, 33)[:, None]
    for i in range(ns): P = hub*(1-u)+rim[i]*u; P[:, 2] -= .16*4*(u*(1-u))[:, 0]; e.curves('silk', P[None], np.full((1, 33), .0062), np.broadcast_to(SILK*.75, (1, 33, 3)), ml)
    turns = 30; m = turns*ns*6; w = np.linspace(0, 1, m+1); g_ = .055+.90*w**.86; ang = w*turns*ns; i0 = np.floor(ang).astype(int); fr_ = ang-i0; a_, b_ = rim[i0 % ns], rim[(i0+1) % ns]; far = a_*(1-fr_[:, None])+b_*fr_[:, None]; sag = 1-.030*np.sin(fr_*math.pi); P = hub+(far-hub)*(g_*sag)[:, None]; P[:, 2] -= .16*4*g_*(1-g_)+.02*np.sin(fr_*math.pi); keep = 1.
    near = np.exp(-((g_-.06)/.22)**2)[:, None]; e.curves('silk', P[None], np.full((1, m+1), .0052), ((SILK*(.34+.25*np.sin(ang*.7+np.sin(ang*.13)*4)[:, None]**2)+np.array([1., .62, .26])*near*1.5))[None], ml)
    q2 = np.random.default_rng(3); ix = q2.choice(m, 2600, replace=False); ds = q2.uniform(.010, .026, 2600); e.curls('dew', P[ix]-[0, 0, .01], ds, SILK*q2.uniform(.4, 2.6, 2600)[:, None]+near[ix]*np.array([3, 1.7, .6]), ds*.8, ml, 5, (.3, .8))
    tip = p0-out_*.10-[0, 0, .10]; P2 = tip*(1-u)+hub*u; P2[:, 2] -= .5*4*(u*(1-u))[:, 0]; e.curves('silk', P2[None], np.full((1, 33), .012), np.broadcast_to(np.array([1.6, 1.15, .7]), (1, 33, 3)), ml)
    for f in range(8):                                 # the rails it has passed keep a silver line
        a = np.linspace(0, tau, 361); R = RAD(f)-.045; e.curves('silk', np.stack([R*np.sin(a), R*np.cos(a), 0*a-f*FH+1.10], -1)[None], np.full((1, 361), .010), np.broadcast_to(SILK*(.42 if f != 4 else .5), (1, 361, 3)), ml)
if BLOOM:                                              # that year: every floor holds an umbrella out into the well, and the house opens like a flower
    cols = [(.16, .008, .014), (.34, .014, .018), (.62, .035, .025), (.90, .14, .035), (1., .46, .10)]
    for f in range(NF):
        R = RAD(f); x_ = f/(NF-1)*(len(cols)-1); i = min(int(x_), len(cols)-2); c = np.array(cols[i])*(1-x_+i)+np.array(cols[i+1])*(x_-i)
        mu = [D.materials.new('umb') for _ in range(3)]
        for t_, m_ in enumerate(mu): cc = np.clip(c*[1, .82, 1.12][t_], 0, 1); m_.use_nodes = True; b = m_.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*(cc*.75), 1); b.inputs['Roughness'].default_value = .55; b.inputs['Emission Color'].default_value = (*cc, 1); b.inputs['Emission Strength'].default_value = .035+.60*(f/(NF-1))**2.2; b.inputs['Coat Weight'].default_value = .5; b.inputs['Coat Roughness'].default_value = .25
        op_ = 1.-.55*max(0, (3-f)/3)                    # the upper floors are still opening
        for j in range(NB):
            for row in range(1):
                Mu = frame(R, (j+.5*(f % 2)+.5*row)/NB*tau*R, f*FH); ru = math.pi*R/NB*(1.16-.18*row)*(.45+.55*op_); hh = ru*(.36+.9*(1-op_)); tl = rad_ = math.radians(24+q.uniform(-6, 6)-8*row); n8 = 8; tt = np.linspace(0, tau, n8*8+1); rr = np.linspace(0, 1, 11); G_, T_ = np.meshgrid(rr, tt, indexing='ij'); lob = 1-.075*np.sin(np.mod(T_*n8/tau, 1)*math.pi)*G_; xx = ru*G_*lob*np.sin(T_+j); yy = ru*G_*lob*np.cos(T_+j); zz = hh*(1-G_**1.7)-.05*ru*np.sin(np.mod(T_*n8/tau, 1)*math.pi)*G_; P = np.stack([xx, yy, zz], -1); ca, sa = math.cos(tl), math.sin(tl); P = np.stack([P[..., 0], P[..., 1]*ca-P[..., 2]*sa, P[..., 1]*sa+P[..., 2]*ca], -1)+np.array([0, -ru*(.62+.85*row), 1.55-.55*row]); e.grid('umb', P@Mu[:3, :3].T+Mu[:3, 3], mu[(j+row) % 3])
                rb = P[:, ::8]*1.; rb = np.swapaxes(rb, 0, 1)+[0, 0, .012]; e.curves('rib', rb@Mu[:3, :3].T+Mu[:3, 3], np.full(rb.shape[:2], .0075), np.broadcast_to(np.array([1., .55, .20])*(.16+.9*(f/(NF-1))**1.5), rb.shape), ml); pt = np.array([[0, -ru*(.62+.85*row)-hh*sa, 1.55-.55*row+hh*ca]]); cyl(np.eye(4), 'c3', (pt@Mu[:3, :3].T+Mu[:3, 3])[0], (pt@Mu[:3, :3].T+Mu[:3, 3])[0]+[0, 0, .16], .025, .012, 8)
    BOX.pop('x', 0); flush(0)
n = (1500 if not WEB else 160) if not NOW else 7000                          # sparks from the stoves / snow
P = np.stack([q.uniform(-10, 10, n), q.uniform(-10, 10, n), q.uniform(-34, 3.2, n)], 1); k = np.hypot(P[:, 0], P[:, 1]) < 10-.13*np.abs(P[:, 2]); P = P[k & (np.linalg.norm(P-CP, axis=1) > 1.6)]; n = len(P); d = np.linalg.norm(P-CP, axis=1); sz = q.uniform(.008, .020, n)*(1+.05*d); e.curls('air', P, sz, (GOLD*q.uniform(.5, 5, n)[:, None]) if not NOW else ASH*q.uniform(.35, 1.2, n)[:, None], sz*(.22 if not NOW else .42), ml, 7, (.8, 3.))
if MORPH:                                              # the needle draws the building out of the record; seen from here no ring moves, it only sinks
    def grow(x, y): a = np.mod(np.arctan2(x, y)-NEED, tau); a = tau-a; return sm(0., math.radians(105), a)*sm(math.radians(238), math.radians(196), a), a       # angle since the needle passed
    def warp(P):
        P = np.array(P, float); d = CP[2]-P[:, 2]; g, a = grow(P[:, 0], P[:, 1]); d1 = d*g+(D0+.10)*(1-g); k = np.where(d > 1.0, d1/np.maximum(d, 1.), 1.); o_ = P.copy(); o_[:, 0] = CP[0]+(P[:, 0]-CP[0])*k; o_[:, 1] = CP[1]+(P[:, 1]-CP[1])*k; o_[:, 2] = np.where(d > 1., CP[2]-d1, P[:, 2]); return o_
    for o in list(S.objects):
        if o.type == 'MESH':
            me = o.data
            for md in list(o.modifiers): o.modifiers.remove(md)
            c = np.empty(len(me.vertices)*3, np.float32); me.vertices.foreach_get('co', c); me.vertices.foreach_set('co', warp(c.reshape(-1, 3)).astype(np.float32).ravel()); me.update()
        elif o.type == 'LIGHT': p = np.array(o.location[:]); g, _ = grow(p[:1], p[1:2]); o.location = warp(p[None])[0]; o.data.energy *= float(g[0])**1.5+1e-4
    # what has not been played yet is still black vinyl
    vin = vinyl('rec', .010, .24, .13, .9); nr, na = 260, 1440; R_, T_ = np.meshgrid(np.linspace(.0, 14, nr), np.linspace(0, tau, na+1), indexing='ij'); X, Y = R_*np.sin(T_), R_*np.cos(T_); g, a = grow(X, Y); jag = .16*(e.noise(np.stack([R_*2.2, T_*3, 0*R_], -1), 1.)-.5); ok = (a+jag > math.radians(224)) | (a < .010); idx = np.arange(nr*(na+1)).reshape(nr, na+1); q4 = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1); kf = ok[:-1, :-1] & ok[1:, 1:]; e.add_mesh('rec', np.stack([X+cx, Y+cy, 0*X+zc], -1).reshape(-1, 3), q4[kf], vin)
    rr = np.linspace(1.3, 13, 200); w_ = np.stack([cx+rr*math.sin(NEED), cy+rr*math.cos(NEED), 0*rr+zc+.03], -1); kk = np.exp(-((rr-5.0)/2.2)**2); e.curves('edge', w_[None], (.012+.030*kk)[None], ((.6+15*kk)[:, None]*np.array([1, .50, .14]))[None], ml)
    # the arm: from outside the picture to the groove
    BOX.clear(); LINES.clear(); t = np.linspace(0, 1, 60)[:, None]; path = hd+[0, 0, 1.15]+out_*(t*11)+np.array([0, 0, .5])*t; [cyl(np.eye(4), 'chrome', path[i], path[i+1], .13, n=20) for i in range(59)]; Mh = np.eye(4); Mh[:3, 0] = np.cross(out_, [0, 0, 1.]); Mh[:3, 1] = out_; Mh[:3, 3] = hd; box(Mh, 'chrome', (0, .10, .95), (.72, 1.7, .20)); box(Mh, 'dark', (0, 0, .62), (.56, 1.1, .50)); box(Mh, 'sign', (0, -.52, .55), (.40, .05, .10)); cyl(Mh, 'metal', (0, -.30, .40), (0, -.12, .02), .05, .015, 10); flush(.03); e.light('POINT', tuple(hd+[0, 0, .22]), (0, 0, 0), 160, (1, .46, .13), .10); nn = 1500; age = q.random(nn)**1.6; an_ = NEED+age*1.1; ra = 5+q.normal(0, .25+1.6*age, nn); P = np.stack([cx+ra*np.sin(an_), cy+ra*np.cos(an_), zc+.05+1.6*age*q.random(nn)], 1); f = np.exp(-age/.2)[:, None]; e.curls('spark', P, q.uniform(.012, .034, nn), f*np.array([7, 3, .8])+(1-f)*GOLD*.9, q.uniform(.003, .007, nn), ml, 7, (.8, 3.))
    for az, el, w, c, sz in ((104, 9.5, 2600, (.55, .70, 1), 1.5), (163, 8.5, 1500, (.62, .76, 1), 1.0), (80, 7.0, 700, (1, .62, .30), .8)): p = np.array([cx+13*math.sin(math.radians(az)), cy+13*math.cos(math.radians(az)), zc+el]); l = e.light('AREA', tuple(p), (cx, cy, zc), w, c, sz); only = D.collections.new('rec_only'); [only.objects.link(o) for o in S.objects if o.name.startswith(('rec', 'chrome', 'dark', 'sign'))]; l.light_linking.receiver_collection = only
e.light('AREA', (0, 0, 16), (0, 0, 0), (620 if not BLOOM else 330), (.24, .42, 1) if not NOW else (.50, .66, 1), 14).visible_glossy = False
e.world((.016, .034, .095) if not NOW else (.012, .020, .042), .40); cam = common.camera(tuple(CP), tuple(TG), 19, 4., tuple(W3(0, 0, 22))); e.bloom(.24, .55, 1.6); S.cycles.max_bounces = 7; S.cycles.transparent_max_bounces = 40; S.cycles.sample_clamp_indirect = 3; print('LAMPS', len(LAMPS)); e.shoot(S, A, .50 if not NOW else .55)
