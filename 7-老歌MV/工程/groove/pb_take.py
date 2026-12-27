# -*- coding: utf-8 -*-
"""Segment B, frames 2208-2984 (song 92.0-124.33 s). The last line is the edge of a record; its rings stand up into a bud, the bud opens on the drum;
two small lights in its heart answer each other; then the blue window with the faint hill in it.  Frame number = song time * 24.
blender -b -P pb_take.py -- --out DIR --f0 2208 --f1 2984 --step 2 --res 1920x1080 --spp 24   (or --list 2300,2301)"""
import sys, os, time, math, re, traceback; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import film_take as F; import bpy, numpy as np, common, eng as e; from eng import GOLD, HOT, ASH; from film_take import cam, cam_keys, ip, f1, lines, pulse
A = F.A; D = bpy.data; sm = e.smooth; F.Q = 1.; tau = math.tau; G = {}
unit = lambda v: v/(np.linalg.norm(v, axis=-1, keepdims=True)+1e-9)
WARM = np.array([1., .36, .07])
def gleam(P, T, eye, lamp, n):                         # light on a bundle of fine grooves: bright only where the groove runs across the half vector
    H = unit(unit(np.asarray(eye)-P)+unit(np.asarray(lamp)-P)); return np.clip(1-(T*H).sum(-1)**2, 0, 1)**n
def body_mat(name, col, rough=.45, spec=.35, see=False):          # lit like a real thing, plus a glow painted per vertex
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = spec
    a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'glow'; m.node_tree.links.new(a.outputs['Vector'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    if see: a = m.node_tree.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'solid'; m.node_tree.links.new(a.outputs['Fac'], b.inputs['Alpha'])
    return m
def sheet(P, m, glow=None, solid=None):
    o = e.grid('sheet', P, m)
    if glow is not None: a = o.data.attributes.new('glow', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.broadcast_to(glow, P.shape).astype(np.float32).ravel())
    if solid is not None: a = o.data.attributes.new('solid', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.broadcast_to(solid, P.shape[:2]).astype(np.float32).ravel())
    return o
def normals(P): return unit(np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0)))
def swap(a): return np.swapaxes(a, 0, 1)
def motes(t, n, lo, hi, eye, k, size=.8, fall=-.25):
    lo, hi = np.array(lo, float), np.array(hi, float); p = F.FL[:n].copy(); p[:, 2] = np.mod(p[:, 2]-F.FV[:n]*fall*t/(hi-lo)[2], 1); edge = np.clip(np.minimum(p[:, 2], 1-p[:, 2])*8, 0, 1); p = lo+p*(hi-lo); p[:, 0] += .12*np.sin(t*.6+F.FA[:n]*40); p[:, 1] += .10*np.cos(t*.5+F.FA[:n]*60)
    c = GOLD*(1.7*F.FT[:n]*edge)[:, None]*(k(p)[:, None] if callable(k) else k); ok = (np.linalg.norm(p-np.asarray(eye), axis=1) > .7) & (c.sum(1) > .01); F.curl(p[ok], F.FS[:n][ok]*size, c[ok], tuple(b[:n][ok] for b in F.FB), np.full(ok.sum(), t))

