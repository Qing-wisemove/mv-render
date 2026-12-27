# -*- coding: utf-8 -*-
"""10 s, song 124.0-134.0. The blue window opens on a turning record; the needle comes down and draws a tenement of lights out of it; we lean out.
blender -b -P well_take.py -- --out DIR --f0 0 --f1 240 --step 3 --res 1920x1080 --spp 48   (or --list 10,20)"""
import os, sys, time, math, argparse; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--f0', type=int, default=0); ap.add_argument('--f1', type=int, default=240); ap.add_argument('--step', type=int, default=1); ap.add_argument('--list'); ap.add_argument('--res', default='640x360'); ap.add_argument('--spp', type=int, default=16); B = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
sys.argv = ['x', '--', '--look', 'then', '--res', B.res, '--spp', str(B.spp), '--out', B.out]
exec(open(os.path.join(HERE, 'well_still.py'), encoding='utf-8').read().split('# the window we lean out of')[0])          # the whole building, standing still
S.render.use_persistent_data = False; S.render.use_motion_blur = True; S.render.motion_blur_shutter = .5; S.render.fps = 24
f1 = lambda a, b, x: float(sm(a, b, x)); rad = math.radians
def ip(t, ks, vs):
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); h = np.diff(ks); d = np.diff(vs)/h; m = np.concatenate([[d[0]], np.where(d[:-1]*d[1:] > 0, 2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12), 0), [d[-1]]]); t = min(max(t, ks[0]), ks[-1]); i = min(np.searchsorted(ks, t, 'right')-1, len(h)-1); x = (t-ks[i])/h[i]
    return float(vs[i]*(1+2*x)*(1-x)**2+m[i]*h[i]*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+m[i+1]*h[i]*x*x*(x-1))
# ---------- time ----------
OPEN, LAND, SLOW, STOP, POLE = .55, 1.66, 5.75, 7.45, 7.05; W0 = rad(90); TT = np.linspace(-1, 12, 13001); OM = W0*(1-sm(SLOW, STOP, TT)); PH = np.cumsum(OM)*(TT[1]-TT[0]); PH -= np.interp(LAND, TT, PH)
phi = lambda t: float(np.interp(t, TT, PH)); omega = lambda t: float(np.interp(t, TT, OM)); RISE = rad(70)
NEED = rad(70); OUT = NEED-.62; ZC = -6.3; LAB = 1.62
# ---------- freeze the building into plain vertex arrays ----------
dg = bpy.context.evaluated_depsgraph_get(); MB, CB, LB = [], [], []
for o in list(S.objects):
    if o.type == 'MESH' and o.modifiers: me = D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me
for o in list(S.objects):
    if o.type == 'MESH': c = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', c); o.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT'); MB.append((o, c.reshape(-1, 3).astype(float)))
    elif o.type == 'CURVES': a = o.data.attributes['position'].data; c = np.empty(len(a)*3, np.float32); a.foreach_get('vector', c); o.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT'); CB.append((o, c.reshape(-1, 3).astype(float)))
    elif o.type == 'LIGHT': LB.append((o, np.array(o.location[:]), o.data.energy, q.uniform(0, 9)))
print('FROZEN', len(MB), sum(len(c) for _, c in MB), len(LB))
def rot(P, a): c, s = math.cos(a), math.sin(a); return np.stack([P[:, 0]*c+P[:, 1]*s, -P[:, 0]*s+P[:, 1]*c, P[:, 2]], 1)
def played(x, y, ph): th = np.arctan2(x, y); d = np.mod(NEED-(th-ph), tau); return (ph-d) if ph > 0 else -1-0*d, d            # radians since the needle passed this bit for the first time
def place(P, t, cam):
    ph = phi(t); w = omega(t); X = rot(P, ph); pl, _ = played(X[:, 0], X[:, 1], ph); g = sm(0., RISE, pl); d = cam[2]-X[:, 2]; D0 = cam[2]-ZC; d1 = d*g+(D0+.10)*(1-g); k = np.where(d > 1., d1/np.maximum(d, 1.), 1.); Y = X.copy(); Y[:, 0] = cam[0]+(X[:, 0]-cam[0])*k; Y[:, 1] = cam[1]+(X[:, 1]-cam[1])*k; Y[:, 2] = np.where(d > 1., cam[2]-d1, X[:, 2]); return Y, np.stack([w*X[:, 1]*k, -w*X[:, 0]*k, 0*k], 1), g
