"""figure.py : the two students, second design. Skull, face and hands come from a free anime base (数据/he_vrm.npz, she_vrm.npz, made by vrm_bake.py); hair, clothes, eyes and proportions are ours.
part numbers: 1 skin, 2 hair, 3 shoes, 4 trousers, 5 body cloth, 6 belt, 7 skirt, 8 sleeve, 9 ribbon, 12 inner collar, 13 collar band; face pictures 20.. = 20 face skin, 21 mouth, 22 eye white, 23 iris, 24 glint, 25 eye line, 26 lash, 27 brow, 28 scalp"""
import numpy as np, math
from human import Human
from cloth import Cloth
from garment import nrm, smooth, pack
AL = {'spine03': 'spine04', 'neck02': 'neck01', 'neck03': 'neck01', 'shoulder01': 'clavicle', 'upperarm02': 'upperarm01', 'lowerarm02': 'lowerarm01', 'upperleg02': 'upperleg01', 'lowerleg02': 'lowerleg01'}
# degrees: five fingers root to tip, gaps thumb-index, index-middle, middle-ring, ring-little, wrist bend (to the palm)
HANDS = dict(rest=((9, 8, 5), (10, 15, 5), (15, 20, 10), (20, 30, 15), (25, 35, 20), (25, 4, 0, 2), 8), page=((12, 8, 4), (8, 6, 3), (10, 7, 3), (18, 12, 5), (24, 16, 8), (35, 4, 0, 3), 10), pinch=((22, 16, 8), (42, 14, 4), (24, 26, 12), (18, 34, 20), (14, 38, 24), (26, 6, 2, 3), 4),
             let=((10, 8, 5), (10, 10, 4), (18, 20, 8), (28, 32, 14), (32, 38, 20), (36, 5, 1, 4), 10), grip=((30, 35, 20), (55, 75, 40), (60, 80, 45), (60, 85, 50), (65, 85, 50), (18, 0, 0, 0), 0), run=((20, 25, 10), (35, 45, 20), (40, 50, 25), (45, 55, 30), (50, 60, 35), (20, 3, 0, 0), 0),
             part=((15, 8, 5), (8, 6, 3), (10, 8, 4), (15, 10, 5), (20, 15, 8), (40, 6, 0, 5), -14), pole=((25, 35, 20), (55, 80, 45), (60, 85, 50), (65, 90, 50), (70, 90, 55), (20, 0, 0, 0), 6), sing=((8, 6, 4), (4, 6, 3), (8, 10, 5), (14, 16, 8), (18, 20, 10), (30, 5, 1, 4), -6))
def hmix(a, b, w): return tuple(tuple(x*(1-w)+y*w for x, y in zip(p, q)) if isinstance(p, tuple) else p*(1-w)+q*w for p, q in zip(HANDS[a] if isinstance(a, str) else a, HANDS[b] if isinstance(b, str) else b))
class VH(Human):
    def __init__(s, path):
        super().__init__(path); base = dict(s.ix)
        for k, v in AL.items():
            for x in ('', '.L', '.R'):
                if v+x in base and k+x not in base: s.ix[k+x] = base[v+x]
        for x in '.L', '.R': s.ix['finger3-2'+x] = base['finger3-2'+x]
        s.pn = {}
        for x, sg in (('.L', 1), ('.R', -1)): a = s.head[base['finger3-1'+x]]-s.head[base['wrist'+x]]; b = s.head[base['finger2-1'+x]]-s.head[base['finger5-1'+x]]; n = np.cross(a, b); n /= np.linalg.norm(n); s.pn[x] = n*(1 if n[1] < 0 else -1)
    def hands(s, G, spec):
        """spec {'L': pose, 'R': pose} -> finger rotations written into G (bones x 3 x 3)"""
        for x in '.L', '.R':
            p = spec[x[1]]; h = G[s.ix['wrist'+x]]; n = s.pn[x]; across = s.head[s.ix['finger5-1'+x]]-s.head[s.ix['finger2-1'+x]]; across /= np.linalg.norm(across); sp = p[5]; off = {2: -(sp[1]-3), 3: 0., 4: sp[2]-1, 5: sp[2]+sp[3]-1}
            for f in range(1, 6):
                i1, i2 = s.ix[f'finger{f}-1{x}'], s.ix[f'finger{f}-2{x}']; d = s.head[i2]-s.head[i1]; d /= np.linalg.norm(d); cum = 0.
                if f > 1: ax = np.cross(d, n); q = np.cross(n, d); sg = 1. if np.cross(n, d)@across > 0 else -1.; Sp = Human.rot(n, off[f]*sg)
                else: to = n*.45+across*.9; to = to-d*(to@d); to /= np.linalg.norm(to); ax = np.cross(d, to); sg = 1. if np.cross(n, d)@across > 0 else -1.; Sp = Human.rot(n, -(sp[0]-32)*sg*.8)@Human.rot(d, 0)
                for k in range(3): cum += p[f-1][k]; G[s.ix[f'finger{f}-{k+1}{x}']] = h@Sp@Human.rot(ax, cum)
        return G
    def pose(s, R, root, spec):
        G = R[s.bj].copy(); G = s.hands(G, spec); P = np.zeros((len(s.par), 3))
        for b, p in enumerate(s.par): P[b] = root if p < 0 else P[p]+G[p]@s.off[b]
        M = np.zeros((len(s.par), 3, 4)); M[..., :3] = G; M[..., 3] = P-np.einsum('bij,bj->bi', G, s.head); return M
