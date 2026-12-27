"""corrections, section d: 143.2-204.55 s, s23-s30"""
import sys, numpy as np, meshes as m, layers
from math import *
from lib import *
FIX, SCENE = {}, {}
SH = lambda: sys.modules.get('shots') or sys.modules['__main__']
def shot(n):
    def g(f): SCENE[n] = f; layers.LAYER[n] = lambda *a: None; return f                   # a shot drawn here brings its own layer
    return g
def ex(S, n, v): S['expo'] = v*S.get('expo', 1.)/SH().EX.get(n, 1.); return S            # these shots are exposed by hand: cancel the automatic factor
def U(v): return np.asarray(v, float)/(np.linalg.norm(v)+1e-12)
def need(e, n, f, beads=20000):
    if n not in e.mesh: e.add_mesh(n, *f(), beads=beads)
def poly(A, B, r, c):
    A, B = np.atleast_2d(A), np.atleast_2d(B); n = len(A); return np.c_[A, B, np.broadcast_to(np.asarray(r, float), (n,)), np.broadcast_to(np.asarray(c, float), (n, 3))]
def pts(S, P, lk=0.):
    if len(P): S['pts'] = list(S.get('pts', ()))+[(np.asarray(P, float).reshape(-1, 10), lk)]
def dropbeads(S, *ks): S['beads'] = {k: v for k, v in S['beads'].items() if k not in ks}
def springy(a, w=9., d=3.5): return exp(-a*d)*sin(a*w) if a > 0 else 0.                     # a shove and what is left of it
# ---------------------------------------------------------------- limbs by inverse kinematics
def fr(d, n): d = U(d); n = np.asarray(n, float); n = U(n-d*(n@d)); return np.stack([d, n, np.cross(d, n)], 1)
def two(A, T, a, b, pole):
    v = T-A; L = np.linalg.norm(v); L1 = min(L, (a+b)*.995); v = v/L; T = A+v*L1; x = (a*a-b*b+L1*L1)/(2*L1); h = sqrt(max(a*a-x*x, 0)); p = np.asarray(pole, float); p = U(p-v*(p@v)); return A+v*x+p*h, T
def H_(hu, s): q = '.L' if s == 'Left' else '.R'; return lambda n: hu.head[hu.ix[n+q]]
def arm(hu, R, s, wrist, pole, d=None, k=None, B=None):
    """wrist to a point (body space); d = wrist->knuckles, k = index->little finger"""
    H = H_(hu, s); q = '.L' if s == 'Left' else '.R'; A = hu.joint(B, 'upperarm01'+q); u, f = H('lowerarm01')-H('upperarm01'), H('wrist')-H('lowerarm01'); E, T = two(A, np.asarray(wrist, float), np.linalg.norm(u), np.linalg.norm(f), pole); n0 = np.cross(u, f); n = np.cross(E-A, T-E)
    R[hu.J[s+'Arm']] = fr(E-A, n)@fr(u, n0).T; F = fr(T-E, n)@fr(f, n0).T
    if d is None: R[hu.J[s+'ForeArm']] = F; R[hu.J[s+'Hand']] = F; return
    d0, k0 = H('finger3-1')-H('wrist'), H('finger5-1')-H('finger2-1'); G = fr(d, k)@fr(d0, k0).T; ax = U(T-E); k1 = F@U(k0); a, b = k1-ax*(k1@ax), G@U(k0); b = b-ax*(b@ax); tw = atan2(np.cross(U(a), U(b))@ax, U(a)@U(b)); R[hu.J[s+'ForeArm']] = hu.rot(ax, degrees(tw)*.6)@F; R[hu.J[s+'Hand']] = G
def palm(hu, s): H = H_(hu, s); d0, k0 = H('finger3-1')-H('wrist'), H('finger5-1')-H('finger2-1'); n = np.cross(U(d0), U(k0-U(d0)*(k0@U(d0)))); return 1. if n@(H('finger3-3')-H('finger3-1')) > 0 else -1.
def grip(hu, R, s, P, d, k, pole, B, r=.026):
    """close the hand round something thin through P whose axis is k"""
    d = U(d); k = U(np.asarray(k, float)-d*(np.asarray(k, float)@d)); p = np.cross(d, k)*palm(hu, s); arm(hu, R, s, np.asarray(P, float)-d*.088-p*r, pole, d, k, B)
def leg(hu, R, s, ankle, B, pole=(0, 0, 1), foot=None):
    H = H_(hu, s); q = '.L' if s == 'Left' else '.R'; A = hu.joint(B, 'upperleg01'+q); u, f = H('lowerleg01')-H('upperleg01'), H('foot')-H('lowerleg01'); E, T = two(A, np.asarray(ankle, float), np.linalg.norm(u), np.linalg.norm(f), pole); R[hu.J[s+'UpLeg']] = hu.align(u, E-A); R[hu.J[s+'Leg']] = hu.align(f, T-E)
    if foot is not None: R[hu.J[s+'Foot']] = hu.rot((1, 0, 0), foot); R[hu.J[s+'ToeBase']] = hu.rot((1, 0, 0), foot*.6)
def torso(hu, R, a, head=0., yaw=0., hyaw=0.):
    for j, k in (('Hips', .15), ('LowerBack', .4), ('Spine', .7), ('Spine1', 1.), ('LeftShoulder', 1.), ('RightShoulder', 1.), ('Neck', 1.)): R[hu.J[j]] = hu.rot((0, 1, 0), yaw*k)@hu.rot((1, 0, 0), a*k)
    for j, k in (('Neck1', .5), ('Head', 1.)): R[hu.J[j]] = hu.rot((0, 1, 0), yaw+hyaw*k)@hu.rot((1, 0, 0), a+head*k)
def towards(hu, R, j, d, u):
    """part of the way from where the limb is, along an arc that passes in front of the body"""
    c = U(R[hu.J[j]]@hu.rd[hu.J[j]]); d = U(d); a = acos(min(max(c@d, -1.), 1.)); u = min(max(u, 0.), 1.05)
    if a < .02: return
    if a > 2.6: f = U(c*.0+d*.0+np.array([.0, .0, 1.])); x = U(np.cross(c, f)*.75+U(np.cross(c, d)+1e-9)*.25)
    else: w = max((a-1.6)/1.0, 0.); x = U(U(np.cross(c, d))*(1-.75*w)+U(np.cross(c, [0, 0, 1.]))*.75*w)
    e = hu.rot(x, degrees(a*u))@c; hu.aim(R, j, U(e+(d-hu.rot(x, degrees(a))@c)*u))
FIST = {'1': 18, '2': 46, '3': 48, '4': 48, '5': 48}
def SW(M4, p, r):
    """turn a placed body about a world point"""
    T = np.eye(4); T[:3, :3] = r; T[:3, 3] = np.asarray(p, float)-r@np.asarray(p, float); return (T@M4).astype(np.float32)
# ---------------------------------------------------------------- things
def leafmesh():
    n, k = 22, 9; t = np.linspace(0, 1, n)[:, None]; u = np.linspace(-1, 1, k)[None]; w = .36*np.sin(np.pi*np.clip(t*.94+.04, 0, 1))**.75*(1-.25*t); V = np.stack([t+0*u, .34*t-.42*t**2.2+.42*w*np.abs(u)+.012*np.sin(t*26)*np.abs(u), u*w], -1).reshape(-1, 3); I = np.arange(n*k).reshape(n, k); return V, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
def stemmesh(): t = np.linspace(0, 1, 16); return m.tube(np.stack([.10*np.sin(t*2.6), t, .05*np.sin(t*3.)], -1), .030*(1-.55*t), 7)
def sprout(S, e, p, h, t, open_, low=0., mat=11):
    """a seedling with six leaves; drops make the leaves nod, the great splash presses it down"""
    need(e, 'd_leaf', leafmesh, 6000); need(e, 'd_stem', stemmesh, 3000); sw = .05*sin(t*2.1)+.03*sin(t*5.3)+low*.5; B = m.M(p, .4, 1., rz=-sw); I = [('d_stem', B@m.M((0, 0, 0), 0, h), mat, -1, ())]
    for i, (y, a, l, el) in enumerate(((.40, .3, .34, -.10), (.44, 3.5, .33, -.06), (.66, 1.9, .42, .10), (.72, 5.0, .40, .14), (.95, .9, .36, .42), (1., 3.7, .32, .62))):
        g = open_ if i > 3 else 1.; q = (t*1.7+i*.37) % 1; nod = -.30*exp(-q*5)*sin(q*24)-.05-low*.7; x = np.array([.10*sin(y*2.6), y, .05*sin(y*3.)])*h; I.append(('d_leaf', B@m.M(x, a+.1*sin(t*1.3+i), l*h*1.5*(.35+.65*g), rz=el*(1.5-.5*g)+nod*g), mat, -1, ()))
    S['inst'] = list(S['inst'])+I
def strings(S, t, step, i, top_=16., cut=0., mat=5):
    """threads over their heads: thin, unbroken, a bead of water running down now and then"""
    P = []
    if i <= 0: return
    for k, x in enumerate([q for q in S['inst'] if q[2] == mat and q[0] != 'd_stick'][::step]):
        p = x[1][:3, 3]; y = np.linspace(1.95, top_, 60)+cut*(3+k % 3)*3; X = p[0]+.05*np.sin(y*.9+t*2.2+k); A = np.c_[X, y, np.full(60, p[2])]; P.append(poly(A[:-1], A[1:], .0030, np.array([.75, .88, 1.])*i)); j = int(((t*.45+k*.37) % 1)*58); P.append(poly(A[58-j], A[58-j]-[0, .03, 0], .010, np.array([.8, .92, 1.])*i*3))
    if P: pts(S, np.concatenate(P))
def crowd2(hu, t, n, v, rate=1.15, r0=3.1, seed=0):
    """the dancers: 24 different performances, each at its own speed and size; only the heavy beats pull them down together"""
    sh = SH(); q = []; k = hit(t, dec=6.); r = np.random.default_rng(77+seed).random((24, 4))
    for i in range(24): R, p = hu.mocap(sh.CL[i % 8], 100+i*67+t*30*rate*(.78+.5*r[i, 0]), 0); p = p*[.5, 1, .5]; p[1] -= (.02+.07*r[i, 1])*k; q.append(hu.bones(R, p))
    C = [('they%d' % ((0, 1, 2, 1, 2)[i % 5]), m.M((a*cos(b), 0, a*sin(b)), atan2(-cos(b), -sin(b))+.9*sin(i*2.3), .95+.1*((i*.618) % 1)), 5, (i*7) % 24, (0, 0, 0, (i*.618) % 1)) for i, (a, b) in enumerate(sh.spiral(n, t-80, r0, v=v))]; return q, C

# ================================================================ s23: the great umbrella comes down
UC23, UR = np.array([0, 0, -15.62]), 26.
DRY = '''uniform vec4 UM;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){if(p.y<UM.y+.5&&length(p.xz-UM.xz)<UM.w)c=vec3(0);}'''
@shot('s23')
def _(e, hu, t):
    sh = SH(); th = 146.92; a = max(t-th, 0); y = float(key(t, (143.2, 14.5), (146.55, 9.4))) if t < 146.6 else 9.4-6.0*min((t-146.6)/.32, 1)**2.6+.16*springy(a, 24, 5); im = exp(-a*2.6) if t > th else 0.; dm = m.M((0, y, UC23[2]), .035*(t-143), UR)
    # I look up at it, shrink when it lands, then push my small umbrella back up against the water
    up = sm(145.2, 146.0, t)*(1-sm(146.62, 146.90, t)); down = sm(146.70, 146.98, t)*(1-sm(147.35, 148.35, t)); push = down-.16*springy(max(t-148.0, 0), 5., 2.4); strain = down*.012*sin(t*31)+.004*sin(t*11)
    R = hu.rest(); root = [0, .50-.045*push, 0]; torso(hu, R, 15+15*push+3*sm(148.6, 149.8, t), 24-44*up+10*down, 0, -8*sm(147.6, 148.6, t)); alive(hu, R, .8, 1.1, .3, 1.); limb(hu, R, 'Left', 1, up=(.10, -.10, 1), leg=(.0, -1, -.06), foot=0); limb(hu, R, 'Right', -1, up=(.08, -1, .10), leg=(0, -.12, -1), foot=70)
    give = sm(147.6, 149.0, t); sp = np.array([.10, 0., .98]); P = lerp((.22, .88, .62), (.16, .90, .74), give)+np.array([0, -.20*push+strain, -.05*push]); ax = U(lerp((.02, 1, -.04), (-.02, 1, .17), give)+np.array([.10*down+.03*sin(t*2.3), 0, .03*sin(t*1.7)]))
    BB = hu.bones(R, root); grip(hu, R, 'Left', P, (-.35, .10-.25*down, 1.), -ax, (.30, -1., -.25), BB); arm(hu, R, 'Right', (.0, .575-.03*push, .36), (-1, -.4, -.3), (.45, -.45, .8), (-.5, -.6, -.25), BB); B = hu.bones(R, root, finger={**FIST, '1': 14})
    us = .92; um = np.eye(4, dtype=np.float32); z = U(np.cross([1., 0, 0], ax)); um[:3, 0], um[:3, 1], um[:3, 2] = np.cross(ax, z)*us, ax*us, z*us; um[:3, 3] = P+ax*.56*us
    I = forest('land4', 7, (-60, 60, -60, 40), lambda x, z: hypot(x, z+15)-19 if z < 3 else abs(x)-9)
    eye = spline(t, (143.2, (3.3, .62, 7.6)), (146.92, (2.7, .62, 5.7)), (149.2, (1.75, .66, 3.9)), (151.2, (1.45, .62, 3.15))); tgt = spline(t, (143.2, (.3, 5.6, -6)), (145.8, (.1, 4.3, -5.)), (147.4, (.15, 2.2, -1.2)), (149.2, (.12, .80, .40)), (151.2, (.10, .66, .60)))
    hd = hu.joint(B, 'head')+[0, .10, .08]; L = dict(type='spot', pos=hd, dir=sp+[0, .22, 0]-hd, ang=17, col=WARM, pow=.50*sm(147.8, 149.0, t)+.08, soft=.25, shadow=1, near=.05)
    q = np.arange(24)*2*pi/24+.035*(t-143); u = np.linspace(.04, 1, 60)[None]; rr = .62*UR*u; X = np.stack([rr*np.cos(q)[:, None], (.30*(1-u**1.25)-.031)*UR+y+0*q[:, None], UC23[2]+rr*np.sin(q)[:, None]], -1); w = np.random.default_rng(6).random((24, 59)); w = (.10+.75*w**3)*(1-.55*u[:, 1:]); rib = poly(X[:, :-1].reshape(-1, 3), X[:, 1:].reshape(-1, 3), .011+.010*w.ravel(), np.array([.62, .80, 1.])*w.reshape(-1, 1))
    b = np.linspace(0, 2*pi, 700); Y = np.stack([.62*UR*np.cos(b), y+0*b, UC23[2]+.62*UR*np.sin(b)], -1); w = (.5+.5*np.sin(b[1:]*31+t*1.7))*(.5+.5*np.sin(b[1:]*83-t*2.3+1.)); Y[:, 1] -= .05*np.abs(np.sin(b*12)); rim = poly(Y[:-1], Y[1:], .012+.012*w, np.array([.75, .9, 1.])*(.12+.38*w[:, None]))
    S = base(t, eye, tgt, fov=58-14*sm(147.4, 150.4, t), focus=np.linalg.norm(eye-[.1, .7, .7]), apr=.005, nearfade=2.2, rdir=(0, -1, .02), ra=((0, 0, -6), 36.), rb=((.08, .7, .55), 1.3), lights=[moon((.04, -.30, .95), .13), L, moon((-.8, -.45, .1), .035)], inst=I+[('dome', dm, 6, -1, ()), ('me', m.M(), 3, 0, ()), ('umbrella', um, 12, -1, ())], poses=[B], drops=sh.rain(eye, tgt, ((0, 11, -3), (26, 11, 28)), nn=380000, nf=2400000), splash=((2200000, .0036, .34, 1.8+2.5*im), (300000, .0010, .22, 1.15)), beads={**BEAD, 6: (60000, .010, .5, .2), 11: (6000, .0010, .8, .10), 12: (60000, .0011, 1.2, .12)}, tint={**TINT, 11: (2.6, 4.2, 2.1, .10), 6: (.5, .55, .62, 3.2), 12: (1., .62, .28, 1.1)}, rings=[(0, .6, a, 3.)] if t > th else [], spec=(.022, 1., .35), haze=(.012, 60, .05), warp=(DRY, dict(UM=(float(UC23[0]), float(y), float(UC23[2]), .62*UR))))
    pts(S, rib, .9); pts(S, rim, .9); pts(S, sh.curtain(UC23, 15.95, y, t, 62000, i=.75+1.3*im), .9); sprout(S, e, sp, .36, t, sm(148.9, 149.9, t), .8*down); S['eye'] = S['eye']+shake(t, .05*im, 5); return ex(S, 's23', .60)

