# -*- coding: utf-8 -*-
"""Segment E, the turn of the story.  4080-4615 snow falls into the dark house, the window opposite lights up again - it is my own lamp in your glass;  5016-5208 I move the lamp back, and the day comes.
The reflection is a real mirror image in the pane (glossy sheet of house.py): place, size, timing and the cut by the frame are true geometry, the lamp is steered so that its image stands where the shot wants it.
Helped for the eye: the lamp is brighter to mirror rays than to the camera (MIRROR), the glass has a soft second lobe (halo), and at dawn a sky card that only reflections see (card).
Coordinates of this file: (ra, s, z) = metres from the axis of the well toward me, metres to the right when I look at you, height.   W(ra, s, z) gives world metres."""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bpy, math, argparse, time, traceback, numpy as np
from mathutils import Matrix, Vector
ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--f0', type=int, default=4080); ap.add_argument('--f1', type=int, default=4615); ap.add_argument('--step', type=int, default=1); ap.add_argument('--list'); ap.add_argument('--res', default='960x540'); ap.add_argument('--spp', type=int, default=32); A = ap.parse_args(sys.argv[sys.argv.index('--')+1:])
bpy.ops.wm.read_factory_settings(use_empty=True)
import common, eng as e, house
D = bpy.data; tau = math.tau; S = common.setup(*map(int, A.res.split('x')), A.spp); S.cycles.max_bounces = 6; S.cycles.denoising_input_passes = 'RGB'; S.cycles.adaptive_threshold = .02; S.view_settings.look = 'AgX - High Contrast'; S.render.motion_blur_shutter = .5; S.render.dither_intensity = 2.
def sm(a, b, x): return float(e.smooth(a, b, x))
def ip(t, T, V):                                       # keys with zero speed at both ends and a soft (monotone) path in between
    T, V = np.array(T, float), np.array(V, float); i = int(np.clip(np.searchsorted(T, t)-1, 0, len(T)-2)); h = np.diff(T); d = np.diff(V)/h; m = np.zeros(len(T))
    for k in range(1, len(T)-1): m[k] = 0 if d[k-1]*d[k] <= 0 else 2*d[k-1]*d[k]/(d[k-1]+d[k])
    x = float(np.clip((t-T[i])/h[i], 0, 1)); return float((2*x**3-3*x**2+1)*V[i]+(x**3-2*x**2+x)*h[i]*m[i]+(-2*x**3+3*x**2)*V[i+1]+(x**3-x**2)*h[i]*m[i+1])

# ---------- the house, tonight ----------
H = house.build('now'); AM = (house.ME[1]+.5)/house.NB*tau; AX = np.array([math.sin(AM), math.cos(AM), 0.]); RT = np.array([-AX[1], AX[0], 0.]); UP = np.array([0, 0, 1.])
def W(ra, s, z): return AX*ra+RT*s+UP*z
def loc(p): p = np.asarray(p, float); return np.array([p@AX, p@RT, p[2]])
GR = house.RAD(3)+house.DEPTH-.015                     # the plane of your glass:  ra = -GR
PX = (.127, 1.318)                                     # visible edges of the wide pane (s)
def eaves():                                           # the tiled roof that leans into the well, with snow on it: the mouth of the house against the sky
    B = house.Bag(); n = 220; a = np.linspace(0, tau, n*6+1); er = np.stack([np.sin(a), np.cos(a), 0*a], -1); r = np.array([10.25, 10.25, 11.5, 13., 15.2]); z = np.array([2.72, 2.80, 3.35, 4.05, 5.1]); rib = .05*np.abs(np.sin(a*n/2))
    B.grid('iron', np.stack([er*r[i]+UP*(z[i]+(rib if i else 0*rib)[:, None]) for i in range(5)])); B.grid('wood', np.stack([er*10.3+UP*2.70, er*15.2+UP*4.9]))
    for i in range(110): B.box(house.frame(12.6, i/110*tau), 'wood', (0, 0, 3.62), (.09, 4.9, .10), rx=.42)
    nn = e.noise(np.stack([er[:, 0]*10, er[:, 1]*10, 0*a+5], -1), .8); B.grid('snow', np.stack([er*rr+UP*(zz+hh*(.5+nn))[:, None] for rr, zz, hh in ((10.24, 2.80, 0), (10.22, 2.84, .05), (10.40, 2.90, .10), (11.5, 3.42, .12), (13., 4.12, .12), (15.2, 5.17, .12))])); B.grid('wall', np.stack([er*13.12+UP*2.7, er*13.12+UP*4.0])); return B.flush('eaves', H.mats)
