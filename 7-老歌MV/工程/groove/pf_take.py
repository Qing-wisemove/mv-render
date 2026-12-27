# -*- coding: utf-8 -*-
"""Segment B2, frames 4615-5016 (song 192.3-209.0 s) and 5208-5390 (217.0-224.6 s). The cover wears away, only the year is left, the needle lets the last wave pass; dawn on the real turntable.
blender -b -P pf_take.py -- --out DIR --f0 4615 --f1 5016 --step 2 --res 1920x1080 --spp 24   (or --list 4700,5300)"""
import sys, os, time, math, traceback; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import pb_take as B; from pb_take import F, A, D, e, np, bpy, common, sm, tau, unit, body_mat, sheet, normals, swap, lines, cam, cam_keys, ip, f1, GOLD, HOT, ASH, WARM
G = {}; S0 = lambda: bpy.context.scene

def image(name, px):                                   # float image from an array (rows from bottom to top)
    im = D.images.get(name) or D.images.new(name, px.shape[1], px.shape[0], float_buffer=True, is_data=True); a = np.ones((*px.shape[:2], 4), np.float32); a[..., :px.shape[2]] = px; im.pixels.foreach_set(a.ravel()); im.update(); return im
def paint(name, im, him=None, rough=.6, spec=.3, bump=.3, dist=.004, glow=False, ext='EXTEND'):       # colour from one image, relief (r), roughness (g), metal (b) from another
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; i = N.new('ShaderNodeTexImage'); i.image = im; i.extension = ext; L.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    if him: h = N.new('ShaderNodeTexImage'); h.image = him; h.extension = ext; s = N.new('ShaderNodeSeparateColor'); L.new(h.outputs[0], s.inputs[0]); u = N.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = dist; L.new(s.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); L.new(s.outputs[1], b.inputs['Roughness']); L.new(s.outputs[2], b.inputs['Metallic'])
    if glow: x = N.new('ShaderNodeMixRGB'); x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[2].default_value = (1, .62, .28, 1); L.new(s.outputs[2], x.inputs[1]); L.new(x.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = glow
    return m
def uvgrid(name, P, UV, m):
    o = e.grid(name, P, m); me = o.data; vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', vi); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', UV.reshape(-1, 2)[vi].astype(np.float32).ravel()); return o

# ====================== 192.3-195.58  the sleeve ======================
CEN = np.array([.0, .06]); WIN = (3, 14); Tw = 194.86
def turn_of(r): return np.clip((1.95-r)/1.95, 0, 1)
def when(x, z):                                        # when the needle of time reaches this bit of the picture: round and round, from the rim to the middle
    dx, dz = x-CEN[0], z-CEN[1]; r = np.hypot(dx, dz); c, s = dx/(r+1e-6), dz/(r+1e-6); q = np.stack([c*1.1, s*1.1, r*2.2], -1); g = np.stack([c*3.2, s*3.2, r*34], -1); return 192.86+1.72*turn_of(r)**.9+.62*(e.noise(q+3, 1.)-.5)+.50*(e.noise(g+9, 1.)-.5)
