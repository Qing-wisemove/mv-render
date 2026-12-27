"""ferry2.py : 91.2-117 s, the ferry steps, second staging: the camera travels, dives through the water into the other season, and is wiped back by the boat. Above the water it snows on one man; in the water it rains peach blossom on two.
python film2/ferry2.py OUT.jpg SONGTIME [W H]   |   python film2/ferry2.py OUT.mkv T0 T1 W H"""
import sys, math, time, numpy as np, moderngl as mg, cv2; sys.path.insert(0, 'film2')
from snow import box, rot, beam, tube, grid, rows, lathe, move, twigs, plumes, look, persp, LEAF, NOISE, VQ, FP, nz
sm = lambda a, b, x: (lambda u: u*u*(3-2*u))(min(max((x-a)/(b-a), 0), 1)); lerp = lambda a, b, k: np.asarray(a, float)*(1-k)+np.asarray(b, float)*k
import builtins; print = builtins.print
def key(t, *K):
    """smooth path through (time, value) rows"""
    T = [k[0] for k in K]; V = [np.atleast_1d(np.asarray(k[1], float)) for k in K]
    if t <= T[0]: return V[0]
    if t >= T[-1]: return V[-1]
    i = max(j for j in range(len(T)) if T[j] <= t); a = V[max(i-1, 0)]; b, c = V[i], V[i+1]; d = V[min(i+2, len(T)-1)]; h = T[i+1]-T[i]; u = (t-T[i])/h; m0 = (c-a)/(T[i+1]-T[max(i-1, 0)])*h if i > 0 else 0*b; m1 = (d-b)/(T[min(i+2, len(T)-1)]-T[i])*h if i+2 < len(T) else 0*b; return (2*u**3-3*u*u+1)*b+(u**3-2*u*u+u)*m0+(-2*u**3+3*u*u)*c+(u**3-u*u)*m1
Z0, ZW = -8.0, -13.2; GC, GR = np.array([0, 2.32, ZW]), 1.36; HE = np.array([.0, .22, -8.52]); ZB, XB0, TB0, VB = -4.55, 7.2, 101.62, 2.2; TS = 104.88; XE = .55
# ---------------------------------------------------------------- the place
def place():
    ST, SN, WL, WD = [], [], [], []; r = np.random.default_rng(1)
    def lie(x0, x1, y, z0, z1, h=.045, seed=0):
        """snow resting on a ledge: soft thickness, a crumbling front edge"""
        g = np.random.default_rng(seed); a = g.random(60); f = lambda u: np.interp(u*59, np.arange(60), a); return grid(lambda u, v: np.stack([x0+(x1-x0)*u, y+h*(.55+.7*f(u))*np.clip(np.minimum(v, 1-v)*9+.05, 0, 1)**.5, z0+(z1-z0)*v+(.035*(f(np.clip(u*1.7 % 1, 0, 1))-.5))*(v < .2)], -1), 90, 8)
    for i in range(6): y = .04+.18*i; z = Z0-.34*i; ST.append(box((0, y-.5, z-.17-.6), (4.5, 1., 1.54))); ST.append(box((0, y-.012, z-.16), (4.54, .05, .36))); (i > 0) and SN.append(lie(-2.25, 2.25, y+.012, z-.015, z-.36, .040+.008*i, i))
    ST.append(box((0, .42, (Z0-2.04+ZW)/2-.4), (58, 1.04, abs(ZW-Z0+2.04)+.8))); SN.append(lie(-28, 28, .945, Z0-2.02, ZW+.02, .06, 9))
    for s in (-1, 1): ST.append(beam((s*2.42, .02, Z0+.10), (s*2.42, 1.12, Z0-2.1), .30, .26)); SN.append(tube([(s*2.42, .16+1.10*k, Z0+.10-2.2*k) for k in np.linspace(.04, 1, 14)], .115, 8)); ST.append(box((s*15.3, .40, Z0-1.9), (25.5, 1.3, .5))); SN.append(lie(min(s*2.6, s*28), max(s*2.6, s*28), 1.05, Z0-1.62, Z0-2.18, .075, 20+s))
    # the wall and its round gate
    X, Y0, Y1 = 27., .90, 4.05
    def face(z):
        def f(u, v):
            a = v*2*np.pi; c, s = np.cos(a), np.sin(a); k = np.minimum(np.where(c > 0, X, X)/np.maximum(np.abs(c), 1e-6), np.where(s > 0, Y1-GC[1], GC[1]-Y0)/np.maximum(np.abs(s), 1e-6)); r_ = GR+(np.maximum(k, GR)-GR)*u; return np.stack([GC[0]+r_*c, GC[1]+r_*s, 0*c+z], -1)
        return grid(f, 30, 241)
    F = face(ZW); F[:, 3:] = (0, 0, 1); WL.append(F); th = np.linspace(0, 2*np.pi, 97); WL.append(grid(lambda u, v: np.stack([GC[0]+GR*np.cos(v*2*np.pi), GC[1]+GR*np.sin(v*2*np.pi), ZW-.36*u], -1), 3, 97)); ST.append(tube(np.stack([GC[0]+(GR+.035)*np.cos(th), GC[1]+(GR+.035)*np.sin(th), 0*th+ZW+.02], 1), .055, 8))
    WD.append(box((0, Y1+.06, ZW), (54, .16, .62)))
    for s in (1, -1):
        WD.append(grid(lambda u, v: np.stack([(u-.5)*54*s, Y1+.13+.30*(1-v)**1.2, ZW+s*(.06+.42*v)], -1), 2, 6))
        for x in np.arange(-24, 24.01, .17): v = np.linspace(0, 1.03, 6); p = np.stack([0*v+x, Y1+.155+.30*np.clip(1-v, 0, 1)**1.2, ZW+s*(.06+.42*v)], 1); (s > 0) and WD.append(tube(p, .038, 7)); (s > 0) and SN.append(tube(p[:5]+[0, .035, 0], .034, 6))
    WD.append(tube([(-27, Y1+.50, ZW), (27, Y1+.50, ZW)], .085, 8)); SN.append(tube([(x, Y1+.575+.012*math.sin(x*5), ZW) for x in np.linspace(-27, 27, 270)], .072, 8))
    WD.append(tube([(1.52, -.6, -7.72), (1.50, .62, -7.72), (1.505, .84, -7.72)], [.075, .070, .066], 12)); WD += [tube([(1.50+.085*math.cos(a), .50+.022*a/6.28+.01, -7.72+.085*math.sin(a)) for a in np.linspace(0, 6.28*4, 80)], .012, 5)]; SN.append(lathe([(0, .93), (.04, .92), (.072, .87), (.070, .835)], 1, 1, 14)[:, :]*1.); SN[-1][:, :3] += (1.505, 0, -7.72); return [np.concatenate(q) for q in (ST, SN, WL, WD)]
def willow():
    """a bare willow on the left, every hanging twig carrying its thread of snow"""
    T, S = [], []; r = np.random.default_rng(7); o = np.array([-4.5, .9, -9.6]); tr = o+np.array([[0, 0, 0], [.10, .7, .05], [.02, 1.5, .1], [.25, 2.3, .15], [.60, 3.1, .2], [1.0, 3.8, .3]]); T.append(tube(tr, [.24, .20, .17, .14, .10, .06], 12)); arms = []
    for k in range(13): j = r.integers(2, 6); a = r.uniform(-.6, 2.6); L = r.uniform(1.0, 2.7); P = tr[j]+np.stack([np.cos(a)*L*np.linspace(0, 1, 9), 1.15*np.sin(np.linspace(0, 1.9, 9))*r.uniform(.6, 1.1), np.sin(a)*L*.5*np.linspace(0, 1, 9)], 1); T.append(tube(P, np.linspace(.05, .016, 9), 7)); S.append(tube(P+[0, .03, 0], np.linspace(.03, .012, 9), 5)); arms.append(P)
    for P in arms:
        for _ in range(26): j = r.uniform(2, 8); q = P[int(j)]+(P[min(int(j)+1, 8)]-P[int(j)])*(j % 1); L = r.uniform(1.0, 3.1); L = min(L, q[1]-.35); k = np.linspace(0, 1, 12); sw = r.normal(0, .16, 2); H = q+np.stack([sw[0]*k+.05*np.sin(k*6+q[0]*9), -L*k+.10*np.sin(k*3), sw[1]*k], 1); T.append(tube(H, np.linspace(.0085, .0035, 12), 4)); S.append(tube(H+[-.004, .002, .004], np.linspace(.0075, .003, 12)*(.5+.6*r.random(12)), 4))
    return np.concatenate(T), np.concatenate(S)
