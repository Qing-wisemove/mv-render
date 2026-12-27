"""bake.py TAKE : acts a take, lets the cloth fall, writes OUT/TAKE.npz (24 frames a second: solid parts, silk, bones that props need). he | arrive | she | crowd | hall | curtain"""
import sys, os, time, math, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from garment import Person; from figure import Figure; import act; from act import D, S, key, ZB, Body, Gait
from cloth import Cloth; from alive import Alive, Swing
O = os.environ.get('BAKE', D+'take')+'/'; os.makedirs(O, exist_ok=True); T = sys.argv[1]; FPS = 24; t00 = time.time(); HZ = np.load(D+'human.npz'); CZ = np.load(D+'clips.npz'); FIG = lambda w: Figure(D+w+'_vrm.npz', girl=w == 'she')
def bones(P, R, root, f):
    if isinstance(P, Figure): return P.H.pose(R, root, f)
    M = P.H.bones(R, root).copy()
    # each hand has its own fingers
    A = P.H.bones(R, root, finger=f['L']); C = P.H.bones(R, root, finger=f['R'])
    for n, i in P.H.ix.items(): M[i] = A[i] if n.endswith('.L') else C[i] if n.endswith('.R') else M[i]
    return M
def play(P, A, wind, name, W=None, pre=1.0, dt=1/FPS, air=3.4, ground=None, n=22, damp=.45):
    N = int(round((A.T1-A.T0)*FPS))+1; X, Y, K = [], [], []; C = P.C; B = act.Body(P); A = Alive(A, B) if isinstance(P, Figure) else A; sw = Swing(); print('alive', round(time.time()-t00, 1), flush=True); R0 = np.tile(np.eye(3), (23, 1, 1)); R1, root, f = A(A.T0); M1 = bones(P, R1, root, f); y0 = np.array([root[0], B.hip0, root[2]]); q = 20             # from the pattern pose into the first pose
    C.x[:] = P.target(bones(P, R0, y0, f))
    for i in range(q+int(pre*FPS)): w = S(0, q, i); M = bones(P, act.blend(R0, R1, w), y0*(1-w)+root*w, f); C.advance(P.target(M), P.caps(M), dt, n, wind=(0, 0, 0), air=air, damp=2.5, W=W)
    for i in range(N):
        t = A.T0+i/FPS; R, root, f = A(t); M = bones(P, R, root, f)
        if i: C.advance(P.target(M), P.caps(M), dt, n, wind=wind(t), gust=.6, air=air, damp=damp, W=W)
        X.append(C.x.astype('f4').copy()); Y.append((P.solid(M, A.face(t), sw.step(P.H.joint(M, 'head'), dt, np.asarray(wind(t))*.5)) if isinstance(P, Figure) else P.solid(M)).astype('f4')); K.append(np.stack([M[P.bone(b)] for b in ('wrist.L', 'wrist.R', 'head', 'spine01')]))
        if i % 60 == 0: print(name, i, N, round(time.time()-t00, 1), 's', 'max v', round(float(np.linalg.norm(C.v, axis=1).max()), 1), flush=True)
    J = [P.H.joint(np.eye(4)[None, :3].repeat(len(P.H.par), 0), n) for n in ('wrist.L', 'wrist.R', 'head', 'spine01')]; pj = np.array([[p[a, :, :3]@J[a]+p[a, :, 3] for a in range(4)] for p in K])
    parts = [(n, *C.parts[n], P.look[n]) for n in P.look]; np.savez(O+name+'.npz', X=np.array(X), Y=np.array(Y), K=np.array(K), pj=pj, rf=P.rf, rid=P.rid, ruv=P.ruv, rv=P.rv, parts=np.array(parts, dtype=object), t0=A.T0, wrap=np.array([p[4] for p in parts]), top=P.top, k=P.k); print('saved', name, np.array(X).shape, np.array(Y).shape, round(time.time()-t00, 1), flush=True)
def gaits(P, cz=None): cz = CZ if cz is None else cz; return dict(walk=Gait(P.H, cz, '35_01', lo=28, hi=42), run=Gait(P.H, cz, '09_01'))
if T == 'he':
    P = FIG('he'); CH = np.load(D+'clips_he.npz'); A = act.He(Body(P), gaits(P, CH)); play(P, A, lambda t: (.25*math.sin(t*.9), 0, .35+4.6*S(91.35, 91.6, t)*(1-S(92.3, 93.6, t))+.8*S(92.3, 93, t)), 'he')
