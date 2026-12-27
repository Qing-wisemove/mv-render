"""try.py out.jpg W H cols samples t...  : contact sheet of film frames
   env ONLY=scene restricts to raw tests defined in film.TEST"""
import sys, os, time, traceback, numpy as np
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import engine, film
from PIL import Image, ImageDraw
out, W, H, C, N = sys.argv[1], *map(int, sys.argv[2:6]); T = [float(x) for x in sys.argv[6:]]
E = engine.Engine(W, H, 'egl' if os.name != 'nt' else None); F = film.Film(E); I = []; print(E.gpu, flush=True)
for t in T:
    t1 = time.time()
    try: im = Image.fromarray(F.frame(t, N))
    except Exception: traceback.print_exc(limit=-3); im = Image.new('RGB', (W, H), (0, 60, 0))
    dt = time.time() - t1; ImageDraw.Draw(im).text((6, 4), '%.2f %s %.2fs' % (t, F.names(t), dt), fill=(255, 220, 0)); I.append(im); print('%.2f %s %.2fs' % (t, F.names(t), dt), flush=True)
RW = -(-len(I) // C); S = Image.new('RGB', (W * C, H * RW))
for k, m in enumerate(I): S.paste(m, (k % C * W, k // C * H))
S.save(out, quality=90)
