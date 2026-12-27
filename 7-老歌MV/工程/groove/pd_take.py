# -*- coding: utf-8 -*-
"""Segment D, frames 3533-4080 (frame = song second * 24): three passes of the needle, two looks into the house whose homes go dark,
the white plain, the narrow red glow, the one string that is left, the star trails.
blender -b -P pd_take.py -- --out DIR --f0 3533 --f1 4080 --step 1 --res 1920x1080 --spp 24   (or --list 3533,3600)"""
import sys, os, time, traceback; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, argparse, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--f0', type=int, default=3533); ap.add_argument('--f1', type=int, default=4080); ap.add_argument('--step', type=int, default=1); ap.add_argument('--list'); ap.add_argument('--res', default='640x360'); ap.add_argument('--spp', type=int, default=16); A = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
S = common.setup(*map(int, A.res.split('x')), A.spp); S.render.use_persistent_data = False; S.view_settings.look = 'AgX - High Contrast'; S.render.motion_blur_shutter = .5; S.render.dither_intensity = 2.; D = bpy.data; sm = e.smooth; tau = math.tau; rad_ = math.radians
f1 = lambda a, b, x: float(sm(a, b, x)); arr = np.array; RED = arr([1., .040, .018]); G = {}
W = dict(np.load(os.path.join(e.HERE, 'wave.npz')))
for k_ in W: _n = {'lo': 61, 'mid': 27, 'hi': 9}[k_[1:]]; _h = np.hanning(_n+2); W[k_] = np.convolve(np.pad(W[k_], _n//2+1, 'edge'), _h/_h.sum(), 'valid')[:6000]     # round the steps, keep the voice
def wv(k, y, s): i = np.mod(y*s, 5998); a = i.astype(int); f = i-a; return W[k][a]*(1-f)+W[k][a+1]*f
def ip(t, ks, vs):                                     # monotone cubic through keys
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); h = np.diff(ks); d = np.diff(vs)/h; m = np.concatenate([[d[0]], np.where(d[:-1]*d[1:] > 0, 2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12), 0), [d[-1]]]); t = min(max(t, ks[0]), ks[-1]); i = min(np.searchsorted(ks, t, 'right')-1, len(h)-1); x = (t-ks[i])/h[i]
    return float(vs[i]*(1+2*x)*(1-x)**2+m[i]*h[i]*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+m[i+1]*h[i]*x*x*(x-1))

# ---------- time: everything below runs on t = song - 147.2 ----------
T0 = 147.2; T1, T2, T3, T4, TE = 4.71, 5.64, 7.05, 8.46, 9.39   # drum hits: lift, land, lift, land; the last voice is gone
END = 10.; HITS = arr([158., 159.41, 161.05, 161.75, 163.16, 164.8, 165.5, 166.91, 168.55, 169.25])-T0
SP = 2.6; S1 = SP*T1; R1 = 3.6; B2 = S1-R1; S2 = B2+SP*(T3-T2)
def scroll(t):
    if t < T1: return SP*t
    if t < T2: return S1-R1*f1(T1+.06, T2-.04, t)
    if t < T3: return B2+SP*(t-T2)
    if t < T4: return S2-(S2-B2)*f1(T3+.06, 7.90, t)
    return B2+SP*(min(t, END)-T4)+(SP*1.5*(1-math.exp(-(t-END)/1.5)) if t > END else 0)
def down(t): return float(t < T1 or T2 <= t < T3 or t >= T4)
def soft(t): return float(np.mean([down(t-x) for x in np.linspace(0, .10, 6)]))
def lap(t): return 0 if t < T2 else 1 if t < T4 else 2
def since(t): return min([t-h for h in (T2, T4) if t >= h] or [9.])
def bend(y, t=0.): y = np.asarray(y, float); return (.55*np.sin(y*.16+.4)*sm(2, 16, y)+1.15*np.sin((y+6)*.30)*sm(-6.5, -15, y))*(1-f1(END-.4, END+1.6, t))