# ================================================================ s24: money -> golden sparks -> my lamp is gone
THROW = [(151.55, 14), (152.46, 18), (153.36, 22), (154.25, 28), (155.0, 34)]                      # one ring of coins on each strong beat
FLY = .80
def goldsparks(t, A, L):
    """every ring of coins that lands blows a column of golden sparks up towards the star; the last ones hang between the star and my lamp"""
    P = []
    for j, (t0, n) in enumerate(THROW):
        a = t-(t0+FLY)
        if a <= 0: continue
        r = np.random.default_rng(40+j); N = (400, 650, 1000, 1500, 2100)[j]; q = r.random((N, 6)); g = r.normal(0, 1, (N, 3)); T = 1.5+1.3*q[:, 0]; b = np.maximum(a-.22*q[:, 1], 0); u = np.clip(b/T, 0, 1); k = 1-(1-u)**1.8; f = (.30+.42*q[:, 2])[:, None]; E = A*f+L*(1-f)
        sp = (.8, 1.0, 1.25, 1.6, 2.0)[j]; dst = E+g*[sp*.95, 1.4, sp*.95]*(.35+f); src = np.c_[(q[:, 3]-.5)*1.2, .6+q[:, 4], (q[:, 5]-.5)*1.2]; X = lambda k: src+(dst-src)*k[:, None]+np.stack([np.sin(k*7+q[:, 1]*9), 0*k, np.cos(k*6+q[:, 2]*9)], -1)*(.55*np.sin(np.pi*np.minimum(k, 1)))[:, None]
        p0, p1 = X(np.maximum(k-.012*(1-u)-.0015, 0)), X(k); d = b-T; w = (b > 0)*np.where(d > 0, np.exp(-np.maximum(d, 0)*.9), 1.)*(.55+.45*np.sin(t*(14+16*q[:, 3])+q[:, 4]*9)); on = (d > 0)[:, None]; p1 = p1+np.c_[.4*np.sin(t+q[:, 1]*6)-.4*np.sin(t-d+q[:, 1]*6), .5*np.maximum(d, 0), 0*d]*on; p0 = np.where(on, p1-[0, .02, 0], p0); P.append(np.c_[p0, p1, .010+.013*q[:, 5]**2, np.array([1., .60, .22])*(w*1.0)[:, None]])
    return np.concatenate(P) if P else np.zeros((0, 10))
@shot('s24')
def _(e, hu, t):
    sh = SH(); q, C = crowd2(hu, t, 150, .9, 1.1, 3.6); mp = np.array([10.4, 0, 4.4]); pos = lambda i, t: (lambda q: (q[0]*cos(q[1]), q[0]*sin(q[1])))(sh.spiral(150, t-80, 3.6, v=.9)[i]); ok = cast_of('s24', 150, pos, lambda t: [(mp[0], mp[2])], 1.25, np.arange(151., 157.4, .1)); C = [c for i, c in enumerate(C) if i in ok]; R, r = hu.mocap('105_14', 30+(t-150)*20, 0); Rh = hu.rot((1, 0, 0), -30)
    for j in ('Neck1', 'Head'): R[hu.J[j]] = Rh@R[hu.J[j]]
    B = hu.bones(R, [0, r[1], 0]); W = m.M(mp, atan2(-mp[0], -mp[2])); eye = spline(t, (151., (2.6, 29.5, 6.4)), (157.31, (2.2, 25., 4.8))); lp = mp+[0, 1.75, 0]; g = sm(155.35, 156.35, t); d = U(eye-lp); land = sum(n/30*exp(-(t-t0-FLY)*3.2) for t0, n in THROW if t > t0+FLY)
    I = []; gl = []
    for j, (t0, n) in enumerate(THROW):
        for i in range(n):
            a = t-t0-.05*((i*7) % 5)/5; th = i*2*pi/n+j*.21; u = a/FLY
            if 0 < u < 1: r = 5.4*(1-u)+.25; p = np.array([r*cos(th), 1.7+6.*u*(1-u)-.5*u, r*sin(th)]); I.append((('coinf', 'coin')[i % 2], m.M(p, t*5+i, 3.5, rx=.5*sin(t*15+i*2), rz=.5*cos(t*13+i)), 7, -1, ())); gl.append(np.r_[p, p+[0, .01, 0], .055, np.array([1., .74, .34])*(.7+1.6*max(sin(t*19+i*2.4), 0)**6)])
    S = base(t, eye, (2.0, 0, 1.4), up=(.15, 0, -1), roll=(t-151)*2.2, fov=43, focus=28, apr=.0, ra=((0, 0, 0), 32.), rb=((0, 0, 0), 11.5), lights=[sh.firelight(t, 24+22*min(land, 1.3)), dict(type='spot', pos=lp+d*.3, dir=d, ang=5, col=(1., .92, .75), pow=9*(1-g), shadow=0), moon((.25, -.75, -.5), .075)], inst=sh.ringforest(4, 13.5)+C+I+[('me', W, 3, 24, ())], poses=q+[B], warp=(sh.FIREW, dict(FF=(0, 0, 2.6))), drops=[((1.5, 18, 3), (12, 9, 10), 260000, .0020, 9.), ((0, 11, 0), (24, 11, 24), 900000, .0022, 9)], fire=[dict(sh.fire(t, n=120000, i=.014), size=(1.15, 2.4+1.2*min(land, 1.4), 3.))], extra=__import__('fix_a').river(.62, (0., 0.)), ripple=(.35, .5, 0, 0), splash=((500000, .0036, .34, 1.7), (160000, .0034, .26, 1.3)), beads={**BEAD, 5: (14000, .0036, 2.6, .2), 7: (3000, .004, 2.5, .02), 3: (60000, .004, 2., .1)}, tint={**TINT, 7: (1.6, 1.15, .5, 3.)}, haze=(.010, 60, .05))
    pts(S, np.r_[[np.r_[lp, lp+[0, 1e-3, 0], -r_, np.array([1., .93, .80])*i_*(1-g)*(1+.1*sin(t*9))] for r_, i_ in ((.05, 90.), (.085, 30.))]]); pts(S, [np.r_[lp-np.array(a_)*l_, lp+np.array(a_)*l_, .013, np.array([1., .95, .85])*6*(1-g)*(1+.15*sin(t*11))] for a_, l_ in (((1, 0, 0), 1.7), ((0, 0, 1), 2.4), ((1, 0, 0), .8), ((0, 0, 1), 1.1), ((.7, 0, .7), .45), ((.7, 0, -.7), .45))]); pts(S, gl); pts(S, goldsparks(t, eye, lp)); return ex(S, 's24', .80)

# ================================================================ s25: among them
@shot('s25')
def _(e, hu, t):
    sh = SH(); q, C = crowd2(hu, t, 150, 1.1, 1.25, 3.1, 1); C = [(('fox', *c[1:]) if i == 46 else c) for i, c in enumerate(C)]; k = sm(160.0, 160.9, t); col = lerp(FIRE, (.46, .60, .64), k); a = lerp(.35, 1.75, (t-157.31)/7.9); w = sm(161.6, 165, t); Rr = 8.0+3.4*w; eye = np.array([Rr*sin(a), 1.0+1.4*w, Rr*cos(a)]); tgt = np.array([-1.6*sin(a), 1.75+.6*w, -1.6*cos(a)])
    pos = lambda i, t: (lambda q: (q[0]*cos(q[1]), q[0]*sin(q[1])))(sh.spiral(150, t-80, 3.1, v=1.1)[i]); cam = lambda t: [(lambda a, r: (r*sin(a), r*cos(a)))(lerp(.35, 1.75, (t-157.31)/7.9), 8.0+3.4*sm(161.6, 165, t))]
    ok = cast_of('s25', 150, pos, cam, 1.45, np.arange(157.3, 165.3, .1)); C = [c for i, c in enumerate(C) if i in ok]; X = sh.shells([], C, t, 160.65, .8) if t > 160.65 else []; on = sm(160.65, 161.0, t)*(1-.5*sm(163.6, 165.2, t))
    S = base(t, eye, tgt, fov=50, focus=3.8, apr=.006, nearfade=2., ra=((0, 0, 0), 30.), rb=((0, 0, 0), 11.), lights=[sh.firelight(t, 16*(1-.15*k), c=col), moon((.25, -.75, -.5), .075), moon((.1, -.35, .95), .05)], inst=sh.ringforest(4, 14)+C+X, poses=q, hide=(10,), norain=(10,), noshadow=(10,), warp=(sh.FIREW, dict(FF=(0, 0, 2.6))), drops=sh.rain(eye, tgt, ((0, 11, 0), (24, 11, 24)), nn=500000, nf=1900000), splash=((700000, .0034, .34, 1.7), (2100000, .0017, .26, 1.7+1.*hit(t))), beads={**BEAD, 5: (30000, .0016, 1.4, .2), 10: (30000, .0021, 1.15*on, .02)}, tint={**TINT, 10: (.84, .96, 1., 1.)}, burst={10: (max(t-162.2, 0)*.30, .9, .8, 0)}, wind=(.2, .5, 0, .0), fire=[dict(sh.fire(t, i=.034*(1-.82*k)), col=tuple(lerp((1., .42, .12), (.62, .80, .84), k)))])
    strings(S, t, 4, .16*(1-sm(160, 161, t)), 14.); return ex(S, 's25', .62)

# ================================================================ him: lib.hanging with lids and the blow moved apart; skin and gown apart
def hanging2(hu, t, head=0., lids=0., jolt=0., swing_=0.):
    """the pose of lib.hanging. head: 0 bowed .. 1 up; lids: 0 closed .. 1 open; jolt: a blow in the chest; swing_: legs trailing behind the body"""
    R = hu.rest(); j_ = jolt
    for s, x in LR: bound(hu, R, s, x, .10*j_); limb(hu, R, s, x, None, None, None, (.05, -1, .05+.05*x+.45*j_), (.0, -1, -.14-.07*x+.20*j_), 48)
    for j, a in (('LowerBack', 2-14*j_), ('Spine', 4-10*j_), ('Spine1', 7+4*j_), ('Neck', 24-head*18+14*j_), ('Neck1', 38-head*32+22*j_), ('Head', 47-head*44+26*j_)): R[hu.J[j]] = hu.rot((1, 0, .12), a)
    for j, l, a in (('Hips', .18, 1.0), ('LowerBack', .12, .7), ('LeftUpLeg', .42, 2.4), ('RightUpLeg', .50, 2.2), ('LeftLeg', .75, 3.8), ('RightLeg', .85, 3.4), ('LeftFoot', 1.0, 4.5), ('RightFoot', 1.1, 4.2), ('LeftToeBase', 1.05, 4.8), ('RightToeBase', 1.15, 4.5)): R[hu.J[j]] = hu.rot((1, 0, 0), a*sin((t-l)*1.31+.6)+degrees(swing_)*a*.22)@hu.rot((0, 0, 1), a*.8*sin((t-l)*.8))@R[hu.J[j]]
    alive(hu, R, .5+.4*head, .35+.7*head, .25); B = hu.bones(R, [0, 1, 0], lid=18-27*lids, finger=RELAX); return B, (hu.joint(B, 'wrist.L')+hu.joint(B, 'wrist.R'))/2
def yaw_(t): return .5+.25*sin(t*.31)
def hang2(hu, t, head=0., lids=0., jolt=0., rx=0., yaw=None):
    B, w = hanging2(hu, t, head, lids, jolt, -rx); return B, SW(m.M((0, 10., 4.2), yaw_(t) if yaw is None else yaw, rz=.035*sin(t*.8))@m.M(-w), (0, 13., 4.2), hu.rot((1, 0, 0), degrees(rx)))
