"""inklook.py OUT.jpg W H COLS BG  take:t:az:height:dist:aim[:style] ... : painted figures on plain paper, for judging the brush"""
import sys, os, math, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng as En, people as Pe, ink as Ik, act; from PIL import Image; from act import D
W, H, C = map(int, sys.argv[2:5]); bg = np.array([int(sys.argv[5][i:i+2], 16) for i in (0, 2, 4)])/255; E = En.Engine(W, H, 1, light=True); K = Ik.Ink(E); FACE = lambda n, t: act.track(t, dict(he=act.He, arrive=act.Arrive, she=act.She)[n].FACE, float(n == 'she')); T = {}; O = []; B = os.environ.get('BAKE', D+'take')
for a in sys.argv[6:]:
    q = a.split(':'); n = q[0]; t, az, hh, d, aim = map(float, q[1:6]); T.setdefault(n, Pe.Take(f'{B}/{n}.npz')); k = T[n]; v = k.v(t); c = np.median(v[:len(k.rid), :3], 0)*[1, 0, 1]; r = math.radians(az); g = c+[0, aim, 0]; e = c+[math.sin(r)*d, hh, math.cos(r)*d]; vm = En.look(e, g); pm = En.persp(.6, W/H, .05, 60); L = np.array([math.sin(r-.9), .8, math.cos(r-.9)]); L /= np.linalg.norm(L); st = getattr(Ik, q[6]) if len(q) > 6 else (Ik.SHE_M if n == 'she' else Ik.HE_M); t0 = time.time(); s = K.paint(n, v, k.F, np.eye(4), e, vm, pm, L, st, int(t*12), take=f'{B}/{n}.npz', K=k.bone(t, 2), fs=FACE(n, t))
    im = np.ones((H, W, 3))*bg
    if s:
        ce, side = s['rect']; a_ = np.frombuffer(s['t'].read(), 'f2').reshape(K.LS, K.LS, 4).astype('f4'); import cv2; m = max(int(round(side)), 2); a_ = cv2.resize(a_, (m, m), interpolation=cv2.INTER_AREA); x0, y0 = int(round(W/2+ce[0]-m/2)), int(round(H/2+ce[1]-m/2)); X0, Y0, X1, Y1 = max(x0, 0), max(y0, 0), min(x0+m, W), min(y0+m, H); p = a_[Y0-y0:Y1-y0, X0-x0:X1-x0]; f = im[::-1].copy(); f[Y0:Y1, X0:X1] = f[Y0:Y1, X0:X1]*(1-p[..., 3:])+p[..., :3]; im = f[::-1]
        print(a, round(time.time()-t0, 2), 's strokes', s['n'], 'head px', round(K.hs, 1), flush=True)
    O.append(Image.fromarray(np.uint8(np.clip(im, 0, 1)*255)))
S = Image.new('RGB', (W*C, H*-(-len(O)//C))); [S.paste(o, (i % C*W, i//C*H)) for i, o in enumerate(O)]; S.save(sys.argv[1], quality=92)
