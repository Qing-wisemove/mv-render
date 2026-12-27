# -*- coding: utf-8 -*-
"""抽帧.py 视频 输出.jpg 列数 时刻… ：并行抽帧拼一张，左上角写时间。"""
import subprocess, sys, concurrent.futures as cf, io
from PIL import Image, ImageDraw
v, out, C, T = sys.argv[1], sys.argv[2], int(sys.argv[3]), [float(x) for x in sys.argv[4:]]; w = 2000 // C; h = w * 9 // 16
def g(t): return Image.open(io.BytesIO(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(t), '-i', v, '-frames:v', '1', '-vf', f'scale={w}:{h}', '-f', 'image2pipe', '-c:v', 'png', '-'], capture_output=True).stdout)).convert('RGB')
with cf.ThreadPoolExecutor(5) as e: I = list(e.map(g, T))
S = Image.new('RGB', (w * C, h * ((len(T) + C - 1) // C))); d = ImageDraw.Draw(S)
for i, (t, m) in enumerate(zip(T, I)): x, y = i % C * w, i // C * h; S.paste(m, (x, y)); d.rectangle((x, y, x + 48, y + 13), fill=0); d.text((x + 3, y + 1), f'{t:.2f}', fill=(255, 210, 90))
S.save(out, quality=90)
