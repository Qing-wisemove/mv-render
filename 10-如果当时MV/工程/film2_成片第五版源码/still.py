"""still.py OUT.jpg W H N COLS t t ... : stills of the sample, words on"""
import sys, os, time, traceback; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from PIL import Image, ImageDraw
import eng as En, shots as Z
W, H, N, C = map(int, sys.argv[2:6]); E = En.Engine(W, H, N, light=os.environ.get('LIGHT') == '1'); t0 = time.time(); Z.setup(E); print('setup', round(time.time()-t0, 1)); T = None; O = []
if os.path.exists(os.path.dirname(os.path.abspath(__file__))+'/words.py') and os.environ.get('WORDS', '1') == '1': import words; T = words.Words(W, H)
for a in sys.argv[6:]:
    n = round(float(a)*24); t0 = time.time()
    try: im = Image.fromarray(E.frame(n, 24, Z.scene_for(n, 24), T.at(n/24) if T else None)); ImageDraw.Draw(im).text((6, 4), a, fill=(255, 60, 60)); O.append(im); print(a, round(time.time()-t0, 2), end=' | ', flush=True)
    except Exception: print('FAIL', a, traceback.format_exc()[-1500:], flush=True)
if O: w, h = O[0].size; S = Image.new('RGB', (w*C, h*-(-len(O)//C))); [S.paste(o, (i % C*w, i//C*h)) for i, o in enumerate(O)]; S.save(sys.argv[1], quality=91); print(S.size)
