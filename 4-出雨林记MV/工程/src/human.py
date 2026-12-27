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
    # ---- clothing from the MakeHuman helper shells
    def outfits(s, eng):
        z, V = s.z, s.V; wi, ww = z['wi'], z['ww']
        def nrm(F, v): 
            fn = np.cross(v[F[:, 1]]-v[F[:, 0]], v[F[:, 2]]-v[F[:, 0]]); N = np.zeros_like(v)
            for i in range(3): np.add.at(N, F[:, i], fn)
            return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-9)
        E0 = z['f_eyes']; Fb, Ft, Fs, Fh = np.concatenate([z['f_body'], E0]), z['f_tights'], z['f_skirt'], z['f_hair']; Nt, Ns, Nh = nrm(Ft, V), nrm(Fs, V), nrm(Fh, V)
        c = lambda F, v: v[F].mean(1)
        def pack(parts):
            v, f, i, w, o = [], [], [], [], 0
            for P, F in parts:
                u, inv = np.unique(F, return_inverse=True); v.append(P[u]); f.append(inv.reshape(-1, 3)+o); i.append(wi[u]); w.append(ww[u]); o += len(u)
            return np.concatenate(v), np.concatenate(f), np.concatenate(i), np.concatenate(w)
        hood = V+Nh*.035; skin_head = Fb
        coat = V+Nt*np.where(V[:, 1:2] > .75, .045, .02); sk = V.copy(); r = V*[1, 0, 1]; k = np.clip((1.02-V[:, 1])/.6, 0, 1)[:, None]; sk = V+Ns*.05+r*k*.25; Fs2 = Fs[c(Fs, V)[:, 1] > .48]
        v, f, i, w = pack([(V, Fb), (coat, Ft), (sk, Fs2), (hood, Fh)])
        # backpack: a rounded box hung on the upper spine
        n = 9; g = np.stack(np.meshgrid(*[np.linspace(-1, 1, n)]*3, indexing='ij'), -1).reshape(-1, 3); 
        from itertools import product
        vv, ff = [], []
        for ax in range(3):
            for sg in (-1, 1):
                a, b = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n), indexing='ij'); q = np.zeros((n*n, 3)); q[:, ax] = sg; q[:, (ax+1) % 3] = a.ravel(); q[:, (ax+2) % 3] = b.ravel(); q /= (np.abs(q)**6).sum(1, keepdims=True)**(1/6); o = sum(map(len, vv)); vv.append(q); I = np.arange(n*n).reshape(n, n)+o; ff += [np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]
        bp = np.concatenate(vv)*[.16, .23, .10]+[0, 1.28, -.22]; b = s.ix['spine02']; o = len(v); wi2 = np.tile(np.uint8([b, 0, 0, 0]), (len(bp), 1)); ww2 = np.tile(np.float32([1, 0, 0, 0]), (len(bp), 1))
        eng.add_mesh('me', np.concatenate([v, bp]), np.concatenate([f, np.concatenate(ff)+o]), np.concatenate([i, wi2]), np.concatenate([w, ww2]), beads=160000)
        hair = V+Nh*.004; Nb = nrm(z['f_body'], V); cb = c(z['f_body'], V); hl = np.where(cb[:, 2] > .055, 1.700+.25*np.abs(cb[:, 0]), np.where(cb[:, 2] > .0, 1.645, 1.575)); Fsh = z['f_body'][(cb[:, 1] > hl) & ((np.abs(cb[:, 0]) < .074) | (cb[:, 1] > 1.675)) & (np.abs(cb[:, 0]) < .12)]; hair = V+Nb*.009; arm = np.isin(wi[:, 0], [k for k, n in enumerate(s.names) if n.startswith('lowerarm') or n.startswith('wrist') or n.startswith('upperarm02')])[:, None]
        k = np.clip((1.05-V[:, 1])/1.0, 0, 1)[:, None]; cl = V+Nt*np.where(arm, .05, .022); gown = V+Ns*.03+r*k*.20*(1+.12*np.sin(np.arctan2(V[:, 2:3], V[:, 0:1])*9))          # the scholar's long gown, wide sleeves
        v, f, i, w = pack([(V, Fb), (cl, Ft), (gown, Fs[c(Fs, V)[:, 1] > .14]), (hair, Fsh)]); v, f, i, w = s.subdiv(v, f, i, w)
        a, b = np.meshgrid(np.linspace(0, 2*np.pi, 17), np.linspace(.02, np.pi-.02, 9), indexing='ij'); bun = np.stack([np.sin(b)*np.cos(a)*.040, np.cos(b)*.036, np.sin(b)*np.sin(a)*.040], -1).reshape(-1, 3)+[0, V[Fb].reshape(-1, 3)[:, 1].max()+.026, -.030]; I = np.arange(17*9).reshape(17, 9)+len(v); fb = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); hb = s.ix['head']
        eng.add_mesh('you', np.concatenate([v, bun]), np.concatenate([f, fb]), np.concatenate([i, np.tile(np.uint8([hb, 0, 0, 0]), (len(bun), 1))]), np.concatenate([w, np.tile(np.float32([1, 0, 0, 0]), (len(bun), 1))]), beads=200000, seed=3)
        cl = V+Nt*.012; skirt = V+Ns*.05+r*k*.55*(1+.25*np.sin(np.arctan2(V[:, 2:3], V[:, 0:1])*13)); hd = s.ix['head']; hy = V[Fh].reshape(-1, 3)[:, 1].max()
        for q in range(3):                                                                                       # dancers: short skirt; crest fanned out like a snake's hood
            v, f, i, w = pack([(V, Fb), (cl, Ft), (skirt, Fs[c(Fs, V)[:, 1] > .62-.06*q]), (hair, Fsh)]); L = [(v, f, i, w)]; n = (11, 7, 0)[q]
            if n:
                C = []; F2 = []
                for j, a in enumerate(np.linspace(-1.25, 1.25, n) if q == 0 else np.linspace(-.5, .5, n)): d = np.array([np.sin(a), np.cos(a), -.28]); b0 = np.array([np.sin(a)*.07, hy-.10+.05*np.cos(a), -.03]); sd = np.array([np.cos(a), -np.sin(a), 0])*.018; l = (.26 if q == 0 else .40)*(1-.12*abs(a)); o = len(C); C += [b0-sd, b0+sd, b0+d*l*.6+sd*1.5, b0+d*l, b0+d*l*.6-sd*1.5]; F2 += [[o, o+1, o+2], [o, o+2, o+4], [o+4, o+2, o+3]]
                C = np.array(C); L.append((C, np.array(F2)+len(v), np.tile(np.uint8([hd, 0, 0, 0]), (len(C), 1)), np.tile(np.float32([1, 0, 0, 0]), (len(C), 1))))
            v, f, i, w = [np.concatenate(x) for x in zip(*L)]; eng.add_mesh('they%d' % q, v, f, i, w, beads=60000, seed=4+q)
        import meshes as m
        skirt = V+Ns*.05+r*k*.40; bone = lambda n: s.ix[n]; T0 = hy
        def rig(name, parts, base, nb=60000):                                                                # rigid extras carried by one bone each
            v, f, i, w = base; V2, F2, I2, W2, o = [v], [f], [i], [w], len(v)
            for (a, b), n in parts: a = np.asarray(a, float); V2.append(a); F2.append(np.asarray(b)+o); I2.append(np.tile(np.uint8([bone(n), 0, 0, 0]), (len(a), 1))); W2.append(np.tile(np.float32([1, 0, 0, 0]), (len(a), 1))); o += len(a)
            eng.add_mesh(name, np.concatenate(V2), np.concatenate(F2), np.concatenate(I2), np.concatenate(W2), beads=nb, seed=9)
        B0 = pack([(V, Fb), (cl, Ft), (skirt, Fs[c(Fs, V)[:, 1] > .55]), (hair, Fsh)]); H = np.array([0, T0, 0])
        ear = lambda x: (np.array([[x*.03, -.045, .0], [x*.115, -.075, .0], [x*.085, .13, .0], [x*.07, -.06, .045]])+H, [[0, 1, 2], [1, 3, 2], [3, 0, 2], [0, 3, 1]]); t = np.linspace(0, 1, 18); sn = m.revolve([(.001, .19), (.018, .17), (.045, .08), (.07, .0)], 14); sn = (sn[0][:, [0, 2, 1]]*[1, 1, 1]+H+[0, -.145, .085], sn[1]); tail = m.tube(np.stack([.06*np.sin(t*5), .95-.42*t+.40*t**3, -.12-.62*t], -1), .03+.085*np.sin(np.pi*t**.8)**.8, 12)
        rig('fox', [(ear(1), 'head'), (ear(-1), 'head'), (sn, 'head'), (tail, 'spine05')], B0)
        hat = m.revolve([(.004, .17), (.12, .09), (.27, -.03), (.26, -.04)], 36); hat = (hat[0]+H+[0, -.02, 0], hat[1]); pole = m.tube(np.stack([np.zeros(16), 1.47-.10*np.linspace(-1, 1, 16)**2, np.linspace(-.85, .85, 16)], -1), .018, 7); bk = m.revolve([(.02, .52), (.24, .55), (.27, .74), (.02, .86)], 20)
        rig('porter', [(hat, 'head'), (pole, 'spine01'), ((bk[0]+[0, 0, .82], bk[1]), 'spine01'), ((bk[0]+[0, 0, -.82], bk[1]), 'spine01'), (m.beam([0, 1.38, .82], [0, .84, .82], .005), 'spine01'), (m.beam([0, 1.38, -.82], [0, .84, -.82], .005), 'spine01')], B0)
        ber = m.revolve([(.004, .055), (.10, .05), (.145, .015), (.125, -.02), (.09, -.045)], 24); ber = (ber[0]+H+[.02, -.03, -.01], ber[1]); g1 = m.revolve([(.001, -.05), (.17, -.05), (.17, .05), (.001, .05)], 24); g2 = m.revolve([(.001, -.05), (.12, -.05), (.12, .05), (.001, .05)], 24); G = lambda q, y, x: (np.c_[q[0][:, 0]+x, q[0][:, 2]+y, q[0][:, 1]-.23], q[1]); st = [H+[.02+.045*(1 if j % 2 == 0 else .42)*np.sin(j*np.pi/5), -.035+.045*(1 if j % 2 == 0 else .42)*np.cos(j*np.pi/5), .125] for j in range(10)]
        rig('beret', [(ber, 'head'), (G(g1, .98, .06), 'spine02'), (G(g2, 1.20, .02), 'spine02'), (m.beam([0, 1.28, -.23], [-.16, 1.86, -.23], .025), 'spine02'), ((np.array(st+[H+[.02, -.035, .135]]), [[10, j, (j+1) % 10] for j in range(10)]), 'head')], B0)
        v, f, i, w = pack([(V, Fb), (hair, Fsh)]); v, f, i, w = s.subdiv(*s.subdiv(v, f, i, w)); eng.add_mesh('nude', v, f, i, w, beads=250000)
        # one left hand, kept in its rest place
        hb = [k for k, n in enumerate(s.names) if n.endswith('.L') and (n.startswith('wrist') or n.startswith('finger') or n.startswith('metacarpal') or n.startswith('lowerarm'))]
        on = np.isin(wi, hb)*ww; m = on.sum(1) > .6; F = Fb[m[Fb].all(1)]; v, f, i, w = pack([(V, F)]); eng.add_mesh('hand', v, f, i, w, beads=250000)
