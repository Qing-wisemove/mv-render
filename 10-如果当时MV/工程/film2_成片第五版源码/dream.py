"""dream.py OUT.jpg t .. W H N | OUT.mkv T0 T1 W H N : 4:46.5 to 4:51. The same lens goes twice over the same water, once in the snow and once in the spring.
A petal comes down; the ring it makes is the border between the two. It runs out over the reflections first and then climbs the steps, the wall, the trees, the sky.
In the song it lies between 洒下了句点 and 第51句"""
import sys, math, time, subprocess, numpy as np, cv2
import kit, zhi, film3_h as H
sm = kit.sm; KEEP = {}
_feed = zhi.feed
def feed(s, pcp, VP, eye, *a): KEEP['VP'], KEEP['eye'] = VP.copy(), np.asarray(eye, float); return _feed(s, pcp, VP, eye, *a)
zhi.feed = feed
def smooth(a, b, x): u = np.clip((x-a)/(b-a), 0, 1); return u*u*(3-2*u)
def wavy(x, y, k=1.): return np.sin(1.31*k*x+1.7*np.sin(.83*k*y+.4))*np.sin(1.07*k*y+1.4*np.sin(.71*k*x+2.))
def radius(t): u = max(t-H.T21, 0.); return 4.2*u+5.5*u**2.4
def place(g, t, f, lo, hi, W, Hh):
    """world position of every pixel, from the depth of one clean sample"""
    g.frame(t, f, lo, hi, 1); z = np.frombuffer(g.zd.read(), 'f4').reshape(Hh, W)[::-1]; iv = np.linalg.inv(KEEP['VP']); x = (np.arange(W)+.5)/W*2-1; y = 1-(np.arange(Hh)+.5)/Hh*2; X, Y = np.meshgrid(x, y)
    Q = np.stack([X, Y, z*2-1, np.ones_like(X)], -1)@iv.T; P = Q[..., :3]/Q[..., 3:]; return P, z > .99998, KEEP['eye']
def frame(g, t, N):
    W, Hh = g.W, g.H; f, lo, hi = H.s21, 282., 295.
    H.DREAM = 's'; S = g.frame(t, f, lo, hi, N).astype('f4'); P, sky, eye = place(g, t, f, lo, hi, W, Hh)
    if t >= 290.7: return S.astype('u1')
    H.DREAM = 'w'; A = g.frame(t, f, lo, hi, N).astype('f4')
    r = radius(t); D = P-H.HIT21; d = np.hypot(D[..., 0], D[..., 2]); water = np.exp(-(P[..., 1]/.035)**2)*~sky; up = np.maximum(P[..., 1], 0)
    ray = P-eye; el = ray[..., 1]/np.linalg.norm(ray, axis=-1); d = np.where(sky, 17+30*np.maximum(el, 0)+2.2*wavy(ray[..., 0]/np.abs(ray[..., 2]+1e-6)*4, el*9), d+1.15*up+(.10+.045*np.minimum(d, 25))*wavy(P[..., 0]+.6*P[..., 1], P[..., 2]+.8*P[..., 1]))
    d = cv2.GaussianBlur(d.astype('f4'), (0, 0), Hh/900.); wide = .10+.075*min(r, 14.); e = r-d; on = float(t > H.T21); m = smooth(-wide, wide, e)*on
    # before the petal lands: the water already knows. The spring stirs in the reflections, in patches, not yet whole
    hint = .62*sm(286.72, 287.66, t); far = smooth(1.0, -3.5, P[..., 2]); pat = .5+.5*wavy(P[..., 0]*1.3+.7*t, P[..., 2]*2.1-.5*t); m = np.maximum(m, water*far*hint*smooth(.62-.62*hint/.62, 1.25-.62*hint/.62, pat+.25))
    # the ring bends what the water shows: three crests behind the front
    env = on*water*np.exp(-np.maximum(e, 0)/1.3)*smooth(-.25, .05, e)/(1+.10*r); w = env*np.sin(8.5*e); gy, gx = np.gradient(d); n = np.maximum(np.hypot(gx, gy), 1e-4); keep = smooth(.085, .13, np.arange(W)/W)[None]; a = Hh*.0135*w*keep
    X, Y = np.meshgrid(np.arange(W, dtype='f4'), np.arange(Hh, dtype='f4')); mx, my = (X+a*gx/n).astype('f4'), (Y+a*gy/n).astype('f4'); A, S = (cv2.remap(q, mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT) for q in (A, S)); o = A+(S-A)*m[..., None]
    crest = sum(.62**j*np.exp(-((e-.06-.44*j)/(.045+.010*r))**2) for j in range(4))*on*water/(1+.13*r); front = np.exp(-(e/(.6*wide+.05))**2)*on*(1-water)*(.30 if r < 40 else 0)*(1-sky*.6)
    for q, col in ((crest*.60, (255, 232, 226)), (front, (255, 226, 214))): q = (np.clip(q, 0, 1)*keep)[..., None]; o = o+(np.array(col, 'f4')-o)*q
    return np.clip(o+.5, 0, 255).astype('u1')
