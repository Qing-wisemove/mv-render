"""shots.py : sample 84.9 .. 104.6 s. One function per shot: f(t) -> settings, items. The crowd, the lanterns and the camera all live in the same metres as the bakes."""
import math, numpy as np
import sets as W_, people as Pe, act, ink as Ik; from sets import COL; from act import key, S, E5, ZB; from eng import V, nz, TRS, D
W = None; A0, A1 = 84.90, 104.60; AUD = np.load(D+'audio.npz'); KICK = [91.42, 93.0, 94.6, 96.15, 97.75, 99.35, 100.9, 102.5, 104.1]
def setup(E): global W; W = W_.World(E); return W
def env(n, t): return float(np.interp(t, AUD['t'], AUD[n]))
def pulse(t, k=5.): return sum(math.exp(-(t-a)*k) for a in KICK if t >= a)
def hand_cam(t, s=1., a=.010): return np.array([a*s*(math.sin(t*1.7)+.5*math.sin(t*3.1+1)), a*s*(math.sin(t*1.3+2)+.4*math.sin(t*3.7)), 0])
GOLD = dict(FogA=(.050, .050, .052), FogB=(.42, .215, .085), Sk=(.105, .090, .085), Gd=(.090, .055, .030))
def nearest(P, C, c, n, pw, r): i = np.argsort(((P-c)**2).sum(1))[:n]; return [(P[j], tuple(C[j]*pw), r) for j in i]
# ------------------------------------------------------------------ tonight
def swim(t):
    """fish lanterns behind the painting, seen as light through the silk: (x, y, length and heading, phase), colour"""
    O = []
    for t0, x, y, v, L, c, p in ((88.35, 3.2, 1.62, -.98, 1.15, (1., .44, .12), .95), (89.7, -3.2, 2.35, 1.05, .95, (.98, .58, .20), .80), (90.2, 3.0, 2.95, -.85, .80, (.36, .76, .62), .60), (90.5, -2.4, 1.35, 1.10, .75, (1., .66, .28), .75)):
        k = S(t0, t0+.7, t)*(1-S(91.42, 91.65, t))
        if k > 0: O.append(((x+v*(t-t0), y+.13*math.sin(t*2.1+x), L*(1 if v > 0 else -1), x), tuple(np.array(c)*p*k*.62)))
    return O
def glows(t):
    """the light they throw on the boards and on him"""
    return [(V(f[0], f[1], ZB+.45), tuple(np.array(c)*.09), .42) for f, c in swim(t)]+([(V(.4, 1.7, ZB-.75), tuple(np.array([1., .52, .17])*.62*S(90.3, 91.4, t)*(1-S(91.42, 91.6, t))), .5)] if 90.3 < t < 91.6 else [])
def stage(t, dim=1.):
    g = glows(t); I = [dict(mesh='st_floor', mat=13, col=(.62, .63, .63), idn=.02, wet=.55), dict(mesh='st_wings', mat=13, col=(.33, .36, .40), idn=.93), dict(mesh='st_stool', mat=13, col=(.40, .37, .34), idn=.78), dict(mesh='st_rail', mat=13, col=(.12, .12, .13)), W.painting(t)]+W.stand(t, .22+.05*math.sin(t*2.1)-.16*S(88.0, 88.25, t)*(1-S(88.3, 88.4, t))+(1.0*math.exp(-(t-88.38)*3.2)*math.cos((t-88.38)*15.)+.12 if t > 88.38 else 0.)*S(88.36, 88.44, t)); q = dict(Lc=tuple(np.array([1.75, 1.72, 1.66])*dim), spA=(-1.3, 7.0, 6.2), spT=(0, .7, -.15), spC=(.9720, .9845), Ld=nz(V(-1.3, 6.3, 6.35)), lsoft=.009, lat=(0, 1., -.5), lrad=3.6, Sk=tuple(np.array([.105, .125, .165])*(.35+.65*dim)), Gd=tuple(np.array([.075, .080, .095])*(.35+.65*dim)), FogA=(.02, .025, .035), FogB=(.02, .025, .035), bg=(.008, .010, .014), mirror=True, near=.08, far=90., lamps=g, fglow=swim(t), bloom=.35, vig=.75, sat=1.0, lev=.80*(.22+.78*dim), ftint=(.97, .99, 1.03)); return q, I
