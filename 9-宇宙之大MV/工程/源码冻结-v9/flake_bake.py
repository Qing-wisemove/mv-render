"""Reiter's snow crystal model on a hexagonal lattice -> height map (R thickness, G ridge detail)."""
import numpy as np, sys; from scipy.ndimage import map_coordinates, gaussian_filter
n = 641; c = n // 2; rng = np.random.default_rng(3)
def grow(sched, stop):
    s = np.full((n, n), sched(0)[0], np.float32); s[c, c] = 1.; born = np.full((n, n), -1., np.float32); born[c, c] = 0
    y, x = np.mgrid[:n, :n] - c; hexr = np.maximum(np.maximum(abs(x), abs(y)), abs(x + y)); dom = hexr < c - 2
    nb = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, -1), (-1, 1)]
    def su(a): return sum(np.roll(a, d, (0, 1)) for d in nb)
    for k in range(20000):
        beta, gam = sched(k); ice = s >= 1.; rec = ice.copy()
        for d in nb: rec |= np.roll(ice, d, (0, 1))
        u = np.where(rec, 0, s); v = np.where(rec, s + gam, 0); u = u + .5 * (su(u) / 6 - u); s = u + v; s[~dom] = beta
        new = (s >= 1.) & (born < 0); born[new] = k + 1
        if k % 50 == 0 and hexr[born >= 0].max() > stop: break
    return s, born, k
import math
def sched(k): return (.40, .0010 + .0016 * (.5 + .5 * math.sin(k / 150.)) ** 2)
s, born, k = grow(sched, c * .90); print('steps', k, 'ice', (born >= 0).mean())
N = 2048; Y, X = np.mgrid[:N, :N]; X = (X + .5) / N * 2 - 1; Y = (Y + .5) / N * 2 - 1
r = c * .98; q = (X * r) - (Y * r) / math.sqrt(3); w = 2 * (Y * r) / math.sqrt(3)       # axial coordinates
ice = np.where(born >= 0, np.minimum(s, 3.), 0); m = gaussian_filter((born >= 0).astype(np.float32), .55); f = lambda a, o=1: map_coordinates(a, [w + c, q + c], order=o, mode='constant')
R = np.clip(f(m), 0, 1); th = gaussian_filter(np.where(born >= 0, np.log1p(np.maximum(ice - 1, 0) * 3), 0).astype(np.float32), .5); G = f(th); G /= np.percentile(G[R > .5], 98); B = f(np.where(born >= 0, born / k, 0).astype(np.float32))
np.savez_compressed('../数据/flake.npz', a=(np.clip(np.stack([R, G, B], -1), 0, 1) * 255).astype(np.uint8))
from PIL import Image; Image.fromarray((np.clip(np.stack([R, G, B], -1), 0, 1) * 255).astype(np.uint8)).resize((700, 700)).save(sys.argv[1])
