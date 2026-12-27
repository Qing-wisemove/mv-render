"""people.py : baked takes -> vertex data for the renderer. Silk is refined to twice the grid, folds get their shade, everything is interpolated between frames."""
import numpy as np, scipy.sparse as sp
from collections import OrderedDict
def cr(n, wrap):
    """matrix n -> 2n (wrap) or 2n-1 points, Catmull-Rom"""
    m = 2*n if wrap else 2*n-1; r, c, v = [], [], []; f = (lambda i: i % n) if wrap else (lambda i: min(max(i, 0), n-1))
    for j in range(m):
        i = j//2
        if j % 2 == 0: r.append(j); c.append(i); v.append(1.)
        else:
            for q, w in ((-1, -.0625), (0, .5625), (1, .5625), (2, -.0625)): r.append(j); c.append(f(i+q)); v.append(w)
    return sp.csr_matrix((v, (r, c)), (m, n))
class Take:
    def __init__(s, f, up=True, fine=True):
        z = np.load(f, allow_pickle=True); s.X, s.Y, s.rf, s.rid, s.ruv, s.t0 = z['X'], z['Y'], z['rf'].astype(np.int64), z['rid'], z['ruv'], float(z['t0']); s.K = z['K'] if 'K' in z.files else None; s.pj = z['pj'] if 'pj' in z.files else None; s.k = float(z['k']); s.n = len(s.Y); rv = z['rv']; s.cyc = float(z['cyc']) if 'cyc' in z.files else 0; W, L, F, U, E_, o = [], [], [], [], [], 0; nr = s.Y.shape[1]
        E = [np.zeros((nr, 4))]; E[0][:, 0] = s.rid; E[0][:, 2] = rv[:, 2]-np.median(rv[s.rid == 5][:, 2]); U = [s.ruv.astype(float)]; F = [s.rf]; o = nr
        for n, a, R, K, wrap, part in z['parts']:
            wrap = bool(wrap); A = cr(R, False); B = cr(K, wrap); M = sp.kron(A, B).tocsr(); I = sp.csr_matrix((np.ones(R*K), (np.arange(R*K), np.arange(a, a+R*K))), (R*K, s.X.shape[1])); W.append(M@I); r2, k2 = 2*R-1, (2*K if wrap else 2*K-1)
            q = np.arange(R*K).reshape(R, K); Lp = sp.lil_matrix((R*K, R*K)); nb = []                              # curvature of the coarse grid
            for d in (1, 2): nb += [(np.roll(q, -d, 1), np.roll(q, d, 1))] if wrap else [(q[:, np.minimum(np.arange(K)+d, K-1)], q[:, np.maximum(np.arange(K)-d, 0)])]
            rows = np.concatenate([q.ravel()]*5); cols = np.concatenate([nb[0][0].ravel(), nb[0][1].ravel(), nb[1][0].ravel(), nb[1][1].ravel(), q.ravel()]); vals = np.concatenate([np.full(R*K*4, .25), np.full(R*K, -1.)]); L.append(M@sp.csr_matrix((vals, (rows, cols)), (R*K, R*K))@I)
            G = np.arange(r2*k2).reshape(r2, k2)+o; H = np.concatenate([G, G[:, :1]], 1) if wrap else G; F += [np.stack([H[:-1, :-1], H[1:, :-1], H[1:, 1:]], -1).reshape(-1, 3), np.stack([H[:-1, :-1], H[1:, 1:], H[:-1, 1:]], -1).reshape(-1, 3)]
            P0 = s.X[0][a:a+R*K].reshape(R, K, 3); wd = np.linalg.norm(np.diff(P0, axis=1), axis=2).sum(1).max(); ln = np.linalg.norm(np.diff(P0, axis=0), axis=2).sum(0).mean(); uu, vv = np.meshgrid(np.linspace(0, 1, k2), np.linspace(0, 1, r2)); small = part in (2, 9, 10, 11); U.append(np.stack([uu.ravel()*(1 if small else wd), vv.ravel()], 1)); e = np.zeros((r2*k2, 4)); e[:, 0] = part; e[:, 2] = uu.ravel(); e[:, 3] = vv.ravel()*ln; E.append(e); o += r2*k2
        s.W = sp.vstack(W).tocsr().astype('f4') if W else None; s.L = sp.vstack(L).tocsr().astype('f4') if L else None; s.F = np.concatenate(F).astype('i4'); s.U = np.concatenate(U).astype('f4'); s.E = np.concatenate(E).astype('f4'); s.nv = o; s.nr = nr; m = len(s.F); s.S = sp.csr_matrix((np.ones(3*m, 'f4'), (s.F.T.ravel(), np.tile(np.arange(m), 3))), (o, m)); s.ca = OrderedDict()
    def at(s, i):
        i = int(np.clip(i, 0, s.n-1))
        if i in s.ca: return s.ca[i]
        p = s.Y[i]; c = np.zeros(s.nv, 'f4')
        if s.W is not None: x = s.X[i]; p = np.concatenate([p, s.W@x]); l = s.L@x
        f = s.F; n = np.cross(p[f[:, 1]]-p[f[:, 0]], p[f[:, 2]]-p[f[:, 0]]).astype('f4'); n = s.S@n; n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-12
        if s.W is not None: c[s.nr:] = np.clip((l*n[s.nr:]).sum(1)*85., 0, 1)
        r = np.concatenate([p, n, s.U, s.E], 1).astype('f4'); r[:, 9] = np.where(np.arange(s.nv) < s.nr, r[:, 9], c); s.ca[i] = r
        while len(s.ca) > 4: s.ca.popitem(False)
        return r
    def v(s, t):
        q = min(max((t-s.t0)*24, 0), s.n-1); i = int(q); a = q-i; A = s.at(i); return A if a < 1e-4 else A*(1-a)+s.at(i+1)*a
    def bone(s, t, j):
        """0 left wrist, 1 right wrist, 2 head, 3 chest -> 3x4 matrix"""
        q = min(max((t-s.t0)*24, 0), s.n-1); i = int(q); a = q-i; return s.K[i, j]*(1-a)+s.K[min(i+1, s.n-1), j]*a
    def joint(s, t, j): q = min(max((t-s.t0)*24, 0), s.n-1); i = int(q); a = q-i; return s.pj[i, j]*(1-a)+s.pj[min(i+1, s.n-1), j]*a
