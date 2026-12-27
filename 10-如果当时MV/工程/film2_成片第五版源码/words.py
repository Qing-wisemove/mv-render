"""words.py : subtitles. Text comes from the owner's lrc at run time, every character appears when it is sung. The spacing obeys the film's rule: it widens while the fan opens, closes when it closes.
image: R glyph, G how far each character is written, B soft bed, A strength of the bed"""
import os, re, json, math, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.environ.get('DATA', os.path.dirname(os.path.abspath(__file__))+'/../数据')+'/'; IV, INK, DK, PA = (.98, .955, .89), (.075, .085, .11), (.05, .045, .04), (.93, .925, .905)
F = dict(k='kai.ttf', x='ZhiMangXing-Regular.ttf', l='LongCang-Regular.ttf')
# line: layout, x, y, size, spacing at start, at end, font, dark?     h row, v columns, two = the halves pushed apart, arc = along the fan
ST = [('h', .5, .895, .052, 1.10, 1.10, 'k', 0), ('v', .925, .13, .052, 1.12, 1.12, 'k', 0), ('h', .5, .895, .052, 1.12, 1.12, 'k', 0), ('h', .60, .885, .052, 1.08, 1.22, 'k', 0),
      ('h', .5, .115, .054, 1.12, 1.12, 'k', 1), ('h', .5, .895, .052, 1.10, 1.10, 'k', 0), ('h', .5, .115, .052, 1.10, 1.10, 'k', 1), ('v', .055, .16, .054, 1.14, 1.14, 'k', 0),
      ('two', .5, .115, .056, .04, .20, 'k', 1), ('two', .5, .115, .056, .20, .42, 'k', 1), ('h', .5, .895, .054, 1.10, 1.9, 'k', 0), ('two', .5, .115, .056, .20, .30, 'k', 1), ('two', .5, .115, .056, .30, .40, 'k', 1), ('v', .915, .13, .062, 1.10, 1.16, 'x', 0),
      ('h', .5, .895, .066, 1.05, 1.30, 'x', 0), ('v', .060, .12, .062, 1.10, 1.16, 'x', 0), ('h', .5, .905, .062, 1.10, 1.45, 'x', 0), ('h', .5, .115, .066, 1.2, 1.9, 'x', 0), ('h', .5, .115, .066, 1.5, 2.3, 'x', 1),
      ('h', .5, .115, .056, 1.12, 1.12, 'l', 1), ('h', .5, .895, .056, 1.10, 1.10, 'l', 1), ('h', .5, .115, .054, 1.10, 1.10, 'l', 1), ('v', .055, .16, .056, 1.14, 1.14, 'l', 0),
      ('two', .5, .905, .058, .05, .05, 'l', 0), ('two', .5, .905, .058, .05, .05, 'l', 0), ('h', .5, .895, .056, 1.12, 1.12, 'l', 0), ('two', .5, .905, .058, .05, .05, 'k', 0), ('two', .5, .905, .058, .05, .05, 'k', 0), ('h', .5, .105, .056, 1.12, 1.12, 'k', 1),
      ('h', .5, .115, .064, 1.05, 1.40, 'x', 1), ('h', .5, .110, .064, 1.10, 1.45, 'x', 0), ('h', .5, .900, .062, 1.10, 1.40, 'x', 0), ('v', .930, .11, .064, 1.15, 1.25, 'x', 0), ('v', .070, .30, .064, 1.15, 1.25, 'x', 0),
      ('h', .5, .905, .062, 1.10, 1.50, 'x', 0), ('h', .5, .115, .062, 1.10, 1.50, 'x', 1), ('v', .930, .10, .058, 1.10, 1.10, 'x', 0), ('h', .5, .115, .068, 1.3, 1.02, 'x', 1), ('h', .5, .105, .066, 1.1, 2.6, 'x', 0),
      ('h', .5, .895, .062, 1.95, 1.60, 'x', 0), ('h', .5, .895, .062, 1.75, 1.38, 'x', 0), ('h', .5, .895, .062, 1.42, 1.14, 'x', 0), ('h', .5, .895, .064, 1.20, .98, 'x', 0), ('v', .165, .22, .066, 1.12, .92, 'x', 0)]
