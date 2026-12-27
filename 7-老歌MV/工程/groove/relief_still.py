# -*- coding: utf-8 -*-
"""New look: memories are reliefs of black vinyl that rise out of the record where the stylus passes.
One bright thing per picture, everything else stays in the dark.  --look street / city / empty"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np
from mathutils import Matrix, Vector
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
A, S = e.start(); D = bpy.data; r = np.random.default_rng(6); NOW = A.look == 'empty'; ml = e.line_mat(); sm = e.smooth

# ---------- materials ----------
def vinyl(name, base=.012, rough=.34, pitch=.085, bump=.35, worn=0.):
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .6; g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sp.inputs[0])
    def M(op, x, y=None, z=None):
        k = N.new('ShaderNodeMath'); k.operation = op
        for i, v in enumerate((x, y, z)):
            if v is not None: L.new(v, k.inputs[i]) if hasattr(v, 'links') else setattr(k.inputs[i], 'default_value', v)
        return k.outputs[0]
    rad = M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[1], sp.outputs[1]))); c = M('SINE', M('MULTIPLY', M('SUBTRACT', rad, sp.outputs[2]), math.tau/pitch)); bu = N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = bump; bu.inputs['Distance'].default_value = pitch*.12; L.new(c, bu.inputs['Height']); L.new(bu.outputs[0], b.inputs['Normal'])
    if worn:                                            # white scars along the grooves, thicker on everything that faces the sky
        cb = N.new('ShaderNodeCombineXYZ'); L.new(M('MULTIPLY', M('SUBTRACT', rad, sp.outputs[2]), 5.), cb.inputs[0]); L.new(M('MULTIPLY', M('ARCTAN2', sp.outputs[1], sp.outputs[0]), 9.), cb.inputs[1]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 5; L.new(cb.outputs[0], n.inputs[0]); n2 = N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = .5; n2.inputs['Detail'].default_value = 6; L.new(g.outputs['Position'], n2.inputs[0]); nz = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['True Normal'], nz.inputs[0]); k = M('MINIMUM', 1, M('MAXIMUM', 0, M('MULTIPLY_ADD', M('ADD', M('MULTIPLY', n.outputs[0], .8), M('ADD', M('MULTIPLY', n2.outputs[0], .6), M('MULTIPLY', M('MAXIMUM', nz.outputs[2], 0), .22))), 4.2, -3.55+(.6-worn)))); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(k, mx.inputs[0]); mx.inputs[6].default_value = (base, base, base*1.1, 1); mx.inputs[7].default_value = (.62, .68, .76, 1); L.new(mx.outputs[2], b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value = (base, base, base*1.1, 1)
    return m
def glow(name, col, k):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.02, .02, .02, 1); b.inputs['Emission Color'].default_value = (*col, 1); b.inputs['Emission Strength'].default_value = k; return m
def steam_mat():
    m = D.materials.new('steam'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); uv = N.new('ShaderNodeUVMap'); s = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], s.inputs[0]); g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 5; n.inputs['Distortion'].default_value = 1.2; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .45); L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0])
    def M(op, x, y=None):
        k = N.new('ShaderNodeMath'); k.operation = op; k.use_clamp = op == 'MULTIPLY_ADD'
        for i, v in enumerate((x, y)):
            if v is not None: L.new(v, k.inputs[i]) if hasattr(v, 'links') else setattr(k.inputs[i], 'default_value', v)
        return k
    d = M('MULTIPLY_ADD', n.outputs[0], 3.2); d.inputs[2].default_value = -1.45; ex = M('MULTIPLY', s.outputs[0], M('SUBTRACT', 1., s.outputs[0]).outputs[0]); fy = M('MULTIPLY', s.outputs[1], M('POWER', M('SUBTRACT', 1., s.outputs[1]).outputs[0], 1.4).outputs[0]); a = M('MULTIPLY', M('MULTIPLY', d.outputs[0], M('MULTIPLY', ex.outputs[0], 4.).outputs[0]).outputs[0], M('MULTIPLY', fy.outputs[0], 3.4).outputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .66, .36, 1); em.inputs[1].default_value = .55; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(M('MULTIPLY', a.outputs[0], .55).outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
W_ = .62 if NOW else 0.
MAT = dict(disc=vinyl('disc', .006, .24, .16, .55, W_), body=vinyl('body', .014, .36, .085, .30, W_*.80), dark=vinyl('dark', .006, .5, .085, .2, W_*.7), metal=vinyl('metal', .05, .28, .085, .1, W_*.6), cloth=vinyl('cloth', .035, .6, .06, .25, W_*.8), bulb=glow('bulb', (1, .56, .20), 26), win=glow('win', (1, .50, .16), 3.4), win2=glow('win2', (1, .62, .30), 1.3), sign=glow('sign', (1, .40, .11), 9), red=glow('red', (1, .10, .035), 5.5), blue=glow('blue', (.10, .36, 1), 5), green=glow('green', (.12, .75, .10), 3), cold=glow('cold', (.70, .82, 1), 5), steam=steam_mat())

# ---------- geometry collector ----------
BOX = {}; LINES = []
CV = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)]); CF = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]); CE = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
def frame(R, s, sink=0., R0=None, tilt=0., scale=1.):
    """local x runs along the groove, y points away from the spindle, z up"""
    a = s/(R0 or R); u = np.array([math.sin(a), math.cos(a), 0]); t = np.array([math.cos(a), -math.sin(a), 0]); z = np.array([0, 0, 1.]); y2 = u*math.cos(tilt)-z*math.sin(tilt); z2 = z*math.cos(tilt)+u*math.sin(tilt); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = t*scale, y2*scale, z2*scale; M[:3, 3] = u*R+z*(-sink); return M
def put(mat, V, F): BOX.setdefault(mat, []).append((V, F))
def box(M, mat, c, s, rx=0., rz=0., edge=0.):
    V = CV*np.array(s, float)
    if rx: V = V@np.array(Matrix.Rotation(rx, 3, 'X')).T
    if rz: V = V@np.array(Matrix.Rotation(rz, 3, 'Z')).T
    V = (V+np.array(c, float))@M[:3, :3].T+M[:3, 3]; put(mat, V, CF)
    if edge:
        for a, b in CE: LINES.append((V[a], V[b], edge))
def cyl(M, mat, a, b, r0, r1=None, n=14):
    a, b = np.array(a, float), np.array(b, float); d = b-a; q = np.array(Vector(d).to_track_quat('Z', 'Y').to_matrix()); t = np.arange(n)/n*math.tau; ring = np.stack([np.cos(t), np.sin(t), 0*t], 1)@q.T; r1 = r0 if r1 is None else r1; V = np.concatenate([a+ring*r0, b+ring*r1, [a], [b]])@M[:3, :3].T+M[:3, 3]; i = np.arange(n); j = (i+1) % n; put(mat, V, np.concatenate([np.stack([i, j, j+n, i+n], 1), np.stack([j, i, 0*i+2*n, 0*i+2*n], 1), np.stack([i+n, j+n, 0*i+2*n+1, 0*i+2*n+1], 1)]))
def ball(M, mat, c, rad, squash=1., n=12):
    t, p = np.meshgrid(np.arange(n)/n*math.tau, np.linspace(0, math.pi, 8)); V = np.stack([np.cos(t)*np.sin(p), np.sin(t)*np.sin(p), np.cos(p)*squash], -1).reshape(-1, 3)*rad+np.array(c, float); V = V@M[:3, :3].T+M[:3, 3]; F = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(7) for j in range(n)]; put(mat, V, np.array(F))
def wire(M, a, b, sag, rad=.012, col=None, n=33):
    t = np.linspace(0, 1, n)[:, None]; P = np.array(a, float)*(1-t)+np.array(b, float)*t; P[:, 2] -= sag*4*(t*(1-t))[:, 0]; P = P@M[:3, :3].T+M[:3, 3]; e.curves('wire', P[None], np.full((1, n), rad), np.broadcast_to(np.array(col if col is not None else [.010, .010, .012]), (1, n, 3)), ml); return P
_fn = [None]
def words(M, mat, s, c, size, vertical=False, depth=.02, rx=math.pi/2, bold=.0):
    for i, ch in enumerate(s if vertical else [s]):
        cu = D.curves.new('t', 'FONT'); cu.body = ch; cu.size = size; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.extrude = depth; cu.offset = bold
        if _fn[0] is None:
            for f in ('simhei.ttf', 'msyhbd.ttc', 'STZHONGS.TTF'):
                if os.path.exists('C:/Windows/Fonts/'+f): _fn[0] = D.fonts.load('C:/Windows/Fonts/'+f); break
        cu.font = _fn[0]; o = D.objects.new('t', cu); S.collection.objects.link(o); L = Matrix.Translation((c[0], c[1], c[2]-(i*size*1.12 if vertical else 0))) @ Matrix.Rotation(rx, 4, 'X'); o.matrix_world = Matrix([list(x) for x in M]) @ L; cu.materials.append(MAT[mat])
def steam(M, c, w, h):
    me = D.meshes.new('st'); V = np.array([[-w/2, 0, 0], [w/2, 0, 0], [w/2, .3, h], [-w/2, .3, h]])+np.array(c, float); V = V@M[:3, :3].T+M[:3, 3]; me.from_pydata(V.tolist(), [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); me.materials.append(MAT['steam']); o = D.objects.new('st', me); S.collection.objects.link(o); o.visible_shadow = False; o.visible_glossy = True
def flush(bevel=.012):
    for k, L in BOX.items():
        o = 0; VV, FF = [], []
        for V, F in L: VV.append(V); FF.append(F+o); o += len(V)
        me = D.meshes.new(k); V = np.concatenate(VV); F = np.concatenate(FF); me.from_pydata(V.tolist(), [], [tuple(dict.fromkeys(f)) for f in F.tolist()]); me.materials.append(MAT[k]); ob = D.objects.new(k, me); S.collection.objects.link(ob)
        if bevel and k in ('body', 'dark', 'metal'): b = ob.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    if LINES: E = np.array([[a, b] for a, b, _ in LINES]); k = np.array([w for *_, w in LINES]); e.curves('rim', E, np.full((len(E), 2), RIM), np.broadcast_to((ASH*.22 if NOW else GOLD*.85)[None, None]*k[:, None, None], (len(E), 2, 3)), ml)
RIM = .010

# ---------- the food street ----------
def stool(M, x, y): cyl(M, 'metal', (x, y, .40), (x, y, .45), .15, n=16); [cyl(M, 'dark', (x+.10*a, y+.10*b, .40), (x+.14*a, y+.14*b, 0), .014, n=6) for a in (-1, 1) for b in (-1, 1)]
def table(M, x, y, busy):
    cyl(M, 'body', (x, y, .70), (x, y, .74), .42, n=24); cyl(M, 'dark', (x, y, 0), (x, y, .70), .04)
    if busy:
        for i in range(3): a = i*2.1+x; cyl(M, 'metal', (x+.2*math.cos(a), y+.2*math.sin(a), .74), (x+.2*math.cos(a), y+.2*math.sin(a), .81), .055, .085)
        cyl(M, 'metal', (x+.05, y-.05, .74), (x+.05, y-.05, 1.0), .035, .03)
def stall(M, name, kind, w=3.0, seed=0):
    q = np.random.default_rng(seed)
    if NOW:                                             # shutter down, awning folded, sign off
        box(M, 'body', (0, 1.5, 1.45), (w, .5, 2.9), edge=1)
        for i in range(17): box(M, 'metal', (0, 1.235, .12+i*.135), (w-.34, .035, .112))
        box(M, 'body', (0, 1.0, 2.75), (w-.2, .22, .16), rx=.15); box(M, 'dark', (0, 1.20, 2.62), (w-.1, .06, .36)); words(M, 'dark', name, (0, 1.16, 2.62), .27)
        if kind % 2: box(M, 'dark', (-w*.32, .95, .22), (.5, .4, .44), rz=.3); [cyl(M, 'metal', (w*.3+.02*i, 1.0, .10+.10*i), (w*.3+.02*i, 1.0, .14+.10*i), .15, n=16) for i in range(4)]
        return
    box(M, 'body', (0, 1.75, 1.45), (w, .10, 2.9)); [box(M, 'body', (sx*(w/2-.05), .9, 1.45), (.10, 1.75, 2.9)) for sx in (-1, 1)]; box(M, 'win2', (0, 1.68, 1.7), (w-.3, .02, 1.5))
    box(M, 'body', (0, .10, .50), (w-.1, .62, 1.0), edge=1); box(M, 'metal', (0, .10, 1.02), (w, .74, .05), edge=1.4)
    n = 10                                              # striped awning
    for i in range(n): x = (i+.5)/n*w-w/2; box(M, 'cloth' if i % 2 else 'body', (x, -.18, 2.52), (w/n*.97, 1.45, .035), rx=.30); box(M, 'cloth' if i % 2 else 'body', (x, -.875, 2.225), (w/n*.97, .02, .22))
    LINES.extend([(M[:3, :3]@np.array([a*w/2, -.885, z])+M[:3, 3], M[:3, :3]@np.array([b*w/2, -.885, z])+M[:3, 3], 1.6) for a, b, z in ((-1, 1, 2.115),)])
    box(M, 'dark', (0, -.62, 2.86), (w-.3, .10, .50), edge=1.); words(M, 'sign', name, (0, -.69, 2.85), .40, bold=.006)
    for i in range(5): x = -w*.40+i*w*.20; cyl(M, 'dark', (x, -.35, 2.42), (x, -.35, 2.10), .007, n=5); ball(M, 'bulb', (x, -.35, 2.05), .058)
    if kind == 0:                                       # bamboo steamers
        for x in (-.95, -.25, .45):
            k = 3+int(q.integers(0, 3))
            for i in range(k): cyl(M, 'metal', (x, .1, 1.05+i*.14), (x, .1, 1.17+i*.14), .27, n=24)
            cyl(M, 'cloth', (x, .1, 1.05+k*.14), (x, .1, 1.10+k*.14), .27, .06, 24); steam(M, (x, .0, 1.1+k*.14), 1.1, 2.3)
    elif kind == 1:                                     # grill with skewers
        box(M, 'dark', (-.2, -.02, 1.14), (1.7, .34, .18)); box(M, 'red', (-.2, -.02, 1.232), (1.6, .24, .01))
        for i in range(19): x = -.95+i*.083; cyl(M, 'metal', (x, -.34, 1.30), (x+.02, .22, 1.27), .007, n=5); [box(M, 'cloth', (x+.004*j, -.04+j*.065, 1.285), (.045, .05, .035)) for j in range(3)]
        steam(M, (-.2, -.05, 1.25), 2.1, 2.6)
    else:                                               # big pot, bowls
        cyl(M, 'metal', (-.7, .1, 1.05), (-.7, .1, 1.42), .36, .38, 28); cyl(M, 'win', (-.7, .1, 1.40), (-.7, .1, 1.405), .34, n=28); steam(M, (-.7, .0, 1.42), 1.3, 2.5)
        for x in (.2, .5, .8, 1.1):
            for i in range(5): cyl(M, 'cloth', (x, .1, 1.05+i*.05), (x, .1, 1.10+i*.05), .07, .125, 18)
def building(M, w, h, dep, seed, lit, y0=0.):
    q = np.random.default_rng(seed); box(M, 'body', (0, y0+dep/2, h/2), (w, dep, h), edge=.55); box(M, 'body', (0, y0+dep/2, h+.12), (w+.3, dep+.3, .24), edge=.7); nf = int(h/2.7); nw = max(2, int(w/1.9))
    for f in range(nf):
        z = 1.7+f*2.7
        if z+.9 > h: break
        for i in range(nw):
            x = (i+.5)/nw*w-w/2; on = q.random() < lit and f > 0; box(M, 'dark', (x, y0-.02, z), (1.14, .10, 1.36)); box(M, ('win' if q.random() < .55 else 'win2') if on else 'dark', (x, y0-.075, z), (1.0, .02, 1.22)); [box(M, 'body', (x+k, y0-.095, z), (.045, .03, 1.24)) for k in (-.5, 0, .5)]; box(M, 'body', (x, y0-.095, z+.22), (1.0, .03, .04))
            if q.random() < .36: box(M, 'metal', (x+.2, y0-.32, z-.96), (.66, .36, .46)); cyl(M, 'dark', (x+.12, y0-.505, z-.96), (x+.12, y0-.52, z-.96), .17, n=18)
            if q.random() < .30 and f > 0:              # balcony, washing on a pole
                box(M, 'body', (x, y0-.45, z-.70), (1.6, .8, .08)); [cyl(M, 'metal', (x-.76+k*.19, y0-.83, z-.68), (x-.76+k*.19, y0-.83, z+.08), .010, n=5) for k in range(9)]; box(M, 'metal', (x, y0-.83, z+.10), (1.6, .04, .04)); cyl(M, 'metal', (x-.8, y0-.95, z+.85), (x+.8, y0-.95, z+.85), .012, n=6)
                if not NOW: [box(M, 'cloth', (x-.5+k*.36, y0-.95, z+.52-.05*(k % 2)), (.27, .015, .6+.1*(k % 2)), rz=.06*(k-1)) for k in range(4)]
def stylus(M, k, H=5.2):
    n, m = 128, 160; a = np.linspace(0, math.tau, n); t_ = np.linspace(0, 1, m)**1.6; z = .0+t_*H; rr = .17*np.sqrt(np.clip(1-(1-np.clip(z/.17, 0, 1))**2, 0, 1))+np.clip(z-.09, 0, .6)*.62+np.clip(z-.69, 0, 9)*.16; kr = np.hanning(31); kr /= kr.sum(); rr[20:] = np.convolve(np.pad(rr, 15, 'edge'), kr, 'valid')[20:]; AA, RQ = np.meshgrid(a, rr); ZZ = np.broadcast_to(z[:, None], AA.shape); P = np.stack([RQ*np.cos(AA)*.85, RQ*np.sin(AA), ZZ], -1)*k; P = P@M[:3, :3].T+M[:3, 3]; g = D.materials.new('diamond'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .62, .66, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .22; return e.grid('stylus', P, g)
def ground(r1, r0=.0, n=720, k=420):
    R, T = np.meshgrid(np.linspace(r0, r1, k), np.linspace(0, math.tau, n), indexing='ij'); e.grid('disc', np.stack([R*np.sin(T), R*np.cos(T), 0*R], -1), MAT['disc'])
def at(M, p): return M[:3, :3]@np.array(p, float)+M[:3, 3]
def curls_at(P, sz, col, seed=3): e.curls('curl', P, sz, col, sz*.20, ml, 7, (.8, 3.), seed)

RS = 30.
def rise(s): return float(sm(1.0, 12.0, s))
def street():
    names = ['馄饨', '烧烤', '小笼包', '炒面', '麻辣烫', '糖炒栗子', '豆花', '羊肉串', '凉皮']; kinds = [2, 1, 0, 2, 2, 1, 0, 1, 2]
    for i in range(9):
        s = 31.5-i*3.45; h = rise(s); M = frame(RS, s, (1-h)*3.3); stall(M, names[i], kinds[i], 3.0, i)
        if i < 7: [stool(M, x, y) for x, y in ((-1.25, -1.35), (-.45, -1.75), (.95, -1.30))]; table(M, -.85, -1.45 if i % 2 else -2.2, not NOW); (i % 2) and table(M, .8, -2.1, not NOW)
    for i in range(6):
        s = 33-i*6.7; w = 6.2; H = [14, 17, 12.5, 16, 13, 15][i]; M = frame(RS+3.1, s, (1-rise(s+1))*H*1.02, RS); building(M, w, H, 5, 20+i, .06 if NOW else .50)
    for i in range(6):                                  # second row, only silhouettes
        s = 30-i*7.6; M = frame(RS+13, s, (1-rise(s))*26, RS); building(M, 7.5, 24+3*(i % 3), 5, 40+i, .02 if NOW else .16)
    prev = None                                         # poles and the lantern string
    for i in range(6):
        s = 34.5-i*6.9; k = (1-rise(s))*5; M = frame(RS-2.6, s, k, RS); cyl(M, 'dark', (0, 0, 0), (0, 0, 4.6), .055, .045); box(M, 'dark', (0, 0, 4.4), (.06, 1.1, .06)); p = at(M, (0, 0, 4.5))
        if prev is not None:
            I = np.eye(4); P = wire(I, prev, p, .65); q = P[2:-1:3]
            for j, x in enumerate(q):
                if x[2] < .3: continue
                if NOW:
                    if j % 4 == 1: ball(I, 'dark', x-[0, 0, .17], .13, .85)
                else: ball(I, 'red', x-[0, 0, .19], .15, .85); cyl(I, 'dark', x-[0, 0, .05], x-[0, 0, .08], .06, n=10); ball(I, 'bulb', x-[0, 0, .19], .06)
            wire(I, prev+[0, 0, -.35], p+[0, 0, -.35], .9); wire(I, prev+[0, 0, .05], p+[0, 0, .05], .45, .009)
        prev = p
    M = frame(RS, 31.5-3.45*1.5, (1-rise(26.3))*3.3); box(M, 'cloth', (0, -.10, 1.72), (.46, .02, .62)); words(M, 'sign' if not NOW else 'dark', '2006', (0, -.125, 1.88), .155, bold=.003); [box(M, 'dark', (-.15+.075*(k % 5), -.115, 1.70-.075*(k//5)), (.045, .01, .04)) for k in range(20)]      # the wall calendar

if A.look in ('street', 'empty'):
    ground(75); street(); flush(); NS = -.5; MN = frame(RS-.4, NS, -.02, RS); ned = stylus(MN, 2.6, 6.5); c0 = at(MN, (0, 0, .6)); only = D.collections.new('only'); only.objects.link(ned)
    for p, w, c in ((at(MN, (7, -7, 9)), 2600 if not NOW else 700, (1, .62, .30)), (at(MN, (-7, -5, 11)), 2200, (.55, .70, 1))): l = e.light('AREA', tuple(p), tuple(at(MN, (0, 0, 6))), w, c, 3.5); l.light_linking.receiver_collection = only
    if not NOW:
        e.light('POINT', tuple(at(MN, (1.2, -.9, .7))), (0, 0, 0), 900, (1, .50, .17), .3)
        for i in range(9): s = 31.5-i*3.45; M = frame(RS, s, (1-rise(s))*3.3); p = at(M, (0, -.35, 1.95)); (p[2] > .3) and e.light('POINT', tuple(p), (0, 0, 0), 62, (1, .56, .24), .35)
        q = np.random.default_rng(5); n = 2600; a = q.random(n)**1.6; P = np.stack([.4+7*a*q.uniform(.1, 1, n), q.normal(-.4, .9, n)*(.25+2*a), .15+q.uniform(0, 3.4, n)*a**.7], 1); P = P@MN[:3, :3].T+MN[:3, 3]; f = np.exp(-a/.25)[:, None]; curls_at(P, q.uniform(.012, .035, n), f*np.array([6., 2.8, .8])+(1-f)*ASH*.7)
    else:
        lamp = frame(RS, 31.5-3.45*2, 0); p = at(lamp, (1.72, -.55, 3.05)); I = np.eye(4); cyl(I, 'dark', at(lamp, (1.72, 1.2, 3.35)), at(lamp, (1.72, -.55, 3.30)), .03); ball(I, 'cold', p, .09); BOXK = {k: v for k, v in BOX.items()}; BOX.clear(); cyl(I, 'dark', at(lamp, (1.72, 1.2, 3.35)), at(lamp, (1.72, -.55, 3.30)), .03); cyl(I, 'dark', p+[0, 0, .24], p+[0, 0, .06], .05, .24, 20); ball(I, 'cold', p, .09); LINES.clear(); flush(0); e.light('SPOT', tuple(p-[0, 0, .02]), tuple(p-[0, 0, 3]), 900, (.72, .84, 1), .08).data.spot_size = 2.0
        q = np.random.default_rng(5); n = 16000; R = q.uniform(20, 31, n); a = q.uniform(-.1, 1.2, n); curls_at(np.stack([R*np.sin(a), R*np.cos(a), q.uniform(.01, .05, n)], 1), q.uniform(.015, .045, n), ASH*q.uniform(.08, .40, n)[:, None], 9); n = 2600; R = q.uniform(20, 36, n); a = q.uniform(0, 1.2, n); curls_at(np.stack([R*np.sin(a), R*np.cos(a), q.uniform(.2, 9, n)], 1), q.uniform(.012, .035, n), ASH*q.uniform(.25, .9, n)[:, None], 10)
    e.light('AREA', (-22, 62, 34), (12, 24, 2), 60000 if NOW else 26000, (.50, .66, 1), 9).visible_glossy = True; e.light('AREA', (4, -2, 16), (16, 24, 2), 2600 if NOW else 700, (.55, .70, 1), 8).visible_glossy = False
    e.world((.012, .017, .032) if not NOW else (.020, .027, .042), .45); aa = 29.2/RS; cp = (23.6*math.sin(aa), 23.6*math.cos(aa), 1.75); tg = at(frame(RS-.6, 11.5, 0, RS), (0, 0, 3.7)); fo = at(frame(RS, 31.5-3.45*2, 0), (0, -.4, 1.6)); cam = common.camera(cp, tuple(tg), 24, 2.8, tuple(fo)); e.bloom(.26, .55, 1.6); S.cycles.max_bounces = 6; S.cycles.sample_clamp_indirect = 3; e.shoot(S, A, .35 if not NOW else .55)
else:                                                   # every memory at once: the record is a city, open like a flower
    RIM = .030; ground(40); q = np.random.default_rng(14); rings = [(9.0, 13, 4.6, 6.5, .16), (13.4, 17, 5.2, 7.5, .24), (18.2, 21, 5.6, 7.2, .34), (23.4, 25, 5.6, 6.0, .46), (28.8, 29, 5.2, 4.6, .60), (33.8, 33, 4.6, 3.2, .74)]
    for k, (R, n, w, h, tilt) in enumerate(rings):
        for i in range(n):
            s = (i+.5*(k % 2)+.10*q.normal())/n*math.tau*R; hh = h*q.uniform(.62, 1.35); M = frame(R, s, .3, tilt=tilt, scale=1.); ww = math.tau*R/n*.74; building(M, ww, hh+1.2, 1.7, 100*k+i, .62)
            if q.random() < .22: m_ = q.choice(['sign', 'red', 'sign', 'blue']); box(M, m_, (ww*.5+.12, -.1, hh*.62), (.16, .5, hh*.42))
        n2 = 200; a = np.linspace(0, math.tau, 1201); ph = q.uniform(0, math.tau); g = (.5+.5*np.sin(a*2+ph))**10; rr = R-1.55; e.curves('trail', np.stack([rr*np.sin(a), rr*np.cos(a), .10+0*a], -1)[None], np.full((1, 1201), .035), ((.10+7*g)[:, None]*HOT)[None], ml)        # light left behind by the turning
        b = np.arange(int(R*3.2))/int(R*3.2)*math.tau; I = np.eye(4); [ball(I, 'bulb', (rr*math.sin(x)+.0, rr*math.cos(x), .42), .075, n=8) for x in b if q.random() < .75]
    cyl(np.eye(4), 'body', (0, 0, 0), (0, 0, .5), 6.2, n=128); cyl(np.eye(4), 'metal', (0, 0, .5), (0, 0, 3.2), .30, .26, 32); a = np.linspace(0, math.tau, 257)
    for rr, w in ((6.2, 2.2), (5.7, .6), (1.2, .8)): e.curves('ring', np.stack([rr*np.sin(a), rr*np.cos(a), .52+0*a], -1)[None], np.full((1, 257), .035), np.broadcast_to(GOLD*w, (1, 257, 3)), ml)
    words(np.eye(4), 'sign', '2006', (0, -3.3, .54), 2.3, rx=0., bold=.02); words(np.eye(4), 'win2', '老歌', (0, 3.2, .54), 1.9, rx=0.)
    M = frame(18.2, 18.2*math.pi*.93, 0); I = np.eye(4); flush(.02); e.light('POINT', (0, 0, 7), (0, 0, 0), 2600, (1, .52, .20), 1.5)
    for k, (R, *_) in enumerate(rings):
        for i in range(7): x = (i+.5*(k % 2))/7*math.tau; e.light('POINT', ((R-1.8)*math.sin(x), (R-1.8)*math.cos(x), 1.3), (0, 0, 0), 420+60*k, (1, .54, .22), .6)
    n = 5200; R = 5+33*np.sqrt(q.random(n)); a = q.uniform(0, math.tau, n); curls_at(np.stack([R*np.sin(a), R*np.cos(a), 1+q.random(n)**2*26], 1), q.uniform(.04, .10, n), GOLD*q.uniform(.5, 3.2, n)[:, None])
    e.light('AREA', (-30, 60, 42), (0, 0, 0), 90000, (.45, .62, 1), 14).visible_glossy = True; e.world((.008, .012, .024), .45); cam = common.camera((-6, -58, 33), (0, -1.5, 1.0), 32, 5.6, (0, -16, 2)); cam.data.dof.aperture_fstop = 1.2; e.bloom(.28, .6, 1.5); S.cycles.max_bounces = 5; S.cycles.sample_clamp_indirect = 3; e.shoot(S, A, .2)
