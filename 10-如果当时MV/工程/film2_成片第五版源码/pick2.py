"""pick2.py LETTERS OUT.json : which ink reads better behind every sung line, measured on a few small pictures of that line instead of a whole low-res film"""
import sys, json, importlib, collections; sys.path.insert(0, 'film2'); from kit import *; import kit
S = dict(a=(0, 38.2917), b=(38.2917, 64.2917), c=(64.2917, 89.2083), d=(117.2083, 168.5), e=(168.5, 219), f=(219, 269.7083), h=(269.7083, 316.1667)); W, H = 320, 180
def lum(c): c = np.asarray(c)/255.; c = np.where(c <= .04045, c/12.92, ((c+.055)/1.055)**2.4); return c@[.2126, .7152, .0722]
O = {}
for l in sys.argv[1]:
    try:
        m = importlib.import_module('film3_'+l); g = Stage(W, H); T0, T1 = S[l]; A = m.SHOTS; L = [x[0] for x in A]+[1e9]; at = lambda t: max([i for i in range(len(A)) if A[i][0] <= t+1e-6] or [0]); G = collections.defaultdict(list)
        for i in range(round(T0*24), round(T1*24), 14):
            t = i/24; k = at(t); g.t0 = t; w = A[k][1](g, t).get('sub') or []; w = [x for x in w if g.text(x['a'])[1]-.05 <= t < g.text(x['a'])[2]+.35]
            if not w: continue
            im = g.frame(t, lambda s, u, f=A[k][1]: dict(f(s, u), sub=None), L[k], L[k+1], 4)
            for x in w: _, a, b, asp = g.text(x['a']); h = x.get('h', .42); w_ = h*asp*9/16; q = lum(im[max(int((1-x['y']-h)*H), 0):int((1-x['y'])*H)+1, int(x['x']*W):int((x['x']+w_)*W)+1]).reshape(-1); G[round(a, 1)].append((np.percentile(q, 20), np.median(q), np.percentile(q, 80)))
        for a, v in sorted(G.items()): v = np.array(v); lo, md, hi = np.percentile(v[:, 0], 15), np.median(v[:, 1]), np.percentile(v[:, 2], 85); cd = (lo+.05)/(.03+.05); cl = (.80+.05)/(hi+.05); pk = int(cl > cd); O[str(a)] = [pk, round(float(np.clip(1.25-(max(cl, cd)-1)/3, .35, 1)), 2)]; print(l, a, 'light' if pk else 'dark', 'contrast %.1f %.1f' % (cd, cl), flush=True)
    except Exception as e: print('ERR', l, repr(e)[:300], flush=True)
json.dump(O, open(sys.argv[2], 'w'))
