"""corrections, section c (93.35 - 143.2).  Two set pieces: s16 (him, upside down, in every standing drop) and s18b -> s19 (through the drop into the avenue)."""
import numpy as np, meshes as m, layers
from math import *
from lib import *
FIX, SCENE = {}, {}
RED = (1., .17, .13, .7)
_base = base
def base(t, eye, tgt, hand=0., **k): S = _base(t, eye, tgt, **k); S['eye'] = np.asarray(eye, float)+shake(t)*hand; return S      # the camera stands still unless something hits it
def sh(): import shots; return shots
def ang(a, b, k): return a+(b-a)*k
def nrm(v): v = np.asarray(v, float); return v/(np.linalg.norm(v)+1e-9)
def at(tm, f):
    """draw a body as it was at another moment (the rain and the breath stand still together)"""
    o = NOW[0]; NOW[0] = tm
    try: return f()
    finally: NOW[0] = o
# ================= real water drops: two refractions through a ball, the world upside down inside
LENS = '''#version 430
in vec2 uv;out vec4 o;uniform sampler2D env,bg;uniform vec2 RES,CTR,ROT;uniform vec4 DP,EV;uniform vec3 TN,GL;uniform float SP,OFF;
float prof(float y){float a=sqrt(max(1.-y*y,0.));if(DP.y<=0.||y<.35)return a;float u=clamp((y-.35)/(.65+.72*DP.y),0.,1.),v=u*u,w=v*u,b=(2.*w-3.*v+1.)*.937+(w-2.*v+u)*1.37*-.374+(3.*v-2.*w)*mix(.015,.17,smoothstep(.97,1.,DP.y))+(w-v)*1.37*-.12;return mix(a,b,DP.y);}
void main(){vec2 q=(gl_FragCoord.xy-CTR)/DP.x;q.y*=DP.z;q*=vec2(1./sqrt(SP),SP);float top=mix(1.,1.72,DP.y);if(q.y<-1.02||q.y>top)discard;float sf=max(DP.w/DP.x,1.2/DP.x),w=prof(clamp(q.y,-.9999,top)),r=abs(q.x)/max(w,1e-3);
 float edge=DP.y>0.?(w-abs(q.x))/max(w,.2):1.-length(q);float al=smoothstep(0.,min(sf*1.4,.45),edge)*(DP.y>0.?1.-smoothstep(top-.20*DP.y,top,q.y):1.);if(al<=0.)discard;float c=clamp(q.x/max(w,1e-3),-.999,.999),dw=clamp((prof(q.y+.01)-prof(q.y-.01))/.02,-9.,9.);vec3 n=normalize(vec3(c,-dw,sqrt(1.-c*c)));if(DP.y<=0.)n=vec3(q,sqrt(max(1.-dot(q,q),1e-3)));n=normalize(n);n.y*=DP.z;
 vec3 d0=vec3(0,0,-1),d1=refract(d0,n,.75),p2=normalize(n+d1*2.*abs(dot(d1,n))),d2=refract(d1,-p2,1.333);if(dot(d2,d2)<.1)d2=reflect(d1,-p2);vec2 d=vec2(ROT.x*d2.x-ROT.y*d2.y,ROT.y*d2.x+ROT.x*d2.y)/max(-d2.z,.12);
 vec2 e=.5+.5*EV.x*vec2(d.x/EV.y,d.y);e=mix(e,uv,EV.w);vec2 b=smoothstep(vec2(-.10),vec2(.03),e)*smoothstep(vec2(1.10),vec2(.97),e);float lod=max(log2(RES.y*.8/(2.*DP.x)),0.)*(1.-EV.w)+OFF;vec3 C=textureLod(env,clamp(e,.002,.998),lod).rgb*EV.z*mix(.05,1.,b.x*b.y);
 float k=1.-EV.w,rr=length(vec2(n.x,n.y));C*=1.-.55*k*pow(rr,7.);C*=TN;float F=.02+.98*pow(1.-n.z,5.);C+=k*F*(textureLod(bg,clamp(uv+n.xy*.22,.01,.99),5.).rgb*1.6+GL*.10);
 vec3 rf=reflect(d0,n);C+=k*GL*(3.*smoothstep(.992,.998,dot(rf,normalize(vec3(-.55,.62,.56))))+.9*smoothstep(.90,1.,dot(d2,normalize(vec3(.30,-.52,-.8))))*smoothstep(.45,.8,rr));o=vec4(C,al);}'''
DOF = '''#version 430
in vec2 uv;out vec4 o;uniform sampler2D bg,gz;uniform vec2 RES;uniform vec3 CO;
float coc(float z){return min(abs(1./max(z,.05)-1./CO.x)*CO.y,CO.z);}
void main(){float z=texture(gz,uv).x,R=coc(z);vec3 c=vec3(0);float W=0.;float an=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.283;if(R<1.)discard;float l=max(log2(R/5.),0.);
 for(int i=0;i<40;i++){float a=float(i)*2.39996+an,q=sqrt((float(i)+.5)/40.)*R;vec2 u=uv+vec2(cos(a),sin(a))*q/RES;float zs=texture(gz,u).x,g=zs<z*.6?smoothstep(q*.6,q,coc(zs)+.5):1.;c+=textureLod(bg,u,l).rgb*g;W+=g;}
 o=vec4(c/max(W,1e-3),1);}'''
def keep(e, key, w, h):
    D_ = e.__dict__.setdefault('_c', {})
    if (key, w, h) not in D_: t = e.c.texture((w, h), 4, dtype='f2'); t.repeat_x = t.repeat_y = False; D_[(key, w, h)] = (t, e.c.framebuffer([t]))
    return D_[(key, w, h)]
def copy(e, src, dst):
    import moderngl as G
    t, f = dst; cp = e.full('copy', '#version 430\nin vec2 uv;out vec4 o;uniform sampler2D t;void main(){o=texture(t,uv);}'); f.use(); e.bind(cp, t=src); e.quad(cp).render(G.TRIANGLES, 3); t.build_mipmaps(); t.filter = (G.LINEAR_MIPMAP_LINEAR, G.LINEAR); return t
def world(e, S):
    """render another view first and keep it: this is what stands upside down in the drops"""
    o = getattr(e, '_ly', None); e._ly = None                 # no lyrics inside the drops
    try: e.frame(S)
    finally: e._ly = o
    return copy(e, e.view['main']['hd'], keep(e, 'env', e.W, e.H))
