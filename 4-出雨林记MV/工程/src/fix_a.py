"""corrections, section a: 0-50.37 s, shots s01-s07"""
import numpy as np, meshes as m, layers, os
from math import *
from lib import *
from lib import _n
FIX, SCENE = {}, {}
_C = {}                                                                                 # things worked out once
def _x(): import shots; return shots.EX
def expo(S, n, x): S['expo'] = x/_x().get(n, 1.); return S                                # absolute exposure, whatever the calibration table says
def cub(t, *k):
    """natural cubic through (time, value): position, speed and acceleration all continuous"""
    T = np.array([a for a, _ in k], float); V = np.array([np.asarray(v, float) for _, v in k]).reshape(len(k), -1); h = np.diff(T); n = len(T); A = np.eye(n); R = np.zeros_like(V)
    for i in range(1, n-1): A[i, i-1:i+2] = h[i-1], 2*(h[i-1]+h[i]), h[i]; R[i] = 6*((V[i+1]-V[i])/h[i]-(V[i]-V[i-1])/h[i-1])
    M = np.linalg.solve(A, R); t = min(max(t, T[0]), T[-1]); i = min(max(int(np.searchsorted(T, t, 'right'))-1, 0), n-2); a, b = T[i+1]-t, t-T[i]; q = h[i]; o = (M[i]*a**3+M[i+1]*b**3)/(6*q)+(V[i]/q-M[i]*q/6)*a+(V[i+1]/q-M[i+1]*q/6)*b; return o if np.ndim(k[0][1]) else float(o[0])
def pts(P, v=None, r=.002, c=(1, 1, 1), dt=1/48):
    """points (streaks along v) -> rows for S['pts']"""
    P = np.asarray(P, float); n = len(P); v = np.zeros((n, 3)) if v is None else np.asarray(v, float); s = v*dt; s = s+(np.abs(s).sum(1, keepdims=True) < 1e-6)*[0, 1e-4, 0]
    return np.c_[P, P+s, np.broadcast_to(np.asarray(r, float).reshape(-1, 1), (n, 1)), np.broadcast_to(np.asarray(c, float), (n, 3))]
def skin(hu, B, body=True):
    """skinned body vertices and normals"""
    z = hu.z; F = z['f_body']; u = np.unique(F); V = hu.V; fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, F[:, i], fn)
    N = N[u]/(np.linalg.norm(N[u], axis=1, keepdims=True)+1e-9); w, k = z['ww'][u], z['wi'][u]
    return np.einsum('nk,nkij,nj->ni', w, B[k], np.c_[V[u], np.ones(len(u))]), np.einsum('nk,nkij,nj->ni', w, B[k][..., :3], N)

# ================= s01: every single drop shows the world for a moment =================
def f01(S, e, hu, t):
    u = t/10.07; k = sm(5.5, 10., t); g = clock(t, (0, .55), (7, .6), (10, 1.))[0]/.55; dr = [(x, z, g-a, 2.4) for a, x, z in ((1.05, .1, .1), (2.55, -.62, -.5), (3.7, .75, -.75), (4.75, -.15, .35), (5.6, .5, -.2), (6.35, -.8, -.4), (7.0, .2, -1.4), (7.7, .62, .3), (8.3, -.4, .15), (9.0, .95, -.9), (9.7, -.95, -1.2), (10.3, .15, -.5), (11., .5, .1), (11.6, -.5, -.9), (12.2, .1, .2))]
    S['rings'] = [q for q in dr if q[2] >= 0][-12:]; F = [pts([[x, 8.5*.55*-a, z]], [[0, -8.5, 0]], .003, (.75, .9, 1.05), 1/60) for x, z, a, _ in dr if -.9 < a < 0]; S['pts'] = [(np.concatenate(F), 0)] if F else []
    al = sorted((r for r in S['rings'] if r[2] >= 0), key=lambda r: r[2])[:4]; sh = np.zeros((4, 4))
    for i, (x, z, a, _) in enumerate(al): sh[i] = (x, .15, z, .3+11.*a if a < 7 else 0.)
    S['shells'] = sh; S['shellc'] = np.array([.42, .60, .78, 2.2+0*t]); S['shellc'][:3] *= .34*(1-.75*k)
    mo = .0015+.60*u**4; S['lights'] = [moon((.05, -.22, 1), .16*mo)]; S['spec'] = (.014, .22, .3); S['amb'] = (.0008, .0012, .0018)
    S['beads'] = {2: (22000, .0045, .75, .1)}; S['haze'] = (.016, 60, .06)
    return expo(S, 's01', 2.6-.95*k)
FIX['s01'] = f01

# ================= s02: one word is struck out of the title by another =================
def glyphs():
    if 'g' not in _C: _C['g'] = np.load([q for q in (D+'/glyphs.npz', D+'/../数据/glyphs.npz') if os.path.exists(q)][0])
    return _C['g']
def gpts(k, n=26000):
    """a character as water: n points on its faces (local units), each with its distance to the edge of the stroke 0..1"""
    if ('w', k) not in _C:
        from PIL import Image, ImageDraw
        G = glyphs(); V, F = G['v_'+k], G['f_'+k]; r = np.random.default_rng(int(k, 16)); Z = 160; im = Image.new('L', (Z, Z), 0); d = ImageDraw.Draw(im); T = V[F]; fr = np.abs(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]))[:, 2] > 1e-6
        for q in T[fr]: d.polygon([tuple((p[:2]+.6)/1.2*Z) for p in q], fill=1)
        M = np.asarray(im) > 0; D_ = M.astype(float); E = M.copy()
        for _ in range(9): E = E & np.roll(E, 1, 0) & np.roll(E, -1, 0) & np.roll(E, 1, 1) & np.roll(E, -1, 1); D_ += E
        a = np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)*np.where(fr, 1., .10); f = T[r.choice(len(F), n, p=a/a.sum())]; P = (f*r.dirichlet((1, 1, 1), n)[..., None]).sum(1); ij = np.clip(((P[:, :2]+.6)/1.2*Z).astype(int), 0, Z-1); e = np.clip((D_[ij[:, 1], ij[:, 0]]-1)/6., 0, 1); _C['w', k] = P, e, r.random((n, 5))
    return _C['w', k]
def wob(x, s=0.): return .5+.5*np.sin(x*17.3+s)*np.cos(x*7.1+s*2.3+1)                     # smooth 0..1 along the strokes
SQ = np.diag([1., 1., .5, 1.]).astype(np.float32); GY = 38.; TR = -.40
def G0(i, y): return m.M((-25.5+17*i, y, 0), 0, 14., rx=TR)@SQ
def pour(k, i, y, t):
    """the rain that made this word gives way: strokes soften at the edges and run, hold for a breath, then the whole sheet of water drops on the trees"""
    P, e, r = gpts(k); W = (G0(i, y)@np.c_[P, np.ones(len(P))].T).T[:, :3]; x, v = P[:, 0], P[:, 1]; sid = np.floor((x+.5)*19+.35*np.sin(v*9)); h = lambda a: np.modf(np.abs(np.sin(sid*12.9898+a)*43758.5453))[0]     # every particle belongs to a strand
    late = r[:, 0] > .80; ooze = np.clip(t-(13.95+.34*e+.16*r[:, 1]), 0, None); t1 = 14.44+.13*(v+.5)+.10*h(1.)+np.where(late, .07+.34*r[:, 2]**1.5, 0.); q = np.clip(t-t1, 0, None); sag = np.minimum(ooze, np.clip(t1-(13.95+.34*e+.16*r[:, 1]), 0, None))
    soft = (1-e)*.75+.15; g = 72*np.where(late, .70, 1.); y0 = W[:, 1]-soft*(6.5*sag**2+.9*sag*wob(x*3)*(e < .4)); vy = -g*q; Y = y0-.5*g*q*q; pull = 1-np.exp(-(q*3.2+sag*.9*(1-e))); sx = (-25.5+17*i)+14*((sid+.5-.35*np.sin(v*9))/19-.5); X = W[:, 0]+(sx-W[:, 0])*pull*.86+.16*np.sin(Y*.55+sid*2.)*pull; ph = 2*pi*(v*3.2+h(3.)); neck = np.minimum(q*2.1, 1.)**2; Y = Y+neck*.95*np.sin(ph); br = 1-.85*neck*(.5-.5*np.cos(ph))**2
    yc = 25.5+2.2*np.sin(W[:, 0]*.9+3*r[:, 3])+2.5*r[:, 4]; dr = np.maximum(y0-yc, 0); ti = t1+np.sqrt(2*dr/g); c = t-ti; hit_ = c > 0; an = r[:, 1]*6.283; up = r[:, 3] < .45; c = np.clip(c, 0, None); vs = 1.6+7.5*r[:, 2]                 # lands: some leaps, most runs off over the leaves
    X = np.where(hit_, sx+np.cos(an)*vs*np.where(up, c, .55*(1-np.exp(-2*c))), X); Zp = np.where(hit_, W[:, 2]+np.sin(an)*vs*np.where(up, c, .55*(1-np.exp(-2*c)))+1.5, W[:, 2]+.6*pull*(r[:, 4]-.5)); uy = np.where(up, (2.5+5.5*r[:, 4])*c-6.5*c*c, -1.1*c-2.2*c*c); Y = np.where(hit_, yc+uy, Y); vy = np.where(hit_, np.where(up, 2.5+5.5*r[:, 4]-13*c, -1.1-4.4*c), vy-soft*13*sag*(q <= 0)); br = np.where(hit_, np.exp(-c*np.where(up, 3.6, 2.2))*.42, br)
    rad = .027*(.6+.9*r[:, 2])*np.where(late, .7, 1.)*(1+.55*np.minimum(q*3, 1)); return pts(np.c_[X, Y, Zp], np.c_[np.where(hit_, np.cos(an)*vs*up, 0*X), vy, 0*X], rad, np.array([.58, .72, 1.])*(br*(.10+3.2*r[:, 1]**7))[:, None]*(.10+.09*sm(14.05, 14.6, t)), 1/40)
def gather(k, i, y, t):
    """the same rain, falling on: a drop that comes to where a stroke should be, stays"""
    P, e, r = gpts(k); W = (G0(i, y)@np.c_[P, np.ones(len(P))].T).T[:, :3]; ta = 14.80+np.where(e < .22, .32*r[:, 0]**.8, .16+.42*r[:, 0]**.75)+.05*(P[:, 1] < 0); a = t-ta; fly = a < 0; sp = 26+34*r[:, 3]; ok = a > -(.10+.55*r[:, 4]**2); Y = W[:, 1]-np.minimum(a, 0)*sp
    c = np.where(fly, .05, .10+.22*np.exp(-np.clip(a, 0, None)*6))*(.10+3.2*r[:, 1]**7); return pts(np.c_[W[:, 0]-.06*(Y-W[:, 1])*0, Y, W[:, 2]], np.c_[0*Y, np.where(fly, -sp, 0.), 0*Y], .027*(.6+.9*r[:, 2]), np.array([.62, .72, 1.])*c[:, None], 1/24)[ok]
