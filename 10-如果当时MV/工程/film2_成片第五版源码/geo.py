"""geo.py : folded paper geometry. Every mesh is n x 12 (pos3, normal3, uv2, extra4)."""
import math, numpy as np
from eng import nz, V
def quads(P, uv, X, two=None):
    """P: q x 4 x 3 corners (a b / d c order a,b,c,d), uv q x 4 x 2, X q x 4 x 4 -> vertices, indices with flat normals"""
    P = np.asarray(P, float); n = np.cross(P[:, 2]-P[:, 0], P[:, 3]-P[:, 1]); ln = np.linalg.norm(n, axis=1, keepdims=True); n = np.where(ln > 1e-10, n/np.maximum(ln, 1e-10), [[0., 0, 1]]); q = len(P)
    v = np.concatenate([P, np.repeat(n[:, None], 4, 1), uv, X], -1).reshape(-1, 12); i = (np.arange(q)[:, None]*4+np.array([0, 1, 2, 0, 2, 3])).reshape(-1); return v, i
def fan_edges(w, al):
    """panel opening angles w (n) of true width al -> azimuth of every crease (n+1, centred, left to right) and its lift out of the plane"""
    w = np.clip(np.asarray(w, float), .0012, al*.9995); phi = np.concatenate([[0], np.cumsum(w)]); phi -= phi[-1]/2; m = np.concatenate([[w[0]], (w[1:]+w[:-1])/2, [w[-1]]]); psi = np.arccos(np.clip(math.cos(al/2)/np.cos(m/2), -1, 1)); psi *= np.where(np.arange(len(phi)) % 2, 1., -1.); return phi, psi
def pol(phi, psi, r): return np.stack([np.sin(phi)*np.cos(psi)*r, np.cos(phi)*np.cos(psi)*r, np.sin(psi)*r], -1)
def fan_leaf(phi, psi, r0, r1, nr=6, wob=None):
    """leaf mesh; uv.x along the painting 0..1, uv.y 0 outside .. 1 inside, extra.y = distance to a crease"""
    n = len(phi)-1; rs = np.linspace(r1, r0, nr+1); s = np.arange(n+1)/n; P, U, X = [], [], []
    E = np.stack([pol(phi, psi, r) for r in rs])                                    # nr+1, n+1, 3
    if wob is not None: E = E+wob(E)
    k = np.arange(n)
    for j in range(nr):
        for h, (u0, u1) in enumerate(((0., .5), (.5, 1.))):
            f = lambda jj, u: E[jj, k]*(1-u)+E[jj, k+1]*u
            P.append(np.stack([f(j, u0), f(j+1, u0), f(j+1, u1), f(j, u1)], 1)); us = lambda u: s[k]*(1-u)+s[k+1]*u; U.append(np.stack([np.stack([us(u), np.full(n, jj/nr)], -1) for u, jj in ((u0, j), (u0, j+1), (u1, j+1), (u1, j))], 1)); c = lambda u: 0. if u in (0., 1.) else 1.; X.append(np.stack([np.stack([np.zeros(n), np.full(n, c(u)), k*1., np.zeros(n)], -1) for u in (u0, u0, u1, u1)], 1))
    return quads(np.concatenate(P), np.concatenate(U), np.concatenate(X))
def box(a, b, side, up, w0, w1, h, uvs=1.):
    """tapered bar from a to b; side/up unit vectors"""
    a, b = np.asarray(a, float), np.asarray(b, float); S, U = np.asarray(side, float), np.asarray(up, float); c = [a-S*w0-U*h, a+S*w0-U*h, a+S*w0+U*h, a-S*w0+U*h, b-S*w1-U*h, b+S*w1-U*h, b+S*w1+U*h, b-S*w1+U*h]
    F = [(3, 2, 6, 7), (1, 0, 4, 5), (0, 3, 7, 4), (2, 1, 5, 6), (0, 1, 2, 3), (5, 4, 7, 6)]; L = np.linalg.norm(b-a)*uvs
    uv = [[(0, 0), (.08, 0), (.08, L), (0, L)]]*2+[[(.1, 0), (.12, 0), (.12, L), (.1, L)]]*2+[[(0, 0), (.08, 0), (.08, .02), (0, .02)]]*2
    return np.array([[c[i] for i in f] for f in F]), np.array(uv, float)
def fan_ribs(phi, psi, r0, r1, al):
    """a stick under every inner crease and two broad guards; they turn from edge-on (closed) to face-on (open)"""
    n = len(phi)-1; P, U = [], []; w = np.gradient(phi)
    for k in range(0, n+1, 2):
        g = k in (0, n); op = min(max((w[k]/al-.05)/.6, 0), 1); op = op*op*(3-2*op); d = pol(phi[k:k+1], np.zeros(1), 1.)[0]; t = np.array([math.cos(phi[k]), -math.sin(phi[k]), 0]); z = V(0, 0, 1); a = (1-op)*math.pi/2*.93; S = t*math.cos(a)+z*math.sin(a); Uv = np.cross(d, S)
        if Uv[2] < 0: Uv = -Uv
        o = d*0+z*(-.012+(k/n-.5)*.004*op); e = pol(phi[k:k+1], psi[k:k+1], r1*(1.0 if g else .97))[0]+z*(-.006)
        if g: sg = -1 if k == 0 else 1; o = o+t*sg*.004; e = e+t*sg*.004; p, u = box(o-d*.045, e+d*.012, S, Uv, .013, .021, .0035)
        else: p, u = box(o-d*.04, e, S, Uv, .0075, .0065, .0016)
        P.append(p); U.append(u)
    P = np.concatenate(P); return quads(P, np.concatenate(U), np.zeros((len(P), 4, 4)))