def lens(e, S, env, drops, fov2, gain=1., dof=None, rot=0., ident=0., tint=(1, 1, 1), glint=(.6, .75, 1.), soft=1., blur=0.):
    """drops: (centre, radius, neck, squash, [tint]); drawn after everything else, far ones first"""
    import moderngl as G
    first = S.get('extra')
    def f(s, v, u, maps, dv):
        if first: first(s, v, u, maps, dv)
        if dv != 1: return
        c = s.c; hf = v['hf']; bgt = keep(s, 'bg', v['w']//2, v['h']//2); c.disable(G.BLEND); bg = copy(s, v['hd'], bgt); fp = float(u['CAM'][0]); foc, apr = float(u['CAM'][1]), float(u['CAM'][2]); VP = np.asarray(u['VP']).T; RES = u['RES']
        hf.use()
        if dof: p = s.full('cdof', DOF); s.uni(p, RES=RES, CO=(foc, dof[0]*fp, dof[1]*v['h']/1080)); s.bind(p, bg=bg, gz=v['gz']); s.quad(p).render(G.TRIANGLES, 3); bg = copy(s, v['hd'], bgt); hf.use()
        c.enable(G.BLEND); c.blend_func = G.SRC_ALPHA, G.ONE_MINUS_SRC_ALPHA; p = s.full('clens', LENS); L = []
        for D, R, neck, sq, *tn in drops:
            q = VP@np.r_[D, 1.]; z = float(q[3])
            if z < .004: continue
            L.append((z, (q[0]/z*.5+.5)*RES[0], (q[1]/z*.5+.5)*RES[1], R*fp/z, neck, sq, tn[0] if tn else tint))
        for z, x, y, rp, neck, sq, tn in sorted(L, key=lambda a: -a[0]):
            if rp < 1.2 or x < -2*rp or x > RES[0]+2*rp or y < -3*rp or y > RES[1]+3*rp: continue
            co = abs(1/z-1/foc)*apr*fp*soft; a = radians(rot); a0, b0 = max(int(x-rp*1.4-4-co), 0), max(int(y-rp*2.-4-co), 0); hf.scissor = (a0, b0, max(min(int(x+rp*1.4+4+co), v['w'])-a0, 1), max(min(int(y+rp*2.+4+co), v['h'])-b0, 1))
            s.uni(p, RES=RES, CTR=(float(x), float(y)), ROT=(cos(a), sin(a)), DP=(float(rp+co*.5), float(neck), 1., float(co*1.6)), EV=(1/tan(radians(fov2)/2), s.W/s.H, float(gain), float(ident)), TN=tuple(map(float, tn)), GL=tuple(map(float, glint)), SP=float(sq), OFF=float(blur+max(log2(max(co, 1)/max(rp, 1)*8+1), 0))); s.bind(p, env=env if env is not None else bg, bg=bg); s.quad(p).render(G.TRIANGLES, 3)
        hf.scissor = None; c.blend_func = G.ONE, G.ONE
    S['extra'] = f; return S
# ================= him on the rope: a pendulum that can be struck
TOP = np.array([0, 13., 4.2])
def hung(hu, tm, sway=(0., 0.), legs=(0., 0.), yaw=0., look=0.):
    """bones, matrix, rope matrix. sway: the whole rope (deg, about x and z); legs: how far hips, knees and feet trail behind"""
    def f():
        R = hu.rest()
        for s, x in LR: bound(hu, R, s, x); limb(hu, R, s, x, None, None, None, (.05, -1, .05+.05*x), (.0, -1, -.14-.07*x), 48)
        for j, a in (('LowerBack', 2), ('Spine', 4), ('Spine1', 7), ('Neck', 24-look*18), ('Neck1', 38-look*32), ('Head', 47-look*44)): R[hu.J[j]] = hu.rot((1, 0, .12), a)
        for j, l, a, k in (('Hips', .18, 1.0, .45), ('LowerBack', .12, .7, .25), ('LeftUpLeg', .42, 2.4, .9), ('RightUpLeg', .50, 2.2, .8), ('LeftLeg', .75, 3.8, 1.35), ('RightLeg', .85, 3.4, 1.2), ('LeftFoot', 1.0, 4.5, 1.6), ('RightFoot', 1.1, 4.2, 1.5), ('LeftToeBase', 1.05, 4.8, 1.6), ('RightToeBase', 1.15, 4.5, 1.5), ('Neck', .3, 1., -.5), ('Neck1', .4, 1.5, -.8), ('Head', .5, 2., -1.1)): R[hu.J[j]] = hu.rot((1, 0, 0), a*sin((tm-l)*1.31+.6)+k*legs[0])@hu.rot((0, 0, 1), a*.8*sin((tm-l)*.8)+k*legs[1])@R[hu.J[j]]
        alive(hu, R, .5+.5*look, .35+.8*look, .25); B = hu.bones(R, [0, 1, 0], lid=18-28*look, finger=RELAX); return B, (hu.joint(B, 'wrist.L')+hu.joint(B, 'wrist.R'))/2
    B, w = at(tm, f); A = m.M(TOP, 0, 1, rx=radians(sway[0]), rz=radians(sway[1]+2.0*sin(tm*.8)*.5)); return B, A@m.M((0, -3., 0), .82+.34*sin(tm*.62-.4)+yaw)@m.M(-w), A@m.M(s=(1, 3., 1))
def tow(rope): return [('tower', m.M(), 8, -1, ()), ('rope', rope.astype(np.float32), 8, -1, ())]
def bodyc(M): return (M@np.array([0, 1.0, 0, 1]))[:3]
# ================= s15: the dry shape on the water, then up the line of the drop to him
def shape15(hu):
    """what is seen of him first: arms up, head sunk, legs a little apart, as clear as a paper cut"""
    R = hu.rest()
    for s, x in LR: limb(hu, R, s, x, (.42, 1, .0), (-.10, 1, .0), (-.3, 1, 0), (.20, -1, 0), (.10, -1, 0), 40)
    R[hu.J['Head']] = hu.rot((0, 0, 1), 16); R[hu.J['Neck1']] = hu.rot((0, 0, 1), 9); B = hu.bones(R, [0, 1, 0]); return B, (hu.joint(B, 'wrist.L')+hu.joint(B, 'wrist.R'))/2
POND = '''
in vec2 uv;out vec4 o;uniform sampler2D gn,gp;uniform float KA,FLIP;
void main(){vec4 g=texture(gn,uv);if(int(g.w+.5)!=1){o=vec4(0);return;}vec3 p=texture(gp,uv).xyz;float dr=0.;for(int i=0;i<9;i++)dr+=dry(p+vec3(float(i%3-1)*.012,.02,float(i/3-1)*.012),.3);dr=smoothstep(.25,.75,dr/9.);
 vec2 x=p.xz+.02*vec2(vn(p*3.+T*.5)-.5,vn(p.zyx*3.-T*.4)-.5);float cr=0.,sh=0.;vec2 ld=normalize(vec2(.35,-.94));for(int L=0;L<3;L++){float cs=L==0?.55:L==1?.92:1.5;vec2 q=x/cs+float(L)*17.3;ivec2 b=ivec2(floor(q));for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){ivec2 c=b+ivec2(i,j);uint id=uint(c.x*7919+c.y*104729+L*131);vec4 r=rnd(id,uint(L)+3u);float per=1.1+.8*r.z,ph=TAU/per+r.w*9.,k=floor(ph),a=(ph-k)*per;vec4 e=rnd(id,uint(int(k)+1000));vec2 m=(vec2(c)+e.xy-float(L)*17.3)*cs;vec2 d=x-m;float l=length(d);if(l>cs)continue;if(dry(vec3(m.x,.02,m.y),.3)>.5)continue;
  float w=.007+.011*a,A=exp(-a*2.7)*smoothstep(cs,cs*.7,l)*(.10+1.5*e.z*e.z)*(.35+1.3*vn(vec3(x*5.,a*2.+e.w*9.)));float s=0.;for(int n=0;n<3;n++){float R=a*(.52-.11*float(n)),u=(l-R)/w;s+=exp(-u*u)*(1.-.33*float(n));}float f=.30+.95*pow(abs(dot(d/max(l,1e-3),ld)),1.6);cr+=A*s*f;sh+=A*exp(-l*l/(.02+a*a*.2))*.35;}}
 float v=length(p.xz-vec2(0.,5.6));float sw=.75+.5*vn(vec3(x*.55,T*.25));vec3 c=vec3(.42,.62,1.)*(.060*sw*sw+.05*sh)*exp(-v*v*.030)+vec3(.80,.92,1.)*cr*.80*exp(-v*v*.016);o=vec4(c*(1.-dr)*KA,0);}'''
def pond(K):
    def f(s, v, u, maps, dv):
        if dv != 1 or K <= .003: return
        import engine, moderngl; p = s.full('pond', '#version 430\n'+engine.COMMON+POND); v['hf'].use(); s.uni(p, **u); s.uni(p, KA=float(K)); s.bind(p, gn=v['gn'], gp=v['gp'], **maps); s.quad(p).render(moderngl.TRIANGLES, 3)
    return f
def s15(S, e, hu, t):
    q = sh(); B, W, rp = hung(hu, t); c = bodyc(W); ft = (W@np.array([0, .03, .1, 1]))[:3]; hp, w2 = shape15(hu); YW = LIE(.0, 9.7, 4.35+1.22*w2[1], .0, 1.22)
    eye = spline(t, (93.35, (.30, 7.5, 6.1)), (94.9, (.22, 6.5, 6.2)), (96.1, (.9, 5.7, 7.8)), (97.0, (1.5, 6.1, 8.6)), (97.68, (1.7, 6.4, 8.7))); k = sm(94.75, 96.75, t); g = c+[0, .25, 0]-eye; p1 = atan2(g[1], hypot(g[0], g[2])); p = ang(radians(-83), p1, k); yw = ang(-.03, atan2(g[0], -g[2]), sm(94.9, 96.4, t)); f = np.array([sin(yw)*cos(p), sin(p), -cos(yw)*cos(p)])
    sw = sm(96.25, 97.28, t); L = dict(type='spot', pos=np.array([-7., .8, 13.]), dir=c-np.array([-7, .8, 13.])+[7*(1-sw), -8.5*(1-sw), 0], ang=7.5, col=(.86, .93, 1.), pow=150*sm(95.9, 96.3, t), shadow=1); on = sm(97.14, 97.3, t)
    P = [np.zeros(10)]; X = np.array([.0, 0, 5.75]); rg = []
    for a0, x, h in ((93.75, X, 6.2), (94.75, X, 6.0), (96.35, ft, None)):
        T = sqrt(2*(h or ft[1])/9.8); a = t-a0
        if 0 <= a < T: y = (h or ft[1])-4.9*a*a; P.append(np.r_[x[0], y, x[2], x[0], y+min(9.8*a/48+.02, .3), x[2], .013 if h else .010, 2.6, .10, .06])
        elif T <= a < T+1.4 and h:
            b = a-T; rg.append((x[0], x[2], b, 2.2)); th = np.linspace(0, 2*pi, 90, endpoint=False); r = .05+.42*b**.7; z = np.random.default_rng(int(a0)).random((90, 2)); rr = r*(.55+.5*z[:, 0]); i = .55*exp(-b*2.2); P += [np.r_[x[0]+u*cos(h_), .012, x[2]+u*sin(h_), x[0]+u*cos(h_), .013, x[2]+u*sin(h_), .006, i*2., i*.10, i*.06] for u, h_ in zip(rr, th)]
    S = base(t, eye, eye+f*5, fov=float(key(t, (94.9, 46.), (97.1, 40.))), focus=float(ang(6., np.linalg.norm(eye-c), k)), apr=.004, rdir=(0, -1, 0), ra=((0, 0, 0), 30.), rb=((0, 0, 5.4), 7.1) if t < 95.86 else ((0, 9, 4.2), 1.9), lights=[L, moon((.20, -.36, .9), .085)], inst=q.TREE()+tow(rp)+[('you', W, 4, 0, ()), ('you', YW, 0, 1, ())], poses=[B, hp], drops=rain(eye, eye+f*5, ((0, 10, 0), (22, 10, 22)), nn=int(ang(90000, 260000, sm(95, 96, t))), nf=int(ang(500000, 1700000, sm(95, 96, t)))), splash=((900000, .0034, .34, 1.7), (int(60000*(1-sm(95.15, 95.85, t))), .0030, .34, 1.0) if t < 95.86 else (500000, .0012, .26, 1.)), ripple=(float(ang(.4, 2., sm(95.1, 95.9, t))), .5, 0, 0), hide=(0,), noshadow=(0,), tint={**TINT, 0: (0, 0, 0, 0), 4: RED}, rings=rg, pts=[(np.array(P).reshape(-1, 10), 0)], spec=(.014, 2.*sm(95.2, 96., t), .3), gain=60, phase=(float(ang(1.5, .18, sm(94.9, 95.9, t))), 5., 7.))
    S['extra'] = pond(1.55*(1-sm(95.2, 96.0, t))); S['splash'] = ((int(900000*sm(95.2, 95.9, t)), .0034, .34, 1.7), S['splash'][1]); S['beads'] = {**BEAD, 4: (200000, .0013, 1.0+.9*on, .25)}; S['expo'] = float(key(t, (93.35, .27), (94.5, .60), (94.9, .60), (95.9, .72))); return S
# ================= s16: the rain stands still; he hangs upside down in every drop of it
T0 = 97.68
def crowd16(hu, n0):
    """the people under the tower who take pictures of him"""
    r = np.random.default_rng(12); q = []; I = []
    for i in range(7):
        R, h, _ = hu.walk(i*.9, .97, .5); z = (1., .8, 1.15, .7)[i % 4]
        for s, x in LR: limb(hu, R, s, x, (.30, -.10-.1*(i % 3), .75*z), (-.45, .85, .45+.1*(i % 2)), (-.4, .6, .6))
        for j in ('Neck', 'Neck1', 'Head'): R[hu.J[j]] = hu.rot((1, 0, 0), -26+3*(i % 3))@R[hu.J[j]]
        at(T0, lambda: alive(hu, R, 1.5, 1., 1., i*1.3)); q.append(hu.bones(R, [0, h-.05, 0]))
    for i in range(34): u, v = 7.0+1.5*(i//7)+r.uniform(-.4, .4), (i % 7-3)*1.45+r.uniform(-.5, .5); x, z = -.80*u+.60*v, 4.2-.60*u-.80*v; I.append(('they%d' % (1+i % 2), m.M((x, 0, z), atan2(-x, 4.2-z)+r.uniform(-.25, .25), r.uniform(.94, 1.05)), 5, n0+i % 7, (0, 0, 0, i*.6 % 1)))
    return q, I
def s16cam(c, t):
    u = min(max((t-T0)/1.62, 0), 1); k = .985*(u**1.5*(2.5-1.5*u) if u < 1 else 1.)+.015*max(t-T0, 0)/2.32; a = 1.12-.30*k; q = 2.6+1.95*k; h = 1.70+1.95*k; return c+[0, .12, 0]+np.array([sin(a)*q, h, cos(a)*q])
def bigdrops(c, t):
    """a few heavy drops hung along the way the camera draws back; the last one stops in front of the lens"""
    o = []; E1 = s16cam(c, 99.62)
    for i, (tt, dx, dy, d, R) in enumerate(((98.55, .30, .10, .62, .034), (98.75, -.34, -.10, .60, .044), (99.0, .27, -.16, .52, .022), (99.1, -.24, .19, .50, .024), (99.3, .36, .13, .46, .026), (98.3, -.44, .20, .80, .034), (98.15, .46, -.20, .90, .040), (99.35, -.36, -.05, .50, .013))):
        E = s16cam(c, tt); f = nrm(c+[0, .1, 0]-E); s = nrm(np.cross(f, [0, 1, 0])); o.append((E+f*d+s*dx*d*1.6+np.cross(s, f)*dy*d*1.6, R, 0., 1.+.05*sin(i*3)))
    f = nrm(c+[0, .1, 0]-E1); o.append((E1+f*.25, .042, 0., 1.)); return o
def s16(S, e, hu, t):
    q = sh(); B, W, rp = hung(hu, T0); c = bodyc(W); ft = (W@np.array([0, .0, .06, 1]))[:3]; tau, r = clock(t, (T0-.2, 1), (T0+.06, .0), (T0+9, 0.)); eye = s16cam(c, t); tgt = c+[0, .1-.25*sm(97.7, 98.3, t)+.25*sm(98.5, 99.2, t), 0]; Q, I = crowd16(hu, 1)
    a = max(t-T0-.04, 0); y = ft[1]-.03-.55*a**1.8; fl = 0.; P = []; pf = (-6., 1.62, 0.)
    for j, tb in enumerate((98.73, 99.62)):
        if t >= tb: fl = exp(-(t-tb)*9.); X = [I[i][1][:3, 3] for i in ((3, 9, 18) if j == 0 else (10, 4, 16))]; P += [np.r_[x+[.12, 1.66, 0], x+[.12, 1.661, 0], .055, np.array([1., 1., 1.])*30*exp(-max(t-tb-.03*n, 0)*11)*(t >= tb+.03*n)] for n, x in enumerate(X)]; pf = X[0]+[.2, 1.7, 0]
    rk = sm(99.02, 99.34, t); D_ = bigdrops(c, t); foc = float(exp(ang(log(np.linalg.norm(eye-c)), log(max(np.linalg.norm(eye-D_[-1][0]), .2)), rk))); bk = nrm(eye-c)
    L = [dict(type='point', pos=tuple(pf), col=(.95, .97, 1.), pow=13*fl, soft=2., shadow=1, near=.4), dict(type='spot', pos=(-7, .8, 13.), dir=c-np.array([-7, .8, 13.]), ang=9, col=(.86, .93, 1.), pow=36, shadow=1), moon((bk[0]*.8, -.30, bk[2]*.8), .055), dict(type='point', pos=(-11.6, 3.6, -4.4), col=(.70, .82, 1.), pow=17., soft=4.), dict(type='point', pos=(ft[0], y, ft[2]), col=(1., .10, .06), pow=.10, soft=.01), dict(type='point', pos=c+bk*1.6+[0, .7, .3], col=(1., .93, .88), pow=.34, soft=.5)]
    k = dict(tau=tau, dtau=max(r, 0)/48+1e-5, ra=((-3, 0, 3), 24.), rb=((0, 8.6, 4.2), 1.9), lights=L, inst=q.TREE()+tow(rp)+I+[('you', W, 4, 0, ())], poses=[B]+Q, pts=[(np.array(P).reshape(-1, 10), 0)] if P else [], gain=30, tint={**TINT, 4: RED, 5: (1, 1, 1, 1.)}, spec=(.014, .08, .3), splash=((0, 0, 1, 1), (160000, .0012, .25, .5*r)), beads={**BEAD, 4: (200000, .0013, 1.3, .0), 5: (30000, .0045, 2.6, .0)})
    dr = [(c, (6, 5, 6), 260000, .0028, 8.5), ((-3, 8, 3), (16, 9, 16), 1100000, .0034, 8.5)]; red = (np.array((ft[0], y, ft[2])), .024, 0., 1.02, (3.4, .22, .14))
    env = world(e, base(t, eye, c+[0, .10, 0], fov=float(ang(48, 36, rk)), focus=4., apr=.0, drops=[(c, (6, 5, 6), 160000, .0024, 8.5), ((-3, 8, 3), (16, 9, 16), 300000, .0034, 8.5)], **{**k, 'beads': {**BEAD, 4: (200000, .0016, 2.0, .0)}})) if t > 97.9 else None
    S = base(t, eye, tgt, fov=44, focus=foc, apr=float(ang(.010, .0045, rk)), nearfade=.35, drops=dr, **k); return lens(e, S, env, [red]+(D_ if env is not None else []), float(ang(66, 70, rk)), 1.6, dof=(.0045, 26) if rk > .02 else None, glint=(1.3, 1.5, 1.8), soft=.30)
# ================= s17: they aim, they shoot, they light him up; the blow throws him back and he swings
ARW = '''uniform vec3 AT;uniform float AK,AF,AR,AV,AS,AO;uniform vec3 AD;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){vec3 g=p;float L0=length(p-AT);c*=1.-smoothstep(6.2,7.6,L0)*AK;c*=mix(1.,step(r.y,.22),AS)*AO;rad*=1.+.9*AS;
 if(AR>0.){vec3 z=normalize(AD),x=normalize(cross(z,vec3(0,1,0))),y=cross(x,z);vec3 l=p-AT;vec3 k=vec3(dot(l,x),dot(l,y),dot(l,z));vec3 cs=vec3(.62,.62,1.7);k=(floor(k/cs)+.5)*cs;g=AT+x*k.x+y*k.y+z*k.z;c*=step(k.z,-.5);}
 vec3 d=AT-g;float L=length(d);d/=L;d=normalize(mix(d,normalize(AD),AR*.9));float f=AF*(.8+.4*r.x*(1.-AR));vec3 q=g+d*f;float rem=dot(AT-q,d);float lat=length(AT-q-d*rem);if(AF>0.&&rem<.3&&lat<1.3){c=vec3(0);return;}c*=mix(1.,smoothstep(.6,4.6,rem),step(.0001,AK));p=q;s=mix(s,d*(.06+.30*AK+AV*DTAU),AK);c=mix(c,c*vec3(.86,.97,1.)*1.2,AK);c*=smoothstep(2.5,4.5,length(p-cam));}'''
RINGS = [(.36, 34), (.60, 58), (.86, 84), (1.14, 112), (1.44, 142), (1.78, 176)]                   # plain rain, no heads and no glow: only the direction is wrong
def halo(S, t, a, b, fire, aim, C, X, Y, s, n, v=30.):
    r = np.random.default_rng(3); Q = np.concatenate([np.c_[np.cos(x), np.sin(x)]*rr for rr, k in RINGS for x in [np.linspace(0, 2*pi, k, endpoint=False)+r.normal(0, 1.1/k, k)]]); Q = Q*(1+r.normal(0, .020, (len(Q), 1))); J = r.normal(0, 1, (len(Q), 3)); d0 = r.random(len(Q))*.35; T = C+(Q[:, :1]*X+Q[:, 1:]*Y)*s; k = np.clip((t-a-d0)/(b-a-.35), 0, 1)[:, None]; k = k*k*(3-2*k)
    if t <= a-1.0: return
    P0 = T+J*[1.5, 1.9, 1.5]+[0, .5, 0]; P = P0+(T-P0)*k; d = aim-P; L = np.linalg.norm(d, axis=1, keepdims=True); d /= L; tn = np.clip((k-.05)/.6, 0, 1); tn = tn*tn*(3-2*tn); d = d*tn+np.array([.05, -1., .03])*(1-tn); d /= np.linalg.norm(d, axis=1, keepdims=True); dl = r.random((len(Q), 1))*.05; f = np.clip(t-fire-dl, 0, 9)*v-.10*sm(fire-.35, fire-.02, t)*(t < fire); ok = L[:, 0] > f[:, 0]+.12; P = P+d*np.minimum(f, L); l = (.05+.20*tn)*(.7+.6*r.random((len(Q), 1)))+.50*np.clip(f/3., 0, 1)*(t > fire); br = .45+.55*r.random((len(Q), 1)); P, d, l, k, br = P[ok], d[ok], l[ok], k[ok], br[ok]; c = np.array([.74, .87, 1.])*br*float(sm(a-1.0, a, t))
    if len(P): S['pts'] = list(S.get('pts', ()))+[(np.concatenate([np.c_[P-d*l*b, P-d*l*a_, np.full(len(P), .0030), c*w] for a_, b, w in ((0., .34, .30), (.30, .68, .21), (.64, 1., .11))]), 0)]
def nimbus(S, t, C, X, Y, n):
    """one ring of plain rain behind his bowed head. The streaks point outwards, like the rays round a saint; one beat later every one of them turns on the spot and points at him"""
    a, b, fl, fire = 102.45, 103.30, 103.66, 104.10; N = 108; r = np.random.default_rng(3); z = r.random((N, 6)); g = r.normal(0, 1, (N, 3))
    if t < a-.9: return
    th = np.arange(N)*2*pi/N; u = np.cos(th)[:, None]*X+np.sin(th)[:, None]*Y; w = -np.sin(th)[:, None]*X+np.cos(th)[:, None]*Y; k = np.clip((t-a-.30*z[:, 0])/(b-a-.30), 0, 1)[:, None]; k = k*k*(3-2*k); long_ = (np.arange(N) % 2 == 0)[:, None]; R0 = .60+.012*(z[:, 1:2]-.5); L = np.where(long_, .30, .17)*(.94+.12*z[:, 2:3])
    q = np.clip((t-fl-.05*z[:, 3])/.20, 0, 1)[:, None]; q = q*q*(3-2*q); an = pi*q; d = u*np.cos(an)+w*np.sin(an); d = d*k+np.array([.05, -1., .03])*(1-k); d /= np.linalg.norm(d, axis=1, keepdims=True); L = (.05+(L-.05)*k)
    T = C-n*.30+u*(R0+.5*L); P0 = T+g*[1.5, 1.7, 1.2]+[0, .5, 0]; M = P0+(T-P0)*k; back = .07*sm(103.90, 104.06, t)*(t < fire); f = max(t-fire, 0)*16.; M = M-d*back+d*f; ok = f < .62; i = (.50+.35*z[:, 4:5])*float(sm(a-.9, a, t))*(1+.35*q); c = np.array([.78, .89, 1.])*i; L = L+min(f, .35)
    if ok: S['pts'] = list(S.get('pts', ()))+[(np.concatenate([np.c_[M+d*L*(p0-.5), M+d*L*(p1-.5), np.full(N, .0032), c*w_] for p0, p1, w_ in ((.62, 1., .36), (.30, .62, .24), (0., .30, .12))]), 0)]
def struck(t):
    """the two volleys: first a jolt, then a long swing. -> rope angles, trailing legs"""
    sx = sz = lx = lz = tw = 0.
    for t0, a in ((101.84, .55), (104.17, 1.)):
        u = t-t0
        if u > 0: g = 1-exp(-u*22); sx += -a*12.5*exp(-u*.42)*sin(u*2.05)*g; sz += a*7.5*exp(-u*.45)*sin(u*1.9)*g; w = max(u-.13, 0); lx += a*(24*exp(-u*3.4)*sin(min(u*9., 9.))*g+13*exp(-w*.6)*sin(w*2.05+.9)*(1-exp(-w*5))); lz += a*(17*exp(-u*2.8)*sin(min(u*8., 9.))*g+8*exp(-w*.6)*sin(w*1.9+.8)*(1-exp(-w*5))); tw += a*.62*exp(-u*.5)*sin(u*1.35)
    return (sx, sz), (lx, lz), tw
def s17(S, e, hu, t):
    q = sh(); sw, lg, tw = struck(t); B, W, rp = hung(hu, T0+max(t-101.84, 0)*.6, sw, lg, tw); c = bodyc(W); c0 = bodyc(hung(hu, T0)[1]); ht = c0+[0, .30, 0]; eye = spline(t, (100., (3.3, 9.0, 8.6)), (102.5, (4.1, 9.0, 9.2)), (104.1, (3.4, 9.1, 9.0)), (107.68, (1.5, 9.35, 7.4))); n = nrm(eye-ht); X = nrm(np.cross([0, 1, 0], n)); Y = np.cross(n, X)
    ak = sm(100.24, 101.0, t); f1 = 26*max(t-101.6, 0); f2 = 30*max(t-104.1, 0); second = t > 102.45; h = exp(-max(t-101.85, 0)*2.6)*sm(101.72, 101.86, t)*(t < 102.6)*.55+exp(-max(t-104.36, 0)*4.2)*sm(104.12, 104.24, t); hs = exp(-max(t-104.2, 0)*5)*(t > 104.12)
    D = -nrm(n*.8+X*-.55+[0, -.12, 0]); L = [dict(type='spot', pos=(-7, .8, 13.), dir=c-np.array([-7, .8, 13.]), ang=9, col=(.86, .93, 1.), pow=210, shadow=1), dict(type='point', pos=c+n*1.35+[0, .55, 0], col=(1., .88, .84), pow=.22+1.3*h, soft=1.1), moon((-.5, -.3, .8), .07)]
    S = base(t, eye, c0+(c-c0)*.35+[0, .02, 0], tau=T0, dtau=1/48, fov=44, focus=float(np.linalg.norm(eye-c)), apr=.005, ra=((0, 0, 0), 30.), rb=((0, 8.6, 4.2), 2.2), lights=L, inst=q.TREE()+tow(rp)+[('you', W, 4, 0, ())], poses=[B], kill=0., drops=[(c0, (7, 7, 7), 260000, .0022, 0.), (c0, (8, 8, 8), 300000, .0030, 0.)] if not second else [(c0, (8, 8, 8), 300000, .0024, 0.)], warp=(ARW, dict(AT=tuple(map(float, c0+[0, .25, 0])), AK=float(0. if second else ak), AF=float(0. if second else f1), AR=0., AV=0. if second else (26. if t > 101.6 else 0.), AS=float(sm(100.5, 101.5, t)) if not second else 0., AO=float(.55*sm(102.45, 102.9, t)) if second else float(1-.45*ak), AD=tuple(map(float, D)))), gain=48, beads={**BEAD, 4: (200000, .0015, 1.1+1.5*h, .4)}, splash=((0, 0, 1, 1), (int(420000*min(h*3, 1)), .0017, .3, 1.2+2.6*h+3*hs)), tint={**TINT, 4: tuple(lerp(RED, (1., .24, .18, 2.2), min(h, 1)))}, spec=(.02, 1., .3))
    dp = sm(104.4, 105.0, t)*.85+.15*sm(101.95, 102.4, t)*(t < 104.1)
    if t > 101.9: S['tint'][4] = tuple(lerp(S['tint'][4], (.62, .060, .045, .30), dp)); S['beads'][4] = (int(ang(200000, 70000, dp)), .0015, float(ang(1.1+1.5*h, .75, dp)), .4); S['lights'][0] = dict(L[0], pow=ang(210, 85, dp)); S['spec'] = (.03, 1., float(ang(.3, .12, dp))); S['tint'][3] = (1., 1., 1., .5); S['beads'][3] = (int(1500*dp), .0042, 1.5, .35); S['inst'] = S['inst']+[('you', W, 3, 0, ())]; S['hide'] = S['norain'] = S['noshadow'] = (3,)
    hd = (W@np.r_[hu.joint(B, 'head'), 1])[:3]+[0, .08, 0]; nn_ = nrm(eye-hd); X_ = nrm(np.cross([0, 1, 0], nn_)); nimbus(S, t, hd, X_, np.cross(nn_, X_), nn_); S['eye'] = S['eye']+shake(t, .05*hs, 7); return S
# ================= s18: wading on, alone; the water holds the legs back
def s18(S, e, hu, t):
    q = sh(); rt = .64; cy = 38/(30*rt); wt = lambda t: t-.075*sin(4*pi*t/cy+.9); R, h, d = hu.walk(wt(t), .72, rt); d -= hu.walk(wt(107.68), .72, rt)[2]; ph = 2*pi*wt(t)/cy; sw = sin(ph); sl = sin(ph-.7); bal = _n2(t)
    for j, a, y in (('Hips', 1, 0), ('LowerBack', -4, 1), ('Spine', -6, 2), ('Spine1', -6+1.5*sin(2*ph), 3), ('LeftShoulder', -6, 3), ('RightShoulder', -6, 3), ('Neck', -9, 1.5), ('Neck1', -11, 0), ('Head', -13+2*sin(2*ph-.8), -1.5)): R[hu.J[j]] = hu.rot((1, 0, 0), a)@hu.rot((0, 0, 1), 1.6*y*sw+1.5*bal)@R[hu.J[j]]
    for s, x in LR: b = sl*x; limb(hu, R, s, x, (.88+.10*bal*x, -.60+.12*b+.12*bal*x, .04-.30*b), (.62, -.10+.16*b+.16*bal*x, .62-.22*b), (.45, -.16+.14*sin(ph*x-1.3), .80))
    alive(hu, R, .8, 1., 1.2, 3.); p = np.array([.2+.05*sin(ph), 0, 3.-d]); B = hu.bones(R, [0, h-.10, 0], finger={'1': 6, '2': 9+3*bal, '3': 11, '4': 13, '5': 12}); W = m.M(p-[0, .50, 0], pi); hd, f, L = lamp(hu, B, W, 34, dn=-.05, side=.24*sin(t*.8)+.10*bal, ang=18)
    vv = (hu.walk(cy*10+.01, .72, rt)[2]-hu.walk(.01, .72, rt)[2])/(cy*10); p0 = np.array([.2, 0, 3.-vv*(t-107.68)]); eye = p0+spline(t, (107.68, (1.15, 1.75, 3.5)), (110.4, (3.0, 1.2, 2.7)), (112.8, (3.9, .85, .4)), (114.84, (3.3, .62, -1.9))); tgt = p0+spline(t, (107.68, (.05, .75, -2.4)), (110.4, (.0, .75, -1.0)), (112.8, (0, .72, -.45)), (114.84, (0, .74, -.1)))
    bk = nrm((eye-tgt)*[1, 0, 1]); I = forest('cw', 21, (-26, 30, -52, 16), lambda x, z: 9. if z < -14 else -x-2.4 if x < 0 else x-6.4, kinds=(('stilt', 3, 4.0, .9), ('tall', 4, 7.5, 1.), ('palm', 3, 7., 1.), ('vine', 2, 6., 1.)))+[('vine%d' % (i % 2), m.M((1.9+.4*(i % 2), 0, z), i, .8), 2, -1, (1., i)) for i, z in enumerate((-4.6,))]
    rg = [(p[0]+.10*sin(k*2.1), p[2]+.25+.24*k, .30+.32*k, 1.5) for k in range(4)]; P = [np.zeros(10)]; Wf = m.M(p-[0, .50, 0], pi)
    for s, x in LR:                                                                                     # each time a knee drives forward it throws water; wherever a leg is, the water parts
        k = (Wf@np.r_[hu.joint(B, 'lowerleg01.L' if x > 0 else 'lowerleg01.R'), 1])[:3]; rg.append((k[0], k[2]-.10, .16+.05*sin(ph*2), 1.2))
    st = cy/2
    for i in range(8):
        n = floor((wt(t)-.0)/st)-i; tb = n*st; a = wt(t)-tb
        if a < 0: continue
        sd = 1 if n % 2 else -1; zz = 3.-(hu.walk(tb, .72, rt)[2]-hu.walk(wt(107.68), .72, rt)[2])-.22; rg.append((.2+.13*sd, zz, a, 3.))
        if a < .7: z = np.random.default_rng(int(n) % 9999).random((150, 5)); th = z[:, 0]*2*pi; v = .35+.9*z[:, 1]**2; x0 = .2+.13*sd+np.cos(th)*(.09+v*a*.75); z0 = zz+np.sin(th)*(.09+v*a*.75)-.35*a; vy = (.7+1.5*z[:, 2]*z[:, 3]); y = vy*a-4.9*a*a; ok = y > 0; A = np.c_[x0, y, z0]; Bq = A-np.c_[np.cos(th)*v*.02, (vy-9.8*a)/48, np.sin(th)*v*.02]; P += list(np.c_[A, Bq, .0016+.0030*z[:, 4]**2, np.tile([1.5, 1.8, 2.2], (150, 1))][ok])
    S = base(t, eye, tgt, fov=44, focus=float(np.linalg.norm(eye-p-[0, .8, 0])), apr=.010, nearfade=.9, ra=((0, 0, p[2]-4), 30.), rb=((p[0], .5, p[2]), 1.5), lights=[L, moon(tuple(np.r_[bk[0], -.30, bk[2]]), .095), moon((-.5, -.3, .6), .04)], inst=I+[('me', W, 3, 0, ())], poses=[B], drops=rain(eye, tgt, ((p[0]-3, 9, p[2]-4), (22, 9, 24))), rings=rg, ripple=(1.3, .8, 0, 0), beads={**BEAD, 3: (160000, .0011, 1.25, .25)}, spec=(.018, 1., .3)); S['pts'] = [(np.array(P), .92)]; return S
def _n2(t): return .6*sin(t*1.3+1.)+.4*sin(t*2.37+.4)
# ================= the avenue: rain that keeps time. On every beat a level sheet of drops lands in ranks, and the road is made of its rings
DX, DZ, PB = .62, .74, .895
AVE = '''uniform vec4 AP,HT,BT;uniform vec3 CT;uniform float NG;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){if(SD<15000)return;uint k=id%64u;float bay=float(id/64u%24u)+AP.w,sd=(id&1u)==0u?-1.:1.,Z=AP.z;vec4 e=rnd(id,771u);vec3 g;float zb=AP.x-bay*Z;rad=RAD*(.6+.9*r.x*r.x);c*=.66*NG;
 if(FLIP>.5&&k<44u){vec4 b=rnd(uint(int(bay)*2+(sd>0.?1:0)+64),55u);float wx=1.2+1.5*b.y,dz=Z*.38,H=3.2+9.*b.z*b.z+3.*b.w,cx=sd*(8.2+wx+5.*b.x);vec3 h3;float pick=e.w;
  if(pick<.24){float n=floor(e.y*H/.13)*.13;h3=vec3(cx+(e.x<.5?-wx:wx),n,zb+dz);if(e.x>.75)h3.z=zb-dz,h3.x=cx-sd*wx;}else if(pick<.36){float n=floor(e.y*2.*wx/.13)*.13;h3=vec3(cx-wx+n,H,zb+dz);}
  else{float fl=floor(e.y*H/.62);h3=e.x<.6?vec3(cx-wx+.3+floor(e.z*(2.*wx-.3)/.42)*.42,fl*.62+.35,zb+dz):vec3(cx-sd*wx,fl*.62+.35,zb-dz+.3+floor(e.z*(2.*dz-.3)/.42)*.42);vec4 o=rnd(uint(int(h3.x*41.)+4000)*131u+uint(fl),uint(int(-h3.z*37.)+9000));c*=step(.5,o.x)*(.3+1.6*o.y*o.y);h3.y+=(r.y-.5)*.24;h3.xz+=(r.zw-.5)*.12;}
  g=h3;float q=length(g.xz-CT.xy);c*=smoothstep(CT.z,CT.z-3.,q)*CTB(q);rad*=1.5;p=g;s=vec3(0);}
 else if(k<44u){c=vec3(0);return;}
 else{int ix=int(floor(e.x*9.))-4,iz=int(BT.w)+int(floor(e.y*96.));vec4 h=rnd(uint(ix+64),uint(iz+4096));vec2 m=vec2(float(ix)*DX_,-float(iz)*DZ_)+(h.xy-.5)*.7*AP.y;float off=AP.y*(h.z-.5)*1.7;
  if(e.w<.62){float y=8.5*(BT.x+floor(e.z*2.)*.895+off);if(y<0.)y+=8.5*1.79;p=vec3(m.x,y,m.y);s=vec3(0,-8.5*DTAU,0);rad=RAD*(.55+.75*h.w);c*=1.35*(.45+.8*h.y)*smoothstep(8.5,3.,y);}
  else{float a=BT.y+off;if(a<0.||a>.34){c=vec3(0);return;}float th=r.x*6.2832,v=.10+.30*r.y,u=.55+1.1*r.z;vec3 w=vec3(cos(th)*v,u,sin(th)*v);p=vec3(m.x,.01,m.y)+w*a-vec3(0,4.9*a*a,0);if(p.y<0.){c=vec3(0);return;}s=(w-vec3(0,9.8*a,0))*DTAU;rad=RAD*(.3+.6*r.w*r.w);c*=1.3;}g=p;}
 float d=length(g-cam);c*=smoothstep(.9,3.2,d)*(k<44u?1.:exp(-max(d-7.,0.)*.055));float l=length(g-HT.xyz),fr=smoothstep(2.,-1.,l-HT.w);if(HT.w>0.){c=mix(c,vec3(1.,.10,.065)*max(c.r,.02)*.9,fr);}}'''.replace('DX_', repr(DX)).replace('DZ_', repr(DZ)).replace('CTB(q)', '2.6')
ROAD = '''
in vec2 uv;out vec4 o;uniform sampler2D gp,gn,gz,mirt;uniform vec4 GR,HT,GP;uniform vec3 GC;uniform float FPX;
vec2 grad(vec2 x){vec2 D=vec2(DX_,DZ_),g=vec2(0);ivec2 b=ivec2(floor(vec2(x.x,-x.y)/D+.5));for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){ivec2 c=b+ivec2(i,j);if(abs(c.x)>4)continue;vec4 h=rnd(uint(c.x+64),uint(c.y+4096));vec2 m=vec2(float(c.x)*D.x,-float(c.y)*D.y)+(h.xy-.5)*.7*GR.y;vec2 d=x-m;float l=length(d);
 for(int q=0;q<2;q++){float a=GR.x+float(q)*.895+GR.y*(h.z-.5)*1.7;if(a<0.)continue;float w=.024+.030*a,u=(l-a*.44)/w;if(abs(u)<3.6)g+=d/max(l,1e-3)*exp(-a*2.1)*sin(u*2.9)*exp(-u*u*.30)*(.8+.4*h.w);}}return g;}
float glow(vec3 d){float az=d.x/max(-d.z,.05),e=max(d.y,0.);return exp(-az*az/.05)*exp(-e/.13)+.16*exp(-az*az/.6)*exp(-e/.45);}
void main(){vec3 c=vec3(0);float z=texelFetch(gz,ivec2(gl_FragCoord.xy),0).x;vec2 q=(gl_FragCoord.xy/RES-GP.xy)*vec2(RES.x/RES.y,1.);float rr=length(q*vec2(1.,1.25));c+=GC*(exp(-rr*rr/.0045)*.50+exp(-rr/.085)*.20)*GP.z;
 if(int(texelFetch(gn,ivec2(gl_FragCoord.xy),0).w+.5)==1){vec3 p=texelFetch(gp,ivec2(gl_FragCoord.xy),0).xyz,v=p-cam;float D=length(v);v/=D;float foot=D*D/(FPX*max(cam.y,.1)),wd=smoothstep(4.5*DX_+.35,4.*DX_+.1,abs(p.x));if(wd>0.&&D<110.){vec3 a=vec3(0);float R0=glow(vec3(v.x,-v.y,v.z));vec2 dx=vec2(D/FPX,0.),dz=vec2(0.,min(foot,.5));float s=0.;
  for(int k=0;k<5;k++){vec2 j=vec2(fract(float(k)*.381+.1),float(k)/5.+.1)-.5;vec2 g=grad(p.xz+dx*j.x+dz*j.y)*GR.z;vec3 N=normalize(vec3(-g.x,1.,-g.y));vec3 r=reflect(v,N);r.y=abs(r.y);float F=.03+.97*pow(1.-max(dot(-v,N),0.),5.);s+=F*max(glow(r)-R0*.35,0.)+.10*F*min(length(g)*3.,1.);}s/=5.;s*=mix(1.,.30,smoothstep(9.,45.,D));s=s/(1.+s*2.2);
  vec3 col=GC;float l=length(p-HT.xyz),fr=smoothstep(2.,-1.,l-HT.w);if(HT.w>0.)col=mix(col,vec3(1.,.10,.065)*GC.r,fr);c+=col*s*GR.w*wd;}}
 o=vec4(c,0);}'''.replace('DX_', repr(DX)).replace('DZ_', repr(DZ))
ZC = lambda t: 6.-(clock(t, (114.84, .4), (120.4, .5), (122., 3.5), (129.15, 4.), (133.6, 4.), (136.31, 3.))[0]-114.84)
WARMW = (1., .91, .76); TM = (5, 6, 8, 9, 10, 12, 13, 15)
def road_pass(t, z, K, amp, heart, gc, gl, first=None):
    import moderngl as G, engine as EN
    bt = SG['beat']; k = int(np.searchsorted(bt, t, 'right'))-1; age = float(t-bt[k])
    def f(s, v, u, maps, dv):
        if dv != 1: return
        VP = np.asarray(u['VP']).T; q = VP@np.array([0, 2.2, z-95., 1.]); p = s.full('croad', '#version 430\n'+EN.COMMON+ROAD); s.uni(p, T=float(t), cam=u['cam'], RES=u['RES'], FPX=float(u['CAM'][0]), GR=(age, float(K), .62, float(amp)), HT=tuple(map(float, heart)), GC=tuple(map(float, gc)), GP=(float(q[0]/q[3]*.5+.5), float(q[1]/q[3]*.5+.5), float(gl), 0.)); s.bind(p, gp=v['gp'], gn=v['gn'], gz=v['gz']); s.quad(p).render(G.TRIANGLES, 3)
    return f, age, float(bt[k+1]-t)
def ave(t, heart=(0, 0, 0, 0), K=0., red=None, end=0., **k):
    """K: how far the rain has lost the beat; end: how far it is ordinary rain again"""
    z = ZC(t); up = sm(122.3, 126.2, t)*(1-sm(127.6, 131.6, t)); eye = np.array([.10*sin(t*.5)-1.15*sm(122.6, 126.4, t)*(1-sm(127.2, 131.2, t)), 1.45+.45*sm(122, 131, t)+1.9*up, z]); tgt = eye+[-.28*(eye[0]-.10*sin(t*.5)), .22-.12*sm(122, 131, t)-.80*up, -4]; Z = 5.6; Zs = 14.; b0 = floor((Zs-z)/Z)-1; tc = 124.72; cz = ZC(tc)-9.; a = t-tc; ct = max(a*13., 0) if t < 131 else 200.; lit = 1-sm(134.4, 136.0, t)
    lo = 1-.92*lit if t > 133 else 0.; f, age, nx = road_pass(t, z, K, 7.5*(1-.75*end), heart, np.array(WARMW)*(.30+.70*lit), lit); T = {}; Bd = {}; Bu = {}; off = []; I = []; Qz = heart[2]
    for i, q in enumerate(TM):
        d = 5.+6.*i; fr = sm(d+3, d+9, heart[3]+4) if heart[3] > 0 else 0.; T[q] = (*lerp(WARMW, (1., .085, .060), fr), 3.4*(1-.35*fr)); bu = max(t-134.18-.06*i, 0) if red else 0.; Bd[q] = (45000, .0062, 2.5*(1-.45*fr), .25)
        if bu > 0: Bu[q] = (bu, .30, .55, 0); off.append(q); T[q] = (*T[q][:3], .8); Bd[q] = (45000, .0062, .55*exp(-bu*.5), .1)
    for n in range(17):
        zb = Zs-(b0+n)*Z; q = TM[min(int(abs(zb-Qz)/6.), 7)] if heart[3] > 0 else TM[7]
        for sd in (-1, 1): I.append(('tall1', m.M((sd*4.7, -.05, zb), .6 if sd > 0 else .6+pi, .31), q, -1, (.35, 1.+n*0., 0, .37*((n+b0) % 7)+.2*sd)))
    nr = rain(eye, tgt, ((0, 11, z-20), (24, 11, 26)), nn=int(500000*end), nf=int(2200000*end)) if end > 0 else []
    d = dict(fov=52, focus=9., apr=.0015, nearfade=.7, kill=0., gain=60., tau=t, water=True, drops=[((0, 5, z-20), (200, 200, 200), 620000, .0050, 1.)]+nr, warp=(AVE, dict(AP=(Zs, float(K), Z, float(b0)), HT=tuple(map(float, heart)), NG=float(1-.8*end), CT=(0., float(cz), float(ct)), BT=(nx, age, 0., float(floor(-z/DZ)+1)))), splash=((1500000, .0036, .34, 1.7), (0, 0, 1, 1)), haze=(.009+.012*end, 90, .06), hcol=(1, 1, 1), lights=[dict(type='spot', pos=(0, 5.2, z-66.), dir=(0, -.035, 1), ang=27, col=WARMW, pow=1150*lit+.01, soft=520., shadow=1, near=9.), moon((.15, -.30, .92), .004+.062*end)], inst=I, ripple=(1., .10+.5*end, .9+1.6*up, 1e-4+.95*sm(133.9, 135.4, t)*(t > 130)), rings=[(0., cz, a, 6.)] if 0 < a < 6 else [], ra=((0, 0, z-27), 34.), rb=((0, 0, z-500), 2.), sky=(.0004, .0004, .0005), spec=(.012, .5+.5*end, .25), amb=np.array((.010, .014, .020))*(.05+.95*end), tint={**TINT, **T, 1: (1, 1, 1, 1.4*end)}, beads={**{q: Bd[q] for q in TM}}, burst=Bu, wind=(0, -.3, .5, 2.6), hide=tuple(off), norain=tuple(off), noshadow=tuple(off), extra=f, expo=1.); d.update(k); return base(t, eye, tgt, **d)
def exs(n): return .50/sh().EX.get(n, 1.)
def s19(S, e, hu, t): S = ave(t); S['expo'] = exs('s19'); return S
# ================= s18b: one drop on a leaf holds an avenue upside down; it lets go, we fall after it and go in
FALL = 119.75
def leafc(e):
    """a leaf fine enough to stand in front of the lens: midrib, side veins, a drip tip at the origin"""
    if 'leafc' in e.mesh: return
    n, k = 260, 81; q = np.linspace(0, 1, n)[:, None]; u = np.linspace(-1, 1, k)[None]; L, w = .62, .085; W = w*(np.sin(np.pi*np.clip(q, 0, 1)**.72)**.85*(1-q**6)+.0*q)+.0016+.010*np.clip((q-.80)/.12, 0, 1)*(1-q); x = -L*(1-q); y = .34*L*(1-q)**1.5-.05*L*(1-q)**3+.30*W*np.abs(u)**1.2+.0045*np.sin(q*31+u*1.5)*u*u*np.clip((1-q)*9, 0, 1)
    v = (q*L-.55*np.abs(u)*W)/.021; sv = np.abs((v % 1)-.5)*2; y = y+.0011*np.clip((sv-.72)/.28, 0, 1)**2*(np.abs(u) > .05)*np.clip((1-q)*12, 0, 1)-.0016*np.exp(-(u*W/.0022)**2)+.0005*np.sin(q*420+u*3)*np.sin(u*34); V = np.stack([x+0*u, y, u*W], -1).reshape(-1, 3); I = np.arange(n*k).reshape(n, k)
    e.add_mesh('leafc', V, np.concatenate([np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:]], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 3)]), beads=20000)
