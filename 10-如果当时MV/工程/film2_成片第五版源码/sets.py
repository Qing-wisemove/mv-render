"""sets.py : the garden, place by place. Water lies at y = 0 everywhere."""
import math, numpy as np
from kit import *
import snow as Sn, trees
UP = lambda V, y: np.column_stack([V[:, :1], V[:, 1:2]+y, V[:, 2:]])
def lumpy(x0, x1, z0, z1, y, h=.05, seed=0, step=.06, edge=.10):
    """a bed of snow (or earth) over a rectangle, round at the rim"""
    nx, nz1 = min(int((x1-x0)/step)+2, 700), min(int((z1-z0)/step)+2, 500); r = np.random.default_rng(seed)
    def f(u, v): X, Z = x0+(x1-x0)*u, z0+(z1-z0)*v; n = sum(a*cv2.remap(r.random((int((z1-z0)*c)+6, int((x1-x0)*c)+6)).astype('f4'), ((X-x0)*c+1).astype('f4'), ((Z-z0)*c+1).astype('f4'), cv2.INTER_CUBIC) for a, c in ((.5, .7), (.28, 2.1), (.14, 6.), (.06, 15.))); d = np.minimum(np.minimum(X-x0, x1-X), np.minimum(Z-z0, z1-Z)); return np.stack([X, y+h*(.55+.75*n)*np.sqrt(np.clip(1-(1-np.clip(d/edge, 0, 1))**2, 0, 1))-.002, Z], -1)
    return grid(f, nx, nz1)
_B = {}
def base(k):
    if k not in _B: _B[k] = trees.tree((0, 0, 0), k, 3.1, .11, density=.85)
    return _B[k]
def grove(L, near=False):
    """trees at (x, y, z, size, seed, turn): wood, snow, flowers"""
    W, S, F_ = [], [], []
    for x, y, z, k, sd, a in L:
        w, sn, f = base(sd); M = rot(0, a, 0)*k; o = np.array([x, y, z]); mv = lambda V: np.column_stack([V[:, :3]@M.T+o, V[:, 3:]@M.T/k]); W.append(mv(w)); S.append(mv(sn)); q = f.copy(); q[:, :3] = f[:, :3]@M.T+o
        for a_ in (3, 6, 9): q[:, a_:a_+3] = f[:, a_:a_+3]@M.T*(1. if near else 1.2)
        F_.append(q)
    return np.concatenate(W), np.concatenate(S), np.concatenate(F_)
LEAFM = np.column_stack([Sn.LEAF[:, :3]*[2.6, 2.6, 4.2], Sn.LEAF[:, 3:]]).astype('f4')
def clothe(W, S, Nr, Fr, season):
    """the same wood in its season -> meshes, instances"""
    M = [(W, 22)]; I = []
    if season == 'winter': M.append((S, 26))
    elif season in ('spring', 'pear'): I += [(trees.flower(), Nr, 21), (trees.flower_far(), Fr, 21)]
    else: I += [(LEAFM, np.concatenate([Nr, Fr[::2]]), 34)]
    return M, I
BANK = [(-15, .4, -31, 1.8, 5, .3), (-9.5, .4, -33, 2.0, 8, 1.4), (-4, .4, -30, 1.7, 13, 2.5), (1.5, .4, -34, 2.1, 5, 3.4), (7, .4, -31, 1.8, 8, 4.4), (13, .4, -33, 2., 13, 5.4), (-21, .4, -34, 2.1, 13, .9), (19, .4, -31, 1.9, 5, 2.2)]
def blind(a, b, y0, y1):
    """a bamboo blind let down between two posts, rolled at its foot"""
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); a, b = a+d*.15, b-d*.15; W = [beam(a+[0, y, 0], b+[0, y, 0], .007, .0135) for y in np.arange(y0+.05, y1, .0175)]; L = np.linalg.norm(b-a); W.append(tube([a+[0, y0, 0], b+[0, y0, 0]], .040, 14)); n = nz(np.cross(d, [0, 1, 0]))
    for s_ in np.arange(.12, L, .30): W.append(tube([a+d*s_+[0, y0-.04, 0]+n*.012, a+d*s_+[0, y1, 0]+n*.012], .0045, 5))
    for s_ in (.28, L-.28): W += [tube([a+d*s_+n*.03+[0, y0, 0], a+d*s_+n*.03+[0, y0-.22, 0]], .004, 5), tube([a+d*s_+n*.03+[0, y0-.22, 0], a+d*s_+n*.03+[0, y0-.32, 0]], [.004, .016], 9)]
    return np.concatenate(W)
