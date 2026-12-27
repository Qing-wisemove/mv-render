# -*- coding: utf-8 -*-
"""The whole song, 24 fps, frame number = song time * 24. Shot 8 (147.2-157.2) is needle_take.py; its frames are copied in.
blender -b -P film_take.py -- --out DIR --f0 0 --step 4 --res 640x360 --spp 12   (or --list 10,20)"""
import sys, os, time, traceback; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, argparse, numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--f0', type=int, default=0); ap.add_argument('--f1', type=int, default=5390); ap.add_argument('--step', type=int, default=1); ap.add_argument('--list'); ap.add_argument('--res', default='640x360'); ap.add_argument('--spp', type=int, default=12); ap.add_argument('--q', type=float, default=0); A = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
S = common.setup(*map(int, A.res.split('x')), A.spp); S.render.use_persistent_data = False; D = bpy.data; sm = e.smooth; Q = A.q or (1. if S.render.resolution_y > 800 else .5); e.bloom(.30, .55, 1.3); S.cycles.max_bounces = 5; S.view_settings.look = 'AgX - High Contrast'
f1 = lambda a, b, x: float(sm(a, b, x)); RED = np.array([1., .045, .02]); W = dict(np.load(os.path.join(HERE, 'wave.npz')))
for k_ in W: _n = {'lo': 61, 'mid': 27, 'hi': 9}[k_[1:]]; _h = np.hanning(_n+2); W[k_] = np.convolve(np.pad(W[k_], _n//2+1, 'edge'), _h/_h.sum(), 'valid')[:6000]
def wv(k, y, s): i = np.mod(y*s, 5998); a = i.astype(int); f = i-a; return W[k][a]*(1-f)+W[k][a+1]*f
_rb = e.rbox
def rbox(c, size, r, n=(120, 70, 70), puff=0.): return _rb(c, size, r, tuple(max(8, int(k*(.55 if Q < 1 else 1))) for k in n), puff)
e.rbox = rbox
def ip(t, ks, vs):                                     # monotone cubic through keys
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); h = np.diff(ks); d = np.diff(vs)/h; m = np.concatenate([[d[0]], np.where(d[:-1]*d[1:] > 0, 2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12), 0), [d[-1]]]); t = min(max(t, ks[0]), ks[-1]); i = min(np.searchsorted(ks, t, 'right')-1, len(h)-1); x = (t-ks[i])/h[i]
    return float(vs[i]*(1+2*x)*(1-x)**2+m[i]*h[i]*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+m[i+1]*h[i]*x*x*(x-1))
def cam_keys(t, K): K = np.asarray(K, float); v = [ip(t, K[:, 0], K[:, i]) for i in range(1, 7)]; return v[:3], v[3:]
HITS = np.array([60.97, 61.91, 63.55, 64.25, 65.66, 67.3, 68., 69.41, 71.05, 71.75, 73.16, 74.8, 75.5, 76.21, 76.91, 78.55, 79.25, 80.66, 82.3, 83., 84.41, 86.28, 88.15, 103.16, 104.8, 105.5, 106.91, 108.55, 109.25, 110.66, 112.3, 113., 114.41, 116.05, 116.75, 118.16, 119.8, 120.5, 121.91, 123.55, 124.25, 125.66, 127.3, 128., 129.41, 131.05, 131.75, 133.16, 134.8, 135.5, 136.91, 138.55, 139.25, 140.66, 142.3, 143., 144.41, 146.05, 146.75, 158., 159.41, 161.05, 161.75, 163.16, 164.8, 165.5, 166.91, 168.55, 169.25, 170.66, 172.3, 173., 174.41, 176.05, 176.75, 178.16, 179.8, 180.5, 181.91, 183.55, 184.25, 185.66, 187.3, 188., 189.41, 191.05, 191.75, 193.16, 194.8, 195.5, 196.91, 198.55, 199.25, 200.66, 202.3, 203.])
def since(t): h = HITS[HITS <= t]; return t-h[-1] if len(h) else 99.
def hit(t, k=5.): return math.exp(-since(t)*k)
def pulse(x): return (1-math.exp(-x/.05))*math.exp(-x/.34) if x > 0 else 0.
CALLS = (38.37, 42.12, 110.66, 114.41)                 # I tap twice, you answer half a beat late
def taps(t): return sum(pulse(t-c)+.7*pulse(t-c-.94) for c in CALLS), sum(1.15*pulse(t-c-1.41) for c in CALLS)

# ---------- materials ----------
ml, mv, ms, mp = e.line_mat(), e.vinyl('vinyl', .24), e.vinyl('body', .34, .006), e.vinyl('petal', .30, .008); mw = e.vinyl('wall', .42, .004); mw.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .10
mo = ml.copy(); mo.name = 'line_obj'; _N, _L = mo.node_tree.nodes, mo.node_tree.links; _a = next(n for n in _N if n.type == 'ATTRIBUTE'); _i = _N.new('ShaderNodeObjectInfo'); _m = _N.new('ShaderNodeVectorMath'); _m.operation = 'MULTIPLY'; _L.new(_a.outputs['Vector'], _m.inputs[0]); _L.new(_i.outputs['Color'], _m.inputs[1]); _L.new(_m.outputs[0], _N['Principled BSDF'].inputs['Emission Color'])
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

# ---------- the room: sofa on the disc ----------
def floor_setup():
    e.C[:] = (0, 7.); G['floor'] = []
    def h(X, Y, i, r, th): a = sm(5.6, 3.6, r)*sm(.3, 1.6, r); u = X*26+i*7.3; m = e.env(u+600)*.75+.35*e.env(u*2.3+90); return a*m*.62*(.35+.65*sm(.2, 2.2, np.abs(X)))
    for hh, r0, r1, pt, a, step, rad in ((h, .8, 5.6, .042, 1.25, .016, .0021), (lambda X, *_: X*0, 5.6, 10.6, .0165 if Q == 1 else .022, .46, .014, .0011)):
        step /= (1 if Q == 1 else .7); k = 9; R = np.arange(r0, r1, pt); n = int(a*2*r1/step)//8*8+1; T = np.linspace(-a, a, n); RR, TT = np.meshgrid(R, T, indexing='ij'); lev = np.round(RR/pt); RS = RR+TT*pt/math.tau; s = e.wig(TT*RR*900+lev*1379.)*.28*pt; X = (RS+s)*np.sin(TT); Y = 7-(RS+s)*np.cos(TT); Z = hh(X, Y, lev, RR, TT); P = np.stack([X, Y, Z], -1); g = P.copy(); g[..., 2] -= rad*.7; e.grid('disc', g[:, ::2], mv)
        idx = np.arange(0, n-1, 8)[:, None]+np.arange(k); G['floor'].append((P[:, idx].reshape(-1, k, 3), np.repeat(lev[:, 0], len(idx)), rad))
def style(P, lev, t, now, pl, pr, body=1.):
    n = now(P) if callable(now) else np.full(P.shape[:-1], float(now)); L = np.broadcast_to(np.asarray(lev)[:, None], P.shape[:-1]); _, r, th = e.gval(P); s = th*r; run = (.5+.5*np.sin(s*2.1+np.mod(L*.6180339, 1)*math.tau-t*2.4))**7*1.5; loud = np.abs(e.wig(s*900.+L*1379.)); x, y, z = P[..., 0], P[..., 1], P[..., 2]
    d = np.stack([s, L*.37, z*1.5], -1); brk = e.noise(d, 5.)*.55+e.noise(d, 17.)*.45; mine, yours = (np.exp(-(((x-k*.30)/.27)**2+((y+.04)/.30)**2+((z-.44)/.20)**2)**1.5) for k in (-1, 1)); wear = .52+.10*e.noise(P, 2.2)-.17*mine+.6*yours
    pool = sum(w*np.exp(-((x-k*.30)/.30)**2-((y+.05)/.36)**2-((z-.46)/.22)**2) for k, w in ((-1, pl), (1, pr))); g = ((.55+2.6*run+.5*loud)*(.24*body+1.9*pool))[..., None]*(GOLD*(1-run[..., None]*.6)+HOT*run[..., None]*.6)
    a = (.34+.95*e.noise(d, 9.)**2+.75*yours)[..., None]*ASH; edge = np.exp(-((n-.5)/.22)**2) if callable(now) else 0*n; c = g*(1-n[..., None])+a*n[..., None]+edge[..., None]*np.array([2.4, 2.6, 3.]); return (1-n)*(.75+.5*run)+n*(.55+.5*e.noise(d, 3.)), c, (n < .5) | (brk < wear)
def fire(P, c, front):                                 # the needle's heat runs through the grooves and lights them
    d = np.linalg.norm(P-np.array([0, -.1, .4]), axis=-1)+.5*(e.noise(P, 1.7)-.5); on = sm(front, front-.35, d); return c*on[..., None]+np.exp(-((d-front)/.10)**2)[..., None]*np.array([6., 2.6, .6])*(front > 0)