# ---------- the record that has not been played yet ----------
vin = vinyl('rec', .010, .26, .16, 1.); lm = D.materials.new('label'); lm.use_nodes = True; _b = lm.node_tree.nodes['Principled BSDF']; _i = lm.node_tree.nodes.new('ShaderNodeTexImage'); _i.image = D.images.load(os.path.join(HERE, 'label.png')); _g = lm.node_tree.nodes.new('ShaderNodeMix'); _g.data_type = 'RGBA'; _g.blend_type = 'MULTIPLY'; _g.inputs[0].default_value = 1; _g.inputs[7].default_value = (.30, .26, .20, 1); lm.node_tree.links.new(_i.outputs[0], _g.inputs[6]); lm.node_tree.links.new(_g.outputs[2], _b.inputs['Base Color']); _b.inputs['Roughness'].default_value = .55
REC = D.objects.new('rec', D.meshes.new('rec')); S.collection.objects.link(REC); EDGE = []
def record(t, cx, cy):
    ph = phi(t); nr, na = 190, 1260; R1 = np.concatenate([np.linspace(.02, LAB, 12), np.linspace(LAB+.001, 15, nr)]); R_, T_ = np.meshgrid(R1, np.linspace(0, tau, na+1), indexing='ij'); X, Y = R_*np.sin(T_), R_*np.cos(T_); pl, d = played(X, Y, ph); jag = .07+.15*(e.noise(np.stack([R_*2.2, np.sin(T_-ph)*4, np.cos(T_-ph)*4], -1), 1.)-.3); ok = (pl < .008) & ((tau-d > jag) | (ph <= 0) | (ph > rad(350))); wx = .012*np.sin(T_*2-ph*2)*R_/6; me = D.meshes.new('rec'); idx = np.arange(R_.size).reshape(R_.shape); q4 = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1); kf = ok[:-1, :-1] & ok[1:, 1:] & ok[:-1, 1:] & ok[1:, :-1]; F = q4[kf]; ring = np.broadcast_to(np.arange(len(R1)-1)[:, None], kf.shape)[kf]
    if not len(F): REC.hide_render = True; return
    REC.hide_render = False; me.vertices.add(R_.size); me.vertices.foreach_set('co', np.stack([X+cx, Y+cy, ZC+wx], -1).astype(np.float32).ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), 4, np.int32)); me.update(); me.materials.append(vin); me.materials.append(lm); me.polygons.foreach_set('material_index', (ring < 11).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); a = T_-ph; uv = np.stack([.5+.5*R_/LAB*np.sin(a), .5+.5*R_/LAB*np.cos(a)], -1).reshape(-1, 2)[F.ravel()]; u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', uv.astype(np.float32).ravel()); old = REC.data; REC.data = me; D.meshes.remove(old)
# ---------- arm of the record player / pole out of the window: one line ----------
def group(fn, bev):
    BOX.clear(); LINES.clear(); before = set(S.objects); fn(); flush(bev); return [o for o in S.objects if o not in before]
