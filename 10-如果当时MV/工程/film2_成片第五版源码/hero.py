"""hero.py : 89.2-117.2 s, one take. A snow plain that is an umbrella; the water that keeps another season; the lantern under the paper; the wheel of little walkers; the boat; the letter and its seal.
python film2/hero.py OUT.jpg t t .. W H [N]   |   python film2/hero.py OUT.mkv T0 T1 W H N"""
import sys, math, time, os, numpy as np, moderngl as mg, cv2; sys.path.insert(0, 'film2')
from lux import *; import lux, zhi; lerp = F.lerp
HE = np.array([.62, .22, -8.52]); SHE = np.array([-.41, .004, .02]); TD, TK, TS, XE = 91.42, 1e6, 104.90, .55; TB = 99.985; TC = 101.49; ZB, XB0, TB0, VB = -4.55, 7.2, 101.64, 2.2; NP = 20; PER, PES = 2.4, 1.3
F.HE[:] = HE
def snowfield(R=.92, n=420):
    """the snow on the paper before the drum: a rolling plain, thin at the rim, with the ribs showing as long ridges"""
    r = np.random.default_rng(4); nz_ = [cv2.resize(r.random((k+3, k+3)).astype(np.float32), (n, n), interpolation=cv2.INTER_CUBIC) for k in (5, 11, 26, 60, 140)]; h = sum(a*w for a, w in zip(nz_, (1., .55, .26, .11, .05)))/1.97
    def f(u, v): q = u; A = v*2*np.pi; X, Z = q*np.cos(A), q*np.sin(A); i, j = ((X*.5+.5)*(n-1)).astype(int), ((Z*.5+.5)*(n-1)).astype(int); th = .010+.050*(h[j, i]-.28)*np.clip((1-q)*7, 0, 1)**.6+.005*np.abs(np.cos(A*14))**6*q; ang = 1.02+.36*q; rr = q*R*np.sin(ang)*1.02; y = -q*R*np.cos(ang)*1.02; return np.stack([rr*np.cos(A), y+np.maximum(th, .001), rr*np.sin(A)], -1)
    return grid(f, 300, 721)
def tread():
    """snow on the step he stands on, five millimetres a cell: heaped at the back, crumbling at the lip, pressed under his shoes, and open to the stone where hers were"""
    nx, nz1 = 1000, 100; x = np.linspace(-2.24, 2.24, nx); z = np.linspace(-8.325, -8.705, nz1); X, Z = np.meshgrid(x, z, indexing='ij'); r = np.random.default_rng(31)
    def nse(c, q=1.): g = r.random((int(4.5*c)+4, int(.4*c)+4)).astype(np.float32); u, v = ((X+2.24)*c).astype(np.float32), ((-Z-8.32)*c).astype(np.float32); return cv2.remap(g, v+1, u+1, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)-.5
    lip = -8.352+.020*nse(3.)[:, :1]+.012*nse(11.)[:, :1]+.006*nse(34.)[:, :1]; d = lip-Z; th = .050+.022*nse(2.2)+.014*nse(7.)+.006*nse(22.)+.0022*nse(70.)+.030*np.clip((-Z-8.60)/.10, 0, 1)**2; th = th*np.sqrt(np.clip(1-(1-np.clip(d/.052, 0, 1))**2, 0, 1)); th = np.where(d < 0, -.02, th)
    def shoe(cx, cz, a, k): u, v = X-cx, Z-cz; c, n = math.cos(a), math.sin(a); u, v = (u*c-v*n)/k, (u*n+v*c)/k; w = .0465+.006*np.clip(-v/.12, -1, 1); q = (np.abs(u/w)**2.4+np.abs((v+.022)/.136)**2.4)**(1/2.4); return (q-1)*.046*k
    jag = .0045*nse(30.)+.0025*nse(80.)
    for cx, cz, a, k, deep in ((HE[0]-.086, HE[2]-.02, .05, 1.04, .004), (HE[0]+.086, HE[2]-.02, .05, 1.04, .004), (.17-.082, HE[2]-.014, -.07, .84, .026), (.17+.078, HE[2]+.012, .10, .84, .026)):
        e = shoe(cx, cz, a, k)+jag; m = np.clip(e/(.024 if a != .05 else .020), 0, 1); m = m*m*(3-2*m); th = deep*(1-m)+th*m+(.002 if a != .05 else .008)*np.exp(-((e-.022)/.010)**2)*(d > .02)
    P = np.stack([X, .221+th, Z], -1); a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); N = nz(np.cross(b, a)); N = np.where(N[..., 1:2] < 0, -N, N); V = np.concatenate([P, N], -1).astype('f4'); return np.stack([V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, :-1], V[1:, 1:], V[:-1, 1:]], 2).reshape(-1, 6)
def fill():
    """Her footprints are full of petals: the hollow holds what the wind brings. Rows for the instanced petal, the same in film3_d."""
    r = np.random.default_rng(52); P = []
    for cx, cz, a in ((.17-.082, HE[2]-.014, -.07), (.17+.078, HE[2]+.012, .10)):
        n = 210; q, b = np.sqrt(r.random(n)), r.uniform(0, 6.283, n); u, v = .047*q*np.cos(b), .128*q*np.sin(b)-.018; c, sn = math.cos(a), math.sin(a); P.append(np.stack([cx+u*c+v*sn, .2505+.014*r.random(n)*(1.1-q), cz-u*sn+v*c], 1))
    n = 90; P.append(np.stack([r.normal(.17, .17, n), np.full(n, .283), HE[2]+r.normal(.02, .055, n).clip(-.10, .11)], 1)); P = np.concatenate(P); n = len(P)
    up = nz(np.stack([r.normal(0, .28, n), np.ones(n), r.normal(0, .28, n)], 1)); X = nz(np.cross(up, r.normal(0, 1, (n, 3)))); k = r.uniform(.0085, .0135, n)[:, None]; return np.concatenate([P, X*k, up*k, np.cross(X, up)*k*1.25, r.random((n, 4))], 1).astype('f4')
def ribs(R=.92, n=28):
    """the bamboo under the paper: long ribs, stretchers from the runner, threads, the stick"""
    O = []; k = np.linspace(.03, 1, 16); ang = 1.02+.36*k; ca = np.cumsum(np.r_[0, np.diff(k)*np.sin((ang[1:]+ang[:-1])/2)])+k[0]*np.sin(ang[0]); cy = -(np.cumsum(np.r_[0, np.diff(k)*np.cos((ang[1:]+ang[:-1])/2)])+k[0]*np.cos(ang[0]))
    for i in range(n):
        A = i*2*np.pi/n; c, s = math.cos(A), math.sin(A); P = np.stack([ca*R*1.06*c, cy*R*1.06-.012, ca*R*1.06*s], 1); O.append(tube(P, np.linspace(.0050, .0034, 16), 6)); m = P[8]-[0, .006, 0]; b = np.array([.022*c, -.42, .022*s]); mid = (m+b)/2+[0, .012, 0]; O.append(tube(np.array([b, mid, m]), [.0036, .0042, .0036], 6))
    for q in (.33, .52, .935): j = q; a = np.linspace(0, 2*np.pi, 113); rr = np.interp(j, k, ca)*R*1.06*(1-.010*np.abs(np.sin(a*n/2))); O.append(tube(np.stack([rr*np.cos(a), 0*a+np.interp(j, k, cy)*R*1.06-.014, rr*np.sin(a)], 1), .0011, 4))
    O += [lathe([(.006, .075), (.014, .062), (.017, .040), (.026, .022), (.030, .004), (.030, -.030), (.024, -.045), (.012, -.05)], 1, 1, 24), lathe([(.012, -.385), (.027, -.392), (.030, -.41), (.030, -.45), (.022, -.47), (.012, -.475)], 1, 1, 24), tube([(0, .03, 0), (0, -1.12, 0)], .0112, 14), tube([(0, -.98, 0), (0, -1.13, 0)], .0155, 14)]; return np.concatenate(O)