def setup_sleeve():
    fl = e.vinyl('floor_s', .22, .004); X, Y = np.meshgrid(np.linspace(-14, 14, 3), np.linspace(-9, 14, 3)); e.grid('floor', np.stack([X, Y, 0*X], -1), fl); F.world((.007, .010, .020), .4); e.light('AREA', (-4.6, -3.6, 5.4), (0, 0, 1.5), 150, (.62, .76, 1), 1.6).visible_glossy = False; e.light('AREA', (3.4, 3.2, 3.0), (0, 0, 1.6), 60, (.50, .68, 1), 1.2).visible_glossy = False; G['wl'] = e.light('POINT', (0, 0, 0), (0, 0, 0), 0, (1, .50, .16), .04); G['wl'].visible_glossy = False
    n = 760; x = np.linspace(-1.5, 1.5, n); X, Z = np.meshgrid(x, x); q = np.stack([X, Z, 0*X], -1); r = np.hypot(X, Z); fib = e.noise(q*[1, 1, 1], 38.)*.5+e.noise(q+5, 90.)*.5; blot = e.noise(q+2, 1.3)*.6+e.noise(q+8, 4.1)*.4; edge = np.minimum(1.5-np.abs(X), 1.5-np.abs(Z)); wear_ring = np.exp(-((r-1.31)/.022)**2)+.5*np.exp(-((r-.46)/.02)**2); scr = e.noise(np.stack([r*46, np.sin(np.arctan2(Z, X))*3, np.cos(np.arctan2(Z, X))*3], -1), 1.)
    G['px'] = (X, Z, when(X, Z), (np.array([.36, .345, .32])*(.62+.35*blot+.16*fib+.12*scr)[..., None]*(1-.22*wear_ring)[..., None])*(.55+.45*sm(0, .10, edge))[..., None], np.array([.010, .011, .018])*(.7+.6*blot)[..., None]+np.array([.05, .05, .05])*(sm(.05, 0, edge+.03*(fib-.5)))[..., None]); G['paper'] = paint('paper_s', image('cover', np.zeros((n, n, 3), np.float32)), None, .62, .25)
    # the picture: thirteen floors seen from above, their rails, posts and lit windows
    L = []; rad = lambda f: 11.2-5.4*(max(f, 0)/12)**.85+max(0, -f)*1.2; sc = 1.62/(rad(0)/9.); pr = lambda R, f, up=0.: sc*R/(9.+3*f-up); a = np.linspace(0, tau, 1441); r_ = np.random.default_rng(8); lit = []
    for f in range(-1, 13):
        L += [(pr(rad(f), f, 1.06), .0046, .85), (pr(rad(f)-.05, f, 0), .0022, .30), (pr(rad(f)+1.9, f, 0), .0022, .20)]
        for j in range(22):
            if r_.random() < .46 and (f, j) != WIN: lit.append((pr(rad(f)+1.75, f, 1.7), (j+.5+r_.uniform(-.1, .22))/22*tau, r_.uniform(.35, 1.), pr(1, f)*.45))
    G['ring'] = L; G['lit'] = lit; G['tick'] = [(pr(rad(f), f, 0), pr(rad(f)+1.9, f, 0), j/22*tau) for f in range(-1, 13) for j in range(22)]; G['win'] = (pr(rad(3)+1.75, 3, 1.7), 14.55/22*tau, pr(1, 3)*.62)
    r_ = np.random.default_rng(3); n = 5200; P = r_.uniform(-1.49, 1.49, (n, 2)); G['du'] = (P, when(P[:, 0], P[:, 1]), r_.normal(0, 1, (n, 3)), r_.uniform(.0045, .012, n), F.basis(n, r_), r_.uniform(.5, 1.5, n))