def he(t, idn=.10, light=None): return W.person('he', t, Pe.mixpal(Pe.HEI, Pe.HE2, S(91.45, 92.9, t)), idn=idn, st=Ik.mixst(Ik.NIGHT_P, Ik.HE_P, S(91.45, 92.9, t)), light=light)
def cone(t, k, eye=(1, .6, 9)):
    """the beam: a soft ribbon turned to the lens"""
    m = W_.Mesh(); A, B_ = V(-1.3, 7.0, 6.2)*.62+V(0, .1, -.15)*.38, V(0, .1, -.15); d = nz(B_-A); r_ = nz(np.cross(d, np.asarray(eye, float)-(A+B_)/2)); P = np.stack([np.stack([A+(B_-A)*q-r_*(.75+.95*q), A+(B_-A)*q+r_*(.75+.95*q)]) for q in np.linspace(0, 1, 9)]); m.grid(P, 0, [0, 1], np.linspace(0, 1, 9)); m.put(W.E, 'cone'); return [dict(mesh='cone', mat=15, col=(.62, .66, .72), alpha=.13*k, noshadow=True)]
def s1(t):
    """from the hall: he alone in the light, the stool beside him empty; one red ribbon among the heads"""
    q, I = stage(t); I += [he(t), dict(mesh='st_hall', mat=13, col=(.05, .055, .07), nomir=True)]+W.hall(t)+cone(t, 1.)
    M = TRS(W.her_seat(t), math.pi); sh = W.take('she'); I += [W.person('she', 96.6+.35*(t-84.9), HERSEAT, M=M, idn=.44, pat=(6., 0, 0, 0), st=Ik.SEAT_P)]; I[-1].update(emis=.16, nomir=True); e = key(t, (84.9, (1.22, .46, 7.75)), (87.3, (1.02, .44, 7.05))); q.update(eye=e+hand_cam(t, .6), at=key(t, (84.9, (.18, .98, 0)), (87.3, (.08, 1.02, 0))), fov=.58, focus=7.2, ap=.016, fade=(1-S(84.9, 85.25, t)) if t < 85.3 else 0.); q['lamps'] = list(q['lamps'])+[(V(1.25, .85, 6.3), (.060, .066, .080), .35)]; I += W.sparks(t, V(0, 2, 2), 260, (6, 5, 6), -.05, (.03, 0, 0), 5, .006, (.8, .84, .9), .5, 'dust', .5); return q, I
def s2(t):
    """the hand waits over the corner of the page; the painting behind him begins to glow"""
    q, I = stage(t); I += [he(t)]; e = key(t, (87.0, (.60, 1.60, 1.42)), (88.7, (.46, 1.54, 1.26)), (89.2, (.44, 1.54, 1.30))); q.update(eye=e+hand_cam(t, .3), at=key(t, (87.0, (-.04, 1.33, .12)), (88.7, (-.07, 1.32, .13)), (89.2, (-.05, 1.36, .05))), fov=.54, focus=1.18, ap=.006, lrad=1.7, lat=(0, 1.1, .2)); return q, I
