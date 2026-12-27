"""act.py : what the people do. Motion capture for walking and running, set poses with weight shift, breathing and lag for the rest, two-bone reach for hands and feet.
World: metres, y up. The stage: he faces the hall (+z), the painted backdrop hangs at z = ZB, the lantern street runs on behind it towards -z."""
import numpy as np, math, os
from human import Human
D = os.environ.get('DATA', os.path.dirname(os.path.abspath(__file__))+'/../数据')+'/'; ZB = -2.95; rot = Human.rot
def S(a, b, x): u = min(max((x-a)/(b-a), 0.), 1.); return u*u*(3-2*u)
def E5(a, b, x): u = min(max((x-a)/(b-a), 0.), 1.); return u*u*u*(u*(u*6-15)+10)
def key(t, *K):
    """smooth path through (time, value) keys, flat at repeated values (monotone tangents)"""
    T = np.array([k[0] for k in K], float); Y = np.array([np.atleast_1d(np.asarray(k[1], float)) for k in K]); i = int(np.clip(np.searchsorted(T, t)-1, 0, len(T)-2)); s = np.diff(Y, axis=0)/np.diff(T)[:, None]; m = np.zeros_like(Y)
    for j in range(1, len(T)-1): a, b = s[j-1], s[j]; m[j] = np.where(a*b > 0, 2*a*b/np.where(abs(a+b) < 1e-9, 1, a+b), 0)
    h = T[i+1]-T[i]; u = min(max((t-T[i])/h, 0), 1); r = (2*u**3-3*u**2+1)*Y[i]+(u**3-2*u**2+u)*h*m[i]+(-2*u**3+3*u**2)*Y[i+1]+(u**3-u**2)*h*m[i+1]; return r if r.size > 1 else float(r[0])
def wob(t, s, f=.37): return .55*math.sin(t*f*6.283+s*2.4)+.30*math.sin(t*f*1.73*6.283+s*5.1)+.15*math.sin(t*f*3.1*6.283+s*1.3)
def blend(A, B, w):
    """between two sets of rotations"""
    if w <= 0: return A
    if w >= 1: return B
    M = A*(1-w)+B*w; u, _, v = np.linalg.svd(M); d = np.linalg.det(u@v); u[..., :, 2] *= d[..., None]; return u@v
class Gait:
    """endless loop cut from a clip, straightened to +z"""
    def __init__(s, H, z, n, f0=None, per=None, lo=16, hi=30):
        Q, r = z['q_'+n].astype(np.float32), z['r_'+n]; R = Human.q2m(Q); N = len(R)
        if per is None: per, f0 = min(((np.abs(R[f+p]-R[f]).mean()+np.abs(R[f+p-1]-R[f-1]).mean(), p, f) for p in range(lo, hi) for f in range(5, N-p-2)))[1:]
        d = r[f0+per]-r[f0]; h = math.atan2(d[0], d[2]); Y = rot((0, 1, 0), -math.degrees(h)); s.L = float(np.hypot(d[0], d[2])); s.per, s.f0 = per, f0; X = np.arange(per+1); s.R = np.array([Y@blend(R[f0+i], R[f0-min(per-i, f0)], S(.8, 1., i/per)*.5+.5*S(.9, 1.0, i/per)*0) if i > .8*per and f0-(per-i) >= 0 else Y@R[f0+i] for i in X])
        s.R[-1] = s.R[0]; k = np.linspace(0, 1, per+1)[:, None]; p = (r[f0:f0+per+1]-r[f0])@Y.T; p[:, [0, 2]] -= k*p[-1][[0, 2]]; y = r[f0:f0+per+1, 1]; s.y = y-(y[-1]-y[0])*k[:, 0]; s.o = p; print('gait', n, 'f0', f0, 'per', per, 'len', round(s.L, 2), 'speed', round(s.L*30/per, 2))
    def at(s, dist): c = dist/s.L; q = (c-math.floor(c))*s.per; i = min(int(q), s.per-1); a = q-i; return blend(s.R[i], s.R[i+1], a), s.y[i]*(1-a)+s.y[i+1]*a, s.o[i]*(1-a)+s.o[i+1]*a