def ting(season):
    """the pavilion on the lake, as in the picture the owner chose"""
    def build():
        Yo = .9; w, t = Sn.pavilion(); a, b = Sn.railing(); tw, ts, lv, sh = Sn.trees(); snow = season == 'winter'; M = [(UP(w, Yo), 9), (UP(a, Yo), 3), (UP(tw, Yo), 22), (UP(sh, Yo), 22)]; q = 2.695; M += [(box((1.13, Yo+.44, -5.35), (.24, .94, .24)), 3), (box((1.13, Yo+.93, -5.35), (.28, .05, .28)), 3)]
        M += [(box((2.43, Yo-.24, -5.41), (2.35, .48, 3.2), 0, q), 3), (box((2.43, Yo-.62, -5.41), (1.9, .9, 2.7), 0, q), 3), (box((0, Yo-.45, -2.0), (24, .90, 6.5), 0), 3), (box((0, .1, -46), (90, .9, 30)), 3)]
        for x in np.arange(-7.5, 7.6, 1.5): M.append((box((x, Yo+.001, -2.0), (.012, .006, 6.4)), 36))
        for z in (-4.0, -2.8, -1.6, -.4): M.append((box((0, Yo+.001, z), (24, .006, .012)), 36))
        near = [(-3.7, Yo, -3.9, 1.0, 8, 4.2), (6.6, Yo, -3.4, 1.05, 5, 1.0)]; W1, S1, F1 = grove(near, True); W2, S2, F2 = grove(BANK); m, I = clothe(np.concatenate([W1, W2]), np.concatenate([S1, S2]), F1, F2, season)
        M += m; O = lv.copy(); O[:, 1] += Yo; I.append((Sn.LEAF, O, 2))
        if not snow: M.append((np.concatenate([blind((1.12, 0, -4.45), (2.62, 0, -4.05), Yo+1.02, Yo+2.72), blind((1.12, 0, -4.45), (2.22, 0, -6.75), Yo+1.32, Yo+2.72)]), 12))
        if snow: M += [(UP(t, Yo), 1), (UP(b, Yo), 1), (UP(ts, Yo), 26), (lumpy(-12, 1.0, -5.1, 1.2, Yo, .06, 1), 1), (lumpy(1.0, 12, -3.35, 1.2, Yo, .06, 2), 1), (lumpy(-45, 45, -58, -31, .55, .5, 3, .35), 1)]
        return M, I
    return build
