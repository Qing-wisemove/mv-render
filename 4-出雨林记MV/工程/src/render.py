"""render.py F0 F1 WxH out.mp4 [step] : frames F0..F1 (24 fps) with lyrics -> near-lossless mp4 without sound"""
import sys, os, time, subprocess, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engine, human, meshes, shots, lyrics; from PIL import Image
f0, f1 = int(sys.argv[1]), int(sys.argv[2]); W, H = map(int, sys.argv[3].split('x')); out = sys.argv[4]; st = int(sys.argv[5]) if len(sys.argv) > 5 else 1; D = os.path.dirname(os.path.abspath(__file__))
E = engine.Engine(W, H, 'egl' if os.name != 'nt' else None, q=float(os.environ.get('Q', 1))); hu = human.Human(D+'/human.npz'); hu.outfits(E); meshes.library(E, np.load(D+'/glyphs.npz')); meshes.props(E, np.load(D+'/props.npz'), np.load(D+'/glyphs.npz')); print(E.gpu, flush=True)
enc = ['-c:v', 'h264_nvenc', '-preset', 'p5', '-rc', 'vbr', '-cq', os.environ.get('CQ', '15'), '-b:v', '0', '-bf', '0', '-g', '24'] if 'NVIDIA' in E.gpu or 'Tesla' in E.gpu else ['-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast']
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(24/st), '-i', '-', *enc, '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE); t0 = time.time()
for n in range(f0, f1, st):
    t = n/24
    try: S = shots.scene(E, hu, t)
    except Exception as x: print('ERR', n, x, flush=True); raise
    E.lyric(lyrics.frame(t))
    p.stdin.write(np.ascontiguousarray(E.frame(S)).tobytes())
    if (n-f0)//st % 48 == 0: print('FRAME', n, round((time.time()-t0)/max((n-f0)//st+1, 1), 3), flush=True)
p.stdin.close(); print('DONE', p.wait(), round(time.time()-t0, 1), flush=True)
