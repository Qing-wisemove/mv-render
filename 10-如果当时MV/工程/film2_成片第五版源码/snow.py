"""snow.py : a real garden turned to ink by snow. One forward pass, everything is geometry; colour is almost gone.
python film2/snow.py OUT.jpg [t] [W H] [who]"""
import sys, math, numpy as np, moderngl as mg, cv2, time
R = np.random.default_rng(11); nz = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-9)
# ---------------------------------------------------------------- meshes: rows x y z nx ny nz
def box(c, s, rx=0., ry=0., rz=0.):
    c, s = np.asarray(c, float), np.asarray(s, float)/2; O = []
    for a in range(3):
        for g in (-1, 1):
            n = np.zeros(3); n[a] = g; u, v = np.eye(3)[(a+1) % 3], np.eye(3)[(a+2) % 3]; q = [n+i*u+j*v for i, j in ((-1, -1), (1, -1), (1, 1), (-1, -1), (1, 1), (-1, 1))]; O += [np.concatenate([p*s, n]) for p in q]
    O = np.array(O); M = rot(rx, ry, rz); O[:, :3] = O[:, :3]@M.T+c; O[:, 3:] = O[:, 3:]@M.T; return O
def rot(rx, ry, rz):
    a, b, c = np.cos([rx, ry, rz]); d, e, f = np.sin([rx, ry, rz]); return np.array([[b, 0, e], [0, 1, 0], [-e, 0, b]])@np.array([[1, 0, 0], [0, a, -d], [0, d, a]])@np.array([[c, -f, 0], [f, c, 0], [0, 0, 1]])
def beam(a, b, w, h):
    """a square bar from a to b, w wide, h high"""
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d); return box((a+b)/2, (w, h, L), -math.asin(d[1]/L), math.atan2(d[0], d[2]))
def tube(P, r, k=10):
    """round bar through the points P, radius r (one or one each)"""
    P = np.asarray(P, float); r = np.broadcast_to(r, len(P)).astype(float); T = nz(np.gradient(P, axis=0)); up = np.where(np.abs(T[:, 1:2]) > .9, [[1., 0, 0]], [[0, 1., 0]]); u = nz(np.cross(T, up)); v = np.cross(T, u); a = np.linspace(0, 2*np.pi, k+1); N = u[:, None]*np.cos(a)[None, :, None]+v[:, None]*np.sin(a)[None, :, None]; Q = P[:, None]+N*r[:, None, None]; V = np.concatenate([Q, N], -1); A, B, C, D = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]; return np.stack([A, B, C, A, C, D], 2).reshape(-1, 6)
def grid(f, n, m):
    """surface f(u, v) -> xyz on an n by m net"""
    u, v = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m), indexing='ij'); P = f(u, v); a = np.gradient(P, axis=0); b = np.gradient(P, axis=1); N = nz(np.cross(a, b)); V = np.concatenate([P, N], -1); A, B, C, D = V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]; return np.stack([A, B, C, A, C, D], 2).reshape(-1, 6)
def rows(P, D, U, L, W, extra):
    """instances: position, long axis, up-ish, length, width, 4 numbers"""
    D = nz(D); X = nz(np.cross(U, D)); Y = np.cross(D, X); return np.concatenate([P, X*W[:, None], Y*W[:, None], D*L[:, None], extra], 1).astype('f4')