class Body:
    def __init__(s, P):
        s.P = P; H = s.H = P.H; s.J = H.J; s.k = P.k; x = lambda n, t=False: (H.tail if t else H.head)[H.ix[n]].astype(float); s.x = x
        s.arm = {g: (np.linalg.norm(x('lowerarm01'+g)-x('upperarm01'+g)), np.linalg.norm(x('wrist'+g)-x('lowerarm01'+g))) for g in ('.L', '.R')}; s.leg = {g: (np.linalg.norm(x('lowerleg01'+g)-x('upperleg01'+g)), np.linalg.norm(x('foot'+g)-x('lowerleg01'+g))) for g in ('.L', '.R')}; s.hip0 = float(H.head[0][1]); s.ank = float(x('foot.L')[1]); s.palm = {}
        for g, sg in (('.L', 1), ('.R', -1)): a_ = x('finger3-1'+g)-x('wrist'+g); b_ = x('finger2-1'+g)-x('finger5-1'+g); n_ = np.cross(a_, b_); n_ /= np.linalg.norm(n_); s.palm[g] = n_*(1 if n_@np.array([-sg, -1., 0]) > 0 else -1)
    def fk(s, R, root, n): M = s.H.bones(R, root); return [s.H.joint(M, q).astype(float) for q in n]
    def two(s, R, a, b, A, T, l, pole, base):
        """aim limb a, b so that its end sits on T"""
        d = T-A; L = min(max(np.linalg.norm(d), abs(l[0]-l[1])+.02), (l[0]+l[1])*.995); d = d/(np.linalg.norm(d)+1e-9); c = (L*L+l[0]**2-l[1]**2)/(2*L); h = math.sqrt(max(l[0]**2-c*c, 0)); p = np.asarray(pole, float); p = p-d*(p@d); p /= np.linalg.norm(p)+1e-9; e = d*c+p*h; s.H.aim(R, a, e, base); s.H.aim(R, b, d*L-e, base)
    def spine(s, R, Y, lean=0., side=0., twist=0., hy=0., hp=0., hr=0.):
        """bend added on top of what is there; degrees in the frame of the heading Y"""
        for j, w in (('LowerBack', .3), ('Spine', .65), ('Spine1', 1.), ('LeftShoulder', 1.), ('RightShoulder', 1.), ('LeftArm', 1.), ('LeftForeArm', 1.), ('LeftHand', 1.), ('RightArm', 1.), ('RightForeArm', 1.), ('RightHand', 1.), ('Neck', 1.), ('Neck1', 1.), ('Head', 1.)):
            Q = rot((0, 1, 0), twist*w)@rot((1, 0, 0), lean*w)@rot((0, 0, 1), side*w)
            if j in ('Neck', 'Neck1', 'Head'): f = dict(Neck=.3, Neck1=.6, Head=1.)[j]; Q = rot((0, 1, 0), hy*f)@rot((0, 0, 1), hr*f)@rot((1, 0, 0), hp*f)@Q
            R[s.J[j]] = Y@Q@Y.T@R[s.J[j]]
    def hand(s, R, root, side, T, w=1., pole=(0, -1, -.4), roll=None, bend=0., Y=np.eye(3), palm=(0, -1, 0)):
        """bring a wrist to T (world) with weight w; palm = where the palm looks (frame Y), bend = flexion towards the palm"""
        g = '.L' if side == 'Left' else '.R'; A = s.fk(R, root, ['upperarm01'+g])[0]; Q = R.copy(); s.two(Q, side+'Arm', side+'ForeArm', A, np.asarray(T, float), s.arm[g], Y@np.asarray(pole, float), R[s.J['Spine1']]); f = Q[s.J[side+'ForeArm']]; ax = f@s.H.rd[s.J[side+'ForeArm']]; n0 = f@s.palm[g]; n0 -= ax*(n0@ax); n0 /= np.linalg.norm(n0); n1 = Y@np.asarray(palm, float); n1 = n1-ax*(n1@ax); n1 /= np.linalg.norm(n1)+1e-9; roll = math.degrees(math.atan2(np.cross(n0, n1)@ax, n0@n1)); roll = min(max(roll, -150), 150); Q[s.J[side+'ForeArm']] = rot(ax, roll*.5)@f; Q[s.J[side+'Hand']] = rot(np.cross(ax, n1), bend)@rot(ax, roll)@f
        for j in ('Arm', 'ForeArm', 'Hand'): R[s.J[side+j]] = blend(R[s.J[side+j]], Q[s.J[side+j]], w)
    def stand(s, t, pos, yaw, sx=0., sz=0., dip=0., feet=((.10, .05, 14), (-.10, -.04, -16)), seed=0., live=1.):
        """standing on two planted feet with the weight moving over them -> R, root, Y"""
        Y = rot((0, 1, 0), yaw); R = np.tile(Y, (23, 1, 1)); k = s.k; pos = np.asarray(pos, float); br = math.sin(t*1.55+seed); sx += live*.012*wob(t, seed, .16); sz += live*.008*wob(t, seed+3, .13); root = pos+Y@np.array([sx, 0, sz])+np.array([0, s.hip0-.012-dip+live*.0035*br, 0])
        R[s.J['Hips']] = Y@rot((0, 0, 1), -sx*60)@rot((0, 1, 0), wob(t, seed+5, .11)*2*live)
        s.spine(R, Y, lean=live*(-1.1*br+wob(t, seed+1, .14)), side=sx*75+live*.8*wob(t, seed+2, .17), twist=live*1.5*wob(t, seed+4, .12), hy=live*2.*wob(t, seed+6, .19), hp=live*1.4*wob(t, seed+7, .23))
        for g, nm, (fx, fz, ya) in (('.L', 'Left', feet[0]), ('.R', 'Right', feet[1])):
            A = s.fk(R, root, ['upperleg01'+g])[0]; F = Y@rot((0, 1, 0), ya); T = pos+Y@np.array([fx*k, 0, fz*k])+np.array([0, s.ank, 0]); s.two(R, nm+'UpLeg', nm+'Leg', A, T, s.leg[g], F@np.array([0, .1, 1.]), Y); 
            for j in ('Foot', 'ToeBase'): R[s.J[nm+j]] = F
        for g, nm, q in (('.L', 'Left', 1), ('.R', 'Right', -1)):
            A = s.fk(R, root, ['upperarm01'+g])[0]; l = sum(s.arm[g]); s.hand(R, root, nm, A+Y@np.array([q*(.085+.010*wob(t, seed+q, .2)*live)*k, -l*.945, (.045+.012*wob(t, seed+3*q, .17)*live)*k]), 1., pole=(q*.35, -.1, -1), palm=(-q, 0, .15), bend=6, Y=Y)
        return R, root, Y
    def lift(s, R, root):
        """keep the lower shoe on the ground"""
        M = s.H.bones(R, root); y = min(min(s.H.joint(M, 'foot'+g, q)[1] for q in (True,)) for g in ('.L', '.R')); return y
