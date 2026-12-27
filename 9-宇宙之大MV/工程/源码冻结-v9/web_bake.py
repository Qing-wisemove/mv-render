"""Cosmic web: clusters joined by curved threads; every particle also owns a seat in the snow crystal -> 数据/web.npz"""
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
rng = np.random.default_rng(21); N = 2200000; K = 620
X = rng.uniform(-1, 1, (K, 3))
for _ in range(6):                                     # push nodes apart a little so the holes are round
    tr = cKDTree(X + 1, boxsize=2); d, j = tr.query(X + 1, k=5); v = ((X[:, None] - X[j[:, 1:]] + 1) % 2 - 1); X = (X + (v / (d[:, 1:, None] ** 2 + 1e-3)).sum(1) * .00035 + 1) % 2 - 1
tr = cKDTree(X + 1, boxsize=2); d, j = tr.query(X + 1, k=9); E = set()
for a in range(K):
    for q in range(1, 9):
        b = j[a, q]; m = X[a] + ((X[b] - X[a] + 1) % 2 - 1) / 2; r = np.linalg.norm((X - m + 1) % 2 - 1, axis=1); r[[a, b]] = 9
        if r.min() > d[a, q] / 2 * .93: E.add((min(a, b), max(a, b)))      # Gabriel graph: only true neighbours
E = np.array(sorted(E)); mass = rng.pareto(1.6, K) + .4; mass = np.minimum(mass, 5); L = (X[E[:, 1]] - X[E[:, 0]] + 1) % 2 - 1; le = np.linalg.norm(L, axis=1)
we = le * (mass[E[:, 0]] * mass[E[:, 1]]) ** .55 * rng.lognormal(0, .5, len(E)); we /= we.sum(); ne, nh = int(N * .74), int(N * .14); nd = N - ne - nh
e = rng.choice(len(E), ne, p=we); u = rng.beta(.72, .72, ne); C1, C2 = rng.normal(0, .16, (2, len(E), 3)) * le[:, None]
P = X[E[e, 0]] + L[e] * u[:, None] + C1[e] * np.sin(np.pi * u)[:, None] + C2[e] * np.sin(2 * np.pi * u)[:, None] * .6
fine = rng.normal(0, 1, (len(E), 3, 3)); s = (.0028 + .0065 * rng.random(ne) ** 4 * 3) * (1 + 1.4 * np.abs(2 * u - 1) ** 5); strand = rng.integers(0, 3, ne)
P += fine[e, strand] * .0075 * np.sin(np.pi * u * (2 + strand))[:, None] + rng.normal(0, 1, (ne, 3)) * s[:, None]
h = rng.choice(K, nh, p=mass / mass.sum()); H = X[h] + rng.normal(0, 1, (nh, 3)) * (.022 * rng.random(nh) ** 1.6 * mass[h] ** .33)[:, None]; F = rng.uniform(-1, 1, (nd, 3))
T = np.concatenate([P, H, F]); rho = np.concatenate([.42 + .22 * np.abs(2 * u - 1) ** 4 + .14 * rng.random(ne), .80 + .3 * rng.random(nh), .10 + .15 * rng.random(nd)]).astype('f4'); o = rng.permutation(N); T, rho = T[o], rho[o]
off = rng.normal(0, .075, (N, 3)); base, disp = (T + off).astype('f4'), (-off).astype('f4')
m = np.load('../数据/flake.npz')['a'].astype('f4') / 255; g = m[..., 1]; ed = np.hypot(*np.gradient(g)) + .7 * np.hypot(*np.gradient(m[..., 0])); w = (m[..., 0] > .4) * (.10 + .5 * g ** 2 + 9. * ed); cdf = np.cumsum(w.ravel()); i = np.searchsorted(cdf, rng.uniform(0, cdf[-1], N)); yy, xx = np.divmod(i, m.shape[1]); q = np.stack([(xx + rng.random(N)) / m.shape[1] * 2 - 1, (yy + rng.random(N)) / m.shape[0] * 2 - 1], -1)
np.savez('../数据/web.npz', base=base, disp=disp, seat=np.concatenate([q.astype('f4'), rho[:, None], rng.random((N, 1), 'f4')], 1)); print(N, 'threads', len(E))
