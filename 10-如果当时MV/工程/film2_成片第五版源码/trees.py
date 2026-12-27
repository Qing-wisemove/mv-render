"""trees.py : peach trees that grow the way trees do. Every limb tapers to a fine tip, every child starts inside its parent; the same skeleton carries snow in winter and blossom in spring."""
import math, numpy as np
nz = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-9)
def wob(r, n, k):
    """smooth noise along a limb, k knots, -1..1"""
    a = r.uniform(-1, 1, k+3); x = np.linspace(0, k, n); i = np.minimum(x.astype(int), k-1); f = x-i; f = f*f*(3-2*f); return a[i]*(1-f)+a[i+1]*f
def limb(p, d, L, r, n=None, kink=.5, up=.0, zig=.0):
    """points of one limb: a direction that wanders, bends up or down, and changes its mind at the buds"""
    n = n or max(int(L/.045), 10); d = nz(np.asarray(d, float)); a = nz(np.cross(d, [.13, .97, .21])); b = np.cross(d, a); k = max(int(L*3.2), 2); w1, w2 = wob(r, n, k)*kink, wob(r, n, k)*kink; t = np.linspace(0, 1, n); D = nz(d+a*(w1*np.minimum(t*4, 1))[:, None]+b*(w2*np.minimum(t*4, 1))[:, None]+np.array([0, 1., 0])*(up*t)[:, None])
    if zig: s = np.sign(np.sin(t*L*2*np.pi/.23+r.uniform(0, 6))); D = nz(D+a*(s*zig)[:, None])
    P = np.asarray(p, float)+np.concatenate([[[0, 0, 0]], np.cumsum((D[1:]+D[:-1])/2*L/(n-1), 0)]); return P
def skin(P, R, k, r=None, bark=0.):
    """tube with continuous normals; bark = depth of ridges and knots"""
    n = len(P); T = nz(np.gradient(P, axis=0)); u = nz(np.cross(T[0], [.31, .2, .93])); U = [u]
    for i in range(1, n): u = u-T[i]*(u@T[i]); u = u/(np.linalg.norm(u)+1e-9); U.append(u)
    U = np.array(U); V = np.cross(T, U); a = np.linspace(0, 2*np.pi, k, endpoint=False); q = np.ones((n, k))
    if bark: 
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); ph = r.uniform(0, 6, 8); tw = s[:, None]*1.6
        q = 1+bark*(.42*np.sin(a*3+ph[0]+tw+1.2*np.sin(s*3+ph[1])[:, None])+.34*np.sin(a*7+ph[2]-tw*1.7+1.6*np.sin(s*7+ph[3])[:, None])+.30*np.abs(np.sin(a*5+ph[4]+2.2*np.sin(s*11+ph[5])[:, None]))+.26*np.sin(s[:, None]*17+ph[6]+2*np.sin(a*2+ph[7])[None])-.2)
        for _ in range(max(int(s[-1]*2.2), 1)): i, j = r.integers(n), r.integers(k); dd = ((s-s[i])/(R[i]*1.1+.01))[:, None]**2+(np.minimum(np.abs(np.arange(k)-j), k-np.abs(np.arange(k)-j))/k*6.28/.55)[None]**2; q = q+.34*np.exp(-dd)
    Q = P[:, None]+(U[:, None]*np.cos(a)[None, :, None]+V[:, None]*np.sin(a)[None, :, None])*(np.asarray(R)[:, None]*q)[..., None]; du = np.gradient(Q, axis=0); dv = np.roll(Q, -1, 1)-np.roll(Q, 1, 1); N = nz(np.cross(dv, du)); c = nz(Q-P[:, None]); N = np.where((N*c).sum(-1, keepdims=True) < 0, -N, N); W = np.concatenate([Q, N], -1); W = np.concatenate([W, W[:, :1]], 1); A, B, C, D = W[:-1, :-1], W[1:, :-1], W[1:, 1:], W[:-1, 1:]; return np.stack([A, B, C, A, C, D], 2).reshape(-1, 6)
