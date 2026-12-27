# -*- coding: utf-8 -*-
"""Everything is engraved on the record: meshes are cut by one family of cones around the spindle,
each cut is a groove line, and the line trembles with the real vocal waveform."""
import bpy, math, os, wave as _w, numpy as np
from mathutils import Vector
D = bpy.data
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..', '')
C = np.array([0., 7.0])            # spindle, behind the sofa
rng = np.random.default_rng(7)

# ---------- sound ----------
def _load(t0, t1, name='vocals'):
    w = _w.open(ROOT+'工程/stems/htdemucs/song/%s.wav' % name); sr = w.getframerate(); w.setpos(int(t0*sr))
    x = np.frombuffer(w.readframes(int((t1-t0)*sr)), '<i2').reshape(-1, w.getnchannels()).mean(1).astype(np.float32)
    return x, sr
def sound(t0=60.8, t1=86., k=24):
    """wig: low-passed waveform for the tremble; env: loudness for the relief (100 values per second)"""
    x, sr = _load(t0, t1); n = len(x)//k*k; y = x[:n].reshape(-1, k).mean(1); y /= np.percentile(np.abs(y), 98)+1e-6
    h = sr//100; m = len(x)//h*h; e = np.sqrt((x[:m].reshape(-1, h)**2).mean(1)); e = np.convolve(e, np.hanning(9)/np.hanning(9).sum(), 'same'); e /= np.percentile(e, 98)
    return np.clip(y, -1.3, 1.3), np.clip(e, 0, 1.25)
_c = os.path.join(HERE, 'sound.npz')                 # cached, so the laptop does not need the stems
if not os.path.exists(_c): _a, _b = sound(); np.savez(_c, wig=_a.astype(np.float32), env=_b.astype(np.float32))
WIG, ENV = (np.load(_c)[k] for k in ('wig', 'env'))
def wig(u): u = np.mod(u, len(WIG)-1); i = u.astype(int); f = u-i; return WIG[i]*(1-f)+WIG[i+1]*f
def env(u): u = np.mod(u, len(ENV)-1); i = u.astype(int); f = u-i; return ENV[i]*(1-f)+ENV[i+1]*f

# ---------- smooth value noise (numpy) ----------
_T = np.random.default_rng(3).random((64, 64, 64)).astype(np.float32)
def noise(P, s=1.):
    P = np.asarray(P)*s; i = np.floor(P).astype(int); f = P-i; f = f*f*(3-2*f); r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                r = r+_T[(i[..., 0]+a) & 63, (i[..., 1]+b) & 63, (i[..., 2]+c) & 63]*(f[..., 0] if a else 1-f[..., 0])*(f[..., 1] if b else 1-f[..., 1])*(f[..., 2] if c else 1-f[..., 2])
    return r
def smooth(a, b, x): t = np.clip((x-a)/(b-a), 0, 1); return t*t*(3-2*t)

# ---------- meshes ----------
def rbox(c, size, r, n=(120, 70, 70), puff=0.):
    """rounded box as six grids; returns verts, tris"""
    size = np.array(size)/2.; V, F, o = [], [], 0
    for ax in range(3):
        u, v = [(1, 2), (2, 0), (0, 1)][ax]
        for sg in (-1, 1):
            a = np.linspace(-1, 1, n[u]); b = np.linspace(-1, 1, n[v]); A, B = np.meshgrid(a, b, indexing='ij'); P = np.zeros(A.shape+(3,)); P[..., ax] = sg; P[..., u] = A; P[..., v] = B
            Q = P*size; I = np.clip(Q, -(size-r), size-r); d = Q-I; l = np.linalg.norm(d, axis=-1, keepdims=True); Q = I+d/np.maximum(l, 1e-9)*r
            if puff: Q[..., ax] += sg*puff*(1-A**2)*(1-B**2)
            V.append(Q.reshape(-1, 3)); k = np.arange(A.size).reshape(A.shape)+o; q = np.stack([k[:-1, :-1], k[1:, :-1], k[1:, 1:], k[:-1, 1:]], -1).reshape(-1, 4)
            if sg < 0: q = q[:, ::-1]
            F += [q[:, [0, 1, 2]], q[:, [0, 2, 3]]]; o += A.size
    return np.concatenate(V)+np.array(c), np.concatenate(F)
def add_mesh(name, V, F, m, sm=True):
    me = D.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); k = F.shape[1]
    me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, k, dtype=np.int32)); me.polygons.foreach_set('loop_total', np.full(len(F), k, np.int32))
    if sm: me.polygons.foreach_set('use_smooth', np.ones(len(F), bool))
    me.update(); me.materials.append(m); o = D.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

# ---------- groove lines ----------
def gval(P, kz=1.):
    d = P[..., :2]-C; r = np.hypot(d[..., 0], d[..., 1]); th = np.arctan2(d[..., 0], -d[..., 1]); return -r+kz*P[..., 2], r, th