def room(t, dl=1., dr=1., now=0., pl=1., pr=1., body=1., front=None, dim=1., sofa=True, ripple=(), key=None, far=1.):
    if sofa:
        ck = (round(dl, 3), round(dr, 3)); C_ = G.setdefault('cut', {})
        if ripple or ck not in C_:
            parts = e.sofa(dl, dr); out = []
            for i, (V, F) in enumerate(parts):
                if ripple and i in (4, 6):
                    top = sm(.33, .42, V[:, 2])
                    for sx, x in ripple:
                        q = np.hypot(V[:, 0]-sx*.30, V[:, 1]+.03); V[:, 2] += top*.020*np.sin(34*q-15*x)*np.exp(-((q-x*.85)/.20)**2)*math.exp(-x*1.6)
                if dr > 1.05 and i in (6, 7): V[:, 0] -= .022*(dr-1)
                out.append((V, F, *e.cut(V, F, .0125 if Q == 1 else .0165)))
            if ripple: parts = out
            else: C_.clear(); C_[ck] = parts = out
        else: parts = C_[ck]
        for V, F, E, lev, N in parts:
            e.add_mesh('sofa', V, F, ms); w, c, k = style(E, lev, t, now, pl, pr, body); c = c if front is None else fire(E, c, front); k = k.all(1); e.curves('sofa_l', E[k]+N[k][:, None]*.0004, (.00115 if Q == 1 else .0016)*w[k], c[k]*dim, ml)
    for E, lev, rad in G['floor']:
        w, c, k = style(E, lev, t, now, pl, pr, 1.); y = E[..., 1]; f = np.exp(-np.clip(-.6-y, 0, 9)*.55); near = np.exp(-((E[..., 0]/1.3)**2+((y-.1)/1.1)**2))*(.3+.35*(pl+pr)); q = (.24+1.5*near)*f+.42*(y > 1.5)*np.exp(-np.clip(y-1.5, 0, 9)*.28)*far; c = c*.55*q[..., None]; c = c if front is None else fire(E, c, front); k = k.any(1); e.curves('disc_l', E[k], rad*(w*(1+.3*(y > 1.5)))[k], c[k]*dim, ml)
def dust(amount, t=0):                                 # shavings that settled in your hollow
    m = int(5200*amount); r = np.random.default_rng(8); rr = np.sqrt(r.random(5200))*.21; a = r.uniform(0, math.tau, 5200); x = .30+rr*np.cos(a)*1.05; y = -.03+rr*np.sin(a)*1.1; z = .462-.098*np.exp(-(((x-.30)/.175)**2+((y+.03)/.20)**2)**1.25)+.030*(1-(rr/.21)**2)*r.random(5200)+.004; sz = r.uniform(.0025, .0065, 5200)*(1 if Q == 1 else 1.4); c = ASH*r.uniform(.5, 1.9, 5200)[:, None]
    if m: G.setdefault('db', basis(5200, np.random.default_rng(9))); curl(np.stack([x, y, z], 1)[:m], sz[:m], c[:m], tuple(b[:m] for b in G['db']), np.zeros(m))
def room_lights(now=0.): lights(('AREA', (-3.2, 1.6, 3.2), (0, 0, .4), 26+84*now, (.55, .70, 1), 1.2), ('AREA', (3.0, 1.9, 2.4), (0, 0, .5), 34-22*now, (1, .55, .22) if now < .5 else (.6, .74, 1), 1.6)); world()
def ripples(t): return [(sx, t-c-o) for c in CALLS for sx, o in ((-1, 0), (-1, .94), (1, 1.41)) if 0 < t-c-o < 1.1]

# ---------- the canyon, played n times ----------
NV, NL = 74, 60; VV = np.concatenate([np.linspace(0, 1, NV), np.ones(NL)]); UU = np.concatenate([np.zeros(NV), np.linspace(.012, 1, NL)**1.35]); LN = np.arange(NV+NL); LV = [0, 1, 2, 3]
def canyon(t, st, cam, nf, play=1., gain=None, tint=None, hot=0., bendf=None, wig=1.):
    cy = cam[1]; bendf = bendf or (lambda y: 0*y); far_end = 46
    for sd in (-1, 1):
        HL = np.random.default_rng(11+sd).permutation(NV+NL)/(NV+NL)
        for a, b, ds in ((-.7, 8, .011/Q), (8, 18, .022/Q), (18, far_end, .066/Q)):
            q = ds*8; m0 = math.floor((cy+a+st)/q)*q; m1 = math.floor((cy+b+st)/q)*q; mm = m0+np.arange(int(round((m1-m0)/ds))+1)*ds; m, v = np.meshgrid(mm, VV); u = UU[:, None]; y = m-st; L = np.broadcast_to(LN[:, None], m.shape); k = 'v' if sd < 0 else 'o'; z0 = 2.7*v**1.05
            jag = ((e.noise(np.stack([m*1.2, z0*2.2, m*0+sd+5], -1), 1.)-.5)*.55+(e.noise(np.stack([m*0, z0*14, m*0+sd+5], -1), 1.)-.5)*.35)*np.clip(np.abs(z0-.62)*1.6, .12, 1); n = nf(m, y, jag); H = np.interp(n, LV, [1, .74, .50, .30]); amp = np.interp(n, LV, [1, .55, .24, .02])*wig; z = z0*H
            d = .34*wv(k+'lo', m+7, 150)+.15*wv(k+'mid', m+7, 150)*(.4+.6*v)+.018*wv(k+'hi', m+7, 150); d = d*amp*sm(-.05, .30, v); x = sd*(.10+z*.86+.077*z**2+u*7.5)+d*(1-.8*u)+bendf(y); z = z+u*(.10+.5*amp*np.abs(wv(k+'lo', m*.8+L*.9, 150)))*(u > 0); P = np.stack([x, y, z], -1); e.grid('w', P-np.stack([-np.ones(m.shape)*sd*.010*(u == 0), y*0, .010*(u > 0)*np.ones(m.shape)], -1), mw)
            q_ = np.stack([m*.8, L*.37, m*0+sd+5], -1); run = (.5+.5*np.sin(m*1.7+L*2.399))**6; loud = np.abs(wv(k+'mid', m+7, 150)); far = np.clip(y-cy-4.6, 0, 60); fog = np.exp(-far*.045); own = HL[:, None]*.78+.22*e.noise(np.stack([m*.7, L*.61, m*0+sd+9], -1), 1.); g_ = sm(-.03, .03, np.interp(n, LV, [1.1, .50, .20, -.1])-own); lit = np.where(y > 0, .45+.55*play, .10+.30*play*np.exp(np.clip(y, -9, 0)/.25)+.42*(1-play)) if gain is None else gain(m, y, z)
            g = ((.34+2.3*run+.6*loud)*fog*lit)[..., None]*(GOLD+(HOT-GOLD)*run[..., None])
            if hot: g = g+(hot*np.exp(-np.clip(y-.05, 0, 9)/.30)*np.exp(-((z-.62)/.42)**2)*(y+jag > -.05))[..., None]*np.array([4.2, 2.4, .9])
            if tint is not None: w_ = tint(m, y, z)[..., None]; g = g*(1-w_)+(RED*g.sum(-1, keepdims=True)*1.0)*w_
            a_ = ((.10+.62*e.noise(q_, 6.)**2)*(.35+.65*np.exp(-far*.03))*(.8+.35*n))[..., None]*ASH; c = g*g_[..., None]+a_*(1-g_[..., None]); keep = (g_ > .5) | (e.noise(q_, 4.)*.5+e.noise(q_, 15.)*.5 < .50+.035*n); rad = (.0042*(.8+.5*run)*g_+.0036*(1-g_))*(1+.035*far)*(1-.25*u); near = np.hypot(np.hypot(x-cam[0], y-cam[1]), z-cam[2]); e.rows('wl', P, rad, c, keep & (near > .30), ml)
def stylus():
    n, m = 160, 220; a = np.linspace(0, math.tau, n); t_ = np.linspace(0, 1, m)**1.6; z = .13+t_*6.2; rr = .17*np.sqrt(np.clip(1-(1-np.clip((z-.13)/.17, 0, 1))**2, 0, 1))+np.clip(z-.22, 0, .6)*.80+np.clip(z-.82, 0, 9)*.20; kr = np.hanning(41); kr /= kr.sum(); rr[24:] = np.convolve(np.pad(rr, 20, 'edge'), kr, 'valid')[24:]; AA, RQ = np.meshgrid(a, rr); ZZ = np.broadcast_to(z[:, None], AA.shape); sh = .42+.38*sm(.5, 2.0, ZZ); g = D.materials.new('diamond'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .62, .66, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .33; o = e.grid('stylus', np.stack([RQ*np.cos(AA), .02+RQ*np.sin(AA)*sh, ZZ], -1), g); only = D.collections.new('only'); only.objects.link(o); L = [e.light('AREA', (s*3.4, -1.2, 3.0), (0, 0, 1.6), w, c, 2.4) for s, w, c in ((-1, 75, (.60, .74, 1)), (1, 130, (1, .66, .34)))]
    for l in L: l.light_linking.receiver_collection = only
    G['needle'], G['nl'] = o, L

# ---------- the whole disc from above ----------
def plate_setup(r0=.95, r1=4.7, pt=.046):
    e.C[:] = 0; R = np.arange(r0, r1, pt); n = (2400 if Q == 1 else 1400)//8*8+1; T = np.linspace(0, math.tau, n); RR, TT = np.meshgrid(R, T, indexing='ij'); L = np.round(RR/pt); G['pl'] = (RR+TT*pt/math.tau+e.wig(TT*RR*420+L*1379.)*.26*pt, TT, L, pt); a, b = np.meshgrid(np.linspace(.02, r1+.05, 60), np.linspace(0, math.tau, 240), indexing='ij'); e.grid('disc', np.stack([a*np.cos(b), a*np.sin(b), 0*a-.012], -1), mv)
def plate(t, col, rot=0., h=None):
    R, T, L, pt = G['pl']; a = T+rot; Z = 0*R if h is None else h(R, T, L); P = np.stack([R*np.sin(a), -R*np.cos(a), Z], -1); w, c, k = col(R, T, L, P); lines(P, .0034*w*(1 if Q == 1 else 1.35), c, k)
def goldrun(L, s, t, f=1.3): run = (.5+.5*np.sin(s*f+np.mod(L*.6180339, 1)*math.tau-t*1.8))**5; return run, (.20+1.9*run)[..., None]*(GOLD+(HOT-GOLD)*run[..., None])
def white(P2, L, th=.62, b=1.): q = np.stack([P2, L*.37, L*0], -1); return (b*(.25+.95*e.noise(q, 6.)**2))[..., None]*ASH, e.noise(q, 4.)*.5+e.noise(q, 15.)*.5 < th
def text(s, size, loc, rot, front, col, rad=.003, pitch=.02):
    c = D.curves.new('txt', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'
    try: c.font = D.fonts.load('C:/Windows/Fonts/STZHONGS.TTF', check_existing=True)
    except Exception: pass
    o = D.objects.new('txt', c); S.collection.objects.link(o); me = o.to_mesh(); me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]); F = np.array([p.vertices[:] for p in me.loop_triangles]); o.to_mesh_clear(); D.objects.remove(o)
    T_ = V[F]; lv = np.arange(V[:, 1].min(), V[:, 1].max(), pitch); out = []                        # hatch the glyphs with straight grooves
    for y in lv:
        a = T_[..., 1]-y; i = np.flatnonzero((a.min(1) < 0) & (a.max(1) > 0))
        for j in i:
            q = []
            for u, w in ((0, 1), (1, 2), (2, 0)):
                if a[j, u]*a[j, w] < 0: f = a[j, u]/(a[j, u]-a[j, w]); q.append(T_[j, u]*(1-f)+T_[j, w]*f)
            if len(q) == 2: out.append(q)
    E = np.array(out); cr, sr = math.cos(rot), math.sin(rot); x, y = E[..., 0], E[..., 1]; E = np.stack([loc[0]+x*cr-y*sr, loc[1]+x*sr+y*cr, 0*x+loc[2]], -1); return e.curves('txt', E, np.full(E.shape[:2], rad), np.broadcast_to(col, E.shape), ml)