def cap(r, R): return m.revolve([(max(R*sin(x), 1e-5), R*cos(x)) for x in np.linspace(0, r/R, 7)], 28)
def himmesh(e, hu):
    if 'd_skin' in e.mesh: return
    z, V = hu.z, hu.V; wi, ww = z['wi'], z['ww']; Fb = z['f_body']; c = lambda F: V[F].mean(1)
    def nrm(F): 
        fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V); [np.add.at(N, F[:, i], fn) for i in range(3)]; return N/(np.linalg.norm(N, axis=1, keepdims=True)+1e-9)
    def pack(parts):
        v, f, i, w, o = [], [], [], [], 0
        for P, F in parts: u, inv = np.unique(F, return_inverse=True); v.append(P[u]); f.append(inv.reshape(-1, 3)+o); i.append(wi[u]); w.append(ww[u]); o += len(u)
        return [np.concatenate(x) for x in (v, f, i, w)]
    top = c(Fb)[:, 1] > 1.47; A = hu.subdiv(*hu.subdiv(*pack([(V, Fb[top])]))); v2 = hu.subdiv(*pack([(V, Fb[~top])])); o = len(A[0]); e.add_mesh('d_skin', np.concatenate([A[0], v2[0]]), np.concatenate([A[1], v2[1]+o]), np.concatenate([A[2], v2[2]]), np.concatenate([A[3], v2[3]]), beads=160000, seed=3)
    e.add_mesh('d_eyes', *hu.subdiv(*pack([(V, z['f_eyes'])])), beads=500)
    Ft, Fs = z['f_tights'], z['f_skirt']; Nt, Ns, Nb = nrm(Ft), nrm(Fs), nrm(Fb); r = V*[1, 0, 1]; arm_ = np.isin(wi[:, 0], [k for k, n in enumerate(hu.names) if n.startswith('lowerarm') or n.startswith('wrist') or n.startswith('upperarm02')])[:, None]; k = np.clip((1.05-V[:, 1])/1.0, 0, 1)[:, None]; cl = V+Nt*np.where(arm_, .05, .022); gown = V+Ns*.03+r*k*.20*(1+.12*np.sin(np.arctan2(V[:, 2:3], V[:, 0:1])*9)); e.add_mesh('d_gown', *hu.subdiv(*pack([(cl, Ft), (gown, Fs[c(Fs)[:, 1] > .14])])), beads=200000, seed=3)
    cb = c(Fb); hl = np.where(cb[:, 2] > .055, 1.700+.25*np.abs(cb[:, 0]), np.where(cb[:, 2] > .0, 1.645, 1.575)); Fh = Fb[(cb[:, 1] > hl) & ((np.abs(cb[:, 0]) < .074) | (cb[:, 1] > 1.675)) & (np.abs(cb[:, 0]) < .12)]; v, f, i, w = hu.subdiv(*pack([(V+Nb*.009, Fh)])); q = m.revolve([(max(.040*sin(x), 1e-4), .036*cos(x)) for x in np.linspace(.02, pi-.02, 12)], 24); o = len(v); hb = np.tile(np.uint8([hu.ix['head'], 0, 0, 0]), (len(q[0]), 1)); e.add_mesh('d_hair', np.concatenate([v, q[0]+[0, V[Fb].reshape(-1, 3)[:, 1].max()+.026, -.030]]), np.concatenate([f, q[1]+o]), np.concatenate([i, hb]), np.concatenate([w, np.tile(np.float32([1, 0, 0, 0]), (len(hb), 1))]), beads=60000)
    e.add_mesh('d_iris', *cap(.0060, .0172), beads=20); body = V[np.unique(Fb)]; r_ = np.random.default_rng(14); L = []                                         # wet strands of hair across the face
    for i in range(15):
        x0 = (-1 if i % 2 else 1)*r_.uniform(.012, .066); x1 = x0*r_.uniform(1.05, 1.45); y = np.linspace(1.712-.3*abs(x0), r_.uniform(1.50, 1.60), 26); u = np.linspace(0, 1, 26); xx = x0+(x1-x0)*u**1.5+.004*np.sin(u*9+i); zz = np.array([body[(np.abs(body[:, 0]-a) < .012) & (np.abs(body[:, 1]-b) < .012), 2].max(initial=.0) for a, b in zip(xx, y)]); zz = np.maximum(np.convolve(np.r_[zz[0], zz[0], zz, zz[-1], zz[-1]], np.ones(5)/5, 'valid'), .03)+.006; L.append(m.tube(np.c_[xx, y, zz], .0019*(1-.6*u), 5))
    v, f = m.cat(L); e.add_mesh('d_strand', v, f, np.tile(np.uint8([hu.ix['head'], 0, 0, 0]), (len(v), 1)), np.tile(np.float32([1, 0, 0, 0]), (len(v), 1)), beads=5000)
def him(e, hu, B, W, i=0): himmesh(e, hu); return [('d_gown', W, 4, i, ()), ('d_skin', W, 9, i, ()), ('d_hair', W, 14, i, ()), ('d_strand', W, 14, i, ()), ('d_eyes', W, 11, i, ())]+bonds(B, W, hu)
HTINT = {4: (1., .17, .13, .7), 9: (.80, .72, .68, 1.2), 14: (.055, .06, .075, 1.6), 11: (7., 7.4, 7.8, 0.), 0: (.0, .0, .0, 0.)}
HBEAD = {8: (9000, .0010, .8, .12), 4: (200000, .0008, 1.1, .28), 9: (160000, .0006, .55, .22), 14: (60000, .0007, .8, .1)}
def eyes(hu, B, W, look):
    I = []; P = []
    for q in ('eye.L', 'eye.R'):
        c = (W@np.r_[hu.joint(B, q), 1])[:3]; f = W[:3, :3]@(B[hu.ix[q], :, :3]@np.array([0, 0, 1.])); d = U(U(f)*.55+U(look-c)*.45); M4 = np.eye(4, dtype=np.float32); x = U(np.cross([0, 1., 0], d)); M4[:3, 1] = d; M4[:3, 0] = x; M4[:3, 2] = np.cross(x, d); M4[:3, 3] = c; I += [('d_iris', M4, 0, -1, ())]; P.append((c, d, x))
    return I, P
T27 = 169.31; Y27 = yaw_(T27)
def face(hu, B, W): return (W@np.r_[(hu.joint(B, 'eye.L')+hu.joint(B, 'eye.R'))/2, 1])[:3]
def faceset(): f = np.array([sin(Y27), 0, cos(Y27)]); return f, np.array([f[2], 0, -f[0]])
def heads(t): return .12+.83*sm(167.55, 168.85, t)+.05*springy(max(t-168.7, 0), 4., 2.), sm(167.15, 167.75, t)*(1-.7*exp(-((t-168.05)/.05)**2))      # the lids first, one blink, then the head
def facelights(hd, f, s, k=1.): return [dict(type='spot', pos=hd-f*1.9-s*2.0+[0, 1.5, 0], dir=f*1.9+s*2.0+np.array([0, -1.6, 0]), ang=26, col=(.74, .86, 1.), pow=.9*k, soft=.5, shadow=1, near=.2), moon(tuple(-f*.55+s*.95+np.array([0, -.42, 0])), .15*k), moon(tuple(-f*.05+s*1.+np.array([0, -.30, 0])), .075*k), dict(type='point', pos=hd+f*.9+s*.85+[0, .12, 0], col=(.80, .88, 1.), pow=.010*k+.002, soft=.35)]    # light from behind and one side only; the features stay in the dark
def glint(P, eye, s, k): 
    o = []
    for c, d, x in P: h = U(U(eye-c)*.62+np.array([.0, .55, 0])-s*.25); q = c+h*.0182; o.append(np.r_[q, q+[0, 1e-4, 0], .00060, np.array([.85, .94, 1.])*(1.05 if c@s > (P[0][0]@s+P[1][0]@s)/2 else .22)*k])
    return o
CU0, CU1 = np.array([.0, -.045, 0]), np.array([.0, -.035, 0])
def facecam(H0, f, s): return ((168.1, H0+f*1.00+s*.42+[0, -.15, 0]), (169.0, H0+f*.74+s*.30+CU0), (170.2, H0+f*.69+s*.28+CU1))
@shot('s26')
def _(e, hu, t):
    sh = SH(); hk, lk = heads(t); B, W = hang2(hu, t, hk, lk); hd = face(hu, B, W); f, s = faceset(); H0 = face(hu, *hang2(hu, 168.9, .95, 1.)); ft = (W@np.array([0, .1, 0, 1]))[:3]; mid = (W@np.array([0, 1.05, 0, 1]))[:3]
    # we never see his face. From behind: feet, gown, bound hands; then over his shoulder, when the head comes up, what he has been looking at all along
    H0 = H0-f*.06; eye = spline(t, (165.0, ft-f*2.3+s*1.05+[0, -.55, 0]), (166.5, mid-f*2.0+s*1.05+[0, -.10, 0]), (168.0, H0-f*1.85+s*.85+[0, 1.05, 0]), (169.4, H0-f*1.35+s*.50+[0, 2.15, 0])); tgt = spline(t, (165.0, ft+[0, .15, 0]), (166.5, mid+[0, .12, 0]), (168.0, H0+f*.35+[0, -.25, 0]), (169.4, H0+f*1.15+s*-.25+[0, -2.3, 0])); cu = sm(167., 168.8, t)
    Q, G = cast(e, hu, t); G = [(a, M4, b, c_+1, z) for a, M4, b, c_, z in G]; c9 = mid+[0, .3, 0]; sp = np.array([-7, .8, 13.])
    S = base(t, eye, tgt, fov=float(lerp(42, 50, cu)), focus=float(lerp(np.linalg.norm(eye-tgt), np.linalg.norm(eye-H0), cu)), apr=.0035, nearfade=1.0, ra=((0, 0, 0), 30.), rb=(tuple(lerp((0, 9.2, 4.2), hd, cu)), 1.5), lights=[dict(type='spot', pos=sp, dir=c9-sp, ang=9, col=(.86, .93, 1.), pow=26, soft=12., shadow=1), moon(tuple(-f*.35+s*.9+np.array([0, -.40, 0])), .055), moon(tuple(f*.6+s*-.7+np.array([0, -.35, 0])), .022), dict(type='point', pos=(-.9, 3.4, 9.6), col=(.80, .90, 1.), pow=5.*cu+.6, soft=6.)], dcol=(.24,)*3, inst=sh.TREE()+sh.TOW()+him(e, hu, B, W)+G, poses=[B]+Q, drops=[(tgt, (3.5, 3, 3.5), 380000, .0010, 8.5), ((0, 9, 6), (20, 9, 20), 1900000, .0020, 8.5)], splash=((900000, .0034, .34, 1.7), (460000, .0008, .22, .85)), beads={**BEAD, **HBEAD, 5: (30000, .0022, 1.9, .2), 12: (30000, .0022, 1.2, .1)}, tint={**TINT, **HTINT, 12: (.8, .9, 1., 1.)}, spec=(.075, .10, .5), haze=(.016, 40, .03), gain=44)
    return ex(S, 's26', .95)

# ================================================================ s27 + s28, one take: the rain stops; the crowd; the arrows; the one who did not raise his hand
E0, A0, F0 = np.array([.9, 1.85, 18.6]), np.array([0, 5.4, 4.2]), 48.
GP = np.array([3.7, 0, 11.5]); CM = np.array([-1.42, 0, 12.45]); FB = np.array([-1.0, .60, 14.05]); COOL = np.array([.80, .91, 1.])
RAIN27 = lambda c: [(tuple(c), (7, 6, 7), 700000, .0022, 8.5), ((0, 9, 2), (20, 9, 20), 1100000, .0030, 8.5)]
def capless(e, hu):
    """the man with the cap and the star: a body for the eye, and a sheet cut to his outline, star left open, for the light"""
    if 'd_cap' in e.mesh: return
    from PIL import Image, ImageDraw
    q = e.mesh['beret']; v = np.frombuffer(q['v'].read(), [('p', 'f4', 3), ('n', 'f4', 3), ('i', 'u1', 4), ('w', 'f4', 4)]); F = np.frombuffer(q['i'].read(), np.int32).reshape(-1, 3); V = v['p'].copy(); F = F[(V[F][:, :, 2] > -.172).all(1)]; e.add_mesh('d_cap', V, F, v['i'].copy(), v['w'].copy(), beads=60000)
    B = capman(hu, 171.27); P = np.einsum('nk,nkij,nj->ni', v['w'], B[v['i']], np.c_[V, np.ones(len(V))]); g = 220; im = Image.new('L', (int(g*2.0), int(g*2.1)), 0); d = ImageDraw.Draw(im); X = np.c_[(P[:, 0]+1.)*g, (2.05-P[:, 1])*g]; [d.polygon([tuple(X[i]) for i in f], 255) for f in F]; A = np.asarray(im) > 0; yt = np.nonzero(A.any(1))[0][0]; cx = np.nonzero(A[yt+int(.03*g)])[0].mean(); d.ellipse([cx-.17*g, yt-.055*g, cx+.21*g, yt+.115*g], 255); cy = yt+.035*g; st = [(cx+g*(.066 if j % 2 == 0 else .027)*sin(j*pi/5), cy-g*(.066 if j % 2 == 0 else .027)*cos(j*pi/5)) for j in range(10)]; d.polygon(st, 0); A = np.asarray(im) > 0; vs, fs = [], []
    for y in range(A.shape[0]):
        r = np.flatnonzero(np.diff(np.r_[0, A[y].astype(int), 0]))
        for a, b in zip(r[::2], r[1::2]): o = len(vs); x0, x1, y0, y1 = a/g-1., b/g-1., 2.05-y/g, 2.05-(y+1.02)/g; vs += [[x0, y0, 0], [x1, y0, 0], [x1, y1, 0], [x0, y1, 0]]; fs += [[o, o+1, o+2], [o, o+2, o+3]]
    e.add_mesh('d_cut', np.array(vs, float), np.array(fs), beads=10)
def wob(t, s): return .6*sin(t*1.31+s*2.1)+.4*sin(t*2.23+s*4.7)
def stand(hu, t, s, lean=0., head=0., bounce=0.):
    """feet planted, the weight going from one leg to the other, never quite still"""
    r = np.random.default_rng(int(s*10)+3).random(6); R = hu.rest(); a, b = wob(t*(.8+.5*r[0]), s), wob(t*.7, s+3.); torso(hu, R, lean+2.5*b, head+3*wob(t*.9-.4, s+1.), 7*a, 6*wob(t*.6, s+5.)); alive(hu, R, 1., 1., .6, s); root = [.045*a, .925-.012*abs(a)-bounce, .015*b]; B = hu.bones(R, root)
    for q, x in LR: limb(hu, R, q, x, (.20+.1*r[1], -1, .06+.05*b), (.02+.15*r[2], -1, .30+.12*wob(t*.8, s+x)), (-.05, -1, .25)); leg(hu, R, q, ((.13+.05*r[3])*x, .075, (.10*(r[4]-.5)+.05)*x), B, (.35*x, 0, 1.), 0)
    return R, root
