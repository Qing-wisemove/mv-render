# -*- coding: utf-8 -*-
"""engraved-world post: lyrics, light grain, music.
python 样片后期.py --in 画面.mkv --out x.mp4 --t0 147.2 [--h 1080] [--stills 10,60 --sheet s.jpg]
Lyrics follow the rule of the film: a character is gold while it is sung, then it turns white, and the line is worn away groove by groove."""
import argparse, json, pathlib, subprocess, threading, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R = pathlib.Path(__file__).resolve().parent.parent; ap = argparse.ArgumentParser(); ap.add_argument('--in', dest='src', required=True); ap.add_argument('--out', default='x.mp4'); ap.add_argument('--t0', type=float, required=True); ap.add_argument('--h', type=int, default=1080); ap.add_argument('--fps', type=int, default=24); ap.add_argument('--stills'); ap.add_argument('--sheet', default='s.jpg'); ap.add_argument('--crf', default='14'); A = ap.parse_args()
H = A.h; W = H*16//9; U = H/1080; ss = lambda x, a, b: (lambda k: k*k*(3-2*k))(np.clip((x-a)/(b-a), 0, 1))
txt = (R/'工程/align/t.txt').read_text(encoding='utf-8'); at = {q: (i['start'], i['end']) for i in json.loads((R/'工程/align/t_fix.json').read_text(encoding='utf-8'))['items'] for q in i['srcs']}
LN, p = [], 0
for l in txt.rstrip('\n').split('\n'): LN.append([(c, *at[p+i], i > 0 and l[i-1] == ' ') for i, c in enumerate(l) if p+i in at]); p += len(l)+1
LN = [l for l in LN if l]; n = int(subprocess.run(['ffprobe', '-v', 'error', '-count_packets', '-select_streams', 'v', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', A.src], capture_output=True, text=True).stdout.strip().strip(',')); T1 = A.t0+n/A.fps
F = ImageFont.truetype('C:/Windows/Fonts/STZHONGS.TTF', round(50*U)); BY = 962; GAP = 66; GOLD, HOT, ASH = np.array([255, 190, 96.]), np.array([255, 236, 196.]), np.array([224, 233, 246.]); rng = np.random.default_rng(4)
def build(i):
    """glyph masks, wear order of every little groove segment, one box per line"""
    l = LN[i]; X, x = [], 0.
    for c, a, b, sp in l: x += .55*GAP*sp; g = GAP*(.56 if c.isascii() else 1.); X.append(x+g/2); x += g      # letters sit closer, a space in the line is a short breath
    w, h = round((x+60)*U), round(110*U); G = []
    for j, (c, a, b, _) in enumerate(l): m = Image.new('L', (w, h)); ImageDraw.Draw(m).text(((30+X[j])*U, h/2), c, font=F, fill=255, anchor='mm'); G.append(np.asarray(m, np.float32)/255)
    g = max(2, round(3*U)); s = max(6, round(15*U)); q = np.random.default_rng(i); wear = np.kron(q.random((h//g+1, w//s+2)), np.ones((g, s)))[:h, :w]; wear = wear*.55+np.linspace(0, .45, w)[None]; nx = LN[i+1][0][1] if i+1 < len(LN) else 1e9; return l, G, wear, min(max(l[-1][2]+.55, l[-1][1]+.9), nx-.75), w, h
CACHE = {}
def lyric(im, t):
    for i, l in enumerate(LN):
        if not (l[0][1]-.3 < t < l[-1][2]+2.2): continue
        l, G, wear, off, w, h = CACHE.setdefault(i, build(i)); k = float(np.clip((t-off)/.75, 0, 1)); a = np.zeros((h, w), np.float32); c = np.zeros((h, w, 3), np.float32)
        if k >= 1: continue
        for (ch, s, e, _), g in zip(l, G):
            on = float(ss(t, s-.10, s+.10)); cool = float(ss(t, max(e, s+.25), max(e, s+.25)+.7)); fl = np.exp(-max(0, t-s)/.18); col = (GOLD*(1-fl)+HOT*fl)*(1-cool)+ASH*cool; a += g*on; c += g[..., None]*on*col
        c = c/np.maximum(a, 1e-4)[..., None]; a = np.clip(a, 0, 1); keep = np.clip((wear-k*1.15)/.06+1, 0, 1) if k > 0 else 1.; mk = a*keep; x0, y0 = (W-w)//2, round(BY*U)-h//2; v = im[y0:y0+h, x0:x0+w]; bl = lambda m, r: np.asarray(Image.fromarray((np.clip(m, 0, 1)*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r*U)), np.float32)/255
        v *= 1-(.72*(1-k)*np.clip(bl(a, 13)*2.6, 0, 1))[..., None]; v[:] = v*(1-mk[..., None])+c*mk[..., None]+GOLD*(bl(mk, 7)*.22*(1-k))[..., None]
def title(im, t):
    a = float(ss(t, 6.5, 8.2)*(1-ss(t, 12.6, 14.2)))
    if a < .004: return
    if 'ti' not in CACHE:
        m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); fn = 'C:/Windows/Fonts/STZHONGS.TTF'; d.text((W*.5-62*U, H*.17), '老', font=ImageFont.truetype(fn, round(96*U)), fill=255, anchor='mm'); d.text((W*.5+62*U, H*.17), '歌', font=ImageFont.truetype(fn, round(96*U)), fill=255, anchor='mm'); d.text((W*.5, H*.17+96*U), '许 嵩', font=ImageFont.truetype(fn, round(30*U)), fill=190, anchor='mm'); CACHE['ti'] = np.asarray(m, np.float32)[..., None]/255
    m = CACHE['ti']*a; im[:] = im*(1-m)+(GOLD*.45+HOT*.55)*m
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); VG = (1-.26*np.clip(((XX/W-.5)**2*1.5+(YY/H-.5)**2*1.9)*1.9, 0, 1))[..., None]; band = (1-.34*np.exp(-((YY-BY*U)/(62*U))**2)*np.exp(-((XX-W/2)/(560*U))**4))[..., None]
def post(im, i):
    t = A.t0+i/A.fps; im = im.astype(np.float32)*VG; act = max([float(ss(t, l[0][1]-.4, l[0][1])*(1-ss(t, l[-1][2]+.8, l[-1][2]+1.5))) for l in LN]); im *= 1-(1-band)*act; lyric(im, t); title(im, t); im += np.random.default_rng(i).normal(0, 1.6, (H, W, 1)).astype(np.float32); return np.clip(im, 0, 255).astype(np.uint8)
def work(a): return post(np.frombuffer(a[0], np.uint8).reshape(H, W, 3), a[1]).tobytes()
GATE = threading.Semaphore(160)                        # keep at most 160 frames in memory
def throttle(g):
    for a in g: GATE.acquire(); yield a
if __name__ == '__main__':
    d = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', A.src, '-vf', f'scale={W}:{H}:flags=lanczos', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); pick = [int(x) for x in A.stills.split(',')] if A.stills else None; out = []
    if not pick: fo = n/A.fps-.45; x = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(A.fps), '-i', '-', '-ss', str(A.t0), '-t', str(n/A.fps), '-i', str(R/'song.mp3'), '-map', '0:v', '-map', '1:a', '-af', f'afade=t=in:d=0.08,afade=t=out:st={fo}:d=0.45', '-c:v', 'libx264', '-preset', 'slow', '-crf', A.crf, '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', A.out], stdin=subprocess.PIPE)
    def feed():
        for i in range(n):
            b = d.stdout.read(W*H*3)
            if len(b) < W*H*3: return
            if pick is None or i in pick: yield b, i
    with Pool(8) as po:
        for i, o in enumerate(po.imap(work, throttle(feed()), chunksize=4)):
            if pick is None: x.stdin.write(o)
            else: out.append(Image.frombytes('RGB', (W, H), o))
            GATE.release()
    if pick: w = 900; h = 506; S = Image.new('RGB', (w*2, h*((len(out)+1)//2))); [S.paste(o.resize((w, h), Image.LANCZOS), (j % 2*w, j//2*h)) for j, o in enumerate(out)]; S.save(A.sheet, quality=92)
    else: x.stdin.close(); x.wait(); print('wrote', A.out, i+1, 'frames')