def moon(M0, RM, b=1.):
    me = D.materials.get('moon') or D.materials.new('moon'); me.use_nodes = True; p = me.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0, 0, 0, 1); p.inputs['Emission Color'].default_value = (.60, .72, 1, 1); p.inputs['Emission Strength'].default_value = .07*b; R, T = np.meshgrid(np.linspace(.01, RM, 40), np.linspace(0, math.tau, 200), indexing='ij'); e.grid('moon', np.stack([M0[0]+R*np.cos(T), M0[1]+0*R, M0[2]+R*np.sin(T)], -1), me)
    R, T = np.meshgrid(np.arange(.12, RM, .052), np.linspace(0, math.tau, 1201), indexing='ij'); L = np.round(R/.052); q = R+e.wig(T*R*330+L*700)*.014; P = np.stack([M0[0]+q*np.cos(T), M0[1]-.05+0*R, M0[2]+q*np.sin(T)], -1); mar = e.noise(P, .9)*.5+e.noise(P, 2.3)*.3+e.noise(P, 6.)*.2; lines(P, .0085*(.6+.6*sm(.36, .62, mar)), (b*(.22+1.15*sm(.34, .66, mar)))[..., None]*np.array([.72, .82, 1.]))

# ====================== shots: setup() once, then draw(t) -> camera ======================
def cam(p, q, lens=35, f=5.6, focus=None, roll=0., exp=.35): return dict(p=tuple(p), q=tuple(q), lens=lens, f=f, focus=focus, roll=roll, exp=exp)

# 1 / end: the real turntable
def table_setup(dawn=False):
    import turntable; d = turntable.build(); G['tt'] = d; bpy.context.view_layer.update(); rec = d['record']; bb = [rec.matrix_world @ Vector(v) for v in rec.bound_box]; c = sum(bb, Vector())/8; G['c'] = np.array(c[:]); G['c'][2] = max(v.z for v in bb)-.0002; G['yaw0'] = d['arm_yaw'].location.z
    m = D.materials.new('table'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.008, .008, .010, 1); b.inputs['Roughness'].default_value = .5; X, Y = np.meshgrid(np.linspace(-3, 3, 4), np.linspace(-3, 3, 4)); e.grid('table', np.stack([X, Y, 0*X], -1), m)
    x, y, z = G['c']
    if not dawn:
        world((.02, .03, .06), .25); G['moon'] = e.light('AREA', (x+.9, y+1.5, z+.75), (x, y, z), 0, (.62, .76, 1), .22); G['moon2'] = e.light('AREA', (x-1.0, y+.8, z+.5), (x, y, z), 0, (.55, .70, 1), .12); G['lamp'] = e.light('POINT', (0, 0, 0), (0, 0, 0), 0, (1, .52, .18), .004)
        e.C[:] = (0, 7.); V, F = zip(*e.sofa()); E, Lv = [], []
        for v, f in zip(V, F): a, b_, n = e.cut(v, f, .034); E.append(a[::2 if Q < 1 else 1]+n[::2 if Q < 1 else 1][:, None]*.002)
        E = np.concatenate(E); hc = e.curves('mini', E, np.full(E.shape[:2], .0032), np.broadcast_to(GOLD*1.5, E.shape), mo); G['mini'] = [hc]
        for i in range(20): o = D.objects.new('mini', hc.data); S.collection.objects.link(o); G['mini'].append(o)
    else:
        world((.10, .13, .19), .5); lights(('AREA', (x+1.4, y+1.1, z+.42), (x, y, z), 58, (1, .60, .34), .5), ('AREA', (x-1.2, y+.9, z+1.2), (x, y, z), 26, (.6, .76, 1), 1.2)); R, T = np.meshgrid(np.arange(.068, .1455, .00062), np.linspace(0, math.tau, 1601), indexing='ij'); G['worn'] = (R, T, np.round(R/.00062))
def arm(r, lift): d = G['tt']; d['arm_yaw'].rotation_euler.z = d['arm_angle'](r); d['arm_yaw'].location.z = G['yaw0']+lift*1000*(1 if abs(G['yaw0']) > 1 else .001)
def s_open(t):
    c = G['c']; d = G['tt']; spin = t*.62; d['platter'].rotation_euler.z = -spin; fade = f1(.6, 6., t); G['moon'].data.energy = 9*fade*(.55+.45*f1(4, 14, t)); G['moon2'].data.energy = 3.2*f1(9, 17, t); arm(ip(t, [0, 24, 31.4, 40], [.158, .158, .138, .138]), ip(t, [0, 31.75, 32.24], [.0085, .0085, 0]))
    bpy.context.view_layer.update(); tip = np.array(d['stylus_tip'].matrix_world.translation[:]); G['lamp'].location = tip+[0, 0, .006]; G['lamp'].data.energy = .16*f1(22.5, 25.5, t)*(1+2.5*f1(32.1, 32.3, t))
    n = len(G['mini'])                                  # every arc of moonlight holds the same sofa on another night
    for i, o in enumerate(G['mini']):
        ring = i % 3; r = [.128, .101, .076][ring]; a = -spin*.5+i*math.tau/n+ring*.3; on = f1(17.2+3.2*((i*7) % n)/n, 18.6+3.2*((i*7) % n)/n, t)*(1-f1(23.6, 25.2, t)); k = .0165*(1, .8, .62)[ring]; o.scale = (k, k, k*(.02+.98*on)); o.location = (c[0]+r*math.cos(a), c[1]+r*math.sin(a), c[2]+.0003); o.rotation_euler = (0, 0, math.pi/2+a); tw = .16+.34*math.sin(t*1.3+i*2.4)**2; o.color = (on*tw, on*tw, on*tw, 1); o.hide_render = on < .01
    P, q = cam_keys(t, [[0, -.10, -.165, .030, .04, .06, 0], [9, -.125, -.200, .055, .02, .03, 0], [17, -.05, -.250, .120, .0, -.01, 0], [21, .0, -.215, .060, .0, -.03, .004], [24.2, .02, -.190, .034, .0, .0, .002], [28.5, .015, -.176, .0125, .02, .02, .006], [31.4, .055, -.185, .016, .075, -.05, .008], [32.3, .085, -.165, .012, .095, -.08, .004]]); P, q = c+P, c+q; w = f1(24.3, 27.2, t); q = q*(1-w)+(tip+[0, 0, .006])*w; ft = tip if t > 26 else c+[0, -.09, 0]
    return cam(P, q, ip(t, [0, 17, 24, 32.3], [34, 30, 30, 34]), 5.6, tuple(ft), exp=.55+.5*(1-fade*0))
def s_dawn(t):
    c = G['c']; d = G['tt']; d['platter'].rotation_euler.z = -.9-(t-212.4)*.62*(1-f1(214.5, 219.5, t))-(1.3 if t > 219.5 else 1.3*f1(214.5, 219.5, t)); a0 = d['platter'].rotation_euler.z; arm(.0665, .0085+.002*f1(212, 216, t)); R, T, L = G['worn']; a = T+a0; w, k = white(T*R*160, L, .60, .62); P = np.stack([c[0]+R*np.cos(a), c[1]+R*np.sin(a), 0*R+c[2]+.0003], -1); lines(P, .00016, w, k)
    R2, T2 = np.meshgrid([.0585, .0600, .0615, .0630, .0645], T[0], indexing='ij'); q2 = R2+.00045*wv('vlo', T2*R2*160+R2*9000, 90); P = np.stack([c[0]+q2*np.cos(T2+a0), c[1]+q2*np.sin(T2+a0), 0*R2+c[2]+.0005], -1); run = .5+.5*np.sin(T2*3+R2*4000); lines(P, .00026, (1.2+1.8*run)[..., None]*GOLD)
    p, q = cam_keys(t, [[212, -.03, -.17, .075, .0, .02, .004], [217, -.13, -.27, .14, .03, .04, .012], [224.6, -.22, -.42, .24, .05, .08, .02]]); return cam(c+p, c+q, 32, 7, tuple(c+[0, -.06, 0]), exp=.55*f1(212.2, 213.4, t)-9*f1(222.3, 224.4, t)**2)