LEAF = np.array([[0, 0, 0], [-.5, .10, .30], [.5, .10, .30], [-.5, .10, .30], [.5, .10, .30], [-.32, .06, .70], [.5, .10, .30], [.32, .06, .70], [-.32, .06, .70], [-.32, .06, .70], [.32, .06, .70], [0, -.05, 1.]], 'f4')
LEAF = np.concatenate([LEAF, np.tile([[0, 1, 0]], (len(LEAF), 1))], 1).astype('f4')
# ---------------------------------------------------------------- the pavilion
def pavilion():
    W, T, S_ = [], [], []; A, B, C, D = np.array([1.12, 0, -4.45]), np.array([2.22, 0, -6.75]), np.array([2.62, 0, -4.05]), np.array([3.75, 0, -6.4]); top = 2.72
    for p in (A, B, C, D): W.append(tube([p, p+[0, .02, 0], p+[0, 3.3, 0]], .118 if p is not C else .125, 20)); W.append(tube([p+[0, .0, 0], p+[0, .10, 0], p+[0, .13, 0]], [.19, .20, .13], 20))
    for a, b in ((A, B), (A, C), (C, D), (B, D)):
        W += [beam(a+[0, top+.20, 0], b+[0, top+.20, 0], .10, .24), beam(a+[0, top-.02, 0], b+[0, top-.02, 0], .055, .045), beam(a+[0, top+.42, 0], b+[0, top+.42, 0], .14, .12)]; d = b-a; L = np.linalg.norm(d); d = d/L
        # hanging fretwork: curls near the columns, a thin lattice between them
        for sg, o in ((1, a), (-1, b)):
            e = d*sg; q = lambda s, y: o+e*s+[0, top-.04-y, 0]
            for cx, cy, r0, tn in ((.24, .13, .085, 1.5), (.42, .085, .055, 1.4), (.21, .30, .055, 1.3), (.56, .06, .038, 1.2)): th = np.linspace(0, tn*2*np.pi, 26); W.append(tube([q(cx+r0*(1-.62*k/25)*math.cos(z), cy+r0*(1-.62*k/25)*math.sin(z)) for k, z in enumerate(th)], .013, 6))
            W += [beam(q(.12, .0), q(.12, .42), .024, .024), beam(q(.12, .42), q(.20, .38), .02, .02), beam(q(.12, .22), q(.34, .20), .02, .02)]
        for s in np.arange(.75, L-.7, .17): W.append(beam(a+d*s+[0, top-.03, 0], a+d*s+[0, top-.11, 0], .016, .016))
        W.append(beam(a+d*.62+[0, top-.115, 0], b-d*.62+[0, top-.115, 0], .018, .018))
        # bench rail
        if (a is A and b is C): continue
        for y, w, h in ((.93, .085, .055), (.80, .035, .03), (.50, .05, .05), (.44, .30, .05), (.12, .05, .05)): W.append(beam(a+[0, y, 0], b+[0, y, 0], w, h))
        for i, s in enumerate(np.arange(.16, L-.1, .125)):
            p = a+d*s; W.append(beam(p+[0, .50, 0], p+[0, .80, 0], .018, .018)); (i % 4 == 1) and W.append(beam(p+[0, .80, 0], p+[0, .93, 0], .03, .03)); (i % 2 == 0) and W.append(beam(p+[0, .12, 0], p+[0, .44, 0], .018, .018))
            if i % 4 < 3: W.append(beam(p+[0, .58+.07*(i % 3), 0], p+d*.125+[0, .58+.07*(i % 3), 0], .016, .016))
        T.append(beam(a+[0, .972, 0], b+[0, .972, 0], .09, .030))
    # roof: from the raised corner back and up to the right
    P0 = np.array([-.02, 3.10, -3.75]); apex = np.array([3.6, 6.9, -5.2])
    def side(E, sgn):
        """slope between the corner ridge and the far corner E"""
        def f(u, v):
            up = lambda k: .42*np.clip(1-k/.55, 0, 1)**2.2; e = P0+(E-P0)*u[..., None]; e = e+np.stack([0*u, up(u)+up(1-u)*0-.42, 0*u], -1); w = v**.9; h = v**1.75; q = e*(1-w[..., None])+apex*w[..., None]; q[..., 1] = e[..., 1]*(1-h)+apex[1]*h; return q
        return f
    Eb, En = np.array([2.75, 3.02, -7.3]), np.array([5.2, 2.80, -2.0]); f1, f2 = side(Eb, 1), side(En, -1)
    for f in (f1, f2):
        W.append(grid(f, 60, 26))
        for u in np.linspace(0, 1, 46):       # rows of tiles, each with its end cap, and snow lying on their backs
            v = np.linspace(-.012, .97, 26); p = f(np.full(26, u), np.clip(v, 0, 1)); p[0] += (p[0]-p[1])*.6; q = p+[0, .035, 0]; W.append(tube(q, .036, 12)); T.append(tube(q[1:]+[0, .030, 0], .030*(1+.25*np.sin(np.arange(25)*1.9+u*40)), 11)); W.append(tube([q[0]+(q[0]-q[1])*.02, q[0]], .046, 20))
        uu = np.linspace(0, 1, 80); e = f(uu, 0*uu); W.append(tube(e-[0, .06, 0], .045, 8)); W.append(tube(e*.985+np.array([0, -.10, 0])+(apex-e)*.03, .05, 8))
        for u in np.linspace(.02, 1, 60): a = f(np.array([u]), np.array([0.]))[0]-[0, .09, 0]; b = f(np.array([u]), np.array([.30]))[0]-[0, .10, 0]; W.append(beam(a, b, .045, .055))      # rafters
    v = np.linspace(0, 1, 30); r = np.stack([P0[i]*(1-v**.9)+apex[i]*v**.9 for i in range(3)], 1); r[:, 1] = P0[1]*(1-v**1.75)+apex[1]*v**1.75; r[:, 1] += .10; h = r[:1]+np.array([[-.30, .20, .10]]); r = np.concatenate([h, r[:1]+[[-.13, .05, .05]], r]); W.append(tube(r, np.r_[.03, .055, np.full(30, .075)], 20)); T.append(tube(r[2:]+[0, .07, 0], .055, 14))
    W.append(tube([P0+[.05, -.16, -.02], P0+[-.10, -.22, .03], P0+[-.16, -.30, .05]], [.085, .10, .05], 20)); W.append(beam(P0+[.0, -.18, 0], A+[0, 2.95, 0], .13, .17))
    return np.concatenate(W), np.concatenate(T)
