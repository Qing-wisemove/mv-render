"""Procedural forest, tower, drum, coin, glyphs. All plain triangles; leaves are what the rain lands on."""
import numpy as np
def cat(ps):
    V, F, o = [], [], 0
    for v, f in ps: V.append(v); F.append(np.asarray(f)+o); o += len(v)
    return np.concatenate(V).astype(np.float32), np.concatenate(F).astype(np.int32)
def tube(P, R, n=8, fins=None):
    P = np.asarray(P, float); m = len(P); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1, keepdims=True)+1e-9; w = np.cross(T, u); a = np.linspace(0, 2*np.pi, n, endpoint=False); R = np.asarray(R, float); R = np.broadcast_to(R if R.ndim == 0 else R.reshape(m, -1), (m, n))
    V = P[:, None]+R[..., None]*(u[:, None]*np.cos(a)[None, :, None]+w[:, None]*np.sin(a)[None, :, None]); I = np.arange(m*n).reshape(m, n); J = np.roll(I, -1, 1)
    F = np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)]); return V.reshape(-1, 3), F
def leaves(c, size, r, droop=.35, asp=.42):
    """diamond leaves, two folded triangles each"""
    n = len(c); a = r.uniform(0, 6.283, n); el = r.normal(-droop, .45, n); d = np.stack([np.cos(a)*np.cos(el), np.sin(el), np.sin(a)*np.cos(el)], -1); s = np.cross(d, [0, 1, 0]); s /= np.linalg.norm(s, axis=1, keepdims=True)+1e-9; u = np.cross(s, d); k = np.asarray(size)*np.ones(n); k = k[:, None]
    V = np.stack([c, c+d*k*.5+s*k*asp*.5+u*k*.08, c+d*k-[0, .0, 0], c+d*k*.5-s*k*asp*.5+u*k*.08], 1).reshape(-1, 3); I = np.arange(n)[:, None]*4; return V, np.concatenate([I+[0, 1, 2], I+[0, 2, 3]])
def tall(seed, H=26, R=.75, nl=9000, spread=8.):
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 26); w = np.cumsum(r.normal(0, .10, (26, 2)), 0)*np.linspace(0, 1, 26)[:, None]; P = np.stack([w[:, 0], t*H*.82, w[:, 1]], -1); n = 28; a = np.linspace(0, 6.283, n, endpoint=False); k = r.integers(4, 7); ph = r.uniform(0, 6.28)
    fin = np.maximum(np.cos(a*k+ph+np.sin(a*2)*.5), 0)**5; h = P[:, 1:2]; rad = R*(1-.55*t[:, None])*(1+.06*np.cos(a*9+ph))+fin*R*3.0*np.exp(-h/1.5); ps = [tube(P, rad, n)]; tip = []
    for i in range(r.integers(10, 15)):
        b = r.uniform(.62, 1.); p0 = np.array([np.interp(b, t, P[:, j]) for j in range(3)]); an = r.uniform(0, 6.28); L = spread*r.uniform(.6, 1.1)*(1.25-.5*b); q = np.linspace(0, 1, 9)[:, None]; d = np.array([np.cos(an), 0, np.sin(an)]); C = p0+d*L*q+np.array([0, 1, 0])*(L*.45*q**.8)+np.cumsum(r.normal(0, .12, (9, 3)), 0)*q; ps.append(tube(C, .20*(1-.8*q)+.02, 5)); tip += [C[5:], C[-1:]+r.normal(0, 1.1, (3, 3))]
    tip = np.concatenate(tip); m = len(tip); c = tip[r.integers(0, m, nl)]+r.normal(0, 1, (nl, 3))*[1.25, .42, 1.25]; ps.append(leaves(c, r.uniform(.22, .55, nl), r)); return cat(ps)
