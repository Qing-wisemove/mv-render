"""zhen.py : one map for the whole film. The canal runs along x; the landing and the round gate are at 0, the covered walk to its right, the stone bridge at 26;
to the left the water gallery among the lotus (-24, 3), and at the end of the water the pavilion on its spur (-43, -5). Behind the gate there is a real courtyard.
Everything here is plain geometry, rows of (material, vertices)"""
import math, numpy as np
from math import pi, sin, cos
import kit, jia, sets, trees
from kit import box, beam, tube, grid, lathe, rot, nz
SHUI, TING = np.array([-24., 0., 0.]), np.array([-43., 0., -5.])

# ---------------------------------------------------------------- behind the round gate
def _tai(p, H, seed):
    """a Taihu stone: a lean stack of worn lobes with hollows eaten through its sides"""
    r = np.random.default_rng(seed); B = []; n = 6
    for i in range(n):
        f = i/(n-1); c = np.array(p, float)+[.17*H*sin(2.3*f+seed)*f, H*(.10+.80*f), .10*H*cos(3.1*f+seed)*f]; k = H*np.interp(f, [0, .25, .6, 1], [.27, .20, .25, .13])
        a = r.uniform(0, 6.28, 8)
        def lobe(u, v, c=c, k=k, a=a):
            th, ph = u*2*pi, (v-.5)*pi; d = 1+.24*np.sin(2*th+a[0])*np.cos(ph)+.20*np.sin(3*th+a[1]+2.6*ph)+.15*np.sin(5*th+a[2]-4*ph)+.09*np.sin(9*th+a[3]+7*ph)-.42*np.exp(-((np.sin((th-a[4])/2)/.24)**2+((ph-.15*a[5]+.4)/.30)**2))
            return np.stack([k*d*np.cos(ph)*np.cos(th)*1.05, k*d*np.sin(ph)*1.12, k*d*np.cos(ph)*np.sin(th)*.72], -1)+c
        B.append((3, grid(lobe, 33, 19)))
    for j in range(5): q = np.array(p)+[r.normal(0, .5)*H*.6, .02, r.normal(0, .3)*H*.6]; B.append((3, jia._rock(q, r.uniform(.10, .22)*H*.6, r)))
    return B
def _slab_path(P, seed, y):
    """stepping stones, each cut a little differently"""
    r = np.random.default_rng(seed); P = np.asarray(P, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); B = []; s = .25
    while s < d[-1]:
        x, z = np.interp(s, d, P[:, 0]), np.interp(s, d, P[:, 1]); w = r.uniform(.72, 1.05); B.append((3, box((x+r.normal(0, .03), y+r.uniform(-.008, .012), z), (w, .075, r.uniform(.44, .56)), 0., r.normal(0, .07), 0.))); s += r.uniform(.60, .72)
    return B
def _hall(z, x0, x1, y, winter):
    """the hall at the back: a deep porch, posts on drum stones, lattice doors with paper, a tiled roof"""
    B = [(3, box(((x0+x1)/2, y+.17, z-.6), (x1-x0+.9, .34, 4.4))), (3, box(((x0+x1)/2, y+.085, z+1.85), (3.2, .17, .55))), (5, box(((x0+x1)/2, y+1.95, z-1.45), (x1-x0, 3.2, .16)))]; S = []; n = int(round((x1-x0)/1.9)); X = np.linspace(x0, x1, n+1); f = y+.34
    for x in X:
        B += [(9, tube([(x, f, z+1.15), (x, f+2.95, z+1.15)], .095, 14)), (3, lathe([(.14, 0), (.17, .06), (.16, .13), (.11, .17)], 1, 1, 14)+np.r_[x, f, z+1.15, 0, 0, 0][None]), (9, box((x, f+1.45, z-.30), (.15, 2.9, .15)))]
        for q in (-1, 1): B.append((9, beam((x, f+2.42, z+1.15), (x+q*.46, f+2.86, z+1.15), .06, .08)))
    for a, h, w in ((2.93, .20, .16), (2.66, .09, .07)): B.append((9, box(((x0+x1)/2, f+a, z+1.15), (x1-x0+.4, h, w))))
    B.append((9, box(((x0+x1)/2, f+2.72, z-.30), (x1-x0, .16, .12))))
    for a, b in zip(X[:-1], X[1:]):
        for k in range(2):
            c = a+(b-a)*(k+.5)/2; w = (b-a)/2-.10; B.append((28, box((c, f+1.62, z-.33), (w-.04, 1.75, .02)))); B.append((9, box((c, f+.40, z-.31), (w, .72, .05))))
            for g in np.linspace(-.5, .5, 5): B.append((9, box((c+g*w, f+1.62, z-.30), (.026, 1.78, .03))))
            for g in np.linspace(-.5, .5, 7): B.append((9, box((c, f+1.62+g*1.75, z-.30), (w, .024, .03))))
    zr, yr, ye = z-.9, f+4.35, f+3.02
    # Enclose the room behind the screens. Leave the front porch open.
    B.append((5,box(((x0+x1)/2,f+1.52,z-2.61),(x1-x0,3.08,.24))))
    for x in X:
        B.extend([(9,box((x,f+1.56,z-2.46),(.16,3.14,.16))),
                  (9,box((x,ye-.06,z-.65),(.15,.19,3.85))),
                  (9,box((x,(ye+yr)/2,zr),(.13,yr-ye,.13)))])
    for x,side in ((x0,-1),(x1,1)):
        B.append((5,box((x,f+1.51,z-1.46),(.18,3.04,2.48))))
        for end in (z+1.22,z-2.7):
            def panel(u,v):
                zz=zr+(end-zr)*u
                span=3.05 if end>zr else 2.5
                h=ye+(yr-ye)*(1-np.abs(zz-zr)/span)**1.5
                return np.stack([0*u+x,ye-.10+v*(h-ye+.10),zz],-1)
            V=grid(panel,15,2)
            V[:,3:6]=[side,0,0]
            B.append((5,V))
    for s, zz in ((1, z+2.15), (-1, z-3.4)):
        def sl(u, v, s=s, zz=zz): return np.stack([x0-.7+(x1-x0+1.4)*u, ye+(yr-ye)*v**1.5+.26*np.abs(2*u-1)**5*(1-v), zz+(zr-zz)*v], -1)
        V = grid(sl, 41, 9); V[:, 3:6] *= np.where(V[:, 4:5] < 0, -1, 1); B.append((9, V)); v = np.linspace(0, 1, 9)
        if winter: W = grid(lambda u, v: sl(u, v)+[0, .075, 0], 61, 9); W[:, 3:6] *= np.where(W[:, 4:5] < 0, -1, 1); S.append((26, W))
        for u in np.arange(.004, 1., .20/(x1-x0+1.4)): P = sl(u+0*v, v)+[0, .03, 0]; B.append((9, tube(P, .036, 5)))
    B.append((9, tube([(x0-.8, yr+.42, zr), (x0-.55, yr+.14, zr), ((x0+x1)/2, yr+.08, zr), (x1+.55, yr+.14, zr), (x1+.8, yr+.42, zr)], .085, 8)))
    return B, S
