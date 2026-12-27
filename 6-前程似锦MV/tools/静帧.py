# -*- coding: utf-8 -*-
"""并行出静帧：python 静帧.py 名字 列数 时刻…  → 工程/out/stills/名字.jpg；同时报每帧耗时，超过 150 毫秒的标出来。"""
import base64, concurrent.futures as cf, pathlib, subprocess, sys, time
root = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root / 'tools' / 'mv-director' / 'scripts'))


def job(a):
    name, items = a
    import render
    from playwright.sync_api import sync_playwright
    out = []
    with sync_playwright() as p:
        b, pg, errs = render.open_page(p, root / '工程', '')
        pg.set_default_timeout(40000)
        for i, r in items:
            try:
                t = pg.evaluate('(r) => window.MV.M.ref(r)', float(r) if r.replace('.', '').isdigit() else r)
                t0 = time.time(); data, _ = render.grab(pg, t); ms = (time.time() - t0) * 1000
                t0 = time.time(); render.grab(pg, t + 1 / 60); ms2 = (time.time() - t0) * 1000
                f = root / '工程/out/stills' / f'{name}_{i:02d}.jpg'; f.write_bytes(data); out.append((i, r, t, ms, ms2, ''))
            except Exception as e:
                out.append((i, r, 0, 0, 0, str(e)[:400]))
        b.close()
    return out, errs


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    name, C, T = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    (root / '工程/out/stills').mkdir(parents=True, exist_ok=True)
    n = min(5, len(T)); t0 = time.time(); res = []
    with cf.ProcessPoolExecutor(n) as ex:
        for out, errs in ex.map(job, [(name, [(i, r) for i, r in enumerate(T) if i % n == k]) for k in range(n)]):
            res += out
            if errs: print('页面报错', errs[:2])
    res.sort(); w = 1920 // C if C > 1 else 1600; h = w * 9 // 16; R = (len(res) + C - 1) // C; S = Image.new('RGB', (C * w, R * h))
    for i, r, t, ms, ms2, e in res:
        if e: print('✗', r, e); continue
        if ms2 > 150: print(f'慢 {r} {ms2:.0f} ms')
        S.paste(Image.open(root / '工程/out/stills' / f'{name}_{i:02d}.jpg').resize((w, h), Image.LANCZOS), (i % C * w, i // C * h)); ImageDraw.Draw(S).text((i % C * w + 5, i // C * h + 3), f'{r}  {t:.1f}', fill=(255, 230, 120))
    S.save(root / '工程/out/stills' / f'{name}.jpg', quality=88); print(f'{len(res)} 张，{time.time() - t0:.0f} 秒')
