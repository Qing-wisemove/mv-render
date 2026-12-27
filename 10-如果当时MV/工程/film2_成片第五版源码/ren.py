"""ren.py : the two people, third design: whole bodies that walk on captured motion, silk that the legs really push, a hand that really holds the umbrella.
python film2/ren.py TAKE ..   -> 数据/ren/TAKE.npz  (24 pictures a second: solid parts Y, silk X, umbrella U = apex, axis, spin, open)
frame of a person: x = to his left, y up, z = where he looks. A hold is (grip x y z, tilt forward, tilt to the left, metres from grip up to the apex, hand)"""
import sys, os, time, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import act; from act import D, S, Body, Gait, blend, wob, fing, SOFT, GRIP, POLE
from figure import Figure; from human import Human; rot = Human.rot; O = os.environ.get('BAKE', D+'ren')+'/'; FPS = 24

class Path:
    """rows (time, x, z): smooth way over the ground, never sliding: the step follows the metres walked"""
    def __init__(s, rows, y=0.):
        s.T = np.array([r[0] for r in rows], float); s.P = np.array([r[1:3] for r in rows], float); s.y = y if callable(y) else (lambda x, z: y); n = int((s.T[-1]-s.T[0])*240)+2; s.t = np.linspace(s.T[0], s.T[-1], n); from scipy.interpolate import PchipInterpolator as PI; from scipy.ndimage import gaussian_filter1d as gf
        s.p = gf(np.stack([PI(s.T, s.P[:, k])(s.t) for k in (0, 1)], 1), 26, axis=0, mode='nearest') if len(rows) > 1 else np.repeat(s.P, n, 0); v = np.gradient(s.p, axis=0)*240; s.v = np.hypot(*v.T); s.d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(s.p, axis=0).T))]); s.h = v
    def at(s, t): i = lambda a: np.interp(t, s.t, a); return np.array([i(s.p[:, 0]), 0, i(s.p[:, 1])]), i(s.v), i(s.d)