def draw_sleeve(t):
    x_ = t-192.3; yaw = math.radians(-17+3.2*x_); lean = math.radians(5); ca, sa = math.cos(yaw), math.sin(yaw); ex = np.array([ca, sa, 0]); ez = np.array([-sa*math.sin(lean), ca*math.sin(lean), math.cos(lean)]); ny = np.cross(ex, ez); ny = -ny if ny[1] > 0 else ny; O = ez*1.5+[0, 0, .012]; put = lambda x, z, d=0.: O+x[..., None]*ex+z[..., None]*ez+(np.asarray(d)[..., None] if np.ndim(d) else d)*ny
    X, Z, W_, paper, ink = G['px']; k = sm(-.02, .10, t-W_)[..., None]; rubbing = np.exp(-((t-W_-.03)/.05)**2)[..., None]; image('cover', (ink*(1-k)+paper*k+.35*rubbing*k*np.array([1, 1, 1])).astype(np.float32))
    g = np.linspace(-1.5, 1.5, 7); gx, gz = np.meshgrid(g, g); uvgrid('card', put(gx, gz), np.stack([gx/3+.5, gz/3+.5], -1), G['paper']); b = np.array([[-1.5, -1.5], [1.5, -1.5], [1.5, 1.5], [-1.5, 1.5], [-1.5, -1.5]]); e.grid('card_e', np.stack([put(b[:, 0], b[:, 1], d) for d in (0., -.035)]), G['paper']); e.grid('card_b', put(gx, gz, -.035), G['paper'])
    fade = f1(192.28, 192.6, t); inside = lambda x, z: (np.abs(x) < 1.47) & (np.abs(z) < 1.47)
    def gold(x, z, rad, tone, n9=9): w = when(x, z)-t; hot = np.exp(-((w-.02)/.045)**2); lines(put(x, z, .006), rad, ((tone*sm(-.0, .06, w))[..., None]*GOLD+(hot*2.2)[..., None]*np.array([1, .96, .9]))*fade, (w > -.03) & inside(x, z), k=n9)
    a = np.linspace(0, tau, 1441)[None]; R = np.array([l[0] for l in G['ring']])[:, None]; tn = np.array([l[2] for l in G['ring']])[:, None]; Li = np.arange(len(R))[:, None]; sh = (.5+.5*np.sin(a*3+Li*2.4-t*1.3))**4; q = R+e.wig(a*R*300+Li*911.)*.0035; gold(CEN[0]+q*np.sin(a), CEN[1]+q*np.cos(a), np.array([l[1] for l in G['ring']])[:, None], tn*(.34+.85*sh))
    T = np.array(G['tick']); s = np.linspace(0, 1, 9)[None]; q = T[:, :1]*(1-s)+T[:, 1:2]*s; gold(CEN[0]+q*np.sin(T[:, 2:]), CEN[1]+q*np.cos(T[:, 2:]), .0020, np.full(q.shape, .16))
    T = np.array(G['lit']); aa = T[:, 1:2]+(np.linspace(-.5, .5, 9)[None]*T[:, 3:]*2.4)/T[:, :1]; gold(CEN[0]+T[:, :1]*np.sin(aa), CEN[1]+T[:, :1]*np.cos(aa), np.clip(T[:, 3:]*.22, .003, .013), T[:, 2:3]*(2.0+.35*np.sin(t*3+T[:, 1:2]*40))*np.ones((1, 9)))
    r, th, wd = G['win']; on = (1-f1(Tw, Tw+.42, t))*fade; ps = np.array(r), np.array(th)      # the one brighter window; it is the last to go
    if on > .01:
        off = np.linspace(-.028, .028, 5)[:, None]; aa = th+np.linspace(-.5, .5, 9)[None]*wd*2.2/r; rr = r+off; lines(put(CEN[0]+rr*np.sin(aa), CEN[1]+rr*np.cos(aa), .010), .0075, np.array([1., .66, .30])*7.5*on); G['wl'].location = tuple(put(np.array(CEN[0]+r*math.sin(th)), np.array(CEN[1]+r*math.cos(th)), .22)); G['wl'].data.energy = 3.4*on
    else: G['wl'].data.energy = 1e-4
    P, born, v, sz, bs, br = G['du']; q = t-born; ok = (q > 0) & (q < 1.9)
    if ok.any(): q = q[ok]; dr = (1-np.exp(-2.2*q))/2.2; X3 = put(P[ok, 0], P[ok, 1], .02)+ny*(.55+.35*v[ok, :1])*dr[:, None]+v[ok]*np.array([.20, .10, .16])*dr[:, None]+np.array([0, 0, -.42])*(q**1.7)[:, None]+np.array([.10, 0, 0])*np.sin(q*3+v[ok, 0]*4)[:, None]*q[:, None]; f = np.clip((1.9-q)/.8, 0, 1); hi = X3[:, 2] > .01; F.curl(X3[hi], (sz[ok]*np.clip(q*14, .2, 1))[hi], (ASH*(1.15*br[ok]*f)[:, None])[hi], tuple(b_[ok][hi] for b_ in bs), (np.full(len(q), t)+v[ok, 1])[hi])
    p, q = cam_keys(t, [[192.28, .25, -10.9, 1.75, 0, 0, 1.32], [195.6, -.15, -10.2, 1.55, 0, 0, 1.36]]); return cam(p, q, 50, 4., (0, -.1, 1.5), exp=.35)

# ====================== 195.58-200.4  the year ======================
def raster(txt, size, n, half, font='C:/Windows/Fonts/STZHONGS.TTF', space=1.12):       # glyphs as a height image
    c = D.curves.new('txt', 'FONT'); c.body = txt; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.space_character = space
    try: c.font = D.fonts.load(font, check_existing=True)
    except Exception: pass
    o = D.objects.new('txt', c); S0().collection.objects.link(o); me = o.to_mesh(); me.calc_loop_triangles(); V = np.array([v.co[:2] for v in me.vertices]); T = np.array([p.vertices[:] for p in me.loop_triangles]); o.to_mesh_clear(); D.objects.remove(o); D.curves.remove(c); ss = 3; im = np.zeros((n*ss, n*ss), np.float32); k = n*ss/(2*half)
    for a, b, c_ in V[T]:
        p = (np.stack([a, b, c_])+half)*k; x0, y0 = np.maximum(np.floor(p.min(0)).astype(int), 0); x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int)+1, n*ss); X, Y = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); s = [(p[(i+1) % 3, 0]-p[i, 0])*(Y-p[i, 1])-(p[(i+1) % 3, 1]-p[i, 1])*(X-p[i, 0]) for i in range(3)]; ins = (np.minimum.reduce(s) >= -.5) | (np.maximum.reduce(s) <= .5); im[y0:y1, x0:x1] = np.maximum(im[y0:y1, x0:x1], ins)
    return im.reshape(n, ss, n, ss).mean((1, 3))