def f02(S, e, hu, t):
    op = exp(-(t-10.07)*2.6); X = []; Q = []; gy = lambda i: GY+.30*sin(t*.5+i*1.7); surge = sm(14.0, 14.35, t)*(1-sm(15.3, 16.3, t))
    for i, g in ((0, '51fa'), (3, '8bb0')): X.append(('g'+g, G0(i, GY), 6, -1, ()))              # these two never move
    for i, o, g in ((1, '57c3', '96e8'), (2, '53ca', '6797')):
        k = sm(13.55, 13.98, t); j = sm(15.35, 15.95, t)
        if t < 14.0: X.append(('g'+o, G0(i, GY), 11, -1, ()))
        if 13.55 < t < 16.6: A = pour(o, i, GY, t); A[:, 7:] *= k; Q.append(A)
        if 14.0 < t < 15.96: A = gather(g, i, GY, t); A[:, 7:] *= 1-j; Q.append(A)
        if t > 15.35: X.append(('g'+g, G0(i, GY), 12, -1, ()))
    keep = [i for i in S['inst'] if i[2] not in (6, 11) and not i[0].startswith('g5')]
    S['inst'] = [i for i in keep if not (abs(i[1][0, 3]-2.2*sin(i[1][2, 3]*.09)) < (11. if i[1][2, 3] > -16 else 7.) and i[1][2, 3] > -34)]+X
    eye = cub(t, (10.07, (0, 45, 64)), (14.55, (0, 43.5, 54)), (18.7, (0, 42.5, 47)), (20.2, (0, 33., 29)), (21.9, (.6, 11., 6))); tgt = cub(t, (10.07, (0, 39, 0)), (14.55, (0, 38.5, 0)), (18.7, (0, 36.5, 0)), (20.2, (0, 20, -8)), (21.9, (0, 4., -30))); S['eye'] = eye+shake(t, .05); S['tgt'] = tgt
    S['lights'] = [moon((.12, -.45, .9), .10+.36*op), moon((-.6, -.7, -.3), .02+.08*op)]; S['amb'] = np.array((.010, .014, .020))*(1+3*op); k = .95/(1+2.4*op); K = lambda q: (3*k*q, 3*k*q, 3.2*k*q, 3.6)
    S['tint'] = {**S['tint'], 6: K(1.), 11: K(1-sm(13.55, 13.98, t)), 12: K(sm(15.35, 15.95, t))}; g = (60000, .030, 2.2, .3); S['beads'] = {**S['beads'], 6: g, 11: g, 12: g}; S['noshadow'] = (11, 12)
    S['dcol'] = np.array((.33,)*3)*(1+.9*surge); S['dtau'] = 1/48*(1+.5*surge)                  # the rain tightens; that is what brings the word down
    if Q: S['pts'] = [(np.concatenate(Q), .15)]
    S['nearfade'] = .8+5*sm(19.2, 20.4, t); S['hide'] = ((11,) if t > 13.5 else ())+((12,) if t < 15.97 else ()); S['focus'] = float(np.linalg.norm(eye-tgt)); S['rb'] = ((0, GY, 0), 36.); return expo(S, 's02', .52)
FIX['s02'] = f02
def mesh(e, name, f, **k):
    """add a mesh the first time a shot asks for it"""
    if name not in e.mesh: e.add_mesh(name, *f(), **k)
def inst(name, M, mat, pose=-1, q=()): return (name, np.asarray(M, np.float32), mat, pose, q)

# ================= s03: dark, a hole in the rain; the lamp clicks on and finds a boat =================
BOAT, BRY = np.array([-4.9, -.30, -15.5]), .30
def _shore():
    if 'sh' not in _C:
        c, s = cos(BRY), sin(BRY); o = []
        for i in forest('land', 3, (-45, 45, -80, 8), riv):
            x, z = i[1][0, 3]-BOAT[0], i[1][2, 3]-BOAT[2]; u, w = c*x-s*z, s*x+c*z; r = {'tall': 2.6, 'palm': 1.6, 'stilt': 2.}.get(i[0][:-1], .9)
            if abs(u) < 7.4+r and abs(w) < 1.9+r: continue                                 # the hull lies where these stood
            q = np.array([i[1][0, 3], i[1][2, 3]])
            if q[1] > -13 and q[1] < 6 and -9.5+.35*(q[1]+13) < q[0] < 2.6: continue           # nothing between the lens and the boat but the roots placed below
            o.append(i)
        _C['sh'] = o+[inst('stilt1', m.M((-8.2, -.05, -11.2), 1.1, 1.0), 2, -1, (1., .4)), inst('stilt0', m.M((.2, -.05, -11.4), 2.6, .95), 2, -1, (1., 2.)), inst('fern2', m.M((-9.8, -.05, -12.4), 1.9, 1.), 2)]
    return _C['sh']
def aimlamp(h, to, pw, ang, soft, slot=1): d = np.asarray(to, float)-h; d /= np.linalg.norm(d); return dict(type='spot', pos=h+d*.2, dir=d, ang=ang, col=WARM, pow=pw, soft=soft, shadow=1, near=.05)
def wreck():
    """a wooden river boat thrown up on the bank: high bow at -x, open wheelhouse aft, mast and slack stays"""
    n, k = 48, 16; t = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, 1, k)[None]; L = 12.; w = 1.75*(1-np.clip((t-.38)/.62, 0, 1)**2.3)*(.80+.20*sm(0, 1, .5)+.20*np.minimum(t/.25, 1)); h = 1.55+1.75*np.clip((t-.25)/.75, 0, 1)**2.1+.35*(1-np.minimum(t/.3, 1))**2; X = L*(.5-t)-(a-.0)*np.clip((t-.6)/.4, 0, 1)**2*1.5; ps = []; I = np.arange(n*k).reshape(n, k); F = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
    for s in (-1, 1): ps.append((np.stack([X, h*a+0*t, s*w*a**.55*(1+.02*np.sin(a*40))], -1).reshape(-1, 3), F))              # planked sides
    q = np.linspace(-1, 1, k)[None]; ps.append((np.stack([X[:, -1:]+0*q, h-.55+0*q, w*q*.96], -1).reshape(-1, 3), F)); wy = lambda x: float(np.interp(-x, -X[:, -1], h[:, 0])); ww = lambda x: float(np.interp(-x, -X[:, -1], w[:, 0]))
    for s in (-1, 1): e = np.stack([X[:, -1], h[:, 0]+.02, s*w[:, 0]], -1); ps += [m.tube(e, .055, 6), m.tube(e*[1, 1, .99]-[0, .42, 0], .03, 5)]
    x0, x1, z0, y0 = 1.0, 4.3, 1.05, 1.15; ps += [m.flat(m.BOX[0]*[(x1-x0)/2, .42, z0]+[(x0+x1)/2, y0+.40, 0], m.BOX[1]), m.flat(m.BOX[0]*[(x1-x0)/2+.35, .05, z0+.30]+[(x0+x1)/2-.1, y0+2.0, 0], m.BOX[1])]
    for x in np.linspace(x0+.05, x1-.05, 5): ps += [m.beam([x, y0+.8, s*z0], [x, y0+2., s*z0], .045) for s in (-1, 1)]
    ps += [m.beam([x0+.05, y0+.8, z], [x0+.05, y0+2., z], .04) for z in (-.35, .35)]+[m.beam([-1.2, .8, 0], [-1.45, 7.2, 0], .075), m.beam([-1.35, 5.6, -1.1], [-1.35, 5.6, 1.1], .04)]
    for A, B, sag in (((-1.45, 7.1, 0), (-6.9, 3.35, 0), .5), ((-1.45, 7.1, 0), (3.9, 3.2, 0), .7), ((-1.42, 6.4, 0), (-.2, 1.6, 1.7), .25), ((-1.42, 6.4, 0), (-.2, 1.6, -1.7), .25)): u = np.linspace(0, 1, 26)[:, None]; ps.append(m.tube(np.array(A)*(1-u)+np.array(B)*u-np.array([0, sag, 0])*4*u*(1-u), .018, 5))
    for x in np.arange(-5.4, .8, .95):
        for s in (-1, 1): ps.append(m.beam([x, wy(x), s*ww(x)*.97], [x, wy(x)+.62, s*ww(x)*.97], .018))
    for s in (-1, 1): r = np.arange(-5.4, .8, .95); ps.append(m.tube(np.array([[x, wy(x)+.60-.05*abs(sin(i*2.2)), s*ww(x)*.97] for i, x in enumerate(r)]), .014, 5))
    ps += [m.beam([5.6, 1.0, 0], [6.1, -.2, 0], .09), m.tube(np.stack([5.95+.42*np.cos(np.linspace(0, 6.3, 20)), -.1+.42*np.sin(np.linspace(0, 6.3, 20)), np.zeros(20)+1e-4*np.arange(20)], -1), .05, 6)]
    return m.cat(ps)
def walkR(hu, t, rate, stand=0., seed=0.):
    """the captured walk with weight in it; stand 0..1 settles into a captured, restless stand"""
    R, h, d = hu.walk(t, 1., rate)
    if stand > 0: Q, r = hu.mocap('142_05', 300+t*24, 0); X = R*(1-stand)+Q*stand; U, _, Vt = np.linalg.svd(X); R = U@Vt; h = h*(1-stand)+r[1]*stand
    return R, h, d
def tread(t, tw, rate, p, ry, z0t, real=lambda x: x):
    """what each foot does to the water: (rings, spray). Plants of the captured walk: left at .25, right at .73 of a cycle"""
    T = 38/30/rate; Lc = 1.2636; f = np.array([sin(ry), 0, cos(ry)]); s = np.array([cos(ry), 0, -sin(ry)]); rg = []; P = []; r = np.random.default_rng(7); q = r.random((46, 4))
    c = tw/T
    for k in range(int(c)-7, int(c)+1):
        for a, sx, fz in ((.25, .062, .81-.25*Lc), (.73, -.022, 1.485-.73*Lc)):
            tk = (k+a)*T; age = t-real(tk)
            if tk < z0t or tw < tk or age < 0: continue
            o = p+f*(fz-(c-k-a)*Lc)+s*sx; rg.append((o[0], o[2], age, 1.5))
            if age < .55: an = q[:, 0]*6.283; v = np.c_[np.cos(an)*(.35+.9*q[:, 1])+f[0]*.5, .9+1.7*q[:, 2], np.sin(an)*(.35+.9*q[:, 1])+f[2]*.5]; y = o+v*age+np.array([0, -4.9*age*age, 0]); ok = y[:, 1] > 0; P.append(pts(y[ok], v[ok]+[0, -9.8*age, 0], .0042*(.5+q[ok, 3:]), (.75, .88, 1.), 1/60))
    return sorted(rg, key=lambda a: a[2])[:14], P