# 2-4: the sofa, the web, the strings, the snow cloth
def s_sofa(t):
    l, r = taps(t); front = None if t > 38 else ip(t, [32.25, 33.2, 38], [.0, .75, 11]); glow = f1(33, 36.5, t); p, q = cam_keys(t, [[32.2, 0, -6.4, 3.7, 0, 0, .3], [37.6, 0, -3.05, 1.95, 0, .10, .50], [42, 0, -2.45, 1.65, 0, .05, .46], [46.6, 0, -2.10, 1.45, 0, 0, .47]])
    room(t, 1+.75*l, 1+.75*r, 0., .45*glow+.9*l+.15, .45*glow+.9*r+.15, 1., front, ripple=ripples(t)); return cam(p, q, 37, 5.6, (0, -.1, .45))
def web(t, prog, hug, vib=0., dim=1.):
    n = 22; r = np.random.default_rng(6); a = np.arange(n)/n*math.tau+r.uniform(-.06, .06, n); Rm = r.uniform(1.35, 1.75, n); c0 = np.array([0, -.30, .92]); q = np.linspace(0, 1, 97)
    def put(rr, th): x = rr*np.cos(th); z = rr*np.sin(th)*.74; y = -.10*rr**2*0-1.25*hug*(rr/1.5)**2+.02*vib*np.sin(rr*14-t*30); return np.stack([c0[0]+x*(1-.30*hug*(rr/1.6)), c0[1]+y, c0[2]+z*(1-.12*hug)], -1)
    P0 = np.array([[-.30, -.06, .40]]); P1 = np.array([[.30, -.06, .40]]); f = q[:, None]; th0 = P0*(1-f)+P1*f+np.array([0, -.10, .34])*np.sin(f*np.pi)       # first thread: from my hollow to yours
    k0 = q <= f1(0, .10, prog); lines(th0[None], .0030, HOT*2.6*dim, k0[None]); rr, th = np.meshgrid(q, a); g = np.clip((prog-.08)/.20*n-np.arange(n), 0, 1)[:, None]; lines(put(rr*Rm[:, None], th), .0016, (GOLD*.5+ASH*.6)*1.2*dim, q[None] <= g)
    turns = 17; u = np.linspace(0, 1, 5601); s = u**.62; tt = s*turns*math.tau; rs = .07+1.38*s; ph = np.mod(tt, math.tau/n)/(math.tau/n); rs = rs*(1-.055*np.sin(ph*math.pi)); lead = f1(.0, 1., 0)+np.clip((prog-.26)/.74, 0, 1); k = u <= lead; tip = np.exp(-np.clip(lead-u, 0, 1)/.010)*(lead < .999); shine = (.5+.5*np.sin(tt*2.0-t*3))**6; lines(put(rs, tt)[None], .0017+.0022*tip[None], ((.55+1.3*shine+9*tip)[:, None]*(GOLD*.6+ASH*.45)*dim)[None], k[None])
def s_web(t):
    pr = np.clip((t-46.6)/(58.5-46.6), 0, 1); hug = f1(53.8, 60.2, t); fade = 1-.62*f1(53, 60, t); room(t, 1, 1, 0., .55*fade, .55*fade, fade, dim=fade); web(t, pr, hug); p, q = cam_keys(t, [[46.5, 0, -2.10, 1.45, 0, 0, .47], [50, 0, -2.6, 1.30, 0, 0, .70], [54, .15, -3.0, 1.12, 0, 0, .82], [58, .05, -2.2, .95, 0, 0, .74], [60.2, 0, -1.15, .72, 0, .2, .52], [60.75, 0, -.62, .56, 0, .5, .42]]); return cam(p, q, 32, 4, (0, -.3, .8) if t < 57 else (0, 0, .5))
def bendm(m): return 1.1*np.sin(m*.21)+.5*np.sin(m*.47+1)
def s_canyon(t):
    x = t-60.72; st = 4.2*x; b0 = float(bendm(np.array(st))); bf = lambda y: bendm(y+st)-b0; ta = since(t); gone = t-69.3
    def gain(m, y, z): g = .50+1.9*np.exp(-((y-ta*16)/1.8)**2)*math.exp(-ta*1.2)+.25*hit(t); return g*(1. if gone < 0 else .10+.90*sm(gone*3.2-2, gone*3.2+3, y))
    cz = 1.05+.25*math.sin(x*.55); lk = float(bf(np.array(5.))); dx = .25*math.sin(x*.7); canyon(t, st, (dx, 0, cz), lambda m, y, j: 0*m, gain=gain, bendf=bf); flakes(t*2, 1500, (-2, .5, .1), (2, 12, 2.8), (dx, 0, cz), .8, .8); return cam((dx, 0, cz), (lk*.8, 5, .95+.1*math.sin(x*.8)), 24, 4, (0, 3.5, 1), -.06*lk)
def s_hope(t):                                         # not red yet: one groove of the whole disc catches fire and does not spread
    x = t-72.96; spread = .34*f1(.1, 1.5, x)*(1-f1(1.65, 2.6, x)); r0 = 2.62
    def col(R, T, L, P): d = np.abs(R-r0); run, g = goldrun(L, R*T, t); w, k = white(R*T, L, .60, .45); one = np.exp(-(d/.035)**2); red = np.exp(-np.clip(d-spread*(.4+.6*e.noise(np.stack([T*2.5, L*.05, L*0], -1), 1.)), 0, 9)/.05)*(spread > .03)*(d > .03); c = w*(1-red[..., None])+red[..., None]*RED*(1.6+2.2*run)[..., None]+one[..., None]*(GOLD*2.6+RED*3*spread); return .9+.9*one, c, k | (d < .06) | (red > .2)
    plate(t, col, -t*.55); p, q = cam_keys(x, [[0, -.6, -3.3, 2.1, 0, -.9, 0], [2.9, .2, -3.9, 4.9, 0, -.2, 0]]); return cam(p, q, 30, 8, (0, -1, 0))
def s_strings(t):
    night = f1(79.6, 82.5, t); dead = f1(88.13, 88.36, t); sofa_dim = (1-.55*night)*(1-dead); fr = max(0, t-88.15)
    if sofa_dim > .003: room(t, 1, 1, .0, .5, .5, .7, dim=sofa_dim, far=1-night)
    n = 13; q = np.linspace(-1, 1, 241); ext = 1+7*night; amp = hit(t, 3.2)*(1-dead)+.10; P = []
    for i in range(n): f = (i-(n-1)/2)/((n-1)/2); x = q*.62*ext; z = .60+.030*i-.16*(1-np.clip(np.abs(q)*ext, 0, 1)**2)*(1-night)+.35*night*(1+f); mode = 1+i % 4; z = z+amp*.050*np.cos(q*math.pi*mode/2 if mode % 2 else (q+1)*math.pi*mode/2)*math.cos(t*(34+i*5))*(1-q**8); P.append(np.stack([x, 0*x-.05+.02*f, z], -1))
    P = np.array(P); LZ = 1.2; cp = np.clip((t-83.1)/4.7, 0, 1); lines(P*np.array([1, 1, 1-dead])+np.array([0, 0, LZ*dead]), .0022, (HOT*(1.0+1.8*hit(t, 3)))*(1-.45*night)*(1-dead))
    if cp > 0:                                          # the snow is woven: warp first, weft through it
        J = 84; u = np.linspace(-7, 7, 641); jj = np.arange(J); z0 = .15+jj*.052; U, Z = np.meshgrid(u, z0); wind = .10*np.sin(U*.8+t*1.1)+.06*np.sin(U*1.9-t*1.6+Z); Y = 1.1+.045*np.sin(U*7.5+jj[:, None]*math.pi)+wind; X = U; Zs = Z+wind*.6; side = np.where(jj % 2 == 0, 1, -1)[:, None]; lead = np.clip(cp*1.55-(jj*.618 % 1)[:, None]*.5, 0, 1)*14-7; k = U*side <= lead; tip = np.exp(-np.clip(lead-U*side, 0, 99)/.10)*(lead < 6.99)
        d_ = 1-(1-dead)**2; Zs = Zs*(1-d_)+LZ*d_; Y = Y*(1-d_)+1.1*d_; b = (.20+.55*e.noise(np.stack([U*1.1, jj[:, None]*.4+0*U, 0*U], -1), 3.)**2+3*tip)*(1-dead)+dead*(.30+1.0*np.exp(-fr*.8)); lines(np.stack([X, Y, Zs], -1), .0036*(1-dead)+.0052*dead, b[..., None]*(ASH*(1-dead)+(ASH*.8+GOLD*.8)*3*dead), k)
        if dead < .5: XV = np.linspace(-6.8, 6.8, 150); v = np.linspace(0, 1, 241); VV_, X2 = np.meshgrid(v, XV); wd = .10*np.sin(X2*.8+t*1.1); o = (np.arange(150)*.618 % 1)[:, None]; lines(np.stack([X2, 1.1+.045*np.sin(VV_*84*.5*math.pi+np.arange(150)[:, None]*math.pi)+wd, (.15+VV_*4.4)*(1-dead)+LZ*dead], -1), .0030, ASH*.30*(1-dead), VV_ <= np.clip(cp*1.7-o*.6, 0, 1))
    if t < 88.4: flakes(t, 500+4200*cp, (-4, -2.6, .05), (4, 1.2, 4.2), (0, -4, 1.2), .05, (1-dead)*.9)
    p, q_ = cam_keys(t, [[75.8, .55, -1.30, .98, 0, 0, .66], [79.6, -.35, -1.55, .92, 0, 0, .68], [83, 0, -3.4, 1.0, 0, 0, 1.0], [87.9, 0, -4.3, 1.2, 0, 0, 1.2], [92, 0, -4.1, 1.2, 0, 0, 1.2]]); return cam(p, q_, 32, 5.6, (0, 0, .6) if t < 81 else (0, .8, 1.2), exp=.35)

