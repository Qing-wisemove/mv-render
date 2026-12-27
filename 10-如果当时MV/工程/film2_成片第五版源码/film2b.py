"""film2b.py : 《一把伞》 shots from 64.4 s on"""
from film import *
AUT.update(sun=np.array([-.52, .27, .80]), sprd=.06, skyE=np.array([1.35, 1.20, 1.02]), expo=1.12)
WSN = pal_('winter', fr=.40, sun=(.50, .25, .80), sunE=(2.9, 2.35, 1.75), skyE=(1.35, 1.45, 1.66), sprd=.06, expo=1.02)
DUSK = pal_('winter', skA=(.30, .34, .44), skB=(.40, .47, .60), upC=(.42, .49, .62), dnC=(.32, .35, .42), skyE=(1.02, 1.22, 1.62), m2=(.40, .45, .55), m1=(.31, .35, .44), expo=.92)
DAWN = pal_('winter', skA=(.62, .52, .48), skB=(.60, .62, .70), glow=(.9, .52, .30), sun=(-.62, .22, -.75), fr=.22, sunE=(2.2, 1.5, 1.0), sprd=.05, skyE=(1.35, 1.38, 1.52), expo=1.0)
HEV = pal_('spring', skA=(.90, .74, .72))
P2, P5 = SEAMS[:2], SEAMS[:5]
def lay(s, name, build, dy=0.): return [(v, m, place((0, dy, 0)), True) for v, m in s.set(name, build)[0]]
def boat(s, x, z, t, ry=0., y=0.): M = place((x, -.02+.012*math.sin(t*1.4)+y, z), ry, .010*math.sin(t*1.2)); return [(v, m, M, True) for v, m in zip(s.boat, (9, 12))]
def some(I, k): return [((v[0], v[1], max(int(v[2]*k), 1)), m) for v, m in I]
def capped(s, u, y=0., k=1.): return [(s.snowcap(k), 1, u['M']@place((0, y, 0)), True, dict(nU=0))]
GL = dict(lfA=GOLD[0], lfB=GOLD[1])
CAR_O = floorcar(9, -14, 14, 1.2, 5.5, .0, 9000)
# ------------------------------------------------------------------ 64.4 - 89.2   autumn: she walks on, the umbrella with her
def s11(s, t):
    b, yb, pb, _ = walk(t, (64.3, -6.9, -.72), (67.2, -5.15, -.72), (69.3, -5.15, -.72), (70.9, -3.5, -.72), y=.15); a, ya, pa, _ = walk(t, (64.3, -6.4, -1.02), (67.2, -4.6, -1.02), (71, 1.6, -1.02), y=.15); c = K(t, (64.3, -6.6), (67.0, -4.7), (68.6, -4.05), (70.8, -3.75)); eye = V3(c-.30, 1.20, 2.75)+hand(t); at = V3(c, 1.10, -1.2); hub = lerp((a+b)/2, a, sm(66.8, 67.6, t)); op = sm(68.7, 69.7, t); U = [over(hub, eye, t)]
    if t > 68.4: U.append(over(b, eye, t, tilt=1.5-.5*op, h=1.45+.22*op, a=max(op, .03), grey=1.))
    return lang(s, 'autumn', AUT, eye, at, fov=.56, focus=(c, 1., -.8), ap=.009, add=s.person(1, a, 1.571, pa)+s.person(0, b, 1.571, pb), umbs=U, falls=[('osman', .9, .55)], carpets=[('co', CAR_O, 'osman', 1.)], sub=[dict(a=64.25, x=.87, y=.36, h=.44, light=1), dict(a=67.45, x=.87, y=.36, h=.44, light=1)], **GL)
def s12(s, t):
    """only their shadows on the wall: rim still touching rim"""
    d = 1.98-1.35*(1-sm(70.4, 75.6, t)); A_ = dict(AUT, sprd=.030); L = nz(AUT['sun']); k = 3.35/L[2]; w0 = V3(.10, 1.13, -2.3); g = w0+V3(-.95, 0, 0)+L*k; r = w0+V3(-.95+d-.17*(1-sm(70.4, 75, t)), .02, 0)+L*k; v_ = sm(70.0, 77.6, t); eye = V3(-.55+1.25*v_, 1.05+.12*v_, .75-.55*v_)+hand(t, .6); at = V3(-.75+1.0*v_, 1.10, -2.3); ya = math.atan2(L[0], L[2]); ps = lambda q, w, y: s.person(w, V3(q[0]+.05, .15, q[2]-.12), y)
    return lang(s, 'autumn', A_, eye, at, fov=.80, focus=at, ap=.004, add=ps(g, 0, 1.4)+ps(r, 1, 1.4), umbs=[umb(r, .62+.03*gust(t), ya), umb(g, .62+.02*gust(t+1), ya, grey=1.)], falls=[('osman', 1., .55)], carpets=[('co', CAR_O, 'osman', 1.)], sub=[dict(a=70.65, x=.055, y=.30, h=.52, light=1)], sc=(.0, 1., -.2), **GL)
def ferryq(s, t, pal, eye, at, layers=(), **k):
    d = dict(water=dict(wl=(-10.1, 80.), zr=-9.2, rk=.6), sc=(.2, 1.2, -8.2), sr=8.6); d.update(k); add = d.pop('add', []); [add.extend(lay(s, 'fe_snow', G.ferry('snow'), y)) for y in layers]; gold = d.pop('gold', 0.); q = Q(s, 'fe_base', G.ferry('base'), pal, eye, at, add=add, **d)
    if gold > 0: q['inst'] = some(s.set('fe_gold', G.ferry('gold'))[1], gold); q['lfA'], q['lfB'] = GOLD
    return q
def fl_pt(p): return V3(*p)
AUF = pal_('autumn', sun=(-.62, .30, -.72), skyE=(1.35, 1.15, .95), expo=1.05)
CAR_F = floorcar(12, -2.2, 2.2, -8.33, -8.03, .055, 2600)
def s13(s, t):
    """the umbrella she left against the mooring post; the wind takes it, and nobody's hand is there"""
    w = sm(80.1, 82.9, t); L = .5*math.sin(t*2.1)*(t < 80.2); hub = lerp((1.02, .92, -7.90), (-.72, .86, -7.30), w)+V3(0, .20*math.sin(math.pi*min(w*1.6, 1))+.03*L, .10*math.sin(w*6.28)); U = umb(hub, 1.30+.05*L+.25*math.sin(w*3.14), .55-1.25*w, .12*L-.35*math.sin(w*3.14), -4.4*w); eye = K(t, (76.8, (2.55, .62, -5.0)), (80., (1.6, .66, -5.1)), (84.9, (-.10, .74, -5.3)))+hand(t); at = K(t, (76.8, (.75, .78, -8.0)), (80., (.55, .74, -8.0)), (84.9, (-.55, .74, -8.1))); bx = 1.6+.36*max(t-76.9, 0)**1.25; b, yb, pb, _ = walk(t, (76, -1.6, -10.1), (82.1, -1.2, -9.9), (83.7, -.72, -8.98), (90, -.72, -8.98), y=0.); b = V3(b[0], K(t, (82.4, .95), (83.6, .60), (90, .60))[()] if False else .95-.35*sm(82.7, 83.6, t), b[2])
    return ferryq(s, t, AUF, eye, at, fov=.62, focus=hub, ap=.010, gold=1., add=boat(s, bx, -3.4+1.0*sm(76.9, 80, t), t, -.10)+s.person(0, b, .25, pb), umbs=[U, over(b, eye, t, grey=1.)], falls=[('osman', .9, .55)], carpets=[('cf', CAR_F, 'osman', 1.)], sub=[dict(a=76.97, x=.055, y=.36, h=.46, light=1), dict(a=80.17, x=.055, y=.36, h=.46, light=1)])
