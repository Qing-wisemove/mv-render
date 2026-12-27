# -*- coding: utf-8 -*-
"""Shot 8, 10 s, song 147.2-157.2. Fly against the snow to its source; the stylus plays the same stretch of groove three times.
blender -b -P needle_take.py -- --out DIR --f0 0 --f1 240 --step 3 --res 1920x1080 --spp 64"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, argparse, numpy as np
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--f0', type=int, default=0); ap.add_argument('--f1', type=int, default=240); ap.add_argument('--step', type=int, default=1); ap.add_argument('--list'); ap.add_argument('--res', default='640x360'); ap.add_argument('--spp', type=int, default=16); A = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
S = common.setup(*map(int, A.res.split('x')), A.spp); S.render.use_persistent_data = False; D = bpy.data; sm = e.smooth
ml, mv = e.line_mat(), e.vinyl('wall', .42, .004); mv.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .10; W = dict(np.load(os.path.join(e.HERE, 'wave.npz')))
for k_ in W: _n = {'lo': 61, 'mid': 27, 'hi': 9}[k_[1:]]; _h = np.hanning(_n+2); W[k_] = np.convolve(np.pad(W[k_], _n//2+1, 'edge'), _h/_h.sum(), 'valid')[:6000]     # round the steps, keep the voice
def wv(k, y, s): i = np.mod(y*s, 5998); a = i.astype(int); f = i-a; return W[k][a]*(1-f)+W[k][a+1]*f

# ---------- time ----------
T1, T2, T3, T4, TE = 4.71, 5.64, 7.05, 8.46, 9.39               # drum hits: lift, land, lift, land
SP = 2.6; S1 = SP*T1; R1 = 3.6; B2 = S1-R1; S2 = B2+SP*(T3-T2)
def scroll(t):
    if t < T1: return SP*t
    if t < T2: return S1-R1*float(sm(T1+.06, T2-.04, t))
    if t < T3: return B2+SP*(t-T2)
    if t < T4: return S2-(S2-B2)*float(sm(T3+.06, 7.90, t))
    return B2+SP*(t-T4)
def ip(t, ks, vs):                                     # monotone cubic through keys
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); h = np.diff(ks); d = np.diff(vs)/h; m = np.concatenate([[d[0]], np.where(d[:-1]*d[1:] > 0, 2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12), 0), [d[-1]]]); t = min(max(t, ks[0]), ks[-1]); i = min(np.searchsorted(ks, t, 'right')-1, len(h)-1); x = (t-ks[i])/h[i]
    return float(vs[i]*(1+2*x)*(1-x)**2+m[i]*h[i]*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+m[i+1]*h[i]*x*x*(x-1))
def lift(t):
    if T1 <= t < T2: return ip(t, [T1, 5.02, 5.36, T2], [0, 1.15, 1.10, 0])
    if T3 <= t < T4: return ip(t, [T3, 7.36, 7.84, 7.98, 8.24, 8.34, T4], [0, 1.05, .20, .16, .52, .50, 0])+(.012*math.sin(t*41) if 7.8 < t < 8.05 else 0)
    return 0.
def down(t): return float(t < T1 or T2 <= t < T3 or t >= T4)
def soft(t): return float(np.mean([down(t-x) for x in np.linspace(0, .10, 6)]))
def lap(t): return 0 if t < T2 else 1 if t < T4 else 2
def since(t): return min([t-h for h in (T2, T4) if t >= h] or [9.])
def bend(y): y = np.asarray(y, float); return .55*np.sin(y*.16+.4)*sm(2, 16, y)+1.15*np.sin((y+6)*.30)*sm(-6.5, -15, y)

# ---------- the groove ----------
NV, NL = 74, 60; VV = np.concatenate([np.linspace(0, 1, NV), np.ones(NL)]); UU = np.concatenate([np.zeros(NV), np.linspace(.012, 1, NL)**1.35]); LN = np.arange(NV+NL)
LV = [0, 1, 2, 3]
def wall(sd, t, cy):
    st = scroll(t); play = soft(t); HL = np.random.default_rng(11+sd).permutation(NV+NL)/(NV+NL)
    for a, b, ds, w0 in ((-.7, 8, .011, 1), (8, 18, .022, 2), (18, 50, .066, 6)):
        q = ds*8; m0 = math.floor((cy+a+st)/q)*q; m1 = math.floor((cy+b+st)/q)*q; mm = m0+np.arange(int(round((m1-m0)/ds))+1)*ds; m, v = np.meshgrid(mm, VV); u = UU[:, None]; y = m-st; L = np.broadcast_to(LN[:, None], m.shape); k = 'v' if sd < 0 else 'o'; z0 = 2.7*v**1.05
        jag = ((e.noise(np.stack([m*1.2, z0*2.2, m*0+sd+5], -1), 1.)-.5)*.55+(e.noise(np.stack([m*0, z0*14, m*0+sd+5], -1), 1.)-.5)*.35)*np.clip(np.abs(z0-.62)*1.6, .12, 1)
        # n: how often this bit of groove has been played. When the arm lifts, the loss runs on to the horizon; when it lands, it runs back to us
        run_out = lambda t0, t1: 60*max(0., (t-t0)/(t1-t0))**2.2; past = lambda end, w=.12: 1-sm(-w, w, m-end+jag); beg = lambda t0: sm(-.45, .10, m-B2+14*(t-t0)+jag)
        n = past(st) if t < T1 else past(S1+run_out(T1, T2-.1), .12+.5*(t-T1))
        if t >= T2: n = n+(past(st) if t < T3 else past(S2+run_out(T3, 8.0), .12+.5*(t-T3)))*beg(T2)
        if t >= T4: n = n+past(st+(60*max(0., (t-TE)/.62)**1.8 if t > TE else 0))*beg(T4)
        H = np.interp(n, LV, [1, .74, .50, .30]); amp = np.interp(n, LV, [1, .55, .24, .02]); z = z0*H
        d = .34*wv(k+'lo', m+7, 150)+.15*wv(k+'mid', m+7, 150)*(.4+.6*v)+.018*wv(k+'hi', m+7, 150); d = d*amp*sm(-.05, .30, v)
        x = sd*(.10+z*.86+.077*z**2+u*7.5)+d*(1-.8*u)+bend(y); z = z+u*(.10+.5*amp*np.abs(wv(k+'lo', m*.8+L*.9, 150)))*(u > 0); P = np.stack([x, y, z], -1); e.grid('w', P-np.stack([-np.ones(m.shape)*sd*.010*(u == 0), y*0, .010*(u > 0)*np.ones(m.shape)], -1), mv)
        q_ = np.stack([m*.8, L*.37, m*0+sd+5], -1); run = (.5+.5*np.sin(m*1.7+L*2.399))**6; loud = np.abs(wv(k+'mid', m+7, 150)); far = np.clip(y-cy-4.6, 0, 60); fog = np.exp(-far*.045)
        own = HL[:, None]*.78+.22*e.noise(np.stack([m*.7, L*.61, m*0+sd+9], -1), 1.); g_ = sm(-.03, .03, np.interp(n, LV, [1.1, .50, .20, -.1])-own)     # which lines still carry her voice
        lit = np.where(y > 0, .45+.55*play, .10+.30*play*np.exp(np.clip(y, -9, 0)/.25)+.42*(1-play)); hot = play*[1, .75, .5][lap(t)]*(1-.8*float(sm(TE, TE+.4, t)))*np.exp(-np.clip(y-.05, 0, 9)/.30)*np.exp(-((z-.62)/.42)**2)*(y+jag > -.05)
        g = ((.34+2.3*run+.6*loud)*fog*lit)[..., None]*(GOLD+(HOT-GOLD)*run[..., None])+hot[..., None]*np.array([4.2, 2.4, .9])
        a_ = ((.10+.62*e.noise(q_, 6.)**2)*(.35+.65*np.exp(-far*.03))*(.8+.35*n))[..., None]*ASH; c = g*g_[..., None]+a_*(1-g_[..., None]); keep = (g_ > .5) | (e.noise(q_, 4.)*.5+e.noise(q_, 15.)*.5 < .50+.035*n)
        rad = (.0042*(.8+.5*run)*g_+.0036*(1-g_))*(1+.035*far)*(1-.25*u); near = np.hypot(np.hypot(x-CAM[0], y-CAM[1]), z-CAM[2]); keep = keep & (near > .30); e.rows('wl', P, rad, c, keep, ml)

# ---------- shavings, every one keeps its own life ----------
R = np.random.default_rng(21); B = []; RATE = 5200
for a, b, w in ((-3.4, T1, 1.), (T2, T3, .62), (T4, TE+.15, .34)): B.append(a+(b-a)*R.random(int(RATE*w*(b-a))))
B = np.concatenate(B); NB = len(B); burst = np.concatenate([h+R.random(900)*.05 for h in (T2, T4)]); B = np.concatenate([B, burst]); N = len(B)
sd = R.choice([-1, 1], N); z0 = R.uniform(.30, .95, N); v0 = np.stack([-sd*R.uniform(-.3, .8, N)+R.normal(0, .22, N), -R.uniform(1.8, 7.2, N), R.uniform(.2, 2.3, N)], 1); v0[NB:] *= 1.45; SZ = R.uniform(.0035, .011, N); TONE = R.uniform(.4, 1.5, N); LIFE = R.uniform(1.6, 3.4, N)
def basis(n, r): a = r.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(0, 1, (n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; return a, b, np.cross(a, b), r.uniform(.8, 3., n), r.uniform(-7, 7, n), r.uniform(.05, .5, n)
BS = basis(N, R); NA = 7000; AM = R.random((NA, 3)); AB = basis(NA, R); AS = R.uniform(.0035, .010, NA); AT = R.uniform(.4, 1.5, NA); AV = R.uniform(.8, 2.6, NA)
def curl(P, V, sz, col, bs, spin, k=7):
    a, b, c, tn, w, h = bs; q = np.linspace(-.5, .5, k)[None, :, None]; th = q*tn[:, None, None]+(w*spin)[:, None, None]; s = sz[:, None, None]; X = P[:, None]+s*(b[:, None]*np.cos(th)+c[:, None]*np.sin(th)+a[:, None]*q*h[:, None, None])+V[:, None]*q*.012      # half-shutter streak
    e.curves('chip', X, np.broadcast_to((sz*.20)[:, None], (len(P), k)), np.broadcast_to(col[:, None], (len(P), k, 3)), ml)
def seen(P, cam):
    x = np.abs(P[:, 0]-bend(P[:, 1])); d = np.linalg.norm(P-cam, axis=1); return (d > .55) & (P[:, 2] > .05) & (P[:, 1] > cam[1]-.3) & ((x < .12+P[:, 2]*.93) | (P[:, 2] > 2.1))
def snow(t, cam, vcam):
    age = t-B; q = (age >= 0) & (age < LIFE); g = age[q][:, None]; v = v0[q]; dr = .55; tr = (1-np.exp(-dr*g))/dr; p = np.stack([sd[q]*(.10+z0[q]*.80), np.full(q.sum(), -.04), z0[q]], 1)+v*tr; a = g[:, 0]; ph = z0[q]*9
    p[:, 2] += -.42*np.minimum(a, 1.2)**2-.25*np.clip(a-1.2, 0, 9); p[:, 0] += np.sin(a*7+ph)*.16*np.minimum(a, 1)+bend(p[:, 1]); p[:, 2] += np.cos(a*6+ph)*.12*np.minimum(a, 1); V = v*np.exp(-dr*g)-vcam
    f = np.exp(-a/.13)[:, None]; fade = np.clip((LIFE[q]-a)/.4, 0, 1); col = f*np.array([5., 2.5, .75])+(1-f)*ASH*TONE[q][:, None]; sz = SZ[q]*(1+f[:, 0])*fade; o = seen(p, cam); curl(p[o], V[o], sz[o], col[o], tuple(b[q][o] for b in BS), age[q][o])
    # snow already in the air along the way
    lv = ip(t, [0, T1, T2, T3, T4, 10], [1, 1, .72, .62, .40, .30]); y = np.mod(AM[:, 1]*28-AV*t, 28)-28.; zz = .15+2.9*np.mod(AM[:, 2]-.05*t, 1); p = np.stack([bend(y)+(AM[:, 0]*2-1)*1.9+.12*np.sin(t*1.3+AM[:, 2]*40), y, zz], 1); f = np.exp(y/2.2)[:, None]; col = f*np.array([1.9, 1.0, .33])+(1-f)*ASH*AT[:, None]; V = np.stack([y*0, -AV, y*0], 1)-vcam; o = seen(p, cam) & (AM[:, 0]*997 % 1 < lv) & (y > -27.5); curl(p[o], V[o], AS[o], col[o], tuple(b[o] for b in AB), np.full(o.sum(), t))
NR = 46; RR = np.random.default_rng(5); RB = [(RR.uniform(.32, 1.), RR.uniform(.25, .9), RR.uniform(9, 20), RR.uniform(.02, .055), RR.uniform(.2, .75), RR.uniform(0, 6)) for _ in range(NR)]
def ribbons(t):
    g = soft(t)*[1, .7, .45][lap(t)]*(1-float(sm(TE, TE+.4, t)))
    if g < .05: return
    k = 90; q = np.linspace(0, 1, k); X = []
    for i, (z_, l, w, rr, up, ph) in enumerate(RB):
        s = 1 if i % 2 else -1; l = l*g*(.75+.25*math.sin(t*9+ph)); rd = rr*q**.6; X.append(np.stack([s*(.10+z_*.80)-s*q*l*.35+rd*np.cos(q*w-t*16+ph), -.03-q*l*.8+rd*.4*np.sin(q*w-t*16+ph), z_+q*l*up+rd*np.sin(q*w-t*16+ph)], 1))
    c = np.exp(-q/.45)[None, :, None]*np.array([4.5, 2.4, .8])+ASH*.4; e.curves('rib', np.array(X), np.broadcast_to(.0032*(1-.6*q), (NR, k)), np.broadcast_to(c, (NR, k, 3)), ml)

# ---------- what stays ----------
n, m = 160, 220; a = np.linspace(0, math.tau, n); t_ = np.linspace(0, 1, m)**1.6; z = .13+t_*6.2; rr = .17*np.sqrt(np.clip(1-(1-np.clip((z-.13)/.17, 0, 1))**2, 0, 1))+np.clip(z-.22, 0, .6)*.80+np.clip(z-.82, 0, 9)*.20; kr = np.hanning(41); kr /= kr.sum(); rr[24:] = np.convolve(np.pad(rr, 20, 'edge'), kr, 'valid')[24:]
AA, RQ = np.meshgrid(a, rr); ZZ = np.broadcast_to(z[:, None], AA.shape); sh = .42+.38*sm(.5, 2.0, ZZ); g = D.materials.new('diamond'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .62, .66, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .33; needle = e.grid('stylus', np.stack([RQ*np.cos(AA), .02+RQ*np.sin(AA)*sh, ZZ], -1), g)
LC = [e.light('POINT', (s*.46, -.16, .60), (0, 0, 0), 5, (1, .56, .2), .05) for s in (-1, 1)]; LG = e.light('AREA', (0, 9, 6.5), (0, 0, 1.5), 300, (1, .60, .25), 2.5); LM = e.light('AREA', (-2.5, -4.5, 5), (0, 0, 1), 90, (.55, .70, 1), 2)
for l in LC+[LG, LM]: l.visible_glossy = False
only = D.collections.new('needle_only'); only.objects.link(needle)
LN2 = [e.light('AREA', (s*3.4, -1.2, 3.0), (0, 0, 1.6), 1, (1, .66, .34) if s > 0 else (.60, .74, 1), 2.4) for s in (-1, 1)]
for l in LN2: l.light_linking.receiver_collection = only
e.world((.010, .012, .020), .5); cam = common.camera((0, -5, 1.5), (0, 0, 1), 30, 3.2, (0, -.1, .8)); e.bloom(.28, .55, 1.4); S.cycles.max_bounces = 8; S.view_settings.look = 'AgX - High Contrast'; S.view_settings.exposure = .25; KEEP = set(S.objects)
#        t     x (from the bend)  y     z      target x, y, z (y relative while flying)
K = np.array([[0, .15, -24., 1.10, .0, -18.5, 1.30], [.8, -.25, -18.2, 1.20, .1, -12., 1.25], [1.7, -.10, -10.6, 1.45, .05, -4., 1.20], [2.6, -.50, -5.0, 1.62, .10, 1.0, 1.10], [T1, -.36, -3.75, 1.32, .06, .5, .92], [5.2, -.12, -4.05, 1.12, .03, .4, 1.28], [T2, .15, -3.9, 1.12, .02, .4, 1.00], [T3, .60, -3.30, 1.20, 0, .4, .80], [7.85, .50, -2.75, .98, 0, .2, .74], [T4, .46, -2.70, .98, 0, .2, .70], [9.2, .30, -4.2, 1.75, 0, .8, .62], [10., .12, -6.3, 2.75, 0, 1.6, .50]])
def eye(t):
    v = [ip(t, K[:, 0], K[:, i]) for i in range(1, 7)]; p = np.array([v[0]+float(bend(v[1])), v[1], v[2]]); q = np.array([v[3]+float(bend(v[4])), v[4], v[5]]); s = since(t); k = .030*math.exp(-s*7)*(s < 2)+.003*soft(t)*(t > 2); p = p+k*np.array([math.sin(t*83), 0, math.cos(t*97)]); return p, q
frames = [int(x) for x in A.list.split(',')] if A.list else range(A.f0, A.f1, A.step); os.makedirs(A.out, exist_ok=True)
for fr in frames:
    out = os.path.join(A.out, '%04d.png' % fr)
    if os.path.exists(out): continue
    t0 = time.time(); t = fr/24.
    for o in list(S.objects):
        if o not in KEEP: D.objects.remove(o)
    for c in list(D.hair_curves): D.hair_curves.remove(c)
    for c in list(D.meshes):
        if not c.users: D.meshes.remove(c)
    CAM, tg = eye(t); vc = (eye(t+.01)[0]-eye(t-.01)[0])/.02 if fr else np.array([0, 7., 0]); wall(-1, t, CAM[1]); wall(1, t, CAM[1]); snow(t, CAM, vc); ribbons(t)
    li = lift(t); dn = soft(t); needle.location = (.004*math.sin(t*131)*dn, 0, li)
    for l in LC: l.data.energy = 5*dn*(1-.85*float(sm(TE, TE+.4, t)))*[1, .7, .45][lap(t)]*(1+.18*math.sin(t*61)); l.data.energy += .001
    kn = ip(t, [0, 1.4, 3.0, TE, 10], [.12, .16, 1, 1, .8]); LN2[0].data.energy = 75*kn; LN2[1].data.energy = 130*kn*(1-.7*float(sm(TE, TE+.5, t)))
    LG.data.energy = ip(t, [0, T1, T2, T3, T4, TE, 9.8], [300, 300, 190, 190, 100, 100, 8]); fd = ip(t, [0, 1.7, 2.6], [5., 6.5, float(np.linalg.norm(eye(2.6)[0]-[0, -.1, .8]))]) if t < 2.6 else float(np.linalg.norm(CAM-[0, -.1, .8]))
    roll = ip(t, [0, .8, 1.7, 2.6, T1, 10], [.10, -.09, .06, 0, 0, 0]); common.aim(cam, CAM, tg, None, roll); cam.data.dof.focus_distance = fd; t1 = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