def s18b(S, e, hu, t):
    leafc(e); g = sm(114.84, 119.7, t); a = max(t-FALL, 0); tau, r = clock(t, (114.6, .16), (122, .16)); tip = np.array([.02, 3.55, 0.]); R = .0065+.0105*g; nk = 1-sm(0, .10, a); D = tip-[0, R*1.62, 0]-[0, .5*1.1*a*a, 0]; F = 540/tan(radians(15))
    rp = exp(ang(log(34), log(215), sm(114.84, 119.95, t))) if t < FALL else float(exp(spline(t, (FALL, log(215)), (120.6, log(330)), (121.35, log(720)), (122., log(2600))))); dist = R*F/rp
    off = 1-sm(114.84, 118.5, t); eye = D+np.array([.0, .10*dist, dist]); tgt = D+np.array([-.10*dist*off, .16*dist*(1-sm(FALL, 120.6, t)), 0]); roll = 180*sm(120.25, 121.55, t); idn = sm(121.45, 121.93, t); sq = 1+.10*exp(-a*2.2)*cos(a*13)*(a > 0)
    A = ave(t); xo = sh().EX; env = world(e, A); ga = .50/xo.get('s18b', 1.)/.8
    I = [('leafc', m.M(tip+[0, -.001, 0], .22, 1., rx=.55), 11, -1, ())]+forest('land', 3, (-45, 45, -80, 8), riv); c0 = eye+[0, 0, -1.7]
    S = base(t, eye, tgt, tau=tau, dtau=r/48, fov=30, focus=dist, apr=.014*dist, nearfade=.6*dist, roll=roll, ra=((0, 0, -22), 34.), rb=((-.35, 3.4, 0), .8), lights=[moon((.12, -.18, .97), .055), moon((-.35, -.8, .25), .05), dict(type='spot', pos=(-2.5, 1.2, -9), dir=(.27, .08, 1), ang=16, col=WARM, pow=3.), dict(type='point', pos=tip+[-.30, .22, .20], col=(.72, .88, 1.), pow=.045, soft=.02)], inst=I if t < 121. else I[1:], drops=[(c0, (1.6, 1.5, 1.55), 5000, .0016, 8.5), ((0, 7, -16), (16, 7, 14), 110000, .0060, 8.5)], splash=((120000, .0076, .34, 1.7), (9000, .0008, .3, .6)), haze=(.010, 60, .04), gain=44, mirror=0, beads={**BEAD, 2: (2500, .0135, 2.2, .1), 11: (700, .0016, 1.5, .0)}, tint={**TINT, 11: (.50, .72, .60, .3)}, spec=(.22, 1., .9), expo=.8)
    if idn > .995: S['drops'] = []; S['splash'] = ()
    return lens(e, S, env, [(D, R, nk, sq)], 52, ga, dof=(.014*dist, 24), rot=roll, ident=idn, glint=(.5, .62, .8))