eaves()
def tidy():                                            # your room has been empty for years; the post beside your window stands a hand further out, so that the window frame itself cuts the light
    me = D.objects['you_bay'].data; V = np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); ra, s, z = V@AX, V@RT, V[:, 2]+9.; R3 = house.RAD(3); post = (np.abs(ra+R3+.02) < .16) & (np.abs(s-R3*math.pi/house.NB) < .14) & (z > -.01) & (z < 2.9); V[post] += RT*.30
    d = -ra-(GR+.015)-.16; gone = (d > .16) & (d < 2.52) & (np.abs(s-.38) < 1.93) & (z > .03) & (z < 2.70); me.vertices.foreach_set('co', V.ravel()); import bmesh; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[i] for i in np.flatnonzero(gone)], context='VERTS'); b.to_mesh(me); b.free(); print('TIDY post', post.sum(), 'gone', gone.sum())
    B = house.Bag(); q = np.random.default_rng(4)      # snow on the sill and in the lower corners of the panes
    x, c = np.linspace(-.72, 1.48, 60), np.linspace(0, math.pi, 9); hh = .035+.035*e.noise(np.stack([x*3, 0*x, 0*x], -1)); B.grid('snow', np.stack([-AX*(GR-.115-.13*math.cos(k))+RT*x[:, None]+UP*(-8.02+.012+hh*math.sin(k)**.6)[:, None] for k in c]))
    for a, b_ in ((-.58, .02), (.12, 1.32)): x = np.linspace(a, b_, 40); hh = .012+.05*np.maximum(np.exp(-(x-a)/.10), np.exp(-(b_-x)/.16))+.012*e.noise(np.stack([x*9, 0*x+a, 0*x], -1)); B.grid('snow', np.stack([-AX*(GR-.024-dd)+RT*x[:, None]+UP*(-7.965+h2*hh)[:, None] for dd, h2 in ((.012, 0), (.012, .6), (.004, 1), (-.02, 1.1))]))
    B.flush('sill_snow', H.mats)
    for ob in D.objects:                               # the neighbours' coloured boxes would steal the picture
        if ob.type != 'MESH' or ob.name not in ('floor3', 'you_bay'): continue
        me = ob.data; b = bmesh.new(); b.from_mesh(me); K = [v for v in b.verts if (lambda q: 9.8 < q[0] < 11.36 and .75 < q[1] < 1.55 and -8.95 < q[2] < -7.7)(loc(v.co))]; print('TIDY stove', len(K)); bmesh.ops.delete(b, geom=K, context='VERTS'); nm = [m.name for m in me.materials]; F = [f for f in b.faces if nm[f.material_index] in ('c1', 'c2', 'c3', 'c4', 'c5', 'white') and (Vector(H.you_centre)-f.calc_center_median()).length < 6 and loc(f.calc_center_median())[0] > -GR+.05 and 1.08 < f.calc_center_median().z+9 < 1.33 and max(v.co.z for v in f.verts)-min(v.co.z for v in f.verts) < .25]; bmesh.ops.delete(b, geom=F, context='FACES'); b.to_mesh(me); b.free()
    m = H.mats['glass']; N, L = m.node_tree.nodes, m.node_tree.links; g = next(n for n in N if n.type == 'BSDF_GLOSSY'); g.inputs[1].default_value = .008; next(n for n in N if n.type == 'MATH').inputs[1].default_value = .42; g2 = N.new('ShaderNodeBsdfGlossy'); g2.inputs[0].default_value = (.95, .97, 1, 1); g2.inputs[1].default_value = .165; x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .66; H.halo = x.inputs[0]; out = g.outputs[0].links[0].to_socket; L.new(g.outputs[0], x.inputs[1]); L.new(g2.outputs[0], x.inputs[2]); L.new(x.outputs[0], out)      # old glass, a little breath and dust: a soft halo stays inside the pane
tidy(); H.you_glow.hide_render = True
SAT = []                                               # moonlight takes the colours away, the morning gives a little back
for m in D.materials:
    if m.name in ('trail',) or not m.use_nodes: continue
    b = m.node_tree.nodes.get('Principled BSDF')
    if b and b.inputs['Base Color'].links: l = b.inputs['Base Color'].links[0]; h = m.node_tree.nodes.new('ShaderNodeHueSaturation'); src = l.from_socket; m.node_tree.links.new(src, h.inputs['Color']); m.node_tree.links.new(h.outputs[0], b.inputs['Base Color']); SAT.append(h.inputs['Saturation'])
def colours(k):
    for x in SAT: x.default_value = k