def frond(L, n, r, w=.45, arch=1.2, drop=1.6):
    t = np.linspace(0, 1, n); C = np.stack([t*L*.85, arch*np.sin(t*2.2)-drop*t**3, t*0], -1); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); V, F = [], []
    for i in range(2, n):
        for sg in (-1, 1): 
            k = w*np.sin(np.pi*min(t[i]*.92+.08, 1))**.7; a = C[i]; d = np.array([.5*T[i][0], T[i][1]*.5-.35, sg*.85]); e = a+d*k; o = len(V); g = T[i]*k*.075; V += [a-g, a+g, e]; F.append([o, o+1, o+2])
    a = tube(C, .022*(1-.8*t)+.004, 4); return cat([(np.array(V), np.array(F)), a])
def roty(V, a): c, s = np.cos(a), np.sin(a); return V@np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
def palm(seed, H=8.):
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 16); b = r.uniform(-1.5, 1.5, 2); P = np.stack([b[0]*t**2, H*t, b[1]*t**2], -1); ps = [tube(P, .16-.05*t+.012*(np.arange(16) % 2), 9)]
    for i in range(16): V, F = frond(r.uniform(2.6, 3.8), 30, r, .62, r.uniform(.3, 1.3), r.uniform(1., 2.6)); ps.append((roty(V, i*2.4+r.uniform(-.2, .2))+P[-1], F))
    return cat(ps)
def fern(seed, L=1.5):
    r = np.random.default_rng(seed); ps = []
    for i in range(14): V, F = frond(L*r.uniform(.7, 1.2), 24, r, .26*L, r.uniform(.45, .95)*L*.8, r.uniform(.3, .9)*L*.7); ps.append((roty(V, i*2.4+r.uniform(-.3, .3)), F))
    return cat(ps)
def broad(seed, L=1.9):
    r = np.random.default_rng(seed); ps = []
    for i in range(9):
        n, m = 14, 7; t = np.linspace(0, 1, n)[:, None]; u = np.linspace(-1, 1, m)[None]; el = r.uniform(.7, 1.3); l = L*r.uniform(.7, 1.15); w = .24*l*np.sin(np.pi*np.clip(t*.93+.05, 0, 1))**.6; x = l*(.15+t*np.cos(el*(1-t*.7))*.95); y = l*(np.sin(el)*t*1.05-.75*t**2.6); V = np.stack([x+u*0, y+.35*w*np.abs(u)+.012*np.sin(t*40)*u, u*w], -1); V = V.reshape(-1, 3); I = np.arange(n*m).reshape(n, m); F = np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]); st = tube(np.stack([np.linspace(0, l*.15, 5), np.linspace(-.1, 0, 5), np.zeros(5)], -1), .02, 5); a = i*2.4+r.uniform(-.3, .3); ps += [(roty(V, a), F), (roty(st[0], a), st[1])]
    return cat(ps)
def stilt(seed, H=9.):
    """mangrove: arching prop roots"""
    r = np.random.default_rng(seed); t = np.linspace(0, 1, 14)[:, None]; P = np.concatenate([np.cumsum(r.normal(0, .06, (14, 1)), 0), 1.6+t*H, np.cumsum(r.normal(0, .06, (14, 1)), 0)], 1); ps = [tube(P, .17*(1-.6*t), 8)]; tip = [P[6:]]
    for i in range(16): a = i*2.4; L = r.uniform(1., 2.6); h = r.uniform(1.2, 2.8); q = np.linspace(0, 1, 12)[:, None]; C = np.array([P[0, 0], 0, P[0, 2]])+np.array([np.cos(a), 0, np.sin(a)])*L*q**.75+np.array([0, 1, 0])*(h*(1-q**2.4)-.3*q); ps.append(tube(C, .055-.02*q, 6))
    for i in range(12): a = r.uniform(0, 6.28); b = r.uniform(.4, 1); L = r.uniform(1.2, 3.); q = np.linspace(0, 1, 7)[:, None]; C = P[int(b*13)]+np.array([np.cos(a), .5, np.sin(a)])*L*q; ps.append(tube(C, .05*(1-.8*q)+.008, 5)); tip.append(C[3:])
    tip = np.concatenate(tip); n = 4200; c = tip[r.integers(0, len(tip), n)]+r.normal(0, .55, (n, 3))*[1, .6, 1]; ps.append(leaves(c, r.uniform(.14, .3, n), r)); return cat(ps)
