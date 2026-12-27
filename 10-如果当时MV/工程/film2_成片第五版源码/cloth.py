"""cloth.py : silk solver (small-step XPBD, numba). Grids of particles, stretch / shear / bend springs, air drag on every triangle, capsules of the body, a leash to the skinned garment."""
import numpy as np, numba as nb
J = nb.njit(cache=True, fastmath=True)
@J
def steps(x, v, im, E, L, C, T, W, tg0, tg1, md, grp, capA, capB, capR, capM, wind, gust, t0, dt, n, air, damp, thick, floor, pull, ip, it0, it1):
    N = len(x); h = dt/n; p = x.copy(); f = np.zeros((N, 3))
    for s in range(n):
        a = (s+1)/n; t = t0+dt*a; f[:] = 0
        for k in range(len(T)):
            i, j, q = T[k]; ax = x[j, 0]-x[i, 0]; ay = x[j, 1]-x[i, 1]; az = x[j, 2]-x[i, 2]; bx = x[q, 0]-x[i, 0]; by = x[q, 1]-x[i, 1]; bz = x[q, 2]-x[i, 2]
            nx = ay*bz-az*by; ny = az*bx-ax*bz; nz = ax*by-ay*bx; l = np.sqrt(nx*nx+ny*ny+nz*nz)+1e-12; nx /= l; ny /= l; nz /= l
            g = 1+gust*(np.sin(x[i, 0]*2.1+t*3.1)*.5+np.sin(x[i, 1]*3.3-t*4.7+x[i, 2]*1.9)*.5); w = W[grp[i]]
            rx = wind[0]*g*w-(v[i, 0]+v[j, 0]+v[q, 0])/3; ry = wind[1]*g*w-(v[i, 1]+v[j, 1]+v[q, 1])/3; rz = wind[2]*g*w-(v[i, 2]+v[j, 2]+v[q, 2])/3
            d = rx*nx+ry*ny+rz*nz; sp = np.sqrt(rx*rx+ry*ry+rz*rz); c = air*d*min(sp, 9.)
            for m in (i, j, q): f[m, 0] += c*nx/6; f[m, 1] += c*ny/6; f[m, 2] += c*nz/6
        for i in range(N):
            if im[i] > 0:
                for c in range(3):
                    dv = h*f[i, c]; dv = min(max(dv, -1.2), 1.2); v[i, c] = (v[i, c]+dv)*(1-damp*h)
                v[i, 1] -= 9.81*h
                sp = np.sqrt(v[i, 0]**2+v[i, 1]**2+v[i, 2]**2)
                if sp > 14.: v[i] *= 14./sp
                p[i] = x[i]+v[i]*h
            else: p[i] = tg0[i]*(1-a)+tg1[i]*a
        for k in range(len(E)):
            i, j = E[k]; wi, wj = im[i], im[j]; w = wi+wj
            if w == 0: continue
            dx = p[i, 0]-p[j, 0]; dy = p[i, 1]-p[j, 1]; dz = p[i, 2]-p[j, 2]; l = np.sqrt(dx*dx+dy*dy+dz*dz)+1e-12; al = C[k]/(h*h); lam = -(l-L[k])/(w+al)
            dx *= lam/l; dy *= lam/l; dz *= lam/l; p[i, 0] += wi*dx; p[i, 1] += wi*dy; p[i, 2] += wi*dz; p[j, 0] -= wj*dx; p[j, 1] -= wj*dy; p[j, 2] -= wj*dz
        for i in range(N):
            if im[i] == 0: continue
            for c in range(len(capR)):
                if not (capM[c] >> grp[i]) & 1: continue
                A0 = capA[c, 0]*(1-a)+capA[c, 1]*a; A1 = capA[c, 2]*(1-a)+capA[c, 3]*a; A2 = capA[c, 4]*(1-a)+capA[c, 5]*a
                D0 = capB[c, 0]*(1-a)+capB[c, 1]*a-A0; D1 = capB[c, 2]*(1-a)+capB[c, 3]*a-A1; D2 = capB[c, 4]*(1-a)+capB[c, 5]*a-A2
                q0 = p[i, 0]-A0; q1 = p[i, 1]-A1; q2 = p[i, 2]-A2; u = (q0*D0+q1*D1+q2*D2)/(D0*D0+D1*D1+D2*D2+1e-9); u = min(max(u, 0.), 1.); r = capR[c, 0]*(1-u)+capR[c, 1]*u+thick
                q0 -= D0*u; q1 -= D1*u; q2 -= D2*u; d2 = q0*q0+q1*q1+q2*q2
                if d2 < r*r:
                    d = np.sqrt(d2)+1e-9; k = (r-d)/d; p[i, 0] += q0*k; p[i, 1] += q1*k; p[i, 2] += q2*k
                    for m in range(3): p[i, m] -= .15*(p[i, m]-x[i, m])*0
            if md[i] < 50:
                q0 = p[i, 0]-(tg0[i, 0]*(1-a)+tg1[i, 0]*a); q1 = p[i, 1]-(tg0[i, 1]*(1-a)+tg1[i, 1]*a); q2 = p[i, 2]-(tg0[i, 2]*(1-a)+tg1[i, 2]*a); d = np.sqrt(q0*q0+q1*q1+q2*q2)
                if d > md[i]: k = (d-md[i])/d; p[i, 0] -= q0*k; p[i, 1] -= q1*k; p[i, 2] -= q2*k
            if p[i, 1] < floor: p[i, 1] = floor; p[i, 0] = x[i, 0]+(p[i, 0]-x[i, 0])*.5; p[i, 2] = x[i, 2]+(p[i, 2]-x[i, 2])*.5
        for k in range(len(ip)):                                 # what a hand holds
            i = ip[k]
            for c in range(3): p[i, c] += (it0[k, c]*(1-a)+it1[k, c]*a-p[i, c])*pull
        for i in range(N):
            for c in range(3): v[i, c] = (p[i, c]-x[i, c])/h; x[i, c] = p[i, c]
