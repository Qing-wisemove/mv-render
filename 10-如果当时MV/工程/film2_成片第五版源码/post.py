"""post.py W H : raw rgb24 pictures in -> out. Takes away the soft ground under words that are not written yet (it was laid under the whole line at once) and lays it only under what stands there."""
import sys, os, numpy as np
from PIL import Image
def rs(a, w, h, up=False): a = np.asarray(a, 'f4'); f = lambda b: np.asarray(Image.fromarray(b).resize((w, h), Image.BILINEAR if up else Image.BOX)); return f(a) if a.ndim == 2 else np.dstack([f(a[..., k].copy()) for k in range(a.shape[2])])
X = os.path.dirname(os.path.abspath(sys.argv[1])); Z = np.load(sys.argv[1]); R = Z['rows']; K = list(Z['keys']); T = {k: Z['t%d' % i].astype('f4') for i, k in enumerate(K)}; W, H = 1920, 1080; ss = lambda a, b, x: (lambda u: u*u*(3-2*u))(np.clip((x-a)/(b-a), 0, 1)); st = sys.argv[2] if len(sys.argv) > 2 else None
def bed(r, w, h):
    O = 0
    for l in (4, 5): O = O+.5*rs(rs(r, max(r.shape[1] >> l, 1), max(r.shape[0] >> l, 1)), w, h, True)
    return O
C = {}
def parts(i):
    a, x, y, w, h, tm, al, lb = R[i]; li, wt = L_[i]; k = (a, round(w, 5), round(h, 5)); pw, ph = int(round(w*W)), int(round(h*H)); x0, y0 = int(round(x*W)), int(round((1-y-h)*H))
    if k not in C: g = T[a]; C[k] = (rs(g, pw, ph), bed(g[..., 0], pw, ph))
    gs, b_all = C[k]; g = T[a]; vis = g[..., 0]*ss(0, .16, tm-g[..., 1]*12); b_new = bed(vis, pw, ph); m = np.clip(gs[..., 0]*ss(0, .16, tm-gs[..., 1]*12)*al*.95, 0, 1)*.95; q = lambda b: np.clip(b*.55, 0, 1)*wt; return x0, y0, pw, ph, li, q(b_all*ss(0, .5, tm)*al), q(b_new*al), m
L_ = [((1., (v-1)/10) if abs((v-1)/10-round((v-1)/10, 3)) < 1e-6 and round((v-1)/10, 3) in (.5, .25, .2) else (0., v/10)) for v in R[:, 7]]
def correct(im, i):
    a, *_, al, _l = R[i]
    if a == 0 or al <= .001: return im
    x0, y0, w, h, li, k0, k1, m = parts(i); c = im[y0:y0+h, x0:x0+w].astype('f4')/255; m = m[..., None]; k0, k1 = k0[..., None], k1[..., None]; col = np.array([.955, .945, .925] if li else [.035, .033, .036], 'f4'); cb = np.clip((c-col*m)/np.maximum(1-m, .25), 0, 1); f, tg = (.55, .02) if li else (.35, .93); c0 = (cb-tg*f*k0)/(1-f*k0); d = (c0*(1-f*k1)+tg*f*k1-cb)*(1-m); im = im.copy(); im[y0:y0+h, x0:x0+w] = np.clip((c+d)*255+.5, 0, 255).astype('u1'); return im
if __name__ == '__main__':
    if st: f = int(st); Image.fromarray(correct(np.asarray(Image.open(sys.argv[3]).convert('RGB')), f)).save(sys.argv[4]); sys.exit()
    n = W*H*3; i = 0; rd, wr = sys.stdin.buffer, sys.stdout.buffer
    while True:
        b = rd.read(n)
        if len(b) < n: break
        im = np.frombuffer(b, 'u1').reshape(H, W, 3); wr.write((correct(im, i) if i < len(R) else im).tobytes()); i += 1
