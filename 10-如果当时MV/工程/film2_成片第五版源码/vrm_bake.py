"""vrm_bake.py IN.zip OUT.npz [HEIGHT] : an anime model (VRM 0) -> the same layout as human.npz, so act.py can move it. Faces +z, metres. Adds face morphs, uv, textures, material groups."""
import sys, io, json, struct, zipfile, numpy as np; from PIL import Image
z = zipfile.ZipFile(sys.argv[1]); b = z.read([n for n in z.namelist() if n.lower().endswith('.vrm')][0]); L = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+L]); B = b[28+L:]; HT = float(sys.argv[3]) if len(sys.argv) > 3 else None
def acc(i):
    a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; dt = {5126: 'f4', 5125: 'u4', 5123: 'u2', 5121: 'u1'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a['type']]; o = v.get('byteOffset', 0)+a.get('byteOffset', 0); s = v.get('byteStride', 0); w = np.dtype(dt).itemsize*k
    if s and s != w: return np.stack([np.frombuffer(B, dt, k, o+s*q) for q in range(a['count'])])
    return np.frombuffer(B, dt, k*a['count'], o).reshape(a['count'], k) if k > 1 else np.frombuffer(B, dt, a['count'], o)
N = j['nodes']; par = np.full(len(N), -1)
for i, n in enumerate(N):
    for c in n.get('children', []): par[c] = i
def loc(n):
    if 'matrix' in n: return np.array(n['matrix'], float).reshape(4, 4).T
    x, y, zz, w = n.get('rotation', (0, 0, 0, 1)); m = np.eye(4); m[:3, :3] = np.array([[1-2*(y*y+zz*zz), 2*(x*y-zz*w), 2*(x*zz+y*w)], [2*(x*y+zz*w), 1-2*(x*x+zz*zz), 2*(y*zz-x*w)], [2*(x*zz-y*w), 2*(y*zz+x*w), 1-2*(x*x+y*y)]])*np.array(n.get('scale', (1, 1, 1))); m[:3, 3] = n.get('translation', (0, 0, 0)); return m
W = {}
def wm(i):
    if i not in W: W[i] = (wm(par[i]) if par[i] >= 0 else np.eye(4))@loc(N[i])
    return W[i]
hum = {q['bone']: q['node'] for q in j['extensions']['VRM']['humanoid']['humanBones']}; pos = np.array([wm(i)[:3, 3] for i in range(len(N))])
FL = np.diag([-1., 1, -1]) if pos[hum['leftToes']][2] < pos[hum['leftFoot']][2] else np.eye(3); pos = pos@FL.T; print('faces', 'turned' if FL[0, 0] < 0 else 'kept', 'left at x', pos[hum['leftHand']][0].round(2))
# the skeleton in the names act.py and garment.py ask for
MAP = [('root', None, 'hips'), ('spine05', 'root', 'hips'), ('spine04', 'spine05', 'spine'), ('spine02', 'spine04', 'chest'), ('spine01', 'spine02', 'upperChest'), ('neck01', 'spine01', 'neck'), ('head', 'neck01', 'head')]
for s, x in (('left', '.L'), ('right', '.R')):
    MAP += [('clavicle'+x, 'spine01', s+'Shoulder'), ('upperarm01'+x, 'clavicle'+x, s+'UpperArm'), ('lowerarm01'+x, 'upperarm01'+x, s+'LowerArm'), ('wrist'+x, 'lowerarm01'+x, s+'Hand'), ('upperleg01'+x, 'root', s+'UpperLeg'), ('lowerleg01'+x, 'upperleg01'+x, s+'LowerLeg'), ('foot'+x, 'lowerleg01'+x, s+'Foot'), ('toe2-1'+x, 'foot'+x, s+'Toes')]
    for f, n in enumerate(('Thumb', 'Index', 'Middle', 'Ring', 'Little')):
        for k, q in enumerate(('Proximal', 'Intermediate', 'Distal')): MAP.append((f'finger{f+1}-{k+1}{x}', f'finger{f+1}-{k}{x}' if k else 'wrist'+x, s+n+q))
names = [m[0] for m in MAP]; ix = {n: i for i, n in enumerate(names)}; bpar = np.array([-1 if m[1] is None else ix[m[1]] for m in MAP]); node = [hum.get(m[2], hum.get('chest')) for m in MAP]; head = pos[node]
of = {}                                                    # every node -> nearest skeleton bone above it
own = {n: i for i, n in reversed(list(enumerate(node)))}; own[hum['hips']] = ix['spine05']
def bone(i):
    while i >= 0:
        if i in own: return own[i]
        i = par[i]
    return ix['root']