def railing():
    W, T = [], []; z = -5.35
    for x in np.arange(-6.6, 1.2, 1.42): W += [box((x, .44, z), (.24, .94, .24)), box((x, .93, z), (.28, .05, .28))]; T.append(box((x, .975, z), (.25, .05, .25)))
    W += [box((-2.9, .62, z), (8.2, .10, .12)), box((-2.9, .30, z), (8.2, .085, .10)), box((-2.9, -.2, z), (8.6, .40, .5))]; T += [box((-2.9, .68, z), (8.2, .028, .10)), box((-2.9, .02, z+.05), (8.6, .05, .55))]; return np.concatenate(W), np.concatenate(T)
# ---------------------------------------------------------------- her: a boat, a red umbrella, hardly anyone
def lathe(P, sx=1., sz=1., k=40, fold=0.):
    """profile rows (radius, y) turned about y; fold = depth of the pleats towards the hem"""
    P = np.asarray(P, float); f = lambda u, v: (lambda r, y, a: np.stack([r*sx*np.cos(a)*(1+fold*np.clip(1-y/.95, 0, 1)*np.sin(a*9+2*np.sin(a*2))), y, r*sz*np.sin(a)*(1+fold*np.clip(1-y/.95, 0, 1)*np.sin(a*9+2*np.sin(a*2)))], -1))(np.interp(u, np.linspace(0, 1, len(P)), P[:, 0]), np.interp(u, np.linspace(0, 1, len(P)), P[:, 1]), v*2*np.pi); return grid(f, 60, k+1)
def move(V, M, t): V = V.copy(); V[:, :3] = V[:, :3]@M.T+t; V[:, 3:] = V[:, 3:]@M.T; return V
def boat():
    hull = grid(lambda u, v: np.stack([(u-.5)*5.2, .10+.42*np.abs(2*u-1)**2.6-.34*np.sin(np.pi*v)*(1-np.abs(2*u-1)**3), (v-.5)*1.02*(1-np.abs(2*u-1)**2.4)**.8], -1), 60, 18); deck = grid(lambda u, v: np.stack([(u-.5)*4.6, .10+.30*np.abs(2*u-1)**2.6, (v-.5)*.86*(1-np.abs(2*u-1)**2.4)**.8], -1), 40, 8); snow = grid(lambda u, v: np.stack([(u-.5)*4.7, .135+.33*np.abs(2*u-1)**2.6+.03*np.sin(np.pi*v), (v-.5)*.80*(1-np.abs(2*u-1)**2.2)**.8], -1), 50, 10)
    body = lathe([(.02, 1.50), (.055, 1.49), (.06, 1.44), (.13, 1.40), (.195, 1.33), (.205, 1.22), (.17, 1.02), (.165, .92), (.20, .70), (.25, .35), (.30, .03), (.29, 0)], 1., .68, 72, .07); head = lathe([(0, 1.745), (.05, 1.735), (.085, 1.69), (.095, 1.63), (.082, 1.56), (.05, 1.50), (.03, 1.47)], .92, 1.05, 24); arm = tube([(.16, 1.34, .02), (.23, 1.16, .10), (.15, 1.13, .22), (.05, 1.24, .24)], [.065, .07, .06, .03], 10); stick = tube([(.03, .98, .25), (.05, 1.24, .24), (.075, 2.0, .14)], .010, 6)
    M = rot(.16, 0, -.13); um = np.array([.08, 1.98, .12]); can = grid(lambda u, v: (lambda r, a: np.stack([r*np.cos(a), .02-.21*(r/.60)**1.25-.018*np.abs(np.sin(a*12))*(r/.6)**2, r*np.sin(a)], -1))(u*.60, v*2*np.pi), 24, 97); lie = grid(lambda u, v: (lambda r, a: np.stack([r*np.cos(a), .040-.205*(r/.60)**1.25, r*np.sin(a)], -1))(u*(.30+.09*np.sin(v*2*np.pi*3+1)+.06*np.sin(v*2*np.pi*7)), v*2*np.pi), 16, 60); knob = tube([um+M@[0, .01, 0], um+M@[0, .07, 0]], [.022, .012], 8); o = np.array([.35, .12, 0]); mv = lambda V: move(V, np.eye(3), o); return [(np.concatenate([hull, deck]), 4), (snow, 1), (np.concatenate([mv(body), mv(arm), mv(stick), mv(knob)]), 7), (mv(head), 4), (mv(move(can, M, um)), 6), (mv(move(lie, M, um)), 1)]
