"""brush.py : a sheet of paper, a loaded brush and a cup of ink. No bodies, no models: every figure is a list of strokes and pours placed by hand."""
import numpy as np, cv2; from scipy.spatial import cKDTree
sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1)); G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), max(s, .3))
def spline(P, n=160, closed=False):
    """Catmull-Rom through rows of any width"""
    P = np.asarray(P, float); Q = np.concatenate([P[-1:], P, P[:2]]) if closed else np.concatenate([2*P[:1]-P[1:2], P, 2*P[-1:]-P[-2:-1]]); m = len(P) if closed else len(P)-1; k = max(n//m, 6); t = np.linspace(0, 1, k, endpoint=False)[:, None]; O = []
    for i in range(m): a, b, c, d = Q[i:i+4]; O.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.concatenate(O+([] if closed else [P[-1:]]))
class Sheet:
    def __init__(s, W, H, seed=1, ss=2):
        s.W, s.H, s.ss = W*ss, H*ss, ss; s.D = np.zeros((s.H, s.W), np.float32); s.P = np.zeros((s.H, s.W, 3), np.float32); s.r = np.random.default_rng(seed); s.mask = np.zeros((s.H, s.W), np.float32)
    def noise(s, h, w, px, py=None, o=1, r=None):
        r = r or s.r; py = py or px; out = 0; a = 1; t = 0
        for _ in range(o):
            gh, gw = max(int(h/py)+3, 4), max(int(w/px)+3, 4); g = cv2.resize(r.random((gh, gw)).astype(np.float32), (int(gw*px)+2, int(gh*py)+2), interpolation=cv2.INTER_CUBIC)[:h, :w]
            if g.shape != (h, w): g = cv2.resize(g, (w, h))
            out = out+a*g; t += a; a *= .52; px /= 2; py /= 2
            if min(px, py) < 1.3: break
        return np.clip(out/t, 0, 1)
    def put(s, x0, y0, d, col=None):
        h, w = d.shape
        if col is None: T = s.D[y0:y0+h, x0:x0+w]; T[:] = T+d*(1-.50*np.clip(T, 0, 1))
        else: s.P[y0:y0+h, x0:x0+w] = np.maximum(s.P[y0:y0+h, x0:x0+w], d[..., None]*np.asarray(col, np.float32))
    def box(s, Q, pad): x0, y0 = np.maximum(np.floor(Q[:, :2].min(0)-pad), 0).astype(int); x1, y1 = np.minimum(np.ceil(Q[:, :2].max(0)+pad), [s.W, s.H]).astype(int); return x0, y0, x1, y1
    def stroke(s, P, ink=.9, pale=None, side=1, dry=(.0, .5), press=(.5, 1, .9, .25), rough=.10, rim=.18, col=None, seed=None, fine=1.):
        """P rows x, y, half width (sheet pixels). ink on the loaded side, pale on the other; dry at start and at end; press = how the width breathes"""
        r = np.random.default_rng(seed if seed is not None else s.r.integers(1 << 30)); P = np.asarray(P, float)*s.ss; Q = spline(P, 200); L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(Q[:, :2], axis=0).T))]); u = L/L[-1]; Q[:, 2] = np.maximum(Q[:, 2]*np.interp(u, np.linspace(0, 1, len(press)), press), .45); T = np.gradient(Q[:, :2], axis=0); T /= np.hypot(*T.T)[:, None]+1e-9
        x0, y0, x1, y1 = s.box(Q, Q[:, 2].max()*1.35+4)
        if x1-x0 < 2 or y1-y0 < 2: return
        yy, xx = np.mgrid[y0:y1, x0:x1]; q = np.stack([xx.ravel(), yy.ravel()], 1).astype(float); dd, i = cKDTree(Q[:, :2]).query(q, distance_upper_bound=Q[:, 2].max()*1.4+4); ok = np.isfinite(dd); i = np.where(ok, i, 0); w = q-Q[i, :2]; v = np.where(ok, (w[:, 0]*-T[i, 1]+w[:, 1]*T[i, 0])/Q[i, 2], 9.).reshape(xx.shape).astype(np.float32); al = np.where(ok, (w*T[i]).sum(1), 0).reshape(xx.shape); sl = (u[i].reshape(xx.shape)+al/L[-1]).astype(np.float32); hw = Q[i, 2].reshape(xx.shape); cap = np.where((sl < 0) | (sl > 1), np.abs(np.where(sl < 0, sl, sl-1))*L[-1]/np.maximum(hw, .5), 0)
        rat = L[-1]/max(Q[:, 2].mean(), .5); ny, nx = 96, 420; mk = lambda c, a_: cv2.resize(r.random((max(int(a_), 3), c)).astype(np.float32), (nx, ny), interpolation=cv2.INTER_CUBIC); B = np.clip(.50*mk(13, rat*.10)+.32*mk(48, rat*.22)+.24*mk(170, rat*.5), 0, 1)
        bx = ((np.clip(v, -1.2, 1.2)/2.4+.5)*(nx-1)).astype(np.float32); by = (np.clip(sl, 0, 1)*(ny-1)).astype(np.float32); b = cv2.remap(B, bx, by, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT); eL = np.interp(np.clip(sl, 0, 1)*rat*1.3, np.arange(60), r.normal(0, 1, 60)); eR = np.interp(np.clip(sl, 0, 1)*rat*1.3, np.arange(60), r.normal(0, 1, 60)); e = np.where(v < 0, eL, eR)*rough*.5; rr = np.sqrt(v**2+cap**2)+e+(b-.5)*rough*.8
        aa = 1.1/np.maximum(hw, .6); body = sm(1+aa, 1-aa, rr); dr = dry[0]+(dry[1]-dry[0])*np.clip(sl, 0, 1)**1.4; dr = dr*(.75+.5*np.clip(-v*side*.5+.5, 0, 1)); hole = sm(dr-.07, dr+.07, b+.02) if max(dry) > 0 else 1.
        pale = ink*.8 if pale is None else pale; ld = np.clip(v*side*.5+.5+(b-.5)*.35, 0, 1); tone = pale+(ink-pale)*ld**1.4; tone = tone*(1.05-.28*np.clip(sl, 0, 1))*(.86+.28*b)+rim*np.exp(-np.clip(1-rr, 0, 9)*hw/(1.6*s.ss)); s.put(x0, y0, (body*hole*np.clip(tone, 0, 1.3)).astype(np.float32), col)
    def pour(s, P, ink=.8, pale=.2, dirv=(0, 1), torn=.10, unit=60, clouds=.5, rim=.30, wet=.35, closed=True, col=None, seed=None, only=None):
        """a shape of wet ink: P is its outline. dirv points to where the ink ran and is darkest"""
        r = np.random.default_rng(seed if seed is not None else s.r.integers(1 << 30)); Q = spline(np.asarray(P, float)[:, :2]*s.ss, 240, True); U = unit*s.ss; x0, y0, x1, y1 = s.box(Q, U*.5); h, w = y1-y0, x1-x0
        if h < 3 or w < 3: return
        M = np.zeros((h, w), np.uint8); cv2.fillPoly(M, [np.round((Q-[x0, y0])*16).astype(np.int32)], 255, cv2.LINE_AA, 4); m = M > 127; d = cv2.distanceTransform(m.astype(np.uint8), cv2.DIST_L2, 5)-cv2.distanceTransform((~m).astype(np.uint8), cv2.DIST_L2, 5); n1 = s.noise(h, w, U*.55, o=6, r=r)-.5; n2 = s.noise(h, w, U*.10, o=4, r=r)-.5; loose = sm(.45, .68, s.noise(h, w, U*1.3, o=2, r=r)); d = d+(n1*1.5*(.35+loose)+n2*.45)*torn*U*2; a = sm(-1.2, 1.2, d)
        yy, xx = np.mgrid[y0:y1, x0:x1]; g = (xx*dirv[0]+yy*dirv[1])/np.hypot(*dirv); lo, hi = np.quantile(g[m], [.03, .97]) if m.any() else (0, 1); g = np.clip((g-lo)/(hi-lo+1e-6), 0, 1); c = s.noise(h, w, U*.9, o=5, r=r); t = np.clip(g+(c-.5)*2*clouds, 0, 1); tone = pale+(ink-pale)*t**1.3; iso = np.abs(s.noise(h, w, U*.8, o=5, r=r)-.5); tone = tone+.16*np.exp(-iso/.012)*tone; tone = tone+rim*np.exp(-np.clip(d, 0, 1e3)/(1.5*s.ss))*(.4+.9*c); halo = np.exp(-np.clip(-d, 0, 1e4)/(.10*U))*(1-a)*sm(.42, .60, s.noise(h, w, U*.35, o=6, r=r))*wet*tone
        s.put(x0, y0, np.clip(a*tone+halo, 0, 1.3).astype(np.float32), col)
    def spray(s, p, dirv, n=60, reach=100, size=2., spread=.6, ink=.85, seed=None):
        r = np.random.default_rng(seed if seed is not None else s.r.integers(1 << 30)); a0 = np.arctan2(dirv[1], dirv[0]); C = np.zeros((s.H, s.W), np.uint8)
        for _ in range(n):
            a = a0+r.normal(0, spread); L = reach*r.random()**1.6*1.4; q = (np.asarray(p, float)+np.array([np.cos(a), np.sin(a)])*L)*s.ss; R = max(size*s.ss*min(r.pareto(1.9)*.30+.14, 1.5)*(1-.4*L/(1.4*reach)), .5); el = 1+1.2*r.random(); cv2.ellipse(C, (int(q[0]*16), int(q[1]*16)), (int(R*el*16), int(R*16)), np.degrees(a), 0, 360, int(255*(.5+.5*r.random())), -1, cv2.LINE_AA, 4)
        s.put(0, 0, C.astype(np.float32)/255*ink)
    def image(s, paper, wash=None, pig=None):
        """paper colour, wash = pale ink of the set (H, W), pig = its pigments (H, W, 3); both already on the sheet's size"""
        r = np.random.default_rng(7); fib = .5*s.noise(s.H, s.W, 6, 3, r=r)+.5*s.noise(s.H, s.W, 80, o=5, r=r); C = np.asarray(paper, np.float32)*(.955+.075*fib)[..., None]; A = (np.clip(s.D, 0, 1.25)**1.1*2.75)[..., None]*np.array([1.02, .985, .93], np.float32)
        if wash is not None: A = A+wash[..., None]*np.array([1.02, .985, .93], np.float32)
        if pig is not None: A = A+pig
        A = A*(1-.0*s.P)+s.P; return cv2.resize((np.clip(C*np.exp(-A), 0, 1)*255).astype(np.uint8), (s.W//s.ss, s.H//s.ss), interpolation=cv2.INTER_AREA)
RED = (.10, 2.3, 2.2)
