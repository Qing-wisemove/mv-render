# -*- coding: utf-8 -*-
"""Segment C, frames 2984-3533 (song 124.33-147.2 s): the window opens, the record becomes the house, your window opens, supper; tonight the light looks for you and weaves the web.
blender -b -P pc_take.py -- --out DIR --f0 2984 --f1 3533 --step 1 --res 1920x1080 --spp 28      (or --list 3000,3001)"""
import os, sys, time, math, argparse, traceback; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); [ap.add_argument('--'+a, default=d) for a, d in (('out', None), ('f0', '2984'), ('f1', '3533'), ('step', '1'), ('list', None), ('res', '1920x1080'), ('spp', '28'))]; A = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
import bpy, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, eng as e, house
from house import NEED, ZC, RN, OUT, P0, ODIR, RAD, NB, NF, FH, DEPTH, YOU, ME, bay_frame, Bag
from eng import GOLD, HOT, ASH
from mathutils import Matrix, Vector
D = bpy.data; tau = math.tau; rad = math.radians; sm = e.smooth; f1 = lambda a, b, x: float(sm(a, b, x)); V3 = lambda *a: np.array(a, float); I4 = np.eye(4); UP = V3(0, 0, 1)
SILK = V3(.80, .88, 1.)
SHOTS = [(2984, 3055, 'over'), (3055, 3106, 'you'), (3106, 3193, 'fall'), (3193, 3262, 'lamp'), (3262, 3302, 'rows'), (3302, 3360, 'wrong'), (3360, 3456, 'web'), (3456, 3533, 'shut')]
W, HT = map(int, A.res.split('x')); G = {}
def ip(t, ks, vs):                                     # monotone cubic through keys
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); h = np.diff(ks); d = np.diff(vs)/h; m = np.concatenate([[d[0]], np.where(d[:-1]*d[1:] > 0, 2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12), 0), [d[-1]]]); t = min(max(t, ks[0]), ks[-1]); i = min(np.searchsorted(ks, t, 'right')-1, len(h)-1); x = (t-ks[i])/h[i]
    return float(vs[i]*(1+2*x)*(1-x)**2+m[i]*h[i]*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+m[i+1]*h[i]*x*x*(x-1))
def keyed(t, K): K = np.asarray(K, float); return [ip(t, K[:, 0], K[:, i]) for i in range(1, K.shape[1])]
def bump(x, k=6.): return math.exp(-x*k) if x >= 0 else 0.
def unit(v): return v/(np.linalg.norm(v)+1e-9)

# ---------- materials ----------
class Nodes:
    def __init__(s, m): s.N, s.L = m.node_tree.nodes, m.node_tree.links
    def __call__(s, op, *v, clamp=False):
        k = s.N.new('ShaderNodeMath'); k.operation = op; k.use_clamp = clamp
        for i, x in enumerate(v): s.L.new(x, k.inputs[i]) if hasattr(x, 'links') else setattr(k.inputs[i], 'default_value', x)
        return k.outputs[0]
def vinyl(name, base=.010, rough=.26, pitch=.16, bmp=1.):
    m = D.materials.new(name); m.use_nodes = True; M = Nodes(m); N, L = M.N, M.L; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .6; b.inputs['Base Color'].default_value = (base, base, base*1.1, 1); g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0])
    r = M('SQRT', M('ADD', M('MULTIPLY', s.outputs[0], s.outputs[0]), M('MULTIPLY', s.outputs[1], s.outputs[1]))); c = M('SINE', M('MULTIPLY', r, tau/pitch)); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bmp; u.inputs['Distance'].default_value = pitch*.12; L.new(c, u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); return m
def steam_mat():
    m = D.materials.new('steam'); m.use_nodes = True; M = Nodes(m); N, L = M.N, M.L; N.remove(N['Principled BSDF']); uv = N.new('ShaderNodeUVMap'); s = N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0], s.inputs[0]); g = N.new('ShaderNodeNewGeometry'); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 5; n.inputs['Distortion'].default_value = 1.2; mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .45); L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], n.inputs[0])
    d = M('MULTIPLY_ADD', n.outputs[0], 3.2, -1.45, clamp=True); x = M('MULTIPLY', M('MULTIPLY', s.outputs[0], M('SUBTRACT', 1., s.outputs[0])), 4.); y = M('MULTIPLY', M('MULTIPLY', s.outputs[1], M('SUBTRACT', 1., s.outputs[1])), 4.); a = M('MULTIPLY', d, M('MULTIPLY', M('POWER', x, 1.5), M('POWER', y, 1.5))); k = M('MULTIPLY', a, .5); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .55, .25, 1); em.inputs[1].default_value = .5; tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); L.new(k, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0]); G['steam_map'], G['steam_em'], G['steam_k'] = mp, em, k.node; return m
