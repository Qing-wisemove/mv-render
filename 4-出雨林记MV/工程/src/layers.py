"""The metaphors carried over from the earlier film, each one redrawn as something the rain lands on.
LAYER[shot](S, e, hu, t) adds to a finished scene. The list with line numbers is in 隐喻对照表.md."""
import numpy as np, os
from math import *
from lib import *
import meshes as m
PR = np.load([q for q in (D+'/props.npz', D+'/../数据/props.npz') if os.path.exists(q)][0]); LAYER = {}
def layer(n):
    def g(f): LAYER[n] = f; return f
    return g
def put(S, inst=(), pts=None, lights=(), poses=None, first=False):
    if poses is not None: S['poses'] = list(S['poses'] if S['poses'] is not None else [])+list(poses)
    S['inst'] = list(S['inst'])+list(inst); S['lights'] = (list(lights)+S['lights'] if first else S['lights']+list(lights))
    if pts is not None and len(pts): S['pts'] = list(S.get('pts', ()))+[(np.asarray(pts, float).reshape(-1, 10), 0)]
def npose(S): return len(S['poses']) if S['poses'] is not None else 0
def pt(p, r, c, q=None): p = np.asarray(p, float); return np.r_[p, p+[0, 1e-3, 0] if q is None else np.asarray(q, float), r, np.asarray(c, float)]
def face_to(p, tgt, s=1., spin=0.):
    """a coin (axis = y) turned towards a point"""
    y = np.asarray(tgt, float)-p; y /= np.linalg.norm(y)+1e-9; x = np.cross(y, [0, 0, 1.]) if abs(y[2]) < .95 else np.cross(y, [0, 1., 0]); x /= np.linalg.norm(x); z = np.cross(x, y); c, q = cos(spin), sin(spin); M4 = np.eye(4, dtype=np.float32); M4[:3, 0] = (x*c+z*q)*s; M4[:3, 1] = y*s; M4[:3, 2] = (z*c-x*q)*s; M4[:3, 3] = p; return M4
def flame(p, h=.05, i=1.): return dict(mode=1, pos=p, size=(h*.22, h*1.5, .02), n=2600, int=i, rad=.0012*h/.05, col=(1., .5, .16))
def walkers(hu, t, n=6, rate=.8, up=.95): return [hu.bones(R, [0, h-.10, 0]) for R, h, _ in (hu.walk(t+i*.31, up, rate) for i in range(n))]

@layer('s02')
def _(S, e, hu, t):                                                                   # 出埃及记 -> 出雨林记: two characters are washed out, two are rained in
    k = sm(14.2, 14.9, t); X = []
    for i, (a, b) in enumerate((('51fa', '51fa'), ('57c3', '96e8'), ('53ca', '6797'), ('8bb0', '8bb0'))):
        base_ = (-25.5+17*i, 34+.5*sin(t*.5+i), 0)
        if a == b: X.append(('g'+a, m.M(base_, 0, 14., rx=-.52), 6, -1, ()))
        else:
            if t < 15.2: X.append(('g'+a, m.M((base_[0], base_[1]-46*sm(14.0, 15.2, t)**2, 0), 0, 14., rx=-.52-1.0*sm(14.0, 15.2, t)), 6, -1, ()))
            if t > 14.4: X.append(('g'+b, m.M((base_[0], base_[1]+30*(1-sm(14.4, 15.4, t))**2, 0), 0, 14., rx=-.52), 6, -1, ()))
    S['inst'] = [i for i in S['inst'] if i[2] != 6]+X
@layer('s03')
def _(S, e, hu, t): put(S, [('yacht', m.M((-7.4, -.35, -13.5), .62, .92, rz=.10), 8, -1, ())])                       # a boat run aground behind the roots
@layer('s04')
def _(S, e, hu, t):                                                                   # a raft going down, and a reed basket with nothing in it but rain
    a = t-28.88; put(S, [('raft', m.M((-1.3+.1*sin(t*.6), .02, 4.0-.62*a), .5+.05*sin(t*.7)), 8, -1, ()), ('basket', m.M((1.45+.06*sin(t), -.05, 2.2-.75*a), 1.1+.06*a, 1.25), 12, -1, ())])
