"""MakeHuman CC0 body + CMU motion capture -> human.npz (mesh, 4-bone skin, joint rotations over time).
usage: human_bake.py DLDIR OUT"""
import sys, json, re, numpy as np
from pathlib import Path
D, OUT = Path(sys.argv[1]), sys.argv[2]
# ---- mesh
V, G, cur = [], {}, None
for l in open(D/'mh/base.obj'):
    if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '): cur = l.split()[1]; G.setdefault(cur, [])
    elif l.startswith('f '): G[cur].append([int(x.split('/')[0])-1 for x in l.split()[1:]])
V = np.array(V, np.float64); print(len(V), {k: len(v) for k, v in G.items() if not k.startswith('joint')})
def target(name, w):
    for l in open(D/'mh'/name):
        if l[0] in '#\n': continue
        a = l.split(); V[int(a[0])] += w*np.array([float(x) for x in a[1:4]])
# a lean Han Chinese scholar: narrow nose wings, thinner lips, single lids
FACE = {"nose-width1-decr": 0.2, "nose-width2-decr": 0.3, "nose-width3-decr": 0.6, "nose-flaring-decr": 0.5, "nose-nostrils-width-decr": 0.4, "nose-point-width-decr": 0.3, "mouth-upperlip-volume-decr": 0.4, "mouth-lowerlip-volume-decr": 0.45, "mouth-upperlip-height-decr": 0.3, "mouth-lowerlip-height-decr": 0.35, "mouth-trans-backward": 0.4, "eye-epicanthus-in": 0.7, "cheek-bones-incr": 0.3, "cheek-volume-decr": 0.6, "head-fat-decr": 0.4, "chin-prognathism-decr": 0.4, "chin-width-decr": 0.15, "forehead-nubian-decr": 0.3}
target('asian-male-young.target', 0.85); target('caucasian-male-young.target', 0.15)
for k, w in FACE.items():
    for s_ in (('l-', 'r-') if k[:5] in ('cheek', 'eye-e', 'eye-s', 'eye-b') else ('',)): target('t/%s%s.target' % (s_, k), w)
target('universal-male-young-averagemuscle-averageweight.target', 1.)
S = json.load(open(D/'mh/default.mhskel')); W = json.load(open(D/'mh/default_weights.mhw'))['weights']; J = S['joints']; B = S['bones']
jp = {k: V[v].mean(0) for k, v in J.items()}
def tri(gs):
    f = []
    for g in gs:
        for q in G[g]: f.append(q[:3]); len(q) == 4 and f.append([q[0], q[2], q[3]])
    return np.array(f, np.int32)
names = []
def order(n):
    if n in names: return
    p = B[n]['parent']
    if p: order(p)
    names.append(n)
for n in B: order(n)
head = np.array([jp[B[n]['head']] for n in names]); tail = np.array([jp[B[n]['tail']] for n in names]); par = np.array([names.index(B[n]['parent']) if B[n]['parent'] else -1 for n in names])
w = np.zeros((len(V), len(names)), np.float32)
for i, n in enumerate(names):
    for v, x in W.get(n, []): w[v, i] = x
print('unweighted verts', (w.sum(1) == 0).sum(), 'groups', [g for g in G if g.startswith('helper')])
ix = np.argsort(-w, 1)[:, :4]; ww = np.take_along_axis(w, ix, 1); ww /= np.maximum(ww.sum(1, keepdims=True), 1e-6)
scale = 1.76/(V[tri(['body'])].reshape(-1, 3)[:, 1].max()-V[tri(['body'])].reshape(-1, 3)[:, 1].min()); y0 = V[tri(['body'])].reshape(-1, 3)[:, 1].min()
f = lambda a: (a-[0, y0, 0])*scale
V, head, tail = f(V), f(head), f(tail)
# ---- map MH bone -> CMU joint
def cj(n):
    s = 'Left' if n.endswith('.L') else 'Right' if n.endswith('.R') else ''; b = n.split('.')[0]
    if b in ('root', 'spine05') or b.startswith('pelvis'): return 'Hips'
    if b == 'spine04': return 'LowerBack'
    if b in ('spine03', 'spine02'): return 'Spine'
    if b in ('spine01',) or b.startswith('breast'): return 'Spine1'
    if b == 'neck01': return 'Neck'
    if b in ('neck02', 'neck03'): return 'Neck1'
    if s and (b.startswith('clavicle') or b.startswith('shoulder')): return s+'Shoulder'
    if b.startswith('upperarm'): return s+'Arm'
    if b.startswith('lowerarm'): return s+'ForeArm'
    if s and (b.startswith('wrist') or b.startswith('finger') or b.startswith('metacarpal')): return s+'Hand'
    if b.startswith('upperleg'): return s+'UpLeg'
    if b.startswith('lowerleg'): return s+'Leg'
    if b == 'foot': return s+'Foot'
    if b.startswith('toe'): return s+'ToeBase'
    return 'Head'
