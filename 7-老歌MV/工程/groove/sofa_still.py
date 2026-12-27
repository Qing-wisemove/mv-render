# -*- coding: utf-8 -*-
"""Same room, same camera: --look past (gold, flowing) / now (worn white, broken) / sweep (the border crossing the sofa)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, numpy as np
bpy.ops.wm.read_factory_settings(use_empty=True); import common, eng as e; from eng import GOLD, HOT, ASH
A, S = e.start(); ml, mv, ms = e.line_mat(), e.vinyl('vinyl', .20), e.vinyl('body', .34, .006)
def now_amount(P):                                    # 0 = past, 1 = now
    if A.look == 'past': return np.zeros(P.shape[:-1])
    if A.look == 'now': return np.ones(P.shape[:-1])
    x = P[..., 0]+.35*(P[..., 2]-.4)+.05*(e.noise(P, 5.)-.5); return e.smooth(.05, -.05, x)   # left already today, right still then
def style(P, lev, bright=1.):
    n = now_amount(P); L = np.broadcast_to(np.asarray(lev)[:, None], P.shape[:-1]); _, r, th = e.gval(P); s = th*r
    # gold light runs along each groove; every line has its own phase
    ph = np.mod(L*.6180339, 1.); run = .5+.5*np.sin(s*2.1+ph*math.tau); run = run**7*1.5; loud = np.abs(e.wig(s*900.+L*1379.))
    g = (.55+2.6*run+.5*loud)[..., None]*(GOLD*(1-run[..., None]*.6)+HOT*run[..., None]*.6)
    d = np.stack([s*1.0, L*.37, P[..., 2]*1.5], -1); brk = e.noise(d, 5.)*.55+e.noise(d, 17.)*.45; mine, yours = (np.exp(-(((P[..., 0]-sx*.30)/.27)**2+((P[..., 1]+.04)/.30)**2+((P[..., 2]-.44)/.20)**2)**1.5) for sx in (-1, 1)); wear = .52+.10*e.noise(P, 2.2)-.17*mine+.6*yours
    pool = sum(np.exp(-((P[..., 0]-sx*.30)/.30)**2-((P[..., 1]+.05)/.36)**2-((P[..., 2]-.46)/.22)**2) for sx in (-1, 1)); g = g*(.24+1.9*pool)[..., None]
    a = (.34+.95*e.noise(d, 9.)**2+.10*pool+.75*yours)[..., None]*ASH
    c = (g*(1-n[..., None])+a*n[..., None])*bright; edge = np.exp(-((n-.5)/.22)**2)*(A.look == 'sweep'); c = c+edge[..., None]*np.array([2.4, 2.6, 3.])
    keep = (n < .5) | (brk < wear); w = (1-n)*(.75+.5*run)+n*(.55+.5*e.noise(d, 3.)); return w, c, keep
P = 0
for V, F in e.sofa():
    e.add_mesh('sofa', V, F, ms); E, lev, N = e.cut(V, F, .0125); E = E+N[:, None]*.0004; w, c, k = style(E, lev); k = k.all(1); e.curves('sofa_l', E[k], .00115*w[k], c[k], ml); P += k.sum()
print('SEGS', P)
def h(X, Y, i, r, th):                                # behind the sofa the disc rises into the relief of the voice
    a = e.smooth(5.6, 3.6, r)*e.smooth(.3, 1.6, r); u = X*26+i*7.3; m = e.env(u+600)*.75+.35*e.env(u*2.3+90); return a*m*.62*(.35+.65*e.smooth(.2, 2.2, np.abs(X)))
def fl(P, lev):
    w, c, k = style(P, lev, .55); y = P[..., 1]; f = np.exp(-np.clip(-.6-y, 0, 9)*.55); near = np.exp(-((P[..., 0]/1.3)**2+((y-.1)/1.1)**2)); q = (.24+1.5*near)*f+.42*(y > 1.5)*np.exp(-np.clip(y-1.5, 0, 9)*.28); return w*(1+.3*(y > 1.5)), c*q[..., None], k
e.disc(h, .8, 5.6, .042, -1.25, 1.25, mv, ml, fl, step=.014, rad=.0021)
e.disc(lambda X, Y, i, r, th: X*0, 5.6, 10.6, .0165, -.42, .42, mv, ml, fl, step=.012, rad=.0010)
# dust on your seat, snow in the air
n0 = 900; q = e.rng.uniform((-2.6, -2.6, .02), (2.6, 2.4, 2.1), (n0, 3)); am = now_amount(q); q = q[am > .5]; n = len(q)
if n:
    k = 7; t = np.linspace(-1, 1, k)[None, :, None]; ax = e.rng.normal(0, 1, (n, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; bx = np.cross(ax, [.3, .5, .81]); bx /= np.linalg.norm(bx, axis=1)[:, None]; l = e.rng.uniform(.003, .010, n)[:, None, None]; cv = e.rng.uniform(.2, 1.1, n)[:, None, None]
    e.curves('snow', q[:, None]+l*(ax[:, None]*t+bx[:, None]*cv*t*t), np.broadcast_to(e.rng.uniform(.0006, .0014, n)[:, None], (n, k)), np.broadcast_to(ASH*1.1, (n, k, 3)), ml)
past = A.look != 'now'
la = e.light('AREA', (-3.2, 1.6, 3.2), (0, 0, .4), 110 if A.look != 'past' else 26, (.55, .70, 1), 1.2)
lb = e.light('AREA', (3.0, 1.9, 2.4), (0, 0, .5), 34 if past else 12, (1, .55, .22) if past else (.6, .74, 1), 1.6)
la.visible_glossy = lb.visible_glossy = False
if A.look == 'now':                  # the shavings have settled in your hollow, nobody has sat there since
    m = 5200; rr = np.sqrt(e.rng.random(m))*.21; a = e.rng.uniform(0, math.tau, m); x = .30+rr*np.cos(a)*1.05; y = -.03+rr*np.sin(a)*1.1; z = .462-.098*np.exp(-(((x-.30)/.175)**2+((y+.03)/.20)**2)**1.25)+.030*(1-(rr/.21)**2)*e.rng.random(m)+.004
    sz = e.rng.uniform(.0025, .0065, m); e.curls('dust', np.stack([x, y, z], 1), sz, ASH*e.rng.uniform(.5, 1.9, m)[:, None], sz*.17, ml, 7)
e.world((.010, .013, .022), .35)
cam = common.camera((0, -3.05, 1.95), (0, .10, .50), 37, 5.6, (0, -.1, .45)); e.bloom(.30, .55, 1.2); S.cycles.max_bounces = 4; e.shoot(S, A)
