# -*- coding: utf-8 -*-
"""The round tenement, shared by every shot that shows it. Call bpy.ops.wm.read_factory_settings(use_empty=True) first, then
    import house; H = house.build('then')            # 'then' = supper time that year, 'now' = tonight, dark, snow on everything
Units are metres. The well is centred on the z axis, floor f (0 = top) has its gallery at z = -3 f, 22 bays per floor, bay j is centred at angle (j+.5)/22 turn, clockwise from +y.
    YOU = (3, 14): your window, narrow pane left, wide pane right.   ME = (3, 3): my window, exactly opposite.   The bamboo pole leaves my gallery, its lamp hangs over the well.
What a shot may use:
    H.light(fn, t)            fn(f, j) -> 0..1.3 brightness of that household (windows, lamps, stove, rail bulbs); flicker is added.  Call it every frame.
    H.you(left, right, light) opening of your two panes in degrees (outward), brightness of the lamp inside your room (0 = dark room, the panes then mirror the well)
    H.pole(yaw, on, reach)    swing the pole around its foot (degrees), lamp brightness 0..1.3, reach 0..1 (0 = pulled in).  returns the lamp position
    H.tip()  H.you_centre  H.you_normal  H.me_eye    world positions / directions as numpy arrays
    H.objects                 every object of the building (for warping, hiding)
"""
import bpy, math, numpy as np, eng as e
from mathutils import Matrix, Vector
D = bpy.data; tau = math.tau; NF, FH, NB, DEPTH = 13, 3.0, 22, 1.9; YOU, ME = (3, 14), (3, 3)
NEED, ZC, RN = math.radians(70), -9.1, 6.2; OUT = NEED-.62        # where the stylus stands on the flat record; the pole lies in exactly the same place
P0 = np.array([RN*math.sin(NEED), RN*math.cos(NEED), ZC+1.15]); ODIR = np.array([math.sin(OUT), math.cos(OUT), 0.])
def RAD(f): return 11.2-5.4*(f/(NF-1))**.85
def frame(R, a): u = np.array([math.sin(a), math.cos(a), 0]); M = np.eye(4); M[:3, 0] = [math.cos(a), -math.sin(a), 0]; M[:3, 1] = u; M[:3, 3] = u*R; return M     # x to the right when you look outward, y outward
def bay_frame(f, j): M = frame(RAD(f), (j+.5)/NB*tau); M[2, 3] = -f*FH; return M
CV = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); CF = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])

def paint(name, col, rough=.75, var=.35, scale=1.6, metal=0., snow=0.):
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .65; L.new(g.outputs['Position'], n.inputs[0]); r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[1].position = .68; r.color_ramp.elements[0].color = (*[c*(1-var) for c in col], 1); r.color_ramp.elements[1].color = (*[min(1, c*(1+var*.5)) for c in col], 1); L.new(n.outputs[0], r.inputs[0]); out = r.outputs[0]
    # rain streaks and grime that run down
    mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3.5, 3.5, .35); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.4; n2.inputs['Detail'].default_value = 5; L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], n2.inputs[0]); r2 = N.new('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = .38; r2.color_ramp.elements[0].color = (.42, .40, .37, 1); r2.color_ramp.elements[1].position = .62; r2.color_ramp.elements[1].color = (1, 1, 1, 1); L.new(n2.outputs[0], r2.inputs[0]); mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = .75; L.new(out, mu.inputs[6]); L.new(r2.outputs[0], mu.inputs[7]); out = mu.outputs[2]
    if snow:
        s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['True Normal'], s.inputs[0]); k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY_ADD'; k.use_clamp = True; L.new(s.outputs[2], k.inputs[0]); k.inputs[1].default_value = 3.2*snow; a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(n.outputs[0], a.inputs[0]); a.inputs[1].default_value = 4.; a.inputs[2].default_value = -4.2; L.new(a.outputs[0], k.inputs[2]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(k.outputs[0], x.inputs[0]); L.new(out, x.inputs[6]); x.inputs[7].default_value = (.66, .72, .80, 1); out = x.outputs[2]
    L.new(out, b.inputs['Base Color']); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = .28; u.inputs['Distance'].default_value = .02; L.new(n.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); return m
