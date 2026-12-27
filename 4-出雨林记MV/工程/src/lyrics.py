"""Lyrics that get soaked as the song goes on. First verse: printed characters with a few drops on them; then more water, trickles,
strokes washed away and held by drops instead; second chorus: nothing but drops; last part: the rain itself, lit where it falls through the shape.
At the end of a line the water lets go. Where the song bends an idiom the usual word lands first, falls, and his word lands instead.
frame(t) -> dict(d = drops [x, y, streak, radius, r, g, b, a] in 1920x1080 pixels, shade = (alpha strip, top), text = small RGBA text or None)"""
import json, os, numpy as np
from math import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = os.path.dirname(os.path.abspath(__file__)); D = D if os.path.exists(D+'/lines.json') else D+'/../数据'
LINES = json.load(open(D+'/lines.json', encoding='utf8')); PX = 66; GAP = .17; Y0 = 958; W = 1920; SS = 4
FN = {k: ImageFont.truetype(D+'/%s.ttf' % n, int(PX*s*SS)) for k, n, s in (('serif', 'black', 1.), ('sans', 'sans', .95), ('brush', 'brush', 1.24))}; FT = ImageFont.truetype(D+'/black.ttf', 50*SS); FS = ImageFont.truetype(D+'/serif.ttf', 24); FC = ImageFont.truetype(D+'/black.ttf', 26*SS)
sm = lambda a, b, x: (lambda q: q*q*(3-2*q))(np.clip((x-a)/(b-a), 0., 1.))
WHO = {12: 'sans', 15: 'sans', 22: 'sans', 25: 'sans', 27: 'sans'}
SWAP = {1: {'陆': '录'}, 7: {'难': '莫'}, 17: {'难': '莫'}, 9: {'北': '南'}, 19: {'北': '南'}, 10: {'小': '大'}, 20: {'小': '大'}, 12: {'冷': '热'}, 22: {'冷': '热'}, 27: {'自': '必'}}     # what everyone says -> what he wrote
SIDE = {5: ('此恨绵绵', 45.0, 48.6), 29: ('仰人鼻息', 219.8, 221.7), 31: ('铁肩担道义', 232.6, 236.0), 32: ('妙手著文章', 238.4, 242.0), 34: ('一万年太久', 246.9, 250.2), 35: ('秉笔直书', 251.6, 255.6)}
INK = {7: '难名', 17: '难名'}; WIPE = {7: '私心', 17: '私心'}; G = 1500.
def font_of(n, i, text, c):
    if n in WHO: return 'sans'
    if n in (6, 16): return 'brush'
    if n == 35 and '“' in text and text.index('“') <= i: return 'brush' if c not in '“”' else 'serif'
    return 'serif'
