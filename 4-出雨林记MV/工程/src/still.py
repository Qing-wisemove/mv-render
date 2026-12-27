"""still.py MODULE W H out.jpg t [t ...] : renders times of MODULE.scene(eng, hu, t); several times -> a contact sheet"""
import sys, time, os, importlib, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, human, meshes; from PIL import Image
mod, W, H, out = importlib.import_module(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; ts = [float(x) for x in sys.argv[5:]]; import lyrics
D = os.path.dirname(os.path.abspath(__file__)); t0 = time.time(); E = engine.Engine(W, H, 'egl' if os.name != 'nt' else None, q=float(os.environ.get('Q', 1))); hu = human.Human(D+'/human.npz'); hu.outfits(E); meshes.library(E, np.load(D+'/glyphs.npz')); meshes.props(E, np.load(D+'/props.npz'), np.load(D+'/glyphs.npz')); print(E.gpu, 'init', round(time.time()-t0, 1), flush=True); I = []
for t in ts:
    a = time.time()
    try: S = getattr(mod, os.environ.get('FN', 'scene'))(E, hu, t); b = time.time(); E.lyric(lyrics.frame(t)); im = E.frame(S); print('t', t, 'scene', round(b-a, 2), 'frame', round(time.time()-b, 2), 'mean', im.mean().round(1), flush=True)
    except Exception as x:
        import traceback; q = traceback.extract_tb(x.__traceback__); print('ERR', t, type(x).__name__, str(x)[:300], [(f.name, f.lineno) for f in q][-4:], flush=True); im = np.zeros((H, W, 3), np.uint8)
    I.append(Image.fromarray(im))
if len(I) > 1:
    c = int(os.environ.get('COLS', 3)); r = -(-len(I)//c); s = Image.new('RGB', (W*c, H*r)); [s.paste(x, (W*(i % c), H*(i//c))) for i, x in enumerate(I)]; I = [s]
I[0].save(out, quality=92)
