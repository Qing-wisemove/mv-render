"""tai.py : 铜雀台 as an ink painting for the clouds at 第31句. No writing: three towers on high terraces joined by flying galleries, the bronze bird on the ridge,
two faint figures behind the lattice of the one lit hall. R ink, G lamplight. PIL and numpy only"""
import os, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); S = 1536
def paint():
    from PIL import Image, ImageDraw, ImageFilter
    r = np.random.default_rng(210); K = 2; n = S*K
    lay = {k: Image.new('L', (n, n), 0) for k in ('far', 'wall', 'roof', 'line', 'lamp')}; D = {k: ImageDraw.Draw(v) for k, v in lay.items()}; P = lambda q: [(float(x)*n, float(y)*n) for x, y in q]
    def roof(cx, y, w, h, up, k='roof', v=235):
        t = np.linspace(0, 1, 40); rw = w*.20; X = rw+(w/2-rw)*t; Y = y+h*(1-(1-t)**1.8)-up*t**5
        top = np.concatenate([np.stack([cx-X[::-1], Y[::-1]], 1), np.stack([cx+X, Y], 1)]); x2 = np.linspace(w/2, -w/2, 60); bot = np.stack([cx+x2, y+h+.10*h-(up+.06*h)*np.abs(x2/(w/2))**5], 1); D[k].polygon(P(np.concatenate([top, bot])), fill=v)
        D[k].line(P([(cx-rw-.006, y-.001), (cx+rw+.006, y-.001)]), fill=255, width=int(.0052*n)); [D[k].line(P([(cx+s*(rw+.002), y), (cx+s*(rw+.012), y-.010)]), fill=255, width=int(.004*n)) for s in (-1, 1)]
        for q in np.linspace(-.92, .92, int(w*150)): a = np.linspace(0, 1, 10); xx = cx+q*(rw+(w/2-rw)*a); yy = y+h*(1-(1-a)**1.8)-up*a**5*abs(q)**5; D['line'].line(P(np.stack([xx, yy], 1)), fill=90, width=max(int(.0009*n), 1))
        return y+h
    def hall(cx, y, w, h, lit=0, k='wall'):
        D[k].rectangle(P([(cx-w/2, y), (cx+w/2, y+h)]), fill=95); m = max(int(w/.026), 3)
        for i in range(m+1): x = cx-w/2+w*i/m; D['line'].line(P([(x, y), (x, y+h)]), fill=215, width=int(.0030*n))
        D['line'].line(P([(cx-w/2-.012, y+h), (cx+w/2+.012, y+h)]), fill=230, width=int(.0040*n)); D['line'].line(P([(cx-w/2-.010, y+h*.70), (cx+w/2+.010, y+h*.70)]), fill=150, width=int(.0018*n))
        if lit: D['lamp'].rectangle(P([(cx-w*.36, y+h*.10), (cx+w*.36, y+h*.96)]), fill=int(255*lit))
    def terrace(cx, y, w0, w1, h):
        D['wall'].polygon(P([(cx-w0/2, y), (cx+w0/2, y), (cx+w1/2, y+h), (cx-w1/2, y+h)]), fill=150); D['line'].line(P([(cx-w0/2-.008, y), (cx+w0/2+.008, y)]), fill=235, width=int(.005*n))
        for i in range(1, 16): a = i/16; w = w0+(w1-w0)*a; D['line'].line(P([(cx-w/2, y+h*a), (cx+w/2, y+h*a)]), fill=int(70*(1-a)), width=max(int(.0008*n), 1))
    def tower(cx, y, w, levels, step, lit):
        for i in range(levels):
            W = w*(.56+.44*i/(levels-1)); y = roof(cx, y, W, step*.52, step*.20); hall(cx, y, W*.60, step*.52, lit if i == levels-1 else 0); y += step*.52
        return y
    def gallery(x0, y0, x1, y1):
        t = np.linspace(0, 1, 40); c = np.stack([x0+(x1-x0)*t, y0+(y1-y0)*t-.030*np.sin(np.pi*t)], 1)
        for d, v, q in ((0, 235, .0075), (-.026, 150, .0022), (-.047, 235, .0105)): D['roof' if d < -.03 else 'line'].line(P(c+[0, d]), fill=v, width=int(q*n))
        for i in range(0, 40, 3): D['line'].line(P([c[i], c[i]+[0, -.045]]), fill=200, width=int(.0022*n))
    a = tower(.50, .150, .37, 4, .092, 1.); terrace(.50, a, .33, .45, .34); b = tower(.165, .335, .21, 3, .066, .55); terrace(.165, b, .19, .28, .36); c = tower(.845, .365, .20, 3, .062, .55); terrace(.845, c, .18, .27, .36)
    gallery(.26, b+.012, .345, a+.012); gallery(.655, a+.012, .755, c+.012)
    # the bronze bird, wings up, on the highest ridge
    B = [(.500, .147), (.492, .128), (.478, .118), (.462, .100), (.470, .103), (.455, .080), (.470, .092), (.468, .070), (.483, .092), (.494, .104), (.500, .094), (.4965, .080), (.501, .071), (.507, .073), (.514, .0765), (.507, .080), (.508, .094), (.512, .104), (.522, .092), (.536, .070), (.534, .092), (.549, .080), (.535, .103), (.543, .100), (.526, .118), (.510, .128)]; D['roof'].polygon(P(B), fill=255); D['line'].line(P([(.5, .150), (.5, .120)]), fill=255, width=int(.004*n))
    # two figures behind the lattice
    yb = a-.004
    for x, s in ((.470, 1), (.522, -1)):
        D['line'].ellipse(P([(x-.0058, yb-.0385), (x+.0058, yb-.0265)]), fill=235); D['line'].ellipse(P([(x-.0040-s*.002, yb-.0455), (x+.0040-s*.002, yb-.0375)]), fill=235); D['line'].polygon(P([(x-.006, yb-.026), (x+.006, yb-.026), (x+.013, yb), (x-.013, yb)]), fill=225)
    A = {k: np.asarray(v.resize((S, S), Image.LANCZOS), 'f4')/255 for k, v in lay.items()}; blur = lambda a, s: np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1)*255)).filter(ImageFilter.GaussianBlur(s)), 'f4')/255
    def noise(c): a = Image.fromarray(np.uint8(r.random((c, c))*255)).resize((S, S), Image.BICUBIC); return np.asarray(a, 'f4')/255
    w1, w2, w3 = noise(6), noise(15), noise(34); wash = w1*.55+w2*.30+w3*.15
    ink = np.maximum.reduce([A['wall']*(.34+.62*wash), A['roof']*(.70+.42*wash), A['line']*.86]); pool = np.clip(blur(A['roof'], 2.)-blur(A['roof'], 9.), 0, 1); ink = np.clip(ink*.88+pool*.35+.22*blur(ink, 5.)+.20*blur(ink, 26.), 0, 1)
    y = np.linspace(0, 1, S)[:, None]; fade = np.clip((.80-y+.50*(wash-.5))/.36, 0, 1); fade = fade*fade*(3-2*fade); x = np.linspace(0, 1, S)[None]; side = np.clip(np.minimum(x, 1-x)/.05+(w2-.5)*.8, 0, 1)
    lamp = np.clip(A['lamp']*(1-.9*np.clip(A['line']*1.3, 0, 1))+.55*blur(A['lamp'], 16.)+.35*blur(A['lamp'], 48.), 0, 1); return np.uint8(255*np.clip(np.dstack([ink*fade*side, lamp*fade, 0*ink]), 0, 1))
def tex(s):
    import moderngl as mg
    if not hasattr(s, 'tai_'): a = paint()[::-1].copy(); t = s.c.texture((S, S), 3, a.tobytes(), alignment=1); t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.repeat_x = t.repeat_y = False; t.anisotropy = 8.; s.tai_ = t
    return s.tai_
if __name__ == '__main__':
    from PIL import Image; import sys; a = paint().astype('f4')/255; bg = np.array([.78, .82, .84]); c = bg*(1-a[..., :1]*.85)+np.array([.05, .07, .10])*a[..., :1]*.85+np.array([1., .55, .2])*a[..., 1:2]*.6; Image.fromarray(np.uint8(np.clip(c, 0, 1)*255)).resize((900, 900)).save(sys.argv[1])