def s14(s, t):
    """he takes it up. the gold goes out of the air and it begins to snow"""
    import hero as H; k = sm(85.4, 88.2, t); M = mixpal(AUF, 'winter', k); M['fr'] = AUF['fr']*(1-sm(85.2, 87.0, t)); A = H.HE; g = .5*math.sin(t*.9+.6)*math.sin(t*.37+1.)+.3*math.sin(t*2.3); lift = sm(84.6, 86.2, t); U = umb(lerp((-.10, 1.55, -8.05), (A[0], 2.06, -8.40), lift), lerp(.80, .10, lift)+.045*g*(1-sm(88, 89, t)), .10*math.sin(t*.35), .03*g); eye = K(t, (84.7, (-1.7, 2.25, -5.1)), (86.4, (.4, 2.60, -5.7)), (88.2, (.98, 2.05, -7.25)), (89.0, (.90, 1.935, -7.60)), (91.35, (.80, 1.955, -7.74))); at = K(t, (84.7, (.1, 1.35, -8.3)), (86.4, (.15, 1.75, -8.4)), (88.2, (.56, 2.0, -8.4)), (89.0, (.60, 2.03, -8.40)), (91.35, (.61, 2.04, -8.40))); fo = K(t, (84.7, (0, 1.5, -8.2)), (87.4, (.4, 1.95, -8.1)), (89.0, (.68, 1.95, -8.15))); add = s.person(0, A, math.pi+.05, top=False); sn = -.10*(1-sm(86.0, 88.3, t)); 
    if t > 86.5: add += capped(s, U, -.05*(1-sm(86.5, 88.7, t)), 1-sm(87.2, 88.95, t))
    return ferryq(s, t, M, eye, at, layers=[sn] if t > 86 else [], fov=.60, focus=fo, ap=K(t, (84.7, .010), (87.5, .007), (88.9, .0026)), gold=1-sm(85.6, 88.6, t), add=add, umbs=[U], falls=[('osman', .9*(1-sm(85.8, 87.8, t)), .55)], snow=sm(85.8, 88.2, t), sub=[dict(a=84.89, x=.055, y=.34, h=.52, light=1 if t < 87.4 else 1)])
# ------------------------------------------------------------------ 117.2 - 142.4   three winters
HW = V3(.0, .22, -8.52)
def boatx(t, tc, v=2.1, e=0.): return 0.+v*(tc-t)+e
def side(s, t, pal, p, yaw, ph, pts, bx, eye, at, **k): U = over(p, eye, t, tilt=.92, h=1.72); return ferryq(s, t, pal, eye, at, layers=[k.pop('deep', 0.)], add=boat(s, bx, -3.35, t)+s.person(0, p, yaw, ph)+capped(s, U, -.018-.003*len(pts)), umbs=[U], pt=pts, snow=k.pop('snow', 1.), **k)
def s15a(s, t):
    u = (t-117.2)/7.4; eye = K(t, (117.2, (-2.35, .60, -5.3)), (119.6, (-1.95, .74, -3.6)), (121.6, (-1.1, .90, -1.95)), (124.7, (-.40, .94, -1.75)))+hand(t, .7); at = K(t, (117.2, (-.10, .95, -8.6)), (124.7, (-.15, .98, -8.4))); b, y, ph, _ = walk(t, (119.6, -.15, -8.86), (121.2, -.12, -8.18), (130, -.12, -8.18)); y0 = .40-.36*sm(119.9, 121.1, t); return side(s, t, 'winter', V3(b[0], y0, b[2]), .12, ph, [], boatx(t, 124.62, 1.45, -.42), eye, at, fov=.62, focus=(0, 1., -8.2), ap=.012)
def s15b(s, t):
    u = (t-124.6)/4.4; eye = K(t, (124.6, (-.42, .94, -1.75)), (126.3, (-.05, .95, -1.70)), (127.6, (.85, 1.10, -2.9)), (129.0, (1.75, 1.35, -5.0)))+hand(t, .7); return side(s, t, DUSK, V3(-.15, .40, -8.86), .12, None, P2, boatx(t, 124.62, 1.45, -.42), eye, K(t, (124.6, (-.12, .98, -8.4)), (126.3, (-.12, .98, -8.4)), (129.0, (-.10, .92, -8.7))), fov=.62, focus=(0, 1., -8.5), ap=.012)
def s15c(s, t):
    """the paper from above: a patch, snow coming to lie on it"""
    u = (t-128.9)/3.0; A = V3(-.15, .40, -8.86); U = umb(A+[0, 1.72, .05], .32, .3, .02*gust(t)); eye = V3(.62-.35*u, 2.92-.10*u, -7.95)+hand(t, .4); return ferryq(s, t, DUSK, eye, (.05-.03*u, 2.02, -8.72), layers=[0.], add=s.person(0, A, .12, None)+capped(s, U, -.030+.013*u), umbs=[U], pt=[(.40, .28, .5, .135), (-.36, .34, .2, .10)], fov=.52, focus=(.1, 2.02, -8.65), ap=.010, snow=1.)
def s15d(s, t):
    u = (t-131.9)/2.0; eye = K(t, (131.9, (-1.7, .70, -2.05)), (133.95, (-.08, .94, -1.80)))+hand(t, .7); return side(s, t, DUSK, V3(-.15, .40, -8.86), .12, None, P2, boatx(t, 133.9, 1.45, .0), eye, (-.10, .98, -8.4), fov=.62, focus=(0, 1., -8.2), ap=.012)