# 5: the disc stands up and becomes a flower
def bud_setup(): plate_setup(1.0, 9.0 if Q == 1 else 8., .052 if Q == 1 else .062); lights(('AREA', (1.2, 7, 5.2), (0, 0, 1.3), 420, (.58, .72, 1), 3), ('POINT', (0, 0, .55), (0, 0, 0), 60, (1, .52, .18), .2)); world((.008, .011, .022), .5)
def petal(t, phi, Rb, Ln, wmax, o, i, grow, nl=65, n=39):
    if Q == 1: nl, n = 129, 47
    v = np.linspace(0, 1, nl); al = np.interp(v, [0, .16, .42, .75, 1], np.radians([72, 30+22*o, 8+34*o, -26+66*o, -58+150*o])); al = al*grow+math.radians(88)*(1-grow); ds = Ln*(.25+.75*grow)/(nl-1); rs = Rb+np.concatenate([[0], np.cumsum(np.sin(al[1:])*ds)]); zs = np.concatenate([[0], np.cumsum(np.cos(al[1:])*ds)]); w = wmax*(.42+.58*sm(0, .5, v))*np.sqrt(np.clip(1-(v*.9985)**3.6, 0, 1)); u = np.linspace(-1, 1, n); rc = (.42+.55*o+2*(1-grow))*wmax+.35*np.maximum(rs, .1); U = np.broadcast_to(u, (nl, n)); an = U*(w/rc)[:, None]; x = rc[:, None]*np.sin(an); dn = rc[:, None]*(1-np.cos(an)); arch = .10*wmax*U**2*np.sin(v*np.pi)[:, None]*grow
    rr = rs[:, None]-dn; nx = (math.sin(phi), -math.cos(phi)); tx = (math.cos(phi), math.sin(phi)); L = np.broadcast_to(np.arange(n)+i*17, U.shape); s = np.broadcast_to((v*Ln)[:, None], U.shape); gap = (2*w/(n-1))[:, None]; wg = e.wig(s*520+L*911.+4000)*.42*gap*np.clip(1-np.abs(U)**12, 0, 1); F_ = lambda q, zz, xx: np.stack([nx[0]*q+tx[0]*xx, nx[1]*q+tx[1]*xx, zz], -1); lz = .004+.004*i*(1-grow); e.grid('petal', F_(rr-.006, zs[:, None]-arch+lz, x), mp); P = F_(rr, zs[:, None]-arch+lz+.003, x+wg)
    run = (.5+.5*np.sin(s*2.2+np.mod(L*.6180339, 1)*math.tau-t*2.6))**5; vv = v[:, None]; root = np.exp(-vv/.20); g = (.13+1.5*run+1.5*root+.55*vv**4)[..., None]*(GOLD+(HOT-GOLD)*np.clip(run+root*.5, 0, 1)[..., None])*((.22+1.0*np.clip(1-U**2, 0, 1)**1.4)*(.62+.38*sm(.25, .95, vv)+.5*root))[..., None]+(np.abs(U) > .999)[..., None]*HOT; T = lambda a: np.swapaxes(a, 0, 1); rad = .0030*(1.25 if Q < 1 else 1)*(.65+.7*run)*np.clip(gap/.016, .35, 1); b = f1(0, .3, grow); lines(T(P), T(rad), T(g)*b); lines(T(P-np.array([nx[0], nx[1], 0])*.013), T(rad), (T(g)*.55+GOLD*.06)*b)
def s_bud(t):
    up = f1(91.9, 95.5, t); N = 30 if Q == 1 else 24; op = float(np.interp(t, *zip((0, 0), *[p for h, a, b in ((103.16, 0, .14), (104.8, .14, .28), (105.5, .28, .40), (106.91, .40, .62), (108.55, .62, .80), (109.25, .80, 1.05)) for p in ((h, a), (h+.45, b))])))
    def h(R, T, L): return (.24*np.exp(-((R-1.6-3.2*(1-f1(94, 100, t)))/.6)**2)*(.55+.45*np.sin(T*7+1.2+R*1.3-t))+.10*e.env(L*3.1+T*40)*sm(9, 3, R)*sm(1.6, 3, R))*f1(93, 97, t)
    def col(R, T, L, P): run, g = goldrun(L, R*T, t); lit = f1(91.95, 97, t); reach = sm(-9.5+19*lit, -7.5+19*lit, P[..., 1]); q = (.25+.95*np.exp(-np.clip(R-1.5, 0, 99)/2.4)); return .8+.4*run, g*(q*(1-reach))[..., None]+ASH*.05*(1-lit), np.ones(R.shape, bool)
    plate(t, col, -t*.10, h)
    for i in range(N):
        k = i/(N-1); st = 95.2+4.2*(1-k); gr = f1(st, st+3.2, t)
        if gr > .002: petal(t, i*2.39996+.5, .03+.46*k**1.1, 3.05-.80*k**1.5, .58+.20*math.sin(k*3), op*(max(0, (k-.05)/.95)**.8*1.0+.12), i, gr)
    if t > 93.5: moon((.25, 9.5, 4.0-3.5*(1-f1(93.5, 99, t))), 2.75, f1(93.5, 98, t))
    p, q = cam_keys(t, [[91.9, 0, -9.6, .035, 0, 0, .035], [93, 0, -9.4, .12, 0, 0, .06], [97, -.2, -8.0, 1.7, 0, 0, .7], [103, -.35, -6.3, 1.15, .12, 0, 1.75], [107.4, -.3, -5.4, 2.5, .05, 0, 1.5], [109.2, -.1, -3.0, 4.0, 0, 0, .9], [110.35, 0, -.55, 2.4, 0, .05, .2]]); flakes(t, 1300*f1(96, 101, t), (-5, -4.6, .1), (5, 5, 6), p, .35, 1.); return cam(p, q, ip(t, [91.9, 97, 103, 110], [32, 32, 33, 28]), 5.6, (0, -.9, 1.3), exp=.3+2.6*f1(109.6, 110.35, t))
def s_joy(t):
    l, r = taps(t); room(t, 1+.75*l, 1+.75*r, 0., .85+.9*l, .85+.9*r, 1.35, ripple=ripples(t)); x = t-110.36; n = 2600; f = np.mod(FA[:n]*7.3+t*FV[:n]*1.2, 1); sx = np.where(FL[:n, 0] < .5, -1, 1); a = FL[:n, 1]*math.tau; rr = .16*np.sqrt(FL[:n, 2]); p = np.stack([sx*.30+rr*np.cos(a)*(1+1.8*f)+.05*np.sin(t+a*3), -.05+rr*np.sin(a)*(1+1.8*f), .42+1.5*f**1.2], 1); en = np.where(sx < 0, .45+l, .45+r)*(1-f)**1.3*f1(0, 1.5, x); curl(p, FS[:n]*.8, (GOLD*3.4)*(en*FT[:n])[:, None], tuple(b[:n] for b in FB), np.full(n, t))     # the light in the eyes cannot be hidden
    p, q = cam_keys(t, [[110.3, 0, -1.15, 2.3, 0, 0, .35], [111.2, 0, -1.9, 1.75, 0, .0, .46], [114.3, .9, -2.3, 1.45, 0, .02, .5], [118.6, -.7, -2.5, 1.30, 0, .05, .55]]); return cam(p, q, 34, 4, (0, -.05, .45), exp=.35+1.6*math.exp(-x*4))

# 6: the blue window, then the street
def flat_sofa():                                       # front view of the sofa as a line drawing, hidden lines removed by facing and depth
    if 'flat' not in G:
        c = e.C.copy(); e.C[:] = (0, 7.); out = []; zb = {}
        for V, F in e.sofa():
            E, lev, N = e.cut(V, F, .026); k = (N[:, 1] < -.02) | (N[:, 2] > .25); out.append(E[k])
        e.C[:] = c; E = np.concatenate(out); m = E.mean(1); a = math.radians(24); pz = m[:, 2]*math.cos(a)+m[:, 1]*math.sin(a); dp = m[:, 1]*math.cos(a)-m[:, 2]*math.sin(a); ix = np.round(m[:, 0]/.03).astype(int)*1000+np.round(pz/.03).astype(int); o = np.argsort(dp)
        for i in o: zb.setdefault(ix[i], dp[i])
        k = np.array([dp[i] < zb[ix[i]]+.10 for i in range(len(m))]); E = E[k]; G['flat'] = np.stack([E[..., 0], 0*E[..., 0], E[..., 2]*math.cos(a)+E[..., 1]*math.sin(a)+.10], -1)
    return G['flat']
def win_setup():
    world((.012, .016, .030), .5); lights(('AREA', (0, 14, 9), (0, 10, 0), 500, (1, .55, .25), 4), ('AREA', (-2, -3, 2), (0, 0, 0), 16, (.4, .6, 1), 1.5)); r = np.random.default_rng(12); G['b'] = []; y = 2.4
    for i in range(9):
        w = r.uniform(2.2, 3.6)
        for sx in (-1, 1): G['b'].append((sx, y+r.uniform(-.3, .3), w, sx*r.uniform(2.1, 2.9), r.uniform(1.4, 4.2), i*2+(sx > 0)))
        y += w+.12
    for sx, y0, w, x0, H, k in G['b']:                 # solid blocks behind the lines
        Y, Z = np.meshgrid([y0, y0+w], [-3.4, H]); e.grid('b', np.stack([0*Y+x0+sx*.01, Y, Z], -1), mw); X, Z = np.meshgrid([x0+sx*.01, x0+sx*3], [-3.4, H]); e.grid('b', np.stack([X, 0*X+y0+.01, Z], -1), mw)