def _coins(S, f):
    k = 0; o = []
    for x in S['inst']:
        if x[0] == 'coin': k += 1; x = f(k, x)
        if x is not None: o.append(x)
    S['inst'] = o
@layer('s05')
def _(S, e, hu, t):                                                                   # the holes of the coins turn to the hand all at once; porters under straw hats go south
    k = sm(38.0, 38.3, t); hand = np.array([.12, 1.36, 0])
    def f(i, x): 
        M0 = x[1]; p = M0[:3, 3].astype(float); s = np.linalg.norm(M0[:3, 1]); F = face_to(p, hand+[0, 0, .25], s, i); A = M0[:3, :3]*(1-k)+F[:3, :3]*k; A /= np.linalg.norm(A, axis=0)/s; M1 = M0.copy(); M1[:3, :3] = A; return ('coinb' if i == 11 else 'coinf' if i % 3 == 0 else 'coin', M1, 7, -1, ())
    _coins(S, f); n = npose(S); w = walkers(hu, t, 6, 1.); b = sm(37.9, 38.6, t)
    if b > 0: put(S, [('porter', m.M((-5.2+1.35*i+.9*(t-38), .0, -7.5-.25*(i % 3)), pi/2), 5, n+i % 6, ()) for i in range(9)], poses=w, lights=[moon((.05, -.12, 1), .5*b)])
def _stub(S, p, s, i=1., t=0.):
    """a red candle with two tenths left; drops hang where the rest of it was"""
    H = .10*s; put(S, [('candle', m.M(p, 0, s), 14, -1, ())], pts=[pt(np.array(p)+[x*.032*s, H*(1.25+k*.27), 0], .0016*s/2, (.9, .32, .26)) for k in range(15) for x in (-1, 1)]+[pt(np.array(p)+[x*.0107*s, H*5.05, 0], .0016*s/2, (.9, .32, .26)) for x in range(-3, 4)]); q = np.array(p)+[.003*s, H+.022*s, 0]; S['fire'] = list(S.get('fire', ()))+[flame(q, .045*s*(.7+.5*i), .10*i)]; S['lights'].append(dict(type='point', pos=q+[0, .03*s, 0], col=(1., .5, .2), pow=.05*i*s, soft=.05))
@layer('s10')
def _(S, e, hu, t):                                                                   # two tenths of a candle; half a bridge; the drawings blow north
    g = 1-.75*exp(-max(t-66.35, 0)*3)*(t > 66.35); _stub(S, (.95, .0, 1.35), 2.6, g*(.9+.1*sin(t*21)), t); a = t-64.7
    put(S, [('bridge', m.M((-5.5, 0, -21), .10, .8), 8, -1, ())]+[('box', m.M((-3+1.1*i+.4*sin(t*2+i), 2.6+.5*(i % 3)+.25*sin(t*3+i*2), -3-3.4*a-1.4*(i % 4)), t*.8+i, (.42, .004, .30), rx=.6*sin(t*2.4+i), rz=.5*cos(t*2+i)), 13, -1, ()) for i in range(7)])
@layer('s11')
def _(S, e, hu, t):                                                                   # the red star in the north goes out first, then the needles lose their minds
    i = sm(67.8, 68.2, t)*(1-sm(69.2, 69.8, t))*(1-.5*(69.35 < t < 69.42)); put(S, pts=[pt((0, 9.5, -40.), .055, np.array([1., .10, .06])*150*i), pt((0, 9.5, -40.), .5, np.array([1., .08, .05])*.9*i)])
@layer('s12')
def _(S, e, hu, t):                                                                   # someone small carries an umbrella in under the great one
    n = npose(S); a = t-71.86; z = 14.6-.72*a; x = -4.6+.25*a; put(S, [('they2', m.M((x, 0, z), pi), 5, n, ()), ('umbrella', m.M((x+.12, 2.02, z-.12), 0, 1., rx=-.16), 12, -1, ())], poses=walkers(hu, t, 1, .55))
def _tossed(S, t, t0, n=26, r0=5.2):
    """money thrown on the fire"""
    I = []
    for i in range(n):
        a = t-(t0+.09*i); T = 1.05
        if 0 < a < T: th = i*2.4; u = a/T; r = r0*(1-u)+.25; I.append((('coinf', 'coin')[i % 2], m.M((r*cos(th), 1.7+4.2*u*(1-u)-.6*u, r*sin(th)), t*6+i, 1.3, rx=t*9+i), 7, -1, ()))
    put(S, I)
