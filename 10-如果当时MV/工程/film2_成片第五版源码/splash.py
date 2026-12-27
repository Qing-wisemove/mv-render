"""splash.py OUT.jpg T[:seed] ... : splashed-ink studies on the buffers of dump.py (numpy only)"""
import sys, numpy as np, cv2; from scipy.spatial import cKDTree
G = lambda a, s: cv2.GaussianBlur(a.astype(np.float32), (0, 0), max(s, .3)); sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1))
class N:
    def __init__(s, H, W, seed): s.H, s.W, s.r = H, W, np.random.default_rng(seed)
    def n(s, px, py=None, o=1):
        """smooth noise 0..1, feature size px (x) py (y), o octaves"""
        py = py or px; out = 0; a = 1; t = 0
        for _ in range(o):
            h, w = max(int(s.H/py)+3, 3), max(int(s.W/px)+3, 3); g = s.r.random((h, w)).astype(np.float32); big = cv2.resize(g, (int(w*px)+1, int(h*py)+1), interpolation=cv2.INTER_CUBIC)[:s.H, :s.W]; out = out+a*big; t += a; a *= .5; px /= 2; py /= 2
            if px < 1.5 or py < 1.5: break
        return np.clip(out/t, 0, 1)
def smooth(P, k): 
    P = np.asarray(P, float); q = np.concatenate([np.repeat(P[:1], k, 0), P, np.repeat(P[-1:], k, 0)]); w = np.hanning(2*k+3)[1:-1]; w /= w.sum(); return np.stack([np.convolve(q[:, i], w, 'valid') for i in range(P.shape[1])], 1)
