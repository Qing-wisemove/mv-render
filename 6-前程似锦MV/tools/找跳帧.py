# -*- coding: utf-8 -*-
"""找跳帧.py 视频：相邻帧差突然变大又马上恢复的地方（不在镜头切换点上），多半是动作跳了一下。"""
import subprocess, sys, json, pathlib, numpy as np
w, h = 240, 135; r = subprocess.run(['ffmpeg', '-v', 'error', '-i', sys.argv[1], '-vf', f'scale={w}:{h}', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
F = np.frombuffer(r, np.uint8).reshape(-1, h, w).astype(np.int16); D = np.abs(np.diff(F, axis=0)); fps = 30
# 每帧取差得最多的 1.5% 像素的平均，局部动作也看得出来
k = int(w * h * .015); top = np.sort(D.reshape(len(D), -1), axis=1)[:, -k:].mean(1); med = np.array([np.median(top[max(0, i - 8):i + 9]) for i in range(len(top))])
sc = (top + 2) / (med + 6); idx = [i for i in np.argsort(-sc) if sc[i] > 2.0]; keep = []
for i in idx:
    if all(abs(i - j) > 10 for j in keep): keep.append(i)
print(len(F), '帧'); print('  '.join(f'{(i + 1) / fps:.2f}s×{sc[i]:.1f}({top[i]:.0f})' for i in sorted(keep)))
