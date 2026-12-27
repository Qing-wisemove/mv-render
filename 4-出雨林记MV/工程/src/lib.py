"""Shared by all shots: time curves, song pulses, poses, common scene parts."""
import numpy as np, os, meshes as m
from math import *
D = os.path.dirname(os.path.abspath(__file__)); _p = D+'/song.npz'; SG = np.load(_p if os.path.exists(_p) else D+'/../数据/song.npz'); SG = {k: SG[k] for k in SG.files}; BAR = SG['bar']
def sm(a, b, x): x = min(max((x-a)/(b-a), 0.), 1.); return x*x*(3-2*x)
def lerp(a, b, k): return np.asarray(a, float)*(1-k)+np.asarray(b, float)*k
def key(t, *k):
    """smooth keyframes: (time, value) pairs"""
    if t <= k[0][0]: return np.asarray(k[0][1], float)
    for (a, x), (b, y) in zip(k, k[1:]):
        if t <= b: return lerp(x, y, sm(a, b, t))
    return np.asarray(k[-1][1], float)
def spline(t, *k):
    """Catmull-Rom through (time, value): constant glide instead of stop and go"""
    T = [a for a, _ in k]; V = [np.asarray(v, float) for _, v in k]; t = min(max(t, T[0]), T[-1]); i = max(0, min(len(T)-2, int(np.searchsorted(T, t, 'right'))-1)); h = T[i+1]-T[i]; u = (t-T[i])/h
    d = lambda j: (V[min(j+1, len(V)-1)]-V[max(j-1, 0)])/(T[min(j+1, len(T)-1)]-T[max(j-1, 0)]); return (2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*d(i)+(-2*u**3+3*u*u)*V[i+1]+(u**3-u*u)*h*d(i+1)
def clock(t, *k):
    """rain clock: rate keyframes (linear) -> (tau, rate)"""
    T = np.array([a for a, _ in k]); R = np.array([b for _, b in k]); s = T[0]+0.; tau = 0.
    if t <= T[0]: return t, R[0]
    tau = T[0]
    for a, b, x, y in zip(T, T[1:], R, R[1:]):
        if t >= b: tau += (x+y)/2*(b-a)
        else: u = (t-a)/(b-a); r = x+(y-x)*u; return tau+(x+r)/2*(t-a), r
    return tau+R[-1]*(t-T[-1]), R[-1]
def env(n, t): i = min(max(int(t*60), 0), len(SG[n])-1); return float(SG[n][i])
def hit(t, kind='kick', dec=7., thr=.35):
    """decaying pulse of the last strong drum hits"""
    a = SG[kind]; a = a[(a[:, 1] > thr) & (a[:, 0] <= t) & (a[:, 0] > t-1.2)]; return float(min((a[:, 1]*np.exp(-(t-a[:, 0])*dec)).sum(), 1.3)) if len(a) else 0.
def shake(t, a=.01, f=.7): return np.array([sin(t*f*2.1+1)+.5*sin(t*f*5.3), .7*sin(t*f*2.7+2)+.4*sin(t*f*6.1+1), .5*sin(t*f*1.9)])*a
_F = {}
def forest(key, *a, **k):
    if key not in _F: _F[key] = m.forest(*a, **k)
    return _F[key]
riv = lambda x, z: abs(x-2.2*sin(z*.09))-3.4
COLD, WARM, FIRE, MOONC = np.array([.55, .72, 1.]), np.array([1., .80, .52]), np.array([1., .50, .23]), (.5, .68, 1.)
def moon(d=(.25, -.4, .85), p=.09, c=MOONC): return dict(type='dir', dir=d, col=c, pow=p)
def lamp(hu, B, W, pw=30, dn=-.10, ang=17, slot=0, side=0., up=.15):
    """headlamp from the head bone; side turns the beam"""
    h = (W@np.r_[hu.joint(B, 'head'), 1])[:3]+[0, up, 0]; f = W[:3, :3]@(B[hu.ix['head'], :, :3]@np.array([sin(side), 0, cos(side)])); f = f/np.linalg.norm(f); f = np.array([f[0], f[1]*.35+dn, f[2]]); f /= np.linalg.norm(f); return h, f, dict(type='spot', pos=h+f*.2, dir=f, ang=ang, col=WARM, pow=pw, soft=.45, shadow=1, near=.05)
def rain(eye, tgt, far=((0, 11, -10), (26, 11, 26)), nn=700000, nf=2600000, r=(.0016, .0021), v=8.5):
    e, f = np.asarray(eye, float), np.asarray(tgt, float); f = (f-e)/np.linalg.norm(f-e); return [(e+f*5.5, (6.5, 5.5, 6.5), nn, r[0], v), (far[0], far[1], nf, r[1], v)]
BEAD = {12: (90000, .0012, 1.7, .12), 13: (120000, .0010, 1.6, .02), 14: (20000, .0007, 2., .05), 15: (4000, .0012, 1.5, .1), 2: (22000, .0045, 2.2, .1), 3: (160000, .0011, 1.6, .25), 4: (200000, .0012, 1.7, .25), 5: (9000, .0017, 1.3, .2), 6: (60000, .010, 1.6, .2), 7: (5000, .0014, 1.6, .05), 8: (90000, .0030, 1.6, .1), 9: (250000, .0011, 1.6, .15), 10: (9000, .0018, 1.4, .05)}
TINT = {12: (1., .62, .26, 2.2), 13: (1, .97, .9, 2.), 14: (1., .13, .10, 2.4), 15: (1., .40, .55, 2.), 0: (0, 0, 0, 0), 2: (.80, 1.06, .96, 5.), 3: (1., 1., 1., 1.4), 4: (1., .30, .24, 1.7), 5: (1, 1, 1, 1.2), 6: (1, 1, 1, 6.), 7: (1., .72, .32, 2.), 8: (1, 1, 1, 3.), 9: (1, 1, 1, 1.), 10: (.55, 1., .72, 1.)}
def base(t, eye, tgt, **k):
    d = dict(t=t, sat=.84, eye=np.asarray(eye, float)+shake(t), tgt=np.asarray(tgt, float), tau=t, dtau=1/48, fov=45, focus=6, apr=.006, rdir=(.06, -1, .04), haze=(.02, 60, .04), expo=1., gain=60., dcol=(.33,)*3, amb=(.010, .014, .020), beads=BEAD, tint=TINT, poses=None, ra=((0, 0, -10), 34.), rb=((0, 1, 0), 2.), splash=((1800000, .0034, .34, 1.7), (200000, .0010, .22, 1.15)), spec=(.014, 1., .3), inst=[], lights=[]); d.update(k)
    if 'drops' not in d: d['drops'] = rain(eye, tgt)
    return d
def steps(t0, t1, z0, v, x=0., sgn=-1, T=.62, n=24, now=None, w=.11, amp=1.):
    """ring sources where feet meet the water: (x, z, age, strength)"""
    o = []; k = int((now-t0)/T)
    for i in range(k, max(k-n, -1), -1):
        a = t0+i*T
        if a <= min(now, t1): o.append((x+w*(1 if i % 2 else -1), z0+sgn*v*(a-t0), now-a, amp))
    return o
# ---- poses
def limb(hu, R, s, x, arm=None, fore=None, hand=None, up=None, leg=None, foot=None):
    for j, d in (('Arm', arm), ('ForeArm', fore), ('Hand', hand), ('UpLeg', up), ('Leg', leg)):
        if d is not None: hu.aim(R, s+j, (d[0]*x, d[1], d[2]))
    if foot is not None: R[hu.J[s+'Foot']] = hu.rot((1, 0, 0), foot); R[hu.J[s+'ToeBase']] = hu.rot((1, 0, 0), foot*1.1)
LR = (('Left', 1), ('Right', -1))
NOW = [0.]                                                            # song time of the frame being drawn, set by shots.scene
def _n(f, p): t = NOW[0]; return .6*sin(6.2832*f*t+p)+.4*sin(6.2832*f*1.73*t+p*2.3)
def alive(hu, R, k=1., breath=1., arms=1., seed=0.):
    """nobody holds a pose like a statue: breathing from the chest up, small shifts of balance, the head and hands last"""
    b = sin(6.2832*.27*NOW[0]+seed)*breath
    for i, (j, a, c) in enumerate((('LowerBack', .5, .3), ('Spine', .8, .8), ('Spine1', 1.0, 1.7), ('LeftShoulder', .8, 2.4), ('RightShoulder', .8, 2.4), ('Neck', 1.1, -.5), ('Neck1', 1.5, -.9), ('Head', 2.2, -1.2), ('LeftArm', 1.2*arms, .7), ('RightArm', 1.2*arms, .7), ('LeftForeArm', 1.6*arms, .4), ('RightForeArm', 1.6*arms, .4), ('LeftHand', 2.6*arms, 0), ('RightHand', 2.6*arms, 0))):
        p = seed*1.7+i*.9; R[hu.J[j]] = hu.rot((1, 0, 0), k*a*_n(.21, p)-c*b*.6)@hu.rot((0, 0, 1), k*a*.8*_n(.17, p+2.))@hu.rot((0, 1, 0), k*a*.7*_n(.13, p+4.))@R[hu.J[j]]
    return R
RELAX = {'1': 12, '2': 24, '3': 27, '4': 30, '5': 33}
def bound(hu, R, s, x, push=0.):
    """one arm of a man hung by the wrists: his weight draws the collar bones up to the ears and the arms almost straight; the hands droop over the rope"""
    R[hu.J[s+'Shoulder']] = hu.rot((0, 0, 1), 36*x)@hu.rot((1, 0, 0), 4); limb(hu, R, s, x, (-.12, 1, .10+push), (-.40, 1, -.05), (-.12, .80, .62+.06*x))
def hanging(hu, t, breath=0., raise_=0.):
    R = hu.rest(); sw = 3*sin(t*.9)
    for s, x in LR: bound(hu, R, s, x); limb(hu, R, s, x, None, None, None, (.05, -1, .05+.05*x), (.0, -1, -.14-.07*x), 48)
    for j, a in (('LowerBack', 2), ('Spine', 4), ('Spine1', 7), ('Neck', 24-raise_*18), ('Neck1', 38-raise_*32), ('Head', 47-raise_*44)): R[hu.J[j]] = hu.rot((1, 0, .12), a)
    for j, l, a in (('Hips', .18, 1.0), ('LowerBack', .12, .7), ('LeftUpLeg', .42, 2.4), ('RightUpLeg', .50, 2.2), ('LeftLeg', .75, 3.8), ('RightLeg', .85, 3.4), ('LeftFoot', 1.0, 4.5), ('RightFoot', 1.1, 4.2), ('LeftToeBase', 1.05, 4.8), ('RightToeBase', 1.15, 4.5)): R[hu.J[j]] = hu.rot((1, 0, 0), a*sin((t-l)*1.31+.6))@hu.rot((0, 0, 1), a*.8*sin((t-l)*.8))@R[hu.J[j]]
    alive(hu, R, .5+.5*raise_, .35+.8*raise_, .25)
    B = hu.bones(R, [0, 1, 0], lid=18-28*raise_, finger=RELAX); w = (hu.joint(B, 'wrist.L')+hu.joint(B, 'wrist.R'))/2; return B, w
def kneel(hu, bend=28, head=30, hands=0.):
    R = hu.rest()
    for j, a in (('LowerBack', bend*.35), ('Spine', bend*.7), ('Spine1', bend), ('LeftShoulder', bend), ('RightShoulder', bend), ('Neck', bend+head*.3), ('Neck1', bend+head*.6), ('Head', bend+head)): R[hu.J[j]] = hu.rot((1, 0, 0), a)
    limb(hu, R, 'Left', 1, (.25, -.95, .35), (-.12, -.55, .85), (-.2, -.3, 1), (.12, -.10, 1), (.0, -1, -.06), 0); limb(hu, R, 'Right', -1, (.22, -1, .12), (.0, -.9, .42), (0, -.8, .5), (.08, -1, .08), (0, -.12, -1), 70)
    if hands:
        for s, x in LR: limb(hu, R, s, x, (.22, -.75, .62), (-.30, -.30, 1), (-.35, -.05, 1))
    alive(hu, R, 1., 1.1, .35 if hands else .8, 1.); return hu.bones(R, [0, .50+.006*_n(.21, 1.)-.004*sin(6.2832*.27*NOW[0]+1.), 0], finger={'1': 8, '2': 10, '3': 10, '4': 10, '5': 10})
def lying(hu, fist=0., head=0., lid=18, mouth=0.):
    """on the back; the body frame is upright, turn it with LIE"""
    R = hu.rest()
    limb(hu, R, 'Left', 1, (.42, -1, -.05), (.25, -1, .12), (.1, -1, .1), (.10, -1, 0), (.05, -1, -.03), 40); limb(hu, R, 'Right', -1, (.5, -1, -.05), (.4, -1, .1), (.2, -1, .1), (.14, -1, .10), (.02, -1, -.20), 40)
    if fist: a = fist; hu.aim(R, 'RightArm', (-.42*(1-a)-.12*a, -(1-a)-.05*a, a*1.)); hu.aim(R, 'RightForeArm', (-.3*(1-a)-.02*a, -(1-a)+.16*a, a*1.+.1)); hu.aim(R, 'RightHand', (-.2*(1-a), -(1-a)+.1*a, a*1.+.1))
    R[hu.J['Head']] = hu.rot((0, 1, 0), head); R[hu.J['Neck1']] = hu.rot((0, 1, 0), head*.6); alive(hu, R, .35, .9, .5, 2.); return hu.bones(R, [0, .95, 0], lid=lid, finger={'1': 30*fist, '2': 55*fist, '3': 55*fist, '4': 55*fist, '5': 55*fist} if fist else {'2': 9, '3': 11, '4': 13, '5': 15, '1': 5})
def LIE(x, y, z, ry=0., s=1.): return m.M((x, y, z), ry, s, rx=-pi/2)
def carry(hu, t, rate=.72):
    """me bent under you: returns (bones me, bones you, matrix of you relative to me, metres walked)"""
    R, h, d = hu.walk(t, up=.25, rate=rate)
    for s, x in LR: limb(hu, R, s, x, (.42, -.86, -.12), (-.10, -.42, .72), (-.5, -.2, .8))
    A = hu.bones(R, [0, h, 0], finger={'1': 12, '2': 20, '3': 20, '4': 20, '5': 20}); Q = hu.rest(); lean = 30
    for j, a in (('Hips', lean-6), ('LowerBack', lean), ('Spine', lean+4), ('Spine1', lean+8), ('LeftShoulder', lean+8), ('RightShoulder', lean+8), ('Neck', lean+30), ('Neck1', lean+42), ('Head', lean+48)): Q[hu.J[j]] = hu.rot((0, 0, 1), 9*(a-lean)/48)@hu.rot((1, 0, 0), a)
    sw = .05*sin(t*5.); 
    for s, x in LR: limb(hu, Q, s, x, (.10, -.62, .95), (-.16, -1, .22+sw), (-.05, -1, .1+sw), (.42, -.42, .9), (.05, -1, -.18+sw*x), 40)
    w = lambda l, p=1.: sin((d/.70-l)*3.14159*p)
    for j, l, a in (('Spine1', .12, 1.2), ('Neck', .30, 3.0), ('Neck1', .36, 4.0), ('Head', .44, 5.5), ('LeftArm', .30, 3.), ('RightArm', .42, 3.), ('LeftForeArm', .55, 6.), ('RightForeArm', .65, 6.), ('LeftHand', .75, 9.), ('RightHand', .85, 9.), ('LeftLeg', .40, 5.), ('RightLeg', .55, 5.), ('LeftFoot', .65, 6.), ('RightFoot', .80, 6.)): Q[hu.J[j]] = hu.rot((1, 0, 0), a*w(l, 2.))@hu.rot((0, 0, 1), a*.7*w(l))@Q[hu.J[j]]
    C = hu.joint(A, 'spine02'); P = hu.bones(Q, C+np.array([0, -.12, -.27]), lid=16); return A, P, d
def spiral(n, t, r0=3.6, dr=1.45, gap=1.02, v=.55):
    """a queue of dancers coiled like a snake; arc-length spaced, creeping inwards"""
    o = []; b = dr/(2*pi); th = r0/b
    for i in range(n): r = b*th; o.append((r, th-v*t/r)); th += gap/r
    return o

KEPT = {}
def cast_of(name, n, where, eyes, r, ts):
    """indices of the dancers who never come nearer than r to the lens (or to a kept-clear spot) during the whole shot. where(i, t), eyes(t) -> [(x, z), ...]"""
    if name not in KEPT:
        E = [[(float(a), float(b)) for a, b in eyes(t)] for t in ts]; KEPT[name] = {i for i in range(n) if all(hypot(p[0]-a, p[1]-b) > r for t, Q in zip(ts, E) for p in (where(i, t),) for a, b in Q)}
    return KEPT[name]
def bonds(B, W, hu, mat=8):
    """rope wound round both wrists, so one sees what holds the arms up: instances of the 'coil' mesh"""
    a, b = (np.array((W@np.r_[hu.joint(B, 'wrist.'+k), 1])[:3], float) for k in 'LR'); c = (a+b)/2; w = float(np.linalg.norm(a-b)); y = W[:3, :3]@np.array([0, 1., 0]); return [('coil', m.M(c-y*(.035-.022*i), .4*i, (1.+w*7.5, 1., 1.), rz=.10*(i-1)), mat, -1, ()) for i in range(4)]