def disc(r, h, n=28):
    a = np.linspace(0, 2*math.pi, n+1); P = [];
    for i in range(n):
        p, q = [np.array([math.cos(t)*r, math.sin(t)*r, 0]) for t in (a[i], a[i+1])]; P.append([p*.6+V(0, 0, h), p+V(0, 0, h*.55), q+V(0, 0, h*.55), q*.6+V(0, 0, h)]); P.append([V(0, 0, h*1.05), p*.6+V(0, 0, h), q*.6+V(0, 0, h), V(0, 0, h*1.05)]); P.append([p+V(0, 0, h*.55), p-V(0, 0, h), q-V(0, 0, h), q+V(0, 0, h*.55)])
    return quads(np.array(P), np.zeros((len(P), 4, 2)), np.zeros((len(P), 4, 4)))
def screen(a, pw, h, s0=0., s1=1., ny=1, x0=None, k0=0):
    """standing folding screen / accordion along x: a = tilt of every panel (0 flat .. pi/2 closed). returns mesh and the crease positions"""
    a = np.asarray(a, float); n = len(a); sg = np.where((np.arange(n)+k0) % 2, -1., 1.); dx = np.cos(a)*pw; dz = np.sin(a)*pw*sg; x = np.concatenate([[0], np.cumsum(dx)]); z = np.concatenate([[0], np.cumsum(dz)]); x -= x[-1]/2 if x0 is None else x0
    z -= np.convolve(np.pad(z, 1, 'edge'), [.25, .5, .25], 'valid') if n > 2 else z.mean(); s = np.linspace(s0, s1, n+1); C = np.stack([x, np.zeros(n+1), z], -1); P, U, X = [], [], []; up = V(0, h, 0)
    for k in range(n):
        A, B = C[k], C[k+1]; M = (A+B)/2; sm = (s[k]+s[k+1])/2
        for p, q, u, v, c0, c1 in ((A, M, s[k], sm, 0, 1), (M, B, sm, s[k+1], 1, 0)): P.append([p+up, p, q, q+up]); U.append([(u, 0), (u, 1), (v, 1), (v, 0)]); X.append([(0, c0, k, 0), (0, c0, k, 0), (0, c1, k, 0), (0, c1, k, 0)])
    m = quads(np.array(P), np.array(U, float), np.array(X, float)); return m, C
def rect(p, uv=((0, 0), (0, 1), (1, 1), (1, 0)), x=(0, 1, 0, 0)): return quads(np.array([p], float), np.array([uv], float), np.tile(np.array(x, float), (1, 4, 1)))
def plane():
    """paper dart, nose at -z, about 1.75 long"""
    N, K = V(0, .0, -1), V(0, -.24, .72); P, U = [], []; f = lambda p: (.5+p[0]*.42+p[1]*.3, .5+p[2]*.45)
    for s in (-1, 1):
        W, B, T = V(.56*s, .075, .74), V(.045*s, .0, .74), V(.60*s, .16, .70)
        for t in ((N, W, B), (N, B, K), (N, V(.575*s, .20, .72), W)):
            t = t if s > 0 else (t[0], t[2], t[1]); P.append([t[0], t[1], t[2], t[2]]); U.append([f(t[0]), f(t[1]), f(t[2]), f(t[2])])
    P = np.array(P); n = np.cross(P[:, 1]-P[:, 0], P[:, 2]-P[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True); q = len(P); v = np.concatenate([P, np.repeat(n[:, None], 4, 1), np.array(U), np.zeros((q, 4, 4))], -1).reshape(-1, 12); return v, (np.arange(q)[:, None]*4+np.array([0, 1, 2, 0, 2, 3])).reshape(-1)
def grid_card(h, w, bulge, nx=20, ny=20):
    """standing card w x h, base on y=0, centred; bulge(ny+1,nx+1) pushes it towards +z"""
    u, v = np.meshgrid(np.linspace(0, 1, nx+1), np.linspace(0, 1, ny+1)); P = np.stack([(u-.5)*w, (1-v)*h, bulge], -1); gx = np.gradient(bulge, axis=1)/(w/nx); gy = np.gradient(bulge, axis=0)/(h/ny); n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); X = np.zeros(P.shape[:2]+(4,)); X[..., 2] = 1
    vt = np.concatenate([P, n, np.stack([u, v], -1), X], -1).reshape(-1, 12); a = (np.arange(ny)[:, None]*(nx+1)+np.arange(nx)).reshape(-1); return vt, np.stack([a, a+nx+1, a+nx+2, a, a+nx+2, a+1], 1).reshape(-1)
def sphere(r=1., n=24, m=12):
    a, b = np.meshgrid(np.linspace(0, 2*math.pi, n+1), np.linspace(0, math.pi, m+1)); P = np.stack([np.sin(b)*np.cos(a), np.cos(b), np.sin(b)*np.sin(a)], -1); v = np.concatenate([P*r, -P, np.zeros(P.shape[:2]+(6,))], -1).reshape(-1, 12); k = (np.arange(m)[:, None]*(n+1)+np.arange(n)).reshape(-1); return v, np.stack([k, k+n+1, k+n+2, k, k+n+2, k+1], 1).reshape(-1)
def rows(M, extra):
    """m matrices 4x4 + extra (m,4) -> instance rows"""
    M = np.asarray(M, 'f4'); return np.concatenate([M[:, 0], M[:, 1], M[:, 2], np.asarray(extra, 'f4')], 1)
