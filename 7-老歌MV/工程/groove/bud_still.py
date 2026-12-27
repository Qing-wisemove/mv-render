# -*- coding: utf-8 -*-
"""Shot 5: the grooves of the record stand up ring by ring and close into a bud that covers the moon."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
e.C[:] = 0; A, S = e.start(); ml, mv, mp = e.line_mat(), e.vinyl('vinyl', .18), e.vinyl('petal', .30, .008); r = e.rng
def light_on(L, s, f=2.1): run = (.5+.5*np.sin(s*f+np.mod(L*.6180339, 1)*math.tau))**5; return run
# petals: every petal is a strip of rings bent upward; inner ones closed, outer ones opening
def petal(phi, R0, Ln, wmax, o, i, nl=129, n=47):
    """o: 0 closed .. 1 open. The spine leaves the flat disc, climbs, then folds in (closed) or rolls out (open)."""
    v = np.linspace(0, 1, nl); al = np.interp(v, [0, .16, .42, .75, 1], np.radians([72, 30+22*o, 8+34*o, -26+66*o, -58+150*o])); ds = Ln/(nl-1); rs = R0+np.concatenate([[0], np.cumsum(np.sin(al[1:])*ds)]); zs = np.concatenate([[0], np.cumsum(np.cos(al[1:])*ds)])
    w = wmax*(.42+.58*e.smooth(0, .5, v))*np.sqrt(np.clip(1-(v*.9985)**3.6, 0, 1)); u = np.linspace(-1, 1, n); rc = (.42+.55*o)*wmax+.35*np.maximum(rs, .1); U = np.broadcast_to(u, (nl, n)); an = U*(w/rc)[:, None]; x = rc[:, None]*np.sin(an); dn = rc[:, None]*(1-np.cos(an)); arch = .10*wmax*U**2*np.sin(v*np.pi)[:, None]
    rr = rs[:, None]-dn; nx = np.array([math.sin(phi), -math.cos(phi)]); tx = np.array([math.cos(phi), math.sin(phi)]); L = np.broadcast_to(np.arange(n)+i*17, U.shape); s = np.broadcast_to((v*Ln)[:, None], U.shape); gap = (2*w/(n-1))[:, None]
    wg = e.wig(s*520+L*911.+4000)*.42*gap*np.clip(1-np.abs(U)**12, 0, 1); Q = lambda q, zz, xx: np.stack([nx[0]*q+tx[0]*xx, nx[1]*q+tx[1]*xx, zz], -1); e.grid('petal', Q(rr-.006, zs[:, None]-arch, x), mp); P = Q(rr, zs[:, None]-arch, x+wg)
    run = light_on(L, s, 2.2); vv = v[:, None]; root = np.exp(-vv/.20); g = (.13+1.5*run+1.5*root+.55*vv**4)[..., None]*(GOLD+(HOT-GOLD)*np.clip(run+root*.5, 0, 1)[..., None])*((.22+1.0*np.clip(1-U**2, 0, 1)**1.4)*(.62+.38*e.smooth(.25, .95, vv)+.5*root))[..., None]; g = g+(np.abs(U) > .999)[..., None]*HOT*1.0
    T = lambda a: np.swapaxes(a, 0, 1); rad = .0030*(.65+.7*run)*np.clip(gap/.016, .35, 1); ok = np.ones((n, nl), bool); e.rows('pl', T(P), T(rad), T(g), ok, ml); B = P-np.array([nx[0], nx[1], 0])*.013; e.rows('pb', T(B), T(rad), T(g)*.55+GOLD*.06, ok, ml)
N = 30
for i in range(N): k = i/(N-1); petal(i*2.39996+.5, .03+.46*k**1.1, 3.05-.80*k**1.5, .58+.20*math.sin(k*3), max(0, (k-.25)/.75)**1.3*.92, i)
# the rest of the disc, still flat, swelling where it is about to rise
def h(X, Y, i, rr, th): return .20*np.exp(-((rr-1.55)/.55)**2)*(.55+.45*np.sin(th*7+1.2+rr*1.3))+.10*e.env(i*3.1+th*40)*e.smooth(9, 3, rr)*e.smooth(1.6, 3, rr)
def st(P, lev):
    L = np.broadcast_to(np.asarray(lev)[:, None], P.shape[:-1]); _, rr, th = e.gval(P); run = light_on(L, th*rr, 1.3); g = (.20+1.9*run)[..., None]*(GOLD+(HOT-GOLD)*run[..., None])*(.25+.95*np.exp(-np.clip(rr-1.5, 0, 99)/2.2))[..., None]; return .8+.4*run, g, np.ones(P.shape[:-1], bool)
e.disc(h, 1.0, 11., .046, -math.pi, math.pi, mv, ml, st, step=.026, rad=.0030, ws=420.)
# the moon is a record too: engraved, pale, half hidden behind the bud
M0 = np.array([.25, 9.5, 4.25]); RM = 2.75; me = bpy.data.materials.new('moon'); me.use_nodes = True; b = me.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (.60, .72, 1, 1); b.inputs['Emission Strength'].default_value = .07
R, T = np.meshgrid(np.linspace(.01, RM, 40), np.linspace(0, math.tau, 200), indexing='ij'); e.grid('moon', np.stack([M0[0]+R*np.cos(T), M0[1]+0*R, M0[2]+R*np.sin(T)], -1), me)
R, T = np.meshgrid(np.arange(.12, RM, .052), np.linspace(0, math.tau, 1201), indexing='ij'); L = np.round(R/.052); q = R+e.wig(T*R*330+L*700)*.014; P = np.stack([M0[0]+q*np.cos(T), M0[1]-.05+0*R, M0[2]+q*np.sin(T)], -1); mar = e.noise(P, .9)*.5+e.noise(P, 2.3)*.3+e.noise(P, 6.)*.2; c = (.22+1.15*e.smooth(.34, .66, mar))[..., None]*np.array([.72, .82, 1.]); e.rows('ml', P, .0085*(.6+.6*e.smooth(.36, .62, mar)), c, np.ones(R.shape, bool), ml)
# snow drawn up around it
n = 1500; a = r.uniform(0, math.tau, n); rr = r.uniform(.9, 5, n); p = np.stack([rr*np.sin(a), -rr*np.cos(a), r.uniform(.1, 5, n)], 1); f = r.random(n)[:, None] < .35; p = p[p[:, 1] > -4.2]; n = len(p); f = f[:n]; sz = r.uniform(.004, .011, n); e.curls('snow', p, sz, np.where(f, GOLD*2.6, ASH*1.1), sz*.2, ml, 7, (.8, 3.))
e.light('AREA', (1.2, 7, 5.2), (0, 0, 1.3), 420, (.58, .72, 1), 3).visible_glossy = False; e.light('POINT', (0, 0, .55), (0, 0, 0), 60, (1, .52, .18), .2).visible_glossy = False; e.light('AREA', (-4, -4, 3), (0, 0, 1), 40, (1, .62, .30), 2).visible_glossy = False
e.world((.008, .011, .022), .5); cam = common.camera((-.35, -6.3, 1.15), (.12, 0, 1.72), 33, 5.6, (0, -.9, 1.3)); e.bloom(.32, .6, 1.2); S.cycles.max_bounces = 5; e.shoot(S, A, .3)