def glow(name, col, k):                                # brightness follows the object colour, so every household has its own dimmer
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.03, .03, .035, 1); b.inputs['Roughness'].default_value = .25; b.inputs['Emission Color'].default_value = (*col, 1); o = N.new('ShaderNodeObjectInfo'); s = N.new('ShaderNodeSeparateColor'); L.new(o.outputs['Color'], s.inputs[0]); x = N.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; x.inputs[1].default_value = k; L.new(s.outputs[0], x.inputs[0]); L.new(x.outputs[0], b.inputs['Emission Strength']); return m
def glass(name='pane_you', refl=.16):
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (.82, .88, .90, 1); g = N.new('ShaderNodeBsdfGlossy'); g.inputs[0].default_value = (.95, .97, 1, 1); g.inputs[1].default_value = .012; f = N.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.5; a = N.new('ShaderNodeMath'); a.operation = 'ADD'; a.use_clamp = True; a.inputs[1].default_value = refl-.04; L.new(f.outputs[0], a.inputs[0]); x = N.new('ShaderNodeMixShader'); L.new(a.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(g.outputs[0], x.inputs[2]); L.new(x.outputs[0], N['Material Output'].inputs[0]); return m

class Bag:
    """collects simple shapes per material and turns them into one mesh object"""
    def __init__(s): s.b = {}
    def put(s, mat, V, F): s.b.setdefault(mat, []).append((np.asarray(V, float), np.asarray(F)))
    def box(s, M, mat, c, size, rx=0., ry=0., rz=0.):
        V = CV*np.array(size, float)
        for a, ax in ((rx, 'X'), (ry, 'Y'), (rz, 'Z')):
            if a: V = V@np.array(Matrix.Rotation(a, 3, ax)).T
        s.put(mat, (V+np.array(c, float))@M[:3, :3].T+M[:3, 3], CF)
    def cyl(s, M, mat, a, b, r0, r1=None, n=12):
        a, b = np.array(a, float), np.array(b, float); q = np.array(Vector(b-a).to_track_quat('Z', 'Y').to_matrix()); t = np.arange(n)/n*tau; ring = np.stack([np.cos(t), np.sin(t), 0*t], 1)@q.T; r1 = r0 if r1 is None else r1; V = np.concatenate([a+ring*r0, b+ring*r1, [a], [b]])@M[:3, :3].T+M[:3, 3]; i = np.arange(n); j = (i+1) % n; s.put(mat, V, np.concatenate([np.stack([i, j, j+n, i+n], 1), np.stack([j, i, 0*i+2*n, 0*i+2*n], 1), np.stack([i+n, j+n, 0*i+2*n+1, 0*i+2*n+1], 1)]))
    def ball(s, M, mat, c, rad, sq=1., n=10):
        t, p = np.meshgrid(np.arange(n)/n*tau, np.linspace(0, math.pi, 7)); V = np.stack([np.cos(t)*np.sin(p), np.sin(t)*np.sin(p), np.cos(p)*sq], -1).reshape(-1, 3)*rad+np.array(c, float); s.put(mat, V@M[:3, :3].T+M[:3, 3], [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(6) for j in range(n)])
    def grid(s, mat, P): a, b = P.shape[:2]; i = np.arange(a*b).reshape(a, b); s.put(mat, P.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4))
    def flush(s, name, MAT, bevel=0., parent=None):
        VV, FF, MI, o, k = [], [], [], 0, 0; me = D.meshes.new(name)
        for mat, L in s.b.items():
            me.materials.append(MAT[mat])
            for V, F in L: VV.append(V); FF += [tuple(dict.fromkeys(f)) for f in (F+o).tolist()]; MI += [k]*len(F); o += len(V)
            k += 1
        if not VV: return None
        me.from_pydata(np.concatenate(VV).tolist(), [], FF); me.polygons.foreach_set('material_index', np.array(MI, np.int32)); ob = D.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); ob.parent = parent
        if bevel: b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'; bpy.context.view_layer.update(); n = D.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); ob.modifiers.clear(); ob.data = n
        s.b = {}; return ob

def cloth(B, mat, P, u, w, h, seed, stripe=None):      # a sheet hanging from P along u, soft folds
    a, b = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 15)); n = np.array([-u[1], u[0], 0]); q = np.random.default_rng(seed); f = (np.sin(a*q.uniform(7, 12)+seed)*.05+np.sin(a*q.uniform(17, 25)+b*2+seed*2)*.02+q.uniform(-.12, .12)*b)*(.25+.75*b); X = P+(a[..., None]-.5)*w*u*(1-.05*b[..., None])-np.array([0, 0, 1.])*(b*h+.02*np.sin(a*9+seed)*b)[..., None]+n*f[..., None]; B.grid(mat, X)

