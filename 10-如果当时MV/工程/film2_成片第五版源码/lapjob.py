"""lapjob.py W H N FPS SUFFIX PROCS [LETTERS] : the whole film on a Windows machine, segment after segment, each cut in PROCS pieces; out/NAME.mp4 and NAME.done when ready.
Folder RUGUO_HOME (default C:/mv/ruguo): src = film2, data = fonts, song.lrc, chars.json, audio.npz, cards.npz"""
import sys, os, subprocess, hashlib, time, numpy as np
if sys.argv[1] == 'still':      # lapjob.py still W H N file:t:zhi ... : pictures, two in a row -> out/still_all.jpg
    ROOT = os.environ.get('RUGUO_HOME', 'C:/mv/ruguo'); os.chdir(ROOT); os.environ.update(FPS='48', RUGUO_ST=ROOT+'/st', DATA=ROOT+'/data', OMP_NUM_THREADS='2'); W, H, N = sys.argv[2:5]; J = [q.split(':') for q in sys.argv[5:]]; Q = []
    for f in os.listdir('out'):
        if f.startswith('still'): os.remove('out/'+f)
    for k, (f, t, z) in enumerate(J):
        while sum(q.poll() is None for q in Q) >= 4: time.sleep(.5)
        Q.append(subprocess.Popen([sys.executable, '-X', 'utf8', 'src/'+f, f'out/still{k:02d}-.jpg', t, W, H, N], env=dict(os.environ, ZHI=z), stdout=open(f'out/still{k:02d}.txt', 'w'), stderr=subprocess.STDOUT))
    [q.wait() for q in Q]
    import cv2, glob; I = [cv2.imread(sorted(glob.glob(f'out/still{k:02d}-*.jpg'))[0]) for k in range(len(J))]; I += [I[0]*0]*(len(I) % 2); cv2.imwrite('out/still_all.jpg', np.vstack([np.hstack(I[i:i+2]) for i in range(0, len(I), 2)]), [1, 84]); print("all", flush=True); sys.exit()
if sys.argv[1] == 'clip':       # lapjob.py clip W H N file:t0:t1 ... : quick looks at motion -> out/clipK.mp4
    ROOT = os.environ.get('RUGUO_HOME', 'C:/mv/ruguo'); os.chdir(ROOT); os.environ.update(FPS='48', RUGUO_ST=ROOT+'/st', DATA=ROOT+'/data', OMP_NUM_THREADS='2'); W, H, N = sys.argv[2:5]; Q = []
    for f in os.listdir('out'):
        if f.startswith('clip'): os.remove('out/'+f)
    for k, q in enumerate(sys.argv[5:]): f, t0, t1 = q.split(':'); Q.append(subprocess.Popen([sys.executable, '-X', 'utf8', 'src/'+f, f'out/clip{k}.mp4', t0, t1, W, H, N], stdout=open(f'out/clip{k}.txt', 'w'), stderr=subprocess.STDOUT))
    print([q.wait() for q in Q], flush=True); print('all', flush=True); sys.exit()
if sys.argv[1] == 'scan':       # lapjob.py scan FPS : the whole film small, once from src and once from src/old -> out/scan.npz : how much every picture differs. Shows which seconds a changed model touches
    ROOT = os.environ.get('RUGUO_HOME', 'C:/mv/ruguo'); os.chdir(ROOT); F_ = float(sys.argv[2]); os.environ.update(FPS=str(int(F_)), RUGUO_ST=ROOT+'/st', DATA=ROOT+'/data', OMP_NUM_THREADS='2'); import shutil; shutil.rmtree('src_old', ignore_errors=True); shutil.copytree('src/old', 'src_old'); T = dict(a=(0, 38.25), b=(38.5, 64.25), c=(64.5, 89), d=(117.25, 168.25), e=(168.5, 218.75), f=(219, 269.5), h=(269.75, 316)); Q = []; R = {}
    for l, (a, b) in T.items():
        if len(sys.argv) > 3 and l not in sys.argv[3]: continue
        for o in ('src', 'src_old'):
            while sum(q.poll() is None for q in Q) >= 5: time.sleep(.3)
            n = f"out/scan_{l}_{o[-3:]}.mkv"; Q.append(subprocess.Popen([sys.executable, '-X', 'utf8', f'{o}/film3_{l}.py', n, repr(a), repr(b), '480', '270', '2'], stdout=open(n+'.txt', 'w'), stderr=subprocess.STDOUT)); time.sleep(1)
    [q.wait() for q in Q]; import cv2, glob; [print(os.path.basename(g), open(g, encoding='utf8', errors='replace').read().strip().splitlines()[-1:], flush=True) for g in sorted(glob.glob('out/scan_*old*.txt'))]
    for l, (a, b) in T.items():
        if len(sys.argv) > 3 and l not in sys.argv[3]: continue
        A, B = (cv2.VideoCapture(f'out/scan_{l}_{o}.mkv') for o in ('src', 'old')); k = 0; D = []
        while True:
            u, x = A.read(); v, y = B.read()
            if not (u and v): break
            d = np.abs(x.astype('i2')-y).max(2); d = cv2.blur(d.astype('f4'), (5, 5)); D.append((a+k/F_, float((d > 9).mean()*100), float(d.max()))); k += 1
        R[l] = np.array(D)
    np.savez('out/scan.npz', **R); print('all', flush=True); sys.exit()