def s15e(s, t):
    u = (t-133.9)/4.8; eye = K(t, (133.9, (-.08, .94, -1.80)), (135.5, (.25, 1.0, -1.85)), (137.0, (.95, 1.65, -3.2)), (138.8, (1.35, 2.75, -5.3)))+hand(t, .7); b, y, ph, _ = walk(t, (134.6, -.15, -8.86), (136.2, -.10, -9.52), (138.2, .0, -10.9), (140, .0, -11.5)); yy = .40+.18*sm(134.9, 135.6, t)+.18*sm(135.5, 136.2, t)+.20*sm(136.2, 137.0, t); return side(s, t, DAWN, V3(b[0], yy, b[2]), math.pi-.1, ph, P5, boatx(t, 133.9, 1.45, .0), eye, K(t, (133.9, (-.10, .98, -8.4)), (136., (-.05, 1.05, -8.6)), (138.8, (.05, 1.25, -10.4))), fov=.62, focus=(0, 1.2, -9.), ap=.012, snow=1.)
def rope(s, k):
    """the mooring rope: slack, then drawn tight. rope, snow on it"""
    a, b = V3(1.50, .55, -7.70), V3(5.4, .40, -5.3); v = np.linspace(0, 1, 60)[:, None]; P = a*(1-v)+b*v; P[:, 1] -= .34*(1-k)*4*(v*(1-v))[:, 0]; return P
def s15f(s, t):
    """it tightens; its snow breaks off; nobody has to hold it"""
    k = sm(139.6, 140.0, t); k = k+(.10*math.exp(-(t-140)*3)*math.sin((t-140)*24) if t > 140 else 0); P = rope(s, k); eye = V3(.55, .92, -6.1)+hand(t, .5)+[.12*(t-138.7), 0, 0]; R = [s.mesh(tube(P, .017, 8))]; SnR = [s.mesh(tube(P[4:]+[0, .018, 0], .017*(1+.25*np.sin(np.arange(56)*1.9)), 7))] if t < 139.75 else []
    if hasattr(s, '_rp'): [x.release() for v in s._rp for x in v]
    s._rp = R+SnR
    def make(): r = np.random.default_rng(8); n = 1500; v = r.random(n); q = rope(s, .6); p = q[(v*59).astype(int)]+r.normal(0, .012, (n, 3)); return np.column_stack([p, r.normal(0, .22, n), r.uniform(.1, .7, n), r.normal(0, .22, n), r.random((n, 4)), 139.70+.12*r.random(n)])
    return ferryq(s, t, DAWN, eye, (2.05, .50, -7.2), layers=[0.], add=[(R[0], 9, I4, True)]+[(v, 1, I4, True) for v in SnR]+boat(s, 8.2+(.10*(t-138.7) if t < 140 else .13+.0*(t-140)), -5.2, t), bursts=[('rope', make, 'ash', 1.5)], fov=.56, focus=(1.9, .5, -7.4), ap=.009, snow=.9)
# ------------------------------------------------------------------ 142.4 - 168.6   by himself in the old places
def s16(s, t):
    """the same walk, the same speed. at the old stone the umbrella goes ahead, and has to come back by itself"""
    b, yb, pb, _ = walk(t, (142.3, -6.75, -.72), (144.8, -5.12, -.72), (150, -5.12, -.72), y=.15); g = sm(145.2, 146.3, t)*(1-sm(147.0, 148.1, t)); c = K(t, (142.4, -7.0), (145., -5.0), (146.6, -4.0), (148.3, -4.6)); eye = V3(c-.35, 1.22, 2.75)+hand(t); U = over(b+[1.55*g, 0, 0], eye, t)
    return lang(s, 'winter', WSN, eye, (c-.05, 1.14, -1.2), fov=.56, focus=(c, 1., -.8), ap=.009, add=s.person(0, b, 1.571, pb), umbs=[U], pt=SEAMS[:6], snow=.8, sdry=(-40., 40., -3., 1.45), sub=[dict(a=142.3, x=.055, y=.36, h=.50, light=1)])
def s17(s, t):
    """light through the mended places walks over the letters"""
    u = sm(148.2, 153.9, t); x = .95-1.7*u; tg = V3(x, 1.28, -2.18); hub = tg+nz(WSN['sun'])*2.75; eye = V3(.62-.5*u, 1.30+.14*u, -.72)+hand(t, .6); return lang(s, 'winter', WSN, eye, (.02-.05*u, 1.18+.05*u, -2.2), fov=.62, focus=(.05, 1.2, -2.2), ap=.004, umbs=[umb(hub, 1.25, .55+.08*gust(t), .10, .35*u)], pt=[(.31, .02, .7, .10), (-.42, .20, .2, .085), (.12, -.52, 1.1, .095), (-.25, -.38, .5, .075), (.55, -.40, .9, .08), (-.10, .48, .4, .085)], snow=.7, sdry=(-40., 40., -3., 1.45), sub=[dict(a=148.3, x=.87, y=.36, h=.50, light=1)])
def onzig(s, S, side_=.24):
    p, h = G.zat(S); r = np.array([math.cos(h), -math.sin(h)]); q = p-r*side_; return V3(q[0], G.ZY, q[1]), V3(p[0], G.ZY, p[1]), h, r
def zigq(s, t, season, pal, eye, at, **k): d = dict(water=dict(wl=(-35.4, 60.), zr=-34., rk=.45), sc=(eye[0]*.3+at[0]*.7, .8, eye[2]*.2+at[2]*.8), sr=7.6); d.update(k); return Q(s, 'zig_'+season, G.zig(season), pal, eye, at, **d)
def s18a(s, t):
    """from above: he keeps to one side, and the umbrella keeps to the other"""
    S = 3.4+.98*(t-153.8); q, p, h, r = onzig(s, S); f = np.array([math.sin(h), math.cos(h)]); u = (t-153.8)/8.1; c = onzig(s, S-.9)[1]; c2 = onzig(s, S+.9)[1]; at = (c+c2)/2; eye = at+[.75-1.2*u, 6.6-1.0*u, 2.6]+hand(t); hub = p+[.16*r[0], 1.72, .16*r[1]]; U = umb(hub, .34, math.atan2(r[0], r[1]), .03*gust(t))
    return zigq(s, t, 'winter', 'winter', eye, at, fov=.60, focus=hub, ap=.012, add=s.person(0, q, h, S/.46, top=False)+snowed(s, S), umbs=[U], pt=SEAMS[:6], snow=1., sub=[dict(a=153.9, x=.86, y=.30, h=.56, light=0)])
