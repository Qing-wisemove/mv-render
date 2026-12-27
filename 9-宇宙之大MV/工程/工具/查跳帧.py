"""查跳帧.py SEGDIR : frame-to-frame change over the whole film; prints one-frame jumps and long stills"""
import subprocess, sys, glob, numpy as np
P = sorted(glob.glob(sys.argv[1] + '/p*.mkv')); W, H = 160, 90; F = []
for p in P: F.append(np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-vf', f'scale={W}:{H}:flags=area', '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout, np.uint8).reshape(-1, H, W))
F = np.concatenate(F).astype(np.float32); d = np.abs(np.diff(F, axis=0)).mean((1, 2)); print('frames', len(F)); m = np.array([np.median(d[max(0, i - 6):i + 7]) for i in range(len(d))])
print('JUMPS', [('%.2f' % ((i + 1) / 24), round(float(d[i]), 1), round(float(m[i]), 1)) for i in np.where((d > 2.6 * m + 1.2))[0]][:40])
b = F.mean((1, 2)); print('BRIGHT every 6 s', [int(x) for x in b[::144]]); s = d < .12; r = 0
for i, v in enumerate(s):
    r = r + 1 if v else 0
    if r == 36: print('STILL from %.1f' % ((i - 35) / 24))