def vine(seed, H=14.):
    r = np.random.default_rng(seed); ps = []
    for i in range(5): t = np.linspace(0, 1, 30); x = np.cumsum(r.normal(0, .05, (30, 2)), 0)+r.normal(0, .6, 2); P = np.stack([x[:, 0], H*(1-t*r.uniform(.6, .95)), x[:, 1]], -1); ps += [tube(P, .022, 5)]; k = r.integers(0, 30, 60); ps.append(leaves(P[k]+r.normal(0, .05, (60, 3)), r.uniform(.1, .22, 60), r, .9))
    return cat(ps)
BOX = (np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], float), [[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
def flat(v, f): f = np.asarray(f); return v[f].reshape(-1, 3), np.arange(f.size).reshape(-1, 3)
def beam(a, b, w=.09):
    a, b = np.asarray(a, float), np.asarray(b, float); d = b-a; L = np.linalg.norm(d); d = d/L; u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); s = np.cross(d, u); v = BOX[0]; return flat((a+b)/2+v[:, :1]*d*L/2+v[:, 1:2]*u*w+v[:, 2:]*s*w, BOX[1])
def tower(H=13., b=2.1, t=1.35):
    ps = []; L = lambda y, sx, sz: np.array([sx*(b+(t-b)*y/H), y, sz*(b+(t-b)*y/H)]); q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; lv = [0, 3.2, 6.4, 9.6, H]
    for s in q: ps.append(beam(L(-.5, *s), L(H+2.3, *s), .10))
    for i in range(4):
        for k in range(4): s, e = q[k], q[(k+1) % 4]; ps += [beam(L(lv[i], *s), L(lv[i+1], *e), .05), beam(L(lv[i], *e), L(lv[i+1], *s), .05), beam(L(lv[i+1], *s), L(lv[i+1], *e), .07)]
    for i in range(13): x = -t*1.5+i*t*3/12; ps.append(beam([x, H, -t*1.5], [x, H, t*1.5], .11))
    for y in (.5, 1.0):
        for k in range(4): s, e = q[k], q[(k+1) % 4]; ps.append(beam([s[0]*t*1.45, H+y, s[1]*t*1.45], [e[0]*t*1.45, H+y, e[1]*t*1.45], .035))
    for k in range(4): s, e = q[k], q[(k+1) % 4]; T = np.array([0, H+3.5, 0]); A, B = [np.array([v[0]*t*1.75, H+2.25, v[1]*t*1.75]) for v in (s, e)]; n = 12; V = np.array([A*(1-i/n)*(1-j/n)+B*(i/n)*(1-j/n)+T*(j/n) for j in range(n+1) for i in range(n+1)]); V = np.array([(A*(1-i/n)+B*i/n)*(1-j/n)+T*j/n for j in range(n+1) for i in range(n+1)]); I = np.arange((n+1)**2).reshape(n+1, n+1); ps.append((V, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])))
    ps.append(beam([0, H-.12, 0], [0, H-.12, 4.4], .12)); ps.append(beam([0, H+1.6, 1.2], [0, H, 4.2], .06))                       # gallows arm
    for i in range(26): y = i*.5; ps.append(beam([-.28, y, b+.1+(t-b)*y/H], [.28, y, b+.1+(t-b)*y/H], .025))
    for x in (-.28, .28): ps.append(beam([x, 0, b+.1], [x, H, t+.1], .03))
    return cat(ps)
