"""pool.py WxH CQ WORKERS CHUNK F0 F1 : renders the film in chunks, several processes at a time; finished chunks are kept"""
import sys, os, subprocess, time, json
wh, cq, k, n, f0, f1 = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); J = [(a, min(a+n, f1)) for a in range(f0, f1, n)]; J.sort(key=lambda x: x[0] % (2*n) > 0); run = {}; t0 = time.time(); fail = {}
os.makedirs('seg', exist_ok=True)
while J or run:
    for p in [p for p in run if p.poll() is not None]:
        a, b = run.pop(p); ok = p.returncode == 0 and 'DONE 0' in open(f'seg/{a}.log').read()
        if ok: os.rename(f'seg/{a}.tmp.mp4', f'seg/{a:05d}.mp4')
        else:
            fail[a] = fail.get(a, 0)+1
            if fail[a] < 3: J.append((a, b))
    while J and len(run) < k:
        a, b = J.pop(0)
        if os.path.exists(f'seg/{a:05d}.mp4'): continue
        run[subprocess.Popen(f'CQ={cq} OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python render.py {a} {b} {wh} seg/{a}.tmp.mp4 > seg/{a}.log 2>&1', shell=True)] = (a, b); time.sleep(1.5)
    json.dump(dict(t=round(time.time()-t0), done=len([x for x in os.listdir('seg') if len(x) == 9]), run=[v[0] for v in run.values()], left=len(J), fail=fail), open('stat.json', 'w')); time.sleep(2)
open('seg/list.txt', 'w').write(''.join(f"file '{x}'\n" for x in sorted(os.listdir('seg')) if len(x) == 9)); r = subprocess.run('ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -c copy film.mp4', shell=True); json.dump(dict(t=round(time.time()-t0), end=r.returncode, fail=fail), open('stat.json', 'w'))
