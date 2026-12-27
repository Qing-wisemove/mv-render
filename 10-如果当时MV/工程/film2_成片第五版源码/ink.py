"""ink.py : people as brush painting. The acted figure is only a hidden armature: its outline, the main folds and a few marks of the face are found on it and then painted, stroke by stroke, on a small sheet of paper (a texture) that hangs in the scene at the right depth.
12 drawings a second; between two drawings the sheet only follows the camera."""
import math, numpy as np, cv2, moderngl as mg
from eng import COMMON, look, persp
S_ = 896                                                                    # side of the sheet the outlines are searched on
GRP = {5: 1, 7: 1, 8: 2, 13: 3, 6: 4, 2: 5, 28: 5, 1: 6, 3: 7, 4: 7, 9: 8, 12: 9, **{k: 6 for k in range(20, 28)}}
VS = '#version 430\nin vec3 p;in vec3 n;in vec2 t;in vec4 x;uniform mat4 VP,M;uniform vec3 eye,L;out vec2 u;out vec4 X;out float hl;out float z;out float ff;void main(){vec4 w=M*vec4(p,1);vec3 N=normalize(mat3(M)*n);vec3 V=normalize(eye-w.xyz);ff=dot(N,V);hl=dot(N,L)*.5+.5;u=t;X=x;z=length(eye-w.xyz);if(abs(x.x-9.)<.5)w.xyz+=normalize(eye-w.xyz)*.09;gl_Position=VP*w;}'
FS = '#version 430\nin vec2 u;in vec4 X;in float hl,z,ff;uniform int gmap[32];layout(location=0) out vec4 a;layout(location=1) out vec4 b;void main(){int id=int(X.x+.5);float G=float(gmap[id]);if(id==5&&u.y>0.&&abs(u.x)<.66*u.y+.02)G=9.;a=vec4(G,X.y,hl,z);b=vec4(u,X.x,gl_FrontFacing?1.:0.);}'
VR = '#version 430\nin vec2 p;in vec4 s;in vec4 c;in vec4 d;uniform float S;out vec4 k;out vec4 col;out vec4 e;void main(){k=s;col=c;e=d;gl_Position=vec4(p/S*2.-1.,0,1);}'
FR = COMMON+'''in vec4 k;in vec4 col;in vec4 e;out vec4 o; // k: across -1..1, along 0..1, length/width, seed   e: dryness, press at start, softness, -
void main(){float v=k.x,s=k.y,l=k.z,sd=k.w*37.;if(e.w>.5){float a_=atan(v,s*2.-1.),r_=length(vec2(v,s*2.-1.))+(vn(vec2(a_*1.6+sd,sd))-.5)*.20;float al_=smoothstep(1.,1.-max(e.z,.05),r_)*clamp(col.a*(.85+.25*r_*r_),0.,1.);o=vec4(col.rgb*al_,al_);return;}float ed=(vn(vec2(s*l*1.1+sd,floor(v+1.)*7.+sd))-.5)*.34+(vn(vec2(s*l*4.+sd,floor(v+1.)*5.))-.5)*.12;float a=smoothstep(1.02,1.02-max(e.z,.08),abs(v)+ed);
 float br=vn(vec2(v*7.+sd,s*l*.22+sd))*.62+vn(vec2(v*17.+sd*2.,s*l*.35))*.38;float dr=e.x*(.25+.75*smoothstep(.30,1.,s));a*=smoothstep(dr-.16,dr+.14,br+.16);float pool=.82+.30*pow(abs(v),4.)+e.y*exp(-s*l*.55);a*=clamp(col.a*pool,0.,1.);o=vec4(col.rgb*a,a);}'''