C0 = np.array([0, -.35]); hd = np.array([C0[0]+5.*math.sin(NEED), C0[1]+5.*math.cos(NEED), ZC]); out_ = np.array([math.sin(OUT), math.cos(OUT), 0]); p0 = hd+[0, 0, 1.15]; side = np.cross(out_, [0, 0, 1.])
def _arm(): [cyl(np.eye(4), 'chrome', p0+out_*(i*.4)+[0, 0, .02*i], p0+out_*(i*.4+.401)+[0, 0, .02*i+.02], .13, n=24) for i in range(28)]
def _head(): M = np.eye(4); M[:3, 0] = side; M[:3, 1] = out_; M[:3, 3] = hd; box(M, 'chrome', (0, .10, .95), (.72, 1.7, .20)); box(M, 'dark', (0, 0, .62), (.56, 1.1, .50)); box(M, 'sign', (0, -.52, .55), (.40, .05, .10)); cyl(M, 'metal', (0, -.30, .40), (0, -.12, .02), .05, .015, 10)
t1 = next(x for x in np.arange(0, 12, .05) if np.hypot(*(p0+out_*x)[:2]) > RAD(2)+.6); p1 = p0+out_*t1
def _pole(): cyl(np.eye(4), 'c3', p1, p0, .055, .035, 14); [cyl(np.eye(4), 'wood', p0+(p1-p0)*k-out_*.02, p0+(p1-p0)*k+out_*.02, .055, n=14) for k in (.16, .33, .5, .67, .84)]
ARM, HEAD, POLEO, LAN = group(_arm, .0), group(_head, .03), group(_pole, .003), group(lambda: ball(np.eye(4), 'lamp', (0, 0, 0), .15, n=20), 0)
wash = []
for k, w, h, m in ((1.0, .95, .85, 'white'), (2.05, .8, 1.0, 'c2'), (3.0, .75, .7, 'white'), (3.85, .6, .9, 'c1')): before = set(S.objects); cloth(p0+out_*k, out_, None, w, h, m, k*2.3); o = next(o for o in S.objects if o not in before); c = np.empty(len(o.data.vertices)*3, np.float32); o.data.vertices.foreach_get('co', c); wash.append((o, c.reshape(-1, 3).astype(float), (p0+out_*k)[2], k))
REL = D.collections.new('rec_only'); [REL.objects.link(o) for o in [REC]+ARM+HEAD]; RL = []
for az, el, w, c, sz in ((104-150, 9.5, 1000, (.55, .70, 1), 1.0), (163-150, 8.5, 520, (.62, .76, 1), .7), (150, 8., 760, (.55, .70, 1), .8), (235, 8.0, 420, (1, .66, .36), .7)): l = e.light('AREA', (13*math.sin(rad(az)), 13*math.cos(rad(az)), ZC+el), (0, 0, ZC), w, c, sz); l.light_linking.receiver_collection = REL; RL.append(l)
SPK = e.light('POINT', tuple(hd+[0, 0, .22]), (0, 0, 0), 0, (1, .46, .13), .10); TIP = e.light('POINT', tuple(p0-[0, 0, .55]), (0, 0, 0), 0, (1, .56, .22), .1)
# ---------- the blue window ----------
bl = D.materials.new('pane'); bl.use_nodes = True; N_, L_ = bl.node_tree.nodes, bl.node_tree.links; N_.remove(N_['Principled BSDF']); tr = N_.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.045, .17, .72, 1); gs = N_.new('ShaderNodeBsdfGlossy'); gs.inputs[0].default_value = (.5, .7, 1, 1); gs.inputs[1].default_value = .05; em_ = N_.new('ShaderNodeEmission'); em_.inputs[0].default_value = (.03, .16, .85, 1); em_.inputs[1].default_value = .10; mx = N_.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .08; ad = N_.new('ShaderNodeAddShader'); L_.new(tr.outputs[0], mx.inputs[1]); L_.new(gs.outputs[0], mx.inputs[2]); L_.new(mx.outputs[0], ad.inputs[0]); L_.new(em_.outputs[0], ad.inputs[1]); L_.new(ad.outputs[0], N_['Material Output'].inputs[0])
PZ, PW, PH_ = 5.75, 1.75, 1.18; SASH = []
for sx in (-1, 1):
    em = D.objects.new('hinge', None); S.collection.objects.link(em); em.location = (sx*PW, -.05, PZ); m_ = D.meshes.new('pane'); m_.from_pydata([(0, -PH_, 0), (0, PH_, 0), (-sx*PW, PH_, 0), (-sx*PW, -PH_, 0)], [], [(0, 1, 2, 3)]); m_.materials.append(bl); o = D.objects.new('pane', m_); S.collection.objects.link(o); o.parent = em; o.visible_shadow = False
    def _sash(): V = [np.array(v, float) for v in ((0, -PH_, 0), (0, PH_, 0), (-sx*PW, PH_, 0), (-sx*PW, -PH_, 0))]; I = np.eye(4); [cyl(I, 'wood', V[i], V[(i+1) % 4], .042, n=4) for i in range(4)]; cyl(I, 'wood', (0, 0, 0), (-sx*PW, 0, 0), .022, n=4); ball(I, 'enamel', (-sx*(PW-.09), .0, .05), .03)
    for o in group(_sash, 0): o.parent = em
    SASH.append((em, sx))
