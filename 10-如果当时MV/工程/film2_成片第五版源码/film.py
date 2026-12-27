"""film.py : 《一把伞》 shot by shot. python film2/film.py OUT.jpg t t .. W H N  |  OUT.mkv T0 T1 W H N   (89.2-117.2 s are in hero.py)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *; import sets as G
def Q(s, name, build, pal, eye, at, **k):
    M, I = s.set(name, build); d = dict(pal=pal, eye=np.asarray(eye, float), at=np.asarray(at, float), things=[(v, m, I4, True) for v, m in M], inst=list(I), umbs=[]); add = k.pop('add', []); d['things'] += add; d.update(k); return d
def K(t, *a): v = key(t, *a); return float(v[0]) if len(v) == 1 else v
hand = lambda t, k=1.: k*np.array([.012*math.sin(t*.83)+.005*math.sin(t*2.1), .008*math.sin(t*1.13)+.003*math.sin(t*2.7), .010*math.sin(t*.61)])
gust = lambda t: .5*math.sin(t*.9+.6)*math.sin(t*.37+1.)+.3*math.sin(t*2.3)
def face(hub, eye): return math.atan2(eye[0]-hub[0], eye[2]-hub[2])
def shade(hub, eye, tilt=.62, t=0., **k): return umb(np.asarray(hub, float)+[.012*gust(t), .008*math.sin(t*1.7), 0], tilt+.035*gust(t), face(hub, eye)*k.pop('turn', .85), .03*gust(t+2), **k)
def over(p, eye, t, f=.42, h=1.70, tilt=1.0, turn=1., **k):
    """held against the wind between us and whoever is under it"""
    p = np.asarray(p, float); d = nz(np.array([eye[0]-p[0], 0, eye[2]-p[2]])); return umb(p+d*f+[.010*gust(t), h+.008*math.sin(t*1.7), 0], tilt+.03*gust(t), math.atan2(d[0], d[2])*turn, .03*gust(t+2), **k)
def walk(t, *P, y=0.):
    """(time, x, z) rows -> place, heading, phase, or phase None while standing"""
    T = [(p[0], (p[1], p[2])) for p in P]; a, b = key(t-.04, *T), key(t+.04, *T); p = key(t, *T); v = (b-a)/.08; sp = float(np.hypot(*v)); d = 0.; u = np.linspace(P[0][0], max(min(t, P[-1][0]), P[0][0]+1e-3), 60); X = np.array([key(x, *T) for x in u]); d = float(np.hypot(*np.diff(X, axis=0).T).sum()); return V3(p[0], y, p[1]), math.atan2(v[0], v[1]) if sp > .05 else None, d/.46 if sp > .06 else None, sp
SEAMS = [(.31, .02, .7, .075), (-.42, .20, .2, .060), (.12, -.52, 1.1, .070), (-.25, -.38, .5, .055), (.55, -.30, .9, .060), (-.62, -.12, .3, .050), (.05, .50, .4, .066)]
# ------------------------------------------------------------------ 0 - 13.2   the pavilion on the lake
def sampan(s, p, ry, rz=0.): 
    if 'samp' not in s.set_: q = Sn_boat(); s.set_['samp'] = [(s.mesh(V), m) for V, m in q]
    return [(v, m, place(p, ry, rz), True) for v, m in s.set_['samp']]
def Sn_boat(): import snow; b = snow.boat(); return [(b[0][0], 9), (b[1][0], 1)]
def s01(s, t):
    eye = K(t, (0, (-1.05, 4.62, -2.55)), (2.2, (-.98, 4.40, -2.45)), (4.6, (-.62, 2.95, -.9)), (7.2, (-.34, 2.42, .30)), (10.2, (-.62, 2.30, -1.1)), (13.4, (-1.35, 2.02, -3.2)))+hand(t); at = K(t, (0, (.30, 4.10, -3.95)), (2.2, (.10, 4.02, -4.1)), (4.6, (-.10, 3.60, -9)), (7.2, (-.10, 3.70, -10)), (10.2, (-.60, 3.05, -10)), (13.4, (-1.75, 1.90, -11))); bx = -4.7+.42*(t-5); bz = -20.5; B = V3(bx, -.02+.015*math.sin(t*1.3), bz); ry = .12-.5*sm(11.5, 14.5, t); hub = B+[.42, 1.66, .06]; p = B+[.35, .14, 0]
    return Q(s, 'ting_w', G.ting('winter'), 'winter', eye, at, fov=K(t, (0, .50), (4.6, .64), (7.2, .70), (13.3, .66)), focus=K(t, (0, (0, 4.02, -3.8)), (2.2, (0, 4.02, -3.8)), (4.8, (0, 2.5, -12)), (13, (0, 2., -18))), ap=K(t, (0, .010), (4.6, .006), (7, .004)), add=sampan(s, B, ry)+s.person(0, p, 1.5), umbs=[shade(hub, eye, .60, t)], snow=1., water=dict(wl=(-31., 7.), zr=-30., rk=.5), sc=(1., 1.6, -5.), sr=9.5, fade=sm(0, 1.4, t), sub=[dict(a=6.3, x=.10, y=.40, h=.36, light=0, bed=.25), dict(a=8.6, x=.075, y=.44, h=.11, light=0, bed=.2)][:1 if t < 8.7 else 2], dry=(.4, 4.6, -7.2, -3.4), dryY=4.2)
# ------------------------------------------------------------------ 13.2 - 38.4   the first rain
def floorcar(seed, x0, x1, z0, z1, y, n, holes=None, cond=None, soft=0.):
    def make():
        r = np.random.default_rng(seed); X, Z = r.uniform(x0, x1, n), r.uniform(z0, z1, n); c = .5+.5*np.sin(X*2.3+1.1*np.sin(Z*1.9))*np.sin(Z*2.9+X); ok = r.random(n) < .25+.75*c
        if holes is not None: ok &= ~holes(X, Z)
        if soft: e = np.minimum(np.minimum(X-x0, x1-X), np.minimum(Z-z0, z1-Z))/soft+.45*np.sin(X*1.7+2*np.sin(Z*1.3))*np.sin(X*.8-Z*2.1); ok &= r.random(n) < np.clip(e, 0, 1)**1.5
        if cond is not None: ok &= cond(X, Z)
        X, Z = X[ok], Z[ok]; m = len(X); return np.stack([X, np.full(m, y)+.004*r.random(m), Z], 1), nz(np.stack([r.normal(0, .16, m), np.ones(m), r.normal(0, .16, m)], 1)), .95
    return make
PETAL_A = floorcar(3, -8, 7, -3.35, 1.2, .906, 26000)
def spring(s, t, eye, at, **k): d = dict(tint=(.98, .80, .83), tintk=.62, water=dict(wl=(-31., 7.), zr=-30., rk=.4), sc=(1.2, 1.6, -3.6), sr=8.5, dry=(.5, 4.6, -7.2, -3.35), dryY=4.2, falls=[('haitang', .62, 1.)], carpets=[('fa', PETAL_A, 'haitang', .75)]); d.update(k); return Q(s, 'ting_s', G.ting('spring'), k.pop('pal', 'spring') if 'pal' in k else 'spring', eye, at, **{a: b for a, b in d.items() if a != 'pal'})
def s02(s, t):
    """she steps out, stops, comes half a step back; the paper stops over the tips of his shoes"""
    eye = K(t, (13.2, (-2.1, 2.15, .75)), (16.4, (-.75, 1.62, -.55)), (18.7, (1.75, 1.22, -1.35)), (20.8, (2.78, 1.08, -2.72)), (23.2, (2.05, 1.40, -1.25)), (25.9, (.35, 1.95, -.25)))+hand(t); at = K(t, (13.2, (2.1, 1.75, -3.6)), (16.4, (1.85, 1.62, -3.5)), (18.7, (1.95, 1.16, -3.7)), (20.8, (2.16, .97, -4.4)), (23.2, (2.05, 1.42, -3.6)), (25.9, (2.05, 1.62, -3.6))); a, ya, pa, _ = walk(t, (13.1, 4.7, -2.15), (16.6, 1.50, -2.72), (17.2, 1.50, -2.72), (18.5, 1.74, -3.20), (30, 1.74, -3.20), y=.9); b, yb, pb, _ = walk(t, (13, 2.22, -4.42), (21.9, 2.22, -4.42), (23.4, 2.36, -3.52), (30, 2.36, -3.52), y=.9); go = sm(19.6, 22.0, t); hub = lerp(a, (a+V3(2.36, .9, -3.52))/2, go)
    return spring(s, t, eye, at, fov=K(t, (13.2, .58), (18.9, .54), (25.9, .58)), focus=K(t, (13.2, (3.4, 1.4, -2.4)), (16.4, (1.55, 1.2, -2.8)), (18.9, (1.9, 1., -3.7)), (20.9, (2.2, .95, -4.3)), (23.2, (2., 1.3, -3.4))), ap=.006, add=s.person(1, a, ya if ya is not None else (-1.3+1.8*sm(16.6, 17.3, t)), pa)+s.person(0, b, yb if yb is not None else -.25, pb), umbs=[over(hub, eye, t, f=.42+.20*go)], sub=[dict(a=13.33, x=.055, y=.40, h=.50, light=1), dict(a=19.2, x=.055, y=.36, h=.54, light=1)])
ZA, ZB_ = -1.95, -1.35
def trail(X, Z):
    """two rows of prints that start apart and end side by side"""
    out = np.zeros(len(X), bool)
    for w, sg in ((0, 1), (1, -1)):
        for i in range(34):
            x = -4.6+.27*i; z = -1.62+sg*(.17+.42*(1-sm(-3.4, -.4, x)))+(.075 if i % 2 else -.075); q = ((X-x)/.15)**2+((Z-z)/.062)**2; out |= q < 1
    return out
FULL_B = floorcar(5, -6.2, 5.6, -3.45, 1.2, .906, 230000, soft=1.1); PRINT_B = floorcar(5, -6.2, 5.6, -3.45, 1.2, .906, 230000, trail, soft=1.1)
def s03(s, t):
    x = K(t, (25.8, -2.9), (32.5, 2.2)); g = .17+.42*(1-sm(-3.4, -.4, x)); a = V3(x+.05, .9, -1.62-g); b = V3(x-.05, .9, -1.62+g); ph = (x+5)/.46; hub = V3(x+.02, 2.52, -1.62+.10*(1-sm(-2.4, -.2, x))); eye = V3(x-.75+.45*sm(25.8, 32.4, t), 7.6-1.5*sm(25.8, 32.4, t), -1.05)+hand(t); cut = x-.02
    return spring(s, t, eye, (x-.35, .9, -1.45), up=(.10, 0, -1), fov=.60, focus=(x, 1.6, -1.6), ap=.012, add=s.person(1, a, 1.571, ph, top=False)+s.person(0, b, 1.571, ph+.5, top=False), umbs=[umb(hub, .10+.03*gust(t), 1.2, 0, .35*math.sin(t*.5))], carpets=[('fb', FULL_B, 'haitang', 1., (-1., 0., 0., -cut)), ('fp', PRINT_B, 'haitang', 1., (1., 0., 0., cut))], falls=[('haitang', .5, 1.)], sub=[dict(a=25.9, x=.86, y=.36, h=.50, light=1)])
def s04(s, t):
    """he is quite clean. behind the post, flowers keep dropping"""
    x = K(t, (32.4, 2.75), (36.6, .62), (38.5, .30)); eye = V3(x, 1.62, -1.35)+hand(t); at = V3(1.62+.10*(x-1), 1.45, -5.3); a, b = V3(1.36, .9, -5.45), V3(1.93, .9, -5.35); hub = V3(1.95, 2.44, -5.18)
    def make(): r = np.random.default_rng(9); n = 520; tb = r.uniform(31.6, 38.6, n); P = np.stack([r.uniform(.98, 1.42, n), r.uniform(2.05, 2.35, n), r.uniform(-5.5, -4.9, n)], 1); D = np.stack([r.normal(-.12, .16, n), r.uniform(-.2, .1, n), r.normal(.05, .12, n)], 1); return np.column_stack([P, D, r.random((n, 4)), tb])
    return spring(s, t, eye, at, fov=.60, focus=(1.8, 1.4, -5.2), ap=.010, add=s.person(1, a, -.15)+s.person(0, b, .1), umbs=[over((a+b)/2, eye, t)], dry=(1.62, 4.7, -7.4, -3.3), bursts=[('post', make, 'haitang', 1.)], falls=[('haitang', .55, 1.)], sub=[dict(a=32.4, x=.87, y=.38, h=.48, light=1)])
# ------------------------------------------------------------------ 38.4 - 51.1   summer, the old stones
def pal_(name, **k): d = dict(PAL[name]); d.update({a: np.array(b, float) if isinstance(b, tuple) else b for a, b in k.items()}); return d
SUM = pal_('summer', sun=(.50, .27, .80), skyE=(1.55, 1.75, 1.62), sunE=(4.2, 3.7, 2.7), upC=(.66, .76, .66), dnC=(.34, .36, .26), expo=1.18, sprd=.06); AUT = pal_('autumn', sun=(-.52, .34, .78))
CAR_L = floorcar(7, -14, 14, 1.2, 5.5, .0, 2600)
def lang(s, season, pal, eye, at, **k): d = dict(sc=(at[0], 1.2, -.4), sr=8.6, dry=(-40., 40., -3., 1.45), dryY=3.4, wet=.3); d.update(k); d['add'] = G.steles(s)+d.get('add', []); return Q(s, 'lang_'+season, G.lang(season), pal, eye, at, **d)
def s05(s, t):
    a, ya, pa, _ = walk(t, (38.3, -6.2, -1.02), (40.6, -4.55, -1.02), (41.3, -4.55, -1.02), (42.7, -3.05, -1.02), (43.2, -3.05, -1.02), (44.3, -4.05, -1.02), y=.15); b, yb, pb, _ = walk(t, (38.3, -6.75, -.72), (40.8, -5.12, -.72), (46, -5.12, -.72), y=.15); c = K(t, (38.4, -7.0), (41., -5.0), (42.8, -3.0), (43.2, -3.05), (44.4, -4.35)); eye = V3(c-.35, 1.22, 2.75)+hand(t); at = V3(c-.05, 1.14, -1.2); hub = lerp((a+b)/2, a, sm(41.2, 41.9, t)*(1-sm(43.1, 44.1, t))); back = 43.2 < t; ya = 1.571 if ya is None or back else ya; ph = pa if not back or pa is None else -pa
    return lang(s, 'summer', SUM, eye, at, fov=.56, focus=(c, 1., -.8), ap=.009, add=s.person(1, a, ya, ph)+s.person(0, b, 1.571 if yb is None else yb, pb), umbs=[over(hub, eye, t)], falls=[('lotus', .16, .8)], carpets=[('cl', CAR_L, 'lotus', .8)], sub=[dict(a=38.5, x=.055, y=.36, h=.50, light=1)])
def s06(s, t):
    """red light sliding over cut letters"""
    u = sm(44.2, 47.7, t); x = -1.25+1.75*(t-44.2)/3.4; eye = V3(-.95+.30*u, 1.62-.20*u, -.75)+hand(t, .6); at = V3(-.05+.12*u, 1.28-.14*u, -2.2); hub = V3(x, 1.28, -2.18)+nz(SUM['sun'])*2.75
    return lang(s, 'summer', SUM, eye, at, fov=.62, focus=(.05, 1.2, -2.2), ap=.004, umbs=[umb(hub, 1.22, .55+.1*gust(t), .10, .1*t)], sub=[dict(a=44.3, x=.055, y=.36, h=.50, light=1)])
def s07(s, t):
    """now he goes on, and she will not move"""
    a = V3(-2.55, .15, -.98); b, yb, pb, _ = walk(t, (47.5, -3.02, -.62), (49.3, -1.05, -.62), (49.9, -1.05, -.62), (51.2, -1.9, -.62), y=.15); bk = t > 49.9; eye = V3(-.85, .60, 1.65)+hand(t, .7)+[.30*(t-47.6)/3.5, 0, 0]; at = V3(-1.95, .47, -.9)
    return lang(s, 'summer', SUM, eye, at, fov=.50, focus=(-2.3, .5, -.8), ap=.008, add=s.person(1, a, 1.571-.25)+s.person(0, b, 1.571, None if pb is None else (-pb if bk else pb)), umbs=[over(a, eye, t, h=1.62)], falls=[('lotus', .14, .8)], carpets=[('cl', CAR_L, 'lotus', .8)], sub=[dict(a=44.3, x=.055, y=.36, h=.50, light=1)])
# ------------------------------------------------------------------ 51.1 - 64.4   the lotus pond
def pond(s, t, eye, at, hub, tilt, yaw=0., **k): d = dict(water=dict(wl=(-20., 40.), zr=-19., rk=.55, deep=(.016, .030, .020)), sc=(hub[0], 1., hub[2]-1), sr=8., falls=[('lotus', .22, .8)]); d.update(k); return Q(s, 'tang', G.tang, 'summer', eye, at, umbs=[umb(hub, tilt, yaw, .03*gust(t), .1*math.sin(t*.4))], **d)
def lie_on(M, n, seed, k=1.):
    """petals resting on the paper of an umbrella with matrix M -> places, normals"""
    r = np.random.default_rng(seed); A = r.uniform(0, 6.283, n); q = np.sqrt(r.uniform(.02, .95, n)); an = 1.02+.18*q; L = np.stack([q*.975*np.sin(an)*np.cos(A), -q*.975*np.cos(an)+.008, q*.975*np.sin(an)*np.sin(A)], 1); N = nz(np.stack([.36*np.cos(A), 1+0*A, .36*np.sin(A)], 1)); return L@M[:3, :3].T+M[:3, 3], N@M[:3, :3].T
def s08(s, t):
    z = K(t, (51., -8.2), (55.3, -4.2)); hub = V3(G.lanec(z), .92, z); eye = V3(-1.15, .34, 1.05)+hand(t, .7)+[.10*(t-51), .02*(t-51), -.10*(t-51)]; return pond(s, t, eye, (hub[0]*.7, .74, -5.), hub, .25, fov=.66, focus=hub, ap=.012, sub=[dict(a=51.2, x=.055, y=.34, h=.52, light=1)])
def s09(s, t):
    z = K(t, (55.2, -4.3), (59.4, -1.75), (60.4, -1.55)); hub = V3(G.lanec(z), 1.0+.36*sm(56.2, 58.4, t), z); eye = K(t, (55.2, (1.9, 1.95, 2.3)), (60.4, (1.25, 2.55, 1.35)))+hand(t); am = sm(56.6, 60.2, t); M = umb(hub, .22, .3)['M']; P, N = lie_on(M, 170, 4); r = np.random.default_rng(6); X = nz(np.cross(N, r.normal(0, 1, (170, 3)))); Zz = np.cross(X, N); kk = r.uniform(.028, .044, (170, 1)); e = r.random((170, 4)); O = np.concatenate([P, X*kk, N*kk, Zz*kk*1.25, e], 1)[:int(170*am)]
    d = pond(s, t, eye, hub+[0, -.05, -.2], hub, .22, .3, fov=.62, focus=hub, ap=.010, falls=[('lotus', .32, 1.)], sub=[dict(a=51.2, x=.055, y=.34, h=.52, light=1), dict(a=58., x=.87, y=.36, h=.50, light=1)]); s.loose(d, O, 'lotus'); return d
def s10(s, t):
    """tipped over: all of it goes into the water at once"""
    hub = V3(G.lanec(-1.5), 1.36-.12*sm(60.9, 61.8, t), -1.5); T0 = 60.95; k = sm(60.55, 61.45, t); tilt = .22+.98*k; eye = K(t, (60.3, (1.75, 1.0, .55)), (64.5, (1.35, .55, .15)))+hand(t); M0 = umb(hub, .75, 1.35)['M']
    def make(): r = np.random.default_rng(12); n = 640; P, N = lie_on(M0, n, 5); tb = T0+.75*r.beta(1.3, 2.2, n); D = np.array([.95, .15, .22])*r.uniform(.5, 1.35, (n, 1))+r.normal(0, .14, (n, 3)); return np.column_stack([P+[.35, -.05, .08], D, r.random((n, 4)), tb])
    return pond(s, t, eye, hub+[.25, -.55, .05], hub, tilt, 1.35, fov=.62, focus=hub+[.4, -.3, .1], ap=.007, bursts=[('pour', make, 'lotus', 1.6)], falls=[('lotus', .22, .8)], sub=[dict(a=58., x=.055, y=.36, h=.50, light=1)])
def loose(s, d, O, kind):
    if not len(O): return
    if hasattr(s, '_lo'): [x.release() for x in s._lo[:2]]
    s._lo = s.inst(s.petal, O); d['inst'] = d['inst']+[(s._lo, 35)]
    A, B, _ = KIND[kind]; d['pab'] = (A, B)
Stage.loose = loose
SHOTS = [(0., s01), (13.2083, s02), (25.7917, s03), (32.375, s04), (38.375, s05), (44.2083, s06), (47.625, s07), (51.0833, s08), (55.2083, s09), (60.375, s10)]
if __name__ == '__main__': run(SHOTS, sys.argv[1:])