def yard(winter):
    """paving, path, stones, a table for two, a water jar, a stone lamp, side walls and the hall at the back. Only the plain materials, so every lens of the film can draw it"""
    y = .955; r = np.random.default_rng(77); B = [(3, box((0, y-.06, -20.2), (13.4, .12, 13.6)))]; S = []
    B += _slab_path([(0, -13.7), (.15, -15.2), (-.55, -16.6), (-.35, -18.2), (.35, -19.6), (.1, -21.0)], 5, y+.02); h, s = _hall(-23.4, -5.7, 5.7, y, winter); B += h; S += s
    B += [(3, rockery([(2.35, -16.1, 1.95, .46), (3.35, -16.7, 1.15, .42), (1.65, -16.6, .75, .34)], 3, .035, -.12)+np.float32([0, y, 0, 0, 0, 0])), (3, rockery([(-4.6, -20.0, 2.3, .55), (-3.7, -20.3, 1.2, .42)], 9, .045, -.12)+np.float32([0, y, 0, 0, 0, 0]))]
    T = np.array([-2.35, y, -16.7]); B.append((3, lathe([(.0, .74), (.47, .74), (.50, .71), (.49, .66), (.20, .60), (.13, .42), (.15, .16), (.27, .03), (.27, 0)], 1, 1, 30)+np.r_[T, 0, 0, 0][None]))
    for a in (.35, 2.1, 3.7, 5.2): B.append((3, lathe([(0, .44), (.17, .44), (.20, .40), (.225, .24), (.20, .06), (.17, 0)], 1, 1, 20)+np.r_[T+[.86*cos(a), 0, .86*sin(a)], 0, 0, 0][None]))
    B += [(28, lathe([(0, .055), (.030, .055), (.040, .030), (.018, 0)], 1, 1, 14)+np.r_[T+[dx, .74, dz], 0, 0, 0][None]) for dx, dz in ((.16, .10), (-.17, -.06))]
    J = np.array([1.25, y, -14.75]); B.append((3, lathe([(.30, .50), (.40, .60), (.42, .57), (.44, .40), (.40, .20), (.29, .03), (.27, 0)], 1, 1, 34)+np.r_[J, 0, 0, 0][None])); B.append((9, lathe([(0, .52), (.36, .52)], 1, 1, 24)+np.r_[J, 0, 0, 0][None]))
    L = np.array([-1.45, y, -14.9]); B.append((3, lathe([(.24, 0), (.24, .09), (.13, .15), (.085, .30), (.085, .72), (.17, .80), (.19, .86)], 1, 1, 6)+np.r_[L, 0, 0, 0][None])); B += [(3, box(L+[q*.115, 1.01, w*.115], (.045, .30, .045))) for q in (-1, 1) for w in (-1, 1)]; B.append((3, lathe([(.31, 1.14), (.30, 1.18), (.10, 1.36), (.045, 1.46), (0, 1.50)], 1, 1, 6)+np.r_[L, 0, 0, 0][None])); B.append((28, box(L+[0, 1.00, 0], (.17, .24, .17))))
    for x in (-6.62, 6.62):
        B.append((5, box((x, y+1.35, -18.5), (.30, 2.7, 10.2)))); B.append((9, tube([(x, y+2.86, -13.5), (x, y+2.86, -23.6)], .14, 8)))
        if winter: S.append((26, tube([(x, y+2.96, -13.5), (x, y+2.96, -23.6)], .12, 8)))
    for x0, x1, zz in ((-6.3, -4.4, -15.3), (4.4, 6.3, -18.7)):       # low hedges by the walls
        for i in range(26): p = np.array([r.uniform(x0, x1), y+r.uniform(.12, .42), zz+r.normal(0, .22)]); B.append((22, tube([p-[0, .3, 0], p+[r.normal(0, .10), .22, r.normal(0, .10)]], [.010, .003], 5)))
    if winter:
        S.append((26, sets.lumpy(-6.5, 6.5, -21.2, -13.45, y-.005, .085, 41, .13)))
        for q, a, b in ((T, .50, .745), (J, .40, .60)): S.append((26, lathe([(0, b+.085), (a*.55, b+.075), (a*.92, b+.04), (a, b)], 1, 1, 26)+np.r_[q, 0, 0, 0][None]))
        S.append((26, lathe([(0, 1.60), (.09, 1.50), (.27, 1.25), (.31, 1.17)], 1, 1, 18)+np.r_[L, 0, 0, 0][None]))
        for p, h in (((2.35, y, -16.1), 1.75), ((3.25, y, -16.9), 1.05)): S.append((26, lathe([(0, .10), (.13*h, .06), (.17*h, -.02)], 1, .8, 16)+np.r_[p[0]+.17*h*.75, p[1]+h*1.02, p[2], 0, 0, 0][None]))
    return [(np.concatenate([np.asarray(V, float)[:, :6] for m, V in B+S if m == k]).astype('f4'), k) for k in sorted({m for m, V in B+S})]