def _fox(S, idx=(5,)):
    k = 0; o = []
    for x in S['inst']:
        if x[0].startswith('they'):
            if k in idx: x = ('fox', x[1]@m.M(s=1.14), *x[2:])
            k += 1
        o.append(x)
    S['inst'] = o
@layer('s13')
def _(S, e, hu, t): _tossed(S, t, 81.9); _fox(S, (3,))
@layer('s14')
def _(S, e, hu, t): _fox(S, (4, 9)); _strings(S, t, 5, .10*(1-sm(87, 88, t)))
def _strings(S, t, step, i, top_=16., cut=0.):
    """threads over their heads, barely there"""
    P = []
    if i <= 0: return
    for k, x in enumerate([q for q in S['inst'] if q[2] == 5][::step]):
        p = x[1][:3, 3]; y = np.linspace(1.9, top_, 70); y = y+cut*(3+k % 3)*3; P.append(np.c_[p[0]+.04*np.sin(y*2+t*5+k), y, np.full(70, p[2]), p[0]+.04*np.sin(y*2+t*5+k), y+.12, np.full(70, p[2]), np.full(70, .006), np.full((70, 3), i)])
    if P: put(S, pts=np.concatenate(P))
def _flashes(S, hu, t, t0, beret=False):
    """flashbulbs on the beat, as for a group photograph; one of them throws the shadow of a cap with a star"""
    b = SG['beat']; b = b[(b >= t0+.25) & (b <= t)]; n = npose(S)
    if len(b) and t-b[-1] < .5:
        k = len(b); f = exp(-(t-b[-1])*13); x = (-2.6, 2.9, -.6, 1.6)[k % 4]; p = np.array([x, 1.35, 13.]); S['lights'] = [dict(type='point', pos=p, col=(.95, .97, 1.), pow=(230 if t0 > 150 else 430)*f, soft=.8, shadow=1, near=.2)]+[dict(l, pow=l.get('pow', 1)*(1-.5*f)) for l in S['lights']]; S.setdefault('pts', []); put(S, pts=[pt(p, .10, np.array([1., 1., 1.])*60*f)])
        if beret and k % 2 == 1: q = p+(np.array([0, 9., 4.2])-p)*.16; put(S, [('beret', m.M((q[0]+.5, 1.05, q[2]), 0, 1.), 0, n, ())], poses=[hu.bones(hu.mocap('142_05', 300, 0)[0], [0, .95, 0])]); S['hide'] = tuple(S.get('hide', ()))+(0,); S['norain'] = tuple(S.get('norain', ()))+(0,)
@layer('s16')
def _(S, e, hu, t): _flashes(S, hu, t, 97.68)
@layer('s27')
def _(S, e, hu, t): _flashes(S, hu, t, 169.31, True)
HALO = np.concatenate([np.c_[np.cos(a), np.sin(a)]*rr for rr, n in ((.26, 120), (.42, 200), (.60, 290), (.80, 390)) for a in [np.linspace(0, 2*pi, n, endpoint=False)]]+[np.c_[np.cos(a), np.sin(a)]*np.linspace(.88, 1.0, 9)[:, None] for a in np.linspace(0, 2*pi, 48, endpoint=False)])
def _halo(S, t, a, b, fire_, c, C, X, Y, s, v=30.):
    """the arrows close up into rings around him: a halo, which is also a target"""
    k = sm(a, b, t); q = HALO; r = np.random.default_rng(3); J = r.normal(0, 1, (len(q), 3)); T = np.asarray(C, float)+(q[:, :1]*np.asarray(X, float)+q[:, 1:]*np.asarray(Y, float))*s; P0 = T+J*[4., 3., 2.2]; P = P0+(T-P0)*sm(a, b, t)
    if k <= 0: return
    d = np.asarray(c, float)-P; L = np.linalg.norm(d, axis=1, keepdims=True); d /= L; f = max(t-fire_, 0)*v; ok = (L[:, 0] > f+.35); P = P+d*np.minimum(f, L); l = .34+.4*(f > 0); P, d = P[ok], d[ok]; put(S, pts=np.c_[P-d*l, P, np.full(len(P), .0085), np.tile(np.array([.80, 1., .62])*1.1*k, (len(P), 1))])