def capman(hu, t): 
    """hands behind his back, chin up"""
    R = hu.rest(); torso(hu, R, -3, -8); alive(hu, R, .8, 1., .3, 6.); root = [0, .935, 0]; B = hu.bones(R, root)
    for s, x in LR: arm(hu, R, s, (.13*x, 1.00, -.20), (x*1., 0, -.6), (-.8*x, -.5, -.1), (0, -.5, -.8), B); leg(hu, R, s, (.13*x, .075, .02*x), B, (.25*x, 0, 1.), 0)
    return hu.bones(R, root, finger={'1': 10, '2': 25, '3': 25, '4': 25, '5': 25})
def mob(hu, t, t2=None):
    """the crowd between us and the tower. Each raises his arms in his own time and thrusts on the beat; poses 0..15"""
    t2 = t if t2 is None else t2; Q = []; r = np.random.default_rng(21).random((16, 5)); acc = (172.15, 173.05, 173.95, 174.85, 175.73)
    for i in range(16):
        d = .35*r[i, 0]; u = sm(171.72+d, 172.15+d, t2)*(.93+.07*sin(t2*2+i)); b = [t2-x-.05*r[i, 2] for x in acc if t2 > x+.05*r[i, 2]]; pump = .30*springy(b[-1], 7., 3.) if b else 0.; th = sm(175.78+.04*r[i, 2], 176.0+.04*r[i, 2], t2)*(1-sm(176.04+.05*r[i, 0], 176.22+.05*r[i, 0], t2)); fling = springy(max(t2-176.12, 0), 5., 2.2); R, root = stand(hu, t2, i*1.7, 2-6*u, -10*u, .07*max(pump, 0)+.10*th-.03*max(fling, 0))   # the wind-up, then the throw
        for s, x in LR:
            if s == 'Right' and i % 4 == 1: continue
            towards(hu, R, s+'Arm', (.30*x+.15*r[i, 3]*x, 1.-1.0*pump-1.2*th, .22+.5*pump+.35*fling+.4*th), u); towards(hu, R, s+'ForeArm', (.02*x, 1.-.8*th, .10+.35*r[i, 4]-1.0*pump+.5*fling-.4*th), u); towards(hu, R, s+'Hand', (-.1*x, 1., .3+.8*fling-1.2*pump), u)
        for j, a in (('Spine1', -5*u+14*fling), ('Head', -14*u)): R[hu.J[j]] = hu.rot((1, 0, 0), a)@R[hu.J[j]]
        Q.append(hu.bones(R, root))
    I = []
    for i, (a, b) in enumerate(SH().spiral(30, 8., 1.6, gap=1.05, v=.0)):
        p = np.array([-.9+a*cos(b), 0, 10.3+a*sin(b)*1.05]); h = lambda q: np.hypot(p[0]-q[0], p[2]-q[2])
        if h(GP) < 1.7 or h(CM) < 1.25 or h(FB) < 1.0 or (p[0] > 1.0 and p[2] > 11.6): continue
        I.append(('they%d' % (1+(i % 2)), m.M(p, atan2(-p[0], 4.2-p[2])+.35*sin(i*2.1), .95+.1*((i*.618) % 1)), 5, i % 16, (0, 0, 0, (i*.618) % 1)))
    return Q, I
def flashman(hu, t):
    """the one who holds the flash"""
    R = hu.rest(); root = [0, .50, 0]; torso(hu, R, 14, -24); alive(hu, R, .8, 1., .3, 9.); limb(hu, R, 'Left', 1, up=(.12, -.10, 1), leg=(.0, -1, -.06), foot=0); limb(hu, R, 'Right', -1, up=(.08, -1, .10), leg=(0, -.12, -1), foot=70); B = hu.bones(R, root); arm(hu, R, 'Left', (.09, .66, .52), (1., -.6, 0), (-.2, .3, .9), (.2, -.8, .4), B); arm(hu, R, 'Right', (-.07, .64, .50), (-1., -.6, 0), (.2, .3, .9), (-.2, -.8, .4), B); return hu.bones(R, root, finger=FIST)
def loner(hu, t, tq):
    """the man with the guitar on his back: hands down, looking up at the one who hangs; hit, he buckles, reels and goes down on his back"""
    if t < tq:
        R, root = stand(hu, t, 7.3, -2, -26); return hu.bones(R, root), np.zeros(3), 0.
    a = t-tq; f = float(np.interp(a, [0, .14, .45, .90, 1.34, 1.7], [14., 21., 46., 84., 124., 131.])); R, h = hu.mocap('113_08', f, 0); R0, r0 = stand(hu, tq, 7.3, -2, -26); w = sm(0, .18, a); yw = lambda R: atan2(*(R[hu.J['Hips']]@np.array([0, 0, 1.]))[[0, 2]]); Ry = hu.rot((0, 1, 0), degrees(yw(R0)-yw(hu.mocap('113_08', 14., 0)[0]))); R = np.array([Ry@x for x in R]); R = np.array([hu.near(R[i]@R0[i].T, 1-w)@R0[i] for i in range(len(R))]); j = springy(a, 11., 5.)
    for n, g in (('Spine1', -22), ('Spine', -14), ('Neck1', 20), ('Head', 26), ('LeftArm', -30), ('RightArm', -24)): R[hu.J[n]] = hu.rot((1, 0, 0), g*j)@R[hu.J[n]]
    return hu.bones(R, [0, h[1]*w+r0[1]*(1-w)-.045*sm(.9, 1.3, a), 0]), np.array([.10*j+.42*sm(.05, .55, a), 0, -.10*sm(.0, .5, a)]), a
def cast(e, hu, t, tq=1e9, ts=None):
    """everybody on the ground in s27 and s28"""
    capless(e, hu); Q, I = mob(hu, t, ts); n = len(Q); B, dp, a = loner(hu, t, tq); I += [('beret', m.M(GP+dp, atan2(-GP[0], 4.2-GP[2])+1.15*sm(.08, 1.0, a), 1.05), 12, n, ()), ('d_cap', m.M(CM, pi-.10, 1.08), 12, n+1, ()), ('they2', m.M(FB*[1, 0, 1]+np.array([.02, 0, .64]), pi, 1.), 5, n+2, ())]; return Q+[B, capman(hu, t), flashman(hu, t)], I
def flk(t): return float(sm(171.25, 171.27, t)*min(1.6*exp(-max(t-171.27, 0)*4.2), 1.)*(1-sm(171.9, 172.2, t)))
def flashes(e, S, t):
    """170.82 a flash in the crowd; 171.27 another one goes off right behind the man with the cap: his shadow stands up in the hanging rain, as tall as the tower"""
    for t0, b, p, dec in ((170.82, np.array([1.05, 1.62, 12.6]), .22, 9.), (171.27, FB+[0, .10, -.04], 1., 4.2)):
        if t0 <= t < t0+1.0:
            g = p*exp(-(t-t0)*dec); big = p == 1.; pts(S, [np.r_[b, b+[0, 1e-3, 0], .045 if big else .03, np.array([.93, .96, 1.])*(90 if big else 60)*exp(-(t-t0)*16)], np.r_[b, b+[0, 1e-3, 0], .02, np.array([.95, .85, .7])*8*exp(-(t-t0)*4)]]); d = np.array([-1.6, 7.2, 4.])-b if big else np.array([0, 9., 4.2])-b
            S['lights'] = [dict(type='spot', pos=b, dir=d, ang=56 if big else 40, col=(.93, .96, 1.), pow=(520 if big else 260)*g, soft=70., shadow=1, near=.12)]+[dict(l, pow=l['pow']*(1-.85*min(g*1.5, 1)), shadow=0) for l in S['lights']]; S['expo'] = S.get('expo', 1.)*(1-.45*g)
            if big: S['inst'] = S['inst']+[('d_cut', m.M(CM+[0, 0, .10], 0, (1.08, 1.08, 1.)), 15, -1, ())]
    S['hide'] = (15,); S['norain'] = (15,); S['noshadow'] = (12, 5, 8, 4, 9, 14, 11, 10)
@shot('s27')
def _(e, hu, t):
    sh = SH(); tau, r = clock(t, (T27-.1, 1), (T27+.04, .0), (T27+9, 0.)); hk, lk = heads(t); B, W = hang2(hu, t, hk, lk, yaw=Y27); hd = face(hu, B, W); f, s = faceset(); c = (W@np.array([0, 1.0, 0, 1]))[:3]; H0 = face(hu, *hang2(hu, 168.9, .95, 1.))
    a0 = H0+[0, -.55, 0]; e0 = a0+U(U(E0-a0)+s*.35+[0, -.10, 0])*6.2; k = sm(T27+.02, 170.80, t); v0, v1 = e0-a0, E0-A0; l0, l1 = np.linalg.norm(v0), np.linalg.norm(v1); dist = l0*(l1/l0)**k; at = lerp(a0, A0, sm(.35, 1., k)); eye = at+U(lerp(U(v0), U(v1), sm(.05, .8, k)))*dist; ft = (W@np.array([0, .03, .1, 1]))[:3]; y = max(ft[1]-.5*.9*max(t-T27-.30, 0)**2-.01, 0); wide = sm(2., 8., dist)
    I, P = eyes(hu, B, W, hd+f*.6+s*.2); Q, G = cast(e, hu, t); G = [(a, M4, b, c_+1, z) for a, M4, b, c_, z in G]; near = facelights(hd, f, s, 1-.6*wide); L = [near[1], near[2], near[3], dict(type='spot', pos=(-7, .8, 13.), dir=c-np.array([-7, .8, 13.]), ang=9, col=(.86, .93, 1.), pow=110*wide, soft=12.), moon((-.10, -.25, .95), .060*wide+.01)]
    S = base(t, eye, at, tau=tau, dtau=max(r, 0)/48+1e-5, fov=float(lerp(40, F0, k)), focus=float(dist), apr=.006*(1-.6*wide), nearfade=float(.30+1.9*wide), ra=((0, 0, 0), 30.), rb=((0, 8, 4.2), 1.9), lights=L, inst=sh.TREE()+sh.TOW()+him(e, hu, B, W)+I+G, poses=[B]+Q, warp=(SLAB, dict(FK=flk(t))), drops=RAIN27(c), gain=float(lerp(20, 44, wide)), beads={**BEAD, **HBEAD, 12: (30000, .0017, .9, .1), 5: (30000, .0018, 1.6, .2)}, tint={**TINT, **HTINT, 12: (.8, .9, 1., 1.)}, spec=(.115-.07*float(wide), .08, .62))
    pts(S, [np.r_[ft[0], y, ft[2], ft[0], y+.004, ft[2], .016, 4.2, .16, .10]]); dist < 3 and pts(S, glint(P, eye, s, 1.)); flashes(e, S, t); import fix_c                          # heavy drops standing along the way back, him upside down in each; the red one is still falling
    f_ = lambda k: (lambda at, k: at+U(lerp(U(v0), U(v1), sm(.05, .8, k)))*l0*(l1/l0)**k)(lerp(a0, A0, sm(.35, 1., k)), k); D_ = []
    for kk, dx, dy, d_, R_ in ((.20, .20, .05, .55, .016), (.27, -.24, -.08, .60, .020), (.34, .22, -.14, .62, .024), (.42, -.26, .12, .70, .026), (.50, .30, .10, .80, .034), (.58, -.22, -.12, .85, .034), (.66, .30, -.12, .95, .040)): E_ = f_(kk); g_ = U(lerp(a0, A0, sm(.35, 1., kk))-E_); r_ = U(np.cross(g_, [0, 1, 0])); D_.append((E_+g_*d_+r_*dx*d_*1.6+np.cross(r_, g_)*dy*d_*1.6, R_, 0., 1.+.05*sin(kk*30)))
    fix_c.lens(e, S, None, [(np.array([ft[0], y, ft[2]]), .024, 0., 1.02, (3.4, .22, .14))]+[x for x in D_ if np.linalg.norm(x[0]-eye) > .28], 66., 1.4, glint=(1.3, 1.5, 1.8), soft=.30); return ex(S, 's27', 1.15)

SLAB = '''uniform float FK;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){c*=mix(1.,.08+6.5*exp(-pow((p.z-3.)/.45,2.)),FK);}'''
VOL = '''uniform vec3 AT,SC;uniform float A0,ABK,FK;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){vec3 d=AT-p;float L=length(d);d/=L;float k=clamp((T-A0-length(p-SC)*.050-.12*r.x)/.42,0.,1.);k=k*k*(3.-2.*k);float w=sin(k*3.14159)*.7;d=normalize(d+vec3(0,w,0));k*=ABK;c*=mix(1.,smoothstep(1.4,4.,L),k);s=mix(s,d*(.07+.24*k),k);c*=1.+.25*k;c*=mix(1.,.08+6.5*exp(-pow((p.z-3.)/.45,2.)),FK);}'''
TI, TQ = 176.64, 177.98                                                                  # the arrows arrive; time starts again and the stray one arrives too
def slow(t): return clock(t, (171.6, 1.), (TI, 1.), (TI+.10, .055), (TQ-.05, .055), (TQ+.02, 1.))
C0 = np.array([.02, 9.05, 4.34]); HERO = np.array([.35, 4.15, 15.4]); ND = U(C0-HERO); CH = HERO+(C0-HERO)*.52; HX = U(np.cross(ND, [0, 1., 0])); HY = np.cross(HX, ND)
RNG = np.random.default_rng(3); HR = [(.26, 22), (.46, 40), (.68, 60), (.92, 84)]; HQ = np.concatenate([np.c_[np.cos(a), np.sin(a)]*(rr*(1+RNG.normal(0, .010, n))[:, None]) for rr, n in HR for a in [np.linspace(0, 2*pi, n, endpoint=False)+RNG.normal(0, .010, n)]]); HJ = RNG.normal(0, 1, (len(HQ), 4)); HRAD = np.linalg.norm(HQ, axis=1); STRAY = int(np.argmax(HQ[:, 0]-HQ[:, 1]*.8))
def arrowmesh():
    """tip at the origin, flying along +y"""
    v, f = [], []
    for k in range(3): a = k*2*pi/3; x, z = cos(a), sin(a); o = len(v); v += [[0, -.60, 0], [0, -.80, 0], [.042*x, -.84, .042*z], [.036*x, -.68, .036*z]]; f += [[o, o+1, o+2], [o, o+2, o+3]]
    return m.cat([m.tube(np.stack([0*np.arange(4.), np.linspace(-.82, -.06, 4), 0*np.arange(4.)], -1), .0060, 6), m.revolve([(.001, 0), (.011, -.055), (.016, -.10), (.006, -.085), (.001, -.08)], 8), (np.array(v), np.array(f))])