class Take:
    """who, way, heading keys while standing (time, degrees), holds (time, hold), extra(t) -> small changes"""
    def __init__(s, B, G, way, t0, t1, yaw=None, holds=None, look=None, gait='walk', lean=None, off=None, y=0., side=None, step=1.):
        s.B, s.G, s.T0, s.T1 = B, G, t0, t1; s.way = Path(way, y); s.yk, s.hk, s.lk, s.g, s.lean, s.off, s.side = yaw, holds or [], look, gait, lean, off, side; s.u = None; s.step = step
        # heading: along the way when walking, by the keys when standing
        n = len(s.way.t); a = np.unwrap(np.arctan2(s.way.h[:, 0], s.way.h[:, 1])); w = np.clip((s.way.v-.10)/.25, 0, 1); 
        if yaw: k = np.interp(s.way.t, [q[0] for q in yaw], [math.radians(q[1]) for q in yaw])
        else: k = None
        if k is None:
            last = None; h = np.zeros(n); idx = np.where(w > .5)[0]; h = np.interp(np.arange(n), idx, a[idx]) if len(idx) else h
        else: a = a+2*np.pi*np.round((k-a)/(2*np.pi)); h = k*(1-w)+a*w
        from scipy.ndimage import gaussian_filter1d as gf; s.h = gf(h, 40, mode='nearest')
    def hold(s, t):
        K = s.hk; i = max([0]+[j for j in range(len(K)) if K[j][0] <= t]); 
        if i == len(K)-1: return np.array(K[i][1][:6], float), K[i][1][6], 1.
        a, b = K[i], K[i+1]; u = S(a[0], b[0], t); return np.array(a[1][:6], float)*(1-u)+np.array(b[1][:6], float)*u, a[1][6], 1.
    def __call__(s, t):
        B = s.B; pos, v, d = s.way.at(t); pos[1] = s.way.y(pos[0], pos[2]); yaw = float(np.interp(t, s.way.t, s.h)); Y = rot((0, 1, 0), math.degrees(yaw)); go = S(.10, .55, v); g = s.G[s.g]
        R, root, _ = B.stand(t, pos, math.degrees(yaw), seed=1.7 if B.P.girl else .4, sx=.018*math.sin(t*.45), live=1.)
        if go > 0:
            Rw, yw, o = g.at(d*s.step); G = Y@Rw; r2 = pos+Y@np.array([o[0], 0, 0])+np.array([0, yw, 0]); R = blend(R, G, go); root = root*(1-go)+r2*go
            up = 6*math.sin(2*math.pi*d*s.step/g.L); B.spine(R, Y, lean=1.0*go, twist=up*.35*go)
        look = np.array([np.interp(t, [q[0] for q in s.lk], [q[k] for q in s.lk]) for k in (1, 2, 3)]) if s.lk else np.zeros(3); ln = (np.interp(t, [q[0] for q in s.lean], [q[1] for q in s.lean]) if s.lean else 0.); sd = (np.interp(t, [q[0] for q in s.side], [q[1] for q in s.side]) if s.side else 0.); B.spine(R, Y, lean=ln, side=sd, hy=look[0], hp=look[1]+3, hr=look[2])
        f = dict(L=SOFT, R=SOFT); s.u = None
        if s.hk:
            H, side, _ = s.hold(t); k = B.k; sway = np.array([.006*wob(t, 2., .3), .010*wob(t, 5., .4)+(.012*math.cos(4*math.pi*d*s.step/g.L)*go), .008*wob(t, 7., .35)]); gp = root*[1, 0, 1]+[0, pos[1], 0]+Y@(np.array([H[0], H[1], H[2]])*k+sway); a, b = math.radians(H[3]+1.6*wob(t, 3., .27)), math.radians(H[4]+1.4*wob(t, 9., .23)); ax = Y@np.array([math.sin(b)*math.cos(a), math.cos(a)*math.cos(b), math.sin(a)]); ax /= np.linalg.norm(ax); f[side[0]] = fing(SOFT, GRIP, 1.)
            x = '.L' if side == 'Left' else '.R'; q = 1 if side == 'Left' else -1; T = gp.copy()
            for _ in range(3): Q = R.copy(); B.hand(Q, root, side, T, 1., pole=(q*.55, -1, -.45), palm=(-q*.75, .10, .55), bend=0, Y=Y); M = B.H.pose(Q, root, f); c = (B.H.joint(M, 'finger2-1'+x)+B.H.joint(M, 'finger4-1'+x))/2+M[B.H.ix['wrist'+x]][:, :3]@B.H.pn[x]*.032*k; T = T+(gp-c)
            R = Q; ap = gp+ax*H[5]; s.u = np.r_[ap, ax]
        if s.off: s.off(s, t, R, root, Y, pos, f)
        return R, root, f
