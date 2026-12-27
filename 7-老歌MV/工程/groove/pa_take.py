# -*- coding: utf-8 -*-
"""Segment A, 0:00-1:32.0, frames 0-2208 at 24 fps (frame number = song time * 24).
blender -b -P pa_take.py -- --out DIR --f0 0 --f1 2208 --step 1 --res 1920x1080 --spp 48   (or --list 10,20)"""
import sys, os, time, traceback; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, argparse, numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--f0', type=int, default=0); ap.add_argument('--f1', type=int, default=5390); ap.add_argument('--step', type=int, default=1); ap.add_argument('--list'); ap.add_argument('--res', default='640x360'); ap.add_argument('--spp', type=int, default=12); ap.add_argument('--q', type=float, default=0); A = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
S = common.setup(*map(int, A.res.split('x')), A.spp); S.render.use_persistent_data = False; D = bpy.data; sm = e.smooth; Q = A.q or (1. if S.render.resolution_y > 800 else .5); e.bloom(.30, .55, 1.3); S.cycles.max_bounces = 5; S.view_settings.look = 'AgX - High Contrast'
f1 = lambda a, b, x: float(sm(a, b, x)); RED = np.array([1., .045, .02]); W = dict(np.load(os.path.join(HERE, 'wave.npz')))
for k_ in W: _n = {'lo': 61, 'mid': 27, 'hi': 9}[k_[1:]]; _h = np.hanning(_n+2); W[k_] = np.convolve(np.pad(W[k_], _n//2+1, 'edge'), _h/_h.sum(), 'valid')[:6000]
def wv(k, y, s): i = np.mod(y*s, 5998); a = i.astype(int); f = i-a; return W[k][a]*(1-f)+W[k][a+1]*f
def ip(t, ks, vs):                                     # monotone cubic through keys
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); h = np.diff(ks); d = np.diff(vs)/h; m = np.concatenate([[d[0]], np.where(d[:-1]*d[1:] > 0, 2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12), 0), [d[-1]]]); t = min(max(t, ks[0]), ks[-1]); i = min(np.searchsorted(ks, t, 'right')-1, len(h)-1); x = (t-ks[i])/h[i]
    return float(vs[i]*(1+2*x)*(1-x)**2+m[i]*h[i]*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+m[i+1]*h[i]*x*x*(x-1))
def cam_keys(t, K): K = np.asarray(K, float); v = [ip(t, K[:, 0], K[:, i]) for i in range(1, 7)]; return v[:3], v[3:]
HITS = np.array([60.97, 61.91, 63.55, 64.25, 65.66, 67.3, 68., 69.41, 71.05, 71.75, 73.16, 74.8, 75.5, 76.21, 76.91, 78.55, 79.25, 80.66, 82.3, 83., 84.41, 86.28, 88.15, 103.16, 104.8, 105.5, 106.91, 108.55, 109.25, 110.66, 112.3, 113., 114.41, 116.05, 116.75, 118.16, 119.8, 120.5, 121.91, 123.55, 124.25, 125.66, 127.3, 128., 129.41, 131.05, 131.75, 133.16, 134.8, 135.5, 136.91, 138.55, 139.25, 140.66, 142.3, 143., 144.41, 146.05, 146.75, 158., 159.41, 161.05, 161.75, 163.16, 164.8, 165.5, 166.91, 168.55, 169.25, 170.66, 172.3, 173., 174.41, 176.05, 176.75, 178.16, 179.8, 180.5, 181.91, 183.55, 184.25, 185.66, 187.3, 188., 189.41, 191.05, 191.75, 193.16, 194.8, 195.5, 196.91, 198.55, 199.25, 200.66, 202.3, 203.])
def since(t): h = HITS[HITS <= t]; return t-h[-1] if len(h) else 99.
def hit(t, k=5.): return math.exp(-since(t)*k)
def pulse(x): return (1-math.exp(-x/.05))*math.exp(-x/.34) if x > 0 else 0.
# ---------- materials ----------
ml, mv, ms, mp = e.line_mat(), e.vinyl('vinyl', .24), e.vinyl('body', .34, .006), e.vinyl('petal', .30, .008); mw = e.vinyl('wall', .42, .004); mw.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .10
G = {}                                                 # what the current shot keeps between frames
def lights(*l):
    for a in l: e.light(*a).visible_glossy = False
def world(c=(.010, .013, .022), k=.35):
    for w in list(D.worlds): D.worlds.remove(w)
    e.world(c, k)
def lines(P, rad, c, keep=None, m=None, k=9): P = np.asarray(P, float); return e.rows('l', P, np.broadcast_to(rad, P.shape[:2]), np.broadcast_to(c, P.shape), np.ones(P.shape[:2], bool) if keep is None else keep, m or ml, k)

