"""look.py OUT.jpg W H N COLS  TAKE:t:azimuth:height:distance[:aimheight] ... : figures against plain silk, for checking"""
import sys, os, math, time, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng as En, geo as G, people as Pe; from PIL import Image; from act import D
W, H, N, C = map(int, sys.argv[2:6]); E = En.Engine(W, H, N, light=True); T = {}; O = []; [Pe.facetex_to(E, 'ft_'+w, D+w+'_vrm.npz') for w in ('he', 'she')]; E.mesh('floor', *G.rect([(-30, 0, -30), (-30, 0, 30), (30, 0, 30), (30, 0, -30)])); B = os.environ.get('BAKE', D+'take')
for a in sys.argv[6:]:
    n, t, az, hh, d, *r = a.split(':'); t, az, hh, d = map(float, (t, az, hh, d)); T.setdefault(n, Pe.Take(f'{B}/{n}.npz')); k = T[n]; pal = dict(he=Pe.HE, arrive=Pe.HE, she=Pe.SHE, crowd=Pe.CROWD, hallm=Pe.HALL, hallf=Pe.HALLF)[n]
    def sc(q):
        v = k.v(q); c = v[k.rid.shape[0]*0:len(k.rid), :3]; m = np.array([np.median(c[:, 0]), 0, np.median(c[:, 2])]); F_ = k.F[(k.F < len(k.rid)).all(1)] if os.environ.get('BARE') else k.F; E.mesh(n, v, F_); g = m+[0, float(r[0]) if r else .95, 0]; e = g+np.array([math.sin(math.radians(az))*d, hh-(g[1]), math.cos(math.radians(az))*d]); L = np.array([math.sin(math.radians(az-50)), .9, math.cos(math.radians(az-50))])
        return dict(eye=e, at=g, fov=.6, Ld=L, Lc=tuple(float(q) for q in os.environ.get('LC', '2.1,1.95,1.7').split(',')), Sk=(.50, .50, .50), Gd=(.34, .30, .25), lat=g, lrad=1.6, bg=(.62, .53, .38), bloom=.12, vig=.2, lev=1.05), [dict(mesh='floor', mat=2, col=(.80, .72, .58)), (dict(mesh=n, mat=17, pal=dict(he=Pe.HE2, arrive=Pe.HE2, she=Pe.SHE2)[n], idn=.1, ft='ft_she' if n == 'she' else 'ft_he', pat=(.0, .0, 1., 1)) if n in ('he', 'she', 'arrive') else dict(mesh=n, mat=10, pal=pal, idn=.1, pat=(6., .5, .8, 0)))]
    t0 = time.time(); O.append(Image.fromarray(E.frame(round(t*24), 24, sc))); print(a, round(time.time()-t0, 2), 's', k.nv, len(k.F), flush=True)
w, h = O[0].size; S = Image.new('RGB', (w*C, h*-(-len(O)//C))); [S.paste(o, (i % C*w, i//C*h)) for i, o in enumerate(O)]; S.save(sys.argv[1], quality=90)