if T == 'arrive': P = FIG('he'); CH = np.load(D+'clips_he.npz'); A = act.Arrive(Body(P), gaits(P, CH), CH); play(P, A, lambda t: (.5+.5*math.sin(t*1.1), 0, -.7*S(98, 100, t)), 'arrive')
if T == 'she': P = FIG('she'); A = act.She(Body(P)); play(P, A, lambda t: (1.25+.7*math.sin(t*.8+1), .10, -.5+.3*math.sin(t*1.3)), 'she', W=[1, 1, .8, .8, 1., 1.25, 1.5], air=3.8)
if T == 'crowd':
    P = Person(D+'human.npz', hat=True); A = act.Walker(Body(P), gaits(P)); play(P, A, lambda t: (0, 0, 0), 'crowd', pre=.3); z = dict(np.load(O+'crowd.npz', allow_pickle=True)); n = 32; c = A.cyc; g = lambda Q, t: (lambda f: Q[int(f)]*(1-f % 1)+Q[int(f)+1]*(f % 1))(t*FPS); X, Y = [], []
    for i in range(n):
        u = i/n; t = (2+u)*c; w = S(.75, 1., u); sh = np.array([0, 0, A.v*t]); a = lambda Q: (g(Q, t)-sh)*(1-w)+(g(Q, t-c)-(sh-[0, 0, A.v*c]))*w; X.append(a(z['X'])); Y.append(a(z['Y']))
    z.update(X=np.array(X, 'f4'), Y=np.array(Y, 'f4'), cyc=c, v=A.v); np.savez(O+'crowd.npz', **z); print('cycle', round(c, 3), 's')
if T == 'curtain':
    # two hanging silks, the painting on them; he pulls the inner edge of the right one, the wind of the lantern street does the rest
    he = np.load(O+'he.npz', allow_pickle=True); P = FIG('he'); CH = np.load(D+'clips_he.npz'); B_ = Body(P); A = Alive(act.He(B_, gaits(P, CH)), B_); HT, WD, R, K = 4.45, 4.75, 74, 80; C = Cloth(); y = np.linspace(HT, .03, R); ov = .10
    for j, sg in enumerate((-1, 1)): xs = np.linspace(-sg*ov, sg*WD, K); wv = .035*np.sin(xs*7.5+j); G = np.stack([np.tile(xs, (R, 1)), np.tile(y[:, None], (1, K)), np.tile(ZB+.02*sg+wv, (R, 1))], -1); rest = G.copy(); s_ = np.concatenate([[0], np.cumsum(np.hypot(np.diff(xs), np.diff(wv)))]); rest[..., 0] = s_; rest[..., 2] = 0; C.grid('LR'[j], G, np.where(np.arange(R) < 1, 0, 99.)[:, None]*np.ones((1, K)), grp=1+j, bend=2e-5, rest=rest)
    C.build(3); base = C.x.copy(); t0, t1 = 83., 95.; N = int((t1-t0)*FPS)+1; X = []; oR, _, _, _ = C.parts['R']; rows = np.where(abs(y-1.38) < .13)[0]; ip = np.array([oR+r*K+c for r in rows for c in range(3)]); hp = lambda t: he['pj'][int(np.clip(round((t-he['t0'])*FPS), 0, len(he['pj'])-1))][1]; grab = None
    for i in range(-30, N):
        t = t0+i/FPS; op = S(91.38, 92.5, t); tg = base.copy(); 
        for j, sg in enumerate((-1, 1)): o, r_, k_, _ = C.parts['LR'[j]]; u = np.linspace(0, 1, K); lim = WD; xs = base[o:o+K, 0]; tg[o:o+K, 0] = xs+(sg*WD-xs)*op*(.80 if sg > 0 else .74); tg[o:o+K, 2] = base[o:o+K, 2]+op*.10*np.sin(u*46)
        R_, root, f = A(max(t, t0)); M = bones(P, R_, root, f); a, b, r, m = P.caps(M); hold = None
        if A.grip(t):
            if grab is None: grab = C.x[ip]-hp(t)
            sh = .55**((t-90.98)*12); hold = (ip, grab*sh+hp(t-1/FPS), grab*sh+hp(t))
        g = 11.5*S(91.38, 91.62, t)*(1-S(92.1, 93.6, t)); br = .35*math.sin(t*.7); C.advance(tg, (a, b, r*1.15, np.full(len(m), 6)), 1/FPS, 26, wind=(.12*g*0, .28*g, br+g+.9*S(92.5, 93, t)), gust=.8, air=2.6, damp=.7, thick=.02, hold=hold, pull=.6)
        if i >= 0: X.append(C.x.astype('f4').copy())
        if i % 60 == 0: print('curtain', i, N, round(time.time()-t00, 1), flush=True)
    np.savez(O+'curtain.npz', X=np.array(X), parts=np.array([('L', *C.parts['L']), ('R', *C.parts['R'])], dtype=object), t0=t0, R=R, K=K); print('saved curtain', np.array(X).shape, round(time.time()-t00, 1))
if T == 'hall':
    for nm, girl in (('hallm', False), ('hallf', True)):
        P = Person(D+'human.npz', girl=girl, dress='ru' if girl else 'robe'); B = Body(P); R, root, Y = B.stand(0., (0, 0, 0), 0, seed=2., live=0); [B.hand(R, root, q, (x*P.k, .80, .12), 1, pole=(x, 0, -1)) for q, x in (('Left', .24), ('Right', -.24))]; M = bones(P, R, root, dict(L=act.SOFT, R=act.SOFT)); np.savez(O+nm+'.npz', Y=P.solid(M)[None].astype('f4'), rf=P.rf, rid=P.rid, ruv=P.ruv, rv=P.rv, top=P.top, k=P.k, X=np.zeros((1, 0, 3), 'f4'), parts=np.array([], dtype=object), t0=0.)
    print('saved hall')
