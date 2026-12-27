"""subrect.py LETTER T0 T1 : where the sung words stand in every sixth picture -> out/rect_LETTER.csv (time, line, x, y, w, h, light, written 0..1)"""
import sys, importlib; sys.path.insert(0, 'film2'); l = sys.argv[1]; m = importlib.import_module('film3_'+l); from kit import *
a, b = float(sys.argv[2]), float(sys.argv[3]); S_ = m.SHOTS; L = [x[0] for x in S_]+[1e9]; g = Stage(160, 90); O = []
for i in range(round(a*24), round(b*24), 6):
    t = i/24; k = max([q for q in range(len(S_)) if S_[q][0] <= t+1e-6] or [0]); g.t0 = t; q = S_[k][1](g, t)
    for w in q.get('sub') or []:
        tx, a_, b_, asp = g.text(w['a'])
        if a_-.05 <= t < b_+.35: h = w.get('h', .42); O.append((round(t, 3), round(a_, 2), w['x'], w['y'], round(h*asp*9/16, 4), h, w.get('light', 0), round(min((t-a_)/max(b_-a_, .1), 1), 2)))
open(f'out/rect_{l}.csv', 'w').write('\n'.join(','.join(map(str, r)) for r in O)); print('rows', l, len(O), flush=True)