def plain(name, col, rough, metal=0.): m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; return m
def soften(H, k, tint=None):                                      # a lit pane is a room behind a curtain: a hot spot near the lamp, darker corners, folds
    for name, base in (('winA', 1.55), ('winB', 1.0), ('winC', 1.3)):
        m = H.mats[name]; M = Nodes(m); N, L = M.N, M.L; b = N['Principled BSDF']; c0 = b.inputs['Emission Color'].default_value; b.inputs['Emission Color'].default_value = (1, c0[1]*(tint or .9), c0[2]*(tint or .8)**2, 1); ln = b.inputs['Emission Strength'].links[0]; src = ln.from_socket; g = N.new('ShaderNodeNewGeometry'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], s.inputs[0]); z = M('FLOORED_MODULO', s.outputs[2], FH); u = M('MULTIPLY', M('FLOORED_MODULO', M('ARCTAN2', s.outputs[0], s.outputs[1]), tau), NB/tau); cell = M('ADD', M('MULTIPLY', M('FLOOR', u), 7.31), M('MULTIPLY', M('FLOOR', M('DIVIDE', s.outputs[2], FH)), 3.17)); w = N.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '1D'; L.new(cell, w.inputs['W'])
        fu = M('FRACT', u); c = M('MULTIPLY_ADD', w.outputs['Value'], .30, .42); dx = M('DIVIDE', M('SUBTRACT', fu, c), .17); dz = M('DIVIDE', M('SUBTRACT', z, 1.85), .62); hot = M('EXPONENT', M('MULTIPLY', M('ADD', M('MULTIPLY', dx, dx), M('MULTIPLY', dz, dz)), -1.)); fold = M('MULTIPLY_ADD', M('SINE', M('ADD', M('MULTIPLY', fu, 95.), M('MULTIPLY', M('SINE', M('MULTIPLY', z, 2.1)), 1.3))), .13, .87); q = M('MULTIPLY', M('MULTIPLY_ADD', hot, 1.25, .16), fold); vary = M('MULTIPLY_ADD', w.outputs['Value'], .7, .55); L.new(M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', src, k*base), q), vary), b.inputs['Emission Strength'])

# ---------- scene helpers ----------
def cull(lo, hi):                                      # only the floors a shot can see (and the two above, which keep the moon out) go to the graphics card
    if G.get('cull') == (lo, hi): return
    G['cull'] = (lo, hi); H = G['H']; own = {b['G'].name: k[0] for k, b in H.bay.items() if b['G']}
    for o in H.objects:
        if o.type != 'MESH': continue
        f = own.get(o.name); f = int(o.name[4:]) if f is None and o.name[:4] == 'ring' else int(o.name[5:]) if f is None and o.name[:5] == 'floor' else f
        if f is not None: o['cull'] = not lo <= f <= hi; o.hide_render = o['cull']
def cull_after(lo, hi):                                # house.light() shows every household again
    for (f, j), b in G['H'].bay.items():
        if not lo <= f <= hi:
            if b['G']: b['G'].hide_render = True
            for x in b['L']: x[0].hide_render = True
def new_scene(spp):
    global D
    G.clear(); bpy.ops.wm.read_factory_settings(use_empty=True); D = e.D = house.D = bpy.data; S = common.setup(W, HT, spp); S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 2; S.cycles.glossy_bounces = 2; S.cycles.adaptive_threshold = .06; S.cycles.transparent_max_bounces = 40; S.cycles.sample_clamp_indirect = 3; S.view_settings.look = 'AgX - High Contrast'; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; e.bloom(.24, .55, 1.6); G['S'] = S; G['ml'] = e.line_mat('ml'); G['cam'] = common.camera((0, 0, 5), (0, 0, 0), 19, 4.); G['cam'].rotation_mode = 'QUATERNION'; return S
def wipe():
    for o in [o for o in D.objects if o.name.startswith('tmp')]:
        d = o.data; mesh = o.type == 'MESH'; D.objects.remove(o); (D.meshes if mesh else D.hair_curves).remove(d)
def line(P, r, c):
    P = np.asarray(P, float); P = P[None] if P.ndim == 2 else P; n = P.shape[:2]
    if P.shape[0] and P.shape[1] > 1: return e.curves('tmp', P, np.broadcast_to(r, n), np.broadcast_to(c, n+(3,)), G['ml'])
def animate(o, fr, fn, *paths):                        # three keys around this frame give real motion blur
    o.animation_data_clear()
    for k in (-1, 1, 0): fn((fr+k)/24.); [o.keyframe_insert(p, frame=fr+k) for p in paths]
def shoot_cam(fr, fn, focus, fstop=4., exposure=.5):
    """fn(t) -> position, target, roll, lens, up"""
    c = G['cam']; last = [None]
    def put(t):
        p, q, roll, lens, up = fn(t); p, q = V3(*p), V3(*q); z = unit(p-q); x = unit(np.cross(up, z)); qq = Matrix(np.stack([x, np.cross(z, x), z], 1).tolist()); r = (qq@Matrix.Rotation(roll, 3, 'Z')).to_quaternion()
        if last[0] is not None and last[0].dot(r) < 0: r.negate()
        last[0] = r; c.location = p; c.rotation_quaternion = r; c.data.lens = lens
    animate(c, fr, put, 'location', 'rotation_quaternion'); G.pop('defer', lambda eye: None)(np.array(c.location[:])); c.data.dof.focus_distance = focus; c.data.dof.aperture_fstop = fstop; G['S'].view_settings.exposure = exposure
def lookdown(p, tilt=(0., 0.)): return (p[0]+tilt[0], p[1]+tilt[1]+1e-3, p[2]-1.)

# =====================================================================  THEN  =====================================================================
LAND, CUT1, CUT2, REST = 125.66, 127.30, 129.41, 131.15; PHE = rad(455); OMEGA = rad(125)
TT = np.linspace(120, 135, 15001); _d = TT[1]-TT[0]; _p1 = OMEGA*(TT-LAND); _o2 = OMEGA*(1-sm(129.75, REST, TT)); _p2 = np.cumsum(_o2)*_d; _p2 += PHE-_p2[-1]
def phi(t): return float(np.interp(t, TT, _p1 if t < 128.3 else _p2))
FL = np.arange(NF+1); DEL = rad(1.5)+rad(14)*np.clip((FL-2)/11., 0, 1); DUR = rad(38)+rad(14)*(FL/13.); LEAD = rad(4)+rad(16)*np.mod(FL*.618+.2, 1); LTAP = rad(26)+rad(16)*np.mod(FL*.382+.5, 1)
ALL0, ALL1 = phi(130.05), phi(130.50)          # what is left opens all at once
LEAD[NF], LTAP[NF] = 0., rad(7)
def ease(x): x = np.clip(x, 0, 1); x = x*x*x*(10-15*x+6*x*x); return x**.85                    # leaves the groove along the groove
def opened(fl, d, ph):                                 # how far the groove of floor fl has opened at the material angle d
    pl = ph-d; g = ease((pl-DEL[fl])/DUR[fl])*sm(LEAD[fl], LEAD[fl]+LTAP[fl], d); g2 = ease((pl-tau-.6*DEL[fl])/(.5*DUR[fl])); return np.maximum(np.maximum(g, g2), ease((ph-ALL0)/(ALL1-ALL0)))
R0F = np.array([RAD(f)-.06 for f in range(NF)]+[0.])
def warp(P, fl, d, t, c):
    ph = phi(t); a = ph-PHE; g = opened(fl, d, ph); x, y = P[:, 0], P[:, 1]; ca, sa = math.cos(a), math.sin(a); X = x*ca+y*sa; Y = -x*sa+y*ca; R = np.hypot(X, Y)+1e-9; s = np.where(fl < NF, (R0F[fl]+(R-R0F[fl])*(.012+.988*g))/R, 1.); X, Y = X*s, Y*s
    dz = c[2]-P[:, 2]; D0 = c[2]-ZC; d1 = dz*g+(D0+.12)*(1-g); k = np.where(dz > 1., d1/np.maximum(dz, 1.), 1.); return np.stack([c[0]+(X-c[0])*k, c[1]+(Y-c[1])*k, np.where(dz > 1., c[2]-d1, P[:, 2])], 1), g
def material_angle(P): return np.mod(NEED-np.arctan2(P[:, 0], P[:, 1])+PHE, tau)
def floor_of(z): return np.clip(np.ceil((-z-.241)/FH), 0, NF).astype(int)

def tune(H, fire, lamp):                               # cleaner colour: red fire, honey lamps, grey-blue concrete
    q = np.random.default_rng(5)
    for v in H.bay.values():
        for i, (o, en, kind) in enumerate(v['L']): o.data.color = (1, .30+.08*q.random(), .06) if kind == 'fire' else [(1, .52, .18), (1, .60, .26), (1, .44, .12)][int(q.integers(0, 3))]; v['L'][i] = (o, en*(fire if kind == 'fire' else lamp), kind)
    def recolour(name, a, b): rp = next(n for n in H.mats[name].node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; rp[0].color = (*a, 1); rp[1].color = (*b, 1)
    recolour('slab', (.050, .058, .075), (.115, .125, .15)); recolour('wall', (.33, .31, .25), (.50, .47, .38)); recolour('dado', (.02, .15, .14), (.06, .24, .22)); recolour('yard', (.05, .055, .065), (.11, .115, .125)); recolour('rail', (.03, .17, .15), (.07, .28, .25)); recolour('c1', (.52, .012, .012), (.80, .04, .03)); recolour('c2', (.02, .10, .42), (.05, .22, .66)); recolour('c4', (.60, .12, .20), (.85, .26, .34)); recolour('leaf', (.02, .14, .02), (.06, .30, .04))
def your_room(H):                                      # what one sees from across the well: a shelf of records, a guitar on the wall, sheets of paper, a lamp with a fall-off
    M = H.mats; Mb = bay_frame(*YOU); B = Bag(); q = np.random.default_rng(8); wx, Y0 = H.wx, DEPTH+.16; Y1 = Y0+2.57; room = next(n for n in M['room'].node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; room[0].color = (.11, .080, .055, 1); room[1].color = (.21, .155, .105, 1)
    B.box(Mb, 'wood', (wx-.50, Y1-.45, 1.80), (.95, .34, .035)); B.box(Mb, 'wood', (wx-.50, Y1-.45, 1.38), (.95, .34, .035)); B.box(Mb, 'wood', (wx-.99, Y1-.45, 1.3), (.035, .34, 1.9)); B.box(Mb, 'wood', (wx-.01, Y1-.45, 1.3), (.035, .34, 1.9))
    for n_, c_ in (('b1', (.13, .018, .014)), ('b2', (.022, .045, .09)), ('b3', (.05, .07, .045)), ('b4', (.20, .15, .085)), ('b5', (.10, .045, .02)), ('b6', (.03, .028, .03)), ('ink', (.05, .045, .04))): M[n_] = plain(n_, c_, .6)
    B.box(Mb, 'wood', (wx-.50, Y1-.45, .96), (.95, .34, .035)); B.box(Mb, 'neck2' if 'neck2' in M else 'b6', (wx-.50, Y1-.29, 1.3), (.95, .02, 1.9))
    for z0 in (.98, 1.40, 1.82):
        x = wx-.94
        while x < wx-.12:
            w = q.uniform(.012, .045); h = q.uniform(.24, .33); B.box(Mb, ['b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b4'][int(q.integers(0, 7))], (x+w/2, Y1-.45, z0+h/2), (w*.9, .24, h), ry=q.uniform(-.05, .05)); x += w+(.05 if q.random() < .05 else .002)
    gx, gy = wx+.60, Y1-.12; M['honey'] = plain('honey', (.17, .062, .018), .38); M['neck'] = plain('neck', (.035, .016, .010), .5)         # a guitar hanging on the back wall, half behind the curtain
    ks = [-.245, -.235, -.20, -.12, -.03, .05, .12, .19, .235, .245]; hw = [.0, .085, .150, .182, .160, .118, .128, .134, .080, .0]; zz = np.linspace(-.245, .245, 41); ww = np.array([ip(z, ks, hw) for z in zz]); rim = np.concatenate([np.stack([ww, zz], 1), np.stack([-ww[::-1], zz[::-1]], 1)]); n = len(rim); A_ = [np.stack([gx+rim[:, 0], 0*rim[:, 0]+y_, 1.36+rim[:, 1]], 1)@Mb[:3, :3].T+Mb[:3, 3] for y_ in (gy, gy-.09)]
    B.put('honey', np.concatenate([A_[1], (V3(gx, gy-.092, 1.36)@Mb[:3, :3].T+Mb[:3, 3])[None]]), np.array([(i_, (i_+1) % n, n, n) for i_ in range(n)])); B.put('neck', np.concatenate(A_), np.array([(i_, (i_+1) % n, (i_+1) % n+n, i_+n) for i_ in range(n)]))
    B.cyl(Mb, 'dark', (gx, gy-.093, 1.44), (gx, gy-.096, 1.44), .045, n=24); B.box(Mb, 'neck', (gx, gy-.10, 1.78), (.045, .025, .50)); B.box(Mb, 'neck', (gx, gy-.10, 1.27), (.10, .012, .022)); B.box(Mb, 'neck', (gx, gy-.095, 2.09), (.065, .02, .15)); [B.box(Mb, 'white', (wx+x, Y1-.045, z), (.20, .008, .28), ry=a) for x, z, a in ((.10, 1.95, .06), (.31, 1.72, -.05))]; [B.box(Mb, 'ink', (wx+x+a*(k_*.055-.11), Y1-.051, z+.105-k_*.055+l_*.007), (.165, .004, .0022), ry=a) for x, z, a in ((.10, 1.95, .06), (.31, 1.72, -.05)) for k_ in range(5) for l_ in range(4)]
    for nm in ('you_bay', 'you_glow'):                 # the lamp moves to where the open window shows it
        o = D.objects[nm]; n = len(o.data.vertices); c = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', c); L_ = (c.reshape(-1, 3)-Mb[:3, 3])@Mb[:3, :3]; d_ = np.hypot(L_[:, 0]-wx-.70, L_[:, 1]-Y0-.42); k = (d_ < .18) & (L_[:, 2] > .766) & (L_[:, 2] < 1.33) & ((d_ < .02) | (L_[:, 2] > 1.05)); L_[k, 0] -= .40; o.data.vertices.foreach_set('co', (L_@Mb[:3, :3].T+Mb[:3, 3]).astype(np.float32).ravel()); o.data.update()
    H.you_lamp.location = tuple(np.array(H.you_lamp.location[:])-Mb[:3, 0]*.40)
    o = B.flush('my_room', M, .003); H.objects.append(o); q = H.you_lamp; q.data.shadow_soft_size = .05; G['back'] = l = e.light('POINT', tuple(Mb[:3, :3]@V3(wx-.10, Y1-1.05, 2.15)+Mb[:3, 3]), (0, 0, 0), 0, (1, .60, .27), .12); l.visible_glossy = False
    g = plain('sashpaint', (.30, .44, .38), .45); [o.data.materials.__setitem__(i, g) for o in H.objects if o.name.startswith('sash_you') for i, m in enumerate(o.data.materials) if m.name.startswith('wood')]
    a, b = np.meshgrid(np.linspace(0, 1, 41), np.linspace(0, 1, 41)); cm = plain('sheer', (.42, .40, .36), .9); cm.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0; N, L = cm.node_tree.nodes, cm.node_tree.links; tl = N.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (.50, .46, .38, 1); tp = N.new('ShaderNodeBsdfTransparent'); m1, m2 = N.new('ShaderNodeMixShader'), N.new('ShaderNodeMixShader'); m1.inputs[0].default_value = .6; m2.inputs[0].default_value = .30; L.new(N['Principled BSDF'].outputs[0], m1.inputs[1]); L.new(tl.outputs[0], m1.inputs[2]); L.new(m1.outputs[0], m2.inputs[1]); L.new(tp.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], N['Material Output'].inputs[0]); G['sheer'] = (Mb, a, b, cm)
def curtain(t, blow, k=1.):                            # a thin curtain in the narrow pane; the opening window lets it breathe out over the sill
    H = G['H']; Mb, a, b, m = G['sheer']; l = H.wx-H.ww/2; top = H.wz+H.hh/2+.03; x = l+.06+a*.50*(1-.10*b); y = DEPTH+.10+.022*np.sin(a*26+b*1.5)*(.4+.6*b)-blow*(b**1.7)*(.55+.24*np.sin(t*3.1+a*2.6)+.10*np.sin(t*6.3+b*5+a*5)); z = top-b*(1.44-(.22+.12*np.sin(a*3.1+t*3.1))*blow*b); P = np.stack([x, y, z], -1)@Mb[:3, :3].T+Mb[:3, 3]; e.grid('tmp', P, m)
def then_setup():
    S = new_scene(int(A.spp)); S.render.use_persistent_data = False; H = G['H'] = house.build('then'); soften(H, 1.25); your_room(H); H.you(0, 0, 0); bpy.context.view_layer.update(); M = H.mats
    tune(H, 9., 2.3)
    skip = {H.pole_obj.name, H.tip_obj.name}; MB = []; G['pole'] = [H.pole_obj, H.tip_obj]; hinge = {h.name: i for i, h in enumerate(H.sash)}
    for o in H.objects:
        if o.type != 'MESH' or o.name in skip: continue
        n = len(o.data.vertices); c = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3).astype(float); h = hinge.get(o.parent.name) if o.parent else None
        if o.parent: o.parent = None; o.matrix_world = Matrix.Identity(4)
        o.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT'); MB.append([o, c, floor_of(c[:, 2]) if h is None else np.full(n, YOU[0]), material_angle(c) if h is None else None, h])
    G['MB'] = MB; G['LB'] = [(b[0], np.array(b[0].location[:])) for v in H.bay.values() for b in v['L']]+[(H.you_lamp, np.array(H.you_lamp.location[:]))]; print('THEN verts', sum(len(m[1]) for m in MB), 'objects', len(MB), 'lights', len(G['LB']), flush=True)
    # washing on the lines (part of the yard mesh)
    y = D.objects['yard']; co = next(m[1] for m in MB if m[0] is y); mi = np.empty(len(y.data.polygons), np.int32); y.data.polygons.foreach_get('material_index', mi); cl = [i for i, m_ in enumerate(y.data.materials) if m_.name.split('.')[0] in ('white', 'c1', 'c2')]; fv = np.zeros(len(co), bool)
    for p, k in zip(y.data.polygons, mi):
        if k in cl: fv[list(p.vertices)] = True
    G['wash'] = (y, fv & (co[:, 2] > -(NF-1)*FH-1))
    vin = vinyl('rec'); lm = D.materials.new('label'); lm.use_nodes = True; N, L = lm.node_tree.nodes, lm.node_tree.links; b = N['Principled BSDF']; im = N.new('ShaderNodeTexImage'); im.image = D.images.load(os.path.join(HERE, 'label.png')); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = (.30, .26, .20, 1); L.new(im.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; G['vin'], G['lab'] = vin, lm; G['REC'] = r = D.objects.new('rec', D.meshes.new('rec')); S.collection.objects.link(r)
    # arm of the record player: a thin tube, a slim head, the same line as the pole
    chrome, dark, steel = plain('chrome', (.72, .70, .67), .22, 1.), plain('head', (.012, .012, .014), .32), plain('steel', (.6, .6, .62), .18, 1.); MA = dict(chrome=chrome, dark=dark, steel=steel, sign=house.glow('sign', (1, .42, .12), 5)); B = Bag(); side = np.cross(ODIR, UP); hd = P0-[0, 0, 1.15]; Mh = np.eye(4); Mh[:3, 0], Mh[:3, 1], Mh[:3, 3] = side, ODIR, hd-P0
    T0 = np.eye(4); T0[:3, 3] = -P0; [B.cyl(T0, 'chrome', P0+ODIR*(.85+i*.5)+[0, 0, .012*i], P0+ODIR*(.85+i*.5+.501)+[0, 0, .012*i+.012], .070, n=24) for i in range(24)]; B.cyl(T0, 'dark', P0+ODIR*.80, P0+ODIR*1.02, .105, n=24); G['arm'] = B.flush('arm', MA)
    B.box(Mh, 'chrome', (0, .30, 1.13), (.42, 1.15, .07)); B.box(Mh, 'dark', (0, .12, .83), (.36, .78, .50)); B.box(Mh, 'dark', (0, -.10, .52), (.24, .30, .20)); B.cyl(Mh, 'steel', (0, .02, .44), (0, -.10, .03), .030, .012, 10); B.cyl(Mh, 'chrome', (.20, .02, 1.15), (.50, -.10, 1.22), .022, n=8); B.box(Mh, 'sign', (0, -.272, .84), (.05, .012, .16)); G['head'] = B.flush('head', MA, .025)
    col = D.collections.new('rec_only'); [col.objects.link(o) for o in (r, G['arm'], G['head'])]; G['RL'] = []
    for az, el, w, cc, sz in ((-32, 9.5, 1900, (.50, .67, 1), 8.0), (155, 9., 800, (.50, .66, 1), 6.0), (62, 7., 420, (.60, .74, 1), 1.2)): l = e.light('AREA', (13*math.sin(rad(az)), 13*math.cos(rad(az)), ZC+el), (0, 0, ZC), w, cc, sz); l.light_linking.receiver_collection = col; l.light_linking.blocker_collection = col; G['RL'].append(l)
    G['spill'] = l = e.light('AREA', tuple(H.you_centre+H.you_normal*.12+UP*.2), tuple(H.you_centre+H.you_normal*1.9-UP*1.1), 0, (1, .56, .23), .9); l.visible_glossy = False; l.hide_render = True
    G['spk'] = e.light('POINT', tuple(hd+[0, 0, .22]), (0, 0, 0), 0, (1, .46, .13), .10)
    # the blue window
    bl = D.materials.new('pane'); bl.use_nodes = True; N, L = bl.node_tree.nodes, bl.node_tree.links; N.remove(N['Principled BSDF']); tr = N.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.045, .17, .72, 1); gs = N.new('ShaderNodeBsdfGlossy'); gs.inputs[0].default_value = (.5, .7, 1, 1); gs.inputs[1].default_value = .05; em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.03, .16, .85, 1); em.inputs[1].default_value = .10; m1 = N.new('ShaderNodeMixShader'); m1.inputs[0].default_value = .08; ad = N.new('ShaderNodeAddShader'); L.new(tr.outputs[0], m1.inputs[1]); L.new(gs.outputs[0], m1.inputs[2]); L.new(m1.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], N['Material Output'].inputs[0]); G['panes'] = []
    PW, PH = 1.75, 1.18
    for sx in (-1, 1):
        h = D.objects.new('hinge', None); S.collection.objects.link(h); h.location = (sx*PW, -.05, 3.80); m_ = D.meshes.new('pane'); m_.from_pydata([(0, -PH, 0), (0, PH, 0), (-sx*PW, PH, 0), (-sx*PW, -PH, 0)], [], [(0, 1, 2, 3)]); m_.materials.append(bl); o = D.objects.new('pane', m_); S.collection.objects.link(o); o.parent = h; o.visible_shadow = False; q = [V3(0, -PH, 0), V3(0, PH, 0), V3(-sx*PW, PH, 0), V3(-sx*PW, -PH, 0)]; [B.cyl(I4, 'wood', q[i], q[(i+1) % 4], .042, n=4) for i in range(4)]; B.cyl(I4, 'wood', (0, 0, 0), (-sx*PW, 0, 0), .022, n=4); B.ball(I4, 'enamel', (-sx*(PW-.09), 0, .05), .03); w = B.flush('sash', M, 0, h); G['panes'].append((h, sx, o, w))
    h = G['mine'] = D.objects.new('mine', None); S.collection.objects.link(h); m_ = D.meshes.new('pane'); m_.from_pydata([(-.30, -.4, 0), (.06, -.4, 0), (.06, .4, 0), (-.30, .4, 0)], [], [(0, 1, 2, 3)]); m_.materials.append(bl); o = D.objects.new('pane', m_); S.collection.objects.link(o); o.parent = h; B.box(I4, 'dark', (.07, 0, 0), (.022, .8, .03)); w = B.flush('mine_f', M, 0, h); G['mine_o'] = [o, w]; [setattr(x, 'visible_shadow', False) for x in (o, w)]
    G['moon'] = l = e.light('AREA', (0, 0, 16), (0, 0, 0), 2300, (.18, .38, 1), 14); l.visible_glossy = False; e.world((.016, .034, .095), .5); G['steam'] = steam_mat(); r = np.random.default_rng(21); n = 420; G['sp'] = (LAND+4.4*r.random(n), r.uniform(.4, 1.3, n), np.stack([r.normal(1.7, .9, n), r.normal(0, .8, n), r.uniform(.3, 2.2, n)], 1), r.uniform(.009, .022, n)); n = 500; G['mote'] = np.stack([r.uniform(-7, 7, n), r.uniform(-7, 7, n), r.uniform(-36, 2, n)], 1); G['rest'] = False