def s_window(t):
    ph = 1.75*f1(124.25, 126.0, t)+.05*math.sin(t*2)*f1(126, 127, t); ref = 1-f1(124.3, 125.0, t); HW, HH = 1.05, .74; l = np.linspace(0, HW-.03, 121 if Q < 1 else 241); s = np.linspace(0, 1, 70); crest = lambda X: -.16+.20*np.sin(X*1.55+.55)+.05*np.sin(X*3.4+2)
    for sx in (-1, 1):
        hx, cr, sr = sx*HW, math.cos(ph), math.sin(ph); Lc, _ = np.meshgrid(l, s); X = sx*(HW-Lc); xs = X; hill = crest(X); S_ = s[:, None]
        put = lambda X_, Z_, off=0.: np.stack([hx-sx*((HW-np.abs(X_)))*cr+0*Z_, (HW-np.abs(X_))*sr-off+0*Z_, Z_], -1)
        bowl = ref*(-.085)*(np.exp(-((X+.20)/.12)**2)+np.exp(-((X-.20)/.12)**2))
        zs = hill*(1-S_)+HH*S_; cl = sm(.53, .66, e.noise(np.stack([X*1.7+t*.05, S_*3.2+0*X, 0*X], -1), 1.6)*.6+e.noise(np.stack([X*4+t*.05, S_*8+0*X, 0*X+3], -1), 1.6)*.4)*sm(.05, .3, S_); c = (np.array([.05, .24, 1.])*(1.25-.7*S_[..., None])+cl[..., None]*np.array([.9, .95, 1.])*1.2); lines(put(X, zs+e.wig(X*300+S_*9000)*.0035, .004), .0024, c)
        zg = hill+(-HH-hill)*S_**.9; m_ = np.exp(-((S_-.55)/.34)**2)*(np.exp(-((X+.20)/.19)**2)+np.exp(-((X-.20)/.19)**2)); sh = e.noise(np.stack([X*2, S_*2+0*X, 0*X], -1), 2.); c = np.array([.10, .62, .05])*(.35+1.3*sh)[..., None]*(1-.62*ref*np.exp(-((S_-.55)/.45)**2)*sm(.80, .55, np.abs(X)))[..., None]; lines(put(X, np.maximum(zg+e.wig(X*300+S_*7000)*.0035, -HH), .004), .0024, c)
        g = np.array([[0, -HH], [0, HH], [HW, HH], [HW, -HH], [0, -HH]]); fr = np.concatenate([np.linspace(g[i], g[i+1], 25)[:-1] for i in range(4)]+[g[-1:]]); k = np.array([-.022, 0, .022])
        for o in k: a = np.clip(fr[:, 0], .0, HW)+o*np.sign(.5-fr[:, 0]/HW)*1.; Zf = fr[:, 1]-o*np.sign(fr[:, 1]); lines(np.stack([hx-sx*a*cr, a*sr-.012, Zf], -1)[None], .0060, (GOLD*.35+ASH*.5)[None, None])
        gz, gl = np.meshgrid([-HH, HH], [0, HW]); e.grid('glass', np.stack([hx-sx*gl*cr, gl*sr+.002, gz], -1), mv)
    if ref > .01: E = flat_sofa(); P = np.stack([E[..., 0]*.60, 0*E[..., 0]-.02, E[..., 2]*.60-.66], -1); run = (.5+.5*np.sin(P[..., 0]*7+P[..., 2]*60-t*2.4))**4; pool = np.exp(-((np.abs(E[..., 0])-.30)/.24)**2-((E[..., 2]-.42)/.12)**2); e.curves('ref', P, np.full(P.shape[:2], .0019), (GOLD*(.55+1.3*run+1.8*pool)[..., None])*ref, ml)
    for sx in (-1, 1): Y, Z = np.meshgrid([0, .02], [-3, 3]); X = np.array([[sx*(HW+.05)]*2, [sx*4]*2]).T; e.grid('wall', np.stack([X, 0*X-.02, np.array([[-3, -3], [3, 3]])], -1), mw)
    for z0, z1 in ((-3, -HH-.05), (HH+.05, 3)): e.grid('wall', np.array([[[-4, -.02, z0], [4, -.02, z0]], [[-4, -.02, z1], [4, -.02, z1]]], float), mw)
    wz = np.arange(-1.9, 1.9, .05); wx = np.linspace(-3, 3, 241); X, Z = np.meshgrid(wx, wz); k = (np.abs(X) > HW+.06) | (np.abs(Z) > HH+.06); lines(np.stack([X, 0*X-.03, Z+e.wig(X*300+Z*9000)*.006], -1), .0016, ASH*.16+GOLD*.10, k)
    if t > 124.1:
        for sx, y0, w, x0, H, kk in G['b']:
            z = np.arange(-3.3, H, .055 if Q == 1 else .075); y = np.linspace(y0, y0+w-.05, 65); Y, Z = np.meshgrid(y, z); fz = np.mod(Z+3.3, 1.12)/1.12; fy = np.mod((Y-y0)/(w/3), 1); wi = (fz > .34) & (fz < .80) & (fy > .24) & (fy < .76); idn = np.floor((Z+3.3)/1.12)*7+np.floor((Y-y0)/(w/3))+kk*31; on = (np.mod(idn*.6180339, 1) < .72); fl = .8+.2*np.sin(t*1.7+idn*3); warm = np.where((np.mod(idn*.377, 1) < .2)[..., None], np.array([1., .25, .10]), GOLD); c = np.where((wi & on)[..., None], warm*(2.6*fl)[..., None], ASH*.10+GOLD*.10); lines(np.stack([0*Y+x0-sx*.012, Y, Z+e.wig(Y*260+Z*4000)*.010], -1), np.where(wi & on, .0075, .0042), c)
        for j in range(11 if Q < 1 else 16):           # cooking smoke
            r = np.random.default_rng(j); x0, y0, z0 = r.uniform(-1.7, 1.7), 3+j*1.5+r.uniform(0, 1), -3.2; q = np.linspace(0, 1, 97); q_, K = np.meshgrid(q, np.arange(6)); rise = q_*r.uniform(3.5, 6); amp = .08+.45*q_; xx = x0+(K-4)*.045*(1+3*q_)+amp*np.sin(rise*1.6-t*1.5+j)+.10*q_*np.sin(rise*3.7-t*2.3+K); yy = y0+amp*.6*np.cos(rise*1.3-t*1.2+j); lines(np.stack([xx, yy, z0+rise], -1), .0060, ((1-q_)**1.2*.42*(.6+.4*np.sin(K*2+rise*2-t*3)))[..., None]*(GOLD*.7+ASH*.45))
        for j in range(8): yy = 3.2+j*2.3; q = np.linspace(-1, 1, 65); zz = .55+.25*math.sin(j*2)-.45*(1-q**2); lines(np.stack([q*2.3, 0*q+yy, zz], -1)[None], .005, ASH*.3); b = np.arange(-6, 7)/6.5; bz = .55+.25*math.sin(j*2)-.45*(1-b**2)-.05; a = np.linspace(0, math.tau, 17); O = np.stack([b[:, None]*2.3+.022*np.cos(a), 0*b[:, None]*a+yy, bz[:, None]+.036*np.sin(a)], -1); lines(O, .030, (np.array([1, .28, .06])*3.2*(.8+.2*np.sin(t*3+b*9+j))[:, None])[:, None]*np.ones((1, 17, 1)))
        flakes(t, 900, (-2, 1, -3), (2, 14, 2.5), (0, 0, 0), .8, .9, -.8, 1.4)
    p, q = cam_keys(t, [[118.4, .0, -2.75, .10, 0, 0, .0], [124.2, -.10, -2.15, .02, 0, 0, -.04], [126, 0, -1.75, .05, 0, 2, -.10], [129.5, 0, .55, .25, .1, 6, -.35], [133.2, .15, 3.2, .55, -.1, 9, -.35]]); return cam(p, q, ip(t, [118, 126, 133], [36, 32, 26]), 5.6, (0, 0, 0) if t < 125.5 else (0, 5, -.3))

# 7, 9: today
def s_sweep(t):
    edge = ip(t, [133.0, 134.2, 139.4, 141], [-3.6, -1.6, 1.7, 5.5])
    def now(P): return sm(.05, -.05, P[..., 0]-edge+.35*(P[..., 2]-.4)+.05*(e.noise(P, 5.)-.5))
    room(t if t < 140 else 140, 1, 1, now if t < 141 else 1., .75, .75, 1.)
    zz = np.linspace(-.1, 2.9, 121); lines(np.stack([edge-.35*(zz-.4), 0*zz-.44, zz], -1)[None], .0030, ASH*3.2) if t < 141 else None
    am = f1(138.2, 144.5, t); dust(am); fall = max(0, 1-abs(t-141.5)/4)
    if fall > 0: n = int(900*fall); f = np.mod(FA[:n]*9+t*.55, 1); a = FL[:n, 1]*math.tau; rr = .19*np.sqrt(FL[:n, 2]); curl(np.stack([.30+rr*np.cos(a)+.05*np.sin(t*2+a), -.03+rr*np.sin(a), 2.4-1.98*f], 1), FS[:n]*.75, ASH*1.4*np.ones((n, 3)), tuple(b[:n] for b in FB), np.full(n, t))
    p, q = cam_keys(t, [[133, 0, -3.05, 1.95, 0, .10, .50], [139.5, 0, -2.75, 1.80, 0, .08, .48], [144.2, .22, -1.75, 1.35, .16, .02, .45], [146.4, .29, -.75, .86, .30, -.02, .43], [147.2, .30, -.30, .58, .30, -.02, .40]]); flakes(t, 700*f1(136, 141, t), (-2.6, -2.6, .02), (2.6, 2.4, 2.4), p, 0, 1); return cam(p, q, 36, 4.5, (0, -.1, .45) if t < 143 else (.3, -.05, .42), exp=.35+1.8*f1(146.7, 147.2, t))