def shaft(P, d, l, w):
    w = np.broadcast_to(w, (len(P),))[:, None]; h = np.linspace(.105, 0, 6); H = [poly(P-d*a, P-d*b, r, np.array([.96, .98, 1.])*w*.85) for a, b, r in zip(h, h[1:], (.0105, .0085, .0062, .004, .002))]; u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u, axis=1, keepdims=True)+1e-9; v = np.cross(u, d); T = P-d*l
    return np.concatenate([poly(T, P-d*.09, .0034, COOL*w*.42)]+H+[poly(T+d*(.05+.055*j), T+d*(.005+.055*j)+(u*cos(a)+v*sin(a))*.030, .0022, COOL*w*.30) for j in range(3) for a in (.5, 2.6, 4.7)])
def halo(S, t, q, c):
    """173.95-175.7: the hanging rain is drawn up into single arrows, tips towards him, ring by ring: a halo, and a target. 176.09 the first one goes, straight through the middle; as it passes, all the others are let go"""
    a, b = 173.95, 175.70; u = np.clip((t-a-.75*HRAD)/(b-a-.75), 0, 1); u = u*u*(3-2*u)
    if t < a: return
    T = CH+(HQ[:, :1]*HX+HQ[:, 1:]*HY)*3.3+ND*(HJ[:, :1]*.20); P0 = T+HJ[:, :3]*[3., 2.4, 2.4]+[0, 0, 3.]; T = T+np.c_[np.sin(t*2+HJ[:, 1]*3), np.cos(t*1.7+HJ[:, 2]*3), 0*u]*.018; P = P0+(T-P0)*u[:, None]; aim = c+np.c_[HJ[:, 2:3]*.10, HJ[:, 1:2]*.36, 0*u]; aim[STRAY] = GP+[-.05, 1.32, 0]; d = aim-P; L = np.linalg.norm(d, axis=1, keepdims=True); d /= L; d0 = U(c-P[STRAY]); d[STRAY] = U(lerp(d0, d[STRAY], sm(175.5, 175.95, t))); w = u*(.55+.45*np.abs(np.sin(HJ[:, 3]*2+t*1.3))); TF = 176.44; draw = .28*sm(175.72, 176.05, t)*(1-sm(TF, TF+.03, t)); P = P-d*draw                                  # drawn back, let go
    need(S['_e'], 'd_arrow', arrowmesh, 600); x = max(q-TF, 0); go = np.clip(x/(TI-TF), 0, 1)**1.5*L[:, 0]; x_ = float(np.clip(x/(TI-TF), 0, 1)); w = w*(1-.85*x_); S['beads'][10] = (600, .0010, .8*(1-.88*x_), .02); go[STRAY] = np.clip(x/(slow(TQ)[0]-TF), 0, 1)*(L[STRAY, 0]-.10); ok = go < L[:, 0]-.30; ok[STRAY] = t < TQ; P = P+d*go[:, None]; pts(S, shaft(P[ok], d[ok], .62, w[ok])); S['inst'] += [('d_arrow', stickM(p, d_)@m.M(s=.62/.82), 10, -1, ()) for p, d_, o in zip(P, d, ok) if o and u.max() > .5]; TF < t < TQ and pts(S, shaft(P[STRAY:STRAY+1], d[STRAY:STRAY+1], .82, 3.))
def paper(): return m.grid(12, 8, lambda x, z: np.stack([x*.10, .016*np.sin(x*2.2+z)+.010*z*x, z*.145], -1))
def papers(S, t, q, I):
    """sheets thrown up by the crowd at the moment of the volley, each with the same small seal"""
    r = np.random.default_rng(4); z = r.random((72, 7)); src = [x[1][:3, 3] for x in I if x[0].startswith('they')]
    for i, x in enumerate(z):
        b = q-176.10-.16*x[0]; p0 = src[i % len(src)]
        if b <= 0: continue
        v = 8.5+6.5*x[1]; k = 2.4; g = (1-exp(-k*b))/k; fl = max(b-.5, 0); p = np.array([p0[0]+(x[2]-.5)*3.2*g*2+.30*sin(b*2.4+x[4]*6)*min(fl, 1), 2.0+v*g-1.25*fl+.14*sin(b*4.+x[3]*9)*min(fl, 1), p0[2]+(x[3]-.45)*3.0*g*2]); tw = 9*(1-exp(-1.6*b))
        M4 = m.M(p, tw*x[4]+x[5]*6, 1., rx=(tw*(x[2]-.5)*2.2+.8*sin(b*2.6+x[2]*6)), rz=.8*cos(b*2.2+x[1]*6))
        z_ = sm(1.8, 3.6, float(np.linalg.norm(p-S['eye'])))                                      # a sheet that comes close dwindles instead of vanishing
        if z_ < .02: continue
        M4 = M4@m.M(s=z_)
        if p[1] < .02: p[1] = .02; M4 = m.M(p, x[5]*6, z_)
        S['inst'].append(('d_paper', M4, 13, -1, ())); S['inst'].append(('stamp', M4@m.M((0, .012, 0), 0, .82), 2 if False else 7, -1, ()))
_B = {}
def burst(e, hu, B, W):
    """every drop that was standing on him"""
    if 'P' not in _B:
        P, N = [], []
        for n, k in (('d_gown', 24000), ('d_skin', 50000), ('d_hair', 3000)):
            A = np.frombuffer(e.mesh[n]['b'].read(), np.float32).reshape(-1, 16)[:k]
            if n == 'd_skin': wi = A[:, 8].astype(int); hand = np.isin(wi, [i for i, x in enumerate(hu.names) if x.startswith('wrist') or x.startswith('finger') or x.startswith('metac')]); A = A[(A[:, 1] > 1.47) | hand | (A[:, 1] < .13)]
            M4 = np.einsum('nk,nkij->nij', A[:, 12:16], B[A[:, 8:12].astype(int)]); P.append(np.einsum('nij,nj->ni', M4[:, :, :3], A[:, :3])+M4[:, :, 3]); N.append(np.einsum('nij,nj->ni', M4[:, :, :3], A[:, 4:7]))
        P, N = np.concatenate(P), np.concatenate(N); _B['P'] = P@W[:3, :3].T+W[:3, 3]; _B['N'] = N@W[:3, :3].T
    return _B['P'], _B['N']
@shot('s28')
def _(e, hu, t):
    sh = SH(); q, qr = slow(t); b = q-TI; tau = clock(1e3, (T27-.1, 1), (T27+.04, .0), (T27+9, 0.))[0]+max(t-TQ, 0); need(e, 'd_paper', paper, 200); jolt = (sm(0, .05, b)*exp(-max(b-.05, 0)*3.2)) if b > 0 else 0.; rx = -.19*exp(-.45*max(b, 0))*sin(2*pi*max(b, 0)/2.6)
    B, W = hang2(hu, t, .95, 1., jolt, rx, yaw=Y27); c9 = np.array([0, 9.0, 4.3]); I, P = eyes(hu, B, W, face(hu, B, W)+faceset()[0]*.6); Q, G = cast(e, hu, t, TQ, q); G = [(a, M4, d, k+1, z) for a, M4, d, k, z in G]
    # camera: from the ground -> behind one arrow -> with it, through the middle of the rings -> round him while time stands -> down to the other man -> time starts
    Ld = np.linalg.norm(C0-HERO); x = float(np.clip((q-176.09)/(TI-176.09), 0, 1))**1.35; tip = HERO+(C0-HERO)*(1-.34/Ld)*x; side = np.array([.30, .36, 0]); az = lambda a, d, h: c9+np.array([d*sin(a), h, d*cos(a)])
    st = lambda t: spline(t, (171.64, E0), (171.9, E0+[0, .01, -.05]), (174.2, (.75, 2.7, 17.9)), (175.6, HERO-ND*1.80+side), (176.2, HERO-ND*1.70+side)); at0 = lambda t: spline(t, (171.64, A0), (171.9, A0+[0, .02, 0]), (174.2, (.02, 6.7, 4.2)), (175.6, (.02, 8.6, 4.3)), (176.2, (.02, 8.7, 4.3))); wf = F0+16*sin(pi*sm(176.09, 176.9, t))
    if t < 176.09: eye, at, fov = st(t), at0(t), F0
    elif t < TI: eye = lerp(st(176.09), tip-ND*1.75+side, sm(176.09, 176.18, t)); at = lerp(at0(176.09), (0, 9.0, 4.3), sm(176.09, 176.4, t)); fov = wf
    else:
        u = sm(TI-.12, 177.50, t); orb = az(.03+.62*u, lerp(2.05, 2.85, u), lerp(-.42, -.18, u)); eye = lerp(HERO+(C0-HERO)*(1-.34/Ld)-ND*1.75+side, orb, sm(TI, TI+.35, t)); at = lerp((0, 9.0, 4.3), (0, 9.02, 4.2), u); fov = wf+4*u
        v = sm(177.30, 177.92, t); e1 = np.array([2.35, 1.75, 15.9])+np.array([.15, -.1, -.35])*sm(177.8, 179.65, t); a1 = np.array([2.6, 2.45-.75*sm(178.05, 178.9, t), 8.2]); vv = v*v*(3-2*v); eye = lerp(eye, e1, vv)+np.array([1.2*sin(pi*vv), -.6*sin(pi*vv), 0]); at = lerp(at, a1, sm(.25, .95, v)); fov = float(lerp(fov, 63, v))
    hl = sm(0, .02, b)*exp(-max(b-.06, 0)*.75) if b > 0 else 0.; gather = sm(174.0, 175.5, t); fd = U(c9-eye)
    L = [moon(tuple(-fd*.8+np.array([.35, -.30, 0])), .15*hl), moon(tuple(-fd*.8+np.array([-.75, -.15, 0])), .10*hl), dict(type='spot', pos=(-7, .8, 13.), dir=c9-np.array([-7, .8, 13.]), ang=9, col=(.86, .93, 1.), pow=110*(1-.6*hl), soft=12.), moon((-.10, -.25, .95), .060), dict(type='point', pos=eye+(c9-eye)*.25+[0, .8, 0], col=(.95, .96, 1.), pow=.5*hl, soft=1.2)]
    late = t >= 177.6; S = base(t, eye, at, tau=tau, dtau=1/48 if t > TQ else 1e-5, fov=float(fov), focus=float(np.linalg.norm(eye-(GP if late else c9))), apr=.0024, nearfade=float(2.2-1.7*sm(176.3, 176.6, t)*(1-sm(177.4, 177.6, t))), ra=((0, 0, 0), 30.), rb=((GP[0], .8, GP[2]), 1.6) if late else ((0, 8, 4.2), 1.9), lights=L, inst=sh.TREE()+[(a, SW(M4, (0, 13., 4.2), hu.rot((1, 0, 0), degrees(rx))) if a == 'rope' else M4, d, k, z) for a, M4, d, k, z in sh.TOW()]+him(e, hu, B, W)+I+G, poses=[B]+Q, warp=(VOL, dict(FK=flk(t), AT=tuple(map(float, c9)), SC=(-.9, 1.8, 10.5), A0=172.15, ABK=float(1-sm(TQ-.02, TQ+.1, t)))), drops=RAIN27(c9), dcol=(float(.33*(1-.86*gather)*(1-.6*hl)+.22*sm(TQ, TQ+.6, t)),)*3, gain=44, haze=(.014-.009*float(hl), 60, .04), beads={**BEAD, **HBEAD, 4: (200000, .0012, 1.2+1.6*hl, .3), 12: (60000, .0018, 1.5, .1), 5: (30000, .0018, 1.6, .2)}, tint={**TINT, **HTINT, 12: (.8, .9, 1., 1.), 13: (26., 25., 23., 0.), 7: (12., 1.6, 1.2, 0.), 10: (16., 18., 20., 0.)}, splash=((int(700000*sm(TQ, TQ+.3, t)), .0030, .34, 1.3), (int(50000*sm(TQ, TQ+.2, t)), .0011, .20, .8)), spec=(.045, .08, .62))
    dropbeads(S, 13, 7); S['beads'][12] = (40000, .0016, 1.1+1.5*sm(178.1, 178.6, t), .1); S['beads'][10] = (600, .0010, .8, .02); S['lights'] = S['lights'][:5]+[moon(tuple(fd*.9+np.array([.2, -.5, 0])), .16)]; flashes(e, S, t) if t < 172.27 else S.update(noshadow=(12, 13, 7), norain=(13, 7)); S['_e'] = e; halo(S, t, q, c9); papers(S, t, q, G)
    if t > 175.2:                                                                                     # the arrow we ride
        pull = .30*sm(175.72, 176.05, t)*(1-sm(176.09, 176.12, t)); melt = float(np.clip(b/.10, 0, 1)); T_ = tip-ND*(pull+.30*melt)+np.array([.006*sin(t*37), .006*cos(t*29), 0])*(x < 1); w = sm(175.2, 175.7, t)*(t < TQ+.02); w > 0 and (pts(S, shaft(T_[None], ND[None], .78-.30*melt, .9*w)), S['inst'].append(('d_arrow', stickM(T_, ND)@m.M(s=(1, (.78-.30*melt)/.82, 1)), 10, -1, ())))
    if b > 0:
        P0, N = burst(e, hu, *hang2(hu, TI, .95, 1., 0., 0., yaw=Y27)); n = len(P0); r = np.random.default_rng(8).random((n, 5)); g = np.random.default_rng(9).normal(0, 1, (n, 3)); front = np.exp(-((P0-C0)**2).sum(1)/.10); V = N*(.35+2.6*r[:, :1]**3+6.*(r[:, 1:2] > .90)*r[:, 2:3])+g*.35+np.c_[0*front, .5+0*front, -.9*r[:, 3]]+(N*3.+g*1.6+[0, .8, 2.6])*front[:, None]*r[:, 2:3]; k = 3.0; X = P0+V*((1-exp(-k*b))/k)-np.c_[0*front, 4.9*b*b*(.35+.9*r[:, 0]), 0*front]; vel = V*exp(-k*b)-[0, 9.8*b, 0]; ok = X[:, 1] > .02; pts(S, poly(X[ok], X[ok]+vel[ok]*(max(qr, .055)/48)+[0, 1e-4, 0], (.0013+.0036*r[:, 4]**4)[ok], np.array([.95, .97, 1.])*(1.15*exp(-b*.5-1.6*max(b-.16, 0)))*(.12+.5*r[ok, 1:2]**3)), .92)
    a = t-TQ
    if a > 0:
        r = np.random.default_rng(5)                                                                  # the blow: what stood on him leaps off; at 179.32 he meets the water
        for t0, p, n, hgt, wd in ((0., GP+[0, 1.25, .1], 500, .8, .20), (.47, GP+[.45, .05, 0], 260, 1.1, .45), (1.34, GP+[.45, .05, -.3], 900, 1.9, .85)):
            y = a-t0; z = r.random((n, 4))
            if 0 < y < 1.0: v = np.c_[(z[:, 0]-.5)*2.6, hgt*(.4+z[:, 1]**2), (z[:, 2]-.5)*2.6]; X = p+np.c_[(z[:, 0]-.5)*wd*2, 0*z[:, 0]+(z[:, 3]-.5)*(.5 if t0 == 0 else 0), (z[:, 2]-.5)*wd*2]+v*y-[0, 4.9*y*y, 0]; k = X[:, 1] > .0; pts(S, poly(X[k], X[k]+(v[k]-[0, 9.8*y, 0])/48, .0030, [.24, .27, .31]), .85)
        S['rings'] = [(GP[0]+.45, GP[2], a-.47, 1.2)]*(a > .47)+[(GP[0]+.45+.4*i, GP[2], a-1.34, 1.5) for i in range(3) if a > 1.34]
        M4 = G[-3][1]; Bg = Q[-3]; j = hu.ix['spine01']; ch = (M4@np.r_[hu.joint(Bg, 'spine01')+Bg[j, :, :3]@np.array([0, .03, .11]), 1])[:3]; d = U(M4[:3, :3]@(Bg[j, :, :3]@np.array([.25, .45, .85]))); pts(S, shaft(ch[None], -d[None], .55, .6)); S['inst'].append(('d_arrow', stickM(ch, -d)@m.M(s=.55/.82), 10, -1, ()))
    if t > 177.4: S['lights'] = [dict(type='spot', pos=GP+[1.2, 2.3, -2.4], dir=(-.36, -.55, .78), ang=40, col=(.72, .85, 1.), pow=7.*sm(177.5, 177.9, t), soft=1.5)]+[S['lights'][i] for i in (0, 1, 2, 3, 5)]
    S['eye'] = S['eye']+shake(t, .03*exp(-max(t-TI, 0)*9)*(t > TI), 6); S['fade'] = 1-sm(179.35, 179.65, t)*.5; return ex(S, 's28', 1.15*(1-.25*hl))