def record(t, c):                                      # the vinyl between the grooves: every groove eats its land from the inside until only the edge, the railing, is left
    ph = phi(t); na = 1440; nv = 5; T = np.linspace(0, tau, na+1); d = np.mod(NEED-(T-ph), tau); st, ct = np.sin(T), np.cos(T); D0 = c[2]-ZC; o = G['REC']; VV, FF, MI, k0 = [], [], [], 0; lips = []
    def edge(f):                                       # where the front edge of floor f stands in the picture, measured on the record
        if f < 1: return np.stack([16*st, 16*ct], 1), np.full(na+1, D0)
        R, z = R0F[f], c[2]+f*FH+.12; k = D0/z; return np.stack([c[0]+(R*st-c[0])*k, c[1]+(R*ct-c[1])*k], 1), np.full(na+1, z)
    for f in range(2, NF+1):
        w = opened(np.full(na+1, f), d, ph); w0 = opened(np.full(na+1, f-1), d, ph); out, do = edge(f-1); inn = edge(f)[0] if f < NF else np.zeros((na+1, 2)); depth = D0*(1-w0)+(do-.10)*w0
        rows = np.linspace(0, 1, nv)[:, None]; v = w+(1-w)*rows; X = inn[None]*(1-v[..., None])+out[None]*v[..., None]; q = depth/D0; P = np.concatenate([c[:2]+(X-c[:2])*q[None, :, None], np.broadcast_to((c[2]-depth)[None, :, None], X.shape[:2]+(1,))], -1); P[..., 2] += .012*np.sin(T*2-ph*2)*np.hypot(X[..., 0], X[..., 1])/6*(1-w0)
        ok = (w < .975); kf = np.broadcast_to((ok[:-1] & ok[1:])[None], (nv-1, na)); i = np.arange(nv*(na+1)).reshape(nv, na+1)+k0; F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[kf]; VV.append(P.reshape(-1, 3)); FF.append(F); MI.append(np.zeros(len(F), np.int32)); k0 += nv*(na+1)
        if f < NF: lips.append((P, w)); continue
        r = np.linspace(0, 1.62, 13)[:, None]; X = np.stack([r*st, r*ct, 0*(r*st)+ZC+.02], -1); kp = r >= w[None]*np.hypot(*out.T)[None]; i = np.arange(13*(na+1)).reshape(13, na+1)+k0; F = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1)[kp[1:, :-1] & kp[1:, 1:]]; VV.append(X.reshape(-1, 3)); FF.append(F); MI.append(np.ones(len(F), np.int32)); g = T-ph; UV = np.stack([.5+.5*r/1.62*np.sin(g), .5+.5*r/1.62*np.cos(g)], -1).reshape(-1, 2); uv0 = k0      # the label lies on the run-out
    V, F, MI = np.concatenate(VV), np.concatenate(FF), np.concatenate(MI); o.hide_render = not len(F)
    if len(F):
        me = D.meshes.new('rec'); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32)); me.update(); me.materials.append(G['vin']); me.materials.append(G['lab']); me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); U = np.zeros((len(V), 2)); U[uv0:uv0+len(UV)] = UV; u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', U[F.ravel()].astype(np.float32).ravel()); old = o.data; o.data = me; D.meshes.remove(old)
    for P, w in lips:                                  # a groove that is just opening has a hot edge
        h = np.clip(w/.05, 0, 1)*np.exp(-((w-.05)/.22).clip(0)**2)*np.exp(-((np.mod(T-NEED+.3, tau)-.3)/.45).clip(0)**2); idx = np.flatnonzero(h > .02)
        for r_ in np.split(idx, np.flatnonzero(np.diff(idx) > 1)+1):
            if len(r_) > 6: line(P[0][r_]+[0, 0, .02], .010+.012*h[r_], h[r_][:, None]*V3(5.5, 2.6, .75))