# ---------- snow ----------
R0 = np.random.default_rng(77); NF = 9000; FL = R0.random((NF, 3)); FA = R0.random(NF); FT = R0.uniform(.4, 1.5, NF); FV = R0.uniform(.10, .38, NF); FS = R0.uniform(.004, .010, NF)
def basis(n, r): a = r.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(0, 1, (n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; return a, b, np.cross(a, b), r.uniform(.8, 3., n), r.uniform(-3, 3, n), r.uniform(.05, .5, n)
FB = basis(NF, R0)
def curl(P, sz, col, bs, spin, k=7, V=None):
    if not len(P): return
    a, b, c, tn, w, h = bs; q = np.linspace(-.5, .5, k)[None, :, None]; th = q*tn[:, None, None]+(w*spin)[:, None, None]; s = sz[:, None, None]; X = P[:, None]+s*(b[:, None]*np.cos(th)+c[:, None]*np.sin(th)+a[:, None]*q*h[:, None, None])
    if V is not None: X = X+V[:, None]*q*.012
    e.curves('chip', X, np.broadcast_to((sz*.20)[:, None], (len(P), k)), np.broadcast_to(col[:, None], (len(P), k, 3)), ml)
def flakes(t, n, lo, hi, cam, gold=0., bright=1., fall=1., size=1.):
    n = min(int(n), NF); lo, hi = np.array(lo, float), np.array(hi, float); p = FL[:n].copy(); s = hi-lo; p[:, 2] = np.mod(p[:, 2]-FV[:n]*fall*t/s[2], 1); p = lo+p*s; p[:, 0] += .10*np.sin(t*.8+FA[:n]*40); p[:, 1] += .08*np.cos(t*.7+FA[:n]*60)
    o = np.linalg.norm(p-np.array(cam), axis=1) > .5; col = np.where((FA[:n] < gold)[:, None], GOLD*2.4, ASH*1.1)*FT[:n][:, None]*bright; curl(p[o], FS[:n][o]*size, col[o], tuple(b[:n][o] for b in FB), np.full(o.sum(), t))
tau = math.tau; rad = math.radians; SILK = np.array([.80, .88, 1.]); WARM = np.array([1., .66, .34])
def cam(p, q, lens=35, f=5.6, focus=None, roll=0., exp=.35): return dict(p=tuple(p), q=tuple(q), lens=lens, f=f, focus=tuple(q) if focus is None else tuple(focus), roll=roll, exp=exp)
def pol(r, az, z=0.): return np.array([r*math.sin(az), r*math.cos(az), z])                 # azimuth clockwise from +y, as in well_take.py
def spin(o, a, w): o.rotation_euler.z = a; d = o.driver_add('rotation_euler', 2).driver; d.expression = '%.6f+(%.6f)*(frame-1)' % (a, w/24.)      # turning object with real motion blur

def specks(P, sz, col, stretch=None):                  # small round grains; stretch: (n,3) half length vectors
    if len(P): u = np.array([-1., -.4, .4, 1.])[None, :, None]; d = np.stack([0*sz, 0*sz, sz*.45], 1) if stretch is None else stretch; return e.curves('grain', P[:, None]+d[:, None]*u, sz[:, None]*np.array([.35, 1, 1, .35])*.5, np.broadcast_to(col[:, None], (len(P), 4, 3)), ml)
def curl(P, sz, col, bs, spin, k=7, V=None): specks(P, sz*.60, np.broadcast_to(col, (len(P), 3)))      # at 1080p dust must be grains, not shavings
def veil_mat():                                        # light without a body: adds itself to whatever is behind it
    m = D.materials.new('veil'); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); a = N.new('ShaderNodeAttribute'); a.attribute_name = 'glow'; em = N.new('ShaderNodeEmission'); K.new(a.outputs['Vector'], em.inputs[0]); t = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); K.new(em.outputs[0], ad.inputs[0]); K.new(t.outputs[0], ad.inputs[1]); K.new(ad.outputs[0], N['Material Output'].inputs[0]); return m
def glow_grid(name, P, col, m): o = e.grid(name, P, m); a = o.data.attributes.new('glow', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.broadcast_to(col, P.shape).astype(np.float32).ravel()); return o