def lang(season):
    """the gallery of old stones: a white wall, stones let into it, posts, a tiled roof, the garden in front"""
    def build():
        snow = season == 'winter'; g = .15; X0, X1 = -15., 15.; r = np.random.default_rng(6); M = [(box((0, 1.75, -2.45), (34, 3.5, .30)), 5), (box((0, g-.2, -.65), (34, .4, 3.4)), 3), (box((0, g-.32, 1.25), (34, .3, .45)), 3), (box((0, -.12, 9), (60, .2, 16)), 3)]
        for x in np.arange(X0, X1+.1, 3.6): M += [(tube([(x, g, .72), (x, 2.9, .72)], .105, 20), 9), (tube([(x, g, .72), (x, g+.10, .72), (x, g+.14, .72)], [.19, .20, .12], 20), 3), (beam((x, 2.78, .72), (x, 2.95, -2.3), .12, .20), 9)]
        for y, w, h in ((2.88, .12, .22), (2.66, .05, .05)): M.append((beam((X0-2, y, .72), (X1+2, y, .72), w, h), 9))
        for x in np.arange(X0, X1, .30): M.append((beam((x, 2.86, .72), (x, 2.67, .72), .016, .016), 9)) if (int(x*10) % 36) > 5 else None
        T = []
        for x in np.arange(X0-2, X1+2, .19): v = np.linspace(0, 1, 9); P = np.stack([0*v+x, 3.0+.62*v**1.3, 1.45-3.6*v], 1); M.append((tube(P, .040, 8), 9)); T.append(tube(P+[0, .036, 0], .036*(1+.2*np.sin(np.arange(9)*2.1+x*9)), 7))
        M.append((grid(lambda u, v: np.stack([X0-2+(X1-X0+4)*u, 2.965+.62*v**1.3, 1.45-3.6*v], -1), 2, 12), 9)); M += [(beam((X0-2, 3.0-.09*i, 1.36-.0*i), (X1+2, 3.0-.09*i, 1.36), .05, .05), 9) for i in range(1)]
        for x in np.arange(X0-2, X1+2, .28): M.append((beam((x, 2.90, 1.30), (x, 3.18, .2), .05, .05), 9))
        # benches between the posts with a lattice under them
        for x in np.arange(X0, X1-.1, 3.6):
            if int(round((x-X0)/3.6)) % 3 == 1: continue
            M += [(beam((x+.12, .60, .72), (x+3.48, .60, .72), .30, .055), 9), (beam((x+.12, .26, .72), (x+3.48, .26, .72), .05, .05), 9)]+[(beam((x+.12+q, .26, .72), (x+.12+q, .58, .72), .020, .020), 9) for q in np.arange(.1, 3.3, .14)]
        M.append((np.concatenate([blind((x, 0, .72), (x+3.6, 0, .72), y, 2.80) for x, y in ((-11.4, 1.6), (-7.8, 1.17), (3., 1.3), (6.6, 1.75), (10.2, 1.2))]), 12))
        # low plants along the foot
        n = 26000 if not snow else 9000; p = np.stack([r.uniform(X0-2, X1+2, n), np.zeros(n), 1.7+2.6*r.random(n)**1.7], 1); cl = .5+.5*np.sin(p[:, 0]*1.7)*np.sin(p[:, 0]*.61+2); H = .10+.40*cl; p[:, 1] = r.random(n)**.8*H; O = Sn.rows(p, np.stack([r.normal(0, .7, n), .2+.9*r.random(n), r.normal(.2, .7, n)], 1), r.normal(0, .6, (n, 3))+[0, 1, 0], r.uniform(.09, .24, n), r.uniform(.012, .034, n), np.stack([np.clip(p[:, 1]/H*1.1-.3+r.normal(0, .2, n), 0, 1), np.clip(.15+.8*p[:, 1]/H, 0, 1), r.random(n), np.ones(n)], 1)); I = [(Sn.LEAF, O, 2)]
        W1, S1, F1 = grove([(-11.6, .0, 5.6, 1.0, 5, 2.0), (6.6, .0, 6.2, 1.1, 13, 4.0), (-2.2, .0, 7.2, 1.15, 8, 1.0)], True); W2, S2, F2 = grove([(-13, .2, -7.5, 1.35, 8, 1.), (-6, .2, -8., 1.5, 13, 2.), (1.5, .2, -7.2, 1.3, 5, 3.), (8, .2, -8., 1.5, 8, 4.), (14, .2, -7.4, 1.4, 13, 5.)]); m, i2 = clothe(np.concatenate([W1, W2]), np.concatenate([S1, S2]), F1, F2, season if season != 'summer' else 'summer'); M += m; I += i2
        if snow: M += [(np.concatenate(T), 1), (lumpy(-17, 17, 1.05, 9, .0, .12, 4), 1), (lumpy(-17, 17, .62, 1.46, g-.17+.15, .05, 5), 1)]
        return M, I
    return build
STELE = [-9.6, -7.2, -4.8, -2.4, 0., 2.4, 4.8, 7.2, 9.6]
def steles(s):
    if 'stele' not in s.set_:
        b = box((.5, .5, 0), (1, 1, 1)); k = box((0, .06, 0), (1.12, .12, .34)); s.set_['stele'] = s.mesh(b), s.mesh(k), s.mesh(np.concatenate([beam((-.52, .12, 0), (-.52, 1.98, 0), .07, .10), beam((.52, .12, 0), (.52, 1.98, 0), .07, .10), beam((-.56, 2.0, 0), (.56, 2.0, 0), .10, .09)]))
    b, k, fr = s.set_['stele']; O = []
    for x in STELE: M = np.diag([.92, 1.76, .13, 1.]); M[:3, 3] = (x-.46, .27, -2.24); O += [(b, 32, M, True), (k, 3, place((x, .15, -2.18)), True), (fr, 9, place((x, .15, -2.22)), True)]
    return O