# ---------------------------------------------------------------- what grows
def field(p, q, seed, cell): r = np.random.default_rng(seed); g = cv2.resize(r.random((24, 24)).astype(np.float32), (1200, 1200), interpolation=cv2.INTER_CUBIC); return np.clip(g[(np.asarray(q)/cell*50).astype(int) % 1150, (np.asarray(p)/cell*50).astype(int) % 1150], 0, 1)
def plumes(n=230, seed=3):
    """snow-laden bamboo on the far bank: arching stems with hanging sprays of blades"""
    r = np.random.default_rng(seed); O, ST = [], []
    for i in range(n):
        z = -r.uniform(31, 47); x = r.uniform(-1, 1)*(abs(z)*.78+2); H = r.uniform(7, 21)*(1+.014*(-z-31)); b = np.array([x, -1.0, z]); a = r.normal(0, .8)+(-.5*np.pi); lean = r.uniform(.18, .42)*H; k = np.linspace(0, 1, 40); dr = np.array([math.cos(a)*1.0, 0, abs(math.sin(a))]); P = b+np.stack([dr[0]*lean*k**2.2, H*(k-.30*k**3.2), dr[2]*lean*k**2.2], 1); ST.append(tube(P[::4], np.linspace(.05, .01, 10), 5)); m = int(1250*H/9); t = r.beta(2.6, 1.25, m)*.98+.02; j = np.clip((t*39).astype(int), 0, 38); c = P[j]+(P[j+1]-P[j])*(t*39-j)[:, None]; w = (.35+1.15*np.sin(np.pi*np.clip(t, 0, 1)**.8))*(H/10)
        hv = r.choice([.35, .8, 1.25], p=[.38, .34, .28])        # some stems carry much, some have shaken it off
        q = r.integers(0, 46, m); cx = r.normal(0, 1, (46, 3))*[1, .65, 1]; ct = r.random(46); off = cx[q]*w[:, None]*.72+r.normal(0, .17, (m, 3)); p = c+off; p[:, 1] -= .20*np.abs(off[:, 0])+.12*r.random(m); d = np.stack([off[:, 0]*.6+r.normal(0, .5, m), -.55-.9*r.random(m), off[:, 2]*.5+r.normal(0, .5, m)+.2], 1); u = np.stack([r.normal(0, .35, m), np.ones(m), r.normal(0, .35, m)], 1)
        top = np.clip((off[:, 1]/(w*.6)+.35*(off[:, 2]/w)+.4), 0, 1); sn = np.clip(1.9*top*np.clip(ct[q]*1.5-.42, 0, 1)*hv+r.normal(.06, .13, m), 0, 1); ao = np.clip(.16+.70*top+.22*(off[:, 2]/w), .05, 1)*np.clip(.40+.70*t, 0, 1); cl = field(p[:, 0]+40, p[:, 1]+3, 5, 3.4)*.6+field(p[:, 0]+40, p[:, 1]*1.3+3, 6, 1.25)*.4; k2 = np.clip((cl-.36)/.26, 0, 1); sn = np.clip(sn*(.10+1.45*k2), 0, 1); ao = ao*(.34+.92*k2); O.append(rows(p, d, u, r.uniform(.22, .50, m), r.uniform(.045, .085, m)*(1+.9*sn), np.stack([sn, ao, r.random(m), np.zeros(m)], 1)))
    return np.concatenate(O), np.concatenate(ST)
def twigs(p, d, L, r0, depth, r, T, leaves, sag=.12, snow=None):
    k = 7; P = [np.asarray(p, float)]; d = nz(np.asarray(d, float))
    for i in range(k): d = nz(d+r.normal(0, .13, 3)+[0, -sag*.12, 0]); P.append(P[-1]+d*L/k)
    P = np.array(P); T.append(tube(P, np.linspace(r0, r0*.62, k+1), 7 if r0 > .01 else 4)); snow is not None and r0 < .05 and snow.append(tube(P+[0, r0*.75, 0], np.linspace(r0, r0*.5, k+1)*.62, 4))
    if depth == 0:
        leaves.append(P[-3:]); return
    for _ in range(r.integers(2, 4)): j = r.integers(2, k+1); twigs(P[j], nz(d+r.normal(0, .55, 3)), L*r.uniform(.55, .80), r0*.60, depth-1, r, T, leaves, sag, snow)