def cut(V, F, pitch, kz=1., amp=.28, ws=900.):
    """marching triangles: segments (n,2,3) where the surface meets the groove cones; plus line index"""
    g, _, th = gval(V, kz); g = (g+th*pitch/math.tau)/pitch; T = g[F]; lo = np.ceil(T.min(1)); hi = np.floor(T.max(1)); n = np.maximum(hi-lo+1, 0).astype(int)
    f = np.repeat(np.arange(len(F)), n); lev = lo[f]+(np.arange(len(f))-np.repeat(np.cumsum(n)-n, n)); a = T[f]; P = V[F[f]]; E = np.zeros((len(f), 2, 3)); cnt = np.zeros(len(f), int)
    for i, j in ((0, 1), (1, 2), (2, 0)):
        x, y = a[:, i], a[:, j]; h = (np.minimum(x, y) <= lev) & (np.maximum(x, y) > lev) & (cnt < 2); w = np.flatnonzero(h); t = ((lev[w]-x[w])/(y[w]-x[w]))[:, None]; E[w, cnt[w]] = P[w, i]*(1-t)+P[w, j]*t; cnt[w] += 1
    ok = cnt == 2; E, lev, f = E[ok], lev[ok], f[ok]
    N = np.cross(P[ok][:, 1]-P[ok][:, 0], P[ok][:, 2]-P[ok][:, 0]); N /= np.linalg.norm(N, axis=1)[:, None]+1e-12
    # lateral tremble along the cone gradient; the same function of position on both sides of a joint keeps lines continuous
    _, r, t = gval(E, kz); s = wig(t*r*ws+lev[:, None]*1379.)*amp*pitch; d = np.array([0, .7071, .7071]); T = d-N*(N@d)[:, None]; E = E+s[..., None]*T[:, None]
    return E, lev, N
def curves(name, E, rad, col, m):
    """E (n,k,3) polylines of equal length, rad (n,k), col (n,k,3)"""
    n, k = E.shape[:2]
    if not n: return None                               # Blender crashes on an empty curve object
    hc = D.hair_curves.new(name); hc.add_curves([k]*n); hc.attributes['position'].data.foreach_set('vector', E.astype(np.float32).ravel())
    a = hc.attributes.get('radius') or hc.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.broadcast_to(rad, (n, k)).astype(np.float32).ravel())
    c = hc.attributes.new('glow', 'FLOAT_VECTOR', 'POINT'); c.data.foreach_set('vector', np.broadcast_to(col, (n, k, 3)).astype(np.float32).ravel())
    hc.materials.append(m); o = D.objects.new(name, hc); bpy.context.scene.collection.objects.link(o); return o