class Cloth:
    """parts are added as grids; positions of all of them live in one array"""
    def __init__(s): s.x, s.md, s.im, s.g, s.E, s.L, s.C, s.T, s.parts, s.n = [], [], [], [], [], [], [], [], {}, 0
    def grid(s, name, P, md, wrap=False, grp=0, bend=2e-5, shear=4e-7, stretch=1e-8, mass=.13, rest=None):
        """P rows x cols x 3 rest shape, md rows x cols leash (0 = pinned)"""
        P = np.asarray(P, float); R, K, _ = P.shape; I = np.arange(R*K).reshape(R, K)+s.n; Q = P if rest is None else np.asarray(rest, float); q = Q.reshape(-1, 3); o = s.n
        def con(a, b, c): a, b = a.reshape(-1), b.reshape(-1); s.E.append(np.stack([a, b], 1)); s.L.append(np.linalg.norm(q[a-o]-q[b-o], axis=1)); s.C.append(np.full(len(a), c))
        nx = (lambda k: np.roll(I, -k, 1)) if wrap else None
        con(I[:-1], I[1:], stretch); con(I[:-2], I[2:], bend)
        if wrap: con(I, nx(1), stretch); con(I, nx(2), bend); J_ = nx(1); con(I[:-1], J_[1:], shear); con(J_[:-1], I[1:], shear); a, b, c, d = I[:-1], J_[:-1], J_[1:], I[1:]
        else: con(I[:, :-1], I[:, 1:], stretch); con(I[:, :-2], I[:, 2:], bend); con(I[:-1, :-1], I[1:, 1:], shear); con(I[:-1, 1:], I[1:, :-1], shear); a, b, c, d = I[:-1, :-1], I[:-1, 1:], I[1:, 1:], I[1:, :-1]
        s.T += [np.stack([a.ravel(), b.ravel(), c.ravel()], 1), np.stack([a.ravel(), c.ravel(), d.ravel()], 1)]
        gu = np.linalg.norm(np.diff(Q, axis=0), axis=2).mean(); gv = np.linalg.norm(np.diff(Q, axis=1), axis=2).mean(); md = np.broadcast_to(md, (R, K)).reshape(-1).astype(float)
        s.x.append(P.reshape(-1, 3)); s.md.append(md); s.im.append(np.where(md <= 0, 0., 1.)); s.g.append(np.full(R*K, grp, np.int64)); s.parts[name] = (s.n, R, K, wrap); s.n += R*K; return I
    def build(s, seed=0):
        for k in ('x', 'md', 'im', 'g', 'E', 'L', 'C', 'T'): setattr(s, k, np.concatenate(getattr(s, k)))
        r = np.random.default_rng(seed).permutation(len(s.E)); s.E, s.L, s.C = s.E[r].astype(np.int64), s.L[r], s.C[r]; s.T = s.T.astype(np.int64); s.v = np.zeros_like(s.x); s.t = 0.; s.tg = None; s.cp = None; return s
    def advance(s, tg, caps, dt, n=24, wind=(0, 0, 0), gust=.5, air=3.6, damp=.6, thick=.012, floor=.012, W=None, hold=None, pull=1.):
        """tg: skinned garment at the end of the step, caps = (A c x 3, B c x 3, R c x 2, mask c)"""
        A, B, R, M = caps; A0, B0 = s.cp if s.cp else (A, B); t0 = s.tg if s.tg is not None else tg; pk = lambda a, b: np.stack([a[:, 0], b[:, 0], a[:, 1], b[:, 1], a[:, 2], b[:, 2]], 1).astype(float)
        ip, i0, i1 = hold if hold else (np.zeros(0, np.int64), np.zeros((0, 3)), np.zeros((0, 3))); W = np.ones(16) if W is None else np.asarray(W, float)
        steps(s.x, s.v, s.im, s.E, s.L, s.C, s.T, W, t0.astype(float), tg.astype(float), s.md, s.g, pk(A0, A), pk(B0, B), np.asarray(R, float), np.asarray(M, np.int64), np.asarray(wind, float), gust, s.t, dt, n, air, damp, thick, floor, pull, np.asarray(ip, np.int64), np.asarray(i0, float), np.asarray(i1, float))
        s.tg = tg.copy(); s.cp = (A.copy(), B.copy()); s.t += dt
    def part(s, n, X=None): o, R, K, w = s.parts[n]; return (s.x if X is None else X)[o:o+R*K].reshape(R, K, 3)