# ---------- my lamp on the pole ----------
BAM = house.paint('bam2', (.34, .24, .10), .42, .30, 7); H.pole_obj.data.materials[[m.name for m in H.pole_obj.data.materials].index('bamboo')] = BAM; LP = 7.8; L0 = np.linalg.norm(house.P0-H.foot); ang0 = math.atan2(-house.ODIR[1], -house.ODIR[0]); FOOT = loc(H.foot)*[1, 1, 0]+[0, 0, -7.89]
for o in (H.pole_obj, H.pole_snow):                    # a slightly longer pole: it has to reach well out over the dark
    V = np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co', V); V = V.reshape(-1, 3); d = V@house.ODIR; near = d < -L0+.2; ax = np.outer(d, house.ODIR); off = V-ax; k_ = np.clip(-d/L0, 0, 1)[:, None]; wire = (o is H.pole_obj) & near & (np.abs(off[:, 2]) > .05); V = ax+off*np.where(wire[:, None], 1, (1-.42*k_)*(1 if o is H.pole_obj else e.smooth(.10, .2, 1-k_)*e.smooth(.36, .52, e.noise(np.stack([d*2.2, 0*d, 0*d+3], -1)))[:, None])); V += house.ODIR*np.where(near, -(LP-L0), d*(LP/L0-1))[:, None]; o.data.vertices.foreach_set('co', V.ravel()); o.data.update()