h = lambda c: tuple(int(c[i:i+2], 16)/255 for i in (0, 2, 4)); Z = (0, 0, 0)
def P_(name, d): return (name, *_p(d))
def _p(d):
    B = {1: ('efc9a4', 'e8a78c'), 2: ('23222a', '4a4450'), 3: ('f1ece0', 'c9bda6'), 4: ('ece4d2', 'cfc4ab'), 9: ('d2281f', 'd2281f'), 12: ('f5efe2', 'f5efe2')}; B.update(d); a, b = [Z]*16, [Z]*16
    for i, (x, y) in B.items(): a[i], b[i] = h(x), h(y)
    return a, b
HE = P_('he', {5: ('3f7f8c', '1f3f55'), 6: ('1f3f55', 'd9b36a'), 7: ('3f7f8c', '1f3f55'), 8: ('3f7f8c', 'efe7d3'), 11: ('d9b36a', 'd9b36a'), 13: ('e9dcc0', 'e9dcc0'), 14: ('2c5f73', '2c5f73')})
SHE = P_('she', {5: ('f0e6cf', 'c58a4a'), 6: ('c0763c', 'e2bd77'), 7: ('6fa58c', 'e2c88f'), 8: ('f0e6cf', 'c58a4a'), 10: ('e8c98a', 'c58a4a'), 11: ('c0763c', 'c0763c'), 13: ('f4ead4', 'f4ead4'), 14: ('2f6d74', '2f6d74')})
CROWD = P_('crowd', {1: ('7a5236', '6a452c'), 5: ('8a6238', '3b2a1f'), 6: ('3b2a1f', 'c69a58'), 7: ('8a6238', '3b2a1f'), 8: ('8a6238', '3b2a1f'), 11: ('3b2a1f', '3b2a1f'), 13: ('b98f58', 'b98f58'), 14: ('5e4128', '5e4128'), 15: ('c79a52', '7a5527')})
HALL = P_('hall', {2: ('232327', '3a3a40'), 5: ('6d7379', '4e5359'), 6: ('39424c', '4a5560'), 1: ('b9b0a8', 'b0a49c')})
HALLF = P_('hallf', {2: ('232327', '3a3a40'), 5: ('8a8f94', '63686e'), 6: ('39424c', '4a5560'), 1: ('c9bfb4', 'c0b0a4'), 9: ('2a2a33', '2a2a33')})