def grid(nx, nz, f):
    x, z = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, nz), indexing='ij'); V = f(x, z).reshape(-1, 3); I = np.arange(nx*nz).reshape(nx, nz); return V, np.concatenate([np.stack([I[:-1, :-1], I[1:, 1:], I[1:, :-1]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[:-1, 1:], I[1:, 1:]], -1).reshape(-1, 3)])
def disc(R, h, n=64, m=20):
    a = np.linspace(0, 2*np.pi, n, endpoint=False); r = np.linspace(0, 1, m)[1:]; V = [[0, h, 0]]+[[R*q*np.cos(x), h, R*q*np.sin(x)] for q in r for x in a]; F = [[0, 1+(i+1) % n, 1+i] for i in range(n)]
    for j in range(m-2):
        for i in range(n): p, q = 1+j*n+i, 1+j*n+(i+1) % n; F += [[p, q, q+n], [p, q+n, p+n]]
    return np.array(V, float), np.array(F)
def drum(R=1., H=1.1):
    n = 64; y = np.linspace(0, 1, 9); s = tube(np.stack([y*0, .05+y*H*.98, y*0], -1), R*(1.+.12*np.sin(np.pi*y))[:, None], n); st = [beam([R*1.05*np.cos(a), H*.9, R*1.05*np.sin(a)], [R*1.05*np.cos(a+.05), H*.97, R*1.05*np.sin(a+.05)], .03) for a in np.linspace(0, 6.283, 24, endpoint=False)]; return cat([s, disc(R, H+.02)]+st)
def coin(R=.12, H=.012, hole=.30):
    """round coin, square hole, raised rims; carries a face in relief through its normals (see relief())"""
    n = 48; a = np.linspace(0, 2*np.pi, n, endpoint=False); sq = hole/np.maximum(np.abs(np.cos(a)), np.abs(np.sin(a))); V, F = [], []; rings = [(1., 0), (1., 1), (.93, 1), (.90, .55), (1.32, .55), (1.18, .95), (1., .95), (1., 0)]
    pts = []
    for i, (q, h) in enumerate(rings): rr = R*(sq*q if i >= 4 else np.full(n, q)); pts.append(np.stack([rr*np.cos(a), np.full(n, H*(h*2-1)), rr*np.sin(a)], -1))
    pts.append(pts[0]); V = np.concatenate(pts); I = np.arange(len(V)).reshape(len(pts), n); J = np.roll(I, -1, 1); F = np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)]); return V, F
def library(e, glyphs=None):
    for i in range(4): e.add_mesh('tall%d' % i, *tall(10+i, 22+4*i, .65+.12*i, spread=6.5+i), beads=60000, seed=i)
    for i in range(3): e.add_mesh('palm%d' % i, *palm(20+i, 5+2.2*i), beads=30000); e.add_mesh('fern%d' % i, *fern(30+i, 1.1+.35*i), beads=20000); e.add_mesh('broad%d' % i, *broad(40+i, 1.5+.5*i), beads=30000); e.add_mesh('stilt%d' % i, *stilt(50+i, 6+2*i), beads=40000)
    for i in range(2): e.add_mesh('vine%d' % i, *vine(60+i), beads=8000)
    e.add_mesh('leaf', *leaf_mesh(), beads=60000)
    e.add_mesh('tower', *tower(), beads=120000); e.add_mesh('drum', *drum(), beads=60000); e.add_mesh('coin', *coin(), beads=6000); e.add_mesh('box', *flat(*BOX), beads=20000)
    t = np.linspace(0, 1, 40); e.add_mesh('rope', *tube(np.stack([t*0, -t, t*0], -1), .018, 6), beads=6000); e.add_mesh('cord', *tube(np.stack([t-.5, t*0, t*0+1e-5*t], -1), .014, 6), beads=30000)
    if glyphs is not None:
        for k in glyphs.files:
            if k.startswith('v_'): e.add_mesh('g'+k[2:], glyphs[k], glyphs['f_'+k[2:]], beads=60000)