def wheel():
    """twenty little pictures round the paper. Turned by one picture a frame, the two of them walk on under their umbrella, buds open and let go, a swallow flies. R ink, G white"""
    w, h, S = 300, 700, 3; T = np.zeros((h, w*NP, 2), np.float32); TAU = 2*np.pi
    for k in range(NP):
        p = k/NP; a = np.zeros((h*S, w*S), np.uint8); b = a.copy(); P = lambda L: [np.round(np.array([(x*w*S, y*h*S) for x, y in L])*8).astype(np.int32)]; fill = lambda im, L, c=255: cv2.fillPoly(im, P(L), c, cv2.LINE_AA, 3); ln = lambda im, L, t, c=255: cv2.polylines(im, P(L), False, c, max(int(t*S), 1), cv2.LINE_AA, 3); oval = lambda im, x, y, rx, ry, an=0, c=255: cv2.ellipse(im, (int(x*w*S*8), int(y*h*S*8)), (int(rx*w*S*8), int(ry*w*S*8)), an, 0, 360, c, -1, cv2.LINE_AA, 3)
        spl = lambda L, n=8: np.stack([np.interp(np.linspace(0, len(L)-1, n*len(L)), np.arange(len(L)), np.convolve(np.pad(np.array(L)[:, i], 1, 'edge'), [.15, .7, .15], 'valid')) for i in range(2)], 1); ph = TAU*p; up = lambda q: -.0065*abs(math.sin(ph+q)); grd = .520
        ln(a, [(x, grd+.004+.0022*math.sin(x*TAU+1)) for x in np.linspace(0, 1, 14)], 2.2); [ln(a, [(gx, grd+.004), (gx+.012, grd-.016-.006*(i % 2))], 1.5) for i, gx in enumerate((.06, .085, .88, .91, .94))]
        for x0, q, im, tall in ((.335, 0., b, .92), (.600, math.pi*.92, a, 1.)):
            hp = up(q)*1.; top = grd-.205*tall+hp
            for sg in (1, -1): u = math.sin(ph+q)*sg; v = max(math.cos(ph+q)*sg, 0); fx, fy = x0+.088*u, grd-.018*v; ln(im, spl([(x0, grd-.085), (x0+.045*u+.012, grd-.045), (fx, fy-.006)]), 9); fill(im, spl([(fx-.022, fy-.009), (fx+.020, fy-.008), (fx+.050, fy), (fx-.022, fy+.001)]))
            sw = .026*math.sin(ph+q-.9); body = spl([(x0-.030, top+.030), (x0+.038, top+.032), (x0+.060, top+.075), (x0+.072, top+.115), (x0+.105+sw, grd-.026+hp*.4), (x0+.02+sw, grd-.020+hp*.4), (x0-.110+sw*1.3, grd-.030+hp*.4), (x0-.072, top+.115), (x0-.062, top+.065)]); fill(im, body); oval(im, x0+.006, top+.008, .043, .047)
            other = b if im is a else a
            if im is b: oval(a, x0-.006, top+.002, .047, .044, 15); ln(a, spl([(x0-.040, top+.005), (x0-.075+sw*.5, top+.035), (x0-.085+sw, top+.075)]), 5); ln(a, [(x0-.052, top+.108), (x0+.062, top+.110)], 5)
            else: ln(b, [(x0-.056, top+.112), (x0+.066, top+.114)], 4); ln(b, spl([(x0+.004, top+.034), (x0+.022, top+.070), (x0+.010, top+.108)]), 3)
        ux, uy = .475+.008*math.sin(ph), .238+up(.4)*1.3; R_ = .385; dome = [(ux+R_*math.cos(t_), uy+.066-.076*math.sin(t_)**.85) for t_ in np.linspace(0, np.pi, 40)]; rim = [(ux-R_+2*R_*x, uy+.066-.010*abs(math.sin(x*np.pi*7))) for x in np.linspace(0, 1, 60)]; fill(a, dome+rim); [ln(b, spl([(ux, uy-.010), (ux+R_*c*.62, uy+.018), (ux+R_*c, uy+.062)]), 1.6) for c in (-.72, -.38, 0, .38, .72)]; ln(a, [(ux, uy-.030), (ux, uy-.008)], 5); ln(a, [(ux, uy+.04), (ux+.012, top+.125)], 4)
        # a branch: the bud opens, stands a while, lets its petals go
        op = np.clip(p/.40, 0, 1); op = op*op*(3-2*op); fa = np.clip((p-.58)/.42, 0, 1); ln(a, spl([(0, .700), (.25, .672), (.55, .690), (1, .700)]), 6); ln(a, spl([(.30, .676), (.40, .650), (.44, .632)]), 4); ln(a, spl([(.70, .692), (.80, .668), (.90, .664)]), 3); oval(b, .905, .660, .026, .024); oval(b, .12, .676, .020, .022)
        for m in range(5):
            A = m*TAU/5-1.57+.2; r0 = .020+.074*op; cx, cy = .455+r0*math.cos(A), .610+r0*math.sin(A)*w/h; dx, dy = fa**1.3*.26*math.sin(m*2.3+fa*5+1), -(fa*fa)*(.075+.022*m); c = int(255*(1-np.clip((p-.90)/.10, 0, 1))); oval(b, cx+dx, cy+dy, .018+.056*op, .016+.038*op, math.degrees(A)+fa*320*(1 if m % 2 else -1), c)
        op > .5 and fa < .2 and oval(a, .455, .610, .016, .016)
        # a swallow, twice round the beat of its wings
        f = math.sin(2*ph); y0 = .820+.010*math.sin(ph); x0 = .50+.05*math.sin(ph+1); fill(a, spl([(x0-.27, y0+.002), (x0-.10, y0-.012), (x0+.16, y0-.010), (x0+.235, y0+.001), (x0+.12, y0+.014), (x0-.08, y0+.010)])); fill(a, spl([(x0-.06, y0), (x0+.10, y0-.002), (x0+.03-.05*f, y0-.040*f-.006), (x0-.20-.03*f, y0-.080*f-.004), (x0-.10, y0-.030*f)])); ln(a, spl([(x0-.24, y0), (x0-.36, y0-.010), (x0-.44, y0-.022)]), 4); ln(a, spl([(x0-.24, y0), (x0-.36, y0+.010), (x0-.43, y0+.022)]), 4); fill(b, spl([(x0-.02, y0+.006), (x0+.15, y0+.002), (x0+.14, y0+.009), (x0, y0+.011)]))
        q = lambda im: cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)/255; T[:, k*w:(k+1)*w, 0] = q(a); T[:, k*w:(k+1)*w, 1] = q(b)
    return T
def column(lines, t0, px=150):
    """sung characters set in one column per line, right to left. R ink, G time of writing / 12"""
    from words import Words; import words as Wd; from PIL import Image, ImageDraw, ImageFont
    L = [q for q in Words(1920, 1080).L if q[0] > 12]; f = ImageFont.truetype(Wd.D+'font/chill_lc.otf', int(px*1.04)); rows_ = 7; im = np.zeros((rows_*px, len(lines)*px, 2), 'f4')
    for c, a in enumerate(lines):
        q = min(L, key=lambda z: abs(z[0]-a)); ch = [(x, y) for x, y in zip(q[2], q[3]) if x != ' ']
        for i, (x, tm) in enumerate(ch): g = Image.new('L', (px, px), 0); ImageDraw.Draw(g).text((px/2, px/2), x, font=f, fill=255, anchor='mm', stroke_width=2, stroke_fill=255); g = np.asarray(g, 'f4')/255; yy, xx = np.mgrid[0:px, 0:px]/px; X = (len(lines)-1-c)*px; im[i*px:(i+1)*px, X:X+px, 0] = g; im[i*px:(i+1)*px, X:X+px, 1] = np.clip((tm-t0+.30*(yy+.35*xx))/12, 0, 1)
    return im[::-1].copy()
FSX = FS.replace("uniform int where;", "uniform int where;uniform sampler2D WH;uniform float phen,laden,tk,dry_;").replace("if(where==2&&ttm.y>.001)", "if(phen>.001){vec2 g=texture(WH,vec2(a/28.,clamp(1.-(rr-.10)/.90,0.,1.))).rg*step(rr,.985)*step(.10,rr);g=smoothstep(.20,.70,g)*phen;al=mix(al,vec3(.013,.010,.011),g.r*.95*(.80+.25*fi));al=mix(al,vec3(.86,.80,.70)*(.80+.25*fi),g.g*.92);tr*=1.-.8*max(g.r,g.g);}if(where==2&&ttm.y>.001)").replace("vec2(L.x,-L.z))*(.80", "vec2(L.x,L.z))*(.80").replace("ink(vec2(w.x,w.z));n=bump(n,-m*.012,1.)", "ink(vec2(-w.z,-w.x));n=bump(n,-m*.010,1.)")
FSX = FSX.replace("void main(){vec3 n=dot(N,N)<1e-4?normalize(cross(dFdx(w),dFdy(w))+vec3(0,1e-6,0)):normalize(N)", """void main(){if(mat==26&&laden>0.&&w.x<0.&&w.z>-9.9&&w.y>1.6&&T>tk+.22*hs(floor(w.xz*14.)))discard;
 vec3 n=dot(N,N)<1e-4?normalize(cross(dFdx(w),dFdy(w))+vec3(0,1e-6,0)):normalize(N)""")