def snowcap(P, R, r, h=1.):
    """snow lies on the upper side: thick on level wood, none on upright; breaks here and there"""
    T = nz(np.gradient(P, axis=0)); lev = np.clip(1.45-np.abs(T[:, 1])*1.45, 0, 1); n = len(P); w = np.clip(.95+.45*wob(r, n, max(n//5, 2))+.22*wob(r, n, max(n//2, 2)), .0, 1.5)*lev; th = np.minimum(np.asarray(R)*.78+.0040, .040)*w*h*np.clip(np.linspace(0, 1, n)*9, 0, 1)**.6*np.clip((1-np.linspace(0, 1, n))*3.2, .10, 1)**.7; O = []; fine = float(np.max(R)) < .0075; th = np.minimum(th, np.asarray(R)*1.05+.0008) if fine else th; on = th > (.0022 if fine else .0016); e = np.flatnonzero(np.diff(np.concatenate([[0], on.astype(int), [0]])))
    for a, b in zip(e[::2], e[1::2]):
        if b-a < 3: continue
        q = th[a:b].copy(); e_ = np.linspace(0, 1, b-a); q = q*np.clip(np.minimum(e_, 1-e_)*7+.06, 0, 1)**.6; O.append(skin(P[a:b]+np.array([0, 1., 0])*(np.asarray(R)[a:b]*(.80 if fine else .62)+q*.42)[:, None], q, 7))
    return O
def tree(o, seed, H=3.0, r0=.13, lean=(0, 1, 0), scaffolds=None, density=1., reach=None):
    """returns wood, snow, flowers (n x 16 instance rows: pos, X, Y, Z, 4 numbers), buds. reach = extra limbs as lists of guiding points"""
    r = np.random.default_rng(seed); o = np.asarray(o, float); W, S, sites = [], [], []
    def put(P, R, lv):
        k = 20 if R[0] > .05 else 12 if R[0] > .018 else 7 if R[0] > .006 else 5; W.append(skin(P, R, k, r, .16 if R[0] > .05 else .13 if R[0] > .018 else .08 if R[0] > .006 else 0.)); S.extend(snowcap(P, R, r))
    def shoots(P, R, lv, t0=.22, thin=1.):
        """side growth: golden angle round the limb, shorter towards the tip"""
        L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = {1: max(int(L*4.2*thin), 3), 2: max(int(L*7.0*thin), 3), 3: max(int(L*8.5*thin), 2)}.get(lv, 0); g = r.uniform(0, 6.28); T = nz(np.gradient(P, axis=0))
        for i in range(n):
            t = t0+(1-t0)*(i+r.uniform(.1, .9))/n*.97; j = min(int(t*(len(P)-1)), len(P)-2); g += 2.399+r.normal(0, .3); d = T[j]; a = nz(np.cross(d, [.2, .95, .1])); b = np.cross(d, a); side = a*math.cos(g)+b*math.sin(g); side = nz(side+np.array([0, .16, 0])); an = r.uniform(.55, 1.05); nd = d*math.cos(an)+side*math.sin(an); rr = min(R[j]*r.uniform(.50, .72), {1: .034, 2: .0125, 3: .0052}[lv]); LL = {1: r.uniform(.55, 1.15), 2: r.uniform(.28, .75), 3: r.uniform(.10, .30)}[lv]*(1.12-.55*t)*H/3
            grow(P[j], nd, LL, rr, lv+1, thin)
    def grow(p, d, L, rr, lv, thin=1.):
        P = limb(p, d, L, r, kink={1: .50, 2: .56, 3: .60, 4: .55}[lv], up={1: .10, 2: .12, 3: .14, 4: .10}[lv]*r.uniform(-.6, 1.5), zig={1: 0, 2: .03, 3: .04, 4: .02}[lv]); t = np.linspace(0, 1, len(P)); R = np.maximum(rr*(1-t)**.66, .0019+.0011*(1-t)); put(P, R, lv)
        if lv < 4: shoots(P, R, lv if lv > 0 else 1, .22, thin)
        if lv >= 2: sites.append((P, R, lv))
    h0 = H*.27; tr = limb(o-[0, .12, 0], lean, h0+.12, r, n=26, kink=.30, up=.2); t = np.linspace(0, 1, 26); Rt = r0*(1.45*np.exp(-t*7)+1-.16*t); put(tr, Rt, 0); ns = scaffolds or r.integers(3, 5); g = r.uniform(0, 6.28)
    for i in range(ns):
        g += 6.283/ns+r.normal(0, .25); an = r.uniform(.72, 1.05); d = np.array([math.cos(g)*math.sin(an), math.cos(an), math.sin(g)*math.sin(an)]); P = limb(tr[-3]+[0, -.02, 0], d, H*r.uniform(.62, .85), r, kink=.62, up=.20); t = np.linspace(0, 1, len(P)); R = np.maximum(r0*r.uniform(.56, .70)*(1-t)**.80, .003); R[:4] = np.maximum(R[:4], r0*.50); put(P, R, 1); shoots(P, R, 1, .20); m = int(len(P)*.55); sites.append((P[m:], R[m:], 2))
    for G in reach or []:
        G = np.asarray(G, float); u = np.linspace(0, len(G)-1, 90); i = np.minimum(u.astype(int), len(G)-2); f = u-i; Q = np.concatenate([2*G[:1]-G[1:2], G, 2*G[-1:]-G[-2:-1]]); a, b, c, e = Q[i], Q[i+1], Q[i+2], Q[i+3]; f = f[:, None]; P = .5*(2*b+(c-a)*f+(2*a-5*b+4*c-e)*f**2+(3*b-a-3*c+e)*f**3); P = P+np.stack([wob(r, 90, 14), wob(r, 90, 14), wob(r, 90, 14)], 1)*.035*np.minimum(np.linspace(0, 6, 90), 1)[:, None]; t = np.linspace(0, 1, 90); R = np.maximum(r0*.46*(1-t)**.85, .0035); put(P, R, 1); shoots(P, R, 1, .18, .58); sites.append((P[35:], R[35:], 2))
    # blossom sits on the thin wood, in ones, twos and threes, facing away from the twig
    F = []; mid = np.concatenate([p for p, _, _ in sites]).mean(0)
    for P, R, lv in sites:
        L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum(); n = r.poisson(L*{2: 30, 3: 62, 4: 74}[lv]*density)
        if n == 0: continue
        t = r.beta(1.25, 1.0, n)*(len(P)-1.001); i = t.astype(int); p = P[i]+(P[i+1]-P[i])*(t-i)[:, None]; T = nz(P[i+1]-P[i]); out = r.normal(0, 1, (n, 3)); out = nz(out-T*(out*T).sum(1)[:, None]+[0, .30, 0]); s = r.uniform(.0125, .0185, n); p = p+out*(R[i]+.006+.010*r.random(n))[:, None]; F.append(np.column_stack([p, out, s, r.random((n, 3))]))
    F = np.concatenate(F); N = nz(F[:, 3:6]+r.normal(0, .25, (len(F), 3))); X = nz(np.cross(N, r.normal(0, 1, (len(F), 3)))); Z = np.cross(X, N); s = F[:, 6:7]; ex = (F[:, :3]-mid); ao = np.clip(.55+.22*ex[:, 1]/(H*.3)+.35*np.linalg.norm(ex, axis=1)/(H*.55)-.18, .25, 1.); return np.concatenate(W), np.concatenate(S), np.concatenate([F[:, :3], X*s, N*s, Z*s, F[:, 7:8], ao[:, None], F[:, 8:10]], 1).astype('f4')
def flower():
    """five cupped, notched petals with a small heart; unit radius, facing +y. rows p n, the petal coordinate is read from the position"""
    O = []
    for k in range(5):
        A = k*2*np.pi/5; c, s = math.cos(A), math.sin(A)
        def pt(u, v): w = .60*math.sin(math.pi*min(u*.93+.04, 1))**.62*v; x = .10+.92*u-.10*(abs(v) < .3)*(u > .97); y = .10+.42*u**1.5-.10*u**4+.16*v*v*u; return np.array([x, y, w])
        G = np.array([[pt(u, v) for v in (-1, -.35, .35, 1)] for u in (0., .3, .62, .88, 1.)]); du = np.gradient(G, axis=0); dv = np.gradient(G, axis=1); N = nz(np.cross(dv, du)); N = np.where(N[..., 1:2] < 0, -N, N); M = np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]); W = np.concatenate([G@M.T, N@M.T], -1); a, b, e, d = W[:-1, :-1], W[1:, :-1], W[1:, 1:], W[:-1, 1:]; O.append(np.stack([a, b, e, a, e, d], 2).reshape(-1, 6))
    for k in range(9): A = k*2.4; q = .20+.16*((k*7) % 5)/5; a = np.array([0, .08, 0]); b = np.array([math.cos(A)*q, .50+.10*(k % 3), math.sin(A)*q]); w = np.array([-math.sin(A), 0, math.cos(A)])*.020; T = np.array([a-w, b-w*1.6, b+w*1.6, a-w, b+w*1.6, a+w]); O.append(np.column_stack([T, np.tile([0, 1, 0], (6, 1))]))
    return np.concatenate(O).astype('f4')
def flower_far():
    """the same flower for the distance: five petals of two triangles"""
    O = []
    for k in range(5): A = k*2*np.pi/5; c, s_ = math.cos(A), math.sin(A); M = np.array([[c, 0, -s_], [0, 1, 0], [s_, 0, c]]); q = np.array([[.05, .08, 0], [.62, .32, .52], [1., .46, 0], [.05, .08, 0], [1., .46, 0], [.62, .32, -.52]])@M.T; O.append(np.column_stack([q, np.tile(nz(np.array([[-.35*c, 1, -.35*s_]])), (6, 1))]))
    return np.concatenate(O).astype('f4')