class Figure:
    def __init__(s, path, girl=False, dress='stage'):
        H = s.H = VH(path); z = s.z = H.z; s.girl, s.dress, s.hf = girl, dress, dress == 'hanfu'; s.V = V = H.V.astype(float); s.HT = float(V[:, 1].max()); s.k = s.HT/1.76; s.ix = H.ix; s.rigid = []; s.fm = z['fm']; s.F = z['F'].astype(int); s.mt = [str(m) for m in z['mats']]; s.wi, s.ww = z['wi'].astype(int), z['ww'].astype(float); s.top = s.HT; s.C = Cloth(); s.tp, s.ti, s.tw, s.look = [], [], [], {}; s.fv = []
        s.body(); s.hair(); s.clothes(); s.C.build(7); s.tp, s.ti, s.tw = np.concatenate(s.tp), np.concatenate(s.ti), np.concatenate(s.tw)
        o = s.ro = np.cumsum([0]+[len(r[0]) for r in s.rigid]); s.rv = np.concatenate([r[0] for r in s.rigid]); s.rf = np.concatenate([r[1]+a for r, a in zip(s.rigid, o)]); s.ri = np.concatenate([r[2] for r in s.rigid]); s.rw = np.concatenate([r[3] for r in s.rigid]); s.ruv = np.concatenate([r[4] for r in s.rigid]); s.rid = np.concatenate([np.full(len(r[0]), r[5], float) for r in s.rigid])
        # face morphs, as offsets on the packed vertices
        back = np.full(len(V), -1); src = np.concatenate([r[6] if r[6] is not None else np.full(len(r[0]), -1) for r in s.rigid]); s.mo = {}
        for n, a in zip(z['mnames'], z['mo0']):
            d = z['mo_'+str(n)]; k = (src >= a) & (src < a+len(d)); D = np.zeros((len(src), 3), 'f4'); D[k] = d[src[k]-a]; nz_ = np.abs(D).max(1) > 1e-6
            if nz_.any(): s.mo[str(n)] = (np.where(nz_)[0], D[nz_])
    def bone(s, n): return s.ix[n]
    def one(s, n, b): i = np.zeros((n, 4), int); w = np.zeros((n, 4)); i[:, 0] = s.bone(b); w[:, 0] = 1; return i, w
    def wt(s, *P):
        i = np.zeros(4, int); w = np.zeros(4)
        for j, (n, x) in enumerate(P): i[j] = s.bone(n); w[j] = x
        return i, w
    def add(s, v, f, i, w, part, uv=None, src=None): s.rigid.append((np.asarray(v, float), np.asarray(f, int), i, w, np.zeros((len(v), 2)) if uv is None else uv, part, src))
    def piece(s, f, part, uv=True, off=0.):
        u, inv = np.unique(f, return_inverse=True); v = s.V[u]; g = inv.reshape(-1, 3)
        if off: v = v+nrm(v, g)*off
        s.add(v, g, s.wi[u], s.ww[u], part, s.z['uv'][u].astype(float), u)
    def mat(s, key): return np.isin(s.fm, [i for i, m in enumerate(s.mt) if key in m])
    def body(s):
        nm = np.array([str(n).split('.')[0] for n in s.H.names]); dom = s.wi[np.arange(len(s.V)), s.ww.argmax(1)]; of = lambda *p: np.isin(dom, [k for k, n in enumerate(nm) if n.startswith(p)]); F = s.F; c = s.V[F].mean(1)
        for key, part in (('Face_00_SKIN', 20), ('FaceMouth', 21), ('EyeWhite', 22), ('EyeIris', 23), ('EyeHighlight', 24), ('FaceEyeline', 25), ('FaceEyelash', 26), ('FaceBrow', 27), ('HairBack', 28)): s.piece(F[s.mat(key)], part); s.rigid[-1][0][:, 2] += (.0032 if part == 24 else 0.)
        B = s.mat('Body_00_SKIN'); arm = of('lowerarm', 'wrist', 'finger')[F].all(1); neck = (of('neck', 'head')[F].all(1) & (c[:, 1] > s.H.head[s.bone('neck01')][1]-.030*s.k)) | ((abs(c[:, 0]) < .050*s.k) & (c[:, 1] > s.H.head[s.bone('neck01')][1]-(.060 if s.girl else .075)*s.k) & (c[:, 1] < s.H.head[s.bone('head')][1])); s.piece(F[B & (arm | neck)], 1); s.piece(F[s.mat('Shoes')], 3, off=.001)
        leg = B & (of('upperleg', 'lowerleg')[F].all(1)) & (c[:, 1] < .74*s.k)
        if not s.girl: s.piece(F[s.mat('Bottoms') & (c[:, 1] < .835*s.k)], 4, off=-.002)
        s.tv = s.V[np.unique(F[B])]; s.tw_ = np.unique(F[B])
    def hair(s):
        F, V = s.F, s.V; H = s.H; hb = 'head'; f = F[s.mat('Hair_00_HAIR_01') if s.girl else s.mat('Hair_00_HAIR')]; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
        u, inv = np.unique(f, return_inverse=True); g = inv.reshape(-1, 3); _, first = np.unique(np.round(V[u], 5), axis=0, return_inverse=True); first = first.reshape(-1); e = np.concatenate([first[g[:, [0, 1]]], first[g[:, [1, 2]]]]); n = first.max()+1; lab = cc(sp.csr_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)), False)[1][first]; keep = []; hx = s.H.head[s.bone('head')]
        for q in range(lab.max()+1):
            v = V[u[lab == q]]; lo, hi, cz = v[:, 1].min(), v[:, 1].max(), v[:, 2].mean(); r = v[v[:, 1].argmin()]
            if s.girl:
                back = lo < hx[1]-.02 and r[2] < .03; ok = not back
            else: tp_ = v[v[:, 1] > s.HT-.035*s.k]; ok = not (len(tp_) and tp_[:, 2].max() > .045*s.k and lo > s.HT-.16*s.k)
            keep.append(ok and not (s.hf and not s.girl))
        keep = np.array(keep)[lab[g[:, 0]]]; uv = s.z['uv'][u].astype(float); v = V[u].copy(); used = np.unique(g[keep]); ren = np.full(len(u), -1); ren[used] = np.arange(len(used))
        if s.girl:                                                                    # soften the blunt fringe: strands of different length, a little brow shows
            a = np.arctan2(v[:, 0], v[:, 2]); fr = (abs(a) < .95) & (v[:, 1] > hx[1]+.055*s.k); lowy = hx[1]+.105*s.k; cut = np.random.default_rng(4).random(lab.max()+1); t = np.clip((lowy+.05*s.k-v[:, 1])/(.05*s.k), 0, 1)*fr; t = t*np.clip((.95-abs(a))/.30, 0, 1); v[:, 1] += t*(.001+.024*cut[lab]**1.4)*s.k; v[:, 0] += t*(cut[lab]-.5)*.010*s.k; mx = np.array([v[lab == q, 0].mean() if (lab == q).any() else 0. for q in range(lab.max()+1)]); v[:, 0] = v[:, 0]*(1-.55*t**2)+mx[lab]*.55*t**2
        rt = np.array([v[lab == q, 1].max() if (lab == q).any() else 0. for q in range(lab.max()+1)]); lo = np.array([v[lab == q, 1].min() if (lab == q).any() else 0. for q in range(lab.max()+1)]); dn = np.clip((rt[lab]-v[:, 1])/np.maximum(rt[lab]-lo[lab], 1e-3), 0, 1); s.sw = (len(s.rigid), (np.maximum(rt[lab]-v[:, 1], 0)*dn**1.6)[used], (np.random.default_rng(2).integers(0, 3, lab.max()+1)[lab])[used])
        if len(used): s.add(v[used], ren[g[keep]], *s.one(len(used), hb), 2, uv[used])
        if s.girl or s.hf:
            # combed up: a smooth shell over the scalp that runs to the knot, then the tail and the red ribbon
            sc = s.V[np.unique(F[s.mat('HairBack')])]; c = np.array([0, (sc[:, 1].max()+hx[1]+.03*s.k)/2, (sc[:, 2].max()+sc[:, 2].min())/2-.004]); R = np.array([abs(sc[:, 0]).max()+.007*s.k, sc[:, 1].max()-c[1]+.010*s.k, (sc[:, 2].max()-sc[:, 2].min())/2+.004*s.k]); kn = s.knot = c+np.array([0, .74*R[1], -.84*R[2]-.004]); d0 = kn-c; d0 = d0/R; d0 /= np.linalg.norm(d0); m, n = 34, 72; P, U = [], []; e1 = np.array([1., 0, 0]); e2 = np.cross(d0, e1); e2 /= np.linalg.norm(e2)
            for i, th in enumerate(np.linspace(.10, 1., m)):
                row = []
                for a in np.linspace(0, 2*np.pi, n+1):
                    dr = math.cos(a)*e2+math.sin(a)*e1; lim = 1.62+.33*max(-dr[1], 0)*0+.42*np.clip(dr[1]*1.2, 0, 1); t = th*lim; q = d0*math.cos(t)+dr*math.sin(t); gr = 1+.010*math.sin(a*23)*th*(1-.4*th); row.append(c+q*R*gr)
                P.append(row)
            P = np.array(P); I = np.arange(m*(n+1)).reshape(m, n+1); fs = np.concatenate([np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3)]); vv = P.reshape(-1, 3); nn = nrm(vv, fs); out = ((nn*(vv-c)).sum(1) > 0).mean(); fs = fs if out > .5 else fs[:, ::-1]; uu = np.stack([np.tile(np.linspace(0, 1, n+1)*9, m), np.repeat(np.linspace(0, 1, m), n+1)], 1); s.add(vv, fs, *s.one(len(vv), hb), 2, uu); k = s.k
            Hd = (('head', 1.),); r = np.random.default_rng(3)
            for j in range(15): a = j/14*2*np.pi; rr = .019*(j > 0)*k; s.tail(f'pony{j}', kn+np.array([math.cos(a)*rr, math.sin(a)*rr, -.012]), ((.40 if not s.hf else .74 if s.girl else .50)-(.05 if not s.hf else .16)*r.random())*k, (.030 if j else .036)*k*(1 if not s.hf or s.girl else .80), Hd, 2, 4, rows=18, dirn=(0, -.95, -.32), side=(math.cos(a+1.3), .0, math.sin(a+1.3)), taper=.72, belly=.30)
            for j, (x, l) in enumerate(((-.016, .20), (.016, .30))): s.tail(f'red{j}', kn+np.array([x, .004, -.026])*k, l*k*1.25, .0115*k, Hd, 9, 5, rows=20, dirn=(x*7, -.95, -.22), side=(1, 0, .25*(1-2*j)), taper=.05)
            for sg, w in ((-1, 1.), (1, .82)) if s.girl and not s.hf else (): t = np.linspace(0, 1, 15); lp = np.stack([sg*(.004+.082*w*np.sin(np.pi*t)**.85), .034*w*np.sin(2*np.pi*t)+.016*np.sin(np.pi*t), -.012+.006*np.sin(np.pi*t)], 1)*k+kn; wd = np.array([sg*.004, .008, -.0125])*k; G = np.stack([lp-wd, lp, lp+wd], 1); I = np.arange(45).reshape(15, 3); s.add(G.reshape(-1, 3), np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]), *s.one(45, hb), 9)
            bk = 1. if not s.hf else 2.9 if not s.girl else 2.3; a, b = np.meshgrid(np.linspace(0, 2*np.pi, 13), np.linspace(.1, np.pi-.1, 7), indexing='ij'); I = np.arange(91).reshape(13, 7); s.add((np.stack([np.sin(b)*np.cos(a)*.013, np.cos(b)*.016, np.sin(b)*np.sin(a)*.012], -1).reshape(-1, 3)*bk+([0, .002, -.022] if not s.hf else [0, .020, .004]))*k+kn, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]), *s.one(91, hb), 2 if s.hf else 9)
            if s.hf: a = np.linspace(0, 2*np.pi, 9); L_ = np.array([-1., 1.])*.085*k; cy = np.stack([np.stack([np.full(9, x), np.cos(a)*.0035*k*(1 if x < 0 else .6), np.sin(a)*.0035*k*(1 if x < 0 else .6)], 1)+kn+[0, .026*k, .002*k] for x in L_]).reshape(-1, 3); I = np.arange(18).reshape(2, 9); s.add(cy, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]), *s.one(18, hb), 9)
    # ---- cloth
    def silk(s, name, P, md, ti, tw, part, grp, **kw):
        R, K = P.shape[:2]; s.C.grid(name, P, md, grp=grp, **kw); s.tp.append(P.reshape(-1, 3)); ti = np.asarray(ti); tw = np.asarray(tw, float)
        if ti.ndim == 2 and len(ti) == R: ti = np.repeat(ti, K, 0); tw = np.repeat(tw, K, 0)
        s.ti.append(ti.reshape(-1, 4)); s.tw.append(tw.reshape(-1, 4)); s.look[name] = part
    def tail(s, name, p, l, w, bones, part, grp, rows=20, dirn=(0, -1, 0), side=(1, 0, 0), taper=0., belly=0., cols=3):
        t = np.linspace(0, 1, rows); path = np.asarray(p, float)+np.asarray(dirn, float)*l*t[:, None]; sd = np.asarray(side, float); sd = sd/np.linalg.norm(sd); ww = w*(1-taper*t**1.6)*(np.sqrt(np.clip((1.02-t)/.22, 0, 1)) if part == 2 else 1.)*(1+belly*np.sin(np.pi*np.clip(t*1.4, 0, 1)))*(np.clip(.30+t*7, 0, 1) if part == 2 else 1.); P = np.stack([path+sd*ww[:, None]*q for q in np.linspace(-1, 1, cols)], 1); md = np.where(np.arange(rows) < 2, 0., 99.)[:, None]*np.ones((1, cols)); i, wt = s.wt(*bones); s.silk(name, P, md, np.tile(i, (rows, 1)), np.tile(wt, (rows, 1)), part, grp, bend=3e-6)
    def surf(s):
        """trunk as a smooth function: radius over angle (0 = front, + = her / his left) and height, hull of every slice"""
        from scipy.ndimage import gaussian_filter as GF; from scipy.spatial import ConvexHull, cKDTree; k = s.k; h = lambda n: s.H.head[s.bone(n)]; sx = h('upperarm01.L')[0]; s.y0, s.y1 = h('upperleg01.L')[1]-.02*k, h('neck01')[1]+.045*k; Y = np.linspace(s.y0, s.y1, 72); A = np.linspace(-np.pi, np.pi, 121); R = np.zeros((72, 121)); V = s.tv; s.cz = 0.01*k; nk = h('neck01')[1]
        for i, y in enumerate(Y):
            lim = (sx+.012*k) if y < h('upperarm01.L')[1]+.030*k else max(sx+.012*k-(y-h('upperarm01.L')[1]-.03*k)*3.2, .055*k); v = V[(abs(V[:, 1]-y) < .014*k) & (abs(V[:, 0]) < lim)]
            if len(v) < 6: R[i] = R[i-1]; continue
            p = np.stack([v[:, 0], v[:, 2]-s.cz], 1); q = p[ConvexHull(p).vertices]; q = np.concatenate([q, q[:1]])
            for j, a in enumerate(A):
                d = np.array([math.sin(a), math.cos(a)]); best = 0.
                for m in range(len(q)-1):
                    e = q[m+1]-q[m]; den = d[0]*e[1]-d[1]*e[0]
                    if abs(den) < 1e-12: continue
                    t = (q[m][0]*e[1]-q[m][1]*e[0])/den; u = (q[m][0]*d[1]-q[m][1]*d[0])/den
                    if t > 0 and -1e-6 <= u <= 1+1e-6: best = max(best, t)
                R[i, j] = best or R[i-1, j]
        if s.girl:                                                                    # a schoolgirl's straight cotton bodice: the front runs in one plane from collar to belt
            i0, i1 = int((h('spine02')[1]-s.y0)/(s.y1-s.y0)*71), int((h('clavicle.L')[1]-.005*k-s.y0)/(s.y1-s.y0)*71); u = np.linspace(0, 1, i1-i0+1)[:, None]; fr = np.clip(np.cos(A)*1.6, 0, 1)[None]; line = (R[i0]*1.05)*(1-u)+(R[i1]*1.02)*u+.010*k*np.sin(np.pi*u); R[i0:i1+1] = R[i0:i1+1]*(1-fr)+np.minimum(R[i0:i1+1], line)*fr
        R = GF(R, (2.0, 0), mode='nearest'); R = GF(np.concatenate([R[:, :-1]]*3, 1), (0, 1.6))[:, 120:241]; s.R, s.Y, s.A = R, Y, A; s.tree = cKDTree(V); full = np.zeros((len(V), len(s.H.names))); nm = [str(n) for n in s.H.names]
        for c in range(4): np.add.at(full, (np.arange(len(V)), s.wi[s.tw_][:, c]), s.ww[s.tw_][:, c])
        ok = np.array([n.split('.')[0] in ('root', 'spine05', 'spine04', 'spine02', 'spine01', 'neck01', 'clavicle', 'upperarm01') for n in nm]); full *= ok; full[:, s.bone('spine05')] += (full.sum(1) < .2); full /= full.sum(1, keepdims=True); P = s.at(*np.meshgrid(A, Y)); d, i = s.tree.query(P.reshape(-1, 3), 10); w = 1/(d+.012); W = (full[i]*w[..., None]).sum(1)/w.sum(1)[:, None]; W = W.reshape(72, 121, -1); W = GF(W, (2.5, 3., 0), mode='nearest'); up = [j for j, n in enumerate(nm) if n.startswith('upperarm')]; W[..., up] *= .55; W /= W.sum(-1, keepdims=True); s.Wg = W
    def rad(s, a, y):
        from scipy.ndimage import map_coordinates as mc; a = (np.asarray(a, float)+np.pi) % (2*np.pi)-np.pi; return mc(s.R, [(np.asarray(y, float)-s.y0)/(s.y1-s.y0)*71, (a+np.pi)/(2*np.pi)*120], order=1, mode='nearest')
    def at(s, a, y, off=0.): r = s.rad(a, y)+off; return np.stack([np.sin(a)*r, np.asarray(y, float)*np.ones_like(r), np.cos(a)*r+s.cz], -1)
    def wat(s, a, y):
        a = (np.asarray(a, float)+np.pi) % (2*np.pi)-np.pi; i = np.clip(np.round((np.asarray(y, float)-s.y0)/(s.y1-s.y0)*71), 0, 71).astype(int); j = np.clip(np.round((a+np.pi)/(2*np.pi)*120), 0, 120).astype(int); W = s.Wg[i, j].reshape(-1, s.Wg.shape[-1]); t = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, t, 1); return t, w/w.sum(1, keepdims=True)
    def sheet(s, P, a, y, part, uv, flip=False):
        R, K = P.shape[:2]; I = np.arange(R*K).reshape(R, K); f = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); v = P.reshape(-1, 3); n = nrm(v, f); f = f if (n*(v-[0, 0, s.cz])*[1, 0, 1]).sum(1).mean() > 0 else f[:, ::-1]; i, w = s.wat(np.asarray(a).reshape(-1), np.asarray(y).reshape(-1)); s.add(v, f, i, w, part, uv.reshape(-1, 2))
    def neckline(s, a): nk = s.H.head[s.bone('neck01')][1]; return nk+(.030-.050*np.clip(np.cos(a), 0, 1)**1.5)*s.k
    def band(s, path, w, part, off, th=.004):
        """a cloth band lying on the trunk; path (angle, height) keys, w = width"""
        t = np.linspace(0, 1, 60); T = [p[0] for p in path]; from scipy.interpolate import PchipInterpolator as PI; a = PI(T, [p[1] for p in path])(t); y = PI(T, [p[2] for p in path])(t); C = s.at(a, y, off); d = np.gradient(C, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = s.at(a, y, off+.02)-C; n -= d*(n*d).sum(1)[:, None]; n /= np.linalg.norm(n, axis=1, keepdims=True); sd = np.cross(d, n); P = []; 
        for q, h in ((-1.0, -.4), (-.92, .7), (-.4, 1.), (.4, 1.), (.92, .7), (1.0, -.4)): P.append(C+sd*q*w/2+n*h*th)
        P = np.stack(P, 1); aa = np.repeat(a[:, None], 6, 1); yy = np.repeat(y[:, None], 6, 1); s.sheet(P, aa, yy, part, np.stack([np.tile(np.linspace(-1, 1, 6), (60, 1)), np.repeat(t[:, None], 6, 1)], -1))
    def clothes(s):
        s.surf(); k = s.k; h = lambda n: s.H.head[s.bone(n)].astype(float); g = s.girl; wy = s.wy = (h('spine02')[1]+.030*k) if g else (h('spine04')[1]-.030*k); hipy = h('upperleg01.L')[1]
        # body cloth from under the belt to the neck
        a = np.linspace(-np.pi, np.pi, 97); t = np.linspace(0, 1, 44); top = s.neckline(a); A, T = np.meshgrid(a, t); Y = (wy-(.018 if g else .026)*k)*(1-T)+top*T; ease = .010*k*(1-T**6)+.004*k; P = s.at(A, Y, 0)+0; P = s.at(A, Y, ease); ym = wy+(float(s.neckline(np.array([0.]))[0])-wy)*(.42 if g else .50); s.sheet(P, A, Y, 5, np.stack([A, (Y-ym)/(float(s.neckline(np.array([0.]))[0])-ym)], -1))
        W = .034*k; nl = lambda q: float(s.neckline(np.array([q]))[0]); up = 1.95 if g else 1.95
        # the right one first, then the left one over it, white inner collar under both
        cr = .42 if g else .50; ymid = wy+(nl(0)-wy)*cr
        s.band([(0, -np.pi, nl(np.pi)-.002*k), (.22, -2.2, nl(2.2)-.002*k), (.42, -1.05, nl(1.05)+.002*k), (.66, -.52, nl(.4)-.045*k), (.92, -.06, ymid+.026*k), (1, .05, ymid+.004*k)], W, 13, .0125*k); s.band([(0, np.pi, nl(np.pi)-.002*k), (.20, 2.2, nl(2.2)-.002*k), (.37, 1.05, nl(1.05)+.002*k), (.54, .52, nl(.4)-.045*k), (.78, -.05, ymid+.004*k), (1, -.70, wy+.026*k)], W, 13, .0175*k)
        s.band([(0, -np.pi, nl(np.pi)+.012*k), (.25, -2.1, nl(2.1)+.012*k), (.5, -.98, nl(1.05)+.018*k), (.74, -.42, nl(.4)-.020*k), (1, -.02, ymid+.050*k)], .020*k, 12, .0085*k, .003); s.band([(0, np.pi, nl(np.pi)+.012*k), (.25, 2.1, nl(2.1)+.012*k), (.5, .98, nl(1.05)+.018*k), (.74, .42, nl(.4)-.020*k), (1, .0, ymid+.046*k)], .020*k, 12, .0105*k, .003)
        # belt, tucked in above and below
        bh = (.026 if g else .034)*k; a = np.linspace(-np.pi, np.pi, 97); rows = [(-1, .010), (-.9, .0185), (-.3, .0205), (.3, .0205), (.9, .0185), (1, .010)]; P = np.stack([s.at(a, np.full(97, wy+q*bh), o*k) for q, o in rows]); s.sheet(P, np.tile(a, (6, 1)), np.stack([np.full(97, wy+q*bh) for q, _ in rows]), 6, np.stack([np.tile(a, (6, 1)), np.repeat(np.array([q for q, _ in rows])[:, None], 97, 1)], -1))
        # skirt / robe
        rows, cols = (34, 96) if g else (32, 100); lap = .50; y1 = (.075 if g else .205)*k; hem = (.36 if g else .31)*k; q = np.arange(cols)/cols*2*np.pi if g else np.linspace(-.18-lap/2, -.18+2*np.pi+lap/2, cols); t = np.linspace(0, 1, rows); P = np.zeros((rows, cols, 3)); wr = s.rad(q, np.full(cols, wy-.012*k)); hp = s.rad(q, np.full(cols, hipy-.0*k))
        for r in range(rows):
            y = (wy-.012*k)*(1-t[r])+y1*t[r]; e = t[r]; dn = (wy-.012*k-y)/(wy-hipy); base = wr*(1-min(dn, 1))+np.maximum(wr, hp)*min(dn, 1)+.014*k; pl = 1+(.030 if g else .012)*e*np.cos(q*(12 if g else 8)) if not s.hf else 1+(.060 if g else .035)*e*np.cos(q*(24 if g else 14)); rr = base*(1-e**1.15)+hem*e**1.15; rr = np.maximum(rr, base)*pl+(0 if g else np.linspace(-.006, .010, cols)*k); P[r] = np.stack([np.sin(q)*rr, np.full(cols, y), np.cos(q)*rr*(.92 if not g else .95)+s.cz], 1)
        fr = .5+.5*np.cos(q); lim = (.26 if g else .46)*s.HT; md = np.where(np.arange(rows) < 1, 0., 1.)[:, None]*(.004+lim*np.linspace(0, 1, rows)[:, None]**1.2); i, w = s.wt(('spine04' if not g else 'spine02', .55), ('spine05', .45)); j, x = s.wt(('spine05', 1.)); tw = np.zeros((rows, 4)); ti = np.zeros((rows, 4), int)
        for r in range(rows): u = min(r/6, 1); a_, b_ = ('spine02' if g else 'spine04'), 'spine05'; ti[r], tw[r] = s.wt((a_, .6*(1-u)), (b_, 1-.6*(1-u)))
        md = md if g else np.minimum(md, np.where(np.linspace(0, 1, rows)[:, None] < .30, .012*k, 99.)); s.silk('skirt', P, md, ti, tw, 7, 1, wrap=g, bend=(6e-7 if g else 4e-7), shear=2e-7)
        for sd in (1, -1): s.sleeve(sd)
        if s.hf:
            for j, (x, l) in enumerate(((-.018, .52), (.020, .62))): p0 = s.at(np.array([x*6]), np.array([wy]), .024*k)[0]; s.tail(f'redw{j}', p0, l*k, .017*k, (('spine04', .6), ('spine05', .4)), 9, 6, rows=18, dirn=(x*2, -1, .04), side=(1, 0, .1), taper=.05)
    def sleeve(s, side):
        x = '.L' if side > 0 else '.R'; k = s.k; g = s.girl; h = lambda n: s.H.head[s.bone(n+x)].astype(float); A, B, W = h('upperarm01'), h('lowerarm01'), h('wrist'); sg = side; x0 = abs(A[0])-.030*k; xe = abs(B[0]); xw = abs(W[0])-((.075*k if g else .004*k) if not s.hf else -.012*k); rows, cols = 30, 30; u = np.linspace(0, 1, rows); X = x0+(xw-x0)*u; th = np.arange(cols)/cols*2*np.pi; P = np.zeros((rows, cols, 3)); md = np.zeros((rows, cols)); I, Wt = np.zeros((rows, 4), int), np.zeros((rows, 4)); el = (xe-x0)/(xw-x0)
        for r, xx in enumerate(X):
            e = u[r]; c = np.interp(xx, [abs(A[0]), xe, abs(W[0])], [0, 1, 2]); ax = A+(B-A)*min(c, 1) if c <= 1 else B+(W-B)*(c-1); ct = np.array([sg*xx, ax[1], ax[2]]); f = max((e-el)/(1-el), 0); r0 = (.062-.012*min(e/el, 1)+.004*f)*k*(.60+.40*math.sqrt(1-(1-min(e/.17, 1))**2)); drop = r0+((.100 if g else .150) if not s.hf else (.34 if g else .29))*k*(f**1.5 if g else f**1.05); up = r0*(1-.10*f); hh = np.where(np.cos(th) > 0, np.cos(th)*up, np.cos(th)*drop); wd = np.sin(th)*r0*(1-.45*f*np.clip(-np.cos(th), 0, 1)); P[r] = np.stack([np.full(cols, ct[0]), ct[1]+hh, ct[2]+wd], 1)
            if g and f > 0: P[r, :, 0] -= sg*.030*k*f*np.clip(-np.cos(th), 0, 1)**2
            q = np.clip((c-.80)/.40, 0, 1); q = q*q*(3-2*q); i, w = s.wt(('clavicle'+x, .5*max(1-e/.12, 0)), ('upperarm01'+x, (1-q)*(1-.5*max(1-e/.12, 0))), ('lowerarm01'+x, q)); I[r], Wt[r] = i, w; top = .0+.010*min(e/el, 1) if f <= 0 else .010; md[r] = np.where(r < 3, 0, np.where(np.cos(th) > .1, top*k, (top+(.115 if not s.hf else .62)*f*np.clip(-np.cos(th), 0, 1))*k))
        s.silk('sleeve'+x[1], P, md, I, Wt, 8, 2 if side > 0 else 3, wrap=True, bend=3e-7, shear=2e-7)
    # ---- per moment
    def skin(s, M, v, i, w): return (np.einsum('nk,nkab->nab', w, M[i])@np.concatenate([v, np.ones((len(v), 1))], 1)[:, :, None])[..., 0]
    def target(s, M): return s.skin(M, s.tp, s.ti, s.tw)
    def solid(s, M, face=None, swing=None):
        v = s.rv
        if face:
            v = v.copy()
            for n, x in face.get('mo', {}).items():
                if n in s.mo and abs(x) > 1e-3: i, d = s.mo[n]; v[i] += d*x
            gx, gy = face.get('gaze', (0, 0)); k = np.isin(s.rid, (23, 24)); v[k] += np.array([gx*.0085, gy*.0065, -abs(gx)*.0015])*s.k; cl = face.get('mo', {}).get('EYE_Close', 0.); v[s.rid == 24, 2] -= .020*min(max(cl-.18, 0)/.14, 1); b = s.rid == 27; v[b, 1] += face.get('brow', 0.)*.012*s.k
        out = s.skin(M, v, s.ri, s.rw)
        if swing is not None:
            q, d, g = s.sw; o = s.ro[q]; k = slice(o, o+len(d)); D = swing[g]; hd = M[s.bone('head')][:, :3]; hc = s.H.joint(M, 'head')+hd[:, 1]*.10*s.k; mv = D*d[:, None]; new = out[k]+mv; r = new-hc; n = np.linalg.norm(r, axis=1, keepdims=True); r0 = np.linalg.norm(out[k]-hc, axis=1, keepdims=True); new = hc+r/np.maximum(n, 1e-6)*np.maximum(n, np.minimum(r0, .112*s.k)); new[:, 1] -= .35*(mv**2).sum(1)/np.maximum(d, .02); out[k] = new
        return out
    def caps(s, M):
        q = lambda n, tl=False: s.H.joint(M, n, tl).astype(float); A, B, R, m = [], [], [], []; k = s.k; ALL = 0b1111110
        def c(a, b, r0, r1, mask): A.append(a); B.append(b); R.append((r0*k, r1*k)); m.append(mask)
        hp, ch = q('spine05'), q('spine01'); sx, sx2 = M[s.bone('spine05')][:, 0], M[s.bone('spine01')][:, 0]
        for g in (-1, 1): c(hp+sx*.052*g*k, ch+sx2*.050*g*k, .092, .078, ALL)
        c(ch, q('neck01'), .085, .045, 0b1111110); c(q('head'), q('head')+M[s.bone('head')][:, 1]*.10*k, .080, .098, 0b1110000)
        for x in '.L', '.R':
            c(q('upperleg01'+x), q('lowerleg01'+x), .092, .074, 0b1001110); c(q('lowerleg01'+x), q('foot'+x), .076, .062, 0b1001110); c(q('foot'+x), q('foot'+x, True), .050, .045, 0b0000010); own = 0b100 if x == '.L' else 0b1000; c(q('upperarm01'+x), q('lowerarm01'+x), .038, .034, own | 0b1110000); c(q('lowerarm01'+x), q('wrist'+x), .034, .025, own | 0b1110000); c(q('wrist'+x), q('finger3-1'+x), .022, .020, own)
        return np.array(A), np.array(B), np.array(R), np.array(m)