# ================================================================ the drums
def _hits():
    on = SG['onset']; kk = SG['kick']; o = [i/60 for i in range(int(179.7*60), int(201.*60)) if on[i] > .37 and on[i] == on[i-6:i+7].max()]; o = [x for j, x in enumerate(o) if j == 0 or x-o[j-1] > .20]; n = [float(kk[np.abs(kk[:, 0]-x).argmin(), 0]) for x in o]; return [k if abs(k-x) < .05 else x for k, x in zip(n, o)]
HITS = _hits(); HA = [x for x in HITS if x < 186.7]; ORD = [3, 1, 5, 2, 4, 0, 3, 6, 2, 5, 1, 4, 3, 5, 2, 4, 6, 3]; WHOSE = [ORD[i % len(ORD)] for i in range(len(HA))]    # one drummer leads each blow
ALL = [x for x in HA if any(abs(k-x) < .03 and s > .50 for k, s in SG['kick'])]            # on the heaviest ones everybody strikes
MINE = [sorted(x+(.012*((i*3) % 4) if w != i else 0.) for x, w in zip(HA, WHOSE) if w == i or x in ALL) for i in range(7)]
PS, DD, DS, DY = 1.18, 1.06, (.74, .80, .74), .89                                                             # drum size; the skin is at the height of the waist
def skinonly(): V, F = m.disc(.985, 0., 64, 26); r = np.hypot(V[:, 0], V[:, 2]); V[:, 1] = 1.112-.020*(1-r**2)+.012*(r > .93); return V, F
def drumbody():
    n = 64; y = np.linspace(0, 1, 9); c = np.linspace(0, 2*pi, 97); s = m.tube(np.stack([y*0, .05+y*1.1*.98, y*0], -1), (1.+.12*np.sin(np.pi*y))[:, None], n); inn = m.tube(np.stack([y*0, .05+y*1.1*.98, y*0], -1), .965, n); lip = m.tube(np.stack([.995*np.cos(c), 0*c+1.112, .995*np.sin(c)], -1), .022, 7); st = [m.beam([1.035*cos(a), .99, 1.035*sin(a)], [1.050*cos(a), .985, 1.050*sin(a)], .016) for a in np.linspace(0, 2*pi, 48, endpoint=False)]; return m.cat([s, inn, lip]+st)
NF = 9
def flapmesh(i):
    """a torn piece of skin: hinged at the rim (origin at the hinge, +x points to the centre)"""
    def f():
        r = np.random.default_rng(70+i); w = 2*pi/NF; n, k = 20, 11; u = np.linspace(0, 1, n)[:, None]; v = np.linspace(-1, 1, k)[None]; L = .97*r.uniform(.72, 1.0); ed = np.cumsum(r.normal(0, .035, (n, 2)), 0)*u; hw = w/2*(1+np.where(v < 0, ed[:, :1], ed[:, 1:])*1.6*np.abs(v)); rad = np.maximum(.97-L*u+.05*np.sin(v*7+i)*u, .005); th = v*hw; V = np.stack([.97-rad*np.cos(th), .30*u**2.2*L+.03*np.sin(u*9+v*3)*u, rad*np.sin(th)], -1).reshape(-1, 3); I = np.arange(n*k).reshape(n, k); return V, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
    return f
SL = .47
def stickmesh():
    """a thick club: grip at the origin, head at SL"""
    return m.revolve([(.001, -.13), (.021, -.125), (.018, -.05), (.018, .08), (.024, .30), (.033, SL-.05), (.031, SL-.015), (.018, SL), (.001, SL+.004)], 14)
def drumset(e): need(e, 'd_body', drumbody, 60000); need(e, 'd_head', skinonly, 60000); need(e, 'd_stick', stickmesh, 2500); [need(e, 'd_flap%d' % i, flapmesh(i), 5000) for i in range(NF)]
def adrum(p, ry=0., s=DS, tear=0.):
    D0 = m.M(p, ry, s); I = [('d_body', D0, 8, -1, ())]
    if tear <= 0: return I+[('d_head', D0, 9, -1, ())]
    for i in range(NF): a = i*2*pi/NF+.2; q = tear-.018*((i*4) % NF)/NF; up = 1.05*exp(-max(q-.12, 0)*3.0)*sm(0, .10, q); dn = 1.35*sm(.30, 1.0, q)*(.75+.25*((i*5) % 3)/2); I.append(('d_flap%d' % i, D0@m.M((.97*cos(a), 1.105, .97*sin(a)), pi-a)@m.M(rz=up*(.8+.4*((i*2) % 3)/2)-dn+.05*sin(q*9+i)*exp(-q)), 9, -1, ()))
    return I
def swing(t, h, big=1.):
    """one hand: 0 on the skin, 1 over the head. It falls exactly on the blow, rebounds, dips a little and is drawn up before the next one"""
    nx = [x for x in h if x > t]; ls = [x for x in h if x <= t]; tl = ls[-1] if ls else -99.; tn = nx[0] if nx else 1e9; rest_ = .24+.035*sin(2*pi*t/.895+len(h)); reb = lambda a: rest_*(1-exp(-a*9))+.16*sin(min(a*9, pi))*exp(-a*2)
    g = min(max((tn-tl)/.8, .45), 1.)*big; w = min(.62, (tn-tl)*.62); D_ = .115
    if t > tn-D_: return g*(1-((t-tn+D_)/D_)**2.2)
    b = reb(t-tl); k = sm(tn-D_-w, tn-D_-.01, t); return b*(1-k)+g*k-(.10*sin(pi*sm(tn-D_-w*1.35, tn-D_-w*.7, t))*b/rest_ if tn < 1e8 else 0.)
def _sn(t, p): return sin(t*2.1+p*2.3)+.5*sin(t*4.7+p)
def drummer(hu, t, hits, z=DD/PS, top=DY/PS, both=None, seed=0, big=1.):
    """a big drum, played standing: feet apart, knees soft; the waist and the back lead, the arm follows, the club meets the middle of the skin on the blow. The two hands take turns"""
    hits = list(hits); f = lambda t, j: both if both is not None else swing(t, hits[j::2], big)
    a = [f(t, j) for j in (0, 1)]; a1 = [f(t+.055, j) for j in (0, 1)] if both is None else a; R = hu.rest(); mx, mn = max(a1), min(a1); gr = sin(2*pi*(t-.1)/.895+seed*.9); lean = 27-34*mx+2*sin(seed)+2.6*gr; root = [.05*(a1[1]-a1[0])+.022*sin(pi*t/.895+seed), .865+.05*mx-.06*(1-mn)-.014*(1+gr), .02-.07*mx+.03*(1-mx)]; torso(hu, R, lean, 6-8*max(a), (a1[1]-a1[0])*24, -(a1[1]-a1[0])*18); alive(hu, R, .7, 1., .2, seed*1.7); BB = hu.bones(R, root); St = []
    for s, x in LR: leg(hu, R, s, (.29*x, .075, .10*x-.06), BB, (.45*x, 0, 1.), 0)
    tipd = np.array([0, top+.012, z-.06])
    for (s, x), q in zip(LR, a):
        st = U(lerp((-.10*x, -.34, 1.), (-.18*x, .62, -.80), min(q*1.12, 1.))+np.array([.10*x*sin(q*pi), .5*sin(q*pi), 0])); P0 = tipd+np.array([.07*x, 0, 0])-U((-.10*x, -.34, 1.))*SL; P = lerp(P0, (.27*x, 1.88, .02), q)+np.array([.07*x*sin(q*pi), 0, .16*sin(q*pi)])+.012*np.array([_sn(t, seed+x), _sn(t, seed+x+3), 0])*min(q*4, 1); d = U(lerp((-.10*x, -.42, 1.), (-.10*x, .90, .10), q)); grip(hu, R, s, P, d, -st, (x*1., -.4+.4*q, -.35), BB); St.append((P, st))
    return hu.bones(R, root, finger=FIST), St
def stickM(P, d): d = U(d); x = U(np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0])); M4 = np.eye(4, dtype=np.float32); M4[:3, 0], M4[:3, 1], M4[:3, 2], M4[:3, 3] = x, d, np.cross(x, d), P; return M4
def row(e, hu, t, hits, tear=0., both=None, big=1.):
    """seven drums on an arc, drummers behind them, faces to us; hits: a list for each"""
    drumset(e); Q = []; I = []; pos = []
    for i in range(7): a = -1.05+.35*i; p = np.array([9.5*sin(a), 0, -9.5*cos(a)+3]); B, St = drummer(hu, t, hits[i], both=None if both is None else both(i), seed=i, big=big*(1-.10*((i*3) % 4)/4)); Q.append(B); W = m.M(p+np.array([DD*sin(a), .0, -DD*cos(a)]), -a, PS); I += adrum(p, i*.4, tear=tear)+[('they%d' % (i % 3), W, 5, i, ())]+[('d_stick', W@stickM(P, d), 5, -1, ()) for P, d in St]; pos.append(p)
    return Q, I, pos
def jump(S, pos, t, hits, n=260, R=.66, y=DY, amp=1., i=1.):
    """the water standing on a skin leaps with every blow on that skin, highest in the middle where the club lands"""
    P = []; r = np.random.default_rng(2); q = r.random((n, 6)); th = q[:, 0]*2*pi; rr = R*q[:, 1]**.7
    for j, p in enumerate(pos):
        for t0 in [x for x in hits[j] if x <= t < x+.9]: a = t-t0; v = amp*(.8+3.0*q[:, 2]**1.6*(1.25-.8*rr)); h = v*a-4.9*a*a; k = h > 0; w = a*(.15+.9*q[:, 3]); X = np.c_[p[0]+(rr+w)*np.cos(th+j), y+h, p[2]+(rr+w)*np.sin(th+j)][k]; P.append(poly(X, X+np.c_[0*h, (v-9.8*a)/48, 0*h][k], .0045, np.array([1., .96, .92])*i))
    if P: pts(S, np.concatenate(P), .85)
CK = {}
def fractal(a, b, r, n=5, k=.17):
    P = [np.asarray(a, float), np.asarray(b, float)]
    for _ in range(n): P = [z for x, y in zip(P, P[1:]) for z in (x, (x+y)/2+np.array([-(y-x)[1], (y-x)[0]])*r.normal(0, k))]+[P[-1]]
    return np.array(P)
def crack(i, p, to):
    if i in CK: return CK[i]
    r = np.random.default_rng(300+i); A = fractal(p, to, r, 6); L = np.linalg.norm(np.diff(A, axis=0), axis=1); s = np.r_[0, np.cumsum(L)]/L.sum(); o = [(A, s, 1.)]; T = np.asarray(to, float)-p
    for b in r.integers(6, 58, 9): q = A[b]; g = atan2(T[1], T[0])+r.choice([-1, 1])*r.uniform(.45, 1.1); l = r.uniform(.5, 2.0)*(1-s[b]*.4); E = fractal(q, q+np.array([cos(g), sin(g)])*l, r, 4, .15); o.append((E, s[b]+np.linspace(0, 1, len(E))*l/8, .55))
    CK[i] = o; return o