# ================= s20: one red drop falls into the order of things
def beat2(t): p = (t % .895)/.895; return exp(-p*9)+.6*exp(-max(p-.28, 0)*9)*(p > .28)
def s20(S, e, hu, t):
    b = beat2(t-.1); z = ZC(t); stop = ZC(131.75)-2.3; Hz = stop if t < 131.75 else z-2.3; y0 = 1.72; fa = t-129.6; y = y0+max(.55-fa, 0)*9. if fa < .55 else y0+.05*exp(-(fa-.55)*5)*sin((fa-.55)*16); dn = max(t-134.52, 0); H = np.array([0., y-3.9*dn*dn, Hz]); w = key(t, (132.35, 0.), (132.5, .4), (133.0, 4.), (133.8, 16.), (135., 60.)); Q = np.array([0, y0, ZC(132.4)-2.3])
    S = ave(t, heart=(*Q, float(w)), K=float(sm(133.45, 134.4, t)), red=True, end=float(sm(134.5, 136.1, t))); S['expo'] = exs('s20')*float(ang(1., 1.25, sm(134.6, 136.2, t)))
    if H[1] > 0 and fa > 0: S['lights'].append(dict(type='point', pos=tuple(H), col=(1., .10, .06), pow=.10*(1+.7*b), soft=.05)); lens(e, S, None, [(H, .060*(1+.16*b), 0., 1.)], 64, .95, tint=(1.5, .045, .028), glint=(1.5, .55, .45), blur=.3)
    elif dn: S['rings'] = [(0., stop-2.77*4., dn-.65, 5.)] if False else [(0., ZC(135.17)-2.3, dn-.65, 6.)]
    return S