def tang():
    """the lotus pond: leaves at every height, flowers, stalks; a lane of open water winds through"""
    r = np.random.default_rng(21); M = [(box((0, -.6, -30), (80, .9, 22)), 3)]; P = []
    while len(P) < 900:
        x, z = r.uniform(-11, 11), r.uniform(-17, 4.5); lane = lanec(z)
        if abs(x-lane) < .95+.35*r.random(): continue
        if any((x-q[0])**2+(z-q[1])**2 < (.21+.10*q[3])**2 for q in P[-260:]): continue
        P.append((x, z, r.uniform(.42, 1.32)*(1-.25*(abs(x-lane) < 1.6)), r.random()))
    O, St, Fl = [], [], []
    for x, z, h, e in P:
        R = .19+.27*e; a = r.uniform(0, 6.28); tl = r.uniform(.05, .42); up = nz(np.array([math.cos(a)*tl, 1, math.sin(a)*tl])); X = nz(np.cross(up, [.2, .1, 1])); Z = np.cross(X, up); O.append(np.r_[x, h, z, X*R, up*R, Z*R, r.random(4)]); k = np.linspace(0, 1, 6)[:, None]; b = np.array([x+r.normal(0, .08), -.4, z+r.normal(0, .08)]); T = np.array([x, h-.01, z]); St.append(tube(b*(1-k)+T*k+np.array([math.cos(a), 0, math.sin(a)])*.05*np.sin(k*3.14), .0075, 5))
    for i in range(70):
        x, z = r.uniform(-9, 9), r.uniform(-14, 3.6)
        if abs(x-lanec(z)) < .8: continue
        h = r.uniform(.85, 1.55); op = r.random(); k = np.linspace(0, 1, 6)[:, None]; St.append(tube(np.array([x, -.4, z])*(1-k)+np.array([x+.04, h, z])*k, .0085, 5))
        for ring, (n, tilt, ln) in enumerate(((5, .25, .11), (7, .62, .125), (8, 1.05, .125))):
            if op < .35 and ring > 0: break
            for m in range(n): A = m*6.283/n+ring*.4+i; t = tilt*(.35+.9*op); d = np.array([math.cos(A)*math.sin(t), math.cos(t), math.sin(A)*math.sin(t)]); w = np.array([-math.sin(A), 0, math.cos(A)]); nn = np.cross(w, d); Fl.append(np.r_[np.array([x+.04, h, z])+d*ln*.55, w*ln*.36, nn*ln*.55, d*ln*.62, r.random(4)])
    n, k = 9, 40; disc = grid(lambda u, v: np.stack([u*np.cos(v*6.2832)*(1+.035*np.sin(v*6.2832*7)*u), .16*u*u-.05+.055*np.sin(v*6.2832*5+1)*u**3+.03*np.sin(v*6.2832*11)*u**4, u*np.sin(v*6.2832)*(1+.03*np.sin(v*6.2832*9)*u)], -1), n, k+1)
    disc = np.where(np.repeat((disc[:, 4:5] < 0), 6, 1)*np.array([0, 0, 0, 1, 1, 1]) > 0, -disc, disc); W2, S2, F2 = grove(BANK); M += [(np.concatenate(St), 36), (W2, 22)]; return M, [(disc, np.array(O), 31), (H0_petal(), np.array(Fl), 35), (LEAFM, F2[::2], 34)]
def lanec(z): return .9*math.sin(z*.36+.4)+.35*math.sin(z*.83)
# ================================================================== second half of the places
def lumpy_h(x0, x1, z0, z1, y, h=.05, seed=0, step=.05, bare=None, prints=None):
    """a bed of snow with places left bare (bare(X, Z) -> 0..1) and prints trodden in (prints(X, Z) -> 0..1)"""
    nx, nz1 = min(int((x1-x0)/step)+2, 900), min(int((z1-z0)/step)+2, 700); r = np.random.default_rng(seed)
    def f(u, v):
        X, Z = x0+(x1-x0)*u, z0+(z1-z0)*v; n = sum(a*cv2.remap(r.random((int((z1-z0)*c)+6, int((x1-x0)*c)+6)).astype('f4'), ((X-x0)*c+1).astype('f4'), ((Z-z0)*c+1).astype('f4'), cv2.INTER_CUBIC) for a, c in ((.5, .7), (.28, 2.1), (.14, 6.), (.06, 15.))); d = np.minimum(np.minimum(X-x0, x1-X), np.minimum(Z-z0, z1-Z)); H = h*(.55+.75*n)*np.sqrt(np.clip(1-(1-np.clip(d/.10, 0, 1))**2, 0, 1))
        if prints is not None: H = H*(1-.80*np.clip(prints(X, Z), 0, 1))
        if bare is not None: q0 = np.clip(bare(X, Z), 0, 1); b = np.clip(q0+(n-.5)*.5*(q0 > .02)*(q0 < .98), 0, 1); H = H*np.sqrt(np.clip(1-b, 0, 1))-.016*(b > .80)
        return np.stack([X, y+H-.002, Z], -1)
    return grid(f, nx, nz1)
