"""Two galaxies pass through each other: restricted three-body run, test stars in two discs -> 数据/gal.npz"""
import numpy as np
rng = np.random.default_rng(5); n = 210000; NT = 96
def acc(p, c, m, e): d = c - p; r2 = (d * d).sum(-1, keepdims=True) + e * e; return m * d / r2 ** 1.5
def rotm(ax, a): c, s = np.cos(a), np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]] if ax == 0 else [[c,0,s],[0,1,0],[-s,0,c]] if ax == 1 else [[c,-s,0],[s,c,0],[0,0,1]], float)
M = np.array([1., 1.]); e = .22; X = np.array([[-3.1, 1.05, .10], [3.1, -1.05, -.10]], float); V = np.array([[.62, -.10, .06], [-.62, .10, -.06]]) * .95
P, Q, K = [], [], []
for g, (R, s) in enumerate([(rotm(0, -.62) @ rotm(1, .30), 1), (rotm(0, -.50) @ rotm(1, -.34), 1)]):
    r = np.where(rng.random(n) < .22, rng.exponential(.10, n), .10 + np.minimum(rng.gamma(2., .235, n), 1.9)); a = rng.random(n) * 2 * np.pi
    arm = np.log(r + .05) * 3.; a = np.where(rng.random(n) < .62, arm + np.pi * rng.integers(0, 2, n) + rng.normal(0, .30, n), a)
    z = rng.normal(0, .025, n) + rng.normal(0, 1, n) * .10 * np.exp(-r * 8); v = np.sqrt(M[g] * r * r / (r * r + e * e) ** 1.5)
    P.append(X[g] + np.stack([r*np.cos(a), r*np.sin(a), z], -1) @ R.T); Q.append(V[g] + s * np.stack([-np.sin(a)*v, np.cos(a)*v, 0*a], -1) @ R.T); K.append(np.stack([r, np.full(n, g), rng.random(n), rng.random(n) ** 9], -1))
p, q, k = np.concatenate(P), np.concatenate(Q), np.concatenate(K); S = []; C = []; sub = 5; dt = 9.6 / NT / sub
for f in range(NT):
    S.append(p.astype(np.float16)); C.append(X.copy())
    for _ in range(sub):
        a = acc(p, X[0], M[0], e) + acc(p, X[1], M[1], e); A = np.stack([acc(X[0], X[1], M[1], .3), acc(X[1], X[0], M[0], .3)])
        q += a * dt; V += A * dt; p = p + q * dt; X = X + V * dt
np.savez('../数据/gal.npz', S=np.stack(S), C=np.stack(C).astype(np.float32), k=k.astype(np.float32)); d = [np.linalg.norm(c[0]-c[1]) for c in C]; print('closest', min(d), 'at', int(np.argmin(d)), 'end', d[-1])