def play(P, A, name, wind, n=24, air=3.0, damp=.5, pre=1.2, flr=None):
    os.makedirs(O, exist_ok=True); t00 = time.time(); N = int(round((A.T1-A.T0)*FPS))+1; C = P.C; X, Yv, U, RT = [], [], [], []; bn = lambda R, root, f: small(P, P.H.pose(R, root, f)); I = np.tile(np.eye(3), (23, 1, 1)); R1, root, f = A(A.T0); y0 = np.array([root[0], A.B.hip0+A.way.y(root[0], root[2]), root[2]]); q = 24; dt = 1/FPS; C.x[:] = P.target(bn(I, y0, f)); C.v[:] = 0
    # the ground may rise: cloth is solved in a frame that keeps it at zero
    fl = lambda r: float(A.way.y(r[0], r[2])); sh = lambda v, h: v-np.array([0, h, 0])
    def caps(M, h): a, b, r, m = P.caps(M); return sh(a, h), sh(b, h), r, m
    h0 = fl(root); C.x[:] = sh(C.x, h0)
    for i in range(q+int(pre*FPS)): w = S(0, q, i); M = bn(blend(I, R1, w), y0*(1-w)+root*w, f); C.advance(sh(P.target(M), h0), caps(M, h0), dt, n, air=air, damp=2.5)
    for i in range(N):
        t = A.T0+i*dt; R, root, f = A(t); M = bn(R, root, f); h1 = h0+(fl(root)-h0)*.35; C.x[:, 1] += h0-h1; C.tg = None if C.tg is None else C.tg+[0, h0-h1, 0]; C.cp = None if C.cp is None else (C.cp[0]+[0, h0-h1, 0], C.cp[1]+[0, h0-h1, 0]); h0 = h1
        if i: C.advance(sh(P.target(M), h0), caps(M, h0), dt, n, wind=wind(t), gust=.6, air=air, damp=damp)
        X.append((C.x+[0, h0, 0]).astype('f4')); Yv.append(P.solid(M, dict(mo={'EYE_Close': 1.0}), None).astype('f4')); U.append(A.u if A.u is not None else np.zeros(6)); RT.append(np.r_[root, [P.H.joint(M, 'foot'+g, True)[k] for g in ('.L', '.R') for k in (0, 1, 2)]])
        if i % 48 == 0: print(name, i, N, round(time.time()-t00, 1), 's v', round(float(np.linalg.norm(C.v, axis=1).max()), 1), flush=True)
    np.savez(O+name+'.npz', X=np.array(X), Y=np.array(Yv), U=np.array(U), J=np.array(RT), rf=P.rf, rid=P.rid, parts=np.array([(n_, *C.parts[n_], P.look[n_]) for n_ in P.look], dtype=object), t0=A.T0, girl=P.girl, rv=P.rv); print('saved', name, len(X), round(time.time()-t00, 1), 's', flush=True)
HEAD = .885
def small(P, M):
    """a drawn head is large: bring it to the size of a person's"""
    if not hasattr(P, 'hb'):
        H = P.H; h = H.ix['head']; P.hb = [h]
        for i in range(len(H.par)):
            q = i
            while q >= 0 and q != h: q = H.par[q]
            if q == h and i not in P.hb: P.hb.append(i)
    p = P.H.joint(M, 'head').copy(); k = HEAD if not P.girl else HEAD*.98; b = P.hb; M[b, :, 3] = M[b, :, 3]*k+(1-k)*p; M[b, :, :3] *= k; return M
def folk(w): P = Figure(D+w+'_vrm.npz', girl=w == 'she', dress='hanfu'); B = Body(P); C = np.load(D+f'clips_{w}.npz'); return P, B, dict(walk=Gait(P.H, C, '35_01', lo=28, hi=42), run=Gait(P.H, C, '09_01'))
# ---- ways of holding an umbrella: grip (left, up, forward), tilt forward, tilt left, grip to apex, hand
CARRY = (-.15, 1.20, .24, 4, 5, .95, 'Right')            # straight above, elbow bent, walking alone
SHOULDER = (-.14, 1.12, .15, -36, 8, .97, 'Right')       # the stick rests on the shoulder, light
SHARE = (-.05, 1.22, .24, 2, 17, .95, 'Right')             # over the one beside
LOW = (-.13, 1.00, .30, 40, 2, .84, 'Right')             # against the wind
OFFER = (-.06, 1.22, .46, 14, 0, .84, 'Right')           # held out to somebody in front
TAKES = dict(
 t_he=('he', dict(way=[(0, 0, -3.2), (1.2, 0, -3.2), (6, 0, 1.9)], t0=0., t1=6., holds=[(0, CARRY), (2.6, CARRY), (3.6, SHARE)], yaw=[(0, 0), (6, 0)]), lambda t: (.5*math.sin(t*.9), 0, -.3)),
 t_she=('she', dict(way=[(0, 1.4, -3.2), (1.2, 1.4, -3.2), (6, 1.4, 1.6)], t0=0., t1=6., holds=[(0, SHOULDER)], yaw=[(0, 0), (6, 0)]), lambda t: (.7*math.sin(t*.8+1), .05, -.4)))
if __name__ == '__main__':
    for T in sys.argv[1:]: w, k, wd = TAKES[T]; P, B, G = folk(w); play(P, Take(B, G, **k), T, wd)