def snowed(s, S):
    """trodden bed as far as he has come, whole bed after that, leg by leg"""
    n = len(G.ZP)-1; cur = 0
    for i in range(1, n): cur = i if S > G.ZL[i]+(G.ZWD if abs(G.ZP[i][0]-G.ZP[i+1][0]) > .1 else -G.ZWD) else cur
    O = []; p = G.zat(S)[0]
    for i in range(n):
        d = (G.ZP[i+1]-G.ZP[i])/np.hypot(*(G.ZP[i+1]-G.ZP[i])); c = float(d@p)+.05
        if i <= cur: O += [(*x[:4], dict(clp=(d[0], 0., d[1], c if i == cur else 1e3))) for x in lay(s, f'zs_t{i}', G.zig_snow('trod', i))]
        O += [(*x[:4], dict(clp=(-d[0], 0., -d[1], -c if i == cur else 1e3 if i > cur else -1e3))) for x in lay(s, f'zs_w{i}', G.zig_snow('whole', i))]
    return O
def s18b(s, t):
    """close to the planks: his prints, and beside them a strip where nothing fell"""
    S = 32.0+.55*(t-161.9); q, p, h, r = onzig(s, S); u = (t-161.9)/6.6; Sb = S-2.7; e, pe, he, re = onzig(s, Sb); eye = V3(pe[0]+.34*re[0], G.ZY+.62-.12*u, pe[2]+.34*re[1])+hand(t, .7); at = V3(p[0], G.ZY+.40, p[2]); return zigq(s, t, 'winter', 'winter', eye, at, fov=.62, focus=lerp(eye, at, .62)*[1, 0, 1]+[0, G.ZY, 0], ap=.007, add=s.person(0, q, h, S/.46, top=False)+snowed(s, S), umbs=[over(q*[1, 1, 1]+[r[0]*.22, 0, r[1]*.22], eye, t, tilt=.9)], pt=SEAMS[:6], snow=1., sub=[dict(a=161.98, x=.055, y=.32, h=.54, light=0)])
# ------------------------------------------------------------------ 168.6 - 193.8   through the arch
def deckboat(s, z, t, ry=1.571, x=0.): 
    if 'dkb' not in s.set_: b = F.boat2(); H = b[0]; s.set_['dkb'] = [(s.mesh(H[:7038]), 9), (s.mesh(np.concatenate([beam((-2.35+.17*i, .20, -.46), (-2.35+.17*i, .20, .46), .16, .03) for i in range(28)])), 33)]
    M = place((x, .02+.012*math.sin(t*1.3), z), ry, .012*math.sin(t*1.1)); return [(v, m, M, True) for v, m in s.set_['dkb']]
def qiaoq(s, t, sA, sB, pal, eye, at, **k): d = dict(water=dict(wl=(-39., 60.), wl2=(-G.QR-.05, G.QR+.05), zr=-60., rk=.45), sc=(0, 1.4, at[2] if abs(at[2]) < 6 else 0), sr=8.6, sdry=(-50., 50., -60., 1.55), dry=(-50., 50., -1.6, 60.), dryY=30.); d.update(dict(tint=(.96, .98, .92), tintk=.85) if sB == 'pear' else {}); d.update(k); return Q(s, f'qiao_{sA}_{sB}', G.qiao(sA, sB), pal, eye, at, **d)
PEA = pal_('pear', sun=(.62, .55, .56), sunE=(4.4, 3.9, 3.1), sprd=.05, expo=1.02, skA=(.50, .62, .58), skB=(.30, .45, .54), glow=(.5, .45, .3), fogM=.62, fogK=.0060, m2=(.42, .56, .52), m1=(.30, .43, .38)); BZ = lambda t: 7.4-.755*(t-168.5)
def s19(s, t, close=None):
    """a boat, an old umbrella with six mends, the dark under a bridge, and another season at the far end"""
    z = BZ(t); k = sm(2.6, -2.2, z) if False else 1-sm(-2.6, 2.4, z); pal = mixpal('winter', PEA, k); dk = math.exp(-((z+.4)/1.9)**2); pal['expo'] = pal['expo']*(1+.55*dk); pal['fr'] = PEA['fr']*(1-sm(-1.0, 1.6, z)); p = V3(.05, .22, z-.55); return z, k, pal, p
def s19a(s, t):
    z, k, pal, p = s19(s, t); eye = K(t, (168.5, (.95, 1.05, 11.9)), (174.9, (-.55, .82, 6.1)))+hand(t); at = V3(.05, 1.32, z-1.8); hub = V3(p[0]+.12, 1.92, p[2]+.10); U = umb(hub, .55, .1+.05*gust(t), .02*gust(t)); return qiaoq(s, t, 'winter', 'pear', pal, eye, at, fov=.66, focus=hub, ap=.008, add=deckboat(s, z, t)+s.person(0, p, math.pi, None), umbs=[over(p, eye, t, tilt=.86, h=1.66)], pt=SEAMS[:6], snow=1., falls=[('pear', .55, 1.)], sub=[dict(a=168.49, x=.055, y=.34, h=.46, light=0), dict(a=171.61, x=.055, y=.34, h=.46, light=0)])
def inboat(s, t, eye, at, tilt=.95, pts=None, **k):
    z, kk, pal, p = s19(s, t); L = nz(PEA['sun']); U = umb(V3(.02, 1.62, z-1.25), tilt, math.pi, .03*gust(t), .10*math.sin(t*.35)); return z, qiaoq(s, t, 'winter', 'pear', pal, V3(0, 0, z)+eye, V3(0, 0, z)+at, add=deckboat(s, z, t)+s.person(0, p, math.pi, None), umbs=[over(p, V3(0, 0, z)+eye, t, tilt=.90, h=1.62)], pt=pts or SEAMS[:6], **k)
def s19b(s, t):
    """behind him, low in the boat: the paper glows as the dark ends, six small windows"""
    u = (t-174.8)/6.4; z, q = inboat(s, t, K(t, (174.8, (.42, .62, 2.5)), (181.3, (-.34, .74, 2.1)))+hand(t, .6), V3(.0, 1.02, -1.4), fov=.70, focus=(0, 1.2, BZ(t)-1.), ap=.006, snow=1.-sm(176, 178, t), falls=[('pear', .55, 1.)], sub=[dict(a=174.81, x=.055, y=.32, h=.52, light=1)]); return q
def s19c(s, t):
    """from the bank under the arch, the boat comes out into blossom"""
    z = BZ(t); eye = K(t, (181.2, (-1.62, 1.02, -6.7)), (187.6, (-1.50, 1.20, -7.6)))+hand(t); q = s19(s, t); hub = V3(.02, 1.70, z-.95); return qiaoq(s, t, 'winter', 'pear', q[2], eye, K(t, (181.2, (.10, 1.25, -2.6)), (185.2, (.20, 1.25, -4.4)), (187.6, (.05, 1.42, -7.3))), fov=.66, focus=hub, ap=.010, add=deckboat(s, z, t)+s.person(0, q[3], math.pi, None), umbs=[over(q[3], eye, t, tilt=.85, h=1.62)], pt=SEAMS[:6], falls=[('pear', .7, 1.)], sub=[dict(a=181.21, x=.055, y=.34, h=.46, light=1), dict(a=184.01, x=.055, y=.34, h=.46, light=1)])