WX = WIND.replace("vec3 cloth(", "uniform float tk,laden;vec3 bough(vec3 o,float T){if(laden<=0.||T<tk||o.x>0.)return vec3(0);float d=T-tk;float k=smoothstep(-9.6,-6.,o.z);return vec3(.02,.20,0.)*k*exp(-1.9*d)*sin(11.5*d);}vec3 cloth(").replace(".026*sin(T*1.4+o.z*.7+o.x*.4));}", ".026*sin(T*1.4+o.z*.7+o.x*.4))+bough(o,T);}",1)
WX = "vec3 bough(vec3 o,float T);\n"+WX
VSX = VS.replace(WIND, WX); assert VSX != VS
FDX = FD
VX = F.VX.replace("mix(.0014,.0075,e.z*e.z*e.z)", "mix(.0011,.0062,e.z*e.z*e.z*e.z)").replace(".020*exp(-t*1.9)", ".016*exp(-t*2.2)").replace("e.w>.965", "e.w>.985")
HASH = '''float LF(int j){return 1.9+1.3*float(j);}
vec3 land(vec2 g,int j,float n){float h=hs(g+3.7);return vec3((g+vec2(hs(g+n*1.3),hs(g*1.7+n*2.1+5.))-float(j)*17.3)/LF(j),h);}
'''
RING = '''uniform float per,rk;'''+HASH+'''vec2 rings(vec2 p){vec2 s=vec2(0);if(rk<=0.)return s;for(int j=0;j<3;j++){float f=LF(j);vec2 q=p*f+float(j)*17.3;vec2 c=floor(q);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){vec2 g=c+vec2(x,y);float h=hs(g+3.7);float pr=per*(1.+h);float ph=T/pr+h;float a=fract(ph)*pr;if(a>1.6)continue;vec3 l=land(g,j,floor(ph));vec2 d=p-l.xy;float r=length(d);float z=r-a*.26;float e=exp(-z*z*mix(900.,260.,min(a,1.)));s+=d/max(r,.004)*sin(z*mix(120.,62.,min(a*1.2,1.)))*e*exp(-a*2.2)*smoothstep(1.,.6,r*f)*.42*rk;}}return s;}'''
FW = FWA[:FWA.index('vec2 rings(')]+RING+'\n'+FWA[FWA.index('vec2 wake('):].replace('420.)*.55;', '420.)*(rk>.004?.55:.035);')      # with no rain on it the still water would gather the light into one white disc
FW = FW.replace('float a=.0125;', 'float a=.0085;').replace('exp(-dt*.20)*min(dt*2.5,1.)*1.55', 'exp(-dt*.46)*min(dt*2.5,1.)*1.20'); assert 'exp(-dt*.46)' in FW and 'a=.0085' in FW
# the ones that land: g cell, layer, 0 = lying there, 1 = on its way
VL = '''#version 430
in vec4 g;uniform mat4 VP;uniform vec3 eye;uniform float T,per,amt,px;uniform int kind;out vec2 u;out vec3 w,N;out vec4 E;out float a;'''+NOISE[:NOISE.index('vec3 fogc')]+HASH+'''
void main(){int j=int(g.z+.5);float h=hs(g.xy+3.7),pr=per*(1.+h),ph=T/pr+h,fr=fract(ph);vec3 l=land(g.xy,j,floor(ph)+g.w);float h2=hs(g.xy*2.3+l.xy),h3=hs(g.xy*3.1+l.yx+4.);u=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);E=vec4(h,h2,h3,h);float rem=(1.-fr)*pr,ag=fr*pr;bool up=g.w>.5;float vy=kind==0?1.05+.5*h2:1.25+.5*h2;float loose=up?min(rem*2.2,1.):0.;vec3 q=vec3(l.x,up?rem*vy+.004:.004,l.y);if(up)q.xz+=vec2(-.42*rem+.13*sin(rem*3.+h2*20.)*loose,.10*sin(rem*2.3+h3*20.)*loose);else q.xz+=vec2(.018,.006)*ag;
 float s=kind==0?mix(.0120,.0185,h3):mix(.0030,.0062,h3);s*=up?smoothstep(4.6,3.6,q.y):(kind==0?smoothstep(0.,.5,rem):1.-smoothstep(.05,.42,ag));s*=smoothstep(0.,.08,amt*1.08-h2)*smoothstep(.5,1.1,distance(q,eye));a=1.;
 if(kind==0){float t=rem*(3.+3.*h3)+h2*6.;vec3 ax=normalize(vec3(h2-.5,.35,h3-.5));vec3 A=normalize(cross(ax,vec3(.3,.1,1.)));vec3 B=cross(ax,A);float yw=h2*6.28;vec3 fA=vec3(cos(yw),.05*sin(T*2.+h*9.),sin(yw)),fB=vec3(-sin(yw),.04*sin(T*1.7+h*7.),cos(yw));vec3 C=cross(A,B);vec3 tA=A*cos(t)+C*sin(t),tB=B;vec3 aa=normalize(mix(fA,tA,loose)),bb=normalize(mix(fB,tB,loose));N=normalize(cross(aa,bb));if(N.y<0.)N=-N;float bd=u.x*u.x*.35+u.y*u.y*.12;w=q+(bb*u.x*.82+aa*u.y)*s+N*bd*s;}
 else{float mn=px*(VP*vec4(q,1)).w*.7;a=min(s/mn,1.);float R=max(s,mn);if(s<1e-5)a=0.;vec3 V=normalize(eye-q);vec3 X=normalize(cross(vec3(0,1,0),V)),Y=cross(V,X);if(!up){X=vec3(1,0,0);Y=vec3(0,0,1);}w=q+(X*u.x+Y*u.y)*R*1.5;N=vec3(0,1,0);}
 gl_ClipDistance[0]=w.y+.01;gl_Position=VP*vec4(w,1);}'''
# petals thrown: from the paper at the drum, from the rim when it turns
VSB = F.VPE[:F.VPE.index('void main()')].replace('in vec3 o;in vec4 e;', 'in vec3 o;in vec3 d;in vec4 e;in float b;')+'''void main(){float t=T-b;float tt=max(t,0.);float k=1.5+1.9*e.x;vec3 q=o+d*(1.-exp(-k*tt))/k;float vt=.75+.75*e.y;q.y-=vt*(tt-(1.-exp(-1.5*tt))/1.5);q+=vec3(.42*tt+.16*sin(tt*(1.4+e.z)+e.w*40.)*min(tt,1.),0.,.12*sin(tt*(1.1+e.y)+e.x*30.)*min(tt,1.));u=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);float a=tt*(2.+4.*e.z)+e.w*50.;vec3 ax=normalize(vec3(e.x-.5,e.y-.5,e.z-.5)+1e-3);vec3 A=normalize(cross(ax,vec3(.3,1,.1)));vec3 B=cross(ax,A);A=A*cos(a)+ax*sin(a);vec3 nn=cross(A,B);float s=mix(.0105,.0185,e.y)*step(0.,t)*smoothstep(.25,.8,distance(q,eye));float bend=u.x*u.x*.35-u.y*.15;w=q+(B*u.x*.82+A*u.y)*s+nn*bend*s;N=nn;E=e;gl_ClipDistance[0]=w.y;gl_Position=VP*vec4(w,1);}'''
g_ = 'float s=mix(.0105,.0185,e.y)'; assert VPE.count(g_) == 1 and VPE.count('T*f,9.5') == 1 and VF.count('a*=smoothstep(.5,1.6,d)') == 1
VR = VPE.replace(g_, g_+'*smoothstep(0.,.08,amt*1.08-fract(e.x*7.31+e.w*3.7))').replace('T*f,9.5', 'T*f*pour,9.5').replace('uniform float T;', 'uniform float T,amt,pour;')
VS2 = VF.replace('a*=smoothstep(.5,1.6,d)', 'a*=amt*smoothstep(.5,1.6,d)').replace('uniform float T,px;', 'uniform float T,px,amt;'); assert 'amt,pour' in VR and 'px,amt' in VS2
def fall_(t):
    """what comes down in the winter world: petals after the drum until the boat, snow before and after. petals, snow"""
    return (sm(TD+.02, TD+.75, t) if t < TS else 0.), (1-sm(TD-.02, TD+.7, t)+.6*sm(98, 100, t) if t < TS else 1.)
