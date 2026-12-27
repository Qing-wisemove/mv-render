"""corrections, section e: 204.55-274.42 s (s31-s39). Shots here carry their own exposure: xp() undoes the table in expo.json"""
import numpy as np, meshes as m, layers
from math import *
from lib import *
from layers import put, pt
from lib import base as lib_base
FIX, SCENE = {}, {}
for _k in ('s31', 's33', 's34', 's35', 's36', 's38', 's39'): layers.LAYER.pop(_k, None)      # these layers are drawn inside the shots below
RED, RED33 = (.58, .082, .064, 3.0), (.56, .068, .054, 1.6)                              # his red is deep; only the water on it is bright
def base(t, eye, tgt, **k): S = lib_base(t, eye, tgt, **k); S['eye'] = np.asarray(eye, float); return S         # the camera is carried by nobody: no hand-held sway
def xp(n, v): import shots; return v/shots.EX.get(n, 1.)
# ---- bodies
CH = dict(Arm=('upperarm01', 'lowerarm01', 'wrist'), Leg=('upperleg01', 'lowerleg01', 'foot'))
def tors(hu, R, a, twist=0., side=0., keep=False):
    """bend the spine: a = angles for LowerBack, Spine, Spine1, shoulders, Neck, Neck1, Head"""
    for j, x in zip(('LowerBack', 'Spine', 'Spine1', 'LeftShoulder', 'RightShoulder', 'Neck', 'Neck1', 'Head'), (a[0], a[1], a[2], a[3], a[3], a[4], a[5], a[6])): Q = hu.rot((0, 1, 0), twist)@hu.rot((0, 0, 1), side)@hu.rot((1, 0, 0), x); R[hu.J[j]] = Q
    return R
def ik(hu, R, root, s, limb_, tgt, pole, base=None, end=None):
    """two-bone reach: s = 'Left'/'Right', limb_ = 'Arm'/'Leg'; pole = where the elbow or knee points"""
    x = '.L' if s == 'Left' else '.R'; a, b, c = [n+x for n in CH[limb_]]; B = hu.bones(R, root); S = hu.joint(B, a); la = np.linalg.norm(hu.head[hu.ix[b]]-hu.head[hu.ix[a]]); lb = np.linalg.norm(hu.head[hu.ix[c]]-hu.head[hu.ix[b]]); d = np.asarray(tgt, float)-S; L = np.linalg.norm(d); d /= L; L = min(max(L, abs(la-lb)+.02), (la+lb)*.998); p = np.asarray(pole, float); p = p-d*(p@d); p /= np.linalg.norm(p)+1e-9
    q = (la*la-lb*lb+L*L)/(2*L); h = sqrt(max(la*la-q*q, 0)); e = d*q+p*h; j1, j2, j3 = (s+'Arm', s+'ForeArm', s+'Hand') if limb_ == 'Arm' else (s+'UpLeg', s+'Leg', s+'Foot'); hu.aim(R, j1, e, base); hu.aim(R, j2, d*L-e, base)
    if end is not None: hu.aim(R, j3, end, base)
    elif limb_ == 'Arm': R[hu.J[j3]] = R[hu.J[j2]]
    return S+e
STAFF = np.array([-.46, 1.15, .27])                                                  # where his right hand holds the brush, in my walking frame
HEFT = (244.95, 251.75, 259.2)                                                       # I hitch him higher on my back
def heft(t):
    """(how deep I dip, how far he flies up)"""
    q = p = 0.
    for h in HEFT:
        a = t-h
        if -.45 < a < 1.6: q += -.55*exp(-((a+.13)/.13)**2)+1.*exp(-((a-.10)/.12)**2)-.25*exp(-((a-.42)/.16)**2); p += -.35*exp(-((a+.05)/.13)**2)+1.*exp(-((a-.24)/.14)**2)-.40*exp(-((a-.58)/.15)**2)+.12*exp(-((a-.92)/.2)**2)
    return q, p
WRITE = {'1': -6, '2': 24, '3': 32, '4': 38, '5': 42}
def write_hold(hu, Q, root, P, ax=(.02, 1, .035), d=(.42, .10, .90)):
    """the hold of a calligrapher: the upright shaft stands between the tip of the thumb and the tips of index and middle finger, the other two behind it, the palm hollow, the wrist level. P: the point of the shaft between the finger tips"""
    import fix_d; k = -np.asarray(ax, float); w = np.asarray(P, float)-.15*fix_d.U(d); q = lambda B, n: hu.joint(B, n+'.R', True)
    for _ in range(8): fix_d.arm(hu, Q, "Right", w, (-1., -.55, -.15), d, k, hu.bones(Q, root)); B = hu.bones(Q, root, finger=WRITE); w = w+P-(q(B, 'finger1-3')*.5+(q(B, 'finger2-3')+q(B, 'finger3-3'))*.25)
def brushmesh(L=1.42):
    """a big writing brush: full hair drawn out to a point, horn ferrule, bamboo shaft with its knots, flat end and a loop of cord"""
    v = [(.0008, 0), (.010, .035), (.030, .095), (.056, .175), (.072, .250), (.074, .300), (.062, .365), (.040, .415), (.034, .420), (.036, .432), (.030, .480), (.0180, .505)]
    for y in np.arange(.70, L-.1, .26): v += [(.0155, y-.014), (.0178, y), (.0155, y+.014)]
    v += [(.0158, L-.035), (.0205, L-.030), (.0205, L), (.0008, L+.001)]; a = np.linspace(0, 2*pi, 26); lp = m.tube(np.stack([.030*np.sin(a), L+.055-.055*np.cos(a), 0*a], -1), .0028, 6); return m.cat([m.revolve(v, 22), lp])
def carry2(hu, t, rate=.72, staff=1., talk=0.):
    """me bent under him, my hands under his knees, his right hand on the brush: (bones me, bones him, metres walked)"""
    R, h, d = hu.walk(t, up=.25, rate=rate); c = t*30*rate/38*2*pi; W = lambda lag, n=1: sin(n*(c-lag*2*pi*.568)); sw = W(0); hf, hp = heft(t); load = .014*cos(2*c)
    root = np.array([.022*W(.05), h-.035+load+.030*hf, 0]); tors(hu, R, (17-5*hf, 25-5*hf, 32-5*hf, 32-5*hf, 29, 23, 15+2.5*W(.2, 2)), twist=3.5*W(.03), side=-2.2*W(.05)); H = R[hu.J['Hips']] = hu.rot((0, 1, 0), 5*sw)@hu.rot((0, 0, 1), 2.*sw)@hu.rot((1, 0, 0), 10); alive(hu, R, .5, .9, 0., .4); R[hu.J['Hips']] = H
    R[hu.J['Head']] = hu.rot((0, 0, 1), -9)@R[hu.J['Head']]; R[hu.J['Neck1']] = hu.rot((0, 0, 1), -6)@R[hu.J['Neck1']]
    A0 = hu.bones(R, root); bk = hu.joint(A0, 'spine04'); Q = hu.rest(); r2 = bk+np.array([-.03+.012*W(.16), .062+.007*W(.18, 2)+.062*hp, -.225-.012*hp]); tors(hu, Q, (30, 35+1.5*W(.2, 2), 38+2*W(.24, 2)-5*hp, 38, 44, 46, 50), twist=3*W(.12), side=-2.4*W(.16)); Q[hu.J['Hips']] = hu.rot((0, 1, 0), 3*W(.1))@hu.rot((1, 0, 0), 14)
    for j, k, l in (('Neck', .4, .22), ('Neck1', .75, .28), ('Head', 1., .36)): Q[hu.J[j]] = hu.rot((0, 0, 1), 34*k+3.5*k*W(l))@hu.rot((0, 1, 0), -22*k+3*k*W(l+.1))@hu.rot((1, 0, 0), k*(4.5*W(l, 2)-9*hp+5*talk*sin(t*7.4)*sin(t*2.1)))@Q[hu.J[j]]
    for s, x in LR:
        l = .20+.05*x; hu.aim(Q, s+'UpLeg', (.40*x, -.30+.05*hp, .86)); hu.aim(Q, s+'Leg', (.03*x+.04*W(l), -1, -.10+.12*W(l+.05*x, 2)+.18*hp)); Q[hu.J[s+'Foot']] = hu.rot((1, 0, 0), 34+7*W(l+.2, 2)); Q[hu.J[s+'ToeBase']] = hu.rot((1, 0, 0), 36+9*W(l+.25, 2))
    P0 = hu.bones(Q, r2)
    for s, x in LR:
        n = '.L' if x > 0 else '.R'; sh = hu.joint(A0, 'shoulder01'+n); B1 = Q[hu.J['Spine1']]
        if staff and x < 0: write_hold(hu, Q, r2, STAFF+[0, .010*W(.3, 2), 0])
        else: ik(hu, Q, r2, s, 'Arm', sh+np.array([-.035*x+.020*W(.35), -.23+.03*hp, .30+.028*W(.38, 2)]), (.9*x, .25, .1), B1, end=(-.25*x+.18*W(.5), -1, .10+.30*W(.52, 2)))
        k = hu.joint(P0, 'lowerleg01'+n); ik(hu, R, root, s, 'Arm', k+np.array([.015*x, -.075, -.055]), (.75*x, -.5, -.9), R[hu.J['Spine1']], end=(-.55*x, .10, .75))
    return hu.bones(R, root, finger={'1': 8, '2': 22, '3': 24, '4': 24, '5': 24}), hu.bones(Q, r2, lid=4, finger=WRITE if staff else {'1': 14, '2': 30, '3': 34, '4': 34, '5': 34}), d
def kneel2(hu, tL, tR, bend=20, head=26, hip=(0, .47, 0), pole=(.9, -.6, -.2), fing=(10, 16, 18, 18, 18), turn=0., endL=None, endR=None):
    """on both knees, both hands at given points (own frame, facing +z)"""
    R = hu.rest(); root = np.array(hip, float); tors(hu, R, (bend*.4, bend*.8, bend, bend, bend+head*.4, bend+head*.7, bend+head), twist=turn*.5); R[hu.J['Head']] = hu.rot((0, 1, 0), turn)@hu.rot((1, 0, 0), bend+head); R[hu.J['Hips']] = hu.rot((1, 0, 0), bend*.3); alive(hu, R, .8, 1.2, 0., 1.); R[hu.J['Hips']] = hu.rot((1, 0, 0), bend*.3)
    for s, x in LR: hu.aim(R, s+'UpLeg', (.16*x, -.86, .52)); hu.aim(R, s+'Leg', (-.03*x, -.10, -1)); R[hu.J[s+'Foot']] = hu.rot((1, 0, 0), 78); R[hu.J[s+'ToeBase']] = hu.rot((1, 0, 0), 60)
    for (s, x), g, e in zip(LR, (tL, tR), (endL, endR)): ik(hu, R, root, s, 'Arm', g, (pole[0]*x, pole[1], pole[2]), R[hu.J['Spine1']], end=e)
    return hu.bones(R, root, finger=dict(zip('12345', fing)))