def peach():
    """peach trees in full flower: crooked black limbs, blossom along every twig. returns wood, blossoms (pos, size, 4 numbers)"""
    W, B = [], []; r = np.random.default_rng(12)
    for o, d, L, r0 in (((-3.9, .9, -9.7), (.30, 1, .1), 1.75, .15), ((3.6, .9, -9.9), (-.35, 1, .12), 1.65, .14), ((-6.6, .9, -11.2), (.2, 1, 0), 1.9, .15), ((6.7, .9, -11.4), (-.2, 1, 0), 1.9, .15), ((-1.9, .9, -16.8), (.12, 1, 0), 2.0, .14), ((2.0, .9, -17.2), (-.1, 1, 0), 2.1, .14), ((-5.2, .9, -17.5), (.1, 1, 0), 2.3, .15), ((5.4, .9, -17.8), (.05, 1, 0), 2.3, .15), ((-10.6, .9, -10.6), (.25, 1, .1), 1.9, .15), ((10.9, .9, -10.4), (-.2, 1, .1), 1.9, .15), ((-15.5, .9, -11.2), (.1, 1, 0), 2.1, .15), ((15.8, .9, -11.), (-.1, 1, 0), 2.1, .15)):
        T, lv, n0 = [], [], len(W); twigs(o, d, L, r0, 4, r, T, lv, .06, None); twigs(np.array(o)+[0, .8, 0], (r.normal(0, .6), .8, .35), L*.8, r0*.6, 4, r, T, lv, .10, None); W += T
        c = np.concatenate(lv); m = 26 if o[2] > -12 else 34; p = np.repeat(c, m, 0)+r.normal(0, .115 if o[2] > -12 else .20, (len(c)*m, 3)); B.append(p)
    for _ in range(300): x = r.uniform(-27, 27); c = np.array([x, r.uniform(2.6, 7.2)+.3*math.sin(x), r.uniform(-24, -18.5)]); s = r.uniform(.45, 1.25); q = r.normal(0, 1, (900, 3)); q /= np.linalg.norm(q, axis=1, keepdims=True)*1.0; B.append(c+q*s*(r.random((900, 1))**.35)*[1.25, .75, .8])
    P = np.concatenate(B); n = len(P); far = P[:, 2] < -15; return np.concatenate(W), np.column_stack([P, np.where(far, r.uniform(.040, .070, n), r.uniform(.026, .040, n)), r.random((n, 4))]).astype('f4')
def boat2():
    """a black-awning boat: hull, arched cabin of three mats, nobody to be seen"""
    H = grid(lambda u, v: np.stack([(u-.5)*6.2, .16+.50*np.abs(2*u-1)**2.8-.42*np.sin(np.pi*v)*(1-np.abs(2*u-1)**3), (v-.5)*1.25*(1-np.abs(2*u-1)**2.4)**.8], -1), 70, 18); O = [H]
    for x0, x1, h in ((-1.35, -.35, 1.42), (-.48, .62, 1.50), (.48, 1.45, 1.42)): O.append(grid(lambda u, v: np.stack([x0+(x1-x0)*u, .16+(h-.16)*np.sin(np.pi*v)**.62, -.60*np.cos(np.pi*v)], -1), 8, 30)); O += [tube(np.stack([0*a+x, .16+(h-.155)*np.sin(a)**.62, -.605*np.cos(a)], 1), .022, 6) for x in (x0, x1) for a in (np.linspace(0, np.pi, 30),)]
    return np.concatenate(O[:1]+O[2::3]+O[3::3]), np.concatenate(O[1::3])
def sleeve(s, h, k_=1.):
    k = np.linspace(0, 1, 5); u = np.linspace(0, 1, 26); P = np.array([(s*.150, 1.345, .0), (s*.235, 1.22, .015), (s*.250, 1.04, .06), (s*.18, .965, .17), (s*.05, 1.07, .25)]); Q = np.stack([np.interp(u, k, P[:, i]) for i in range(3)], 1); R = np.interp(u, k, [.030, .066, .064, .066, .052])
    for _ in range(9): Q[1:-1] = .25*Q[:-2]+.5*Q[1:-1]+.25*Q[2:]; R[1:-1] = .25*R[:-2]+.5*R[1:-1]+.25*R[2:]
    return tube(Q*[1, h, 1], R*k_, 16)
def person(she):
    """a long coat, shoulders, sleeves, shoes. The head is there but the umbrella always has it"""
    r = np.random.default_rng(3 if she else 4); h = .94 if she else 1.; K = []; fo = .085 if she else .055
    prof = [(.02, 1.47), (.055, 1.46), (.062, 1.41), (.135, 1.37), (.205, 1.30), (.215, 1.20), (.180, 1.02), (.172, .94), (.205, .74), (.250, .42), (.285 if not she else .315, .16), (.275 if not she else .305, .15)]; K.append(lathe([(a*(.93 if she else 1.), b*h) for a, b in prof], 1., .66, 96, fo))
    for s in (-1, 1): K.append(sleeve(s, h, .80 if she else .96))
    shoes = [grid(lambda u, v: np.stack([s*.085+.047*np.sin(np.pi*u)**.5*np.cos(np.pi*v)*1., .0+.062*np.sin(np.pi*v)*np.sin(np.pi*u)**.4, -.07+.26*u], -1), 12, 10) for s in (-1, 1)]+[tube([(s*.085, .03, -.03), (s*.088, .22, -.01)], [.045, .055], 8) for s in (-1, 1)]; head = lathe([(0, 1.715), (.05, 1.705), (.09, 1.65), (.10, 1.59), (.088, 1.52), (.055, 1.46), (.04, 1.42)], .92, 1.05, 24); head[:, 1] *= h; return np.concatenate(K), np.concatenate(shoes), head
def umbrella(a, R=.70, n=28):
    """a = 0 shut .. 1 open: the paper folds in between the ribs as it closes. apex at the origin, axis +y. rows p n, uv packed in a second array"""
    th = lambda u: a*(1.02+.36*u)+(1-a)*.075
    def f(u, v):
        A = v*2*np.pi; k = np.linspace(0, 1, u.shape[0]); T_ = 1.02+.36*k; ang = np.clip(a, 0, 1.06)*T_+(1-np.clip(a, 0, 1.06))*.07; dr, dy = np.sin(ang), -np.cos(ang); rr = np.concatenate([[0], np.cumsum((dr[1:]+dr[:-1])/2)])/(len(k)-1)*R*1.06; yy = np.concatenate([[0], np.cumsum((dy[1:]+dy[:-1])/2)])/(len(k)-1)*R*1.06; fold = np.abs(np.sin(A*n/2))**.8; rr = rr[:, None]*(1-(1-min(a, 1))*.62*fold)-0.; y = yy[:, None]*(1+0*fold)-.014*fold*(k[:, None]**1.5)*min(a, 1); return np.stack([rr*np.cos(A), y, rr*np.sin(A)], -1)
    C = grid(f, 22, n*8+1); k = np.linspace(0, 1, 22); O = [];
    for i in range(n): A = i*2*np.pi/n; P = f(np.repeat(k[:, None], 2, 1), np.full((22, 2), i/n))[:, 0]; O.append(tube(P[::3]+[0, -.008, 0], .0045, 4))
    O += [tube([(0, .055, 0), (0, .02, 0), (0, -.02, 0)], [.012, .022, .020], 8), tube([(0, 0, 0), (0, -1.02, 0)], .0115, 8), tube([(0, -.98, 0), (0, -1.10, 0)], .017, 8)]; return C, np.concatenate(O)