# ---------- 0:00 the real turntable in moonlight ----------
def table_setup():
    import turntable; d = turntable.build(); G['tt'] = d; bpy.context.view_layer.update(); rec = d['record']; bb = [rec.matrix_world @ Vector(v) for v in rec.bound_box]; c = sum(bb, Vector())/8; G['c'] = np.array(c[:]); G['c'][2] = max(v.z for v in bb)-.0002; G['yaw0'] = d['arm_yaw'].location.z
    m = D.materials.new('table'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.008, .008, .010, 1); b.inputs['Roughness'].default_value = .7; b.inputs['Specular IOR Level'].default_value = .15; X, Y = np.meshgrid(np.linspace(-3, 3, 4), np.linspace(-3, 3, 4)); e.grid('table', np.stack([X, Y, 0*X], -1), m)
    x, y, z = G['c']; world((.02, .03, .06), .25); G['moon'] = e.light('AREA', (x+.9, y+1.5, z+.75), (x, y, z), 0, (.62, .76, 1), .22); G['moon2'] = e.light('AREA', (x-1.0, y+.8, z+.5), (x, y, z), 0, (.55, .70, 1), .12); G['lamp'] = e.light('POINT', (0, 0, 0), (0, 0, 0), 0, (1, .52, .18), .004)
    b = d['mats']['Smoked champagne'].node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.020, .018, .016, 1); b.inputs['Metallic'].default_value = .2; b.inputs['Specular IOR Level'].default_value = .12; d['lamp'].data.energy = .006; d['mats']['Amber lens'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2
def arm(r, lift): d = G['tt']; d['arm_yaw'].rotation_euler.z = d['arm_angle'](r); d['arm_yaw'].location.z = G['yaw0']+lift*1000*(1 if abs(G['yaw0']) > 1 else .001)
def s_open(t):
    c = G['c']; x, y, z = c; d = G['tt']; d['platter'].rotation_euler.z = -t*.62; wake = f1(.3, 9., t)
    G['moon'].location = (x+.9-1.5*(1-f1(-3, 13, t)), y+1.5, z+.75-.25*(1-wake)); G['moon'].rotation_euler = (Vector((x, y, z))-G['moon'].location).to_track_quat('-Z', 'Y').to_euler(); G['moon'].data.energy = 9*wake**1.4*(.6+.4*f1(6, 16, t)); G['moon2'].data.energy = 3.0*f1(12, 20, t)
    arm(ip(t, [0, 23.8, 30.4, 31.4, 40], [.176, .176, .140, .138, .138]), ip(t, [0, 24, 30.6, 32.24, 33], [.0105, .0105, .0072, 0, 0])); bpy.context.view_layer.update(); tip = np.array(d['stylus_tip'].matrix_world.translation[:])
    G['lamp'].location = tip+[0, -.004, .007]; G['lamp'].data.energy = .16*f1(23.6, 25.5, t)*(1+3.*f1(32.18, 32.26, t))
    P, q = cam_keys(t, [[0, -.10, -.165, .030, .04, .06, 0], [9, -.125, -.200, .055, .02, .03, 0], [17, -.05, -.250, .120, .0, -.01, 0], [21, .0, -.215, .060, .0, -.03, .004], [24.2, .02, -.190, .034, .0, .0, .002], [28.5, .015, -.176, .0125, .02, .02, .006], [31.4, .055, -.185, .016, .075, -.05, .008], [32.3, .085, -.165, .012, .095, -.08, .004]]); P, q = c+P, c+q; w = f1(24.3, 27.2, t); q = q*(1-w)+(tip+[0, 0, .006])*w; ft = tip if t > 26 else c+[0, -.09, 0]
    return cam(P, q, ip(t, [0, 17, 24, 32.3], [34, 30, 30, 34]), 5.6, tuple(ft), exp=.95)

# ---------- the big record (label radius 1.62, axis = z) ----------
def groove_mat(name, base=.010, rough=.26, pitch=.115, bump=1., metal=0., at=(0, 0)):
    m = D.materials.new(name); m.use_nodes = True; N, K = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (base, base, base*1.1, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .6; b.inputs['Metallic'].default_value = metal
    if bump:
        g = N.new('ShaderNodeNewGeometry'); v = N.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (1, 1, 0); v.inputs[2].default_value = (-at[0], -at[1], 0); K.new(g.outputs['Position'], v.inputs[0]); l = N.new('ShaderNodeVectorMath'); l.operation = 'LENGTH'; K.new(v.outputs[0], l.inputs[0]); a = N.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; a.inputs[1].default_value = tau/pitch; K.new(l.outputs['Value'], a.inputs[0]); s = N.new('ShaderNodeMath'); s.operation = 'SINE'; K.new(a.outputs[0], s.inputs[0]); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = pitch*.12; K.new(s.outputs[0], u.inputs['Height']); K.new(u.outputs[0], b.inputs['Normal'])
    return m
LAB = 1.62; NEED = rad(70); OUT = NEED-.62
def label_obj(dim=(.16, .15, .14)):
    lm = D.materials.new('label'); lm.use_nodes = True; N, K = lm.node_tree.nodes, lm.node_tree.links; b = N['Principled BSDF']; b.inputs['Roughness'].default_value = .55; i_ = N.new('ShaderNodeTexImage'); i_.image = D.images.load(os.path.join(HERE, 'label.png'), check_existing=True); g_ = N.new('ShaderNodeMix'); g_.data_type = 'RGBA'; g_.blend_type = 'MULTIPLY'; g_.inputs[0].default_value = 1; g_.inputs[7].default_value = (*dim, 1); K.new(i_.outputs[0], g_.inputs[6]); K.new(g_.outputs[2], b.inputs['Base Color'])
    a = np.linspace(0, tau, 257)[:-1]; me = D.meshes.new('lab'); me.from_pydata([(LAB*math.sin(x), LAB*math.cos(x), .012) for x in a], [], [tuple(range(255, -1, -1))]); uv = me.uv_layers.new(name='UVMap')
    for l in me.loops: uv.data[l.index].uv = (.5+.5*math.sin(a[l.vertex_index]), .5+.5*math.cos(a[l.vertex_index]))
    me.materials.append(lm); o = D.objects.new('lab', me); S.collection.objects.link(o); return o
def cyl_(name, a, b, r0, r1, m, n=32): a, b = np.array(a, float), np.array(b, float); q = np.array(Vector(b-a).to_track_quat('Z', 'Y').to_matrix()); t = np.linspace(0, tau, n+1); ring = np.stack([np.cos(t), np.sin(t), 0*t], 1)@q.T; return e.grid(name, np.stack([a+ring*1e-4, a+ring*r0, b+ring*r1, b+ring*1e-4]), m)
def record(r1=13., pitch=.115, rough=.26, dim=(.16, .15, .14)):
    R_, T_ = np.meshgrid(np.concatenate([[.001], np.linspace(LAB, r1, 160)]), np.linspace(0, tau, 1261), indexing='ij'); e.grid('rec', np.stack([R_*np.sin(T_), R_*np.cos(T_), 0*R_], -1), groove_mat('rec', .010, rough, pitch)); G['lab'] = label_obj(dim); cyl_('pin', (0, 0, 0), (0, 0, .5), .10, .085, groove_mat('pin', .5, .2, 1, 0, 1.))
    a = np.linspace(0, tau, 721); e.grid('rim', np.stack([np.stack([(r1+dx)*np.sin(a), (r1+dx)*np.cos(a), 0*a+z], -1) for dx, z in ((0, 0), (.06, -.04), (.06, -.2), (0, -.24))]), groove_mat('rim', .01, .2, 1, 0))
def box_(name, M, c, s, m, bev=.03):
    V = np.array([[x, y, z] for x in (-.5, .5) for y in (-.5, .5) for z in (-.5, .5)])*np.array(s, float)+np.array(c, float); V = V@M[:3, :3].T+M[:3, 3]; me = D.meshes.new(name); me.from_pydata(V.tolist(), [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); o = D.objects.new(name, me); S.collection.objects.link(o); b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 3; return o
def tonearm(r=5.):                                     # one group, moved as a piece; made for radius r on azimuth NEED
    ch = groove_mat('chrome', .70, .22, 1, 0, 1.); dk = groove_mat('shell', .012, .4, 1, 0); st = groove_mat('steel', .4, .25, 1, 0, 1.); hd = pol(r, NEED); o_ = pol(1, OUT); p0 = hd+[0, 0, 1.15]; M = np.eye(4); M[:3, 0] = np.cross(o_, [0, 0, 1.]); M[:3, 1] = o_; M[:3, 3] = hd; w = lambda *c: M[:3, :3]@np.array(c, float)+hd
    G['arm'] = [cyl_('arm', p0+o_*.6, p0+o_*16+[0, 0, .8], .13, .13, ch), box_('head', M, (0, .10, .95), (.72, 1.7, .20), dk), box_('cart', M, (0, 0, .62), (.56, 1.1, .50), dk), cyl_('needle', w(0, -.30, .40), w(0, -.02, 0), .05, .012, st, 12)]; G['arm_r'] = r
def arm_to(r, lift=0.):
    for o in G['arm']: o.location = tuple(pol(r, NEED)-pol(G['arm_r'], NEED)+[0, 0, lift])
    return pol(r, NEED)

# ---------- 0:32 the heat, the lit windows in the water of the grooves, and the two lights ----------
T1, T2 = 38.37, 42.12; MINE, YOURS = np.array([5.2, -1.75]), np.array([-6.1, 2.35])
def blink(x): return f1(0, .05, x)*math.exp(-max(0, x-.20)/.085) if x > 0 else 0.                      # a lamp switched on for a moment
CALLS = [(who, c+o) for c in (T1, T2) for who, o in ((0, 0.), (1, .47), (0, .94), (1, 1.41))]          # I blink twice, you answer half a beat late
RW = np.random.default_rng(23); WIN = []
for f_, r_ in enumerate((2.75, 3.65, 4.65, 5.8, 7.05, 8.45, 10., 11.6)):
    for j in range(22):
        az = (j+.5+.04*RW.normal())/22*tau+f_*.03
        if RW.random() < .74: WIN.append((r_, az, RW.uniform(.35, 1.25), RW.random(), RW.uniform(0, 1.)))
WIN = np.array(WIN); _xy = np.stack([WIN[:, 0]*np.sin(WIN[:, 1]), WIN[:, 0]*np.cos(WIN[:, 1])], 1); WIN = WIN[(np.hypot(*(_xy-MINE).T) > 1.3) & (np.hypot(*(_xy-YOURS).T) > 1.3)]
FK = ([32.2, 32.45, 33.4, 35.0, 37.2, 38], [0, .8, 6.5, 19, 42, 50]); _ts = np.linspace(32.2, 38, 60); _fs = np.array([ip(s, *FK) for s in _ts])
SPN = 900; SPB = 32.24+1.5*RW.random(SPN)**1.6; SPL = RW.uniform(.35, 1.3, SPN); SPV = np.stack([RW.normal(.6, .9, SPN), RW.normal(-1.3, .9, SPN), RW.uniform(.3, 2.2, SPN)], 1); SPS = RW.uniform(.006, .017, SPN)
def slats(r0, az, w, t, ph, n, pitch, amp, k=9):       # one lit window, reflected in water that is made of grooves: short arcs one behind the other
    i = np.arange(n)[None, :]; r = np.round((r0[:, None]+(i-(n-1)/2)*pitch)/.115)*.115; u = np.linspace(-1, 1, k); x = i/(n-1)*2-1; p_ = ph[:, None]; s = amp*(np.sin(i*1.9-t*2.3+p_*40)*.6+np.sin(i*.8+t*1.4+p_*17)*.4)*(.35+.65*np.abs(x)); hw = w[:, None]*(1-.55*np.abs(x)**2.2)*(.86+.20*np.sin(i*2.7+t*1.9+p_*23)); a = az[:, None, None]+(s[..., None]+hw[..., None]*u)/r[..., None]; b = np.exp(-(x/.62)**2)*(.75+.35*np.sin(i*1.3-t*2.9+p_*31))
    return np.stack([r[..., None]*np.sin(a), r[..., None]*np.cos(a), 0*a+.012], -1), b, u, (.25+.75*(1-np.abs(u)**3))
def lake_setup():
    record(13.); tonearm(9.4); world((.010, .016, .034), .5); G['moonA'] = [e.light('AREA', (*pol(13, rad(z))[:2], h), (0, 0, 0), 0, (.50, .66, 1), sz) for z, h, sz in ((262, 6, 2.), (330, 8, 1.4))]; G['pt'] = [e.light('POINT', (*p, .55), (0, 0, 0), 0, c, .16) for p, c in ((MINE, (1, .50, .16)), (YOURS, (1, .60, .28)))]; G['spk'] = e.light('POINT', tuple(pol(9.4, NEED, .25)), (0, 0, 0), 0, (1, .46, .13), .1)
    r = np.random.default_rng(3); G['fr'] = np.arange(LAB+.25, 12.9, .115); G['fl'] = r.uniform(-1.2, 1.2, len(G['fr']))
def s_lake(t):
    hd = arm_to(9.4)
    for o in G['arm']: o.hide_render = t > 38.2
    if t < 38.2:                                       # the heat runs along the grooves, a little faster in some than in others
        F = ip(t, *FK); R = G['fr'][:, None]; T = np.linspace(0, tau, 1601 if Q == 1 else 1001)[None]; dz = np.abs((T-NEED+math.pi) % tau-math.pi); d = dz*R+2.3*np.abs(R-9.4)+G['fl'][:, None]+1.6*(e.noise(np.stack([R*3+0*T, np.sin(T)*4+0*R, np.cos(T)*4+0*R], -1), 1.)-.5); x = np.clip(F-d, 0, 99); on = F > d; c = (np.exp(-x/.55)*5.+np.exp(-x/2.6)*.55)*on*(1-f1(37.2, 38.2, t)); hot = np.exp(-x/.5)[..., None]; q = np.stack([R*np.sin(T), R*np.cos(T), 0*T+.010*np.ones_like(R)], -1); lines(q, .0078*(.30+.70*np.clip(c/1.4, 0, 1))*sm(0, .5, x), c[..., None]*(np.array([1., .26, .045])*(1-hot)+np.array([1., .50, .16])*hot), (F-d > -.7) & ((c > .012) | (x < .1)))
    a_ = t-SPB; k = (a_ > 0) & (a_ < SPL)
    if k.any(): x = a_[k][:, None]; dr = (1-np.exp(-1.6*x))/1.6; p = hd+[0, 0, .08]+SPV[k]*dr*[1, 1, 1]; p[:, 2] = np.abs(p[:, 2]-.9*x[:, 0]**2)+.01; f = np.exp(-x/.30); curl(p, SPS[k]*np.clip((SPL[k]-a_[k])/.3, 0, 1), f*np.array([7, 3, .8])+(1-f)*GOLD*1.2, tuple(b[:len(a_)][k] for b in FB), np.full(k.sum(), t*3), 5)
    G['spk'].data.energy = 170*math.exp(-abs(t-32.24)*5)+60*(1-f1(33, 36, t))+1e-4
    r, a, w, ph, dl = WIN.T; dw = np.abs((a-NEED+math.pi) % tau-math.pi)*r+2.3*np.abs(r-9.4); arr = np.interp(dw+2.+7*dl, _fs, _ts); on = np.clip((t-arr)/.7, 0, 1); on = on*on*(3-2*on); off = np.clip((t-37.35-.55*ph)/.3, 0, 1); on = on*(1-off*off*(3-2*off))*(1+.12*np.sin(t*9+ph*50)*np.sin(t*5.3+ph*90)); k = on > .004        # windows wake behind the heat; at the end all but two go out
    if k.any():
        P, b, u, tp = slats(r[k], a[k], .100*r[k]**.55, t, ph[k], 8, .115, .045); col = (GOLD*(1-ph[k, None])+HOT*ph[k, None])*(w[k]*on[k])[:, None]; mull = 1-.75*np.exp(-(u/.10)**2); C_ = (b[..., None]*mull)[..., None]*col[:, None, None]*2.4; e.curves('win', P.reshape(-1, 9, 3), (.0125*tp*np.clip(on[k]*2.5, .03, 1)[:, None, None]*np.ones((1, P.shape[1], 1))).reshape(-1, 9), C_.reshape(-1, 9, 3), ml)
    idle = .9*f1(35.2, 36.6, t)*(1-f1(37.7, 38.25, t))+.045*f1(37.7, 38.2, t)
    for who, p in enumerate((MINE, YOURS)):
        B = sum(blink(t-c) for h, c in CALLS if h == who); lum = max(idle, B); r0, az = math.hypot(*p), math.atan2(p[0], p[1]); P, b, u, tp = slats(np.array([r0]), np.array([az]), np.array([.50+.12*who]), t, np.array([.3+.4*who]), 13+2*who, .115, .05+.05*B, 17); mull = 1-.8*np.exp(-(u/.07)**2); c = np.array([1., .47, .13]) if who == 0 else np.array([1., .62, .30]); C_ = (b[..., None]*mull)[..., None]*c*(lum*(7 if who == 0 else 8)); e.curves('two', P.reshape(-1, 17, 3), np.broadcast_to((.021+.007*who)*tp, (P.shape[1], 17)), C_.reshape(-1, 17, 3), ml)
        G['pt'][who].data.energy = (190 if who == 0 else 330)*B+1e-4
        for h, c_ in CALLS:                            # the ripple each blink leaves in the grooves
            x = t-c_
            if h != who or not 0 < x < 1.6: continue
            rr = np.arange(max(LAB+.1, r0-3.6), min(12.9, r0+3.6), .115)[:, None]; aa = az+np.linspace(-3.6, 3.6, 321)[None]/r0; X, Y = rr*np.sin(aa), rr*np.cos(aa); ds = np.hypot(X-p[0], Y-p[1]); g_ = sum(np.exp(-((ds-(.35+2.5*x-.50*j))/.15)**2)*(.60**j) for j in range(3))*math.exp(-x*2.6)*sm(3.5, 1.5, ds)*(ds > .2); lines(np.stack([X, Y, 0*X+.013], -1), (.0085+.004*who)*np.clip(g_*2.2, .15, 1), g_[..., None]*c*3.2, g_ > .012)
    dk = f1(37.6, 38.3, t); up = f1(32.5, 34, t); G['moonA'][0].data.energy = 500*up*(1-.80*dk)+1e-4; G['moonA'][1].data.energy = 260*up*(1-.85*dk)+1e-4
    n = 420; az = FL[:n, 0]*tau+t*.35; rr = 1.8+11*np.sqrt(FL[:n, 1]); p = np.stack([rr*np.sin(az), rr*np.cos(az), .02+0*az], 1); curl(p, .004+.010*FL[:n, 2], SILK*(.25*FA[:n, None]*(1-.6*dk)), tuple(b[:n] for b in FB), np.zeros(n), 5)        # dust turns with the record, the reflections stay
    p, q = cam_keys(t, [[32.2, 12.6, .9, .85, 7.6, 2.6, .1], [33.4, 13.0, .5, 1.7, 6., 1.6, 0], [36.4, 13.0, .1, 4.1, 2.6, .3, 0], [38.3, 12.7, 0, 4.4, 2.3, .15, 0], [46.6, 11.6, .1, 4.05, 1.9, .2, 0]]); return cam(p, q, 30, 5.6, tuple(hd) if t < 33 else (4., 0, 0), exp=.45)

# ---------- 0:46 the first web, seen from above ----------
NS = 28; AN = np.arange(NS)/NS*tau+.05; WR0, PIT, OMW = 9.5, .36, rad(36); CUTS = [(46.55, 9.3), (50.55, 5.3), (55.2, 3.3)]      # view start, needle radius there; inside a view the thread runs at constant speed
def web_setup():
    record(13.); tonearm(5.); world((.010, .016, .034), .5); G['hl'] = e.light('POINT', (0, 0, .25), (0, 0, 0), 70, (1, .55, .22), .1); spin(G['lab'], 0, 0)
    for z, h, p, c, sz in ((318, 9, 1300, (.50, .66, 1), 1.6), (150, 8, 420, (.55, .70, 1), .9)): e.light('AREA', (*pol(13, rad(z))[:2], h), (0, 0, 0), p, c, sz)
    r = np.random.default_rng(4); G['ov'] = r.uniform(.05, .5, NS); G['dew'] = r.random((2600, 4)); G['dust'] = (r.uniform(-9, 9, (300, 3)), basis(300, r)); S.render.use_motion_blur = True; S.render.motion_blur_shutter = .15
def s_web(t):
    i = max([j for j in range(3) if t >= CUTS[j][0]-.02] or [0]); t0, r0 = CUTS[i]; x = t-t0; W_ = (WR0-r0)/PIT*tau+OMW*x; now = WR0-PIT*W_/tau; S.render.use_motion_blur = i > 0; fine = (.62, 1., .9)[i]; rot = OMW*(t-46.55)+[0, 2.1, 4.4][i]          # W_: angle of thread laid so far
    m = max(int(W_/tau*NS*9), 40); w = np.linspace(0, W_, m); age = W_-w; ad = NEED+age-rot; fr_ = np.mod((ad-AN[0])/(tau/NS), 1); r_ = WR0-PIT*w/tau; sag = np.sin(fr_*math.pi)*sm(0, .22, age); hitch = np.exp(-((np.mod(ad-AN[3]+math.pi, tau)-math.pi)/.030)**2); r_ = r_*(1-.030*sag)+.075*hitch*sm(0, .1, age); P = np.stack([r_*np.sin(ad), r_*np.cos(ad), (.05-.02*sag)*sm(0, .06, age)+.006], 1)
    c = SILK*(.26+.32*np.sin(ad*3+r_*2)[:, None]**2+1.0*np.exp(-age/.35)[:, None])+np.array([6, 3.4, 1.2])*np.exp(-age/.05)[:, None]; L_ = [e.curves('silk', P[None], ((.0052+.007*np.exp(-age/.05)*sm(0, .012, age))*fine)[None], c[None], ml)]; u = np.linspace(0, 1, 49)
    for a, ov in zip(AN, G['ov']):                     # a ray exists only as far in as the thread has already caught it
        wl = W_-np.mod(a+rot-NEED, tau)
        if wl > 0: rin = WR0-PIT*wl/tau; Rr = rin*.988*(1-u)+(WR0+ov)*u; L_.append(e.curves('silk', np.stack([Rr*math.sin(a), Rr*math.cos(a), 0*Rr+.05], -1)[None], np.full((1, 49), .0044*fine), np.broadcast_to(SILK*.46, (1, 49, 3)), ml))
    dw = G['dew']; ix = (dw[:, 0]*m).astype(int); ds = (.008+.014*dw[:, 1]**2)*(.55 if i == 0 else 1); k = age[ix] > .3
    if k.any(): L_.append(specks(P[ix[k]], ds[k]*1.35, SILK*(.3+1.9*dw[k, 2:3]**2)))
    for o in L_: spin(o, -rot, -OMW)
    G['lab'].animation_data.drivers[0].driver.expression = '%.6f+(%.6f)*(frame-1)' % (-rot, -OMW/24)
    hd = arm_to(now); hi = math.exp(-((np.mod(NEED-rot-AN[3]+math.pi, tau)-math.pi)/.05)**2); G['hl'].location = tuple(hd+[0, 0, .25]); G['hl'].data.energy = 70*(1+1.6*hi)
    q0, bs = G['dust']; q = q0*[1, .62, .28]+[0, 0, 3.2]; q[:, 0] += .10*np.sin(t*.5+q0[:, 1]); q[:, 1] += .05*(t-53); curl(q, .006+.010*np.abs(q0[:, 2])/9, SILK*.35*np.ones((300, 1)), bs, np.full(300, t))
    if i == 0: p, q = cam_keys(t, [[46.5, 10.5, -1.6, 1.15, 8.75, 2.7, .1], [50.6, 9.3, -2.5, 3.3, 7.6, 1.9, 0]]); return cam(p, q, 30, 4., tuple(hd), exp=.5)
    if i == 1: k = x/4.65; return cam((.25*k, -.42, 11.9-.7*k), (.15*k, -.05, 0), 19, 5.6, (0, 0, 0), .02+.05*k, .5)
    p, q = cam_keys(t, [[55.1, -1.2, -6.4, 5.6, .5, .2, 0], [58, -.5, -4.2, 5.0, .5, .35, 0], [60.8, .3, -1.9, 3.7, .75, .42, 0]]); return cam(p, q, 25, 4., tuple(hd*.5), exp=.5)

# ---------- 1:01 through the canyon of the voice ----------
NV, NU = 74, 30; VV = np.concatenate([np.linspace(0, 1, NV), np.ones(NU)]); UU = np.concatenate([np.zeros(NV), np.linspace(.03, 1, NU)**1.35]); LN = np.arange(NV+NU)
SHOW = [np.array([4, 12, 14, 27, 31, 33, 49, 54, 73]), np.array([3, 9, 19, 22, 36, 50, 61, 64, 73])]
def bendm(m): return 1.1*np.sin(m*.21)+.5*np.sin(m*.47+1)
def canyon(t, st, cam, gain, bendf):
    cy = cam[1]
    for sd in (-1, 1):
        for a, b, ds in ((-.7, 8, .011/Q), (8, 18, .022/Q), (18, 46, .066/Q)):
            q = ds*8; m0 = math.floor((cy+a+st)/q)*q; m1 = math.floor((cy+b+st)/q)*q; mm = m0+np.arange(int(round((m1-m0)/ds))+1)*ds; k = 'v' if sd < 0 else 'o'
            def surf(mm, rows_):
                m, v = np.meshgrid(mm, VV[rows_]); u = UU[rows_][:, None]; L = np.broadcast_to(LN[rows_][:, None], m.shape); y = m-st; z = 2.7*v**1.05; d = .30*wv(k+'lo', m+7+1.7*v, 29)+.11*wv(k+'lo', m*1.3+31-2.4*v, 29)+.05*np.sin(m*1.3+v*4+sd)*v; d = d*sm(-.05, .30, v); x = sd*(.10+z*.86+.077*z**2+u*7.5)+d*(1-.8*u)+bendf(y); z = z+u*(.10+.45*np.abs(wv(k+'lo', m*.8+4*u, 40)))*(u > 0); return np.stack([x, y, z], -1), m, L, u
            P, m, L, u = surf(mm[::2], LN); e.grid('w', P-np.stack([-np.ones(m.shape)*sd*.012*(u == 0), 0*m, .012*(u > 0)*np.ones(m.shape)], -1), G['wall'])
            P, m, L, u = surf(mm, SHOW[sd > 0]); y, z = P[..., 1], P[..., 2]; run = (.5+.5*np.sin(m*1.7+L*2.399))**6; loud = np.abs(wv(k+'mid', m+7, 150)); far = np.clip(y-cy-4.6, 0, 60); fog = np.exp(-far*.045); lead = np.isin(L, (31, 54, 19, 61)); g = ((.20+2.0*run+.5*loud)*(.55+1.0*lead)*fog*gain(m, y, z))[..., None]*(GOLD+(HOT-GOLD)*run[..., None]); near = np.linalg.norm(P-np.array(cam), axis=-1); e.rows('wl', P, (.0040+.0030*lead)*(.8+.5*run)*(1+.035*far)*(1-.25*u), g, near > .45, ml)
def can_setup(): world((.012, .010, .012), .5); G['wall'] = groove_mat('cw', .010, .30, 1, 0); G['bk'] = e.light('AREA', (0, 9, 6.5), (0, 0, 1.5), 300, (1, .60, .25), 2.5); G['mn'] = e.light('AREA', (-4, -2, 7), (0, 5, 0), 60, (.5, .66, 1), 2.); G['go'] = [e.light('POINT', (0, 0, 0), (0, 0, 0), 0, (1, .55, .20), .12) for _ in range(2)]
def s_canyon(t):
    w = f1(69.3, 72.4, t); yf = 4+17*w; x = t-60.72; st = 3.6*x; b0 = float(bendm(np.array(st))); bf = lambda y: bendm(y+st)-b0; ta = since(t); gone = t-69.3
    def gain(m, y, z): g = .42+2.6*np.exp(-((y-ta*16)/1.5)**2)*math.exp(-ta*1.2)+.18*hit(t); return (g*(1. if gone < 0 else .02+.98*sm(gone*5.5-2, gone*5.5+4, y))+1.5*np.exp(-((y-yf)/2.6)**2)*w**.5*2.2)*(1-f1(72.35, 72.95, t))
    cz = 1.05+.25*math.sin(x*.55); lk = float(bf(np.array(5.))); dx = .25*math.sin(x*.7); canyon(t, st, (dx, 0, cz), gain, bf); y_ = ta*16+.6; G['go'][0].location = (float(bf(np.array(y_))), y_, .75); G['go'][0].data.energy = 80*math.exp(-ta*2.0)*(gone < .2)+1e-4; G['go'][1].location = (float(bf(np.array(yf))), yf, 1.1); G['go'][1].data.energy = (4200*w**.8*(1-f1(72.4, 72.95, t)))+1e-4; G['bk'].data.energy = (44+70*hit(t, 2.2))*(1-f1(69.3, 71.2, t))+1e-4; G['mn'].data.energy = 60*(1-.7*f1(69.3, 71.5, t))
    flakes(t*2, 420, (-2, .8, .1), (2, 12, 2.8), (dx, 0, cz), .8, .7*(1-f1(69.5, 72.5, t))); return cam((dx, 0, cz), (lk*.8, 5, .95+.1*math.sin(x*.8)), 24, 4, (0, 3.5, 1), -.06*lk, exp=.35)

# ---------- 1:13 one groove burns red and does not spread ----------
def hope_setup(): record(13.); world((.010, .016, .034), .5); [e.light('AREA', (*pol(13, rad(z))[:2], h), (0, 0, 0), p, c, sz) for z, h, p, c, sz in ((318, 9, 900, (.50, .66, 1), 1.6), (150, 8, 300, (.55, .70, 1), .9))]
def s_hope(t):
    x = t-72.96; r0 = 5.35; T = np.linspace(0, tau, 1601); run = 4.35*(x-.10)**1.25 if x > .1 else -1.; dd = lambda a: np.abs(np.mod(a-NEED+math.pi, tau)-math.pi); d = dd(T); lit = 1-sm(run-.10, run+.02, d); die = 1-.75*f1(1.95, 2.9, x); head = np.exp(-((d-run)/.05)**2)*(-.1 < run < math.pi); fl = .8+.4*e.noise(np.stack([np.sin(T)*9, np.cos(T)*9, 0*T+t*5], -1), 1.)
    c_ = np.linspace(0, tau, 9)[:, None]; P = np.stack([(r0+.017*np.cos(c_))*np.sin(T), (r0+.017*np.cos(c_))*np.cos(T), .022+.017*np.sin(c_)+0*T], -1); une = .25+1.5*sm(.30, .75, e.noise(np.stack([np.sin(T)*2.6, np.cos(T)*2.6, 0*T+t*.8], -1), 1.)); g_ = (.0015+lit*fl*une*die*11.)[:, None]*np.array([1., .045, .014])+(head*14)[:, None]*np.array([1, .42, .12]); glow_grid('ember', P, g_, ml)      # a real glowing ring: it lights the vinyl around it
    sp = f1(.9, 1.6, x)*(1-f1(1.7, 2.4, x)); K = np.array([-6, -5, -4, -3, -2, -1, 1, 2, 3, 4, 5, 6])[:, None]; rr = r0+.115*K; b = sp*np.exp(-np.abs(K)*.42)*sm(.46+.022*np.abs(K), .86+.022*np.abs(K), e.noise(np.stack([np.sin(T)*3.4+0*rr, np.cos(T)*3.4+0*rr, 0*T+K*.22+t*.9], -1), 1.))*3.2       # it tries to catch the neighbours, and cannot
    if sp > .01: lines(np.stack([rr*np.sin(T), rr*np.cos(T), 0*rr*T+.015], -1), .0085*np.clip(b*1.6, .12, 1), b[..., None]*np.array([1., .05, .015]), b > .006)
    G['lab'].rotation_euler.z = -t*.9; k = f1(0, 2.9, x)*.5+x/5.8; return cam((.3-.3*k, -4.6+1.2*k, 11.2+1.4*k), (0, -.25, 0), 22, 5.6, (0, 0, 0), .10-.06*k, exp=.5)

# ---------- 1:16 one string, the long night, the snow that falls into grooves, and one line ----------
SH = HITS[(HITS > 75.8) & (HITS < 88)]; RS = np.random.default_rng(41); STOP = 88.15; CD = 9.6; SCK = ([76, 79.7, 83, 87], [1, 1.2, 5, 6])
def swing(t, X):                                       # half width of the vibrating string
    a = 0*X
    for j, h in enumerate(SH):
        x = t-h
        if x > 0: sc = ip(h, *SCK); lam = [.92, 1.3, .74, 1.12, 1.0, 1.25, .9, 1.1, 1.2][j % 9]*sc; a = a+(1-math.exp(-x/.02))*math.exp(-x*(3.4 if h < 83 else 2.4))*[.011, .014, .012, .015, .016, .020, .019, .026, .029][j % 9]*sc*np.cos(X*math.pi/lam+j*1.3)
    return a
RG = np.arange(1.45, 9.8, .125); RG = RG[np.abs(np.mod(RG, 1.72)-.9) > .10]; _n = (RG*tau/.027).astype(int); FR = np.repeat(RG, _n); FI = np.repeat(np.arange(len(RG)), _n); FTH = np.concatenate([(np.arange(n)+RS.uniform(-1.6, 1.6, n))/n*tau for n in _n]); FR = FR+RS.normal(0, .011, len(FR)); FI = FI*27//len(RG); NFL = len(FR); FQ = RS.random((NFL, 4)); FBS = basis(NFL, RS)
def string_setup():
    G['veil'] = veil_mat()
    world((.010, .016, .034), .22); X, Y = np.meshgrid(np.linspace(-14, 14, 3), np.linspace(-6, 22, 3)); G['floor'] = e.grid('floor', np.stack([X, Y, 0*X], -1), groove_mat('floor', .008, .34, .021, .8, 0., (2.2, 7.))); G['fm'] = e.light('AREA', (3.4, 9, 2.2), (.5, 1, 0), 0, (.5, .66, 1), 1.2); G['fm'].data.shape = 'DISK'; e.light('AREA', (-1.5, -1, 2.), (0, 0, 0), 14, (.55, .7, 1), 1.)
def s_string(t):
    dead = f1(STOP, STOP+.23, t); fr = max(0., t-STOP); wide = f1(79.6, 82.6, t); p, q = cam_keys(t, [[75.8, -.52, -.40, .085, .10, .0, .012], [79.6, -.40, -.62, .05, .06, 0, .01], [81.4, -.12, -3.6, .02, .02, 0, 0], [83.2, 0, -8.6, 0, 0, 0, 0], [84.5, 0, -9.3, 0, 0, 0, 0], [88.2, 0, -CD, 0, 0, 0, 0], [92, 0, -CD+.12, 0, 0, 0, 0]]); D0 = np.linalg.norm(p)
    X = np.linspace(-1.6, 3., 897) if D0 < 2.5 else np.linspace(-11, 11, 1601); A_ = swing(t, X)*(1-dead); r_ = .00072+.00080*max(0, D0-.6); ta = since(t) if t < STOP else 9.; flash = np.exp(-((np.abs(X)-ta*(4.5+9*wide))/(.35+1.2*wide))**2)*math.exp(-ta*2.2)
    end = 1-.35*f1(88.4, 90, t)+.03*math.sin((t-88)*1.7); base = .85+1.0*dead+.25*np.sin(X*(2.1-1.7*wide)-t*.9)*(1-dead); G['floor'].location.z = -ip(t, [75.8, 79.6, 81.4, 83.4, 84], [.15, .17, 1.3, 7, 9]); G['floor'].hide_render = t > 83.4; G['fm'].data.energy = 120*f1(75.7, 76.6, t)*(1-f1(78.8, 80.4, t))+1e-4; B = (base*(1 if t < STOP else end)+3.2*flash*(1-dead))[:, None]*(np.array([1., .70, .38])*2.3*(1-dead)+np.array([1., .74, .44])*1.35*dead);        # the string itself, and the soft veil its swing leaves in the air
    ra = np.abs(A_)/r_; lines(np.stack([X, 0*X, .22*A_*math.sin(t*61)], -1)[None], r_*(1+.45*dead), (B*(.30+.70/(1+.55*ra))[:, None])[None])
    if ra.max() > .4: cc = np.linspace(-1, 1, 41)[:, None]; pr = (.45+.8*cc**2)*np.clip((1-np.abs(cc))/.16, 0, 1)**1.3; glow_grid('veil', np.stack([X+0*cc, .003+0*X*cc, cc*(np.abs(A_)+r_*.8)], -1), (B[None]*(.50*pr/(1+.16*ra)*np.clip(ra*1.5, 0, 1))[..., None]), G['veil'])
    for j, h in enumerate(SH):                         # frost shaken off by every blow
        x = t-h
        if not 0 < x < 2.2: continue
        r = np.random.default_rng(90+j); n = 260; sc = ip(h, *SCK); x0 = r.uniform(-1., 2., n)*sc if sc < 2 else r.uniform(-6, 6, n); v = r.normal(0, .16, (n, 3))*sc; v[:, 2] = np.abs(v[:, 2])*.8; p_ = np.stack([x0, 0*x0, 0*x0], 1)+v*((1-math.exp(-2.4*x))/2.4); p_[:, 2] -= .10*sc**.6*x*x; f = r.uniform(.3, 1., n)*max(0, 1-x/2.2)*f1(0, .06, x); specks(p_, (.0008+.0020*r.random(n)**2)*sc**.72, (np.array([1, .85, .66])*(.5+2.6*math.exp(-x*3))+SILK*.4)*f[:, None])
    if 82.6 < t < STOP+.24: snow(t, p, dead, fr)
    far_ = f1(80.9, 82.0, t)*(1-f1(84.2, 85.2, t))      # one light, far on the other side of the night
    if far_ > .01: specks(np.array([[8.6, 40., 7.2]]), np.array([.25]), np.array([[1., .47, .16]])*6.*far_*(1+.08*math.sin(t*6.1)*math.sin(t*3.7)))
    return cam(p, q, 35, ip(t, [75.8, 79.6, 82, 83], [2.4, 2.8, 5.6, 8]), (0, 0, 0), ip(t, [75.8, 79.6, 82.5], [.05, .03, 0]), exp=.4)
def snow(t, cp, dead, fr):
    inn = f1(82.7, 84.6, t); free = np.stack([(FQ[:, 0]-.5)*17, -6.5+13*FQ[:, 1], np.mod(FQ[:, 2]*10-(.45+.5*FQ[:, 3])*(t-82), 10)-5], 1); free[:, 0] += .22*np.sin(t*.9+FQ[:, 3]*40)
    st = np.where(FI < 9, 84.35, np.where(FI < 18, 85.0, np.where(FI < 24, 86.2, 86.6)))+.35*FQ[:, 3]+.045*(FI % 9); s = np.clip((t-st)/1.25, 0, 1); s = s*s*(3-2*s)
    tl = rad(ip(t, [84, 88.0, 88.16], [22, 47, 49]))*(1-f1(STOP, STOP+.24, t)); a = FTH-.16*(t-84)*(1+1.2/FR)*(.85+.3*FQ[:, 2]); rr = FR+.055*wv('vlo', FTH*3+FI*.31+t*.4, 60)*(1-dead); cs, sn = math.cos(tl), math.sin(tl); goal = np.stack([rr*np.sin(a), rr*np.cos(a)*cs, rr*np.cos(a)*sn], -1); pos = free*(1-s[:, None])+goal*s[:, None]+np.sin(s*math.pi)[:, None]*np.array([0, 0, .5])+(np.sin(t*.8+FTH*5+FQ[:, 3]*40)*.014*(1-dead))[:, None]*np.array([0, -sn, cs])
    sz = (.0062+.014*np.mod(FQ[:, 1]*29.3, 1)**4)*(1+.35*(1-s)); ln = .008+.030*FQ[:, 2]**2; tg = np.stack([np.cos(a), -np.sin(a)*cs, -np.sin(a)*sn], -1)*ln[:, None]*s[:, None]+np.array([.15, 0, 1.])*(sz*.4*(1-s))[:, None]
    near = np.linalg.norm(pos-np.array(cp), axis=1); dy = np.maximum(.5, pos[:, 1]-cp[1]); low = 1-.55*np.exp(-((pos[:, 2]/dy+.215)/.05)**2)*(np.abs(pos[:, 0]/dy) < .32); wr = lambda z: np.mod(z+math.pi, tau)-math.pi; band = .7+.5*np.sin(FR*9.)*np.sin(FR*3.1+1); hush = .30+2.3*np.exp(-(wr(a-.62)/.34)**2)+1.9*np.exp(-(wr(a-.62-math.pi)/.40)**2); br = inn*(.15+1.5*np.mod(FQ[:, 0]*37.7, 1)**2.2)*np.where(FQ[:, 3] < .10, 1, sm(0, .4, s))*low*((1-s)*1.1+s*band*hush); br = br*(1+1.4*hit(t, 2.6)*np.exp(-((FR-since(t)*8)/1.3)**2)*s) if t < STOP else br*(1-f1(.10, .75, fr)); keep = (near > 2.4+3.5*dead) & (br > .008) & ((FQ[:, 3] < .10) | (s > .02))
    specks(pos[keep], sz[keep], SILK*(1.45*br[keep, None]), tg[keep])

SHOTS = [(0, table_setup, s_open), (32.24, lake_setup, s_lake), (46.55, web_setup, s_web), (60.72, can_setup, s_canyon), (72.96, hope_setup, s_hope), (75.84, string_setup, s_string), (999, None, None)]
if __name__ == '__main__':
    frames = [int(x) for x in A.list.split(',')] if A.list else range(A.f0, A.f1, A.step); os.makedirs(A.out, exist_ok=True); cur = -1; KEEP = set(); camo = None
    for fr in frames:
        out = os.path.join(A.out, '%04d.png' % fr)
        if os.path.exists(out): continue
        t = fr/24.; i = next(j for j in range(len(SHOTS)-1) if SHOTS[j][0]-.011 <= t < SHOTS[j+1][0]-.011); t0 = time.time()
        try:
            if i != cur:
                for o in list(D.objects): D.objects.remove(o)
                for b in (D.collections, D.hair_curves, D.meshes, D.lights, D.cameras, D.curves):
                    for x in list(b): b.remove(x)
                G.clear(); S.render.use_motion_blur = False; SHOTS[i][1](); camo = common.camera((0, -3, 1), (0, 0, 0)); KEEP = set(D.objects); cur = i
            for o in list(D.objects):
                if o not in KEEP: D.objects.remove(o)
            for b in (D.hair_curves, D.meshes):
                for x in list(b):
                    if not x.users: b.remove(x)
            c = SHOTS[i][2](t); common.aim(camo, c['p'], c['q'], c['focus'], c['roll']); camo.data.lens = c['lens']; camo.data.dof.aperture_fstop = c['f']; S.view_settings.exposure = c['exp']; t1 = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, SHOTS[i][2].__name__, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
        except Exception: print('ERROR', fr, traceback.format_exc()[-700:].replace('\n', ' | '), flush=True); cur = -1