# ================= s21 / s22: on my side in the water
def curled(hu, t=0.):
    """lying on the right side, knees drawn up; body frame upright. Breath in the ribs, a finger that twitches"""
    R = hu.rest(); br = 2.6*sin(t*2.3); tw = exp(-((t-138.32)/.10)**2)+.7*exp(-((t-138.72)/.12)**2)+.8*exp(-((t-140.9)/.12)**2)
    for j, a, y in (('LowerBack', 3, 6), ('Spine', 8-br*.3, 9), ('Spine1', 13-br, 12), ('LeftShoulder', 13-br*1.2, 18+br*.6), ('RightShoulder', 12, 6), ('Neck', 18-br*.5, 6), ('Neck1', 21-br*.3, 2), ('Head', 20, -4)): R[hu.J[j]] = hu.rot((0, 1, 0), y)@hu.rot((1, 0, 0), a)
    limb(hu, R, 'Right', -1, (.02, .42, .90), (.0, .80, .58), (.0, .72, .68), (-.02, -.96, .26), (.02, -.95, -.28), 34)
    limb(hu, R, 'Left', 1, (-.20, -.50, .84), (-.34, .62+.02*br, .66), (-.35, .35, .85), (-.16, -.26, .95), (-.14, -.93, -.32), 32)
    alive(hu, R, .4, .6, .8, 5.); return hu.bones(R, [0, .95, 0], finger={'1': 14, '2': 24-16*tw, '3': 28-9*tw, '4': 30, '5': 32})