def sung_print(fp):
    """the same print with room for a line of the song: the two lines of kit.py that do it there are read from there"""
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kit.py'), encoding='utf8').read().splitlines(); g = dict(lux=type('L', (), dict(FP=fp)), rp=lambda s, a, b: s.replace(a, b, 1)); exec('\n'.join(next(l for l in src if l.startswith(k)) for k in ('FP = lux.FP.replace(', "FP = rp(FP, 'float l=dot")), g); assert g['FP'].count('wedge2,') and g['FP'] != fp; return g['FP']
def first_column(im):
    """the wall keeps the first half of the line; the lens sinks before the second half could be read there, so that half stands on the picture"""
    im = im.copy(); im[:, :int(im.shape[1]*.485)] = 0; return im
def sung(s, t):
    """the last words of the line before stay until the snow is blown off; the next words appear while the lens sinks"""
    import kit; O = dict(fade=1., wt=(0., 0., 0., 0.), wt2=(0., 0., 0., 0.), WD=7, WD2=8)
    if not (t < 91.1 or 106.8 < t < 110.8): return O
    if not hasattr(s, 'txt_'):
        from words import Words
        s.txt_ = {}; s.lines = sorted([q for q in Words(1920, 1080).L if q[0] > 5]+[(106.93, 109.9, '洒下了句点', [107.08, 107.48, 107.96, 108.28, 108.68], None)], key=lambda q: q[0])
    a, x, y, h, bed, end = (84.92, .25, .483, .296, 1.06, 90.5) if t < 92 else (106.93, .070, .40, .31, 1.9, 110.05); tx, a_, _, asp = kit.Stage.text(s, a); k = h*1.15; w = k*asp*s.H/s.W; li = float(t > 92); ink = kit.INK['winter']['light' if li else 'dark']; tx.use(7)
    return dict(O, wr_=(float(np.clip(x-.0652*w, .025, .975-w)), max(y-(k-h)*.7, .03), w, k), wt=(float(t-a_), float(1-sm(end-.25, end+.5, t)), li, bed), wcol=tuple(map(float, ink[0])), wedge=tuple(map(float, ink[1])))
BOUGH = [(-4.30, 1.72, -10.65), (-4.02, 2.12, -10.05), (-3.62, 2.36, -9.45), (-3.16, 2.46, -8.90), (-2.74, 2.40, -8.42)], [(4.26, 1.70, -10.85), (4.00, 2.10, -10.25), (3.66, 2.38, -9.65), (3.30, 2.52, -9.05), (2.96, 2.50, -8.55)]
def boughs(W, S, N, st):
    """the two trees beside the steps: the low limbs that hung down to the water like hooks now rise and reach outward like any other limb of theirs"""
    import trees, inspect; p = st+'/hero_bough_v2.npz' if os.path.isdir(st) else None
    if p and os.path.exists(p): z = np.load(p); return z['w'], z['s'], z['n']
    src = inspect.getsource(F.orchard); old = [None, None]; new = [None, None]; A = [((-4.35, .93, -10.75), 5, 3.15, .115, (.16, 1, .10)), ((4.30, .93, -10.95), 8, 3.05, .110, (-.14, 1, .12))]; import re
    R = [eval(x) for x in re.findall(r"reach=(\[\[.*?\]\])", src)]
    for i, (o, sd, H, r0, lean) in enumerate(A): old[i] = trees.tree(o, sd, H, r0, lean=lean, scaffolds=4, reach=R[i]); new[i] = trees.tree(o, sd, H, r0, lean=lean, scaffolds=4, reach=[BOUGH[i]])
    O = []
    for k, V in enumerate((W, S, N)): m = len(old[0][k])+len(old[1][k]); assert np.allclose(V[:m:997], np.concatenate([old[0][k], old[1][k]])[::997], atol=1e-3), k; O.append(np.concatenate([new[0][k], new[1][k], V[m:]]).astype('f4'))
    if p: q = p+'.%d.npz' % os.getpid(); np.savez(q, w=O[0], s=O[1], n=O[2]); os.replace(q, p)
    return O
class Hero:
    def __init__(s, W, H):
        s.W, s.H = W, H; c = s.c = mg.create_standalone_context(require=430, **({'backend': 'egl'} if os.name != 'nt' else {})); P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); ins = lambda v: v.replace('#version 430\n', '#version 430\n#define I\n'); fsx = zhi.surface(FSX); s.p = [P(VSX, fsx), P(ins(VSX), fsx)]; [setattr(p['wtr'], 'value', 1.) for p in s.p if 'wtr' in p]; s.d = [P(VSX, FDX), P(ins(VSX), FD)]; s.ppe, s.pf, s.px, s.pbg, s.pwa, s.pp = P(VR, FPE), P(VS2, FF), P(VX, F.FX), P(VQ, FBG), P(VQ, zhi.water(FW)), P(VQ, sung_print(zhi.grade(FP))); s.pbu, s.pl0, s.pl1 = P(VSB, FPE), P(VL, FPE), P(VL, F.FX); G_ = [(x, y, j, k) for j in range(3) for x in range(math.floor(-6.5*(1.9+1.3*j)+j*17.3), math.ceil(6.5*(1.9+1.3*j)+j*17.3)) for y in range(math.floor(-8.1*(1.9+1.3*j)+j*17.3), math.ceil(3.2*(1.9+1.3*j)+j*17.3)) for k in (0, 1)]; G_ = np.array(G_, 'f4'); s.nl = len(G_); b_ = c.buffer(G_.tobytes()); s.vl0, s.vl1 = [c.vertex_array(p, [(b_, '4f/i', 'g')]) for p in (s.pl0, s.pl1)]; s.pcp = P(VQ, zhi.PASS)
        def tex(a, b, dt='f2', dep=True): t = c.texture((a, b), 4, dtype=dt); t.repeat_x = t.repeat_y = False; return t, c.framebuffer([t], c.depth_renderbuffer((a, b)) if dep else None)
        s.main, s.rb, s.ra, s.acc = tex(W, H), tex(W, H), tex(W, H), tex(W, H, 'f4', False); s.zd = zhi.depth(c, (W, H)); s.main = s.main[0], c.framebuffer([s.main[0]], s.zd); s.out = c.framebuffer([c.texture((W, H), 3)]); s.lo = [c.texture((W//4, H//4), 4, dtype='f2'), c.texture((W//8, H//8), 4, dtype='f2')]; [setattr(t, 'repeat_x', False) or setattr(t, 'repeat_y', False) for t in s.lo]
        s.sh = []
        for _ in range(2): d = c.depth_texture((4096, 4096)); d.compare_func = '<='; d.filter = mg.LINEAR, mg.LINEAR; d.repeat_x = d.repeat_y = False; s.sh.append((d, c.framebuffer(depth_attachment=d)))
        s.verse = __import__('shi').tex(c); s.cpl = __import__('lian').tex(c)
        s.vq = {k: c.vertex_array(getattr(s, k), []) for k in ('pbg', 'pwa', 'pp', 'pcp')}
        ST_ = os.environ.get('RUGUO_ST', '/content/ruguo/st'); cache = ST_+'/hero_mesh.npz' if os.path.isdir(ST_) else None
        if cache and os.path.exists(cache) and os.path.getmtime(cache) > max(os.path.getmtime(os.path.join(os.path.dirname(os.path.abspath(__file__)), f)) for f in ('trees.py', 'ferry3.py')): z = np.load(cache); ST, SN, WL, WD, RG, W_, S_, N_, F_ = [z['a%d' % i] for i in range(9)]
        else:
            ST, SN, WL, WD, RG = F.place(); W_, S_, N_, F_ = F.orchard()
            if cache: np.savez(cache, **{'a%d' % i: a.astype('f4') for i, a in enumerate((ST, SN, WL, WD, RG, W_, S_, N_, F_))})
        W_, S_, N_ = boughs(W_, S_, N_, ST_)
        q = SN.reshape(-1, 3, 6)[:, :, :3].mean(1); SN = SN.reshape(-1, 18)[~((q[:, 1] > .20) & (q[:, 1] < .36) & (q[:, 2] < -8.30) & (q[:, 2] > -8.74) & (np.abs(q[:, 0]) < 2.26))].reshape(-1, 6); SN = np.concatenate([SN, tread()]); m = s.mesh; s.both = [(m(ST), 3), (m(WL), 5), (m(WD), 9), (m(RG), 23), (m(W_), 22)]; s.win = [(m(SN), 1), (m(S_), 26)]; s.fl = [s.inst(trees.flower(), N_), s.inst(trees.flower_far(), F_), s.inst(trees.flower_far(), N_)]; s.boat = [m(q) for q in F.boat2()]
        B, HO, SO = shoes(); s.he = [(m(q), k) for q, k in zip((*robe(False), B, HO, SO), (7, 24, 27, 27, 28))]; s.she = [(m(q), k) for q, k in zip((*robe(True), B, HO, SO), (8, 25, 29, 28, 28))]; s.ribs = m(ribs()); s.field = m(snowfield()); s.left = m(F.patch(3))
        r = np.random.default_rng(2); n = 420000; Q = np.column_stack([r.uniform(-13, 13, n), r.uniform(0, 12, n), 9.0-35*r.random(n), r.random((n, 4))]).astype('f4'); s.nf = n; s.vf = c.vertex_array(s.pf, [(c.buffer(Q.tobytes()), '3f 4f/i', 'o', 'e')]); n = 170000; Q = np.column_stack([r.uniform(-13, 13, n), r.uniform(0, 9.5, n), 3.-20*r.random(n), r.random((n, 4))]).astype('f4'); s.np = n; s.vp = c.vertex_array(s.ppe, [(c.buffer(Q.tobytes()), '3f 4f/i', 'o', 'e')])
        # petals lying on the paper: seen as shadows from underneath
        n = 300; A = r.uniform(0, 6.283, n); q = np.sqrt(r.uniform(.02, .98, n)); an = 1.02+.18*q; loc = np.stack([q*.975*np.sin(an)*np.cos(A), -q*.975*np.cos(an)+.006, q*.975*np.sin(an)*np.sin(A)], 1); up = nz(np.stack([.36*np.cos(A), 1+0*A, .36*np.sin(A)], 1)); X = nz(np.cross(up, r.normal(0, 1, (n, 3)))); Z = np.cross(X, up); k = r.uniform(.011, .019, n)[:, None]; s.lie = np.concatenate([loc, X*k, up*k, Z*k*1.25, r.random((n, 4))], 1); G_ = grid(lambda u, v: (lambda y, w: np.stack([(v*2-1)*w*.8, .30*(v*2-1)**2*w+.22*(u-.5)**2, (y-.5)*2], -1))(u, np.sqrt(np.clip(u*(1-u), 0, 1))*2*(.55+.55*u)), 9, 7); s.petal = G_
        s.vs = [(a, b, s.tx(im), rc) for a, b, im, rc in F.verses(91.0, 104.5)]; s.vs = [(a, b, t_, rc) for a, b, t_, rc in s.vs if a < 103]+[(a, b, s.tx(first_column(im)), rc) for a, b, im, rc in F.verses(91.0, 104.5) if a > 103]; s.let = s.tx(column([109.84, 113.21], 109.6)); W2 = wheel(); s.wh = c.texture((W2.shape[1], W2.shape[0]), 2, W2.astype('f2').tobytes(), dtype='f2'); s.wh.repeat_y = False; s.wh.build_mipmaps(); s.wh.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; s.wh.anisotropy = 8.; s.bst = {}
    def tx(s, im): t = s.c.texture((im.shape[1], im.shape[0]), 2, im.astype('f2').tobytes(), dtype='f2'); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.anisotropy = 8.; return t
    def mesh(s, V): b = s.c.buffer(V.astype('f4').tobytes()); return s.c.vertex_array(s.p[0], [(b, '3f 3f', 'p', 'n')]), s.c.vertex_array(s.d[0], [(b, '3f 12x', 'p')])
    def inst(s, V, O): b, o = s.c.buffer(V.astype('f4').tobytes()), s.c.buffer(O.astype('f4').tobytes()); f = ('3f 3f 3f 3f 4f/i', 'o', 'X', 'Y', 'Z', 'e'); u = lambda p: [(b, '3f 3f', 'p', 'n') if 'n' in p else (b, '3f 12x', 'p'), (o, *f) if 'e' in p else (o, '3f 3f 3f 3f 16x/i', 'o', 'X', 'Y', 'Z')]; return s.c.vertex_array(s.p[1], u(s.p[1])), s.c.vertex_array(s.d[1], u(s.d[1])), len(O)
    def put(s, p, **k):
        for n, v in k.items():
            if n in p: p[n].write(v.astype('f4').tobytes()) if isinstance(v, np.ndarray) else setattr(p[n], 'value', v)
    def act(s, t):
        gu = .5*math.sin(t*.9+.6)*math.sin(t*.37+1.)+.3*math.sin(t*2.3); d = t-TD; sn = 0 if d < 0 else 1-math.exp(-d*9)*math.cos(d*13); hub = lerp((HE[0], 2.06, -8.40), (HE[0]-.20, 1.70, -8.02), sm(TD, TD+.55, t)); tilt = .10*(1-sn)+1.03*sn+.045*gu*(d > .6); spin = 0 if d < 0 else 2.6*(1-math.exp(-d*1.6)); out = sm(110.6, 112.4, t); hub = hub+np.array([.015*gu, .010*math.sin(t*1.7), 0])*(d > .6)+np.array([.10, .24, -.34])*sm(112.0, 113.8, t); tilt *= 1-.60*sm(112.2, 114.6, t)
        # in the water: they lift it over the lens, light comes through, then they turn it
        li = float(TB <= t < TC); ang = math.pi*sm(100.70, 103.85, t); hb = np.array([HE[0]-.20+.012*gu, 1.70+.24*li+.010*math.sin(t*1.5), -8.02-.36*li]); return dict(A=(hub, tilt, .03*gu-.10*out, spin, .10*math.sin(t*.35)), B=(hb, 1.03-.84*li+.03*gu, .04*gu, ang, .10*math.sin(t*.4+1)), phen=0., lock=0., near=.07*sm(98.0, 98.9, t))
    def umat(s, a): hub, tilt, roll, spin, yaw = a; M = np.eye(4); M[:3, :3] = rot(0, yaw, 0)@rot(0, 0, roll)@rot(tilt, 0, 0)@rot(0, spin, 0); M[:3, 3] = hub; return M
    def things(s, spring, t, A):
        """(mesh, material, matrix, casts a shadow)"""
        T_ = lambda p, ry=0., rz=0.: (lambda M: (M.__setitem__((slice(0, 3), slice(0, 3)), rot(0, ry, rz)), M.__setitem__((slice(0, 3), 3), p), M)[2])(np.eye(4)); I = np.eye(4); O = [(v, m, I, True) for v, m in s.both+([] if spring else s.win)]; sw = .010*math.sin(t*1.25); H = T_(HE+[0, .0, 0], math.pi+(.10 if spring else .05), sw); O += [(v, m, H, True) for v, m in s.he]
        O += [h[:4] for h in __import__('lian').hang(s, 0 if spring else 3)]
        if spring: Q = T_(HE+SHE+[A['near'], 0, 0], math.pi-.16-1.2*A['near'], -sw); O += [(v, m, Q, True) for v, m in s.she]
        U = s.umat(A['B' if spring else 'A']); O.append((s.ribs, 9, U, True))
        if not spring:
            if t < TD: O.append((s.field, 1, U, True))
            else: O.append((s.left, 1, U, True))
        xb = XB0-VB*(t-TB0); xb = xb if t < TS else 2*XE-xb
        if abs(xb) < 13 and (spring or t >= TS): O += [(v, m, T_((xb, -.02+.012*math.sin(t*1.4), ZB), 0, .010*math.sin(t*1.2)), True) for v, m in zip(s.boat, (9, 12))]
        return O, U
    def cast(s, spring, L, t, A, thg):
        c = s.c; C = np.array([.2, 1.2, -8.9]); R = 8.6; up = np.array([0, 1., .01]) if abs(L[1]) < .97 else np.array([0, 0, 1.]); V = look2(C+L*22, C, up); P = np.eye(4); P[0, 0] = P[1, 1] = 1/R; P[2, 2] = -2/43.; P[2, 3] = -(44.5+1.5)/43.; LV = P@V; d, f = s.sh[spring]; f.use(); f.clear(depth=1.); c.enable_only(mg.DEPTH_TEST); kw = dict(T=float(t), tk=TK, laden=1., dry_=float(sm(104.9, 105., t)) if not spring else 0.); s.put(s.d[0], VP=LV.T, **kw)
        for v, m, M, k in thg[0]:
            if k and m != 5: s.put(s.d[0], mat=m, M=M.T); v[1].render()
        s.put(s.d[0], mat=5, M=np.eye(4)); [v[1].render() for v, m, *_ in thg[0] if m == 5]
        if spring: s.put(s.d[1], VP=LV.T, mat=21, **kw); [s.fl[i][1].render(instances=s.fl[i][2]) for i in (2, 1)]; s.put(s.d[1], mat=11); q = s.lying(thg[1]); q[1].render(instances=q[2]); s.free(q)
        return LV
    def lying(s, U): O = s.lie.copy(); O[:, :3] = O[:, :3]@U[:3, :3].T+U[:3, 3]; O[:, 3:12] = (O[:, 3:12].reshape(-1, 3, 3)@U[:3, :3].T).reshape(-1, 9); return s.inst(s.petal, O)
    def free(s, q): [x.release() for x in q[:2]]
    def world(s, fb, VP, eye, t, spring, A, L, E, LV, thg):
        c = s.c; e3 = tuple(map(float, eye)); f = fb[1]; f.use(); f.clear(0, 0, 0, 1, depth=1.); c.enable_only(mg.NOTHING); cm = dict(VP=VP.T, eye=e3, T=float(t), **zhi.jit(s), spring=int(spring), sun=tuple(map(float, SUN)), Ls=tuple(map(float, L)), Le=tuple(map(float, E)), LV=LV.T, tk=TK, laden=0. if spring else 1.); s.put(s.pbg, iVP=np.linalg.inv(VP).T, **cm); s.vq['pbg'].render(vertices=3); c.enable_only(mg.DEPTH_TEST); c.enable_direct(0x3000); s.sh[spring][0].use(3); s.wh.use(6); U = thg[1]; Ui = np.linalg.inv(U); now = next((q for q in s.vs if q[0]-.1 <= t < q[1]+.45), None); wh, tr, tm = 0, (0., 0., 1., 1.), (0., 0.)
        if t > 109.5 and not spring: s.let.use(5); wh, tr, tm = 1, (9.02, -.12, .68, 2.10), (float(t-109.6), 1.)
        elif now:
            now[2].use(5); x, y, w_, h_ = now[3]; tm = (float(t-now[0]), 1-sm(now[1]-.45, now[1]-.05, t))
            if spring: wh, tr = (2, (.33, -.62, -.66, 1.14)) if TB <= t < TC else (2, (.61, .86, -.53, -1.62)) if t < TB else (2, (-.61, -.86, .53, 1.62)); tm = (tm[0], tm[1])
            else: tr = (2.42, y+.12, w_, h_)
        s.verse.use(14); s.cpl.use(15); kw = dict(**cm, mirr=float(bool(spring) and fb is s.main and t < TS), VSS=14, CPL=15, lian=0. if spring else 3., SM=3, TX=5, WH=6, where=wh, trc=tr, ttm=tm, Ui=Ui.T, Uo=1., wet=0. if spring else 1., phen=float(A['phen']) if spring else 0., dry_=float(sm(104.9, 105., t)) if not spring else 0.); s.put(s.p[0], **kw)
        for v, m, M, _ in thg[0]: s.put(s.p[0], mat=m, M=M.T); v[0].render()
        cn, _ = F.umbrella(1.); b = c.buffer(cn.astype('f4').tobytes()); va = c.vertex_array(s.p[0], [(b, '3f 3f', 'p', 'n')]); s.put(s.p[0], mat=6, M=U.T); va.render(); va.release(); b.release()
        if spring:
            s.put(s.p[1], **{**kw, 'mat': 21}); [s.fl[i][0].render(instances=s.fl[i][2]) for i in (0, 1)]
            if t < TS: q = s.lying(U); s.put(s.p[1], mat=30); q[0].render(instances=q[2]); s.free(q)
        am = .53 if spring else fall_(t)[0]
        if am > 0: s.put(s.ppe, **{**cm, 'T': float(s.t0+(t-s.t0)*.30)}, SM=3, amt=float(am), pour=1. if spring else 1.7); s.vp.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.np); s.shed(cm, t, spring)
        if am > 0 and t > 91.9: s.put(s.pl0, **cm, SM=3, per=PER, amt=float(am if not spring else 1.), px=.001, kind=0); s.vl0.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nl)
        c.disable_direct(0x3000); return cm
    def shed(s, cm, t, spring):
        """petals under the snow on the drum; petals off the rim while it turns"""
        k = 'shs' if spring else 'shw'
        if (spring and not 100.7 < t < TS) or (not spring and not TD < t < TD+6): return
        if k not in s.bst:
            r = np.random.default_rng(77)
            if spring: n = 1500; tb = 100.8+2.7*r.beta(1.6, 1.7, n); a = r.uniform(0, 6.283, n); q = np.full(n, .985); L = np.stack([np.cos(a), 0*a, np.sin(a)], 1); W = np.stack([np.sin(a), 0*a, -np.cos(a)], 1); w_ = np.array([(s.act(x+.02)['B'][3]-s.act(x-.02)['B'][3])/.04 for x in tb]); an = 1.02+.18*q; P = L*(.92*1.06*q*np.sin(an))[:, None]; P[:, 1] = -.92*1.06*q*np.cos(an)+.012; D = W*(w_*1.25*r.uniform(.7, 1.5, n))[:, None]+L*(.25+.55*w_*r.random(n))[:, None]+np.stack([0*a, .25+.5*r.random(n), 0*a], 1)+r.normal(0, .12, (n, 3)); M = np.array([s.umat(s.act(x)['B']) for x in tb])
            else: n = 24000; tb = TD+.10*r.random(n)**2; a = r.uniform(0, 6.283, n); q = np.sqrt(r.random(n)); an = 1.02+.18*q; L = np.stack([np.cos(a), 0*a, np.sin(a)], 1); P = L*(q*.975*np.sin(an))[:, None]; P[:, 1] = -q*.975*np.cos(an)+.02; D = nz(L+[0, .85, 0])*(r.gamma(2.2, 1.9, n)*(.4+.9*q))[:, None]+r.normal(0, .55, (n, 3))+np.array([0, 1., 0])*r.gamma(1.7, 1.6, n)[:, None]; M = np.repeat(s.umat(s.act(TD+.06)['A'])[None], n, 0)
            P = np.einsum('nij,nj->ni', M[:, :3, :3], P)+M[:, :3, 3]; D = np.einsum('nij,nj->ni', M[:, :3, :3], D); s.bst[k] = s.c.vertex_array(s.pbu, [(s.c.buffer(np.column_stack([P, D, r.random((n, 4)), tb]).astype('f4').tobytes()), '3f 3f 4f 1f/i', 'o', 'd', 'e', 'b')]), n
        va, n = s.bst[k]; s.put(s.pbu, **cm, SM=3); va.render(mg.TRIANGLE_STRIP, vertices=4, instances=n)
    def flakes(s, fb, cm, px, tf):
        c = s.c; am = fall_(tf)[1]
        if am <= 0: return
        fb[1].depth_mask = False; c.enable_only(mg.DEPTH_TEST | mg.BLEND); c.enable_direct(0x3000); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; s.put(s.pf, **{**cm, 'T': float(tf)}, px=px, amt=float(am), fall=(.62, -2.3, 0.)); s.vf.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nf)
        if tf >= TS: s.put(s.pl1, **cm, per=PES, amt=1., px=px, kind=1, tone=(.60, .625, .665)); s.vl1.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nl)
        c.disable_direct(0x3000); fb[1].depth_mask = True
    def bursts(s, cm, px, t, inB):
        c = s.c
        for nm, T0, B, tone, n, sp in (('b', TD, False, (.52, .54, .575), 26000, 1.), ('sn', TK, False, (.60, .62, .66), 26000, .16), ('pt', TK, True, (.62, .30, .36), 5000, .20)):
            if not (T0 < t < T0+4.5 and B == inB): continue
            if nm not in s.bst:
                r = np.random.default_rng(len(nm)*7+n); e = r.random((n, 4))
                if nm in 'bp': a = r.uniform(0, 6.283, n); q = np.sqrt(r.random(n)); an = 1.02+.18*q; P = np.stack([q*.975*np.sin(an)*np.cos(a), -q*.975*np.cos(an)+.02, q*.975*np.sin(an)*np.sin(a)], 1); D = nz(np.stack([np.cos(a), .75+0*a, np.sin(a)], 1))*(r.gamma(2.0, 1.7, n)*(.35+.9*q))[:, None]+r.normal(0, .5, (n, 3))+np.array([0, 1., 0])*r.gamma(1.6, 1.5, n)[:, None]; U = s.umat(s.act(T0+(.05 if nm == 'b' else 0))['B' if B else 'A']); P = P@U[:3, :3].T+U[:3, 3]; D = D@U[:3, :3].T*sp
                else: G = np.array(BOUGH[0]); u = r.random(n)*3.999; i = u.astype(int); P = G[i]+(G[i+1]-G[i])*(u-i)[:, None]+r.normal(0, .055, (n, 3))+np.array([0, .03, 0]); D = r.normal(0, .5, (n, 3))*sp*2+np.array([0, .9, 0])*r.random((n, 1))*.6
                if B: e[:, 2] = np.maximum(e[:, 2], .86); e[:, 3] *= .9
                s.bst[nm] = c.vertex_array(s.px, [(c.buffer(np.column_stack([P, D, e]).astype('f4').tobytes()), '3f 3f 4f/i', 'o', 'd', 'e')]), n
            va, n = s.bst[nm]; s.main[1].depth_mask = False; c.enable_only(mg.DEPTH_TEST | mg.BLEND); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; s.put(s.px, VP=cm['VP'], eye=cm['eye'], T=float(t-T0), px=px, tone=tone); c.enable_direct(0x3000); va.render(mg.TRIANGLE_STRIP, vertices=4, instances=n); c.disable_direct(0x3000); s.main[1].depth_mask = True
    def frame(s, t, N=32):
        c = s.c; Rw, Rs = rays(N, False), rays(N, True); s.acc[1].use(); s.acc[1].clear(0, 0, 0, 0); r = np.random.default_rng(9).random(4)
        s.t0 = t
        for i in range(N):
            s.si = i; j = [(hal(i+1, b)+x) % 1 for b, x in zip((5, 7, 11, 13), r)]; tt = t+(j[0]-.5)*.36/24; tt = min(tt, TS-1e-3) if t < TS else max(tt, TS); tt = min(tt, TD-1e-3) if t < TD else max(tt, TD); tt = min(tt, TB-1e-3) if t < TB else max(tt, TB); tt = min(tt, TC-1e-3) if t < TC else max(tt, TC); q = shot(tt); eye = q['eye'].copy(); eye[1] = eye[1] if abs(eye[1]) > .012 else (.012 if eye[1] >= 0 else -.012); fov = q['fov']; V = look2(eye, q['at'], q['up']); ra, an = math.sqrt((i+.5)/N)*q['ap'], 2.39996*i; fo = q['focus']; P = persp(fov, s.W/s.H, .02, 140.); lx, ly = ra*math.cos(an), ra*math.sin(an); k = 1/math.tan(fov/2); V[0, 3] -= lx; V[1, 3] -= ly; P[0, 2] = -lx/fo*k/(s.W/s.H)+(j[1]-.5)*2/s.W; P[1, 2] = -ly/fo*k+(j[2]-.5)*2/s.H; R = np.eye(4); R[0, 0] = R[1, 1] = math.cos(q['roll']); R[0, 1] = -math.sin(q['roll']); R[1, 0] = math.sin(q['roll']); VP = P@R@V; FL = np.diag([1., -1, 1, 1]); inB = eye[1] < 0
            if inB: VP = VP@FL; eye = eye*[1, -1, 1]
            A = s.act(tt)
            if t > 102.0 and s.act(t)['lock'] > 0 and int(os.environ.get('FPS', 24)) == 24: B_ = s.act(round(t*24)/24)['B']; A['B'] = (*A['B'][:3], B_[3]*s.act(t)['lock']+A['B'][3]*(1-s.act(t)['lock']), A['B'][4])
            VM = VP@FL; em = eye*[1, -1, 1]; px = 2*math.tan(fov/2)/s.H; mk = 1. if inB else (0. if t < TS else .30+.70*sm(TS, TS+2.6, t)); below = q['water']; S = {}
            for w_ in ({int(inB)} | ({1} if not inB and mk < 1 and below else set()) | ({0} if mk > 0 and below else set())): L, E = (Rs if w_ else Rw)[i]; g = s.things(w_, tt, A); S[w_] = (L, E, s.cast(w_, L, tt, A, g), g)
            if below:
                if not inB and mk < 1: s.world(s.rb, VM, em, tt, 1, A, *S[1])
                if mk > 0: cm = s.world(s.ra, VM, em, tt, 0, A, *S[0]); s.flakes(s.ra, cm, px, t)
            cm = s.world(s.main, VP, eye, tt, int(inB), A, *S[int(inB)])
            if below: s.main[1].use(); c.enable_only(mg.DEPTH_TEST); [(x[0].build_mipmaps(), setattr(x[0], 'filter', (mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR))) for x in (s.rb, s.ra)]; s.rb[0].use(0); s.ra[0].use(1); s.put(s.pwa, **{**cm, 'iVP': np.linalg.inv(VP).T}, RB=0, RA=1, mixk=float(mk), per=PER if t < TS else PES, rk=float(sm(92.0, 92.8, t)) if t < TS else 0., bt=(ZB, XB0, TB0, VB) if t < TS else (ZB, 2*XE-XB0, TB0, -VB)); s.vq['pwa'].render(vertices=3)
            if t > TS and not inB:
                if not hasattr(s, 'fill_'): s.fill_ = s.inst(s.petal, fill())
                s.main[1].use(); c.enable_only(mg.DEPTH_TEST); s.put(s.p[1], **{k_: v_ for k_, v_ in cm.items()}, SM=3, mat=30); s.fill_[0].render(instances=s.fill_[2])
            if t > TS and not inB: M = np.eye(4); M[:3, :3] = rot(.10, .7, .06)*.0165; M[:3, 3] = (.17+.080, .2365, HE[2]+.002); q_ = s.mesh(s.petal); s.main[1].use(); c.enable_only(mg.DEPTH_TEST); s.put(s.p[0], mat=11, M=M.T); q_[0].render(); [x.release() for x in q_]; M = np.eye(4); g = t-TS; M[:3, :3] = rot(.08*math.sin(t*1.9), 1.1+.10*g, .06*math.sin(t*2.3))*.034; M[:3, 3] = PET(t); q_ = s.mesh(s.petal); s.main[1].use(); c.enable_only(mg.DEPTH_TEST); s.put(s.p[0], mat=11, M=M.T); q_[0].render(); [x.release() for x in q_]
            s.main[1].use()
            if not inB: s.flakes(s.main, cm, px, t)
            s.bursts(cm, px, tt, inB); c.enable_only(mg.BLEND); c.blend_func = mg.ONE, mg.ONE; s.acc[1].use(); s.main[0].use(0); zhi.feed(s, s.pcp, VP, eye, fov, i, N, 1., cm, None, 2.6, int(inB)); s.vq['pcp'].render(vertices=3); c.enable_only(mg.NOTHING)
        a = np.frombuffer(s.acc[0].read(), 'f4').reshape(s.H, s.W, 4)[..., :3]; l4 = cv2.resize(a, (s.W//4, s.H//4), interpolation=cv2.INTER_AREA); l8 = cv2.resize(l4, (s.W//8, s.H//8), interpolation=cv2.INTER_AREA); p4 = lambda x, g: np.dstack([cv2.GaussianBlur(x, (0, 0), g), np.ones(x.shape[:2], 'f4')]).astype('f2').tobytes(); s.lo[0].write(p4(l4, s.H/260)); s.lo[1].write(p4(l8, s.H/130)); s.acc[0].build_mipmaps(); s.acc[0].filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; s.out.use(); s.acc[0].use(0); s.lo[0].use(1); s.lo[1].use(2); y = shot(t)['eye'][1]; s.put(s.pp, **sung(s, t), zhi=zhi.ON, cool=float(not (shot(t)['eye'][1] < 0)), S=0, B=1, B2=2, T=float(t), px=(1/s.W, 1/s.H), dunk=float(math.exp(-(y/.10)**2)*(94.8 < t < 98)), expo=float(shot(t)['expo'])); s.vq['pp'].render(vertices=3); return np.frombuffer(s.out.read(components=3, alignment=1), 'u1').reshape(s.H, s.W, 3)[::-1]
def PET(t): g = t-TS; return np.array([.50-.045*g, .004+.003*math.sin(t*2.1), -5.35-.015*g])
# t, eye, at, fov, focus point (None = at), lens radius. Below the water y is negative: that is the other season
P1 = [(89.0, (.90, 1.935, -7.60), (.60, 2.03, -8.40), .60, (.68, 1.95, -8.15), .0026), (91.35, (.80, 1.955, -7.74), (.61, 2.04, -8.40), .58, (.64, 2.0, -8.28), .0026), (91.62, (.72, 1.92, -7.05), (.56, 1.86, -8.2), .62, (.5, 1.8, -8.0), .006), (92.1, (.62, 1.95, -5.2), (.48, 1.60, -8.2), .62, (.42, 1.5, -8.0), .010), (93.0, (.05, 2.05, .6), (.35, 1.45, -8.5), .60, (.42, 1.4, -8.0), .018), (94.0, (-1.20, 1.36, 3.1), (.0, 1.12, -8.5), .56, (.3, .9, -8.0), .016), (94.9, (-1.60, .74, 1.0), (-.05, .74, -8.5), .58, (.3, .7, -8.0), .014), (95.6, (-1.25, .27, -1.3), (.05, .22, -8.5), .62, (.3, .6, -8.4), .010), (96.25, (-.78, .0, -2.9), (.20, -.40, -8.5), .62, (.3, -.6, -8.4), .008), (97.2, (-.50, -.40, -3.9), (.28, -.70, -8.5), .58, (.4, -.6, -8.4), .010), (98.0, (-.35, -.42, -4.3), (.32, -.72, -8.5), .56, (.4, -.6, -8.4), .010), (98.45, (.08, -.40, -5.85), (.40, -.40, -8.5), .46, (.42, -.35, -8.28), .005), (99.15, (.18, -.41, -5.95), (.42, -.45, -8.5), .46, (.42, -.40, -8.28), .005), (99.58, (.32, -.82, -6.95), (.42, -1.14, -8.0), .54, (.42, -1.22, -7.99), .004), (99.99, (.42, -1.262, -7.875), (.42, -1.20, -8.05), .60, (.42, -1.22, -7.99), .0012)]
P1b = [(99.98, (.50, -1.66, -8.27), (.55, -2.06, -8.47), .80, (.54, -1.88, -8.38), .0012), (100.45, (.44, -1.44, -8.13), (.42, -2.20, -8.54), 1.00, (.40, -1.90, -8.50), .0016), (101.35, (.46, -1.41, -8.10), (.40, -2.20, -8.55), 1.02, (.40, -1.90, -8.50), .0016), (101.50, (.52, -1.70, -8.29), (.57, -2.08, -8.48), .72, (.56, -1.88, -8.40), .0012)]
P1c = [(101.48, (.42, -1.255, -7.880), (.42, -1.20, -8.05), .60, (.42, -1.22, -7.99), .0012), (101.66, (.43, -1.32, -7.60), (.42, -1.27, -8.03), .60, (.42, -1.28, -7.95), .002), (101.98, (.47, -1.52, -6.45), (.42, -1.42, -8.0), .60, (.42, -1.45, -7.8), .003), (102.35, (.50, -1.70, -5.50), (.42, -1.50, -8.0), .60, (.42, -1.5, -7.75), .003), (102.65, (.49, -1.69, -5.47), (.42, -1.50, -8.0), .60, (.42, -1.5, -7.75), .003), (103.15, (.47, -1.67, -5.43), (.42, -1.49, -8.0), .60, (.42, -1.5, -7.75), .003), (103.45, (.47, -1.64, -5.30), (.41, -1.47, -8.0), .60, (.42, -1.5, -7.75), .004), (104.3, (.55, -.88, -3.35), (.20, -1.16, -8.3), .62, (.42, -1.2, -8.0), .010), (104.95, (.55, -.82, -3.05), (.16, -1.10, -8.4), .62, (.42, -1.2, -8.0), .010)]
P2 = [(104.85, (.55, .82, -3.05), (.16, 1.10, -8.4), .62, (.42, 1.2, -8.0), .010), (106.4, (.05, .40, -2.4), (.30, .78, -8.5), .62, (.42, 1.0, -8.0), .010), (107.8, (-.20, .20, -3.5), (.38, .42, -8.5), .56, (.35, .0, -5.4), .006), (109.0, (.02, .20, -4.35), (.36, .24, -8.5), .52, (.31, .0, -5.4), .006), (110.3, (.30, .98, -6.90), (.40, .235, -8.50), .44, (.40, .25, -8.48), .004), (111.5, (.24, 1.12, -6.95), (.40, .25, -8.52), .45, (.40, .25, -8.5), .004), (113.2, (-.30, 3.5, -5.6), (.10, .62, -8.9), .56, (.2, .5, -8.8), .014), (115.0, (-.62, 7.9, -8.2), (-.45, .4, -9.25), .58, (-.4, .5, -9.), .014), (117.4, (-.66, 10.1, -9.05), (-.62, .4, -9.20), .56, (-.6, .5, -9.), .012)]
def shot(t):
    P = P1 if t < TB else P1b if t < TC else P1c if t < TS else P2; g = lambda i: key(t, *[(k[0], k[i]) for k in P]); eye, at, fov, fp, ap = g(1), g(2), float(g(3)[0]), g(4), float(g(5)[0]); roll = math.pi*sm(95.35, 96.32, t)*(t < TS)+.022*math.sin(t*.7)*(1-sm(94.8, 95.3, t)); hh = math.exp(-max(t-TS, 0)*.35)*(t >= TS); a = .35 if t < TD else 1.; eye = eye+a*np.array([.014*math.sin(t*.83)+.006*math.sin(t*2.1), (.008*math.sin(t*1.13)+.05*hh*math.sin((t-TS)*3.4))*(abs(eye[1]) > .22), .012*math.sin(t*.61)])*(.3 if t < TD else 1.); kick = math.exp(-abs(t-TD)*5)*.045*(t > TD); at = at+np.array([.015*math.sin(t*.9)+kick*math.sin(t*61), .012*math.sin(t*1.2)+kick*math.cos(t*53), 0]); k, m = sm(112.2, 114.4, t), sm(113.4, 115.6, t); up = nz(np.array([-m*1.0-1e-7, 1-k, -k*(1-m)])); f = nz(at-eye); fo = max(float((fp-eye)@f), .06); return dict(eye=eye, at=at, fov=fov, roll=roll, up=up, focus=fo, ap=ap, water=not (t < 91.55 or 99.75 < t < 101.6), expo=(1.02 if eye[1] > 0 else 1.0)*(.80+.20*sm(TD-.1, TD+.8, t))*(1+(.42 if TB <= t < TC else .25*sm(99.5, 99.98, t)*(1-sm(TC, TC+.6, t))))*(.58+.42*sm(TS, TS+.7, t) if t >= TS else 1-.62*sm(104.30, 104.80, t)))
if __name__ == '__main__':
    a = sys.argv[1:]; t0 = time.time()
    if a[0].endswith('.jpg'):
        V = [float(x) for x in a[1:]]; N = 32
        if V[-1] < 80: N = int(V.pop())
        W, H = int(V[-2]), int(V[-1]); g = Hero(W, H); print('built', round(time.time()-t0, 1), flush=True)
        for i, t in enumerate(V[:-2]): t1 = time.time(); im = g.frame(t, N); cv2.imwrite(a[0].replace('.jpg', f'{i}.jpg'), im[..., ::-1], [1, 94]); print(t, round(time.time()-t1, 2), flush=True)
    else:
        import subprocess; T0, T1, W, H, N = float(a[1]), float(a[2]), int(a[3]), int(a[4]), int(a[5]); g = Hero(W, H); FPS = int(os.environ.get('FPS', 24)); n0, n1 = round(T0*FPS), round(T1*FPS); t0 = time.time(); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *(['-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-maxrate', '45M' if W >= 1920 else '24M', '-bufsize', '60M', '-spatial-aq', '1', '-g', '48'] if W >= 1280 else ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12']), '-pix_fmt', 'yuv420p', a[0]], stdin=subprocess.PIPE)
        for i in range(n0, n1): p.stdin.write(g.frame(i/FPS, N).tobytes()); (i % 12 == 0) and print(i-n0, n1-n0, round(time.time()-t0, 1), flush=True)
        p.stdin.close(); p.wait(); print('done', flush=True)