def f03(S, e, hu, t):
    mesh(e, 'wreck', wreck, beads=110000); ry = pi+.10; R, hh, d = walkR(hu, t, .80); d -= hu.walk(21.71, 1., .80)[2]; p = np.array([1.55, 0, -1.2])+d*np.array([sin(ry), 0, cos(ry)]); ph = 2*pi*t*30*.80/38
    look = sm(23.7, 24.5, t)*(1-sm(26.4, 27.6, t)); R[hu.J['Neck']] = R[hu.J['Neck']]@hu.rot((0, 1, 0), 10*look); R[hu.J['Head']] = R[hu.J['Head']]@hu.rot((0, 1, 0), 24*look); B = hu.bones(R, [0, hh-.12, 0]); W = m.M(p, ry); on = sm(23.28, 23.36, t)*(1-.75*(23.44 < t < 23.50)); h = (W@np.r_[hu.joint(B, 'head'), 1])[:3]+[0, .13, 0]
    A = spline(t, (23.2, (-1.2, 1.1, -14.5)), (24.0, (-.6, 1.2, -14.2)), (25.6, (-7.2, 2.2, -15.8)), (26.6, (-8.6, 2.6, -16.4)), (28.0, (-5.2, 2.5, -15.6)), (28.9, (-2., 1.6, -15.5)))+np.array([.30*sin(ph+.6), .24*cos(2*ph+.4), 0]); L = aimlamp(h, A, 330*on, 15., 60.); f = L['dir']
    eye = cub(t, (21.71, (1.35, .95, 2.3)), (25, (1.15, 1.15, 1.35)), (28.88, (.75, 1.45, .2))); tgt = cub(t, (21.71, (.35, 1.7, -8)), (25, (-.9, 1.85, -8)), (28.88, (-1.3, 1.9, -9)))
    ad = np.linalg.norm(eye-p); rg, spl = tread(t, t, .80, p, ry, 21.0)
    far = moon((.1, -.30, .95), .026+.006*sm(23.3, 24.5, t)); glow = [np.r_[h+f*.10, h+f*.10+[0, 1e-3, 0], .035, np.array([1., .85, .6])*.8*on]]
    N = base(t, eye, tgt, fov=44, focus=key(t, (22.4, ad), (24.6, 13.)), apr=.010-.005*sm(23.4, 24.6, t), ra=((0, 0, -22), 34.), rb=((p[0], 1, p[2]), 1.4), lights=[L, far, moon((-.5, -.5, .3), .010)], inst=_shore()+[('wreck', m.M(BOAT, BRY, .95, rx=.15, rz=-.05), 8, -1, ()), ('me', W, 3, 0, ())], poses=[B], drops=rain(eye, tgt, ((0, 11, -22), (24, 11, 26))), rings=rg, pts=[(np.array(glow), 0)]+[(q, .8) for q in spl])
    N['tint'] = {**TINT, 8: (1.25, 1.1, .95, 2.2), 3: (1., 1., 1., 1.8)}; N['beads'] = {**BEAD, 8: (90000, .0050, 1.9, .10)}; N['spec'] = (.05, 1., .30); N['haze'] = (.022, 60, .05); N['amb'] = (.004, .006, .009); return expo(N, 's03', 1.15)
FIX['s03'] = f03

# ================= s04: from above. The beam finds a raft, then a cradle with only rain in it, then the dry shape of a man =================
def ark():
    a = np.linspace(0, 2*pi, 44, endpoint=False); ps = []; prof = lambda q: (.55+.45*sin(q*pi/2)**.8, .34*q)
    for j in range(9): k, y = prof(j/8); ps.append(m.tube(np.stack([.62*k*np.cos(np.r_[a, a[:1]])*(1+.022*np.cos(np.r_[a, a[:1]]*22+j*pi)), y+0*np.r_[a, 0], .37*k*np.sin(np.r_[a, a[:1]])*(1+.03*np.cos(np.r_[a, a[:1]]*22+j*pi))], -1), .017 if j < 8 else .030, 5))
    for i in range(22): q = np.linspace(0, 1, 8); k = np.array([prof(x)[0] for x in q]); x = i*2*pi/22; ps.append(m.tube(np.stack([.62*k*cos(x), .34*q, .37*k*sin(x)], -1), .012, 5))
    b = np.linspace(0, pi, 24)
    for x in np.linspace(-.60, -.12, 8): w = .37*sqrt(max(1-(x/.62)**2, .02)); ps.append(m.tube(np.stack([x+0*b, .34+(.16+.20*((x+.60)/.48)**.6)*np.sin(b), w*np.cos(b)], -1), .020 if x > -.13 else .013, 5))     # the hood: this was made for a child
    for c in np.linspace(.25, pi-.25, 9): xs = np.linspace(-.60, -.12, 9); w = .37*np.sqrt(np.maximum(1-(xs/.62)**2, .02)); ps.append(m.tube(np.stack([xs, .34+(.16+.20*((xs+.60)/.48)**.6)*sin(c), w*cos(c)], -1), .011, 5))
    return m.cat(ps)
def arkwater(): V, F = m.disc(1., 0., 40, 6); return V*[.56, 1, .33]+[0, .22, 0], F
RIVER = '''
in vec2 uv;out vec4 o;uniform sampler2D gn,gp;uniform float KA,FLIP;uniform vec2 FW;
void main(){vec4 g=texture(gn,uv);if(int(g.w+.5)!=1){o=vec4(0);return;}vec3 p=texture(gp,uv).xyz;if(p.y>.1){o=vec4(0);return;}float dr=0.;for(int i=0;i<9;i++)dr+=dry(p+vec3(float(i%3-1)*.02,.02,float(i/3-1)*.02),.3);dr=smoothstep(.25,.75,dr/9.);
 vec2 fl=FW*T,x=p.xz-fl+.03*vec2(vn(p*2.5+T*.4)-.5,vn(p.zyx*2.5-T*.3)-.5);float cr=0.,sh=0.;vec3 lc=vec3(0);vec2 ld=vec2(0,1);for(int i=0;i<NL;i++)if(int(Lp[i].w)==1){vec3 d=Lp[i].xyz-p;float r2=dot(d,d);ld=normalize(d.xz+1e-4);d/=sqrt(r2);lc+=Lc[i].rgb/(r2+Lc[i].w)*smoothstep(Ld[i].w-(1.-Ld[i].w)*.35,Ld[i].w+(1.-Ld[i].w)*.5,dot(-d,Ld[i].xyz));}
 for(int i=0;i<NL;i++)if(int(Lp[i].w)==0){vec3 d=Lp[i].xyz-p;float r2=dot(d,d);ld=normalize(d.xz+1e-4);lc+=Lc[i].rgb/(r2+Lc[i].w)*shad(i,p+vec3(0,.05,0));}
 for(int L=0;L<3;L++){float cs=L==0?.62:L==1?1.05:1.7;vec2 q=x/cs+float(L)*17.3;ivec2 b=ivec2(floor(q));for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){ivec2 c=b+ivec2(i,j);uint id=uint(c.x*7919+c.y*104729+L*131);vec4 r=rnd(id,uint(L)+3u);float per=1.2+.9*r.z,ph=TAU/per+r.w*9.,k=floor(ph),a=(ph-k)*per;vec4 e=rnd(id,uint(int(k)+1000));vec2 m=(vec2(c)+e.xy-float(L)*17.3)*cs;vec2 d=x-m;float l=length(d);if(l>cs)continue;vec2 mw=m+fl;if(dry(vec3(mw.x,.02,mw.y),.3)>.5)continue;
  float w=.010+.014*a,A=exp(-a*2.3)*smoothstep(cs,cs*.7,l)*(.10+1.5*e.z*e.z)*(.4+1.2*vn(vec3(x*4.,a*2.+e.w*9.)));float s=0.;for(int n=0;n<3;n++){float R=a*(.56-.12*float(n)),u=(l-R)/w;s+=exp(-u*u)*(1.-.33*float(n));}cr+=A*s*(.28+1.*pow(abs(dot(d/max(l,1e-3),ld)),1.5));sh+=A*exp(-l*l/(.02+a*a*.2))*.3;}}
 float cu=vn(vec3(x.x*2.6+.8*vn(vec3(x*.5,2.)),x.y*.42,T*.12)),c2=vn(vec3(x.x*7.+1.5*cu,x.y*1.1,T*.2+7.)),st=pow(smoothstep(.45,.95,cu*.62+c2*.42),2.);           /* the current: long soft streaks down the river */
 vec3 li=vec3(.055,.082,.125)+lc*1.05;o=vec4(li*(.10+.34*st+.06*sh+1.15*cr)*(1.-dr)*KA,0);}'''
def river(K, fw):
    def f(s, v, u, maps, dv):
        if dv != 1: return
        import engine, moderngl; p = s.full('river', '#version 430\n'+engine.COMMON+RIVER); v['hf'].use(); s.uni(p, **u); s.uni(p, KA=float(K), FW=np.array(fw, 'f4')); s.bind(p, gn=v['gn'], gp=v['gp'], **maps); s.quad(p).render(moderngl.TRIANGLES, 3)
    return f