# ---------- materials ----------
def line_mat(name='line', body=.25):
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'glow'
    b.inputs['Base Color'].default_value = (.8*body, .8*body, .8*body, 1); b.inputs['Roughness'].default_value = .5; L.new(a.outputs['Vector'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; return m
def vinyl(name='vinyl', rough=.22, base=.004):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (base, base, base*1.15, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .55; return m

# ---------- the disc: polar height field around the spindle ----------
def disc(h, r0, r1, pitch, th0, th1, mv, ml, style, step=.012, amp=.28, rad=.0011, ws=900., occl=True, k=9, fine=1.):
    """h(X,Y,i,r,th) -> z. style(P,lev) -> (rad multiplier, colour, keep). Lines in chunks of k points."""
    R = np.arange(r0, r1, pitch); objs = []; Es = []; Lv = []
    n = int(max(abs(th0), abs(th1))*2*r1/step)//(k-1)*(k-1)+1; T = np.linspace(th0, th1, n); RR, TT = np.meshgrid(R, T, indexing='ij'); lev = np.round(RR/pitch); RS = RR+TT*pitch/math.tau
    s = wig(TT*RR*ws+lev*1379.)*amp*pitch; X = C[0]+(RS+s)*np.sin(TT); Y = C[1]-(RS+s)*np.cos(TT); Z = h(X, Y, lev, RR, TT); P = np.stack([X, Y, Z], -1)
    if occl:
        q = max(1, int(round(.02/step))); G = np.stack([C[0]+RS*np.sin(TT), C[1]-RS*np.cos(TT), Z-rad*.6], -1)[:, ::q]; a, b = G.shape[:2]; i = np.arange(a*b).reshape(a, b); add_mesh('disc', G.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), mv)
    idx = np.arange(0, n-1, k-1)[:, None]+np.arange(k); E = P[:, idx].reshape(-1, k, 3); lv = np.repeat(lev[:, 0], len(idx)); w, c, keep = style(E, lv); keep = keep.any(1); objs.append(curves('disc_l', E[keep], (rad*w)[keep], c[keep], ml)); return objs

# ---------- the sofa: two seats that remember two people ----------
def sofa(dl=1., dr=1.):
    """dl, dr: depth of the left / right hollow (left = me, right = you; as seen from the front)"""
    parts = []; seat = .43
    parts.append(rbox((0, .02, .20), (1.72, .84, .24), .05, (300, 90, 60)))
    parts.append(rbox((0, .40, .50), (1.76, .20, .78), .09, (300, 50, 160)))
    for sx in (-1, 1): parts.append(rbox((sx*.90, .02, .33), (.22, .92, .58), .10, (60, 150, 120)))
    for sx, d in ((-1, dl), (1, dr)):
        V, F = rbox((sx*.395, -.05, .375), (.775, .74, .17), .065, (170, 160, 50), .028); top = smooth(.36, .43, V[:, 2])
        x = V[:, 0]-sx*.30; y = V[:, 1]+.03; b = np.exp(-((x/.175)**2+(y/.20)**2)**1.25); rim = np.exp(-((np.hypot(x/.175, y/.20)-1.45)/.32)**2); V[:, 2] += top*d*(-.098*b+.014*rim); parts.append((V, F))
        V, F = rbox((sx*.395, .285, .635), (.765, .17, .44), .075, (170, 50, 120), .035); fr = smooth(.27, .20, V[:, 1]); V[:, 1] += fr*d*.05*np.exp(-((V[:, 0]-sx*.30)/.17)**2-((V[:, 2]-.60)/.17)**2); V[:, 1] += (V[:, 2]-.45)*.16; parts.append((V, F))
    for sx in (-1, 1):
        for y in (-.32, .36): parts.append(rbox((sx*.78, y, .04), (.06, .06, .10), .012, (10, 10, 14)))
    return parts

# ---------- render ----------
def light(kind, loc, aim, power, col, size=1., spread=None):
    l = D.lights.new('l', kind); l.energy = power; l.color = col; o = D.objects.new('l', l); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(aim)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False
    if kind == 'AREA': l.size = size; l.spread = spread or math.pi
    elif kind == 'SUN': l.angle = size
    else: l.shadow_soft_size = size
    return o
def bloom(strength=.35, size=.6, thr=1.):
    s = bpy.context.scene
    if hasattr(s, 'compositing_node_group'):           # Blender 5
        t = D.node_groups.new('comp', 'CompositorNodeTree'); s.compositing_node_group = t; t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); c = t.nodes.new('NodeGroupOutput')
    else: s.use_nodes = True; t = s.node_tree; t.nodes.clear(); c = t.nodes.new('CompositorNodeComposite')
    a = t.nodes.new('CompositorNodeRLayers'); g = t.nodes.new('CompositorNodeGlare')
    if 'Type' in g.inputs: g.inputs['Type'].default_value = 'Bloom'; g.inputs['Quality'].default_value = 'High'
    else: g.glare_type = 'BLOOM'; g.quality = 'HIGH'
    for k, v in (('Threshold', thr), ('Strength', strength), ('Size', size)): g.inputs[k].default_value = v
    t.links.new(a.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], c.inputs[0])
def world(col, k):
    w = D.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (*col, 1); b.inputs[1].default_value = k
def grid(name, P, m):
    a, b = P.shape[:2]; i = np.arange(a*b).reshape(a, b); return add_mesh(name, P.reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), m)
def rows(name, P, rad, col, keep, m, k=9):
    """P (lines, n, 3) -> chunks of k points that share their end points, so broken lines can drop out"""
    n = P.shape[1]; idx = np.arange(0, n-k+1, k-1)[:, None]+np.arange(k); f = lambda a, *s: np.broadcast_to(a, P.shape[:2]+s)[:, idx].reshape(-1, k, *s); q = f(keep).all(1); return curves(name, f(P, 3)[q], f(rad)[q], f(col, 3)[q], m)
def curls(name, p, size, col, rad, m, k=9, turn=(1., 5.), seed=1):
    """shavings: small helical arcs"""
    r = np.random.default_rng(seed); n = len(p); a = r.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(0, 1, (n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; c = np.cross(a, b); t = np.linspace(-.5, .5, k)[None, :, None]*r.uniform(*turn, n)[:, None, None]; s = size[:, None, None]
    P = p[:, None]+s*(b[:, None]*np.cos(t)+c[:, None]*np.sin(t)+a[:, None]*t*r.uniform(.05, .5, n)[:, None, None]); return curves(name, P, np.broadcast_to(rad[:, None], (n, k)), np.broadcast_to(col[:, None], (n, k, 3)), m)
def start():
    import argparse, sys, common
    ap = argparse.ArgumentParser(); ap.add_argument('--look', default=''); ap.add_argument('--res', default='960x540'); ap.add_argument('--spp', type=int, default=48); ap.add_argument('--out', required=True); A = ap.parse_args(sys.argv[sys.argv.index('--')+1:]); return A, common.setup(*map(int, A.res.split('x')), A.spp)
def shoot(S, A, exposure=.35, look='AgX - High Contrast'):
    import time; S.view_settings.look = look; S.view_settings.exposure = exposure; S.render.filepath = A.out; t = time.time(); bpy.ops.render.render(write_still=True); print('FRAME', A.look, round(time.time()-t, 1), flush=True)
GOLD, HOT, ASH = np.array([1., .47, .115]), np.array([1., .76, .40]), np.array([.62, .74, .95])