def I_(name, d):
    """ink and light colour: paper colour of every part and its shade"""
    a, b = [Z]*16, [Z]*16
    for i, (x, y) in d.items(): a[i], b[i] = h(x), h(y)
    return (name, a, b)
SK, HA = ('efd0ae', 'd9ad8b'), ('2b2628', '4a3f3a')
HE2 = I_('he2', {1: SK, 2: HA, 3: ('37424f', '252d38'), 4: ('3c4858', '2a3341'), 5: ('5c87a0', '3a5d74'), 6: ('6f9c84', '46735e'), 7: ('5c87a0', '3a5d74'), 8: ('5c87a0', '3a5d74'), 12: ('f3ead8', 'cbbfab'), 13: ('33455c', '232f42')})
SHE2 = I_('she2', {1: SK, 2: HA, 3: ('37424f', '252d38'), 5: ('f1e7d3', 'cdbfa8'), 6: ('4b6f8b', '33506a'), 7: ('86a893', '587d6b'), 8: ('f1e7d3', 'cdbfa8'), 9: ('cf2f2f', '8e1f28'), 12: ('f6efe0', 'd2c6b2'), 13: ('6f9c84', '46735e')})
HEI = I_('hei', {1: ('ece1d4', 'cfc2b4'), 2: ('26262a', '45444a'), 3: ('4a4e54', '32363b'), 4: ('6d7278', '4c5157'), 5: ('b9bcbd', '8b8f93'), 6: ('54595f', '383c42'), 7: ('b9bcbd', '8b8f93'), 8: ('c6c8c8', '979a9d'), 12: ('f4f2ea', 'cfccc4'), 13: ('4b5056', '31353a')})
def mixpal(a, b, w):
    w = round(min(max(w, 0), 1)*40)/40; f = lambda p, q: tuple(x*(1-w)+y*w for x, y in zip(p, q)); return (f'{a[0]}>{b[0]}{w}', [f(p, q) for p, q in zip(a[1], b[1])], [f(p, q) for p, q in zip(a[2], b[2])])
def facetex(f):
    """pictures of eyes, brows, mouth and skin of one model as layers 0..8"""
    z = np.load(f, allow_pickle=True); m = [str(x) for x in z['mats']]; from PIL import Image; O = []
    for key_ in ('Face_00_SKIN', 'FaceMouth', 'EyeWhite', 'EyeIris', 'EyeHighlight', 'FaceEyeline', 'FaceEyelash', 'FaceBrow', 'HairBack'):
        i = [k for k, n in enumerate(m) if key_ in n][0]; O.append(np.asarray(Image.fromarray(z[f'tex_{i}']).resize((1024, 1024), Image.LANCZOS)))
    return np.stack(O)
def facetex_to(E, name, f):
    import moderngl as mg; a = facetex(f); t = E.c.texture_array((1024, 1024, len(a)), 4, a.tobytes()); t.repeat_x = t.repeat_y = True; t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.anisotropy = 8.; E.im[name] = t

CROWD = P_('crowd', {1: ('4c443d', '3a342f'), 2: ('232326', '38383c'), 3: ('2c2e31', '1d1f22'), 4: ('3a3c40', '26282c'), 5: ('5c5f62', '33363a'), 6: ('26282c', '1a1c1f'), 7: ('5c5f62', '33363a'), 8: ('686b6d', '3c3f43'), 11: ('26282c', '1a1c1f'), 12: ('cfc6b0', 'a89f8a'), 13: ('45484c', '2c2e32'), 14: ('3a3c40', '26282c'), 15: ('d2c096', '94805a')})