def f04(S, e, hu, t):
    import shots as sh
    mesh(e, 'ark', ark, beads=60000); mesh(e, 'arkw', arkwater, beads=2000); a = t-28.88
    tw, _ = clock(t, (28.88, 1.), (32.0, 1.), (33.3, .0)); tw = 28.88+(tw-28.88); st = sm(32.1, 33.2, t); R, hh, d = walkR(hu, tw if t < 33.3 else tw+0*t, .85, st); R = alive(hu, R, 1.2*st, st, 1., 3.) if st > 0 else R; d -= hu.walk(28.88, 1., .85)[2]; p = np.array([.3, 0, 6.-d]); B = hu.bones(R, [0, hh-.12, 0]); W = m.M(p, pi); 
    if 'inv4' not in _C: g = np.arange(28.88, 33.4, 1/60); _C['inv4'] = np.array([clock(x, (28.88, 1.), (32.0, 1.), (33.3, .0))[0] for x in g]), g
    rg, spl = tread(t, tw, .85, p, pi, 28.0, lambda x: float(np.interp(x, *_C['inv4'])) if x > 28.88 else x)
    raft = np.array([-2.55+.08*sin(t*.6), .02, 1.65-.17*a]); bk = np.array([2.25+.05*sin(t), -.05, 1.55-.55*a]); C = np.array([-.10, 0, -1.55])
    aim = spline(t, (28.88, (.2, 0, 1.2)), (29.5, raft+[.5, 0, .3]), (30.1, raft+[0, 0, .2]), (30.55, raft+[.2, 0, .1]), (31.05, bk+[0, 0, .1]), (31.25, bk+[-.1, 0, 0]), (31.80, C+[0, 0, .5]), (36.1, C+[0, 0, .45])); h = (W@np.r_[hu.joint(B, 'head'), 1])[:3]+[0, .16, 0]; aim = aim+np.array([.10*sin(2*pi*tw*30*.85/38), 0, .16*cos(4*pi*tw*30*.85/38)])*(1-st); L = aimlamp(h, aim, 48, 15, 16.)
    cz = p[2]-2.5; zc = key(t, (32.6, 0), (36.04, 1)); c = lerp((.35, 0, cz), (.05, 0, .35), zc); eye = np.array([c[0]+.05, 10.4-1.9*zc, c[2]+.6])
    BD = m.M((C[0]-.62, 14, C[2]+1.45), -.42, 1.75, rx=-pi/2)
    lt = [L, moon((.35, -.55, .75), .006), moon((0, -1, .02), .0035)]
    I = [i for i in S['inst'] if i[2] == 2]+[('me', W, 3, 0, ()), ('you', BD, 4, 1, ()), ('raft', m.M(raft, .5+.05*sin(t*.7), 1.1), 8, -1, ()), ('ark', m.M(bk, 1.9+.10*a, 1.75), 12, -1, ()), ('arkw', m.M(bk, 1.9+.10*a, 1.75), 1, -1, ())]
    S.update(eye=eye+shake(t), tgt=c, lights=lt, inst=I, poses=[B, sh.lying(hu)], noshadow=(1, 4, 8, 12), norain=(4,) if t < 31.32 else (), rb=((c[0], 0, c[2]), 8.), focus=10., drops=[((c[0], 4.4, c[2]), (8, 4.4, 7), 260000, .0015, 8.5)], extra=river(1.6, (0., -.32)), splash=((500000, .0034, .34, 1.7), (230000, .0026, .30, 1.1)), ripple=(.35, .5, 0, 0), spec=(.03, .8, .3), rings=rg, pts=[(q, .8) for q in spl], amb=(.004, .006, .009))
    q = t-34.25; Y = C+[.05, 0, .55]                                                          # one drop comes down inside the dry place, and it is red
    if -.9 < q < 0: S['pts'] = S['pts']+[(pts([[Y[0], -q*8., Y[2]]], [[0, -8., 0]], .012, (1.6, .10, .06), dt=1/40), 0)]
    if q >= 0:
        S['rings'] = [(Y[0], Y[2], q, 3.4)]+S['rings']; n = 150; e0 = np.random.default_rng(3).random((n, 3)); th = np.arange(n)*2*pi/n; X = [pts(Y+np.c_[np.cos(th), 0*th, np.sin(th)]*(.02+.62*q*(1-.18*q))+[0, .015, 0], None, .0075*(.5+e0[:, :1]), np.array([1.5, .10, .06])*1.3*exp(-q*1.5))]
        if q < .5: v = np.c_[np.cos(th)*(.2+.5*e0[:, 0]), .9+1.9*e0[:, 1], np.sin(th)*(.2+.5*e0[:, 0])]; o = Y+v*q+[0, -4.9*q*q, 0]; k = o[:, 1] > 0; X.append(pts(o[k], v[k]+[0, -9.8*q, 0], .007, (1.5, .10, .06)))
        S['pts'] = S['pts']+[(np.concatenate(X), 0)]
    S['tint'] = {**TINT, 2: (.42, .62, .62, 2.2), 8: (.9, .85, .75, 3.), 12: (1., .74, .42, 3.), 3: (1.2, 1.2, 1.2, 2.4)}; S['beads'] = {**S['beads'], 2: (12000, .0045, 1.2, .1), 3: (160000, .0030, 1.6, .25), 12: (60000, .0030, 1.6, .05)}
    return expo(S, 's04', 1.15)
FIX['s04'] = f04

# ================= s05: bad money drives out good. The hand takes rice; coins breed out of it and push every grain away =================
RICEW = '''uniform vec4 CP[240];uniform int CN;uniform float NOWT,RK,RG;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){vec3 d=normalize(vec3(r.x-.5,-.9+r.y*.8,r.z-.5));s=mix(s,d*.0082,RK);rad*=mix(1.,1.25,RK);c*=mix(1.,.9,RK);
 vec3 v=p-cam;vec2 a=v.xy/v.z;vec2 push=vec2(0);float fall=0.,dim=1.;for(int i=0;i<CN;i++){float g=NOWT-CP[i].w;if(g<=0.)break;vec3 w=CP[i].xyz-cam;vec2 q=a-w.xy/w.z;float l=length(q),R=.074*(1.-exp(-g*7.));if(l<R*1.7){float k=smoothstep(R*1.7,R*.5,l);push+=q/max(l,1e-3)*max(R*1.15-l,0.);float h=max(g-.05,0.);fall+=k*h*h*(1.1+r.w);dim*=1.-k*smoothstep(.04,.42,g);}}
 p.xy+=push*v.z;p.y-=fall;c*=dim*RG;}'''
def _bank():
    """where every coin will be and the moment it breeds: next to the hand first, then outwards"""
    if 'bank' not in _C:
        r = np.random.default_rng(12); eye = np.array([-.03, 1.43, .95]); P = []
        for z, c, W, H in ((-.02, .165, .50, .30), (-.34, .150, .74, .44), (-.75, .180, 1.0, .60)):
            nx, ny = int(2*W/c), int(2*H/(c*.87))
            for j in range(ny+1):
                for i in range(nx+1): P.append((-W+(i+.5*(j % 2)+.32*(r.random()-.5))*c-.03, 1.385-H+(j+.32*(r.random()-.5))*c*.87, z+.13*(r.random()-.5)))
        P = np.array(P); hand = np.array([.07, 1.30, .0]); q = P-eye; a = (q/-q[:, 2:])[:, :2]; ha = (hand-eye)/(eye[2]-hand[2]); l = np.hypot(a[:, 0]-ha[0], (a[:, 1]-ha[1])*1.2)
        ok = ~((P[:, 2] > -.2) & (np.abs(P[:, 0]-.16) < .30) & (np.abs(P[:, 1]-1.27) < .115)); P, l = P[ok], l[ok]; o = np.argsort(l+r.random(len(l))*.16); P = P[o][:228]; n = len(P); b = 37.12+1.84*(np.arange(n)/n)**(1/2.4); _C['bank'] = P, b, r.random((n, 5))
    return _C['bank']
def sleeve():
    """the wide sleeve of his gown, opening at the origin, running along +x"""
    t = np.linspace(0, 1, 40); a = np.linspace(0, 2*pi, 45)[:-1]; V = []
    for u in t: r = .050+.075*u**.7; w = r*(1+.10*np.sin(a*5+u*7)*u+.05*np.sin(a*11-u*13)); V.append(np.stack([np.full(44, u*.75)+.018*np.sin(a), w*np.cos(a)-.10*u**.8*np.maximum(-np.cos(a), 0)*1.2-.012*u, w*np.sin(a)*.85], -1))
    V = np.concatenate(V); I = np.arange(len(V)).reshape(40, 44); J = np.roll(I, -1, 1); return V, np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)])
def cast(kind='face', amp=1., worn=0., seed=0):
    """a coin with a head cast in it: one soft height field, no outline; worn 0..1 rubs it down"""
    from PIL import Image, ImageDraw, ImageFilter
    P = layers.PR; Z = 256; R, H = .12, .012; v = P['v_'+kind]; hs = np.zeros((Z, Z), np.float32); i = 0
    for n, a_ in zip((144, 24) if kind == 'face' else (144, 48, 36, 10), (1., .8) if kind == 'face' else (.8, 1.25, .7, 1.9)):
        q = (v[i:i+n, :2]*[1.28, -1.28]+1)/2*Z; i += 4*n; im = Image.new('L', (Z, Z), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in q], fill=255); b = lambda k: np.asarray(im.filter(ImageFilter.GaussianBlur(k)), np.float32)/255; hs = np.maximum(hs, a_*(.35*b(2.2+5*worn)+.65*b(8+5*worn)*b(3+4*worn)))
    r = np.random.default_rng(seed); nz = np.asarray(Image.fromarray((r.random((14, 14))*255).astype(np.uint8)).resize((Z, Z), Image.BICUBIC), np.float32)/255; hs = hs*(1-worn*.75*nz)+.10*nz+.03*np.asarray(Image.fromarray((r.random((60, 60))*255).astype(np.uint8)).resize((Z, Z), Image.BICUBIC), np.float32)/255
    m_, n = 60, 128; rr = np.linspace(.0, .895, m_)[:, None]; a = np.linspace(0, 2*pi, n, endpoint=False)[None]; x, z = rr*np.cos(a), rr*np.sin(a); u = np.clip((x+1)/2*Z, 0, Z-1.01); w = np.clip((z+1)/2*Z, 0, Z-1.01); iu, iw = u.astype(int), w.astype(int); fu, fw = u-iu, w-iw; h = (hs[iw, iu]*(1-fu)+hs[iw, iu+1]*fu)*(1-fw)+(hs[iw+1, iu]*(1-fu)+hs[iw+1, iu+1]*fu)*fw
    V = np.stack([x*R, H*.2+h*.0135*amp, z*R], -1).reshape(-1, 3); I = np.arange(m_*n).reshape(m_, n); J = np.roll(I, -1, 1); F = np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)]); wr = 1-.25*worn
    return m.cat([(V, F), m.revolve([(R, -H*wr), (R*1.004, 0), (R, H*wr*.8), (R*.975, H*wr), (R*.93, H*wr), (R*.905, H*.5), (R*.892, H*.2)], 64), m.revolve([(.0005, -H*.2), (R*.89, -H*.2), (R*.91, -H), (R, -H)], 48)])
def upright(p, to, s, tilt=0.):
    y = np.asarray(to, float)-p; y /= np.linalg.norm(y); u = np.array([sin(tilt), cos(tilt), 0]); z = -(u-y*(u@y)); z /= np.linalg.norm(z); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 2], T[:3, 3] = np.cross(y, z)*s, y*s, z*s, p; return T