def patch(seed, R=.70):
    """what snow is left on the paper after it has been thrown off: a crumbled cap round the knob, crumbs along the ribs"""
    r = np.random.default_rng(seed); O = []
    def lump(q0, A0, dq, dA, h):
        a = r.random(40)
        def f(u, v): B = v*2*np.pi; e = 1+.34*(np.interp((v*13) % 1*39, np.arange(40), a)-.5)+.30*(np.interp((v*5+.3) % 1*39, np.arange(40), a[::-1])-.5); e = e*0+1+.22*np.sin(B+a[0]*9)+.13*np.sin(B*2+a[1]*9)+.05*np.sin(B*3+a[2]*9)+.025*np.sin(B*7+a[3]*9); q = np.abs(q0+dq*u*e*np.cos(B)); A = A0+dA*u*e*np.sin(B); ang = 1.02+.18*q; rr = q*R*1.06*np.sin(ang); y = -q*R*1.06*np.cos(ang); return np.stack([rr*np.cos(A), y+h*(1-u**4)+.003, rr*np.sin(A)], -1)
        return grid(f, 8, 60)
    a = r.random(9)
    def cap(u, v): A = v*2*np.pi; e = .150+.030*np.sin(A+a[0]*6)+.020*np.sin(A*2+a[1]*6)+.007*np.sin(A*5+a[2]*6)+.005*np.sin(A*11+a[3]*6)+.004*np.sin(A*23+a[4]*6); q = u*e; ang = 1.02+.18*q; rr = q*R*1.06*np.sin(ang); return np.stack([rr*np.cos(A), -q*R*1.06*np.cos(ang)+.020*(1-u**5)+.002, rr*np.sin(A)], -1)
    O.append(grid(cap, 12, 160))
    for _ in range(26): q = r.uniform(.20, .95)**1.2; O.append(lump(q, r.uniform(0, 6.28), r.uniform(.008, .035), r.uniform(.010, .040)/max(q, .2), r.uniform(.004, .011)))
    return np.concatenate(O)
# ---------------------------------------------------------------- light
NZ = NOISE.replace("vec3 fogc(vec3 d){return mix(vec3(.40,.405,.425),vec3(.60,.60,.625),smoothstep(-.08,.42,d.y));}", "uniform int spring;vec3 fogc(vec3 d){return spring==1?mix(vec3(.86,.77,.77),vec3(1.0,.94,.92),smoothstep(-.05,.40,d.y)):mix(vec3(.43,.435,.455),vec3(.60,.60,.625),smoothstep(-.08,.42,d.y));}").replace("k=max(k,.86*exp(-max(w.y+1.,0.)*.62)*smoothstep(17.,33.,d));", "").replace("d*.0185", "d*(spring==1?.0215:.0205)")
VS = '#version 430\nin vec3 p;in vec3 n;\n#ifdef I\nin vec3 o;in vec3 X;in vec3 Y;in vec3 Z;in vec4 e;\n#endif\nuniform mat4 VP,M;uniform float T;uniform int mat;out vec3 w,N,L;out vec4 E;void main(){vec3 q=p;vec3 m=n;E=vec4(0);L=p;\n#ifdef I\nfloat s=sin(T*1.7+o.x*.6+e.z*3.)*.5+sin(T*.9+o.x*.25+o.y*.3);q=o+X*p.x+Y*p.y+Z*p.z+vec3(s*.03,0,0);m=normalize(Y);if(mat==21){m=normalize(X*n.x+Y*n.y+Z*n.z);}else if(m.y<0.)m=-m;E=e;\n#else\nfloat gu=.55+.45*sin(T*.9+.6)*sin(T*.37+1.)+.35*sin(T*2.3);if(mat==7||mat==8){float k=clamp(1.-p.y/1.02,0.,1.);k*=sqrt(k);q.x+=k*(.085*gu+.030*sin(T*3.1+p.y*5.+p.z*7.)+.014*sin(T*6.3+p.x*22.+p.y*9.));q.z+=k*(.045*sin(T*2.2+p.x*8.)+.02*gu);q.xz*=1.+.010*sin(T*1.5)*smoothstep(.9,1.25,p.y);}q=(M*vec4(q,1)).xyz;m=mat3(M)*n;if(mat==18||mat==19){float k=clamp((4.7-q.y)/3.6,0.,1.);k*=k;float fr=length(q.xz-vec2(-4.5,-9.6));k*=smoothstep(.25,.7,fr);q.x+=k*(.34*gu+.10*sin(T*2.4+q.x*2.+q.y*.9));q.z+=k*.14*sin(T*1.7+q.x*1.3+q.y*.7);}\n#endif\nw=q;N=m;gl_ClipDistance[0]=w.y+.0;gl_Position=VP*vec4(q,1);}'
FS = '#version 430\nin vec3 w,N,L;in vec4 E;uniform vec3 eye;uniform int mat;uniform sampler2D TX;uniform vec4 trc;uniform vec2 ttm;uniform int onsnow;out vec4 o;float ink(vec2 p,vec2 g0){vec2 q=(p-trc.xy)/trc.zw;if(any(lessThan(q,vec2(0)))||any(greaterThan(q,vec2(1))))return 0.;vec2 g=texture(TX,q).rg;return g.r*smoothstep(0.,.10,ttm.x-g.g*12.)*ttm.y;}'+NZ+'''
void main(){vec3 n=normalize(N);vec3 v=normalize(eye-w);float back=dot(n,v)<0.?1.:0.;if(back>.5&&mat!=2)n=-n;float sky=.5+.5*n.y;vec3 c;float sp=float(spring);
 if(mat==0){float g=vn(vec2((w.x+w.z)*42.,w.y*5.2))*.6+vn(vec2((w.x-w.z)*90.,w.y*17.))*.4;c=vec3(.045,.042,.043)*(.6+.9*g)*(.40+1.1*sky)+vec3(.05)*pow(1.-max(dot(n,v),0.),3.);}
 else if(mat==1||mat==18){float g=vn(w.xz*38.+w.y*20.);c=vec3(.88,.89,.92)*(.40+.46*sky)*(.86+.14*g)*(.88+.20*fbm(w.xz*1.7+3.));if(mat==1&&n.y>.7&&w.y<1.15&&w.y>.1&&abs(w.x)<1.1){float z=-w.z;float id=floor((z-8.5)/.34);float sg=mod(id,2.)*2.-1.;vec2 f=vec2(w.x-.10*sin(z*1.35)*smoothstep(9.,10.5,z)-sg*.095-.03*(hs(vec2(id,3.))-.5),fract((z-8.5)/.34)*.34-.17);if(z>9.0&&z<13.4){float r=length(f/vec2(.052,.125));c*=1.-.62*smoothstep(1.12,.80,r);c+=.10*smoothstep(1.05,1.25,r)*smoothstep(1.55,1.25,r);}}if(onsnow==1&&ttm.y>.001&&n.y>.6&&w.y<1.2){float m=ink(vec2(w.x,w.z),vec2(0));c=mix(c,vec3(.055,.056,.062),clamp(m,0.,1.)*.93);}}
 else if(mat==2){float s=smoothstep(.34,.60,E.x);vec3 lf=mix(vec3(.040,.044,.038),vec3(.115,.125,.105),E.z)*(.45+1.2*E.y);vec3 sn=vec3(.93,.94,.96)*(.42+.62*E.y);c=mix(lf,sn,s);}
 else if(mat==3){vec2 q=abs(n.y)>.6?w.xz:vec2(w.x+w.z*.7,w.y);float g=fbm(q*3.+w.z)*.65+vn(q*55.)*.35;float wet=smoothstep(.40,.02,w.y);float j=abs(n.y)>.6?0.:smoothstep(.012,.0,abs(fract(w.x*.72+floor(w.y/.18)*.37)-.5)*1.39);c=vec3(.165,.160,.158)*(.40+1.15*g)*(.42+.85*sky)*(1.-.55*wet)*(1.-.5*j);c=mix(c,c*vec3(1.85,1.88,1.80)+vec3(.03),sp);}
 else if(mat==5){float st=fbm(vec2(w.x*1.3,w.y*.35))*.6+fbm(vec2(w.x*7.,w.y*1.1+4.))*.4;float low=smoothstep(2.1,.9,w.y),hi=smoothstep(3.3,4.1,w.y);float d=smoothstep(.46,.92,st*.72+.42*low+.40*hi);c=mix(vec3(.74,.738,.735),vec3(.30,.30,.303),d*.80)*(.66+.44*sky);c=mix(c,c*vec3(1.13,1.06,1.03)+.03,sp);if(ttm.y>.001&&n.z>.5&&onsnow==0){float dry=.80+.20*smoothstep(.25,.55,vn(w.xy*vec2(70.,34.))+.25);c=mix(c,vec3(.018,.018,.022),clamp(ink(w.xy,vec2(0))*dry,0.,1.)*.96);}}
 else if(mat==6){float a=atan(L.z,L.x)*28./6.28318;float rib=smoothstep(.40,.50,abs(fract(a)-.5));float rr=length(L.xz)/.70;float ring=smoothstep(.012,.0,abs(rr-.93))+.6*smoothstep(.008,.0,abs(rr-.34));float fb=fbm(vec2(a*.7,rr*5.))*.5+vn(vec2(a*6.,rr*60.))*.5;vec3 red=vec3(.50,.022,.018)*(.70+.55*fb);c=red*(.34+.80*sky);c+=vec3(.34,.020,.012)*(back>.5?.75:.32)*(.5+.5*fb);c=mix(c,vec3(.10,.008,.008),rib*.55);c=mix(c,vec3(.13,.01,.01),clamp(ring,0.,1.)*.6);c+=vec3(.16,.12,.115)*pow(max(dot(reflect(-v,n),normalize(vec3(.1,1.,.35))),0.),22.)*(1.-back);}
 else if(mat==7){c=vec3(.052,.052,.060)*(.42+1.0*sky)+vec3(.05,.05,.055)*pow(1.-max(dot(n,v),0.),2.5);}
 else if(mat==8){float f=.5+.5*dot(n,normalize(vec3(-.5,.4,.7)));float fo=.5+.5*sin(atan(L.z,L.x)*18.+4.*sin(atan(L.z,L.x)*2.));float wv=vn(L.xy*vec2(160.,160.));c=mix(vec3(.60,.565,.56),vec3(.66,.60,.595),sp)*(.22+.42*sky+.52*f*f)*(.80+.26*fo*smoothstep(1.05,.5,L.y))*(.94+.10*wv);c*=mix(.70,1.,smoothstep(.93,.99,abs(L.y-.955)*4.+.90));}
 else if(mat==9||mat==19){float g=vn(L.xz*vec2(60.,14.)+L.y*30.);c=vec3(.050,.046,.046)*(.6+.8*g)*(.4+1.1*sky)+vec3(.06)*pow(1.-max(dot(n,v),0.),3.);}
 else c=vec3(.03);
 o=vec4(fog(c,w,eye),1);}'''