def s19d(s, t):
    """a petal comes down on the mend and stays; every vein of it shows"""
    z = BZ(t); pal = pal_('pear', sun=(.10, .80, -.60), sunE=(1.25, 1.12, .90), skyE=(.95, 1.0, .96), sprd=.04, expo=1.0); u = sm(187.5, 191.2, t); w = sm(190.6, 193.8, t); hub = V3(.02, 1.75, z-1.0); U = umb(hub, .50, math.pi, .012*math.sin(t*1.1), 0.); M = U['M']; lp = V3(.34, -.153, .10); W = (M@np.r_[lp, 1])[:3]; dn = -M[:3, 1]; e0 = W+dn*.42+M[:3, 0]*.10-M[:3, 2]*.10; eye = lerp(e0, V3(.55, 1.25, z+1.5), w)+hand(t, .3); at = lerp(W, V3(0, 1.2, z-6.), w); f = np.array([[0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .3, .5, .5, .5]]*3, float); land = t > 188.6
    q = qiaoq(s, t, 'winter', 'pear', pal, eye, at, fov=lerp(.56, .66, w)[()], focus=lerp(W, V3(0, 1.3, z-3), w), ap=lerp(.006, .008, w)[()], add=deckboat(s, z, t), umbs=[U], pt=[(.36, .10, .35, .115), (-.42, .20, .2, .085), (.12, -.52, 1.1, .095), (-.25, -.38, .5, .075), (.55, -.45, .9, .08), (-.10, .48, .4, .085)], falls=[('pear', .75, 1.)], sub=[dict(a=187.61, x=.055, y=.34, h=.52, light=0 if t < 191.4 else 1)])
    P, N = [], []; k = 1-sm(187.7, 188.6, t); O = []
    for i, (a, b, r_) in enumerate(((.345, .040, .4), (.405, .135, 2.1), (.30, .19, 4.0))):
        if i and t < 188.6+i*1.1: continue
        n = nz(V3(.36*a/.38, 1, .1)); x = nz(np.cross(n, [math.cos(r_), 0, math.sin(r_)])); zz = np.cross(x, n); rr = np.hypot(a, b); Qq = np.linspace(0, 1, 200); h = float(np.interp(rr, Qq*.975*np.sin(1.02+.18*Qq), -Qq*.975*np.cos(1.02+.18*Qq)))-.014-.004*i+(-.30*k if i == 0 else 0); p = np.r_[a, h, b]; T_ = lambda v: M[:3, :3]@v; O.append(np.r_[(M@np.r_[p, 1])[:3], T_(x)*.018, T_(n)*.018, T_(zz)*.024, .4, .5, .5, .5])
    s.loose(q, np.array(O), 'pear'); q['pab'] = (.50, .40, .26), (.62, .53, .38); return q
# ------------------------------------------------------------------ 193.8 - 246   once more the first meeting; and what if she had not stopped
PETAL_D = floorcar(21, -1.5, 6.5, -3.32, .6, .906, 90000, soft=.9)
def s20(s, t):
    """one take round the post: his hem without a mark, and hers in blossom over the shoes"""
    a, ya, pa, _ = walk(t, (190, 2.95, -3.02), (230, 2.95, -3.02), y=.9); b, yb, pb, _ = walk(t, (205.4, 1.95, -4.92), (207.2, 2.42, -3.62), (230, 2.42, -3.62), y=.9); eye = K(t, (193.7, (1.62, 1.34, -3.42)), (197.6, (1.88, 1.30, -3.02)), (201.4, (3.05, 1.24, -1.72)), (204.6, (1.85, 1.45, -.75)), (207.6, (1.45, 1.12, -1.75)), (210.2, (1.30, 1.08, -2.15)), (212.9, (.35, 1.42, -1.35)), (215.9, (.35, 1.95, -.25)), (219.3, (1.35, 2.75, 1.15)))+hand(t, .8); at = K(t, (193.7, (1.92, 1.16, -4.9)), (197.6, (2.10, 1.14, -4.6)), (201.4, (3.04, 1.10, -2.95)), (204.6, (2.75, 1.45, -3.3)), (207.6, (2.75, 1.05, -3.2)), (210.2, (2.40, 1.02, -3.62)), (212.9, (2.62, 1.45, -3.35)), (215.9, (2.60, 1.60, -3.45)), (219.3, (2.75, 1.95, -3.8))); g = .5*sm(206.4, 207.6, t)+.5*sm(211.6, 213.4, t); hub = lerp(a, (a*.46+b*.54), g); fo = K(t, (193.7, (1.95, 1.0, -4.8)), (197.6, (2.1, 1., -4.6)), (200.4, (3.0, 1., -2.9)), (206, (2.7, 1.3, -3.2)))
    def gustp(): r = np.random.default_rng(31); n = 900; tb = 193.55+.9*r.random(n)**1.5; return np.column_stack([r.uniform(.9, 1.6, n), r.uniform(.95, 1.7, n), r.uniform(-3.25, -2.8, n), r.uniform(.8, 2.2, n), r.normal(.25, .3, n), r.normal(-.1, .3, n), r.random((n, 4)), tb])
    pt_ = lambda f: f; return spring(s, t, eye, at, fov=K(t, (193.7, .50), (201, .56), (206, .62), (219, .60)), focus=fo, ap=.007, add=s.person(1, a, -.55)+s.person(0, b, yb if yb is not None else .35, pb), umbs=[(lambda u: dict(u, M=u['M']@place((0, 0, 0), 0, .16*sm(211.8, 213.4, t))))(over(hub, eye, t, f=.42+.18*g, tilt=1.0+.06*g))], carpets=[('fa', PETAL_A, 'haitang', .75), ('fd', PETAL_D, 'haitang', K(t, (193, .55), (219, 1.)))], falls=[('haitang', .62, 1.)], bursts=[('gust', gustp, 'haitang', .5)], sub=[dict(a=193.73, x=.055, y=.32, h=.54, light=1), dict(a=200.05, x=.055, y=.32, h=.54, light=1), dict(a=206.45, x=.055, y=.32, h=.54, light=1), dict(a=212.37, x=.055, y=.36, h=.46, light=1), dict(a=215.57, x=.055, y=.36, h=.46, light=1)], sc=(2.2, 1.4, -3.4), sr=8.0)