@layer('s17')
def _(S, e, hu, t):
    c = np.array([0, 9.0, 4.2]); C = np.array([-1.15, 8.85, 3.5]); n = np.array([5.3, 7.8, 9.8])-C; n /= np.linalg.norm(n); X = np.cross([0, 1, 0], n); X /= np.linalg.norm(X); _halo(S, t, 102.45, 103.5, 104.10, c, C, X, np.cross(n, X), 3.4)
@layer('s28')
def _(S, e, hu, t):                                                                   # the halo with him in the middle; a stray one finds the man with the guitar; paper comes down like at a wedding
    c = np.array([0, 9.0, 4.2]); _halo(S, t, 174.0, 175.2, 176.09, c, (.25, 7.9, 10.5), (1, 0, 0), (0, 1, 0), 3.5, 26.); n = npose(S); f = sm(176.5, 177.5, t); R, h = hu.mocap('142_05', 300+(t-171)*12, 0); put(S, [('beret', m.M((3.6, .0+.25*f, 9.6), pi+.5, 1.05)@m.M((0, 0, 0), 0, 1, rx=-1.45*f), 8, n, ())], poses=[hu.bones(R, [0, h[1], 0])])
    if t > 176.2: r = np.random.default_rng(4); q = r.random((70, 6)); a = t-176.2; put(S, [('box', m.M(((x[0]-.5)*9, 13.5-x[1]*5-1.5*a+.2*sin(t*3+x[2]*9), 1+x[3]*9), t*2*x[4]+x[5]*6, (.10, .002, .145), rx=sin(t*3+x[2]*6)*1.2, rz=cos(t*2.6+x[1]*6)), (13, 15)[i % 3 == 0], -1, ()) for i, x in enumerate(q)]+[('stamp', m.M(((x[0]-.5)*9, 13.5-x[1]*5-1.5*a+.2*sin(t*3+x[2]*9), 1+x[3]*9), t*2*x[4]+x[5]*6, 1.1, rx=sin(t*3+x[2]*6)*1.2, rz=cos(t*2.6+x[1]*6)), 14, -1, ()) for i, x in enumerate(q) if i % 3])
CRK = {}
def _cracks(S, hu, t, t1=201.):
    """ice between us and the drums: every strong beat opens one more crack"""
    ks = [k for k, s in SG['kick'] if 179.6 < k < min(t, t1) and s > .35]; P = []
    for i, k0 in enumerate(ks[:40]):
        if i not in CRK:
            r = np.random.default_rng(100+i); a = -1.05+.35*(i*3 % 7); p = np.array([9.5*sin(a), -9.5*cos(a)+4.1]); L = [p]; h = atan2(-p[0]*.5, 5.) 
            for _ in range(26): h += r.normal(0, .42); h *= .93; p = p+np.array([sin(h), cos(h)])*r.uniform(.25, .7); L.append(p)
            seg = [(L, 0)]
            for b in r.integers(4, 22, 5): q = L[b]; g = r.choice([-1, 1])*r.uniform(.6, 1.2); B = [q]; [B.append(B[-1]+np.array([sin(g+r.normal(0, .3)), cos(g+r.normal(0, .3))])*r.uniform(.2, .5)) for _ in range(6)]; seg.append((B, b))
            CRK[i] = [(np.array([x[0], .012, x[1]]), np.array([y[0], .012, y[1]]), (j+b)/32) for l, b in seg for j, (x, y) in enumerate(zip(l, l[1:]))]
        g = (t-k0)*4.5; f = .30+1.7*exp(-(t-k0)*3)
        for x, y, w in CRK[i]:
            if w < g: n = 9; u = np.linspace(0, 1, n)[:, None]; A = x+(y-x)*u; P.append(np.c_[A[:-1], A[1:], np.full(n-1, .0045), np.tile(np.array([.62, .82, 1.])*f*.8, (n-1, 1))])
    return P
@layer('s29a')
def _(S, e, hu, t):
    P = _cracks(S, hu, t); P and put(S, pts=np.concatenate(P)); _strings(S, t, 1, .13, 14.); _fox(S, (3,))