def building(t, c, sash=(0., 0.), still=False):
    """write every vertex; still = the house as it stands"""
    H = G['H']; ph = phi(t); done = still or ph >= PHE-1e-4; ws, wm = G['wash']
    def hinged(co, h): a = H.sash0+(-rad(sash[0]) if h == 0 else rad(sash[1])); m = np.array(Matrix.Translation(H.sash[h].location)@Matrix.Rotation(a, 4, 'Z')); return co@m[:3, :3].T+m[:3, 3]
    for o, co, fl, dd, h in G['MB']:
        if done and G['rest'] and o is not ws and h is None: continue
        P = co if h is None else hinged(co, h); da = dd if h is None else material_angle(P)
        if o is ws: P = P.copy(); q = P[wm]; lz = np.where(q[:, 2] > -15, -12+1.9, -21+1.9); dn = np.clip(lz-.25-q[:, 2], 0, 2); s = .055*dn*np.sin(t*2.1+q[:, 0]*1.1+q[:, 1]*.8+dn*1.6)+.03*dn*np.sin(t*3.7+q[:, 0]*2.3); P[wm] = q+s[:, None]*V3(.6, .8, 0)
        if done: Y = P; vel = np.zeros_like(P)
        else: Y, _ = warp(P, fl, da, t, c); Y1, _ = warp(P, fl, da, t+.01, c); vel = (Y1-Y)/.01; vel *= np.minimum(1, 26/(np.linalg.norm(vel, axis=1)+1e-6))[:, None]
        o.data.vertices.foreach_set('co', Y.astype(np.float32).ravel()); o.data.attributes['velocity'].data.foreach_set('vector', vel.astype(np.float32).ravel()); o.data.update()
    for o, p in G['LB']:
        if done: o.location = p; continue
        Y, g = warp(p[None], floor_of(p[2:3]), material_angle(p[None]), t, c); o.location = Y[0]; g = float(g[0]); o.data.energy = o.data.energy*g**1.6*(1+.8*math.exp(-((g-.62)/.17)**2))+1e-5; o.hide_render = o.hide_render or g < .01
    G['rest'] = done