def f05(S, e, hu, t):
    mesh(e, 'sleeve', sleeve, beads=90000); mesh(e, 'castA', lambda: cast('face', 1.), beads=6000); mesh(e, 'castS', lambda: cast('beret', 1.), beads=6000); [mesh(e, 'castW%d' % k, lambda k=k: cast('face', .42-.08*k, .75+.1*k, k+1), beads=6000) for k in range(3)]; tau, _rt = clock(t, (35.8, 1), (36.5, .05), (39.12, .035)); rk = sm(36.1, 36.6, t); P0, bt, q = _bank(); n = int((bt <= t).sum())
    fc = {}                                                                                # open wide, take the weight, hesitate half closed, then clench: little finger first, thumb last
    for i, f in enumerate('54321'): l = .055*i; a = -7*sm(36.3, 36.75, t-l*.5); a += 17*sm(36.75, 37.15, t-l); a += 9*sm(37.35, 37.75, t-l)-7*sm(37.80, 38.15, t-l); a += (56 if f != '1' else 34)*sm(38.46, 38.92, t-l)**1.3; fc[f] = 9+a+.9*_n(.8, i)+(1.6*_n(3.1, i*2.) if 37.7 < t < 38.6 else 0)
    Q = hu.bones(hu.rest(), hu.head[0], finger=fc); J = lambda k: hu.head[hu.ix[k]]; w0 = J('wrist.L'); f0 = J('finger3-1.L')-w0; f0 /= np.linalg.norm(f0); s0 = J('finger5-1.L')-J('finger2-1.L'); s0 -= f0*(s0@f0); s0 /= np.linalg.norm(s0); p0 = -np.cross(f0, s0); sink = -.012*sm(36.6, 37.0, t)+.006*sm(37.0, 37.3, t)-.010*sm(38.4, 38.55, t)+.022*sm(38.55, 38.95, t)
    F = np.array([-.93, .10+.05*_n(.3, 0)+.10*sm(38.5, 39., t), .34]); F /= np.linalg.norm(F); U = np.array([.05, .84, .52]); U -= F*(U@F); U /= np.linalg.norm(U); R = np.stack([F, U, np.cross(F, U)], 1)@np.stack([f0, p0, s0], 1).T; wr = np.array([.175+.36*(1-sm(35.6, 36.75, t))**1.5, 1.262+sink+.004*_n(.27, 1.), .02]); H = np.eye(4); H[:3, :3] = R; H[:3, 3] = wr-R@w0
    SL = np.eye(4); a0 = R@((J('lowerarm01.L')-w0)/np.linalg.norm(J('lowerarm01.L')-w0)); y = np.array([0, 1., 0])-a0*a0[1]; y /= np.linalg.norm(y); SL[:3, 0] = a0; SL[:3, 1] = y; SL[:3, 2] = np.cross(a0, y); SL[:3, 3] = wr+a0*.035
    turn = sm(38.0, 38.26, t); eye = key(t, (36.04, (0, 1.43, 1.02)), (39.12, (-.05, 1.43, .88))); face = np.array([.0, 1.40, .62]); I = [inst('hand', H, 4, 0), inst('sleeve', SL, 4)]; b3 = np.argsort(np.abs(P0[:, 0]+.16)+np.abs(P0[:, 1]-1.47)+9*(P0[:, 2] < -.2))[0]
    near = [i for i in np.argsort(P0[:, 2]*-1.+.8*np.hypot(P0[:, 0]+.05, P0[:, 1]-1.42)) if i != b3 and bt[i] < 38.55]; clear = []
    for i in near:
        if len(clear) < 3 and P0[i, 2] > -.2 and all(np.hypot(*(P0[i]-P0[k])[:2]) > .15 for k in clear): clear.append(i)
    for i in range(n):
        g = t-bt[i]; s = max(.42*(1.-exp(-g*11)*cos(g*15)), 1e-3); c = P0[i]+[0, -.035*g*(q[i, 0]+.4)+.02*exp(-g*9), 0]; A = m.M(c, q[i, 1]*6+(q[i, 2]-.5)*t*1.2, s, q[i, 3]*6+t*.8*(1+q[i, 4]), 0); T = upright(c, face+(q[i, :3]-.5)*.22, s, (q[i, 4]-.5)*.7); M0 = A.copy(); kk = turn if bt[i] < 38.0 else 1.; X = A[:3, :3]/s*(1-kk)+T[:3, :3]/s*kk; u_, _, vt = np.linalg.svd(X+1e-5*np.eye(3)); M0[:3, :3] = u_@vt*s if np.linalg.det(u_@vt) > 0 else T[:3, :3]; kind = 'castS' if i == b3 else 'castA' if i in clear else 'coin' if i % 5 == 2 else 'castW%d' % (i % 3); I.append(inst(kind, M0, 7))
    left = [110, 100, 72, 40, 18, 7, 1]; ng = int(np.interp(t, [37.2, 37.5, 37.8, 38.1, 38.48, 38.7, 38.8], left)*sm(36.45, 37.0, t)+.5); r = np.random.default_rng(4); g = r.random((120, 6)); ctr = w0+f0*.078; G = []; go = np.interp(np.arange(120), left[::-1], [38.8, 38.7, 38.48, 38.1, 37.8, 37.5, 37.2])
    for i in range(120):
        a, b = sqrt(g[i, 0])*np.array([cos(g[i, 1]*6.28), sin(g[i, 1]*6.28)]); x = R@(ctr-w0+f0*a*.034+s0*b*.024+p0*(.017+.013*(1-a*a-b*b)*g[i, 2]))+wr; land = 36.45+.55*(i/110); h = land-t
        if t < land: x = x+np.array([.3*(g[i, 3]-.5), 1.9, .3*(g[i, 4]-.5)])*h if h < .075 else x+[0, 9, 0]
        k = 1.
        if i > 0 and t > go[i]: a_ = t-go[i]; x = x+R@(f0*a+s0*b)*.35*(1-exp(-a_*4))*.4+np.array([0, .10*a_-1.5*a_*a_, .10*a_]); k = max(1-a_*2.4, 0)
        if i == 0 and t > 38.74: a_ = t-38.74; x = R@(ctr-w0-s0*.030+f0*.028)+wr+np.array([-.015, -.012-.15*a_-.62*a_*a_, .045]); k = 2.2        # the last grain gets out between the fingers
        d = R@(f0*(g[i, 3]-.5)+s0*(g[i, 4]-.5)+p0*.25*(g[i, 5]-.5)); d /= np.linalg.norm(d)
        if k > 0: G.append(np.r_[x-d*.0032, x+d*.0032, .00155, np.array([.80, .93, 1.])*.30*k])
    cp = np.zeros((240, 4), np.float32); cp[:n] = np.c_[P0[:n], bt[:n]]; cp[n:, 3] = 1e9; nw = layers.walkers(hu, t, 6, 1.); W = []; pb = sm(36.7, 37.3, t)*(1-sm(38.5, 39.0, t))
    if pb > 0: W = [('porter', m.M((-4.4+1.5*i+.85*(t-37)+.25*sin(i*2.), .42, -6.8-.3*(i % 3)), pi/2), 5, 1+i % 6, ()) for i in range(8)]
    far = 1-sm(37.5, 38.9, t)
    return base(t, eye, (0, 1.385, 0), tau=tau, dtau=(1/48)*max(_rt, .035), water=False, fov=36, focus=float(np.linalg.norm(eye-[.05, 1.3, .02])), apr=.0022, nearfade=.35, rb=((.05, 1.35, -.1), .85), lights=[moon((-.80, -.52, -.24), .11, (.80, .90, 1.)), moon((.55, -.30, -.70), .030), moon((.8, -.35, .45), .05), dict(type='point', pos=(-.5, 1.9, -9.8), col=(.75, .88, 1.), pow=2.6*pb, soft=1.)], inst=I+W, poses=[Q]+nw, drops=[((0, 1.4, -.10), (.72, .55, .52), 8200, .0015, 5.), ((0, 1.5, -2.6), (2.6, 1.7, 1.5), 15000*far, .0017, 5.)],
        warp=(RICEW, dict(CP=cp, CN=n, NOWT=float(t), RK=rk, RG=1.)), splash=((0, 0, 1, 1), (130000, .0005, .3, .35)), kill=1., gain=26, haze=(0, 5, 0), beads={**BEAD, 7: (260, .00050, 1.0, .02), 4: (200000, .00045, 1.4, .05), 5: (9000, .0060, 2.6, .2)}, tint={**TINT, 7: (2.1, 1.24, .66, .10), 4: (.66, .085, .062, .75), 5: (.8, .95, 1., 2.)}, spec=(.55, 1., .30), dcol=(1.0, 1.16, 1.3), pts=[(np.array(G), 0.)], amb=(.004, .005, .006), expo=1.05/_x().get('s05', 1.)) | dict(eye=eye+shake(t, .002, .4))
FIX['s05'] = f05

# ================= s06: it is only rain, but every drop that lands leaves the print of a coin =================
def _prints(hu):
    """places on the bare back, in the body's rest shape: ring and square hole laid on a quadratic patch of skin"""
    if 'pr' not in _C:
        z = hu.z; V = hu.V; F = z['f_body']; fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
        for i in range(3): np.add.at(N, F[:, i], fn)
        N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9; u = np.unique(F); P, M = V[u], N[u]; ok = (M[:, 2] < -.45) & (P[:, 1] > 1.13) & (P[:, 1] < 1.475) & (np.abs(P[:, 0]) < .165); c = u[ok]; r = np.random.default_rng(21); r.shuffle(c); sel = []
        c = np.r_[sorted(c[:60], key=lambda i: abs(V[i, 0]-.02)+abs(V[i, 1]-1.36)*.8)[:4], c]
        for i in c:
            if all(np.linalg.norm(V[i]-V[j]) > .050 for j in sel): sel.append(i)
            if len(sel) == 40: break
        near = P[M[:, 2] < -.1]; o = []
        for n, i in enumerate(sel):
            rr = .021+.013*r.random(); nn = N[i]; e1 = np.cross([0, 1., 0], nn); e1 /= np.linalg.norm(e1); e2 = np.cross(nn, e1); q = near-V[i]; q = q[np.linalg.norm(q, axis=1) < max(2.4*rr, .062)]; x, y, h = q@e1, q@e2, q@nn; A = np.c_[np.ones(len(x)), x, y, x*x, x*y, y*y]; K = np.linalg.lstsq(np.r_[A, np.eye(6)*[0, 0, 0, 1e-3, 1e-3, 1e-3]], np.r_[h, np.zeros(6)], rcond=None)[0]
            f = lambda a, b, V0=V[i], e1=e1, e2=e2, nn=nn, K=K: V0+np.outer(a, e1)+np.outer(b, e2)+np.outer(K[0]+K[1]*a+K[2]*b+K[3]*a*a+K[4]*a*b+K[5]*b*b+.0012, nn)
            o.append((i, rr, f, r.random()*.5-.25, r.random(8)))
        first = [39.36, 39.60, 39.84, 40.0, 40.24, 40.56, 40.68, 41.12]; T = np.r_[first, 41.28+1.25*(np.arange(len(o)-len(first))/(len(o)-len(first)))**.75]; _C['pr'] = o, T
    return _C['pr']
def waistcloth():
    t = np.linspace(0, 1, 18); a = np.linspace(0, 2*pi, 81)[:-1]; V = []
    for u in t: w = 1+.05*np.sin(a*4+u*5)+.035*np.sin(a*9-u*9)+.10*sin(u*pi)+.05*np.sin(u*19+a*2); V.append(np.stack([.178*w*np.cos(a), 1.075-.24*u+.022*np.sin(a*2+1)-.02*np.cos(a), .128*w*np.sin(a)+.005], -1))
    V = np.concatenate(V); I = np.arange(len(V)).reshape(18, 80); J = np.roll(I, -1, 1); return V, np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)])