LR = .115
def lantern():                                         # a paper lantern: ribs, warm paper, brightest a little below the middle
    m = D.materials.new('lantern'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; b = N['Principled BSDF']; b.inputs['Base Color'].default_value = (.42, .36, .27, 1); b.inputs['Roughness'].default_value = .8; o = N.new('ShaderNodeObjectInfo'); s = N.new('ShaderNodeSeparateColor'); L.new(o.outputs['Color'], s.inputs[0]); w = N.new('ShaderNodeLayerWeight'); w.inputs[0].default_value = .5; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (1, .43, .115, 1); r.color_ramp.elements[1].color = (.40, .085, .012, 1); r.color_ramp.elements[0].position = .05; r.color_ramp.elements[1].position = .92; L.new(w.outputs['Facing'], r.inputs[0]); L.new(r.outputs[0], b.inputs['Emission Color'])
    c = N.new('ShaderNodeTexCoord'); z = N.new('ShaderNodeSeparateXYZ'); L.new(c.outputs['Object'], z.inputs[0]); h = N.new('ShaderNodeMapRange'); h.inputs[1].default_value = -.02; h.inputs[2].default_value = LR; h.inputs[3].default_value = 1.; h.inputs[4].default_value = .55; L.new(z.outputs[2], h.inputs[0]); n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 38; n.inputs['Detail'].default_value = 6; L.new(c.outputs['Object'], n.inputs[0]); q = N.new('ShaderNodeMapRange'); q.inputs[3].default_value = .72; q.inputs[4].default_value = 1.28; L.new(n.outputs[0], q.inputs[0]); rb = N.new('ShaderNodeAttribute'); rb.attribute_name = 'rib'
    lp = N.new('ShaderNodeLightPath'); mc = N.new('ShaderNodeMapRange'); mc.inputs[3].default_value = MIRROR; md = N.new('ShaderNodeMapRange'); md.inputs[3].default_value = 1.; md.inputs[4].default_value = 1.; L.new(lp.outputs['Is Glossy Ray'], md.inputs[0]); H.mirror = md.inputs[4]; mc.inputs[4].default_value = 1.; L.new(lp.outputs['Is Camera Ray'], mc.inputs[0])      # the old glass gives back more than new glass would: the light in it has to carry the hope
    out = s.outputs[0]
    for k in (h.outputs[0], q.outputs[0], rb.outputs['Fac'], mc.outputs[0], md.outputs[0], LE): x = N.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; L.new(out, x.inputs[0]); (L.new(k, x.inputs[1]) if not isinstance(k, float) else setattr(x.inputs[1], 'default_value', k)); out = x.outputs[0]
    L.new(out, b.inputs['Emission Strength']); return m
LE = 2.2; MIRROR = 6.4; ph, th = np.linspace(.32, math.pi-.32, 85), np.linspace(0, tau, 65); rb = np.abs(np.sin((ph-.32)/(math.pi-.64)*math.pi*11)); rr = LR*(np.sin(ph)*(.955+.045*rb)); bm = D.objects[e.grid('lantern', np.stack([rr[:, None]*np.cos(th), rr[:, None]*np.sin(th), np.repeat((LR*.96*np.cos(ph))[:, None], 65, 1)], -1), lantern()).name]; lm = bm.data; at = lm.attributes.new('rib', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.repeat((.62+.38*rb**.5)[:, None], 65, 1).astype(np.float32).ravel()); [setattr(f, 'use_smooth', True) for f in lm.polygons]; D.objects.remove(bm); H.tip_obj.data = lm; H.tip_obj.visible_shadow = False; H.tip_light.data.shadow_soft_size = .10; B_ = house.Bag(); B_.cyl(np.eye(4), 'iron', (0, 0, .100), (0, 0, .122), .042, .036, 24); B_.cyl(np.eye(4), 'iron', (0, 0, -.120), (0, 0, -.102), .034, .040, 24); B_.cyl(np.eye(4), 'iron', (0, 0, .12), (0, 0, .25), .004, n=6); CAP = B_.flush('cap', H.mats, .002); G = dict(k=1.)
def pole(s, z, on, ext=1., wob=0.):
    """lamp at right-offset s and height z (when fully out); ext < 1 pulls the pole back along itself"""
    dz = (z+.24-FOOT[2])/LP+wob; ds = (s-FOOT[1])/LP; d = AX*-math.sqrt(1-dz*dz-ds*ds)+RT*ds+UP*dz; yaw = math.atan2(d[1], d[0])-ang0; a = Vector((math.cos(yaw+ang0+math.pi/2), math.sin(yaw+ang0+math.pi/2), 0)); R = Matrix.Rotation(-math.asin(dz), 3, a)@Matrix.Rotation(yaw, 3, 'Z')
    f = W(*FOOT)-d*(1-ext)*LP; o = H.foot_obj; o.rotation_mode = 'XYZ'; o.rotation_euler = R.to_euler(); o.location = f; p = f+d*LP-UP*.24; H.tip_obj.location = p; CAP.location = p; H.tip_obj.color = (on, 0, 0, 1); H.tip_light.location = p-UP*.02; H.tip_light.data.energy = 34*G['k']*on+1e-5; H.tip_light.hide_render = on < .003; return loc(p)
def mirror(cam, lamp): a = cam[0]+GR; b = lamp[0]+GR; return (lamp[1:]*a+np.array(cam[1:])*b)/(a+b)      # where on your glass the lamp is seen: (s, z)
def steer(cam, sg, zg, on, ext=1., wob=0.):            # put the mirror image at (sg, zg) on your glass
    x = np.array([sg, zg], float); H.halo.default_value = .66-.44*sm(PX[1], OUT, sg); H.mirror.default_value *= 1-sm(PX[1]+.03, OUT-.012, sg)      # once the lamp is fully behind the frame the glass is dark, no ember stays
    for _ in range(12): p = pole(x[0], x[1], on, ext); x += (np.array([sg, zg])-mirror(cam, p))*(cam[0]+p[0]+2*GR)/(cam[0]+GR)*.8
    return pole(x[0], x[1], on, ext, wob)

# ---------- light, sky, snow ----------
e.bloom(.26, .55, 1.3); GLARE = next(n for n in S.compositing_node_group.nodes if n.type == 'GLARE'); e.world((.010, .018, .040), .5); BG = D.worlds['w'].node_tree.nodes['Background']
def area(p, q, col, size): l = e.light('AREA', tuple(p), tuple(q), 0, col, size); l.visible_glossy = False; return l
SKY = area((0, 0, 16), (0, 0, 0), (.45, .62, 1), 14); MOON = area(W(6.5, -6, -1.0), W(-GR, .5, -8.2), (.46, .63, 1), 3.5); POOL = area(W(5.5, -6.5, -1.0), W(-GR, .45, -7.6), (.50, .66, 1), 2.2); POOL.data.spread = .8; LOW = area((0, 0, -3), (0, 0, 9), (.55, .70, 1), 2.5); NIGHT = np.array([.45, .62, 1.])
def night(sky=900, moon=260, pool=20, low=0., k=1., sheen=.02):
    H.mirror.default_value = 1.
    S.world = D.worlds['w']; S.cycles.denoising_input_passes = 'RGB'; GLARE.inputs['Strength'].default_value = .26; GLARE.inputs['Threshold'].default_value = 1.3; H.sheen.default_value = sheen      # a breath of sky light in every flake, so that the falling reads against the black galleries
    G['k'] = k; SKY.data.energy, MOON.data.energy, POOL.data.energy, LOW.data.energy = sky, moon, pool, low; SKY.data.color = NIGHT; MOON.data.color = (.46, .63, 1); BG.inputs[0].default_value = (.010, .018, .040, 1); BG.inputs[1].default_value = .5; colours(.30); card(0)
def _card():                                           # the morning sky as your glass sees it: only reflections meet it, the gallery behind me shines through
    m = D.materials.new('daycard'); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); em = N.new('ShaderNodeEmission'); t = N.new('ShaderNodeBsdfTransparent'); a = N.new('ShaderNodeAddShader'); L.new(em.outputs[0], a.inputs[0]); L.new(t.outputs[0], a.inputs[1]); L.new(a.outputs[0], N['Material Output'].inputs[0]); o = e.grid('daycard', np.array([[W(9.3, x, z) for z in (-10, -4.)] for x in (-7, 7)]), m); o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False
    g = N.new('ShaderNodeNewGeometry'); z = N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], z.inputs[0]); mr = N.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; mr.inputs[1].default_value = -8.9; mr.inputs[2].default_value = -6.0; L.new(z.outputs[2], mr.inputs[0]); mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(mr.outputs[0], mx.inputs[0]); L.new(mx.outputs[2], em.inputs[0])
    def f(k, low=(.5, .7, 1.), top=(.4, .6, 1.)): em.inputs[1].default_value = k; mx.inputs[6].default_value = (*low, 1); mx.inputs[7].default_value = (*top, 1); o.hide_render = k < 1e-4
    return f