def s_wait(t):                                         # same picture as the first time; the left asks in light only, nothing moves, nobody answers
    asks = pulse(t-187.3)+.7*pulse(t-188.) ; ask2 = pulse(t-189.41)*.35
    room(140, 1, 1, 1., 0, 0, 1.); dust(1.)
    if asks+ask2 > .01: a = np.linspace(0, math.tau, 97); K = np.linspace(.25, 1.25, 12)[:, None]; b = K*0+1; X = -.30+.175*K*np.cos(a); Y = -.03+.20*K*np.sin(a); Z = .468-.098*np.exp(-(K**2)**1.25)*np.ones_like(X); lines(np.stack([X, Y, Z], -1), .0014, GOLD*2.4*(asks+ask2))
    p, q = cam_keys(t, [[182.9, 0, -3.05, 1.95, 0, .10, .50], [186.8, 0, -2.45, 1.65, 0, .05, .46], [189.3, .16, -1.95, 1.42, .14, .02, .45], [192.4, .26, -1.40, 1.12, .28, -.01, .43]]); flakes(t, 500, (-2.6, -2.6, .02), (2.6, 2.4, 2.4), p, 0, 1, .5); return cam(p, q, 37, 5.6, (.2, -.1, .45))
def s_worn(t):
    def col(R, T, L, P): w, k = white(R*T, L, .60, .95); in_ = R < 1.10; run, g = goldrun(L, R*T, t); return 1.+.2*in_, np.where(in_[..., None], g*1.5+GOLD*.6, w), k | in_
    plate(t, col, -t*.35); p, q = cam_keys(t, [[177.1, -.3, -4.4, .22, 0, 0, .05], [179.3, -.2, -4.6, 1.6, 0, -.6, 0], [183, .0, -2.2, 7.6, 0, -.10, 0]]); flakes(t, 1600, (-5, -5, .03), (5, 5, 6), p, 0, 1); return cam(p, q, 30, 8, (0, -1.5, 0))

# 8b: the plain after the needle has gone
def plain_setup(): stylus(); lights(('AREA', (-2.5, -4.5, 5), (0, 0, 1), 90, (.55, .70, 1), 2)); world((.010, .012, .020), .5); G['far'] = e.light('POINT', (0, 0, 0), (0, 0, 0), 0, (1, .5, .2), .05)
def s_plain(t):
    x = t-157.2; go = max(0, x-.25); yn = .9*go**2.35; G['needle'].location = (0, yn, .25*go**1.3); G['needle'].hide_render = yn > 60
    for l in G['nl']: l.location.y = -1.2+yn
    G['nl'][0].data.energy = 60; G['nl'][1].data.energy = 100; cy = ip(t, [157.2, 161.9, 166], [-6.3, -7.2, -7.2]); cz = ip(t, [157.2, 161.9, 166, 170.5], [2.75, 1.9, 1.35, 1.25]); red = f1(159.2, 160.3, t)*(1-f1(160.6, 161.7, t)); starb = f1(157.6, 159.2, t)*(1-f1(161.0, 161.9, t)); star = np.array([0, 38., 2.1])
    st = 2.6*x if x < 3 else 7.8+2.6*(1-math.exp(-(x-3)))
    def gain(m, y, z): return 0*y
    canyon(t, st, (0, cy, cz), lambda m, y, j: 0*m+3., gain=gain)
    a = np.linspace(0, math.tau, 33); rs = np.linspace(.02, .30, 8)[:, None]*(1+.4*red); c = GOLD*(1-red)+RED*red
    if starb > .01: lines(np.stack([star[0]+rs*np.cos(a), 0*rs*a+star[1], star[2]+rs*np.sin(a)], -1), .03, c*7*starb); hz = np.linspace(-1, 1, 65); K = np.arange(14); lines(np.stack([hz[None]*(1+13*red)*np.ones((14, 1)), 0*hz[None]+37.5-K[:, None]*1.3, .95+0*hz[None]+K[:, None]*0], -1), .022, (c*2.6*starb*(.2+red))[None, None]*(1-np.abs(hz)[None, :, None])*(1-K[:, None, None]/14))
    s_ = f1(162.1, 163.0, t)*(1-f1(169.2, 170.3, t))      # one groove is left, and it still rings
    if s_ > .01: y = np.linspace(44, cy+.4, 1601); q = (y-cy)/50; amp = .02+.16*hit(t, 2.6); xw = amp*np.sin(y*1.15)*math.cos(t*38)*np.clip((y-cy)/2.5, .15, 1)+.4*amp*np.sin(y*2.9+1)*math.cos(t*61); k = q > 1-f1(162.1, 163.1, t)*1.02; lines(np.stack([xw, y, 0*y+.42+.05*np.sin(y*.8)*0], -1)[None], (.008+.0045*np.clip(y-cy, 0, 40)/6)[None], ((1.6+2.4*hit(t, 3)*np.exp(-((y-cy-since(t)*26)/3)**2)[:, None]+.4*np.sin(y*3-t*4)[:, None])*HOT*s_)[None], k[None])
    ex = f1(165.9, 170.3, t)                            # the long night: star trails are grooves too
    if t > 165.7: J = 150 if Q < 1 else 230; r = np.random.default_rng(31); rr = np.sort(r.uniform(1.5, 46, J)); a0 = r.uniform(0, math.tau, J); ln = (.02+1.5*ex)*r.uniform(.5, 1.2, J); u = np.linspace(0, 1, 97)[None]; a = a0[:, None]-t*.03+ln[:, None]*u; rw = rr[:, None]+e.wig(a*rr[:, None]*22+rr[:, None]*300)*.07; P = np.stack([rw*np.cos(a), 0*a+58, 21+rw*np.sin(a)], -1); br = f1(165.7, 167, t)*r.uniform(.25, 1.6, J)[:, None]*(.25+.75*u); lines(P, .040, np.where((r.random(J) < .22)[:, None, None], GOLD*1.6, ASH*1.1)*br[..., None], P[..., 2] > .9)
    G['far'].location = tuple(star-[0, 1, 0]); G['far'].data.energy = 900*starb; G['far'].data.color = tuple(np.clip(c, 0, 1)); tz = ip(t, [157.2, 161.9, 165.6, 169.5, 170.5], [.5, 1.6, 1.3, 5.0, 5.2]); ty = ip(t, [157.2, 161.9, 166], [1.6, 8, 8]); flakes(t, 900, (-3.5, cy, .5), (3.5, cy+12, 4.5), (0, cy, cz), 0, .9*(1-.6*f1(166, 169, t)), .6); return cam((.12*(1-f1(157.2, 160, t)), cy, cz), (0, ty, tz), 30, 4, (0, 0, .8) if t < 158.5 else (0, 8, 1.5), exp=.25)
def weave_setup():
    floor_setup(); room_lights(1.); P = []
    for V, F in e.sofa(): E, lev, n = e.cut(V, F, .0165); P.append(E+n[:, None]*.001)
    E = np.concatenate(P); r = np.random.default_rng(5); E = E[r.permutation(len(E))[:46000 if Q == 1 else 30000]]; n = len(E); mid = E.mean(1); a = r.uniform(0, math.tau, n); G['wv'] = (E, mid, r.uniform(0, 1, n), np.stack([mid[:, 0]*1.8+r.normal(0, 1.6, n), r.uniform(-1.6, 3.0, n), 2.2+r.uniform(0, 3.2, n)], 1), a, r.normal(0, 1, (n, 3)))
def s_weave(t):                                        # snow weaves the sofa once more, and lets it go
    room(140, now=1., pl=0, pr=0, sofa=False); E, mid, dl, far, a, rv = G['wv']; order = np.clip((mid[:, 2]/.95)*.55+.45*dl, 0, 1); s = np.clip((t-170.45-2.3*order)/1.5, 0, 1); s = s*s*(3-2*s); out = max(0, t-176.05); w = np.sin(s*math.pi)[:, None]; p = far*(1-s[:, None])+mid*s[:, None]+np.stack([np.sin(a+s*5+t*.4), np.cos(a*1.7+s*4), .4*np.sin(a*2.3+s*6)], 1)*.35*w; p[:, 2] -= .25*(t-170.4)*(1-s)*FT[0]
    if out > 0: b = 1-math.exp(-3*out); p = p+np.stack([rv[:, 0]*.55*b+mid[:, 0]*.4*b, rv[:, 1]*.5*b, -.2*out**2*(1+a*.15)+rv[:, 2]*.22*b], 1); p[:, 2] = np.maximum(p[:, 2], .01)
    d = E-mid[:, None]; ln = (1.6-.6*s)[:, None, None]; arrived = sm(.92, 1, s)*(1-f1(0, .25, out)); gl = np.exp(-np.clip(t-(170.45+2.3*order+1.5), 0, 9)/1.6)*arrived; c = ASH*(.45+.5*dl[:, None])*(1-arrived[:, None]*.4)+(GOLD*(1.1+2.4*gl[:, None]))*arrived[:, None]; e.curves('wv', p[:, None]+d*ln, np.full((len(p), 2), .0016), np.broadcast_to(c[:, None], (len(p), 2, 3)), ml)
    pc, q = cam_keys(t, [[170.4, 0, -3.9, 1.7, 0, .2, 1.35], [173.5, .1, -3.3, 1.65, 0, .1, .75], [177.1, 0, -2.85, 1.65, 0, .08, .50]]); flakes(t, 1500, (-3.5, -3, .02), (3.5, 3, 3.6), pc, 0, .9); return cam(pc, q, 35, 5.6, (0, -.1, .5))