def petals(n=2600, seed=9):
    """fallen blossom on the paving of the courtyard, flat little triangles (material 11)"""
    r = np.random.default_rng(seed); c = np.stack([r.normal(0, 2.8, n).clip(-6.3, 6.3), .965+0*r.random(n), -13.7-8.6*r.random(n)**.8], 1); a = r.uniform(0, 6.28, n); s = r.uniform(.012, .024, n); V = []
    for d in (0, 2.0, 4.1): V.append(c+np.stack([s*np.cos(a+d)*1.2, .004*r.random(n), s*np.sin(a+d)], 1))
    P = np.stack(V, 1).reshape(-1, 3); return np.column_stack([P, np.tile([0, 1., 0], (len(P), 1))]).astype('f4')
def things(s, season):
    """for lian.hang: the courtyard goes wherever the gate goes"""
    if not hasattr(s, 'yard_'): s.yard_ = {}
    w = season == 3
    if w not in s.yard_: s.yard_[w] = [(s.mesh(V), m) for V, m in yard(w)]
    O = [(v, m, np.eye(4), True) for v, m in s.yard_[w]]
    if season == 0:
        if 'p' not in s.yard_: s.yard_['p'] = s.mesh(petals())
        O.append((s.yard_['p'], 11, np.eye(4), False))
    return O

# ---------------------------------------------------------------- banks and far trees
def shore(x0, x1, z, face, seed, y=0., rocks=True):
    """dressed bank with reeds and boulders. face +1 looks towards +z, -1 the other way. rows of leaves in the second place"""
    if face > 0: B, q = jia.revet(x0, x1, z, z+.60, seed, rocks); F = 1.
    else: B, q = jia.revet(-x1, -x0, -z, -z+.60, seed, rocks); F = -1.
    O = []
    for m, V in B:
        V = np.array(V, float)
        if F < 0: V[:, [0, 2, 3, 5]] *= -1
        V[:, 1] += y; O.append((m, V))
    q = np.array(q, float)
    if F < 0: q[:, [0, 2, 3, 5, 6, 8, 9, 11]] *= -1
    q[:, 1] += y; return O, q.astype('f4')
def crowns(L, seed=4, n=620, size=.17):
    """trees for the distance: real limbs, the leaf or blossom as little cards on the twigs. wood (22), cards"""
    r = np.random.default_rng(seed); W, C = [], []
    for x, y, z, k, sd, a in L:
        w, sn, f = sets.base(sd); M = rot(0, a, 0)*k; o = np.array([x, y, z]); W.append(np.column_stack([w[:, :3]@M.T+o, w[:, 3:6]@M.T/k])); q = f[r.permutation(len(f))[:n], :3]@M.T+o; m = len(q); c = q.mean(0); N = nz(q-c+[0, .4*k, 0]); u = nz(np.cross(N+r.normal(0, .6, (m, 3)), r.normal(0, 1, (m, 3)))); v = np.cross(N, u); s = size*k*r.uniform(.6, 1.25, (m, 1))
        T = np.stack([q-u*s, q+u*s*.9+v*s*.3, q+v*s, q-u*s, q+v*s, q-v*s*.8-u*s*.1], 1).reshape(-1, 3); C.append(np.column_stack([T, np.repeat(N, 6, 0)]))
    return np.concatenate(W), np.concatenate(C)