# ------------------------------------------------------------------ takes
from figure import HANDS, hmix as fing
SOFT, POINT, GRIP, POLE, PAGE, LET, RUN, PART, SING = [HANDS[k] for k in ('rest', 'pinch', 'grip', 'pole', 'page', 'let', 'run', 'part', 'sing')]
SYL = [(85.04, 85.44), (85.52, 85.84), (85.92, 86.16), (86.16, 86.64), (86.64, 87.04), (87.12, 87.44), (87.44, 87.76), (87.76, 88.2), (88.26, 89.2)]
BLK = {0.: (88.47, 89.02, 90.6, 100.35, 102.98), 1.: (100.50, 102.08)}
def sing(t): return max([0.]+[(.62 if i % 3 else .85)*S(a-.05, a+.07, t)*(1-S(b-.10, b+.04, t)) for i, (a, b) in enumerate(SYL)])
def track(t, K, sd=0.):
    """face keys (time, eye open, gaze x, gaze y, brow, mouth open, smile) -> morph weights; blinks come by themselves"""
    v = key(t, *[(q[0], q[1:]) for q in K]); op, gx, gy, br, mo, sm = v; bl = 0.
    for q in range(0, 9): c = 84.6+sd*1.3+q*(2.63+.31*sd)+.7*math.sin(q*5.1+sd*2.); bl = bl if min([9.]+[abs(c-e) for e in BLK.get(sd, ())]) < 1.15 else max(bl, S(c-.083, c, t) if t < c else 1-S(c, c+.125, t))
    for c in BLK.get(sd, ()): bl = max(bl, S(c-.083, c, t) if t < c else 1-S(c+.04, c+.20, t))
    if sd == 0. and t < 89.3: mo = .10+.90*mo*0+sing(t)*(.62 if t < 87.7 else .34)
    q = (t+sd*.37)/.83; i = math.floor(q); h_ = lambda n: math.sin(n*12.9898+sd*4.1)*43758.5453 % 1-.5; m = min((q-i)*.83/.083, 1); gx += .10*(h_(i-1)*(1-m)+h_(i)*m); gy += .06*(h_(i+40)*(1-m)+h_(i+41)*m)
    cl = max(1-op, bl); return dict(mo={'EYE_Close': min(cl*(1-.55*sm*(sm > .5)), 1), 'EYE_Joy': .16*max(sm-.40, 0)/.35 if sm > .40 else 0., 'MTH_A': mo*.62, 'MTH_O': mo*.18, 'MTH_Fun': sm*1.35, 'MTH_Joy': .18*max(sm-.5, 0)/.3, 'BRW_Joy': sm*1.0, 'BRW_Fun': .3, 'BRW_Sorrow': max(.55-br, 0)*.6}, gaze=((gx-.5)*2, (gy-.5)*2), brow=(br-.5)*1.2)