def SIDE(x, z, ry, y=.13): return LIE(x, y, z, ry)@m.M((0, 0, 0), -1.36)
def stub(S, p, s, t):
    """what the rain left of a red candle: a stump, a pool of set wax, the last thread of smoke"""
    p = np.array(p, float); layers.put(S, [('candle', m.M(p, .4, (s*.60, s*.40, s*.66), rz=.13), 14, -1, ()), ('ball', m.M(p+[.004*s, .008*s, 0], .2, (.034*s, .026*s, .031*s)), 14, -1, ()), ('ball', m.M(p+[-.016*s, .004*s, .014*s], .8, (.024*s, .021*s, .020*s)), 14, -1, ()), ('ball', m.M(p+[.03, .004, .01], .3, (.105*s, .008*s, .085*s)), 14, -1, ()), ('ball', m.M(p+[-.05*s, .006, .05*s], .9, (.035*s, .009*s, .024*s)), 14, -1, ())]+[('ball', m.M(p+[.0215*s*cos(a), y*s, .0215*s*sin(a)], a, (.0075*s, h*s, .0075*s)), 14, -1, ()) for a, y, h in ((.9, .026, .017), (2.6, .022, .019))])
    r = np.random.default_rng(8); n = 1500; q = r.random((n, 4)); u = (q[:, 0]+t*.16) % 1; y = p[1]+.050*s+u*.95; w = .004+.085*u**1.5; a = 1.7*u; x = p[0]+.004*s+.06*np.sin(u*5.2-t*1.1)*u**1.1+.05*np.sin(u*9.5-t*1.9+1)*u**1.6+(q[:, 1]+q[:, 2]-1)*w-.10*u*u; z = p[2]+.05*np.sin(u*6.1-t*1.3+2)*u+(q[:, 3]-.5)*w; i = .0055*np.clip(u*14, 0, 1)*(1-u)**1.9*(1-.55*sm(137., 139.2, t)); A = np.c_[x, y, z]
    S['pts'] = list(S.get('pts', ()))+[(np.c_[A, A+[0, .012, 0], np.full(n, -.0042)*(.6+1.2*u), i[:, None]*np.array([[.72, .84, 1.]])], 0)]