# ---------------------------------------------------------------- the two landmarks in the water
def tiled(V, k=4.):
    V = np.asarray(V, float); return np.column_stack([V[:, :6], V[:, 0], V[:, 1]*2.2-V[:, 2]*.6, np.full(len(V), k)])
def spur():
    """the pavilion at the end of the water: its low terrace, a landing, rocks, a railing"""
    import film3_a as A
    B = [(m, np.asarray(V, float)+np.r_[TING, 0, 0, 0][None]) for V, m in A.hall((0., .62, 0.), 1.15, .62)]; B = [(m if m != 36 else 57, V if m != 36 else tiled(V)) for m, V in B]
    x, z = TING[0], TING[2]; B.append((3, box((x-3., .06, z-1.2), (17., .98, 8.4))))
    for a, b, zz, f, sd in ((x-11.5, x+5.5, z+3.0, 1, 21), (x-11.5, x+5.5, z-5.4, -1, 22)): q, _ = shore(a, b, zz, f, sd, -.52); B += q
    B += jia.turned(jia.revet(-4.2,4.2,0,.42,23)[0],-pi/2,np.array([x-11.5,-.52,z-1.2]))
    r = np.random.default_rng(12)
    for i in range(26): t = r.uniform(-1, 1); B.append((99, jia._rock(np.array([x+5.6+.5*r.random(), r.uniform(-.1, .2), z-1.2+4.*t]), r.uniform(.25, .62), r)))
    for i in range(4): B.append((99, box((x+1.8, .40-.17*i, z+3.2+.34*i), (2.6, .34, .5))))
    return B, [(x-6.2, .5, z+.4, 1.9, 13, .4), (x+4.0, .5, z-2.6, 1.7, 8, 2.1), (x-9.5, .5, z-3., 2.0, 5, 4.)]
def gallery(pads=True):
    """the covered gallery that stands in the lotus: the same timbers as in the rain"""
    import film3_c as C
    V = np.asarray(C.eaves()[0][0][0], float)[:, :6]; V[:, :3] += SHUI; B = [(9, V)]
    for q in (-1, 1): B.append((57, tiled(grid(lambda u, v, q=q: np.stack([(u-.5)*15.8, 4.255-1.14*np.sqrt(v)+.55*((u-.5)*2)**6, 2.02+q*2.46*v], -1)+SHUI, 65, 21))))
    # the half that looks at the town: deck, posts, rail and beams once more, turned round the ridge, so the house stands on its own from every side
    Z = 2.02; T = np.asarray(C.eaves(True), float)[:, :6].copy(); T[:, 2] = 2*Z-T[:, 2]; T[:, 5] *= -1; T = T.reshape(-1, 3, 6)[:, ::-1].reshape(-1, 6); O = [box((0, .10, Z), (15.8, .38, .26))]
    for x in (-6.7, -4.8, -2.27, 2.27, 4.8, 6.7): O += [box((x, 2.90, Z), (.17, .22, 2.9)), tube([(x, 2.95, Z), (x, 4.12, Z)], .075, 10), box((x, 3.46, Z), (.13, .15, 1.75))] + [tube([(x, 2.95, Z+q*.80), (x, 3.50, Z+q*.80)], .06, 8) for q in (-1, 1)]
    for x in (-6.7, -4.8, -2.27, 2.27, 4.8, 6.7):                       # feet of split stone down into the water
        for z in (.60, 3.44): B.append((3, box(SHUI+[x, -.46, z], (.52, .76, .52))))
    under = lambda x, v: 4.18-1.14*np.sqrt(v)+.55*(abs(x)/7.9)**6
    for q in (-1, 1):
        for h, k in ((.50, .082), (1.01, .082)): O.append(box((q*7.62, h, Z), (.073, k, 4.1)))
        for z in np.linspace(.0, 4.04, 26): O.append(box((q*7.62, .756, z), (.048, .562, .034)))
        for z in (-.03, 4.07): O.append(tube([(q*7.62, .28, z), (q*7.62, 1.10, z)], .055, 8))
        for g in (-1, 1):
            O.append(grid(lambda u, v, q=q, g=g: np.stack([0*u+q*6.72, 3.00+(under(6.72, u**2)-3.00)*v, Z+g*2.40*u**2], -1), 24, 3))          # boards that close the gable
            for x, d, w in ((7.93, .30, .05),): O.append(grid(lambda u, v, q=q, g=g: np.stack([0*u+q*x, under(x, u**2)+.05-d*v, Z+g*2.46*u**2], -1), 30, 3))
            e = np.linspace(0, 1, 26)**2; V_ = tiled(tube(np.stack([0*e+q*7.86, under(7.86, e)+.13, Z+g*2.47*e], 1), .085, 9), 5.); V_[:, :3] += SHUI; B.append((57, V_))
    w = np.linspace(-8., 8., 80); V_ = tiled(tube(np.stack([w, 4.31+.73*(w/8)**6, 0*w+Z], 1), .115, 10), 5.); V_[:, :3] += SHUI; B.append((57, V_))
    O = np.concatenate([T]+[np.asarray(o, float)[:, :6] for o in O]); O[:, :3] += SHUI; B.append((9, O))
    r = np.random.default_rng(3); P = []
    for i in range(520 if pads else 0):
        c = SHUI+[r.uniform(-13, 13), .10+.55*r.random()**2, r.uniform(5.2, 11.3)]; k = r.uniform(.20, .46); a = np.linspace(0, 2*pi, 12); u = nz(np.array([.3*r.normal(), 1., .3*r.normal()])); e = nz(np.cross(u, [0, 0, 1.])); g = np.cross(u, e); ring = c+k*(np.cos(a)[:, None]*e+np.sin(a)[:, None]*g)+u*.05
        for p, q in zip(ring[:-1], ring[1:]): P += [np.r_[c, u], np.r_[q, u], np.r_[p, u]]
    P = np.array(P)
    if pads: B.append((57, np.column_stack([P, P[:, 0], P[:, 2], np.full(len(P), -1.)])))
    for x in (-5.52, -3.74, -2.1, 2.1, 3.74, 5.52): B += jia.lantern(SHUI+[x, 2.24, 3.92], .9)
    for x in (-5.52, -2.1, 2.1, 5.52): B += jia.lantern(SHUI+[x, 2.24, .12], .9)
    return B