card = _card()
def flat(name):                                        # a white body that takes light from both sides
    m = D.materials.new(name); m.use_nodes = True; N, L = m.node_tree.nodes, m.node_tree.links; N.remove(N['Principled BSDF']); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (.85, .88, .92, 1); t = N.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (.85, .88, .92, 1); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = .5; L.new(d.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); em = N.new('ShaderNodeEmission'); em.inputs[0].default_value = (.50, .66, 1, 1); em.inputs[1].default_value = 0; ad = N.new('ShaderNodeAddShader'); L.new(x.outputs[0], ad.inputs[0]); L.new(em.outputs[0], ad.inputs[1]); H.sheen = em.inputs[1]; L.new(ad.outputs[0], N['Material Output'].inputs[0]); return m
FLAKE = flat('flake')
NF_ = 52000; qs = np.random.default_rng(5); FP = qs.random((NF_, 3))*[24, 24, 52]; FV = qs.uniform(.42, .72, NF_); FR = np.exp(qs.normal(math.log(.0042), .38, NF_)); FA = qs.random((NF_, 4))*tau
FU = qs.random((NF_, 2))
def flakes(t, cam, grow=None, stop=None, near=.5):
    """flakes drift down through the whole well; each one is a short streak, as long as it falls while the shutter is open.  grow(t) = share of flakes already there (they come in softly), stop = (t0, t1) the last ones leave the sky"""
    P0, v, a = FP, FV, FA; r = FR if grow is None else FR*np.clip((grow-FU[:, 0])*7, 0, 1)
    def at(u): return np.stack([np.mod(P0[:, 0]+.10*u+.16*np.sin(u*.9+a[:, 0])+.05*np.sin(u*2.3+a[:, 1]), 24)-12, np.mod(P0[:, 1]+.05*u+.16*np.sin(u*.8+a[:, 2])+.05*np.sin(u*2.1+a[:, 3]), 24)-12, 12-np.mod(P0[:, 2]+v*u, 52)], 1)
    p, p2 = at(t), at(t+1/48.); r = r*np.clip((np.linalg.norm(p-cam, axis=1)-near)/(near*.5), 0, 1); R = np.hypot(p[:, 0], p[:, 1]); f = np.clip(-p[:, 2]/3., 0, 12); ok = (R < np.where(p[:, 2] > 2.6, 12., 11.2-5.4*(f/12.)**.85-.12)) & (np.linalg.norm(p2-p, axis=1) < .2) & (r > 2e-4)
    if stop: ok &= t-(-5.-p[:, 2])/v < stop[0]+(stop[1]-stop[0])*FU[:, 0]**.6
    p, d, r = p[ok], (p2-p)[ok], r[ok]; k = np.array([-.5, -.25, 0, .25, .5]); L = np.linalg.norm(d, axis=1); u = d/(L[:, None]+1e-9); E = p[:, None]+u[:, None]*k[None, :, None]*(L+1.7*r)[:, None, None]; e.curves('snowfall', E, r[:, None]*np.array([.45, .9, 1., .9, .45]), np.zeros(3), FLAKE)