@layer('s29d')
def _(S, e, hu, t): P = _cracks(S, hu, t); P and put(S, pts=np.concatenate(P)); _strings(S, t, 3, .16, 16.); _fox(S, (3, 9))
@layer('s30')
def _(S, e, hu, t):                                                                   # the ice goes to pieces, the threads fly up
    a = t-201.; P = _cracks(S, hu, 201.); r = np.random.default_rng(6)
    if P: P = np.concatenate(P); j = r.normal(0, 1, (len(P), 3))*[1.6, 0, 1.6]*(1-exp(-a*1.5)); j[:, 1] = np.maximum(r.random(len(P))*7*a-4.9*a*a, 0)*(r.random(len(P)) > .5); P[:, :3] += j; P[:, 3:6] += j; P[:, 7:] *= (1.6*exp(-a*1.1)+.0)/.3; put(S, pts=P)
    _strings(S, t, 3, .3*exp(-a*1.6), 16., cut=a*2.4)
@layer('s31')
def _(S, e, hu, t): _fox(S, (6,))
@layer('s34')
def _(S, e, hu, t):                                                                   # I hold his arm up; an old essay floats by; the other corner is a row of pens
    k = [i for i, x in enumerate(S['inst']) if x[0] == 'me'][0]; h = sm(224.0, 225.6, t); K = kneel(hu, 20-4*h, 16, hands=1); S['poses'][1] = K; S['tint'] = {**S['tint'], 13: (16., 15.5, 14., 0.), 0: (0, 0, 0, 0)}; S['beads'] = {k: v for k, v in S['beads'].items() if k != 13}; S['splash'] = (S['splash'][0], (1300000, .0013, .26, .7)); x = S['inst'][k]; S['inst'][k] = (x[0], m.M((-1.02, 0, .02), pi/2-.25), *x[2:])
    a = t-221.76; n = npose(S); r = [(-5.2+.8*i, -5.6-.3*(i % 2)) for i in range(14)]; W = []
    for i in range(5): R, q = hu.mocap('142_05', 200+i*140+a*6, 0); limb(hu, R, 'Right', -1, (.30, -.55, .75), (-.05, .35, 1.), (0, .5, 1)); W.append(hu.bones(R, [0, q[1], 0]))
    put(S, [('sheet', m.M((3.1-.42*a, .035, 2.0+.05*a), .22+.02*a, 1.55), 0, -1, (0,)), ('essay', m.M((3.1-.42*a, .035, 2.0+.05*a), .22+.02*a, 1.55), 13, -1, ())]+[('they%d' % (i % 3), m.M((x, 0, z), .1*sin(i)), 5, n+i % 5, ()) for i, (x, z) in enumerate(r)]+[('brush', m.M((x-.36, .0, z+.55), i, 1.35), 8, -1, ()) for i, (x, z) in enumerate(r)], poses=W)
@layer('s33')
def _(S, e, hu, t):                                                                   # his first breath shakes my lamp
    from shots import breath
    o, a = breath(t); S['lights'][1] = dict(S['lights'][1], pow=S['lights'][1]['pow']*(1-.45*o+.12*sin(t*41)*o))
@layer('s35')
def _(S, e, hu, t):                                                                   # I listen on every channel; what comes back is coins
    a = sm(232.6, 235.4, t); r = np.random.default_rng(12); q = r.random((90, 6)); f = np.asarray(S['tgt'])-S['eye']; f /= np.linalg.norm(f); put(S, [(('coinf', 'coin')[i % 2], m.M(S['eye']+f*(7+x[2]*16)+np.array([(x[0]-.5)*19, 11-((x[1]*22+(t-232)*4.2) % 22), 0]), t*3+x[3]*6, 2.4, rx=t*5*x[4]+x[5]*6), 7, -1, ()) for i, x in enumerate(q[:int(90*a)])], lights=[dict(type='point', pos=S['eye']+f*12+np.array([-6., 7, 2]), col=(1., .8, .5), pow=26*a, soft=6.)])