def M(pos=(0, 0, 0), ry=0., s=1., rx=0., rz=0.):
    cy, sy, cx, sx, cz, sz = np.cos(ry), np.sin(ry), np.cos(rx), np.sin(rx), np.cos(rz), np.sin(rz); R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])@np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]); m = np.eye(4, dtype=np.float32); m[:3, :3] = R*np.asarray(s); m[:3, 3] = pos; return m
def forest(seed, area, free, dens=1., tint=2, kinds=(('tall', 4, 7.5, 1.), ('palm', 3, 5.5, 1.), ('stilt', 3, 7., 1.), ('fern', 3, 3.0, 1.), ('broad', 3, 3.2, 1.), ('vine', 2, 9., 1.))):
    """jittered scatter; free(x, z) = clearance in metres (trees only where it is > the kind's radius)"""
    r = np.random.default_rng(seed); o = []; (x0, x1, z0, z1) = area
    for kn, (k, n, cell, rad) in enumerate(kinds):
        c = cell/np.sqrt(dens); X, Z = np.meshgrid(np.arange(x0, x1, c), np.arange(z0, z1, c), indexing='ij'); X = X+r.uniform(-.45, .45, X.shape)*c; Z = Z+r.uniform(-.45, .45, X.shape)*c; need = {'tall': 2.6, 'palm': 1.8, 'stilt': 1.6, 'fern': .5, 'broad': .6, 'vine': .5}[k]
        for x, z in zip(X.ravel(), Z.ravel()):
            i, a, s, q = r.integers(0, n), r.uniform(0, 6.28), r.uniform(.75, 1.25), r.uniform(0, 6.28)
            if free(x, z) > need*rad: o.append((k+str(i), M((x, -.05, z), a, s), tint, -1, (1. if k != 'tall' else .5, q)))
    return o
def leaf_mesh(L=.9, w=.16):
    """one long leaf hanging from the left, tip at the origin"""
    n, k = 40, 13; t = np.linspace(0, 1, n)[:, None]; u = np.linspace(-1, 1, k)[None]; x = -L*(1-t); y = .42*L*(1-t)**1.35*(1-.25*(1-t)); W = w*np.sin(np.pi*np.clip(t*.97, 0, 1))**.75*(1-.25*t); V = np.stack([x+0*u, y+.35*W*np.abs(u)+.0035*np.sin(t*60+np.abs(u)*3)*np.abs(u), u*W], -1).reshape(-1, 3); I = np.arange(n*k).reshape(n, k); return V, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])
# ---- things from the earlier film's metaphors, redrawn as surfaces for the rain
def revolve(prof, n=40):
    P = np.array(prof, float); a = np.linspace(0, 2*np.pi, n, endpoint=False); V = np.stack([P[:, 0:1]*np.cos(a), np.repeat(P[:, 1:2], n, 1), P[:, 0:1]*np.sin(a)], -1).reshape(-1, 3); I = np.arange(len(P)*n).reshape(len(P), n); J = np.roll(I, -1, 1); return V, np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)])
def yacht():
    """a small motor yacht run aground"""
    n, k = 40, 14; t = np.linspace(0, 1, n)[:, None]; a = np.linspace(0, 1, k)[None]; w = 1.9*np.sin(np.pi*np.clip(t*.62+.38, 0, 1))**.8*(t < 1); w = 1.9*(1-np.clip((t-.45)/.55, 0, 1)**2.4); h = 1.5+.9*t**2.2; L = 13.; ps = []
    for s in (-1, 1): V = np.stack([L*(t-.5)+(a-0)*t**6*.9, h*a, s*w*a**.45], -1).reshape(-1, 3); I = np.arange(n*k).reshape(n, k); ps.append((V, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])))
    u = np.linspace(-1, 1, 5)[None]; V = np.stack([L*(t-.5)+0*u, h-.12+0*u, w*u*.97], -1).reshape(-1, 3); I = np.arange(n*5).reshape(n, 5); ps.append((V, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)])))
    ps.append(flat(BOX[0]*[2.4, .62, 1.25]+[-.6, 2.15, 0], BOX[1])); ps.append(flat(BOX[0]*[1.3, .45, 1.05]+[-.2, 3.2, 0], BOX[1])); ps += [beam([-.4, 3.6, 0], [-.6, 6.4, 0], .04), beam([-.55, 5.6, -.7], [-.55, 5.6, .7], .025)]
    for i in range(12): x = -6.2+i*1.12; q = float(np.interp(x/L+.5, t[:, 0], w[:, 0])); y = float(np.interp(x/L+.5, t[:, 0], h[:, 0])); [ps.append(beam([x, y-.1, s*q*.95], [x, y+.75, s*q*.95], .018)) for s in (-1, 1)]
    return cat(ps)