# the first second belongs to the take of segment D: its star trails, first flakes and night sky, same seeds, same clock (copied from pd_take.py)
def T_D(t): return t-147.2
rad_ = math.radians; ELEV = 56.; F_, E1, E2, POL = -AX, RT, None, None; POL = F_*math.cos(rad_(ELEV))+UP*math.sin(rad_(ELEV)); E2 = -F_*math.sin(rad_(ELEV))+UP*math.cos(rad_(ELEV))
RS = np.random.default_rng(31); NS = 430; _u = (np.arange(NS)+RS.uniform(.15, .85, NS))/NS; RHO = np.radians(1.1+77*_u**.72); AN = RS.uniform(0, tau, NS); MAG = RS.random(NS); BR = .10+1.5*MAG**4.5; GO = RS.random(NS) < .15; WARM = RS.random(NS); LINE = e.line_mat('trail')
def trails(t, cam, b):
    if b < .004: return
    t = T_D(t); u = np.linspace(0, 1, 129)[None]; Ln = .004+1.22*ipd(t, [18.2, 19.6, 21.4, 23.], [0, .16, .66, 1.05]); a = AN[:, None]+.02*(t-18)+Ln*u; rh = RHO[:, None]; d = np.cos(rh)[..., None]*POL+np.sin(rh)[..., None]*(np.cos(a)[..., None]*E1+np.sin(a)[..., None]*E2); el = d[..., 2]; head = .30+.70*u**1.5+.9*np.exp(-(1-u)*Ln*np.sin(rh)/.004)
    c = np.where(GO[:, None], np.array([1., .50, .15])*1.5, np.array([.66, .78, 1.])*(1-WARM[:, None]*.5)+np.array([.95, .90, .84])*WARM[:, None]*.5)[:, None]*(BR[:, None]*head*b*e.smooth(.015, .20, el)*1.25)[..., None]; e.rows('trail', cam+80*d, np.broadcast_to((.030+.034*MAG[:, None]**3)*(.75+.25*u), a.shape), c, el > .012, LINE, 9)
def ipd(t, ks, vs):                                    # the interpolation of segment D
    ks = np.asarray(ks, float); vs = np.asarray(vs, float); h = np.diff(ks); d = np.diff(vs)/h; m = np.concatenate([[d[0]], np.where(d[:-1]*d[1:] > 0, 2*d[:-1]*d[1:]/(d[:-1]+d[1:]+1e-12), 0), [d[-1]]]); t = min(max(t, ks[0]), ks[-1]); i = min(np.searchsorted(ks, t, 'right')-1, len(h)-1); x = (t-ks[i])/h[i]
    return float(vs[i]*(1+2*x)*(1-x)**2+m[i]*h[i]*x*(1-x)**2+vs[i+1]*x*x*(3-2*x)+m[i+1]*h[i]*x*x*(x-1))