W, H, N, FPS, SFX, P = *map(int, sys.argv[1:5]), sys.argv[5], int(sys.argv[6]); SEL = sys.argv[7] if len(sys.argv) > 7 else 'aedfbchn'
ROOT = os.environ.get('RUGUO_HOME', 'C:/mv/ruguo'); os.chdir(ROOT); os.environ.update(FPS=str(FPS), RUGUO_ST=ROOT+'/st', DATA=ROOT+'/data', OMP_NUM_THREADS='2'); os.makedirs('st', exist_ok=True); os.makedirs('out', exist_ok=True)
S = dict(a=('film3_a.py', 0, 38.2917), b=('film3_b.py', 38.2917, 64.2917), c=('film3_c.py', 64.2917, 89.2083), n=('hero.py', 89.2083, 117.2083), d=('film3_d.py', 117.2083, 168.5), e=('film3_e.py', 168.5, 219), f=('film3_f.py', 219, 269.7083), h=('film3_h.py', 269.7083, 316.1667))
S.update(J=('film3_c.py', 70.5, 76.5), K=('film3_c.py', 84, 87.75), M=('hero.py', 91.25, 117.2083), P=('film3_f.py', 219, 233.875), Q=('film3_f.py', 248, 269.7083), X=('film3_e.py', 168.5, 189), S=('film3_a.py', 13.2083, 23))      # pieces, put in with 工具/第三版/part.py
def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)
if not os.path.exists('st/hero_mesh.npz'):
    sys.path.insert(0, 'src'); import ferry3 as F
    np.savez('st/tmp.npz', **{'a%d' % i: a.astype('f4') for i, a in enumerate(list(F.place())+list(F.orchard()))}); os.replace('st/tmp.npz', 'st/hero_mesh.npz'); say('mesh')
if ':' in SEL: S = {q.split('=')[0]: (q.split('=')[1].split(':')[0], *map(float, q.split('=')[1].split(':')[1:])) for q in SEL.split(',')}; SEL = list(S)      # any piece: NAME=file.py:t0:t1,NAME=...
for l in SEL:
    f, a, b = S[l]; n = 'x'+l+SFX; a, b = round(a*FPS), round(b*FPS); c = [a+(b-a)*k//P for k in range(P+1)]; os.makedirs('out/'+n, exist_ok=True); say(n, 'start'); Q = []
    for k in range(P):
        Q.append(subprocess.Popen([sys.executable, '-X', 'utf8', 'src/'+f, f'out/{n}/p{k}.mkv', repr(c[k]/FPS), repr(c[k+1]/FPS), str(W), str(H), str(N)], stdout=open(f'out/{n}/w{k}.txt', 'w'), stderr=subprocess.STDOUT))
        if k == 0 and P > 1: time.sleep(9)      # the first one leaves the shared meshes on the disk
    r = [q.wait() for q in Q]
    if any(r): say(n, 'FAILED', r)
    open(f'out/{n}.txt', 'w').write(''.join(f"file '{n}/p{k}.mkv'\n" for k in range(P)))
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'out/{n}.txt', '-c', 'copy', '-video_track_timescale', '24000', f'out/{n}.mp4'])
    open(f'out/{n}.done', 'w').write(hashlib.sha256(open(f'out/{n}.mp4', 'rb').read()).hexdigest()); say(n, 'ready')
say('all')