def axis(m, hh, d=None, nb=14):
    """a region -> the path a big brush would take through it and its half width: (n,3)"""
    y, x = np.where(m)
    if len(y) < 30: return None
    p = np.stack([x, y], 1).astype(float); c = p.mean(0); _, _, vt = np.linalg.svd((p-c)[::max(len(p)//4000, 1)], full_matrices=False); a = vt[0] if d is None else np.asarray(d, float)/np.hypot(*d); a = a if a[1] > 0 or d is not None else -a; t = (p-c)@a; n = np.array([-a[1], a[0]]); u = (p-c)@n; e = np.linspace(t.min(), t.max()+1e-3, nb+1); O = []
    for i in range(nb):
        k = (t >= e[i]) & (t < e[i+1])
        if k.sum() > 4: lo, hi = np.quantile(u[k], [.03, .97]); O.append([*(c+a*(e[i]+e[i+1])/2+n*(lo+hi)/2), max((hi-lo)/2, 2)])
    return smooth(np.array(O), 2) if len(O) > 3 else None
def stroke(nz, P, hh, dark=.9, pale=.25, side=1, dry=.5, start=.0, over=.35, wet=.5, rag=.16):
    """one pull of a big loaded brush along P (x, y, half width): ink across from the loaded side to the wet side, bristles opening towards the end"""
    H, W, r = nz.H, nz.W, nz.r; P = np.asarray(P, float); d = P[-1, :2]-P[-2, :2]; d /= np.hypot(*d)+1e-6; k = 4; ext = np.array([[*(P[-1, :2]+d*over*hh*(i+1)/k), P[-1, 2]*(1-.12*(i+1))] for i in range(k)]); P = smooth(np.concatenate([P, ext]), 2)
    L = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); n = max(int(L[-1]/2), 8); u = np.linspace(0, L[-1], n); Q = np.stack([np.interp(u, L, P[:, i]) for i in range(3)], 1); T = np.gradient(Q[:, :2], axis=0); T /= np.hypot(*T.T)[:, None]+1e-9
    pad = int(Q[:, 2].max()*1.6+8); x0, y0 = np.maximum(Q[:, :2].min(0)-pad, 0).astype(int); x1, y1 = np.minimum(Q[:, :2].max(0)+pad, [W, H]).astype(int); D = np.zeros((H, W), np.float32)
    if x1-x0 < 4 or y1-y0 < 4: return D
    yy, xx = np.mgrid[y0:y1, x0:x1]; q = np.stack([xx.ravel(), yy.ravel()], 1).astype(float); _, i = cKDTree(Q[:, :2]).query(q); w = q-Q[i, :2]; v = (w[:, 0]*-T[i, 1]+w[:, 1]*T[i, 0])/Q[i, 2]; al = (w*T[i]).sum(1); s = (u[i]+al)/L[-1]; v = v.reshape(xx.shape); s = s.reshape(xx.shape); w_ = Q[i, 2].reshape(xx.shape)
    # noise in the brush's own frame
    hv, hs_ = 260, 64; b1 = cv2.resize(r.random((hs_//10, hv//3)).astype(np.float32), (hv, hs_), interpolation=cv2.INTER_CUBIC); b2 = cv2.resize(r.random((hs_//4, hv)).astype(np.float32), (hv, hs_), interpolation=cv2.INTER_CUBIC); br = .55*b1+.45*b2
    B = cv2.remap(br, ((v*.5+.5)*(hv-1)).astype(np.float32), (np.clip(s, 0, 1)*(hs_-1)).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    e1 = nz.n(hh*.55, o=3)[y0:y1, x0:x1]-.5; e2 = nz.n(hh*.10, o=2)[y0:y1, x0:x1]-.5; edge = np.abs(v)+e1*rag*2.6+e2*rag*.9; inside = sm(1.03, .97-.10*wet, edge)*sm(-.10, .02, s*L[-1]/hh+e1*.4+.06)*sm(1.02, .93, s+(B-.5)*.45*dry)
    ld = sm(1.05, -.9, v*side+e1*.9); ink = pale+(dark-pale)*ld**1.35; ink = ink*(1-.45*np.clip(s-start, 0, 1)); hole = sm(.30, .44, B+.36*(1-dry*sm(.15, 1., s)*(1.15-.5*ld))); rim = .22*np.exp(-np.clip(1-edge, 0, 9)*w_/(.045*hh))*wet
    D[y0:y1, x0:x1] = inside*np.clip(ink*(.82+.36*B)*hole+rim*hole, 0, 1.6); return D
def bleed(nz, D, hh, k=1.):
    """the paper drinks: feathered rims, and soft clouds where wet meets wet"""
    f1, f2 = nz.n(hh*.6, o=2)-.5, nz.n(hh*.6, o=2)-.5; H, W = D.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); a = .16*hh*k; E = cv2.remap(D, xx+f1*a, yy+f2*a, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE); w = sm(.35, .75, nz.n(hh*1.1, o=2)); fr = nz.n(hh*.34, o=7); fr2 = nz.n(8, o=3); wide = G(E, .13*hh*k); creep = sm(.10, .17, wide+(fr-.52)*.75*w+(fr2-.5)*.14)*np.clip(wide*1.5, 0, 1); soft = G(E, min(.05*hh, 5)*k); body = np.maximum(E*(1-.35*w)+soft*.35*w, creep*.72*w+E*(1-w)*.9); veil = G(E, .30*hh*k)*sm(.50, .56, nz.n(hh*.6, o=7))*.34*k; return np.maximum(body, veil)+.25*np.minimum(body, veil)
def splat(nz, D, hh, ban, src, dirv, n=60, spread=1.6, size=.085, dens=.85):
    """thrown drops: many small, few big, stretched the way they flew"""
    y, x = np.where(src); r = nz.r
    if not len(y): return D
    M = np.zeros_like(D); H, W = D.shape; d = np.asarray(dirv, float); sp = np.hypot(*d); d0 = d/(sp+1e-6)
    def drop(p, rad, ang, el, den):
        R = int(rad*el*1.7+3); x0, y0 = int(p[0])-R, int(p[1])-R; xa, ya, xb, yb = max(x0, 0), max(y0, 0), min(x0+2*R, W), min(y0+2*R, H)
        if xb-xa < 1 or yb-ya < 1: return
        yy, xx = np.mgrid[ya:yb, xa:xb]; u, v = xx-p[0], yy-p[1]; a, b = (u*np.cos(ang)+v*np.sin(ang))/el, -u*np.sin(ang)+v*np.cos(ang); th = np.arctan2(b, a); k = 1+sum(r.normal(0, .30/q)*np.cos(q*th+r.random()*6.28) for q in range(2, 8)); q_ = np.hypot(a, b)/(rad*np.clip(k, .5, 1.7)); w = min(1.2/max(rad, 1), .5); M[ya:yb, xa:xb] = np.maximum(M[ya:yb, xa:xb], sm(1+w, 1-w, q_)*den*(.70+.30*np.clip(q_, 0, 1)**4))
    for _ in range(n):
        i = r.integers(len(y)); a = r.normal(0, 1, 2); a /= np.hypot(*a)+1e-6; a = a*(1-min(sp, 1)*.75)+d0*min(sp, 1)*1.1; dist = min(abs(r.standard_cauchy())*.22*spread*hh, 3.0*hh); p = np.array([x[i], y[i]])+a*dist; rad = size*min(hh, 120)*min(r.pareto(1.9)*.22+.09, 1.7); el = 1+min(sp, 1)*r.random()*2.2+.30*r.random(); an = np.arctan2(a[1], a[0]); den = dens*(.35+.75*r.random()); drop(p, max(rad, .7), an, el, den)
        if rad > .055*hh:
            for _ in range(7): b = r.normal(0, 1, 2); b /= np.hypot(*b); drop(p+b*rad*(1.25+.9*r.random()), max(rad*(.05+.14*r.random()), .6), 0, 1, den)
    M = M*(1-sm(.05, .5, G(ban, .10*hh))); return np.maximum(D, .8*M+.35*G(M, .03*hh))
def burst(nz, D, hh, ban, p, dirv, R=1., n=16, dens=1.):
    """ink hitting the paper: a ragged heart, thin arms thrown out along dirv, beads at their ends, and a fine spray"""
    H, W = D.shape; r = nz.r; M = np.zeros((H, W), np.float32); yy, xx = np.mgrid[0:H, 0:W]; u, v = xx-p[0], yy-p[1]; q = np.hypot(u, v)/(R*hh*.42)+(nz.n(hh*.28, o=5)-.5)*2.4; M = sm(1.08, .90, q)*(.55+.45*sm(.2, 1., q)); d = np.asarray(dirv, float); sp = min(np.hypot(*d), 1.); a0 = np.arctan2(d[1], d[0]); S = 4
    C = np.zeros((H, W), np.uint8); dot = lambda c, rad, k=255: cv2.circle(C, (int(c[0]*16), int(c[1]*16)), max(int(rad*16), 5), int(k), -1, cv2.LINE_AA, 4)
    hs = min(hh, 110)*R; hb = min(hh, 170)*R
    for _ in range(n):
        a = a0+r.normal(0, .38+1.5*(1-sp)); L = hb*(.35+1.3*r.random()**2.4)*(1+.9*sp*np.cos(a-a0)); w0 = hb*(.016+.055*r.random()**2.5); bend = r.normal(0, .30); k = np.linspace(0, 1, 40); wn = np.interp(k, np.linspace(0, 1, 9), r.uniform(.45, 1.35, 9)); w = w0*(1-k)**1.25*wn+.25; b = a+bend*k; c = np.stack([p[0]+np.cos(b)*(hh*R*.16+L*k), p[1]+np.sin(b)*(hh*R*.16+L*k)+.16*hb*k*k], 1); T = np.gradient(c, axis=0); T /= np.hypot(*T.T)[:, None]+1e-6; nn = np.stack([-T[:, 1], T[:, 0]], 1); e = int(40*r.uniform(.5, 1)); Q = np.concatenate([c[:e]+nn[:e]*w[:e, None], (c[:e]-nn[:e]*w[:e, None])[::-1]]); cv2.fillPoly(C, [np.round(Q*16).astype(np.int32)], int(255*(.75+.25*r.random())), cv2.LINE_AA, 4)
        for _ in range(r.integers(1, 4)): m = min(e+int(r.integers(1, 14)), 39); dot(c[m]+T[m]*hb*.15*r.random()+r.normal(0, .012, 2)*hb, w0*(.15+.55*r.random())+.4)
    for _ in range(int(170*R)):
        a = a0+r.normal(0, .6+1.6*(1-sp)); L = hh*R*.25+hb*abs(r.normal(0, 1.2)); dot(p+np.array([np.cos(a), np.sin(a)])*L, .4+min(hs*.010*r.pareto(2.3), hs*.075), 255*(.35+.6*r.random()))
    M = np.maximum(M, C.astype(np.float32)/255)*dens*(1-sm(.05, .5, G(ban, .12*hh))); return np.maximum(D, np.maximum(M, .55*G(M, .03*hh)))
def cloud(nz, D, hh, ban, p, R, dens):
    """one pour of ink spreading in wet paper: torn rim, darker line where it dried, pale heart"""
    H, W = D.shape; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); f1, f2 = nz.n(hh*.7, o=5)-.5, nz.n(hh*.7, o=5)-.5; u, v = xx-p[0]+f1*hh*R*1.3, yy-p[1]+f2*hh*R*1.3; q = np.hypot(u, v*1.15)/(R*hh*.5)+(nz.n(hh*.22, o=6)-.5)*1.1; tone = .50+.55*nz.n(hh*.6, o=4); rim = np.exp(-np.clip(1-q, 0, 9)/.045)*.45; m = sm(1.03, .97, q)*dens*np.clip(tone+rim, 0, 1.15)*(1-sm(.05, .5, G(ban, .08*hh))); return 1-(1-np.clip(D, 0, .985))*(1-np.clip(m, 0, .97))
def swoosh(nz, D, hh, ban, p, vel, n=4):
    """dry brush dragged off behind a runner"""
    r = nz.r; b = -np.asarray(vel, float); b /= np.hypot(*b)+1e-6; nrm = np.array([-b[1], b[0]])
    for i in range(n):
        q = np.asarray(p[r.integers(len(p))], float); L = hh*(1.4+1.5*r.random()); k = np.linspace(0, 1, 14); sag = r.normal(-.12, .16)*hh; P = np.stack([q[0]+b[0]*L*k+nrm[0]*sag*k*k, q[1]+b[1]*L*k+nrm[1]*sag*k*k, hh*(.10+.16*r.random())*(1-.35*k)*(.15+.85*sm(0, .22, k))], 1); D = np.maximum(D, stroke(nz, P, hh, .95, .25, r.choice([-1, 1]), 1.5, over=.5, wet=.1, rag=.10)*(1-sm(.05, .5, G(ban, .06*hh))))
    return D
def fine(D, P, hh, dens, seed, dry=.6, wet=.3, pale=.5, side=1, rag=.10):
    """one small mark, drawn four times larger and brought back: P rows x, y, half width"""
    P = np.asarray(P, float); m = P[:, 2].max()*3+.04*hh+4; x0, y0 = np.floor(np.maximum(P[:, :2].min(0)-m, 0)).astype(int); x1, y1 = np.ceil(np.minimum(P[:, :2].max(0)+m, [D.shape[1], D.shape[0]])).astype(int)
    if x1-x0 < 3 or y1-y0 < 3: return D
    k = 4; Q = (P-[x0, y0, 0])*k; nz = N((y1-y0)*k, (x1-x0)*k, seed); T = stroke(nz, Q, hh*k*.25, dens, dens*pale, side, dry, over=0., wet=.2, rag=rag); T = np.maximum(T, G(T, .010*hh*k*wet*2)*.8); T = cv2.resize(T, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA); E = D.copy(); E[y0:y1, x0:x1] = np.maximum(E[y0:y1, x0:x1], T); return E
def curve(a, b, c, n=14): t = np.linspace(0, 1, n)[:, None]; b = 2*np.asarray(b)-(np.asarray(a)+c)/2; return (1-t)**2*a+2*t*(1-t)*b+t*t*c
def face(D, z, nm, nz, hh, g, F, hair, body, seed):
    """the face is left paper; two or three strokes say where it looks"""
    a = z['p_'+nm+'_a']; H, W = D.shape; L = z['p_'+nm+'_lm']; ex = z['p_'+nm+'_ex']; p = L[:, :2]; she = nm != 'he' and nm != 'arrive'; up = p[21]-p[20]; up = up/(np.hypot(*up)+1e-6); near = sm(75, 130, hh); close = sm(150, 200, hh); skin = g == 6; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ok = lambda q, d: (lambda x, y: 0 <= x < W and 0 <= y < H and g[y, x] == 6 and a[y, x, 3] > d-.05)(int(round(q[0])), int(round(q[1])))
    # under the jaw and on the neck: the only shade, it carries the face
    dist = cv2.distanceTransform((~F).astype(np.uint8), cv2.DIST_L2, 5); neck = skin & ~F & (np.hypot(xx-p[15, 0], yy-p[15, 1]) < 1.1*hh); lit = [a[int(np.clip(p[i, 1], 0, H-1)), int(np.clip(p[i, 0], 0, W-1)), 2] for i in (22, 23)]; sd = p[22]-p[23] if lit[0] < lit[1] else p[23]-p[22]; sd = sd/(np.hypot(*sd)+1e-6); ac = np.clip(((xx-p[20, 0])*sd[0]+(yy-p[20, 1])*sd[1])/(.30*hh), -1, 1)
    nk = G(neck, .05*hh)*(.04+.20*np.exp(-dist/(.09*hh))*(.75+.5*ac)+.20*np.clip(G(body, .08*hh)*2, 0, 1))*(.65+.7*nz.n(hh*.22, o=4)); D = np.maximum(D, nk)
    # hair lets a little ink into the temple; the shaded cheek is only damp
    hs = G(hair, .022*hh); Fs = np.clip(G(F | hair, max(.008*hh, .9))*1.25-.12, 0, 1); D = np.maximum(D, Fs*(F | hair | (Fs > .02))*(.30*sm(.12, .62, hs)*(dist < .06*hh)+.08*sm(.25, 1., ac)*nz.n(hh*.3, o=3)*F))
    w_ = [np.hypot(*(p[0]-p[2])), np.hypot(*(p[7]-p[9]))]; order = [0, 7] if w_[0] > w_[1] else [7, 0]
    for r_, o in enumerate(order):
        if r_ and near < .05: continue
        i, m, e, sh = p[o].copy(), p[o+1].copy(), p[o+2].copy(), p[o+3].copy(); cl = np.clip(ex[1], 0, 1); m = m*(1-cl)+sh*cl
        if not she: e = e-up*((e-i)@up)*.75; m = m-up*.012*hh
        else: m = m+up*.012*hh*min(ex[2], 1.2)
        C = curve(i, m, e, 26); v = np.array([ok(q, L[o+1, 2]) for q in C])
        if v.sum() < 4: continue
        run = np.flatnonzero(np.diff(np.concatenate([[0], v.astype(int), [0]]))); b0, b1 = max(zip(run[::2], run[1::2]), key=lambda q: q[1]-q[0]); C = C[b0:b1]
        if len(C) < 4: continue
        u = np.linspace(0, 1, len(C)); wd = np.interp(u, [0, .25, .6, 1], [.55, 1., .85, .18]); full = (.62 if she else .56)*(1. if r_ == 0 else .58)*(.8+.2*near); C2 = C if near > .3 else i+(C-i)*.75; D = fine(D, np.column_stack([C2, np.maximum(wd*.0105*hh*(1.15 if she else 1.), .42)]), hh, full, seed+o, dry=.55, wet=.45)
        if near > .3 and cl < .75:                                                 # where it looks: the brush only presses harder there, under the lid
            c = C[int(np.clip((.52+.16*ex[4]*(1 if o == 0 else -1))*len(C), 1, len(C)-2))]; t = C[min(len(C)-1, len(C)//2+1)]-C[max(len(C)//2-1, 0)]; t = t/(np.hypot(*t)+1e-6); q = c-up*.012*hh; K = np.stack([q-t*.020*hh, q-up*.004*hh, q+t*.018*hh]); D = fine(D, np.column_stack([curve(K[0], K[1], K[2], 8), np.interp(np.linspace(0, 1, 8), [0, .5, 1], [.5, 1, .4])*.0155*hh]), hh, full*1.22, seed+o+1, dry=.2, wet=.6)
        if she and r_ == 0 and close > .2:                                          # half a pale brow, where the forehead is open
            B = curve(p[o+4], p[o+5], p[o+6]); vb = np.array([ok(q, L[o+5, 2]) for q in B]); k = int(vb.argmin()) if not vb.all() else len(B); k = min(k, 9)
            if k > 4: D = fine(D, np.column_stack([B[:k], np.linspace(1, .2, k)*.010*hh]), hh, .20*close, seed+o+2, dry=.9, wet=.5)
    if near > .3:
        a0, m0, b0 = p[14], p[15], p[16]; c = (a0+b0)/2; s_ = min(ex[2]/1.1, 1) if she else 0; c = c if she else c+up*.006*hh; a1, b1 = c+(a0-c)*(1.02 if she else .62)+up*.024*hh*s_, c+(b0-c)*(.95 if she else .70)+up*.010*hh*s_; m1 = (m0+up*.004*hh-up*.012*hh*s_) if she else (a1+b1)/2+up*.006*hh; C = curve(a1, m1, b1); D = fine(D, np.column_stack([C, np.interp(np.linspace(0, 1, len(C)), [0, .3, .75, 1], [.5, 1, .7, .15])*.0052*hh]), hh, .40*near, seed+20, dry=.8, wet=.4)
        if she: q = p[order[0]+2]-up*.085*hh; e_ = np.exp(-(((xx-q[0])*up[1]-(yy-q[1])*up[0])/(.055*hh))**2-(((xx-q[0])*up[0]+(yy-q[1])*up[1])/(.028*hh))**2); D = np.maximum(D, .07*e_*F)
    return D
def hands(D, z, nm, nz, hh, g, F, body):
    """a hand is paper held by ink: the sleeve runs into the wrist, the shaded side is damp, one dry touch says fingers"""
    a = z['p_'+nm+'_a']; H, W = D.shape; p = z['p_'+nm+'_lm'][15, :2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); h = (g == 6) & ~F & (np.hypot(xx-p[0], yy-p[1]) > 1.1*hh)
    if h.sum() < 20: return D
    m = G(h, .010*hh); lam = G(np.where(h, a[..., 2], 0), .03*hh)/np.maximum(G(h, .03*hh), .05); ds = cv2.distanceTransform((~body).astype(np.uint8), cv2.DIST_L2, 5); D = np.maximum(D, sm(.3, .7, m)*(.04+.09*sm(.62, .34, lam)+.34*np.exp(-ds/(.045*hh)))*(.5+1.*nz.n(hh*.20, o=5)))
    if 'p_'+nm+'_s' in z: s = z['p_'+nm+'_s'].astype('f4'); lum = (s[..., :3]/np.maximum(s[..., 3:], .05)).mean(-1); ln = G(np.clip(.80-lum, 0, 1)*1.4*(m > .3)*(s[..., 3] > .5), .006*hh); D = np.maximum(D, .55*ln*sm(.50, .60, nz.n(hh*.20, o=2)))
    return D
def locks(D, nz, hh, z, nm, hair, F, she, seed):
    """the hair is gathered into two or three loaded strokes that open at their ends"""
    L = z['p_'+nm+'_lm'][:, :2]; up = L[21]-L[20]; up = up/(np.hypot(*up)+1e-6); y, x = np.where(hair)
    if not len(y): return D
    P = np.stack([x, y], 1).astype(float); lo = -(P@up); sx = np.array([-up[1], up[0]]); q = (P-L[20])@sx; r = np.random.default_rng(seed); ban = 1-sm(.10, .5, G(F, .02*hh))
    for lo_, hi_ in ((q.min(), q.min()+.20*hh), (q.max()-.20*hh, q.max()), (q.max()-.38*hh, q.max()-.18*hh)):
        k = (q >= lo_) & (q <= hi_)
        if k.sum() < 10: continue
        e = P[k][lo[k] >= np.quantile(lo[k], .93)].mean(0); out = np.sign((e-L[20])@sx)*sx; ln = hh*(.34 if she else .20)*(.8+.4*r.random()); t = np.linspace(0, 1, 12)[:, None]; e = P[k][lo[k].argmax()]; C = e+up*ln*.55-up*ln*1.25*t+out*ln*.22*t*t; hp = G(hair, .03*hh); q0 = np.clip(np.rint(C[:4]).astype(int), 0, [D.shape[1]-1, D.shape[0]-1])
        if hp[q0[:, 1], q0[:, 0]].min() < .45: continue
        D = np.maximum(D, stroke(nz, np.column_stack([C, hh*(.060 if she else .042)*np.interp(t[:, 0], [0, .3, 1], [.5, 1, .45])]), hh, .9, .55, 1, 1.35, over=.10, wet=.3, rag=.14)*ban)
    return D
def person(z, nm, nz, night):
    a, b = z['p_'+nm+'_a'], z['p_'+nm+'_b']; hh = float(z['p_'+nm+'_hh']); g = np.rint(a[..., 0]).astype(int); H, W = g.shape; al = g > 0; vis = al & (a[..., 3] < z['bg_z']+.06); g0 = np.rint(z['p_'+nm+'_a0'][..., 0]).astype(int)
    cg = lambda m: np.array([np.where(m)[1].mean(), np.where(m)[0].mean()]) if m.any() else np.zeros(2); vel = (cg(al)-cg(g0 > 0))/hh; robe = (g == 1); slv = g == 2; low = g == 7; hair = g == 5; skin = g == 6; D = np.zeros((H, W), np.float32); r = nz.r; body = robe | slv | low | (g == 3) | (g == 4)
    pid = b[..., 2]; Fm = (pid > 19.5) & (pid < 27.5) & al; has = 'p_'+nm+'_lm' in z
    lab_n, lab, st_, cen = cv2.connectedComponentsWithStats(cv2.morphologyEx(slv.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))); mx = cg(robe | (g == 3))[0]
    wash = sm(.42, .58, G(body, .10*hh)+(nz.n(hh*.8, o=3)-.5)*.75); D = np.maximum(D, wash*(.03+.20*nz.n(hh*.9, o=3)**1.5))
    trail = -vel*.9 if np.hypot(*vel) > .04 else np.zeros(2)
    P = axis(robe | (g == 3) | (g == 4), hh, (0, 1))
    if P is not None:
        for sd, da, pa, off, ww, dr in ((1, 1.05, .16, .44, .54, .85), (-1, .34, .05, -.48, .46, .95)):
            Q = P.copy(); Q[:, 0] += Q[:, 2]*off; Q[:, 2] *= ww; D = 1-(1-np.clip(D, 0, .97))*(1-np.clip(stroke(nz, Q, hh, da, pa, sd, dr, over=.5), 0, .97))
    P = axis(low, hh, (0, 1)) if low.sum() > .4*hh*hh else None
    if P is not None: 
        for off, ww, da in ((-.48, .48, .42), (.36, .58, 1.1)): Q = P.copy(); Q[:, 0] += Q[:, 2]*off; Q[:, 2] *= ww; D = 1-(1-np.clip(D, 0, .97))*(1-np.clip(stroke(nz, Q, hh, da, .3, np.sign(off), .7, over=.6), 0, .97))
    for i in range(1, lab_n):
        if st_[i, 4] < .12*hh*hh: continue
        m = lab == i; P = axis(m, hh)
        if P is None: continue
        far = np.hypot(P[0, 0]-mx, 0) > np.hypot(P[-1, 0]-mx, 0) and abs(P[0, 0]-P[-1, 0]) > .5*hh
        if far: P = P[::-1]
        right = cen[i][0] > mx; D = 1-(1-np.clip(D, 0, .97))*(1-np.clip(stroke(nz, P, hh, 1.0 if right else .42, .06, 1 if right else -1, .9, over=.45, rag=.2), 0, .97))
    D *= .30+1.05*sm(.30, .66, nz.n(hh*.75, o=5))
    ys, xs = np.where(body)
    if len(ys):                                                                     # broken ink: two or three pours inside the robe, the first where collar meets shoulder
        q0 = np.array([xs[ys < np.quantile(ys, .12)].mean()+.30*hh, np.quantile(ys, .10)+.12*hh]); In = np.zeros_like(D)
        for q_, R_, de in ((q0, .75, .80), (np.array([np.quantile(xs, .40), np.quantile(ys, .48)]), 1.0, .62), (np.array([np.quantile(xs, .66), np.quantile(ys, .80)]), 1.25, .85)): In = cloud(nz, In, hh, np.zeros_like(D), q_, R_, de)
        D = 1-(1-np.clip(D, 0, .985))*(1-np.clip(In*sm(.35, .5, G(body, .05*hh)), 0, .97))
    for _ in range(0):
        k = r.integers(len(ys)); rr = hh*(.16+.30*r.random()); yy, xx = np.mgrid[0:H, 0:W]; dd = np.hypot(xx-xs[k], (yy-ys[k])*.8)/rr+(nz.n(hh*.45, o=6)-.5)*2.2; D = np.maximum(D, (sm(1.06, .94, dd)*.55+.45*sm(1.0, .2, dd))*1.0*sm(.35, .5, G(body, .05*hh)))
    wl = sm(.48, .66, nz.n(hh*.9, o=2)); kf = G(body, .07*hh)+(nz.n(hh*.40, o=6)-.5)*.50+(nz.n(9, o=3)-.5)*.10; keepm = sm(.375, .425, kf)*(1-wl)+sm(.22, .55, kf)*wl; D = D*keepm; legs = sm(.4, .6, G(low, .03*hh)+(nz.n(hh*.2, o=4)-.5)*.35) if nm != 'she' else 0; D = np.maximum(D, legs*(.72+.4*(nz.n(hh*.12, hh*.8, 2)-.4))); D = bleed(nz, D, hh)
    sash = G(g == 4, .02*hh); D = np.maximum(D, sm(.35, .6, sash+(nz.n(hh*.12, hh*.03, 2)-.5)*.5)*.98)
    hm = sm(.40, .56, G(hair, .03*hh)+(nz.n(hh*.14, o=3)-.5)*.40); s_h = z['p_'+nm+'_s'].astype('f4') if 'p_'+nm+'_s' in z else None; st = nz.n(hh*.035, hh*.55, 2) if s_h is None else np.clip(1.15-3.2*(lambda q: q-G(q, .10*hh)+.05)(np.where(hair, s_h[..., :3].mean(-1), .12).astype(np.float32)), 0, 1); y_ = np.where(hair)[0]; dn = np.clip((np.mgrid[0:H, 0:W][0]-(y_.min() if len(y_) else 0))/max(float(np.ptp(y_)) if len(y_) else 1, 1), 0, 1); hm = hm*(.55+.45*sm(.55, 1., G(st, .012*hh)))*(.50+.72*nz.n(hh*.50, o=4)); D = locks(D, nz, hh, z, nm, hair, Fm, nm not in ('he', 'arrive'), 11) if has else D; D = np.maximum(D, bleed(nz, hm, hh, .30))
    keep = G(skin, .012*hh); D = D*(1-.96*sm(.25, .7, keep))
    if has: D = face(D, z, nm, nz, hh, g, Fm, hair, body, 40); D = hands(D, z, nm, nz, hh, g, Fm, body)
    rim = body & ~cv2.erode(body.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool); fast = np.hypot(*vel) > .04; D = splat(nz, D, hh, skin, rim, trail*3, n=60, size=.05)
    ry, rx = np.where(rim)
    if len(ry):
        P = np.stack([rx, ry], 1).astype(float); c = cg(body)
        if fast:
            b = -vel/np.hypot(*vel); back = P[((P-c)@b) > np.quantile((P-c)@b, .72)]; D = swoosh(nz, D, hh, skin, back, vel, 3)
            for k_ in range(2): q_ = back[r.integers(len(back))]; D = cloud(nz, D, hh, skin, q_+b*.45*hh, 1.1, .30); D = cloud(nz, D, hh, skin, q_+b*.12*hh, .75, .95); D = burst(nz, D, hh, skin, q_, b*1.0+np.array([0, -.15]), .55, 0)
        else:
            cand = [P[((P-c)@np.array(v)).argmax()] for v in ((1., .25), (-.8, .9))]
            for q, v, R in zip(cand, ((.75, -.30), (-.6, .4)), (1.0, .75)):
                for of, rr, de in ((.95, 1.75, .20), (.55, 1.35, .42), (.05, .95, 1.)): D = cloud(nz, D, hh, skin, q+np.array(v)*of*hh*R, rr*R, de)
                D = burst(nz, D, hh, skin, q, v, R*.45, 0)
    hid = G(al & ~vis, .02*hh); D = D*(1-sm(.3, .7, hid)); red = sm(.35, .6, G((g == 8) & vis, .02*hh)+(nz.n(hh*.1, o=2)-.5)*.2); return D, red, sm(.3, .7, G(skin & vis, .01*hh)), hh, body
def world(z, nz, night):
    """the set as pale ink and pigment on the same paper"""
    H, W = z['bg_z'].shape; im = z['nof'].astype('f4')/255; L = im.mean(-1); base = G(L, 26)+.03; det = np.clip((base-L)/base, 0, 1); d = z['nof_z']; near = np.exp(-np.clip(d-2, 0, None)/16); D = det*(.95 if night else .62)*(.35+.65*near); D = D+.10*sm(.2, .8, nz.n(260, o=3))*near
    f1, f2 = nz.n(16, o=3)-.5, nz.n(16, o=3)-.5; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); D = cv2.remap(D.astype(np.float32), xx+f1*5, yy+f2*5, cv2.INTER_LINEAR); D = .55*D+.6*G(D, 5); gap = sm(.32, .66, nz.n(330, o=3)); D *= .30+.70*gap
    bg = z['bg'].astype('f4')/255; m = (np.abs(z['bg_z']-z['nof_z']) > .05).astype(np.float32); return D, bg, m
def compose(t, seed=1):
    z = np.load(f'st/{t}.npz'); night = float(t) < 91.4; H, W = z['bg_z'].shape; nz = N(H, W, seed); paper = np.array([.925, .925, .905] if night else [.930, .865, .735], 'f4'); fib = .5*nz.n(3.2, 1.6, 1)+.5*nz.n(34, o=4); P = paper*(.955+.075*fib)[..., None]; Dw, bg, fm = world(z, nz, night); ink = np.array([1.02, .985, .93], 'f4'); A = Dw[..., None]*ink*1.15
    # lanterns: pigment dropped on wet paper, colour running past the shape
    f1, f2 = nz.n(22, o=3)-.5, nz.n(22, o=3)-.5; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); wr = lambda a, k=16: cv2.remap(a, xx+f1*k, yy+f2*k, cv2.INTER_LINEAR); c = np.clip(bg, .02, 1); c = c/np.maximum(c.max(-1, keepdims=True), .3); ab = -np.log(np.clip(c, .06, 1))*fm[..., None]*1.25; ab = np.stack([wr(ab[..., i]) for i in range(3)], -1); m2 = wr(fm); gr = (.70+.55*nz.n(60, o=4))[..., None]; far = np.stack([G(ab[..., i], 15) for i in range(3)], -1)*sm(.40, .62, nz.n(40, o=4))[..., None]; A = A*(1-.85*m2[..., None])+ab*gr+far*.55
    for nm in ('arrive', 'he', 'she'):
        if 'p_'+nm+'_a' not in z: continue
        if (z['p_'+nm+'_a'][..., 0] > 0).sum() < 60: continue
        D, red, skin, hh, body = person(z, nm, nz, night); halo = np.clip(G(body, .35*hh)*1.4, 0, 1)[..., None]; rimw = np.clip(G(skin, .10*hh)*1.6, 0, 1)*(1-sm(.3, .7, skin))*(.10+.16*nz.n(hh*.6, o=4)); D = np.maximum(D, rimw*(1-sm(.2, .6, G(body, .02*hh)))); bm = sm(.35, .65, G(body, .04*hh))[..., None]*(1-sm(.3, .7, G((z['p_'+nm+'_a'][..., 3] > z['bg_z']+.06) & (z['p_'+nm+'_a'][..., 0] > 0), .02*hh)))[..., None]; A = A*(1-.55*halo)*(1-.97*skin[..., None])*(1-.93*bm); A = A*(1-.5*np.clip(D, 0, 1)[..., None])+(np.clip(D, 0, 1.25)**1.15*2.9)[..., None]*ink; rd_ = np.maximum(red*(.55+.55*nz.n(hh*.18, o=3)), .55*G(red, .035*hh)*sm(.40, .55, nz.n(hh*.2, o=5)))[..., None]; A = A*(1-.85*red[..., None])+rd_*np.array([.16, 2.1, 1.95], 'f4')
    C = P*np.exp(-A); return (np.clip(C, 0, 1)**(1/1.0)*255).astype('u1')
if __name__ == '__main__':
    for a in sys.argv[2:]:
        t, _, s = a.partition(':'); im = compose(t, int(s or 1)); cv2.imwrite(sys.argv[1].replace('.jpg', f'_{t}.jpg'), im[..., ::-1], [1, 92]); print(a, im.mean().round(1), flush=True)