def island(x, z, w, d, top, seed):
    """a piece of land in the distance with dressed banks all round"""
    B = [(3, box((x, top-.75, z), (w-.5, 1.5, d-.5)))]; y = top-1.0
    for f, zz, a, b in ((1, z+d/2-.3, x-w/2, x+w/2), (-1, z-d/2+.3, x-w/2, x+w/2)): B += shore(a, b, zz, f, seed+f, y)[0]
    for q in (-1, 1): B += jia.turned(jia.revet(-d/2+.3, d/2-.3, w/2-.3, w/2+.3, seed+5+q)[0], q*pi/2, np.array([x, y, z]))
    return B
def marks():
    """rows for the far picture: the pavilion, and by itself the gallery with its lotus"""
    g, h = gallery(True), gallery(False); return spur()[0], h, [q for q in g if q[0] == 57 and len(q[1]) == max(len(p[1]) for p in g if p[0] == 57)]          # the lens in the rain draws real lotus itself

def low(x0, x1, z, top, seed, steps=(), gap=()):
    """a low bank facing +z whose top lies at y = top: two courses of split stone, none in line with the next, boulders in the shallows, reeds between them"""
    r = np.random.default_rng(seed); B = []; P, D, L, W = [], [], [], []; free = lambda x: not any(a < x < b for a, b in gap) and not any(abs(x-c) < 1.35 for c in steps)
    x = x0
    while x < x1-.1:
        w = min(r.uniform(.55, 1.25), x1-x); d = r.uniform(.42, .62); B.append((99, box((x+w/2, top-.085+r.uniform(-.012, .0), z-.20+r.uniform(-.05, .05)), (w-.018, .17, d), 0., r.normal(0, .012), r.normal(0, .006)))); x += w
    x = x0-.2
    while x < x1:
        w = r.uniform(.45, 1.05); h = r.uniform(.20, .30)
        if free(x+w/2) and r.random() < .93: B.append((99, box((x+w/2, top-.17-h/2+r.uniform(-.02, .02), z+.05+r.uniform(-.03, .10)), (w-.02, h, r.uniform(.34, .52)), 0., r.normal(0, .04), r.normal(0, .02))))
        x += w
    B.append((99, box(((x0+x1)/2, top-.65, z-.12), (x1-x0, .9, .30)))); x = x0+r.uniform(0, .6)
    while x < x1:                                     # boulders in families, a large one with its children
        if free(x):
            R = r.uniform(.16, .36)*min(1., .45+top); B.append((99, jia._rock(np.array([x, R*r.uniform(.05, .35), z+.36+r.uniform(0, .22)]), R, r)))
            for j in range(int(r.integers(2, 7))): B.append((99, jia._rock(np.array([x+r.normal(0, .48), r.uniform(-.06, .05), z+.42+abs(r.normal(0, .26))]), r.uniform(.06, .19), r)))
        x += r.choice((r.uniform(.5, 1.1), r.uniform(1.6, 3.4)))
    x = x0+.2
    while x < x1:
        if free(x):
            m = int(r.integers(14, 46)); k = r.random() < .55; b = np.array([x, -.04, z+.40]) if k else np.array([x, top-.02, z-.10]); s = (.16, .03, .09) if k else (.15, .01, .08)
            P.append(b+r.normal(0, 1, (m, 3))*s); D.append(np.array([0, 1., .08])+r.normal(0, .26, (m, 3))); L.append(r.uniform(*((.35, .85) if k else (.10, .26)), m)); W.append(r.uniform(.007, .014, m))
        x += r.uniform(.5, 2.1)
    for c in steps:
        for i in range(4): B.append((99, box((c+r.normal(0, .02), top-.11-.115*i-.25, z+.14+.30*i), (2.3+.16*i, .5, .42), 0., r.normal(0, .01), 0.)))
        for q in (-1, 1): B.append((99, jia._rock(np.array([c+q*1.45, .05, z+.62]), .30, r)))
    P, D = np.concatenate(P), np.concatenate(D); m = len(P); return B, kit.Sn.rows(P, D, np.tile([0., .2, 1.], (m, 1))+r.normal(0, .3, (m, 3)), np.concatenate(L), np.concatenate(W), r.random((m, 4))).astype('f4')