def ferry_arr():
    import os
    p = os.environ.get('RUGUO_ST', '/content/ruguo/st')+'/hero_mesh.npz'
    if os.path.exists(p): z = np.load(p); return [z['a%d' % i] for i in range(9)]
    import ferry3 as F; return list(F.place())+list(F.orchard())
def ferry(part):
    """the landing of the hero shot, in layers: 'base', 'snow', 'gold' """
    def build():
        ST, SN, WL, WD, RG, W_, S_, N_, F_ = ferry_arr()
        if part == 'base': return [(ST, 3), (WL, 5), (WD, 9), (RG, 23), (W_, 22)], []
        if part == 'snow': return [(SN, 1), (S_, 26)], []
        O = np.concatenate([N_, F_[::2]]); return [], [(LEAFM*[.82, .82, .82, 1, 1, 1], O[np.random.default_rng(1).permutation(len(O))], 34)]
    return build
def ting_snow():
    Yo = .9; w, t = Sn.pavilion(); a, b = Sn.railing(); tw, ts, lv, sh = Sn.trees(); near = [(-3.7, Yo, -3.9, 1.0, 8, 4.2), (6.6, Yo, -3.4, 1.05, 5, 1.0)]; S1, S2 = grove(near, True)[1], grove(BANK)[1]; return [(UP(t, Yo), 1), (UP(b, Yo), 1), (np.concatenate([UP(ts, Yo), S1, S2]), 26), (lumpy(-12, 1.0, -5.1, 1.2, Yo, .06, 1), 1), (lumpy(1.0, 12, -3.35, 1.2, Yo, .06, 2), 1), (lumpy(-45, 45, -58, -31, .55, .5, 3, .35), 1)], []
def ting_last():
    """the terrace at the end: beside him a strip as wide as a person where no snow lies"""
    Yo = .9; sh = lambda X, Z, x, a: (lambda u, v: np.clip(1.6-(np.abs(v/.128)**3.2+np.abs(u/(.046-.010*np.clip(v/.128, -1, 1)*-1))**2.6), 0, 1))((X-x)*math.cos(a)-(Z-LAST[1]-.02)*math.sin(a), (X-x)*math.sin(a)+(Z-LAST[1]-.02)*math.cos(a))
    bare = lambda X, Z: np.maximum(np.maximum(sh(X, Z, LAST[0]-HERX-.075, -.10), sh(X, Z, LAST[0]-HERX+.075, .10)), .62*np.clip(1.25-((X-LAST[0]+HERX)/.36)**2-((Z-LAST[1])/.40)**2, 0, 1)); own = lambda X, Z: np.clip((.23-np.hypot(X-LAST[0], (Z-LAST[1])*.9))/.06, 0, 1)*.9
    M, I = ting('winter')(); k = [i for i, (v, m) in enumerate(M) if m == 1]; q = M[k[-3]][0]; assert len(k) >= 5; M[k[-3]] = (lumpy_h(-6, 1.0, -5.1, 1.2, Yo, .062, 1, .012, lambda X, Z: np.maximum(bare(X, Z), own(X, Z))), 1); M.append((lumpy(-12, -5.95, -5.1, 1.2, Yo, .06, 8), 1)); return M, I
LAST = (-1.35, -3.05); HERX = .60
# the bridge of nine bends ---------------------------------------------------------------------------
ZP = np.array([(0, 6.), (0, 1.5), (3.4, 1.5), (3.4, -3.2), (-.6, -3.2), (-.6, -7.6), (3.0, -7.6), (3.0, -12.5), (-1.5, -12.5), (-1.5, -19.)]); ZY = .62; ZWD = .80
ZL = np.r_[0, np.cumsum(np.hypot(*np.diff(ZP, axis=0).T))]
def zat(s):
    """point and heading at arc length s, corners rounded a little"""
    f = lambda q: np.array([np.interp(q, ZL, ZP[:, 0]), np.interp(q, ZL, ZP[:, 1])]); g = lambda q: sum(f(q+d) for d in (-.34, -.17, 0, .17, .34))/5; a, b = g(s-.05), g(s+.05); return g(s), math.atan2(*(b-a))
def zstrip(X, Z, s1=1e9, off=-.42):
    """0..1: the strip on the walker's left that the umbrella has kept dry"""
    out = np.zeros(np.shape(X))
    for s in np.arange(.3, min(ZL[-1], s1), .06): p, h = zat(s); q = p+np.array([math.cos(h), -math.sin(h)])*(-off); out = np.maximum(out, np.clip((.27-np.hypot(X-q[0], Z-q[1]))/.05, 0, 1))
    return out