def worn_disc(name, r0, r1, z, k=1., nr=2000, na=2600, f=(520, 7, 930, 19), cover=.52):       # black vinyl, scratched white along its grooves: thousands of hair-fine arcs
    if_ = D.images.get(name+'_c')
    if not if_:
        R, T = np.meshgrid(np.linspace(0, 1, nr), np.linspace(0, tau, na, endpoint=False), indexing='ij'); rw = np.random.default_rng(2).random(nr)[:, None]; c, s = np.cos(T), np.sin(T); a = e.noise(np.stack([c*f[1]+20, s*f[1]+20, R*f[0]], -1), 1.); b = e.noise(np.stack([c*f[3]+30, s*f[3]+30, R*f[2]], -1), 1.); big = e.noise(np.stack([c*2+3, s*2+3, R*5], -1), 1.); w = sm(0, .10, a*.55+b*.45+.16*(big-.5)+.05*(rw-.5)-cover); fine = (.30+.70*rw)*(.5+1.0*b); col = np.array([.007, .007, .009])*(1-w[..., None])+np.array([.70, .74, .80])*(w*fine)[..., None]+.020*rw[..., None]*(1-w[..., None]); if_ = image(name+'_c', col); image(name+'_h', np.stack([np.clip(.5*rw+.30*w, 0, 1), .25+.35*w, 0*w], -1))
    m = D.materials.new(name); D.materials.remove(m); m = paint(name, if_, D.images[name+'_h'], .3, .5, .35, .0035*k, ext='REPEAT'); r, a = np.meshgrid(np.linspace(r0, r1, 24), np.linspace(0, tau, 257), indexing='ij'); return uvgrid(name, np.stack([r*np.cos(a), r*np.sin(a), 0*r+z], -1), np.stack([a/tau, (r-r0)/(r1-r0)*.96+.02], -1), m)
def worn_label(name, R, z, glow, day=False):                      # paper without print; the year was pressed in, so it stayed
    n = 1536
    if not D.images.get('label_c'):
        x = np.linspace(-1, 1, n); X, Y = np.meshgrid(x, x); r = np.hypot(X, Y); th = np.arctan2(Y, X); q = np.stack([X, Y, 0*X], -1); t_ = np.zeros((n, n), np.float32); im = raster('2006', .150, n, 1.); dy = int(.50*n/2); t_[:n-dy] = im[dy:]; blot = e.noise(q+4, 2.2)*.5+e.noise(q+1, 6.)*.3+e.noise(q+2, 19.)*.2; fib = e.noise(q, 150.)*.5+e.noise(q+7, 70.)*.5; scr = e.noise(np.stack([r*60, np.cos(th)*2.5, np.sin(th)*2.5], -1), 1.); col = np.array([.36, .335, .295])*(.52+.55*blot+.20*fib+.30*sm(.55, .8, scr))[..., None]*(1-.35*np.exp(-((r-.965)/.006)**2)-.25*np.exp(-((r-.30)/.006)**2)-.40*sm(.13, .07, r))[..., None]; g = t_[..., None]; col = col*(1-g)+np.array([.95, .58, .20] if not day else [.115, .042, .010])*g; k = np.hanning(7); k /= k.sum(); soft = np.apply_along_axis(lambda a: np.convolve(a, k, 'same'), 0, t_); soft = np.apply_along_axis(lambda a: np.convolve(a, k, 'same'), 1, soft)
        image('label_c', col); image('label_h', np.stack([np.clip(.75-.65*soft+.06*fib-.12*np.exp(-((r-.30)/.006)**2), 0, 1), .62-.32*t_, t_*(0. if day else 1.)], -1))
    m = paint(name, D.images['label_c'], D.images['label_h'], .6, .3, .55, .010*R, glow); r, a = np.meshgrid(np.linspace(.035, 1, 12), np.linspace(0, tau, 193), indexing='ij'); return uvgrid(name, np.stack([R*r*np.cos(a), R*r*np.sin(a), 0*r+z], -1), np.stack([.5+.5*r*np.cos(a), .5+.5*r*np.sin(a)], -1), m)