def lying2(hu, k, head=0., lid=-4, to=(-.36, 1.24, .58), t=0.):
    """on his back; the right hand goes up, open and empty"""
    R = hu.rest(); root = np.array([0, .95, 0]); limb(hu, R, 'Left', 1, (.40, -1, -.06), (.22, -1, .06), (.1, -1, .06), (.10, -1, 0), (.07, -1, -.03), 40); limb(hu, R, 'Right', -1, (.4, -1, -.05), (.3, -1, .1), (.2, -1, .1), (.13, -1, .02), (.10, -1, -.04), 40)
    for s, x, p in (('Left', 1, 34), ('Right', -1, 46)): R[hu.J[s+'Foot']] = hu.rot((0, 1, 0), p*x)@hu.rot((1, 0, 0), 30); R[hu.J[s+'ToeBase']] = hu.rot((0, 1, 0), p*x)@hu.rot((1, 0, 0), 36)           # the feet fall outwards
    a = np.array([-.42, .92, .04]); g = lerp(a, to, k)+np.array([-.10, .05, .06])*sin(pi*min(max(k, 0), 1)); alive(hu, R, .35, 1.3, .3, 2.); ik(hu, R, root, 'Right', 'Arm', g, (-.7, -.6, .1), end=lerp((-.1, -1, .1), (.12, .22, 1.), k)); R[hu.J['Head']] = hu.rot((0, 1, 0), head)@hu.rot((1, 0, 0), 6); R[hu.J['Neck1']] = hu.rot((0, 1, 0), head*.6)
    return hu.bones(R, root, lid=lid, finger={'1': 6, '2': 9+5*(1-k), '3': 11+6*(1-k), '4': 14+6*(1-k), '5': 16+6*(1-k)})
# ---- meshes made here, once per engine
def lib_(e, hu):
    if 'e_me' in e.mesh: return
    V, z, wi, ww = hu.V, hu.z, hu.z['wi'], hu.z['ww']; Fb = z['f_body']
    def nrm(F, v): fn = np.cross(v[F[:, 1]]-v[F[:, 0]], v[F[:, 2]]-v[F[:, 0]]); N = np.zeros_like(v); [np.add.at(N, F[:, i], fn) for i in range(3)]; return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-9)
    def cut(P, F): u, inv = np.unique(F, return_inverse=True); return P[u], inv.reshape(-1, 3), wi[u], ww[u]
    def cat_(ps): o = np.cumsum([0]+[len(p[0]) for p in ps]); return np.concatenate([p[0] for p in ps]), np.concatenate([p[1]+k for p, k in zip(ps, o)]), np.concatenate([p[2] for p in ps]), np.concatenate([p[3] for p in ps])
    # me without the pack: he is where the pack was
    Ft, Fs, Fh = z['f_tights'], z['f_skirt'], z['f_hair']; r = V*[1, 0, 1]; k = np.clip((1.02-V[:, 1])/.6, 0, 1)[:, None]; coat = V+nrm(Ft, V)*np.where(V[:, 1:2] > .75, .045, .02); sk = V+nrm(Fs, V)*.05+r*k*.25; Fs2 = Fs[V[Fs].mean(1)[:, 1] > .48]
    v, f, i, w = cat_([cut(V, np.concatenate([Fb, z['f_eyes']])), cut(coat, Ft), cut(sk, Fs2), cut(V+nrm(Fh, V)*.035, Fh)]); e.add_mesh('e_me', v, f, i, w, beads=160000)
    # his head for the close view: skin, hair combed up to the bun, eyes with an iris
    sub = lambda q, n: q if n == 0 else sub(hu.subdiv(*q), n-1); cb = V[Fb].mean(1); hl = np.where(cb[:, 2] > .055, 1.700+.25*np.abs(cb[:, 0]), np.where(cb[:, 2] > .0, 1.645, 1.575)); hm = (cb[:, 1] > hl) & ((np.abs(cb[:, 0]) < .074) | (cb[:, 1] > 1.675)) & (np.abs(cb[:, 0]) < .12)
    v, f, i, w = sub(cut(V, Fb[cb[:, 1] > 1.40]), 2); e.add_mesh('e_face', v, f, i, w, beads=200000, seed=5)
    v, f, i, w = sub(cut(V, Fb[(cb[:, 1] > 1.50)]), 2); n_ = nrm(f, v); c = v[f].mean(1); ax = np.abs(c[:, 0]); lim = np.where(c[:, 2] > .02, 1.712-.55*np.clip(ax-.045, 0, 1)-1.2*np.clip(.085-c[:, 2], 0, 1)*(ax > .05), 1.598); lim = np.where((c[:, 2] <= .045) & (c[:, 2] > -.005), 1.655, lim); lim = lim+.0035*np.sin(c[:, 0]*900)*np.sin(c[:, 2]*700); keep = (c[:, 1] > lim) & (ax < .083); u_, iv = np.unique(f[keep], return_inverse=True); v, i, w, n_, f = v[u_], i[u_], w[u_], n_[u_], iv.reshape(-1, 3)
    top = np.array([0, V[Fb].reshape(-1, 3)[:, 1].max()+.012, -.03]); d = v-top; az = np.arctan2(d[:, 0], d[:, 2]); q = np.random.default_rng(3); rd = sum(a*np.sin(az*n+p+d[:, 1]*u) for a, n, p, u in ((1., 61, 0, 14), (.8, 97, 1.3, -20), (.6, 149, 2.1, 25), (.5, 37, .4, -9))); v = v+n_*(.0030+.0013*rd[:, None])
    a, b = np.meshgrid(np.linspace(0, 2*np.pi, 73), np.linspace(.02, np.pi-.02, 40), indexing='ij'); rr = 1+.05*np.sin(a*17+b*7)+.03*np.sin(a*29-b*9); bun = np.stack([np.sin(b)*np.cos(a)*.040*rr, np.cos(b)*.036*rr, np.sin(b)*np.sin(a)*.040*rr], -1).reshape(-1, 3)+[0, top[1]+.014, -.030]; I = np.arange(73*40).reshape(73, 40); fb = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); hb = np.uint8([hu.ix['head'], 0, 0, 0]); rig = lambda v, f: (np.asarray(v, float), np.asarray(f), np.tile(hb, (len(v), 1)), np.tile(np.float32([1, 0, 0, 0]), (len(v), 1)))
    e.add_mesh('e_hair', *cat_([(v, f, i, w), rig(bun, fb)]), beads=60000, seed=6)
    v, f, i, w = sub(cut(V, z['f_eyes']), 2); c = np.where(v[:, :1] > 0, 1, -1)*np.array([hu.head[hu.ix['eye.L']]]); c[:, 1:] = hu.head[hu.ix['eye.L']][1:]; L = v[v[:, 0] > 0]; c0 = (L.min(0)+L.max(0))/2; cc = np.where(v[:, :1] > 0, 1, -1)*c0[None]; cc[:, 1:] = c0[1:]; d = v-cc; an = np.degrees(np.arccos(np.clip(d[:, 2]/np.linalg.norm(d, axis=1), -1, 1))); fa = an[f].mean(1); e.add_mesh('e_white', v, f[fa > 27], i, w, beads=2000); e.add_mesh('e_iris', v+.0002*d/np.linalg.norm(d, axis=1, keepdims=True), f[fa <= 29], i, w, beads=2000)
    arm = np.isin(wi[:, 0], [k for k, n in enumerate(hu.names) if n.startswith('lowerarm') or n.startswith('wrist') or n.startswith('upperarm02')])[:, None]; k = np.clip((1.05-V[:, 1])/1.0, 0, 1)[:, None]; v, f, i, w = sub(cat_([cut(V+nrm(Ft, V)*np.where(arm, .05, .022), Ft), cut(V+nrm(Fs, V)*.03+r*k*.20, Fs[V[Fs].mean(1)[:, 1] > .14])]), 1); e.add_mesh('e_gown', v, f, i, w, beads=160000, seed=7)
    # brows and lashes: thin dark strips laid on the skin
    P = []; fv, ff_, fi, fw = sub(cut(V, Fb[(cb[:, 1] > 1.60) & (cb[:, 1] < 1.70) & (cb[:, 2] > .05)]), 2); on = lambda x, y: int(np.argmin((fv[:, 0]-x)**2+(fv[:, 1]-y)**2+(fv[:, 2] < .07)*1.))
    for s in (1, -1):
        for h in range(120): g = q.random(4); u = h/120; x = s*(.011+.043*u); y = BROW[0]+BROW[1]*sin(u*2.5)+.0044*(g[0]-.5)*(1-.7*u); L = .0075*(.7+.5*g[1]); d = np.array([s*(.55+.45*u), .75-1.25*u+.25*(g[2]-.5)]); d = d/np.hypot(*d)*L; k0, k1, k2 = on(x, y), on(x+d[0]*.5, y+d[1]*.5), on(x+d[0], y+d[1]); A = np.array([[x, y, fv[k0, 2]+.0002], [x+d[0]*.5, y+d[1]*.5, fv[k1, 2]+.0009], [x+d[0], y+d[1], fv[k2, 2]+.0005]]); vv, ff = m.tube(A, np.array([.00034, .0003, .0001]), 3); P.append((vv, ff, np.tile(fi[k0], (len(vv), 1)), np.tile(fw[k0], (len(vv), 1))))
    e.add_mesh('e_brow', *cat_(P), beads=500)
    e.add_mesh('e_spear', *spear(), beads=60000); 
BROW = [1.6640, .0060]
SPB = .38
def spear():
    """tip down at the origin, 1 long: a leaf blade with a ridge, a collar, a shaft"""
    y = np.linspace(0, 1, 40); w = .052*np.sin(np.pi*np.clip(y, 0, 1)**1.12)**.9+.004*y; n = 40; V = []; F = []
    for sd in (1, -1):
        for q, z in ((0, .0125), (.5, .0095), (1, 0.)): V.append(np.c_[sd*w*q, y*SPB, z*np.sin(np.pi*np.clip(y*.96+.02, 0, 1))**.5]); V.append(np.c_[sd*w*q, y*SPB, -z*np.sin(np.pi*np.clip(y*.96+.02, 0, 1))**.5])
    V = np.concatenate(V); k = lambda i: np.arange(n-1)+i*n
    for o in (0, 6):
        for f in (0, 1):
            for c in (0, 2): A, B = k(o+c+f), k(o+c+2+f); F += [np.c_[A, A+1, B+1], np.c_[A, B+1, B]]
    return m.cat([(V, np.concatenate(F)), m.tube(np.stack([np.zeros(14), np.linspace(SPB-.01, 1, 14), np.zeros(14)], -1), .0080, 8), m.tube(np.stack([np.zeros(6), np.linspace(SPB-.015, SPB+.035, 6), np.zeros(6)], -1), .0145, 10)])