# ------------------------------------------------------------------ the painting opens
def street(t, foc, he_p=None, keep=None, warm=1., nl=26, pw=1.25):
    I = W.street_items(t, warm)+W.ranges()+[W.sky((0, 0, foc[2]))]; C, ft, tp, c = W.crowd_items(t, he_p, keep); I += C; sz = .95+.50*c[:, 6]; col = COL[(c[:, 2]*7.99).astype(int)]; f = np.stack([(c[:, 3]-.5)*1.5+.55*np.sin(t*1.25+c[:, 4]*40), .10*np.sin(t*1.9+c[:, 3]*20), np.ones(len(c))], 1); I += W.poles(ft, tp-[0, .1, 0]); I += W.fish(tp+[0, .10, .05], f, sz, col, c[:, 5], emis=.68*warm)
    # two great ones, carried high over the street
    g = np.array([[1.1, 5.0, -21.+1.9*(t-91.4)], [-1.5, 5.7, -39.+2.1*(t-91.4)], [.6, 5.3, -60.+2.*(t-91.4)]]); g[:, 0] += .7*np.sin(t*.9+np.arange(3)*2); I += W.fish(g, np.stack([.35*np.cos(t*.9+np.arange(3)*2), 0*g[:, 0]+.05, 0*g[:, 0]+1], 1), np.array([4.6, 5.2, 4.2]), np.array([[1., .56, .20], [.40, .74, .72], [1., .78, .42]]), np.array([.1, .5, .8]), name='great', emis=.72*warm, amp=.17, sp=3.2); s1_, s2_ = -1, 1
    a = np.concatenate([g+[0, -.2, 0], tp, W.bp]); cl = np.concatenate([np.array([[1., .5, .17], [.35, .7, .62], [1., .7, .33]])*3.2, col**1.3*.52, W.bc**1.3*.22]); L = nearest(a, cl, foc, nl, pw*warm, .42); h = np.concatenate([tp, W.bp, g]); hc = np.concatenate([col, W.bc, [[1., .56, .2], [.4, .74, .72], [1., .78, .42]]])
    return I, L, (h, hc, np.concatenate([sz*1.35, np.full(len(W.bp), .55), [6., 6.5, 5.5]]))
def halo(eye, H, k, name='halo'): h, c, z = H; d = np.linalg.norm(h-eye, axis=1); a = k*np.clip((d-1.2)/2.5, 0, 1)*np.clip(14/d, .15, 1); f = nz_(eye-h); return W.sprites(h+f*np.minimum(z*.5, 1.)[:, None], z, c**1.5, a, eye, name)
def nz_(v): return v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-9)
def path(t): return W.take('he').joint(t, 2)*[1, 0, 1]
def s3(t):
    """behind him: he turns, crosses the boards, takes the edge of the painting, throws it open, and the lanterns come"""
    op = S(91.38, 91.62, t); dim = (1-.62*S(90.2, 91.3, t))*(1-op); hp = path(t); hd = W.take('he').joint(t, 2)
    q, I = stage(t, max(dim, .04)); 
    if t < 92.6: I += cone(t, .8*dim)
    o = key(t, (89.1, (.85, 1.62, 2.55)), (90.2, (.62, 1.60, 2.20)), (91.2, (.02, 1.50, 1.95)), (91.8, (-.05, 1.45, 1.85)), (92.5, (-.05, 1.95, 2.25)), (93.2, (-.45, 2.85, 3.2)), (94.0, (-.75, 3.10, 3.4)), (94.7, (-.55, 2.60, 3.0))); g = key(t, (89.1, (.0, 1.40, 0)), (90.2, (.05, 1.45, -.6)), (91.2, (.10, 1.62, -1.2)), (91.8, (.12, 1.80, -2.2)), (92.5, (.0, 1.75, -4.)), (93.2, (.10, 1.00, -5.)), (94.0, (.15, .70, -5.)), (94.7, (.12, .85, -5.))); e, a = hp*[.6, 0, 1]+o, hp*[.6, 0, 1]+g; e = e+hand_cam(t, 1+1.2*S(91.4, 92, t)); w_ = S(91.3, 92.7, t); I += [he(t, light=nz(np.array(nz(V(-1.3, 6.3, 6.35)))*(1-w_)+np.array(nz(V(-.75, .62, -.35)))*w_))]                    # the ink turns with the light, it does not jump
    if t > 91.2:
        wm = .25+.75*S(91.3, 91.7, t)+.18*pulse(t); J, L, H = street(t, hp+V(0, 2., -2.5), hp, warm=wm, pw=1.0); I += [i for i in J if not (i['mesh'] in ('sr_floor',) and t < 0)]; I += halo(e, H, .040+.018*pulse(t))+W.sparks(t, e, 520, (12, 6, 12), .35, (0, 0, 2.2), 3, .010, name='sparks')
        q.update(Ld=nz(V(.12, .34, -1.)), Lc=tuple(np.array([1.9, 1.02, .44])*op*(1.+.25*pulse(t))), spC=(0, 0), lsoft=.03, lat=hp+V(0, 1.2, -1.2), lrad=5.0, lamps=(glows(t)+L)[:28], Sk=tuple(np.array(q['Sk'])*(1-op)+np.array(GOLD['Sk'])*op), Gd=tuple(np.array(q['Gd'])*(1-op)+np.array(GOLD['Gd'])*op), FogA=GOLD['FogA'], FogB=GOLD['FogB'], fogd=.020*op, bg=None, lev=.80*(.22+.78*dim)*(1-op)+.62*op, ftint=tuple(np.array([.97, .99, 1.03])*(1-op)+np.array([1.10, .95, .74])*op), bloom=.32+.10*op, ray=.30*op*(1-S(93.2, 94.2, t)*.6), raylen=.55, vig=.55, sat=1.06)
    q.update(eye=e, at=a, fov=key(t, (89.1, .60), (91.2, .60), (91.8, .74), (94.7, .74)), focus=float(np.linalg.norm(hd-e)), ap=.012); return q, I
