"""alive.py : a second pass over an acted take. Every joint follows its parent a little later and swings slightly past its goal before it settles (second-order follow-through); hands that touch something are brought back to the thing."""
import numpy as np, math
from human import Human
PAR = {'LowerBack': 'Hips', 'Spine': 'LowerBack', 'Spine1': 'Spine', 'Neck': 'Spine1', 'Neck1': 'Neck', 'Head': 'Neck1', **{s+a: (s+b if b != 'Spine1' else b) for s in ('Left', 'Right') for a, b in (('Shoulder', 'Spine1'), ('Arm', 'Shoulder'), ('ForeArm', 'Arm'), ('Hand', 'ForeArm'))}}
# natural frequency (Hz), damping, first response (<0 = a small move the other way before the start), delay (s)
DYN = {'LowerBack': (3.4, .72, .0, .0), 'Spine': (3.1, .68, .0, .010), 'Spine1': (2.9, .64, -.1, .020), 'Neck': (3.6, .66, .2, .0), 'Neck1': (3.4, .62, .2, .0), 'Head': (3.2, .56, .1, .0), 'Shoulder': (3.4, .66, .0, .015), 'Arm': (3.0, .62, -.15, .03), 'ForeArm': (2.8, .56, -.1, .055), 'Hand': (2.6, .48, .0, .085)}
def orth(M): u, _, v = np.linalg.svd(M); d = np.linalg.det(u@v); u[..., :, 2] *= d[..., None]; return u@v
class Alive:
    """wraps a take A(t) -> (R, root, hands). A.contact(t) -> dict(L=0..1, R=0..1), A.loose(t) -> 0 (keep the recorded motion) .. 1 (full follow-through)"""
    HZ = 96
    def __init__(s, A, body):
        s.A, s.B = A, body; s.T0, s.T1 = A.T0, A.T1; J = s.J = body.J; n = int(round((s.T1-s.T0)*s.HZ))+1; h = 1/s.HZ; s.R, s.root, s.spec = [], [], []
        for i in range(n): R, r, f = A(s.T0+i*h); s.R.append(R); s.root.append(r); s.spec.append(f)
        s.R = np.array(s.R); s.root = np.array(s.root); T = s.T0+np.arange(n)*h; L = {}
        for j, p in PAR.items():
            X = np.swapaxes(s.R[:, J[p]], 1, 2)@s.R[:, J[j]]; f, z, r, dl = DYN[j.replace('Left', '').replace('Right', '')]; k = int(round(dl*s.HZ)); X = np.concatenate([np.repeat(X[:1], k, 0), X[:n-k]]) if k else X; k1, k2, k3 = z/(math.pi*f), 1/(2*math.pi*f)**2, r*z/(2*math.pi*f); y = X[0].copy(); v = np.zeros((3, 3)); Y = np.zeros_like(X); px = X[0]; sub = 3; hs = h/sub
            for i in range(n):
                xd = (X[i]-px)/h; px = X[i]
                for _ in range(sub): y = y+hs*v; v = v+hs*(X[i]+k3*xd-y-k1*v)/k2
                Y[i] = y
            L[j] = (X, orth(Y))
        G = s.R.copy(); w = np.array([A.loose(t) if hasattr(A, 'loose') else 1. for t in T])
        for j, p in PAR.items():                                                       # parents come first in PAR
            X = np.swapaxes(s.R[:, J[p]], 1, 2)@s.R[:, J[j]]; M = orth(X*(1-w[:, None, None])+L[j][1]*w[:, None, None]); G[:, J[j]] = G[:, J[p]]@M
        s.G = G
        for i, t in enumerate(T):
            c = A.contact(t) if hasattr(A, 'contact') else {}
            for q, side in (('L', 'Left'), ('R', 'Right')):
                a = c.get(q, 0.)
                if a > 0:
                    x = '.'+q; W, E = body.fk(s.R[i], s.root[i], ['wrist'+x, 'lowerarm01'+x]); S_ = body.fk(s.R[i], s.root[i], ['upperarm01'+x])[0]; pole = E-(S_+W)/2; H0 = s.R[i][J[side+'Hand']].copy(); body.hand(s.G[i], s.root[i], side, W, a, pole=pole); s.G[i][J[side+'Hand']] = orth(s.G[i][J[side+'Hand']]*(1-a)+H0*a)
    def __call__(s, t):
        q = min(max((t-s.T0)*s.HZ, 0), len(s.G)-1.001); i = int(q); a = q-i; R = orth(s.G[i]*(1-a)+s.G[i+1]*a) if a > 1e-3 else s.G[i].copy(); return R, s.root[i]*(1-a)+s.root[i+1]*a, {q: s.fidget(f, t, k) for k, (q, f) in enumerate(s.spec[i].items())}
    @staticmethod
    def fidget(f, t, k):
        """small life in fingers that do not grip"""
        if f[2][0] > 45: return f
        A = (2.5, 4, 4, 6, 6); w = [A[j]*(.6*math.sin(t*1.9+j*1.3+k*2.1)+.4*math.sin(t*3.1+j*2.2+k)) for j in range(5)]; return tuple(tuple(max(x+w[j]*(.5, .8, .5)[m], 0) for m, x in enumerate(f[j])) for j in range(5))+(f[5], f[6])
    def __getattr__(s, n): return getattr(s.__dict__['A'], n)
class Swing:
    """what is left loose of the hair: three pendulums driven by the head, returns displacement vectors (metres per metre of strand)"""
    def __init__(s): s.x = np.zeros((3, 3)); s.v = np.zeros((3, 3)); s.p = s.pv = None; s.f = (2.1, 2.9, 3.8)
    def step(s, p, dt, wind=(0, 0, 0)):
        if s.p is None: s.p, s.pv = p.copy(), np.zeros(3)
        v = (p-s.p)/dt; a = np.clip((v-s.pv)/dt, -60, 60); s.p, s.pv = p.copy(), v; n = 6; h = dt/n
        for k, f in enumerate(s.f):
            w = 2*math.pi*f; tgt = np.clip(-(v-np.asarray(wind))*.030, -.35, .35)
            for _ in range(n): s.v[k] += h*(-w*w*(s.x[k]-tgt)-2*.22*w*s.v[k]-a*1.25); s.x[k] += h*s.v[k]
        s.x = np.clip(s.x, -.55, .55); return s.x.copy()