def steam(t, cam, k):
    H = G['H']; G['steam_map'].inputs['Location'].default_value = (.10*t, .05*t, -.40*t); G['steam_em'].inputs[1].default_value = 1.05; G['steam_k'].inputs[1].default_value = .85*k
    if k < .02: return
    cam = V3(*cam); V = []
    for p, key, s in H.steam:
        inw = unit(-p*[1, 1, 0])
        for h in (.35, 1.15):
            c = p+[0, 0, h]+inw*(.2+.3*h); d = cam-c; n = np.linalg.norm(d); d /= n; u = unit(np.cross(d, [.02, 1, .1])); v = np.cross(d, u); r = s*(.38+.26*h)*1.15
            if n < 1.6: continue
            V += [c+(x*u+y*v)*r for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    me = D.meshes.new('tmp'); n = len(V)//4; me.from_pydata([tuple(v) for v in V], [], [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)]); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', np.tile([0, 0, 1, 0, 1, 1, 0, 1], n).astype(np.float32)); me.materials.append(G['steam']); o = D.objects.new('tmp', me); G['S'].collection.objects.link(o); o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
def motes(t, c, k):
    P = G['mote'].copy(); P[:, 2] = np.mod(P[:, 2]+36+.5*t, 38)-36; P[:, 0] += .3*np.sin(t*.7+P[:, 1]*3); d = np.linalg.norm(P-c, axis=1); q = (np.hypot(P[:, 0], P[:, 1]) < 9.2-.12*np.abs(P[:, 2])) & (d > 2.2); n = q.sum(); s = .006+.0008*d[q]
    if n and k > .02: e.curls('tmp', P[q], s, GOLD*(2.0*k)*np.ones((n, 3)), s*.22, G['ml'], 7, (.8, 3.), 77)

KO = [[124.33, 0, -.40, 5.60], [125.6, 0, -.42, 5.42], [127.4, -.05, -.46, 4.55], [129.35, -.08, -.50, 4.6], [130.2, -.10, -.50, 3.9], [131.1, -.35, -.30, .9], [131.9, -.90, .20, -4.4], [132.6, -1.35, .60, -7.6], [133.2, -1.55, .80, -8.9]]
def homely(f, j): x = math.sin(f*12.9898+j*78.233)*43758.5453; x -= math.floor(x); return (.05 if x < .24 else .40+1.05*x) if f < 13 else 1.          # some families are out, some have every lamp on
def then_common(t, over):
    H = G['H']; [setattr(o, 'hide_render', not over) for o in G['RL']+[G['arm'], G['head'], G['REC']]]; [setattr(x, 'hide_render', not (over and t < 126.4)) for p in G['panes'] for x in p[2:]]; G['spk'].hide_render = G['spill'].hide_render = True; [setattr(o, 'hide_render', True) for o in G['mine_o']]
def s_over(t, fr):
    H = G['H']; then_common(t, True); c = V3(*keyed(t, KO)); on = t >= LAND; H.light(lambda f, j: homely(f, j)*on, t); H.you(30, 50, .6*on); G['back'].hide_render = True
    cull(0, 99)
    for m in G['MB']: m[0].hide_render = not on
    building(t, c, (30, 50)) if on else [setattr(o, 'hide_render', True) for o, _ in G['LB']]
    record(t, c); G['REC'].hide_render |= phi(t) > PHE-rad(1.5); hd = P0-[0, 0, 1.15]; lf = ip(t, [120, 124.9, LAND, 135], [1.5, 1.5, 0, 0]); POLE = 130.35; sw = f1(POLE-.45, POLE, t); after = t >= POLE
    G['arm'].matrix_world = Matrix.Translation(P0+[0, 0, lf])@Matrix((np.outer(ODIR, ODIR)*(1-.55*sw)+(np.eye(3)-np.outer(ODIR, ODIR))*(1-.55*sw)).tolist()).to_4x4(); G['head'].matrix_world = Matrix.Translation(P0+[0, 0, lf-.20*sw])@Matrix.Scale(1-.86*sw, 4); G['arm'].hide_render = G['head'].hide_render = after; k = 0. if not after else 1+.9*bump(t-POLE, 3.); H.pole(0, k*.9); [setattr(o, 'hide_render', not after) for o in G['pole']]
    on_ = float(on)*(1-sw); s = G['spk']; s.hide_render = on_ < .01; s.data.energy = 90*on_*(1+.2*math.sin(t*57))+420*bump(t-LAND, 9.)+1e-4
    b, life, v, sz = G['sp']; a = t-b; k = (a > 0) & (a < life)
    if k.any() and not after: x = a[k][:, None]; w = v[k]; dr = (1-np.exp(-1.3*x))/1.3; tn = V3(math.cos(NEED), -math.sin(NEED), 0); rn = V3(math.sin(NEED), math.cos(NEED), 0); P = hd+[0, 0, .08]+tn*w[:, :1]*dr+rn*w[:, 1:2]*dr+UP*(w[:, 2:]*dr); f = np.exp(-x/.3); q = sz[k]*np.clip((life[k]-a[k])/.4, 0, 1)+1e-4; e.curls('tmp', P, q, f*V3(7, 3, .8)+(1-f)*GOLD*1.3, q*.22, G['ml'], 7, (.8, 3.), 1+fr)
    if t < 126.4:
        for h, sx, o, w in G['panes']: animate(h, fr, lambda t_: setattr(h, 'rotation_euler', (0, -sx*rad(98)*f1(124.62, 125.55, t_)**.8, 0)), 'rotation_euler')
    steam(t, c, f1(130.2, 131.2, t)); motes(t, c, f1(126, 130, t)*.8)
    def cam(t_): p = keyed(t_, KO); x = f1(130.6, 133.0, t_); return p, lookdown(p, (.02+.98*x, .035+.60*x)), ip(t_, [124, 129.4, 130.5, 133.1], [0, .0, .02, .42]), 19, V3(0, 1, 0)
    shoot_cam(fr, cam, ip(t, [124, 127.5, 129.4, 131, 133], [c[2]-ZC, c[2]-ZC, 14, 14, 10]), 5.6, ip(t, [124.3, 126, 129.4, 131, 133], [.55, .55, .70, .85, .95]))
s_fall = s_over
def s_you(t, fr):                                      # the window opposite: dark, a lamp, a crack, half a beat, a little more
    H = G['H']; then_common(t, False); H.pole(0, .0); [setattr(o, 'hide_render', True) for o in G['pole']]; [setattr(m[0], 'hide_render', bool(m[0].get('cull', 0))) for m in G['MB']]; lamp = f1(127.46, 127.56, t)*(1-.45*math.exp(-abs(t-127.62)*34))
    def ang(t_): a = 19*(1-math.exp(-max(0, t_-128.0)*13)); x = max(0, t_-128.47); b = 1-math.exp(-x*5.2)*(1+5.2*x*.55); return (a+48*b, a+46*b)
    op = ang(t); o_ = op[1]/65; near = lambda f, j: abs(f-YOU[0])+.7*abs(j-YOU[1]); H.light(lambda f, j: .0 if (f, j) == (YOU[0], YOU[1]+1) else .10+.10*min(1., near(f, j)/5), t); cull(1, 5); cull_after(1, 5); H.you(0, 0, lamp); H.you_lamp.data.energy = 130*lamp+1e-5; H.you_glow.color = (2.2*lamp, 0, 0, 1); G['back'].hide_render = lamp < .01; G['back'].data.energy = 78*lamp+1e-5; building(t, V3(0, 0, 5), op, True); steam(t, H.me_eye, .35); curtain(t, f1(128.5, 129.0, t)*.9+.06*f1(128.0, 128.2, t))
    s = G['spill']; s.hide_render = o_ < .01; s.data.energy = 1e-4+lamp*(80*min(1, o_*4)+300*o_)
    ax = unit(H.you_centre-H.me_eye); sd = np.cross(ax, UP)
    def cam(t_): lean = f1(128.40, 129.45, t_); p = H.me_eye+ax*(.15*(t_-127.3)+.55*lean)+sd*(.10*lean)+UP*(.12-.06*lean); return p, H.you_centre+UP*(-.08-.04*lean), .010*lean, ip(t_, [127.2, 129.5], [180, 198]), UP
    c0 = H.me_eye+UP*.12; h = G['mine']; h.matrix_world = Matrix(np.column_stack([np.append(sd, 0), np.append(UP, 0), np.append(ax, 0), np.append(c0+ax*1.5-sd*.215, 1)]).tolist()); [setattr(o, 'hide_render', False) for o in G['mine_o']]
    shoot_cam(fr, cam, float(np.linalg.norm(H.you_centre-H.me_eye))-.5, 2.8, .85)

# =====================================================================  TONIGHT  =====================================================================
WARM = V3(1., .60, .26); TIP0 = P0-[0, 0, .24]
def cyl(f, j, x=0., y=0., z=0.): return V3((j+.5)/NB*tau+math.atan2(x, RAD(f)+y), math.hypot(RAD(f)+y, x), z-f*FH)
def pol(p): return V3(math.atan2(p[0], p[1]) % tau, math.hypot(p[0], p[1]), p[2])
def xyz(c): return V3(c[1]*math.sin(c[0]), c[1]*math.cos(c[0]), c[2])
def now_setup():
    S = new_scene(int(A.spp)); S.render.use_persistent_data = True; H = G['H'] = house.build('now'); soften(H, .55, .74); G['win'] = {}; G['sp'] = []; q = np.random.default_rng(9)
    for (f, j), b in H.bay.items():
        if not b['G'] or f > 12: continue
        o = b['G']; n = len(o.data.vertices); c = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', c); Mb = bay_frame(f, j); c = (c.reshape(-1, 3)-Mb[:3, 3])@Mb[:3, :3]; lo, hi = c.min(0), c.max(0); G['win'][(f, j)] = (float(lo[0]+hi[0])/2, float(hi[0]-lo[0]), float(lo[2]+hi[2])/2, float(hi[2]-lo[2])); x, w, z, h = G['win'][(f, j)]
        l = e.light('AREA', tuple(Mb[:3, :3]@V3(x, DEPTH-.20, z)+Mb[:3, 3]), tuple(Mb[:3, :3]@V3(x, 0, z-1.25)+Mb[:3, 3]), 1, ([(1, .56, .24), (1, .64, .32), (1, .50, .19)] if f < 8 else [(1, .38, .09), (1, .46, .14), (1, .32, .07)])[int(q.integers(0, 3))], w*.9); l.visible_glossy = False; G['sp'].append((l, f, j, q.uniform(9, 17)))
    for o in H.objects:                                # the plain boxes on the cupboards look like toy blocks from close by: push them into the cupboard
        if o.type != 'MESH' or not o.name.startswith('floor'): continue
        n = len(o.data.vertices); c = np.empty(n*3, np.float32); o.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); f = int(o.name[5:]); j = np.floor(np.arctan2(c[:, 0], c[:, 1]) % tau/tau*NB).astype(int); a = (j+.5)/NB*tau; y = c[:, 0]*np.sin(a)+c[:, 1]*np.cos(a)-RAD(f); z = c[:, 2]+f*FH; k = (y > 1.26) & (y < 1.54) & (z > 1.096) & (z < 1.30); c[k, 2] = -f*FH+1.05; o.data.vertices.foreach_set('co', c.ravel()); o.data.update()
    G['moon'] = e.light('AREA', (0, 0, 16), (0, 0, 0), 1500, (.32, .52, 1), 14); G['moon'].visible_glossy = False; e.world((.012, .028, .080), 1.1)
    m = house.glow('spark', (1, .66, .32), 60); B = Bag(); B.ball(I4, 'spark', (0, 0, 0), .034, 1., 20); G['ball'] = B.flush('ball', {'spark': m}); G['ball'].color = (1, 0, 0, 1); G['ball'].visible_shadow = False; l = D.lights.new('small', 'POINT'); l.color = (1, .60, .27); l.shadow_soft_size = .05; G['small'] = o = D.objects.new('small', l); S.collection.objects.link(o); o.visible_camera = False; o.visible_glossy = False
    y = D.objects['yard']; n = len(y.data.vertices); c = np.empty(n*3, np.float32); y.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3); zb = -(NF-1)*FH-3.4; k = (np.hypot(c[:, 0], c[:, 1]) < 1.27) & (c[:, 2] > zb+.01) & (c[:, 2] < zb+.60); c[k, 2] = zb-.3; y.data.vertices.foreach_set('co', c.ravel()); y.data.update()
    for o in (H.tip_obj, G['ball']): b = o.modifiers.new('s', 'SUBSURF'); b.levels = b.render_levels = 2; [setattr(x, 'use_smooth', True) for x in o.data.polygons]
    G['deep'] = e.light('POINT', (0, 0, -34.5), (0, 0, 0), 0, (1, .40, .10), .8); r = np.random.default_rng(4); G['air'] = np.stack([r.uniform(-9, 9, 900), r.uniform(-9, 9, 900), r.uniform(-36, 4, 900)], 1); G['airs'] = r.uniform(.3, 1., 900)
    lit = lambda f, a, n: [j % NB for j in range(a, a+NB) if (f, j % NB) in G['win']][:n]; G['r3'], G['r5'], G['r6'], G['r7'] = lit(3, 4, 4), lit(5, 8, 7), lit(6, 10, 6), lit(7, 17, 4); print('FRAME info', G['r3'], G['r5'], G['r6'], G['r7'], {k: [round(x, 2) for x in G['win'][k]] for k in [(3, G['r3'][0]), (7, G['r7'][1])]}, flush=True)
    # the window that is mistaken for yours: one leaf on a hinge
    f, j = G['wrong'] = (7, G['r7'][1]); x, w, z, h = G['win'][(f, j)]; Mb = bay_frame(f, j); g = G['leaf'] = D.objects.new('leafh', None); S.collection.objects.link(g); G['leafM'] = Matrix(Mb.tolist())@Matrix.Translation((x+w/2, DEPTH-.135, z)); ww = w*.5; k = .05; M = dict(H.mats); M['tint'] = plain('tint', (0, 0, 0), .1); N, L = M['tint'].node_tree.nodes, M['tint'].node_tree.links; N.remove(N['Principled BSDF']); t1 = N.new('ShaderNodeBsdfTransparent'); t1.inputs[0].default_value = (.34, .25, .17, 1); g1 = N.new('ShaderNodeBsdfGlossy'); g1.inputs[1].default_value = .03; mx = N.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .10; L.new(t1.outputs[0], mx.inputs[1]); L.new(g1.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], N['Material Output'].inputs[0])
    for a, b in (((-k/2, 0, 0), (k, .04, h)), ((-ww+k/2, 0, 0), (k, .04, h)), ((-ww/2, 0, h/2-k/2), (ww, .04, k)), ((-ww/2, 0, -h/2+k/2), (ww, .04, k)), ((-ww/2, 0, h*.18), (ww, .03, .03))): B.box(I4, 'wood', a, b)
    B.box(I4, 'enamel', (-ww+k/2, -.03, 0), (.02, .03, .10)); B.flush('leaf', M, .004, g); B.box(I4, 'tint', (-ww/2, 0, 0), (ww-.02, .006, h-.02)); B.flush('leafglass', M, 0, g).visible_shadow = False
    G['slit'] = l = e.light('AREA', tuple(Mb[:3, :3]@V3(x+.02, DEPTH-.16, z)+Mb[:3, 3]), tuple(Mb[:3, :3]@V3(x-.9, .1, z-.7)+Mb[:3, 3]), 0, (1, .52, .20), .22); l.visible_glossy = False
    G['web'] = weave()