def trees():
    T, SN, LV = [], [], []; r = np.random.default_rng(5); lv = []
    twigs((-3.35, 2.15, -3.9), (.75, .55, -.05), .95, .050, 4, r, T, lv, .1, SN); twigs((-3.1, 2.75, -4.1), (.95, .25, 0), .85, .026, 4, r, T, lv, .5, SN); twigs((-2.35, 4.15, -4.0), (.75, -.62, 0), .95, .022, 4, r, T, lv, .8, SN); twigs((-1.55, 4.25, -4.2), (.55, -.80, 0), .72, .015, 3, r, T, lv, .9, SN)
    for c in lv:
        m = 5; p = np.repeat(c, m, 0)+r.normal(0, .055, (len(c)*m, 3)); n = len(p); LV.append(rows(p, np.stack([r.normal(.2, .6, n), -.6-.5*r.random(n), r.normal(0, .5, n)], 1), r.normal(0, 1, (n, 3))+[0, 1, 0], r.uniform(.034, .072, n), r.uniform(.016, .028, n), np.stack([np.clip(r.normal(.05, .18, n), 0, .8), np.full(n, .35), r.random(n), np.ones(n)], 1)))
    # the bare shrub behind the pavilion
    B, BS, l2 = [], [], []; r = np.random.default_rng(9)
    for x, z in ((3.0, -8.6), (3.9, -8.9), (4.8, -8.4), (3.4, -9.4)):
        for _ in range(4): twigs((x, .1, z), (r.normal(0, .35), 1., r.normal(0, .2)), 1.25, .024, 4, r, B, l2, -.1, BS)
    # the little pine
    PT, PL = [], []; r = np.random.default_rng(4); o = np.array([-2.42, .12, -4.7]); tr = o+np.array([[.10, 0, 0], [.02, .22, .02], [-.05, .40, .02], [.04, .58, 0], [-.02, .78, -.02], [-.18, .92, 0], [-.34, 1.0, .02]]); PT.append(tube(tr, [.060, .052, .046, .042, .034, .024, .014], 9)); arms = [((.02, .74, 0), (.40, .90, .02), (.62, .86, .02)), ((-.05, .85, 0), (.12, 1.12, 0), (.24, 1.18, .02)), ((.03, .60, 0), (.34, .66, .06), (.52, .62, .05)), ((-.10, .90, 0), (-.24, 1.18, 0), (-.30, 1.24, 0))]
    for a in arms: PT.append(tube(o+np.array(a), [.026, .017, .008], 7))
    pads = [(-.36, 1.04, .02, .26, .075), (-.12, 1.20, 0, .27, .085), (.20, 1.19, .02, .25, .08), (.46, .92, .02, .27, .075), (.70, .85, .02, .18, .05), (.40, .665, .06, .22, .055), (-.56, .96, 0, .15, .05), (.02, 1.32, 0, .18, .06)]
    for x, y, z, a, h in pads:
        n = 3000; q = r.normal(0, 1, (n, 3)); q = q/np.linalg.norm(q, axis=1, keepdims=True)*r.random((n, 1))**.4; p = o+[x, y, z]+q*[a, h, a*.7]; lift = q[:, 1]; d = q*[1, .3, 1]+r.normal(0, .35, (n, 3))+[0, .55, 0]; PL.append(rows(p, d, r.normal(0, 1, (n, 3)), r.uniform(.035, .070, n), np.where(lift > .15, .011, .006), np.stack([np.clip(lift*1.5+r.normal(.10, .25, n), 0, 1), np.clip(.35+.5*lift, .08, 1), r.random(n), np.ones(n)], 1)))
    # low scrub under it
    n = 2600; p = np.stack([r.uniform(-3.6, -1.35, n), np.zeros(n), r.uniform(-4.6, -3.9, n)], 1); hh = .32*np.exp(-((p[:, 0]+3.2)/.9)**2)+.10; p[:, 1] = r.random(n)**.7*hh; PL.append(rows(p, r.normal(0, .7, (n, 3))+[0, .5, 0], r.normal(0, .5, (n, 3))+[0, 1, 0], r.uniform(.05, .10, n), r.uniform(.012, .026, n), np.stack([np.clip((p[:, 1]/hh)*1.0-.45+r.normal(0, .25, n), 0, 1), np.clip(.2+.6*p[:, 1]/hh, 0, 1), r.random(n), np.ones(n)], 1)))
    return np.concatenate(T+PT), np.concatenate(SN+BS), np.concatenate(LV+PL), np.concatenate(B)
