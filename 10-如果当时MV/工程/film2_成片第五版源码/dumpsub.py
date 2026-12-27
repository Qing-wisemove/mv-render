"""dumpsub.py : for every picture of the film, which sung line stands where and how far it is written -> out/sub.npz"""
import sys; sys.path.insert(0, 'film2'); from film2b import *
g = Stage(160, 90); IM = {}; keep = np.zeros; tx0 = g.c.texture; L = [x[0] for x in SHOTS]+[316.2]; rowsF = []
import builtins
def cap(size, comp, data=None, **k):
    if comp == 2 and data is not None and size[0] > 8: cap.last = np.frombuffer(data, k.get('dtype', 'f2')).reshape(size[1], size[0], 2)[::-1].copy()
    return tx0(size, comp, data, **k)
class C:
    def __init__(s, c): object.__setattr__(s, 'c', c)
    def __getattr__(s, n): return cap if n == 'texture' else getattr(s.c, n)
g.c = C(g.c)
for i in range(7588):
    t = i/24; k = max(j for j in range(len(SHOTS)) if SHOTS[j][0] <= t+1e-6); f = SHOTS[k][1]; row = [0]*8
    if f is not None:
        for w in f(g, t).get('sub') or []:
            new = w['a'] not in g.txt_; tx, a_, b_, asp = g.text(w['a'])
            if new: IM[w['a']] = cap.last
            if a_-.05 <= t < b_+.35: h = w.get('h', .42); row = [w['a'], w['x'], w['y'], h*asp*9/16, h, float(t-a_), float(1-sm(b_-.35, b_+.3, t)), float(w.get('light', 0))+10*float(w.get('bed', .5))]
    rowsF.append(row)
np.savez_compressed('out/sub.npz', rows=np.array(rowsF), keys=np.array(list(IM)), **{'t%d' % i: v for i, v in enumerate(IM.values())}); print('lines', len(IM), 'pictures with writing', sum(r[0] > 0 for r in rowsF), flush=True)
