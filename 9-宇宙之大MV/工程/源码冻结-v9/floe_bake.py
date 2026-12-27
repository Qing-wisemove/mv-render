"""Rigid floes: the round floe splits, its halves shove the brash ice, everything collides -> 数据/floe.npz"""
import numpy as np, pymunk, pymunk.autogeometry
from scipy.spatial import Voronoi
rng = np.random.default_rng(8); T0, FPS, NF, TS = 153.5, 24, 270, 157.6
def ngon(P): c = np.array(pymunk.moment_for_poly(1, P.tolist()) and pymunk.Poly(None, P.tolist()).center_of_gravity); return P - c, c
a = np.linspace(0, 2 * np.pi, 120, endpoint=False); r = .70 + .055 * np.sin(2 * a + .6) + .04 * np.sin(5 * a + 2) + .022 * np.sin(11 * a + 1) + .016 * rng.normal(size=120); F = np.stack([r * np.cos(a), r * np.sin(a)], -1)
cy = np.linspace(-.95, .95, 33); cx = np.cumsum(rng.normal(0, .034, 33)); cx = cx - np.linspace(cx[0], cx[-1], 33) + .10 * np.sin(cy * 2.2); X = lambda y: np.interp(y, cy, cx)
def half(s):
    out = [p for p in F if (p[0] - X(p[1])) * s > .004]; an = [np.arctan2(p[1], p[0] * s) for p in out]; out = [p for _, p in sorted(zip(an, out), key=lambda z: z[0])]; lo, hi = out[0][1], out[-1][1]
    cr = [np.array([X(y), y]) for y in np.linspace(hi, lo, 30)]; return np.array(out + cr)
B = [half(-1), half(1)]; S = rng.uniform([-2.9, -2.1], [2.9, 2.1], (430, 2))
for _ in range(3):
    V = Voronoi(np.concatenate([S, S * [-1, 1] + [6.4, 0], S * [-1, 1] - [6.4, 0], S * [1, -1] + [0, 4.8], S * [1, -1] - [0, 4.8]])); S2 = S.copy()
    for i in range(len(S)):
        q = V.regions[V.point_region[i]]
        if q and -1 not in q: S2[i] = V.vertices[q].mean(0)
    S = S * .55 + S2 * .45 if _ < 2 else S
for i in range(len(S)):
    q = V.regions[V.point_region[i]]
    if not q or -1 in q: continue
    P = V.vertices[q]; c = P.mean(0); k = rng.uniform(.62, .95) if rng.random() < .8 else rng.uniform(.3, .55); P = c + (P - c) * k
    if np.hypot(*P.T).min() < .82 or np.abs(P).max() > 3.4 or rng.random() < .10: continue
    Q = []                                            # knock the corners off
    for u, v in zip(P, np.roll(P, -1, 0)): Q += [u * .84 + v * .16 + rng.normal(0, .006, 2), u * .5 + v * .5 + rng.normal(0, .008, 2), u * .16 + v * .84 + rng.normal(0, .006, 2)]
    B.append(np.array(Q))
B = [P if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - P[:, 1] * np.roll(P[:, 0], -1)) > 0 else P[::-1] for P in B]
sp = pymunk.Space(); sp.damping = .62; sp.iterations = 20; bodies, L, hits = [], [], []; now = [T0]
for i, P in enumerate(B):
    c = np.array(pymunk.Poly(None, P.tolist()).center_of_gravity); Q = P - c; tri = pymunk.autogeometry.convex_decomposition([tuple(p) for p in Q] + [tuple(Q[0])], .002) if i < 2 else [pymunk.autogeometry.to_convex_hull([tuple(p) for p in Q], .001)]
    A = abs(np.sum(Q[:, 0] * np.roll(Q[:, 1], -1) - Q[:, 1] * np.roll(Q[:, 0], -1))) / 2; m = A * 10; b = pymunk.Body(m, m * (Q ** 2).sum(1).max() * .45); b.position = tuple(c); sh = []
    for t in tri:
        s = pymunk.Poly(b, t, radius=.002); s.elasticity = .28; s.friction = .35; s.collision_type = 1; s.filter = pymunk.ShapeFilter(group=1 if i < 2 else 0); sh.append(s)
    sp.add(b, *sh); bodies.append(b); L.append(Q)
    if i > 1: b.velocity = tuple(rng.normal(0, .022, 2) + [.018, -.010]); b.angular_velocity = rng.normal(0, .06)
def post(arb, space, data):
    j = arb.total_impulse.length
    if arb.is_first_contact and j > .006 and len(arb.contact_point_set.points): p = arb.contact_point_set.points[0].point_a; hits.append((p.x, p.y, now[0], min(j * 9, 1.)))
sp.on_collision(1, 1, post_solve=post) if hasattr(sp, 'on_collision') else setattr(sp.add_collision_handler(1, 1), 'post_solve', post)
P = np.zeros((NF, len(B), 3), 'f4'); free = False; sub = 10
for f in range(NF):
    t = T0 + f / FPS
    for k in range(sub):
        now[0] = t + k / sub / FPS
        if now[0] < TS:
            for b, Q, p in zip(bodies[:2], L, B): b.velocity = (0, 0); b.angular_velocity = 0
        else:
            u = now[0] - TS; g = 1.45 * np.exp(-u * .55) * min(u * 3, 1)
            for b, s in zip(bodies[:2], (-1, 1)): b.apply_force_at_world_point((s * g * b.mass * .34, s * g * b.mass * .10), (b.position.x, b.position.y + s * .16))
        sp.step(1 / FPS / sub)
    P[f] = [(b.position.x, b.position.y, b.angle) for b in bodies]
vb = []                                               # triangle fans: local x,y, distance to the rim, body
for i, Q in enumerate(L):
    d = min(np.abs(((np.roll(Q, -1, 0) - Q)[:, 0] * -Q[:, 1] + (np.roll(Q, -1, 0) - Q)[:, 1] * Q[:, 0]) / np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1)).min(), .3)
    for u, v in zip(Q, np.roll(Q, -1, 0)): vb += [(*u, 0, i), (*v, 0, i), (0, 0, max(d, .02), i)]
c0 = [np.array(pymunk.Poly(None, p.tolist()).center_of_gravity) for p in B[:2]]
H = np.array(sorted(hits, key=lambda h: h[2]) or [(0, 0, 1e6, 0)], 'f4'); np.savez('../数据/floe.npz', P=P, v=np.array(vb, 'f4'), crack=X(np.linspace(-.95, .95, 24)).astype('f4'), hits=H, c0=np.array(c0, 'f4')); print('bodies', len(B), 'tris', len(vb) // 3, 'hits', len(H), 'halves gap', np.hypot(*(P[-1, 0, :2] - P[-1, 1, :2])))