CJ = ['Hips', 'LowerBack', 'Spine', 'Spine1', 'Neck', 'Neck1', 'Head'] + [s+x for s in ('Left', 'Right') for x in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
bj = np.array([CJ.index(cj(n)) for n in names])
rest = {}                                                    # MH rest direction of each limb
nm = lambda n: names.index(n)
for s, x in (('Left', '.L'), ('Right', '.R')):
    P = [head[nm('upperarm01'+x)], head[nm('lowerarm01'+x)], head[nm('wrist'+x)], head[nm('upperleg01'+x)], head[nm('lowerleg01'+x)], head[nm('foot'+x)], tail[nm('foot'+x)], head[nm('finger3-1'+x)]]
    rest[s+'Arm'] = P[1]-P[0]; rest[s+'ForeArm'] = P[2]-P[1]; rest[s+'Hand'] = P[7]-P[2]; rest[s+'UpLeg'] = P[4]-P[3]; rest[s+'Leg'] = P[5]-P[4]
rd = np.zeros((len(CJ), 3))
for k, v in rest.items(): rd[CJ.index(k)] = v/np.linalg.norm(v)
# ---- BVH
def rot(ax, a):
    c, s = np.cos(a), np.sin(a); R = np.zeros(a.shape+(3, 3)); i = 'XYZ'.index(ax); j, k = (i+1) % 3, (i+2) % 3
    R[..., i, i] = 1; R[..., j, j] = c; R[..., k, k] = c; R[..., j, k] = -s; R[..., k, j] = s; return R
def bvh(p):
    T = open(p).read().split('MOTION'); L = T[0].split('\n'); st, jn, off, pr, ch = [], [], [], [], []
    for l in L:
        a = l.split()
        if not a: continue
        if a[0] in ('ROOT', 'JOINT'): jn.append(a[1]); pr.append(st[-1] if st else -1); st.append(len(jn)-1); end = False
        elif a[0] == 'End': st.append(None)
        elif a[0] == '}': st.pop()
        elif a[0] == 'OFFSET' and st and st[-1] is not None or (a[0] == 'OFFSET' and not st): off.append([float(x) for x in a[1:]])
        elif a[0] == 'CHANNELS': ch.append(a[2:])
    M = np.array([[float(x) for x in l.split()] for l in T[1].strip().split('\n')[2:]]); q = 0; g, pos = {}, {}
    for i, n in enumerate(jn):
        R = np.broadcast_to(np.eye(3), (len(M), 3, 3)); t = np.broadcast_to(np.array(off[i]), (len(M), 3)).copy()
        for c in ch[i]:
            x = M[:, q]; q += 1
            if c.endswith('position'): t[:, 'XYZ'.index(c[0])] = x+(0)
            else: R = R@rot(c[0], np.radians(x))
        if pr[i] >= 0: P = jn[pr[i]]; pos[n] = pos[P]+np.einsum('nij,nj->ni', g[P], t); g[n] = g[P]@R
        else: pos[n] = t; g[n] = R
    return g, pos
def quat(R):
    K = np.stack([np.stack([R[:, 0, 0]-R[:, 1, 1]-R[:, 2, 2], R[:, 1, 0]+R[:, 0, 1], R[:, 2, 0]+R[:, 0, 2], R[:, 2, 1]-R[:, 1, 2]], -1), np.stack([R[:, 1, 0]+R[:, 0, 1], R[:, 1, 1]-R[:, 0, 0]-R[:, 2, 2], R[:, 2, 1]+R[:, 1, 2], R[:, 0, 2]-R[:, 2, 0]], -1),
        np.stack([R[:, 2, 0]+R[:, 0, 2], R[:, 2, 1]+R[:, 1, 2], R[:, 2, 2]-R[:, 0, 0]-R[:, 1, 1], R[:, 1, 0]-R[:, 0, 1]], -1), np.stack([R[:, 2, 1]-R[:, 1, 2], R[:, 0, 2]-R[:, 2, 0], R[:, 1, 0]-R[:, 0, 1], R[:, 0, 0]+R[:, 1, 1]+R[:, 2, 2]], -1)], 1)/3
    return np.linalg.eigh(K)[1][:, :, 3]
def align(a, b):
    v = np.cross(a, b); c = a@b; K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); return np.eye(3)+K+K@K/(1+c)