def zprints(X, Z, off=.24):
    out = np.zeros(np.shape(X))
    for i, s in enumerate(np.arange(.4, ZL[-1], .46)): p, h = zat(s); dh = abs(math.sin((zat(s+.3)[1]-zat(s-.3)[1])/1)); sd = np.array([math.cos(h), -math.sin(h)]); q = p-sd*((off if dh < .5 else 0.)+(.085 if i % 2 else -.085)); d = np.array([math.sin(h), math.cos(h)]); u, v = (X-q[0])*d[0]+(Z-q[1])*d[1], (X-q[0])*sd[0]+(Z-q[1])*sd[1]; out = np.maximum(out, np.clip(1.5-((u/.145)**4+(v/.052)**4), 0, 1))
    return out
def zig(season):
    def build():
        r = np.random.default_rng(3); M = []; W, St = [], []; snow = season == 'winter'
        for a, b in zip(ZP[:-1], ZP[1:]):
            d = (b-a)/np.hypot(*(b-a)); n = np.array([d[1], -d[0]]); L = np.hypot(*(b-a))+2*ZWD*.98; o = a-d*ZWD*.98
            for q in np.arange(.09, L, .185): c = o+d*q; e = r.normal(0, .004); W.append(beam((*(c-n*ZWD)[[0]], ZY-.03+e, (c-n*ZWD)[1]), ((c+n*ZWD)[0], ZY-.03+e, (c+n*ZWD)[1]), .172, .055))
            for sd in (-1, 1):
                u, v = a+n*sd*(ZWD+.02), b+n*sd*(ZWD+.02); St.append(beam((u[0], ZY-.14, u[1]), (v[0], ZY-.14, v[1]), .12, .16))
                for q in np.arange(1.1, np.hypot(*(b-a))-.9, 1.25): c = a+d*q+n*sd*ZWD; St += [box((c[0], ZY+.17, c[1]), (.13, .50, .13)), box((c[0], ZY+.44, c[1]), (.17, .05, .17))]
                u, v = a+d*1.0+n*sd*ZWD, b-d*1.0+n*sd*ZWD; St += [beam((u[0], ZY+.30, u[1]), (v[0], ZY+.30, v[1]), .07, .07), beam((u[0], ZY+.10, u[1]), (v[0], ZY+.10, v[1]), .05, .06)]
            for q in np.arange(.4, np.hypot(*(b-a)), 1.6):
                for sd in (-.55, .55): c = a+d*q+n*sd; St.append(tube([(c[0], -.5, c[1]), (c[0], ZY-.1, c[1])], .075, 10))
        M += [(np.concatenate(W), 33), (np.concatenate(St), 3), (box((0, .1, -48), (90, .9, 26)), 3)]
        # what is left of last summer's lotus
        S2 = []
        for i in range(900):
            x, z = r.uniform(-11, 13), r.uniform(-24, 6); p = np.array([x, z]); k = min(np.abs(p-(a+(b-a)*np.clip(((p-a)@(b-a))/((b-a)@(b-a)), 0, 1))).max() for a, b in zip(ZP[:-1], ZP[1:]))
            if k < 1.15 or math.sin(x*.7+2)*math.sin(z*.5) < -.25: continue
            h = r.uniform(.2, .75); a = r.uniform(0, 6.28); d = np.array([math.cos(a), 0, math.sin(a)]); S2.append(tube([(x, -.3, z), np.array([x, h, z])+d*.03, np.array([x, h*1.02, z])+d*.14, np.array([x, h*r.uniform(.1, .8), z])+d*.27], .0065, 5))
        bank = [(x, y, z-9, k*1.15, s_, a) for x, y, z, k, s_, a in BANK]+[(-9, .2, -13, 1.2, 8, 2.), (10.5, .2, -11, 1.3, 13, 1.), (-10, .2, -2, 1.2, 5, 4.), (12, .2, 0., 1.2, 8, 5.)]; W2, S_, F2 = grove(bank); m, I = clothe(W2, S_, F2[::2], F2[1::2], season); M += m
        for x, z in ((-9, -13), (10.5, -11), (-10, -2), (12, 0.)): M.append((lathe([(0, .32), (.8, .28), (1.3, .12), (1.6, -.3)], 1.3, 1., 40)+np.array([x, 0, z, 0, 0, 0]), 1 if snow else 3))
        if season in ('winter', 'autumn'): M.append((np.concatenate(S2), 36))
        else:
            d = grid(lambda u, v: np.stack([u*np.cos(v*6.03+.13), .02*u*u, u*np.sin(v*6.03+.13)], -1), 5, 26); O = []
            for i in range(700):
                x, z = r.uniform(-11, 13), r.uniform(-24, 6); p = np.array([x, z]); k = min(np.abs(p-(a+(b-a)*np.clip(((p-a)@(b-a))/((b-a)@(b-a)), 0, 1))).max() for a, b in zip(ZP[:-1], ZP[1:]))
                if k < 1.2 or math.sin(x*.7+2)*math.sin(z*.5) < .05: continue
                R = r.uniform(.12, .30); A = r.uniform(0, 6.28); X = np.array([math.cos(A), 0, math.sin(A)]); O.append(np.r_[x, .008, z, X*R, 0, R, 0, np.array([-X[2], 0, X[0]])*R, r.random(4)])
            I.append((d, np.array(O), 31))
        if snow: M += [(lumpy(-45, 45, -61, -35.5, .55, .5, 3, .35), 1)]
        return M, I
    return build