def fseq(a, b, t, t0, dt=1/24, du=.16, order=(4, 1, 2, 3, 0)):
    """from hand pose a to b, finger after finger (order = which finger starts at which step)"""
    w = [S(t0+order[f]*dt, t0+order[f]*dt+du, t) for f in range(5)]; return tuple(tuple(x*(1-w[f])+y*w[f] for x, y in zip(a[f], b[f])) for f in range(5))+(tuple(x*(1-w[2])+y*w[2] for x, y in zip(a[5], b[5])), a[6]*(1-w[2])+b[6]*w[2])
class He:
    """84.0 .. 98.4 s: sings alone, turns, takes hold of the painting, runs into the lantern tide"""
    T0, T1 = 83.0, 98.4
    def __init__(s, B, G): s.B, s.walk, s.run = B, G['walk'], G['run']; n = 1200; t = np.linspace(s.T0, s.T1, n); v = np.array([s.speed(q) for q in t]); s.tt = t; s.dd = np.concatenate([[0], np.cumsum((v[1:]+v[:-1])/2*np.diff(t))])
    def speed(s, t): return 1.86*S(89.24, 89.80, t)*(1-S(90.80, 91.22, t))+3.75*S(91.75, 92.75, t)
    def dist(s, t): return float(np.interp(t, s.tt, s.dd))
    def yaw(s, t): return key(t, (89.14, 0.), (89.28, -9.), (89.60, -72.), (89.95, -152.), (90.28, -180.), (99, -180.))
    def weave(s, t): return key(t, (89.5, 0.), (90.9, -.36), (91.7, -.36), (92.6, .02), (93.6, -.34), (94.7, .22), (95.9, -.30), (97.1, .25), (98.4, 0.))
    def __call__(s, t):
        B = s.B; d = s.dist(t); yw = s.yaw(t); x = s.weave(t); pos = np.array([x, 0, -d]); v = s.speed(t); go = S(.15, 1.1, v)*(1 if t > 89.3 else 0); r = S(1.6, 3.0, v)*(t > 91)
        # the singer
        sx = key(t, (84, -.030), (85.05, -.034), (85.25, -.046), (85.9, .020), (86.5, .072), (87.3, .040), (88.0, .018), (88.7, .010), (89.08, -.030), (89.5, -.020), (90, 0)); dp = key(t, (84, 0.), (85.0, 0.), (85.17, -.010), (85.6, .006), (86.4, -.004), (87.6, .004), (88.95, .0), (89.22, .034), (89.65, 0.), (91.0, 0.), (91.21, .030), (91.45, .012), (91.8, 0.)); R, root, Y = B.stand(t, pos, yw, sx=sx, dip=dp, seed=1.); hd = key(t, (84, (4., 8., 2.)), (85.3, (2., 5., 0.)), (86.35, (-18., -8., -5.)), (86.9, (-15., -4., -3.)), (87.45, (-6., 8., 0.)), (88.0, (5., 17., 4.)), (88.5, (6., 19., 5.)), (88.86, (5., 16., 4.)), (89.10, (-25., 7., 3.)), (89.45, (-24., 1., 1.)), (89.95, (-4., -3., 0.)), (90.4, (3., -4., 1.)), (91.2, (2., -5., 0)), (91.6, (-6., -8., -2.)), (99, (0, -2, 0)))
        if go < 1: B.spine(R, Y, lean=key(t, (84, 1.), (85.0, 1.5), (85.2, -1.5), (86.3, -5.), (87.0, -3.), (87.9, 4.), (88.6, 5.), (89.3, 0.)), twist=key(t, (84, 0.), (85.05, 0.), (85.22, 7.), (86.2, -25.), (86.75, -20.), (87.7, 4.), (88.7, 5.), (89.15, 0.), (89.4, -10.), (90.0, 0.)), hy=hd[0], hp=hd[1], hr=hd[2], side=key(t, (84, 0.), (85.15, -2.), (86.15, 6.5), (86.7, 5.), (87.6, -1.5), (88.6, -2.), (89.2, 0.)))
        if go > 0:
            Y = rot((0, 1, 0), yw); Rw, yw_, ow = s.walk.at(d); Rr, yr, or_ = s.run.at(d); G = blend(Rw, Rr, r); yy = (yw_*(1-r)+yr*r)*1.0; of = (ow*(1-r)+or_*r)*.8; G = Y@G; R = blend(R, G, go); root = root*(1-go)+(pos+Y@np.array([of[0], 0, of[2]])+np.array([0, yy, 0]))*go
            tw = math.degrees(math.atan2(s.weave(t+.05)-s.weave(t-.05), .1*max(v, .5))); B.spine(R, Y, lean=(2+10*r)*go, side=tw*.75*r, twist=6*wob(t, 3., .62)*r, hy=hd[0]*(1-r)*go+key(t, (92.4, 0.), (93.1, 10.), (93.5, 9.), (93.68, -9.), (94.3, -8.), (94.62, 6.), (95.05, 7.), (95.2, -10.), (95.8, -9.), (95.98, 9.), (96.5, 8.), (96.66, -4.), (98.4, -3.))*r, hp=-7*r, hr=0)
        L = lambda p: pos+Y@np.asarray(p, float); fl, fr = SOFT, SOFT
        # left hand: the open score in front of the chest, lowered when he turns
        w = 1-S(89.35, 90.05, t); lt = key(t, (84, (.200, 1.085, .285)), (85.7, (.196, 1.092, .282)), (86.5, (.215, 1.120, .262)), (87.3, (.202, 1.088, .284)), (88, (.200, 1.085, .285)), (89.1, (.200, 1.085, .285)), (89.9, (.24, .93, .12)))
        if w > 0: B.hand(R, root, 'Left', L(lt+[0, .006*math.sin(t*1.55+.4), 0]), w, pole=(.8, -1, -.5), palm=(-.25, -1, .15), bend=10, Y=Y); fl = fing(SOFT, PAGE, w)
        # right hand: rises from the page, opens to the hall, comes back and waits over the corner of the page
        w = 1-S(89.4, 90.0, t); rt = key(t, (84, (-.17, 1.10, .27)), (85.0, (-.17, 1.108, .27)), (85.2, (-.145, 1.095, .245)), (85.55, (-.27, 1.31, .345)), (86.05, (-.47, 1.445, .27)), (86.42, (-.535, 1.478, .165)), (86.62, (-.525, 1.430, .165)), (86.88, (-.44, 1.37, .25)), (87.32, (-.29, 1.29, .335)), (87.85, (-.208, 1.192, .322)), (88.06, (-.200, 1.160, .340)), (88.22, (-.197, 1.151, .347)), (88.36, (-.198, 1.153, .345)), (88.46, (-.207, 1.186, .322)), (88.58, (-.214, 1.204, .308)), (88.85, (-.214, 1.190, .311)), (89.1, (-.212, 1.18, .30)), (89.7, (-.23, 1.0, .10)))
        rl = key(t, (84, (0, -1, .1)), (85.3, (0, -1, .2)), (86.0, (.1, -.2, .9)), (86.4, (.2, .9, .5)), (86.9, (.3, .7, .6)), (87.45, (.1, -.5, .8)), (87.9, (.1, -1, .15)), (89.2, (.1, -1, .1)), (90, (.8, -.4, 0))); bd = key(t, (84, 6.), (85.5, 30.), (86.3, -22.), (86.9, -26.), (87.6, 16.), (88.1, 4.), (88.7, 10.), (89.2, 6.), (90, 0.))
        if w > 0: B.hand(R, root, 'Right', L(rt+[0, .008*math.sin(t*1.55+1.), .0]), w, pole=(-.8, -1, -.5), palm=rl, bend=bd, Y=Y); fr = fing(fing(SOFT, SING, S(85.35, 86.2, t)), POINT, S(87.35, 88.05, t)); fr = fseq(fr, LET, t, 88.26, order=(5, 4, 1, 0, 0), dt=1/20); fr = fing(fr, SOFT, S(89.1, 89.6, t))
        # takes the edge of the painting (his right = +x now) and throws it open
        w = S(90.45, 91.0, t)*(1-S(91.80, 92.45, t))
        if w > 0:
            zt = ZB+.10; T = key(t, (90.3, (-.08, 1.06, zt+.80)), (90.72, (.0, 1.24, zt+.24)), (91.0, (.06, 1.37, zt+.03)), (91.21, (.01, 1.31, zt+.09)), (91.36, (.0, 1.30, zt+.12)), (91.54, (.09, 1.45, zt+.20)), (91.70, (.12, 1.47, zt+.23)), (91.84, (.09, 1.36, zt+.30)), (92.02, (-.02, 1.12, zt+.34)), (92.3, (-.10, 1.02, zt+.24)), (92.9, (-.12, 1.02, zt+.10)))-np.array([0, 0, max(d-s.dist(91.84), 0)*(t > 91.84)])
            B.spine(R, Y, twist=key(t, (90.6, 0.), (91.0, -6.), (91.32, 15.), (91.62, -26.), (91.8, -30.), (92.5, 0.)), lean=key(t, (90.6, 0.), (91.24, 6.), (91.6, -6.), (92.0, -2.), (92.4, 0.))); B.hand(R, root, 'Right', T, w, pole=(-.6, -.7, -.2-1.4*S(91.7, 92.2, t)), palm=(.9, 0, .5), bend=key(t, (90.9, 0.), (91.36, 6.), (91.52, 20.), (91.68, -16.), (91.9, 8.), (92.3, 0.)), Y=Y); fr = fing(SOFT, GRIP, S(90.8, 90.98, t)) if t < 91.62 else fseq(GRIP, SOFT, t, 91.70)
        w = S(90.3, 90.9, t)*(1-S(92.1, 92.6, t))
        if w > 0: B.hand(R, root, 'Left', L(key(t, (90.3, (.215, .985, .05)), (91.05, (.215, .990, .06)), (91.25, (.225, 1.0, .12)), (91.50, (.215, 1.03, -.09)), (91.75, (.225, 1.02, -.06)), (92.3, (.21, 1.03, .10)))), w, pole=(.5, -.2, -1), palm=(-1, 0, .1), bend=8, Y=Y)
        if r > 0: fl, fr = fing(fl, RUN, r), fing(fr, RUN, r*S(92.0, 92.4, t))
        # running: arms reach through the lanterns now and then
        for sd, a, b, q in (('Right', 94.85, 95.75, (-.20, 1.30, .40)),):
            B.spine(R, Y, twist=(9 if sd == 'Left' else -9)*S(a-.125, a+.2, t)*(1-S(b-.4, b, t)), side=0); w = S(a, a+.26, t)*(1-S(b-.42, b, t))*.92
            if w > 0: B.hand(R, root, sd, L(np.array(q)+[(.16 if sd == 'Left' else -.16)*S(a+.10, b-.35, t), .03*math.sin((t-a)*3.), -.05*S(a+.2, b, t)]), w, pole=(.6 if sd == 'Left' else -.6, -1, -.3), palm=(.8 if sd == 'Left' else -.8, 0, .7), bend=-14, Y=Y); fl, fr = (fing(fl, PART, w), fr) if sd == 'Left' else (fl, fing(fr, PART, w))
        return R, root, dict(L=fl, R=fr)
    FACE = [(83, .6, .5, .2, .5, .2, 0), (84.9, .62, .5, .2, .5, .25, 0), (86.0, .8, .42, .55, .58, .5, 0), (86.6, .82, .4, .6, .6, .55, 0), (87.1, .62, .4, .3, .5, .35, 0), (87.7, .5, .36, .16, .55, .15, 0), (88.22, .42, .3, .1, .6, 0, 0), (88.62, .5, .3, .12, .6, .05, 0), (88.80, .78, .06, .42, .7, .10, 0), (89.13, .9, .08, .6, .72, .2, 0), (90.5, .9, .5, .6, .7, .15, 0), (92, 1., .5, .6, .7, .4, .1), (94.58, .9, .5, .6, .42, .35, 0), (98.4, .85, .5, .6, .42, .35, 0)]
    def face(s, t): return track(t, s.FACE)
    def grip(s, t): return 90.98 < t < 91.76
    def contact(s, t): return dict(L=1-S(89.2, 89.5, t), R=max(S(87.95, 88.15, t)*(1-S(88.28, 88.5, t)), S(90.85, 91.0, t)*(1-S(91.62, 91.80, t))))
    def loose(s, t): return 1-.80*S(.6, 2.4, s.speed(t))