def s21(S, e, hu, t):
    B = curled(hu, t); W = SIDE(1.30, .52, pi/2); eye = spline(t, (136.31, (1.0, 2.2, 3.1)), (137.8, (.78, 2.75, 2.55)), (139.36, (.55, 3.25, 1.95))); g = float(key(t, (136.8, 1.), (137.6, .30), (139.4, .24))); g *= 1+.08*sin(t*19)+.05*sin(t*31); h = (W@np.r_[hu.joint(B, 'head'), 1])[:3]; cd = np.array([-.75, 0, 1.15]); R = .75+4.6*sm(.2, 1., g); hl = (W@np.r_[hu.joint(B, 'head')+[0, .10, 0], 1])[:3]+W[:3, :3]@np.array([0, .1, .26])
    W2 = '''uniform vec4 BR;void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){c*=smoothstep(BR.w+.5,BR.w*.45,length(p-BR.xyz));}'''; ct = np.array([-.35, .2, .95])
    S = base(t, eye, spline(t, (136.31, (.30, .02, .62)), (139.36, (.22, .0, .62))), fov=34, focus=float(np.linalg.norm(eye-h)), apr=.008, rb=((.2, .1, .8), 1.5), lights=[dict(type='point', pos=hl+np.array([.05, .38, .18]), col=(1., .84, .64), pow=.17+.10*g, soft=.2), moon((.35, -.30, .80), .009+.030*sm(.3, 1., g)), moon((-.5, -.3, -.6), .010)], inst=[('me', W, 3, 0, ()), ('bridge', m.M((-4.5, 0, -17.), .35, .7), 8, -1, ())], poses=[B], warp=(W2, dict(BR=(*map(float, ct), float(R)))), nearfade=2.1, drops=[((.1, 1.2, .6), (3, 1.6, 3), 150000, .0013, 8.5), ((-3, 5, -14), (14, 6, 10), 500000*sm(.3, .9, g), .0024, 8.5)], splash=((0, 0, 1, 1), (110000, .0011, .22, .7)), haze=(.02, 30, .2), ripple=(1.4, .6, 0, 0), spec=(.16, .03, .6), beads={**BEAD, 3: (160000, .0011, 1.5, .2)}, expo=float(key(t, (136.31, 1.9), (137.8, 1.6))))
    stub(S, cd, 2.0, t); S['tint'] = {**TINT, 14: (.30, .030, .024, .12)}; S['beads'] = {**S['beads'], 14: (9000, .0008, .30, .02)}; return S
