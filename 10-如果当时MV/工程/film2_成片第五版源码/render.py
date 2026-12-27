"""render.py OUTDIR W H SAMPLES WORKERS ID : the sample in parts of 24 frames, finished parts are skipped"""
import sys, os, subprocess, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng as En, shots as Z, words
O = sys.argv[1]; W, H, N, NW, ID = map(int, sys.argv[2:7]); os.makedirs(O, exist_ok=True); F0, F1 = int(round(Z.A0*24)), int(round(Z.A1*24)); P = [int(x) for x in os.environ.get('PARTS', '').split(',') if x] or list(range(F0, F1, 24)); E = En.Engine(W, H, N, light=os.environ.get('LIGHT') == '1'); Z.setup(E); T = words.Words(W, H); t0 = time.time(); k = 0
for f0 in P[ID::NW]+[p for i in range(NW) if i != ID for p in P[i::NW][::-1]]:
    out = f'{O}/p{f0:05d}.mkv'; lock = out+'.lock'
    if os.path.exists(out): continue
    try: os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
    except FileExistsError: continue
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'h264_nvenc', '-preset', 'p6', '-bf', '0', '-rc', 'vbr', '-cq', os.environ.get('CQ', '17'), '-b:v', '0', '-pix_fmt', 'yuv420p', '-f', 'matroska', out+'.tmp'], stdin=subprocess.PIPE)
    for n in range(f0, min(f0+24, F1)): E.N = N if n < 2422 else int(N*1.7); ff.stdin.write(E.frame(n, 24, Z.scene_for(n, 24), T.at(n/24) if 2042 <= n < 2490 else None).tobytes()); k += 1
    ff.stdin.close(); r = ff.wait(); r == 0 and os.rename(out+'.tmp', out); os.remove(lock); print('PART', f0, r, round(k/(time.time()-t0), 2), 'fps', flush=True)
print('WORKER DONE', flush=True)