def basis(n, r): a = r.normal(0, 1, (n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(a, r.normal(0, 1, (n, 3))); b /= np.linalg.norm(b, axis=1)[:, None]; return a, b, np.cross(a, b), r.uniform(.8, 3., n), r.uniform(-7, 7, n), r.uniform(.05, .5, n)
def _set(seed, n, times): q = np.random.default_rng(seed); return q.random((n, 3)), basis(n, q), times(q), q.uniform(.007, .019, n)
FIRST = [_set(8, 150, lambda q: 19.9+3.*np.sort(q.random(150))**.75), _set(12, 190, lambda q: 22.75+2.3*np.sort(q.random(190)))]      # the flakes of segment D, then more of them
def first_flakes(t, p0):                               # out of the middle of the sky, straight at us
    t = T_D(t); rot = np.stack([E1, F_, UP], 1)        # their curl axes are drawn in the axes of segment D
    for FD, FB, FT, FS in FIRST:
        q = (t > FT) & (t-FT < 6)
        if not q.any(): continue
        r = 1.5*np.sqrt(FD[q, 0]); an = FD[q, 1]*tau; g = t-FT[q]; dep = 7.5-(2.0+1.6*FD[q, 2])*g; X = r*np.cos(an)+.16*np.sin(g*1.7+an*3); Y = r*np.sin(an)+.12*np.cos(g*1.4+an*5)-.10*g; p = p0+dep[:, None]*POL+X[:, None]*E1+Y[:, None]*E2; s_ = e.smooth(0, .5, g)*e.smooth(.5, 1.1, dep); o = s_ > .03
        if not o.any(): continue
        a, b, c, tn, w, h = (x[q][o]*(.35 if i == 4 else 1) for i, x in enumerate(FB)); a, b, c = a@rot.T, b@rot.T, c@rot.T; k = np.linspace(-.5, .5, 7)[None, :, None]; th = k*tn[:, None, None]+(w*g[o])[:, None, None]; z = (FS[q]*s_)[o]; E = p[o][:, None]+z[:, None, None]*(b[:, None]*np.cos(th)+c[:, None]*np.sin(th)+a[:, None]*k*h[:, None, None])-2.*POL*k*.012
        e.curves('chip', E, (z*.42)[:, None]*np.sqrt(1.04-(np.linspace(-1, 1, 7))**2)[None], np.broadcast_to(e.ASH*.85, E.shape), LINE)
def _night_sky():                                      # the sky of segment D, turned so that its south is your roof; m drifts it to the sky of the house
    w = D.worlds.new('skyD'); w.use_nodes = True; N, L = w.node_tree.nodes, w.node_tree.links; g = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, -math.atan2(-F_[0], F_[1])); L.new(g.outputs['Generated'], mp.inputs[0]); s = N.new('ShaderNodeSeparateXYZ'); L.new(mp.outputs[0], s.inputs[0]); r = N.new('ShaderNodeValToRGB'); c = r.color_ramp; c.interpolation = 'EASE'; c.elements[0].position = 0; c.elements[0].color = (.0046, .0072, .0148, 1); c.elements[1].position = .75; c.elements[1].color = (.0012, .0018, .0044, 1); c.elements.new(.12).color = (.0030, .0048, .0105, 1); L.new(s.outputs[2], r.inputs[0])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.7; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], n.inputs[0]); q = N.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position = .46; q.color_ramp.elements[0].color = (0, 0, 0, 1); q.color_ramp.elements[1].position = .80; q.color_ramp.elements[1].color = (.011, .013, .024, 1); L.new(n.outputs[0], q.inputs[0]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'ADD'; x.inputs[0].default_value = 1; L.new(r.outputs[0], x.inputs[6]); L.new(q.outputs[0], x.inputs[7])
    y = N.new('ShaderNodeMix'); y.data_type = 'RGBA'; L.new(x.outputs[2], y.inputs[6]); y.inputs[7].default_value = (.005, .009, .020, 1); L.new(y.outputs[2], N['Background'].inputs[0]); return y.inputs[0]
DRIFT = _night_sky()

# ---------- the shots ----------
def look(cam, az, el, lens, f, focus, exp): c = math.cos(math.radians(el)); d = -AX*c*math.cos(math.radians(az))+RT*c*math.sin(math.radians(az))+UP*math.sin(math.radians(el)); return dict(p=W(*cam), d=d, lens=lens, f=f, focus=focus, exp=exp)
def cam1(t):                                           # rest on the stars for a second, as segment D left us, then down past the eaves into the well
    up = ipd(T_D(t), [17.8, 18.7, 20.3, 21.8, 23], [0, .07, .56, .95, 1.]); el = -.16+(ELEV+.16)*up if t < 170.9 else ip(t, [170.9, 172.1, 173.3, 174.5, 175.9], [ELEV, 47, 28.5, 10, -1.5]); w = sm(171.3, 173.8, t)
    return look((ip(t, [170.8, 174.9, 176.3], [1.0, 7.4, 7.7]), ip(t, [170.8, 176.3], [-.9, .3]), ip(t, [170.8, 172.1, 173.3, 174.5, 175.9], [1.4, .4, -2.7, -5.7, -7.1])), 0, el, 30-8*up if t < 170.9 else ip(t, [170.9, 176.2], [22, 40]), 1.1+.2*w, 1/((1-w)/80+w/15), .25+.8*sm(171.2, 174.6, t))
def s_sink(t):
    c = cam1(t); w = sm(171.0, 173.2, t); night(pool=30, sheen=.055*sm(171, 174, t), low=260*sm(170.6, 171.6, t)*(1-sm(172.6, 174.8, t))); S.world = D.worlds['skyD']; DRIFT.default_value = w; S.cycles.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; GLARE.inputs['Strength'].default_value = .28; GLARE.inputs['Threshold'].default_value = 1.4
    pole(.4, -7.7, 0., .0); flakes(t, c['p'], ip(t, [170.2, 173.8], [0, 1.15])) if t > 170.2 else None; trails(t, c['p'], 1-sm(171.6, 174.0, t)); first_flakes(t, cam1(170.)['p']); return c
CAM = (10.40, 1.05, -7.30); ZG = -7.50; IN, OUT = .72, 1.42      # locked across the well.  IN / OUT: the light stands in the middle of your wide pane / behind the frame
def blink(t, *T): return float(np.prod([1-sm(x, x+.07, t)*(1-sm(x+.24, x+.36, t)) for x in T]))
def across(exp=.9, focus=25.): return look(CAM, .36, -1.04, 160, 2.8, focus, exp)
def breath(t): return .0004*math.sin(t*1.7)+.0002*math.sin(t*2.9+1)
def s_believe(t):                                      # it lights up - it blinks when I blink - it goes when I go - only mine is left
    night(); on = sm(176.94, 177.02, t)*(1+.18*math.exp(-max(0, t-177.02)*7))*blink(t, 178.16, 179.10); ext = ip(t, [178.25, 179.35], [.565, 1]); sg = ip(t, [179.95, 181.41, 182.9], [IN, PX[1], OUT]); steer(CAM, sg, ZG, on, ext, .0010*math.sin((t-179.35)*5.2)*math.exp(-abs(t-179.35)*1.1)*sm(178.9, 179.6, t)+breath(t))
    c = across(focus=1/ip(t, [183.7, 185.9], [1/25., 1/8.])); flakes(t, c['p'], near=2.); return c
def s_alone(t):
    night(1750, 260, 8, k=7., sheen=.06); steer(CAM, OUT, ZG, 1.35, 1., breath(t)); z = ip(t, [186, 193.5], [-.5, .5]); p = W(-6.2, -5.0, z); q = W(1.9, .7, -9.4); d = q-p; c = dict(p=p, d=d/np.linalg.norm(d), lens=32, f=1.8, focus=float(np.linalg.norm(H.tip_obj.location-Vector(p))), exp=.75); flakes(t, c['p']); return c
def s_again(t):
    d = sm(211.6, 217.3, t); w = sm(213.4, 217.3, t); night(900*(1+110*d**2.), 260*(1+13*d**2), 20*(1-d), sheen=.02*(1-d)); SKY.data.color = NIGHT*(1-d)+(np.array([.66, .80, 1.])*(1-w)+np.array([.86, .87, .95])*w)*d; MOON.data.color = np.array([.46, .63, 1.])*(1-d)+np.array([1., .93, .88])*d; colours(.30+.07*d); BG.inputs[1].default_value = .5+6*d; card(3.6*d**2.3, np.array([.50, .68, 1.])*(1-w)+np.array([1., .70, .52])*w, np.array([.34, .54, 1.])*(1-w)+np.array([.56, .68, .92])*w); H.mirror.default_value = 1+(1.9/MIRROR-1)*sm(.12, .9, d); steer(CAM, ip(t, [209.5, 211.5], [OUT, IN]), ZG, 1., 1., breath(t))
    c = across(.9-2.62*d); flakes(t, c['p'], None, (198, 210.5), 2.); return c
SHOTS = [(4080, s_sink), (4225, s_believe), (4488, s_alone), (4615, None), (5016, s_again), (5208, None)]
def put(cam, c): q = Vector(c['d']).to_track_quat('-Z', 'Y'); cam.location = c['p']; cam.rotation_mode = 'QUATERNION'; cam.rotation_quaternion = q; cam.data.lens = c['lens']; cam.data.dof.focus_distance = c['focus']; cam.data.dof.aperture_fstop = c['f']
camo = common.camera((0, -3, 1), (0, 0, 0)); camo.data.clip_start = .02; camo.data.clip_end = 1000; KEEP = set(D.objects)
if __name__ == '__main__':
    frames = [int(x) for x in A.list.split(',')] if A.list else range(A.f0, A.f1, A.step); os.makedirs(A.out, exist_ok=True)
    for fr in frames:
        out = os.path.join(A.out, '%04d.png' % fr)
        if os.path.exists(out): continue
        t = fr/24.; t0 = time.time()
        try:
            fn = [x for x in SHOTS if x[0] <= fr][-1][1]
            if fn is None: continue
            for o in list(D.objects):
                if o not in KEEP: D.objects.remove(o)
            for b in (D.hair_curves, D.meshes, D.actions):
                for x in list(b):
                    if not x.users: b.remove(x)
            camo.animation_data_clear(); c = fn(t); mb = fn is s_sink; S.render.use_motion_blur = mb; S.frame_set(fr)
            if mb:                                     # real camera blur while the eye sinks
                for k in (-1, 0, 1): put(camo, cam1(t+k/24.)); camo.keyframe_insert('location', frame=fr+k); camo.keyframe_insert('rotation_quaternion', frame=fr+k)
                S.frame_set(fr)
            put(camo, c); S.view_settings.exposure = c['exp']; t1 = time.time(); S.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', fr, fn.__name__, 'build', round(t1-t0, 1), 'render', round(time.time()-t1, 1), flush=True)
        except Exception: print('ERROR', fr, traceback.format_exc()[-700:].replace('\n', ' | '), flush=True)
