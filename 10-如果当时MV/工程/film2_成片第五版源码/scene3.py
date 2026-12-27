"""scene3.py : hand-drawn people in the empty sets of dump.py, all on one sheet of paper"""
import sys, numpy as np, cv2; sys.path.insert(0, 'film2'); import splash as Sp, folk as F; from brush import *
THR = .028
NIGHT, GOLD = (.925, .925, .905), (.930, .865, .735)
def setting(name, night, seed=2, clear=()):
    z = np.load(f'st/{name}.npz'); H, W = z['bg_z'].shape; nz = Sp.N(H, W, seed); D, bg, fm = Sp.world(z, nz, night); f1, f2 = nz.n(22, o=3)-.5, nz.n(22, o=3)-.5; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); wr = lambda a, k=13: cv2.remap(a, xx+f1*k, yy+f2*k, cv2.INTER_LINEAR); c = np.clip(bg, .02, 1); c = c/np.maximum(c.max(-1, keepdims=True), .3); ab = -np.log(np.clip(c, .06, 1))*fm[..., None]*1.2; ab = np.stack([wr(ab[..., i]) for i in range(3)], -1); m2 = wr(fm); far = np.stack([Sp.G(ab[..., i], 15) for i in range(3)], -1)*Sp.sm(.40, .62, nz.n(40, o=4))[..., None]; A = D*1.1*(1-.85*m2); pig = ab*(.70+.55*nz.n(60, o=4))[..., None]+far*.5
    for x, y, rx, ry, k in clear: A = A*(1-k*np.exp(-(((xx-x)/rx)**2+((yy-y)/ry)**2)**1.3))
    up = lambda a: cv2.resize(a.astype(np.float32), (W*2, H*2), interpolation=cv2.INTER_CUBIC); return z, up(np.clip(A, 0, 9)), np.maximum(up(pig), 0)
def box(z, nm):
    a = z['p_'+nm+'_a'][..., 0] > 0; y, x = np.where(a); return x.min(), x.max(), y.min(), y.max()
def show(name, S, paper, A, pig, front=None):
    """front: pigment that passes before the people"""
    m = (S.D > THR).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))); cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); m[:] = 0; cv2.drawContours(m, [c for c in cs if cv2.contourArea(c) > 900], -1, 1, -1); hold = G(m, 2.2)
    if front is not None: S.D = S.D*(1-front); S.P = S.P*(1-front)[..., None]; hold = hold*(1-front)
    A = A*(1-.95*hold); pig = pig*(1-.985*hold)[..., None]; cv2.imwrite(name, S.image(paper, A, pig)[..., ::-1], [1, 93])
if __name__ == '__main__':
    w = sys.argv[1]; S = Sheet(1280, 720, 4)
    if w == 'stage':
        z, A, pig = setting('stage', True, clear=((470, 420, 190, 330, .60), (1150, 300, 160, 420, .75), (30, 300, 60, 400, .7))); pig = pig*0; A = A*1.55; h = 72; S.pour([(210, 672), (420, 655), (640, 662), (800, 676), (600, 692), (380, 696)], ink=.50, pale=.08, dirv=(-1, .2), torn=.12, unit=70, clouds=.7, wet=.7); F.he_stand(S, (470, 668), h); show('w_stage.jpg', S, NIGHT, A, pig)
    if w == 'run':
        z, A, pig = setting('run', False, clear=((620, 470, 400, 260, .7),))
        for i, (x, y, h, k, d) in enumerate([(452, 584, 23, 1, .09), (398, 586, 24, 1, .11), (820, 584, 23, -1, .09), (884, 588, 25, 1, .11), (232, 600, 31, 1, .17), (942, 590, 26, -1, .13), (1040, 612, 34, -1, .20), (92, 634, 41, 1, .28), (1218, 660, 49, -1, .34)]): F.passer(S, (x, y), h, k, d, 20+i)
        F.he_run(S, (640, 700), 62); show('w_run.jpg', S, GOLD, A, pig)
    if w == 'bridge':
        z, A, pig = setting('bridge', False, clear=((700, 330, 260, 240, .5),)); fm = (np.abs(z['bg_z']-z['nof_z']) > .05).astype(np.uint8); d = z['bg_z']; near = (fm > 0) & (d < np.median(d[540:580, 740:800])+.35); front = cv2.resize(G(near.astype(np.float32), 1.0), (2560, 1440)); pf = pig.max(-1); front = np.clip(front*1.3-.1, 0, 1); F.she_lean(S, (690, 668), 64); q = S.D[1010:]; q[:] = 0; show('w_bridge.jpg', S, GOLD, A, pig, front)