def s4(t):
    """beside him, against the stream"""
    hp = path(t); hd = W.take('he').joint(t, 3); x = 2.65-.35*S(94.6, 97.6, t); e = V(x, 1.10+.10*math.sin(t*.9), hp[2]-1.75+.75*S(94.6, 97.7, t))+hand_cam(t, 1.6, .014); a = V(hp[0]*.6, 1.36, hp[2]-.25+.10*S(94.6, 97.7, t)); keep = lambda c: (c[:, 0] < -.35) | ((c[:, 0] > 1.0) & (c[:, 0] < 1.7) & (c[:, 5] > .86)); wm = 1.+.16*pulse(t)
    I, L, H = street(t, hp+V(.5, 2., 0), hp, keep, warm=wm, pw=2.1); I += [he(t)]+halo(e, H, .036+.016*pulse(t))+W.sparks(t, e, 480, (10, 5, 10), .3, (0, 0, 1.6), 3, .009, name='sparks'); q = dict(GOLD); q.update(Ld=nz(V(-.75, .62, -.62)), Lc=tuple(np.array([1.9, 1.15, .60])*(1+.2*pulse(t))), lsoft=.03, lat=hp+V(0, 1.2, 0), lrad=3.4, lamps=[(hp+V(1.5, 2.25, -.7), (.95, .66, .40), .55), (hp+V(-.7, 2.3, .5), (.55, .34, .16), .5)]+L[:25], fogd=.020, lev=.66, ftint=(1.08, .95, .76), mirror=True, near=.06, far=120., bloom=.42, vig=.6, sat=1.06, eye=e, at=a, fov=.72, focus=float(np.linalg.norm(hd-e)), ap=.016)
    w = S(97.25, 97.72, t)                                             # a great fish swims past the lens
    if w > 0: r = nz(np.cross(a-e, (0, 1, 0))); f = nz(a-e); p = e+f*.95+r*(2.9-4.3*(t-97.18)/.57)+V(0, .02, 0); I += W.fish(p[None], (r*1.+f*.12)[None]*-1, np.array([2.3]), np.array([[1., .60, .24]]), np.array([.3]), name='wipe', emis=.42)
    return q, I