def tip_down(hu, side, s, wrist, yaw=0., pitch=0., roll=0., curl=None):
    """one giant hand hanging fingers down, its back towards the camera (+z); side=-1 mirrors it"""
    Q = hu.bones(hu.rest(), hu.head[0], finger=curl); h = lambda n: hu.head[hu.ix[n]]; f = h('finger3-3.L')-h('wrist.L'); f /= np.linalg.norm(f); a = h('finger2-1.L')-h('finger5-1.L'); a -= f*(a@f); a /= np.linalg.norm(a); n = np.cross(a, f); n = n if n[1] > 0 else -n
    F = np.stack([a, f, n]); G = np.stack([np.array([1., 0, 0]), np.array([0, -1., 0]), np.array([0, 0, 1.])]); A = np.eye(4); A[:3, :3] = G.T@F; return Q, m.M(wrist, yaw, 1., rx=pitch, rz=roll)@np.diag([side*s, s, s, 1.])@A@m.M(-h('wrist.L'))
# ================= shots =================
def seg(a, b, name='rope', r=1., mat=8):
    """a straight length of rope between two points"""
    a, b = np.asarray(a, float), np.asarray(b, float); y = a-b; q = y/np.linalg.norm(y); x = np.cross(q, [0, 0, 1.] if abs(q[2]) < .9 else [1., 0, 0]); x /= np.linalg.norm(x); W = np.eye(4, dtype=np.float32); W[:3, 0], W[:3, 1], W[:3, 2], W[:3, 3] = x*r, y, np.cross(x, q)*r, a; return (name, W, mat, -1, ())
def bmp(a, up=.16, dn=.5): return 0. if a <= 0 else sm(0, up, a)*exp(-max(a-up, 0)/dn*2.2)
# ---- s31 the wind goes through the crowd from left to right; each one breaks into spray when it reaches him
GRP = (5, 6, 7, 9, 10, 11, 12, 14)
C8 = []
def crowd8(hu):
    from shots import crowd
    if not C8: C8.extend(crowd(hu, 208.6, 92, v=.5, rate=1.25)[1])
    return C8
