"""dump.py T... : buffers of single moments for ink studies -> /content/ruguo/st/T.npz  (1280x720, no blur)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng as En, shots as Z, numpy as np, ink as Ik, moderngl as mg
W, H = 1280, 720; E = En.Engine(W, H, 1); Z.setup(E); os.makedirs('st', exist_ok=True); P = E.painter; c = E.c
ga, gb = [c.texture((W, H), 4, dtype='f4') for _ in range(2)]; gf = c.framebuffer([ga, gb], c.depth_renderbuffer((W, H)))
rd = lambda t, n, d='f2': np.frombuffer(t.read(), d).reshape(H, W, n)[::-1].astype('f4')
for a in sys.argv[1:]:
    a, _, cam = a.partition('@'); tag, _, a = a.rpartition('='); t = float(a); n = round(t*24); f0 = Z.scene_for(n, 24); O = {}
    if cam:
        c_ = eval(cam, {'y': float(Z.W.deck(Z.BR)), 'BR': Z.BR})
        def f(tt, f0=f0, c_=c_): q, I = f0(tt); q = dict(q); q.update(eye=np.array(c_[0], float), at=np.array(c_[1], float), fov=c_[2], focus=float(np.linalg.norm(np.subtract(c_[0], c_[1])))); return q, I
    else: f = f0
    if tag: a = tag
    nobody = lambda i: not i.get('ink') and not (tag and i.get('mat') == 17)
    def sc(keep, over={}):
        def g(tt):
            q, I = f(t); q = dict(q); q.update(ap=0., lsoft=0., ray=0., fade=0., **over); return q, [i for i in I if keep(i)]
        return g
    X, I0 = f(t); isf = lambda i: i['mesh'] in ('fish', 'hers', 'great', 'halo', 'balls', 'bulbs') or i.get('mat') in (11,)
    lampish = sorted({(i['mesh'], i.get('mat')) for i in I0}); print(a, lampish)
    pr = E.painter; E.painter = None
    for nm, keep in dict(bg=nobody, nof=lambda i: nobody(i) and not isf(i) and not (tag and i['mesh'] in ('desk', 'stand', 'page'))).items():
        im = E.frame(n, 24, sc(keep), None, shut=0.); O[nm] = np.array(im); O[nm+'_c'] = rd(E.one.color_attachments[0], 4)[..., :3].astype('f2'); O[nm+'_g'] = rd(E.one.color_attachments[1], 4).astype('f2')
        d = np.frombuffer(E.gd.read(), 'f4').reshape(H, W)[::-1]; near, far = X.get('near', En.DEF['near']), X.get('far', En.DEF['far']); O[nm+'_z'] = near*far/(far-d*(far-near))
    E.painter = pr; S = {**En.DEF, **X}; e, g = np.asarray(S['eye'], float), np.asarray(S['at'], float); vm = En.look(e, g, S['up'], S['roll']); pm = En.persp(S['fov'], W/H, S['near'], S['far'])
    E.frame(n, 24, sc(lambda i: True), None, shut=0.)
    for it in I0:
        q = it.get('ink')
        if not q: continue
        nm = q['name']; gm = {**Ik.GRP, **q['st'].get('gmap', {})}; P.pg['gmap'].value = [gm.get(i, 0) for i in range(32)]; L = np.asarray(q.get('light', S['Ld']), float); L /= np.linalg.norm(L)
        def rend(tt):
            q2 = [i for i in f(tt)[1] if i.get('ink') and i['ink']['name'] == nm][0]['ink']; vb = c.buffer(np.asarray(q2['v'], 'f4').tobytes()); ib = c.buffer(np.asarray(q2['F'], 'i4').tobytes()); va = c.vertex_array(P.pg, [(vb, '3f 3f 2f 4f', 'p', 'n', 't', 'x')], ib, index_element_size=4); P.pg['VP'].write((pm@vm).T.astype('f4').tobytes()); P.pg['M'].write(np.asarray(q2['M']).T.astype('f4').tobytes()); P.pg['eye'].value = tuple(map(float, e)); P.pg['L'].value = tuple(map(float, L)); gf.use(); gf.clear(0, 0, 0, 0, depth=1.); c.enable_only(mg.DEPTH_TEST); va.render(); va.release(); vb.release(); ib.release(); return rd(ga, 4, 'f4'), rd(gb, 4, 'f4')
        O['p_'+nm+'_a'], O['p_'+nm+'_b'] = rend(t); O['p_'+nm+'_a0'] = rend(t-1/12)[0][..., :1]
        sh = P.sheets.get(nm)
        if sh and sh.get('ok'):
            ce, side = sh['rect']; T = np.frombuffer(sh['t'].read(), 'f2').reshape(P.LS, P.LS, 4).astype('f4'); import cv2
            x0, y0 = W/2+ce[0]-side/2, H/2+ce[1]-side/2; M = np.array([[side/P.LS, 0, x0], [0, side/P.LS, y0]]); O['p_'+nm+'_s'] = cv2.warpAffine(cv2.GaussianBlur(T, (0, 0), max(.35*P.LS/side, .1)) if P.LS > side else T, M, (W, H))[::-1].astype('f2')
        try:                                                                        # marks of the face on the screen, in hundredths of a head (see ink.DR): rows x, y, 1 = turned to us
            P.take_ = getattr(P, 'take_', {}); P.take_[nm] = q['take']; ey, H_, tr, sf, tip = P.skull(nm, q['take']); K = np.asarray(q['K'], float); Mm = np.asarray(q['M'], float); d_ = P.DR['she' if nm.startswith('she') else 'he']; fs = q['fs'] or {}
            G_ = np.array([(sg*x, y) for sg in (1, -1) for x, y in ((6.3, 3.4), (12.5, -1.0), (20.2, 3.2), (13, 8.), (6.2, -6.5), (14, -10.), (23, -6.))]+[(-7, 24.5), (0, 25.5), (7, 24.5), (0, 44.), (-16, 36.), (16, 36.), (0, 12.), (0, -18.), (-26, 10.), (26, 10.)], float)
            xy = np.stack([ey[0]+G_[:, 0]/100*H_, ey[1]+(4.-G_[:, 1])/100*H_], 1); ds, ix = tr.query(xy, 6); w_ = 1/(ds+.002); zz = (sf[ix, 2]*w_).sum(1)/w_.sum(1)+.0015; p3 = np.concatenate([xy, zz[:, None], np.ones((len(G_), 1))], 1)@K.T; p3 = p3@Mm[:3, :3].T+Mm[:3, 3]; h_ = np.concatenate([p3, np.ones((len(p3), 1))], 1)@(pm@vm).T
            fw = K[:3, 2]@Mm[:3, :3].T; fw = fw/np.linalg.norm(fw); to = e-p3.mean(0); to /= np.linalg.norm(to); O['p_'+nm+'_lm'] = np.stack([(h_[:, 0]/h_[:, 3]*.5+.5)*W, (.5-h_[:, 1]/h_[:, 3]*.5)*H, np.linalg.norm(p3-e, axis=1)], 1); mo = fs.get('mo', {}); O['p_'+nm+'_ex'] = np.array([float(fw@to), min(mo.get('EYE_Close', 0.), 1.), mo.get('MTH_Fun', 0.), mo.get('MTH_A', 0.), *fs.get('gaze', (0, 0))]); O['p_'+nm+'_fw'] = np.append(vm[:3, :3]@fw, 0.)
        except Exception as er: print('no marks', nm, repr(er)[:300])
        R = np.asarray(q['v'])[:, :3]@np.asarray(q['M'])[:3, :3].T+np.asarray(q['M'])[:3, 3]; h = np.concatenate([R, np.ones((len(R), 1))], 1)@(pm@vm).T; O['p_'+nm+'_hh'] = .235*H/2*pm[1, 1]/float(np.median(h[:, 3]))
    np.savez_compressed(f'st/{a}.npz', **O); print({k: v.shape if hasattr(v, 'shape') else v for k, v in O.items()}, flush=True)