# ---------- sparks and warm motes ----------
RQ = np.random.default_rng(21); NS = 5200; SB = LAND+(6.6-LAND)*RQ.random(NS)**.9; SL = RQ.uniform(.5, 1.9, NS); SV = np.stack([RQ.normal(1.9, 1.0, NS), RQ.normal(0, 1.0, NS), RQ.uniform(.3, 2.6, NS)], 1); SS = RQ.uniform(.010, .028, NS)
tan_ = np.array([math.cos(NEED), -math.sin(NEED), 0]); rad_ = np.array([math.sin(NEED), math.cos(NEED), 0]); NM = 900; MP = np.stack([RQ.uniform(-8, 8, NM), RQ.uniform(-8, 8, NM), RQ.uniform(-34, 2, NM)], 1)
def temp_curl(P, sz, col, seed): return e.curls('tmp', P, sz, col, sz*.22, ml, 7, (.8, 3.), seed) if len(P) else None
e.light('AREA', (0, 0, 16), (0, 0, 0), 620, (.24, .42, 1), 14).visible_glossy = False; e.world((.016, .034, .095), .55); cam = common.camera((0, 0, 7), (0, 0, 0), 19, 4.); e.bloom(.24, .55, 1.6); S.cycles.max_bounces = 7; S.cycles.transparent_max_bounces = 40; S.cycles.sample_clamp_indirect = 3; S.view_settings.look = 'AgX - High Contrast'
SMAP = next(n for n in MAT['steam'].node_tree.nodes if n.type == 'MAPPING'); SEM = next(n for n in MAT['steam'].node_tree.nodes if n.type == 'EMISSION'); FIRE = MAT['fire'].node_tree.nodes['Principled BSDF']; LAMPM = MAT['lamp'].node_tree.nodes['Principled BSDF']
K = [[0, 0, -.30, 7.55, .7], [1.2, 0, -.32, 7.30, .7], [2.5, -.05, -.36, 5.55, .7], [5.6, -.12, -.50, 4.85, .75], [7.0, -.12, -.55, 3.6, .8], [8.4, .10, -.40, -.8, .6], [10, .55, .10, -7.6, .35]]; K = np.array(K)
frames = [int(x) for x in B.list.split(',')] if B.list else range(B.f0, B.f1, B.step); os.makedirs(B.out, exist_ok=True)
for fr in frames:
    out = os.path.join(B.out, '%04d.png' % fr)
    if os.path.exists(out): continue
    t0 = time.time(); t = fr/24.; ph = phi(t); CPt = np.array([ip(t, K[:, 0], K[:, i]) for i in (1, 2, 3)])
    for o in [o for o in S.objects if o.name.startswith('tmp')]: h_ = o.data; D.objects.remove(o); D.hair_curves.remove(h_)
    for o, P in MB: Y, V, _ = place(P, t, CPt); o.data.vertices.foreach_set('co', Y.astype(np.float32).ravel()); o.data.attributes['velocity'].data.foreach_set('vector', V.astype(np.float32).ravel()); o.data.update(); o.hide_render = t < LAND
    for o, P in CB: Y, V, _ = place(P, t, CPt); o.data.attributes['position'].data.foreach_set('vector', Y.astype(np.float32).ravel()); o.data.attributes['velocity'].data.foreach_set('vector', V.astype(np.float32).ravel()); o.data.update_tag(); o.hide_render = t < LAND
    for o, P, en, s_ in LB: Y, _, g = place(P[None], t, CPt); o.location = Y[0]; g = float(g[0]); o.data.energy = en*g**1.5*(1+.9*math.exp(-((g-.55)/.16)**2))*(1+.10*math.sin(t*11+s_*7)*math.sin(t*17+s_*3))+1e-4; o.hide_render = g < .004
    cx, cy = C0; record(t, cx, cy); lf = ip(t, [0, .9, LAND, 10], [1.5, 1.5, 0, 0]); sw = f1(POLE-.45, POLE+.05, t); sw2 = f1(POLE, POLE+.5, t)
    # arm -> pole
    s_ = 1-.62*sw; Mx = np.outer(out_, out_)*(1-s_)+np.eye(3)*s_; M4 = np.eye(4); M4[:3, :3] = Mx; M4[:3, 3] = p0-Mx@p0+[0, 0, lf]
    for o in ARM: o.matrix_world = Matrix(M4.tolist()); o.hide_render = t >= POLE
    hs = 1-.80*sw; H4 = np.eye(4)*hs; H4[3, 3] = 1; H4[:3, 3] = p0*(1-hs)+[0, 0, lf]
    for o in HEAD: o.matrix_world = Matrix(H4.tolist()); o.hide_render = t >= POLE
    for o in POLEO: o.hide_render = t < POLE
    for o in LAN: o.location = p0-out_*.10-[0, 0, .10]; o.scale = [1+1.2*math.exp(-abs(t-POLE)*5)]*3; o.hide_render = t < POLE-.04
    TIP.data.energy = (60+420*math.exp(-(t-POLE)*4))*(t >= POLE)+1e-4
    for o, P, z0, k in wash: u = f1(POLE+.05+.16*k, POLE+.65+.16*k, t); Y = P.copy(); d_ = z0-P[:, 2]; Y[:, 2] = z0-d_*u; Y += side*(.10*np.sin(t*2.6+k*2+d_*2)*d_)[:, None]; o.data.vertices.foreach_set('co', Y.astype(np.float32).ravel()); o.data.update(); o.hide_render = u < .02
    on = float(LAND <= t)*(1-f1(rad(352), rad(362), ph)); SPK.data.energy = 160*on*(1+.25*math.sin(t*57))+500*math.exp(-abs(t-LAND)*9)*(t >= LAND)+1e-4
    if on > .02: rr = np.linspace(LAB*.2, 14, 220); kk = np.exp(-((rr-5.)/2.2)**2); w_ = np.stack([cx+rr*math.sin(NEED), cy+rr*math.cos(NEED), 0*rr+ZC+.03], -1); e.curves('tmp', w_[None], (.012+.030*kk)[None]*on, ((.6+15*kk)[:, None]*np.array([1, .50, .14])*on)[None], ml)
    a = t-SB; k = (a > 0) & (a < SL)
    if k.any(): x = a[k][:, None]; v = SV[k]; dr = (1-np.exp(-1.3*x))/1.3; P = hd+[0, 0, .08]+tan_*v[:, :1]*dr+rad_*v[:, 1:2]*dr+np.array([0, 0, 1.])*(v[:, 2:]*dr); f = np.exp(-x/.35); fade = np.clip((SL[k]-a[k])/.4, 0, 1); temp_curl(P, SS[k]*fade, f*np.array([7, 3, .8])+(1-f)*GOLD*1.5, 1+fr)
    mt = f1(3, 6.5, t)
    if mt > .02: P = MP.copy(); P[:, 2] = np.mod(P[:, 2]+36+.45*t, 38)-36; P[:, 0] += .3*np.sin(t*.7+MP[:, 1]*3); d = np.linalg.norm(P-CPt, axis=1); k = (np.hypot(P[:, 0], P[:, 1]) < 9.5-.12*np.abs(P[:, 2])) & (d > 1.4); temp_curl(P[k], (.008+.0009*d[k]), GOLD*(2.2*mt)*np.ones((k.sum(), 3)), 77)
    op = f1(OPEN, OPEN+.95, t)**.8
    for em, sx in SASH: em.rotation_euler = (0, -sx*rad(97)*op, 0); em.hide_render = t > 4
    SEM.inputs[1].default_value = .22+.40*f1(5.5, 8.5, t); SMAP.inputs['Location'].default_value = (.10*t, .05*t, -.42*t); FIRE.inputs['Emission Strength'].default_value = 14*(1+.35*math.sin(t*23)*math.sin(t*37)); LAMPM.inputs['Emission Strength'].default_value = 34
    q_ = (CPt[0]*.6, CPt[1]+K[0, 4]*1.0+.35, CPt[2]-30); common.aim(cam, tuple(CPt), q_, None, ip(t, [0, 5, 7.5, 10], [0, .02, .08, .34])); cam.data.dof.focus_distance = CPt[2]-ip(t, [0, 5, 7, 10], [ZC, ZC, -8, -14]); cam.data.dof.aperture_fstop = 5.6; S.view_settings.exposure = ip(t, [0, 1.6, 6, 10], [.55, .55, .50, .60]); t1_ = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, 'build', round(t1_-t0, 1), 'render', round(time.time()-t1_, 1), flush=True)