def north(off):
    """the town bank of the map, without its landing, moved by off: for the shots that are played from another place on the water"""
    import gong
    def cut():
        return gong._du_items('north')
    A, I = gong._disk('north', cut, 'zhen.py')
    def mv(V): V = np.array(V, 'f4'); V[:, :3] += np.float32(off); return V
    return [(mv(V), m) for m, V in A if m not in (1,26)], [(v, mv(o), m) for v, o, m in I if len(o)]

def parasol(p, yaw, t, eye):
    """her own umbrella on the boat: plain undyed paper, no writing (the red one with the verses exists once in the film, and he has it).
    p = where her feet are, yaw = her heading, eye = the lens, from which the stick is hidden. A row for q['umbs']"""
    import gong; return gong.held('she', p, yaw, t, eye, None, (0., 0.), 1.10, .4+.05*sin(.6*t), 2.)

# ---------------------------------------------------------------- Taihu rockery: thin, wrinkled, leaking, pierced
def _n3(P, f, seed, st=(1., 1., 1.)):
    """smooth lattice noise in space, 0..1"""
    T = np.random.default_rng(seed).random((32, 32, 32), dtype='f4'); q = P*np.float32(f)*np.array(st, 'f4')+seed*.37; i = np.floor(q).astype(np.int32); w = q-i; w = w*w*(3-2*w); o = np.zeros(P.shape[:-1], 'f4')
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o += T[(i[..., 0]+a) & 31, (i[..., 1]+b) & 31, (i[..., 2]+c) & 31]*np.abs(1-a-w[..., 0])*np.abs(1-b-w[..., 1])*np.abs(1-c-w[..., 2])
    return o