VQ = '#version 430\nout vec2 u;void main(){u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(u*2.-1.,0,1);}'
FW = COMMON+'''in vec2 u;out vec4 o;uniform sampler2D A,B,D,E2;uniform vec3 paper,ink,tint[10];uniform vec4 conc[10];uniform float hh,S,seed,drk;uniform vec4 ax;uniform vec2 run; // D: signed distance (in heads) all, robe, sleeve, hair   E2: skin, dark cloth, ribbon, trousers   conc: light side, shade side, edge pool, streak
float w2(float d,float w){return smoothstep(-w,w,d);}
void main(){vec2 q=(u-ax.xy)*S/hh+20.;vec2 wb=vec2(fbm(q*3.1+seed)-.5,fbm(q*3.1+9.+seed)-.5)*.055+vec2(vn(q*17.)-.5,vn(q*17.+5.)-.5)*.016;vec2 v=u+wb*hh/S;vec4 d=texture(D,v),g=texture(E2,v);vec4 a=texture(A,u),b=texture(B,u);float al=max(w2(d.r-.006,.008),max(max(w2(d.a,.011),w2(g.b,.008)),w2(g.r,.010)));if(al<.003){o=vec4(0);return;}
 vec3 c=paper*(.965+.05*fbm(q*9.)+.02*vn(q*60.));float gr=vn(q*46.)*.5+vn(q*95.)*.5;vec2 lk=b.xy*vec2(3.,5.);float cl=fbm(lk*1.7+seed*.3+3.);float fold=smoothstep(.25,.8,a.g);
 float hl=0.;float W=0.;for(int i=-3;i<=3;i++)for(int j=-3;j<=3;j++){vec4 t=texture(A,u+vec2(i,j)*.085*hh/S/3.);if(t.r>.5){hl+=t.b;W+=1.;}}hl=W>0.?hl/W:.6;float sh=smoothstep(.70,.24,hl+(cl-.5)*.26);
 float dn=dot(u-ax.xy,ax.zw)/max(dot(ax.zw,ax.zw),1e-6);float wet=fbm(lk*.9+seed*.7+11.);float wb2=fbm(q*1.3+wet*2.);float rn=smoothstep(run.y,1.02,dn+(wet-.5)*.45+(wb2-.5)*.25);float bk=1.-smoothstep(.0,.035,abs(wb2-.52));
 float m[6]=float[6](w2(d.g,.012),w2(d.b,.012),w2(g.g,.009),w2(g.a,.012),w2(g.r,.012),w2(d.a,.011));float ds[6]=float[6](d.g,d.b,g.g,g.a,g.r,d.a);int ix[6]=int[6](1,2,3,7,6,5);
 for(int k=0;k<6;k++){if(m[k]<.002)continue;vec4 cn=conc[ix[k]];float x=mix(cn.x,cn.y,sh)+fold*.05*step(float(k),1.5);x*=.80+.45*cl;if(k<2||k==3){x+=run.x*rn*(.55+.6*sh)*(k==1?.75:1.);x+=.10*bk*smoothstep(.12,.5,x);x*=.86+.30*wet;}x+=cn.z*exp(-max(ds[k],0.)/.022)*(.55+.9*fbm(q*4.+2.));float st=vn(vec2(b.x*34.,b.y*1.6+3.))*.6+vn(vec2(b.x*80.,b.y*2.4))*.4;x*=1.-(cn.w+(k<2||k==3?.55*run.x*rn:0.))*smoothstep(.50,.72,st)*(.4+.6*smoothstep(.30,.62,hl));x*=1.-.16*(gr-.5)*2.;x=clamp(x,0.,.97);c=mix(c,tint[ix[k]],x*m[k]);}
 {float r=w2(g.b,.008);c=mix(c,tint[8]*(.82+.30*cl),r*.94);}
 o=vec4(c*al,al);}'''
def sm(a, b, x): u = np.clip((x-a)/(b-a), 0, 1); return u*u*(3-2*u)
def gauss1(P, s, closed):
    n = max(int(3*s), 1); k = np.exp(-.5*(np.arange(-n, n+1)/max(s, 1e-3))**2); k /= k.sum(); Q = np.concatenate([P[-n:], P, P[:n]]) if closed else np.concatenate([np.repeat(P[:1], n, 0), P, np.repeat(P[-1:], n, 0)]); return np.stack([np.convolve(Q[:, i], k, 'valid') for i in range(2)], 1)
def resample(P, step, closed=False):
    if closed: P = np.concatenate([P, P[:1]])
    d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); n = max(int(d[-1]/step), 2); u = np.linspace(0, d[-1], n+1); return np.stack([np.interp(u, d, P[:, i]) for i in range(2)], 1)
class Pen:
    """collects strokes as ribbons"""
    def __init__(s): s.v = []
    def dab(s, c, rx, ry, ang, col, den, soft=.3, seed=0.):
        d = np.array([-math.sin(ang), math.cos(ang)])*ry; s.line(np.array([c-d, c+d]), rx*2, col, den, 0., [1., 1.], 0., soft, seed, 1.)
    def line(s, P, w, col, den, dry=.3, prof=None, press=.25, soft=.35, seed=0., dabbed=0.):
        P = np.asarray(P, float)
        if len(P) < 2: return
        L = np.hypot(*np.diff(P, axis=0).T).sum()
        if L < (.4 if dabbed else 1.): return
        P = resample(P, max(L/64, 1.2)); n = len(P); u = np.linspace(0, 1, n); T = np.gradient(P, axis=0); T /= np.hypot(*T.T)[:, None]+1e-9; N = np.stack([-T[:, 1], T[:, 0]], 1); pr = np.interp(u, np.linspace(0, 1, len(prof)), prof) if prof is not None else np.interp(u, [0, .06, .3, .7, 1], [.55, 1., .72, .80, .10]); wd = w*pr/2; A, B = P-N*wd[:, None], P+N*wd[:, None]; at = lambda Q, x: np.concatenate([Q, np.full((n, 1), x), u[:, None], np.full((n, 1), L/w), np.full((n, 1), seed), np.tile([*col, den], (n, 1)), np.tile([dry, press, soft, dabbed], (n, 1))], 1); a, b = at(A, -1.), at(B, 1.); q = np.stack([a[:-1], b[:-1], b[1:], a[:-1], b[1:], a[1:]], 1); s.v.append(q.reshape(-1, 14))