# ---------------------------------------------------------------- light
NOISE = '''
float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(.8,.6,-.6,.8)*p*2.03+7.1;a*=.5;}return s;}
vec3 fogc(vec3 d){return mix(vec3(.40,.405,.425),vec3(.60,.60,.625),smoothstep(-.08,.42,d.y));}
vec3 fog(vec3 c,vec3 w,vec3 eye){float d=length(w-eye);vec3 v=(w-eye)/d;float k=1.-exp(-pow(d*.0185,1.25));k=max(k,.86*exp(-max(w.y+1.,0.)*.62)*smoothstep(17.,33.,d));return mix(c,fogc(v),k);}
'''
VS = '#version 430\nin vec3 p;in vec3 n;\n#ifdef I\nin vec3 o;in vec3 X;in vec3 Y;in vec3 Z;in vec4 e;\n#endif\nuniform mat4 VP,M;uniform float T,refl;out vec3 w;out vec3 N;out vec4 E;void main(){vec3 q=p;vec3 m=n;E=vec4(0);\n#ifdef I\nfloat s=sin(T*1.7+o.x*.6+e.z*3.)*.5+sin(T*.9+o.x*.25+o.y*.3);q=o+X*p.x+Y*p.y+Z*p.z+vec3(s*.03,0,0)*(1.-e.w*.8);m=normalize(Y);if(m.y<0.)m=-m;E=e;\n#else\nq=(M*vec4(p,1)).xyz;m=mat3(M)*n;if(refl>.5){q.y=-2.-q.y;float d=-1.-q.y;q.x+=sin(q.y*16.+T*3.)*.05*min(d*2.,1.);}\n#endif\nw=q;N=m;gl_Position=VP*vec4(q,1);}'
FS = '#version 430\nin vec3 w;in vec3 N;in vec4 E;uniform vec3 eye;uniform int mat;uniform float refl;out vec4 o;'+NOISE+'''
void main(){vec3 n=normalize(N);vec3 v=normalize(eye-w);if(dot(n,v)<0.&&mat!=2)n=-n;float sky=.5+.5*n.y;vec3 c;
 if(mat==0){float g=vn(vec2((w.x+w.z)*42.,w.y*2.2))*.6+vn(vec2((w.x-w.z)*90.,w.y*7.))*.4;vec3 a=vec3(.030,.027,.028)*(.6+.9*g);float edge=pow(1.-max(dot(n,v),0.),3.);float open=smoothstep(3.6,.4,w.y);c=a*(.35+1.1*sky)+vec3(.10,.10,.108)*(edge*.55+.16*g*max(-n.x,0.))*open;}
 else if(mat==1){float g=vn(w.xz*38.+w.y*20.);c=vec3(.86,.87,.90)*(.50+.55*sky)*(.86+.2*g);}
 else if(mat==2){float s=smoothstep(.34,.60,E.x);vec3 lf=mix(vec3(.040,.044,.038),vec3(.115,.125,.105),E.z)*(.45+1.2*E.y);vec3 sn=vec3(.93,.94,.96)*(.42+.62*E.y);c=mix(lf,sn,s);}
 else if(mat==3){float g=fbm(w.xy*3.+w.z)*.7+vn(w.xy*55.+w.z*30.)*.3;c=vec3(.125,.120,.118)*(.45+1.1*g)*(.45+.8*sky);if(n.y>.6)c=mix(c,vec3(.72),.35*step(.45,g));}
 else if(mat==4){c=vec3(.050,.046,.045)*(.5+.9*sky);}
 else if(mat==6){float a=dot(n,v);c=vec3(.40,.022,.020)*(.50+.70*sky);if(N.y*sign(dot(N,v))<0.)c=vec3(.24,.018,.016);}
 else if(mat==7){c=vec3(.115,.113,.122)*(.40+.95*sky);}
 c=fog(c,w,eye);if(refl>.5){float k=.50+.25*vn(vec2(w.x*9.,w.y*14.));c=mix(c*.85,vec3(.40,.40,.415),k);}o=vec4(c,1);}'''
VQ = '#version 430\nout vec2 u;void main(){u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(u*2.-1.,.99999,1);}'
FB = '#version 430\nin vec2 u;out vec4 o;uniform mat4 iVP;uniform vec3 eye;uniform float T;uniform int far;'+NOISE+'''
float bank(vec2 q){return fbm(q*.22)*.55+fbm(q*.75+3.)*.30+fbm(q*2.6+9.)*.15;}
void main(){vec4 h=iVP*vec4(u*2.-1.,.5,1);vec3 d=normalize(h.xyz/h.w-eye);vec3 c;
 if(d.y<-.002&&eye.y+d.y*(29./max(-d.z,.05))<-1.){float t=(-1.-eye.y)/d.y;vec3 w=eye+d*t;float r=vn(vec2(w.x*3.5+T*.4,w.z*.8-T*.7))*.5+vn(vec2(w.x*9.,w.z*2.2+T))*.5;vec3 m=vec3(.30,.30,.315)*(.80+.35*fbm(vec2(w.x*.16,w.z*.05+3.)))+.045*(r-.5);c=mix(m,vec3(.44,.44,.46),smoothstep(-15.,-29.,w.z)*.95);c=fog(c,w,eye);}
 else{vec3 w=eye+d*(50./max(-d.z,.05));float b=bank(w.xy+vec2(0,2.));float cl=smoothstep(.44,.66,b+.10*vn(w.xy*3.1));c=mix(vec3(.035,.037,.036),vec3(.30,.305,.315),cl);c=fog(c,w,eye);}
 o=vec4(c,1);}'''