def raft():
    ps = [tube(np.stack([np.linspace(-1.5, 1.5, 12), np.zeros(12)+.05, np.full(12, z)], -1)+.015*np.sin(np.arange(12))[:, None], .10, 9) for z in np.linspace(-.75, .75, 8)]; return cat(ps+[beam([x, .17, -.85], [x, .17, .85], .035) for x in (-1.1, 1.1)]+[beam([0, .1, 0], [.1, 1.5, 0], .03)])
def basket(): 
    P = [(.02, .02), (.24, .02), (.33, .10), (.37, .22), (.36, .31), (.33, .31), (.33, .22), (.28, .10), (.02, .06)]; V, F = revolve(P, 36); V = V*[1.45, 1, 1]; V[:, 1] += .012*np.sin(np.arctan2(V[:, 2], V[:, 0])*18); return V, F
def candle(h=.10, R=.032): V, F = revolve([(.001, h), (R*.6, h-.004), (R*.95, h+.004), (R, h-.01), (R*1.04, h*.5), (R*1.1, .0), (R*2.0, .0)], 28); return cat([(V, F), tube(np.stack([[0, .002, .003], [h, h+.012, h+.022], [0, 0, 0]], -1), .0016, 5)])
def umbrella(R=.62):
    n, k = 24, 12; a = np.linspace(0, 2*np.pi, n*4, endpoint=False); t = np.linspace(0, 1, k)[:, None]; rib = np.abs(np.sin(a*n/4)); r = R*t*(1-.02*rib*t); y = .30*(1-t**1.25)-.02*rib*t; V = np.stack([r*np.cos(a), y+0*r, r*np.sin(a)], -1).reshape(-1, 3); I = np.arange(k*n*4).reshape(k, -1); J = np.roll(I, -1, 1); F = np.concatenate([np.stack([I[:-1], J[:-1], J[1:]], -1).reshape(-1, 3), np.stack([I[:-1], J[1:], I[1:]], -1).reshape(-1, 3)]); return cat([(V, F), beam([0, .36, 0], [0, -.62, 0], .011)]+[beam([0, .02, 0], [R*.5*np.cos(x), .19, R*.5*np.sin(x)], .003) for x in np.linspace(0, 6.283, 12, endpoint=False)])
def brush(L=1.9): 
    """a writing brush as tall as a staff, tip down at the origin"""
    return revolve([(.001, 0), (.012, .05), (.034, .16), (.040, .24), (.030, .33), (.030, .35), (.019, .36), (.017, L-.08), (.022, L-.05), (.001, L)], 20)
def bridge():
    """built half way out from the left and stopped"""
    ps = []
    for i in range(6): x = -26+i*5.; ps += [beam([x, -.5, -1.2], [x, 6, -1.2], .35), beam([x, -.5, 1.2], [x, 6, 1.2], .35)]
    ps.append(flat(BOX[0]*[14.5, .22, 2.1]+[-14., 6.2, 0], BOX[1])); ps += [beam([.4, 6.1+.12*i, -1.6+.65*i], [1.3+.45*(i % 3), 6.0+.1*i, -1.6+.65*i], .03) for i in range(6)]
    for i in range(10): x = -26+i*2.8; [ps.append(beam([x, 6.4, z], [x, 7.4, z], .05)) for z in (-2, 2)]
    return cat(ps+[beam([-27, 7.4, z], [.4, 7.4, z], .05) for z in (-2, 2)])