PALE = []        # stretches with a bright picture: ink instead of ivory
SM = lambda a, b, x: (lambda u: u*u*(3-2*u))(min(max((x-a)/(b-a), 0.), 1.))
class Words:
    def __init__(s, W, H):
        s.W, s.H, s.f, s.g = W, H, {}, {}; L, tag = [], {}
        for r in open(D+'song.lrc', encoding='utf-8-sig').read().splitlines():
            m = re.match(r'\[(\d+):(\d+(?:\.\d+)?)\](.*)', r); g = re.match(r'\[(ti|ar):(.*)\]', r)
            if g: tag[g[1]] = g[2].strip()
            if m and m[3].strip() and int(m[1])*60+float(m[2]) > 13: L.append((int(m[1])*60+float(m[2]), re.sub(r'\s+', ' ', m[3].strip())))
        C = json.load(open(D+'chars.json')); assert len(L) == len(ST) == len(C), (len(L), len(ST), len(C)); s.L = [(6.3, 12.7, tag['ti'], [6.4+.42*i for i in range(4)], ('title', .055, .15, .125, 1.02, 1.02, 'x', 0)), (8.6, 12.7, tag['ar'], [8.8, 9.1], ('v', .135, .60, .042, 1.2, 1.2, 'k', 0))]
        for i, (t, w) in enumerate(L):
            c = [x[0] for x in C[i]]; e = C[i][-1][1]; n = C[i+1][0][0] if i+1 < len(L) else 295.7; T = []; j = 0
            for ch in w: T.append(None if ch == ' ' else c[j]); j += ch != ' '
            T[0] = min(T[0], n); s.L.append((c[0]-.15, min(n-.40, e+1.5), w, [q if q is not None else 0 for q in T], ST[i]))
        s.k = 0
    def glyph(s, c, px, f):
        k = (c, px, f)
        if k not in s.g:
            if (px, f) not in s.f: s.f[px, f] = ImageFont.truetype(D+'font/'+F[f], px*2)
            q = int(px*1.7); g = Image.new('L', (q*2, q*2), 0); ImageDraw.Draw(g).text((q, q), c, font=s.f[px, f], fill=255, anchor='mm', stroke_width=max(int(px*(.03 if f != 'x' else .034)), 0), stroke_fill=255); s.g[k] = np.asarray(g.resize((q, q), Image.BOX), 'f4')/255
        return s.g[k]
    def place(s, w, z, u):
        k, x, y, q, a, b, f, _ = z; W, H = s.W, s.H; px = q*H; sp = (a+(b-a)*u)*px; O = []; n = len(w)
        if k == 'h': sp = min(sp, .90*W/max(n-1, 1)); O = [(x*W+(i-(n-1)/2)*sp, y*H) for i in range(n)]
        elif k == 'two':
            p = w.split(' ') if ' ' in w else (w[:(n+1)//2], w[(n+1)//2:]); g = (a+(b-a)*u)*W/2; r = px*1.12; m = len(p[0]); O = [(x*W-g-(m-1-i)*r-r/2, y*H) for i in range(m)]
            if ' ' in w: O.append((0, 0))
            O += [(x*W+g+i*r+r/2, y*H) for i in range(len(p[1]))]
        elif k in ('v', 'title'):
            cols = w.split(' ') if ' ' in w else ([w] if n < 9 else [w[:(n+1)//2], w[(n+1)//2:]]); d = -1 if x > .5 else 1
            for j, c in enumerate(cols): O += [(x*W+d*(j if x > .5 else j)*px*1.55*(1 if x > .5 else 1), y*H+px/2+i*sp+j*px*.8) for i in range(len(c))]+([(0, 0)] if ' ' in w and j < len(cols)-1 else [])
            if x <= .5 and len(cols) > 1: X = sorted({o[0] for o in O if o[0]}); O = [((X[0]+X[-1]-o[0]) if o[0] else 0, o[1]) for o in O]
        return O
    def at(s, t):
        A = [(a, b, w, T, z) for a, b, w, T, z in s.L if a <= t < b+.45]
        if not A: return None
        W, H = s.W, s.H; R = np.zeros((H, W), 'f4'); G = np.zeros((H, W), 'f4'); lv = 0; dark = 0
        for a, b, w, T, z in A:
            px = int(round(z[3]*H)); O = s.place(w, z, SM(a, b+.3, t)); dark = any(p <= t < r for p, r in PALE) and not (z[2] > .8 and 70.3 < t < 77); lv = min(max((t-b)/.45, 0), 1)
            for c, tt, (x, y) in zip(w, T, O):
                v = min(max((t-tt+.10)/.34, 0), 1)
                if c == ' ' or v <= 0: continue
                g = s.glyph(c, px, z[6]); q = g.shape[0]; X, Y = int(round(x-q/2)), int(round(y-q/2)); x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X+q, W), min(Y+q, H)
                if x1 > x0 and y1 > y0: m = g[y0-Y:y1-Y, x0-X:x1-X]; M = R[y0:y1, x0:x1]; k = m > M; M[k] = m[k]; G[y0:y1, x0:x1][k] = v
        k = 4; px = max(z[3] for *_, z in A)*H; bed = Image.fromarray(np.uint8(np.clip(R*np.clip(G*1.5, 0, 1), 0, 1)*255)).resize((W//k, H//k), Image.BOX).filter(ImageFilter.GaussianBlur(px*.36/k)).resize((W, H), Image.BILINEAR); bd = np.clip(np.asarray(bed, 'f4')/255*2.3, 0, 1)
        s.k += 1; return s.k, np.uint8(np.stack([R, G, bd, bd], -1)*255).copy(), 1., lv, INK if dark else IV, PA if dark else DK