def rockery(peaks, seed=1, cell=.05, foot=-.35, ridge=0.):
    """peaks: (x, z, height, girth). One body of limestone from a density: columns with waists and heavy heads, tunnels worn through, folds down the sides.
    Surface nets, normals from the density itself. rows of position and normal"""
    Pk = np.array(peaks, float); g = Pk[:, 3].max()*1.7; lo = np.array([Pk[:, 0].min()-g, foot, Pk[:, 1].min()-g]); hi = np.array([Pk[:, 0].max()+g, Pk[:, 2].max()+.3, Pk[:, 1].max()+g]); n = np.ceil((hi-lo)/cell).astype(int)+1
    X = np.stack(np.meshgrid(*[np.arange(k, dtype='f4')*cell+a for k, a in zip(n, lo)], indexing='ij'), -1).astype('f4'); r = np.random.default_rng(seed); D = np.full(X.shape[:3], -9., 'f4')
    wob = np.stack([_n3(X, 1.1, seed+3)-.5, _n3(X, 1.1, seed+4)-.5], -1)
    for x, z, h, w in Pk:
        a, b, c = r.uniform(0, 6.28, 3); v = np.clip((X[..., 1]-foot)/(h-foot), 0, 1.4); lean = r.normal(0, .16)*h
        cx, cz = x+lean*v**1.6+.13*h*np.sin(3.4*v+a)*v, z+.07*h*np.sin(4.1*v+b); th = np.arctan2(X[..., 2]-cz, X[..., 0]-cx)
        R = w*(np.interp(v, [0, .10, .32, .50, .74, .92, 1.0], [1.15, 1.0, .74, .62, .86, .60, .10]).astype('f4')+.20*np.sin(2*th+c+3*v)+.13*np.sin(3*th+a-5*v))
        d = np.sqrt((X[..., 0]-cx+.5*w*wob[..., 0])**2+((X[..., 2]-cz+.5*w*wob[..., 1])*1.35)**2); q = np.minimum(R-d, (h-X[..., 1])*.9); D = np.logaddexp(D*7., q*7.)/7.
    if ridge:                                         # a low broken wall of rock ties the peaks together
        o = np.argsort(Pk[:, 0]); zc = np.interp(X[..., 0], Pk[o, 0], Pk[o, 1]); top = ridge*(.45+1.1*_n3(X*[1, 0, 1], .9, seed+41)); q = np.minimum(np.minimum(.52-np.abs(X[..., 2]-zc), (top-X[..., 1])*.9), np.minimum(X[..., 0]-Pk[o[0], 0]+.3, Pk[o[-1], 0]+.3-X[..., 0])); D = np.logaddexp(D*7., q*7.)/7.
    # tunnels run where two noises are both near their middle; a few big ones and many small ones
    for f, k, u, sd in ((1.25, .150, 1.35, 11), (2.3, .125, .75, 17), (4.6, .10, .22, 19)):
        t = np.sqrt((_n3(X, f, seed+sd)-.5)**2+(_n3(X, f, seed+sd+1)-.5)**2); D -= u*np.clip(1-t/k, 0, 1)**.8*np.clip((X[..., 1]+.1)*3, 0, 1)
    fold = _n3(X, 3.4, seed+23, (1., .38, 1.)); D += .24*(np.abs(fold-.5)*2-.34)+.10*(_n3(X, 7.5, seed+29, (1., .55, 1.))-.5)+.030*(_n3(X, 17., seed+31)-.5)
    D[[0, -1]] = -1; D[:, -1] = -1; D[:, :, [0, -1]] = -1; D[:, 0] = np.minimum(D[:, 0], -.01)
    s = D > 0; live = np.zeros_like(s); live[:, :3] = s[:, :3]             # only what stands on the ground; loose crumbs fall away
    for _ in range(400):
        old = live.sum(); q = live.copy()
        for ax in range(3): q |= np.roll(live, 1, ax) | np.roll(live, -1, ax)
        live = q & s
        if live.sum() == old: break
    D = np.where(s & ~live, -.02, D); G = np.stack(np.gradient(D, cell), -1); s = D > 0; A = [D[i:D.shape[0]-1+i, j:D.shape[1]-1+j, k:D.shape[2]-1+k] for i in (0, 1) for j in (0, 1) for k in (0, 1)]; C = [(i, j, k) for i in (0, 1) for j in (0, 1) for k in (0, 1)]
    S = sum((a > 0).astype('i1') for a in A); act = (S > 0) & (S < 8); idx = np.full(act.shape, -1, np.int64); m = int(act.sum()); idx[act] = np.arange(m); V = np.zeros((m, 3)); W = np.zeros(m); L = [a[act] for a in A]
    for p in range(8):
        for q in range(p+1, 8):
            e = np.subtract(C[q], C[p])
            if np.abs(e).sum() != 1: continue
            x = (L[p] > 0) != (L[q] > 0); t = np.where(x, L[p]/np.where(x, L[p]-L[q], 1), 0); V += (np.array(C[p])+t[:, None]*e)*x[:, None]; W += x
    V = V/W[:, None]+np.argwhere(act); i = np.clip(np.rint(V).astype(int), 0, np.array(D.shape)-1); N = nz(-G[i[:, 0], i[:, 1], i[:, 2]]+1e-9); F = []
    for ax in range(3):
        b, c = (ax+1) % 3, (ax+2) % 3; sl = [slice(0, k) for k in act.shape]; u = np.take(s, range(s.shape[ax]-1), ax) != np.take(s, range(1, s.shape[ax]), ax); E = np.argwhere(u); E = E[(E[:, b] > 0) & (E[:, c] > 0) & (E[:, b] < act.shape[b]) & (E[:, c] < act.shape[c])]
        def at(db, dc): q = E.copy(); q[:, b] -= db; q[:, c] -= dc; return idx[q[:, 0], q[:, 1], q[:, 2]]
        Q = np.stack([at(1, 1), at(0, 1), at(0, 0), at(1, 0)], 1); fl = ~s[E[:, 0], E[:, 1], E[:, 2]]; Q[fl] = Q[fl][:, ::-1]; Q = Q[(Q >= 0).all(1)]; F.append(Q[:, [0, 1, 2, 0, 2, 3]].reshape(-1))
    F = np.concatenate(F); return np.column_stack([V*cell+lo, N])[F].astype('f4')
HILL = [(1.9, -18.6, 1.25, .55), (3.2, -18.9, 2.1, .62), (4.7, -18.5, 3.0, .78), (6.1, -18.9, 1.6, .66), (7.6, -18.5, 1.15, .66), (9.1, -18.8, 2.6, .74), (10.6, -18.6, 4.2, 1.02), (12.1, -18.9, 3.1, .78), (13.5, -18.5, 1.5, .62), (14.7, -18.8, 2.0, .56)]

# ---------------------------------------------------------------- willows, the same ones in every shot
# x, z, size, seed. Near bank by the walls and the garden, far bank behind the coping; the landing, the lane at -25 and the boats keep their room
WILLOWS = [(-14.6, -11.15, 1.22, 33), (-18.9, -10.75, 1.38, 3), (-24.4, -10.9, 1.18, 35), (-30.6, -10.7, 1.42, 8), (-39.8, -11.4, 1.25, 36), (-49.6, -11.2, 1.45, 15), (29.7, -10.9, 1.15, 5), (58.8, -10.8, 1.35, 9), (67., -10.9, 1.35, 12),
           (-32.6, 16.2, 1.3, 38), (-15.6, 14.6, 1.15, 22), (-9.4, 14.8, 1.3, 37), (-6.9, 14.7, 1.2, 23), (27.4, 14.8, 1.2, 26), (38.6, 14.6, 1.15, 27), (46.7, 14.7, 1.2, 28)]