def props(e, P, G):
    e.add_mesh('yacht', *yacht(), beads=90000); e.add_mesh('raft', *raft(), beads=40000); e.add_mesh('basket', *basket(), beads=60000); e.add_mesh('candle', *candle(), beads=20000); e.add_mesh('umbrella', *umbrella(), beads=90000); e.add_mesh('brush', *brush(), beads=20000); e.add_mesh('bridge', *bridge(), beads=60000)
    a = np.linspace(0, 2*np.pi, 33); e.add_mesh('coil', *tube(np.stack([.050*np.cos(a), .004*np.sin(a*2), .044*np.sin(a)], -1), .0115, 7), beads=260)
    e.add_mesh('ball', *revolve([(max(np.sin(a), 1e-3), np.cos(a)) for a in np.linspace(0, np.pi, 24)], 40), beads=2000)
    e.add_mesh('dome', *dome(), beads=60000)
    e.add_mesh('heart', P['v_heart'], P['f_heart'], beads=4000); R, H = .12, .012
    for k, n in (('face', 'coinf'), ('beret', 'coinb')):           # coins that carry the head of the one they drove out
        v = P['v_'+k]*[R, R, R*.14]; f = P['f_'+k]; d = [(np.c_[v[:, 0], H*.2+v[:, 2]*1.6, -v[:, 1]], f), (np.c_[-v[:, 0], -(H*.2+v[:, 2]*1.6), -v[:, 1]], f), revolve([(R, -H), (R, H), (R*.91, H), (R*.89, H*.2), (.0005, H*.2)], 48), revolve([(.0005, -H*.2), (R*.89, -H*.2), (R*.91, -H), (R, -H)], 48)]; e.add_mesh(n, *cat(d), beads=30000)
    t = np.linspace(-1, 1, 60); q, F = grid(60, 40, lambda x, z: np.stack([x*.62, .012*np.sin(x*5+z*3), z*.44], -1)); L = [(q, F)]; T = '论费厄泼赖应该缓行'
    for i, c in enumerate(T): k = '%04x' % ord(c); v = G['v_'+k]; L.append((np.c_[v[:, 0]*.115+(-.52+.13*i), .05+v[:, 2]*.2, -v[:, 1]*.115-.24], G['f_'+k]))
    for i, c in enumerate('鲁迅'): k = '%04x' % ord(c); v = G['v_'+k]; L.append((np.c_[v[:, 0]*.07+.40+.085*i, .05+v[:, 2]*.2, -v[:, 1]*.07-.08], G['f_'+k]))
    for j in range(7): L.append(flat(BOX[0]*[.54 if j < 6 else .3, .004, .006]+[0 if j < 6 else -.24, .018, .02+.055*j], BOX[1]))
    e.add_mesh('sheet', *L[0], beads=40000); e.add_mesh('essay', *cat(L[1:]), beads=120000); v = G['v_540d']; e.add_mesh('stamp', np.c_[v[:, 0]*.09, .006+v[:, 2]*.03, -v[:, 1]*.09], G['f_540d'], beads=3000)
def dome(R=.62):
    """the great umbrella: like the small one, with thick ribs under the skin"""
    n = 24; V, F = umbrella(R); q = np.linspace(0, 1, 14); ribs = [tube(np.stack([R*q*np.cos(a), .30*(1-q**1.25)-.02-.02*np.abs(np.sin(a*n/4))*q, R*q*np.sin(a)], -1), .0042, 6) for a in np.arange(n)*2*np.pi/n]; return cat([(V, F)]+ribs)