def setup_year():
    F.world((.012, .016, .028), .5); G['rot'] = [worn_disc('worn', 1.03, 3.05, 0.), worn_label('lab', 1., .012, .55)]; r, a = np.meshgrid(np.linspace(.0, 1.04, 4), np.linspace(0, tau, 97), indexing='ij'); e.grid('hub', np.stack([r*np.cos(a), r*np.sin(a), 0*a-.006], -1), e.vinyl('hub', .4, .002))
    for loc, w, c, sz in (((-4.2, 3.6, 2.5), 150, (.58, .74, 1), 1.3), ((4.4, 1.2, 1.9), 34, (1, .66, .36), .9), ((.5, -5, 3.0), 30, (.6, .75, 1), 1.6)): e.light('AREA', loc, (0, 0, 0), w, c, sz).visible_glossy = True
def draw_year(t):
    for o in G['rot']: o.rotation_euler.z = -.165*(t-198.25)
    p, q = cam_keys(t, [[195.5, .10, -1.75, 8.6, 0, -.02, 0], [197.6, .05, -1.45, 6.0, 0, -.12, 0], [200.45, 0, -1.10, 4.3, 0, -.27, 0]]); return cam(p, q, 45, 11., (0, -.35, 0), exp=.35+.0*t)

# ====================== 200.4-209.0  the last whole wave ======================
V1, V2, T0 = 3.3, 2.15, 203.05; LEN = 9.2
def front(t): return (T0-t)*V1 if t < T0-.6 else .6*V1-(V1*(t-T0+.6)+(V2-V1)*(lambda x: x*x/2.4 if x < 1.2 else x-.6)(t-T0+.6))      # where the wave begins, seen from the needle
def lift(t): return ip(t, [200.4, 202.27, 202.95, 204.7, 205.75, 206.35, 208.0, 209.2], [0, 0, 1.22, 1.18, .72, .76, 1.28, 1.36])
def setup_last():
    F.world((.006, .009, .018), .45); n, m = 96, 260; a = np.linspace(0, tau, n); s = np.linspace(0, 1, m); h = 7.*s**1.5; r = np.where(h < 1.5, .010+.150*np.clip(h/1.5, 0, 1)**.80, .16); r = np.where(h > 1.5, .16+.05*sm(1.5, 1.62, h), r); r *= np.sqrt(np.clip(h/.035, 0, 1)); k = np.hanning(9); k /= k.sum(); r[6:] = np.convolve(np.pad(r, 4, 'edge'), k, 'valid')[6:]; H, An = np.meshgrid(h, a, indexing='ij'); Rr = np.broadcast_to(r[:, None], H.shape); g = D.materials.new('steel'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.50, .52, .56, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .27
    o = e.grid('needle', np.stack([Rr*np.cos(An), Rr*np.sin(An), H], -1), g); G['needle'] = o; o.rotation_euler = (math.radians(-7), math.radians(15), 0); only = D.collections.new('only'); only.objects.link(o); G['nl'] = [e.light('AREA', loc, (.3, 0, 1.4), w, c, sz) for loc, w, c, sz in (((-3.4, -1.6, 2.2), 70, (.58, .75, 1), 2.4), ((3.6, 1.4, 2.4), 60, (.66, .80, 1), 1.3), ((0, 1.6, -.6), 0, (1, .50, .16), 1.8))]
    for l in G['nl']: l.light_linking.receiver_collection = only
    G['wall'] = body_mat('wall_l', (.0055, .0050, .0055), .30, .55); G['warm'] = e.light('AREA', (0, 5, 3.2), (0, 3, 0), 0, (1, .48, .14), 2.); G['warm'].visible_glossy = False; e.light('AREA', (-3.5, 4, 5), (0, 1, 0), 60, (.55, .70, 1), 2.5).visible_glossy = False
def draw_last(t):
    y0 = front(t); p, q = cam_keys(t, [[200.38, .75, -3.9, 1.30, .05, .8, .78], [203.0, .55, -3.75, 1.42, .05, .9, .86], [206, .22, -3.7, 1.55, .04, 1.0, .92], [209.2, .05, -3.9, 1.72, .04, 1.1, .96]]); eye = np.array(p); NV, NL = 11, 7; V_ = np.concatenate([np.linspace(0, 1, NV), np.ones(NL)]); U_ = np.concatenate([np.zeros(NV), np.linspace(.06, 1, NL)**1.3]); n_ = NV+NL; body = lambda y: sm(y0-.10, y0+1.5, y)*sm(y0+LEN, y0+LEN-1.9, y)
    for sd in (-1, 1):
        for a, b, ds in ((-4.6, 5, .013), (5, 16, .032), (16, 44, .11)):
            m0 = math.floor((a-y0)/(ds*8))*ds*8; m1 = math.floor((b-y0)/(ds*8))*ds*8; mm = m0+np.arange(int(round((m1-m0)/ds))+1)*ds; m, v = np.meshgrid(mm, V_); u = np.broadcast_to(U_[:, None], m.shape); y = m+y0; L = np.broadcast_to(np.arange(n_)[:, None], m.shape); k = 'v' if sd < 0 else 'o'; fq, am = (46, .24) if sd < 0 else (74, .34); n1 = e.noise(np.stack([m*1.1, v*3, 0*m+sd+5], -1), 1.); w = sm(-.12, .30, body(y+.5*(n1-.5))-.10)*(body(y) > 1e-4); voice = .5+.5*np.clip(.5+.9*F.wv(k+'lo', m+7, fq), 0, 1); H = .34+(1.55*voice-.34)*w; z = v**1.08*H; d = am*F.wv(k+'lo', m+7+.30*v, fq)*w*sm(-.05, .30, v); x = sd*(.10+z*.92+.09*z*z+u*6.0)+d*(1-.85*u); z = z+u*.05-u*z*.55*w; P = np.stack([x, y, z], -1)
            far = np.clip(y+3.9-4.6, 0, 60); fog = np.exp(-far*.055); run = (.5+.5*np.sin(m*1.5+L*2.399))**9; lip = np.exp(-((L-(NV-1))/.8)**2); gl = (w*(.0015+.0060*v**2)*(1-sm(0, .12, u))*fog)[..., None]*np.array([1., .30, .05])+(w*(1-sm(0, .12, u))*.040*B.gleam(P, unit(np.stack([np.gradient(x, axis=1), np.gradient(y, axis=1), np.gradient(z, axis=1)], -1)), eye, (sd*-1.2, y0+LEN*.5, 3.2), 26)*fog)[..., None]*np.array([1., .42, .10]); sheet(P-np.stack([-sd*.010*(u == 0), 0*y, .010*(u > 0)], -1), G['wall'], gl)
            gold = ((.13+1.35*run*(.4+.6*(L % 2 == 0))+.55*lip)*fog*(1-.97*sm(0, .30, u)))[..., None]*(GOLD+(HOT-GOLD)*run[..., None]); q_ = np.stack([m*.8, L*.37, m*0+sd+5], -1); nz = e.noise(q_, 6.); wht = ((.05+.62*nz**2)*(.30+.70*np.exp(-far*.05)))[..., None]*ASH; keep = (w > .5) | (e.noise(q_, 4.)*.5+e.noise(q_, 13.)*.5 < .47); c = gold*w[..., None]+wht*(1-w[..., None]); rad = (.0056*(.70+.6*run+.35*lip)*w+.0036*(1-w))*(1+.035*far); near = np.linalg.norm(P-eye, axis=-1); lines(P, rad, c, keep & (near > .45) & (y > eye[1]+.05))
    li = lift(t); under = float(body(0.)); G['needle'].location = (0, 0, .10+li); tr = .008*math.sin(t*43)*f1(205.3, 205.7, t)*(1-f1(206.0, 206.3, t)); G['needle'].location.x = tr
    G['nl'][2].data.energy = 46*under/(1+.5*li); G['warm'].location = (0, y0+LEN*.45, 3.4); G['warm'].data.energy = 30
    if t < 202.33:                                     # what is left to scrape is only white dust
        n = 260; f = np.mod(F.FA[:n]*5+t*1.2, 1); a = F.FL[:n, 1]*tau; en = (1-f)**1.2*(1-f1(202.2, 202.33, t)); F.curl(np.stack([.03*np.cos(a)+(.55*f)*np.cos(a), -.03-(1.1*f)*F.FL[:n, 2], .12+.75*f*F.FL[:n, 0]+.10*f-.35*f*f], 1), F.FS[:n]*.9, ASH*(1.0*F.FT[:n]*en)[:, None], tuple(b[:n] for b in F.FB), np.full(n, t))
    F.flakes(t, 150, (-2.6, -3.2, .5), (2.6, 8, 3.6), p, 0, .7, .5); return cam(p, q, 34, 3.2, (0, .2, .6), exp=.35)

# ====================== 217.0-224.6  dawn ======================
def turn(t): x = np.clip(t, 216.5, 221.35); a = .85*4.85/3*((1-(x-216.5)/4.85)**3); return .10+a                    # it runs down and stops with the year facing us
def dawn_sky(X, Z):                                    # first light over the roof on the other side of the well
    k = sm(-.25, .55, Z); glow = np.exp(-((X+1.25)/.70)**2-((Z+.12)/.20)**2); C = np.array([1., .60, .36])*(1-k)[..., None]*1.15+np.array([.50, .62, .84])*k[..., None]*1.15+glow[..., None]*np.array([1.3, .85, .48]); roof = -.215+.035*np.sin(X*.8+1.2)+.018*(np.mod(X*2.1, 1) < .07); on = sm(.010, -.010, Z-roof)[..., None]; return C*(1-on)+np.array([.26, .23, .27])*on
def setup_dawn():
    import turntable; d = turntable.build(); G['tt'] = d; bpy.context.view_layer.update(); from mathutils import Vector
    rec = d['record']; bb = [rec.matrix_world@Vector(v) for v in rec.bound_box]; c = sum(bb, Vector())/8; c = np.array([c.x, c.y, max(v.z for v in bb)-.0002]); G['c'] = c; G['yaw0'] = d['arm_yaw'].location.z
    ve = D.images.load(os.path.join(HERE, 'veneer.png')); m = D.materials.new('table'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; i = N.new('ShaderNodeTexImage'); i.image = ve; mx = N.new('ShaderNodeMixRGB'); mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; mx.inputs[2].default_value = (.62, .74, .86, 1); L.new(i.outputs[0], mx.inputs[1]); L.new(mx.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .42; X, Y = np.meshgrid([-2., 2.], [-1.4, 1.05]); uvgrid('table', np.stack([X, Y, 0*X], -1), np.stack([X*.9, Y*.9], -1), m)
    # the wall and the blue window behind, out of focus; sunlight really comes through its panes
    wall = D.materials.new('wall_d'); wall.use_nodes = True; wall.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.52, .48, .43, 1); wall.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .9; wy = c[1]+.95; wx0, wx1, wz0, wz1 = c[0]-1.90, c[0]+.10, c[2]-.045, c[2]+.95; G['win'] = (wx0, wx1, wz0, wz1, wy); q = lambda x0, x1, z0, z1, y, mm, nm='wall': e.grid(nm, np.array([[[x0, y, z0], [x1, y, z0]], [[x0, y, z1], [x1, y, z1]]], float), mm)
    q(-4, wx0, -.5, 3, wy, wall); q(wx1, 4, -.5, 3, wy, wall); q(wx0, wx1, -.5, wz0, wy, wall); q(wx0, wx1, wz1, 3, wy, wall); wood = body_mat('sash', (.030, .045, .070), .5, .3)
    for x in np.linspace(wx0, wx1, 5): q(x-.022, x+.022, wz0, wz1, wy-.012, wood, 'sash')
    for z in (wz0, wz0+.60*(wz1-wz0), wz1): q(wx0, wx1, z-.016, z+.016, wy-.012, wood, 'sash')
    sky = body_mat('sky', (0, 0, 0)); X, Z = np.meshgrid(np.linspace(-3.2, 1.6, 241), np.linspace(-.6, 2.4, 241)); s = sheet(np.stack([X, 0*X+wy+1.6, Z], -1), sky, dawn_sky(X, Z-c[2])); s.visible_shadow = False; s.visible_diffuse = False
    blk = D.materials.new('blk'); G['roof'] = q(-6, 6, -3, 0, wy+.6, blk, 'roof'); G['roof'].visible_camera = G['roof'].visible_glossy = G['roof'].visible_diffuse = False
    F.world((.62, .70, .90), .34); G['sun'] = e.light('SUN', (-1.0, 1.6, .56), (0, 0, 0), 0, (1, .50, .20), .012); G['sd'] = unit(np.array([-.95, .85, .235])); G['sun'].rotation_euler = Vector(tuple(-G['sd'])).to_track_quat('-Z', 'Y').to_euler(); e.light('AREA', (c[0]-.55, wy-.05, c[2]+.55), tuple(c), 7, (.80, .86, 1), .9).visible_glossy = False; G['wallw'] = e.light('AREA', (c[0]+.5, wy-.9, c[2]+1.1), (c[0]+.7, wy, c[2]+.15), 9, (1, .74, .50), .8); G['wallw'].visible_glossy = False
    for m in D.materials:
        if 'mber' in m.name and m.use_nodes: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value *= .25
    d['lamp'].data.energy *= .25
    ex = [worn_disc('worn_d', .0560, .1466, 0., .05, 1500, 3600, (270, 17, 430, 43), .53), worn_label('lab', .0499, 0., 0, True)]; ex[0].location = tuple(c+[0, 0, .00035]); ex[1].location = tuple(c+[0, 0, .00045]); G['ex'] = ex; R, T = np.meshgrid([.0534, .0544], np.linspace(0, tau, 1601), indexing='ij'); r = R+.00022*F.wv('vlo', T*R*160+R*9000, 90)*np.sin(T/2)**.5; G['ringP'] = (r, T)
def draw_dawn(t):
    c, d = G['c'], G['tt']; a0 = turn(t); d['platter'].rotation_euler.z = a0
    for o in G['ex']: o.rotation_euler.z = a0
    d['arm_yaw'].rotation_euler.z = d['arm_angle'](.092); d['arm_yaw'].location.z = G['yaw0']+(.0105+.0010*f1(216.8, 220, t))*1000*(1 if abs(G['yaw0']) > 1 else .001)
    r, T = G['ringP']; run = .5+.5*np.sin(T*2+r*4000); lines(np.stack([c[0]+r*np.cos(T+a0), c[1]+r*np.sin(T+a0), 0*r+c[2]+.0006], -1), .00028, (.9+1.5*run)[..., None]*np.array([1., .42, .07]))
    sun = f1(216.8, 219.2, t); edge = ip(t, [216.8, 217.5, 219.6, 221.0, 222.4], [-.36, -.17, .02, .30, .80]); w = G['win']; sd = G['sd']; k = (w[4]+.6-(c[1]+edge))/sd[1]; G['roof'].location.z = c[2]+k*sd[2]; G['sun'].data.energy = 23.*(.60+.40*sun); G['wallw'].data.energy = 3.5+8*f1(217, 221.5, t); S0().world.node_tree.nodes['Background'].inputs[1].default_value = .30+.14*f1(217, 221.5, t)
    p, q = cam_keys(t, [[216.9, -.135, -.485, .200, .018, .055, .046], [220.4, -.140, -.515, .210, .020, .055, .046], [224.7, -.140, -.515, .210, .020, .055, .046]]); return cam(c+p, c+q, 33, 3.6, tuple(c+[0, -.050, 0]), exp=.27-10*f1(222.3, 224.4, t)**2.2)

# ====================== render ======================
SHOTS = [(0, setup_sleeve, draw_sleeve), (195.58, setup_year, draw_year), (200.4, setup_last, draw_last), (210, setup_dawn, draw_dawn), (999, None, None)]
if __name__ == '__main__':
    frames = sorted(int(x) for x in A.list.split(',')) if A.list else range(A.f0, A.f1, A.step); os.makedirs(A.out, exist_ok=True); cur = -1; KEEP = set(); camo = None
    for fr in frames:
        out = os.path.join(A.out, '%04d.png' % fr)
        if os.path.exists(out): continue
        t = fr/24.; i = next(j for j in range(len(SHOTS)-1) if SHOTS[j][0]-.011 <= t < SHOTS[j+1][0]-.011); t0 = time.time()
        try:
            if i != cur: B.clean(); G.clear(); F.G.clear(); SHOTS[i][1](); S = S0(); camo = common.camera((0, -3, 1), (0, 0, 0)); KEEP = set(D.objects.keys()); cur = i
            for o in list(D.objects):
                if o.name not in KEEP: D.objects.remove(o)
            for b in (D.hair_curves, D.meshes):
                for x in list(b):
                    if not x.users: b.remove(x)
            c = SHOTS[i][2](t); common.aim(camo, c['p'], c['q'], c['focus'], c['roll']); camo.data.lens = c['lens']; camo.data.dof.aperture_fstop = c['f']; S.view_settings.exposure = c['exp']
            t1 = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, SHOTS[i][2].__name__, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
        except Exception: print('ERROR', fr, traceback.format_exc()[-900:].replace('\n', ' | '), flush=True); cur = -1