# ---------- materials ----------
def wall_mat():
    """black vinyl where the voice still is, dry snow where it has been worn away; 'gl' is light that lies on it, distance swallows it"""
    m = D.materials.new('ground'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; out = N['Material Output']
    def at(n): a = N.new('ShaderNodeAttribute'); a.attribute_name = n; return a
    fr, gl = at('frost'), at('gl'); co = at('stay'); n1 = N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 3.; n1.inputs['Detail'].default_value = 12; n1.inputs['Roughness'].default_value = .74; L.new(co.outputs['Vector'], n1.inputs[0])
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[0].color = (.30, .34, .41, 1); r.color_ramp.elements[1].color = (.66, .72, .82, 1); L.new(n1.outputs[0], r.inputs[0])
    x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; L.new(fr.outputs['Fac'], x.inputs[0]); x.inputs[6].default_value = (.004, .004, .0046, 1); L.new(r.outputs[0], x.inputs[7]); L.new(x.outputs[2], b.inputs['Base Color'])
    rr = N.new('ShaderNodeMapRange'); rr.inputs[3].default_value = .42; rr.inputs[4].default_value = .85; L.new(fr.outputs['Fac'], rr.inputs[0]); L.new(rr.outputs[0], b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .10
    u = N.new('ShaderNodeBump'); u.inputs['Distance'].default_value = .05; L.new(fr.outputs['Fac'], u.inputs['Strength']); L.new(n1.outputs[0], u.inputs['Height']); L.new(u.outputs[0], b.inputs['Normal']); L.new(gl.outputs['Vector'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1
    cd = N.new('ShaderNodeCameraData'); q = N.new('ShaderNodeMapRange'); q.inputs[1].default_value = 6; q.inputs[2].default_value = 50; q.interpolation_type = 'SMOOTHSTEP'; L.new(cd.outputs['View Distance'], q.inputs[0]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.0042, .0066, .0135, 1); mx = N.new('ShaderNodeMixShader'); L.new(q.outputs[0], mx.inputs[0]); L.new(b.outputs[0], mx.inputs[1]); L.new(em.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs[0]); return m
def halo(name, size):
    """a soft light that hangs in the air: a card facing us, adds light only.  colour = object colour, alpha = strength"""
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); g = N.new('ShaderNodeTexCoord'); l = N.new('ShaderNodeVectorMath'); l.operation = 'LENGTH'; L.new(g.outputs['Object'], l.inputs[0]); o = N.new('ShaderNodeObjectInfo')
    def M(op, a, b): x = N.new('ShaderNodeMath'); x.operation = op; [L.new(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
    r = l.outputs['Value']; e1 = M('POWER', 2.718, M('MULTIPLY', M('MULTIPLY', r, r), -9.)); e2 = M('POWER', 2.718, M('MULTIPLY', M('MULTIPLY', r, r), -420.)); k = M('ADD', M('MULTIPLY', e1, .10), e2) if size else e1; em = N.new('ShaderNodeEmission'); L.new(o.outputs['Color'], em.inputs[0]); L.new(M('MULTIPLY', k, o.outputs['Alpha']), em.inputs[1]); t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(a.outputs[0], N['Material Output'].inputs[0])
    me = D.meshes.new(name); me.from_pydata([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = D.objects.new(name, me); S.collection.objects.link(o); o.visible_shadow = o.visible_diffuse = o.visible_glossy = False; return o
def sky(night=0.):
    """deep blue that is a little lighter along the horizon; at night a breath of far dust"""
    w = D.worlds.get('sky')
    if not w:
        w = D.worlds.new('sky'); w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; g = N.new('ShaderNodeTexCoord'); s = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Generated'], s.inputs[0]); r = N.new('ShaderNodeValToRGB'); c = r.color_ramp; c.interpolation = 'EASE'; c.elements[0].position = 0; c.elements[0].color = (.0046, .0072, .0148, 1); c.elements[1].position = .75; c.elements[1].color = (.0012, .0018, .0044, 1); c.elements.new(.12).color = (.0030, .0048, .0105, 1); L.new(s.outputs[2], r.inputs[0])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62; L.new(g.outputs['Generated'], n.inputs[0]); q = N.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position = .46; q.color_ramp.elements[0].color = (0, 0, 0, 1); q.color_ramp.elements[1].position = .80; q.color_ramp.elements[1].color = (.011, .013, .024, 1); L.new(n.outputs[0], q.inputs[0]); x = N.new('ShaderNodeMix'); x.name = 'night'; x.data_type = 'RGBA'; x.blend_type = 'ADD'; L.new(r.outputs[0], x.inputs[6]); L.new(q.outputs[0], x.inputs[7]); L.new(x.outputs[2], N['Background'].inputs[0])
    w.node_tree.nodes['night'].inputs[0].default_value = night; S.world = w

# ---------- the groove: thin lines, one in three; the full set only where the needle cuts ----------
NV, NL = 74, 60; VV = np.concatenate([np.linspace(0, 1, NV), np.ones(NL)]); UU = np.concatenate([np.zeros(NV), np.linspace(.012, 1, NL)**1.35]); LN = np.arange(NV+NL); LV = [0, 1, 2, 3]
MAIN = LN % 3 == 0
def wall(sd, t, CAM, glow=None):
    st = scroll(t); play = soft(t)*(1-f1(END, END+.8, t)); cy = CAM[1]; HL = np.random.default_rng(11+sd).permutation(NV+NL)/(NV+NL)
    for a, b, ds in ((-.7, 8, .011), (8, 18, .022), (18, 50, .066)):
        q = ds*8; m0 = math.floor((cy+a+st)/q)*q; m1 = math.floor((cy+b+st)/q)*q; mm = m0+np.arange(int(round((m1-m0)/ds))+1)*ds; m, v = np.meshgrid(mm, VV); u = UU[:, None]; y = m-st; L = np.broadcast_to(LN[:, None], m.shape); k = 'v' if sd < 0 else 'o'; z0 = 2.7*v**1.05
        jag = ((e.noise(np.stack([m*1.2, z0*2.2, m*0+sd+5], -1), 1.)-.5)*.55+(e.noise(np.stack([m*0, z0*14, m*0+sd+5], -1), 1.)-.5)*.35)*np.clip(np.abs(z0-.62)*1.6, .12, 1)
        # n: how often this bit of groove has been played. When the arm lifts, the loss runs on to the horizon; when it lands, it runs back to us
        run_out = lambda t0, t1: 60*max(0., (t-t0)/(t1-t0))**2.2; past = lambda end, w=.12: 1-sm(-w, w, m-end+jag); beg = lambda t0: sm(-.45, .10, m-B2+14*(t-t0)+jag)
        n = past(st) if t < T1 else past(S1+run_out(T1, T2-.1), .12+.5*(t-T1))
        if t >= T2: n = n+(past(st) if t < T3 else past(S2+run_out(T3, 8.0), .12+.5*(t-T3)))*beg(T2)
        if t >= T4: n = n+past(st+(60*max(0., (t-TE)/.62)**1.8 if t > TE else 0))*beg(T4)
        H = np.interp(n, LV, [1, .74, .50, .30]); amp = np.interp(n, LV, [1, .55, .24, .02]); z = z0*H
        d = .34*wv(k+'lo', m+7, 150)+.15*wv(k+'mid', m+7, 150)*(.4+.6*v)+.018*wv(k+'hi', m+7, 150); d = d*amp*sm(-.05, .30, v); out = u*7.5 if t < T3 else 7.5*u*(1-u)+46*u**2.5     # from the third pass on the ground is a plain without an end
        roll = np.interp(n, LV, [0, .1, .3, 1.])*((e.noise(np.stack([m*.075, out*.11+0*m, m*0+sd*3+9], -1), 1.)-.5)*(1.1+.03*out)*sm(.6, 5., out)+(e.noise(np.stack([m*.5, out*.7+0*m, m*0+sd*3+4], -1), 1.)-.5)*.14*sm(.1, 1.2, out))     # worn ground settles into drifts
        soften = np.clip(n-2, 0, 1); vv = v*1.0; hx = .10+z*.86+.077*z**2; z = z*(1-soften)+.81*np.sin(vv*math.pi/2)**1.15*soften; hx = hx*(1-soften)+(.10+1.02*vv)*soften; x = sd*(hx+out)+d*(1-.8*u)+bend(y, t); z = z+u*(.10+.5*amp*np.abs(wv(k+'lo', m*.8+L*.9, 150)))*(u > 0)+roll; P = np.stack([x, y, z], -1)
        o = e.grid('w', P-np.stack([-sd*.010*(1-sm(.7, 1., v)), y*0, .010*sm(.6, .95, v)], -1), G['mg']); me = o.data
        fro = np.interp(n, LV, [0, .62, .82, 1.])*(.55+.45*sm(.02, .5, v))*(1-.75*np.clip(4*(n % 1)*(1-n % 1), 0, 1)); c_ = np.zeros(m.shape+(3,)) if glow is None else glow(x, y, z)
        for nm, ty, key, val in (('frost', 'FLOAT', 'value', fro), ('gl', 'FLOAT_VECTOR', 'vector', c_), ('stay', 'FLOAT_VECTOR', 'vector', np.stack([x, m, z0], -1))): me.attributes.new(nm, ty, 'POINT').data.foreach_set(key, val.astype(np.float32).ravel())
        cutz = np.exp(-((y-.12)/.50)**2)*play*(z0 < 1.7); zone = bool(cutz.max() > .10); sel = LN[MAIN] if not zone else LN; ma = MAIN[sel][:, None]; x, y, z, m, L, n, z0, jag, v, cutz, d = (np.broadcast_to(a_, m.shape)[sel] for a_ in (x, y, z, m, L, n, z0, jag, v, cutz, d)); u = u[sel]; P = P[sel]
        q_ = np.stack([m*.8, L*.37, m*0+sd+5], -1); run = (.5+.5*np.sin(m*1.7+L*2.399))**6; loud = np.abs(wv(k+'mid', m+7, 150)); dist = np.hypot(np.hypot(x-CAM[0], y-CAM[1]), z-CAM[2]); far = np.clip(y-cy-4.6, 0, 60); fog = np.exp(-far*.045)
        own = HL[sel][:, None]*.78+.22*e.noise(np.stack([m*.7, L*.61, m*0+sd+9], -1), 1.); g_ = sm(-.03, .03, np.interp(n, LV, [1.1, .50, .20, -.1])-own)     # which lines still carry the voice
        lit = np.where(y > 0, .55+.65*play, .10+.30*play*np.exp(np.clip(y, -9, 0)/.25)+.42*(1-play)); hot = play*[1, .75, .5][lap(t)]*(1-.8*f1(TE, TE+.4, t))*np.exp(-np.clip(y-.05, 0, 9)/.30)*np.exp(-((z-.62)/.42)**2)*(y+jag > -.05)
        g = ((.34+2.3*run+.6*loud)*fog*lit)[..., None]*(GOLD+(HOT-GOLD)*run[..., None])+hot[..., None]*arr([4.2, 2.4, .9])
        a_ = ((.12+.70*e.noise(q_, 6.)**2)*(.10+.90*np.exp(-far*.055))*(.75+.30*n))[..., None]*ASH; a_ = a_*(1-.62*f1(STR0-.1, STR1, t)); c = g*g_[..., None]+a_*(1-g_[..., None]); br = e.noise(np.stack([m*.62, L*7.31, m*0+sd+5], -1), 1.); tap = np.maximum(sm(0, .10, .575+.02*n-br), g_)            # long strokes that taper out
        thin = max(f1(END-.5, END+1.6, t), .6*(t >= T4)); ma = np.where(ma, np.where(L % 6 == 0, 1., 1-thin), 0.)*(1-thin*(1-.85*np.exp(-np.clip(np.abs(x)-1.1, 0, 99)/2.6))*np.where(L % 12 == 0, .55, 1.)); rad = (.0047*(.8+.5*run)*g_*(1-.80*sm(-.20, -1.1, y)*(n > .5)*f1(1.6, 2.8, t))+.0034*(1-g_))*(1+.028*far)*(1-.25*u)*np.maximum(ma, cutz)*tap*sm(.30, .9, dist); e.rows('wl', P, rad, c, rad > .0006, G['ml'])

# ---------- shavings, every one keeps its own life ----------
R = np.random.default_rng(21); B = []; RATE = 3300
for a, b, w in ((-3.4, T1, 1.), (T2, T3, .62), (T4, TE+.15, .34)): B.append(a+(b-a)*R.random(int(RATE*w*(b-a))))
B = np.concatenate(B); NB = len(B); burst = np.concatenate([h+R.random(620)*.05 for h in (T2, T4)]); B = np.concatenate([B, burst]); N = len(B)
sd = R.choice([-1, 1], N); z0 = R.uniform(.30, .95, N); v0 = np.stack([-sd*R.uniform(-.3, .8, N)+R.normal(0, .22, N), -R.uniform(1.8, 7.2, N), R.uniform(.2, 2.3, N)], 1); v0[NB:] *= 1.45; SZ = R.uniform(.0035, .010, N); TONE = R.uniform(.4, 1.5, N); LIFE = R.uniform(1.6, 3.4, N)
def basis(n, r): a = r.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(0, 1, (n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; return a, b, np.cross(a, b), r.uniform(.8, 3., n), r.uniform(-7, 7, n), r.uniform(.05, .5, n)
BS = basis(N, R); NA = 3000; AM = R.random((NA, 3)); AB = basis(NA, R); AS = R.uniform(.0035, .010, NA); AT = R.uniform(.4, 1.5, NA); AV = R.uniform(.8, 2.6, NA)
def curl(P, V, sz, col, bs, spin, k=7, thick=.20):
    a, b, c, tn, w, h = bs; q = np.linspace(-.5, .5, k)[None, :, None]; th = q*tn[:, None, None]+(w*spin)[:, None, None]; s = sz[:, None, None]; X = P[:, None]+s*(b[:, None]*np.cos(th)+c[:, None]*np.sin(th)+a[:, None]*q*h[:, None, None])+V[:, None]*q*.012      # half-shutter streak
    e.curves('chip', X, (sz*thick)[:, None]*np.sqrt(1.04-(np.linspace(-1, 1, k))**2)[None], np.broadcast_to(col[:, None], (len(P), k, 3)), G['ml'])
def seen(P, cam, t):                                   # 0 near the lens (nothing brushes past our eye), 1 further off
    x = np.abs(P[:, 0]-bend(P[:, 1], t)); d = np.linalg.norm(P-cam, axis=1); return sm(.9, 2.3, d)*((P[:, 2] > .05) & (P[:, 1] > cam[1]-.3) & ((x < .12+P[:, 2]*.93) | (P[:, 2] > 2.1)))
def snow(t, cam, vcam):
    age = t-B; q = (age >= 0) & (age < LIFE); g = age[q][:, None]; v = v0[q]; dr = .55; tr = (1-np.exp(-dr*g))/dr; p = np.stack([sd[q]*(.10+z0[q]*.80), np.full(q.sum(), -.04), z0[q]], 1)+v*tr; a = g[:, 0]; ph = z0[q]*9
    p[:, 2] += -.42*np.minimum(a, 1.2)**2-.25*np.clip(a-1.2, 0, 9); p[:, 0] += np.sin(a*7+ph)*.16*np.minimum(a, 1)+bend(p[:, 1], t); p[:, 2] += np.cos(a*6+ph)*.12*np.minimum(a, 1); V = v*np.exp(-dr*g)-vcam
    f = np.exp(-a/.13)[:, None]; fade = np.clip((LIFE[q]-a)/.4, 0, 1); col = f*arr([5., 2.5, .75])+(1-f)*ASH*TONE[q][:, None]; s = seen(p, cam, t); sz = SZ[q]*(1+f[:, 0])*fade*s; o = s > .02; curl(p[o], V[o], sz[o], col[o], tuple(b[q][o] for b in BS), age[q][o])
    lv = ip(t, [0, T1, T2, T3, T4, 10, 13], [1, 1, .72, .62, .40, .26, .14]); y = np.mod(AM[:, 1]*28-AV*t, 28)-28.; zz = .15+2.9*np.mod(AM[:, 2]-.05*t, 1); p = np.stack([bend(y, t)+(AM[:, 0]*2-1)*1.9+.12*np.sin(t*1.3+AM[:, 2]*40), y, zz], 1); f = np.exp(y/2.2)[:, None]*(1-f1(TE, END, t)); col = f*arr([1.9, 1.0, .33])+(1-f)*ASH*AT[:, None]; V = np.stack([y*0, -AV, y*0], 1)-vcam
    s = seen(p, cam, t)*sm(0, 1.5, y+28)*np.clip((lv-(AM[:, 0]*997 % 1))/.04, 0, 1); o = s > .02; curl(p[o], V[o], (AS*s)[o], col[o], tuple(b[o] for b in AB), np.full(o.sum(), t))
NR = 24; RR = np.random.default_rng(5); RB = [(RR.uniform(.32, 1.), RR.uniform(.25, .9), RR.uniform(9, 20), RR.uniform(.02, .055), RR.uniform(.2, .75), RR.uniform(0, 6)) for _ in range(NR)]
def ribbons(t):
    g = soft(t)*[1, .7, .45][lap(t)]*(1-f1(TE, TE+.4, t))
    if g < .05: return
    k = 90; q = np.linspace(0, 1, k); X = []
    for i, (z_, l, w, rr, up, ph) in enumerate(RB):
        s = 1 if i % 2 else -1; l = .72*l*g*(.75+.25*math.sin(t*9+ph)); rd = rr*q**.6*g**1.2; X.append(np.stack([s*(.10+z_*.80)-s*q*l*.35+rd*np.cos(q*w-t*16+ph), -.03-q*l*.8+rd*.4*np.sin(q*w-t*16+ph), z_+q*l*up+rd*np.sin(q*w-t*16+ph)], 1))
    c = np.exp(-q/.45)[None, :, None]*arr([4.5, 2.4, .8])+ASH*.4; e.curves('rib', arr(X), np.broadcast_to(.0032*(1-.6*q), (NR, k)), np.broadcast_to(c, (NR, k, 3)), G['ml'])

# ---------- the camera, one continuous move from the first pass to the last star ----------
#        t     x (from the bend)  y     z      target x, y, z (y relative while flying)
K = arr([[0, .15, -24., 1.10, .0, -18.5, 1.30], [.8, -.25, -18.2, 1.20, .1, -12., 1.25], [1.7, -.10, -10.6, 1.45, .05, -4., 1.20], [2.6, -.50, -5.0, 1.62, .10, 1.0, 1.10], [T1, -.36, -3.75, 1.32, .06, .5, .92], [5.2, -.12, -4.05, 1.12, .03, .4, 1.28], [T2, .15, -3.9, 1.12, .02, .4, 1.00], [T3, .60, -3.30, 1.20, 0, .4, .80], [7.85, .50, -2.75, .98, 0, .2, .74], [T4, .46, -2.70, .98, 0, .2, .70], [9.2, .30, -4.2, 1.75, 0, .8, .62],
         [10., .12, -6.3, 2.75, 0, 1.6, .50], [11.2, .04, -8.3, 3.10, 0, 5., .95], [12.6, 0, -9.3, 2.55, 0, 8., 1.75], [14.8, 0, -9.7, 1.95, 0, 8., 1.75], [23., 0, -9.9, 1.75, 0, 8., 1.70]])
def eye(t):
    v = [ip(t, K[:, 0], K[:, i]) for i in range(1, 7)]; p = arr([v[0]+float(bend(v[1], t)), v[1], v[2]]); q = arr([v[3]+float(bend(v[4], t)), v[4], v[5]]); s = since(t); k = .030*math.exp(-s*7)*(s < 2)+.003*soft(t)*(t > 2)*(1-f1(TE, END, t)); return p+k*arr([math.sin(t*83), 0, math.cos(t*97)]), q

# ---------- the needle and the plain it leaves behind ----------
def groove_setup():
    G['ml'], G['mg'] = e.line_mat(), wall_mat(); sky()
    n, m = 160, 220; a = np.linspace(0, tau, n); t_ = np.linspace(0, 1, m)**1.6; z = .13+t_*6.2; rr = .17*np.sqrt(np.clip(1-(1-np.clip((z-.13)/.17, 0, 1))**2, 0, 1))+np.clip(z-.22, 0, .6)*.80+np.clip(z-.82, 0, 9)*.20; kr = np.hanning(41); kr /= kr.sum(); rr[24:] = np.convolve(np.pad(rr, 20, 'edge'), kr, 'valid')[24:]
    AA, RQ = np.meshgrid(a, rr); ZZ = np.broadcast_to(z[:, None], AA.shape); sh = .42+.38*sm(.5, 2.0, ZZ); g = D.materials.new('diamond'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .62, .66, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .33; G['needle'] = needle = e.grid('stylus', np.stack([RQ*np.cos(AA), .02+RQ*np.sin(AA)*sh, ZZ], -1), g)
    G['LC'] = [e.light('POINT', (s*.46, -.16, .60), (0, 0, 0), 5, (1, .56, .2), .05) for s in (-1, 1)]; G['LG'] = e.light('AREA', (0, 9, 6.5), (0, 0, 1.5), 300, (1, .60, .25), 2.5); LM = e.light('AREA', (-2.5, -4.5, 5), (0, 0, 1), 90, (.55, .70, 1), 2); G['moon'] = e.light('SUN', (-9, 20, 5), (0, 0, 0), .30, (.52, .68, 1), .03); G['far'] = e.light('POINT', (0, 40, 1.5), (0, 0, 0), 0, (1, .5, .2), .3)
    for l in G['LC']+[G['LG'], LM, G['moon'], G['far']]: l.visible_glossy = False
    only = D.collections.new('needle_only'); only.objects.link(needle); G['LN'] = [e.light('AREA', (s*3.4, -1.2, 3.0), (0, 0, 1.6), 1, (1, .66, .34) if s > 0 else (.60, .74, 1), 2.4) for s in (-1, 1)]
    for l in G['LN']: l.light_linking.receiver_collection = only
    G['star'], G['glow'] = halo('star', 1), halo('glow', 0); S.cycles.max_bounces = 6
def ring(t): h = HITS[(HITS <= t) & (HITS > 15.5)]; return (t-h[-1]) if len(h) else 9.
STR0, STR1 = 14.92, 15.9                              # the last string comes to us out of the place where the star died
def s_needle(t):
    CAM, tg = eye(t); vc = (eye(t+.01)[0]-eye(t-.01)[0])/.02 if t > .03 else arr([0, 7., 0]); x = t-END; night = f1(17.6, 21., t); S.render.use_motion_blur = False; sky(night)
    # the needle leaves: it shrinks evenly, and only the spark at its tip is left
    p = .84*f1(.10, 2.35, x)*min(1, max(0, x)/.4)**.5 if x > 0 else 0; D0 = 9.; yn = D0*(1/(1-p)-1); zn = 1.05*f1(.1, 1.7, x); G['needle'].location = (.004*math.sin(t*131)*soft(t)*(x < 0), yn, zn); G['needle'].hide_render = x > 2.5; dim = 1-f1(1.5, 2.35, x)
    kn = ip(t, [0, 1.4, 3.0, TE, 10], [.12, .16, 1, 1, .8]); G['LN'][0].data.energy = 75*kn*dim; G['LN'][1].data.energy = 130*kn*(1-.7*f1(TE, TE+.5, t)*(1-f1(0, .8, x)*.8))*dim
    for l, s in zip(G['LN'], (-1, 1)): l.location.y = -1.2+yn; l.location.z = 3.+zn
    dn = soft(t)
    for l in G['LC']: l.data.energy = 5*dn*(1-f1(TE, TE+.5, t))*[1, .7, .45][lap(t)]*(1+.18*math.sin(t*61))+.001
    G['LG'].data.energy = ip(t, [0, T1, T2, T3, T4, TE, 9.8], [300, 300, 190, 190, 100, 100, .01]); G['moon'].data.energy = ip(t, [0, TE, 11.5, 18.5, 21], [.16, .26, .62, .62, .3])
    # star, then the narrow red that never spreads, then nothing
    b = f1(1.25, 2.3, x)*(1-f1(3.9, 4.55, x)); red = f1(2.30, 3.05, x)*(1-f1(3.70, 4.50, x)); tw = 1+.10*math.sin(t*23)*math.sin(t*9.7); hc = f1(2.2, 2.9, x); c = GOLD*(1-hc)+RED*hc; st = G['star']; st.hide_render = b < .01; ys = max(4., yn-.9); size = .055*(ys-CAM[1])*(.55+.45*b); st.location = (0, ys, zn+.13); st.scale = (size, 1, size); st.color = (*np.clip(c*1.1+.12*(1-hc), 0, 2), 26*b*tw*(1-.80*hc))
    gl = G['glow']; gl.hide_render = red < .01; gl.location = (0, CAM[1]+53, 1.02); gl.scale = (3.+13.*f1(2.3, 3.2, x)*(1-.8*f1(3.7, 4.5, x)), 1, .62); gl.color = (*RED, 1.6*red); G['far'].location = (0, yn-1.6, zn+1.1); G['far'].data.color = tuple(np.clip(c, 0, 1)); G['far'].data.energy = (1100*b*(1-hc)*.25+2600*red)*tw*(b > .01)+.001; G['far'].hide_render = b < .01 and red < .01
    glow = None; on = f1(STR0, STR1, t)*(1-f1(20.4, 22.3, t))
    if on > .01:                                       # one groove is left, and it still rings
        S.render.use_motion_blur = True; y = np.linspace(CAM[1]+.7, CAM[1]+49, 1601); r = ring(t); hd = CAM[1]+50-49.5*f1(STR0, STR1+.15, t); wig = .018*wv('vlo', y*.35+3, 150)
        def shape(t_, r_): amp = .012+.185*math.exp(-r_*2.1)*(1-math.exp(-r_/.03))*(r_ < 8); f = np.clip((y-CAM[1]-.7)/3., 0, 1)*np.exp(-np.clip(y-CAM[1]-14, 0, 99)/22.); return wig+amp*f*(np.sin(y*.92)*math.cos(t_*36)+.38*np.sin(y*2.35+1)*math.cos(t_*57))
        P = np.stack([shape(t, r), y, 0*y+.36], -1); V = np.stack([(shape(t+.004, r+.004)-shape(t-.004, r-.004))/.008, 0*y, 0*y], -1); s_ = lambda y_: (.55+1.35*np.exp(-r*2.4)*np.exp(-((y_-CAM[1]-2-r*38)/6.)**2)+.55*math.exp(-r*3))*np.clip((y_-hd)/1.5, 0, 1)*(1+2.2*np.exp(-((y_-hd)/2.)**2)*(t < STR1+.3))*on
        dd = np.hypot(y-CAM[1], CAM[2]-.36); c = (s_(y)*2.3*np.exp(-np.clip(y-CAM[1]-20, 0, 99)/40.))[:, None]*(GOLD*.75+HOT*.25); rad = .0065+.00062*np.clip(dd-2.5, 0, 60); k = 9; idx = np.arange(0, 1601-k+1, k-1)[:, None]+np.arange(k); q = (s_(y)[idx] > .004).all(1); o = e.curves('str', P[idx][q], rad[idx][q], c[idx][q], G['ml'])
        if o: o.data.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', V[idx][q].astype(np.float32).ravel())
        def glow(x_, y_, z_): return (.30*s_(y_)*(np.exp(-np.abs(x_)/.17)+.10*np.exp(-np.abs(x_)/.9))*np.exp(-np.clip(y_-CAM[1]-10, 0, 99)/26.))[..., None]*arr([1., .52, .13])
    snow(t, CAM, vc); ribbons(t) if x < 0 else None
    fd = ip(t, [0, 1.7, 2.6], [5., 6.5, float(np.linalg.norm(eye(2.6)[0]-[0, -.1, .8]))]) if t < 2.6 else float(np.linalg.norm(CAM-[0, -.1, .8])) if x < .6 else ip(x, [.6, 2.4], [float(np.linalg.norm(eye(END+.6)[0]-[0, -.1, .8])), 14.])
    roll = ip(t, [0, .8, 1.7, 2.6, T1, 10], [.10, -.09, .06, 0, 0, 0]); lens, fst = 30., 3.2
    if t > 15.: stars(t, CAM)
    up = ip(t, [17.8, 18.7, 20.3, 21.8, 23], [0, .07, .56, .95, 1.])
    if t > 17.8:                                       # the long night: we look up
        a0 = math.atan2(tg[2]-CAM[2], tg[1]-CAM[1]); a = a0+(rad_(ELEV)-a0)*up; tg = CAM+30*arr([0, math.cos(a), math.sin(a)]); lens = 30-8*up; first_flakes(t, CAM)
    if math.atan2(tg[2]-CAM[2], tg[1]-CAM[1])-math.atan(10.125/lens) < .05:
        for s in (-1, 1): wall(s, t, CAM, glow)
    return dict(p=CAM, q=tg, roll=roll, lens=lens, f=ip(t, [17.9, 19.5, 20.5, 21.6], [fst, 5.6, 5.6, 1.1]), fd=ip(t, [17.9, 19.5], [fd, 80.]))

# ---------- the long night ----------
ELEV = 56.; RS = np.random.default_rng(31); NS = 430; _u = (np.arange(NS)+RS.uniform(.15, .85, NS))/NS; RHO = np.radians(1.1+77*_u**.72); AN = RS.uniform(0, tau, NS); MAG = RS.random(NS); BR = .10+1.5*MAG**4.5; GO = RS.random(NS) < .15; WARM = RS.random(NS)
def stars(t, CAM):
    L = .004+1.22*ip(t, [18.2, 19.6, 21.4, 23.], [0, .16, .66, 1.05]); pol = arr([0, math.cos(rad_(ELEV)), math.sin(rad_(ELEV))]); e1 = arr([1., 0, 0]); e2 = arr([0, -math.sin(rad_(ELEV)), math.cos(rad_(ELEV))]); u = np.linspace(0, 1, 129)[None]; a = AN[:, None]+.02*(t-18)+L*u; rh = RHO[:, None]
    d = np.cos(rh)[..., None]*pol+np.sin(rh)[..., None]*(np.cos(a)[..., None]*e1+np.sin(a)[..., None]*e2); el = d[..., 2]; on = f1(15.6, 18.4, t)*(.45+.55*f1(18., 19.5, t)); head = .30+.70*u**1.5+.9*np.exp(-(1-u)*L*np.sin(rh)/.004)*f1(18.4, 19.4, t)
    c = np.where(GO[:, None], arr([1., .50, .15])*1.5, arr([.66, .78, 1.])*(1-WARM[:, None]*.5)+arr([.95, .90, .84])*WARM[:, None]*.5)[:, None]*(BR[:, None]*head*on*sm(.015, .20, el)*1.25)[..., None]; e.rows('trail', CAM+80*d, np.broadcast_to((.030+.034*MAG[:, None]**3)*(.75+.25*u), a.shape), c, el > .012, G['ml'], 9)
FQ = np.random.default_rng(8); NFL = 150; FD = FQ.random((NFL, 3)); FB = basis(NFL, FQ); FT = 19.9+3.*np.sort(FQ.random(NFL))**.75; FS = FQ.uniform(.007, .019, NFL)
def first_flakes(t, CAM):                              # out of the middle of the sky, straight at us
    age = t-FT; q = age > 0
    if not q.any(): return
    pol = arr([0, math.cos(rad_(ELEV)), math.sin(rad_(ELEV))]); e1 = arr([1., 0, 0]); e2 = arr([0, -math.sin(rad_(ELEV)), math.cos(rad_(ELEV))]); r = 1.5*np.sqrt(FD[q, 0]); an = FD[q, 1]*tau; g = age[q]; dep = 7.5-(2.0+1.6*FD[q, 2])*g; X = r*np.cos(an)+.16*np.sin(g*1.7+an*3); Y = r*np.sin(an)+.12*np.cos(g*1.4+an*5)-.10*g; p = CAM+dep[:, None]*pol+X[:, None]*e1+Y[:, None]*e2; s = sm(0, .5, g)*sm(.5, 1.1, dep); o = s > .03
    curl(p[o], np.broadcast_to(-2.*pol, p.shape)[o], (FS[q]*s)[o], np.broadcast_to(ASH*.85, p.shape)[o], tuple(b[q][o]*(.35 if i == 4 else 1) for i, b in enumerate(FB)), g[o], thick=.42)

# ---------- the house between two passes: every time I play the record, homes go dark ----------
def house_setup():
    import house; H = G['H'] = house.build('now'); e.world((.010, .018, .040), .5); e.light('AREA', (0, 0, 16), (0, 0, 0), 950, (.42, .60, 1), 14).visible_glossy = False; S.cycles.max_bounces = 5; H.pole(0, 0., .35); q = np.random.default_rng(4); G['ml'] = e.line_mat()
    G['few'] = [(1, 8), (5, 19), (2, 0), (4, 5), (7, 11), (3, 18)]; keep = {k for k in G['few']}|{(int(q.integers(0, 12)), int(q.integers(0, 22))) for _ in range(17)}; G['lamp'], G['bulb'] = {}, {}
    for (f, j), b in H.bay.items():
        if (f, j) == house.ME or f > 12 or j > 21: continue
        few = (f, j) in G['few']; you = (f, j) == house.YOU; r = q.random(); warm = q.uniform(.44, .60)
        if not (few or you or (f, j) in keep or r < .40*(1.15-.06*f)): continue
        M = house.bay_frame(f, j); w = tau*(house.RAD(f)+house.DEPTH)/22; pos = M[:3, :3]@arr([q.uniform(-.2, .2)*w, house.DEPTH-.85, 1.05])+M[:3, 3]; o = e.light('POINT', tuple(pos), (0, 0, 0), 0, (1, warm*.95, warm*.30), .10); o.visible_glossy = False; B = house.Bag(); x_ = q.uniform(-.25, .25)*w; B.ball(M, ['bulbA', 'bulbC', 'bulbB'][int(q.integers(0, 3))], (x_, .12, 1.42), .060+.004*f, 1.1, 10); bu = B.flush('bulb', H.mats); bu.visible_diffuse = False; G['bulb'][(f, j)] = bu
        G['lamp'][(f, j)] = (o, q.uniform(24, 42)*(1-.03*f), few, you, (f, j) in keep)
def s_house(t):
    import house; H = G['H']; one = t < T3; lv = {}; S.render.use_motion_blur = False
    if one:                                            # the groove runs back: a dark hand sweeps round the house against the clock
        x = t-T1; edge = tau*1.06*ip(x, [.16, .30, .62, .80], [0, .10, .90, 1.]); wob = np.random.default_rng(2).uniform(-.16, .16, (13, 22))
        for (f, j), (o, en, few, you, kp) in G['lamp'].items(): d = (house.NEED-(j+.5)/22*tau) % tau; lv[(f, j)] = 1. if few or you or kp else 1-f1(-.02, .16, edge-d+wob[f, j]-.16)
    else:                                              # a handful are left; they go one by one, yours last
        x = t-T3; out = dict(zip(G['few'], (.22, .44, .62, .76, .88, .99)))
        for k, (o, en, few, you, kp) in G['lamp'].items(): tt = 1.20 if you else out.get(k, -1); lv[k] = 1-f1(tt, tt+.05, x) if tt > 0 else 0.
    H.light(lambda f, j: lv.get((f, j), 0.)*1.7, t); H.you(24, 38, lv[house.YOU]*1.2)
    for k, (o, en, few, you, kp) in G['lamp'].items(): o.data.energy = en*(1.25 if few or you else 1)*lv[k]*(1 if one else 1.5)+1e-5; o.hide_render = lv[k] < .004; G['bulb'][k].color = (lv[k]*.55, 0, 0, 1); G['bulb'][k].hide_render = lv[k] < .02
    n = 260; r = np.random.default_rng(6); p = r.random((n, 3)); rr = 7.*np.sqrt(p[:, 0]); z = 1.2-np.mod(p[:, 2]*30+.9*t, 30); P = np.stack([rr*np.cos(p[:, 1]*tau+.1*t), rr*np.sin(p[:, 1]*tau+.1*t), z], 1); e.curves('fl', P[:, None]+arr([[-.013, 0, 0], [.013, .006, .012]]), np.full((n, 2), .012), np.broadcast_to(ASH*.42, (n, 2, 3)), G['ml'])
    x = t-(T1 if one else T3); a = (.05-.20*f1(.1, .85, x)) if one else (-.02-.035*x); zc = 5.2-.35*x; return dict(p=(0, -.5, zc), q=(0, .35, -30), roll=a, lens=18., f=4., fd=20.)

# ====================== frames: the house is built once, so its two looks are rendered together ======================
def shot(fr): t = fr/24.-T0; return s_house if T1-.011 <= t < T2-.011 or T3-.011 <= t < T4-.011 else s_needle
SET = {s_house: (house_setup, .50), s_needle: (groove_setup, .25)}
if __name__ == '__main__':
    frames = [int(x) for x in A.list.split(',')] if A.list else list(range(A.f0, A.f1, A.step)); frames.sort(key=lambda fr: (shot(fr) is s_house, fr)); os.makedirs(A.out, exist_ok=True); cur, KEEP, camo = None, set(), None
    for fr in frames:
        out = os.path.join(A.out, '%04d.png' % fr)
        if os.path.exists(out): continue
        t = fr/24.-T0; f = shot(fr); t0 = time.time()
        try:
            if f is not cur:
                for o in list(D.objects): D.objects.remove(o)
                for b in (D.collections, D.hair_curves, D.meshes, D.lights, D.cameras, D.curves, D.materials, D.worlds, D.node_groups):
                    for x in list(b): b.remove(x)
                G.clear(); SET[f][0](); camo = common.camera((0, -3, 1), (0, 0, 0)); S.camera = camo; e.bloom(.28, .55, 1.4); KEEP = set(D.objects); cur = f
            for o in list(D.objects):
                if o not in KEEP: D.objects.remove(o)
            for b in (D.hair_curves, D.meshes):
                for x in list(b):
                    if not x.users: b.remove(x)
            c = f(t); common.aim(camo, c['p'], c['q'], None, c['roll']); camo.data.lens = c['lens']; camo.data.dof.aperture_fstop = c['f']; camo.data.dof.focus_distance = c['fd']; S.view_settings.exposure = SET[f][1]; t1 = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, f.__name__, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
        except Exception: print('ERROR', fr, traceback.format_exc()[-700:].replace('\n', ' | '), flush=True); cur = None