VBL = '#version 430\nin vec4 o;in vec4 e;uniform mat4 VP;uniform vec3 eye;uniform float T;out vec2 u;out vec3 w;out vec4 E;void main(){u=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);vec3 v=normalize(eye-o.xyz);vec3 n=normalize(v+(e.xyz-.5)*2.2);vec3 a=normalize(cross(n,vec3(.1,1.,.2)));vec3 b=cross(a,n);float s=sin(T*1.6+o.x*.8+o.y*.5)*.5+sin(T*2.7+o.x*2.+e.w*6.)*.2;w=o.xyz+(a*u.x+b*u.y)*o.w+vec3(s*.022,0,0);E=e;gl_ClipDistance[0]=w.y;gl_Position=VP*vec4(w,1);}'
FBL = '#version 430\nin vec2 u;in vec3 w;in vec4 E;uniform vec3 eye;out vec4 o;'+NZ+'''
void main(){float r=length(u),a=atan(u.y,u.x)+E.w*6.;float k=.62+.36*abs(cos(a*2.5));if(r>k)discard;float hy=.55+.45*E.x;vec3 c=mix(vec3(.86,.40,.50),vec3(.95,.66,.71),smoothstep(.1,.9,r/k))*(.80+.55*hy);c=mix(c,vec3(.62,.14,.22),smoothstep(.26,.10,r)*.75);c*=mix(.74,1.12,E.y);o=vec4(fog(c,w,eye),1);}'''
VPE = '''#version 430
in vec3 o;in vec4 e;uniform mat4 VP;uniform vec3 eye;uniform float T;out vec2 u;out vec3 w;out vec4 E;out vec3 N;
void main(){vec3 q=o;float f=1.15+.75*e.x;float g=.55+.35*sin(T*.7)+.3*sin(T*1.9+o.z*.3);q.x=mod(q.x+T*(.55+.4*e.y)+g*.35+sin(T*(1.3+e.z)+e.w*40.)*.22+13.,26.)-13.;q.y=mod(q.y-T*f,9.5);q.z+=sin(T*(1.1+e.y)+e.x*30.)*.16;u=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
 float a=T*(2.2+4.*e.z)+e.w*50.;vec3 ax=normalize(vec3(e.x-.5,e.y-.5,e.z-.5)+1e-3);vec3 A=normalize(cross(ax,vec3(.3,1,.1)));vec3 B=cross(ax,A);A=A*cos(a)+ax*sin(a);vec3 nn=cross(A,B);float s=mix(.0105,.0185,e.y)*smoothstep(.9,2.1,distance(q,eye));float bend=u.x*u.x*.35-u.y*.15;w=q+(B*u.x*.82+A*u.y)*s+nn*bend*s;N=nn;E=e;gl_ClipDistance[0]=w.y;gl_Position=VP*vec4(w,1);}'''