PTS = {}
def drops(c, f, step=2.75, hollow=False):
    """centres (relative to the middle of the character) and radii of the drops that hold its shape"""
    k = (c, id(f), step, hollow)
    if k in PTS: return PTS[k]
    b = f.getbbox(c); w, h = b[2]-b[0]+8*SS, int(f.size*1.5); im = Image.new('L', (w, h), 0); ImageDraw.Draw(im).text((4*SS-b[0], h//2), c, 255, f, anchor='lm'); A = np.asarray(im, np.float32)/255
    if hollow: A = np.clip(A-np.asarray(im.filter(ImageFilter.MinFilter(9)), np.float32)/255, 0, 1); step = 3.4
    r = np.random.default_rng(sum(map(ord, c))); cov = np.asarray(Image.fromarray((A*255).astype(np.uint8)).filter(ImageFilter.BoxBlur(step*SS*.42)), np.float32)/255; s = step*SS; gy, gx = np.meshgrid(np.arange(s/2, h, s*.88), np.arange(s/2, w, s), indexing='ij'); gx = gx+(np.arange(gx.shape[0]) % 2)[:, None]*s*.5; p = np.stack([gx.ravel(), gy.ravel()], 1)+r.normal(0, s*.15, (gx.size, 2)); ix = np.clip(p.astype(int), 0, [w-1, h-1]); v = cov[ix[:, 1], ix[:, 0]]; ok = v > .30; p, v = p[ok], v[ok]
    PTS[k] = ((p-[w/2, h/2])/SS, step*(.36+.17*np.clip(v, 0, 1))*r.uniform(.86, 1.14, len(p)), r.random((len(p), 4)), (b[2]-b[0])/SS); return PTS[k]
def fall(P, R, U, cx, cy, t, t0, t1, col=(1., 1., 1.), a=1., hold=None):
    """drops land from t0 on, let go from t1 on. col may be per drop"""
    land = t0+.22*U[:, 0]**1.3; q = t-land; y = P[:, 1]+cy; x = P[:, 0]+cx; v = 820+520*U[:, 1]; up = np.maximum(-q, 0)*v; st = np.where(q < 0, 15+16*U[:, 1], 0.); al = np.where(q < 0, .60*np.clip(1-up/170, 0, 1), 1.); k = np.clip(q/.30, 0, 1); al = al*(1+.55*np.exp(-np.maximum(q, 0)*7)*(q >= 0)); rad = R*(1+.10*np.exp(-np.maximum(q, 0)*9)*np.sin(np.maximum(q, 0)*40)*(q >= 0)); y = y-up
    al = al*(.90+.10*np.sin(t*(3+4*U[:, 2])+U[:, 3]*6.3))
    go = t1+.42*U[:, 2]**.8+.10*(1-np.clip((P[:, 1]+PX/2)/PX, 0, 1)); d = np.maximum(t-go, 0); sag = np.clip((t-t1)/.25, 0, 1)*1.6*U[:, 3]; f = .5*G*(.7+.6*U[:, 1])*d*d; y = y+f+sag*(d == 0); st = st+np.minimum(G*d*.030, 46)*(d > 0); al = al*np.where(d > 0, np.clip(1-f/230, 0, 1)*.85, 1.)
    c = np.broadcast_to(np.asarray(col, float), (len(P), 3)); o = np.c_[x, y, st, np.where(d > 0, rad*.86, rad), c, al*a]; return o[al > .012]
LAY = {}
def layout(l):
    n = l['n']
    if n in LAY: return LAY[n]
    x = 0; o = []; k = 0; tx = l['text']; ch = l['chars']
    for i, c in enumerate(tx):
        if c == ' ': x += PX*.60; continue
        t = ch[k][1]; k += 1; f = font_of(n, i, tx, c); adv = PX*(1+GAP) if c not in '“”' else PX*.55; o.append([c, t, x+adv/2, f, SWAP.get(n, {}).get(c), i]); x += adv
    for j in range(1, len(o)): o[j][1] = max(o[j][1], o[j-1][1]+.05)                 # never two characters on the same instant
    for q in o: q[2] += (W-x)/2
    LAY[n] = (o, x); return LAY[n]
COOL = np.array([.86, .94, 1.]); H = 260; TOP = Y0-130
_r = np.random.default_rng(0); _b = lambda h, w, sx, sy: np.asarray(Image.fromarray((_r.random((h//sy, w//sx))*255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32)/255
NZ = _b(H, W, 2, 2)*.55+_r.random((H, W)).astype(np.float32)*.45                      # grain of the beating rain
q_ = _b(H, W, 26, 20)*.55+_b(H, W, 5, 60)*.45; ER = ((q_-q_.min())/np.ptp(q_)).astype(np.float32); ER = np.argsort(np.argsort(ER[::2, ::4], None)).reshape(H//2, W//4).astype(np.float32)/(H//2*(W//4)); ER = np.asarray(Image.fromarray(ER).resize((W, H), Image.BICUBIC))   # which part of a stroke is washed out first (uniform 0..1)
CV = (.45+_r.random(W//3+1)).repeat(3)[:W].astype(np.float32)
def wet(n): return float(np.interp(n, [1, 5, 6, 10, 11, 15, 16, 20, 21], [.02, .14, .22, .40, .50, .66, .74, .90, 1.]))
def flow(n): return float(np.interp(n, [25, 26, 28, 33, 35], [0., .15, .24, .36, .16]))
GL = {}
def glyph(c, f):
    """1:1 picture of the character, for the printed part and for rain falling through its shape"""
    k = (c, id(f))
    if k not in GL: b = f.getbbox(c); w = b[2]-b[0]+16*SS; im = Image.new('L', (w, H*SS), 0); ImageDraw.Draw(im).text((8*SS-b[0], H*SS//2), c, 255, f, anchor='lm'); GL[k] = np.asarray(im.resize((w//SS, H), Image.LANCZOS), np.float32)/255
    return GL[k]
def at(M, x, y): h, w = M.shape; i, j = np.round(x).astype(int), np.round(y).astype(int); ok = (i >= 0) & (i < w) & (j >= 0) & (j < h); o = np.zeros(len(i), np.float32); o[ok] = M[j[ok], i[ok]]; return o
def blit(A, s, cx, dy=0):
    h, w = s.shape; x0 = int(round(cx-w/2)); c, d = max(x0, 0), min(x0+w, W); s = s[:, c-x0:d-x0]; dy = int(dy)
    if dy: s = np.roll(s, dy, 0)
    A[:, c:d] = np.maximum(A[:, c:d], s)
def beads(c, f, w, seed):
    """larger drops sitting on the strokes; some run down and leave a wet line"""
    P, R, U, cw = drops(c, f); r = np.random.default_rng(seed*31+ord(c)); n = int(5+24*min(w, .75)); k = r.choice(len(P), min(n, len(P)), replace=False); return P[k]+r.normal(0, .8, (len(k), 2)), r.uniform(1.8, 3.3+1.3*min(w*1.6, 1), len(k)), r.random((len(k), 4))
def frame(t):
    Q = []; SH = np.zeros((H//4, W//4), np.float32); PR = np.zeros((H, W), np.float32); used = False
    for j, l in enumerate(LINES):
        nx = LINES[j+1]['t0'] if j+1 < len(LINES) else 1e9; e = min(max(l['end'], l['chars'][-1][1]+.35)+.70, max(nx-.62, l['chars'][-1][1]+.28))
        if not l['chars'][0][1]-.30 <= t < e+1.15: continue
        used = True; o, _ = layout(l); n = l['n']; tx = l['text']; S = np.zeros((H//4, W//4), np.float32); A = np.zeros((H, W), np.float32); out = 1-float(sm(e, e+.55, t)); wt = None; w = wet(n); fl = flow(n)
        if n in WIPE: t1 = o[-1][1]+.55; x0, x1 = o[-2][2]-42, o[-1][2]+70; wx = x0+(x1-x0+30)*float(sm(t1, t1+.40, t)); wt = t1
        for c, tc, cx, f, alt, i in o:
            F_ = FN[f]; hollow = n == 20 and i >= tx.index('如'); P, R, U, cw = drops(c, F_, hollow=hollow); t0 = tc-.10; t1 = e+.16*(cx-960)/960*.5
            if t < t0-.25: continue
            a = .50 if hollow else 1.                                                    # the half line he does not sing the second time: only the empty shape
            ink = n in INK and c in INK[n]; tb = min(tc+.62, t1) if ink else t1; seq = [(alt, t0, tc+.40), (c, tc+.58, tb)] if alt and not ink else [(c, t0, tb)]
            for ch, ta, tz in seq:                                                       # ta: lands, tz: is washed off
                P, R, U, cw = drops(ch, F_, hollow=hollow); g = glyph(ch, F_); gw = g.shape[1]; gx = int(round(cx-gw/2))
                if t < ta-.25: continue
                er = np.clip((w*1.12-.06-at(ER, P[:, 0]+cx, P[:, 1]+130))*9, 0, 1) if w < 1 and not hollow else np.ones(len(P))
                q = fall(P, R, U, cx, Y0, t, ta, tz, COOL, a*er)
                if fl > 0 and not hollow:                                                # rain passing through the shape instead of resting in it
                    mv = U[:, 3] < fl; T = t-ta; hh = PX*1.35; yy = np.mod(P[:, 1]+hh/2+T*(95+120*U[:, 1]), hh)-hh/2; in_ = at(g, P[:, 0]+gw/2, yy+H/2)*(T > 0)*float(sm(0, .25, T))*(1-float(sm(tz, tz+.45, t)))
                    q0 = fall(P[~mv], R[~mv], U[~mv], cx, Y0, t, ta, tz, COOL, a); q1 = np.c_[P[:, 0]+cx, yy+Y0, 5+7*U[:, 1], R*.92, np.tile(COOL, (len(P), 1)), in_*1.05][mv | (U[:, 0] < fl*.5)]; land = fall(P[mv], R[mv], U[mv], cx, Y0, t, ta, tz, COOL, 1.-float(sm(0, .3, T))) if T < .3 else q0[:0]; q = np.concatenate([q0, q1[q1[:, 7] > .05], land])
                if w < 1 and not hollow:
                    p = (t-ta)/.26
                    if p > 0:
                        z = np.clip((p*1.35-NZ[:, gx % 900:gx % 900+gw])*5, 0, 1); s_ = g*z*(1-np.clip((w*1.12-.06-ER[:, max(gx, 0):max(gx, 0)+gw][:, :gw])*9, 0, 1)); k = float(sm(tz, tz+.50, t))
                        if k > 0: dy = (CV[max(gx, 0):max(gx, 0)+gw]*k*k*95).astype(int); Y = np.arange(H)[:, None]-dy[None]; s_ = np.where(Y >= 0, np.take_along_axis(s_, np.clip(Y, 0, H-1), 0), 0)*np.clip((1.2-k*1.35-NZ[:, gx % 900:gx % 900+gw]*.3*k)*1.7, 0, 1)
                        solid = (s_, gw)
                    else: solid = None
                    B, Br, Bu = beads(ch, F_, w, n); tb0 = ta+.15+.8*Bu[:, 0]; T = np.maximum(t-tb0, 0); on = np.clip(T/.12, 0, 1)*(1-float(sm(tz, tz+.4, t))); run = (Bu[:, 1] < .12+.26*w)*np.maximum(T-.35-.9*Bu[:, 2], 0); d = np.minimum(run*(9+58*Bu[:, 3]**2), 12+88*Bu[:, 2]*(.5+w*.5)); d = d+4*np.sin(d*.23+Bu[:, 0]*9)*.5; fade = np.clip(1-(d-40)/45, 0, 1)
                    if solid is not None:                                                # a drop on a printed stroke is a small lens: the ink thins out under it, and along the track it left
                        s_, gw = solid; s_ = s_.copy()
                        for bx, by, br, bo, bd in zip(B[:, 0]+gw/2, B[:, 1]+H/2, Br*1.25, on*fade, d):
                            i0, i1, j0, j1 = int(max(bx-br-1, 0)), int(bx+br+2), int(max(by-1, 0)), int(by+bd+br+2); i1 = min(i1, gw); j1 = min(j1, H); j0 = min(j0, int(max(by+bd-br-1, 0)))
                            if bo < .05 or i1 <= i0 or j1 <= j0: continue
                            yy, xx = np.mgrid[j0:j1, i0:i1]; lens = np.clip((br-np.hypot(xx-bx, yy-by-bd))*1.4, 0, 1)*.80; tr = np.clip(1.5-np.abs(xx-bx), 0, 1)*((yy > by) & (yy < by+bd))*.45; s_[j0:j1, i0:i1] *= 1-np.maximum(lens, tr)*bo
                        blit(A, s_, cx)
                    q = np.concatenate([q, np.c_[B[:, 0]+cx, B[:, 1]+Y0+d, 0*d, Br*(1+.12*np.exp(-T*8)), np.tile(COOL, (len(B), 1)), 1.35*on*fade], np.c_[B[:, 0]+cx, B[:, 1]+Y0+d*.5, d, Br*.36, np.tile(COOL*.9, (len(B), 1)), (.10+.16*Bu[:, 2])*on*fade*(d > 2)]]); q = q[q[:, 7] > .02]
                if n in WIPE and c in WIPE[n] and t > wt and len(q):                     # a red sleeve wipes across and takes the water with it
                    hit = q[:, 0] < wx; keep = (np.abs(np.sin(q[:, 0]*12.9+q[:, 1]*78.2)*43758.5) % 1) < .30; d = np.clip((t-wt)*1.6, 0, 1); q[hit, 0] += 26*d*(np.abs(np.sin(q[hit, 1]*3.1)))+8; q[hit, 1] += 5*np.sin(q[hit, 0]/31.); q[hit, 2] = 5; q[hit, 4:7] = (.62, .09, .07); q[hit, 7] *= np.where(keep[hit], .8, .0)
                Q.append(q)
            b0, b1 = int((cx-PX*.60)/4), int((cx+PX*.60)/4); lit = float(np.clip((t-t0)/.25, 0, 1))*out*(.55 if hollow else 1); S[22:43, max(b0, 0):b1] = np.maximum(S[22:43, max(b0, 0):b1], lit)
            if ink: k = float(sm(tc+.50, tc+.72, t))*out; S[23:42, max(b0, 0):b1+1] = np.maximum(S[23:42, max(b0, 0):b1+1], k*1.6); x_ = slice(max(b0*4, 0), b1*4+4); A[92:168, x_] *= 1-float(sm(tc+.50, tc+.66, t))
        if wt and t > wt:
            A[:, int(x0):int(max(wx, x0))] *= .10+.14*NZ[:, int(x0):int(max(wx, x0))]; r = np.random.default_rng(5); m = 190; u = r.random((m, 3)); X = x0+u[:, 0]*(x1-x0); ok = X < wx
            Q.append(np.c_[X, Y0+6*np.sin(X/37)+(u[:, 1]-.5)*44+np.maximum(t-e, 0)**2*700, np.full(m, 6.), 1.0+u[:, 2]*1.5, np.tile([.58, .08, .06], (m, 1)), .75*ok*out*(1-.4*sm(wt+.4, wt+1.6, t))])
        SH = np.maximum(SH, S); PR = np.maximum(PR, A)
    sh = None
    if used: im = Image.fromarray((np.clip(SH/1.6, 0, 1)*255).astype(np.uint8)); soft = np.asarray(im.filter(ImageFilter.GaussianBlur(6)), np.float32)/255*1.6; bar = np.asarray(im.filter(ImageFilter.GaussianBlur(1)), np.float32)/255*1.6; sh = np.maximum(np.clip(soft*1.05, 0, .84), np.clip((bar-1.0)/.55, 0, .96))
    for n, (tx, a, b) in SIDE.items():                                                   # the older saying, faint, down the right-hand side
        if a-.3 <= t < b+.6:
            st = 104 if len(tx) < 5 else 98
            for i, c in enumerate(tx): P, R, U, _ = drops(c, FN['brush'], 2.7); Q.append(fall(P*1.12, R, U, 1716, 236+i*st, t, a+i*.17, b-.75+i*.05, COOL, .55))
    if 267.9 < t:
        for i, c in enumerate('出雨林记'): P, R, U, _ = drops(c, FT, 2.1); Q.append(fall(P, R, U, 960+(i-1.5)*82, 236, t, 268.4+.32*i, 272.9+.05*i, COOL, .95))
        for i, c in enumerate('许嵩'): P, R, U, _ = drops(c, FC, 1.5); Q.append(fall(P, R, U, 960+(i-.5)*38, 312, t, 269.8+.18*i, 273.0, COOL, .75))
    txt = None
    if PR.max() > .004: txt = (PR*.95, 0, TOP)
    elif 15.6 < t < 21.2: m = Image.new('L', (700, 60), 0); ImageDraw.Draw(m).text((6, 40), '词曲  许嵩        编曲  Adam Lee', 255, FS, anchor='ls'); al = .85*float(sm(15.8, 16.8, t)*(1-sm(20.2, 21.0, t))); txt = (np.asarray(m, np.float32)/255*al, 90, 962)
    d = np.concatenate(Q) if Q else np.zeros((0, 8)); return dict(d=d.astype(np.float32), shade=(sh, TOP, H) if sh is not None else None, text=txt)