@layer('s36')
def _(S, e, hu, t):                                                                   # drops of sweet pink light slide down the threads into the knot, and leave it green
    k = sm(238.9, 239.7, t); Q = []
    for j, L in enumerate(S.pop('_str')):
        for u in range(9):
            w = (u/9+t*.22+j*.13) % 1; p = L[int(w*(len(L)-1))]; c = lerp((1., .30, .50), (.35, 1., .42), k*sm(.35, .9, w)); Q += [pt(p, .17, c*1.3), pt(p, -.42, c*.16)]
    put(S, pts=Q)
@layer('s21')
def _(S, e, hu, t): _stub(S, (-.75, .0, 1.15), 2.0, .75+.1*sin(t*19), t); put(S, [('bridge', m.M((-9., 0, -15.), .35, .7), 8, -1, ())])
@layer('s22')
def _(S, e, hu, t):                                                                   # money falls into the water and the needles follow the money
    I = []; rg = []; c = np.zeros((6, 4), np.float32)
    for i in range(6):
        t0 = 140.2+.36*i; a = t-t0; x, z = 2.7*cos(i*2.4+.4), 2.2*sin(i*2.4+.4)
        if a > -.7: y = max(-a*7., .03) if a < 0 else .03; I.append(('coinf', m.M((x, y, z), i+t*(5 if a < 0 else .1), 2.6, rx=(t*9 if a < 0 else .05)), 7, -1, ()))
        if a > 0: rg.append((x, z, a, 2.)); c[i] = (x, z, min(a*2, 1), 0)
    put(S, I); S['rings'] = rg; w, u = S['warp']; S['warp'] = (w, {**u, 'CP': c}); S['tint'] = {**S['tint'], 7: (1., .72, .32, 1.2)}; S['beads'] = {**S['beads'], 7: (30000, .0026, 1.2, .02)}
@layer('s23')
def _(S, e, hu, t):                                                                   # the old oil-paper umbrella goes to the sprout, not to me
    sp = [x for x in S['inst'] if x[2] == 11][0][1][:3, 3]; c = np.array([sp[0]+.02, 1.02, sp[2]+.10]); put(S, [('umbrella', m.M(c, .3, 1.05, rx=.10, rz=-.06), 12, -1, ())])
@layer('s24')
def _(S, e, hu, t): _fox(S, (6,)); _tossed(S, t, 153.6, 30, 6.)
@layer('s25')
def _(S, e, hu, t): _fox(S, (2, 21)); _strings(S, t, 4, .14*(1-sm(160, 161, t)))
@layer('s38')
def _(S, e, hu, t): _staff(S, t)                                                       # a writing brush for a staff; the line it draws is the road
def _staff(S, t, i=1.):
    W = [x for x in S['inst'] if x[0] == 'me']
    if W: p = W[0][1][:3, 3].astype(float); w = .10*abs(sin((t-250.32)*pi/.88)); put(S, [('brush', m.M((p[0]+.52, w, p[2]-.35), 0, 1.05, rx=.10, rz=-.05), 8, -1, ())])
    else: p = np.array([0, 0, -9.])
    n = 260; z = np.linspace(3.0, p[2]-.4, n); g = sm(252.9, 254.4, t)*i; put(S, pts=np.c_[np.full(n, .52), np.full(n, .012), z, np.full(n, .52), np.full(n, .012), np.r_[z[1:], z[-1]], np.full(n, .0035), np.tile(np.array([.75, .88, 1.])*.22*g, (n, 1))])
@layer('s39')
def _(S, e, hu, t):                                                                   # every step stays lit on the water for a while: one straight line
    P = []; k = sm(261.7, 264.5, t); r = np.random.default_rng(1)
    for i in range(60):
        a = t-(250.32+.88*i); z = 2.-.82*.88*i/1.
        if a < 0: break
        if z > S['eye'][2]-1.2: continue
        q = r.random((22, 2)); th = q[:, 0]*2*pi; rr = np.sqrt(q[:, 1]); x = .11*(1 if i % 2 else -1)+.055*rr*np.cos(th); A = np.c_[x, np.full(22, .010), z+.14*rr*np.sin(th)]; f = (.25+1.5*exp(-a*2.2))*exp(-a*.045)*(.35+.65*k); P.append(np.c_[A, A+[0, 1e-3, 0], np.full(22, .0032), np.tile(np.array([.72, .86, 1.])*f*2.2, (22, 1))])
    P and put(S, pts=np.concatenate(P))