def whiten(s, t, eye, at, k, **o):
    """spring going out of the same place. k = 0 spring .. 1 winter"""
    pal = mixpal('spring', 'winter', k); pal['fr'] = .42*(1-sm(.1, .6, k)); d = dict(falls=[('haitang', .62*(1-sm(.05, .55, k)), 1.), ('ash', .5*sm(.1, .5, k)*(1-sm(.5, .95, k)), 1.)], snow=sm(.35, .95, k), carpets=[('fa', PETAL_A, 'haitang', .75*(1-sm(.3, .8, k)))], tintk=.62*(1-k)); d.update(o); add = list(d.pop('add', []))
    if k > .25: add += lay(s, 'ting_snow', G.ting_snow, -.085*(1-sm(.25, .9, k)))
    q = spring(s, t, eye, at, pal=pal, add=add, **{a: b for a, b in d.items()}); q['pal'] = pal; q['inst'] = [(((v[0], v[1], max(int(v[2]*(1-sm(.2, .85, k))), 1)), m) if m == 21 else (v, m)) for v, m in q['inst']]; return q
def step3(tb, x, z, seed=5, n=420): 
    def make(): r = np.random.default_rng(seed); a = r.uniform(0, 6.283, n); d = r.gamma(2., .35, n); return np.column_stack([x+.12*np.cos(a), np.full(n, .915), z+.12*np.sin(a), np.cos(a)*d, r.uniform(.3, 1.5, n), np.sin(a)*d, r.random((n, 4)), tb+.05*r.random(n)])
    return make
def s21a(s, t):
    """she does not stop. the third step throws the blossom up"""
    a, ya, pa, _ = walk(t, (219.1, 2.35, -2.72), (229.2, -3.6, -2.2), y=.9); k = .30*sm(222.5, 229, t); c = K(t, (219.1, 1.55), (229, -2.5)); eye = V3(c+.35, 1.22, .55)+hand(t); at = V3(c-.10, 1.36, -2.7); return whiten(s, t, eye, at, k, fov=.60, focus=a+[0, .3, 0], ap=.009, add=s.person(1, a, ya or -1.5, pa)+s.person(0, V3(1.95, .9, -4.92), .1), umbs=[over(a, eye, t)], bursts=[('st3', step3(221.35, 1.12, -2.60), 'haitang', .9), ('st5', step3(224.4, -.70, -2.45, 6), 'haitang', .9)], sub=[dict(a=219.08, x=.87, y=.32, h=.54, light=1), dict(a=225.32, x=.87, y=.32, h=.54, light=1)])
def s21b(s, t):
    """step by step the petals lose their colour"""
    a, ya, pa, _ = walk(t, (228.6, -.6, -2.45), (238.6, -5.4, -1.65), y=.9); k = .30+.45*sm(229.5, 237.5, t); eye = V3(.95-1.7*sm(229, 238.5, t), 1.25, -1.05)+hand(t); at = a+[.35, .50, 0]; return whiten(s, t, eye, at, k, fov=.52, focus=a+[0, .2, 0], ap=.010, add=s.person(1, a, ya or -1.5, pa), umbs=[over(a, eye, t)], bursts=[('st7', step3(230.6, -1.5, -2.3, 7), 'ash', .9), ('st8', step3(233.4, -2.9, -2.05, 8), 'ash', .9)], sub=[dict(a=231.72, x=.87, y=.34, h=.50, light=1)])
def s21c(s, t):
    """from under the eave: winter outside, and a little pink still behind the foot of the post"""
    a, ya, pa, _ = walk(t, (235, -3.4, -1.9), (247.4, -10.6, -.9), y=.9); k = .75+.25*sm(238, 243, t); eye = K(t, (238, (2.05, 1.14, -5.05)), (241.0, (1.96, 1.12, -4.90)), (242.3, (1.62, 1.26, -4.62)), (243.2, (1.46, 1.42, -4.15)), (244.2, (1.32, 1.54, -3.62)), (247.3, (.75, 1.85, -3.15)))+hand(t, .7); at = K(t, (238, (1.26, .96, -4.45)), (241.0, (1.22, .95, -4.42)), (244.0, (-3.6, 1.42, -2.6)), (247.3, (-8.0, 1.55, -1.7)))
    return whiten(s, t, eye, at, k, fov=.66, focus=K(t, (238, (1.24, .95, -4.45)), (241.2, (1.22, .95, -4.45)), (243.6, (-5, 1.4, -2.)), (247, (-9, 1.4, -1.5))), ap=.010, add=s.person(1, a, -1.5, pa)+s.person(0, V3(1.99, .9, -4.28), -1.2, top=False, lift=.055*sm(240.0, 240.7, t)*(1-sm(241.6, 242.2, t))), umbs=[over(a, eye, t)], expo=1.45-.45*sm(241.5, 244, t), carpets=[('pk', PINK, 'haitang', 1.)], sub=[dict(a=236.28, x=.87, y=.36, h=.46, light=1), dict(a=240.76, x=.87, y=.36, h=.46, light=1)])
def PINK(): r = np.random.default_rng(3); n = 260; a = r.uniform(-1.2, 1.6, n); d = .20+.17*r.random(n)**1.6; return np.stack([1.12+d*np.cos(a), np.full(n, .910)+.012*r.random(n), -4.45-d*np.sin(a)*1.], 1), nz(np.stack([r.normal(0, .3, n), np.ones(n), r.normal(0, .3, n)], 1)), 1.
# ------------------------------------------------------------------ 246 - 269.7   he goes after her
def s22a(s, t):
    """back at that step, the blossom still in the air: a dark hem goes out into it"""
    b, yb, pb, _ = walk(t, (248.5, 1.95, -4.92), (249.9, 1.75, -3.6), (252.9, -3.9, -2.2), y=.9); a, ya, pa, _ = walk(t, (247, -1.6, -2.35), (253, -5.9, -1.8), y=.9); eye = K(t, (247.1, (.55, 1.12, -1.55)), (249.6, (.75, 1.08, -1.35)), (252.7, (-1.0, 1.16, -.45)))+hand(t); at = K(t, (247.1, (1.35, 1.10, -4.2)), (249.7, (1.35, 1.12, -3.7)), (251.2, (-.8, 1.25, -2.9)), (252.7, (-3.4, 1.4, -2.4))); return spring(s, t, eye, at, fov=.62, focus=b+[0, .3, 0], ap=.008, add=s.person(0, b, yb if yb is not None else -.2, pb, stride=.13, top=t < 248.6)+s.person(1, a, -1.5, pa), umbs=[over(a, eye, t), over(b, eye, t, h=1.58, grey=1.)], falls=[('haitang', .8, 1.)], bursts=[('r1', step3(250.0, 1.6, -3.4, 11, 700), 'haitang', .9), ('r2', step3(250.7, .3, -3.0, 12, 700), 'haitang', .9), ('r3', step3(251.4, -1.0, -2.7, 13, 700), 'haitang', .9)])
