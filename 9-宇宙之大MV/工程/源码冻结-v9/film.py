"""Shot list. Every shot: (start, end, shader, uniforms(t), dissolve-in seconds, grade)."""
import os, json, math, numpy as np, words, film_paths as fp
from scipy.interpolate import PchipInterpolator as Pc
D = os.path.dirname(os.path.abspath(__file__)); DATA = D + '/../数据/'
def ss(a, b, x): x = min(max((x - a) / (b - a), 0.), 1.); return x * x * (3 - 2 * x)
def mix(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b)) if isinstance(a, tuple) else a + (b - a) * k
def key(*p):
    x, y = zip(*p); y = np.array(y, float); f = Pc(x, y); return lambda t: (lambda v: float(v) if v.ndim == 0 else tuple(map(float, v)))(f(min(max(t, x[0]), x[-1])))
_a = np.load(DATA + 'audio.npz')
def env(k, t): return float(np.interp(t, _a['t'], _a[k]))
def rx(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def ry(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def view(eye, ta):
    w = np.array(ta, float) - eye; w /= np.linalg.norm(w); u = np.cross(w, [0, 1, 0]); u /= np.linalg.norm(u); return np.stack([u, np.cross(u, w), w])
mixc = lambda a, b, k: tuple(p + (q - p) * k for p, q in zip(a, b))
val = lambda v, t: v(t) if callable(v) else v
E0 = (0, 1.5, 0); L0 = (0, .30, 6.4); F0 = 1.7                       # first and last picture share this camera
def proj(P, eye, ta, f): q = view(eye, ta) @ (np.array(P, float) - eye); return q[0] / q[2] * f, q[1] / q[2] * f

class Film:
    def __init__(s, E, text=True):
        s.E = E; s.shots = []; E.texture('flk', np.load(DATA + 'flake.npz')['a']); E.load_gal(DATA + 'gal.npz'); E.load_web(DATA + 'web.npz'); E.load_floe(DATA + 'floe.npz'); [E.bake(n, 'glacier', dict(A=(0., 1., 0., 0.), B=(.16, k, 0., .34), C=(1., 0., 0., 0.), Pq=(0., 0., 0., 0.), Pw=(0., 0., 0., 0.)), 91.6) for n, k in (('prnt', 2.), ('prn1', 1.))]; E.texture('eart', np.load(DATA + 'earth.npz')['a'], repeat=True); s.words = words.Words(E) if text else None; s.build()
    def add(s, a, b, sc, u, fade=0., **g): s.shots.append((a, b, sc, u, fade, g))
    def lake(s, eye, look, dr=(), dusk=0., mist=.3, rain=0., snow=0., star=1., mtn=1., twin=0., flake=None, foc=F0, roll=0., moon=(0., 0., 0., 0.), meteor=(0., 0., 0., 0.), dsp=0., flash=0.):
        dr = [(x, z, t + 4 / 24., k) for x, z, t, k in dr]                # the ring answers four frames after the drop
        def u(t):
            L = [d for d in dr if d[2] <= t < d[2] + 16][-24:]; L4 = (L + [(0, 0, 1e6, 0)] * 24)[:24]; fl = flake(t) if flake else ((0., 0., 0., 1.), (0., 0., 0.))
            return dict(A=(val(dusk, t), val(mist, t), val(rain, t), val(snow, t)), Eye=val(eye, t), Look=val(look, t), Foc=val(foc, t), Roll=val(roll, t), Dr=[tuple(map(float, d)) for d in L4], Nd=len(L), StarK=val(star, t), MtnK=val(mtn, t), Flash=val(flash, t), Mo=val(moon, t), Me=val(meteor, t), Dsp=val(dsp, t), Tw=val(twin, t), flk=s.E.tex['flk'], Fl=fl[0], Fm=fl[1])
        return u
    def build(s):
        A = s.add; T = s.E.tex; lake = s.lake
        pro = [(.0, 5.2, 3.75, 1.3), (-1.9, 7.5, 7.75, .8), (1.7, 6., 11.7, .8), (-.4, 4.6, 15.7, 1.), (2.6, 9., 17.75, .7), (-2.8, 6.2, 19.75, .8)]
        # 0 to 70 s is one take: stars, the ring that shows they lie on water, the skim, the moon in the gap, the title, day,
        # half a turn into the mirrored world where it snows, half a turn back into a black night of rain, then straight up
        eye = key((0, (0, 4.6, 2.2)), (3.7, (0, 3.9, 2.75)), (6.4, (.1, 1.9, 3.6)), (8.2, (.35, .55, 5.6)), (10, (.45, .30, 9.6)), (13, (-.5, .24, 18.5)), (16, (.4, .30, 29.)), (19, (0, .36, 40.)), (22, (0, .55, 47.)), (26, (0, 1.05, 52.)), (31, (0, 1.10, 56.)), (36, (0, .60, 59.5)), (44, (0, .55, 62.)), (51, (0, .52, 65.2)), (52.6, (0, .34, 66.2)),
                  (58, (.45, .34, 67.4)), (62, (.15, .42, 68.6)), (66, (.05, .60, 69.8)), (67.5, (0, .85, 70.4)), (68.5, (0, 1.5, 71.6)), (69.2, (0, 5.2, 74.4)), (70.0, (0, 11.5, 75.9)), (70.8, (0, 17., 76.)))
        yaw = key((0, 0), (8.2, -.02), (10, -.05), (11.5, .10), (13, -.06), (16, .05), (19, 0), (23.4, .44), (31, .52), (36.4, .08), (40, 0), (51, 0), (54.6, .16), (58.6, -.14), (62.4, -.10), (65.6, .06), (67, 0), (71, 0))
        pit = key((0, -1.545), (3.7, -1.52), (6.4, -.97), (8.2, -.09), (10, .045), (13, .03), (16, .02), (19, .0), (23, .06), (33, .06), (37, .0), (51, .0), (53, .02), (55.2, .11), (58.6, -.10), (62, .09), (64.6, .05), (66.4, -.05), (67.5, -.10), (68.4, -.42), (69.2, -1.30), (69.9, -1.54), (71, -1.56))
        def look(t): e, y, p = eye(t), yaw(t), pit(t); return (e[0] + 10 * math.sin(y) * math.cos(p), e[1] + 10 * math.sin(p), e[2] + 10 * math.cos(y) * math.cos(p))
        def half(t, a, d, r):                                             # half a turn in d seconds, r to start and to settle
            x = min(max(t - a, 0.), d); v = math.pi / (d - r); return v * (x * x / 2 / r if x < r else x - r / 2 if x < d - r else d - r - (d - x) ** 2 / 2 / r)
        roll0 = key((0, -.32), (3.7, -.10), (5.6, .30), (7.4, .46), (9.2, .10), (11, -.17), (13.6, .15), (16.4, -.10), (19, .0), (22, .0))
        drp = [(0., 3.05, 3.75, 1.8), (-.95, 4.6, 7.75, 1.3), (.9, 13.2, 9.7, 1.2), (-1.0, 20.5, 11.7, 1.3), (.9, 28., 13.7, 1.3), (-.6, 36., 15.7, 1.3), (.5, 45., 17.75, 1.4), (1.6, 51., 20.2, 1.4), (3.0, 58.5, 23.8, 1.), (.8, 61., 27.2, 1.), (0., 76., 67.2, 1.8)]
        rain = key((51.6, 0), (52.6, .7), (58.3, .6), (59.4, 1.), (61.2, .95), (62.4, .16), (64.2, .14), (65.2, .85), (66.3, .7), (67.0, 0), (70, 0))
        moon0 = (0., 0., 0., 0.)                                          # no moon: the Milky Way is the only light
        bolts = ((52.05, 1.5), (54.9, .7), (58.45, .9), (58.75, 1.6), (60.9, 1.2), (61.05, .8), (65.35, 1.4), (65.6, .8))
        foc0 = key((0, 1.5), (4, 1.55), (7.5, 1.22), (11, 1.30), (19, 1.7), (36, 1.55), (45, 1.55), (51.1, 2.2), (52.6, 1.45), (66, 1.6), (69, 1.7), (71, 1.7)); rolls = lambda t: roll0(t) + half(t, 37.5, 8.5, 1.) + half(t, 51.15, 1.45, .5)
        def horizon(t):
            if t < 69: return (rolls(t), (-math.tan(pit(t)) * foc0(t)) * (1. - .85 * ss(50.5, 52.5, t)), (.62 if t < 51.5 else .50) * (1 - ss(66.6, 67.5, t)))
            if 187.9 < t < 196.6: u = sea(t)['B']; return (u[2], -u[3], .46 * (1 - ss(196.0, 196.6, t)))
            if 196.6 <= t < 202.4: return (0., .02 * 1.0, .52)
            if t > 254.6: u = land(t); d = np.array(u['Look']) - np.array(u['Eye']); return (0., -d[1] / math.hypot(d[0], d[2]) * 1.7, .52)
            return None
        fp.horizon = horizon
        A(0, 69.9, 'lake', lake(eye, look, drp, star=lambda t: ss(.2, 2.6, t) * (2.9 - .75 * ss(6, 9.5, t) + .85 * math.exp(-((t - 20.4) / 1.5) ** 2)) * (1 - .78 * ss(30, 38, t)) * (1 - .93 * ss(51.3, 52.2, t)) + .85 * ss(66.4, 68.6, t), dusk=lambda t: .12 * ss(8, 13, t) + .48 * ss(28.5, 35, t) + .20 * ss(34, 38, t) - .74 * ss(51.35, 52.3, t),
            mist=lambda t: .05 + .30 * ss(8.5, 13, t) + .22 * ss(21, 27, t) + .10 * ss(34, 38, t) - .19 * ss(42, 48, t) + .12 * ss(51.4, 52.4, t), mtn=lambda t: .85 + .15 * ss(20, 26, t), twin=lambda t: ss(7, 9, t) * (1 - ss(17, 19.5, t)), snow=lambda t: ss(41.5, 45.5, t) * (1 - ss(51.4, 52.1, t)), rain=rain,
            roll=lambda t: roll0(t) + half(t, 37.5, 8.5, 1.) + half(t, 51.15, 1.45, .5), foc=key((0, 1.5), (4, 1.55), (7.5, 1.22), (11, 1.30), (19, 1.7), (36, 1.55), (45, 1.55), (51.1, 2.2), (52.6, 1.45), (66, 1.6), (69, 1.7), (71, 1.7)), moon=moon0, dsp=lambda t: .030 * (1 - ss(9, 12, t)) + .008,
            meteor=lambda t: (.75, .46, (t - 10.75) / .85, .9 * ss(10.7, 10.85, t) * (1 - ss(11.3, 11.7, t))), flash=lambda t: sum(k * math.exp(-max(t - a, 0) * 8.) * (.62 + .38 * math.sin((t - a) * 75.)) for a, k in bolts if t >= a)), 0)
        lg = lambda t: float(fp.LG(min(max(t, 69), 88.4)))
        def zoom(t):                                                      # the last ring runs from the middle of a round lake to its shore, then the camera leaves
            return dict(A=(lg(t), 1010. * min(max((t - 68.05) / 6.3, 0.), 1.25) ** 1.05, ss(81.6, 84.4, t) * 1.0, .9 * math.exp(-((t - 74.35) / .42) ** 2)), Rm=ry(.38 + .030 * (t - 79)) @ rx(.74 + .66 * ss(78.0, 85.4, t)), eart=T['eart'], Ng=(0., 0., 0., 0.))
        A(69.9, 87.2, 'zoom', zoom, .5)
        def shot(t): z = fp.print_(t)[0]; return dict(A=(0., z, .62 * ss(91.8, 95, t), 1.6 * math.exp(-max(t - 91.6, 0) * 7.) if t >= 91.6 else 0.), B=(key((87, -.62), (91.6, .16), (92, .16))(t), 2., 0., .34), C=(ss(89.5, 90.5, t), 0., 0., 0.), Pq=(0., 0., 0., 0.), Pw=(0., 0., 0., 0.))
        A(87.2, 94.2, 'glacier', shot, .8)
        A(94.2, 100.6, 'galaxy', lambda t: dict(Eye=key((94, (.56, .035, .10)), (96, (.62, .20, .46)), (98.6, (.55, .95, 1.30)), (102, (.50, 1.9, 2.3)))(t), Look=key((94, (.0, .03, -.25)), (97, (0, 0, 0)), (102, (0, 0, 0)))(t), Foc=1.5, Roll=.18, A=(.05 * (t - 94), 3.0, 0., 0.)), 1.5)
        fA = lambda t: (key((100, 1.0), (108.5, .84), (112.6, .66), (116.4, .20), (119, .035))(t), .20 + .95 * math.sin((t - 109) * .62) ** 2, .14 * (t - 109) + .55 * ss(110, 116, t))
        def web(t): a = fA(t); return dict(A=(9., 9., 9., 9.), B=(0., 1., 1., .85), WEB=dict(Eye=(.12 + .012 * (t - 100), .05, .9 - .075 * (t - 100)), Dg=key((99, .0), (102.4, .97), (103.2, 1.0), (110, 1.0))(t), g=ss(103.9, 109.3, t), F=3.05, S=a[0], tilt=a[1], spin=a[2], roll=.03 * (t - 100), Bp=(.05 * math.sin((t - 109) * .8), .04 * math.sin((t - 109) * .6)), gain=ss(100, 101.5, t) * 1.0))
        A(100.6, 109.2, 'space', web, 1.8)
        A(109.2, 117.6, 'flake', lambda t: dict(A=(*fA(t), ss(108.4, 110.5, t)), B=(.05 * math.sin((t - 109) * .8), .04 * math.sin((t - 109) * .6) - .10 * ss(113, 119, t), ss(112.5, 118, t), ss(111, 115, t)), flk=T['flk']), 1.6)
        def ice(eye, look, day, snow=.2, storm=0., aur=0., sun=(.10, .16), lamp=0., wind=.15, Lp=(0, 0, 0), foc=1.6, roll=0., cor=0.): return lambda t: dict(Eye=val(eye, t), Look=val(look, t), Foc=foc, A=(val(day, t), val(snow, t), val(storm, t), val(aur, t)), B=(*sun, val(lamp, t), val(wind, t)), Lp=Lp, Roll=val(roll, t), Cor=cor)
        def polar(t):                                                     # dive to the halo, whip round to the lit bergs, then the light drains away into snow
            e = key((117, (-26, 26., -92)), (119.6, (-16, 11., -62)), (122, (-7, 2.0, -34)), (125, (4, 1.5, -2)), (128, (16, 4.4, 26)), (130.5, (22, 13., 38)), (132.6, (26, 27., 47)), (134.6, (30, 25., 56)), (138, (34, 12., 68)))(t)
            ya = key((117, .30), (122, .22), (125.6, .12), (127.4, -.62), (129.0, -1.45), (130.2, -1.25), (132.0, .34), (133.2, .66), (138, .84))(t); pt = key((117, -.30), (120, -.10), (122, .10), (126, .12), (129.0, .10), (131.5, -.04), (134, -.05), (138, .02))(t); sh = key((117, .20), (125, .17), (128.5, .150), (131.5, .145), (133.0, .100), (134.9, .020), (136, -.03), (138, -.10))(t)
            return dict(Eye=e, Look=(e[0] + 30 * math.sin(ya), e[1] + 30 * pt, e[2] + 30 * math.cos(ya)), Foc=1.35, A=(1. - .85 * ss(133.6, 136.4, t), .28 + .45 * ss(127, 134, t), .55 * ss(134.2, 136.6, t), 0.), B=(.22 + .03 * (t - 117), sh, 0., .16 + .5 * ss(131, 136, t)), Lp=(0., 0., 0.), Roll=key((117, .0), (119.5, -.22), (122.5, .10), (125.5, .0), (127.4, .30), (130, .10), (133, -.06), (138, .0))(t), Cor=.3)
        A(117.6, 135.6, 'ice', polar, 2.0)
        A(135.6, 142.6, 'lamp', lambda t: dict(A=(key((135, 1.25), (143, 1.05))(t), key((135, .55), (143, .30))(t), .45 + .55 * ss(135.6, 138.5, t), .55 + .25 * env('rms', t)), B=(.80, 0., 1., 0.)), 1.2)
        A(142.6, 154.0, 'ice', ice(key((142, (0, 1.5, -6)), (155, (0, 2.6, 4))), key((142, (4, 4, 30)), (148, (3, 13, 30)), (155, (2, 17, 30))), .0, lambda t: .8 - .65 * ss(143, 147, t), lambda t: .60 * (1 - ss(142.6, 145.6, t)), lambda t: .12 + .74 * ss(142.8, 148, t) * (.85 + .25 * env('rms', t)) * (1 - .3 * ss(150, 153, t)), wind=lambda t: 1.0 if t < 142 else 1.0 - .0 * t), 1.2)
        def floes(t):
            z = key((153.5, .46), (156.5, .90), (158.2, .98), (160.5, 1.12), (164.5, 1.30))(t); tu = .12 * (t - 154) + .10 * math.sin((t - 154) * .7); f_ = min(max((t - 153.5) * 24, 0), 268.9); i = int(f_); P = E_.fP[i] + (E_.fP[i + 1] - E_.fP[i]) * (f_ - i); H = [h for h in E_.fh if h[2] <= t and t - h[2] < 2.6]; H = sorted(sorted(H, key=lambda h: -h[3] * math.exp(-(t - h[2]) * 1.5))[:24], key=lambda h: h[2]); H += [(0., 0., 1e6, 0.)] * (24 - len(H))
            return dict(A=(ss(156.0, 157.5, t), 1. if t >= 157.6 else 0., z, tu), B=(0., .42, 0., 0.), FLOE=(t, z, tu), H0=tuple(map(float, P[0])), H1=tuple(map(float, P[1])), C0=C0, C1=C1, Cr=CR, Hx=[tuple(map(float, h)) for h in H])
        E_ = s.E; zf = np.load(DATA + 'floe.npz'); C0, C1 = (tuple(map(float, c)) for c in zf['c0']); CR = [float(v) for v in zf['crack']]
        A(154.0, 163.3, 'floe', floes, 0)
        def fly(t): z = key((163, 0.), (165, 26.), (171.5, 152.), (173, 180.))(t); g = lambda z: 26. * math.sin(z * .011); return z, g(z)
        def feye(t): z, x = fly(t); return (x + 5. * math.sin(t * 1.1), 3.2 + 2.6 * math.sin((t - 163) * .8) ** 2, z)
        def flook(t): z, x = fly(t); z2 = z + 22.; return (26. * math.sin(z2 * .011), 4.6, z2)
        A(163.3, 171.2, 'ice', ice(feye, flook, .92, .45, .10, sun=(.16, .13), wind=.55, foc=1.35, roll=lambda t: .20 * math.cos(t * 1.1) + .10 * math.sin(fly(t)[0] * .011), cor=1.), 0)
        def empty(t):                                                     # the same place at night: nobody, only the photograph standing in the snow until the wind takes it
            go = max(t - 176.1, 0.); fl = .25 + .75 * ss(173.5, 176, t) + .5 * ss(176, 176.4, t); return dict(A=(1., 1., 0., 0.), B=(key((171, .22), (176, .02), (178.6, -.10))(t), 0., 1.15 * (.8 + .35 * math.sin(t * .9)), .34), C=(0., 0., 0., 0.), prnt=T['prnt'], Zq=-.26 * ss(171, 175.8, t) + .20 * ss(176.1, 177.6, t),
                Pq=(-.10 + .10 * go + 1.15 * go ** 2.1, -.50 + .95 * go ** 1.25 + .06 * math.sin(go * 9.), .285 * (1 + .55 * go), -.13 + .05 * math.sin(t * 5.) * fl - 1.9 * go ** 1.4), Pw=(1 - ss(176.0, 176.25, t), fl, 0., 0.))
        A(171.2, 178.0, 'glacier', empty, .8)
        A(178.0, 187.4, 'dots', lambda t: dict(A=(key((177.5, 1.05), (180, 3.1), (183, 6.4), (188.5, 11.2))(t), min(max((t - 178.2) / 6.2, 0.), 1.), .35 * (t - 178), 0.)), 0)
        def sea(t):                                                       # two whole days pass over the drifting photograph, and one of the two fades out of it
            x = min(max((t - 187.3) / 8.7, 0.), 1.) * 1.98; u = x % 1.; h = .33 * math.cos(2 * math.pi * (u - .37)) + .085; sa = .66 - 1.32 * min(max((u - .03) / .68, 0.), 1.) if u < .80 else -.66 + 1.32 * ss(.81, .93, u)
            return dict(A=(sa, h, .34 + .30 * math.sin(t * .8) ** 2, 1 - ss(-.05, .10, h)), B=(1.7 + 1.35 * ss(187, 190, t), 1.1 * (t - 187), .06 * math.sin((t - 187) * .9), key((187, .12), (189, -.22), (194, -.31), (195.2, -.26), (196.6, .0))(t)), prnt=T['prnt'], prn1=T['prn1'], Ph=(.35 * math.sin((t - 187) * .5), 4.3 + 1.6 * ss(194.6, 197, t), .30 + .16 * math.sin(t * .7) + .06 * (t - 187), min(max((t - 188.6) / 6.6, 0.), 1.)))
        A(187.4, 196.2, 'sea', sea, 1.1)
        A(196.2, 202.4, 'moon', lambda t: dict(A=(key((196.2, 0), (201.4, 9.), (204, 9.))(t), .018 * (t - 196), ss(200.6, 202.0, t), 0.), prn1=T['prn1'], Bl=ss(200.5, 202.1, t), B=(key((196, 1.22), (200, 1.02), (204.5, .92))(t), .035 * math.sin((t - 196) * .7), 0., 0.)), 1.3)
        near = int(np.argmin(np.linalg.norm(s.E.gC[:, 0] - s.E.gC[:, 1], axis=1)))
        def gal(t):
            f = near + (t - 209.6) * 4.4; i = min(max(f, 0), 94.9); k = int(i); C = s.E.gC[k] + (s.E.gC[k + 1] - s.E.gC[k]) * (i - k); a = key((201, -.42), (207, -.10), (212, .26), (222, .50))(t); r = key((201, 6.0), (205.5, 4.3), (209.6, 2.75), (212, 3.0), (216, 4.7), (222, 7.2))(t); wob = .10 * math.sin((t - 201) * .5)
            eye = np.array([r * math.sin(a) * .85, r * key((201, .10), (209.6, -.12), (214, .06), (222, .16))(t), r * math.cos(a)]); V = view(eye, (0, -.10 * r, 0)); q = [V @ (c - eye) for c in C]; F = 1.9; fa = 1 - ss(216.2, 220.4, t); wk = ss(218.4, 221.3, t)
            return dict(A=(q[0][0] / q[0][2] * F, q[0][1] / q[0][2] * F, q[1][0] / q[1][2] * F, q[1][1] / q[1][2] * F), B=(fa, F / q[0][2], F / q[1][2], 0.), GAL=(f, tuple(eye), V, F, fa * 2.1), Wp=(mix(q[0][0] / q[0][2] * F, -.434, wk), mix(q[0][1] / q[0][2] * F, -.057, wk), ss(216.8, 219.4, t) * .9, mix(.085, .030, wk)))
        A(202.4, 221.6, 'space', gal, 0)
        lamp = lambda t: 1.15 * (.30 + .06 * math.sin(t * 5.1) * math.sin(t * 3.3) + .62 * math.exp(-((t - 232.6) / .75) ** 2) + .85 * 0.) * ss(220.9, 221.8, t) * (1 - ss(250.6, 252.4, t))
        def lam(t):
            z = key((221, 1.55), (224, 1.58), (231, 1.95), (235.6, 2.2), (238, 1.25), (240.5, .55))(t); at = key((221, -.434), (235.6, -.434), (238, -.22), (240.5, 0.))(t)
            return dict(A=(z, -.30 - at / z, .30 + .25 * ss(231, 235, t) + .45 * ss(235.5, 238.5, t), lamp(t)), B=(key((221, .30), (238, .42), (240.5, .95), (246, .95), (252, .35))(t) * 0. + .62, ss(249.5, 254, t), 0., 0.))
        A(221.6, 239.0, 'lamp', lam, 2.6)
        up = key((238.4, 4.88), (241, 5.42), (243.4, 6.28), (245.6, 6.64), (249, 6.86), (252.6, 6.93), (253.6, 7.35), (254.5, 8.35), (255, 8.8))      # up through the storm until the whole white land is dark but for one window
        def rise(t): l = up(t); return dict(A=(l, .60 * 10 ** l, ss(244, 247, t) * .95, 0.), Rm=ry(.55 + .055 * (t - 239)) @ rx(1.46), eart=T['eart'], Ng=(1., (1. + .9 * math.exp(-((t - 240.9) / .7) ** 2)) * (1 - ss(250.9, 252.5, t)), 0., 0.))
        A(239.0, 254.2, 'zoom', rise, 1.5)
        tl = 264.2; rl = .115
        def land(t):
            a = max(tl - t, 0.); ph = math.pi / 2 * ss(tl - 3.4, tl - .1, t) + .42 * math.sin(t * 1.25) * min(a / 3., 1.); ya = .55 * math.sin(t * .8 + .6) * min(a / 4., 1.); sp = .30 * (t if t < tl else tl); y = .0015 + .135 * a ** 1.2 + rl * .93 * abs(math.cos(ph)) * min(a * 4, 1.)
            u = np.array([math.cos(ya), 0, math.sin(ya)]); w = np.array([-math.sin(ya) * math.sin(ph), math.cos(ph), math.cos(ya) * math.sin(ph)]); u, w = u * math.cos(sp) + w * math.sin(sp), -u * math.sin(sp) + w * math.cos(sp); x = .16 * math.sin(t * .9) * min(a / 4., 1.)
            k = ss(260.2, 263.6, t); d = key((254, .50), (259, .46), (262, .56), (264.4, .66), (274, .86))(t); az = key((254, .5), (264, .16), (274, .0))(t); cy = mix(y + .03, key((260, .5), (264, .205), (274, .25))(t), k)
            return dict(A=(.12 * (1 - ss(270, 273, t)), .10, 0., 0.), Eye=(x - d * math.sin(az), cy, -d * math.cos(az)), Look=(x, mix(y + .01, .035, k), 0.), Foc=1.7, Roll=0., StarK=1.70 * (1 - ss(270.3, 272.6, t)), MtnK=.8, Flash=0., Tw=.9 * (1 - ss(271, 272.8, t)), flk=T['flk'], Fm=(ss(tl + .7, tl + 5.4, t), 0., 0.), Fc=(x, y, 0., rl), Fu=tuple(u), Fv=tuple(w), D=(0., 0., 0., .0016), Fl=(0., 0., 0., 1.))
        A(254.2, 273.7, 'land', land, .55)
        fp.flake = lambda t: (lambda u: proj(u['Fc'][:3], u['Eye'], u['Look'], 1.7))(land(t))
    # second of the cut, seconds before and after, distance in half heights (x, y): the picture is thrown and caught
    WHIP = [(154.0, .42, .50, (0., 2.6)), (163.3, .30, .36, (2.4, .6)), (178.0, .40, .46, (0., -2.6)), (202.4, .50, .60, (0., 2.2))]
    PUSH = [(163.3, .34, .55, -.55, .60), (87.2, .40, .60, -.45, .55)]       # whole-picture push: scale change before, scale change after
    def move(s, sh, u, t):
        for c, a, b_, (dx, dy) in s.WHIP:
            if abs(sh[1] - c) < .01 and t > c - a: k = ((t - c + a) / a) ** 2.6; u['PAN'] = (dx * k, dy * k)
            if abs(sh[0] - c) < .01 and t < c + b_: k = -((c + b_ - t) / b_) ** 2.6; u['PAN'] = (dx * k, dy * k)
        for c, a, b_, z0, z1 in s.PUSH:
            if abs(sh[1] - c) < .01 and t > c - a: u['Zq'] = u.get('Zq', 0.) + z0 * ((t - c + a) / a) ** 2
            if abs(sh[0] - c) < .01 and t < c + b_: u['Zq'] = u.get('Zq', 0.) + z1 * ((c + b_ - t) / b_) ** 2
        return u
    def light(s, sh, u, t):
        """(x, y, shafts, flare), colour"""
        n = sh[2]; W, C = (1., .74, .46), (.72, .86, 1.10); r = lambda x, y, a: (x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a))
        def pr(d, eye, look, foc, roll):
            w = np.array(look, float) - np.array(eye, float); w /= np.linalg.norm(w); U = np.cross(w, [0, 1, 0]); U /= max(np.linalg.norm(U), 1e-6); V = np.cross(U, w); z = float(np.dot(d, w)); return None if z < .12 else r(float(np.dot(d, U)) / z * foc, float(np.dot(d, V)) / z * foc, roll)
        if n == 'lake' and u['Mo'][2] > .01: a, h = u['Mo'][:2]; p = pr((math.sin(a) * math.cos(h), math.sin(h), math.cos(a) * math.cos(h)), u['Eye'], u['Look'], u['Foc'], u['Roll']); return p and ((*p, .55 * u['Mo'][2], .55 * u['Mo'][2]), C)
        if n == 'ice' and u['A'][0] > .15 and u['Cor'] != 0. or n == 'ice' and u['A'][0] > .8:
            a, h = u['B'][:2]; e = np.array(u['Eye'], float); p = pr((math.sin(a) * math.cos(h), math.sin(h), math.cos(a) * math.cos(h)), e + [0, .6, 0], u['Look'], u['Foc'], u['Roll']); g = math.exp(-((h - .05) / .08) ** 2) if u['Cor'] < .5 else 0.; return p and ((*p, .24 + .34 * g, (.46 + .4 * g) * ss(-.06, -.005, h)), mixc((1., .90, .78), (1., .58, .28), g))
        if n == 'glacier' and u['A'][0] < .5: z = u['A'][1]; k = ss(.15, .9, z); x, y = r(.40 - u['B'][0], .015, u['A'][2]); return ((x * z, y * z, .10 * k, .20 * k), W)
        if n == 'sea': a, h = u['A'][:2]; d = (math.sin(a) * math.cos(h), math.sin(h), math.cos(a) * math.cos(h)); k = ss(-.08, .03, h); g = math.exp(-((h - .03) / .13) ** 2); return ((*r(d[0] / d[2] * 1.35, d[1] / d[2] * 1.35 - u['B'][3], u['B'][2]), (.12 + .24 * g) * k, .46 * k), mixc((1., .93, .84), (1., .56, .30), g))
        if n == 'zoom':
            S_ = 6.371e6 / 10 ** u['A'][0]
            if u['Ng'][0] < .5: k = ss(82.6, 84.6, t) * (1 - ss(86.4, 87.2, t)); q = 1.012 * S_; return ((-.8645 * q, .5026 * q, .50 * k, 1.02 + .55 * k if k > .02 else 0.), (.86, .94, 1.10))
            return ((0., 0., .55 * u['Ng'][1], .35 * u['Ng'][1]), W)
        if n == 'lamp' and u['B'][2] < .5: z, x = u['A'][:2]; L = u['A'][3]; return (((-.30 - x) * z, -.037 * z, .24 * min(L, 1.1), .20 * min(L, 1.1)), (1., .62, .30))
        if n == 'space' and 'GAL' in u: a = u['A']; k = math.exp(-((t - 209.7) / 1.5) ** 2) * u['B'][0]; return (((a[0] + a[2]) / 2, (a[1] + a[3]) / 2, .16 * u['B'][0] + .34 * k, .08 + .55 * k), (1., .84, .92))
        if n == 'flake': return ((u['B'][0], u['B'][1], .36 * u['A'][3] * (1 - ss(115, 118, t)), .28 * (1 - ss(114, 117, t))), (.80, .92, 1.15))
        if n == 'land' : return None
        return None
    def at(s, t):
        L = []
        for i, sh in enumerate(s.shots):
            a, b, fade = sh[0], sh[1], sh[4]; nf = s.shots[i + 1][4] if i + 1 < len(s.shots) else 0
            if a <= t < b + nf:
                w = ss(a, a + fade, t) if fade else 1.
                if t >= b and nf: w = 1 - ss(b, b + nf, t)
                L.append((sh, w))
        return L
    def names(s, t): return '+'.join(x[0][2] for x in s.at(t))
    def frame(s, t, N):
        L = s.at(t); tot = sum(w for _, w in L) or 1; g = {}
        for sh, w in L:
            for k, v in sh[5].items(): g[k] = val(v, t)
        best = 0.
        for sh, w in L:
            q = s.light(sh, s.move(sh, sh[3](t), t), t)
            if q and w * (q[0][2] + q[0][3]) > best: best = w * (q[0][2] + q[0][3]); g['sun'] = (q[0][0], q[0][1], q[0][2] * w / tot, q[0][3] * w / tot); g['suc'] = q[1]
        g['expo'] = g.get('expo', 1.) * ss(0, 1.2, t) * (1 - ss(271.6, 273.2, t))
        return s.E.frame([(sh[2], (lambda tt, sh=sh: s.move(sh, sh[3](tt), tt)), w / tot) for sh, w in L], t, N, g, text=s.words.quads(t) if s.words else ())