def zig_snow(kind, only=None):
    """the planks under snow: 'whole' ahead of him, 'trod' behind him"""
    def build():
        M = []
        for i, (a, b) in enumerate(zip(ZP[:-1], ZP[1:])):
            if only is not None and i != only: continue
            lo, hi = np.minimum(a, b)-ZWD*.97, np.maximum(a, b)+ZWD*.97
            if i and abs(a[0]-b[0]) > .1: lo[0] += 1.94*ZWD-.16; hi[0] -= 1.94*ZWD-.16
            M.append((lumpy_h(lo[0], hi[0], lo[1], hi[1], ZY, .050, 11+i, .05 if kind == 'whole' else .022, zstrip if kind != 'whole' else None, zprints if kind != 'whole' else None), 1))
            for sd in (-1, 1):
                d = (b-a)/np.hypot(*(b-a)); n = np.array([d[1], -d[0]]); u, v = a+d*1.0+n*sd*ZWD, b-d*1.0+n*sd*ZWD; k = np.linspace(0, 1, 40)[:, None]; p = np.array([u[0], ZY+.345, u[1]])*(1-k)+np.array([v[0], ZY+.345, v[1]])*k; M.append((tube(p, .034*(1+.2*np.sin(np.arange(40)*1.7)), 8), 1))
                for q in np.arange(1.1, np.hypot(*(b-a))-.9, 1.25): c = a+d*q+n*sd*ZWD; M.append((lathe([(0, .05), (.05, .045), (.085, .02), (.09, 0)], 1, 1, 12)+np.array([c[0], ZY+.465, c[1], 0, 0, 0]), 1))
        g = {}; [g.setdefault(m, []).append(v) for v, m in M]; return [(np.concatenate(v), m) for m, v in g.items()], []
    return build