# ====================== 92.0-110.1  line, record, bud, flower ======================
NP = 30; HIT = (103.16, 104.8, 105.5, 106.91, 108.55, 109.25); OPEN = (1.12, .98, .84, .70, .56, .44)
EYE = [[91.9, 0, -11.5, 0, 0, 0, 0], [92.5, 0, -12.0, 0, 0, 0, 0], [93.4, 0, -14.6, .22, 0, 0, .02], [95.2, -.1, -13.6, 1.75, 0, 0, .35], [97.6, -.3, -9.8, 1.75, 0, 0, 1.05], [100.6, -.36, -7.5, 1.25, 0, 0, 1.55], [103.1, -.3, -6.6, 1.25, 0, 0, 1.62], [105.2, -.25, -6.2, 2.05, 0, 0, 1.45], [107.4, -.18, -5.4, 2.75, 0, 0, 1.30], [108.9, -.06, -3.9, 4.0, 0, 0, .95], [109.5, 0, -2.5, 4.1, 0, 0, .60], [110.1, 0, -.75, 2.3, 0, .10, .10]]
def setup_flower():
    G['pm'] = body_mat('petal_b', (.060, .024, .009), .42, .30); G['pa'] = body_mat('petal_a', (.060, .024, .009), .42, .30, True); bpy.context.scene.cycles.transparent_max_bounces = 48; G['disc'] = e.vinyl('disc_b', .26, .004); G['edge'] = e.vinyl('edge_b', .30, .006)
    r, a = np.meshgrid(np.linspace(.02, 9.02, 40), np.linspace(0, tau, 361), indexing='ij'); e.grid('disc', np.stack([r*np.cos(a), r*np.sin(a), 0*a-.016], -1), G['disc'])
    a, z = np.meshgrid(np.linspace(0, tau, 361), [-.016, -.05, -.085], indexing='ij'); r = 9.02+np.array([0, .03, 0]); e.grid('rim', np.stack([r*np.cos(a), r*np.sin(a), z], -1), G['edge'])
    G['heart'] = e.light('POINT', (0, 0, .62), (0, 0, 0), 0, (1, .46, .13), .16); G['heart'].visible_glossy = False; e.light('AREA', (.6, 8.6, 3.6), (0, 0, 1.2), 300, (.58, .72, 1), 3.2).visible_glossy = False; e.light('AREA', (-5, -5, 4.5), (0, 0, 1.2), 46, (.50, .66, 1), 3).visible_glossy = False; F.world((.006, .009, .020), .5)
    R = np.arange(.62, 9.0, .070); n = 2401; T = np.linspace(0, tau, n); RR, TT = np.meshgrid(R, T, indexing='ij'); L = np.round(RR/.070); G['rings'] = (RR+TT*.070/tau, TT, L, e.wig(TT*RR*300+L*1379.))
    r = np.random.default_rng(4); G['rk'] = r.random(NP); G['st'] = np.array([95.0+.78*(i//5)+.10*(i*2 % 5) for i in range(NP)])
def petal_shape(Rb, Ln, wmax, o, nl, n, s=1.):         # upright petal in its own plane: outwards, sideways, up.  s = 0: flat in the record, 1: standing; the root rises first, the tip follows
    v = np.linspace(0, 1, nl); al = np.interp(v, [0, .16, .42, .75, 1], np.radians([72, 30+22*o, 8+34*o, -26+66*o, -58+150*o])); k = np.hanning(nl//5*2+1); k /= k.sum(); al = np.convolve(np.pad(al, len(k)//2, 'edge'), k, 'valid'); g = np.clip(s*1.30-.30*v, 0, 1); g = g*g*g*(g*(6*g-15)+10); al = al*g+math.radians(90)*(1-g); ds = Ln*(.72+.28*float(sm(0, 1, s)))/(nl-1); rs = Rb+np.concatenate([[0], np.cumsum(np.sin(al[1:])*ds)]); zs = np.concatenate([[0], np.cumsum(np.cos(al[1:])*ds)])
    w = wmax*(.40+.60*sm(0, .5, v))*np.sqrt(np.clip(1-(v*.9985)**3.4, 0, 1)); u = np.linspace(-1, 1, n); rc = ((.42+.55*o)*wmax+.35*np.maximum(rs, .1))*g+np.maximum(rs, .1)*(1-g); an = np.clip(u*(w/rc)[:, None], -1.5, 1.5); dn = rc[:, None]*(1-np.cos(an)); return rs[:, None]-dn, rc[:, None]*np.sin(an), zs[:, None]-.10*wmax*u**2*np.sin(v*math.pi)[:, None]*g[:, None], w, u, v
def petal(t, i, o, s, eye, heat):
    k = i/(NP-1); phi = i*2.39996+1.42+.5*(i == 23); nl, n = 129, 23; Ln = 3.05-.80*k**1.5; out, side, up, w, u, v = petal_shape(.03+.46*k**1.1, Ln, .58+.20*math.sin(k*3), o, nl, n, s); nx, tx = np.array([math.sin(phi), -math.cos(phi), 0]), np.array([math.cos(phi), math.sin(phi), 0]); P = out[..., None]*nx+side[..., None]*tx+up[..., None]*np.array([0, 0, 1.])
    P[..., 2] += -.030+.030*sm(0, .12, s)+.004*i*(1-s); solid = float(sm(.02, .20, s)); lit = np.full((nl, n), float(sm(.50, .97, s)))
    N = normals(P); N = N*np.sign((N*(nx-np.array([0, 0, .6]))).sum(-1).mean()+1e-6)
    vv = v[:, None]; U = np.broadcast_to(u, (nl, n)); view = unit(np.asarray(eye)-P); rim = np.clip(1-np.abs((N*view).sum(-1)), 0, 1)**3; d = np.linalg.norm(P-np.array([0, 0, .7]), axis=-1); near = np.exp(-(d/1.25)**2)
    warm = heat*near*(1-.55*np.abs(U)**2); sheet(P-N*.006, G['pm' if solid >= 1 else 'pa'], (warm*.16*lit)[..., None]*np.array([1., .24, .035]), solid)
    sN = vv*Ln; L = np.arange(n)+i*17; run = (.5+.5*np.sin(sN*1.7+np.mod(L*.6180339, 1)*tau-t*2.2))**14; mid = np.abs(U) < .02; edge = np.abs(U) > .999; tone = (.065+.045*mid+.28*edge+.80*run*(.35+.65*(L % 3 == 0)))*(.35+.65*sm(.05, .8, vv)); g = tone[..., None]*(GOLD+(HOT-GOLD)*run[..., None])+(near*heat*(.62+.5*run))[..., None]*(GOLD*.75+HOT*.25)+(rim*(.10+.25*edge)*f1(97, 101, t))[..., None]*ASH*.8
    gap = (2*w/(n-1))[:, None]; h = F.hit(t, 6)*.9 if t > 103 else 0; wob = e.wig(sN*300+L*911.)*(.05+.30*h)*gap*np.clip(1-np.abs(U)**12, 0, 1); X = P+wob[..., None]*tx; rad = .0034*(.62+.55*run+.45*edge)*np.clip(gap/.030, .30, 1); g = g*np.where(edge, solid*(1+.6*(1-lit)), lit)[..., None]*G['hush']
    if s < 1:                                          # the rings it was cut from ride up with it and dissolve into veins
        j = np.arange(9, nl-5, 7); c = float(sm(.0, .10, s)*sm(.58, .28, s))*(.20+.55*(.5+.5*np.sin(u[None]*2.2+j[:, None]*.9+t*2))**3*(1+.6*(j[:, None] % 3 == 0)))[..., None]*(GOLD*.7+HOT*.3); ed = np.clip(1-np.abs(u)**8, 0, 1)[None]; lines(P[j]+N[j]*.005, .0040*ed, c, k=23); lines(P[j]-N[j]*.017, .0040*ed, c, k=23)
    lines(swap(X+N*.004), swap(rad), swap(g))
    lines(swap(X-N*.016), swap(rad), swap(g*.7+(near*heat*.25)[..., None]*GOLD))
def moon(M0, RM, b):                                    # it rises behind the record: nothing of it below the disc
    m = D.materials.get('moon_b') or body_mat('moon_b', (0, 0, 0)); R, T = np.meshgrid(np.linspace(.01, RM, 40), np.linspace(0, tau, 240), indexing='ij'); P = np.stack([M0[0]+R*np.cos(T), M0[1]+0*R, np.maximum(M0[2]+R*np.sin(T), 0)], -1)
    if M0[2]+RM < .02: return
    sheet(P, m, np.array([.042, .050, .070])*b); R, T = np.meshgrid(np.arange(.12, RM, .046), np.linspace(0, tau, 1201), indexing='ij'); L = np.round(R/.046); q = R+e.wig(T*R*330+L*700)*.010; P = np.stack([M0[0]+q*np.cos(T), M0[1]-.05+0*R, M0[2]+q*np.sin(T)], -1); Pm = P-[0, 0, M0[2]]; mar = e.noise(Pm, .9)*.5+e.noise(Pm, 2.3)*.3+e.noise(Pm, 6.)*.2; lines(P, .0080*(.6+.6*sm(.36, .62, mar)), (b*(.22+1.10*sm(.34, .66, mar)))[..., None]*np.array([.72, .82, 1.]), P[..., 2] > .0)
def draw_flower(t):
    p, q = cam_keys(t, EYE); eye = np.array(p); heat = .10*f1(99, 102.5, t)+sum(.22*f1(h, h+.5, t)*(1+.9*math.exp(-max(0, t-h)*3)*(t > h)) for h in HIT); hush = 1-f1(109.62, 110.05, t); heat *= hush; G['hush'] = hush; G['heart'].data.energy = 60*heat+1e-4
    # the record: a rim of light first, then gold grooves on the path to the moon
    zm = ip(t, [93.2, 95.5, 99.5, 103], [-3.0, -.6, 1.75, 2.15]); M0 = np.array([.44, 9.6, zm]); RR, TT, L, W_ = G['rings']; a = TT-t*.16; r = RR+W_*.010; P = np.stack([r*np.sin(a), -r*np.cos(a), 0*r], -1); T = np.stack([np.cos(a), np.sin(a), 0*a], -1); up = f1(92.7, 95.3, t)
    grain = .30+.70*e.noise(np.stack([TT*3.5, L*.31, 0*L], -1), 1.7)**1.5*(1+.6*(L % 7 == 0)); path = gleam(P, T, eye, M0+[0, 0, 3.2], 60); fan = gleam(P, T, eye, (9*math.sin(t*.35-1.9), -4+2*math.cos(t*.35), 3.6), 420); taken = 1-.80*sm(7.6, 2.0, RR)*f1(96, 102, t); b = up*(.022+.95*path*(.25+.75*sm(9.2, 3, RR))+.45*fan)*grain*taken+heat*.26*np.exp(-((RR-.6)/1.3)**2)*(.45+.55*(L % 3 == 0))
    far = np.clip(P[..., 1]/9, 0, 1); b = b*(1-.55*far)*hush; lines(P, .0052*(.7+.5*grain)*(1+.35*far), b[..., None]*(GOLD+(HOT-GOLD)*np.clip(path*.8, 0, 1)[..., None]))
    x = np.linspace(-math.pi/2, math.pi/2, 1201)       # front half of the edge
    warm = f1(92.1, 94.0, t); c0 = (ASH*.8+GOLD*.8)*1.05; run = np.exp(-((np.sin(x)-(-1.5+2.6*(t-92.05)))/.16)**2)*(t < 94); glint = gleam(np.stack([9.03*np.sin(x), -9.03*np.cos(x), 0*x], -1), np.stack([np.cos(x), np.sin(x), 0*x], -1), eye, (0, -20, 9), 3); k = (1-warm)+warm*(.10+.42*glint)*(1-.75*f1(94.6, 98, t)); c = (c0*(1-warm)+GOLD*2.0*warm)[None]*k[:, None]+(run*1.6)[:, None]*HOT; lines(np.stack([9.03*np.sin(x), -9.03*np.cos(x), 0*x-.004], -1)[None], .00105*(-p[1]-9.03)+.0004 if p[1] < -9.6 else .001, c[None]*hush)
    for i in range(NP):
        s = float(np.clip((t-G['st'][i])/2.8, 0, 1)); g = 5-i//5; x = t-HIT[g]; spring = 1-math.exp(-x*6.5)*(math.cos(x*7)+.5*math.sin(x*7)) if x > 0 else 0.; loose = .055*sum(f1(h, h+.6, t) for h in HIT[:g]); o = (OPEN[g]+.05*(G['rk'][i]-.5))*spring+loose*(1-min(1, max(0, spring)))+.05*f1(HIT[g]+.6, 110, t)
        if s > .002: petal(t, i, o, s, eye, heat)
    if t > 93.3: moon(M0, 2.3, .85*f1(93.3, 96.5, t)*(1-.35*f1(103, 106, t))*hush)
    motes(t, 420, (-5, -4.5, .1), (5, 5, 6), eye, .55*f1(97, 101, t)*hush+.5*heat); w = f1(94, 97, t); return cam(p, q, ip(t, [91.9, 97, 103, 108.5, 110.1], [32, 33, 34, 30, 26]), 5.6, tuple(np.array([0, -8.5, 0])*(1-w)+np.array([0, -.7, 1.3])*w), exp=.35)

# ====================== 110.1-118.4  two lights in the heart ======================
LAG = .47; EX = [(110.66, 0), (111.60, 0), (113.0, 1), (114.41, 0), (115.35, 0), (116.29, 2), (116.525, 2), (117.23, 2), (117.40, 2), (117.57, 2)]   # my blinks and how quick; yours is always LAG later
def blink(x, q): d = (.30, .20, .115)[q]; return 0. if x <= 0 else (1-math.exp(-x/.028))*math.exp(-(x/d)**1.6)
def talk(t): return min(1.25, sum(blink(t-b, q) for b, q in EX)), min(1.25, sum(blink(t-b-LAG, q) for b, q in EX))
GAIN = (.12, .08, .06)
def warmth(t): tot = sum(GAIN[q] for _, q in EX); return [sum(GAIN[q]*f1(0, .40, t-b-o) for b, q in EX)/tot for o in (0, LAG)]
FOOT = (np.array([-1.02, -.50, 0]), np.array([1.12, 1.35, 0])); TIP = (np.array([-1.18, -.62, 1.16]), np.array([1.16, 1.62, 1.40]))
def setup_heart():
    G['pm'] = body_mat('petal_h', (.085, .030, .010), .50, .25); G['fl'] = e.vinyl('floor_h', .30, .010); r, a = np.meshgrid(np.linspace(.02, 7, 40), np.linspace(0, tau, 181), indexing='ij'); e.grid('floor', np.stack([r*np.cos(a), r*np.sin(a), 0*a-.016], -1), G['fl']); G['l'] = [e.light('POINT', (0, 0, 0), (0, 0, 0), 0, (1, .47, .14), .05) for _ in (0, 1)]
    F.world((.006, .008, .016), .35); G['fill'] = e.light('POINT', (.05, .55, .42), (0, 0, 0), 0, (1, .44, .12), .22); G['fill'].visible_glossy = False; e.light('AREA', (0, 3, 9), (0, 0, 0), 26, (.45, .60, 1), 5).visible_glossy = False; G['pet'] = []
    for ring, (m, Rb, Ln, wm, o) in enumerate(((9, 1.55, 3.9, .98, .40), (9, 2.15, 4.9, 1.25, .62), (11, 2.8, 6.0, 1.5, .90))):
        for i in range(m):
            phi = (i+.5*(ring % 2)+.06*math.sin(i*5+ring))/m*tau+.16
            if abs((phi+math.pi) % tau-math.pi) < (.75, .62, .60)[ring]: continue          # the side we look in from
            out, side, up, w, u, v = petal_shape(Rb, Ln, wm, o, 97, 19); nx, tx = np.array([math.sin(phi), -math.cos(phi), 0]), np.array([math.cos(phi), math.sin(phi), 0]); P = out[..., None]*nx+side[..., None]*tx+up[..., None]*np.array([0, 0, 1.]); N = normals(P); N = N*np.sign((N*nx).sum(-1).mean()); G['pet'].append((ring*20+i, P, N, u, v*Ln, w))
def draw_heart(t):
    p, q = cam_keys(t, [[110.05, -.10, -4.35, 2.55, 0, .3, .85], [112.2, -.22, -4.05, 2.15, 0, .4, 1.02], [115, .02, -3.85, 1.95, 0, .45, 1.06], [118.5, .26, -3.62, 1.80, -.04, .5, 1.10]]); eye = np.array(p); m, y = talk(t); lv = warmth(t); full = (lv[0]+lv[1])/2; dawn = f1(110.1, 110.6, t); beads = []
    for i, (en, other) in enumerate(((m, y), (y, m))):  # a stamen that carries the light: it leans in when it speaks and shakes a little when it is answered
        toward = unit(TIP[1-i]-TIP[i])*[1, 1, 0]; giggle = .018*other*math.sin(t*46+i*2)*f1(115.5, 116.6, t); B = TIP[i]+toward*(.085*en-.02*other)+np.array([giggle, 0, .035*en+.012*math.sin(t*1.3+i*2)]); beads.append(B); s = np.linspace(0, 1, 41)[:, None]; mid = FOOT[i]*.35+B*.65-toward*.30; C = FOOT[i]*(1-s)**2+2*mid*s*(1-s)+B*s*s; k = (.05+.55*s[:, 0]**3)*(.35+2.2*en+1.3*lv[i]); lines(C[None], .0075, (k[:, None]*GOLD)[None]*dawn)
        ph = np.arange(5)/5*tau; h = np.linspace(0, 1, 9)[:, None]; cup = np.stack([.060*np.sin(h*2.0)*np.cos(ph), .060*np.sin(h*2.0)*np.sin(ph), -.07+.075*h+0*ph], -1)+B; lines(swap(cup), .0045, GOLD*(.10+1.6*en)*dawn)
        a, b = np.meshgrid(np.linspace(0, tau, 25), np.linspace(0, math.pi, 13)); r = .044*(1+.25*en); sheet(np.stack([r*np.cos(a)*np.sin(b), r*np.sin(a)*np.sin(b), 1.25*r*np.cos(b)], -1)+B, G['pm'], (WARM*(.55+.10*math.sin(t*2+i))*(1-min(en, 1))+np.array([1., .60, .24])*(70*en**1.6+2.6*lv[i]))*dawn); G['l'][i].location = tuple(B); G['l'][i].data.energy = (.35+80*en+9*lv[i]**1.3)*dawn
    def heard(P):                                      # one ring of light runs out through the grooves; it needs half a beat to reach the other side
        g = 0*P[..., 0]
        for i, off in ((0, 0), (1, LAG)):
            d = np.linalg.norm(P-beads[i], axis=-1)
            for b, qk in EX:
                x = t-b-off
                if 0 < x < 1.3: v = np.linalg.norm(TIP[1]-TIP[0])/LAG*.98; g = g+(.95, .8, .55)[qk]*np.exp(-((d-v*x)/.10)**2)*math.exp(-x*2.3)
        return g
    glow = lambda P: sum(en*np.exp(-(np.linalg.norm(P-b, axis=-1)/1.15)**1.5) for en, b in zip((m, y), beads))
    def held(P): return np.minimum(sum(l**1.15*np.exp(-(np.linalg.norm(P-b, axis=-1)/(.75+1.95*l))**2) for l, b in zip(lv, beads)), 1.15)      # what the calls so far have left behind
    G['fill'].data.energy = 34*full**1.5*(1+.10*(m+y))*dawn+1e-4
    for i, P, N, u, sN, w in G['pet']:
        U = np.broadcast_to(u, P.shape[:2]); L = np.arange(len(u)); g_ = glow(P); h_ = heard(P); rg = i//20; sN = np.reshape(sN, (-1, 1)); vv = sN/sN.max(); own = (.72+.42*(i*.618 % 1))*(1+.07*math.sin(t*1.7+i*2.1))*(1., .55, .26)[rg]; tip = 1-.90*sm(.18, .80, vv); fold = .62+.38*np.cos(U*math.pi*2.5+i)**2; h0 = held(P)*own*(.16+1.05*np.exp(-vv/.17))*tip*(1-.75*U**2); sheet(P-N*.006, G['pm'], (g_*.030)[..., None]*WARM+(h0*fold*(.17+.17*full))[..., None]*(np.array([1., .20, .020])*(1-np.exp(-vv/.16))[..., None]+np.array([1., .40, .085])*np.exp(-vv/.16)[..., None])); run = (.5+.5*np.sin(sN*1.5+np.mod((L+i*7)*.6180339, 1)*tau-t*2.4))**10; k = .010+.012*(np.abs(U) > .999)+g_*(.42+.3*(L % 3 == 0))+.55*h_*(L % 3 == 0)+h0*(.30+.40*(L % 3 == 0))+held(P)*own*(.25+.75*tip)*(1.5*run*(L % 2 == 0)+.34*(np.abs(U) > .999)); lines(swap(P-N*.012), .0044*np.clip((2*w/(len(u)-1)/.05), .3, 1)[None]*np.ones((len(u), 1)), swap(k[..., None]*GOLD)*dawn)
    R, T = np.meshgrid(np.arange(.10, 3.6, .085), np.linspace(0, tau, 721), indexing='ij'); L = np.round(R/.085); a = T-t*.16; r = R+e.wig(T*R*300+L*700)*.010; P = np.stack([r*np.sin(a), -r*np.cos(a), 0*a], -1); b = .010+(.45*glow(P)+.24*held(P)*(1-.6*sm(1.2, 3.2, R)))*(.4+.6*(L % 2))+.62*heard(P); lines(P, .0042, b[..., None]*(GOLD*.8+HOT*.2)*dawn)
    motes(t, 520, (-2.4, -2.2, .1), (2.4, 3.2, 3.4), eye, lambda p_: (.02+2.2*glow(p_)+1.0*heard(p_)+1.5*held(p_)*full)*dawn, .75); return cam(p, q, 36, 4., tuple(beads[0]*.55+beads[1]*.45), exp=.35)

# ====================== 118.4-124.33  the blue window: pc_take.py's own record, arm, window, lights and camera, with its clock run backwards ======================
PZ = 3.80; T2 = 124.33
def setup_window():
    src = open(os.path.join(HERE, 'pc_take.py'), encoding='utf-8').read().split('# ---------- run')[0]; w = dict(__file__=os.path.join(HERE, 'pc_take.py'), __name__='pc'); exec(compile(src, 'pc_take.py', 'exec'), w); G['w'] = w; w['then_setup'](); phi0, key0, KO = w['phi'], w['keyed'], w['KO']; w['phi'] = lambda t: phi0(t) if t > 121 else w['OMEGA']*(t-w['LAND'])
    def keyed(t, K):                                   # before its first key the camera is still; it gathers speed so that it crosses the join at the right pace
        if K is not KO or t >= T2: return key0(t, K)
        a, b = np.array(key0(T2, K)), np.array(key0(T2+.02, K)); x = T2-t; return list(a-(b-a)/.02*(x-x*x/2.8 if x < 1.4 else .7))
    w['keyed'] = keyed; sc = w['G']['S']; G['pane_em'] = next(n for n in D.materials['pane'].node_tree.nodes if n.type == 'EMISSION')
    im = D.images.new('hill', 560, 378, float_buffer=True); m = D.materials.new('hill'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); i = N.new('ShaderNodeTexImage'); i.image = im; i.extension = 'EXTEND'; em = N.new('ShaderNodeEmission'); L.new(i.outputs[0], em.inputs[0]); tr = N.new('ShaderNodeBsdfTransparent'); ad = N.new('ShaderNodeAddShader'); L.new(tr.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], N['Material Output'].inputs[0]); G['hill'] = im; pw, ph = 1.75, 1.18; G['refl'] = []
    for sx in (-1, 1):                                 # each pane has its own plane: the two halves of a reflection never meet exactly
        x0, x1 = sorted((0., sx*pw)); d = .012*sx; me = D.meshes.new('refl'); me.from_pydata([(x0, -ph-.05, PZ+.012), (x1, -ph-.05, PZ+.012), (x1, ph-.05, PZ+.012), (x0, ph-.05, PZ+.012)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap'); q = [(.5+x/pw/2+d, .5+y/ph/2+.010*sx) for x, y in ((x0, -ph), (x1, -ph), (x1, ph), (x0, ph))]; uv.data.foreach_set('uv', np.array(q).ravel()); me.materials.append(m); o = D.objects.new('refl', me); sc.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; G['refl'].append(o)
WIPE = 122.42                                          # everything that is mine has left the glass by 123.3
def hill_image(t):
    h, w_ = 378, 560; X, Y = np.meshgrid(np.linspace(-1.75, 1.75, w_), np.linspace(-1.18, 1.18, h)); drift = (t-118.4)*.018; X0 = X+.02*math.sin(t*.5)
    crest = -.40+.30*np.sin(X0*1.02+.62)+.055*np.sin(X0*2.7+2.1); sky = sm(1.3, -.3, Y); C = np.array([.010, .050, .20])*(1-sky[..., None])+np.array([.050, .150, .34])*sky[..., None]
    q = np.stack([X0*.9-drift, Y*2.1+.2, 0*X], -1); cl = e.noise(q+[9, 14, 0], 1.5)*.55+e.noise(q+[3, 5, 0], 3.4)*.30+e.noise(q+[1, 2, 0], 7.)*.15; cl = sm(.50, .74, cl)*sm(-.15, .25, Y-crest)*sm(1.25, .8, Y); C = C+cl[..., None]*np.array([.24, .28, .34])
    depth = crest-Y; roll = .55+.75*e.noise(np.stack([X0*1.3+depth*1.1, depth*2.6, 0*X], -1), 1.5); shade = sm(.9, .0, depth)*.75+.25; H = np.array([.030, .135, .020])*(roll*shade)[..., None]+np.array([.05, .075, .012])*np.exp(-(depth/.07)**2)[..., None]; on = sm(-.018, .018, depth)[..., None]; C = C*(1-on)+H*on
    fog = e.noise(np.stack([X*1.1, Y*1.1, 0*X+t*.05], -1), 1.6)*.6+e.noise(np.stack([X*3, Y*3, 0*X+5], -1), 1.6)*.4; mist = sm(.25, .75, fog); C = C*(.40+.75*mist[..., None])+np.array([.010, .018, .032])*mist[..., None]          # breath on the glass
    vig = np.exp(-(np.abs(X)/1.72)**5-(np.abs(Y)/1.12)**6); s = X*.80+Y*.60; g = 0*X; keep = np.ones_like(X)
    for mid, dur, wipe in ((120.50, 2.3, 0), (WIPE, 1.5, 1)):                                            # moonlight slides over the glass, in the middle on the drum; the second time it takes the picture with it
        c = 4.4*(t-mid)/dur
        if abs(c) < 3: g = g+np.exp(-((s-c)/.55)**2)*(.35+.65*mist)*(.055+.020*wipe)
        if wipe: keep = sm(c-.45, c+.35, s)
    out = 1-f1(123.0, 123.33, t); g = g*out; keep = keep*out
    G['wipe'] = 4.4*(t-WIPE)/1.5; a = f1(118.55, 120.2, t); C = C*(vig*keep*a*.15)[..., None]+g[..., None]*np.array([.34, .60, 1.]); return np.concatenate([np.clip(C, 0, 4), np.ones((h, w_, 1))], -1)
def wet(t):                                            # beads of condensation; a few run down; the gleam dries them
    if 'drop' not in G:
        r = np.random.default_rng(5); n = 1000; c = np.stack([r.uniform(-1.70, 1.70, n), r.uniform(-1.13, 1.13, n)], 1); sz = .0022+.0085*r.random(n)**3.2; run = np.arange(n) < 9; sz[run] = r.uniform(.009, .012, 9); c[run, 1] = r.uniform(.1, 1.0, 9); a, b = np.meshgrid(np.arange(10)/10*tau, [.25, .8, 1.35]); B = np.stack([np.cos(a)*np.sin(b), np.sin(a)*np.sin(b), .45*np.cos(b)], -1).reshape(-1, 3); i = np.arange(30).reshape(3, 10); q = np.concatenate([np.stack([i[k], i[k+1], np.roll(i[k+1], -1), np.roll(i[k], -1)], -1) for k in (0, 1)]); q = np.concatenate([q, [[0, 1, 2, 3], [0, 3, 4, 5], [0, 5, 6, 7], [0, 7, 8, 9]]])
        m = D.materials.new('drop'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); x = N.new('ShaderNodeBsdfGlass'); x.inputs['Color'].default_value = (.26, .36, .50, 1); x.inputs['Roughness'].default_value = .05; x.inputs['IOR'].default_value = 1.33; L.new(x.outputs[0], N['Material Output'].inputs[0]); G['drop'] = (c, sz, run, B, r.uniform(.8, 1.4, n)); V = np.zeros((n*30, 3)); G['dob'] = e.add_mesh('drops', V, (q[None]+np.arange(n)[:, None, None]*30).reshape(-1, 4), m); G['dob'].visible_shadow = False
        G['dl'] = e.light('AREA', (-2.6, 2.2, PZ+3.75), (0, 0, PZ), 5, (.50, .72, 1), .8); co = D.collections.new('drops_only'); co.objects.link(G['dob']); G['dl'].light_linking.receiver_collection = co
    c, sz, run, B, asp = G['drop']; c = c.copy(); u = np.clip(t-118.4-np.arange(9)*.45, 0, 9); c[run, 1] -= .030*u+.022*np.floor(u*1.3)+.022*sm(0, .35, np.mod(u*1.3, 1)); dry = sm(G['wipe']-.30, G['wipe']+.15, c[:, 0]*.80+c[:, 1]*.60); near = np.minimum(np.abs(c[:, 0]), np.abs(np.abs(c[:, 0])-1.75)); ok = (near > .06) & (np.abs(c[:, 1]) > .04); z = (sz*dry*ok)[:, None, None]; V = B[None]*z*np.stack([1/asp**.5, asp**.5, asp*0+1], -1)[:, None]+np.concatenate([c-[0, .05], 0*c[:, :1]+PZ+.016], 1)[:, None]; me = G['dob'].data; me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.update(); G['dob'].hide_render = bool(dry.max() < .01)
def draw_window(t):
    w = G['w']; fr = int(round(t*24)); w['wipe'](); w['s_over'](t, fr); im = G['hill']; mine = t < 123.36
    if mine: im.pixels.foreach_set(hill_image(t).astype(np.float32).ravel()); im.update(); wet(t)
    for o in G['refl']+[G['dob']] if 'dob' in G else G['refl']: o.hide_render = o.hide_render or not mine if o.name.startswith('drops') else not mine
    if 'dl' in G: G['dl'].hide_render = not mine
    G['pane_em'].inputs[1].default_value = .10-.062*f1(123.3, 121.6, t); sc = w['G']['S']; sc.cycles.samples = max(8, round(int(A.spp)*.65)); sc.frame_set(fr)

# ====================== render ======================
SHOTS = [(0, setup_flower, draw_flower), (110.08, setup_heart, draw_heart), (118.4, setup_window, draw_window), (999, None, None)]
def clean():
    for o in list(D.objects): D.objects.remove(o)
    for b in (D.collections, D.hair_curves, D.meshes, D.lights, D.cameras, D.curves):
        for x in list(b): b.remove(x)
if __name__ == '__main__':
    frames = sorted(int(x) for x in A.list.split(',')) if A.list else range(A.f0, A.f1, A.step); os.makedirs(A.out, exist_ok=True); cur = -1; KEEP = set(); camo = None
    for fr in frames:
        out = os.path.join(A.out, '%04d.png' % fr)
        if os.path.exists(out): continue
        t = fr/24.; i = next(j for j in range(len(SHOTS)-1) if SHOTS[j][0]-.011 <= t < SHOTS[j+1][0]-.011); t0 = time.time()
        try:
            if i != cur:
                clean(); G.clear(); F.G.clear(); SHOTS[i][1](); S = bpy.context.scene; camo = common.camera((0, -3, 1), (0, 0, 0)) if i < 2 else None; KEEP = set(D.objects.keys()); cur = i
            if i < 2:
                for o in list(D.objects):
                    if o.name not in KEEP: D.objects.remove(o)
            for b in (D.hair_curves, D.meshes):
                for x in list(b):
                    if not x.users: b.remove(x)
            c = SHOTS[i][2](t)
            if c: common.aim(camo, c['p'], c['q'], c['focus'], c['roll']); camo.data.lens = c['lens']; camo.data.dof.aperture_fstop = c['f']; S.view_settings.exposure = c['exp']
            t1 = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, SHOTS[i][2].__name__, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
        except Exception: print('ERROR', fr, traceback.format_exc()[-900:].replace('\n', ' | '), flush=True); cur = -1