def windows(t, fn, lo=0, hi=99):                       # fn(f, j) -> 0..1.3
    cull(lo, hi); G['H'].light(fn, t); cull_after(lo, hi)
    for l, f, j, en in G['sp']: k = float(fn(f, j)); l.data.energy = en*k+1e-5; l.hide_render = k < .006 or not lo <= f <= hi
def off(t, t0, d=.40): x = (t-t0)/d; return 1. if x <= 0 else 0. if x >= 1 else (1-x)**2*(1-.35*math.sin(x*9)**2)          # a household puts its light out
def tap(t, t0): x = abs(t-t0); return max(0., 1-x/.085)
def small(t, fr, path, k=1., power=16., size=1.):      # the light of the needle, on its way
    animate(G['ball'], fr, lambda t_: setattr(G['ball'], 'location', path(t_)), 'location'); G['ball'].scale = (size,)*3; G['ball'].color = (k, 0, 0, 1); G['ball'].hide_render = k < .01; o = G['small']; p = path(t); o.location = p; o.data.energy = power*k+1e-5; o.hide_render = k < .01; return p
def thread(P, t, light, taps=(), r=.0042, dim=.30, sag=.10, n=49):
    """P: attached points in order, the last one is the light. The youngest stretch trembles after a knock and a glint runs back along it"""
    G['defer'] = lambda eye: _thread(P, t, light, taps, r, dim, sag, n, eye)
def _thread(P, t, light, taps, r, dim, sag, n, eye):
    P = [np.asarray(p, float) for p in P]; u = np.linspace(0, 1, n)[:, None]; age = [t-x for x in taps if t >= x]; back = 0.
    for i in range(len(P)-2, -1, -1):
        a, b = P[i], P[i+1]; ln = np.linalg.norm(b-a)
        if ln < 1e-3: continue
        q = a*(1-u)+b*u; w = np.sin(u[:, 0]*math.pi); q[:, 2] -= sag*min(1., ln/3)*4*(u*(1-u))[:, 0]; side = unit(np.cross(b-a, UP)); s_ = back+ln*(1-u[:, 0]); gl = np.zeros(n)
        for x in age: am = .055*math.exp(-3.2*x)*min(1, ln/2)/(1+.6*(len(P)-2-i)); q += (am*np.sin(3*math.pi*u[:, 0]-x*46)*w)[:, None]*UP+(am*.7*np.sin(2*math.pi*u[:, 0]-x*39)*w)[:, None]*side; gl += np.exp(-((s_-x*7.5)/.28)**2)*math.exp(-x*1.1)
        near = np.exp(-(np.linalg.norm(q-light, axis=1)/.55)**2); line(q, r*np.clip(np.linalg.norm(q-eye, axis=1)/3.2, .12, 3.)*(1+.8*gl+.4*near), (dim*SILK)*(1+.35*np.sin(s_*5.1+i))[:, None]+(2.2*near)[:, None]*WARM+(5.*gl)[:, None]*V3(1, .82, .56)); back += ln