NEEDLE = '''uniform float FK,FC,FA;uniform vec4 CP[6];void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){uint h=id>>1u;ivec2 n=ivec2(int(h%100u),int(h/100u));if(n.y>=64){c=vec3(0);return;}vec4 q=rnd(h,31u);vec2 x=(vec2(n)-vec2(49.5,31.5)+vec2(.5*float(n.y&1),0.))*vec2(.118,.108)+(q.xy-.5)*.045;
 vec2 a=x-vec2(0,-.8),b=x-vec2(0,.8);vec2 f=a/(dot(a,a)*length(a)+.04)-b/(dot(b,b)*length(b)+.04);vec2 d=normalize(f+1e-5);float W=0.;vec2 g=vec2(0);for(int i=0;i<6;i++){if(CP[i].z<=0.)continue;vec2 y=CP[i].xy-x;float L=length(y),hit=smoothstep(0.,.5,CP[i].w*4.2-L);float w=hit/(L*L+.10);g+=y/L*w*CP[i].z;W+=w*CP[i].z;}float k0=smoothstep(.02,.22,W);vec2 k=normalize(mix(d,normalize(g+1e-5),k0)+1e-4);
 float wob=0.;float cv=1.;for(int i=0;i<6;i++){float L=length(CP[i].xy-x),u=CP[i].w-L/4.2;if(CP[i].z>0.)cv*=smoothstep(.31,.35,L);if(CP[i].z>0.&&u>0.)wob+=.9*exp(-u*3.2)*sin(u*17.);}wob*=k0;float th=wob+FA*(q.w-.5);th+=FC*(q.z-.5)*(9.+22.*max(T-142.4,0.))+FC*sin(T*(5.+9.*q.x)+q.w*6.3)*1.6;float ca=cos(th),sa=sin(th);k=mat2(ca,-sa,sa,ca)*k;
 bool tp=(id&1u)==0u;p=vec3(x.x,.035,x.y);s=vec3(k.x,0,k.y)*.050*(tp?1.:-1.);rad=RAD*(tp?1.05:.8);float on=smoothstep(0.,.8,FK*8.-length(x));c=DC*on*(tp?1.5:.34)*(.75+.5*q.z)*cv*smoothstep(.0,.12,length((x-vec2(-.06,.0))/vec2(.46,.80))-1.);}'''
COIN = [(140.18, -2.15, -.95), (140.52, 1.75, .75), (140.88, 2.35, -1.25), (141.24, -1.75, 1.0), (141.68, .85, -1.75), (142.40, -.62, -.42)]
def s22(S, e, hu, t):
    B = curled(hu, t); W = SIDE(-.05, .82, 0., .12); eye = np.array([.0, 6.5-.75*(t-139.36)/3.84, .42]); I = []; rg = []; c = np.zeros((6, 4), np.float32); ro = (t-139.36)*.05
    for i, (t0, x, z) in enumerate(COIN):
        a = t-t0
        if a > -.62: y = max(-a*8.2, .03) if a < 0 else .035; I.append(('coinf', m.M((x, y, z), i*1.3+(t*4 if a < 0 else t0*4+.05*a), 2.5, rx=(a*11 if a < 0 else .05*exp(-a*3)*sin(a*20))), 7, -1, ()))
        c[i] = (x, z, 1. if a > 0 else 0., max(a, 0)); a > 0 and rg.append((x, z, a, 4.))
    fc = sm(142.42, 142.75, t)
    return base(t, eye, (0, 0, .08), up=(sin(ro), 0, -cos(ro)), fov=46, focus=6., apr=0., rb=((0, .1, 0), 2.), lights=[dict(type='point', pos=(-.5, 2.6, -1.2), col=(.92, .92, .95), pow=3.6, soft=3.), moon((.3, -.6, .7), .035)], inst=[('me', W, 3, 0, ())]+I, poses=[B], kill=0., warp=(NEEDLE, dict(FK=float(sm(139.18, 140.0, t)), FC=float(fc), FA=.12, CP=c)), drops=[((0, 1, 0), (60, 60, 60), 12800, .0046, 0.)], splash=(), gain=95, ripple=(.8, .5, 0, 1e-4), rings=rg, phase=(.6, .5, 4.), dcol=(.55,)*3, haze=(.004, 20, .0), beads={**BEAD, 3: (110000, .0014, .55, .0), 7: (14000, .0020, .42, .0)}, tint={**TINT, 7: (.80, .50, .28, .5)}, spec=(.022, .06, .25))
FIX.update(s15=s15, s16=s16, s17=s17, s18=s18, s18b=s18b, s19=s19, s20=s20, s21=s21, s22=s22)