def s31(e, hu, t):
    from shots import crowd, ringforest, firelight, FIREW, star
    lib_(e, hu); q, C = crowd(hu, t, 92, v=.5, rate=1.25); rn = sm(204.75, 206.95, t); fi = .16+.84*sm(204.65, 206.8, t); fl = 1-sm(208.9, 211.3, t); w = sm(207.3, 208.5, t); eye = spline(t, (204.55, (-7.5, 1.35, 8.8)), (208.1, (-5.6, 1.45, 9.4)), (211.4, (-3.4, 2.0, 11.)), (215.18, (-1.6, 3.6, 13.5))); tgt = spline(t, (204.55, (.6, 1.6, 0)), (208.1, (1.4, 1.8, 0)), (211.4, (1.2, 2.6, -2)), (213.4, (.6, 7.2, -10)), (215.18, (.2, 8.6, -14)))
    I = []; bd = {**BEAD}; tn = {**TINT}; bu = {}; hd = []
    for g, mt in enumerate(GRP):
        t0 = 207.92+.27*g; b = t-t0; tn[mt] = TINT[5]; bd[mt] = (52000 if b < 0 else 34000, .0019+.0019*sm(0, .22, b), 1.35*(1+.8*bmp(b, .10, .35))*(1-.70*sm(.35, .8, b))*(1-sm(.7, 1.35, b)), .2); bu[mt] = (max(b, 0)*1.15, .30, .28, 0)
        if b > .34: hd.append(mt)
    x8 = np.array([M[0, 3]-.45*M[2, 3] for _, M, *_ in crowd8(hu)])+1.6*np.sin(np.arange(92)*2.4); rk = np.argsort(np.argsort(x8))
    for i, (a, M, c, d, z) in enumerate(C):
        g = int(rk[i]*8//92)
        if t < 207.92+.27*g+1.4: I.append(('fox' if i == 6 else a, M, GRP[g], d, z))
    T0 = m.M((0, 0, -17.), 0); K = kneel2(hu, (-.05, .78, .5), (.05, .78, .35), bend=4); Y, wr = hanging(hu, t); n = len(q); on = sm(212.0, 212.5, t); hp = np.array([0, 14.1, -15.6]); up = True
    F = [(a, M, c, d, z) for a, M, c, d, z in ringforest(4, 14) if not (abs(M[0, 3]) < 6.5 and -27 < M[2, 3] < 0)]
    if up: F += [('tower', T0, 8, -1, ()), ('e_me', m.M((0, 13.11, -15.85), 0), 3, n, ()), ('you', m.M((0, 12.4, -12.8), .5+.1*sin(t))@m.M(-wr), 4, n+1, ()), seg((0, 13, -12.8), (0, 12.4, -12.8))]; q = q+[K, Y]
    L = [firelight(t, 17*fl**1.5*fi**1.3+.2), moon((.25, -.45, -.8), (.035+.03*(1-fl))*(.10+.90*rn)), moon((-.1, -.3, .95), (.05+.04*(1-fl))*(.10+.90*rn))]
    if on > 0: L.append(dict(type='spot', pos=hp+[0, .1, .5], dir=(0, -1, .62), ang=24, col=WARM, pow=150*on, soft=.5, shadow=0))
    fr = []                                                                            # the same wind leans on the fire and puts it out: only embers stay
    for k, (x, z, s, hh) in enumerate(((0, 0, .62, 1.), (.55, .25, .42, .62), (-.5, .3, .40, .70), (.2, -.5, .45, .8), (-.25, -.35, .4, .55))):
        f = max(1-sm(208.7+.22*k, 210.6+.15*k, t), 0)*(.75+.25*sin(t*(7+k)+k*2))*(fi if k == 0 else sm(204.9+.25*k, 206.4+.2*k, t)); 
        if f > .02: fr.append(dict(pos=(x+.9*w*(1-f), .08, z), size=(s*(.5+.5*f), 3.2*hh*f*(.85+.35*hit(t)), 3.0*f), n=int(80000*f)+10, int=.036*(.35+.65*f)*(.8+.5*hit(t)), rad=.010, col=(1., .46, .18)))
    P = []; r = np.random.default_rng(7); a = r.random((420, 5)); an = a[:, 0]*6.283; rr = np.sqrt(a[:, 1])*1.15; g = max(sm(208.0, 210.2, t)*(1-.75*sm(211.8, 215., t)), .5*(1-sm(205., 206.6, t))); X = np.stack([rr*np.cos(an), .03+.05*a[:, 2], rr*np.sin(an)], -1); gl = (.35+.65*np.abs(np.sin(t*(1.2+2*a[:, 3])+a[:, 4]*9)))*g*(1.1-rr*.7); P.append(np.c_[X, X+[0, 1e-3, 0], .010+.014*a[:, 2], np.outer(gl, [1.6, .42, .10])*lerp(5, .8, sm(210.4, 212.6, t))])
    a = r.random((260, 6)); T0s = 208.3+a[:, 0]*2.9; b = t-T0s; ok = (b > 0) & (b < 1.5+a[:, 1]); b = b[ok]; a = a[ok]; X = np.stack([(a[:, 2]-.5)*1.4+b*(2.4+3.4*a[:, 3])+.25*np.sin(b*6+a[:, 4]*9), .5+1.1*a[:, 5]+b*(1.4*a[:, 1]+.3)+.2*np.sin(b*5+a[:, 3]*9), (a[:, 4]-.5)*1.4-b*.5], -1); f = np.exp(-b*1.6)*np.minimum(b*8, 1); P.append(np.c_[X, X+np.array([.16, .02, 0])*(.5+a[:, :1]), .009+.006*a[:, 1], np.outer(f, [1.6, .55, .16])*lerp(6, 2.4, sm(210.4, 212.4, t))])
    S = base(t, eye, tgt, fov=50, focus=np.linalg.norm(eye-[0, 1, 5]), apr=.004*(1-.8*sm(210, 212, t)), rdir=lerp((.06, -1, .04), (1.1, -.85, -.1), w*(1-.75*sm(211., 213.5, t))), ra=((0, 0, -4), 34.), rb=((0, 0, 0), 11.) if t < 210.6 else ((0, 13, -14), 4.), lights=L, inst=F+I, poses=q, warp=(FIREW, dict(FF=(0, 0, 2.6*fl+.01))), drops=rain(eye, tgt, ((0, 11, -3), (25, 11, 25)), nn=int(700000*rn**1.4), nf=int(2300000*rn**1.4), v=8.5+5*w), beads=bd, tint=tn, burst=bu, wind=(6.8, 1.0, -.6, .30), fire=fr, splash=((int(800000*rn), .0034, .34, 1.7), (int(1300000*rn) if t < 209 else 250000, .0020, .28, 1.6)), ripple=(1., 1., 0, float(max(rn, 1e-4)) if rn < 1 else 0.), pts=[(np.concatenate(P), 0)], expo=xp('s31', lerp(.24, .72, sm(209.6, 212.6, t))))
    if hd: S['hide'] = S['norain'] = S['noshadow'] = tuple(hd)
    return S
SCENE['s31'] = s31
def f31(S, e, hu, t): S['inst'] = [x for x in S['inst']]; return S
# ---- s32 the rope goes out one hand after the other
STEP = 216.30+.4475*np.arange(7)
def s32(e, hu, t):
    from shots import TREE, reddrop
    lib_(e, hu); f = lambda a: 0 if a <= 0 else 1-exp(-a*11)*(cos(13*a)+.7*sin(13*a)); j = [f(t-x) for x in STEP]; y = 12.55-.40*sum(j)+.07*bmp(t-215.75, .25, .5); i = int(np.searchsorted(STEP, t, 'right')); u = min((t-STEP[i-1])/.4475, 1) if i else 0.
    B, w = hanging(hu, t); sw = .035*sin(t*2.1)+.025*sum(exp(-(t-x)*1.6)*sin((t-x)*5.2)*(1 if k % 2 else -1) for k, x in enumerate(STEP) if t > x); ry = .55+.5*sin((t-215)*.62)+.10*sum(j)*.5; W = m.M((0, y, 4.2), ry, rz=sw, rx=.4*sw)@m.M(-w)
    kick = sum(exp(-(t-x)*6)*sin(min((t-x)*9, pi)) for x in STEP if t > x); front, back = np.array([0, .80, .60]), np.array([0, .74, .20]); e1 = sm(0, 1, u); act = (i-1) % 2 if i else 0                                      # the holding hand is drawn out, the other one reaches back over it
    hA = lerp(back, front, e1*.95) if i else back+[0, 0, .02]; hB = lerp(front, back, sm(.15, .95, u))+np.array([0, .13*sin(pi*u), 0]) if i else front*[1, 1, .75]; L_, R_ = (hA, hB) if act == 0 else (hB, hA); L_ = L_+[.025, 0, 0]; R_ = R_+[-.025, 0, 0]
    K = kneel2(hu, L_, R_, bend=-7+7*kick, head=30-6*kick, hip=(0, .46-.012*kick, -.02+.03*kick), pole=(.8, -.7, -.1), fing=(16, 34, 38, 38, 38), endL=(.0, .1, 1), endR=(.0, .1, 1)); KW = m.M((0, 13.11, 1.12), 0); G = lambda p: (KW@np.r_[p, 1])[:3]
    c = (W@np.array([0, 1.05, 0, 1]))[:3]; hd = G(hu.joint(K, 'head')); L = dict(type='spot', pos=hd+[0, .12, .22], dir=c-hd, ang=15, col=WARM, pow=30, soft=.5, shadow=1, near=.45); eye = spline(t, (215.18, (6.6, 12.9, 6.9)), (217.2, (7.0, 12.0, 8.0)), (219.6, (7.2, 10.5, 9.3))); tgt = spline(t, (215.18, (0, 12.75, 2.5)), (217.2, (0, 11.5, 2.75)), (219.6, (0, 10.5, 3.1))); ft = (W@np.array([0, .03, .1, 1]))[:3]
    I = [('tower', m.M(), 8, -1, ()), ('you', W, 4, 0, ()), ('e_me', KW, 3, 1, ()), seg(G(front+[0, .0, .06]), (0, 13.02, 4.2)), seg((0, 13.02, 4.2), (0, y, 4.2)), seg(G(front+[0, 0, .06]), G(back)), seg(G(back), G((.05, .05, .10)))]
    return base(t, eye, tgt, fov=38+13*sm(216, 219.6, t), focus=np.linalg.norm(eye-c), apr=.003, rdir=(.03, -1, 0), ra=((0, 0, 0), 30.), rb=((0, 11.6, 3.), 3.3), lights=[L, moon((-.50, -.36, -.75), .13), moon((.1, -.3, .95), .05), dict(type='point', pos=c+[1.3, .7, 1.7], col=(1., .86, .72), pow=1.0, soft=.6), dict(type='point', pos=hd+[1.1, .5, 1.3], col=(.7, .82, 1.), pow=1.5, soft=.6)], inst=TREE()+I, poses=[B, K], drops=[(eye+(tgt-eye)*.45, (6.5, 5.5, 6.5), 130000, .0014, 8.5), ((0, 9, -4), (22, 9, 16), 1400000, .0021, 8.5)], dcol=(.15,)*3, beads={**BEAD, 4: (200000, .0014, 4.2, .25), 3: (160000, .0012, 2., .25), 8: (90000, .0024, .8, .1)}, tint={**TINT, 4: RED}, splash=((900000, .0034, .34, 1.7), (500000, .0011, .24, 1.2)), haze=(.010, 60, .02), pts=[(np.array(reddrop(t, 215.3, ft, 1.1)).reshape(-1, 10), 0)], rings=[(ft[0], ft[2], (t-215.6) % 1.1, 1.5)], expo=xp('s32', 1.5))
SCENE['s32'] = s32
# ---- s33 a line of light along a face; the rain above the mouth bends when he breathes
KID = {}
def tweak(hu, B, name, tr=(0, 0, 0), rx=0.):
    """move one face bone and everything that hangs on it"""
    if name not in KID: i0 = hu.ix[name]; KID[name] = [i for i in range(len(hu.par)) if any(a == i0 for a in anc(hu, i))]
    i = hu.ix[name]; h = B[i, :, :3]@hu.head[i]+B[i, :, 3]; Q = B[i, :, :3]; R = Q@hu.rot((1, 0, 0), rx)@Q.T
    for k in KID[name]: B[k, :, 3] = R@(B[k, :, 3]-h)+h+Q@np.asarray(tr, float); B[k, :, :3] = R@B[k, :, :3]
def anc(hu, i):
    while i >= 0: yield i; i = hu.par[i]
MO33 = (-0.0089, 0.3046, -0.1897)                                                       # his mouth at rest
def puffs(t): 
    """two short, one long: (strength, age since the start of this one)"""
    o = a = 0.
    for b, l in ((219.72, .46), (220.31, .46), (221.0, .95)):
        x = (t-b)/l
        if x > 0: o = max(o, sm(0, .22, x)*(1-sm(.55, 1.25, x))); a = x
    return o, a
BRE2 = '''uniform vec4 BM;uniform vec4 BD2;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){vec3 d=p-BM.xyz;float h=dot(d,BD2.xyz);vec3 l=d-BD2.xyz*h;float R=.020+.33*max(h,0.);float q=length(l)/R;float k=smoothstep(-.01,.02,h)*(1.-smoothstep(BM.w*.75,BM.w,h))*BD2.w;if(q<2.2){float nq=1.+(q/2.2)*1.2;float w=k*smoothstep(2.2,1.2,q);vec3 o=l/max(length(l),1e-4);p+=o*(nq-q)*R*w;s=mix(s,normalize(o*(.75-.45*min(q,1.6)*.5)+vec3(0,-.75+.75*exp(-h*7.),0))*length(s),.9*w);c*=1.+2.6*w*exp(-abs(q-1.)*1.4);}}'''
def s33(e, hu, t):
    lib_(e, hu); __import__('fix_d').himmesh(e, hu); liegown(e, hu); o, a = puffs(t); inh = sm(219.55, 219.72, t)*(1-sm(219.72, 219.9, t)); op = sm(220.55, 220.74, t); fl_ = .16*exp(-((t-220.36)/.035)**2)+.22*exp(-((t-220.47)/.04)**2); lid = 18-27*max(op-.0, fl_)+1.5*sin(t*9)*(1-op); B = lying(hu, head=-3, lid=lid)
    tweak(hu, B, 'jaw', (0, -.0012*o, 0), 2.6*o); W = LIE(0, .06, 1.45, 0); W[1, 3] += .0045*o-.003*inh; g = lambda n: (W@np.r_[hu.joint(B, n), 1])[:3]; hd = g('head'); mo = (W@np.r_[hu.mouth(B), 1])[:3]; ey = (W@np.r_[B[hu.ix['eye.L'], :, :3]@(hu.head[hu.ix['eye.L']]+[.004, .001, .0130])+B[hu.ix['eye.L'], :, 3], 1])[:3]
    C0 = np.array(MO33); eye = C0+np.array([2.55, .30, .22])+np.array([-.10, .010, -.015])*(t-219.6); tgt = C0+np.array([0, .13, .30]); tau, r = clock(t, (219.4, .34), (222, .34)); lp = 1-.55*o*(t < 220.2)+.10*sin(t*43)*o*(t < 220.2)
    return base(t, eye, tgt, tau=tau, dtau=r/44, fov=29, focus=np.linalg.norm(eye-mo), apr=.0030, nearfade=.45, rdir=(.03, -1, .02), ra=((0, 0, 0), 20.), rb=(tuple(hd+[0, 0, .45]), 1.15), lights=[moon((.80, -.50, -.30), .13), dict(type='spot', pos=mo+[-1.5, 1.5, .55], dir=(1.5, -1.25, -.55), ang=24, col=WARM, pow=1.5*lp, soft=.3), moon((-.10, -.95, .15), .05)], inst=[('e_bare', W, 9, 0, ()), ('d_hair', W, 10, 0, ()), ('e_lie', W, 4, 0, ())], poses=[B], warp=(BRE2, dict(BM=(*map(float, mo+[0, .006, 0]), float(.10+1.05*min(a*1.5, 1.))), BD2=(.0, .975, .22, float(o)))), drops=[((mo[0], .85, mo[2]+.25), (.34, .85, 1.5), 90000, .0011, 5.5), ((-3.2, 1.1, mo[2]+.2), (1.8, 1.4, 3.4), 60000, .0020, 6.)], dcol=(.16,)*3, splash=((300000, .0016, .30, 1.0), (160000, .0008, .22, .8)), beads={9: (90000, .0006, .45, .1), 10: (60000, .0008, .9, .06), 4: (200000, .0009, .75, .14)}, tint={**TINT, 9: (1., .74, .62, .8), 10: (.50, .56, .66, 1.6), 11: (1., 1., 1., .0), 12: (.10, .09, .08, .0), 4: RED33}, gain=34, spec=(.012, 1., 1.5), ripple=(1., .5, .1, 0), haze=(.03, 9, .3), amb=(.006, .008, .012), expo=xp('s33', .62))
SCENE['s33'] = s33
# ---- s34 a ring made of strung water; across from us only a row of pens, and nobody steps in
def cords(t, a=3.1, n=1100):
    o = []; r = np.random.default_rng(2)
    for y in (.55, .95, 1.35):
        for i in range(4):
            c = ((-1, -1), (1, -1), (1, 1), (-1, 1)); p, q = [np.array([c[k % 4][0]*a, y, c[k % 4][1]*a]) for k in (i, i+1)]; u = (np.arange(n//4)+.5)/(n//4); P = p+(q-p)*u[:, None]; P[:, 1] += (-.13-.02*np.sin(t*1.7+i+y*3))*np.sin(u*pi); jt = r.random(n//4); b = np.where(jt > .86, .0075, .0032); f = (.30 if i != 2 else .10); o.append(np.c_[P, P+[0, .006, 0], b, np.tile(np.array([.72, .86, 1.])*f, (n//4, 1))*(.5+jt[:, None])])
            k = 22; f = r.random((k, 3)); T = .9+f[:, 1]; g = (t/T+f[:, 2]*3) % 1*T; ph = np.maximum(g-.35, 0); Q = p+(q-p)*f[:, :1]; Q[:, 1] += -.14*np.sin(f[:, 0]*pi)-4.9*ph**2; ok = Q[:, 1] > .01; Q = Q[ok]; o.append(np.c_[Q, Q+np.c_[Q[:, 0]*0, 9.8*ph[ok]/48+.003, Q[:, 0]*0], np.full(len(Q), .0035), np.full((len(Q), 3), .45)])
    return np.concatenate(o)
def liegown(e, hu):
    """the gown of a man who lies on his back: no longer a bell. It has sunk onto the two legs, hollow between them, spread out on the ground at the sides, wet folds running down to an uneven hem"""
    if 'e_lie' in e.mesh: return
    V, z, wi, ww = hu.V, hu.z, hu.z['wi'], hu.z['ww']; Ft = z['f_tights']; fn = np.cross(V[Ft[:, 1]]-V[Ft[:, 0]], V[Ft[:, 2]]-V[Ft[:, 0]]); N = np.zeros_like(V); [np.add.at(N, Ft[:, i], fn) for i in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9
    arm_ = np.isin(wi[:, 0], [k for k, n in enumerate(hu.names) if n.startswith(('lowerarm', 'wrist', 'upperarm02'))])[:, None]; cl = V+N*np.where(arm_, .05, .022); F = Ft[V[Ft].mean(1)[:, 1] > .92]; u_, iv = np.unique(F, return_inverse=True); v, f, i, w = hu.subdiv(cl[u_], iv.reshape(-1, 3), wi[u_], ww[u_])
    nu, nv = 121, 110; a = np.linspace(-1, 1, nu)[None]; q = np.linspace(0, 1, nv)[:, None]; hem = .13+.030*np.sin(a*5.+1.)+.018*np.sin(a*13.); y = 1.09+(hem-1.09)*q; g = -.088; lx = .105+.075*q; wd = .185+.17*q**.8+.02*np.sin(q*9+a*2); x = a*wd
    H = np.interp(q, (0, .12, .35, .58, .66, .85, 1), (.232, .226, .204, .166, .166, .122, .100)); W0 = np.interp(q, (0, .15, .5, 1), (.115, .100, .088, .080)); b1, b2 = [np.exp(-np.abs((x-s_*lx)/W0)**2.6) for s_ in (-1, 1)]; legs = (b1**4+b2**4+1e-9)**.25; belly = np.clip(1-np.abs(a)**3.2, 0, 1)**.5; k = np.clip(q/.16, 0, 1); k = k*k*(3-2*k); prof = belly*(1-k)+np.maximum(legs, .42*np.exp(-(x/lx)**4)*(1-.35*q))*k
    fold = (.010*np.sin(x*62+3.*np.sin(q*4.)+1.)+.006*np.sin(x*121-5*q+2.)+.007*np.sin((x*.8+y)*38.))*np.clip(q*5, 0, 1)*(.4+.6*(1-prof)); Z = g+.012+H*prof+fold*np.clip((1-np.abs(a))*8, 0, 1); Z = np.maximum(Z, g+.004); S_ = np.stack([x, y*np.ones_like(x), Z], -1).reshape(-1, 3); I = np.arange(nu*nv).reshape(nv, nu); f2 = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
    Fb = z['f_body']; cy = V[Fb].mean(1)[:, 1]; hand = np.isin(wi[:, 0], [k for k, n in enumerate(hu.names) if n.startswith(('wrist', 'finger', 'metacarpal'))]); F3 = Fb[(cy > 1.44) | hand[Fb].all(1) | (cy < .17)]; u3, i3 = np.unique(F3, return_inverse=True); b_ = hu.subdiv(*hu.subdiv(V[u3], i3.reshape(-1, 3), wi[u3], ww[u3])); e.add_mesh('e_bare', *b_[:2], b_[2], b_[3], beads=90000, seed=6)
    hb = np.tile(np.uint8([hu.ix['root'], 0, 0, 0]), (len(S_), 1)); hw = np.tile(np.float32([1, 0, 0, 0]), (len(S_), 1)); e.add_mesh('e_lie', np.concatenate([v, S_]), np.concatenate([f, f2+len(v)]), np.concatenate([i, hb]), np.concatenate([w, hw]), beads=200000, seed=3)
def s34(e, hu, t):
    import fix_d; fix_d.himmesh(e, hu); liegown(e, hu); lib_(e, hu); u = (t-221.76)/7.72; z0 = 0.55
    k = sm(222.7, 224.75, t)**1.15; tr = sm(223.2, 224.6, t)*(1-.75*sm(225.3, 225.8, t)); sag = .20*sm(224.75, 225.22, t)*(1-sm(225.27, 225.62, t)); up = .06*bmp(t-225.30, .26, .7); B = lying2(hu, k-sag, head=-24*sm(222.0, 223.4, t)+8*sm(225.4, 226.6, t), lid=-3, to=(-.36, 1.24, .56+up), t=t) if 0 else None
    to = np.array([-.36, 1.24, .56])+np.array([.006*sin(t*47)+.004*sin(t*71+1), .005*sin(t*53+2), .010*sin(t*41)+.007*sin(t*62)])*tr+[0, 0, up]; B = lying2(hu, k-sag, head=-24*sm(222.0, 223.4, t)+8*sm(225.4, 226.6, t), lid=-3, to=to); W = LIE(.15, .035, z0); wr = (W@np.r_[hu.joint(B, 'wrist.R'), 1])[:3]
    KW = m.M((-.80, 0, z0-1.24+.10), pi/2-.12); Ki = np.linalg.inv(KW); g = lambda q: (Ki@np.r_[q, 1])[:3]; rest = np.array([.20, .60, .33]); near = sm(222.9, 224.2, t); c = sm(224.92, 225.27, t); w1 = np.array([-.86, .02, 0]); hv = lambda x: lerp(rest*[x, 1, 1], g(wr+[-.17, -.20, .07*x]), near*.75)         # my hands hover under his, then close round it
    K = kneel2(hu, lerp(hv(1), g(wr+[-.10, -.03, -.055]), c), lerp(hv(-1), g(wr+[-.105, -.10, .055]), c), bend=15+7*near+3*c-4*bmp(t-225.3, .3, .8), head=22-6*c, hip=(0, .47-.02*near, .0), endL=lerp((.0, -.2, 1), (.25, .45, 1), near), endR=lerp((.0, -.2, 1), (-.25, .45, 1), near), fing=(8, 10+14*c, 12+14*c, 12+16*c, 12+16*c))
    hd = (KW@np.r_[hu.joint(K, 'head'), 1])[:3]; f = wr-hd+[.25, -.25, .1]; eye = spline(t, (221.76, (2.35, 1.75, .75)), (224.9, (2.35, 1.95, 1.75)), (227.0, (1.5, 3.5, 5.2)), (229.48, (.7, 5.2, 7.2))); tgt = spline(t, (221.76, (-.05, .34, -.42)), (224.9, (-.08, .46, -.48)), (227., (0, .5, -.7)), (229.48, (0, .15, -1.0)))
    N = 9; PW_ = []; I = []
    for i in range(N):                                                                 # each leans on a brush as tall as he is; they shift from foot to foot and stay outside
        R, q = hu.mocap('142_05' if i % 2 else '105_14', 150+i*170+(t-221.76)*22*(.8+.05*(i % 4)), 0); r0 = np.array([0, q[1], 0]); gx = -.34-.03*(i % 3); ik(hu, R, r0, 'Right', 'Arm', np.array([gx, 1.22+.06*(i % 3), .30]), (-.8, -.5, -.2), None, end=(.1, .1, 1)); PW_.append(hu.bones(R, r0, finger={'1': 14, '2': 30, '3': 34, '4': 34, '5': 34})); x = -4.0+1.0*i+.16*sin(i*2.6); z = -4.35-.22*(i % 2); M = m.M((x, 0, z), .16*sin(i*1.7), 1.); I += [('they%d' % (1+i % 2), M, 5, 2+i, ()), ('brush', M@m.M((gx, 0, .38), i, 1.12, rx=.03*sin(i)), 8, -1, ())]
    a = sm(222, 229.6, t); ew = m.M((3.6-2.75*a, .035, 1.55-.25*a), .16-.10*a, 1.75); pst = [('box', m.M((x*3.1, .72, z*3.1), 0, (.05, .72, .05)), 8, -1, ()) for x in (-1, 1) for z in (-1, 1)]; L = dict(type='spot', pos=hd+[.1, .14, 0], dir=f, ang=17, col=WARM, pow=.30+.45*c, soft=.4, shadow=1, near=.25)
    return base(t, eye, tgt, fov=44, focus=np.linalg.norm(eye-(wr+[0, -.2, 0])), apr=.004, ra=((0, 0, 0), 28.), rb=((0, .4, -.6), 3.9), lights=[L, dict(type='spot', pos=(0, 11, -.6), dir=(0, -1, .02), ang=17, col=(.80, .90, 1.), pow=30, shadow=1), moon((-.25, -.30, .92), .085), moon((-.5, -.35, -.7), .035)], inst=__import__('shots').ringforest(6, 9.)+pst+I+[('e_lie', W, 4, 0, ()), ('e_bare', W, 9, 0, ()), ('d_hair', W, 14, 0, ()), ('e_me', KW, 3, 1, ()), ('sheet', ew, 0, -1, ()), ('essay', ew, 13, -1, ())], poses=[B, K]+PW_, drops=rain(eye, tgt, ((0, 9, -1), (20, 9, 20)), nn=380000, nf=1700000, r=(.0014, .0020)), dcol=(.22,)*3, splash=((800000, .0030, .32, 1.6), (900000, .0014, .26, 1.1)), pts=[(cords(t), .8)], tint={**TINT, 4: (.50, .066, .052, 1.8), 9: (.95, .92, .92, 1.4), 14: (.10, .11, .14, 2.2), 13: (13., 13., 12.5, 0.), 0: (0, 0, 0, 0), 5: (.9, 1., 1.1, 1.2), 8: (.75, .85, 1., .8)}, beads={**{k: v for k, v in BEAD.items() if k != 13}, 9: (60000, .0008, .8, .2), 14: (40000, .0010, 1.3, .1), 4: (200000, .0009, .62, .14), 3: (160000, .0011, 1.5, .14), 5: (40000, .0020, 2.2, .2), 8: (20000, .0022, .8, .1)}, spec=(.014, .12, .3), ripple=(1.7, 1.3, -.45, 0), expo=xp('s34', 1.9))
SCENE['s34'] = s34
# ---- s35 I call; the ring runs out over the trees, turns to the colour of far lamps, and what falls back is money
CALL = (229.68, 231.36)
def s35(e, hu, t):
    lib_(e, hu); I = forest('e35', 14, (-92, 92, -100, 66), lambda x, z: hypot(x, z-6)-18.5, kinds=(('tall', 4, 6.8, 1.), ('palm', 3, 9., 1.), ('fern', 3, 6., 1.), ('broad', 3, 7., 1.)))
    R, q = hu.mocap('142_05', 300+(t-229)*24, 0); r0 = np.array([0, q[1], 0]); cl = max([bmp(t-c, .16, .9) for c in CALL]); pre = max([exp(-((t-c+.22)/.14)**2) for c in CALL]); hr = sm(234.0, 234.7, t); dn = sm(232.9, 233.7, t)                    # breath in and lean back, call and lean out, listen, then look down at what has come
    tors(hu, R, (3+6*cl-5*pre, 5+9*cl-8*pre, 7+11*cl-10*pre, 7+11*cl-10*pre, 2+8*cl-14*pre+16*hr, 0+6*cl-18*pre+24*hr, -4+3*cl-20*pre+34*hr), twist=14*sm(232.2, 233.0, t)*(1-hr)); alive(hu, R, .8, 1.3, .6, 1.)
    A0 = hu.bones(R, r0); mo = hu.mouth(A0); f = A0[hu.ix['head'], :, :3]@np.array([0, 0, 1.])
    for s, x in LR: ik(hu, R, r0, s, 'Arm', lerp(mo+f*.075+np.array([.075*x, -.055, 0]), np.array([.24*x, .98-.04*hr, .22+.10*hr]), dn), (.9*x, -.5, .1), R[hu.J['Spine1']], end=lerp((-.10*x, .62, .5), (.05*x, -.75, .6), dn))
    K = hu.bones(R, r0, finger={'1': 5, '2': 9, '3': 10, '4': 11, '5': 12}); W = m.M((0, 0, 0), .95); h, d, L = lamp(hu, K, W, 3.2, dn=.12-.5*hr, ang=20)
    eye = spline(t, (229.48, (1.9, 1.75, 4.6)), (230.3, (2.1, 4.6, 7.4)), (231.3, (1.4, 27, 11.)), (232.5, (.3, 55, 25)), (233.5, (.3, 50, 23)), (234.4, (1.8, 15, 9.6)), (235.2, (2.3, 3.6, 6.6)), (236.16, (2.0, 1.9, 5.2))); tgt = spline(t, (229.48, (0, 1.5, 0)), (230.3, (0, 1.7, -.4)), (231.3, (0, 6, -5)), (232.5, (0, 6, -9)), (233.5, (0, 5, -8)), (234.4, (0, 2.2, -1.6)), (235.2, (0, 1.25, -.2)), (236.16, (0, .95, .1)))
    age = [t-c for c in CALL]; rr = [float(np.interp(a, [0, .25, 3.2, 4.2], [2.2, 3.6, 34, 46])) if 0 < a else 0 for a in age]; g = sm(230.7, 232.4, t); back = 0.
    if t > 232.7: back = float(np.interp(t, [232.7, 235.0], [33, 3.5])); rr = [x if x > back else 0. for x in rr]+[back if t < 235. else 0.]
    rr = (rr+[0, 0, 0, 0])[:4]; col = lerp((.42, .48, .52), (.46, .28, .11), g)
    C = []; P = []; r = np.random.default_rng(12); q = r.random((84, 8)); n = 0; rg = []                                                      # each coin rides the returning ring in, then drops round my feet
    for i, x in enumerate(q):
        tl = 234.05+1.95*x[0]**.8; a = t-tl; th = x[1]*6.283; rl = .7+4.2*x[2]**.7; T = 1.15+.5*x[3]
        if a < -T: continue
        if a < 0: u = 1+a/T; rad = 36*(1-u)**1.6+rl; y = .02+21*(1-u)**.8*(1-.15*u)+.0; M4 = m.M((rad*cos(th), y, rad*sin(th)), t*4+x[3]*6, 1.25, rx=t*(5+5*x[4])+x[5]*6, rz=x[6]*3)
        else: bo = .10*abs(sin(min(a*13, pi)))*exp(-a*6); fl = min(a*5, 1); M4 = m.M((rl*cos(th), .02+bo, rl*sin(th)), x[3]*6+.08*sin(t+i), 1.25, rx=(1-fl)*1.2+.05*sin(t*2+i), rz=.04*cos(t*1.7+i)); (a < 1.3) and rg.append((rl*cos(th), rl*sin(th), a, 1.8))
        C.append((('coinf', 'coin')[i % 2], M4, 7, -1, ()))
    w = sm(236.16, 235.0, 0) if 0 else 0; near = 1-sm(4, 26, eye[1]); L2 = dict(type='point', pos=(-1.6, 2.6, -1.4), col=(1., .74, .42), pow=.9*sm(233.9, 234.8, t), soft=.8)
    return base(t, eye, tgt, fov=48, nearfade=lerp(9., .9, near), focus=max(np.linalg.norm(eye-[0, 1, 0]), 2.), apr=.003*near, ra=((0, 0, -16), 76.), rb=((0, .8, 0), 5.5), lights=[L, moon((.2, -.4, .9), lerp(.026, .075, near)), L2, moon((-.4, -.3, -.8), .035*near)], inst=I+[('me', W, 3, 0, ())]+C, poses=[K], shells=[(0, 9.-7.5*near, 0, x) for x in rr], shellc=(*(col*lerp(2.5, .10+.12*sm(233., 234., t), near)*(1-sm(234.3, 234.95, t))), 1.5), rings=sorted(rg, key=lambda z: z[2])[:24], drops=[(eye+(tgt-eye)/np.linalg.norm(tgt-eye)*5.5, (6.5, 5.5, 6.5), int(60000+440000*near), .0016, 9)]+([((0, 26, -10), (66, 26, 74), 1500000, .0066, 9.)] if near < 1 else [])+([((0, 8, 0), (22, 8, 22), 1500000, .0021, 8.5)] if near > 0 else []), dcol=(lerp(.33, .20, near),)*3, splash=((int(lerp(1500000, 2400000, near)), lerp(.017, .0036, near), .5, lerp(3.6, 1.7, near)), (300000, .0013, .26, 1.2)), beads={**BEAD, 2: (14000, lerp(.011, .0050, near), .8+.8*near, .1), 7: (5000, .0016, 1.3, .05)}, tint={**TINT, 2: (.68, .90, .98, 1.7), 7: (1., .66, .34, 1.5)}, spec=(.016, .10+.32*sm(234.6, 235.4, t), .3), haze=(lerp(.0055, .014, near), 170, .02), amb=(.005, .007, .010), expo=xp('s35', lerp(2.5, 1.35, near)))
SCENE['s35'] = s35
# ---- s36 two dark hands as large as the sky work the threads
KNOT = np.array([0, 39.5, -50.])
PLUCK = [(236.28+.2237*k, h, f) for k, (h, f) in enumerate(((0, 2), (1, 3), (0, 4), (1, 2), (0, 3), (1, 5), (0, 1), (1, 4), (0, 2), (1, 3), (0, 5), (1, 1), (0, 3), (1, 2), (0, 4), (1, 3), (0, 2), (1, 5), (0, 3), (1, 4), (0, 1), (1, 2), (0, 4), (1, 3), (0, 2), (1, 4)))]
def s36(e, hu, t):
    lib_(e, hu); k = sm(238.24, 239.0, t); inst = []; poses = []; P = []; r = np.random.default_rng(8); gr = sm(239.0, 240.0, t); tips = {}; pull = {}
    for h, sx in enumerate((1, -1)):
        c = {}; tot = 0
        for f in range(1, 6): a = sum(bmp(t-tp, .17, .55)-.35*exp(-((t-tp+.10)/.07)**2) for tp, hh, ff in PLUCK if hh == h and ff == f); a = min(a, 1.25); pull[h, f] = a; tot += a; c[str(f)] = (10, 13, 15, 19, 24)[f-1]+(9, 19, 20, 19, 15)[f-1]*a+2.5*sin(t*1.1+f*1.7+h*2)+(5+f)*k
        Q, W = tip_down(hu, sx, 232., (sx*(37-3.5*k)+1.2*sin(t*.7+h), 87-1.2*tot+1.0*sin(t*.9+h*2)-1.5*k, -40), sx*(.35+.08*sin(t*.6+h)), .25+.05*sin(t*.8+h*1.3)+.03*tot, sx*(.12+.05*sin(t*.5+h*2)+.05*k), c); inst.append(('hand', W.astype(np.float32), 0, h, ())); poses.append(Q)
        for f in range(1, 6): tips[h, f] = (W@np.r_[hu.joint(Q, 'finger%d-3.L' % f, True), 1])[:3]
    for (h, f), tp in tips.items():                                                    # threads: slack until the finger lifts; a pluck runs down them
        sx = 1-2*h; n = 300; u = (np.arange(n)+.5)/n; g = np.array([sx*(5+5.2*f)+2*sin(f*3.+h), 12, -46+6*cos(f*1.7+h)]); en = lerp(g, KNOT+[sx*.5, .3*(f-3), 0], k); L = tp+(en-tp)*u[:, None]; sl = (4.2-3.2*min(pull[h, f], 1))*(1-.72*k)+.4; L[:, 0] -= sx*sl*.55*np.sin(u*pi); L[:, 1] -= sl*np.sin(u*pi)
        for t0, hh, ff in PLUCK:
            a = t-t0
            if hh == h and ff == f and 0 < a < 1.3: L[:, 0] += .75*np.sin(u*pi*4-a*30)*np.sin(u*pi)*exp(-a*3.4); L[:, 2] += .5*np.sin(u*pi*3-a*24)*np.sin(u*pi)*exp(-a*3.4)
            if hh == h and ff == f and 0 < a < 1.5:                                       # the drop leaves the finger that moved
                w = (a/1.15)**1.35
                for j in range(9):
                    v = w-.012*j*(1+w); 
                    if 0 < v < 1: p = L[min(int(v*n), n-1)]; P.append(pt(p, .40*(1-.09*j), np.array([1., .46, .60])*(.50 if j == 0 else .16)*(1-.09*j)))
        jt = r.random(n); d = np.diff(L, axis=0, append=L[-1:]+1e-3)*.72; P.append(np.c_[L, L+d, .022+.030*(jt > .9), np.tile(np.array([.70, .82, .95]), (n, 1))*(.12+.16*jt[:, None]+.35*(jt[:, None] > .9))])
    if k > .92:                                                                         # the knot, woven tighter as they pull
        a = np.linspace(0, 2*pi, 700)+t*.25; q = 1.15*(1.6-.6*k); X = KNOT+np.stack([(np.sin(a)+2*np.sin(2*a))*.55*q, -np.sin(3*a)*.85*q, (np.cos(a)-2*np.cos(2*a))*.45*q], -1); gc = lerp((.72, .82, .92), (.62, .90, .84), gr); P.append(np.c_[X, np.roll(X, -1, 0), np.full(700, .030), np.tile(gc*.42*(k-.92)/.08, (700, 1))])
    Lg = [moon((.05, -.35, .93), .13), moon((-.7, -.6, .2), .04)]; sw = .045*sin((t-240)*1.7)*gr+.09*exp(-max(t-240, 0)*1.4)*sin((t-240)*6)*(t > 240); ln = 16.5
    if gr > .01:
        l = ln*gr; W = m.M(KNOT, .25*sin(t*.5), 1., rz=sw)@m.M((0, -l, 0))@np.diag([30*min(gr*1.4, 1), l, 30*min(gr*1.4, 1), 1.]).astype(np.float32); inst.append(('e_spear', W, 15, -1, ())); tp = (W@np.array([0, 0, 0, 1.]))[:3]
        for j in range(26): v = ((t*.75+j*.6180) % 1); y = v**1.4*gr; q = (W@np.array([.014*sin(j*2.4), max(1-y/max(gr, .05), .02), .014*cos(j*2.4), 1.]))[:3]; P.append(pt(q, .13, np.array([.62, .92, .85])*.30*gr))
        Lg.append(dict(type='point', pos=KNOT+[0, -10, 9], col=(.68, .92, .90), pow=7*gr, soft=9.))
    lampb = sm(240.3, 241.4, t); lp = np.array([.6, 4.5, -45.]); Lg.append(dict(type='point', pos=lp+[0, 6., 2], col=WARM, pow=26*lampb, soft=3.))    # under the point: my lamp, small
    eye = spline(t, (236.16, (0, 24, 48)), (239.0, (0, 24.5, 45.5)), (242.3, (0, 24, 39))); tgt = spline(t, (236.16, (0, 39.5, -40)), (239.0, (0, 38, -40)), (242.3, (0, 34.5, -42)))
    F = [(a, b@m.M(s=.55), c, d, q) for a, b, c, d, q in forest('sig', 14, (-90, 90, -110, 56), lambda x, z: min(hypot(x, z)-6, riv(x, z)+1.), kinds=(('tall', 4, 6.8, 1.), ('palm', 3, 9., 1.)))]
    return base(t, eye, tgt, dtau=1/34, fov=54, focus=60, apr=0., ra=((0, 10, -24), 70.), rb=((0, 22, -50), 16.), lights=Lg, inst=F+inst, poses=poses, drops=[((0, 52, -88), (150, 66, 20), 1150000, .0150, 34.), ((0, 46, -28), (95, 56, 34), 200000, .0085, 26.)], splash=((1500000, .014, .5, 3.0), (500000, .012, .45, 2.4)), pts=[(np.concatenate([np.atleast_2d(x) for x in P]), 0)], norain=(0,), rdir=(.03, -1, .02), beads={**BEAD, 2: (12000, .011, .8, .1), 15: (60000, .030, 1.0, .06)}, tint={**TINT, 15: (.62, .92, .86, 3.)}, haze=(.0085, 140, .004), spec=(.02, .5, .25), dcol=(.40,)*3, expo=xp('s36', .62))
SCENE['s36'] = s36
# ================= s37-s39: one take. We walk down the same track all the time; the camera never cuts
CYC = 38/21.6; TW0, TV0, TW1 = 246.9, 253.2, 261.71                                    # seconds per two steps; the ages; the parting; the end of the rain
_D0 = {}; _ST = {}
def pos(hu, d): 
    if 0 not in _D0: _D0[0] = hu.walk(250.32, up=.25, rate=.72)[2]
    return np.array([0, 0, 2.-(d-_D0[0])])
def step(hu, n):
    """the n-th footfall: (time, x, z, side)"""
    if n not in _ST:
        t = (n/2+.24)*CYC; sd = 'L' if n % 2 == 0 else 'R'; R, h, d = hu.walk(t+.16, up=.25, rate=.72); A = hu.bones(R, [0, h-.035, 0]); a, b = hu.joint(A, 'foot.'+sd), hu.joint(A, 'toe1-1.'+sd); q = pos(hu, d)+[-(a[0]+b[0])/2, 0, -(a[2]*.35+b[2]*.65)]; _ST[n] = (t, float(q[0]), float(q[2]), 1 if sd == 'L' else -1)
    return _ST[n]
def footfalls(hu, t, t0): n1 = int(floor((t/CYC-.24)*2)); n0 = int(ceil((t0/CYC-.24)*2)); return [step(hu, n) for n in range(n0, n1+1)]
def sole():
    """points on the edge of a wet footprint: ball, waist, heel (metres, toe towards -z)"""
    r = np.random.default_rng(4); q = r.random((300, 2)); Y = [-.165, -.150, -.115, -.065, 0, .055, .110, .150, .165]; H = [.004, .026, .043, .049, .031, .027, .034, .026, .004]; y = -.165+.33*q[:, 0]; k = np.interp(y, Y, H); u = (q[:, 1]-.5)*2; e = np.abs(u)**6
    return np.c_[k*u+.006*np.cos(y*16), y], (k/.049)*(.30+.45*e)
SOLE = sole()
def prints(hu, t, t0, amp, eye):
    P = []; r = np.random.default_rng(5); q, w = SOLE
    for n, (ts, x, z, sd) in enumerate(footfalls(hu, t, t0)):
        a = t-ts; f = amp*(1.+2.6*exp(-a*2.6))*min(a*6, 1.); X = np.c_[x+q[:, 0]*sd+.022*sd*-q[:, 1]*2, np.full(len(q), .006), z+q[:, 1]]; j = r.random(len(q)); dz = max(eye[2]-z, .5); P.append(np.c_[X, X+[0, 1e-3, 0], .0014+.0016*(j > .85)+dz*.00006, np.tile(np.array([.62, .80, 1.]), (len(q), 1))*(w*(.35+.65*j)*f*(.75+.25*np.sin(t*1.3+j*20)))[:, None]])
    return np.concatenate(P) if P else np.zeros((0, 10))
GR = []
def grove():
    if not GR:
        for q in forest('take', 41, (-46, 46, -122, 26), lambda x, z: (abs(x)-3.8 if x < 0 or z < -3 else x-13.) if z > -98 else 9., dens=1.1):
            x, _, z = q[1][:3, 3]; k = q[0][0]
            if (q[0][:4] in ('tall', 'vine') and (abs(x) < (13.5 if z < -28 else 10.5 if z < -6 else 8.) or z < -98)) or (q[0][:4] in ('palm', 'stil') and (abs(x) < 7.4 or z < -98)) or (q[0][:4] in ('fern', 'broa') and abs(x) < 5.1 and z > -22) or (z > -2 and -6.4 < x < -3 and z < 9): continue
            GR.append(q)
    return GR
def eras(t):
    """generation after generation: each tree comes up, stands, leans over and is gone, and another one stands in its place"""
    I = grove(); k = sm(TW0, 250.15, t); o = []
    if k <= 0 or k >= 1: return I
    for i, (n, M, c, d, z) in enumerate(I):
        x, y, zz = M[:3, 3]; h = (i*.618) % 1; N = 2+int(h*2.99); ph = .5+N*sm(TW0+.5*h, 249.55+.6*h, t); g = ph % 1; gen = int(ph)
        if zz < -42 and n[0] != 't': o.append((n, M, c, d, z)); continue
        up = sm(0, .30, g)**.8 if gen else 1.; fall = sm(.80, .99, g) if gen < N else 0.
        if up < .04 or fall > .985: continue
        s = up*(.80+.35*((gen*.37+h) % 1) if 0 < gen < N else 1.); A = m.M((x, y-.6*fall**3, zz), 0)@np.array(m.M((0, 0, 0), 0, 1., rz=(-1 if x > 0 else 1)*1.45*fall**1.7), float)@m.M((0, 0, 0), gen*2.39996 if 0 < gen < N else 0.); B = M.copy(); B[:3, 3] = 0; o.append((n, (A@B@np.diag([s**.55, s, s**.55, 1.])).astype(np.float32), c, d, (z[0]*(1-fall), z[1], 1.6*bmp(g, .12, .34) if gen else 0., 0.)))
    return o
SEA = '''uniform vec4 PW;uniform float FL;uniform float CZ;
float opn(float z){return PW.x*(1.-smoothstep(max(PW.y-10.,0.),PW.y+.01,abs(z-PW.z)));}
void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){float w=opn(p.z);
 if(BH.y>20.&&BH.y<25.){float zv=clamp((12.-p.z)/124.,0.,1.);p.z=12.-124.*pow(zv,1.55);w=opn(p.z);float sd=r.x<.5?-1.:1.,u=r.y*r.y;float fy=p.y+TAU*6.5;float a=vn(vec3(p.z*.17,p.y*.045+TAU*.25,sd*9.)),b=vn(vec3(p.z*.75,fy*.16,sd*5.)),d=vn(vec3(p.z*3.1,fy*.30,sd*2.+a*2.)),e=vn(vec3(p.z*9.,fy*.55,sd));
  float fold=1.7*(a-.5)+.85*(b-.5)+.28*(d-.5);p.x=sd*(w+.35+max(fold+.6,-.2)+u*u*3.4+max(p.y-30.,0.)*.05);float sh=smoothstep(.18,.85,b*.55+d*.45);
  c*=PW.w*(.24+2.1*sh*sh*(.45+1.1*e))*exp(-u*2.2)*(1.+1.3*exp(-p.y*.55))*(.36+.64*smoothstep(112.,26.,CZ-p.z));rad*=(.80+.55*sh)*(.42+.58*smoothstep(4.,34.,CZ-p.z));
  if(FL>=0.){float bn=floor(max(CZ-p.z,0.)/13.),ta=FL-.8955*bn-.12*r.z;if(ta>0.){float q=ta+.02*r.w;p.y-=4.9*q*q;s.y-=9.8*q*DTAU;c*=1.+1.2*smoothstep(3.,0.,p.y);}if(p.y<0.)c=vec3(0);}
 }else{float x=abs(p.x);if(w>.02&&x<w*2.4){float k=x/(w*2.4);float nx=w+w*1.4*pow(k,2.2);p.x=(p.x<0.?-1.:1.)*nx;}}}'''
def clip(e, H):
    """the engine's own geometry pass with one line more: below H the two of them are not there"""
    if not hasattr(e, 'pr'): return
    if not getattr(e, '_clip', 0):
        import engine as G; e._clip = 1; VH = '#version 430\n'+G.COMMON+G.SKIN+'in vec3 ap,an;in uvec4 ai;in vec4 aw;uniform mat4 VP,V;uniform int BASE;out vec3 wp,wn;flat out int mt;out float vz;void main(){int id=BASE+gl_InstanceID;vec3 p=ap,n=an;place(id,p,n,ai,aw);wp=p;wn=n;mt=I[id].k.x;gl_Position=VP*vec4(p,1);vz=-(V*vec4(p,1)).z;}'
        e.pr['gbuf'] = e.c.program(vertex_shader=VH, fragment_shader='#version 430\n'+G.COMMON+'in vec3 wp,wn;flat in int mt;in float vz;uniform float FLIP,HC;layout(location=0) out float z;layout(location=1) out vec4 b;layout(location=2) out vec4 p;void main(){if(FLIP>.5&&wp.y<.0)discard;if((mt==3||mt==4||mt==9||mt==10||mt==14)&&HC>-5.&&wp.y+.12*(vn(wp*11.)-.5)<HC)discard;vec3 n=normalize(wn);if(dot(n,wp-cam)>0.)n=-n;z=vz;b=vec4(n,mt);p=vec4(wp,1);}')
    e.pr['gbuf']['HC'].value = float(H)
def bodies_going(H):
    """the beads on the two of them, drawn here so that they can go out from the feet up"""
    import engine as G
    def f(s, v, u, maps, dv):
        c = s.c; src = '#version 430\n'+G.COMMON+G.EMIT+G.SKIN+'uniform float HC;'+G.BEADS.replace('(1.-gap(p))', 'smoothstep(HC-.10,HC+.05,p.y+.10*(vn(p*9.)-.5))')
        pd = s.prog('e_going', src, G.PFS); s.uni(pd, **u); s.bind(pd, gz=v['gz'], envt=v['ev'], **maps); s.bi.bind_to_storage_buffer(0); s.bb.bind_to_storage_buffer(1)
        for name, a, n, mat in s._S['_grp']:
            k = GOB.get(mat)
            if not k: continue
            M = s.mesh[name]; nb = min(int(k[0]*s.q)//dv, M['nb']); M['b'].bind_to_storage_buffer(2); s.uni(pd, BASE=a, NB=nb, RAD=float(k[1]), BR=float(k[2]), SL=float(k[3]), HC=float(H)); s.quad(pd).render(__import__('moderngl').TRIANGLE_STRIP, 4, instances=nb*n)
        if dv == 1: clip(s, -9.)
    return f
GOB = {3: (160000, .0011, 1.9, .10), 4: (200000, .00115, 2.2, .10), 9: (120000, .0008, 1.5, .1), 10: (40000, .0008, .8, .1), 14: (40000, .0013, 1.5, .1)}
def take(e, hu, t):
    from shots import star
    lib_(e, hu); fix_d = __import__('fix_d'); fix_d.himmesh(e, hu); 'e_brush' in e.mesh or e.add_mesh('e_brush', *brushmesh(), beads=40000); A, Y, d = carry2(hu, t, talk=sm(250.2, 250.6, t)*(1-sm(254.2, 254.9, t))); p = pos(hu, d); W = m.M(p-[0, .06, 0], pi); tau, rate = clock(t, (246.9, 1.), (247.9, 5.5), (249.0, 5.5), (250.2, 1.))
    split = t-TV0; op = 2.75*(1-exp(-max(split, 0)*1.55))*sm(0, .35, split)+3.*sm(263., 268., t); fr = 2.+48*max(split, 0)**1.15 if split > 0 else 0.; gone = sm(254.32, 257.3, t); H = -.15+2.35*gone; dry = split > 0; s37k = sm(246.0, 248.0, t)*(1-sm(249.6, 252., t)); wall = sm(253.2, 253.9, t); after = sm(TW1+.5, 268.2, t)
    zc = p[2]-.45; tip = np.array([.483, 0, p[2]-.27+.038])
    eye = spline(t, (242.3, (2.65, 1.30, -1.55)), (244.6, (3.1, 1.30, -1.25)), (246.4, (4.6, 1.35, -.6)), (248.2, (8.6, 1.5, .6)), (249.4, (8.2, 1.6, 2.9)), (250.6, (4.9, 1.62, 5.6)), (251.8, (1.5, 1.6, 6.5)), (253.2, (.25, 1.5, 6.3)), (255.2, (.0, 1.15, 6.0)), (258.2, (0, 1.3, 6.2)), (261.7, (0, 1.75, 6.9)), (265.5, (0, 2.1, 8.2)), (270., (0, 2.3, 10.4)), (274.42, (0, 2.35, 13.2)))+p*[0, 0, 1]
    tgt = spline(t, (242.3, (.05, .86, -.05)), (244.6, (.05, .92, 0)), (246.4, (0, 1.4, -.1)), (248.2, (-1.5, 2.9, -.4)), (249.4, (-1.6, 2.7, -1.6)), (250.6, (-.6, 1.9, -3.4)), (251.8, (0, 1.8, -5)), (253.2, (0, 2.0, -7)), (255.2, (0, 5.0, -11)), (258.2, (0, 4.4, -12)), (261.7, (0, 2.6, -13)), (265.5, (0, 2.0, -13.)), (270., (0, 1.75, -12.)), (274.42, (0, 1.8, -9.5)))+p*[0, 0, 1]
    dn = 1-sm(TW1, TW1+1.6, t); L = []
    h = hu.joint(A, 'head'); hw = (W@np.r_[h, 1])[:3]; f = np.array([0, -.10, -1.]); lp = 7*(1-gone); 
    if lp > .02: L.append(dict(type='spot', pos=hw+f*.25+[0, .12, 0], dir=f, ang=16, col=WARM, pow=lp, soft=.45, shadow=1, near=.1))
    sd = sm(249.2, 252.2, t); s37l = 1-sd; ct = sd*(1-.88*sm(253.2, 255.4, t))
    L += [moon((.93, -.28, .12), .085*s37l*(1+1.1*s37k)), moon((0, -.18, .98), .075*ct), moon((.60, -.30, .75), .125*wall*(1-.45*after)), moon((-.60, -.30, .75), .125*wall*(1-.45*after)), moon((.62, -.26, .74), .05*sm(248.2, 249.8, t)*(1-sm(250.6, 252.2, t))), moon((-.15, -.25, .95), .040*s37l)]; L = [l for l in L if l['pow'] > 1e-4][:6]
    I = eras(t); vis = t < 257.3; mt = {**TINT, 4: RED, 8: (.7, .8, 1., .7), 14: (.75, .85, 1., .6)}
    if vis: I = I+[('e_me', W, 3, 0, ()), ('d_gown', W, 4, 1, ()), ('d_skin', W, 9, 1, ()), ('d_hair', W, 10, 1, ()), ('e_brush', m.M(tip, 0, 1., rx=-.035, rz=.02), 14, -1, ())]; mt.update({9: (.80, .76, .74, 1.2), 10: (.05, .055, .07, 1.4)})
    P = []; st = np.array([0, 13.5, -150.]); sk = sm(255.4, 258.6, t); P.append(star(st, (900+1100*after)*sk, .22, t=t, rays=0))
    if 0 < split < 8: n = 240; z = np.linspace(pos(hu, hu.walk(TV0, up=.25, rate=.72)[2])[2]-.4, tip[2] if vis else pos(hu, hu.walk(257.3, up=.25, rate=.72)[2])[2]-.4, n); P.append(np.c_[np.full(n, .483)+.004*np.sin(z*9), np.full(n, .006), z, np.full(n, .483), np.full(n, .006), np.r_[z[1:], z[-1]-.002], np.full(n, .0030), np.tile(np.array([.70, .84, 1.])*.085*sm(0, .2, split)*(1-sm(257.5, 260.5, t)), (n, 1))])
    if t > 254.4: P.append(prints(hu, t, 254.2, .036*sm(255.2, 257.5, t)+.034*after, eye))
    ld = t-271.62
    if 270.97 < t < 271.62: a = 271.62-t; P.append(np.r_[.34, a*8.5, p[2]-2.2, .34, a*8.5+.17, p[2]-2.2, .0036, .75, .88, 1.])
    if not hasattr(take, 'ldz'): take.ldz = pos(hu, hu.walk(271.62, up=.25, rate=.72)[2])[2]-2.2
    if 270.97 < t < 271.62: P[-1][[2, 5]] = take.ldz
    rg = [(x, z, t-ts, 2.0+1.2*after) for ts, x, z, _ in footfalls(hu, t, t-5.2)][-12:]+([(.483, tip[2]+.0, split, 3.)] if 0 < split < 4 else [])+([(.34, take.ldz, ld, 3.4)] if ld > 0 else [])
    ff = rain(eye, tgt, ((0, 11, eye[2]-20), (20, 11, 32)) if t > 251 else ((0, 11, p[2]-2-4*sd), (24, 11, 28)), nn=int(560000*dn*(1-.45*wall)), nf=int((2300000*(1-.45*wall))*dn), r=(.0015, .0021)); Wn = int(4600000*wall*(1-sm(267.2, 268.6, t)))
    if Wn > 1000: ff.append(((0, 22, -50.), (1, 22, 62), Wn, .0062, 7.))
    beads = {**BEAD, 2: (22000, .0040, lerp(1.5, 1.8, sd)*(1-.55*wall)*dn, .1)}; [beads.pop(k, None) for k in (3, 4, 8, 9, 10, 14)]; sp = 1-sm(253.4, 253.9, t); q = 1+.0*s37k
    S = base(t, eye, tgt, tau=tau, dtau=rate/48, fov=float(spline(t, (242.3, 40.), (246.4, 41.), (248.2, 47.), (251.8, 48.), (253.2, 50.), (255.4, 58.), (258.2, 58.), (261.7, 52.), (266., 48.), (274.42, 46.))), focus=np.linalg.norm(eye-p-[0, 1.1, 0]) if t < 257 else 30, apr=.0035*(1-sm(252., 254., t)), rdir=(0, -1, .015*s37l), ra=((0, 0, eye[2]-34 if t > 250.8 else p[2]-6), 40.), rb=((0, .9, p[2]), 1.5), lights=L, inst=I, poses=[A, Y], warp=(SEA, dict(PW=(float(op), float(fr), float(tip[2]), float(wall)), FL=float(t-TW1) if t > TW1 else -1., CZ=float(eye[2]+4))), gap=(0, float(op) if dry else 0., float(min(tip[2]+fr, 60)), float(max(tip[2]-fr, -250))), drops=ff, dcol=(lerp(.22, .28, wall),)*3, splash=((1500000*dn, .0032, .34, 1.7), (int(lerp(70000, 190000, sm(245.6, 247.4, t))*sp), .0010, .16, float(lerp(.45, .85, sm(245.6, 247.4, t))))), rings=rg[:24], ripple=(1., .5+1.3*after, -.84*after, 0 if dn > .02 else 1e-4), beads=beads, tint=mt, haze=(lerp(.015, .006, max(wall, 0))*(1-.8*after), 110, .03), amb=np.array((.008, .011, .016))*(1-.9*after), sky=np.array((.0006, .0010, .0017))*sk, spec=(.014*(1-.8*after), lerp(.45, .0, wall), .3*(1-after)), pts=[(np.concatenate([np.atleast_2d(x) for x in P]), 0)], fade=1-sm(273.3, 274.3, t), expo=1.)
    if vis: S['extra'] = bodies_going(H if gone > 0 else -9.); e._S = S; clip(e, H if gone > 0 else -9.)
    return S
def s37(e, hu, t): S = take(e, hu, t); S['expo'] = xp('s37', 1.10-.44*sm(246.6, 248., t)+.12*sm(249.2, 250.3, t)); return S
def s38(e, hu, t): S = take(e, hu, t); S['expo'] = xp('s38', .78-.04*sm(253.3, 254.4, t)); return S
def s39(e, hu, t): S = take(e, hu, t); S['expo'] = xp('s39', .74+.42*sm(262, 268, t)); return S
SCENE.update(s37=s37, s38=s38, s39=s39)