def air(t, c, k=1.):                                   # frozen air
    P = G['air'].copy(); P[:, 2] = np.mod(P[:, 2]+36-.18*t, 40)-36; P[:, 0] += .15*np.sin(t*.4+P[:, 1]*2); d = np.linalg.norm(P-c, axis=1); q = (np.hypot(P[:, 0], P[:, 1]) < 9-.12*np.abs(P[:, 2])) & (d > 1.6) & (d < 16); n = q.sum(); s = (.004+.0006*d[q])*G['airs'][q]
    if n: e.curls('tmp', P[q], s, SILK*(.55*k*G['airs'][q])[:, None], s*.4, G['ml'], 5, (.5, 2.), 7)
def sill(f, j, y=.34, z=1.10): return cyl(f, j, G['win'][(f, j)][0], DEPTH-y, z)
def route(t, K):                                       # K: rows of time, angle, radius, height
    K = np.asarray(K, float); return xyz([ip(t, K[:, 0], K[:, i]) for i in (1, 2, 3)])
def now_common(t, lampk=1., yaw=0.):
    G['slit'].hide_render = True; G['leaf'].matrix_world = G['leafM']; G['deep'].hide_render = True; G['moon'].data.energy = 1500; G['H'].you(0, 0, 0); G['H'].pole(yaw, lampk); G['H'].tip_obj.color = (.16*lampk, 0, 0, 1)
def follow(fr, t, cam, focus, f=2.8, ex=.9): shoot_cam(fr, cam, focus, f, ex)

def s_lamp(t, fr):                                     # the light leaves my lamp, asks at the first window, waits half a beat; nobody
    now_common(t, .75); w = (3, G['r3'][1]); v = (3, G['r3'][2]); T1, T2 = 134.80, 135.27; a, b = sill(*w, .40, 1.34), sill(*v, .40, 1.34); s0 = pol(TIP0); m = (s0+a)/2+[0, 0, .42]
    K = [[133.16, *s0], [134.0, *m], [134.72, *a], [T2+.10, *a], [135.75, *((a+b)/2+[0, -.55, .16])], [136.3, *b]]
    path = lambda t_: route(t_, K)+unit(xyz(a)*[1, 1, 0])*.15*tap(t_, T1); p = small(t, fr, path, f1(133.10, 133.22, t), 15*(1+2.0*bump(t-T1, 9))); st = xyz(sill(*w, .30, 1.06)); att = t >= T1
    windows(t, lambda f, j: (.55 if f == 3 else .38)*(off(t, T2+.02) if (f, j) == w else 1.)*(1+.5*bump(t-T1, 7)*((f, j) == w)), 1, 5); thread([TIP0]+([st] if att else [])+[p], t, p, (133.16, T1), .0021, .26); air(t, p)
    def cam(t_): u = f1(133.1, 134.9, t_); d = f1(134.6, 136.2, t_); q = route(t_-.10, K); g = f1(133.05, 133.7, t_); ang = s0[0]-.16+(a[0]-s0[0]+.20)*u+.12*d; c = xyz([ang, 4.75+2.95*u, -7.98+.72*u]); return c, (TIP0+V3(0, 0, .05))*(1-g)+(q*.7+xyz(a)*.3+UP*.10*u)*g, 0., 34+2*u, UP
    c = V3(*cam(t)[0]); follow(fr, t, cam, float(np.linalg.norm(p-c)), 2.4, 1.0)
def s_rows(t, fr):                                     # from window to window, floor after floor, one every half beat
    now_common(t, .7); r5, r6 = G['r5'], G['r6']; seq = [(5, j) for j in r5[:4]]+[(6, r6[-1] if False else next((j for j in r6 if j >= r5[3]), r6[-1]))]; T = [135.50, 135.97, 136.44, 136.91, 137.38]; K = [[135.0, *(sill(*seq[0], .4, 1.34)-[.25, 0, 0])]]
    for i, (w, x) in enumerate(zip(seq, T)):
        a = sill(*w, .40, 1.34); K += [[x-.02, *a], [x+.07, *a]]
        if i < 4: b = sill(*seq[i+1], .40, 1.34); K.append([x+.27, *((a+b)/2+[0, -.75 if seq[i+1][0] == w[0] else -2.3, .22])])
    K.append([137.9, *(sill(*seq[-1], 1.0, 1.4)+[.2, 0, 0])]); rn = lambda t_: unit(route(t_, K)*[1, 1, 0]); path = lambda t_: route(t_, K)+rn(t_)*.15*sum(tap(t_, x) for x in T); p = small(t, fr, path, 1., 26*(1+1.6*max(bump(t-x, 9) for x in T)), 1.7); done = {w: x+.16 for w, x in zip(seq, T)}
    def lv(f, j):
        if (f, j) in done: return .75*off(t, done[(f, j)], .30)
        if f <= 4: return 0. if (f*7+j*5) % 9 else .35
        if f == 5: return 0. if j < seq[0][1] else .6
        return .6
    windows(t, lv, 2, 8); st = [xyz(sill(*w, .30, 1.06)) for w, x in zip(seq, T) if t >= x]; first = xyz(cyl(5, seq[0][1]-3, 0, DEPTH-.3, 1.06)); thread([first]+st+[p], t, p, [x for x in T if x > t-1.2], .0026, .34, .14); air(t, p); am, zm = (cyl(5, seq[1][1])[0]+cyl(5, seq[2][1])[0])/2, -5*FH+.9
    def cam(t_): u = (t_-135.9)/1.7; q = pol(route(t_-.12, K)); k = .35+.45*f1(136.6, 137.3, t_); an = am+k*(q[0]-am); return xyz([am+math.pi-.05+.05*u, 1.2-.5*u, zm+1.1-.5*u]), xyz([an, 9.5, zm+.25*(q[2]-zm)-.1*u]), 0., 36, UP
    c = V3(*cam(t)[0]); follow(fr, t, cam, float(np.linalg.norm(p-c)), 2.0, 1.0)
def s_wrong(t, fr):                                    # a window opens a crack; the light runs to it; the second push does not come
    now_common(t, .7); w = G['wrong']; w0 = (7, G['r7'][0]); x, ww, z, h = G['win'][w]; TO, TA, TW, TB = 137.85, 138.55, 139.02, 139.25; f, j = w; a = cyl(f, j, x-.13, DEPTH-.62, z+.02); n = cyl(f, j, x-.09, DEPTH-.50, z+.05); b = sill(*w0, .42, 1.34); far = cyl(f, j, x+2.3, DEPTH-1.45, z+.22)
    K = [[137.4, *(b-[.10, 0, -.05])], [137.60, *b], [137.98, *(b+[.015, -.05, .04])], [138.28, *((a+b)/2+[0, -.45, .14])], [TA, *a], [138.80, *n], [139.12, *n], [139.55, *(a+[.01, -.30, -.06])], [140.3, *far]]; hope = f1(TA, TA+.1, t)*(1-f1(TW, TW+.2, t)); path = lambda t_: route(t_, K)+UP*.012*math.sin(t_*34)*hope; p = small(t, fr, path, 1.-.30*f1(TW, 139.5, t), 6.5*(1+.9*f1(TO, TA, t)*(1-f1(TW, 139.3, t))))
    ang = 23*(1-math.exp(-max(0, t-TO)*11))*(1-.0*f1(139.2, 139.5, t)); G['leaf'].matrix_world = G['leafM']@Matrix.Rotation(rad(ang), 4, 'Z'); k = off(t, 139.32, .5); s = G['slit']; s.hide_render = ang < .3 or k < .01; s.data.energy = 20*ang/23*k+1e-4
    windows(t, lambda f_, j_: 0. if (f_, j_) == w0 else ((.24+.16*min(1, ang/23))*k if (f_, j_) == w else 0. if f_ < 7 or (f_ == 7 and j_ < j) else .5), 5, 9); st = [xyz(sill(*w0, .30, 1.06))]+([xyz(cyl(f, j, x-.02, DEPTH-.30, 1.06))] if t > 139.12 else []); thread([xyz(cyl(7, w0[1]-2, 0, DEPTH-.3, 1.06))]+st+[p], t, p, (137.5, TA), .0022, .28); air(t, p)
    wp = xyz(cyl(f, j, x, DEPTH-.2, z)); mid = xyz((a+b)/2)
    def cam(t_): u = f1(137.95, 138.95, t_); d = f1(139.15, 140.3, t_); q = route(t_-.08, K); c0 = xyz(cyl(f, j-1, .55, -3.1, z+.55)); c1 = xyz(cyl(f, j, x-.42+.25*d, .16-.10*d, z+.26)); g = .28+.42*d; m0 = xyz((b+cyl(f, j, x, DEPTH-.4, z))/2)*.85+q*.15; return c0*(1-u)+c1*u, m0*(1-u)+(wp*(1-g)+q*g)*u, 0., 29-1.0*u, UP
    c = V3(*cam(t)[0]); follow(fr, t, cam, float(np.linalg.norm(p-c)), 2.4, 1.0)