def _hair(hu):
    z, V = hu.z, hu.V; Fb = z['f_body']; fn = np.cross(V[Fb[:, 1]]-V[Fb[:, 0]], V[Fb[:, 2]]-V[Fb[:, 0]]); N = np.zeros_like(V)
    for i in range(3): np.add.at(N, Fb[:, i], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9; c = V[Fb].mean(1); hl = np.where(c[:, 2] > .055, 1.700+.25*np.abs(c[:, 0]), np.where(c[:, 2] > 0, 1.645, 1.575+.35*np.maximum(.045-np.abs(c[:, 0]), 0))); F = Fb[(c[:, 1] > hl) & ((np.abs(c[:, 0]) < .074) | (c[:, 1] > 1.675)) & (np.abs(c[:, 0]) < .12)]; u, inv = np.unique(F, return_inverse=True); v = V[u]+N[u]*.010; f = inv.reshape(-1, 3); i0 = np.tile(np.uint8([hu.ix['head'], 0, 0, 0]), (len(v), 1)); w0 = np.tile(np.float32([1, 0, 0, 0]), (len(v), 1)); v, f, i0, w0 = hu.subdiv(*hu.subdiv(v, f, i0, w0)); K = np.array([0, 1.772, -.022]); d = v-K; a = np.arctan2(d[:, 0], -d[:, 2]*.6-d[:, 1]); n = d/(np.linalg.norm(d, axis=1, keepdims=True)+1e-6); v = v+(v-[0, 1.66, .03])/np.linalg.norm(v-[0, 1.66, .03], axis=1, keepdims=True)*(.0020*np.sin(a*46)+.0012*np.sin(a*83+1))[:, None]; return v, f, i0, w0
def f06(S, e, hu, t):
    if 'hair6' not in e.mesh: v, f, i0, w0 = _hair(hu); e.add_mesh('hair6', v, f, i0, w0, beads=60000)
    mesh(e, 'waist', waistcloth, beads=60000); pr, T = _prints(hu); R = hu.rest(); fl = sum(exp(-(t-b)*5.5)*(1-exp(-(t-b)*28)) for b in T if t > b); hd = sum(exp(-(t-b-.09)*4)*(1-exp(-(t-b-.09)*20)) for b in T if t > b+.09); fl, hd = 1.6*tanh(fl), 1.4*tanh(hd)
    for s, x in LR: limb(hu, R, s, x, (.30, -1, .10), (.02, -.92, .32), (0, -1, .2))
    for j, a in (('LowerBack', 2.), ('Spine', 6+1.5*fl), ('Spine1', 12+3*fl), ('Neck', 22+3*hd), ('Neck1', 30+4*hd), ('Head', 36+5*hd)): R[hu.J[j]] = hu.rot((1, 0, 0), a)
    alive(hu, R, .9, 2.4, .6, 4.)
    for s, x in LR: R[hu.J[s+'Shoulder']] = hu.rot((0, 0, 1), x*(5.5*fl))@hu.rot((0, 1, 0), -x*3.*fl)@R[hu.J[s+'Shoulder']]; R[hu.J[s+'Arm']] = hu.rot((0, 0, 1), -x*2.5*hd)@R[hu.J[s+'Arm']]
    B = hu.bones(R, [0, .95+.004*fl, 0]); eye = cub(t, (39.12, (.50, 1.56, -1.30)), (41., (.27, 1.47, -1.02)), (42.72, (.10, 1.41, -.80))); tau, rt = clock(t, (39, .25), (43, .25)); G = []; col = np.array([1., .90, .78])
    for (i, rr, f, rot, q), b in zip(pr, T):
        a = t-b
        if a < -.10: continue
        W = np.einsum('k,kij->ij', hu.z['ww'][i], B[hu.z['wi'][i]]); X = lambda p: p@W[:, :3].T+W[:, 3]; c = X(f(np.zeros(1), np.zeros(1)))[0]
        if a < 0: v = np.array([-.10, -5.2, 2.1]); G.append(pts([c+v*a], [v], .0013, col*.8, 1/110)); continue                                        # the drop itself, seen coming
        g = 1-exp(-a*9); br = (.13+.50*exp(-a*8))*(.75+.5*q[4]); n = 84; th = np.arange(n)*2*pi/n; wob = 1+.035*np.sin(th*2+q[0]*9)+.022*np.sin(th*3+q[2]*9)+.006*np.sin(th*7+q[1]*9)
        for k, i_, r_ in ((1., 1., .00085), (.84, .45, .0006)): p = X(f(rr*k*g*wob*np.cos(th), rr*k*g*wob*np.sin(th))); nx = np.roll(p, -1, 0); dz = np.random.default_rng(i+int(k*50)).random((n, 1)); G.append(np.c_[p, p+(nx-p)*(.15+.75*dz), r_*(.45+1.1*dz[::-1]**2), np.tile(col*br*i_*2.2, (n, 1))*(.25+1.3*np.random.default_rng(i).random((n, 1))**1.3)*(.55+.45*np.sin(th+q[5]*6.3))[:, None]])
        g2 = 1-exp(-max(a-.10, 0)*10)
        if g2 > .02:
            m_ = 13; s_ = np.linspace(-1, 1, m_); o = np.ones(m_); sq = np.r_[np.c_[s_, o], np.c_[o, -s_], np.c_[-s_, -o], np.c_[-o, s_]]*rr*.27*g2; cr, sr = cos(rot), sin(rot); sq = sq@np.array([[cr, sr], [-sr, cr]]); p = X(f(sq[:, 0], sq[:, 1])); nx = np.roll(p, -1, 0); G.append(np.c_[p, p+(nx-p)*.8, np.full(len(p), .00065), np.tile(col*br*2.2*g2, (len(p), 1))])
        if a < .30:                                                                        # the crown it throws up
            n = 26; e0 = np.random.default_rng(i+5).random((n, 3)); th = e0[:, 0]*6.283; U, Y, Z = W[:, 0], W[:, 1], -W[:, 2]; v = (np.outer(np.cos(th), U)+np.outer(np.sin(th), Y))*(.25+.35*e0[:, 1:2])+Z*(.25+.45*e0[:, 2:]); G.append(pts(c+v*a+np.array([0, -4.9*a*a, 0]), v+[0, -9.8*a, 0], .0007, col*1.3*(1-a/.30), 1/80))
        if q[2] < .45 and a > .5: n = 24; ln = min(.028*(a-.5)*(1+q[3]), .055); y = -rr-ln*np.arange(n)/n; p = X(f(.0015*np.sin(y*300), y)); G.append(np.c_[p, p+[0, -.0018, 0], np.r_[np.full(n-1, .0004), .0012], np.tile(col*.7, (n, 1))])   # and it runs
    Hb = B[hu.ix['head']]; bn = np.eye(4); bn[:3, :3] = Hb[:, :3]*[.040, .036, .040]; bn[:3, 3] = Hb[:, :3]@np.array([0, 1.772, -.022])+Hb[:, 3]
    S.update(eye=eye+shake(t, .002, .4), tgt=np.array([.0, 1.345, 0]), focus=float(np.linalg.norm(eye-[0, 1.36, -.12])), apr=.0025, tau=tau, dtau=rt/48, poses=[B], inst=[('nude', m.M(), 9, 0, ()), inst('ball', bn, 15), inst('hair6', m.M(), 15, 0), inst('waist', m.M(), 4)], stamp=(0, 1, 0, 0), rdir=(.04, -1, .40), nearfade=.55, drops=[((0, 1.5, -.4), (1.2, .9, 1.), 26000, .0009, 7.)], pts=[(np.concatenate(G), .35)] if G else [], lights=[dict(type='point', pos=(-1.25, 2.2, -.85), col=(1., .86, .68), pow=.62, soft=.4), moon((.8, -.4, -.25), .07), moon((-.3, -.3, 1), .10)], spec=(.045, 1., .20), beads={**BEAD, 9: (250000, .00045, .75, .12), 4: (60000, .0007, 1.3, .1), 15: (60000, .0004, .9, .02)}, tint={**TINT, 9: (1., .88, .76, 1.2), 4: (.75, .08, .06, 1.2), 15: (.16, .19, .24, .35)}, splash=((0, 0, 1, 1), (220000, .0005, .30, .7)))
    return expo(S, 's06', 2.7)
FIX['s06'] = f06

# ================= s07: one take. A drop on skin with me upside down inside it -> me, groping -> a slope -> an eye, a nose, lips -> the mountain is his face, lying in the river =================
GS, GZ, GH = 130., 213.2, -1.3                                                          # scale; body (x, y, z) -> world (130 x, GH+130 z, GZ-130 y)
def G2W(p): p = np.asarray(p, float); return np.stack([GS*p[..., 0], GH+GS*p[..., 2], GZ-GS*p[..., 1]], -1)
def hill(hu):
    """his head and shoulders as terrain: lids closed, hair, topknot"""
    if 'hill' in _C: return _C['hill']
    z, V = hu.z, hu.V; B = hu.bones(hu.rest(), hu.head[0], lid=18); wi, ww = z['wi'], z['ww']; P = np.einsum('nk,nkij,nj->ni', ww, B[wi], np.c_[V, np.ones(len(V))]); Fb = np.concatenate([z['f_body'], z['f_eyes']]); Fb = Fb[P[Fb][:, :, 1].min(1) > 1.12]
    yy, xx = P[:, 1], np.abs(P[:, 0]); add = np.interp(yy, [1.498, 1.518, 1.538, 1.556, 1.574, 1.590, 1.604, 1.622, 1.642, 1.662, 1.70, 1.735, 1.762], [0, .013, .010, .010, .008, .0065, .0085, .0090, .0095, .0100, .010, .008, .004]); wd = np.interp(yy, [1.50, 1.53, 1.56, 1.59, 1.605, 1.63, 1.65, 1.67, 1.76], [.040, .036, .030, .022, .016, .015, .026, .055, .060]); P[:, 2] += add*np.exp(-(xx/wd)**2)*(P[:, 2] > .085)      # the middle line of the face stands a little proud, so the whole profile clears the near cheek
    fn = np.cross(P[Fb[:, 1]]-P[Fb[:, 0]], P[Fb[:, 2]]-P[Fb[:, 0]]); N = np.zeros_like(P)
    for i in range(3): np.add.at(N, Fb[:, i], fn)
    N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9; c = P[Fb].mean(1); hl = np.where(c[:, 2] > .055, 1.700+.25*np.abs(c[:, 0]), np.where(c[:, 2] > 0, 1.645, 1.575)); hs = (c[:, 1] > hl) & ((np.abs(c[:, 0]) < .074) | (c[:, 1] > 1.675)) & (np.abs(c[:, 0]) < .12)
    v, f, o = [], [], 0
    for Q, F in ((P, Fb), (P+N*.009, Fb[hs])): u, inv = np.unique(F, return_inverse=True); v.append(Q[u]); f.append(inv.reshape(-1, 3)+o); o += len(u)
    v, f = np.concatenate(v), np.concatenate(f); i0 = np.zeros((len(v), 4), np.uint8); w0 = np.tile(np.float32([1, 0, 0, 0]), (len(v), 1)); v, f, i0, w0 = hu.subdiv(*hu.subdiv(v, f, i0, w0)); a, b = np.meshgrid(np.linspace(0, 2*pi, 25), np.linspace(.02, pi-.02, 13), indexing='ij'); top = P[Fb].reshape(-1, 3)[:, 1].max()
    bun = np.stack([np.sin(b)*np.cos(a)*.036, np.cos(b)*.030, np.sin(b)*np.sin(a)*.036], -1).reshape(-1, 3)+[0, top+.010, .078]; I = np.arange(25*13).reshape(25, 13)+len(v); v = np.concatenate([v, bun]); f = np.concatenate([f, np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
    r_ = np.random.default_rng(9); C_ = v[f].mean(1); ok = np.nonzero((np.abs(C_[:, 0]) < .010) & (C_[:, 2] > .085) & (C_[:, 1] > 1.498) & (C_[:, 1] < 1.752))[0]; T_ = v[f[r_.choice(ok, 9000)]]; E_ = (T_*r_.dirichlet((1, 1, 1), 9000)[..., None]).sum(1); k_ = np.round(E_[:, 1]/.0015).astype(int); mz = {a: E_[k_ == a, 2].max() for a in np.unique(k_)}; E_ = E_[E_[:, 2] > np.array([mz[a] for a in k_])-.0022]
    hc = P[Fb[hs]].mean(1)+N[Fb[hs]].mean(1)*.009; hn = N[Fb[hs]].mean(1); front = v[v[:, 2] > .05]
    def surf(x, y):                                                                        # height of the skin (body z) under the sky
        d = np.hypot(front[:, 0]-x, front[:, 1]-y); q = np.argsort(d)[:14]; q = q[front[q, 2] > front[q, 2].max()-.006]; w = 1/(d[q]+4e-4)**2; return float((front[q, 2]*w).sum()/w.sum())
    _C['hill'] = dict(rim=G2W(E_), V=G2W(v).astype(np.float32), F=f, hc=G2W(hc), hn=np.stack([hn[:, 0], hn[:, 2], -hn[:, 1]], -1), surf=surf); return _C['hill']
def _slope(hu):
    """what grows on him, at its real size: ferns for lashes and brow, brush for hair; and the forest behind"""
    if 'grow' not in _C:
        h = hill(hu); r = np.random.default_rng(6); o = []; g = lambda x, y: G2W(np.array([x, y, h['surf'](abs(x), y)]))
        for sx in (-1, 1):
            for x in np.linspace(.0165, .0465, 17): y = 1.6372+.0042*((x-.0315)/.0155)**2; o.append(inst('fern%d' % r.integers(0, 3), m.M(g(sx*x, y)-[0, .1, 0], r.uniform(0, 6), r.uniform(.22, .36)), 14, -1, (1., r.random())))
        q = np.nonzero((h['hn'][:, 1] > -.25) & (h['hc'][:, 1] > -.5) & ((GZ-h['hc'][:, 2])/GS > np.where(h['hc'][:, 1] > 6., 1.738, 0.)))[0]
        for i in r.choice(q, 560): k = r.random(); n = 'palm%d' if k < .22 else 'broad%d' if k < .55 else 'fern%d'; o.append(inst(n % r.integers(0, 3), m.M(h['hc'][i]-[0, .25, 0], r.uniform(0, 6), r.uniform(.18, .32) if k < .22 else r.uniform(.45, .85)), 14, -1, (1., r.random())))
        far = [inst(a, b@m.M(s=.8), 13, d, q) for a, b, c, d, q in m.forest(12, (-150, -40, -120, 130), lambda x, z: -x-42, kinds=(('tall', 4, 9., 1.), ('palm', 3, 9., 1.)))]; _C['grow'] = o, far
    return _C['grow']
DROP = '''#version 430
in vec2 uv;out vec4 o;uniform sampler2D ev,gz;uniform mat4 IVP,VPM;uniform vec3 CAMP,DP,DU,LP,FWD;uniform float DR,FOCD,KB,LI,SQ;uniform vec2 RES;
vec3 toL(vec3 v){return v+DU*dot(v,DU)*(1./SQ-1.);} vec3 bg(vec3 p,vec3 d){vec4 c=VPM*vec4(p+d*2.9,1);if(c.w<.05)return vec3(0);vec2 q=c.xy/c.w*.5+.5;vec2 k=smoothstep(vec2(-.25),vec2(.06),q)*smoothstep(vec2(1.25),vec2(.94),q);return textureLod(ev,clamp(q,.002,.998),0.).rgb*k.x*k.y;}
void main(){vec4 a=IVP*vec4(uv*2.-1.,1,1);vec3 d=normalize(a.xyz/a.w-CAMP);float z=texelFetch(gz,ivec2(gl_FragCoord.xy),0).x,cf=dot(d,FWD);
 vec3 e=toL(CAMP-DP),l=toL(d);float A=dot(l,l),b=dot(e,l),c=dot(e,e)-DR*DR,h=b*b-A*c,px=1./RES.y;
 if(h>0.){float t=(-b-sqrt(h))/A;if(t>0.&&t*cf<z){vec3 pl=e+l*t,n=normalize(toL(pl)),li=normalize(l);vec3 nl=normalize(pl);vec3 r1=refract(li,nl,1./1.85);float t2=-2.*dot(pl,r1);vec3 p2=pl+r1*t2,n2=-normalize(p2);vec3 r2=refract(r1,n2,1.85);if(dot(r2,r2)<.1)r2=reflect(r1,n2);
   vec3 col=bg(DP+p2,r2)*1.15;float F=.02+.98*pow(1.-max(dot(-d,n),0.),5.);vec3 rf=reflect(d,n);vec3 sky=vec3(.10,.15,.22)*LI*smoothstep(-.1,.9,rf.y);col=mix(col,sky,F);vec3 ll=normalize(LP-(DP+pl));col+=vec3(1.,.86,.62)*LI*(3.*pow(max(dot(rf,ll),0.),220.)+.5*pow(max(dot(-n,ll),0.),14.)*(1.-F));vec3 ml=normalize(vec3(-.93,.45,-.12));col+=vec3(.55,.72,1.)*LI*1.6*pow(max(dot(rf,ml),0.),90.);
   col*=.35+.65*smoothstep(0.,.42,sqrt(h)/DR/sqrt(A)+.10);o=vec4(col,1.);return;}}
 float co=KB*abs(1./min(z,60.)-1./FOCD)*RES.y;if(co<.8){discard;}co=min(co,RES.y*.045);float lod=max(log2(co*.16),0.);vec3 s=vec3(0);float w=0.;float ro=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283;for(int i=0;i<56;i++){float r=sqrt((float(i)+.5)/56.)*co,g=float(i)*2.39996+ro;vec2 q=uv+vec2(cos(g),sin(g))*r/RES;vec3 t=textureLod(ev,q,lod).rgb;float k=1.+min(dot(t,vec3(.33)),4.)*.6;s+=t*k;w+=k;}o=vec4(s/w,1.);}'''
def dropper(dp, du, dr, lp, foc, kb, li):
    def g(s, v, u, maps, dv):
        if dv == 2: return
        import moderngl as G
        cp = s.full('copy', '#version 430\nin vec2 uv;out vec4 o;uniform sampler2D t;void main(){o=texture(t,uv);}'); s.c.disable(G.BLEND); v['ef'].use(); s.bind(cp, t=v['hd']); s.quad(cp).render(G.TRIANGLES, 3); v['ev'].build_mipmaps(); v['ev'].filter = (G.LINEAR_MIPMAP_LINEAR, G.LINEAR); p = s.full('drop7', DROP); v['hf'].use(); VP = np.asarray(u['VP']).T; f = -np.asarray(u['V']).T[2, :3]
        s.uni(p, IVP=np.linalg.inv(VP).T, VPM=VP.T, CAMP=np.array(u['cam'], 'f4'), DP=np.array(dp, 'f4'), DU=np.array(du, 'f4'), LP=np.array(lp, 'f4'), FWD=np.array(f, 'f4'), DR=float(dr), SQ=.86, FOCD=float(foc), KB=float(kb), LI=float(li), RES=u['RES']); s.bind(p, ev=v['ev'], gz=v['gz']); s.quad(p).render(G.TRIANGLES, 3)
    return g
def grope(hu, t, look, ground=lambda x, z: 0.):
    """on one knee, one hand feeling its way over the ground, stopping, going on; look: where the head goes (yaw, pitch in degrees)"""
    R = hu.rest(); lat = key(t, (42.3, -.5), (43.0, .42), (43.35, .40), (44.05, -.45), (44.4, -.42), (45.7, -.36), (46.35, .5), (46.6, .48), (47.3, -.35), (47.6, -.33), (48.3, .45), (48.6, .42), (49.4, -.3), (50.6, .2)); lag = key(t-.12, (42.3, -.5), (43.0, .42), (43.35, .40), (44.05, -.45), (44.4, -.42), (45.7, -.36), (46.35, .5), (46.6, .48), (47.3, -.35), (47.6, -.33), (48.3, .45), (48.6, .42), (49.4, -.3), (50.6, .2)); v = float(lat-lag); lift = min(abs(v)*1.1, .13); up = sm(44.35, 44.8, t)*(1-sm(45.5, 46.0, t)); bend = 80-32*up+3*float(lat); yaw, pitch = look
    for j, a, y in (('LowerBack', .35, .10), ('Spine', .7, .22), ('Spine1', 1., .34), ('LeftShoulder', 1., .34), ('RightShoulder', 1., .34)): R[hu.J[j]] = hu.rot((0, 1, 0), yaw*y+5*float(lat))@hu.rot((1, 0, 0), bend*a)
    for j, k in (('Neck', .55), ('Neck1', .75), ('Head', 1.)): R[hu.J[j]] = hu.rot((0, 1, 0), yaw*k)@hu.rot((1, 0, 0), pitch*k+bend*(1-k))
    limb(hu, R, 'Left', 1, (.32, -1, .30), (-.05, -1, .22), (-.05, -.30, 1), (.12, -.10, 1), (.0, -1, -.06), 0); limb(hu, R, 'Right', -1, (.12-.35*float(lat), -.86+.5*lift, .62), (.05-.55*float(lag), -.92+lift, .55), (.0-.5*float(lag), -.22+1.4*lift, 1), (.08, -1, .08), (0, -.12, -1), 70)
    alive(hu, R, 1., 1.3, .5, 1.); rt = [.03*float(lat), .50, .02*float(lat)]; B0 = hu.bones(R, rt)
    for sd, sx, X, Z, dy in (('Left', '.L', .28, .46, .045), ('Right', '.R', -.10+.42*float(lat), .56-.05*float(lat)**2, .045+lift)):        # both palms really reach the skin: two-bone reach to a point on the ground
        a, b, c = (hu.joint(B0, j+sx) for j in ('upperarm01', 'lowerarm01', 'wrist')); l1, l2 = np.linalg.norm(b-a), np.linalg.norm(c-b); T = np.array([X, ground(X, Z)+dy, Z]); v_ = T-a; D_ = np.linalg.norm(v_)
        if D_ > (l1+l2)*.985: T = a+v_*(l1+l2)*.985/D_; v_ = T-a; D_ = np.linalg.norm(v_)
        u = v_/D_; q = (l1*l1-l2*l2+D_*D_)/(2*D_); hh = sqrt(max(l1*l1-q*q, 0)); pole = np.array([.9 if sx == '.L' else -.9, .1, -.5]); pole -= u*(pole@u); pole /= np.linalg.norm(pole); E_ = a+u*q+pole*hh; hu.aim(R, sd+'Arm', E_-a); hu.aim(R, sd+'ForeArm', T-E_); hu.aim(R, sd+'Hand', ((.05 if sx == '.L' else -.1)-.5*v, -.30+1.2*lift, 1))
    return hu.bones(R, rt, finger={'1': 8, '2': 9+40*lift, '3': 11+44*lift, '4': 13+46*lift, '5': 15+46*lift})
BX, BY = .0330, 1.6205                                                                   # where I kneel: his cheekbone, just under the corner of the eye
def f07(S, e, hu, t):
    h = hill(hu)
    if 'hill' not in e.mesh: e.add_mesh('hill', h['V'], h['F'], beads=420000, seed=5)
    sf = h['surf']; P0 = G2W([BX, BY, sf(BX, BY)]); dx = .0530; roll = sm(48.7, 50.6, t); dbx = dx+.0215*roll**1.3; dby = 1.6225+.004*roll; DP = G2W([dbx, dby, sf(dbx, dby)]); eps = .0015; du = np.array([-(sf(dbx+eps, dby)-sf(dbx-eps, dby))/(2*eps), 1., (sf(dbx, dby+eps)-sf(dbx, dby-eps))/(2*eps)]); du /= np.linalg.norm(du); DR = .17; DP = DP+du*DR*.62+np.array([0, .004*sin(t*9), .003*sin(t*7)])
    ry = pi/2+.10; EYE = G2W([.0315, 1.640, sf(.0315, 1.640)]); NOSE = G2W([.0, 1.612, sf(.0, 1.612)]); d = exp(float(cub(t, (42.72, log(.43)), (43.45, log(.62)), (44.5, log(3.4)), (45.4, log(9.5)), (46.2, log(23.)), (46.96, log(46.)), (48.2, log(64.)), (50.45, log(75.))))); q = (log(d)-log(.43))/(log(75.)-log(.43)); fov = float(cub(t, (42.72, 62.), (43.6, 58.), (44.8, 47.), (46.2, 41.), (46.96, 36.), (48.2, 28.5), (50.45, 25.5)))
    el = float(cub(t, (42.72, -.33), (43.5, -.20), (44.6, .10), (45.6, .17), (46.96, .03), (48.2, -.035), (50.45, -.05))); az = float(cub(t, (42.72, .10), (44.5, .16), (46.96, -.02), (50.45, -.05))); dr = np.array([1., el, az]); dr /= np.linalg.norm(dr); hc = np.array([0, 9.4, -2.5]); D0 = G2W([dx, 1.6225, sf(dx, 1.6225)])+[0, .10, 0]; k1 = sm(.08, .36, q); k2 = sm(.70, 1.0, q); tgt = lerp(lerp(D0+[0, .02, 0], P0+[0, .75, -.4], k1), hc, k2); eye = D0+dr*d; 
    up_ = eye+np.array([0, .1, 0]); GP = P0+np.array([1.0, -.35, .1]); A = cub(t, (42.6, D0+[.6, .10, 0]), (43.4, D0+[.5, .06, .1]), (44.0, GP+[0, 0, .5]), (44.35, GP+[0, 0, .3]), (44.8, lerp(P0+[0, 1, 0], eye, .9)), (45.15, lerp(P0+[0, 1, 0], eye, .9)), (45.75, EYE+[0, -.2, 0]), (46.3, EYE+[-1.5, .1, -.6]), (46.8, NOSE+[0, -.4, 1.]), (47.5, GP), (49, GP+[0, 0, .6]), (50.6, GP+[.8, 0, -.3])); W = m.M(P0-[0, .06, 0], ry, 1., rx=.13); hd0 = P0+[.25, 1.05, 0]; v = A-hd0; vb = np.array([v@[cos(ry), 0, -sin(ry)], v[1], v@[sin(ry), 0, cos(ry)]]); yaw = float(np.clip(degrees(atan2(vb[0], vb[2])), -100, 100)); pit = float(np.clip(-degrees(atan2(vb[1], hypot(vb[0], vb[2])))-4, -35, 62)); Wi = np.linalg.inv(W); gr = lambda x, z: (lambda w: float((Wi@np.r_[w[0], GH+GS*sf(w[0]/GS, (GZ-w[2])/GS), w[2], 1])[1]))((W@np.r_[x, 0, z, 1])[:3]); B = grope(hu, t, (yaw, pit), gr); hp = (W@np.r_[hu.joint(B, 'head'), 1])[:3]; hd = W[:3, :3]@(B[hu.ix['head'], :, :3]@np.array([0, .10, .13])); H = hp+hd
    far = sm(5., 30., d); L = aimlamp(H, A, 3.2+13*far, 24-6*far, .8+5*far); f = A-H; f /= np.linalg.norm(f); face = max(float(f@((eye-H)/np.linalg.norm(eye-H))), 0)
    fl = F = 0
    keep = .35*sm(47., 48., t); lt = [L, moon((.93, -.30, .12), .055+.075*far+.10*F+.05*fl), moon((-.55, -.62, -.38), .004+.012*keep+.085*F), moon((-.2, -.5, .8), .012)]
    glow = [np.r_[H+f*.04, H+f*.04+[0, 1e-3, 0], .03+.0006*d, np.array([1., .86, .62])*(.7+2.6*face**6+1.0*far)]]; gl2 = np.array([1., .9, .72])*(1.3+.6*sin(t*6))*sm(20, 40, d)*(1+2.0*sm(48.7, 49.2, t)); glow.append(np.r_[DP, DP+[0, 1e-3, 0], .004*d*.6, gl2*.8])
    rl = sm(46.2, 47.0, t)
    if rl > 0: E_ = h['rim']; q_ = np.random.default_rng(2).random((len(E_), 2)); edge = np.c_[E_, E_+[0, 1e-3, 0], .020+.050*q_[:, :1]**2, np.tile(np.array([.62, .80, 1.])*.55*rl, (len(E_), 1))*(.15+1.1*q_[:, 1:]**2)]          # the moon behind him catches the wet edge of the profile
    if roll > .02:                                                                         # the drop lets go and runs down his temple
        n = 60; u = np.linspace(0, roll, n); X = np.array([G2W([dx+.0215*x**1.3, 1.6225+.004*x, sf(dx+.0215*x**1.3, 1.6225+.004*x)+.0006]) for x in u]); glow += list(np.c_[X, np.roll(X, -1, 0)*(np.arange(n) < n-1)[:, None]+X*(np.arange(n) == n-1)[:, None], np.full(n, .022), np.tile(np.array([.62, .78, .95])*.28, (n, 1))*(.25+.75*(np.arange(n)/n)[:, None])])
    grow, wood = _slope(hu); kb = .020*(1-sm(1.0, 4.5, d)); I = [inst('hill', np.eye(4), 9), ('me', W, 3, 0, ())]+grow+(wood if d > 6 else []); rs = (.0010 if d < 2 else .0016)
    N = base(t, eye, tgt, fov=fov, dtau=1/48*(.12+.88*sm(1., 5., d)), focus=max(d, 3.2), apr=.0016*sm(1.2, 4., d)*(1-sm(8, 20, d)), ra=((-8, 0, 4), 62.), rb=(tuple(P0), 6.5), lights=lt, inst=I, poses=[B], pts=[(np.array(glow), 0)]+([(edge, 0)] if rl > 0 else []), nearfade=min(.2+.2*d, 9.),
        drops=[(eye+(tgt-eye)/np.linalg.norm(tgt-eye)*3.0, (3.2, 2.6, 3.2), int(90000*(1-.8*far)), .0010, 8.5), (P0+[2, 3, 0], (13, 9, 13), int(700000*sm(1.5, 5, d)*(1-sm(14, 34, d))), .0010+.00016*min(d, 30), 8.5), ((14, 16, 4), (60, 20, 62), int(3200000*sm(8, 26, d)), .0052, 8.8)],
        splash=((1500000, .006+.012*far, .5, 1.6+2.0*far), (int(120000+300000*sm(1, 5, d)*(1-.9*sm(12, 34, d))), .0011+.0007*min(d, 6), .30, .7+.6*sm(1, 5, d))), beads={**BEAD, 9: (420000, .0038+.00022*min(d, 45), .95, .015+.02*min(d, 10)), 2: (7000, .006+.008*far, 1.5, .1), 14: (5000, .006+.006*far, 1.0, .1), 13: (5000, .012, .8, .1), 3: (160000, .0014+.0002*min(d, 20), 1.0, .12)}, tint={**TINT, 9: (.80, .88, 1., 1.5), 2: (.42, .58, .60, 1.0), 3: (.30+.4*far, .33+.4*far, .38+.42*far, 1.0), 1: (.30, .36, .44, .8), 14: (.30, .42, .46, .7), 13: (.17, .24, .27, .5)}, spec=(.034+.02*F, .5, .16), haze=(.012-.007*far, 150, .015), ripple=(.9-.55*far, .45, .9*far, 0), sky=np.array((.010, .015, .024))*(fl+F), amb=np.array((.006, .009, .013))*(1+3*F))
    N['eye'] = eye; N['extra'] = dropper(DP, du, DR, H, max(d-.1, .3), kb, .8+.2*far); return expo(N, 's07', float(np.interp(d, [.6, 2.6, 5.5, 20, 34, 55, 75], [1.0, .85, .62, .56, .50, .37, .31])))
def s07_(e, hu, t): return base(t, (0, 1, 1), (0, 1, 0))
SCENE['s07'] = s07_; FIX['s07'] = f07