def willow(x, z, k, seed, y=.93, dense=1.):
    """one weeping willow: a leaning trunk, a dozen limbs, long sprays that hang nearly to the water. wood, leaf rows"""
    r = np.random.default_rng(seed*31+7); o = np.array([x, y-.05, z]); f = 1. if z < 0 else -1.; W, L, D = [], [], []; lean = np.array([r.uniform(-.5, .5), 0, f*r.uniform(.15, .45)])
    J = o+(lean+[0, 2.15, 0])*k; t = np.linspace(0, 1, 9)[:, None]; T = o+(J-o)*t+np.sin(t*pi*1.6)*np.array([.13, 0, -.09])*k; W.append(trees.skin(T, np.interp(t[:, 0], [0, .15, 1], [.30, .21, .13])*k, 14, r, .14))
    for j in range(13):
        a = j*2.39997+r.uniform(-.3, .3); d = np.array([cos(a), 0, sin(a)]); s0 = 6+j % 3; reach = r.uniform(1.0, 1.95)*k; up = r.uniform(.95, 1.75)*k; u = np.linspace(0, 1, 12)[:, None]; B = T[s0]+d*reach*u+np.array([0, 1., 0])*up*(1-(u-1)**2)+.09*np.sin(u*pi*3)*np.array([d[2], .3, -d[0]]); W.append(tube(B, np.linspace(.078, .010, 12)*k, 7))
        for i in range(int(15*dense)):
            p = B[3+i % 9]; side = np.array([-d[2], 0, d[0]])*r.uniform(-.8, .8)+d*r.uniform(.12, .62); h = min(r.uniform(1.4, 3.1)*k, p[1]-y-.35); v = np.linspace(0, 1, 15)[:, None]
            Q = p+side*(1-np.exp(-v*6))*.62-np.array([0, 1., 0])*h*v**1.22; Q[:, 0] += .05*np.sin(v[:, 0]*9+i)+.10*v[:, 0]; W.append(tube(Q[::2], np.linspace(.0085, .0014, 8), 4)); g = np.diff(Q, axis=0)
            for c in (.15, .5, .85): L.append(Q[:-1]+g*c); D.append(nz(g)+r.normal(0, .34, g.shape))
    return np.concatenate(W), np.concatenate(L), np.concatenate(D)
EAST_TREES = [(59.45, 14.1, .96, 71, .93, .48),
              (65.84, 13.98, 1.23, 72, .93, .55),
              (74.57, 14.56, 1.12, 73, .93, .53)]
QUAY_TREES = [(-69.,14.3,1.14,74,.93,.43),(-60.6,14.7,1.26,75,.93,.48),
              (-52.5,14.2,1.07,76,.93,.5),(-46.1,15.3,.97,77,.93,.43),
              (16.62,15.54,1.12,78,.93,.48)]

def willows(s, season, off=None, sites=None, key=''):
    """things and instances. Bare in winter: only the wood"""
    w = season in ('winter', 3)
    def cut():
        W, P, D = zip(*[willow(*q) for q in (sites or WILLOWS)]); P, D = np.concatenate(P), np.concatenate(D); r = np.random.default_rng(6); n = len(P); i = r.permutation(n); P, D = P[i], D[i]          # any number of them is spread over all the trees
        return np.concatenate(W)[:, :6].astype('f4'), kit.Sn.rows(P, D, r.normal(0, 1, (n, 3)), r.uniform(.15, .26, n), r.uniform(.014, .025, n), r.random((n, 4))).astype('f4')
    def make():
        import gong
        W, O = gong._disk('willow'+key, cut, 'zhen.py'); W, O = W.copy(), O.copy()
        if off is not None: W[:, :3] += np.float32(off); O[:, :3] += np.float32(off)
        return [(W, 22)], [(kit.Sn.LEAF, O, 34)]
    M, I = s.set('zhen:willow'+key+str(None if off is None else np.round(off, 2).tolist()), make)
    wood, leaves = [(v, m, np.eye(4), True) for v, m in M], [] if w else list(I)
    if sites is None and off is None:
        # Keep the old permutation (and the isolated sets of shot 02) intact.
        trunks, sprays = willows(s, season, sites=EAST_TREES, key='east')
        west, green = willows(s, season, sites=QUAY_TREES, key='quays')
        wood += trunks+west
        leaves = sprays+green+leaves  # film3_c.landing uses the original last set
    return wood, leaves

def stream():
    """where the side stream comes in: the little arch of shot 03 at its mouth, split stone on both sides, the lane beside it"""
    import film3_a as A
    B = []; V = np.asarray(A.brook()[0][0][0], float)[:, :6].reshape(-1, 3, 6); c = V[:, :, 2]; V = V[(np.abs(c).max(1) < 1.6) & (np.ptp(c, axis=1) < 2.6)].reshape(-1, 6); V[:, 1] = V[:, 1]*1.0+.02; V[:, :3] += [-43., 0, 14.]; B.append((99, V))
    for q, x in ((1, -40.95), (-1, -45.05)):
        B += jia.turned(jia.revet(-13.1, 13.1, 0., -.35, 88+q)[0], -q*pi/2, np.array([x, 0., 26.9]))
        B.append((99,box((x,.32,12.90),(.29,1.46,1.84))))
        B.append((99,box((x,1.075,12.90),(.46,.15,1.84))))
    return B
