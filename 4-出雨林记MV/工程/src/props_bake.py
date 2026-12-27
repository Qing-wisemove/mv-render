"""flat shapes that need triangulation: coin portraits, heart, calf outline, glyph points. usage: props_bake.py glyphs.npz OUT"""
import sys, numpy as np, mapbox_earcut as ec
o = {}
def smooth(P, n=10):
    P = np.array(P, float); m = len(P); t = np.linspace(0, 1, n, endpoint=False)[:, None]; r = []
    for i in range(m): a, b, c, d = P[i-1], P[i], P[(i+1) % m], P[(i+2) % m]; r.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.concatenate(r)
def ext(P, d):
    t = ec.triangulate_float64(P, np.array([len(P)], np.uint32)).reshape(-1, 3).astype(int); n = len(P); I = np.arange(n); J = np.roll(I, -1); V = np.concatenate([np.c_[P, np.full(n, d)], np.c_[P, np.zeros(n)], np.c_[P, np.full(n, d)], np.c_[P, np.zeros(n)]]); return V, np.concatenate([t, t[:, ::-1]+n, np.c_[I, J, J+n]+2*n, np.c_[I, J+n, I+n]+2*n])
# a profile facing left: scholar with a topknot
face = [(-.02, .62), (.18, .60), (.36, .46), (.42, .24), (.38, .0), (.30, -.20), (.30, -.42), (.46, -.60), (.02, -.72), (-.30, -.66), (-.10, -.52), (-.06, -.40), (-.24, -.38), (-.33, -.32), (-.31, -.22), (-.35, -.17), (-.31, -.12), (-.35, -.06), (-.33, -.01), (-.46, .06), (-.34, .20), (-.33, .30), (-.29, .46), (-.17, .57)]
F = smooth(face, 6); a = np.linspace(0, 2*np.pi, 24, endpoint=False); bun = np.c_[.20+.13*np.cos(a), .72+.11*np.sin(a)]
def rel(ps, s=.62): V, T, k = [], [], 0; [None for _ in ()]; \
    [(V.append(v), T.append(f+sum(len(x) for x in V[:-1]))) for v, f in (ext(p*s, .10) for p in ps)]; return np.concatenate(V), np.concatenate(T)
o['v_face'], o['f_face'] = rel([F, bun])
beret = smooth([(-.36, .30), (-.44, .44), (-.30, .66), (.05, .78), (.40, .72), (.58, .50), (.46, .34), (.10, .36)], 6); hair = smooth([(.30, .36), (.52, .30), (.60, .0), (.52, -.34), (.34, -.40), (.36, -.10)], 6); st = np.array([[(.13 if i % 2 == 0 else .055)*np.sin(i*np.pi/5)-.06, (.13 if i % 2 == 0 else .055)*np.cos(i*np.pi/5)+.55] for i in range(10)])
o['v_beret'], o['f_beret'] = rel([F, beret, hair]); v, f = ext(st*.62, .17); o['f_beret'] = np.concatenate([o['f_beret'], f+len(o['v_beret'])]); o['v_beret'] = np.concatenate([o['v_beret'], v])
t = np.linspace(0, 2*np.pi, 60, endpoint=False); H = np.c_[16*np.sin(t)**3, 13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t)]/17; o['v_heart'], o['f_heart'] = ext(H[::-1] if np.sum(H[:, 0]*np.roll(H[:, 1], -1)-np.roll(H[:, 0], -1)*H[:, 1]) < 0 else H, .4); o['v_heart'][:, 2] -= .2
calf = [(-1.05, .52), (-1.22, .44), (-1.30, .30), (-1.18, .22), (-.98, .28), (-.84, .22), (-.74, .02), (-.72, -.20), (-.76, -.62), (-.80, -.98), (-.64, -.98), (-.58, -.56), (-.50, -.22), (.0, -.20), (.44, -.18), (.56, -.44), (.50, -.72), (.58, -.98), (.74, -.98), (.72, -.62), (.84, -.30), (.82, .10), (.96, -.05), (1.02, -.42), (1.08, -.40), (1.06, .10), (.88, .34), (.40, .36), (-.10, .34), (-.50, .42), (-.72, .60), (-.86, .64)]
C = smooth(calf, 14); horn = lambda s: np.array([[-.92+.02*s-.16*s*np.sin(u*1.6), .62+.40*u-.12*u*u] for u in np.linspace(0, 1, 60)]); L = np.concatenate([C, C, horn(1), horn(-1), horn(1)+[.02, 0], horn(-1)+[.02, 0]]); o['p_calf'] = L.astype(np.float32)
g = np.load(sys.argv[1]); V, T = g['v_540d'], g['f_540d']; T = T[(V[T][:, :, 2] > 0).all(1)]; A = np.abs(np.cross(V[T[:, 1], :2]-V[T[:, 0], :2], V[T[:, 2], :2]-V[T[:, 0], :2])) if False else np.abs((V[T[:, 1], 0]-V[T[:, 0], 0])*(V[T[:, 2], 1]-V[T[:, 0], 1])-(V[T[:, 2], 0]-V[T[:, 0], 0])*(V[T[:, 1], 1]-V[T[:, 0], 1]))
r = np.random.default_rng(0); k = r.choice(len(T), 4096, p=A/A.sum()); b = r.dirichlet((1, 1, 1), 4096); o['p_ming'] = (V[T[k], :2]*b[..., None]).sum(1).astype(np.float32)
np.savez_compressed(sys.argv[2], **{k: v.astype(np.float32) if k[0] != 'f' else v.astype(np.int32) for k, v in o.items()}); print({k: v.shape for k, v in o.items()})