# the arched bridge ---------------------------------------------------------------------------------
QR, QW, QT = 2.45, 1.55, 3.30
def qy(x): return QT-.105*np.minimum(np.abs(x), 5.6)**1.62+0*np.asarray(x, float)
def qstep(x): return qy(np.sign(x)*(np.floor(np.abs(x)/.34)*.34+.17))
def qiao(sA, sB):
    """a high arch over a narrow water. sA = season on this side (+z), sB = beyond"""
    def build():
        M = []; ar = lambda x: np.sqrt(np.clip(QR**2-np.asarray(x, float)**2, 0, None))+.10
        for sg in (1, -1): M.append((grid(lambda u, v: (lambda x, lo: np.stack([x, lo*(1-v)+(qy(x)-.02)*v, 0*x+sg*QW], -1))((u*2-1)*5.9, np.where(np.abs((u*2-1)*5.9) < QR, ar((u*2-1)*5.9), -.4)), 260, 10), 3))
        M.append((grid(lambda u, v: np.stack([QR*np.cos(v*np.pi), .10+QR*np.sin(v*np.pi), (u*2-1)*QW], -1), 24, 90), 3)); G_ = []
        for sg in (1, -1):
            for i in range(27): a = np.pi*(i+.5)/27; c, s_ = math.cos(a), math.sin(a); u = np.array([c, s_, 0]); G_.append(beam(u*(QR+.0)+[0, .1, sg*(QW+.012)], u*(QR+.36)+[0, .1, sg*(QW+.012)], .06, .055+.27))
            xs = np.linspace(-5.6, 5.6, 60); G_.append(tube(np.stack([xs, qy(xs)+.02, 0*xs+sg*(QW+.03)], 1), .06, 8)); G_.append(tube(np.stack([xs, qy(xs)+.70, 0*xs+sg*(QW-.10)], 1), .062, 10)); G_.append(tube(np.stack([xs, qy(xs)+.30, 0*xs+sg*(QW-.10)], 1), .030, 8))
            for x in np.arange(-5.4, 5.5, .90): y = float(qy(x)); G_ += [box((x, y+.40, sg*(QW-.10)), (.17, .88, .17)), lathe([(0, .16), (.05, .145), (.085, .09), (.07, .03), (.09, 0)], 1, 1, 14)+np.array([x, y+.84, sg*(QW-.10), 0, 0, 0])]
            for x in np.arange(-4.95, 5.0, .90): y = float(qy(x)); G_ += [beam((x-.36, float(qy(x-.36))+.5, sg*(QW-.10)), (x+.36, float(qy(x+.36))+.5, sg*(QW-.10)), .06, .30)]
        for i in range(-17, 17): x = i*.34; y = float(qstep(x+.17)); G_.append(box((x+.17, y-.25, 0), (.342, .5, 2*QW-.1)))
        for sd in (-1, 1): G_ += [box((sd*(QR+.05+6), .22, 14), (12, 1.35, 25)), box((sd*(QR+.05+6), .22, -20), (12, 1.35, 37)), box((sd*(QR+3.8+4), .55, 0), (8, .72, 4)), box((sd*(QR+.18), .93, 14.), (.42, .10, 25)), box((sd*(QR+.18), .93, -20.), (.42, .10, 37))]
        G_ += [box((0, .1, -50), (90, .9, 22)), box((0, .1, 40), (90, .9, 22))]; M.append((np.concatenate(G_), 3)); I = []; r = np.random.default_rng(4)
        for se, L in ((sA, [(-4.6, .9, 4.6, 1.0, 5, .4), (4.9, .9, 6.5, 1.1, 8, 2.2), (-5.2, .9, 9.5, 1.2, 13, 1.2), (6.4, .9, 3.4, 1.05, 13, 4.), (-3.9, .9, 11.6, 1.1, 8, 2.9), (4.1, .9, 13.4, 1.2, 5, .8), (-4.6, .9, 16.8, 1.3, 5, 4.1), (4.5, .9, 19., 1.35, 13, 2.6), (-1.5, .5, 33., 1.9, 8, 1.), (3.6, .5, 34., 1.9, 13, 5.)]), (sB, [(-4.3, .9, -4.6, 1.15, 13, 2.8), (4.4, .9, -5.4, 1.2, 5, 3.6), (-5.0, .9, -10., 1.35, 8, .5), (4.9, .9, -11.5, 1.4, 13, 1.7), (-4.8, .9, -16., 1.5, 5, 5.), (5.2, .9, -18.5, 1.5, 8, 2.), (-5.4, .9, -24., 1.7, 13, 4.), (5.6, .9, -26., 1.7, 5, .2), (-1.8, .5, -42, 2., 8, 1.), (3.2, .5, -43, 2., 13, 3.)])):
            W2, S_, F2 = grove(L, se == sB); m, i2 = clothe(W2, S_, F2[::2], F2[1::2], se); M += m; I += i2
        zz = lambda sg: (1.4, 26.) if sg > 0 else (-38., -1.6)
        for se, sg in ((sA, 1), (sB, -1)):
            if se == 'winter': z0, z1 = zz(sg); M += [(lumpy(-14, -QR-.02, z0, z1, .895+.06, .07, 5, .08), 1), (lumpy(QR+.02, 14, z0, z1, .895+.06, .07, 6, .08), 1)]
        if sA == 'winter':
            for i in range(-17, 17): x = i*.34; M.append((lumpy(x+.005, x+.335, -QW+.2, QW-.2, float(qstep(x+.17)), .045, 40+i, .04, .05), 1))
            for sg in (1, -1): xs = np.linspace(-5.6, 5.6, 90); M.append((tube(np.stack([xs, qy(xs)+.755, 0*xs+sg*(QW-.10)], 1), .052*(1+.18*np.sin(np.arange(90)*1.9)), 9), 1))
        g = {}; [g.setdefault(m, []).append(v) for v, m in M]; return [(np.concatenate(v), m) for m, v in g.items()], I
    return build