VF = '#version 430\nin vec3 o;in vec4 e;uniform mat4 VP;uniform vec3 eye,R;uniform float T,px;uniform vec3 fall;out vec2 u;out float a;void main(){vec3 bx=vec3(26.,15.,1.);vec3 q=o;q.xy=mod(q.xy+fall.xy*T*(.8+.4*e.x)+vec2(sin(T*1.3+e.y*9.)*.10,0.)-vec2(-13.,-2.5),bx.xy)+vec2(-13.,-2.5);q.x*=max(-q.z*.11,.35)*1.;vec2 k=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);vec4 c0=VP*vec4(q,1);float d=c0.w;vec3 st=normalize(fall+vec3((e.y-.5)*1.4,0,0))*length(fall)*(.0115+.012*e.z);float r=mix(.0020,.0044,e.w*e.w);float cr=max(-q.z<2.9?(2.9+q.z)*.006:0.,0.);r+=cr;float mn=px*d*.62;a=min(r/mn,1.)*mix(.50,.95,e.z)*(cr>0.?.0024/r*2.:1.);r=max(r,mn);vec3 s=normalize(cross(st,q-eye));vec3 w=q+s*k.x*r+st*.5*k.y+normalize(st)*k.y*r;u=k;gl_Position=VP*vec4(w,1);a*=smoothstep(.5,1.1,d)*mix(1.,.50,smoothstep(12.,32.,d));}'
FF = '#version 430\nin vec2 u;in float a;out vec4 o;void main(){float m=smoothstep(1.,.35,abs(u.x))*smoothstep(1.,.45,abs(u.y));o=vec4(vec3(.90,.905,.93)*m*a,m*a);}'
FP = '#version 430\nin vec2 u;out vec4 o;uniform sampler2D S,B;uniform float T;uniform vec2 px;'+NOISE+'''
void main(){vec2 p=(u-.5);vec3 c=texture(S,u).rgb;vec3 b=texture(B,u).rgb;c+=max(b-.42,0.)*.34;c=mix(c,b,.05);c*=1.-.42*dot(p,p)*1.4;float l=dot(c,vec3(.3,.55,.15));c=mix(vec3(l),c,1.15);c=mix(c,c*vec3(.985,1.,.985),1.);c=pow(clamp(c,0.,4.),vec3(1./1.55));c=c*c*(3.-2.*c)*.45+c*.55;c=(c-.045)*1.12;c=mix(vec3(.020,.019,.024),vec3(.965,.965,.97),clamp(c,0.,1.));float g=hs(u/px+T*61.)-.5;c+=g*.030*(1.-.6*l);o=vec4(c,1);}'''
def look(e, g): f = nz(np.asarray(g, float)-e); s = nz(np.cross(f, [0, 1., 0])); u = np.cross(s, f); m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = s, u, -f; m[:3, 3] = -m[:3, :3]@e; return m
def persp(fov, a, n=.1, f=200.): k = 1/math.tan(fov/2); m = np.zeros((4, 4)); m[0, 0], m[1, 1], m[2, 2], m[2, 3], m[3, 2] = k/a, k, (f+n)/(n-f), 2*f*n/(n-f), -1; return m
class Garden:
    def __init__(s, W, H, ss=2):
        s.W, s.H, s.ss = W, H, ss; c = s.c = mg.create_standalone_context(require=430, backend='egl'); w, h = W*ss, H*ss; ins = lambda v: v.replace('#version 430\n', '#version 430\n#define I\n'); s.p = {0: c.program(vertex_shader=VS, fragment_shader=FS), 1: c.program(vertex_shader=ins(VS), fragment_shader=FS)}; s.pb = c.program(vertex_shader=VQ, fragment_shader=FB); s.pf = c.program(vertex_shader=VF, fragment_shader=FF); s.pp = c.program(vertex_shader=VQ, fragment_shader=FP); s.items = []
        s.col = c.texture((w, h), 4, dtype='f2'); s.fb = c.framebuffer([s.col], c.depth_renderbuffer((w, h))); s.low = [c.texture((W//4, H//4), 4, dtype='f2') for _ in range(1)]; s.out = c.framebuffer([c.texture((W, H), 3)]); s.leaf = c.buffer(LEAF.tobytes()); s.q = c.vertex_array(s.pb, []); s.qp = c.vertex_array(s.pp, [])
        a, b = pavilion(); s.add(a, 0); s.add(b, 1); a, b = railing(); s.add(a, 3); s.add(b, 1); L, st = plumes(); s.inst(L, 2); s.add(st, 4); a, b, l, sh = trees(); s.add(a, 4); s.add(b, 1); s.add(sh, 4); s.inst(l, 2); s.add(box((0, -.06, -2.6), (16, .10, 5.2)), 3); r = np.random.default_rng(2); n = 300000; z = -(2.2+31*r.random(n)**.95); F = np.column_stack([r.uniform(-13, 13, n), r.uniform(-2.5, 12.5, n), z, r.random((n, 4))]).astype('f4'); s.nf = n; s.boat = [(c.vertex_array(s.p[0], [(c.buffer(V.astype('f4').tobytes()), '3f 3f', 'p', 'n')]), m_) for V, m_ in boat()]; s.vf = c.vertex_array(s.pf, [(c.buffer(F.tobytes()), '3f 4f/i', 'o', 'e')])
    def add(s, V, mat): V = V.astype('f4'); s.items.append((s.c.vertex_array(s.p[0], [(s.c.buffer(V.tobytes()), '3f 3f', 'p', 'n')]), mat, 0, 1))
    def inst(s, O, mat): s.items.append((s.c.vertex_array(s.p[1], [(s.leaf, '3f 12x', 'p'), (s.c.buffer(O.tobytes()), '3f 3f 3f 3f 4f/i', 'o', 'X', 'Y', 'Z', 'e')]), mat, 1, len(O)))
    def frame(s, t, eye=(0, 1.5, 0), at=(0, 2.95, -10), fov=.70, her=None):
        c = s.c; eye = np.asarray(eye, float); VP = persp(fov, s.W/s.H)@look(eye, at); put = lambda p, **k: [setattr(p[n], 'value', v) if not isinstance(v, np.ndarray) else p[n].write(v.astype('f4').tobytes()) for n, v in k.items() if n in p]; e3 = tuple(map(float, eye)); s.fb.use(); s.fb.clear(0, 0, 0, 1, depth=1.); c.enable_only(mg.NOTHING); put(s.pb, iVP=np.linalg.inv(VP).T, eye=e3, T=float(t)); s.q.render(vertices=3); c.enable_only(mg.DEPTH_TEST)
        I4 = np.eye(4)
        for va, m, i, n in s.items: p = s.p[i]; put(p, VP=VP.T, eye=e3, T=float(t), mat=m, refl=0., M=I4); va.render(instances=n) if i else va.render()
        if her is not None:                                                      # x, z, heading: she drifts on the water
            x, z, a = her; M = np.eye(4); M[:3, :3] = rot(.012*math.sin(t*.9), a, .016*math.sin(t*1.15)); M[:3, 3] = (x, -1.02+.015*math.sin(t*1.3), z)
            for rf in (1., 0.):
                for va, m in s.boat: put(s.p[0], VP=VP.T, eye=e3, T=float(t), mat=m, refl=rf, M=M.T); va.render()
        c.enable_only(mg.DEPTH_TEST | mg.BLEND); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; s.fb.depth_mask = False; put(s.pf, VP=VP.T, eye=e3, T=float(t), px=2*math.tan(fov/2)/s.H, fall=(1.05, -5.2, 0.)); s.vf.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nf); s.fb.depth_mask = True
        c.enable_only(mg.NOTHING); s.col.build_mipmaps(); s.col.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; im = np.frombuffer(s.col.read(), 'f2').reshape(s.H*s.ss, s.W*s.ss, 4)[..., :3].astype('f4'); lo = cv2.resize(im, (s.W//4, s.H//4), interpolation=cv2.INTER_AREA); lo = np.dstack([cv2.GaussianBlur(lo, (0, 0), 7), np.ones(lo.shape[:2], 'f4')]); s.low[0].write(lo.astype('f2').tobytes()); s.out.use(); s.col.use(0); s.low[0].use(1); put(s.pp, S=0, B=1, T=float(t), px=(1/s.W, 1/s.H)); s.qp.render(vertices=3); return np.frombuffer(s.out.read(components=3, alignment=1), 'u1').reshape(s.H, s.W, 3)[::-1]
def shot(t): k = t/8; k = k*k*(3-2*k); return dict(eye=(-.34+.62*k, 1.50+.03*math.sin(t*.5), .30-.55*k), at=(-.10+.25*k, 2.86-.10*k, -10), her=(-4.0+.30*t, -22.5, .10))
if __name__ == '__main__':
    a = sys.argv[1:]; W, H = (int(a[2]), int(a[3])) if len(a) > 3 else (1280, 720); g = Garden(W, H)
    if a[0].endswith('.jpg'): q = shot(float(a[1])); (len(a) > 4) and q.update(her=None); cv2.imwrite(a[0], g.frame(float(a[1]), **q)[..., ::-1], [1, 94])
    else:
        import subprocess; t0 = time.time(); n = int(float(a[1])*24); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'h264_nvenc', '-preset', 'p7', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-maxrate', '60M', '-bf', '0', '-pix_fmt', 'yuv420p', a[0]], stdin=subprocess.PIPE)
        for i in range(n): p.stdin.write(g.frame(i/24, **shot(i/24)).tobytes()); (i % 24 == 0) and print(i, round(time.time()-t0, 1), flush=True)
        p.stdin.close(); p.wait(); print('done', round(time.time()-t0, 1))