class Arrive:
    """97.0 .. 105: runs up to the foot of the bridge, stops, looks up; half a beat after her he tilts his head as well"""
    T0, T1 = 96.6, 105.2
    def __init__(s, B, G, z): s.B = B; s.run = G['run']; Q, r = z['q_16_57'].astype(np.float32), z['r_16_57']; s.R = Human.q2m(Q); d = r[30]-r[0]; Y = rot((0, 1, 0), -math.degrees(math.atan2(d[0], d[2]))); s.R = Y@s.R; s.r = r@Y.T; s.end = s.r[-1].copy(); s.t1 = 99.95; s.at_ = np.array([0., 0., 0.]); s.ph = min((sum(np.abs(s.run.at(i/30*3.25+s.run.L*4+p)[0]-s.R[i]).mean() for i in range(2, 13, 2)), p) for p in np.linspace(0, s.run.L, 60))[1]
    def __call__(s, t):
        """clip runs along +z, ends at the origin at t1; then he stands"""
        B = s.B; N = len(s.R)-1; f = N-(s.t1-t)*30; Y = np.eye(3)
        g = lambda q: (lambda i, a: (blend(s.R[i], s.R[min(i+1, N)], a).copy(), s.r[i]*(1-a)+s.r[min(i+1, N)]*a))(int(min(max(q, 0), N-1)), min(max(q, 0), N)-int(min(max(q, 0), N-1))); Rc, q = g(f); rc = np.array([q[0]-s.end[0], q[1], q[2]-s.end[2]]); m = S(0, 14, f)
        if m < 1: d = f/30*3.25; Rr, y, o = s.run.at(d+s.run.L*4+s.ph); rr = np.array([s.r[0, 0]-s.end[0]+o[0], y, s.r[0, 2]-s.end[2]+d+o[2]]); R = blend(Rr, Rc, m); root = rr*(1-m)+rc*m
        else: R, root = Rc, rc
        w = S(99.0, 100.1, t)
        if w > 0:
            sx = key(t, (99, 0.), (99.9, .012), (100.3, .024), (101.6, -.016), (102.75, -.022), (103.25, .012), (103.6, .008), (105, .010)); dp = key(t, (99, 0.), (99.45, .015), (99.72, .042), (100.1, .006), (100.6, 0.)); R3, r3, _ = B.stand(t, s.at_, 0, sx=sx, dip=dp, seed=4., live=1.3); pant = math.exp(-max(t-99.6, 0)/2.2); B.spine(R3, Y, lean=key(t, (99, 3.), (99.5, 4.), (99.80, 10.), (100.14, 4.), (100.5, 2.5), (105, 2.5))+2.6*pant*math.sin(t*7.4), hp=-9-2*pant*math.sin(t*7.4+.6))
            tl = key(t, (102.70, 0.), (102.81, -2.), (103.12, 20.), (103.38, 16.), (104.2, 17.), (105, 16.5)); sd = key(t, (102.84, 0.), (103.24, 4.), (103.5, 3.), (105, 3.4)); B.spine(R3, Y, side=-sd, hr=-tl, hy=key(t, (102.6, 0.), (103.15, -5.), (105, -4.)), hp=key(t, (102.7, 0.), (102.95, 2.), (103.3, 0.))); R = blend(R, R3, w); root = root*(1-w)+r3*w
        L = lambda p: root*[1, 0, 1]+np.asarray(p, float); w = S(100.0, 100.8, t)
        pass
        q = 1-S(99.4, 100.2, t); return R, root, dict(L=fing(SOFT, RUN, q), R=fing(SOFT, RUN, q))
    def loose(s, t): return .2+.8*S(98.9, 99.9, t)
    FACE = [(96.6, .82, .5, .7, .42, .35, 0), (99.5, .9, .5, .75, .6, .4, 0), (99.95, 1., .5, .8, .7, .4, 0), (102.4, .92, .5, .7, .7, .22, 0), (102.75, .95, .5, .72, .74, .14, .0), (103.10, .92, .5, .72, .68, .06, .08), (103.42, .80, .5, .7, .62, .02, .62), (105, .74, .5, .7, .6, 0, .66)]
    def face(s, t): return track(t, s.FACE)
