"""Skinned people: mocap or hand-set poses -> 163 bone matrices per person."""
import numpy as np
from pathlib import Path
class Human:
    def __init__(s, path):
        z = np.load(path); s.z = z; s.V = z['V']; s.head = z['head']; s.tail = z['tail']; s.par = z['par']; s.bj = z['bj']; s.names = list(z['names']); s.cj = list(z['cj']); s.rd = z['rd']; s.ix = {n: i for i, n in enumerate(s.names)}; s.J = {n: i for i, n in enumerate(s.cj)}
        s.off = np.where(s.par[:, None] >= 0, s.head-s.head[np.maximum(s.par, 0)], s.head); s.m = {}
    def clip(s, n):
        if n not in s.m: s.m[n] = (s.z['q_'+n].astype(np.float32), s.z['r_'+n])
        return s.m[n]
    @staticmethod
    def q2m(q):
        q = q/np.linalg.norm(q, axis=-1, keepdims=True); x, y, z, w = np.moveaxis(q, -1, 0)
        return np.stack([np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], -1), np.stack([2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], -1), np.stack([2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1)], -2)
    def mocap(s, n, f, keep=0.):
        """joint rotations (J,3,3) and root position at float frame f (30 fps, ping-pong); keep: how much of the travel stays"""
        Q, r = s.clip(n); N = len(Q)-1; f = abs((f+N) % (2*N)-N); i = min(int(f), N-1); a = f-i; b = Q[i+1]*np.sign((Q[i]*Q[i+1]).sum(-1, keepdims=True)+1e-9); q = Q[i]*(1-a)+b*a; p = r[i]*(1-a)+r[i+1]*a
        c = r.mean(0) if keep == 0 else r[0]; return s.q2m(q), np.array([(p[0]-c[0])*(keep or .35), p[1], (p[2]-c[2])*(keep or .35)])
    def walk(s, t, up=1., rate=.85, clip='136_01', f0=64, per=38):
        """endless walk along +z: rotations, hip height, metres walked"""
        Q, r = s.clip(clip); c = t*30*rate/per; k = np.floor(c); f = f0+(c-k)*per; i = int(f); a = f-i; g = lambda i: s.q2m(Q[i]); w = np.clip((c-k-.85)/.15, 0, 1); q = s.sl(Q[i], Q[i+1], a); q = s.sl(q, s.sl(Q[i-per], Q[i-per+1], a), w) if w > 0 else q
        d = r[f0+per]-r[f0]; L = np.hypot(d[0], d[2]); h = np.arctan2(d[0], d[2]); H = s.rot((0, 1, 0), -np.degrees(h)); R = H@s.q2m(q)
        if up:
            Z = lambda R, k: s.near(R, k*up)
            for j, k in (('LowerBack', .5), ('Spine', .72), ('Spine1', .8), ('Neck', .8), ('Neck1', .8), ('Head', .85), ('LeftShoulder', .8), ('RightShoulder', .8)): R[s.J[j]] = Z(R[s.J[j]], k)
        return R, r[i, 1]*(1-a)+r[i+1, 1]*a, (k+(c-k))*L
    @staticmethod
    def sl(a, b, t): b = b*np.sign((a*b).sum(-1, keepdims=True)+1e-9); return a*(1-t)+b*t
    @staticmethod
    def near(R, k):
        """pull a rotation towards identity"""
        a = np.arccos(np.clip((np.trace(R)-1)/2, -1, 1))
        if a < 1e-4: return R
        v = np.array([R[2, 1]-R[1, 2], R[0, 2]-R[2, 0], R[1, 0]-R[0, 1]]); return Human.rot(v, np.degrees(a)*(1-k))
    @staticmethod
    def align(a, b):
        a = np.asarray(a, float)/np.linalg.norm(a); b = np.asarray(b, float)/np.linalg.norm(b); v = np.cross(a, b); c = a@b
        if c < -.9999: return np.diag([-1., 1, -1]) if abs(a[1]) > .5 else np.diag([-1., -1, 1])
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
    @staticmethod
    def rot(ax, deg):
        ax = np.asarray(ax, float); ax = ax/np.linalg.norm(ax); a = np.radians(deg); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
    def rest(s): return np.tile(np.eye(3), (len(s.cj), 1, 1))
    def aim(s, R, j, d, base=None):
        """point limb j along d; base: rotation already carried by the body"""
        B = np.eye(3) if base is None else base; R[s.J[j]] = s.align(B@s.rd[s.J[j]], d)@B
    def bones(s, R, root, scale=1., finger=None, lid=0.):
        """R (K,J,3,3) or (J,3,3), root (K,3): hip position -> (K,163,3,4) skin matrices"""
        one = R.ndim == 3; R = R[None] if one else R; root = np.atleast_2d(np.asarray(root, float)); K = len(R); G = R[:, s.bj].copy()
        if finger: 
            for n, i in sorted(s.ix.items(), key=lambda x: x[1]):
                b = n.split('.')[0]
                if b.startswith('finger') and b[6] in finger: 
                    k = int(b[8])*finger[b[6]]; side = 1 if n.endswith('.L') else -1; h = s.ix['wrist'+n[-2:]]; w = s.head[s.ix['finger5-1'+n[-2:]]]-s.head[s.ix['finger2-1'+n[-2:]]]; G[:, i] = G[:, h]@s.rot(w, k*side)
        if lid:
            for x in '.L', '.R':
                for n, a in (('orbicularis03', 1.), ('orbicularis04', -.25)): i = s.ix[n+x]; G[:, i] = G[:, s.par[i]]@s.rot((1, 0, 0), lid*a)
        P = np.zeros((K, len(s.par), 3))
        for b, p in enumerate(s.par): P[:, b] = root if p < 0 else P[:, p]+np.einsum('kij,j->ki', G[:, p], s.off[b])
        M = np.zeros((K, len(s.par), 3, 4), np.float32); M[..., :3] = G*scale; M[..., 3] = P-np.einsum('kbij,bj->kbi', G, s.head); return M[0] if one else M
    def mouth(s, M):
        """where the lips are, skinned like the mesh"""
        if not hasattr(s, '_mo'): V = s.V; k = np.unique(s.z['f_body']); k = k[(np.abs(V[k, 0]) < .012) & (V[k, 1] > 1.585) & (V[k, 1] < 1.615)]; s._mo = int(k[V[k, 2].argmax()])
        i = s._mo; B = np.einsum('k,kij->ij', s.z['ww'][i], M[s.z['wi'][i]]); return B[:, :3]@s.V[i]+B[:, 3]
    def joint(s, M, n, tail=False): i = s.ix[n]; p = (s.tail if tail else s.head)[i]; return M[i, :, :3]@p+M[i, :, 3]
    @staticmethod
    def subdiv(v, f, i, w, bones=163):
        """one level of curved (Phong) subdivision, skin weights carried along"""
        v = np.asarray(v, float); fn = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); N = np.zeros_like(v)
        for k in range(3): np.add.at(N, f[:, k], fn)
        N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9; e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]); u, inv = np.unique(np.sort(e, 1), axis=0, return_inverse=True); inv = inv.reshape(-1); a, b = u.T; m = (v[a]+v[b])/2
        pr = lambda q: m-((m-v[q])*N[q]).sum(1, keepdims=True)*N[q]
        M = m*.25+.75*(pr(a)+pr(b))/2; W = np.zeros((len(u), bones), np.float32); r = np.arange(len(u))
        for q in (a, b):
            for k in range(4): np.add.at(W, (r, i[q, k]), w[q, k]*.5)
        ix = np.argsort(-W, 1)[:, :4]; ww = np.take_along_axis(W, ix, 1); ww /= ww.sum(1, keepdims=True); n = len(f); o = len(v); x, y, z = inv[:n]+o, inv[n:2*n]+o, inv[2*n:]+o
        F = np.concatenate([np.c_[f[:, 0], x, z], np.c_[x, f[:, 1], y], np.c_[z, y, f[:, 2]], np.c_[x, y, z]]); return np.concatenate([v, M]), F, np.concatenate([i, ix.astype(np.uint8)]), np.concatenate([w, ww])
