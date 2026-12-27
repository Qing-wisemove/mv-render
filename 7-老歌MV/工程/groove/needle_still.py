# -*- coding: utf-8 -*-
"""Shot 8: inside the groove. Gold voice ahead, the diamond shaves it, what is left behind is white, the shavings are the snow."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
A, S = e.start(); ml, mv = e.line_mat(), e.vinyl('wall', .42, .004); mv.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .10; W = np.load(os.path.join(e.HERE, 'wave.npz')); r = e.rng
def wv(k, y, s): i = np.mod(y*s, 5998); a = i.astype(int); f = i-a; return W[k][a]*(1-f)+W[k][a+1]*f
Y = np.concatenate([np.arange(-5, 3, .011), np.arange(3, 12, .022), np.arange(12, 46, .06)]); V = np.linspace(0, 1, 74)
def wall(sd):
    y, v = np.meshgrid(Y, V); z = 2.7*v**1.05; k = 'v' if sd < 0 else 'o'; jag = (e.noise(np.stack([y*1.2, z*2.2, y*0+sd], -1), 1.)-.5)*.55+(e.noise(np.stack([y*0, z*14, y*0+sd], -1), 1.)-.5)*.35; ahead = e.smooth(-.12, .12, y+jag*np.clip(np.abs(z-.62)*1.6, .12, 1)); amp = .02+.98*ahead
    d = .34*wv(k+'lo', y+7, 150)+.15*wv(k+'mid', y+7, 150)*(.4+.6*v)+.035*wv(k+'hi', y+7, 150); d = d*amp*e.smooth(-.05, .30, v)
    far = .55*np.sin(y*.16+.4)*e.smooth(2, 16, y)                    # the canyon bends away
    x = sd*(.10+z*.86+.22*z**2*.35)+d+far; P = np.stack([x, y, z], -1); rough = (1-ahead)*(e.noise(P*[1, 1, 3], 4.)-.5)*.010; P[..., 0] += rough
    e.grid('w', P-np.stack([-np.ones(P.shape[:2])*sd*.010, y*0, y*0], -1), mv)
    L = np.broadcast_to(np.arange(len(V))[:, None], y.shape); q = np.stack([y*.8, L*.37, y*0+sd], -1); run = (.5+.5*np.sin(y*1.7+L*2.399))**6; loud = np.abs(wv(k+'mid', y+7, 150))
    hot = np.exp(-np.clip(y-.05, 0, 9)/.30)*np.exp(-((z-.62)/.42)**2)*ahead; fog = np.exp(-np.clip(y, 0, 99)*.045)
    g = ((.34+2.3*run+.6*loud)*fog)[..., None]*(GOLD+(HOT-GOLD)*run[..., None])+hot[..., None]*np.array([4.2, 2.4, .9])
    a = (.10+.62*e.noise(q, 6.)**2)[..., None]*ASH; c = g*ahead[..., None]+a*(1-ahead[..., None]); keep = (ahead > .5) | (e.noise(q, 4.)*.5+e.noise(q, 15.)*.5 < .52)
    e.rows('wl', P, (.0042*(.8+.5*run)*ahead+.0036*(1-ahead))*(1+.035*np.clip(y, 0, 40)), c, keep, ml)
wall(-1); wall(1)
# the stylus: a polished line-contact diamond on a tapered cantilever, the only solid thing in this world
n, m = 160, 220; a = np.linspace(0, math.tau, n); t = np.linspace(0, 1, m)**1.6; z = .13+t*4.2; rr = .17*np.sqrt(np.clip(1-(1-np.clip((z-.13)/.17, 0, 1))**2, 0, 1))+np.clip(z-.22, 0, .6)*.80+np.clip(z-.82, 0, 9)*.20
AA, RR = np.meshgrid(a, rr); ZZ = np.broadcast_to(z[:, None], AA.shape); sh = .42+.38*e.smooth(.5, 2.0, ZZ); P = np.stack([RR*np.cos(AA), .02+RR*np.sin(AA)*sh, ZZ], -1)
g = bpy.data.materials.new('diamond'); g.use_nodes = True; b = g.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.60, .62, .66, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .20; needle = e.grid('stylus', P, g)
# shavings: born gold at the two contacts, cooling to white while they fly to us
cam0 = np.array([-.55, -4.6, 1.75]); n = 15000; age = r.random(n)**1.25; sd = r.choice([-1, 1], n); z0 = r.uniform(.30, .95, n); p0 = np.stack([sd*(.10+z0*.80), np.full(n, -.04), z0], 1)
v = np.stack([-sd*r.uniform(-.3, .8, n)+r.normal(0, .22, n), -r.uniform(1.6, 5.6, n), r.uniform(.2, 2.3, n)], 1); p = p0+v*age[:, None]+np.stack([age*0, age*0, -.8*age**2], 1)+np.stack([np.sin(age*7+z0*9)*.16*age, age*0, np.cos(age*6+z0*7)*.12*age], 1)
f = np.exp(-age/.13)[:, None]; col = f*np.array([5., 2.5, .75])+(1-f)*ASH*r.uniform(.4, 1.5, n)[:, None]; sz = r.uniform(.0035, .011, n)*(1+1.0*f[:, 0]); dc = np.linalg.norm(p-cam0, axis=1); q = (dc > .8) & (p[:, 2] > .05) & (np.abs(p[:, 0]) < .12+np.clip(p[:, 2], 0, 9)*.95)
e.curls('chip', p[q], sz[q], col[q], (sz*.20)[q], ml, 7, (.8, 3.))
# long ribbons still attached to the edge
n = 46; k = 90; t = np.linspace(0, 1, k); L = []
for i in range(n):
    s = 1 if i % 2 else -1; z0 = r.uniform(.32, 1.0); l = r.uniform(.25, .9); w = r.uniform(9, 20); R = r.uniform(.02, .055)*t**.6; L.append(np.stack([s*(.10+z0*.80)-s*t*l*.35+R*np.cos(t*w), -.03-t*l*.8+R*.4*np.sin(t*w), z0+t*l*r.uniform(.2, .75)+R*np.sin(t*w)], 1))
c = np.exp(-t/.45)[None, :, None]*np.array([4.5, 2.4, .8])+ASH*.4; e.curves('rib', np.array(L), np.broadcast_to(.0032*(1-.6*t), (n, k)), np.broadcast_to(c, (n, k, 3)), ml)
for s in (-1, 1): e.light('POINT', (s*.46, -.16, .60), (0, 0, 0), 5, (1, .56, .2), .05).visible_glossy = False
e.light('AREA', (0, 9, 6.5), (0, 0, 1.5), 300, (1, .60, .25), 2.5).visible_glossy = False; e.light('AREA', (-2.5, -4.5, 5), (0, 0, 1), 90, (.55, .70, 1), 2).visible_glossy = False
only = bpy.data.collections.new('needle_only'); only.objects.link(needle)      # these lights touch nothing but the stylus
for s in (-1, 1): e.light('AREA', (s*3.0, -.6, 3.2), (0, 0, 1.6), 150 if s > 0 else 120, (1, .66, .34) if s > 0 else (.60, .74, 1), .8).light_linking.receiver_collection = only
e.world((.010, .012, .020), .5); cam = common.camera(tuple(cam0), (.12, 1.2, 1.12), 30, 3.2, (0, -.1, .8)); e.bloom(.28, .55, 1.4); S.cycles.max_bounces = 8; e.shoot(S, A, .25)
