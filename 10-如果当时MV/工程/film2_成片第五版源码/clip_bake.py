"""clip_bake.py BVHDIR HUMAN.npz OUT.npz : more motion capture on the same skeleton"""
import sys, numpy as np; from pathlib import Path
z = np.load(sys.argv[2]); names = list(z['names']); head, tail, CJ, rd = z['head'].astype(float), z['tail'].astype(float), list(z['cj']), z['rd']; nm = lambda n: names.index(n); rest = {CJ[k]: rd[k] for k in range(len(CJ)) if np.linalg.norm(rd[k]) > .5}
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
out = {}
for p in sorted(Path(sys.argv[1]).glob('*.bvh')):
    g, pos = bvh(p); n = len(pos['Hips']); idx = np.arange(1, n, 4)
    leg = np.linalg.norm(pos['LeftUpLeg'][0]-pos['LeftFoot'][0]); k = np.linalg.norm(head[nm('upperleg01.L')]-head[nm('foot.L')])/leg; Q = np.zeros((len(idx), len(CJ), 4), np.float32); nxt = {'Arm': 'ForeArm', 'ForeArm': 'Hand', 'UpLeg': 'Leg', 'Leg': 'Foot'}
    for j, c in enumerate(CJ):
        R = g[c]@np.linalg.inv(g[c][0]); s = 'Left' if c.startswith('Left') else 'Right'; b = c[len(s):]; A = np.eye(3)
        if c in rest: d = pos[s+nxt[b]][0]-pos[c][0] if b in nxt else pos[s+'Hand'][0]-pos[s+'ForeArm'][0]; A = align(rd[j], d/np.linalg.norm(d))
        Q[:, j] = quat(R[idx]@A)
    for i in range(1, len(Q)): Q[i] *= np.sign((Q[i]*Q[i-1]).sum(-1, keepdims=True)+1e-9)
    r = pos['Hips'][idx]*k; r[:, 1] -= np.percentile(np.minimum(pos['LeftToeBase'][idx, 1], pos['RightToeBase'][idx, 1]), 3)*k
    v = np.linalg.norm(np.diff(r[:, [0, 2]], axis=0), axis=1)*30; out['q_'+p.stem] = Q.astype(np.float16); out['r_'+p.stem] = r.astype(np.float32)
    print(p.stem, len(Q), 'hip', r[:, 1].min().round(2), r[:, 1].max().round(2), 'speed', [round(float(v[a:a+8].mean()), 1) for a in range(0, len(v), 8)])
np.savez_compressed(sys.argv[3], **out)