class She:
    """97.0 .. 105: on the bridge behind her fish lantern; leans out and tilts her head"""
    T0, T1 = 96.4, 105.2
    def __init__(s, B): s.B = B
    def lamp(s, t):
        """where the middle of the lantern hangs (her own frame: x left, z forward)"""
        return key(t, (96, (.02, 1.475, .36)), (99.6, (.0, 1.46, .36)), (100.80, (-.01, 1.425, .36)), (101.10, (-.10, 1.35, .355)), (101.40, (-.27, 1.20, .335)), (102.1, (-.36, 1.150, .32)), (105, (-.365, 1.145, .32)))+np.array([.010*math.sin(t*1.9), .008*math.sin(t*2.6+1), 0])
    def __call__(s, t):
        B = s.B; Y = np.eye(3); sx = key(t, (96, -.02), (98, .012), (99.8, -.022), (100.82, -.036), (101.48, .066), (101.88, .056), (103.4, .066), (105, .058)); R, root, _ = B.stand(t, (0, 0, 0), 0, sx=sx, seed=9., feet=((.085, .03, 10), (-.085, -.05, -14)), live=1.1)
        a = key(t, (96, 0.), (100.80, 0.), (100.92, -3.), (101.42, 24.), (101.66, 20.), (102.2, 21.5), (103.2, 19.), (105, 20.)); b = key(t, (96, 0.), (100.90, 0.), (101.0, -1.5), (101.56, 8.5), (101.88, 6.5), (103.5, 7.5), (105, 6.5)); B.spine(R, Y, side=-b, lean=2.+.12*b, twist=key(t, (100.7, 0.), (101.45, 5.), (105, 4.)), hr=-a, hy=key(t, (96, -4.), (100.62, -4.), (101.3, 8.), (102.0, 5.), (105, 6.)), hp=key(t, (96, 5.), (100.66, 6.), (101.2, -2.), (101.6, 1.), (105, 1.)))
        p = s.lamp(t); B.hand(R, root, 'Right', p+[-.015, -.205, -.055], 1, pole=(-.8, -1, -.4), palm=(1, 0, .1), bend=6); w = S(100.55, 101.25, t); lh = (p+[.0, -.300, -.065])*(1-w)+np.array([.205, .895+.006*math.sin(t*1.5), .115])*w; B.hand(R, root, 'Left', lh, 1, pole=(.8, -1, -.5), palm=(-1, -.15*w, .1+.1*w), bend=4+10*w); return R, root, dict(L=fseq(POLE, SOFT, t, 100.5) if t > 100.4 else POLE, R=POLE)
    def contact(s, t): return dict(R=1., L=1-S(100.5, 100.9, t))
    FACE = [(96, .95, .5, .4, .66, 0, .25), (100.6, .95, .45, .4, .70, 0, .3), (100.95, .95, .36, .35, .72, 0, .25), (101.12, .95, .34, .32, .72, 0, .25), (101.45, .96, .36, .34, .78, .05, .66), (101.9, .92, .36, .34, .76, .05, .80), (105, .92, .4, .34, .74, .03, .75)]
    def face(s, t): return track(t, s.FACE, 1.)
class Walker:
    """a man of the crowd with a lantern pole: one walking cycle, sampled when the cloth has settled"""
    def __init__(s, B, G, arm=0): s.B, s.g = B, G['walk']; s.v = 1.15; s.cyc = s.g.L/s.v; s.T0, s.T1 = 0., s.cyc*4
    def __call__(s, t): d = s.v*t; R, y, o = s.g.at(d); R = R.copy(); root = np.array([o[0], y, d+o[2]]); c = np.array([0, 0, d]); q = .02*math.sin(t/s.cyc*4*math.pi); s.B.spine(R, np.eye(3), hp=-4); s.B.hand(R, root, 'Right', c+[-.02, 1.34+q, .30], 1, pole=(-.8, -1, -.3), palm=(1, 0, .2)); s.B.hand(R, root, 'Left', c+[.04, 1.02+q, .27], 1, pole=(.8, -1, -.3), palm=(-1, 0, .2)); return R, root, dict(L=GRIP, R=GRIP)