# 10: the sleeve, the year, the breath you kept
def s_sleeve(t):
    x = t-192.3; er = f1(.7, 3.0, x); n = 110; z = np.linspace(-1.5, 1.5, n); u = np.linspace(-1.5, 1.5, 385); U, Z = np.meshgrid(u, z); L = np.arange(n)[:, None]; bowl = seam = 0; mo_ = np.hypot(U-.55, Z-.78) < .36; frame = (np.abs(U) > 1.455) | (np.abs(Z) > 1.455); c = (GOLD*.20*np.ones(U.shape)[..., None]*(1-mo_[..., None])+mo_[..., None]*ASH*1.7); q = np.stack([U*1.2, L*.37+0*U, 0*U], -1); d = e.noise(q, 4.)*.55+e.noise(q, 13.)*.45; k = d > er*1.25-.15; ed = np.exp(-((d-(er*1.25-.15))/.03)**2)*(er > .02)*(er < .98); P = np.stack([U, 0*U, Z+bowl+seam+e.wig(U*300+L*900)*.008], -1); lines(P, .0052, np.where(frame[..., None], ASH*.8, c+ed[..., None]*np.array([2., 2., 2.2])), k | frame); X, Y = np.meshgrid([-1.52, 1.52], [-1.52, 1.52]); e.grid('card', np.stack([X, 0*X+.03, Y], -1), ms)
    E = flat_sofa(); m = E.mean(1); dn = e.noise(m*[1.3, 1, 9]+5, 4.)*.55+e.noise(m*[1.3, 1, 9], 13.)*.45; kk = dn > er*1.25-.15; pool = np.exp(-((np.abs(E[..., 0])-.30)/.24)**2-((E[..., 2]-.42)/.12)**2); P = np.stack([E[..., 0]*1.18, 0*E[..., 0]-.03, E[..., 2]*1.18-1.18], -1); kk.any() and e.curves('pic', P[kk], np.full((kk.sum(), 2), .0050), (GOLD*(1.0+2.2*pool)[..., None])[kk], ml)
    n = int(2600*er); g = np.clip(er*1.25-FA[:n]*1.0, 0, 1); p = np.stack([FL[:n, 0]*3-1.5+.2*np.sin(t+FA[:n]*30)*g, -.05-1.2*g*FL[:n, 1], FL[:n, 2]*3-1.5-1.6*g**1.5], 1); curl(p, FS[:n]*1.5, ASH*1.2*FT[:n][:, None]*np.clip(g*8, 0, 1)[:, None], tuple(b[:n] for b in FB), np.full(n, t)); return cam((.35-.10*x, -5.6+.25*x, .1), (0, 0, 0), 38, 5.6, (0, 0, 0))
def s_year(t):
    def col(R, T, L, P): w, k = white(R*T, L, .58, .55); in_ = R < 1.42; run, g = goldrun(L, R*T, t); return 1.+.2*in_, np.where(in_[..., None], g*1.2+GOLD*.4, w), k | in_
    x = t-195.5; rot = -.62*(t-198.1)*.45; plate(t, col, rot); a = np.linspace(0, math.tau, 193); rr = np.array([.05, .88, .92])[:, None]; lines(np.stack([rr*np.cos(a), rr*np.sin(a), 0*rr*a+.002], -1), .004, ASH*.6); on = f1(.1, 1.2, x); text('2006', .56, (0, 0, .004), rot, 0, HOT*2.0*on, .0050, .0145); p, q = cam_keys(t, [[195.5, 0, -2.6, 4.6, 0, -.05, 0], [200.4, 0, -.55, 2.15, 0, 0, 0]]); return cam(p, q, 34, 8, (0, 0, 0))
def last_setup(): stylus(); world((.010, .012, .020), .5); lights(('AREA', (-2.5, -4.5, 5), (0, 0, 1), 90, (.55, .70, 1), 2)); G['g'] = e.light('AREA', (0, 6, 5), (0, 0, 1), 90, (1, .60, .25), 2.5); G['g'].visible_glossy = False; G['lc'] = [e.light('POINT', (s*.46, -.16, .60), (0, 0, 0), 0, (1, .56, .2), .05) for s in (-1, 1)]
def s_last(t):                                         # the last whole wave comes, and the needle lets it pass
    up = 202.3; sp = 1.15; st = sp*(t-200.4) if t < 203 else sp*2.6+.95*(t-203); m0 = sp*(203.05-200.4)+.25; m1 = m0+6.2; li = ip(t, [200.4, up, 202.95, 204.5, 205.7, 206.3, 208.5, 212], [0, 0, 1.15, 1.10, .62, .66, 1.9, 3.2]); dn = float(t < up)
    def nf(m, y, j): return 3-3*sm(m0-.22, m0+.12, m+j*.7)*sm(m1+.6, m1-.3, m+j)
    def gain(m, y, z): return .75+.35*np.sin(m*2.2-t*1.2)*0+.30*np.exp(-((y-.2)/1.2)**2)
    p, q = cam_keys(t, [[200.4, .55, -3.6, 1.55, 0, .6, .85], [203, .42, -3.0, 1.30, 0, .8, .95], [206, .1, -3.2, 1.25, 0, 1.0, 1.1], [212.4, -.15, -3.9, 1.75, 0, 1.5, 1.0]]); canyon(t, st, p, nf, gain=gain, hot=.6*dn); G['needle'].location = (0, 0, li)
    for l in G['lc']: l.data.energy = 1.0*dn
    G['g'].data.energy = 60+90*f1(201, 204, t)
    if dn: n = 900; f = np.mod(FA[:n]*5+t*1.3, 1); sx = np.where(FL[:n, 0] < .5, -1, 1); z0 = .3+.6*FL[:n, 1]; curl(np.stack([sx*(.1+z0*.8)-sx*f*.5*(FL[:n, 2]-.3), -.04-2.6*f*(.4+FL[:n, 2]), z0+f*1.0-.7*f*f], 1), FS[:n]*.8, ASH*1.1*FT[:n][:, None], tuple(b[:n] for b in FB), np.full(n, t))
    flakes(t, 450, (-2.2, -3.4, .4), (2.2, 7, 3.4), p, .1, .9, .5); return cam(p, q, 30, 3.6, (0, -.1, .8), exp=.25)

def sofa_setup(): floor_setup(); room_lights(0.)
def sleeve_setup(): room_lights(0.)
def today_setup(): floor_setup(); room_lights(.8)
def hope_setup(): plate_setup(); lights(('AREA', (3, 3, 4), (0, 0, 0), 60, (.6, .74, 1), 2)); world()
def can_setup(): world((.012, .010, .012), .5); lights(('AREA', (0, 9, 6.5), (0, 0, 1.5), 300, (1, .60, .25), 2.5))
SHOTS = [(0, table_setup, s_open), (32.24, sofa_setup, s_sofa), (46.55, sofa_setup, s_web), (60.72, can_setup, s_canyon), (72.96, hope_setup, s_hope), (75.84, sofa_setup, s_strings), (91.9, bud_setup, s_bud), (110.35, sofa_setup, s_joy), (118.4, win_setup, s_window), (133.04, today_setup, s_sweep), (147.2, None, None), (157.2, plain_setup, s_plain), (170.4, weave_setup, s_weave), (177.1, hope_setup, s_worn), (183., today_setup, s_wait), (192.3, sleeve_setup, s_sleeve), (195.5, hope_setup, s_year), (200.4, last_setup, s_last), (212.4, lambda: table_setup(True), s_dawn), (999, None, None)]
if __name__ == '__main__':
    frames = [int(x) for x in A.list.split(',')] if A.list else range(A.f0, A.f1, A.step); os.makedirs(A.out, exist_ok=True); cur = -1; KEEP = set(); camo = None
    for fr in frames:
        out = os.path.join(A.out, '%04d.png' % fr)
        if os.path.exists(out): continue
        t = fr/24.; i = next(j for j in range(len(SHOTS)-1) if SHOTS[j][0]-.011 <= t < SHOTS[j+1][0]-.011); t0 = time.time()
        try:
            if SHOTS[i][1] is None:                    # shot 8 is already rendered
                im = D.images.load(os.path.join(HERE, 'frames', 'needle_1920x1080', '%04d.png') % min(239, max(0, fr-3533))); im.scale(S.render.resolution_x, S.render.resolution_y); im.filepath_raw = out; im.file_format = 'PNG'; im.save(); D.images.remove(im); continue
            if i != cur:
                for o in list(D.objects): D.objects.remove(o)
                for b in (D.collections, D.hair_curves, D.meshes, D.lights, D.cameras, D.curves):
                    for x in list(b): b.remove(x)
                G.clear(); SHOTS[i][1](); camo = common.camera((0, -3, 1), (0, 0, 0)); KEEP = set(D.objects); cur = i
            for o in list(D.objects):
                if o not in KEEP: D.objects.remove(o)
            for b in (D.hair_curves, D.meshes):
                for x in list(b):
                    if not x.users: b.remove(x)
            c = SHOTS[i][2](t); common.aim(camo, c['p'], c['q'], c['focus'], c['roll']); camo.data.lens = c['lens']; camo.data.dof.aperture_fstop = c['f']; S.view_settings.exposure = c['exp']; t1 = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, SHOTS[i][2].__name__, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
        except Exception: print('ERROR', fr, traceback.format_exc()[-700:].replace('\n', ' | '), flush=True); cur = -1