# ------------------------------------------------------------------ the bridge
BR = 5.9
def water_scene(t, foc, nf=46):
    I = W.bridge_items()+[W.sky((0, 0, 0)), dict(mesh='water', mat=7, col=(1.05, .72, .36))]; r = np.random.default_rng(12).random((nf, 7)); u = t-97.7; ph = r[:, 0]*6.283; R = 3.2+6.5*r[:, 1]; w = (.20+.12*r[:, 2])*np.where(r[:, 5] < .8, 1, -1); a = ph+w*u*1.35; c = V(0, 0, BR); P = np.stack([np.sin(a)*R*1.05, .55+4.6*r[:, 3]**1.3+.35*np.sin(u*.9+ph*3)+.10*u*r[:, 4], c[2]+np.cos(a)*R], 1); F = np.stack([np.cos(a)*np.sign(w), .10*np.cos(u*.9+ph*3), -np.sin(a)*np.sign(w)], 1); col = COL[(r[:, 4]*7.99).astype(int)]; sz = .75+.95*r[:, 6]
    over = W.deck(P[:, 2])+2.0+r[:, 3]; hi = r[:, 3] > .10; q_ = np.clip((3.1-abs(P[:, 0]))/1.5, 0, 1); q_ = q_*q_*(3-2*q_); P[:, 1] += np.where(hi, q_*np.maximum(over-P[:, 1], 0), 0); hc_ = V(0, 4.15, BR); dv = P-hc_; dd = np.linalg.norm(dv*[1, 1, .6], axis=1); P = P+dv/np.maximum(np.linalg.norm(dv, axis=1), .05)[:, None]*(1.9*np.exp(-(dd/1.5)**2))[:, None]+np.outer(np.exp(-(dd/1.3)**2), [0, .9, 0]); I += W.fish(P, F, sz, col, r[:, 2], emis=.68*(1+.14*pulse(t)))
    q = np.random.default_rng(31).random((90, 5)); B = np.stack([-16+32*q[:, 0]+.18*u*(q[:, 1]-.2), .10+.012*np.sin(t*1.6+q[:, 2]*30), -9+34*q[:, 3]], 1); k = (abs(B[:, 0]) > 2.0) | (abs(B[:, 2]-BR) < 2.2); B, q = B[k], q[k]; Bc = COL[(q[:, 4]*7.99).astype(int)]; I += W.balls(B, .11+.05*q[:, 2], Bc, 'river', .85)
    k = np.random.default_rng(9)                                       # painted peaks standing in the water
    for j in range(17): v = k.random(5); sg = (-1, 1)[j % 2]; i = (W.PK if v[0] < .6 else W.RG)[int(v[1]*91) % (len(W.PK) if v[0] < .6 else len(W.RG))]; hh = 4.5+7.5*v[2]; asp = W.rect[i, 2]/W.rect[i, 3]; z = 13+3.1*j; I.append(W.hill(i, sg*(3.4+asp*hh*.40+3.4*v[3]), z, hh, ry=math.pi+sg*.20, flip=v[4] > .5, gold=1.1, y=-.05))
    for j in range(9): v = k.random(5); i = (W.PK if v[0] < .6 else W.RG)[int(v[1]*91) % (len(W.PK) if v[0] < .6 else len(W.RG))]; hh = 3.8+5*v[2]; asp = W.rect[i, 2]/W.rect[i, 3]; I.append(W.hill(i, 8.5+asp*hh*.4+3*v[3], -8+3.6*j, hh, ry=-math.pi/2-.25, gold=1.1, y=-.05)); 
    L = [(p, tuple(c_**1.3*.60*(1+.12*pulse(t))), .45) for p, c_ in zip(P, col)]; L += [(p, tuple(c_**1.3*.16), .25) for p, c_ in zip(B, Bc)]; L.sort(key=lambda l: ((l[0]-foc)**2).sum()); return I, L, (np.concatenate([P, B]), np.concatenate([col, Bc]), np.concatenate([sz*1.4, np.full(len(B), .42)]))
SHE = act.She(None); HERSEAT = ('herseat', *Pe._p({5: ('d8d5cd', 'b0ada6'), 6: ('55595e', '3a3e43'), 7: ('55595e', '3a3e43'), 8: ('d8d5cd', 'b0ada6'), 2: ('26262a', '45444a'), 9: ('d8322e', '96222a'), 12: ('f0eee6', 'cbc8c0'), 13: ('d8d5cd', 'b0ada6')}))
def her(t):
    y = float(W.deck(BR)); M = TRS((0, y, BR), math.pi); p = SHE.lamp(t); wp = (M@np.append(p, 1))[:3]; I = [W.person('she', t, Pe.SHE2, M=M, idn=.20, st=Ik.SHE_P)]; f = (M[:3, :3]@V(-1., .05+.05*math.sin(t*2.1), .16)); I += W.fish(wp[None], f[None], np.array([.47]), np.array([[1., .60, .24]]), np.array([.2]), name='hers', emis=.46, amp=.10, sp=4.4); a = (M@np.append(p+V(-.015, -.27, -.055), 1))[:3]; b = wp+V(0, -.02, .03); I += W.poles(a[None]+(a-b)*.75, b[None], .010, 'herpole'); return I, wp, V(0, y, 0)