class House: pass
def build(year='then', seed=11, people_things=True):
    now = year == 'now'; sn = 1. if now else 0.; q = np.random.default_rng(seed); H = House(); H.bay = {}; H.year = year; B = Bag(); S = bpy.context.scene; before = set(D.objects)
    P = lambda n, c, *a: paint(n, c, *a); M = dict(wall=P('wall', (.42, .36, .27)), dado=P('dado', (.05, .17, .15)), slab=P('slab', (.27, .235, .195), .8, .45, 2.4, 0, sn), rail=P('rail', (.045, .13, .12), .5, .3, 6, .2, sn), wood=P('wood', (.15, .055, .025), .6, .4, 5, 0, sn*.7), iron=P('iron', (.035, .034, .035), .45, .3, 8, .6, sn), clay=P('clay', (.36, .13, .06), .8, .3, 6, 0, sn), leaf=P('leaf', (.035, .12, .025), .6, .5, 9, 0, sn*.8), enamel=P('enamel', (.62, .60, .54), .3, .1, 4, 0, sn), white=P('white', (.70, .67, .60), .85, .12, 3), c1=P('c1', (.50, .035, .03), .9, .2, 3), c2=P('c2', (.06, .14, .36), .9, .2, 3), c3=P('c3', (.62, .36, .08), .9, .2, 3), c4=P('c4', (.55, .20, .26), .9, .2, 3), c5=P('c5', (.12, .30, .24), .9, .2, 3), coal=P('coal', (.02, .019, .018), .9, .3, 9), yard=P('yard', (.17, .145, .12), .7, .4, 1.2, 0, sn), dark=P('dark', (.010, .013, .018), .10, .1), bamboo=P('bamboo', (.55, .40, .14), .5, .25, 7, 0, sn*.6), snow=P('snow', (.72, .78, .86), .85, .06, 5), room=P('room', (.50, .40, .27), .9, .2, 2))
    M.update(fire=glow('fire', (1, .26, .05), 13), bulbA=glow('bulbA', (1, .60, .26), 30), bulbB=glow('bulbB', (1, .74, .46), 24), bulbC=glow('bulbC', (1, .46, .15), 30), winA=glow('winA', (1, .52, .20), 1.7), winB=glow('winB', (1, .42, .12), 1.0), winC=glow('winC', (1, .64, .34), 1.4), tipm=glow('tipm', (1, .60, .26), 42), roomlamp=glow('roomlamp', (1, .66, .32), 26), glass=glass()); H.mats = M
    BULB = ['bulbA', 'bulbA', 'bulbB', 'bulbC']; CL = ['c1', 'c2', 'c3', 'c4', 'c5', 'white', 'white']
    def lamp(p, energy, col, size=.12): l = D.lights.new('hl', 'POINT'); l.energy = energy; l.color = col; l.shadow_soft_size = size; o = D.objects.new('hl', l); S.collection.objects.link(o); o.location = p; o.visible_camera = False; o.visible_glossy = False; return o
    def arc(mat, r0, r1, z0, z1, a0, a1, n=8): a = np.linspace(a0, a1, n+1); B.grid(mat, np.stack([np.stack([r*np.sin(a), r*np.cos(a), 0*a+z], -1) for r, z in ((r0, z0), (r1, z1))]))
    for f in range(NF):
        R = RAD(f); z = -f*FH; w = tau*(R+DEPTH)/NB; wi = tau*R/NB
        for a, b, c, d, m in ((R-.06, R+DEPTH+.1, z, z, 'slab'), (R-.06, R-.06, z, z-.24, 'slab'), (R-.06, R+DEPTH, z-.24, z-.24, 'wall')): arc(m, a, b, c, d, 0, tau, 264)
        a = np.linspace(0, tau, 265)
        for h, r_, sag in ((1.06, .038, 0), (.56, .014, 0), (.10, .018, 0)):
            c = np.linspace(0, tau, 9); er = np.stack([np.sin(a), np.cos(a), 0*a], -1); B.grid('rail', er[:, None]*R+np.array([0, 0, z+h])+r_*(np.cos(c)[None, :, None]*er[:, None]+np.sin(c)[None, :, None]*np.array([0, 0, 1.])))
        nb = NB*(9 if f < 7 else 6)
        for i in range(nb): B.box(frame(R, i/nb*tau), 'rail', (0, 0, z+.56), (.022, .022, .98))
        if now:                                        # snow lies on the rail, broken on the lee side, and drifts on the gallery
            for i in range(NB*3):
                a0, a1 = i/(NB*3)*tau, (i+q.uniform(.6, 1.0))/(NB*3)*tau; am = (a0+a1)/2
                if q.random() < .55+.35*math.sin(am+1.2): t_ = np.linspace(a0, a1, 15); c = np.linspace(0, math.pi, 7); hh = .030+.028*np.sin(np.linspace(0, math.pi, 15))+q.uniform(0, .012, 15); er = np.stack([np.sin(t_), np.cos(t_), 0*t_], -1); B.grid('snow', er[:, None]*(R+.052*np.cos(c)[None, :, None])+np.array([0, 0, z+1.085])+np.sin(c)[None, :, None]*hh[:, None, None]*np.array([0, 0, 1.]))
            g, t_ = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, tau, 441), indexing='ij'); er = np.stack([np.sin(t_), np.cos(t_), 0*t_], -1); hh = (.10*(1-g)**1.5+.02)*(.35+1.1*e.noise(np.stack([er[..., 0]*R, er[..., 1]*R, 0*t_+f*3], -1), .9)); edge = np.sin(np.clip(g*6, 0, 1)*math.pi/2); B.grid('snow', er*(R+.01+g*(.55+.55*e.noise(np.stack([er[..., 0]*R, er[..., 1]*R, 0*t_+f*7], -1), .5)))[..., None]+np.stack([0*g, 0*g, z+.004+hh*edge*(1-g)**.4], -1))
        B.flush('ring%d' % f, M)
        for j in range(NB):
            Mb = bay_frame(f, j); me = (f, j) == YOU; mine = (f, j) == ME; W2 = w*.98; G = Bag(); L = []; a0, a1 = j/NB*tau, (j+1)/NB*tau; qb = np.random.default_rng(seed*1000+f*50+j)
            if not me: arc('wall', R+DEPTH, R+DEPTH, z+1.15, z+FH-.1, a0, a1); arc('dado', R+DEPTH, R+DEPTH, z, z+1.15, a0, a1)
            B.box(Mb, 'wall', (-W2/2, DEPTH-.10, FH/2-.12), (.20, .24, FH-.24)); B.box(Mb, 'slab', (wi/2, .02, FH/2-.12), (.15, .15, FH-.24))
            flip = 1 if qb.random() < .62 else -1; dx, wx = -W2*.25*flip, W2*.20*flip
            if me: _your_window(H, B, Mb, W2, M, lamp); H.bay[(f, j)] = dict(L=[], G=None); B.flush('you_bay', M); continue
            op = not now and qb.random() < .34; B.box(Mb, 'wood', (dx, DEPTH-.04, 1.02), (.92, .08, 2.08)); (G if op else B).box(Mb, 'winB' if op else ('wood' if qb.random() < .7 else 'c5'), (dx, DEPTH-.09, 1.0), (.78, .03, 1.94))
            if op: B.box(Mb, 'wood', (dx-.40*flip, DEPTH-.45, 1.0), (.05, .74, 1.92), rz=.25*flip)
            else: B.box(Mb, 'enamel', (dx+.26*flip, DEPTH-.12, 1.0), (.05, .05, .05))
            ww = qb.uniform(1.0, 1.35); hh = qb.uniform(.95, 1.2); wz = 1.0+hh/2+.06; B.box(Mb, 'wood', (wx, DEPTH-.05, wz), (ww+.16, .10, hh+.16)); lit = qb.random() < .80 and not mine; pane = qb.choice(['winA', 'winB', 'winC']) if lit else 'dark'; (G if lit else B).box(Mb, pane, (wx, DEPTH-.103, wz), (ww, .02, hh)); [B.box(Mb, 'wood', (wx+k*ww, DEPTH-.125, wz), (.040, .03, hh)) for k in ((-.25, 0, .25) if qb.random() < .5 else (-.17, .17))]; B.box(Mb, 'wood', (wx, DEPTH-.125, wz+hh*qb.uniform(.12, .3)), (ww, .03, .035)); B.box(Mb, 'slab', (wx, DEPTH-.18, 1.0), (ww+.3, .24, .07))
            if lit and qb.random() < .7:               # a curtain, half drawn
                k = qb.uniform(.25, .55); B.box(Mb, qb.choice(['c3', 'c4', 'white', 'c5', 'c1']), (wx-ww/2+ww*k/2, DEPTH-.117, wz), (ww*k, .010, hh))
            if qb.random() < .10: x = wx; B.box(Mb, 'iron', (x, DEPTH-.42, 2.45), (.78, .40, .50))
            k = qb.random(); sx = float(np.clip(wx+qb.uniform(-.35, .35), -W2/2+.65, W2/2-.65)); yw = qb.uniform(-.06, .06)
            if k < .58:                                # the stove, the wok, the supper
                y = qb.uniform(1.18, 1.36); B.box(Mb, qb.choice(['enamel', 'iron', 'iron', 'wood']), (sx, y, .38), (qb.uniform(.8, 1.15), .52, .76), rz=yw); s = qb.choice([-1, 1]); wk = sx+s*.22; B.cyl(Mb, 'iron', (wk, y, .76), (wk, y, .80), .20, n=18); B.cyl(Mb, 'iron', (wk, y, .83), (wk, y, .97), .13, .30, 20); B.cyl(Mb, 'wood', (wk+.2*s, y-.15, .95), (wk+.45*s, y-.40, 1.05), .018, n=6)
                if not now: G.cyl(Mb, 'fire', (wk, y, .80), (wk, y, .815), .17, n=16); L.append((lamp(tuple(Mb[:3, :3]@[wk, y-.3, 1.05]+Mb[:3, 3]), 0, (1, .32, .07)), qb.uniform(8, 17), 'fire')); B.cyl(Mb, qb.choice(['c3', 'leaf', 'c1']), (wk, y, .925), (wk, y, .935), .25, n=16)
                x = sx-s*.28; B.cyl(Mb, 'enamel', (x, y, .76), (x, y, .98), .13, .14, 16); B.cyl(Mb, 'enamel', (x, y, .98), (x, y, 1.02), .15, .05, 16); [B.cyl(Mb, 'white', (x+.3*s, y-.15, .76+.035*i), (x+.3*s, y-.15, .79+.035*i), .05, .09, 12) for i in range(int(qb.integers(0, 5)))]
                H.__dict__.setdefault('steam', []).append((Mb[:3, :3]@np.array([wk, y-.1, 1.1])+Mb[:3, 3], (f, j), float(qb.uniform(.8, 1.6))))
            elif k < .74: B.box(Mb, 'wood', (sx, 1.45, .55), (.9, .40, 1.10), rz=yw); [B.box(Mb, CL[int(qb.integers(0, 7))], (sx-.28+.28*i, 1.40, 1.10+.09), (.2, .24, .18)) for i in range(int(qb.integers(1, 4)))]
            elif k < .84: [B.cyl(Mb, 'coal', (sx-.35+.18*(i % 5), 1.62, .06+.10*(i//5)), (sx-.35+.18*(i % 5), 1.50, .06+.10*(i//5)), .055, n=10) for i in range(int(qb.integers(8, 25)))]
            if not now and qb.random() < .62: x = float(np.clip(dx+.62*flip, -W2/2+.3, W2/2-.3)); m = qb.choice(BULB); B.cyl(Mb, 'iron', (x, DEPTH-.02, 2.30), (x, DEPTH-.40, 2.36), .012, n=6); B.cyl(Mb, 'enamel', (x, DEPTH-.40, 2.33), (x, DEPTH-.40, 2.27), .05, .20, 16); G.ball(Mb, m, (x, DEPTH-.40, 2.22), .055); L.append((lamp(tuple(Mb[:3, :3]@[x, DEPTH-.62, 2.05]+Mb[:3, 3]), 0, (1, qb.uniform(.44, .60), qb.uniform(.14, .28))), qb.uniform(7, 30), 'lamp'))
            if not now:                                # rail bulbs: uneven, some dead, some missing
                for _ in range(int(qb.choice([0, 0, 1, 1, 2]))): x = qb.uniform(-wi*.45, wi*.45); zz = qb.uniform(.90, 1.0); B.cyl(Mb, 'iron', (x, -.10, zz+.05), (x, -.06, 1.06), .008, n=5); G.ball(Mb, qb.choice(BULB), (x, -.11, zz), qb.uniform(.026, .044), n=8)
            k = qb.random()
            if k < .36:
                for i in range(int(qb.integers(1, 6))): x = qb.uniform(-wi*.42, wi*.42); r_ = qb.uniform(.07, .16); y = qb.uniform(.18, .36); B.cyl(Mb, qb.choice(['clay', 'clay', 'enamel', 'iron']), (x, y, 0), (x, y, r_*1.8), r_*.75, r_, 12); [B.ball(Mb, 'leaf', (x+qb.normal(0, r_*.6), y+qb.normal(0, r_*.5), r_*1.9+qb.uniform(.02, r_*2.4)), r_*qb.uniform(.35, .8), qb.uniform(.4, 1.), 6) for _ in range(int(qb.integers(3, 9)))]
            elif k < .58 and not now: x = qb.uniform(-.3, .3); wq = qb.uniform(.9, 1.5); c = CL[int(qb.integers(0, 7))]; c2 = CL[int(qb.integers(0, 7))]; h1 = qb.uniform(.5, .8); B.box(Mb, c, (x, -.050, 1.09-h1/2), (wq, .030, h1)); B.box(Mb, c, (x, .050, 1.09-h1*.4), (wq, .030, h1*.8)); B.box(Mb, c, (x, 0, 1.105), (wq, .13, .032)); qb.random() < .6 and [B.box(Mb, c2, (x+o*wq*.30, -.067, 1.09-h1/2), (wq*.10, .012, h1)) for o in (-1, 0, 1)]
            if qb.random() < .24: x = qb.uniform(-.7, .7); y = qb.uniform(.5, .95); B.cyl(Mb, 'wood', (x, y, .42), (x, y, .46), .17, n=14); [B.cyl(Mb, 'wood', (x+.1*u, y+.1*v, .42), (x+.14*u, y+.14*v, 0), .014, n=5) for u in (-1, 1) for v in (-1, 1)]
            if qb.random() < .06: x = qb.uniform(-.6, .6); B.cyl(Mb, CL[int(qb.integers(0, 5))], (x, .6, 0), (x, .6, .13), .22, .27, 20)
            if qb.random() < .10: x = qb.uniform(-.6, .6); B.cyl(Mb, 'wood', (x, 1.72, 0), (x+.12, 1.80, 1.35), .014, n=6); B.cyl(Mb, 'c3', (x-.02, 1.70, 0), (x, 1.72, .22), .09, .03, 8)
            go = G.flush('glow_%d_%d' % (f, j), M); H.bay[(f, j)] = dict(L=L, G=go)
        B.flush('floor%d' % f, M, .008)
    # washing lines near the edge of the well, never through the middle
    for f, a0, off in ((4, 1.30, 6.0), (7, .30, 5.0)):
        R = RAD(f)-.05; u = np.array([math.cos(a0), math.sin(a0), 0]); n = np.array([-u[1], u[0], 0]); hl = math.sqrt(max(.1, R*R-off*off)); z = -f*FH+1.9; p0, p1 = n*off-u*hl+[0, 0, z], n*off+u*hl+[0, 0, z]; t = np.linspace(0, 1, 25)[:, None]; W = p0*(1-t)+p1*t; W[:, 2] -= .35*4*(t*(1-t))[:, 0]; [B.cyl(np.eye(4), 'iron', W[i], W[i+1], .009, n=5) for i in range(24)]
        if not now:
            s = -hl+.8
            while s < hl-.7:
                wd = q.uniform(.45, 1.2); k = (s+wd/2+hl)/(2*hl); pt = p0*(1-k)+p1*k-[0, 0, .35*4*k*(1-k)]
                if q.random() < .7: cloth(B, ['white', 'white', 'c2', 'white', 'c1'][int(q.integers(0, 5))], pt, u, wd, q.uniform(.6, 1.3), int(q.integers(0, 999)))
                s += wd+q.uniform(.05, .6)
    # the yard: tables where people put them, a round well in the middle where the spindle would be
    zb = -(NF-1)*FH-3.4; Rb = RAD(NF-1); I = np.eye(4); g, a = np.meshgrid(np.linspace(0, Rb+2.2, 24), np.linspace(0, tau, 97), indexing='ij'); B.grid('yard', np.stack([g*np.sin(a), g*np.cos(a), 0*g+zb], -1)); arc('wall', Rb+2.0, Rb+2.0, zb, zb+3.4, 0, tau, 96); B.cyl(I, 'slab', (0, 0, zb), (0, 0, zb+.55), 1.25, 1.15, 48); B.cyl(I, 'dark', (0, 0, zb+.55), (0, 0, zb+.56), .80, n=48); G = Bag(); L = []
    for x, y, r, c, n in ((3.1, 1.2, .78, 'wood', 5), (3.9, -1.5, .62, 'wood', 3), (.4, 3.7, .82, 'c1', 6), (-3.6, 1.9, .70, 'wood', 4), (-1.7, -3.6, .80, 'c1', 5), (-4.4, -.9, .5, 'enamel', 2)):
        c0 = np.array([x, y, zb]); B.cyl(I, c, c0+[0, 0, .72], c0+[0, 0, .77], r, n=32); B.cyl(I, 'iron', c0, c0+[0, 0, .72], .06)
        for b in np.arange(n)/n*tau+x: d = r+.35+q.uniform(-.1, .35); b += q.uniform(-.3, .3); B.cyl(I, 'wood', c0+[d*math.cos(b), d*math.sin(b), .42], c0+[d*math.cos(b), d*math.sin(b), .46], .18, n=14); B.cyl(I, 'wood', c0+[d*math.cos(b), d*math.sin(b), 0], c0+[d*math.cos(b), d*math.sin(b), .42], .05, n=8)
        if not now:
            for b in np.arange(n)/n*tau+x: d = r*.62; B.cyl(I, 'white', c0+[d*math.cos(b), d*math.sin(b), .77], c0+[d*math.cos(b), d*math.sin(b), .82], .06, .11, 14)
            B.cyl(I, q.choice(['c3', 'leaf']), c0+[0, 0, .77], c0+[0, 0, .86], .12, .20, 16)
            if q.random() < .7: G.ball(I, 'bulbA', c0+[0, 0, 2.6], .08); L.append((lamp(tuple(c0+[0, 0, 2.3]), 0, (1, .54, .21)), q.uniform(45, 95), 'lamp')); H.steam.append((c0+[0, 0, 1.0], (99, 0), 1.3))
    H.bay[(99, 0)] = dict(L=L, G=G.flush('glow_yard', M)); B.flush('yard', M, .008)
    # my gallery: the bamboo pole and its lamp
    foot = next(P0+ODIR*x for x in np.arange(0, 12, .02) if np.hypot(*(P0+ODIR*x)[:2]) > RAD(3)+.75); em = D.objects.new('pole_foot', None); S.collection.objects.link(em); em.location = foot; T = np.eye(4); T[:3, 3] = -foot; B.cyl(T, 'bamboo', foot, P0, .040, .026, 14); [B.cyl(T, 'bamboo', P0+(foot-P0)*k-ODIR*.015, P0+(foot-P0)*k+ODIR*.015, .044, n=14) for k in (.11, .23, .36, .48, .61, .74, .87)]; B.cyl(T, 'iron', P0+ODIR*.03, P0+ODIR*.03-[0, 0, .16], .006, n=6); H.pole_obj = B.flush('pole', M, .003, em); G = Bag(); G.ball(np.eye(4), 'tipm', (0, 0, 0), .075, 1.15, 20); H.tip_obj = G.flush('tip', M)
    if now: c = np.linspace(0, math.pi, 7); k = np.linspace(0, 1, 60); qn = .5+.5*np.sin(k*23)*np.sin(k*7+1); ax = (P0-foot)[None]*k[:, None]; sd = np.cross(ODIR, [0, 0, 1.]); B.grid('snow', ax[:, None]+sd*(.034*np.cos(c))[None, :, None]+np.array([0, 0, 1.])*((.03+.035*qn)[:, None]*np.sin(c)[None]+.022)[..., None]); H.pole_snow = B.flush('pole_snow', M, 0, em)
    H.foot, H.foot_obj = foot, em; H.tip_light = lamp((0, 0, 0), 0, (1, .56, .22), .09)
    My = bay_frame(*YOU); H.you_centre = My[:3, :3]@np.array([H.wx, DEPTH-.02, H.wz])+My[:3, 3]; H.you_normal = -My[:3, 1]; Mm = bay_frame(*ME); H.me_eye = Mm[:3, :3]@np.array([0, .75, 1.55])+Mm[:3, 3]; H.now = now
    def light(fn, t=0.):
        for (f, j), b in H.bay.items():
            if (f, j) == YOU: continue
            k = float(fn(f, j)); s = f*3.1+j*1.7
            if b['G']: b['G'].color = (k*(1+.04*math.sin(t*9+s)*math.sin(t*13+s*2)), 0, 0, 1); b['G'].hide_render = False
            for o, en, kind in b['L']: o.data.energy = en*k*(1+(.22 if kind == 'fire' else .03)*math.sin(t*(11 if kind == 'fire' else 7)+s*5)*math.sin(t*17+s*3))+1e-5; o.hide_render = k < .004
    def you(left=0., right=0., light_=0.):
        H.sash[0].rotation_euler.z = -math.radians(left)+H.sash0; H.sash[1].rotation_euler.z = math.radians(right)+H.sash0; H.you_glow.color = (light_, 0, 0, 1); H.you_lamp.data.energy = 210*light_+1e-5; H.you_lamp.hide_render = light_ < .003
    def pole(yaw=0., on=1., reach=1.):
        em.rotation_euler = (0, 0, math.radians(yaw)); em.location = foot+ODIR*(1-reach)*4.2; c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); d = P0-foot; p = np.array(em.location[:])+[d[0]*c-d[1]*s, d[0]*s+d[1]*c, -.24]; H.tip_obj.location = p; H.tip_obj.color = (on, 0, 0, 1); H.tip_light.location = p-[0, 0, .02]; H.tip_light.data.energy = 34*on+1e-5; H.tip_light.hide_render = on < .003; H._tip = p; return p
    H.light, H.you, H.pole, H.tip = light, you, pole, lambda: H._tip
    H.objects = [o for o in D.objects if o not in before]; light(lambda f, j: 0. if now else 1.); you(0, 0, 0); pole(0, 1. if not now else 0.); return H

def _your_window(H, B, Mb, W2, M, lamp):               # a real room behind a real window
    ww, hh, wx = 2.0, 1.45, .38; wz = .98+hh/2; H.wx, H.wz, H.ww, H.hh = wx, wz, ww, hh; x0, x1 = -W2/2-.02, W2/2+.02; l, r_ = wx-ww/2, wx+ww/2; y = DEPTH; t = .16
    for a, b, c, d, m in ((x0, l, 0, FH-.24, 'wall'), (r_, x1, 0, FH-.24, 'wall'), (l, r_, 0, wz-hh/2, 'dado'), (l, r_, wz+hh/2, FH-.24, 'wall')): B.box(Mb, m, ((a+b)/2, y+t/2, (c+d)/2), (b-a, t, d-c))
    dx = l-.62; B.box(Mb, 'wood', (dx, y-.03, 1.02), (.86, .06, 2.08)); B.box(Mb, 'c5', (dx, y-.07, 1.0), (.74, .03, 1.94)); B.box(Mb, 'enamel', (dx+.27, y-.10, 1.0), (.05, .05, .05)); B.box(Mb, 'slab', (wx, y-.10, wz-hh/2-.03), (ww+.34, .30, .07))
    for a, b, c, d in ((l-.05, l+.02, wz-hh/2-.05, wz+hh/2+.05), (r_-.02, r_+.05, wz-hh/2-.05, wz+hh/2+.05)): B.box(Mb, 'wood', ((a+b)/2, y+.02, (c+d)/2), (b-a, .20, d-c))
    for zc in (wz-hh/2-.02, wz+hh/2+.02): B.box(Mb, 'wood', (wx, y+.02, zc), (ww+.1, .20, .07))
    mull = l+ww*.34; B.box(Mb, 'wood', (mull, y+.03, wz), (.05, .10, hh))
    Y0, Y1 = y+t, y+t+2.6; B.box(Mb, 'room', (wx, Y1, 1.35), (4., .06, 2.8)); [B.box(Mb, 'room', (wx+s*2., (Y0+Y1)/2, 1.35), (.06, 2.7, 2.8)) for s in (-1, 1)]; B.box(Mb, 'wood', (wx, (Y0+Y1)/2, -.02), (4., 2.7, .06)); B.box(Mb, 'room', (wx, (Y0+Y1)/2, 2.76), (4., 2.7, .06))
    B.box(Mb, 'wood', (wx+.35, Y0+.42, .74), (1.5, .62, .05)); B.box(Mb, 'white', (wx+.25, Y0+.36, .775), (.42, .30, .012), rz=.2); B.box(Mb, 'white', (wx+.55, Y0+.44, .782), (.42, .30, .012), rz=-.35); B.cyl(Mb, 'enamel', (wx+.02, Y0+.32, .765), (wx+.02, Y0+.32, .86), .04, .045, 14)
    sh = [B.box(Mb, 'wood', (wx-1.25, Y1-.2, .5+.48*i), (1.1, .30, .04)) for i in range(4)]; qq = np.random.default_rng(2); [B.box(Mb, ['c1', 'c2', 'c5', 'white', 'c3'][int(qq.integers(0, 5))], (wx-1.72+.075*i, Y1-.2, .64+.48*k), (.055, .20, qq.uniform(.20, .30))) for k in range(3) for i in range(13) if qq.random() < .85]
    gx, gy = wx+1.0, Y1-.30                             # a guitar against the back wall: whoever lives here writes songs
    for zz, rx in ((.52, .24), (.86, .18)): B.cyl(Mb, 'c3', (gx, gy, zz), (gx, gy-.10, zz), rx, n=28)
    B.cyl(Mb, 'dark', (gx, gy-.101, .70), (gx, gy-.103, .70), .065, n=20); B.box(Mb, 'wood', (gx, gy-.09, 1.30), (.06, .04, .75)); B.box(Mb, 'wood', (gx, gy-.08, 1.74), (.09, .04, .18))
    for s, k in ((l+.12, .22), (r_-.10, .18)):          # curtains pulled aside
        a, b = np.meshgrid(np.linspace(-1, 1, 25), np.linspace(0, 1, 9)); X = np.stack([s+a*k*(.75+.25*b), Y0+.08+.035*np.sin(a*11)*(.4+.6*b), wz+hh/2+.10-b*(hh+.30)], -1); B.grid('white', X@Mb[:3, :3].T+Mb[:3, 3])
    G = Bag(); G.ball(Mb, 'roomlamp', (wx+.70, Y0+.42, 1.17), .055, 1.1, 16); H.you_glow = G.flush('you_glow', M); B.cyl(Mb, 'iron', (wx+.70, Y0+.42, .77), (wx+.70, Y0+.42, 1.12), .012, n=8); B.cyl(Mb, 'c5', (wx+.70, Y0+.42, 1.30), (wx+.70, Y0+.42, 1.14), .06, .17, 24)
    H.you_lamp = lamp(tuple(Mb[:3, :3]@np.array([wx+.70, Y0+.42, 1.10])+Mb[:3, 3]), 0, (1, .58, .25), .07); H.sash = []; a = math.atan2(Mb[1, 0], Mb[0, 0]); H.sash0 = a; S = bpy.context.scene
    for hx, sg, wd in ((l+.02, 1, ww*.34-.045), (r_-.02, -1, ww*.66-.045)):   # hinged at the outer edges, opening toward the well
        em = D.objects.new('hinge_you', None); S.collection.objects.link(em); em.location = Mb[:3, :3]@np.array([hx, y-.015, wz])+Mb[:3, 3]; em.rotation_euler = (0, 0, a); I = np.eye(4); C = Bag(); h2 = hh/2-.02; k = .042
        for c, s in (((sg*k/2, 0, 0), (k, .045, 2*h2)), ((sg*(wd-k/2), 0, 0), (k, .045, 2*h2)), ((sg*wd/2, 0, h2-k/2), (wd, .045, k)), ((sg*wd/2, 0, -h2+k/2), (wd, .045, k)), ((sg*wd/2, 0, h2*.36), (wd, .035, .026))): C.box(I, 'wood', c, s)
        C.box(I, 'enamel', (sg*(wd-k/2), -.035, -.05), (.018, .03, .12)); C.flush('sash_you', M, .004, em); C.grid('glass', np.array([[[sg*.01, 0, -h2], [sg*.01, 0, h2]], [[sg*(wd-.01), 0, -h2], [sg*(wd-.01), 0, h2]]], float)); C.flush('pane_you', M, 0, em); H.sash.append(em)

def steam_sheets(H, cam, mat, scale=1.):
    """soft steam above every wok, turned toward the camera; returns the objects"""
    out = []; cam = np.asarray(cam, float)
    for p, key, s in getattr(H, 'steam', []):
        inw = -p*[1, 1, 0]; inw = inw/(np.linalg.norm(inw)+1e-6)
        for h in (.35, 1.15):
            c = p+[0, 0, h]+inw*(.2+.3*h); d = cam-c; d /= np.linalg.norm(d); u = np.cross(d, [.02, 1, .1]); u /= np.linalg.norm(u); v = np.cross(d, u); r = s*(.38+.26*h)*scale; m = D.meshes.new('steam'); m.from_pydata([tuple(c+(x*u+y*v)*r) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [], [(0, 1, 2, 3)]); uv = m.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); m.materials.append(mat); o = D.objects.new('steam', m); bpy.context.scene.collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o['bay'] = list(key); out.append(o)
    return out