def chase(s, t, t0, S0, v, sa, eye, at, gap=3.4, **k): S = S0+v*(t-t0); q, p, h, r = onzig(s, S, 0.); q2, p2, h2, r2 = onzig(s, S+gap, 0.); return S, q, h, r, q2, h2
CAR_Z = floorcar(17, -1.6, 4.4, -19, 5., G.ZY+.006, 42000, cond=lambda X, Z: np.min([np.maximum(np.abs(X-(a[0]+(b[0]-a[0])*np.clip(((X-a[0])*(b[0]-a[0])+(Z-a[1])*(b[1]-a[1]))/((b-a)@(b-a)), 0, 1))), np.abs(Z-(a[1]+(b[1]-a[1])*np.clip(((X-a[0])*(b[0]-a[0])+(Z-a[1])*(b[1]-a[1]))/((b-a)@(b-a)), 0, 1)))) for a, b in zip(G.ZP[:-1], G.ZP[1:])], 0) < .78)
def zs(s, t, eye, at, S, gap, **k): q, p, h, r = onzig(s, S, 0.); q2, p2, h2, r2 = onzig(s, S+gap, 0.); return zigq(s, t, 'spring', HEV, eye+hand(t, 1.3), at, add=s.person(0, q, h, S/.36, stride=.13, top=k.pop('top', True))+s.person(1, q2, h2, (S+gap)/.46, top=k.pop('top2', True)), umbs=[over(q2, eye, t), over(q, eye, t, h=1.60, grey=1.)], falls=[('haitang', .75, 1.)], carpets=[('cz', CAR_Z, 'haitang', 1.)], tint=(.98, .80, .83), tintk=.5, **k)
def s22b(s, t): S = 2.3+2.1*(t-252.6); q = onzig(s, S, 0.); e = onzig(s, max(S-2.3, .1), 0.)[1]; return zs(s, t, e+[-.55, .62, .25], q[0]+[.2, .58, 0], S, 4.6-.18*(t-252.6), fov=.68, focus=q[0]+[0, .3, 0], ap=.007)
def s22c(s, t): S = 14.4+2.2*(t-258.2); q = onzig(s, S, 0.); u = (t-258.2)/4; return zs(s, t, V3(4.6, 3.6-.6*u, -4.6-1.2*u), q[0]+[.35, .35, -.5], S, 4.0, fov=.62, focus=q[0]+[0, .5, 0], ap=.009)
def s22d(s, t): S = 24.0+2.3*(t-262.2); q = onzig(s, S, 0.); q2 = onzig(s, S+1.7, 0.)[0]; return zs(s, t, q2+[.2, .50, -.2], q[0]+[0, .36, 0], S, 6.5, fov=.72, focus=q[0]+[0, .3, 0], ap=.007)
BRG = pal_('spring', skA=(.92, .76, .74), sun=(.34, .42, -.84), expo=1.03)
def bridge(s, t, pal, eye, at, **k): d = dict(tint=(.98, .72, .78), tintk=.62, dry=(9e3, 9e3, 0, 0), sdry=(9e3, 9e3, 0, 0), falls=[('peach', .7, 1.)]); d.update(k); return qiaoq(s, t, 'spring', 'spring', pal, eye, at, **d)
def climb(x, z=0.): return V3(x, float(G.qy(x))-.02, z)
def s22e(s, t):
    """two steps at a time"""
    x = -4.2+.86*(t-265.2); p = climb(x, .10); a = climb(min(-1.4+.30*(t-265.2), .2), -.05); eye = V3(x-1.55, float(G.qy(x-1.0))+.42, .95)+hand(t, 1.2); return bridge(s, t, BRG, eye, p+[.9, .85, -.1], fov=.68, focus=p, ap=.008, add=s.person(0, p, 1.571, (x+5)/.36, stride=.13)+s.person(1, a, 1.571, (a[0]+5)/.46), umbs=[over(a, eye, t), over(p, eye, t, h=1.60, grey=1.)])
# ------------------------------------------------------------------ 269.7 - 296   on the crown of the bridge
CAR_Q = lambda: (lambda P: (P[0]*[1, 0, 1]+np.stack([0*P[0][:, 0], G.qstep(P[0][:, 0])+.006, 0*P[0][:, 0]], 1), P[1], P[2]))(floorcar(23, -5., 5., -1.35, 1.35, 0., 26000)())
CAR_B = floorcar(31, -8.5, 8.5, 1.8, 24., .902, 90000, cond=lambda X, Z: np.abs(X) > G.QR+.42)
CAR_W = floorcar(32, -G.QR+.02, G.QR-.02, 1.8, 26., .012, 26000, cond=lambda X, Z: np.random.default_rng(3).random(len(X)) < (np.abs(X)/G.QR)**5+.10)
def s23a(s, t):
    """blossom flies at us; he comes up behind her, shuts his own umbrella and steps under"""
    b = climb(K(t, (269.6, -2.3), (272.4, -1.05), (273.6, -.95), (275.4, -.12), (282.3, -.10)), K(t, (269.6, -.15), (273.6, -.40), (275.4, -.33), (282.3, -.33))); a = climb(.06, .32); eye = K(t, (269.6, (3.15, 3.92, 1.02)), (274., (2.95, 4.02, .55)), (278.5, (2.75, 4.10, -.25)), (282.3, (2.60, 4.22, -.95)))+hand(t); at = K(t, (269.6, (-.3, 4.05, .10)), (282.3, (0, 4.05, 0)))
    def fly(): r = np.random.default_rng(71); n = 2600; tb = 269.5+4.5*r.random(n)**1.4; P = np.stack([r.uniform(-3.2, -1.2, n), r.uniform(3.4, 5.6, n), r.uniform(-1.8, 1.8, n)], 1); D = nz(np.array([3.3, 3.9, .9])-P+r.normal(0, .8, (n, 3)))*r.uniform(2., 6., (n, 1)); return np.column_stack([P, D, r.random((n, 4)), tb])
    g = sm(273.9, 275.3, t); hub = lerp(a, a*.54+V3(-.11, a[1], -.33)*.46, g); U = [over(hub, eye, t, tilt=.90)]+([over(b+[0, 0, -.45*sm(272.9, 274.1, t)], eye, t, h=1.60-.45*sm(273.0, 274.2, t), tilt=1.-.5*sm(273.3, 274.3, t), grey=1., a=max(1-sm(273.0, 274.1, t), .03))] if t < 275.4 else []); return bridge(s, t, BRG, eye, at, fov=.66, focus=a+[0, .6, 0], ap=.008, add=s.person(0, b, 1.571, (b[0]+5)/.46 if t < 272.3 or 273.8 < t < 275.2 else None)+s.person(1, a, 1.571-.25*sm(273, 275, t)), umbs=U, carpets=[('cq', CAR_Q, 'peach', 1.)], bursts=[('fly', fly, 'peach', .35)], falls=[('peach', .85, 1.)], sub=[dict(a=269.66, x=.055, y=.32, h=.54, light=1), dict(a=275.9, x=.055, y=.32, h=.54, light=1)])