FPE = '#version 430\nin vec2 u;in vec3 w,N;in vec4 E;uniform vec3 eye;uniform float al;out vec4 o;'+NZ+'''
void main(){float y=u.y*.5+.5;float k=sqrt(max(y*(1.-y),0.))*2.*(.55+.55*y);if(abs(u.x)>k||(y>.93&&abs(u.x)<.12))discard;vec3 n=normalize(N);float s=.5+.5*abs(n.y);vec3 c=mix(vec3(.86,.38,.48),vec3(.96,.66,.71),y)*(.74+.55*s);float d=length(w-eye);o=vec4(fog(c,w,eye),1.);}'''
VF = '#version 430\nin vec3 o;in vec4 e;uniform mat4 VP;uniform vec3 eye;uniform float T,px;uniform vec3 fall;out vec2 u;out float a;void main(){vec3 q=o;q.x=mod(q.x+fall.x*T*(.8+.4*e.x)+sin(T*1.3+e.y*9.)*.10+.55*sin(T*.55+o.z*.12)+13.,26.)-13.;q.y=mod(q.y+fall.y*T*(.8+.4*e.x),12.);vec2 k=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);vec4 c0=VP*vec4(q,1);float d=c0.w;vec3 st=normalize(fall+vec3((e.y-.5)*1.4,0,0))*length(fall)*(.0115+.010*e.z);float r=mix(.0021,.0046,e.w*e.w);float cr=max(1.9-d,0.)*.006;r+=cr;float mn=px*d*.62;a=min(r/mn,1.)*mix(.50,.95,e.z)*(cr>0.?.0024/r*2.:1.);r=max(r,mn);vec3 s=normalize(cross(st,q-eye));vec3 w=q+s*k.x*r+st*.5*k.y+normalize(st)*k.y*r;u=k;gl_ClipDistance[0]=w.y;gl_Position=VP*vec4(w,1);a*=smoothstep(.35,.9,d)*mix(1.,.45,smoothstep(12.,30.,d));}'
FF = '#version 430\nin vec2 u;in float a;uniform float al;out vec4 o;void main(){float m=smoothstep(1.,.35,abs(u.x))*smoothstep(1.,.45,abs(u.y))*al;o=vec4(vec3(.90,.905,.93)*m*a,m*a);}'
# snow thrown off the umbrella as it snaps open
VX = '#version 430\nin vec3 o;in vec3 d;in vec4 e;uniform mat4 VP;uniform vec3 eye;uniform float T,px;out vec2 u;out float a;void main(){float t=max(T,0.);float k=2.6+3.*e.x;vec3 q=o+d*(1.-exp(-k*t))/k+vec3(.10,-1.,0)*(.5+e.y)*(t-(1.-exp(-1.8*t))/1.8)*1.6;vec3 v=d*exp(-k*t)+vec3(0,-1.6,0)*(1.-exp(-1.8*t));u=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);float dd=(VP*vec4(q,1)).w;bool puff=e.w>.965;float r=puff?.05+.55*t*(.6+e.z):mix(.0014,.0075,e.z*e.z*e.z);float mn=px*dd*.6;a=(puff?.020*exp(-t*1.9):min(r/mn,1.)*.95)*smoothstep(3.2,1.2,t)*step(1e-4,T);r=max(r,mn);vec3 st=v*.012;vec3 s=normalize(cross(st+vec3(1e-4,0,0),q-eye));vec3 c=normalize(cross(s,normalize(q-eye)));vec3 w=q+s*u.x*r+(puff?c:normalize(st+1e-5))*u.y*r+(puff?vec3(0):st*.5*u.y);gl_ClipDistance[0]=w.y;gl_Position=VP*vec4(w,1);}'
FX = '#version 430\nin vec2 u;in float a;uniform vec3 tone;out vec4 o;void main(){float r=length(u);float m=smoothstep(1.,.1,r)*a;o=vec4(tone*m,m);}'
FBG = '#version 430\nin vec2 u;out vec4 o;uniform mat4 iVP;uniform vec3 eye;'+NZ+'''
void main(){vec4 h=iVP*vec4(u*2.-1.,.5,1);vec3 d=normalize(h.xyz/h.w-eye);vec3 w=eye+d*(40./max(-d.z,.05));float b=fbm(w.xy*.22)*.55+fbm(w.xy*.75+3.)*.30+fbm(w.xy*2.6+9.)*.15;vec3 c=spring==1?mix(vec3(.92,.74,.75),vec3(1.05,.95,.94),smoothstep(.35,.65,b)):mix(vec3(.09,.092,.095),vec3(.38,.385,.395),smoothstep(.42,.66,b));o=vec4(fog(c,w,eye),1);}'''
# the water: a mirror that shows the wrong season
FWA = '#version 430\nin vec2 u;layout(location=0) out vec4 o;uniform mat4 iVP,VP;uniform vec3 eye;uniform float T,mixk;uniform vec4 bt;uniform sampler2D RB,RA;out float gl_FragDepth;'+NZ+'''
vec2 calm(vec2 p){vec2 s=vec2(0);float a=.0125;for(int i=0;i<7;i++){float an=float(i)*2.399+.6;vec2 d=vec2(cos(an),sin(an));float k=2.2*pow(1.55,float(i));s+=d*cos(dot(p,d)*k+T*sqrt(9.8*k)*.55+float(i)*1.7)*a;a*=.80;}return s*(.45+.9*fbm(p*.45+T*.06));}
vec2 rings(vec2 p){vec2 s=vec2(0);for(int j=0;j<2;j++){vec2 q=p*(1.9+1.3*float(j))+float(j)*17.3;vec2 c=floor(q);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec2 g=c+vec2(x,y);float h=hs(g+3.7);float pr=1.4+1.6*h;float n=floor(T/pr+h);vec2 o=g+vec2(hs(g+n*1.3),hs(g*1.7+n*2.1+5.));float a=fract(T/pr+h)*pr;vec2 d=q-o;float r=length(d);float z=r-a*.55;s+=d/max(r,.02)*cos(z*34.)*exp(-z*z*90.)*exp(-a*2.6)*.10;}}return s;}
vec2 wake(vec2 p,out float amp){float tp=bt.z+(bt.y-p.x)/bt.w;float dt=T-tp;amp=0.;if(dt<0.)return vec2(0);float d=p.y-bt.x,ad=abs(d);float f=1.05*dt;float w=.42+.50*dt;float z=ad-f*.80;float en=exp(-z*z/(w*w))*exp(-dt*.20)*min(dt*2.5,1.)*1.55*smoothstep(0.,.25,ad+.12);float ph=9.5*(ad-f);float s=cos(ph)*.30+cos(ph*1.83+p.x*2.1)*.14+cos(ph*.55-p.x*1.3)*.12;amp=en;vec2 dir=normalize(vec2(.42,sign(d)));return dir*s*en;}
void main(){vec4 h=iVP*vec4(u*2.-1.,.5,1);vec3 d=normalize(h.xyz/h.w-eye);if(d.y>-.0004)discard;float t=-eye.y/d.y;vec3 w=eye+d*t;if(t>60.||w.z<-10.1)discard;vec4 cp=VP*vec4(w,1);gl_FragDepth=cp.z/cp.w*.5+.5;float amp;vec2 wk=wake(w.xz,amp);float lod=1./(1.+t*.16);vec2 s=calm(w.xz)*(.35+.65*lod)+rings(w.xz)*lod*lod+wk;
 vec3 nn=normalize(vec3(-s.x*.55,1.,-s.y*.55));vec3 rd=reflect(d,nn);rd.y=max(rd.y,.004);float D=rd.z<-.02?clamp((-9.2-w.z)/rd.z,.05,14.):9.;vec3 PP=w+rd*D;vec4 qc=VP*vec4(PP.x,-PP.y,PP.z,1);vec2 q=qc.xy/max(qc.w,1e-3)*.5+.5;q=mix(q,1.-abs(1.-q),step(1.,q));q=clamp(abs(q),0.,1.);vec3 B=texture(RB,q).rgb,A=texture(RA,q).rgb;
 float n=fbm(w.xz*vec2(2.2,3.4)+s*3.);float k=smoothstep(0.,.22,mixk*1.25-n);vec3 c=mix(B,A,k);float fr=.62+.38*pow(1.-clamp(-d.y+s.y*.25,0.,1.),4.);vec3 deep=spring==1?vec3(.10,.09,.09):mix(vec3(.17,.135,.135),vec3(.085,.088,.095),k);c=mix(deep,c,clamp(fr+.18,0.,.97));c+=vec3(.55)*pow(clamp(s.y*2.2+.0,0.,1.),3.)*.5;c=mix(c,fogc(d),clamp(1.-exp(-t*.010),0.,1.)*.6);o=vec4(c,1);}'''