def cracks(S, t, pos, ks, who, to, t1=1e9, off=None, i=1.):
    """each blow opens the ice from under its own drum towards us; water spits out of the crack while it runs"""
    P = []
    for n, k0 in enumerate(ks):
        if k0 >= min(t, t1): break
        p = pos[who[n]]; q = np.array([p[0]*.97, p[2]+.76]); a = t-k0; g = a*2.6; f = .13+1.25*exp(-a*4.5)
        for A, s, w in crack(n, q, to(n, q)):
            k = s[1:] < g; X = np.c_[A[:, 0], np.full(len(A), .012), A[:, 1]]; tw = .55+.45*np.sin(np.arange(len(A)-1)*2.399+n)**2; wd = .0062*(1-s[1:]*.55)*w
            if k.any():
                P.append(poly(X[:-1][k], X[1:][k], wd[k], np.array([.60, .82, 1.])*(f*tw[k]*w*i)[:, None])); P.append(poly(X[:-1][k]+[.022, 0, .018], X[1:][k]+[.022, 0, .018], wd[k]*.5, np.array([.5, .75, 1.])*(f*tw[k]*w*i*.35)[:, None])); age = a-s[1:]/2.6; e_ = k & (age < .5) & (age > 0)
                if e_.any(): j = np.repeat(np.flatnonzero(e_), 5); rr = np.random.default_rng(n*31+len(A)); V = np.stack([rr.normal(0, .35, (len(A), 5)), rr.random((len(A), 5))*2.0+.5, rr.normal(0, .35, (len(A), 5))], -1); v = V[j, np.tile(np.arange(5), e_.sum())]; b = age[j]; Y = X[1:][j]+v*b[:, None]-np.c_[0*b, 4.9*b*b, 0*b]; z = Y[:, 1] > 0; P.append(poly(Y[z], Y[z]+(v[z]-np.c_[0*b, 9.8*b, 0*b][z])/48, .0035, np.array([.75, .9, 1.])*w*.45*i))
    if P: P = np.concatenate(P); pts(S, off(P) if off else P)
def toward(n, q): r = np.random.default_rng(500+n); return np.array([q[0]*.35+r.uniform(-1.6, 1.6), q[1]+r.uniform(5.2, 8.5)])
SKT = {8: (1., .60, .42, .9), 9: (2.6, 2.1, 1.6, 1.2)}
@shot('s29a')
def _(e, hu, t):
    sh = SH(); Q, I, pos = row(e, hu, t, MINE); eye = spline(t, (179.65, (-3.3, 1.45, .1)), (183.2, (-.4, 1.60, .2)), (186.9, (3.0, 1.75, -.2))); tgt = spline(t, (179.65, (-1.1, 1.05, -5.6)), (183.2, (.2, 1.0, -6.)), (186.9, (.9, 1.0, -6.))); rec = [(x, w) for x, w in zip(HA, WHOSE) if t-1.6 < x <= t]; hk = max([exp(-(t-x)*9)*(1. if x in ALL else .4) for x, _ in rec] or [0]); rg = [(pos[w][0], pos[w][2], t-x, 5.) for x, w in rec]
    S = base(t, eye, tgt, fov=46, focus=7., apr=.004, nearfade=2., ra=((0, 0, -4), 26.), rb=((0, 1, -5), 11.), lights=[sh.firelight(t, 28, (0, 2.4, -14)), moon((.35, -.5, -.8), .055), moon((.0, -.30, 1), .075)], inst=sh.ringforest(9, 15., c=(0, -2))+I, poses=Q, rings=rg, ripple=(1.2, .5, 0, .25), fire=[sh.fire(t+j*3.7, (x, .1, z), (w_, h_, 3.), i=.012, rad=.016, n=n_) for j, (x, z, w_, h_, n_) in enumerate(((0, -14, 1.0, 5.2, 70000), (-.75, -13.8, .6, 2.6, 30000), (.8, -14.3, .7, 3.3, 36000), (.25, -13.5, .5, 1.7, 20000)))], drops=sh.rain(eye, tgt, ((0, 9, -5), (22, 9, 22)), nn=220000, nf=1300000), splash=((300000, .0022, .30, 1.0), (800000, .0018, .30, 1.0)), tint={**TINT, **SKT}, beads={**BEAD, 5: (30000, .0018, 2.0, .2), 8: (60000, .0020, .5, .1), 9: (9000, .0014, .4, .02)}, haze=(.016, 60, .05), gain=52)
    jump(S, pos, t, MINE, 900); cracks(S, t, pos, HA, WHOSE, toward, i=2.2); strings(S, t, 1, .10, 14.); S['eye'] = S['eye']+shake(t, .016*hk, 9); return ex(S, 's29a', .45)

