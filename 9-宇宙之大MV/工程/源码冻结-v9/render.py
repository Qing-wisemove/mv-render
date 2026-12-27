"""render.py outdir W H samples [workers] [index] : resumable, 120 frames per part, lossless-looking h264 parts.
   Finished parts are skipped, so it can be stopped and started again at any time."""
import sys, os, subprocess, time
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import engine, film
out, W, H, N = sys.argv[1], *map(int, sys.argv[2:5]); nw = int(sys.argv[5]) if len(sys.argv) > 5 else 1; me = int(sys.argv[6]) if len(sys.argv) > 6 else 0
only = [int(x) for x in os.environ.get('PARTS', '').split(',') if x]
TOTAL, SZ = 6566, 120; os.makedirs(out, exist_ok=True)
E = engine.Engine(W, H, 'egl' if os.name != 'nt' else None); F = film.Film(E); print(E.gpu, flush=True); t0 = time.time(); n = 0
FIRST = [240, 2160, 3720, 3960, 4080, 4320, 6240, 2040, 3360, 5280]      # shots never seen on this graphics card come first
ORDER = [f for f in FIRST if f < TOTAL] + [f for f in range(0, TOTAL, SZ) if f not in FIRST]
for k, f0 in enumerate(ORDER):
    if k % nw != me or (only and f0 not in only): continue
    dst = f'{out}/p{f0:05d}.mkv'
    if os.path.exists(dst): continue
    tmp = f'{out}/tmp{me}_{f0:05d}.mkv'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-aq-mode', '3', '-g', '48', '-pix_fmt', 'yuv420p',
                          '-vf', 'scale=out_color_matrix=bt709:out_range=tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-threads', '4', tmp], stdin=subprocess.PIPE)
    for f in range(f0, min(f0 + SZ, TOTAL)): p.stdin.write(F.frame(f / 24, N).tobytes()); n += 1
    p.stdin.close(); assert p.wait() == 0; os.replace(tmp, dst); print(f'{f0} done, {(time.time() - t0) / n:.3f} s/frame', flush=True)
print('ALL DONE', me, flush=True)