def back(g, t, N):
    """4:52.8 to 4:55.4, out of the dream again the way it began, through the water: the colours of the spring go out of the reflections, the red of the umbrella
    stays longest and turns, from the red outwards, into the paper of the real one with snow on it. The paper still sways like water, then it is still"""
    W, Hh = g.W, g.H; H.DREAM = 's'; X, Y = np.meshgrid(np.arange(W, dtype='f4'), np.arange(Hh, dtype='f4')); u, v = X/W-.5, (Y/Hh-.5)*Hh/W
    A = g.frame(t, H.s21, 282., 295., N).astype('f4') if t < 295 else None; B = g.frame(t, H.s22, 293., 317., N).astype('f4') if t > 293.55 else None
    if A is not None:
        c = sm(292.85, 294.5, t); lum = A@np.array([.30, .59, .11], 'f4'); red = smooth(.16, .42, (A[..., 0]-np.maximum(A[..., 1], A[..., 2]))/255.); cold = lum[..., None]*np.array([.86, .96, 1.07], 'f4')*(1-.10*c); A = A+(cold-A)*(c*(.86-.80*red))[..., None]
        if B is None: return np.clip(A+.5, 0, 255).astype('u1')
        red = cv2.GaussianBlur(red.astype('f4'), (0, 0), Hh/34.); red = np.clip(red*1.7, 0, 1); cx, cy = .10, -.02; rad = np.hypot(u-cx, (v-cy)*1.25)
    # what is seen through moving water
    amp = Hh*.020*(1-sm(294.2, 295.35, t)); ph = 46*np.hypot(u+.12, (v+.42)*1.5)-9.5*(t-293.); keep = smooth(.085, .13, np.arange(W)/W)[None]; dx, dy = amp*np.sin(ph)*.55*keep, amp*np.sin(ph+.5)*keep
    B2 = cv2.remap(B, (X+dx).astype('f4'), (Y+dy).astype('f4'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if A is None: return np.clip(B2+.5, 0, 255).astype('u1')
    # red first, then in tongues along the ripples, the far corners last
    f = .50*(1-red)+.60*rad+.060*np.sin(ph*.5)+.05*wavy(u*14, v*22+t*.8); p = -.10+1.14*sm(293.55, 294.97, t); m = smooth(-.16, .16, p-f)
    o = A+(B2-A)*m[..., None]; edge = np.exp(-((p-f)/.05)**2)*.05*keep; o = o+(np.array([236, 242, 250], 'f4')-o)*edge[..., None]; return np.clip(o+.5, 0, 255).astype('u1')
_ring = frame
def frame(g, t, N): return back(g, t, N) if t >= 292.7 else _ring(g, t, N)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0].endswith('.jpg'):
        T = [float(x) for x in a[1:-3]]; W, Hh, N = map(int, a[-3:]); g = kit.Stage(W, Hh)
        for i, t in enumerate(T): t0 = time.time(); cv2.imwrite(a[0].replace('.jpg', f'{i}.jpg'), frame(g, t, N)[..., ::-1], [1, 94]); print(t, round(time.time()-t0, 1), flush=True)
    else:
        T0, T1, W, Hh, N = float(a[1]), float(a[2]), *map(int, a[3:6]); g = kit.Stage(W, Hh); n0, n1 = round(T0*48), round(T1*48); t0 = time.time()
        p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{Hh}', '-r', '48', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '12', '-pix_fmt', 'yuv420p', a[0]], stdin=subprocess.PIPE)
        for i in range(n0, n1): p.stdin.write(frame(g, i/48, N).tobytes()); print(i-n0, n1-n0, round(time.time()-t0, 1), flush=True) if i % 12 == 0 else None
        p.stdin.close(); p.wait(); print('done', flush=True)