def s23m(s, t):
    """what the water shows: autumn, and the boat with the red umbrella going away"""
    z = 9.9+.72*(t-282.2); ry = 1.571-.95*(1-.45*sm(282.2, 288, t)); hub = V3(.55, 1.95, z-1.25); eye, at = s23eye(t); return qiaoq(s, t, 'autumn', 'autumn', AUF, eye, at, add=deckboat(s, z, t, ry), umbs=[umb(hub, .45, 0., .03*gust(t))], falls=[('osman', .8, .55)], dry=(9e3, 9e3, 0, 0), sdry=(9e3, 9e3, 0, 0), **GL)
def s23eye(t): return K(t, (282.1, (.75, 4.20, 1.78)), (288.4, (.10, 3.70, 1.90)))+hand(t, .6), K(t, (282.1, (-.05, .2, 8.2)), (288.4, (-.05, .6, 12.6)))
def s23b(s, t):
    eye, at = s23eye(t); return bridge(s, t, BRG, eye, at, fov=.56, focus=(0, 0, 9.), ap=.006, water=dict(wl=(-39., 60.), wl2=(-G.QR-.05, G.QR+.05), zr=60., rk=.50, mirror=s23m), sc=(0, 1.4, 8.), sub=[dict(a=282.22, x=.055, y=.32, h=.54, light=1)], falls=[('peach', .5, 1.)], carpets=[('cq', CAR_Q, 'peach', 1.), ('cbk', CAR_B, 'peach', 1.), ('cwt', CAR_W, 'peach', 1.)])
def s23c(s, t):
    """he still moves it half a foot towards her. four springs fall at once, and after them snow"""
    b = climb(-.10, -.33); a = climb(.06, .32); k = sm(288.8, 291.0, t); w = sm(291.6, 295.4, t); pal = mixpal(BRG, 'winter', w); pal['fr'] = .42*(1-sm(.1, .8, w)); eye = K(t, (288.2, (2.15, 3.72, -.55)), (291.5, (2.35, 3.80, -.30)), (296.1, (3.9, 4.10, .30)))+hand(t, .8); at = K(t, (288.2, (.0, 3.72, 0)), (291.5, (.0, 3.80, 0)), (296.1, (.0, 4.25, 0))); hub = lerp(b*.72+a*.28, b*.34+a*.66, k); O = 1-sm(.45, .95, w)
    return bridge(s, t, pal, eye, at, fov=.64, focus=(a+b)/2+[0, .2, .1], ap=.007, add=s.person(0, b, 1.571+.2)+s.person(1, a, 1.571-.2), umbs=[over(hub, eye, t, tilt=.92, h=1.64)], pt=[], carpets=[('cq', CAR_Q, 'peach', 1.)], falls=[('peach', .40*O, 1.), ('haitang', .30*O, 1.), ('osman', .55*O, .7), ('pear', .40*O, 1.), ('lotus', .06*O, .9)], snow=sm(.35, 1., w), sub=[dict(a=288.3, x=.055, y=.36, h=.46, light=1), dict(a=291.5, x=.055, y=.36, h=.46, light=1)])
# ------------------------------------------------------------------ 296 - 316.2   the pavilion on the lake, now
def LASTP(): return np.array([[G.LAST[0]-G.HERX+.082, .918, G.LAST[1]+.05], [G.LAST[0]-G.HERX-.15, .945, G.LAST[1]+.16], [G.LAST[0]-G.HERX+.21, .948, G.LAST[1]-.13]]), nz(np.array([[.12, 1, .1], [-.2, 1, .15], [.1, 1, -.25]])), 1.15
def s24(s, t):
    p = V3(G.LAST[0], .9+.02, G.LAST[1]); hub = p+[.26, 1.70, .05]; eye = K(t, (295.9, (-1.62, 1.52, .62)), (300.6, (-1.86, 1.62, -1.45)), (303.6, (-1.84, 1.60, -1.30)), (309.5, (-.95, 2.35, .75)), (316.3, (-.45, 3.0, 1.9)))+hand(t, .8); at = K(t, (295.9, (-1.62, 1.62, -3.05)), (300.6, (-1.84, .96, -3.0)), (303.6, (-1.78, 1.02, -3.05)), (309.5, (-.62, 1.50, -5.6)), (316.3, (-.42, 1.62, -6.))); bx = 2.6-.30*(t-300); B = V3(bx, -.02+.015*math.sin(t*1.3), -21.); U = umb(hub+[.010*gust(t), 0, 0], .30+.02*gust(t), .7, .02*gust(t+2)); 
    fr = nz(np.array([eye[0]-p[0], 0, eye[2]-p[2]])); U = over(p+[-.27, 0, 0], eye, t, tilt=.92, h=1.64); M, I = s.set('ting_last', G.ting_last); return Q(s, 'ting_last', G.ting_last, 'winter', eye, at, fov=K(t, (296, .56), (309, .64), (316.3, .68)), focus=K(t, (296, (-1.4, 1.2, -3.0)), (305, (-1.6, 1.1, -3.)), (316, (-.6, 1.6, -4.))), ap=.008, add=s.person(0, p, 2.9)+capped(s, U, -.028)+[(v, m, place(B, 3.0+.5*sm(300, 309, t)), True) for v, m in sampan(s, B, 0.) and s.set_['samp']], umbs=[U], pt=SEAMS[:7], carpets=[('last', LASTP, 'peach', 1.)], snow=1., water=dict(wl=(-31., 7.), zr=-30., rk=.5), sc=(-1., 1.6, -4.5), sr=9.5, sdry=(.4, 4.6, -7.2, -3.4), dryY=4.2, fade=1-sm(312.8, 315.8, t))
SHOTS = SHOTS+[(64.375, s11), (70.5417, s12), (76.875, s13), (84.7917, s14), (89.2083, None), (117.2083, s15a), (124.625, s15b), (128.9167, s15c), (131.9167, s15d), (133.9167, s15e), (138.7083, s15f), (142.4167, s16), (148.25, s17), (153.8333, s18a), (161.9167, s18b), (168.5417, s19a), (174.8333, s19b), (181.2083, s19c), (187.5833, s19d), (193.7083, s20), (219.1667, s21a), (228.9167, s21b), (238.0833, s21c), (247.125, s22a), (252.6667, s22b), (258.2083, s22c), (262.2083, s22d), (265.2083, s22e), (269.6667, s23a), (282.1667, s23b), (288.25, s23c), (296., s24)]
if __name__ == '__main__': run(SHOTS, sys.argv[1:])
