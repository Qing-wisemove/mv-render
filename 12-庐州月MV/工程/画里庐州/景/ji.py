"""What the hairs themselves leave on the silk. Runs the brush of bimao.py through its three strokes in very small steps and writes down, for every
place along and across each stroke: when a hair first touches it, whether a hair touches it at all, and what kind of hair passed there at the end
(one from the middle of a lock, or one from a gap between two locks). -> ../转场二/maoji.npz     blender -b -P ji.py -- x 640 1 0 CPU"""
import os, sys
import numpy as np
from mathutils import kdtree

d_ = os.path.dirname(os.path.abspath(__file__))
src = open(d_ + '/bimao.py', encoding='utf-8').read()
src = src[:src.index('def fleece():')]
g = {'__file__': d_ + '/bimao.py', '__name__': 'ji'}
exec(compile(src, 'bimao', 'exec'), g)
CV, ribbon, lens_at, onpath, along, D = [g[k] for k in ('CV', 'ribbon', 'lens_at', 'onpath', 'along', 'D')]
A_ = g['a'][:, 0]
NS_, NV_, VM = 900, 260, .36
fr = g['fringe'][:, 0]
fr = (fr - fr.mean()) / fr.std()
out = {}
for k in range(3):
    c = CV[k]
    LEN = float(np.max(c[1]))
    t0, ln = float(c[3]), float(c[4])
    s0, s1 = -.10, LEN + .10
    first = np.full((NS_, NV_), 9., 'f4')
    touched = np.zeros((NS_, NV_), bool)
    gap = np.zeros((NS_, NV_), 'f4')
    tone = np.zeros((NS_, NV_), 'f4')
    q = np.linspace(s0, s1, 1400)
    C_ = onpath(k, q)
    T_ = along(k, q)
    F_ = np.stack([T_[:, 1], -T_[:, 0]], 1)
    for t in np.arange(t0 - .03, t0 + ln + .10, 1 / 420.):
        u = (t - t0) / ln
        pos = float(g['distance_at'](k, u))
        P = ribbon(k, pos, c[2], u, lens_at(t))[0]
        on = P[..., 2] < .0065
        if not on.any():
            continue
        # how far each hair reaches behind the waist, against its neighbours: the short ones are the gaps
        end = np.linalg.norm(P[:, -1, :2] - P[:, int(.42 * P.shape[1]), :2], axis=1)
        m = len(A_) // 2
        L_ = np.maximum(end[:m + 1], end[::-1][:m + 1])
        w = max(3, int(m * .16))
        pad = np.pad(L_, w, 'edge')
        win = np.lib.stride_tricks.sliding_window_view(pad, 2 * w + 1)
        env = np.percentile(win, 82, axis=1)
        cut = np.clip((env - L_) / D, 0, None)
        full = np.concatenate([cut, cut[:-1][::-1]])
        i0, i1 = np.nonzero(on)
        p = P[i0, i1, :2]
        # nearest place on the path: the pressed part lies behind the waist, so a short search backwards is enough
        mid = int(round((pos - s0) / (s1 - s0) * 1399))
        cand = np.clip(mid + np.arange(-420, 150, 6), 0, 1399)
        b = cand[((p[:, None] - C_[cand][None]) ** 2).sum(-1).argmin(1)]
        b0 = np.clip(b[:, None] + np.arange(-6, 7)[None], 0, 1399)
        b = b0[np.arange(len(b)), ((p[:, None] - C_[b0]) ** 2).sum(-1).argmin(1)]
        v = ((p - C_[b]) * F_[b]).sum(1)
        si = np.clip((b / 1399 * (NS_ - 1)).astype(int), 0, NS_ - 1)
        vi = ((v + VM) / (2 * VM) * (NV_ - 1)).round().astype(int)
        ok = (vi >= 0) & (vi < NV_)
        si, vi, ii, jj = si[ok], vi[ok], i0[ok], i1[ok]
        np.minimum.at(first, (si, vi), t)
        o = np.argsort(jj)                      # the ends of the hairs are written after their roots
        touched[si, vi] = True
        gap[si[o], vi[o]] = full[ii[o]]
        tone[si[o], vi[o]] = fr[ii[o]]
    out.update({f'first{k}': first, f'touched{k}': touched, f'gap{k}': gap, f'tone{k}': tone,
                f'rng{k}': np.array([s0, s1, VM, LEN, t0, ln])})
    print('stroke', k, 'width', [round(float(touched[int(NS_ * f)].sum() / NV_ * 2 * VM), 3) for f in (.2, .4, .6, .8)],
          'deepest gap', round(float(gap.max()), 3), flush=True)
np.savez_compressed(d_ + '/../转场二/maoji.npz', **out)
print('WROTE')