def verses(t0, t1, size=.37, px=190):
    """each sung line as two columns of brush writing: R ink, G when that spot is written (seconds after the line begins / 12). returns (first, last, texture, rect on the wall)"""
    from words import Words; from PIL import Image, ImageDraw, ImageFont; import words as Wd
    L = [q for q in Words(1920, 1080).L if q[0] > 12 and q[0] < t1 and q[1] > t0]; F = ImageFont.truetype(Wd.D+'font/ZhiMangXing-Regular.ttf', int(px*1.16)); O = []
    for k, (a, b, w, T, _) in enumerate(L):
        w_ = [(c, x) for c, x in zip(w, T) if c != ' ']; n = len(w_); cut = {12: 7, 11: 6}.get(n, 7 if n > 7 else n); C = [w_[:cut], w_[cut:]]; h = 8; im = np.zeros((h*px, int(2.5*px), 2), 'f4')
        for j, col in enumerate(C):
            for i, (c, x) in enumerate(col):
                g = Image.new('L', (int(px*1.5),)*2, 0); r = np.random.default_rng(int(x*100)); ImageDraw.Draw(g).text((px*.75+r.normal(0, px*.025), px*.75), c, font=F, fill=255, anchor='mm', stroke_width=max(px//75, 1), stroke_fill=255); g = np.asarray(g, 'f4')/255; q = g.shape[0]; cx, cy = int(px*(1.78-1.10*j)), int(px*(.72+i+.85*j)); y0, x0 = cy-q//2, cx-q//2; yy, xx = np.mgrid[0:q, 0:q]/q; Y0, X0 = max(y0, 0), max(x0, 0); Y1, X1 = min(y0+q, im.shape[0]), min(x0+q, im.shape[1]); s_ = (slice(Y0, Y1), slice(X0, X1)); z = (slice(Y0-y0, Y1-y0), slice(X0-x0, X1-x0)); m = g[z] > im[s_][..., 0]; im[s_][..., 0] = np.maximum(im[s_][..., 0], g[z]); tm = np.clip((x-a+.30*(yy+.35*xx))/12, 0, 1)[z]; near = np.maximum(np.abs(yy-.5), np.abs(xx-.5))[z] < .40; im[s_][..., 1] = np.where(m | near, tm, im[s_][..., 1])
        W_ = im.shape[1]/px*size; O.append((a, L[k+1][0] if k+1 < len(L) and L[k+1][0] < t1 else 1e9, im[::-1].copy(), (3.05, 1.17, W_, h*size*.90)))
    return O
class Ferry:
    def __init__(s, W, H, ss=2):
        s.W, s.H, s.ss = W, H, ss; c = s.c = mg.create_standalone_context(require=430, backend='egl'); w, h = W*ss, H*ss; P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); ins = VS.replace('#version 430\n', '#version 430\n#define I\n'); s.p = [P(VS, FS), P(ins, FS)]; s.pbl, s.ppe, s.pf, s.px, s.pbg, s.pwa, s.pp = P(VBL, FBL), P(VPE, FPE), P(VF, FF), P(VX, FX), P(VQ, FBG), P(VQ, FWA), P(VQ, FP); fb = lambda a, b: (lambda t: (t, c.framebuffer([t], c.depth_renderbuffer((a, b)))))(c.texture((a, b), 4, dtype='f2')); s.main = fb(w, h); s.rb = fb(int(W*1.5), int(H*1.5)); s.ra = fb(int(W*1.5), int(H*1.5)); s.low = c.texture((W//4, H//4), 4, dtype='f2'); s.out = c.framebuffer([c.texture((W, H), 3)]); s.leaf = c.buffer(LEAF.tobytes()); s.qb, s.qw, s.qp = [c.vertex_array(p, []) for p in (s.pbg, s.pwa, s.pp)]; [setattr(t, 'repeat_x', False) or setattr(t, 'repeat_y', False) for t in (s.main[0], s.rb[0], s.ra[0], s.low)]
        ST, SN, WL, WD = place(); s.both = [(s.mesh(ST), 3), (s.mesh(WL), 5), (s.mesh(WD), 9)]; T, S = willow(); s.winter = [(s.mesh(SN), 1), (s.mesh(T), 19), (s.mesh(S), 18)]; L, st = plumes(120); L[:, 2] = -17-(-L[:, 2]-31)*.8; L[:, 1] += 1.2; L[:, 0] *= .62; s.bam = (s.inst(L), len(L)); W_, B = peach(); s.spring = [(s.mesh(W_), 9)]; s.nb = len(B); s.vb = c.vertex_array(s.pbl, [(c.buffer(B.tobytes()), '4f 4f/i', 'o', 'e')]); s.boat = [s.mesh(q) for q in boat2()]; s.he = [s.mesh(q) for q in person(False)]; s.she = [s.mesh(q) for q in person(True)]; s.left = s.mesh(patch(3)); s.crust = {}; s.vs = []
        for a, b, im, rc in verses(91.0, 117.0): tx = c.texture((im.shape[1], im.shape[0]), 2, im.astype('f2').tobytes(), dtype='f2'); tx.repeat_x = tx.repeat_y = False; tx.build_mipmaps(); tx.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; tx.anisotropy = 8.; s.vs.append((a, b, tx, rc))
        r = np.random.default_rng(2); n = 260000; F = np.column_stack([r.uniform(-13, 13, n), r.uniform(0, 12, n), 1.0-27*r.random(n)**.95, r.random((n, 4))]).astype('f4'); s.nf = n; s.vf = c.vertex_array(s.pf, [(c.buffer(F.tobytes()), '3f 4f/i', 'o', 'e')]); n = 190000; F = np.column_stack([r.uniform(-13, 13, n), r.uniform(0, 9.5, n), -2.6-15.0*r.random(n), r.random((n, 4))]).astype('f4'); s.np = n; s.vp = c.vertex_array(s.ppe, [(c.buffer(F.tobytes()), '3f 4f/i', 'o', 'e')])
        # burst
        n = 24000; a = r.uniform(0, 2*np.pi, n); q = np.sqrt(r.random(n)); ang = 1.02+.18*q; loc = np.stack([q*.74*np.sin(ang)*np.cos(a), -q*.74*np.cos(ang)+.015, q*.74*np.sin(ang)*np.sin(a)], 1); out = nz(np.stack([np.cos(a), .55+0*a, np.sin(a)], 1)); sp = r.gamma(2.2, 1.9, n)*(.45+.9*q); vel = out*sp[:, None]+r.normal(0, .55, (n, 3))+np.array([0, 1., 0])*r.gamma(1.6, 1.5, n)[:, None]; s.burst = (loc, vel, r.random((n, 4)), n)
    def mesh(s, V): return s.c.vertex_array(s.p[0], [(s.c.buffer(V.astype('f4').tobytes()), '3f 3f', 'p', 'n')])
    def inst(s, O): return s.c.vertex_array(s.p[1], [(s.leaf, '3f 12x', 'p'), (s.c.buffer(O.astype('f4').tobytes()), '3f 3f 3f 3f 4f/i', 'o', 'X', 'Y', 'Z', 'e')])
    def put(s, p, **k):
        for n, v in k.items():
            if n in p:
                if isinstance(v, np.ndarray): p[n].write(v.astype('f4').tobytes())
                else: p[n].value = v
    def act(s, t):
        """where the umbrellas and the people are"""
        op = .30+.70*(lambda x: 1-math.exp(-x*15)*math.cos(x*17))(max(t-91.24, 0)); up = sm(92.0, 93.7, t); hub = lerp((.02, 1.66, -7.72), (.0, 1.98, -8.18), up); gu = .5*math.sin(t*.9+.6)*math.sin(t*.37+1.)+.3*math.sin(t*2.3); sh = sm(109.9, 111.7, t); tilt = 1.50*(1-up)+1.02*up+.05*gu*up; roll = .05*gu+sh*.20; hub = hub+np.array([.02*gu, .012*math.sin(t*1.7), 0])*up+np.array([-.16, -.02, 0])*sh+np.array([.02, .24, -.24])*sm(112.2, 113.9, t); spin = .9*(t-91.24)*math.exp(-(max(t-91.24, 0))*.9) if t > 91.24 else 0
        q = shot(t); e = np.asarray(q['eye'], float); az = lambda h: math.atan2(e[0]-h[0], e[2]-h[2]); yaw = .85*az(hub)*up*(1-sm(111.5, 113.4, t)); tilt = tilt*(1-.55*sm(112.2, 114.6, t))
        tw = sm(99.9, 101.9, t); g = sm(98.3, 99.8, t)-sm(101.2, 102.8, t); yb = .9*az(np.array([0, 0, -8.4])); hb = np.array([-.02+.10*g+.02*gu+.40*math.sin(yb), 2.06+.012*math.sin(t*1.5)+.03*math.sin(math.pi*tw), -8.50+.40*math.cos(yb)]); return dict(op=op, hub=hub, tilt=tilt, roll=roll, spin=spin, yaw=yaw, hubB=hb, tiltB=1.05+.04*gu, rollB=.10*g+.04*gu, yawB=yb, spinB=.12*(t-96)+2*math.pi*tw, sway=.012*math.sin(t*1.25), turn=sm(99.0, 101.0, t), step=sh)
    def umb(s, a, hub, tilt, roll, spin, yaw=0.): M = np.eye(4); M[:3, :3] = rot(0, yaw, 0)@rot(0, 0, roll)@rot(tilt, 0, 0)@rot(0, spin, 0); M[:3, 3] = hub; return M
    def world(s, fb, VP, eye, t, spring, A, px, single=False):
        c = s.c; tex, f = fb; e3 = tuple(map(float, eye)); cm = dict(VP=VP.T, eye=e3, T=float(t), spring=int(spring)); f.use(); f.clear(0, 0, 0, 1, depth=1.); c.enable_only(mg.NOTHING); s.put(s.pbg, iVP=np.linalg.inv(VP).T, eye=e3, spring=int(spring)); s.qb.render(vertices=3); c.enable_only(mg.DEPTH_TEST); c.enable_direct(0x3000); I4 = np.eye(4); dr = lambda va, m, M=I4: (s.put(s.p[0], **cm, mat=m, M=M.T), va.render()); now = [q for q in s.vs if q[0]-.1 <= t < q[1]+.45]; q = (now or [None])[0] if len(now) < 2 or t < now[1][0]-.05 else now[1]; q is not None and q[2].use(5); s.put(s.p[0], TX=5, ttm=(float(t-q[0]), 1-sm(q[1]-.45, q[1]-.05, t)) if q is not None else (0., 0.), trc=s.where(t, q[3], spring) if q is not None else (0., 0., 1., 1.), onsnow=int(t > s.vs[-1][0]-.12))
        for va, m in s.both+(s.spring if spring else s.winter): dr(va, m)
        if not spring: s.put(s.p[1], **cm, mat=2); s.bam[0].render(instances=s.bam[1])
        T_ = lambda p, ry=0., rz=0.: (lambda M: (M.__setitem__((slice(0, 3), slice(0, 3)), rot(0, ry, rz)), M.__setitem__((slice(0, 3), 3), p), M)[2])(np.eye(4))
        two = spring; st_ = A['step']; hp = HE+([.20, 0, 0] if two else [.13*st_, .012*math.sin(math.pi*2*st_), 0]); H = T_(hp, -.10-.30*A['turn'] if two else .04+.6*A['yaw'], A['sway'])
        for q, m in zip(s.he, (7, 9, 9)): dr(q, m, H)
        if two:
            for q, m in zip(s.she, (8, 9, 9)): dr(q, m, T_(HE+[-.21, 0, .02], .16+.42*A['turn'], -A['sway']))
        if spring: U = s.umb(1, A['hubB'], A['tiltB'], A['rollB'], A['spinB'], A['yawB'])
        else: U = s.umb(A['op'], A['hub'], A['tilt'], A['roll'], A['spin'], A['yaw'])
        cn, rb = umbrella(1. if spring else A['op']); bc, br = [s.c.buffer(q.astype('f4').tobytes()) for q in (cn, rb)]; vc, vr = [s.c.vertex_array(s.p[0], [(b, '3f 3f', 'p', 'n')]) for b in (bc, br)]; dr(vc, 6, U); dr(vr, 9, U); [x.release() for x in (vc, vr, bc, br)]
        if not spring and t > 91.24: dr(s.left, 1, U@np.diag([A['op']]*3+[1.]))
        if spring:
            s.put(s.pbl, **cm); s.vb.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nb); s.put(s.ppe, **{**cm, 'T': float(s.tf)}); s.vp.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.np)
        xb = XB0-VB*(t-TB0); xb = xb if t < TS else 2*XE-xb
        if abs(xb) < 14 and (spring or t >= TS): [dr(b_, m_, T_((xb, -.02+.012*math.sin(t*1.4), ZB), 0, .010*math.sin(t*1.2))) for b_, m_ in zip(s.boat, (9, 12))]
        c.disable_direct(0x3000); return cm
    def where(s, t, r, spring):
        """on the wall, on the spring wall (seen in a mirror, so written backwards), or in the snow on the landing"""
        x, y, w, h = r
        if t > s.vs[-1][0]-.12: return (.95, -10.22, w*.92, -h*.80)
        return (-1.52, y+.10, -w, h) if spring else (x, y+.15, w, h)
    def flakes(s, cm, px, al=1.): c = s.c; c.enable_only(mg.DEPTH_TEST | mg.BLEND); c.enable_direct(0x3000); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; c.screen; s.put(s.pf, **cm, px=px, fall=(.95, -4.6, 0.), al=al); s.vf.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nf); c.disable_direct(0x3000)
    def frame(s, t):
        """several moments of the open shutter, summed, then the print"""
        c = s.c; N = 5 if t < 92.1 or 95.9 < t < 97.7 or 103.8 < t < 105.8 else 3 if t < 95.9 or 111.4 < t < 115.6 else 2
        if not hasattr(s, 'acc'): x = c.texture((s.W*s.ss, s.H*s.ss), 4, dtype='f2'); s.acc = (x, c.framebuffer([x])); s.pcp = c.program(vertex_shader=VQ, fragment_shader='#version 430\nin vec2 u;out vec4 o;uniform sampler2D S;uniform float k;void main(){o=vec4(texture(S,u).rgb*k,k);}'); s.qcp = c.vertex_array(s.pcp, [])
        s.acc[1].use(); s.acc[1].clear(0, 0, 0, 0)
        s.tf = t
        for i in range(N):
            tt = t+((i+.5)/N-.5)*.5/24; tt = min(tt, TS-1e-3) if t < TS else max(tt, TS); s.sub(tt); c.disable_direct(0x3000); s.acc[1].use(); c.enable_only(mg.BLEND); c.blend_func = mg.ONE, mg.ONE; s.main[0].use(0); s.put(s.pcp, S=0, k=1./N); s.qcp.render(vertices=3); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; c.enable_only(mg.NOTHING)
        return s.print(t, s.acc[0])
    def sub(s, t):
        c = s.c; q = shot(t); eye = q['eye'].copy(); fov = q['fov']; r = q['roll']; eye[1] = eye[1] if abs(eye[1]) > .012 else (.012 if eye[1] >= 0 else -.012); R = np.eye(4); R[0, 0] = R[1, 1] = math.cos(r); R[0, 1] = -math.sin(r); R[1, 0] = math.sin(r); VP = persp(fov, s.W/s.H, .03, 120.)@R@look2(eye, q['at'], q['up']); FL = np.diag([1., -1, 1, 1]); inB = eye[1] < 0
        if inB: VP = VP@FL; eye = eye*[1, -1, 1]
        A = s.act(t); VM = VP@FL; em = eye*[1, -1, 1]; px = 2*math.tan(fov/2)/s.H; mk = 1. if inB else (0. if t < TS else .30+.70*sm(TS, TS+2.6, t))
        if not inB and t > 92.2 and mk < 1: s.world(s.rb, VM, em, t, True, A, px)
        if mk > 0: cm = s.world(s.ra, VM, em, t, False, A, px); s.ra[1].depth_mask = False; s.flakes(cm, px); s.ra[1].depth_mask = True
        cm = s.world(s.main, VP, eye, t, inB, A, px); c.enable_only(mg.DEPTH_TEST); [(x[0].build_mipmaps(), setattr(x[0], 'filter', (mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR))) for x in (s.rb, s.ra)]; s.main[1].use(); s.rb[0].use(0); s.ra[0].use(1); s.put(s.pwa, RB=0, RA=1, iVP=np.linalg.inv(VP).T, VP=VP.T, eye=tuple(map(float, eye)), T=float(t), mixk=float(mk), bt=(ZB, XB0, TB0, VB) if t < TS else (ZB, 2*XE-XB0, TB0, -VB), spring=int(inB)); s.qw.render(vertices=3)
        if t > TS:                                                                  # the one petal that is really there
            M = np.eye(4); g = t-TS; M[:3, :3] = rot(.10*math.sin(t*1.9), 1.1+.10*g, .08*math.sin(t*2.3)); M[:3, 3] = (.10-.075*g, .004+.003*math.sin(t*2.1), -3.75+.02*g); pt = grid(lambda u, v: (lambda y, w: np.stack([(v*2-1)*w*.030, .018*(v*2-1)**2*w+.026*(u-.5)**2, (y-.5)*.070], -1))(u, np.sqrt(np.clip(u*(1-u), 0, 1))*2*(.55+.55*u)), 14, 9); b = c.buffer(pt.astype('f4').tobytes()); va = c.vertex_array(s.p[0], [(b, '3f 3f', 'p', 'n')]); s.put(s.p[0], **cm, mat=11, M=M.T); va.render(); va.release(); b.release()
        s.main[1].depth_mask = False
        if not inB: s.flakes(cm, px)
        for nm, T0, B, tone in (('b', 91.24, False, (.93, .935, .955)), ('p', 100.55, True, (.92, .52, .60))):
            if not (T0 < t < T0+3.8 and B == inB): continue
            if nm not in s.crust: loc, vel, e, n = s.burst; a = s.act(T0+.06); U = s.umb(1, *([a[k] for k in ('hubB', 'tiltB', 'rollB')]+[0., a['yawB']] if B else [a[k] for k in ('hub', 'tilt', 'roll')]+[0., a['yaw']])); k = slice(0, 9000) if B else slice(None); s.crust[nm] = (c.vertex_array(s.px, [(c.buffer(np.column_stack([loc[k]@U[:3, :3].T+U[:3, 3], (vel[k]*(.42 if B else 1.))@U[:3, :3].T, np.column_stack([e[k, :2], np.maximum(e[k, 2], .72) if B else e[k, 2], np.minimum(e[k, 3], .9) if B else e[k, 3]])]).astype('f4').tobytes()), '3f 3f 4f/i', 'o', 'd', 'e')]), len(loc[k]))
            va, n = s.crust[nm]; c.enable_only(mg.DEPTH_TEST | mg.BLEND); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; s.put(s.px, VP=VP.T, eye=tuple(map(float, eye)), T=float(t-T0), px=px, tone=tone); c.enable_direct(0x3000); va.render(mg.TRIANGLE_STRIP, vertices=4, instances=n); c.disable_direct(0x3000)
        s.main[1].depth_mask = True; c.enable_only(mg.NOTHING); s.main[0].build_mipmaps()
    def print(s, t, tx):
        c = s.c; c.enable_only(mg.NOTHING); tx.build_mipmaps(); tx.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; im = np.frombuffer(tx.read(), 'f2').reshape(s.H*s.ss, s.W*s.ss, 4)[..., :3].astype('f4'); lo = cv2.resize(im, (s.W//4, s.H//4), interpolation=cv2.INTER_AREA); lo = np.dstack([cv2.GaussianBlur(lo, (0, 0), s.H/150), np.ones(lo.shape[:2], 'f4')]); s.low.write(lo.astype('f2').tobytes()); s.out.use(); tx.use(0); s.low.use(1); y = shot(t)['eye'][1]; s.put(s.pp, S=0, B=1, T=float(t), px=(1/s.W, 1/s.H), dunk=float(math.exp(-(y/.10)**2)*(95.5 < t < 99))); s.qp.render(vertices=3); return np.frombuffer(s.out.read(components=3, alignment=1), 'u1').reshape(s.H, s.W, 3)[::-1]
def look2(e, g, up): f = nz(np.asarray(g, float)-e); s_ = nz(np.cross(f, up)); u = np.cross(s_, f); m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = s_, u, -f; m[:3, 3] = -m[:3, :3]@e; return m
FP = FP.replace("uniform vec2 px;", "uniform vec2 px;uniform float dunk;").replace("vec2 p=(u-.5);vec3 c=texture(S,u).rgb;", "vec2 p=(u-.5);vec2 v=u;if(dunk>.002){v+=dunk*vec2(fbm(u*vec2(3.,5.)+T*2.)-.5,fbm(u*vec2(4.,3.)-T*2.4+7.)-.5)*.16;}vec3 c=textureLod(S,v,dunk*3.5).rgb;if(dunk>.002)c+=dunk*.10*smoothstep(.55,.8,fbm(u*vec2(5.,9.)+T*3.));")
FS = FS.replace(" else c=vec3(.03);", " else if(mat==12){vec2 q=vec2(L.x*26.,atan(L.y-.16,L.z)*17.);float a=sin(q.x+3.14*floor(q.y))*.5+.5;float wv=.55+.45*a*abs(sin(q.y*3.1416));float slat=smoothstep(.06,.02,abs(fract(L.x*2.9)-.5));c=mix(vec3(.105,.090,.080),vec3(.23,.205,.18),wv*vn(q*1.3))*(.30+1.05*sky);c=mix(c,vec3(.05,.04,.035),slat*.7);c+=vec3(.05,.042,.042)*pow(1.-max(dot(n,v),0.),2.);}\n else if(mat==11){c=vec3(.95,.60,.66)*(.60+.50*sky);}\n else c=vec3(.03);")
P1 = [(91.0, (.10, 1.58, -5.75), (.02, 1.64, -8.0), .58), (91.9, (.30, 1.52, -5.45), (.02, 1.68, -8.0), .58), (93.3, (2.05, 1.12, -4.9), (.02, 1.45, -8.3), .60), (94.7, (3.45, .50, -4.6), (-.15, 1.18, -8.6), .62), (95.9, (2.35, .26, -3.3), (-.15, .80, -8.6), .64), (96.6, (1.35, .13, -2.9), (-.10, .20, -8.6), .66), (97.1, (.75, .0, -2.95), (-.05, -.40, -8.6), .66), (98.1, (-.45, -.62, -3.35), (.0, -1.02, -8.5), .64), (100.0, (-2.55, -1.00, -4.75), (.0, -1.28, -8.3), .60), (101.8, (-1.75, -1.18, -4.55), (.0, -1.36, -8.3), .58), (103.4, (.15, -1.00, -3.75), (.0, -1.30, -8.3), .60), (104.9, (.55, -.82, -3.05), (.05, -1.12, -8.4), .62)]
P2 = [(104.8, (.55, .80, -3.05), (.05, 1.10, -8.4), .62), (106.4, (.25, .40, -2.35), (.02, .74, -8.5), .64), (108.4, (-.75, .27, -2.35), (.02, .70, -8.5), .62), (110.4, (-1.55, .38, -3.1), (.02, .88, -8.5), .60), (111.9, (-1.50, 1.30, -3.5), (.05, 1.22, -8.5), .62), (113.6, (-.75, 4.6, -5.0), (.25, .95, -8.9), .62), (115.4, (.45, 8.2, -8.0), (.75, .5, -9.85), .63), (117.4, (.86, 9.4, -9.55), (.88, .5, -10.05), .62)]
def shot(t):
    P = P1 if t < TS else P2; eye = key(t, *[(k[0], k[1]) for k in P]); at = key(t, *[(k[0], k[2]) for k in P]); fov = float(key(t, *[(k[0], k[3]) for k in P])[0]); roll = math.pi*sm(96.0, 97.12, t)*(t < TS)+.030*math.sin(t*.7)*(1-sm(95.6, 96.1, t)*(t < 98.5))+.10*sm(112.5, 117, t); hh = math.exp(-max(t-TS, 0)*.35)*(t >= TS); eye = eye+np.array([.018*math.sin(t*.83)+.008*math.sin(t*2.1), (.010*math.sin(t*1.13)+.05*hh*math.sin((t-TS)*3.4))*(abs(eye[1]) > .22), .014*math.sin(t*.61)]); kick = math.exp(-abs(t-91.30)*6)*.035*(t > 91.24); at = at+np.array([.02*math.sin(t*.9)+kick*math.sin(t*61), .015*math.sin(t*1.2)+kick*math.cos(t*53), 0]); k = sm(111.8, 115.2, t); up = nz(np.array([0, 1-k, -k*1.0-1e-6])); return dict(eye=eye, at=at, fov=fov, roll=roll, up=up)
if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0].endswith('.jpg'):
        W, H = (int(a[-2]), int(a[-1])) if float(a[-1]) > 200 else (1280, 720); T = [float(x) for x in a[1:] if float(x) < 200]; t0 = time.time(); g = Ferry(W, H); print('built', round(time.time()-t0, 1))
        for i, t in enumerate(T): t0 = time.time(); im = g.frame(t); cv2.imwrite(a[0].replace('.jpg', f'{i}.jpg'), im[..., ::-1], [1, 93]); print(t, round(time.time()-t0, 2), flush=True)
    else:
        import subprocess; T0, T1, W, H = float(a[1]), float(a[2]), int(a[3]), int(a[4]); g = Ferry(W, H); n0, n1 = round(T0*24), round(T1*24); t0 = time.time(); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '24', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', a[0]], stdin=subprocess.PIPE)
        for i in range(n0, n1): p.stdin.write(g.frame(i/24).tobytes()); (i % 24 == 0) and print(i-n0, n1-n0, round(time.time()-t0, 1), flush=True)
        p.stdin.close(); p.wait(); print('done', flush=True)