def bridge(t, foc, warm=1.):
    I, L, H = water_scene(t, foc); J, wp, up = her(t); I += J; I.append(W.person('arrive', t, Pe.HE2, M=TRS((-.15, W.BY, -.35)), idn=.10, st=Ik.HE_P)); L = [(wp, (.17, .10, .045), .22)]+L[:26]; q = dict(GOLD); q.update(Ld=nz(V(.55, .30, 1.)), Lc=(1.75, 1.0, .46), FogA=(.052, .070, .078), FogB=(.74, .39, .150), Sk=(.155, .190, .215), Gd=(.105, .070, .040), lsoft=.03, lamps=L, fogd=.017, lev=.70, ftint=(1.08, .96, .80), mirror=True, near=.08, far=140., bloom=.42, ray=.24, raylen=.5, vig=.55, sat=1.07); return q, I, H, wp
def s5(t):
    """the fish leaves the lens: a bridge, she on it behind her lantern; he comes running and stops"""
    e = key(t, (97.7, (-7.6, 1.05, -2.6)), (99.4, (-5.7, 1.40, -3.2)), (100.95, (-3.9, 1.95, -3.35)))+hand_cam(t, .8); a = key(t, (97.7, (.2, 2.0, 3.4)), (99.4, (.10, 2.35, 3.2)), (100.95, (-.05, 2.85, 3.4))); q, I, H, wp = bridge(t, V(-1., 2.4, 2.5)); I += halo(e, H, .045+.016*pulse(t))+W.sparks(t, e, 420, (14, 6, 14), .22, (.2, 0, .1), 3, .010, name='sparks')
    q.update(eye=e, at=a, fov=key(t, (97.7, .76), (99.2, .74), (100.95, .62)), focus=8.2, ap=.02, lat=(0, 1.6, 2.), lrad=7.5); 
    if t < 98.25: r = nz(np.cross(a-e, (0, 1, 0))); f = nz(a-e); p = e+f*1.0+r*(.25-3.4*(t-97.72)/.5)+V(0, .03, 0); I += W.fish(p[None], (r-f*.12)[None]*-1, np.array([2.3]), np.array([[1., .60, .24]]), np.array([.3]), name='wipe', emis=.42)
    return q, I
def s6(t):
    """close: the lantern hides her; she leans out from behind it, the ribbon falls after"""
    y = float(W.deck(BR)); e = key(t, (100.85, (.16, y+1.36, BR-1.62)), (102.55, (.0, y+1.37, BR-1.28)))+hand_cam(t, .5); a = key(t, (100.85, (.02, y+1.33, BR)), (102.5, (-.05, y+1.35, BR))); q, I, H, wp = bridge(t, V(0, y+1.6, BR)); q['lamps'] = [(p_, c_ if p_[2] > BR-.1 else tuple(np.array(c_)*.30), r_) for p_, c_, r_ in q['lamps']]; q.update(Ld=nz(V(.80, .42, .62)), Lc=(2.3, 1.35, .66)); I += halo(e, H, .040+.016*pulse(t)); q.update(eye=e, at=a, fov=.56, focus=float(BR-e[2])-.02, ap=.028, ray=.02, lat=(0, y+1.2, BR), lrad=1.8); return q, I
def s7(t):
    """over her shoulder: half a beat late he tilts his head too"""
    y = float(W.deck(BR)); e = key(t, (102.45, (-.60, y+2.20, BR+2.45)), (104.6, (-.56, y+2.14, BR+2.22)))+hand_cam(t, .5); a = key(t, (102.45, (.34, 2.10, 0)), (104.6, (.28, 2.08, 0))); q, I, H, wp = bridge(t, V(0, 2., 1.)); I += halo(e, H, .045+.016*pulse(t)); q.update(eye=e, at=a, fov=.200, focus=float(np.linalg.norm(V(-.15, 2.2, -.35)-e)), ap=.013, lat=(0, 2., 2.), lrad=5.5, lamps=[(V(.75, 2.7, .7), (.75, .50, .28), .5), (V(-1.1, 2.4, -.2), (.22, .42, .44), .5)]+list(q['lamps'])[:25], Ld=nz(V(-.75, .42, -.75)), fade=S(104.15, 104.58, t)); return q, I
LIST = [(84.0, s1), (87.12, s2), (89.13, s3), (94.58, s4), (97.72, s5), (100.90, s6), (102.48, s7)]; END = A1
def scene_for(n, fps):
    f = [g for a, g in LIST if (n+.5)/fps >= a][-1]; return f
