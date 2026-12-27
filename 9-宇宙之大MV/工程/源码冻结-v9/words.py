"""Subtitles. The words come from the owner's song.lrc at run time; this file only holds layout and motion."""
import re, json, math, os, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); CELL = 192; CELLS = 18
EXT = D + '/../素材/外部/'
FONTS = dict(song=(next(f for f in (D + '/../素材/NotoSerifSC-VF.ttf', 'C:/Windows/Fonts/NotoSerifSC-VF.ttf') if os.path.exists(f)), 1.0), kai=(EXT + 'LXGW.ttf', 1.04), ma=(EXT + 'MaShan.ttf', 1.14), mang=(EXT + 'ZhiMang.ttf', 1.26), cang=(EXT + 'LongCang.ttf', 1.24), liu=(EXT + 'LiuJian.ttf', 1.26))
FACE = ['ma', 'ma', 'ma', 'ma', 'ma', 'ma', 'ma', 'song', 'ma', 'ma', 'ma', 'ma', 'ma', 'ma', 'ma', 'song', 'ma', 'ma', 'song', 'song', 'ma', 'ma', 'ma', 'ma']      # one hand for every personal line, printed type only where the universe speaks
def ss(a, b, x): x = min(max((x - a) / (b - a), 0.), 1.); return x * x * (3 - 2 * x)
W_, ST, FR, IC, PE, BL, WET, CUT = 0, 1, 2, 3, 4, 5, 6, 7
ICE, STAR, GOLD, DARK = (.86, .95, 1.05), (1.0, .98, .93), (1.15, .98, .74), (.05, .10, .17)
import film_paths as fp
class Words:
    def __init__(s, E):
        L = [(int(m[1]) * 60 + float(m[2]), m[3].strip()) for m in re.finditer(r'\[(\d+):([\d.]+)\](.*)', open(D + '/../素材/song.lrc', encoding='utf8').read())]
        s.L = [x for x in L if x[0] > 35]; s.C = json.load(open(D + '/../数据/chars.json')); s.title = '宇宙之大'; s.cred = ['词曲 许嵩', '编曲 洪敬尧']
        need = {('ma', c) for c in s.title} | {('song', c) for c in ''.join(s.cred) + '●'} | {(FACE[i], c) for i, x in enumerate(s.L) for c in x[1]}
        need = sorted(x for x in need if not x[1].isspace()); assert len(need) <= CELLS * CELLS, len(need); s.ix = {k: i for i, k in enumerate(need)}; A = np.zeros((CELL * CELLS, CELL * CELLS, 2), np.uint8); F = {}
        for n, (f, k) in FONTS.items():
            F[n] = ImageFont.truetype(f, int(CELL / 1.5 * k))
            if n == 'song': F[n].set_variation_by_axes([560])
        for (n, c), i in s.ix.items():
            im = Image.new('L', (CELL, CELL)); dr = ImageDraw.Draw(im); l, t, r, b = dr.textbbox((0, 0), c, font=F[n], anchor='mm') if n != 'song' else (0, 0, 0, 0); dr.text((CELL / 2 - (l + r) / 2, CELL / 2 - ((t + b) / 2 if c not in '一二' and n != 'song' else 0)), c, font=F[n], fill=255, anchor='mm'); b = np.clip(np.asarray(im.filter(ImageFilter.GaussianBlur(15)), float) * 1.7, 0, 255)
            y, x = divmod(i, CELLS); A[y*CELL:(y+1)*CELL, x*CELL:(x+1)*CELL] = np.stack([np.asarray(im), b.astype(np.uint8)], -1)
        E.load_text(A, CELLS); s.plan()
    def plan(s):
        s.P = []; n = len(s.L)
        for i, (t, tx) in enumerate(s.L):
            end = max(s.C[i][-1][1] + 1.6, s.C[i][-1][0] + 1.4); nx = s.L[i + 1][0] - (.35 if i not in (2, 3, 20, 21) else .85) if i + 1 < n else 260.5; s.P.append((t - .3, min(end, nx)))
    def g(s, Q, c, x, y, z, a, rv, st, col, rot=0., seed=0., flip=0, sx=1., sy=1., dark=.45): Q.append((x, y, z, rot, s.ix[(s.f, c)], a, rv, st, seed, flip, sx, sy, *col, dark))
    def row(s, i, y, z, gap=1.18, x=0., parts=None):
        """positions for a line written in one row; blanks in the lyric become half a cell"""
        tx = s.L[i][1]; w = [gap * (.7 if c.isspace() else 1.) for c in tx]; tot = sum(w); X, P = -tot / 2, []
        for c, d in zip(tx, w):
            if not c.isspace(): P.append((c, x + (X + d / 2) * z * 2, y))
            X += d
        return P
    def quads(s, t):
        Q = []; s.f = 'ma'; s.wet = True; s.wet0 = 0
        if 22.6 < t < 34.2:
            for k, c in enumerate(s.title):
                a = ss(23.2 + k * .55, 24.9 + k * .55, t) * (1 - ss(31.6 + k * .2, 33.4 + k * .2, t)); x = (-.93, -.53, .53, .93)[k]; s.g(Q, c, x, .44, .105, a, a, W_, STAR, seed=k); s.g(Q, c, x + .006 * math.sin(t * 1.3 + k), -.64, .105, a * .34, a, ST, STAR, seed=k, flip=1, sy=1.25, dark=0)
            s.f = 'song'
            for r, w in enumerate(s.cred):
                for k, c in enumerate(w.replace(' ', '')): a = ss(26.4, 28, t) * (1 - ss(31.2, 32.6, t)); s.g(Q, c, (-.73 if r == 0 else .73) + (k - 2) * .070, .23, .027, a, a, W_, ICE, dark=.2)
        s.wet0 = len(Q)
        for i, (a, b) in enumerate(s.P):
            if not a - .2 <= t <= b + (1.2 if i != 6 else 2.2): continue
            s.f = FACE[i]; ch = s.C[i]; n = len(ch); out = 1 - ss(b - .5, b + .3, t); hi = [ss(c[0] - .22, c[0] + .30, t) for c in ch]
            if i < 2:                                    # quiet water: plain, steady
                for k, (c, x, y) in enumerate(s.row(i, (.57, .82)[i], .050, 1.18)): s.g(Q, c, x, y, .050, out, hi[k], W_, (1.12, 1.12, 1.10), seed=k, dark=(2.2, 1.6)[i])
            elif i < 4:                                  # rained on; one word stays dry from beginning to end and is the last to go
                dry = 5 if i == 2 else 7; hold = 1 - ss(b + .15, b + .75, t)
                for k, (c, x, y) in enumerate(s.row(i, .60, .050, 1.18)):
                    d = k == dry; wet = 0. if d else ss(ch[k][0] + .3, ch[k][0] + 3.2, t); s.g(Q, c, x, y, .050, hold if d else out, hi[k], W_ if d else WET, STAR, seed=k + wet * .999 if not d else k, dark=.8)
            elif i == 4:                                 # the ring lifts each word as it passes under it
                Rr = fp.ring(t)
                for k, (c, x, y) in enumerate(s.row(i, -.76, .046)): d = math.hypot(x, y) - Rr; up = math.exp(-(d / .09) ** 2); s.g(Q, c, x, y + .045 * up, .046 * (1 + .12 * up), out, hi[k], FR, (1.2 + up, 1.18 + up, 1.12 + up), rot=.16 * up * (1 if k % 2 else -1), seed=k, dark=2.4)
            elif i == 6:                                 # the last word leans until the shutter has fired, then the whole line leaves with the photograph
                sc, an = fp.print_(t); p = s.row(i, .80, .046)
                for k, (c, x, y) in enumerate(p):
                    lean = .30 * (1 - ss(91.95, 92.12, t)) if k == n - 1 else 0.; q = -an; X, Y = (x * math.cos(q) - y * math.sin(q)) * sc, (x * math.sin(q) + y * math.cos(q)) * sc; s.g(Q, c, X, Y, .046 * sc, 1 - ss(94.6, 95.3, t), hi[k], W_, (1.2, 1.18, 1.12), rot=q - lean, seed=k, dark=2.2)
            elif i < 8:                                  # gathered from points of light
                for k, (c, x, y) in enumerate(s.row(i, -.76, .046)): s.g(Q, c, x, y, .046, out, hi[k], FR, (1.2, 1.18, 1.12), seed=k, dark=2.4)
            elif i == 9:                                 # pressed into the snow; a small ball rolls over it, fills it, waits at the end and drops
                p = s.row(i, .78, .052, 1.18); x0, x1 = p[0][1] - .16, p[-1][1] + .12; r0 = b - 1.75; u = min(max((t - r0) / 1.30, 0.), 1.); u = u * u * (3 - 2 * u); bx = x0 + (x1 - x0) * u; br = .012 + .024 * u; fall = max(t - (r0 + 1.30), 0.)
                for k, (c, x, y) in enumerate(p): s.g(Q, c, x, y, .052, 1 - ss(x - .02, x + .05, bx) if t > r0 else 1., hi[k], CUT, (1.15, 1.2, 1.3), seed=k, dark=2.8)
                if t > r0 and fall < .34: s.f = 'song'; s.g(Q, '●', bx + .03 * fall, s.row(i, .78, .052, 1.18)[0][2] + .050 + br * .30 - 2.6 * fall * fall, br * .80, ss(r0, r0 + .12, t) * (1 - ss(0., .10, fall)), 1., W_, (.80, .86, .98), rot=-(bx - x0) / br, seed=3, dark=1.6)
            elif i < 12:                                 # frost
                dk = i == 8
                for k, (c, x, y) in enumerate(s.row(i, (.80, .80, .66, -.74)[i - 8], .050, 1.18)): s.g(Q, c, x, y, .050, out, hi[k], IC, (1.25, 1.3, 1.35), seed=k, dark=2.6 if dk else 1.3)
            elif i < 16:                                 # columns: they part with the floe, or go with the wind that takes the photograph
                left = i % 2 == 0; m = 8; z = .047; gust = max(t - 176.05, 0.) if i == 14 else 0.; gap = .20 * ss(157.6, 162.5, t) if i == 12 else 0.
                for k, c in enumerate(s.L[i][1].replace(' ', '')):
                    q, r = divmod(k, 8); x = (-1.27 - q * .15) if left else (1.42 - q * .15); y = .70 - r * .152 - q * .10; rr = 0.
                    if gap: x += gap * (.9 if q == 0 else -.35); y += gap * (-.16 if q == 0 else .22); rr = gap * (-.38 if q == 0 else .30)
                    if gust: g_ = max(gust - .035 * (7 - r) - .05 * q, 0.); x += 1.5 * g_ ** 1.9; y += .5 * g_ ** 1.3 + .10 * math.sin(g_ * 9. + k); rr -= 2.4 * g_ ** 1.3
                    s.g(Q, c, x, y, z * (1.12 if i in (12, 13) else 1.), (out if i != 14 else 1 - ss(176.7, 177.7, t)) * ss(a, a + .8, t), hi[k], PE, (0., 0., 0.) if i == 13 else (.95, 1.02, 1.12), rot=rr, seed=k, dark=9. if i == 13 else 6. if i == 12 else 1.5)
            elif i == 16:                                # afloat
                for k, (c, x, y) in enumerate(s.row(i, .62, .046)): v = t * 1.9 - x * 3.1; s.g(Q, c, x, y + .030 * math.sin(v) + .012 * math.sin(v * 2.3 + 1.), .046, out, hi[k], W_, (1.3, 1.26, 1.18), rot=-.10 * math.cos(v), seed=k, dark=1.7)
            elif i == 17:                                # inside the ring of moons
                for k, (c, x, y) in enumerate(s.row(i, .36, .039)): s.g(Q, c, x, y, .039, out, hi[k], W_, STAR, seed=k, dark=.9)
            elif i in (18, 19):                          # two halves meet, then drift apart
                near = ss(a, s.C[18][-1][0], t); 
                for k, (c, x, y) in enumerate(s.row(i, -.76, .046)): sd = -1 if k < n / 2 else 1; off = (.16 * (1 - near)) if i == 18 else .05 + .30 * ss(s.C[19][0][0], b + .3, t); s.g(Q, c, x + sd * off, y + sd * off * .10, .046, out, hi[k], FR if i == 18 else W_, GOLD if (i == 18) else STAR, seed=k, dark=1.6)
            elif i < 22:                                 # lit windows; at the end they are put out one by one, and one is forgotten
                e0 = b - .95
                for k, (c, x, y) in enumerate(s.row(i, .60, .046)):
                    off = e0 + .055 * k if k < n - 1 else b + .55; on = 1 - ss(off, off + .05, t); fl = 1. if k < n - 1 or t < off - .30 else .55 + .45 * (math.sin(t * 60.) > 0); s.g(Q, c, x, y, .046, on * fl, hi[k], W_, (1.55, 1.12, .62), seed=k, dark=.9)
            elif i == 22:                                # written in blowing snow
                for k, (c, x, y) in enumerate(s.row(i, .60, .046)): go = 1 - ss(b - .9 + k * .03, b + .5 + k * .03, t); s.g(Q, c, x, y, .046, 1., hi[k] * go, BL, (1.05, 1.06, 1.1), seed=k, dark=.9)
            else:                                        # the last line goes out word by word; what is left is one white point, and it falls onto the crystal
                p = s.row(i, .74, .046)
                for k, (c, x, y) in enumerate(p): nx = ch[k + 1][0] if k + 1 < n else ch[k][1]; q = 1 - ss(256.2 + k * .16, 256.9 + k * .16, t); s.g(Q, c, x, y, .046, q, hi[k], FR if hi[k] < .98 else W_, mixc(GOLD, STAR, ss(nx, nx + 1.2, t)), seed=k, dark=1.4)
                t1 = 256.2 + (n - 1) * .16 + .35; u = min(max((t - t1) / 1.55, 0.), 1.)
                if t > t1 - .2 and u < 1.: e = u * u * (3 - 2 * u); fx, fy = fp.flake(t); X = p[-1][1] + (fx - p[-1][1]) * e; Y = .74 + (fy - .74) * e + .10 * math.sin(math.pi * e); s.f = 'song'; s.g(Q, '●', X, Y, .013 * (1 - .35 * e), ss(t1 - .2, t1, t), 1., W_, (2.2, 2.3, 2.5), seed=1, dark=0)
        if s.wet: s.mirror(Q, t)
        return Q
    def mirror(s, Q, t):
        """every word that stands over water gets its image: mirrored in the horizon line of the shot, also when the camera is tilted"""
        h = fp.horizon(t)
        if h is None: return
        a, hy, k = h; k *= ss(.955, .998, abs(math.cos(a))); nx, ny = math.sin(a), math.cos(a); E = []
        for q in Q[s.wet0:]:
            x, y, z, rot = q[:4]; al, rv, st, sd, flip, sx, sy = q[5:12]; col = q[12:15]
            if flip or al * rv <= 0 or max(col) <= 0: continue
            d = nx * x + ny * y - hy; E.append((x - 2 * d * nx, y - 2 * d * ny, z, -2 * a - rot, q[4], al * k, rv, ST, sd, 1, sx, sy * 1.12, col[0] * .80, col[1] * .92, col[2] * 1.02, 0.))
        Q.extend(E)
def mixc(a, b, k): return tuple(p + (q - p) * k for p, q in zip(a, b))