V, U, F, G, MI, WI, WW, ND, o = [], [], [], [], [], [], [], [], 0; MO = {}; mats = [m['name'] for m in j['materials']]; nodes = {n['mesh']: n for n in N if 'mesh' in n}; J0 = {}
for mi, m in enumerate(j['meshes']):
    nd = nodes[mi]; js = np.array(j['skins'][nd['skin']]['joints']); jb = np.array([bone(q) for q in js]); seen = {}
    for p in m['primitives']:
        a = p['attributes']; key = a['POSITION']
        if key not in seen:
            v = acc(key).astype(float)@FL.T; w = acc(a['WEIGHTS_0']).astype(float); ji = acc(a['JOINTS_0']).astype(int); full = np.zeros((len(v), len(names)))
            for c in range(4): np.add.at(full, (np.arange(len(v)), jb[ji[:, c]]), w[:, c])
            top = np.argsort(-full, 1)[:, :4]; tw = np.take_along_axis(full, top, 1); tw /= tw.sum(1, keepdims=True)+1e-9; hn = js[ji[np.arange(len(v)), w.argmax(1)]]; seen[key] = o; V.append(v); U.append(acc(a['TEXCOORD_0']).astype(float)); WI.append(top); WW.append(tw); ND.append(hn); MI.append(np.full(len(v), mi)); 
            if p.get('targets'):
                nm = (m.get('extras') or {}).get('targetNames') or p.get('extras', {}).get('targetNames')
                for n, t in zip(nm, p['targets']):
                    d = acc(t['POSITION']).astype('f4')@FL.T.astype('f4')
                    if abs(d).max() > 1e-6: MO[n.split('Fcl_')[-1]] = (o, d)
            o += len(v)
        f = acc(p['indices']).astype(int).reshape(-1, 3); F.append(f+seen[key]); G.append(np.full(len(f), p['material']))
V, U, F, G, MI, WI, WW, ND = [np.concatenate(q) for q in (V, U, F, G, MI, WI, WW, ND)]; sc = 1. if HT is None else HT/V[:, 1].max(); y0 = V[:, 1].min(); fix = lambda q: (q-[0, y0, 0])*(1 if HT is None else HT/(V[:, 1].max()-y0)); sc = 1 if HT is None else HT/(V[:, 1].max()-y0); hp = pos; V, head, hp = fix(V), fix(head), fix(hp)
tail = head.copy()
for i, p in enumerate(bpar):
    if p >= 0: tail[p] = head[i]
tail[ix['head']] = head[ix['head']]+[0, .12, 0]
for x in '.L', '.R': tail[ix['foot'+x]] = head[ix['toe2-1'+x]]; tail[ix['toe2-1'+x]] = head[ix['toe2-1'+x]]+[0, 0, .05]; tail[ix['wrist'+x]] = head[ix['finger3-1'+x]]
CJ = ['Hips', 'LowerBack', 'Spine', 'Spine1', 'Neck', 'Neck1', 'Head']+[s+x for s in ('Left', 'Right') for x in ('Shoulder', 'Arm', 'ForeArm', 'Hand', 'UpLeg', 'Leg', 'Foot', 'ToeBase')]
def cj(n):
    s = 'Left' if n.endswith('.L') else 'Right'; q = n.split('.')[0]; T = dict(root='Hips', spine05='Hips', spine04='LowerBack', spine02='Spine', spine01='Spine1', neck01='Neck', head='Head')
    return T[q] if q in T else s+('Shoulder' if q == 'clavicle' else 'Arm' if q == 'upperarm01' else 'ForeArm' if q == 'lowerarm01' else 'UpLeg' if q == 'upperleg01' else 'Leg' if q == 'lowerleg01' else 'Foot' if q == 'foot' else 'ToeBase' if q.startswith('toe') else 'Hand')
bj = np.array([CJ.index(cj(n)) for n in names]); rd = np.zeros((23, 3))
for s, x in (('Left', '.L'), ('Right', '.R')):
    for a, p, q in (('Arm', 'upperarm01', 'lowerarm01'), ('ForeArm', 'lowerarm01', 'wrist'), ('Hand', 'wrist', 'finger3-1'), ('UpLeg', 'upperleg01', 'lowerleg01'), ('Leg', 'lowerleg01', 'foot')): d = head[ix[q+x]]-head[ix[p+x]]; rd[CJ.index(s+a)] = d/np.linalg.norm(d)
# hair chains, for swinging: node, parent, rest place
hs = sorted(set(ND[MI == [i for i, m in enumerate(j['meshes']) if m['name'].startswith('Hair')][0]].tolist())); tex = {}
for i, m in enumerate(j['materials']):
    t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
    if t: im = j['images'][j['textures'][t['index']]['source']]; v = j['bufferViews'][im['bufferView']]; q = Image.open(io.BytesIO(B[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']])).convert('RGBA'); q = q.resize((min(q.width, 1024), min(q.height, 1024)), Image.LANCZOS); tex[f'tex_{i}'] = np.asarray(q)
np.savez_compressed(sys.argv[2], V=V.astype('f4'), uv=U.astype('f4'), F=F.astype('i4'), fm=G.astype('i4'), mesh=MI.astype('i4'), wi=WI.astype('u1'), ww=WW.astype('f4'), node=ND.astype('i4'), head=head.astype('f4'), tail=tail.astype('f4'), par=bpar, bj=bj, names=np.array(names), cj=np.array(CJ), rd=rd, mats=np.array(mats), npos=hp.astype('f4'), npar=par, nname=np.array([n.get('name', '') for n in N]), mnames=np.array(list(MO)), **{f'mo_{k}': np.concatenate([np.zeros((0, 3), 'f4'), d*sc]) for k, (oo, d) in MO.items()}, mo0=np.array([oo for oo, d in MO.values()]), **tex)
print(sys.argv[2], 'verts', len(V), 'tris', len(F), 'height', V[:, 1].max().round(3), 'chin..top', head[ix['head']].round(3), 'hair nodes', len(hs), 'morphs', len(MO)); print([ (m, int((G == i).sum())) for i, m in enumerate(mats)])
