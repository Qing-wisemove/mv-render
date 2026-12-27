import sys, numpy as np; from PIL import Image; import os
a, b = int(sys.argv[1]), int(sys.argv[2]); H = (61.90, 63.54, 64.24, 65.65, 67.29, 67.99, 69.40, 71.04, 71.74, 73.15, 74.79, 75.49, 76.20, 76.90, 78.54, 79.24, 80.65, 82.29, 82.99, 84.40, 86.27)
p = lambda n: np.asarray(Image.open(f'demo/final/{n:05d}.png').convert('RGB').resize((480, 270)), float); ns = [n for n in range(a, b) if os.path.exists(f'demo/final/{n:05d}.png')]; print('帧数', len(ns), '缺', b-a-len(ns)); prev = p(ns[0]); v = [0]
for n in ns[1:]: c = p(n); v.append(np.abs(c-prev).mean()); prev = c
v = np.array(v)
for i in range(2, len(v)-1):
    if v[i] > 1.7*max(v[i-1], v[i+1])+.4: t = ns[i]/24; print('跳', ns[i], round(t, 2), round(v[i], 2), '两侧', round(v[i-1], 2), round(v[i+1], 2), '鼓点' if min(abs(t-h) for h in H) < .16 else '')