# ================================================================ s29b: water stands up on the skin
PAT = {}; NC, NJ = 1300, 26
def pattern(k, n=9000):
    """points on the still lines of a vibrating skin"""
    if k in PAT: return PAT[k]
    r = np.random.default_rng(k)
    if k == 0: a = r.random(n)*2*pi; q = .93*np.sqrt(r.random(n)); P = np.c_[q*np.cos(a), q*np.sin(a)]
    else: g = 700; x = np.linspace(-1, 1, g); X, Z = np.meshgrid(x, x, indexing='ij'); R = np.hypot(X, Z); A = np.arctan2(Z, X); c_ = np.cos; C_ = lambda a: np.clip(R*a, 0, 1); f = {1: lambda: c_(3.6*pi*R)+.75*C_(1.6)*c_(6*A)*np.sin(2.4*pi*R), 2: lambda: c_(4.6*pi*R)+.95*C_(1.5)*c_(8*A)*np.sin(3.1*pi*R), 3: lambda: c_(5.4*pi*R)+1.05*C_(1.4)*c_(12*A)*np.sin(3.6*pi*R), 4: lambda: c_(6.6*pi*R)+1.0*C_(1.3)*c_(12*A)*np.sin(4.4*pi*R)+.45*C_(1.)*c_(6*A)}[k](); gx, gz = np.gradient(f, x, x); w = np.exp(-(f/(np.hypot(gx, gz)+.6)/.0085)**2)*np.clip((.95-R)/.05, 0, 1); w /= w.sum(); i = r.choice(g*g, n, p=w.ravel()); P = np.c_[x[i//g], x[i % g]]+r.normal(0, .0030, (n, 2))
    C = [P[0]]                                                                                # beads of water, evenly spaced along the lines
    for p in P[1:]:
        if len(C) >= NC*2: break
        if ((np.asarray(C)-p)**2).sum(1).min() > (.021 if k else .042)**2: C.append(p)
    P = np.asarray(C); P = P[np.lexsort((np.hypot(P[:, 0], P[:, 1]), np.round(np.arctan2(P[:, 1], P[:, 0])*20)))]; PAT[k] = P[np.linspace(0, len(P)-1, NC).round().astype(int)]; return PAT[k]
    PAT[k] = P[np.lexsort((np.hypot(P[:, 0], P[:, 1]), np.round(np.arctan2(P[:, 1], P[:, 0])*20)))]; return PAT[k]
BHIT = [186.82, 187.40, 188.05, 188.30, 189.07, 189.85, 190.74, 191.42, 192.10]; BMORPH = {186.82: (0, 1), 188.30: (1, 2), 190.74: (2, 3), 192.10: (3, 4)}
@shot('s29b')
def _(e, hu, t):
    sh = SH(); drumset(e); n = NC*NJ; q = np.random.default_rng(1).random((n, 4)); cq = np.repeat(np.random.default_rng(2).random((NC, 3)), NJ, 0); jj = np.tile(np.arange(NJ)/(NJ-1.), NC); P = np.repeat(pattern(0), NJ, 0); hh = np.zeros(n); vv = np.zeros(n)
    for k in BHIT:
        if t < k: break
        a = t-k; big = k in BMORPH; A = {190.74: 1.25, 192.10: 1.5}.get(k, 1. if big else .62); th = np.arctan2(P[:, 1], P[:, 0]); v = A*(.25+2.6*(.35+.65*cq[:, 0])*jj*(.8+.2*q[:, 0])*(.45+.55*np.cos(th*3+k)**2)*(.35+.65*(1-np.hypot(P[:, 0], P[:, 1])))); T = np.maximum(2*v/9.8, .22); u = np.clip(a/np.maximum(T, .30), 0, 1); h = np.maximum(v*a-4.9*a*a, 0)
        if big: B0, B1 = (np.repeat(pattern(z), NJ, 0) for z in BMORPH[k]); P = B0+(B1-B0)*(u*u*(3-2*u))[:, None]
        m_ = h > hh; hh = np.where(m_, h, hh); vv = np.where(m_, v-9.8*a, vv)
    last = max([x for x in BHIT if x <= t] or [t-9]); th = np.arctan2(P[:, 1], P[:, 0]); tr = (.030+.075*np.exp(-(t-last)*1.0))*jj*(.45+.55*cq[:, 1])*(.35+.65*np.cos(th*3+t*.5)**2)*(.80+.20*np.sin(t*(13+6*cq[:, 2])+cq[:, 1]*6)); jt = (q[:, :2]-.5)*(.016*(1-jj)+.003)[:, None]*(1+3*hh)[:, None]; top_ = jj > .99; fl = exp(-(t-last)*7); X = np.c_[P[:, 0]*.95+jt[:, 0], 1.112+.006+hh+np.abs(tr), P[:, 1]*.95+jt[:, 1]]; A = np.c_[X, X+np.c_[0*hh, vv/48*(hh > 0), 0*hh]+[0, 2e-4, 0], np.where(top_, .0062+.0050*cq[:, 2]**2, .0014+.0022*q[:, 2]**3), np.tile([1., .97, .94], (n, 1))*np.where(top_, .55, .12+.34*q[:, 3]**2)[:, None]*(1+.6*fl)]
    a = .55+.11*(t-186.76); el = float(lerp(.98, .50, sm(186.76, 192.6, t))); D_ = 2.55; eye = np.array([D_*cos(el)*sin(a), 1.12+D_*sin(el), D_*cos(el)*cos(a)]); dirl = lambda b, y, d: np.array([d*sin(b), y, d*cos(b)])
    I = adrum((0, 0, 0), .3, (1, 1, 1))                                                       # the clubs that do it, coming in from the far side
    for b, hs in ((a+2.75, BHIT[0::2]), (a-2.75, BHIT[1::2])):
        s = [x for x in hs if x-.30 < t < x+.45]
        if s: q0 = t-s[0]; up = 1-(1-min(-q0/.30, 1.))**2.2 if q0 < 0 else sm(0, .45, q0); tip = np.array([.55*sin(b), 1.125, .55*cos(b)]); d = U(np.array([-sin(b), -.45-.35*up, -cos(b)])); I.append(('d_stick', stickM(tip-d*SL*1.7+np.array([1.15*sin(b), 1.0, 1.15*cos(b)])*up, d)@m.M(s=1.7), 5, -1, ()))
    S = base(t, eye, (0, 1.12+.10, 0), fov=44, focus=D_, apr=.004, nearfade=.6, water=False, ra=((0, 0, 0), 20.), rb=((0, 1, 0), 1.4), lights=[dict(type='point', pos=dirl(a+pi-.35, 2.0, 2.4), col=(1., .66, .38), pow=.42*(1+.5*fl), soft=.6, shadow=1, near=.2), dict(type='point', pos=dirl(a+pi*.55, 1.9, 2.6), col=(.45, .66, 1.), pow=.38, soft=.4), moon(tuple(-dirl(a+.4, .9, 1.)), .012)], inst=I, drops=[((0, 3.2, 0), (2.6, 2.1, 2.6), 9000, .0014, 8.)], splash=((0, 0, 1, 1), (26000, .0009, .22, .5)), gain=26, haze=(.006, 8, .1), beads={**BEAD, 8: (60000, .0009, 1.0, .03), 5: (1500, .001, 1., .05), 9: (1000, .0008, .3, .02)}, spec=(.060, 1., .045), tint={**TINT, 8: (5., 2.9, 2.0, 1.), 9: (17., 12.6, 9., 1.2), 5: (6., 4.2, 3., 1.)})
    pts(S, A, 1.); S['eye'] = S['eye']+shake(t, .010*fl, 9); return ex(S, 's29b', .85)

# ================================================================ s29c: the climb: the back of a real climber, hands and feet on the real rungs, one limb at a time
RZ = lambda y: 2.2-.0577*y
def climb2(hu, t, T=1.79, y0=6.55):
    c = (t-193.88)/T+.05; Y = y0+.11+.5*c+.013*sin(c*8*pi-1.2); g = lambda c: 45+90*(c % 1.); R, _ = hu.mocap('13_33', g(c), 0); w = sm(.75, 1., c % 1.)
    if w: R1 = hu.mocap('13_33', g(c)-90, 0)[0]; R = np.array([hu.near(R1[i]@R[i].T, 1-w)@R[i] for i in range(len(R))])
    F = hu.rot((0, 1, 0), 180); R = np.array([F@x for x in R]); f = R[hu.J['Hips']]@np.array([0, 0, 1.]); fix = hu.rot((0, 1, 0), -degrees(atan2(f[0], f[2]))*.8); R = np.array([fix@x for x in R])          # the climber faces -z; keep a little of his turning
    for j in ('Neck1', 'Head'): R[hu.J[j]] = hu.rot((1, 0, 0), -16)@R[hu.J[j]]
    zw = RZ(Y+1.)+.43; loc = lambda x, n: np.array([x, .5*n-Y, zw-RZ(.5*n)]); mv = lambda o: (floor(c+o)+sm(.0, .23, (c+o) % 1.), sin(sm(.0, .23, (c+o) % 1.)*pi)); hb, fb = round((y0+1.62)/.5), round((y0+.10)/.5)
    LM = {'Left': (0., .25), 'Right': (.5, .75)}; (_, l1), (_, l2) = mv(0.), mv(.5); root = [.045*(l2-l1)*-1., .93, .02*(l1+l2)]; BB = hu.bones(R, root)           # lean onto the hand that holds
    for s, x in LR:
        oh, of = LM[s]; n, l = mv(oh); P = loc(.19*x, hb+n-(oh > 0))+[0, .06*l, -.11*l]; grip(hu, R, s, P, (0, .72, .70), (x*1., 0, 0), (x*.9, -.9, -.25), BB, r=.030); n, l = mv((of+.5) % 1.); P = loc(.13*x, fb+n)+[0, .095+.07*l, -.115-.11*l]; leg(hu, R, s, P, BB, (.75*x, .1, 1.), 8+18*l)
    return hu.bones(R, root, finger=FIST), m.M((0, Y, zw), pi)
@shot('s29c')
def _(e, hu, t):
    sh = SH(); B, W = climb2(hu, t); y = W[1, 3]; Y, YW = hang2(hu, t, .30, .3); u = (t-193.88)/3.56; hp = np.array([0, y+1.05, W[2, 3]]); eye = np.array([3.0, y+.40-.45*u, 4.35-.1*u]); tgt = np.array([.0, y+1.24+.36*u, 2.9]); fl = hit(t, dec=8); h = (W@np.r_[hu.joint(B, 'head'), 1])[:3]+[0, .16, -.12]; L = dict(type='spot', pos=h, dir=(.03*sin(t*1.7), .30+.45*sm(194.6, 196.6, t), -.8), ang=52, col=WARM, pow=.55, soft=.12, shadow=1, near=.12)
    S = base(t, eye, tgt, fov=50, focus=np.linalg.norm(eye-hp), apr=.004, nearfade=2.2, ra=((0, 0, 0), 30.), rb=(tuple(hp+[0, .3, 0]), 1.6), lights=[L, moon((-.72, -.42, .30), .16+.10*fl), moon((.75, -.35, .45), .05), dict(type='point', pos=(-9, 1.5, 12), col=FIRE, pow=7*(1+fl), soft=1.)], haze=(.008, 60, .02), inst=sh.TREE()+sh.TOW()+[('me', W, 3, 0, ())]+him(e, hu, Y, YW, 1), poses=[B, Y], drops=sh.rain(eye, hp, ((0, 9, 1), (20, 9, 20)), nn=260000, nf=1700000), splash=((600000, .0034, .34, 1.7), (110000, .0010, .20, 1.)), beads={**BEAD, **HBEAD, 4: (200000, .0012, 1.8, .25), 3: (160000, .0011, .55, .25), 8: (120000, .0020, 1.2, .1)}, tint={**TINT, **HTINT, 4: (.55, .10, .08, 1.3), 3: (2.6, 2.8, 3.1, .5), 8: (1.5, 1.5, 1.6, .8)}, spec=(.17, 1., .55))
    return ex(S, 's29c', 1.05)

# ================================================================ s29d, s30: a held breath; the skins split and the rain is thrown out of the world
FP = np.array([.55, 0, 9.6]); TB = 201.; NEARH = [199.48, 199.63, 199.78, 199.92, 200.84]
def circle(e, hu, t, tear=0.):
    """the seven drums, the dancers round the fire, and one drum close to us"""
    a = t-200.84; kick_ = springy(max(t-TB, 0), 6.5, 2.6)
    def both(i, l0=0.): u = sm(197.75+l0+.12*((i*3) % 5)/5, 199.5+.25*((i*2) % 5)/5, t); return float(u*(1.05+.035*sin(t*6.5+i)*sm(199, 200.6, t))-.10*sin(pi*sm(197.6, 198.2, t))*(1-u)+.10*(1-u) if t < 200.72 else max(1.05*(1-((t-200.72)/.12)**2.2), 0.) if a < 0 else .62*sm(.10, .55, a)*exp(-max(a-.5, 0)*.9)+.22*sm(.3, 1.2, a))
    Q, I, pos = row(e, hu, t, [[]]*7, tear, both); tt = 197.44+3.2*(1-exp(-(min(t, 201.4)-197.44)*.55))+max(t-201.4, 0)*.25; q, C = crowd2(hu, tt, 46, .35, 1.1, 2.6, 2); out = []
    for j, (n, M4, b, c, z) in enumerate(C): p = M4[:3, 3].astype(float); d = U(p); r_ = SW(M4, p, hu.rot(np.cross([0, 1., 0], d), 26*kick_*(.7+.6*((j*.618) % 1)))); r_[:3, 3] += (d*.35*sm(.03, .6, t-TB-.02*np.hypot(p[0], p[2]))*(t > TB)).astype(np.float32); out.append((n, r_, b, c+7, z))
    nb = None if t < 199.95 else float((.30*(1-exp(-(t-199.92)*13))*(1-sm(200.0, 200.3, t))+sm(199.95, 200.55, t)*(1.05+.03*sin(t*7))) if t < 200.72 else both(0)); B, St = drummer(hu, t, NEARH, both=nb, seed=3, big=.75); W = m.M(FP+[-DD*cos(.16), 0, -DD*sin(.16)], pi/2-.16, PS); n = len(Q)+len(q); return Q+q+[B], I+out+adrum(FP, .15, tear=tear)+[('they2', W, 5, n, ())]+[('d_stick', W@stickM(P, d), 5, -1, ()) for P, d in St], pos
FAR = lambda: forest('dr', 9, (-46, 46, -46, 46), lambda x, z: min(hypot(x, z)-16, 99 if z < 8 else abs(x)-15))
def tearline(S, a, w):
    """the split runs across the near skin before it opens"""
    r = np.random.default_rng(12); P = []
    for i in range(NF): b = (i+.5)*2*pi/NF+.2-.15; A = fractal((0, 0), (.67*cos(b), .67*sin(b)), r, 4, .10); s = np.linspace(0, 1, len(A)); k = s[1:] < a; X = np.c_[FP[0]+A[:, 0], np.full(len(A), DY+.006), FP[2]+A[:, 1]]; k.any() and P.append(poly(X[:-1][k], X[1:][k], .0065*(1-s[1:][k]*.5), np.array([1., .90, .74])*w))
    if P: pts(S, np.concatenate(P))
CAM = lambda t: (spline(t, (197.44, (2.9, 3.4, 16.4)), (199.4, (1.75, 2.75, 13.6)), (201.0, (1.15, 2.38, 12.65)), (202.6, (1.05, 2.33, 12.5))), spline(t, (197.44, (.3, 1.9, 0)), (199.4, (.25, 1.50, 4.)), (201.0, (.25, 1.20, 6.6)), (202.6, (.25, 1.20, 6.7))))
@shot('s29d')
def _(e, hu, t):
    sh = SH(); tau, r = clock(t, (197.2, 1.), (199., .22), (200.7, .012)); Q, I, pos = circle(e, hu, t); eye, tgt = CAM(t); u = sm(197.44, 200.8, t); q0 = t-200.84; sk = exp(-max(q0, 0)*8)*(q0 >= 0)
    S = base(t, eye, tgt, tau=tau, dtau=r/48+1e-5, fov=50, focus=float(np.linalg.norm(eye-FP)), apr=.0035, nearfade=1.6, ra=((0, 0, 0), 30.), rb=((0, 1, 2), 13.), lights=[sh.firelight(t, 22*(1-.45*u)), moon((.0, -.28, 1), .065), moon((.3, -.55, -.7), .065)], inst=FAR()+I, poses=Q, drops=sh.rain(eye, (0, 2, 0), ((0, 11, 2), (26, 11, 26)), nn=260000, nf=1900000), fire=[sh.fire(t, i=.036*(1-.5*u), size=(1.1, 3.4*(1-.35*u), 3.2))], splash=((800000, .0030, .30, 1.3), (1200000, .0022, .30, 1.3)), gain=48-8*u, tint={**TINT, **SKT}, beads={**BEAD, 5: (30000, .0018, 1.7, .2), 9: (9000, .0016, .7, .02), 8: (60000, .0020, .7, .1)}, haze=(.014, 60, .05))
    cracks(S, t, pos, HA, WHOSE, toward, i=.9); strings(S, t, 3, .12, 14.); jump(S, [FP]+pos, t, [NEARH]+[[200.84]]*7, 900, amp=.8)
    if q0 >= 0: tearline(S, min(q0/.12, 1.05), 2.4); S['eye'] = S['eye']+shake(t, .02*sk, 9)
    return ex(S, 's29d', .72)
RMAX, RK = 52., 1.15
PUSH = '''uniform float WR,WB;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){vec3 d=p-vec3(0,1.,0);float q=length(d);vec3 n=d/q;if(q<WR){float w=WR-q;q=WR*(1.-.10*r.x*r.x)+.4*sin(n.x*19.+n.y*23.+WR*.7);p=vec3(0,1.,0)+n*q;s=n*(.16+.55*WB)-vec3(0,.10,0);c*=5.5*exp(-w*.012);rad*=1.3;}else c*=1.+5.*exp(-(q-WR)*.7);if(p.y<0.)c=vec3(0);}'''
def RF(a): return RMAX*(1-exp(-RK*a))
_T = {}
def canopy(e):
    """a sample of the drops standing on every tree"""
    if 'P' not in _T:
        P = []; r = np.random.default_rng(3); buf = {}
        for n, M4, *_ in FAR():
            if n not in buf: buf[n] = np.frombuffer(e.mesh[n]['b'].read(), np.float32).reshape(-1, 16)[:, :3]
            k = {'t': 1300, 'p': 700, 's': 500}.get(n[0], 140); A = buf[n][r.integers(0, len(buf[n]), k)]; P.append(A@M4[:3, :3].T+M4[:3, 3])
        P = np.concatenate(P); d = np.linalg.norm(P-[0, 1., 0], axis=1); k = d < RMAX-3; _T['P'], _T['d'] = P[k], d[k]; _T['a'] = -np.log(1-d[k]/RMAX)/RK; _T['r'] = r.random((k.sum(), 5))
    return _T['P'], _T['d'], _T['a'], _T['r']
@shot('s30')
def _(e, hu, t):
    sh = SH(); a = t-TB; Rw = RF(a); Q, I, pos = circle(e, hu, t, a+.03); c0, g0 = CAM(TB+min(a, 1.2)*.6); k = sm(.55, 3.55, a); eye = lerp(c0, (1.6, 5.4, 19.5), k)+[0, .25*sm(0, .8, a), 0]; tgt = lerp(g0, (.1, 3.2, -4), sm(.15, 1.9, a)); fl = exp(-a*7); wet = 1-sm(1.0, 2.1, a); ember = .26+.74*exp(-a*5)
    S = base(t, eye, tgt, tau=t, fov=float(50+10*sm(.1, .8, a)-6*k), focus=float(lerp(np.linalg.norm(eye-FP), 16, k)), apr=.0035*(1-k), nearfade=2.6, ra=((0, 0, 0), 38.), rb=((0, 1, 2), 13.), lights=[sh.firelight(t, 12*ember+20*fl), moon((.0, -.28, 1), .008+.10*wet), moon((.3, -.55, -.7), .010+.075*wet)], inst=FAR()+I, poses=Q, warp=(PUSH, dict(WR=float(Rw), WB=float(exp(-a*1.2)))), kill=0., gap=(0., float(Rw*.98+.4), float(Rw), float(-Rw)), drops=sh.rain(eye, (0, 2, 0), ((0, 13, 0), (34, 13, 34)), nn=200000, nf=int(3400000*(1-sm(1.9, 2.5, a)))+100), dcol=(float(.33*(1-sm(1.2, 2.3, a))),)*3, fire=[dict(sh.fire(t, i=.026*ember+.04*fl), size=(1.0*(.4+.6*ember), 3.2*(.18+.82*ember), 3.*(.22+.78*ember)))], splash=((int(900000*wet)+10, .0030, .34, 1.7), (int(900000*(1-sm(.1, .4, a)))+10, .0024, .5, 1.4+4*fl)), rings=[(0, 0, a*3.2, 4.), (0, 0, a*2.3, 3.), (FP[0], FP[2], a*2.2, 2.)], ripple=(1.3*(1-.75*sm(.8, 2.5, a)), .35, .5*k, .004), tint={**TINT, **SKT}, beads={**BEAD, 5: (30000, .0018, 1.6, .2), 9: (5000, .0014, .8, .02), 8: (60000, .0020, .7, .1)}, gain=44, haze=(.012, 60, .05), spec=(.022, .12, .30), sky=np.array((.0006, .0009, .0015))*k)
    # what stood on the near skin goes up with it
    n = 2600; q = np.random.default_rng(31).random((n, 6)); th = q[:, 0]*2*pi; rr = .66*np.sqrt(q[:, 1]); v = np.c_[np.cos(th)*rr*(1.+2.6*q[:, 2]), 1.4+5.0*q[:, 3]**1.4*(1.1-.5*rr), np.sin(th)*rr*(1.+2.6*q[:, 2])]; b = np.maximum(a-.02*q[:, 4], 0); X = np.c_[FP[0]+rr*np.cos(th), np.full(n, DY+.01), FP[2]+rr*np.sin(th)]+v*b[:, None]-np.c_[0*b, 4.9*b*b, 0*b]; z = X[:, 1] > .02; pts(S, poly(X[z], X[z]+(v[z]-np.c_[0*b, 9.8*b, 0*b][z])/48, .0030+.0022*q[z, 5]**2, np.array([1., .95, .90])*(.22+.6*fl)*exp(-a*1.8)), .85)
    # the front passes through the trees: whatever stood on the leaves is knocked off in one sheet
    P, d, ad, r = canopy(e); b = a-ad; k_ = (b > 0) & (b < 1.7)
    if k_.any(): b = b[k_]; P, d, r = P[k_], d[k_], r[k_]; D = (P-[0, 1., 0])/d[:, None]; g = (1-np.exp(-2.2*b))/2.2; sp = (5.+9.*r[:, 0])[:, None]; X = P+D*sp*g[:, None]+np.c_[(r[:, 1]-.5)*1.6*b, 1.2*r[:, 2]*b-4.9*b*b, (r[:, 3]-.5)*1.6*b]; v = D*sp*np.exp(-2.2*b)[:, None]-np.c_[0*b, 9.8*b, 0*b]; z = X[:, 1] > 0; pts(S, poly(X[z], X[z]+v[z]/30, .008+.010*r[z, 4]**2, np.array([.72, .88, 1.])*(1.7*np.exp(-b[z]*2.0)*np.minimum(b[z]*20, 1))[:, None]))
    # and it runs over the water as a low wall of spray
    if Rw < 47: n = 9000; r = np.random.default_rng(17).random((n, 4)); th = r[:, 0]*2*pi; R = Rw-3.2*r[:, 1]**2; X = np.c_[R*np.cos(th), (.05+2.4*r[:, 2]**5)*(1-r[:, 1])*(.7+.3*np.sin(th*23)+.3*np.sin(th*61))*(1+Rw*.02), R*np.sin(th)]; pts(S, poly(X, X+np.c_[np.cos(th), .3+0*th, np.sin(th)]*.16, .007+.010*r[:, 3]**2, np.array([.75, .90, 1.])*(.26*exp(-Rw*.022))))
    def off(P): r = np.random.default_rng(6); j = r.normal(0, 1, (len(P), 3))*[.9, 0, .9]*(1-exp(-a*1.4)); P[:, :3] += j; P[:, 3:6] += j; P[:, 7:] *= 1.5*exp(-a*1.15)*(r.random(len(P)) > .25*a)[:, None]; return P       # the ice is in pieces
    cracks(S, TB, pos, HA, WHOSE, toward, off=off, i=.55); strings(S, t, 3, .3*exp(-a*2.2), 14., cut=a*2.4); S['eye'] = S['eye']+shake(t, .035*exp(-a*5), 6); return ex(S, 's30', .80*(1+.35*fl))