out = {}; hipH = head[nm('upperleg01.L')][1]
for p in sorted((D/'bvh').glob('*.bvh')):
    g, pos = bvh(p); n = len(pos['Hips']); st = 4; idx = np.arange(1, n, st)           # 120 -> 30 fps, frame 0 is the T pose
    leg = np.linalg.norm(pos['LeftUpLeg'][0]-pos['LeftFoot'][0]); k = np.linalg.norm(head[nm('upperleg01.L')]-head[nm('foot.L')])/leg; Q = np.zeros((len(idx), len(CJ), 4), np.float32)
    nxt = {'Arm': 'ForeArm', 'ForeArm': 'Hand', 'UpLeg': 'Leg', 'Leg': 'Foot'}
    for j, c in enumerate(CJ):
        R = g[c]@np.linalg.inv(g[c][0]); s = 'Left' if c.startswith('Left') else 'Right'; b = c[len(s):]
        A = np.eye(3)
        if c in rest: d = pos[s+nxt[b]][0]-pos[c][0] if b in nxt else pos[s+'Hand'][0]-pos[s+'ForeArm'][0]; A = align(rd[j], d/np.linalg.norm(d))
        Q[:, j] = quat(R[idx]@A)
    for i in range(1, len(Q)): Q[i] *= np.sign((Q[i]*Q[i-1]).sum(-1, keepdims=True)+1e-9)
    r = pos['Hips'][idx]*k; r[:, 1] += head[0][1]-0.0-(pos['Hips'][0][1]-min(pos['LeftToeBase'][0][1], pos['RightToeBase'][0][1]))*k-min(pos['LeftToeBase'][0][1], pos['RightToeBase'][0][1])*k if False else 0
    fl = np.percentile(np.minimum(pos['LeftToeBase'][idx, 1], pos['RightToeBase'][idx, 1]), 3)*k; r[:, 1] -= fl
    out['q_'+p.stem] = Q.astype(np.float16); out['r_'+p.stem] = r.astype(np.float32); print(p.stem, len(Q), 'k', round(k, 3), 'hip', r[:, 1].min().round(2), r[:, 1].max().round(2), 'travel', np.linalg.norm(r[-1]-r[0]).round(1))
sets = {'body': ['body'], 'tights': ['helper-tights'], 'skirt': ['helper-skirt'], 'hair': ['helper-hair'], 'eyes': ['helper-l-eye', 'helper-r-eye']}
F = {'f_'+k: tri(v) for k, v in sets.items() if all(g in G for g in v)}
np.savez_compressed(OUT, V=V.astype(np.float32), wi=ix.astype(np.uint8), ww=ww.astype(np.float32), head=head.astype(np.float32), tail=tail.astype(np.float32), par=par, bj=bj, names=np.array(names), cj=np.array(CJ), rd=rd, **F, **out)
print(V.min(0), V.max(0), {k: v.shape for k, v in F.items()}, len(names))
