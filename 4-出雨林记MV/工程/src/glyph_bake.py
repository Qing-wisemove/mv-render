"""characters -> extruded meshes (unit em, thickness along z). usage: glyph_bake.py FONT OUT chars depth"""
import sys, numpy as np, mapbox_earcut as ec
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
F = TTFont(sys.argv[1]); cm, gs, em = F.getBestCmap(), F.getGlyphSet(), F['head'].unitsPerEm; dep = float(sys.argv[4])/2; out = {}
def contours(ch):
    p = DecomposingRecordingPen(gs); gs[cm[ord(ch)]].draw(p); C, c = [], []
    for op, a in p.value:
        if op == 'moveTo': c = [a[0]]
        elif op == 'lineTo': c.append(a[0])
        elif op == 'curveTo':
            p0 = np.array(c[-1]); q = [np.array(x) for x in a]
            for t in np.linspace(0, 1, 9)[1:]: c.append(tuple((1-t)**3*p0+3*(1-t)**2*t*q[0]+3*(1-t)*t*t*q[1]+t**3*q[2]))
        elif op == 'qCurveTo':
            pts = [np.array(x) for x in a]; p0 = np.array(c[-1])
            for i in range(len(pts)-1):
                e = pts[-1] if i == len(pts)-2 else (pts[i]+pts[i+1])/2
                for t in np.linspace(0, 1, 7)[1:]: c.append(tuple((1-t)**2*p0+2*(1-t)*t*pts[i]+t*t*e))
                p0 = e
        elif op in ('closePath', 'endPath'):
            c = np.array(c, float); c = c[np.r_[True, np.linalg.norm(np.diff(c, axis=0), axis=1) > .5]]
            if len(c) > 2: C.append(c[:-1] if np.allclose(c[0], c[-1]) else c)
    return C
area = lambda c: .5*np.sum(c[:, 0]*np.roll(c[:, 1], -1)-np.roll(c[:, 0], -1)*c[:, 1])
def inside(p, c):
    x, y = c[:, 0], c[:, 1]; X, Y = np.roll(x, -1), np.roll(y, -1); k = (y > p[1]) != (Y > p[1]); return (k & (p[0] < (X-x)*(p[1]-y)/np.where(Y == y, 1e-9, Y-y)+x)).sum() % 2 == 1
for ch in sys.argv[3]:
    C = contours(ch); D = [sum(inside(c[0], o) for o in C if o is not c) for c in C]; V, T, o = [], [], 0
    for i, c in enumerate(C):
        if D[i] % 2: continue
        H = [C[j] for j in range(len(C)) if D[j] == D[i]+1 and inside(C[j][0], c)]; R = [c]+H; P = np.concatenate(R); t = ec.triangulate_float64(P, np.cumsum([len(x) for x in R]).astype(np.uint32)).reshape(-1, 3).astype(int); Q = P/em-[.5, .38]; n = len(Q)
        V += [np.c_[Q, np.full(n, dep)], np.c_[Q, np.full(n, -dep)]]; T += [t+o, t[:, ::-1]+o+n]; o += 2*n
        for r in R:
            q = r/em-[.5, .38]; L = [q]; s = np.linalg.norm(np.roll(q, -1, 0)-q, axis=1); n = len(q); V += [np.c_[q, np.full(n, dep)], np.c_[q, np.full(n, -dep)]]; I = np.arange(n); J = np.roll(I, -1); T += [np.c_[I, J, J+n]+o, np.c_[I, J+n, I+n]+o]; o += 2*n
    k = '%04x' % ord(ch); out['v_'+k] = np.concatenate(V).astype(np.float32); out['f_'+k] = np.concatenate(T).astype(np.int32); print(ch, k, len(out['v_'+k]), len(out['f_'+k]))
np.savez_compressed(sys.argv[2], **out)
