"""garment.py : the two people and what they wear. Everything is built on the MakeHuman body in its rest pose; tight pieces are skinned, skirts / sleeves / ribbons are silk (cloth.py).
part numbers (vertex extra x): 1 skin, 2 hair, 3 shoes, 4 trousers, 5 bodice, 6 belt, 7 skirt, 8 sleeve, 9 ribbon, 10 scarf, 11 sash, 12 inner collar"""
import numpy as np, math
from human import Human
from cloth import Cloth
def nrm(v, f):
    n = np.cross(v[f[:, 1]]-v[f[:, 0]], v[f[:, 2]]-v[f[:, 0]]); N = np.zeros_like(v)
    for k in range(3): np.add.at(N, f[:, k], n)
    return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-9)
def smooth(v, f, n, k=.5, w=None):
    e = np.unique(np.sort(np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]]), 1), axis=0); d = np.bincount(e.ravel(), minlength=len(v))[:, None]; v = v.copy()
    for _ in range(n):
        s = np.zeros_like(v); np.add.at(s, e[:, 0], v[e[:, 1]]); np.add.at(s, e[:, 1], v[e[:, 0]]); q = v+(s/np.maximum(d, 1)-v)*k; v = q if w is None else v*(1-w)+q*w
    return v
def pack(v, f, *a): u, i = np.unique(f, return_inverse=True); return (v[u], i.reshape(-1, 3))+tuple(x[u] for x in a)+(u,)
def strip(path, side, w):
    """ribbon grid rows x 3 along a path"""
    return np.stack([path-side*w[:, None], path, path+side*w[:, None]], 1)