class Ink:
    def __init__(s, E, layer=1400):
        c = s.c = E.c; s.E = E; s.pg = c.program(vertex_shader=VS, fragment_shader=FS); s.pr = c.program(vertex_shader=VR, fragment_shader=FR); s.pw = c.program(vertex_shader=VQ, fragment_shader=FW); s.vq = c.vertex_array(s.pw, []); s.LS = layer
        s.ta, s.tb = [c.texture((S_, S_), 4, dtype='f4') for _ in range(2)]; s.gb = c.framebuffer([s.ta, s.tb], c.depth_renderbuffer((S_, S_))); s.td, s.te = [c.texture((S_, S_), 4, dtype='f4') for _ in range(2)]
        for t in (s.ta, s.tb): t.filter = mg.NEAREST, mg.NEAREST
        for t in (s.ta, s.tb, s.td, s.te): t.repeat_x = t.repeat_y = False
        s.pg['gmap'].value = [GRP.get(i, 0) for i in range(32)]; s.sheets = {}; s.marks = {}
    def sheet(s, n):
        if n not in s.sheets: t = s.c.texture((s.LS, s.LS), 4, dtype='f2'); t.repeat_x = t.repeat_y = False; z = s.c.texture((S_//2, S_//2), 1, dtype='f4'); z.repeat_x = z.repeat_y = False; z.filter = mg.NEAREST, mg.NEAREST; s.sheets[n] = dict(t=t, z=z, f=s.c.framebuffer([t]), key=None)
        return s.sheets[n]
    # ---- where the marks of a face sit on the armature
    def mark(s, name, take):
        if name in s.marks: return s.marks[name]
        import act; z = np.load(take, allow_pickle=True); rv, rid = z['rv'], z['rid']; M = {}; ix = lambda p: np.where(rid == p)[0]
        for sg, k in ((1, 'l'), (-1, 'r')):
            def bins(i, n, pick=None):
                x = rv[i, 0]*sg; e = np.linspace(x.min(), x.max()+1e-6, n+1); O = []
                for a, b in zip(e[:-1], e[1:]):
                    q = i[(x >= a) & (x < b)]
                    if len(q): 
                        if pick: y = rv[q, 1]; q = q[y >= np.quantile(y, pick)]
                        O.append(q)
                return O
            b = ix(27); M['brow'+k] = bins(b[rv[b, 0]*sg > 0], 6); l = ix(26); l = l[rv[l, 0]*sg > 0]; M['lid'+k] = bins(l, 8, .45); i = ix(23); i = i[rv[i, 0]*sg > 0]; M['iris'+k] = i; e = ix(25); e = e[(rv[e, 0]*sg > 0)]; y0 = np.median(rv[i, 1]); lo = e[rv[e, 1] < y0-.004]; M['low'+k] = bins(lo, 6) if len(lo) > 12 else []
        m = ix(21); f = m[rv[m, 2] > np.quantile(rv[m, 2], .45)]; x = rv[f, 0]; e = np.linspace(np.quantile(x, .02), np.quantile(x, .98)+1e-6, 8); M['mouth'] = [f[(x >= a) & (x < b)] for a, b in zip(e[:-1], e[1:]) if ((x >= a) & (x < b)).any()]
        k = ix(20); mid = k[(abs(rv[k, 0]) < .012) & (rv[k, 1] < rv[M['irisl'], 1].mean()-.008) & (rv[k, 1] > rv[m, 1].mean()+.004)]; tip = mid[rv[mid, 2].argmax()]; M['tip'] = tip; bl = mid[(rv[mid, 1] < rv[tip, 1]-.003)]; M['base'] = bl[abs(rv[bl, 1]-(rv[tip, 1]-.009)).argmin()] if len(bl) else tip; M['bridge'] = mid[rv[mid, 1].argmax()]; s.marks[name] = M; return M
    # ---- the marks, in hundredths of a head: origin between and just above the eyes, x to the wearer's left, y down
    DR = {'she': dict(brow=((6.2, -6.5), (14, -11.5), (22.5, -6.5)), lid=((6.3, 3.4), (12.5, -1.6), (20.2, 3.2)), shut=((6.5, 5.0), (13, 8.6), (20, 5.2)), eye=13.0, pr=2.7, mouth=((-6.6, 24.2), (0, 25.4), (6.6, 24.2)), smile=((-8.4, 22.8), (0, 29.0), (8.4, 22.8)), w=.90),
          'he': dict(brow=((6.0, -4.6), (14.5, -8.2), (23.5, -5.2)), lid=((6.3, 3.2), (13, .2), (20.6, 3.4)), shut=((6.5, 5.0), (13, 7.6), (20, 5.4)), eye=13.2, pr=2.4, mouth=((-6.4, 25.4), (0, 25.6), (6.4, 25.4)), smile=((-7.8, 24.4), (0, 28.4), (7.8, 24.4)), w=1.)}
    def skull(s, name, take):
        if ('sk', name) in s.marks: return s.marks['sk', name]
        from scipy.spatial import cKDTree; z = np.load(take, allow_pickle=True); rv, rid = z['rv'], z['rid']; ey = rv[rid == 23].mean(0); f = rv[(rid == 20) & (rv[:, 2] > ey[2]-.075)]; m = rv[rid == 21]; tip = rv[s.mark(name, take)['tip']]; H_ = (ey[1]-np.quantile(rv[rid == 21, 1], .5))/.205; s.marks['sk', name] = (ey, H_, cKDTree(f[:, :2]), f, tip); return s.marks['sk', name]
    def features(s, pen, name, M, K, fs, hh, hs, px_, vis, fwd, vw, ink, st):
        d = s.DR['she' if name.startswith('she') or name == 'seat' else 'he']; ey, H_, tr, f, tip = s.skull(name, s.take_[name]); mo = (fs or {}).get('mo', {}); op = 1-min(mo.get('EYE_Close', 0.), 1); sm_ = min(mo.get('MTH_Fun', 0.)/1.2, 1); ao = mo.get('MTH_A', 0.)/.62; br = (fs or {}).get('brow', 0.); gz = (fs or {}).get('gaze', (0, 0)); far, mid = hs < 40, hs < 100
        def W3(q):                                                                      # hundredths of a head -> on the skin -> the world
            q = np.asarray(q, float); xy = np.stack([ey[0]+q[:, 0]/100*H_, ey[1]+(4.-q[:, 1])/100*H_], 1); ds, i = tr.query(xy, 6); w = 1/(ds+.002); zz = (f[i, 2]*w).sum(1)/w.sum(1)+.0015; p3 = np.concatenate([xy, zz[:, None], np.ones((len(q), 1))], 1); p3 = p3@K.T; return p3@M[:3, :3].T+M[:3, 3]
        bz = lambda a, b, c, n=11: (lambda t: (1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c))(np.linspace(0, 1, n)[:, None]); U = d['w']*(1.15 if mid else 1.)
        def go(P, w, den, prof, dry=.06, sd=0., keep=.5, soft=.45, col=None):
            q3 = W3(P); ok = vis(q3)
            if ok.mean() < keep: return
            e_ = np.flatnonzero(np.diff(np.concatenate([[0], ok.astype(int), [0]]))); a_, b_ = max(zip(e_[::2], e_[1::2]), key=lambda r: r[1]-r[0])      # one unbroken run: a strand of hair in front stays in front
            if b_-a_ < 3 and len(q3) > 6: return
            q2 = px_(q3[a_:b_]); len(q2) > 1 and pen.line(q2, max(w*U/100*hh, .9), ink if col is None else col, den, dry, prof, seed=sd, press=.05, soft=soft)
        mix = lambda A_, B_, k: [tuple(np.array(a)*(1-k)+np.array(b)*k) for a, b in zip(A_, B_)]
        for sg in (1, -1):
            m = lambda P: [(p[0]*sg, p[1]) for p in P]; bo = [(p[0], p[1]-br*3.2) for p in d['brow']]
            if not far: go(bz(*m(bo)), 1.9, .46, [.55, 1., .9, .5, .08], dry=.20, sd=1.+sg*.1)
            cl = np.clip((1-op)/.75, 0, 1); ld = mix(d['lid'], d['shut'], cl**1.3); ld = [ld[0], (ld[1][0], ld[1][1]+1.2*sm_*(1-cl)), ld[2]]; L_ = bz(*m(ld)); go(L_, 2.5 if not far else 4.2, .93, [.30, .80, 1.05, 1.0, .45] if sg*1 else None, sd=2.+sg*.1)
            if not far and op > .22:
                gx, gy = gz; cx = sg*d['eye']+gx*2.6; ty = np.interp(abs(cx), [p[0] for p in ld], [ld[0][1], (ld[0][1]+2*ld[1][1]+ld[2][1])/4, ld[2][1]]); hgt = d['pr']*2.05*min(op*1.15, 1); c0 = W3([(cx, ty+hgt*.46+gy*.5)]); ex = W3([(cx-d['pr'], ty+hgt*.46), (cx+d['pr'], ty+hgt*.46), (cx, ty-.2), (cx, ty+hgt)])
                if vis(c0)[0]:
                    q = px_(np.concatenate([c0, ex])); rx = np.hypot(*(q[2]-q[1]))/2; ry = np.hypot(*(q[4]-q[3]))/2; ang = math.atan2(q[3][0]-q[4][0], -(q[4][1]-q[3][1]))*-1; pen.dab(q[0], rx, ry, ang, ink, .95, .22, 3.)
                    if hs > 130: pen.dab(q[0]+(q[3]-q[0])*.42+(q[1]-q[0])*.30, rx*.24, rx*.24, 0., st['paper'], .85, .5, 1.)
            if hs > 130 and op > .3: go(bz((sg*11.5, 7.4), (sg*15.5, 8.0), (sg*19.6, 5.6)), .8, .26, [.1, .7, 1., .3], sd=4.)
            if not far:
                c1 = W3([(sg*17.5, 13.5)]); e1 = W3([(sg*17.5-6, 13.5), (sg*17.5+6, 13.5), (sg*17.5, 10.6), (sg*17.5, 16.4)])
                if vis(c1)[0]: q = px_(np.concatenate([c1, e1])); pen.dab(q[0], np.hypot(*(q[2]-q[1]))/2, np.hypot(*(q[4]-q[3]))/2, 0., st.get('cheek', (.72, .30, .20)), st.get('blush', .10)*(1+.6*sm_), 1., 5.)
        if far: return
        side = np.sign((np.cross(fwd, vw))[1]) or 1.; mt = mix(d['mouth'], d['smile'], sm_); go(bz(*mt), 1.35, .74, [.55, .95, .60, .95, .45], sd=5., keep=.45)
        if ao > .18: dn = 1.0+3.6*min(ao, 1); go(bz((mt[0][0]*.55, mt[0][1]+dn*.55), (0, mt[1][1]+dn*1.35), (mt[2][0]*.55, mt[2][1]+dn*.55)), 1.0, .50, [.2, .9, .9, .2], sd=6.)
        ty = (ey[1]-tip[1])/H_*100+4; go([(side*.6, ty-3.2), (side*1.7, ty-.6), (side*1.2, ty+1.3), (-side*1.0, ty+1.7)], .95, .50, [.15, .7, 1., .25], sd=7., keep=.4)
    # ---- one drawing
    def paint(s, name, v, F, M, eye, vm, pm, light, st, seed, face=True, take=None, K=None, fs=None):
        """v: baked vertices, M model matrix, vm / pm camera. st: paper, ink, tint{group: rgb}, conc{group: 4}. returns the sheet with its corners in clip space"""
        c = s.c; sh = s.sheet(name); s.take_ = getattr(s, 'take_', {}); s.take_[name] = take; W, H = s.E.W, s.E.H; P4 = np.concatenate([v[:, :3], np.ones((len(v), 1))], 1)@M.T; C = P4@(pm@vm).T; ok = C[:, 3] > .05
        if not ok.any(): return None
        nd = C[ok, :2]/C[ok, 3:]; lo, hi = np.maximum(nd.min(0), -1.12), np.minimum(nd.max(0), 1.12)
        if (hi <= lo).any(): return None
        px = np.array([W/2, H/2]); ce = (lo+hi)/2*px; side = max((hi-lo)*px)*1.10+12; crop = np.eye(4); k = W/side, H/side; crop[0, 0], crop[1, 1] = k; crop[0, 3], crop[1, 3] = -ce[0]/px[0]*k[0], -ce[1]/px[1]*k[1]; Q = crop@pm@vm; hz = float(np.median(np.linalg.norm(P4[ok, :3]-eye, axis=1))); ppm = H/2*pm[1, 1]/hz*S_/side; hh = s.hh = .235*ppm; vb = c.buffer(np.asarray(v, 'f4').tobytes()); ib = c.buffer(np.asarray(F, 'i4').tobytes()); va = c.vertex_array(s.pg, [(vb, '3f 3f 2f 4f', 'p', 'n', 't', 'x')], ib, index_element_size=4)
        gm = {**GRP, **st.get('gmap', {})}; s.pg['gmap'].value = [gm.get(i, 0) for i in range(32)]
        s.pg['VP'].write(Q.T.astype('f4').tobytes()); s.pg['M'].write(M.T.astype('f4').tobytes()); s.pg['eye'].value = tuple(map(float, eye)); s.pg['L'].value = tuple(map(float, light)); s.gb.use(); s.gb.clear(0, 0, 0, 0, depth=1.); c.enable_only(mg.DEPTH_TEST); va.render(); A = np.frombuffer(s.ta.read(), 'f4').reshape(S_, S_, 4); va.release(); vb.release(); ib.release(); G = np.rint(A[..., 0]).astype(np.uint8); pid = np.frombuffer(s.tb.read(), 'f4').reshape(S_, S_, 4)[..., 2]; fm_ = (pid > 19.5) & (pid < 27.5)
        px_ = lambda q: (lambda h_: np.stack([(h_[:, 0]/h_[:, 3]*.5+.5)*S_, (h_[:, 1]/h_[:, 3]*.5+.5)*S_], 1))(np.concatenate([q, np.ones((len(q), 1))], 1)@Q.T)
        # soft shapes: signed distances in head heights
        def sd(m, b=.018): m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(b*hh, .5)) > .5; m = m.astype(np.uint8); return (cv2.distanceTransform(m, cv2.DIST_L2, 3)-cv2.distanceTransform(1-m, cv2.DIST_L2, 3))/hh
        g = {i: G == i for i in range(1, 10)}; al = G > 0; D = np.stack([sd(al, .010), sd(g[1]), sd(g[2]), sd(g[5], .008)], -1).astype('f4'); E2 = np.stack([sd(g[6], .006), sd(g[3] | g[4]), sd(g[8], .006), sd(g[7])], -1).astype('f4'); s.td.write(D.tobytes()); s.te.write(E2.tobytes())
        z = np.where(al, A[..., 3], 0); zz = cv2.resize(np.where(al, z, 1e6).astype('f4'), (S_//2, S_//2), interpolation=cv2.INTER_AREA) if False else np.where(al, z, 1e6)[::2, ::2].astype('f4'); r = max(int(.05*hh/2), 2); zz = cv2.erode(zz, np.ones((2*r+1, 2*r+1), np.uint8)); sh['z'].write(zz.tobytes())
        # ---- washes
        sh['f'].use(); sh['f'].clear(0, 0, 0, 0); c.enable_only(mg.NOTHING)
        for i, t in enumerate((s.ta, s.tb, s.td, s.te)): t.use(i)
        p = s.pw
        i1, i0 = s.marks.setdefault(('ends', name), (P4[:, 1].argmax(), P4[:, 1].argmin())); ea = px_(P4[[i1, i0], :3])/S_
        for q, val in dict(ax=(*ea[0], *(ea[1]-ea[0])), run=st.get('run', (0., .5)), A=0, B=1, D=2, E2=3, paper=st['paper'], hh=hh, S=float(S_), seed=float(seed % 7)).items():
            if q in p: p[q].value = val
        p['tint'].value = [tuple(st['tint'].get(i, st['ink'])) for i in range(10)]; p['conc'].value = [tuple(st['conc'].get(i, (0, 0, 0, 0))) for i in range(10)]; s.vq.render(vertices=3)
        # ---- strokes
        w_ = cv2.GaussianBlur(cv2.resize(al.astype('f4'), (S_//4, S_//4), interpolation=cv2.INTER_AREA), (0, 0), max(.05*hh/4, 1)); LT = cv2.GaussianBlur(cv2.resize(np.where(al, A[..., 2], 0).astype('f4'), (S_//4, S_//4), interpolation=cv2.INTER_AREA), (0, 0), max(.05*hh/4, 1))/np.maximum(w_, .02)      # light, spread a little so that a line reads it steadily
        pen = Pen(); ink = st['ink']; rng = np.random.default_rng(1000+hash(name) % 97); big = hh > 60; lw = hh*st.get('line', .030); cut = lambda P: P
        def outline(m, w, den, dry, minl, smooth=.055, gap=.10, sid=0, other=None, avoid=None, blur=.03):
            m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(blur*hh, .7)) > .5; cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            for ci, q in enumerate(sorted(cs, key=len, reverse=True)[:6]):
                q = q[:, 0].astype(float)+.5
                if len(q) < minl*hh: continue
                P = gauss1(resample(q, 2., True)[:-1], smooth*hh/2, True); n = len(P); T = np.roll(P, -3, 0)-np.roll(P, 3, 0); a = np.unwrap(np.arctan2(T[:, 1], T[:, 0])); w_ = max(int(.10*hh/2), 2); cv = np.abs(np.roll(a, -w_)-np.roll(a, w_)); cv = np.minimum(cv, np.abs(2*np.pi-cv)); br = []
                for i in np.argsort(-cv):
                    if cv[i] < .85: break
                    if all(min(abs(i-j), n-abs(i-j)) > .16*hh/2 for j in br): br.append(int(i))
                edge = (P[:, 0] < 4) | (P[:, 0] > S_-5) | (P[:, 1] < 4) | (P[:, 1] > S_-5); br = sorted(br) or [int(np.argmax(P[:, 1]))]
                # very long runs are taken in two or three pulls of the brush
                cuts = []
                for i, b in enumerate(br):
                    e = br[(i+1) % len(br)]; L = (e-b) % n or n; k = max(int(round(L*2/(2.6*hh))), 1); cuts += [((b+L*j//k) % n, L//k) for j in range(k)]
                for i, (b, L) in enumerate(cuts):
                    if L*2 < minl*hh: continue
                    r1, r2, r3 = np.random.default_rng([sid, ci, i, len(cuts)]).random(3); a0 = int(L*gap*.5*r1); a1 = int(L*(1-gap*r2)); I = (b+np.arange(a0, max(a1, a0+2))) % n; S = P[I]
                    if edge[I].any():                                               # a line that runs off the sheet is kept up to there, not dropped
                        e_ = np.flatnonzero(np.diff(np.concatenate([[0], (~edge[I]).astype(int), [0]])))
                        if not len(e_): continue
                        a_, b_ = max(zip(e_[::2], e_[1::2]), key=lambda r: r[1]-r[0]); S = S[a_:b_]
                        if len(S)*2 < minl*hh*.6: continue
                    at_ = np.clip(np.rint(S).astype(int), 0, S_-1); fo = other[at_[:, 1], at_[:, 0]].mean() if other is not None else 0.
                    if avoid is not None and avoid[at_[:, 1], at_[:, 0]].mean() > .45: continue
                    if S[0, 1] < S[-1, 1]: S = S[::-1]                       # pulled from the top down (y grows upwards here)
                    ll = LT[at_[:, 1]//4, at_[:, 0]//4]; lit = float(ll.mean()); f = 1.25-.55*np.clip((lit-.35)/.4, 0, 1)
                    pr = [[.50, 1.15, .62, .85, .95, .15], [.95, .70, .48, .66, 1.1, .30], [.30, .62, .95, .70, .52, .08]][int(r3*3)]
                    if other is not None:                                           # the seam between sleeve and body is only hinted at, from the armpit down
                        oi = np.convolve(np.pad(other[at_[:, 1], at_[:, 0]].astype(float), 6, 'edge'), np.ones(13)/13, 'valid'); oi = oi[::-1] if at_[0, 1] < at_[-1, 1] else oi; tb = ((S/S_-ea[0])@(ea[1]-ea[0]))/max(((ea[1]-ea[0])**2).sum(), 1e-9); mu = 1-oi*(.97-(0. if sid == 1 else .72)*sm(.25, .33, tb)); pr = np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 6), pr)*np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, len(mu)), mu)
                        if mu.max() < .14: continue
                        on = np.flatnonzero(mu > .10); S = S[on[0]:on[-1]+1]
                        if len(S) < 4: continue
                    lo_ = st.get('lost', 0.)*np.clip((lit-.52)/.22, 0, 1) if sid in (1, 2, 3) else 0.; pen.line(S, w*f*(.85+.35*r1)*(1-.45*(fo > .4))*(1.18 if lo_ < .1 and sid < 4 else 1), ink, den*(.80+.25*f)*(1-.42*(fo > .4))*(1-.55*lo_), min(dry*(.6+.8*r2)+.30*lo_, .85), pr, seed=r1*9)
        near = lambda m, q: cv2.dilate(m.astype(np.uint8), np.ones((2*q+1, 2*q+1), np.uint8)); q_ = max(int(.05*hh), 2); outline(g[1] | g[4] | g[3] | (g[9]), lw*1.10, .86, .42, .45, sid=1, other=near(g[2], q_)); outline(g[2], lw*1.05, .88, .46, .40, sid=2, other=near(g[1] | g[3] | g[4], q_))
        if (g[7].sum() > .1*hh*hh): outline(g[7], lw*.7, .8, .3, .3, sid=3)
        # hands and face: a finer brush, and never along the collar
        outline(g[6] & ~near(fm_, max(int(.02*hh), 1)).astype(bool), lw*(.36 if big else .5), .78, .10, .16, smooth=.016, gap=.04, sid=4, avoid=near(g[9] | g[3] | g[5], max(int(.028*hh), 1)), blur=.006)
        if fm_.sum() > 30: outline(fm_, lw*(.34 if big else .48), .74, .08, .30, smooth=.030, gap=.05, sid=5, avoid=near(g[5] | g[8], max(int(.030*hh), 1)), blur=.010)       # cheek and chin
        if big:                                                                       # the gaps between the fingers
            zf = np.where(g[6], A[..., 3], 0).astype(np.float32); mx = cv2.dilate(zf, np.ones((3, 3), np.uint8)); zn = np.where(g[6], zf, 9e3).astype(np.float32); mn = cv2.erode(zn, np.ones((3, 3), np.uint8)); e = ((mx-mn > .0065) & (mx-mn < .2) & g[6]); 
            if face and take is not None: hc2 = px_((v[s.mark(name, take)['tip']][None, :3]@M[:3, :3].T+M[:3, 3]))[0]; yy, xx = np.mgrid[0:S_, 0:S_]; e &= np.hypot(xx-hc2[0], yy-hc2[1]) > .75*hh
            if e.sum() > 6:
                from skimage.morphology import skeletonize; sk = skeletonize(cv2.dilate(e.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0).astype(np.uint8); n_, lab, stt, _ = cv2.connectedComponentsWithStats(sk, connectivity=8)
                for q in np.argsort(-stt[1:, 4])[:10]+1:
                    if stt[q, 4] < .055*hh: break
                    y, x = np.where(lab == q); pt_ = np.stack([x, y], 1).astype(float); ctr = pt_.mean(0); _, _, vt = np.linalg.svd(pt_-ctr, full_matrices=False); t = (pt_-ctr)@vt[0]; e_ = np.linspace(t.min(), t.max(), 5); B_ = np.array([pt_[(t >= a) & (t <= b)].mean(0) for a, b in zip(e_[:-1], e_[1:]) if ((t >= a) & (t <= b)).any()])
                    if len(B_) > 1: pen.line(B_, lw*.26, ink, .60, .05, [.5, 1., .8, .3], seed=2.)
        # folds: ridges of the shade that run on for a while
        fm = cv2.GaussianBlur(np.where(g[1] | g[2], A[..., 1], 0).astype(np.float32), (0, 0), max(.018*hh, .8)); fm = np.where(cv2.erode((g[1] | g[2]).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=max(int(.05*hh/2), 1)) > 0, fm, 0); bw = (fm > .30).astype(np.uint8)
        if bw.any():
            from skimage.morphology import skeletonize; sk = skeletonize(bw > 0).astype(np.uint8); n_, lab, stt, _ = cv2.connectedComponentsWithStats(sk, connectivity=8); O = []
            for q in np.argsort(-stt[1:, 4])[:st.get('folds', 9)]+1:
                if stt[q, 4] < .40*hh: break
                y, x = np.where(lab == q); pt = np.stack([x, y], 1).astype(float); ctr = pt.mean(0); u_, s_, vt = np.linalg.svd(pt-ctr, full_matrices=False); t = (pt-ctr)@vt[0]; o = np.argsort(t); e = np.linspace(t.min(), t.max(), max(int(len(t)/(.10*hh)), 4)+1); B_ = [pt[(t >= a) & (t <= b)].mean(0) for a, b in zip(e[:-1], e[1:]) if ((t >= a) & (t <= b)).any()]; O.append((stt[q, 4], np.array(B_), int(ctr[0]*7+ctr[1])))
            for L, B_, q in O:
                B_ = gauss1(resample(B_, 3.), .05*hh/3, False)
                if B_[0, 1] < B_[-1, 1]: B_ = B_[::-1]
                r1 = np.random.default_rng(int(len(B_)) % 13).random(); pen.line(B_, lw*.72, ink, .62*float(sm(.38, .75, L/hh)), .38, [.22, 1.0, .72, .40, .05], seed=r1*5)
        # ---- the face, by its size on the sheet of the film
        hs = hh*side/S_*1.0; s.hs = hs
        if face and take is not None:
            mk = s.mark(name, take); R = v[:, :3]@M[:3, :3].T+M[:3, 3]; pt = lambda i: R[np.atleast_1d(i)].mean(0); nose = pt(mk['tip']); hc = R[mk['irisl']].mean(0)*.5+R[mk['irisr']].mean(0)*.5; ax = np.cross(R[mk['irisl']].mean(0)-R[mk['irisr']].mean(0), hc-pt(mk['mouth'][len(mk['mouth'])//2])); ax /= np.linalg.norm(ax)+1e-9; fwd = ax if ax@(nose-hc) > 0 else -ax; vw = (eye-hc)/np.linalg.norm(eye-hc); fc = fwd@vw
            def vis(q3): q2 = px_(q3); i = np.clip(np.rint(q2).astype(int), 0, S_-1); return (A[i[:, 1], i[:, 0], 3] > np.linalg.norm(q3-eye, axis=1)-.030) & (A[i[:, 1], i[:, 0], 0] > 0) & (np.abs(A[i[:, 1], i[:, 0], 0]-5) > .5)
            def curve(B_, w, den, dry=.1, prof=None, rev=False, sd_=0., keep=.45, lift=0.):
                q3 = np.array([pt(b) for b in B_]); ok_ = vis(q3+fwd*.004)
                if ok_.mean() < keep: return
                a_ = np.where(ok_)[0]; q3 = q3[a_.min():a_.max()+1]; q2 = px_(q3)+[0, lift*hh]; q2 = q2[::-1] if rev else q2
                if len(q2) > 1: pen.line(gauss1(resample(q2, max(.01*hh, .8)), .035*hh/max(.01*hh, .8)*.6, False), w*hh, ink, den, dry, prof, seed=sd_, press=.1, soft=.45)
            if fc > -.15: s.features(pen, name, M, K, fs, hh, hs, px_, vis, fwd, vw, ink, st)
        if pen.v:
            q = np.concatenate(pen.v).astype('f4'); vb = c.buffer(q.tobytes()); va = c.vertex_array(s.pr, [(vb, '2f 4f 4f 4f', 'p', 's', 'c', 'd')]); s.pr['S'].value = float(S_); c.enable_only(mg.BLEND); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; sh['f'].use(); va.render(); va.release(); vb.release(); c.enable_only(mg.NOTHING)
        sh['t'].build_mipmaps(); sh['t'].filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; sh['rect'] = (ce, side); sh['n'] = len(pen.v); return sh

h_ = lambda c: tuple(int(c[i:i+2], 16)/255 for i in (0, 2, 4))
INK = h_('1d2024')
# conc = light side, shade side, pooled edge, dry streaks
NIGHT = dict(paper=h_('f1efe6'), ink=INK, line=.034, folds=8, tint={1: h_('2a2f36'), 2: h_('2a2f36'), 3: INK, 4: INK, 5: INK, 6: h_('6b5a4c'), 7: INK, 8: h_('b81f1f')}, conc={1: (.05, .30, .22, .10), 2: (.02, .20, .20, .08), 3: (.74, .90, .15, .30), 4: (.66, .86, .15, .35), 5: (.86, .97, .08, .42), 6: (.03, .16, .06, 0.), 7: (.60, .82, .2, .25)})
HE_M = dict(paper=h_('efe0c2'), ink=INK, line=.034, folds=8, tint={1: h_('1f5a6e'), 2: h_('1f5a6e'), 3: h_('1b2b38'), 4: h_('33563f'), 5: INK, 6: h_('b0683a'), 7: h_('22303a'), 8: h_('b81f1f')}, conc={1: (.46, .80, .28, .14), 2: (.38, .72, .28, .14), 3: (.78, .92, .15, .25), 4: (.62, .82, .2, .25), 5: (.88, .97, .08, .40), 6: (.10, .26, .08, 0.), 7: (.66, .85, .2, .25)})
SHE_M = dict(paper=h_('f2e6cb'), ink=INK, line=.032, folds=8, gmap={7: 7}, tint={1: h_('8a6a44'), 2: h_('8a6a44'), 3: h_('2f6b4c'), 4: h_('274b63'), 5: INK, 6: h_('b0683a'), 7: h_('2f6b4c'), 8: h_('b81f1f')}, conc={1: (.02, .20, .16, .05), 2: (.02, .18, .16, .05), 3: (.60, .82, .2, .2), 4: (.70, .88, .2, .25), 5: (.88, .97, .08, .40), 6: (.10, .26, .08, 0.), 7: (.44, .78, .30, .14)})
def mixst(a, b, w):
    w = round(min(max(w, 0), 1)*30)/30; f = lambda p, q: tuple(x*(1-w)+y*w for x, y in zip(p, q)); return dict(paper=f(a['paper'], b['paper']), ink=a['ink'], line=a['line'], folds=a['folds'], tint={k: f(a['tint'][k], b['tint'][k]) for k in a['tint']}, conc={k: f(a['conc'][k], b['conc'][k]) for k in a['conc']}, gmap=a.get('gmap', {}), run=f(a.get('run', (0., .5)), b.get('run', (0., .5))), lost=a.get('lost', 0.)*(1-w)+b.get('lost', 0.)*w, blush=a.get('blush', .1)*(1-w)+b.get('blush', .1)*w)

# pure ink for the whole film: only the ribbon has a colour; memory differs from tonight by warm paper and wetter, darker washes
G1, G2 = h_('24292f'), h_('2c3238')
HE_P = dict(run=(.62, .40), lost=1., paper=h_('efe3ca'), ink=INK, line=.040, folds=9, blush=.07, tint={1: G1, 2: G1, 3: INK, 4: INK, 5: INK, 6: h_('8a5a3c'), 7: INK, 8: h_('b81f1f')}, conc={1: (.13, .50, .26, .14), 2: (.07, .42, .24, .12), 3: (.80, .94, .12, .30), 4: (.80, .94, .12, .35), 5: (.88, .97, .08, .42), 6: (.05, .20, .06, 0.), 7: (.70, .88, .2, .25)})
SHE_P = dict(run=(.78, .34), lost=1., paper=h_('f3e8d0'), ink=INK, line=.036, folds=9, blush=.12, gmap={7: 7}, tint={1: G2, 2: G2, 3: INK, 4: INK, 5: INK, 6: h_('8a5a3c'), 7: G1, 8: h_('b81f1f')}, conc={1: (.0, .34, .20, .10), 2: (.0, .40, .22, .12), 3: (.52, .78, .2, .25), 4: (.78, .92, .15, .3), 5: (.88, .97, .08, .42), 6: (.05, .20, .06, 0.), 7: (.26, .64, .30, .20)})
NIGHT_P = dict(NIGHT, run=(.80, .30), conc={**NIGHT['conc'], 1: (.10, .62, .24, .14), 2: (.07, .52, .24, .14)}, lost=.8, line=.040, folds=9, blush=.0)
SEAT_P = dict(SHE_P, paper=h_('d9d8d2'), blush=.0)