# ---------- the web ----------
AY = (YOU[1]+.5)/NB*tau; ZW = -3*FH+1.09; RW = RAD(3)-.02; HUB = V3(3.9*math.sin(AY), 3.9*math.cos(AY), ZW-.30); NSP = 36; TURNS = 21; SPIN, W0T, W1T = rad(238), 139.9, 143.55
def weave():
    r = np.random.default_rng(13); an = np.sort((np.arange(NSP)+r.uniform(-.28, .28, NSP))/NSP*tau); rim = np.stack([RW*np.sin(an), RW*np.cos(an), 0*an+ZW], 1); m = 8; tt = r.uniform(-.35, .35, TURNS); C = []
    for k in range(TURNS):                             # each cell of the web is one short sagging thread; b: the moment the light passes it
        for i in range(NSP):
            u = np.linspace(0, 1, m+1)[:, None]; w0, w1 = ((k+(i+x)/NSP+tt[k]*.35)/TURNS for x in (0, 1)); g0, g1 = (.055+.90*max(0, x)**.88 for x in (w0, w1)); a, b = HUB+(rim[i]-HUB)*g0, HUB+(rim[(i+1) % NSP]-HUB)*g1; P = a*(1-u)+b*u; sg = r.uniform(.018, .040)*np.linalg.norm(P[0]-HUB)*np.sin(u[:, 0]*math.pi); P += (HUB-P)/(np.linalg.norm(HUB-P, axis=1)[:, None]+1e-6)*sg[:, None]; gm = (g0+g1)/2; P[:, 2] -= .30*4*gm*(1-gm)*.6; lap = max(0, (1-gm)*2.75-.45)+r.uniform(0, .16); C.append((P, an[i]+lap*tau, gm, r.random()))
    return dict(an=an, rim=rim, P=np.stack([c[0] for c in C]), b=np.array([c[1] for c in C]), g=np.array([c[2] for c in C]), q=np.array([c[3] for c in C]))
def sweep(t): return SPIN*(t-W0T)                      # how far the light has walked around the well
def s_web(t, fr):                                      # the threads have become one web over the whole well
    KW = [[139.9, 1.6, .5, -5.4], [140.6, 1.1, .2, -3.9], [142.0, .3, -.35, 1.6], [143.2, 0, -.45, 4.4], [144.2, -.10, -.52, 5.0]]
    eye = V3(*keyed(t, KW)); thin = lambda X: np.clip(np.linalg.norm(X-eye, axis=-1)/11, .16, 1.15)
    now_common(t, .9); Wb = G['web']; A0 = rad(120); ph = sweep(t); end = sweep(W1T); q2 = f1(W1T-.25, 144.05, t); rel = lambda a: np.mod(a-A0, tau)
    def path(t_): x = min(sweep(t_), end+.4); f = 3+5.2*x/end; k = f1(W1T-.35, 144.0, t_); c = xyz([A0+x, RAD(f)-.55, -f*FH+1.25+.9*0]); return c*(1-k)+(xyz([AY, RW-.3, ZW+.12]))*k
    p = small(t, fr, path, 1., 110, 3.8)
    def lv(f, j):
        if f <= 3: return 0.
        if f <= 8: x = ph-(f-4)*end/5.0-rel((j+.5)/NB*tau)*(end/5.0)/tau; return 1.8*float(1-sm(0, .5, x))
        return 1.6
    windows(t, lv); G['deep'].hide_render = False; G['deep'].data.energy = 150; G['moon'].data.energy = 330; new = ph+.10-(rel(Wb['b'] % tau)+np.floor(Wb['b']/tau)*tau); new = np.where(new < 0, -1, new); k = new > 0; vib = .020*np.exp(-new[k]*2.2)*np.sin(new[k]*30); P = Wb['P'][k]+(vib[:, None]*np.sin(np.linspace(0, 1, 9)*math.pi))[..., None]*UP; hot = np.exp(-new[k]/.22); shine = .20+.34*np.sin(Wb['b'][k]*3+Wb['q'][k]*2)**2+.18*(Wb['q'][k] > .93)*4
    line(P, (.0052*(1+.6*hot))[:, None]*thin(P), ((shine[:, None]*SILK)+(2.4*hot[:, None])*WARM)[:, None]) if k.any() else None; u = np.linspace(0, 1, 33)[:, None]; age = ph-rel(Wb['an'])
    for i in range(NSP):
        if age[i] > 0: g = min(1, age[i]/.25); R_ = Wb['rim'][i]*(1-u*g)+HUB*(u*g); R_[:, 2] -= .30*4*(u*(1-u))[:, 0]*.6; line(R_, .0062*thin(R_), SILK*(.42+.12*math.sin(i*2.3))+WARM*1.6*math.exp(-age[i]/.3))
    a = rel(p[None, 0]*0+math.atan2(p[0], p[1]))[0]; s = np.linspace(0, 1, 49)[:, None]; hb = HUB*(1-s)+p*s; hb[:, 2] -= .25*4*(s*(1-s))[:, 0]; line(hb, .0070*thin(hb)*(1+.5*s[:, 0]), SILK*.8+WARM*(3.5*s**3)); air(t, V3(0, 0, 0), .8); lp = V3(*TIP0); s = np.linspace(0, 1, 33)[:, None]; q_ = lp*(1-s)+HUB*s; q_[:, 2] -= .35*4*(s*(1-s))[:, 0]; line(q_, .0070*thin(q_), SILK*.5+WARM*1.3*(1-s)**2)
    def cam(t_): c = keyed(t_, KW); x = 1-f1(139.9, 141.8, t_); return c, (c[0]+1.2*x*math.sin(A0+.95)+.02, c[1]+1.2*x*math.cos(A0+.95)+.035, c[2]-1), .30*x-.03*f1(142, 144.2, t_), 19, V3(0, 1, 0)
    c = V3(*cam(t)[0]); follow(fr, t, cam, c[2]-ZW, 9., .8)
def s_shut(t, fr):                                     # your window: narrow left, wide right.  Shut.
    now_common(t, .7); H = G['H']; T1, T2 = 144.41, 146.05; x0 = H.wx-H.ww/2+H.ww*.34; f, j = YOU; a = cyl(f, j, x0+.10, DEPTH-.34, 1.36); K = [[143.9, *cyl(f, j, x0+2.3, -.55, 1.75)], [T1-.05, *a], [T1+.12, *a], [145.4, *(a+[.012, -.06, .02])], [T2-.08, *(a+[.012, 0, .02])], [T2+.12, *(a+[.012, 0, .02])], [147.3, *(a+[.006, -.10, -.03])]]
    path = lambda t_: route(t_, K)+unit(H.you_centre*[1, 1, 0])*(.15*tap(t_, T1)+.10*tap(t_, T2)); dim = 1-.35*f1(144.9, 147.2, t); p = small(t, fr, path, dim, 13*(1+1.6*bump(t-T1, 9)+.9*bump(t-T2, 9))); windows(t, lambda f_, j_: 0., 1, 5); st = xyz(cyl(f, j, x0-.05, DEPTH-.28, .99)); hb = HUB*1.
    thread([hb]+([st] if t >= T1 else [])+[p], t, p, (T1, T2), .0024, .32, .16); Wb = G['web']; k = np.abs(np.angle(np.exp(1j*(np.mod(Wb['an'], tau)-AY)))) < .75; u = np.linspace(0, 1, 33)[:, None]
    for i in np.flatnonzero(k): R_ = Wb['rim'][i]*(1-u)+HUB*u; R_[:, 2] -= .18*4*(u*(1-u))[:, 0]; line(R_, .0030, SILK*.16)
    q = (np.abs(np.angle(np.exp(1j*(np.mod(Wb['b'], tau)-AY)))) < .75) & (Wb['g'] > .55); line(Wb['P'][q], .0026, SILK*.13); air(t, p)
    ax = -H.you_normal
    def cam(t_): u = f1(143.8, 147.6, t_); c = H.you_centre+H.you_normal*(5.35-1.35*u)+np.cross(ax, UP)*(.55-.40*u)+UP*(.42-.20*u); return c, H.you_centre+UP*(-.18+.04*u), 0., 38, UP
    c = V3(*cam(t)[0]); follow(fr, t, cam, float(np.linalg.norm(H.you_centre-c))-.15, 2.8, 1.15)

# ---------- run ----------
WORLD = dict(over=then_setup, you=then_setup, fall=then_setup, lamp=now_setup, rows=now_setup, wrong=now_setup, web=now_setup, shut=now_setup)
frames = [int(x) for x in A.list.split(',')] if A.list else range(int(A.f0), int(A.f1), int(A.step)); os.makedirs(A.out, exist_ok=True); cur = None
for fr in frames:
    out = os.path.join(A.out, '%04d.png' % fr)
    if os.path.exists(out): continue
    try:
        t0 = time.time(); shot = next(s[2] for s in SHOTS if s[0] <= fr < s[1]); w = WORLD[shot]
        if w is not cur: w(); cur = w
        wipe(); globals()['s_'+shot](fr/24., fr); G['S'].cycles.samples = max(8, round(int(A.spp)*(.65 if shot in ('over', 'fall') else 1.))); G['S'].frame_set(fr); t1 = time.time(); G['S'].render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, shot, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
    except Exception: print('ERROR', fr, traceback.format_exc().replace('\n', ' | '), flush=True)