class Person:
    def __init__(s, path, girl=False, dress='robe', hat=False):
        """dress: robe (his stage robe), ru (her long skirt and scarf)"""
        H = s.H = Human(path); s.girl = girl; s.dress = dress; s.sc = (.915 if girl else 1.); z = H.z
        sx, sy, sz = (.80, .925, .86) if girl else (.905, 1., .95); hs = (1.10 if girl else 1.09)*sy; y0 = float(H.head[H.ix['neck02']][1]); nm = [n.split('.')[0] for n in H.names]; hb = np.zeros(len(H.names), bool); q = H.ix['head']
        for i in range(len(H.names)): hb[i] = i == q or (H.par[i] >= 0 and hb[H.par[i]])
        w = (z['ww']*hb[z['wi'].astype(int)]).sum(1)[:, None]; piv = np.array([0, y0, float(H.head[H.ix['neck02']][2])]); f = lambda p, k: p*[sx, sy, sz]*(1-k)+((p-piv)*hs*[.94, 1, .97]+piv*[sx, sy, sz])*k; H.V = f(H.V, w); k = hb[:, None].astype(float); H.tail = f(H.tail, k); k[q] = 0; H.head = f(H.head, k); H.off = np.where(H.par[:, None] >= 0, H.head-H.head[np.maximum(H.par, 0)], H.head)
        s.V = V = H.V.astype(float); s.wi, s.ww = z['wi'].astype(int), z['ww'].astype(float); s.rigid = []; s.ix = H.ix; s.k = .925 if girl else 1.
        s.body(z); hat and s.hat(); s.C = Cloth(); s.tw, s.ti, s.tp = [], [], []; s.look = {}
        s.robe() if not girl else s.ru(); s.C.build(7); s.tp, s.ti, s.tw = np.concatenate(s.tp), np.concatenate(s.ti), np.concatenate(s.tw)
        s.rv = np.concatenate([r[0] for r in s.rigid]); o = np.cumsum([0]+[len(r[0]) for r in s.rigid]); s.rf = np.concatenate([r[1]+a for r, a in zip(s.rigid, o)]); s.ri = np.concatenate([r[2] for r in s.rigid]); s.rw = np.concatenate([r[3] for r in s.rigid]); s.ruv = np.concatenate([r[4] for r in s.rigid]); s.rid = np.concatenate([np.full(len(r[0]), r[5], float) for r in s.rigid])
    def bone(s, n): return s.ix[n]
    def one(s, n, b): i = np.zeros((n, 4), int); w = np.zeros((n, 4)); i[:, 0] = s.bone(b); w[:, 0] = 1; return i, w
    def add(s, v, f, i, w, part, uv=None): s.rigid.append((v, f, i, w, np.zeros((len(v), 2)) if uv is None else uv, part))
    def body(s, z):
        V, names = s.V, s.H.names; F = z['f_body']; dom = s.wi[np.arange(len(V)), s.ww.argmax(1)]; nm = np.array([n.split('.')[0] for n in names]); of = lambda *p: np.isin(dom, [k for k, n in enumerate(nm) if n.startswith(p)])
        limb = of('upperarm', 'lowerarm', 'shoulder', 'clavicle', 'upperleg', 'lowerleg', 'pelvis', 'spine', 'breast', 'root'); foot = of('foot', 'toe'); hand = of('wrist', 'finger', 'metacarpal'); neck = of('neck'); headm = ~(limb | foot | hand | neck)
        s.top = V[headm][:, 1].max(); k = s.k; tp = s.top
        # head and neck; in front a smooth plate without eyes and mouth, only the nose keeps its ridge
        c = V[F].mean(1); fh = headm[F].any(1) | (neck[F].any(1) & (c[:, 1] > tp-.300*k) & (np.hypot(c[:, 0], c[:, 2]) < .085*k)); v, f, i, w, u = pack(V, F[fh], s.wi, s.ww); s.add(v, f, i, w, 1, np.stack([v[:, 0], (v[:, 1]-tp)/k], 1)); from scipy.interpolate import griddata; from scipy.ndimage import gaussian_filter as GF
        hv = v[(v[:, 1] > tp-.268*k) & (v[:, 2] > -.02)]; cz = .5*(hv[:, 2].max()+hv[:, 2].min())-.01; q = np.arctan2(hv[:, 0], hv[:, 2]-cz); rr = np.hypot(hv[:, 0], hv[:, 2]-cz); A, Yy = np.meshgrid(np.linspace(-1.75, 1.75, 61), np.linspace(tp-.264*k, tp-.03*k, 57)); bi = np.round((q+1.75)/3.5*60).astype(int); bj = np.round((hv[:, 1]-(tp-.264*k))/(.234*k)*56).astype(int); g = np.full((57, 61), np.nan)
        for a_, b_, r_ in zip(bi, bj, rr):
            for da in (-1, 0, 1):
                for db in (-1, 0, 1):
                    if 0 <= a_+da < 61 and 0 <= b_+db < 57: g[b_+db, a_+da] = np.nanmax([g[b_+db, a_+da], r_])
        ok = ~np.isnan(g); g = griddata((A[ok], Yy[ok]), g[ok], (A, Yy), 'nearest'); lo = GF(g, (8.5, 6.), mode='nearest'); md = GF(g, 1.5, mode='nearest'); hh = (tp-Yy)/k; ns = np.exp(-(A/.17)**2)*np.clip((hh-.090)/.07, 0, 1)**1.2*np.clip((.196-hh)/.030, 0, 1); g = lo*(1-.46*ns)+GF(md, 1.7)*.46*ns; ed = np.clip((1.75-abs(A))/.55, 0, 1)*np.clip((hh-.03)/.03, 0, 1)*np.clip((.264-hh)/.014, 0, 1); g = g+.0035*k*np.minimum(ed*2, 1)-.010*k*(1-np.minimum(ed*2, 1))
        P = np.stack([np.sin(A)*g, Yy, np.cos(A)*g+cz], -1); I = np.arange(57*61).reshape(57, 61); f = np.concatenate([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3)]); v = P.reshape(-1, 3); s.add(v, f, *s.one(len(v), 'head'), 1, np.stack([v[:, 0], (v[:, 1]-tp)/k], 1))
        fa = (hand | of('lowerarm02'))[F].any(1); v, f, i, w, u = pack(V, F[fa], s.wi, s.ww); s.add(smooth(v, f, 1, .3), f, i, w, 1, np.tile([.5, -.5], (len(v), 1)))
        # white canvas shoes
        for x in '.L', '.R':
            fv = V[of('foot', 'toe') & ((V[:, 0] > 0) == (x == '.L'))]; h0, h1 = fv[fv[:, 2].argmin()], fv[fv[:, 2].argmax()]; ax = np.array([h1[0]-h0[0], 0, h1[2]-h0[2]]); L = np.linalg.norm(ax); ax /= L; sd = np.cross([0, 1., 0], ax); t = np.linspace(0, 1, 22); hw = np.interp(t, [0, .05, .25, .5, .72, .9, .97, 1], [.012, .030, .036, .040, .049, .040, .024, .004])*k; tall = np.interp(t, [0, .05, .16, .34, .5, .72, .9, .97, 1], [.045, .088, .098, .096, .080, .058, .046, .036, .018])*k; n = 20; a_ = np.linspace(0, 2*np.pi, n+1); P = []
            for q, w_, h_ in zip(t, hw, tall): c_ = np.array([h0[0], 0, h0[2]])+ax*(-.008*k+q*(L+.018*k)); cs, sn = np.cos(a_), np.sin(a_); yy = np.where(sn > 0, .020*k+(h_-.020*k)*np.abs(sn)**.85, .020*k-.020*k*np.abs(sn)**.35); wd = np.sign(cs)*np.abs(cs)**.75*w_*np.where(sn > 0, 1-.22*sn, 1.04); P.append(c_+sd*wd[:, None]+np.array([0, 1., 0])*yy[:, None])
            P = np.array(P); I = np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]); f = np.concatenate([np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3)]); v = P.reshape(-1, 3); m = len(v); i = np.zeros((m, 4), int); w = np.zeros((m, 4)); tt = np.clip((np.repeat(t, n+1)-.62)/.16, 0, 1); i[:, 0], i[:, 1] = s.bone('foot'+x), s.bone('toe2-1'+x); w[:, 0], w[:, 1] = 1-tt, tt; s.add(v, f, i, w, 3, np.stack([v[:, 2], v[:, 1]/k], 1))
        # trousers
        T = z['f_tights']; ct = V[T].mean(1); leg = of('upperleg', 'lowerleg', 'pelvis', 'root'); ft = leg[T].all(1) & (ct[:, 1] > .10*k) & (ct[:, 1] < (.76 if s.girl else .87)*k); v, f, i, w, u = pack(V, T[ft], s.wi, s.ww); v = smooth(v, f, 6, .5); lo = np.clip((.5*k-v[:, 1])/.4, 0, 1); v = v+nrm(v, f)*(.008+.010*lo)[:, None]; s.add(v, f, i, w, 4, np.stack([v[:, 0], v[:, 1]/k], 1))
        # bodice: the shell of the trunk, smoothed until it is cloth and not muscle
        arm = of('lowerarm', 'wrist', 'finger', 'metacarpal'); far = np.zeros(len(T), bool)
        for x in '.L', '.R': a_, b_ = [s.H.head[s.bone(n+x)].astype(float) for n in ('upperarm01', 'lowerarm01')]; ax_ = (b_-a_)/np.linalg.norm(b_-a_); far |= (((ct-a_)@ax_) > .055*k) & (ct[:, 0]*a_[0] > 0) & (abs(ct[:, 0]) > abs(a_[0])-.01)
        tr = ~arm[T].any(1) & ~far & (ct[:, 1] > .93*k) & (ct[:, 1] < tp-.283*k) & ~of('upperleg', 'lowerleg')[T].all(1); v, f, i, w, u = pack(V, T[tr], s.wi, s.ww); v = v+nrm(V, T)[u]*.014; v = smooth(v, f, 9, .5); v = v+nrm(v, f)*.006; v, f, i, w = s.H.subdiv(v, f, i.astype(np.uint8), w.astype(np.float32)); i = i.astype(int); s.bod = v; s.add(v, f, i, w, 5, np.stack([v[:, 0]/k, v[:, 1]/k], 1))
        # standing collar: hides the cut edge of the bodice
        nk = V[neck]; cn = np.array([0, 0, np.median(nk[:, 2])]); a_ = np.linspace(0, 2*np.pi, 49); P = []
        for t_, r_ in ((0, .088), (.35, .075), (.7, .0675), (1., .0645), (1.04, .0625), (.8, .060)): fr = np.cos(a_); y_ = tp-.312*k+.052*k*t_-.020*k*np.clip(fr, 0, 1)*(1.2-.2*t_)+.010*k*np.clip(-fr, 0, 1); P.append(np.stack([np.sin(a_)*r_*k*1.02, y_, cn[2]+.004*k*fr+np.cos(a_)*r_*k*.98-.012*k*(1-t_)*np.clip(-fr, 0, 1)], 1))
        P = np.array(P); I = np.arange(P.shape[0]*49).reshape(-1, 49); f = np.concatenate([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3)]); v = P.reshape(-1, 3); m = len(v); i = np.zeros((m, 4), int); w = np.zeros((m, 4)); t_ = np.repeat([0, .35, .7, 1, 1, .8], 49); i[:, 0], i[:, 1] = s.bone('spine01'), s.bone('neck01'); w[:, 0], w[:, 1] = 1-.75*t_, .75*t_; s.add(v, f, i, w, 12, np.stack([np.tile(a_, 6), t_], 1))
        s.hair(F, headm, V)
    def hair(s, F, headm, V):
        k, tp = s.k, s.top; hb = s.bone('head'); C0 = V[headm].mean(0); c = V[F].mean(1); v0 = V[headm]; cx, cy, cz = 0., tp-.105*k, .5*(v0[:, 2].max()+v0[:, 2].min())-.012; s.hc = np.array([cx, cy, cz]); R = np.array([.082*k, .108*k, .101*k])*(1 if not s.girl else 1.)
        # cap: a dome over the skull, its rim follows the hairline
        a = np.linspace(0, 2*np.pi, 73); n = 26; P = []
        for q in a:
            front = max(math.cos(q), 0); side = abs(math.sin(q)); low = -.06-(.60 if not s.girl else .52)*max(-math.cos(q), 0)-.10*side*(1-front); low = low+(front**1.2)*.70; th = np.linspace(0.02, math.acos(max(min(low, .98), -.95)), n); clump = 1+.030*np.sin(q*13+1.)*np.linspace(0, 1, n)+.018*np.sin(q*29)*np.linspace(0, 1, n)**2
            P.append(np.stack([np.sin(th)*math.sin(q)*R[0]*1.10*clump, np.cos(th)*R[1]*1.10, np.sin(th)*math.cos(q)*R[2]*1.10*clump], 1)+s.hc)
        P = np.array(P); I = np.arange(73*n).reshape(73, n); f = np.concatenate([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3)]); v = P.reshape(-1, 3); uv = np.stack([np.repeat(a, n), np.tile(np.linspace(0, 1, n), 73)], 1); s.add(v, f, *s.one(len(v), 'head'), 2, uv)
        # locks: tapering blades lying on the dome, the fringe falls over the brow
        rng = np.random.default_rng(5 if s.girl else 3); L = []
        N = 120 if not s.girl else 84; part_ = .42
        for j in range(N):
            fr_ = j < 56; q = rng.uniform(-1.25, 1.25) if fr_ else rng.uniform(1.1, 2*np.pi-1.1); away = 1. if q > part_ else -1.
            if fr_: t0 = rng.uniform(.30, .62); end = 1.62+.30*rng.random()+.05*abs(q); sweep = away*rng.uniform(.10, .42) if s.girl else -rng.uniform(.18, .62)*(1 if q < .9 else -.5); w0 = rng.uniform(.010, .024)*k
            else: bk = max(-math.cos(q), 0); t0 = rng.uniform(.25, 1.15); end = (1.50+.62*bk*rng.uniform(.75, 1.)+.10*rng.random()) if not s.girl else (1.42+.12*rng.random()); sweep = rng.uniform(-.28, .28)*(1 if not s.girl else .4); w0 = rng.uniform(.010, .020)*k
            w0 *= 1.25 if not s.girl else 1.; m = 9; T = np.linspace(t0, end, m); q_ = q+sweep*np.linspace(0, 1, m)**1.4; lift = 1.12+.06*rng.random()+(rng.uniform(.0, .17) if not s.girl else rng.uniform(0, .06))*np.linspace(0, 1, m)**2
            c_ = np.stack([np.sin(T)*np.sin(q_)*R[0], np.cos(T)*R[1], np.sin(T)*np.cos(q_)*R[2]], 1)*lift[:, None]; c_[:, 2] += (.026*k*np.clip((T-.75)/.75, 0, 1)*np.cos(np.clip(q_, -1.5, 1.5)) if fr_ else 0); d = np.gradient(c_, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = c_/np.linalg.norm(c_, axis=1, keepdims=True); sd = np.cross(d, nn); ww = w0*np.sin(np.pi*np.clip(np.linspace(.22, 1., m), 0, 1))**.8; G = np.stack([c_-sd*ww[:, None], c_+nn*ww[:, None]*.35, c_+sd*ww[:, None]], 1)+s.hc; L.append(G)
        if s.girl:                                                                    # two soft locks in front of the ears
            for sg in (-1, 1):
                for j in range(4): t_ = np.linspace(0, 1, 9); a0 = 1.02+.13*j; p0 = np.array([sg*math.sin(a0)*R[0]*1.13, .30*R[1], math.cos(a0)*R[2]*1.13]); ln = (.150-.022*j+.02*rng.random())*k; c_ = p0+np.stack([sg*(.012*np.sin(t_*3.0)*(1-.5*t_)-.006*t_), -ln*t_, .010*np.sin(t_*2.6+j)], 1); w_ = .0085*k*np.sin(np.pi*np.linspace(.25, 1, 9))**.8; sd = np.array([-sg*math.cos(a0)*.3, 0, 1.]); nn = np.array([sg*1., 0, .3]); L.append(np.stack([c_-sd*w_[:, None]*sg, c_+nn*w_[:, None]*.35, c_+sd*w_[:, None]*sg], 1)+s.hc)
        o = 0; vs, fs, us = [], [], []
        for G in L:
            I = np.arange(27).reshape(9, 3)+o; vs.append(G.reshape(-1, 3)); fs.append(np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])); us.append(np.stack([np.tile([0, .5, 1.], 9), np.repeat(np.linspace(0, 1, 9), 3)], 1)); o += 27
        v = np.concatenate(vs); s.add(v, np.concatenate(fs), *s.one(len(v), 'head'), 2, np.concatenate(us))
        if s.girl:                                                                    # the knot of the pony tail and the bow
            s.knot = s.hc+np.array([0, .055*k, -.112*k]); a, b = np.meshgrid(np.linspace(0, 2*np.pi, 17), np.linspace(.05, np.pi-.05, 9), indexing='ij'); I = np.arange(17*9).reshape(17, 9); f = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); v = np.stack([np.sin(b)*np.cos(a)*.024, np.cos(b)*.024, np.sin(b)*np.sin(a)*.026], -1).reshape(-1, 3)+s.knot; s.add(v, f, *s.one(len(v), 'head'), 9)
            for sg in (-1, 1):
                t = np.linspace(0, 1, 13); lp = np.stack([sg*(.005+.090*np.sin(np.pi*t)**.9), .046*np.sin(2*np.pi*t)+.026*np.sin(np.pi*t), -.012-.03*np.sin(np.pi*t)], 1)+s.knot; wd = np.array([sg*.004, .010, -.026]); G = np.stack([lp-wd, lp+wd], 1); I = np.arange(26).reshape(13, 2); s.add(G.reshape(-1, 3), np.stack([np.stack([I[:-1, 0], I[1:, 0], I[1:, 1]], -1), np.stack([I[:-1, 0], I[1:, 1], I[:-1, 1]], -1)], 1).reshape(-1, 3), *s.one(26, 'head'), 9)
    def hat(s):
        """wide bamboo hat"""
        n, m = 40, 7; a = np.linspace(0, 2*np.pi, n+1); r = np.array([.004, .05, .10, .16, .22, .275, .270]); y = np.array([.165, .125, .085, .045, .010, -.022, -.030]); P = np.stack([np.stack([np.sin(a)*q, np.full(n+1, w), np.cos(a)*q], 1) for q, w in zip(r, y)]); I = np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]); f = np.concatenate([np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3)]); v = P.reshape(-1, 3)*[1.12, 1., 1.12]; q = .26; v = np.stack([v[:, 0], v[:, 1]*math.cos(q)-v[:, 2]*math.sin(q), v[:, 1]*math.sin(q)+v[:, 2]*math.cos(q)], 1)+[0, s.top-.030, .010]; s.add(v, f, *s.one(len(v), 'head'), 15, np.stack([np.tile(a/6.2832, m), np.repeat(np.linspace(0, 1, m), n+1)], 1))
    # ---- silk
    def silk(s, name, P, md, ti, tw, part, grp, **kw):
        """register a cloth grid with its skin weights (rows,4) or (n,4)"""
        R, K = P.shape[:2]; s.C.grid(name, P, md, grp=grp, **kw); s.tp.append(P.reshape(-1, 3)); ti = np.asarray(ti); tw = np.asarray(tw, float)
        if ti.ndim == 2 and len(ti) == R: ti = np.repeat(ti, K, 0); tw = np.repeat(tw, K, 0)
        s.ti.append(ti.reshape(-1, 4)); s.tw.append(tw.reshape(-1, 4)); s.look[name] = part
    def wt(s, *P):
        i = np.zeros(4, int); w = np.zeros(4)
        for j, (n, x) in enumerate(P): i[j] = s.bone(n); w[j] = x
        return i, w
    def waist(s, y, d=.03): b = s.bod[abs(s.bod[:, 1]-y) < .02]; b = b[abs(b[:, 0]) < .2]; return (b[:, 0].max()-b[:, 0].min())/2+d, (b[:, 2].max()-b[:, 2].min())/2+d, (b[:, 2].max()+b[:, 2].min())/2
    def skirt(s, y0, y1, hem, rows, cols, lap=.55, bones=(('spine05', .6), ('spine04', .4)), pleat=0., grp=1, start=-.35, flare=1.):
        a, b, cz = s.waist(y0, .022); q = np.linspace(start-lap/2, start+2*np.pi+lap/2, cols); t = np.linspace(0, 1, rows); P = np.zeros((rows, cols, 3)); lift = np.linspace(-.008, .012, cols)
        for r in range(rows): k = t[r]**flare; ra, rb = a*(1-k)+hem*k, b*(1-k)+hem*k; pl = 1+pleat*k*np.sin(q*22); P[r] = np.stack([np.sin(q)*(ra+lift)*pl, np.full(cols, y0+(y1-y0)*t[r]), np.cos(q)*(rb+lift)*pl+cz], 1)
        md = np.where(np.arange(rows) < 1, 0., np.where(np.arange(rows) < 5, .012*np.arange(rows), 99.))[:, None]*np.ones((1, cols)); i, w = s.wt(*bones); s.silk('skirt', P, md, np.tile(i, (rows, 1)), np.tile(w, (rows, 1)), 7, grp, bend=6e-6)
    def sleeve(s, side, r0, drop, over, rows=34, cols=44, narrow=0.):
        x = '.L' if side > 0 else '.R'; A, B, W = [s.H.head[s.bone(n+x)].astype(float) for n in ('upperarm01', 'lowerarm01', 'wrist')]; k = s.k; L1, L2 = np.linalg.norm(B-A), np.linalg.norm(W-B); d1, d2 = (B-A)/L1, (W-B)/L2; tot = L1+L2+over; u = np.concatenate([np.linspace(-.062*k, .045*k, 7)[:-1], np.linspace(.045*k, tot, rows-6)]); P = np.zeros((rows, cols, 3)); md = np.zeros((rows, cols)); I, Wt = np.zeros((rows, 4), int), np.zeros((rows, 4)); th = np.arange(cols)/cols*2*np.pi
        for r, q in enumerate(u):
            c = (A+d1*q if q < L1 else B+d2*(q-L1))-np.array([0, .010*k*(1-min(max(q/.08, 0), 1)), 0]); d = d1 if q < L1 else d2; e = max(q, 0)/tot; dn = np.array([0, -1., 0]); dn = dn-d*(dn@d); dn /= np.linalg.norm(dn); sd = np.cross(d, dn); rr = r0*(.84+.16*min(max(q/(.30*k), 0), 1)); dome = math.sqrt(max(1-min(max((.030*k-q)/(.094*k), 0), 1)**2, 0)); up = rr*(1-.35*e)*dome; ww = drop*(narrow+(1-narrow)*max((e-.18)/.82, 0)**1.25)+rr*(1-.2*e)*dome; th_ = np.cos(th); h = np.where(th_ > 0, th_*up, th_*ww); wd = (rr*(1-.25*e))*dome*np.sin(th)*np.where(th_ > 0, 1, 1-.55*e*abs(th_)); P[r] = c-dn*h[:, None]+sd*wd[:, None]
            t = np.clip((q-L1+.06)/.12, 0, 1); i, w = s.wt(('upperarm02'+x, 1-t), ('lowerarm01'+x, t)) if q > .10 else s.wt(('upperarm01'+x, .55+.45*np.clip(q/.10, 0, 1)), ('clavicle'+x, .45-.45*np.clip(q/.10, 0, 1))); I[r], Wt[r] = i, w; top = .012+.05*e+.05*max(e-.6, 0); md[r] = np.where(q < .05*k, 0, np.where(th_ > .75, top, np.where(e < .16, .02+.12*e, 99.)))
        s.silk('sleeve'+x[1], P, md, I, Wt, 8, 2 if side > 0 else 3, wrap=True, bend=5e-6)
    def band(s, y, h, d, part, bones, n=64, rows=5):
        a, b, cz = s.waist(y, d); q = np.linspace(0, 2*np.pi, n+1); t = np.linspace(-1, 1, rows); P = np.stack([np.stack([np.sin(q)*(a+.004*(1-x*x)), np.full(n+1, y+h/2*x), np.cos(q)*(b+.004*(1-x*x))+cz], 1) for x in t]); I = np.arange(P.shape[0]*P.shape[1]).reshape(P.shape[:2]); f = np.concatenate([np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3)]); i, w = s.wt(*bones); v = P.reshape(-1, 3); s.add(v, f, np.tile(i, (len(v), 1)), np.tile(w, (len(v), 1)), part, np.stack([np.tile(q, rows), np.repeat(t, n+1)], 1))
    def tail(s, name, p, l, w, bones, part, grp, rows=26, dirn=(0, -1, 0), side=(1, 0, 0), taper=0., cols=3, md0=0.):
        t = np.linspace(0, 1, rows); path = np.asarray(p, float)+np.asarray(dirn, float)*l*t[:, None]; sd = np.asarray(side, float); ww = w*(1-taper*t); P = np.stack([path+sd*ww[:, None]*q for q in np.linspace(-1, 1, cols)], 1); md = np.where(np.arange(rows) < 2, md0, 99.)[:, None]*np.ones((1, cols)); i, wt = s.wt(*bones); s.silk(name, P, md, np.tile(i, (rows, 1)), np.tile(wt, (rows, 1)), part, grp, bend=1e-5)
    def robe(s):
        s.skirt(1.045, .135, .46, 46, 120, lap=.8, start=-.22); s.sleeve(1, .092, .42, .10); s.sleeve(-1, .092, .42, .10); B = (('spine05', .5), ('spine04', .5)); s.band(1.05, .085, .026, 6, B); a, b, cz = s.waist(1.05, .034)
        for j, x in enumerate((.035, .062)): s.tail(f'sash{j}', (x, 1.03, cz+b*.97+.004*j), .74-.10*j, .021, B, 11, 1)
        s.caps_r = 1.
    def ru(s):
        k = s.k; B = (('spine03', .5), ('spine02', .5)); s.skirt(1.215*k, .075*k, .50, 50, 132, lap=.5, bones=B, start=.0, flare=.92); s.sleeve(1, .080, .28, .06); s.sleeve(-1, .080, .28, .06); s.band(1.225*k, .055, .022, 6, B); a, b, cz = s.waist(1.22*k, .030)
        H = (('head', 1.),); kn = s.knot                                                # hair and red ribbons
        for j in range(7): a = (j/7)*2*np.pi; r = .021*(j > 0); s.tail(f'pony{j}', kn+np.array([math.cos(a)*r, math.sin(a)*r*.7+.01, -.018-.006*(j == 0)]), .44-.02*(j % 3), .024 if j else .030, H, 2, 4, rows=16, dirn=(0, -.93, -.36), side=(math.cos(a+1.2), 0, math.sin(a+1.2)), taper=.72)
        for j, x in enumerate((-.018, .018)): s.tail(f'red{j}', kn+np.array([x, -.004, -.034]), .50-.07*j, .016, H, 9, 5, rows=24, dirn=(x*6, -.95, -.25), side=(1, 0, .2*(1-2*j)), taper=.15)
        # long scarf: over both forearms, behind the back
        x = lambda n: s.H.head[s.bone(n)].astype(float); EL, ER = (x('lowerarm01.L')*.45+x('wrist.L')*.55), (x('lowerarm01.R')*.45+x('wrist.R')*.55); m = 74; t = np.linspace(0, 1, m); P = np.zeros((m, 3)); md = np.full(m, 99.); I = np.zeros((m, 4), int); W = np.zeros((m, 4)); a, b = .24, .76
        for j, q in enumerate(t):
            if q < a: P[j] = EL+np.array([.05, -.80*(a-q)/a, .03]); I[j], W[j] = s.wt(('lowerarm01.L', 1.))
            elif q > b: P[j] = ER+np.array([-.05, -.80*(q-b)/(1-b), .03]); I[j], W[j] = s.wt(('lowerarm01.R', 1.))
            else:
                e = (q-a)/(b-a); y = -.20*math.sin(math.pi*e); P[j] = EL*(1-e)+ER*e+np.array([0, y+.10*math.sin(math.pi*e), -.30*math.sin(math.pi*e)]); I[j], W[j] = s.wt(('lowerarm01.L', max(1-e*3, 0)), ('spine03', 1-max(1-e*3, 0)-max(e*3-2, 0)), ('lowerarm01.R', max(e*3-2, 0)))
        j0, j1 = int(np.argmin(abs(t-a))), int(np.argmin(abs(t-b))); md[[j0, j1]] = .012; md[[j0-1, j0+1, j1-1, j1+1]] = .05; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); up = np.where(((t > a) & (t < b))[:, None], [[0, 1., 0]], [[0, 0, 1.]]); G = np.stack([P+up*.10*q for q in np.linspace(-1, 1, 7)], 1); s.silk('scarf', G, md[:, None]*np.ones((1, 7)), I, W, 10, 6, bend=2e-6)
    # ---- per moment
    def skin(s, M, v, i, w): return np.einsum('nk,nkab->nab', w, M[i])@np.concatenate([v, np.ones((len(v), 1))], 1)[:, :, None]
    def target(s, M): return s.skin(M, s.tp, s.ti, s.tw)[..., 0]
    def solid(s, M): return s.skin(M, s.rv, s.ri, s.rw)[..., 0]
    def caps(s, M):
        """capsules: groups 1 skirt, 2/3 sleeves, 4 hair, 5 ribbon, 6 scarf"""
        q = lambda n, tl=False: s.H.joint(M, n, tl).astype(float); A, B, R, m = [], [], [], []; k = s.k; ALL = 0b1111110; NS = 0b1110010; r_ = .97 if s.girl else 1.05
        def c(a, b, r0, r1, mask): A.append(a); B.append(b); R.append((r0*k*r_, r1*k*r_)); m.append(mask)
        hp, ch = q('spine05'), q('spine01'); sx = M[s.bone('spine05')][:, 0]; sx2 = M[s.bone('spine01')][:, 0]; sz = M[s.bone('spine01')][:, 2]
        for g in (-1, 1): c(hp+sx*.060*g*k, ch+sx2*.066*g*k, .104, .100, ALL)
        c(ch, q('neck01'), .11, .06, 0b1111110); c(q('head'), q('head', True)if False else q('head')+M[s.bone('head')][:, 1]*.10*k, .078, .095, 0b1110000)
        if s.girl: c(hp+np.array([0, .16*k, 0]), hp-np.array([0, .75*k, 0]), .215, .56, 0b1000000)                                     # the scarf stays outside the skirt
        for x in '.L', '.R':
            c(q('upperleg01'+x), q('lowerleg01'+x), .102, .078, 0b1001110); c(q('lowerleg01'+x), q('foot'+x), .078, .066, 0b1001110); c(q('foot'+x), q('foot'+x, True), .066, .056, 0b0000010)
            own = 0b100 if x == '.L' else 0b1000; c(q('upperarm01'+x), q('lowerarm01'+x), .050, .043, own | 0b1110000); c(q('lowerarm01'+x), q('wrist'+x), .043, .031, own | 0b1110000); c(q('wrist'+x), q('finger3-2'+x), .030, .026, own)
        return np.array(A), np.array(B), np.array(R), np.array(m)
