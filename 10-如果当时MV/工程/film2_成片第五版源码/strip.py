"""strip.py MODULE.py OUT.jpg T0 T1 STEP : one small picture every STEP seconds, side by side, with the time on it"""
import sys, importlib; sys.path.insert(0, 'film2'); m = importlib.import_module(sys.argv[1][:-3]); from kit import *; a, b, st = map(float, sys.argv[3:6]); T = np.arange(a, b-1e-6, st)[:60]; S_ = m.SHOTS; L = [x[0] for x in S_]+[1e9]; g = Stage(320, 180); im = []
for t in T:
    i = max([k for k in range(len(S_)) if S_[k][0] <= t+1e-6] or [0]); f = S_[i][1]; p = np.zeros((180, 320, 3), 'u1') if f is None else g.frame(t, f, L[i], L[i+1], 6).copy(); cv2.putText(p, f'{t:.1f} {f.__name__ if f else ""}', (4, 12), 0, .36, (255, 255, 0), 1); im.append(p)
c = 6; im += [np.zeros_like(im[0])]*((-len(im)) % c); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(im[i:i+c]) for i in range(0, len(im), c)])[..., ::-1], [1, 88]); print('pictures', len(T))
