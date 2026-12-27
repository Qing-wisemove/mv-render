"""Rain renderer. The world is black; only rain that lands on something shows it.
Passes: shadow atlases -> two rain maps (what the rain hits first) -> mirrored scene -> scene -> haze -> bloom, grade, lyrics."""
import moderngl, numpy as np, math
from pathlib import Path
COMMON = r'''
#define PI 3.14159265
uvec4 pcg(uvec4 v){v=v*1664525u+1013904223u;v.x+=v.y*v.w;v.y+=v.z*v.x;v.z+=v.x*v.y;v.w+=v.y*v.z;v^=v>>16u;v.x+=v.y*v.w;v.y+=v.z*v.x;v.z+=v.x*v.y;v.w+=v.y*v.z;return v;}
vec4 rnd(uint a,uint b){return vec4(pcg(uvec4(a,b,a^0x9e3779b9u,b+77u))>>8)/16777216.;}
float hs(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(hs(i),hs(i+vec3(1,0,0)),f.x),mix(hs(i+vec3(0,1,0)),hs(i+vec3(1,1,0)),f.x),f.y),mix(mix(hs(i+vec3(0,0,1)),hs(i+vec3(1,0,1)),f.x),mix(hs(i+vec3(0,1,1)),hs(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 curl(vec3 p){vec3 q=p+vec3(31.4,-17.2,5.1),w=p+vec3(-9.1,44.7,23.);float e=.1;
 float a1=vn(p+vec3(0,e,0))-vn(p-vec3(0,e,0)),a2=vn(p+vec3(0,0,e))-vn(p-vec3(0,0,e)),b1=vn(q+vec3(e,0,0))-vn(q-vec3(e,0,0)),b2=vn(q+vec3(0,0,e))-vn(q-vec3(0,0,e)),c1=vn(w+vec3(e,0,0))-vn(w-vec3(e,0,0)),c2=vn(w+vec3(0,e,0))-vn(w-vec3(0,e,0));
 return vec3(c2-b2,a2-c1,b1-a1)/(2.*e);}
uniform float T,TAU,DTAU; uniform vec3 RD,cam,AMB; uniform vec2 RES;
uniform sampler2D rpA,rnA,rpB,rnB; uniform mat4 RA,RB; uniform vec4 MT[16];
uniform int NL; uniform vec4 Lp[6],Lc[6],Ld[6]; uniform ivec2 Ls[6]; uniform mat4 SM[12]; uniform sampler2D sh0,sh1; uniform vec3 PH; uniform vec4 GAP; /* parted rain: centre x, half width, near z, far z */ float gap(vec3 p){return GAP.y<=0.?0.:smoothstep(GAP.y,GAP.y-.5,abs(p.x-GAP.x))*step(GAP.w,p.z)*step(p.z,GAP.z);}
bool rainmap(vec3 p,out vec4 h,out vec4 n){vec3 q=(RB*vec4(p,1)).xyz;if(all(lessThan(abs(q),vec3(.98,.98,1.)))){vec2 u=q.xy*.5+.5;h=texture(rpB,u);n=texture(rnB,u);return true;}
 q=(RA*vec4(p,1)).xyz;if(all(lessThan(abs(q.xy),vec2(.995)))){vec2 u=q.xy*.5+.5;h=texture(rpA,u);n=texture(rnA,u);return true;}return false;}
float dry(vec3 p,float b){vec4 h,n;if(!rainmap(p,h,n)||h.w<.5)return 0.;return step(b,dot(p-h.xyz,RD));}
float shad(int i,vec3 p){if(Ls[i].y==0)return 1.;int f=0;vec3 d=p-Lp[i].xyz;if(Ls[i].y==6){vec3 a=abs(d);f=a.x>a.y&&a.x>a.z?(d.x>0.?0:1):a.y>a.z?(d.y>0.?2:3):(d.z>0.?4:5);}
 vec4 c=SM[Ls[i].x*6+f]*vec4(p,1);if(c.w<=0.)return 1.;vec3 q=c.xyz/c.w*.5+.5;if(any(greaterThan(abs(q.xy-.5),vec2(.499))))return 1.;vec2 u=(clamp(q.xy,.001,.999)+vec2(f%3,f/3))/vec2(3,2);
 float z=Ls[i].x==0?texture(sh0,u).r:texture(sh1,u).r;return step(q.z-.00006,z);}
uniform vec4 PS[4];uniform vec4 PC; /* light that travels outwards in shells */
vec3 lit(vec3 p,float amb,float back){vec3 o=AMB*amb,v=normalize(p-cam);if(PC.w>0.)for(int i=0;i<4;i++){if(PS[i].w<=0.)continue;float q=(length(p-PS[i].xyz)-PS[i].w)/PC.w;o+=PC.rgb*exp(-q*q)*exp(-PS[i].w*.022);}for(int i=0;i<NL;i++){int ty=int(Lp[i].w);vec3 d;float a=1.;
 if(ty==2){d=-Ld[i].xyz;}else{d=Lp[i].xyz-p;float r2=dot(d,d);d/=sqrt(r2);a=1./(r2+Lc[i].w);if(ty==1){a*=smoothstep(Ld[i].w-(1.-Ld[i].w)*.35-.004,Ld[i].w+(1.-Ld[i].w)*.5,dot(-d,Ld[i].xyz));}}
 if(a<1e-5)continue;float c=max(dot(v,d),0.);a*=PH.x+back*PH.y*pow(c,PH.z);o+=Lc[i].rgb*a*shad(i,p);}return o;}
'''
EMIT = r'''
uniform mat4 VP; uniform vec4 CAM; /* focal px, focus, aperture, near fade */ uniform float FLIP,GAIN; 
out vec3 vc; out vec2 vq; flat out vec3 vk; flat out vec2 vctr; out float vz;
void emit(vec3 a,vec3 b,float r,vec3 c){gl_Position=vec4(9,9,9,1);vc=vec3(0);vq=vec2(0);vk=vec3(1);vctr=vec2(0);vz=0.;
 if(dot(c,c)<1e-12)return;vec4 A=VP*vec4(a,1),B=VP*vec4(b,1);if(A.w<.12||B.w<.12)return;float z=.5*(A.w+B.w);vec2 pa=(A.xy/A.w*.5+.5)*RES,pb=(B.xy/B.w*.5+.5)*RES,d=pb-pa;float L=length(d);d=L>1e-3?d/L:vec2(0,1);
 float rp=r*CAM.x/z,co=abs(1./z-1./CAM.y)*CAM.z*CAM.x,w=sqrt(rp*rp+co*co+.42);if(w>150.)return;float I=1.8*rp*rp/(w*(L+1.8*w));I*=smoothstep(CAM.w*.5,CAM.w,z);if(I<2e-6)return;
 vec2 k=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;float e=w*1.35+.5;vec2 m=(pa+pb)*.5+d*k.y*(L*.5+e)+vec2(-d.y,d.x)*k.x*e;
 gl_Position=vec4(m/RES*2.-1.,0,1);vc=min(c*I*GAIN,vec3(8000.));vq=vec2(k.x*e,k.y*(L*.5+e));vk=vec3(L*.5,w,rp>2.6&&L<rp*1.2&&co<rp*.5?1.:0.);vctr=(pa+pb)*.5;vz=z;}
'''
PFS = r'''#version 430
in vec3 vc; in vec2 vq; flat in vec3 vk; flat in vec2 vctr; in float vz; out vec4 o; uniform sampler2D gz,envt; uniform vec2 RES;
void main(){float z=texelFetch(gz,ivec2(gl_FragCoord.xy),0).x;if(vz>z+.02)discard;float d=length(vec2(vq.x,max(abs(vq.y)-vk.x,0.)))/vk.y;
 if(vk.z>.5){float r=d;if(r>1.02)discard;vec2 n=vq/vk.y;float ed=smoothstep(1.02,.94,r),rim=pow(r,5.);vec3 e=textureLod(envt,vctr/RES-n*vec2(.16,-.2)*(.4+r*r),2.5).rgb;
  float sp=smoothstep(.16,.02,length(n-vec2(-.38,.44)))+.35*smoothstep(.3,.05,length(n-vec2(.35,-.5)));o=vec4((vc*(.10+.75*rim+3.2*sp)+e*.55*(1.-rim)*vc/max(max(vc.r,max(vc.g,vc.b)),1e-4))*ed,0);return;}
 float g=vk.y>3.?smoothstep(1.3,1.12,d)*(.75+.45*smoothstep(.6,1.1,d)):exp(-1.9*d*d);o=vec4(vc*g,0);}'''
SKIN = r'''
struct Ins{mat4 m;ivec4 k;vec4 q;}; layout(std430,binding=0) readonly buffer BI{Ins I[];}; layout(std430,binding=1) readonly buffer BB{mat4 Bn[];};
void place(int id,inout vec3 p,inout vec3 n,uvec4 bi,vec4 bw){Ins s=I[id];if(s.k.y>=0){int o=s.k.y*163;mat4 M=Bn[o+int(bi.x)]*bw.x+Bn[o+int(bi.y)]*bw.y+Bn[o+int(bi.z)]*bw.z+Bn[o+int(bi.w)]*bw.w;p=(M*vec4(p,1)).xyz;n=mat3(M)*n;}
 else if(s.q.x>0.){float a=s.q.x*p.y*p.y*.0006;p.x+=sin(T*1.3+s.q.y+p.y*.2)*a;p.z+=cos(T*1.1+s.q.y*2.)*a;}
 p=(s.m*vec4(p,1)).xyz;n=normalize(mat3(s.m)*n);}
'''
def persp(fov, asp, n=.05, f=400.):
    t = 1/math.tan(math.radians(fov)/2); return np.array([[t/asp, 0, 0, 0], [0, t, 0, 0], [0, 0, (f+n)/(n-f), 2*f*n/(n-f)], [0, 0, -1, 0]], np.float32)
def look(e, c, up=(0, 1, 0), roll=0.):
    e, c = np.asarray(e, float), np.asarray(c, float); f = c-e; f /= np.linalg.norm(f); up = np.asarray(up, float)
    if abs(f@up) > .9995: up = np.array([0, 0, -1.])
    s = np.cross(f, up); s /= np.linalg.norm(s); u = np.cross(s, f); a = math.radians(roll); s, u = s*math.cos(a)+u*math.sin(a), u*math.cos(a)-s*math.sin(a)
    M = np.eye(4, dtype=np.float32); M[0, :3], M[1, :3], M[2, :3] = s, u, -f; M[:3, 3] = -M[:3, :3]@e; return M
def ortho(c, half, rd, depth=60.):
    """rain camera: looks along the rain"""
    rd = np.asarray(rd, float); rd /= np.linalg.norm(rd); V = look(np.asarray(c)-rd*depth, c, (0, 0, -1)); P = np.diag([1/half, 1/half, -1/(depth*1.4), 1.]).astype(np.float32); P[2, 3] = -1+0.; return P@V

class Engine:
    def __init__(s, W, H, backend=None, rm=2560, q=1.):
        s.W, s.H, s.q = W, H, q; s.c = c = moderngl.create_standalone_context(require=430, **({'backend': backend} if backend else {})); s.gpu = c.info['GL_RENDERER']
        c.enable(moderngl.PROGRAM_POINT_SIZE); s.pr = {}; s.mesh = {}; s.rm = rm
        T = lambda w, h, n=4, d='f2', f=True: s._tex(w, h, n, d, f)
        s.rp = [T(rm, rm, 4, 'f4', False) for _ in 'AB']; s.rn = [T(rm, rm, 4, 'f2', False) for _ in 'AB']; s.rf = [c.framebuffer([s.rp[i], s.rn[i]], c.depth_renderbuffer((rm, rm))) for i in (0, 1)]
        s.shs = 1024; s.sh = [c.depth_texture((s.shs*3, s.shs*2)) for _ in 'AB']
        for t in s.sh: t.compare_func = ''; t.filter = (moderngl.NEAREST, moderngl.NEAREST)
        s.shf = [c.framebuffer([], t) for t in s.sh]
        s.view = {}
        for k, (w, h) in {'main': (W, H), 'mir': (W//2, H//2)}.items():
            gz, gn = T(w, h, 1, 'f4', False), T(w, h, 4, 'f2', False); gp = T(w, h, 4, 'f4', False); hd = T(w, h, 4, 'f2'); ev = T(w//2, h//2, 4, 'f2'); hz = T(w//4, h//4, 4, 'f2')
            s.view[k] = dict(w=w, h=h, gz=gz, gn=gn, gp=gp, hd=hd, ev=ev, hz=hz, gf=c.framebuffer([gz, gn, gp], c.depth_renderbuffer((w, h))), hf=c.framebuffer([hd]), ef=c.framebuffer([ev]), zf=c.framebuffer([hz]))
        s.bl = []; w, h = W, H
        for i in range(7): w, h = max(w//2, 2), max(h//2, 2); a = T(w, h); b = T(w, h); s.bl.append((a, c.framebuffer([a]), b, c.framebuffer([b])))
        s.shw = c.texture((W//4, 65), 1, dtype='f4'); s._ly = None; s._txt = False; s.out = c.texture((W, H), 3); s.of = c.framebuffer([s.out]); s.lyr = c.texture((W, H), 4); s.lyr.write(bytes(W*H*4)); s.bi = c.buffer(reserve=1 << 20); s.bb = c.buffer(reserve=1 << 24)
        s.empty = {}
    def _tex(s, w, h, n, d, f):
        t = s.c.texture((max(w, 1), max(h, 1)), n, dtype=d); t.filter = (moderngl.LINEAR,)*2 if f else (moderngl.NEAREST,)*2; t.repeat_x = t.repeat_y = False; return t
    def prog(s, key, vs, fs):
        if key not in s.pr: s.pr[key] = s.c.program(vertex_shader=vs, fragment_shader=fs)
        return s.pr[key]
    def full(s, key, fs):
        return s.prog(key, '#version 430\nout vec2 uv;void main(){uv=vec2(gl_VertexID&1,gl_VertexID>>1)*2.;gl_Position=vec4(uv*2.-1.,0,1);}', fs)
    def quad(s, p):
        if p not in s.empty: s.empty[p] = s.c.vertex_array(p, [])
        return s.empty[p]
    def uni(s, p, **k):
        for n, v in k.items():
            u = p.get(n, None)
            if u is None: continue
            if isinstance(v, np.ndarray) and v.dtype != np.int32: u.write(v.astype('f4').tobytes())
            elif isinstance(v, np.ndarray): u.write(v.tobytes())
            else: u.value = v
    def bind(s, p, **k):
        for i, (n, t) in enumerate(k.items()):
            u = p.get(n, None)
            if u is not None: t.use(i); u.value = i
    # ---- meshes: pos, normal, bone idx, weights; beads are points sampled on the surface
    def add_mesh(s, name, V, F, wi=None, ww=None, beads=20000, N=None, seed=1):
        V = np.asarray(V, np.float32); F = np.asarray(F, np.int32)
        if N is None:
            fn = np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]); N = np.zeros_like(V)
            for i in range(3): np.add.at(N, F[:, i], fn)
            N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9
        n = len(V); wi = np.zeros((n, 4), np.uint8) if wi is None else wi; ww = np.tile(np.float32([1, 0, 0, 0]), (n, 1)) if ww is None else ww
        d = np.zeros(n, [('p', 'f4', 3), ('n', 'f4', 3), ('i', 'u1', 4), ('w', 'f4', 4)]); d['p'], d['n'], d['i'], d['w'] = V, N, wi, ww
        r = np.random.default_rng(seed); a = np.linalg.norm(np.cross(V[F[:, 1]]-V[F[:, 0]], V[F[:, 2]]-V[F[:, 0]]), axis=1); t = r.choice(len(F), beads, p=a/a.sum()); b = r.dirichlet((1, 1, 1), beads).astype(np.float32); f = F[t]
        k = np.zeros((beads, 16), np.float32); k[:, :3] = (V[f]*b[..., None]).sum(1); nn = (N[f]*b[..., None]).sum(1); k[:, 4:7] = nn/(np.linalg.norm(nn, axis=1, keepdims=True)+1e-9); m = b.argmax(1); q = f[np.arange(beads), m]; k[:, 8:12] = wi[q]; k[:, 12:16] = ww[q]
        s.mesh[name] = dict(v=s.c.buffer(d.tobytes()), i=s.c.buffer(F.tobytes()), n=len(F)*3, b=s.c.buffer(k.tobytes()), nb=beads, va={}, box=(V.min(0), V.max(0)))
    def draw(s, p, S, skip=()):
        s.bi.bind_to_storage_buffer(0); s.bb.bind_to_storage_buffer(1)
        for name, a, n, mat in S['_grp']:
            if mat in skip: continue
            m = s.mesh[name]
            if p not in m['va']: 
                fm = [('ap', '3f', '12x'), ('an', '3f', '12x'), ('ai', '4u1', '4x'), ('aw', '4f', '16x')]; have = [p.get(n, None) is not None for n, _, _ in fm]
                m['va'][p] = s.c.vertex_array(p, [(m['v'], ' '.join(f if h else x for (_, f, x), h in zip(fm, have)), *[n for (n, _, _), h in zip(fm, have) if h])], m['i'])
            s.uni(p, BASE=a); m['va'][p].render(instances=n)
    # ---- one frame
    def frame(s, S):
        c = s.c; G = moderngl; W, H = s.W, s.H
        # instances
        ins = sorted(S['inst'], key=lambda x: (x[0], x[2])); buf = np.zeros(max(len(ins), 1), [('m', 'f4', (4, 4)), ('k', 'i4', 4), ('q', 'f4', 4)]); grp = []
        for i, x in enumerate(ins):
            buf['m'][i] = np.asarray(x[1], np.float32).T; buf['k'][i] = (x[2], x[3], 0, 0); buf['q'][i, :len(x[4])] = x[4]
            if grp and grp[-1][0] == x[0] and grp[-1][3] == x[2]: grp[-1][2] += 1
            else: grp.append([x[0], i, 1, x[2]])
        S['_grp'] = grp; b = buf.tobytes(); s.bi.orphan(max(len(b), 256)); s.bi.write(b)
        if S.get('poses') is not None and len(S['poses']):
            P = np.asarray(S['poses'], np.float32); M = np.zeros(P.shape[:2]+(4, 4), np.float32); M[..., :3, :] = P; M[..., 3, 3] = 1; b = M.transpose(0, 1, 3, 2).tobytes(); s.bb.orphan(len(b)); s.bb.write(b)
        # uniforms shared by all
        rd = np.array(S.get('rdir', (0, -1, 0)), np.float32); rd /= np.linalg.norm(rd); eye, tgt = np.array(S['eye'], np.float32), np.array(S['tgt'], np.float32); fov = S.get('fov', 45.)
        RA, RB = ortho(S['ra'][0], S['ra'][1], rd), ortho(S['rb'][0], S['rb'][1], rd)
        L = S['lights'][:6]; Lp, Lc, Ld = np.zeros((6, 4)), np.zeros((6, 4)), np.zeros((6, 4)); Ls = np.zeros((6, 2), np.int32); SM = np.zeros((12, 4, 4), np.float32); ns = 0; todo = []
        for i, l in enumerate(L):
            ty = {'point': 0, 'spot': 1, 'dir': 2}[l['type']]; Lp[i] = (*l.get('pos', (0, 0, 0)), ty); Lc[i] = (*(np.array(l['col'])*l.get('pow', 1.)), l.get('soft', .05)); d = np.array(l.get('dir', (0, -1, 0)), float); Ld[i] = (*(d/np.linalg.norm(d)), math.cos(math.radians(l.get('ang', 20))))
            if l.get('shadow') and ns < 2 and ty < 2:
                p = np.array(l['pos'], float)
                if ty == 1: SM[ns*6] = persp(min(2*l.get('ang', 20)*1.25+4, 150), 1, l.get('near', .3), 90)@look(p, p+d); Ls[i] = (ns, 1); todo.append((ns, 0))
                else:
                    for f, (a, u) in enumerate((((1, 0, 0), (0, 1, 0)), ((-1, 0, 0), (0, 1, 0)), ((0, 1, 0), (0, 0, 1)), ((0, -1, 0), (0, 0, 1)), ((0, 0, 1), (0, 1, 0)), ((0, 0, -1), (0, 1, 0)))): SM[ns*6+f] = persp(90, 1, l.get('near', .3), 90)@look(p, p+np.array(a), u); todo.append((ns, f))
                    Ls[i] = (ns, 6)
                ns += 1
        mt = np.ones((16, 4)); 
        for k, v in S.get('tint', {}).items(): mt[k] = v
        TR = lambda m: np.asarray(m).T if np.asarray(m).ndim == 2 else np.asarray(m).transpose(0, 2, 1)
        U = dict(T=S['t'], TAU=S.get('tau', 0.), DTAU=S.get('dtau', .02), RD=rd, AMB=np.array(S.get('amb', (.02,)*3), 'f4'), RA=TR(RA), RB=TR(RB), NL=len(L), Lp=Lp, Lc=Lc, Ld=Ld, Ls=Ls, SM=TR(SM), MT=mt, PS=np.array(S.get('shells', np.zeros((4, 4))), 'f4'), PC=np.array(S.get('shellc', (0, 0, 0, 0)), 'f4'), PH=np.array(S.get('phase', (.18, 5., 7.)), 'f4'), WATER=1. if S.get('water', True) else 0., GAP=np.array(S.get('gap', (0, 0, 0, 0)), 'f4'))
        # geometry
        c.disable(G.BLEND); c.enable(G.DEPTH_TEST); c.disable(G.CULL_FACE)
        VH = '#version 430\n'+COMMON+SKIN+'in vec3 ap,an;in uvec4 ai;in vec4 aw;uniform mat4 VP,V;uniform int BASE;out vec3 wp,wn;flat out int mt;out float vz;void main(){int id=BASE+gl_InstanceID;vec3 p=ap,n=an;place(id,p,n,ai,aw);wp=p;wn=n;mt=I[id].k.x;gl_Position=VP*vec4(p,1);vz=-(V*vec4(p,1)).z;}'
        ps = s.prog('shadow', VH, '#version 430\nin vec3 wp;void main(){}'); s.uni(ps, **U)
        for a, f in todo:
            fb = s.shf[a]; fb.viewport = (f % 3*s.shs, f//3*s.shs, s.shs, s.shs); fb.scissor = fb.viewport; fb.use(); fb.clear(depth=1.); s.uni(ps, VP=TR(SM[a*6+f]), V=np.eye(4)); s.draw(ps, S, S.get('noshadow', ()))
        pr = s.prog('rain', VH, '#version 430\nin vec3 wp,wn;flat in int mt;layout(location=0) out vec4 a;layout(location=1) out vec4 b;uniform vec3 RD;void main(){vec3 n=normalize(wn);if(dot(n,RD)>0.)n=-n;a=vec4(wp,1);b=vec4(n,mt);}'); s.uni(pr, **U)
        for i, M in enumerate((RA, RB)):
            fb = s.rf[i]; fb.use(); fb.clear(0, 0, 0, 0, depth=1.); s.uni(pr, VP=TR(M), V=np.eye(4)); s.draw(pr, S, S.get('norain', ()))
            if U['WATER']: s._waterplane(M, U, fb)
        maps = dict(rpA=s.rp[0], rnA=s.rn[0], rpB=s.rp[1], rnB=s.rn[1], sh0=s.sh[0], sh1=s.sh[1])
        # views
        for k in (('mir', 'main') if U['WATER'] and S.get('mirror', 1) else ('main',)):
            v = s.view[k]; mir = k == 'mir'; Vm = look(eye, tgt, S.get('up', (0, 1, 0)), S.get('roll', 0)); ey = eye.copy()
            if mir: Vm = Vm@np.diag([1, -1, 1, 1]).astype(np.float32); ey[1] *= -1
            Pm = persp(fov, W/H); VP = Pm@Vm; fp = v['h']/2/math.tan(math.radians(fov)/2); u = dict(U, VP=TR(VP), V=TR(Vm), cam=ey, RES=(float(v['w']), float(v['h'])), CAM=(fp, S.get('focus', 6.), S.get('apr', .01), S.get('nearfade', .8)), FLIP=1. if mir else 0., GAIN=S.get('gain', 1.)*(1.7 if mir else 1.))
            c.disable(G.BLEND); c.enable(G.DEPTH_TEST); g = s.prog('gbuf', VH, '#version 430\nin vec3 wp,wn;flat in int mt;in float vz;uniform float FLIP;uniform vec3 cam;layout(location=0) out float z;layout(location=1) out vec4 b;layout(location=2) out vec4 p;void main(){if(FLIP>.5&&wp.y<.0)discard;vec3 n=normalize(wn);if(dot(n,wp-cam)>0.)n=-n;z=vz;b=vec4(n,mt);p=vec4(wp,1);}')
            v['gf'].use(); v['gf'].clear(0, 0, 0, 0, depth=1.); s._cz(v['gf']); s.uni(g, **u); s.draw(g, S, S.get('hide', ()))
            if U['WATER'] and not mir: s._gwater(u, v)
            c.disable(G.DEPTH_TEST); iVP = np.linalg.inv(VP)
            hz = s.full('haze', '#version 430\n'+COMMON+HAZE); v['zf'].use(); s.uni(hz, **u); s.uni(hz, IVP=TR(iVP), HZ=np.array(S.get('haze', (.03, 40., 0.)), 'f4'), HCOL=np.array(S.get('hcol', (1, 1, 1)), 'f4'), FR=float(S['t']*24 % 64)); s.bind(hz, gz=v['gz'], **maps); s.quad(hz).render(G.TRIANGLES, 3)
            sf = s.full('surf', '#version 430\n'+COMMON+SURF); v['hf'].use(); s.uni(sf, **u); rg = np.zeros((24, 4)); q = S.get('rings', [])[:24]; rg[:len(q)] = np.array(q).reshape(-1, 4) if len(q) else 0; s.uni(sf, RG=rg, NR=len(q), STP=np.array(S.get('stamp', (0, 1, 0, 0)), 'f4')); s.uni(sf, SKY=np.array(S.get('sky', (0, 0, 0)), 'f4'), SPEC=np.array(S.get('spec', (.012, 1., .25)), 'f4'), RIP=np.array(S.get('ripple', (1., 1., 0., 0.)), 'f4'), VP2=TR(VP), IVP=TR(iVP)); s.bind(sf, gz=v['gz'], gn=v['gn'], gp=v['gp'], hzt=v['hz'], mir=s.view['mir']['hd'], **maps); s.quad(sf).render(G.TRIANGLES, 3)
            cp = s.full('copy', '#version 430\nin vec2 uv;out vec4 o;uniform sampler2D t;void main(){o=texture(t,uv);}'); v['ef'].use(); s.bind(cp, t=v['hd']); s.quad(cp).render(G.TRIANGLES, 3); v['ev'].build_mipmaps(); v['ev'].filter = (G.LINEAR_MIPMAP_LINEAR, G.LINEAR)
            # particles
            c.enable(G.BLEND); c.blend_func = G.ONE, G.ONE; v['hf'].use(); dv = 2 if mir else 1; s.bi.bind_to_storage_buffer(0); s.bb.bind_to_storage_buffer(1)
            wsrc, wu = S.get('warp', ('', {})); body = wsrc or 'void warp(uint id,vec4 r,inout vec3 p,inout vec3 s,inout float rad,inout vec3 c){}'
            pd = s.prog(('drops', body), '#version 430\n'+COMMON+EMIT+DROPS.replace('//WARP', body), PFS); s.uni(pd, **u); s.uni(pd, **wu); s.bind(pd, gz=v['gz'], envt=v['ev'], **maps)
            for (cen, half, n, rad, vel) in S['drops']:
                s.uni(pd, BC=tuple(map(float, cen)), BH=tuple(map(float, half)), VEL=float(vel), RAD=float(rad), DC=np.array(S.get('dcol', (1, 1, 1)), 'f4'), KILL=float(S.get('kill', 1.)), SD=int(half[0]*100)); s.quad(pd).render(G.TRIANGLE_STRIP, 4, instances=int(n*s.q)//dv)
            sp = s.prog('splash', '#version 430\n'+COMMON+EMIT+SPLASH, PFS); s.uni(sp, **u); s.bind(sp, gz=v['gz'], envt=v['ev'], **maps)
            for i, (n, rad, per, amp) in enumerate(S.get('splash', ())):
                if n: s.uni(sp, WHICH=i, WB=1. if S['rb'][1] >= 7 else 0., RAD=float(rad), PER=float(per), AMP=float(amp)); s.quad(sp).render(G.TRIANGLE_STRIP, 4, instances=int(n*s.q)//dv)
            bd = s.prog('beads', '#version 430\n'+COMMON+EMIT+SKIN+BEADS, PFS); s.uni(bd, **u); s.bind(bd, gz=v['gz'], envt=v['ev'], **maps)
            for name, a, n, mat in grp:
                k = S.get('beads', {}).get(mat)
                if not k: continue
                m = s.mesh[name]; nb = min(int(k[0]*s.q)//dv, m['nb']); m['b'].bind_to_storage_buffer(2); s.uni(bd, BX=np.array(S.get('burst', {}).get(mat, (0, 0, 0, 0)), 'f4'), WIND=np.array(S.get('wind', (0, 0, 0, 0)), 'f4')); s.uni(bd, BASE=a, NB=nb, RAD=float(k[1]), BR=float(k[2]), SL=float(k[3])); s.quad(bd).render(G.TRIANGLE_STRIP, 4, instances=nb*n)
            for A, k in S.get('pts', ()):
                A = np.asarray(A, 'f4'); pp = s.prog('pts', '#version 430\n'+COMMON+EMIT+PTS, PFS); s.uni(pp, **u); s.bind(pp, gz=v['gz'], envt=v['ev'], **maps)
                if len(A) == 0: continue
                bf = s.c.buffer(A.tobytes()); bf.bind_to_storage_buffer(3); s.uni(pp, LK=float(k)); s.quad(pp).render(G.TRIANGLE_STRIP, 4, instances=len(A)); bf.release()
            for f in S.get('fire', ()):
                fr = s.prog('fire', '#version 430\n'+COMMON+EMIT+FIRE, PFS); s.uni(fr, **u); s.bind(fr, gz=v['gz'], envt=v['ev'], **maps); s.uni(fr, FP=tuple(map(float, f['pos'])), FS=np.array(f['size'], 'f4'), FC=np.array(f.get('col', (1., .42, .1)), 'f4'), FI=float(f.get('int', 1.)), RAD=float(f.get('rad', .006)), FM=int(f.get('mode', 0))); s.quad(fr).render(G.TRIANGLE_STRIP, 4, instances=int(f['n']*s.q)//dv)
            if S.get('extra'): S['extra'](s, v, u, maps, dv)
            c.disable(G.BLEND)
        s._post(S); d = s.of.read(components=3, alignment=1); return np.frombuffer(d, np.uint8).reshape(H, W, 3)[::-1]
    def _cz(s, fb): 
        p = s.full('clr', '#version 430\nlayout(location=0) out float z;layout(location=1) out vec4 b;layout(location=2) out vec4 p;void main(){z=1e4;b=vec4(0);p=vec4(0);}'); s.c.disable(moderngl.DEPTH_TEST); s.quad(p).render(moderngl.TRIANGLES, 3); s.c.enable(moderngl.DEPTH_TEST)
    WV = '#version 430\nuniform mat4 VP,V;uniform vec3 cc;out vec3 wp;out float vz;void main(){vec2 k=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;wp=vec3(cc.x+k.x*300.,0,cc.z+k.y*300.);gl_Position=VP*vec4(wp,1);vz=-(V*vec4(wp,1)).z;}'
    def _waterplane(s, M, U, fb):
        p = s.prog('wr', s.WV, '#version 430\nin vec3 wp;layout(location=0) out vec4 a;layout(location=1) out vec4 b;void main(){a=vec4(wp,1);b=vec4(0,1,0,1);}'); s.uni(p, VP=M.T, V=np.eye(4), cc=(0., 0., 0.)); s.quad(p).render(moderngl.TRIANGLE_STRIP, 4)
    def _gwater(s, u, v):
        p = s.prog('wg', s.WV, '#version 430\nin vec3 wp;in float vz;layout(location=0) out float z;layout(location=1) out vec4 b;layout(location=2) out vec4 q;void main(){z=vz;b=vec4(0,1,0,1);q=vec4(wp,1);}'); s.uni(p, VP=u['VP'], V=u['V'], cc=tuple(map(float, u['cam']))); s.quad(p).render(moderngl.TRIANGLE_STRIP, 4)
    def lyric(s, f):
        """f: lyrics.frame(t). The printed part goes on top of the finished picture, the water is drawn as light inside it"""
        s._ly = f; W, H = s.W, s.H; x = f['text'] if f else None
        if x is None:
            if s._txt: s.lyr.write(bytes(W*H*4)); s._txt = False
            return
        a, px, py = x; b = np.zeros((1080, 1920), np.float32); h = min(a.shape[0], 1080-py); b[py:py+h, px:px+a.shape[1]] = a[:h]
        if W != 1920: from PIL import Image; b = np.asarray(Image.fromarray(b).resize((W, H), Image.BILINEAR if W > 1920 else Image.BOX))
        o = np.empty((H, W, 4), np.uint8); o[..., :3] = (222, 236, 248); o[..., 3] = np.clip(b*255, 0, 255); s.lyr.write(o.tobytes()); s._txt = True
    def _water(s, S):
        f = s._ly
        if not f: return
        c, G = s.c, moderngl; fb = s.view['main']['hf']; fb.use(); c.disable(G.DEPTH_TEST); c.enable(G.BLEND)
        if f['shade'] is not None:
            a, top, h = f['shade']; q = np.zeros((65, s.W//4), 'f4'); from PIL import Image; q[:] = np.asarray(Image.fromarray(a.astype(np.float32)).resize((s.W//4, 65), Image.BILINEAR)); s.shw.write(q.tobytes()); s.shw.filter = (G.LINEAR, G.LINEAR); s.shw.repeat_x = s.shw.repeat_y = False
            p = s.prog('lysh', '#version 430\nuniform vec2 Y;out vec2 uv;void main(){vec2 k=vec2(gl_VertexID&1,gl_VertexID>>1);uv=k;gl_Position=vec4(k.x*2.-1.,1.-2.*mix(Y.x,Y.y,k.y)/1080.,0,1);}', '#version 430\nin vec2 uv;out vec4 o;uniform sampler2D t;void main(){o=vec4(0,0,0,texture(t,uv).r);}'); c.blend_func = G.ZERO, G.ONE_MINUS_SRC_ALPHA; s.uni(p, Y=(float(top), float(top+h))); s.bind(p, t=s.shw); s.quad(p).render(G.TRIANGLE_STRIP, 4)
        d = f['d']
        if len(d):
            p = s.prog('lydr', '''#version 430
layout(std430,binding=3) readonly buffer B{float Q[];};uniform vec2 RES;uniform float K;out vec2 q;flat out vec4 c;flat out vec2 z;
void main(){int i=gl_InstanceID*8;float u=RES.y/1080.;vec2 p=vec2(Q[i],Q[i+1])*u;float l=Q[i+2]*u*.5,r=max(Q[i+3]*u,.55);vec2 k=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.;q=k*vec2(r*1.5+1.,r*1.5+1.+l);p+=q;gl_Position=vec4(p.x/RES.x*2.-1.,1.-p.y/RES.y*2.,0,1);float e=min(Q[i+3]*u/.55,1.);c=vec4(vec3(Q[i+4],Q[i+5],Q[i+6])*Q[i+7]*K*e*e/(1.+l/(r*3.)),1);z=vec2(l,r);}''',
'''#version 430
in vec2 q;flat in vec4 c;flat in vec2 z;out vec4 o;void main(){float y=max(abs(q.y)-z.x,0.),d=length(vec2(q.x,y))/z.y;float a=smoothstep(1.30,.72,d);float g=1.;if(z.y>1.9){vec2 n=q/z.y;g=.34+.75*smoothstep(.45,1.,d)+2.4*smoothstep(.42,.10,length(n-vec2(-.34,-.38)))+.7*smoothstep(.5,.15,length(n-vec2(.30,.42)));}o=vec4(c.rgb*a*g,0);}''')
            b = c.buffer(np.ascontiguousarray(d, 'f4').tobytes()); b.bind_to_storage_buffer(3); c.blend_func = G.ONE, G.ONE; s.uni(p, RES=(float(s.W), float(s.H)), K=.95/max(float(S.get('expo', 1.)), 1e-3)); s.quad(p).render(G.TRIANGLE_STRIP, 4, instances=len(d)); b.release()
        c.disable(G.BLEND)
    def _post(s, S):
        c, G = s.c, moderngl; s._water(S); src = s.view['main']['hd']
        dn = s.full('dn', '#version 430\nin vec2 uv;out vec4 o;uniform sampler2D t;uniform vec2 px;uniform float first;vec3 f(vec2 d){vec3 c=min(max(texture(t,uv+d*px).rgb,0.),vec3(4000.));return first>.5?c/(1.+max(c.r,max(c.g,c.b))*.12):c;}void main(){vec3 c=f(vec2(0))*4.+f(vec2(-1,-1))+f(vec2(1,-1))+f(vec2(-1,1))+f(vec2(1,1))+(f(vec2(-2,0))+f(vec2(2,0))+f(vec2(0,-2))+f(vec2(0,2)))*.5;o=vec4(c/10.,1);}')
        t = src
        for i, (a, fa, b, fb) in enumerate(s.bl): fa.use(); s.uni(dn, px=(1/t.width, 1/t.height), first=1. if i == 0 else 0.); s.bind(dn, t=t); s.quad(dn).render(G.TRIANGLES, 3); t = a
        up = s.full('up', '#version 430\nin vec2 uv;out vec4 o;uniform sampler2D t,b;uniform vec2 px;uniform float k;void main(){vec3 c=vec3(0);for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)c+=texture(t,uv+vec2(i,j)*px).rgb*(i==0?2.:1.)*(j==0?2.:1.);o=vec4(c/16.*k+texture(b,uv).rgb,1);}'); prev = s.bl[-1][0]
        for i in range(len(s.bl)-2, -1, -1): a, _, b, fb = s.bl[i]; fb.use(); s.uni(up, px=(1/prev.width, 1/prev.height), k=S.get('bspread', .85)); s.bind(up, t=prev, b=a); s.quad(up).render(G.TRIANGLES, 3); prev = b
        f = s.full('final', '#version 430\n'+FINAL); s.of.use(); s.uni(f, EXPO=S.get('expo', 1.), BLOOM=S.get('bloom', .08), T=S['t'], FADE=S.get('fade', 1.), LIFT=np.array(S.get('lift', (.0035, .005, .008)), 'f4'), SAT=S.get('sat', 1.), CON=S.get('con', 1.08), RES=(float(s.W), float(s.H))); s.bind(f, t=src, b=prev, ly=s.lyr); s.quad(f).render(G.TRIANGLES, 3)

HAZE = r'''
in vec2 uv; out vec4 o; uniform sampler2D gz; uniform mat4 IVP; uniform vec3 HZ,HCOL; uniform float FR,FLIP;
void main(){vec4 a=IVP*vec4(uv*2.-1.,1,1);vec3 d=normalize(a.xyz/a.w-cam);float z=min(texture(gz,uv).x,HZ.y);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy+FR*5.588,vec2(.06711056,.00583715))));vec3 c=vec3(0);const int N=28;
 for(int i=0;i<N;i++){float s=(float(i)+j)/float(N);s=s*s*z;float ds=2.*sqrt(s/z)*z/float(N);vec3 p=cam+d*s;float f=HZ.x*exp(-max(p.y,0.)*HZ.z)*(.55+.9*vn(p*.35+vec3(T*.12,-TAU*.25,T*.07)));c+=lit(p,.35,.45)*f*ds*exp(-HZ.x*s*.6);}
 o=vec4(c*HCOL,1);}'''
SURF = r'''
in vec2 uv; out vec4 o; uniform sampler2D gz,gn,gp,hzt,mir; uniform vec3 SKY,SPEC; uniform vec4 RIP; uniform mat4 VP2,IVP; uniform float FLIP;
uniform vec4 RG[24];uniform int NR;uniform vec4 STP;
vec2 rip(vec2 x,out float cr){vec2 g=vec2(0);cr=0.;for(int i=0;i<NR;i++){vec2 d=x-RG[i].xy;float l=length(d),a=RG[i].z;if(a<0.)continue;float w=.03+.05*a,u=(l-a*.75)/w;float A=RG[i].w*exp(-a*1.5)/(1.+l*.8);if(abs(u)<7.){g+=d/max(l,1e-3)*A*sin(u*2.2)*exp(-u*u*.09);cr+=A*exp(-u*u*.3);}}for(int L=0;L<3;L++){float cs=L==0?.42:L==1?.27:.63;vec2 q=x/cs+float(L)*17.3;ivec2 b=ivec2(floor(q));for(int i=-1;i<2;i++)for(int j=-1;j<2;j++){ivec2 c=b+ivec2(i,j);vec4 r=rnd(uint(c.x*7919+c.y*104729+L*131),uint(L)+3u);float per=.75+.5*r.z,ph=TAU/per+r.w*9.,k=floor(ph),a=(ph-k)*per;vec4 e=rnd(uint(c.x*7919+c.y*104729+L*131),uint(int(k)+1000));vec2 m=(vec2(c)+e.xy-float(L)*17.3)*cs;vec2 d=x-m;float l=length(d),R=a*.42;if(l>.36||RIP.w>0.&&e.w>RIP.w)continue;float w=.013+.012*a,u=(l-R)/w;if(abs(u)>3.)continue;
 if(gap(vec3(m.x,0.,m.y))>.5)continue;vec4 h,n;if(rainmap(vec3(m.x,0.,m.y),h,n)&&h.w>.5&&h.y>.03)continue;float A=exp(-a*4.2)*smoothstep(.36,.2,l)*(.5+e.z);g+=d/max(l,1e-3)*A*sin(u*2.6)*exp(-u*u*.5);cr+=A*exp(-u*u*1.2);}}return g;}
void main(){vec4 a=texture(gn,uv);vec3 hz=vec3(0);vec2 q=4./RES;for(int i=-1;i<2;i++)for(int j=-1;j<2;j++)hz+=texture(hzt,uv+vec2(i,j)*q).rgb;hz/=9.;vec3 c=hz;
 if(a.w<.5){o=vec4(texture(gz,uv).x<9e3?c*.10:c+SKY,1);return;}vec3 p=texture(gp,uv).xyz,v=normalize(cam-p),n=a.xyz;int m=int(a.w+.5);
 if(m==1){float cr;vec2 g=RIP.x>0.?rip(p.xz,cr):vec2(0);float dist=length(cam-p);float at=1./(1.+dist*.03);g+=.06*RIP.y*vec2(vn(vec3(p.xz*2.3,T*.8))-.5,vn(vec3(p.zx*2.1,T*.7+9.))-.5);vec3 N=normalize(vec3(g.x*.55*RIP.x*at,1,g.y*.55*RIP.x*at));float f=.03+.97*pow(1.-max(dot(v,N),0.),5.);
  vec2 su=gl_FragCoord.xy/RES;vec2 of=vec2(dot(N.xz,normalize(vec2(-v.z,v.x)+1e-5)),dot(N.xz,normalize(v.xz+1e-5)));vec3 R=textureLod(mir,vec2(su.x,su.y)+vec2(-of.x,-of.y)*.35,0.).rgb;c+=R*f*(1.+RIP.z);
  vec3 l=vec3(0);for(int i=0;i<NL;i++){vec3 d=int(Lp[i].w)==2?-Ld[i].xyz:Lp[i].xyz-p;float r2=int(Lp[i].w)==2?1.:dot(d,d);d=normalize(d);float at2=1./(r2+Lc[i].w);if(int(Lp[i].w)==1)at2*=smoothstep(Ld[i].w-(1.-Ld[i].w)*.35,Ld[i].w+(1.-Ld[i].w)*.5,dot(-d,Ld[i].xyz));if(at2<1e-5)continue;vec3 h=normalize(d+v);l+=Lc[i].rgb*at2*shad(i,p+vec3(0,.02,0))*(pow(max(dot(N,h),0.),260.)*9.*SPEC.y+abs(dot(g,normalize(d.xz+1e-4)))*.09*RIP.x);}
  c+=l+AMB*cr*.05*RIP.x;}
 else{float st=0.;if(STP.x>0.&&m==9){vec3 an=abs(n);vec2 q=an.z>an.x&&an.z>an.y?p.xy:an.x>an.y?p.zy:p.xz;for(int L=0;L<3;L++){float cs=STP.y*(L==0?1.:L==1?.72:1.35);vec2 k=q/cs+float(L)*7.7;ivec2 b=ivec2(floor(k));vec4 r=rnd(uint(b.x*7919+b.y*104729),uint(L)+50u);vec2 f=fract(k)-.5-(r.xy-.5)*.55;float on=step(.38,r.w)*smoothstep(r.z*.85,r.z*.85+.05,STP.x);float d=length(f),s=max(abs(f.x),abs(f.y));float aw=.018;st+=on*(smoothstep(aw,0.,abs(d-.33))+.6*smoothstep(aw,0.,abs(d-.29))+smoothstep(aw,0.,abs(s-.09)))*(1.-.5*float(L)*.5);}}
  vec3 w=n+.55*(vec3(vn(p*38.),vn(p*38.+9.),vn(p*38.+19.))-.5);w=normalize(w);float wet=1.-.75*dry(p-RD*.05,.12);vec3 l=vec3(0);for(int i=0;i<NL;i++){int ty=int(Lp[i].w);vec3 d=ty==2?-Ld[i].xyz:Lp[i].xyz-p;float r2=ty==2?1.:dot(d,d);d=normalize(d);float at=1./(r2+Lc[i].w);if(ty==1)at*=smoothstep(Ld[i].w-(1.-Ld[i].w)*.35,Ld[i].w+(1.-Ld[i].w)*.5,dot(-d,Ld[i].xyz));if(at<1e-5)continue;vec3 h=normalize(d+v);float nl=max(dot(n,d),0.);float s=shad(i,p+n*.03);l+=Lc[i].rgb*at*s*(SPEC.x*nl+SPEC.z*wet*pow(max(dot(w,h),0.),50.)*step(0.,dot(n,d)+.15));}
  c+=(l+AMB*SPEC.x*.3)*MT[m].rgb;c+=vec3(1.,.62,.22)*st*(dot(l,vec3(.4))*2.2+STP.z);}
 o=vec4(c,1);}'''
DROPS = r'''
uniform vec3 BC,BH,DC; uniform float VEL,RAD,KILL; uniform int SD;
//WARP
void main(){uint id=uint(gl_InstanceID);vec4 r=rnd(id,uint(SD)),r2=rnd(id,uint(SD)+991u);float v=VEL*(.82+.36*r.w);vec3 lo=BC-BH,sz=2.*BH;vec3 q=r.xyz*sz+RD*v*TAU;q=lo+mod(q-lo,sz);vec3 s=RD*v*DTAU;float rad=RAD*(.6+.9*r2.x*r2.x);vec3 c=DC;
 vec3 e=min(q-lo,lo+sz-q)/BH;float ed=smoothstep(0.,.12,min(min(e.x,e.y),e.z));
 warp(id,r2,q,s,rad,c);if(FLIP>.5&&q.y<0.){emit(q,q,0.,vec3(0));return;}if(KILL>.5&&dry(q,.0)>.5){emit(q,q,0.,vec3(0));return;}
 emit(q,q+s,rad,c*ed*lit(q,1.,1.));}'''
SPLASH = r'''
uniform int WHICH; uniform float RAD,PER,AMP,WB;
void main(){uint id=uint(gl_InstanceID);uint j=id%7u,e=id/7u;vec4 r=rnd(e,uint(WHICH)*31u+5u);float per=PER*(.7+.6*r.x),ph=TAU/per+r.y*7.,k=floor(ph),a=(ph-k)*per;vec4 h=rnd(e,uint(int(k)+70000)+uint(WHICH)*9u);vec4 x=rnd(id,uint(int(k)+9000));vec2 u=h.xy;
 vec4 hp=WHICH==1?texture(rpB,u):texture(rpA,u),hn=WHICH==1?texture(rnB,u):texture(rnA,u);bool wt=int(hn.w+.5)==1;vec2 bq=abs((RB*vec4(hp.xyz,1)).xy);float fe=smoothstep(.98,.62,max(bq.x,bq.y));if(hp.w<.5||(WHICH==1&&((wt&&WB<.5)||h.z>fe))||(WHICH==0&&(!wt||WB>.5)&&h.z<fe)){emit(cam,cam,0.,vec3(0));return;}
 vec3 n=hn.xyz;int m=int(hn.w+.5);vec3 t=normalize(cross(n,vec3(.31,.2,.93))),b=cross(n,t);float an=x.x*6.283,sp=AMP*(m==1?.8:1.)*(.35+x.y*x.y*1.6);vec3 v=n*(m==1?1.5:.9)*sp*(.5+x.w)+(t*cos(an)+b*sin(an))*sp*(m==1?.35:.85);
 if(gap(hp.xyz)>.5){emit(cam,cam,0.,vec3(0));return;}vec3 p=hp.xyz+n*.004+v*a+vec3(0,-4.9*a*a,0);if(p.y<0.&&m==1||FLIP>.5&&p.y<0.){emit(cam,cam,0.,vec3(0));return;}vec3 vv=v+vec3(0,-9.8*a,0);float f=(1.-a/per);f*=f;
 emit(p,p+vv*DTAU,RAD*(.4+x.z*x.z),f*MT[m].rgb*MT[m].w*lit(p,1.,1.));}'''
BEADS = r'''
struct Bd{vec4 p,n,i,w;}; layout(std430,binding=2) readonly buffer BD{Bd P[];}; uniform int BASE,NB; uniform float RAD,BR,SL; uniform vec4 BX,WIND;
void main(){int b=gl_InstanceID%NB,id=BASE+gl_InstanceID/NB;Bd q=P[b];vec4 r=rnd(uint(b),uint(id)*13u+3u);float per=.5+.9*r.x,ph=TAU/per+r.y*5.,k=floor(ph),a=(ph-k);vec3 p=q.p.xyz,n=q.n.xyz;place(id,p,n,uvec4(q.i),q.w);vec3 g=vec3(0,-1,0);g-=n*dot(g,n);
 p+=n*.004+g*SL*a*per*(.4+r.z);float bl=0.;vec3 bv=vec3(0);if(BX.x>0.){float t0=BX.y*vn(p*1.3+vec3(I[id].q.w*7.))+BX.z*r.w,tt=max(BX.x-t0,0.);bl=tt;vec3 c1=curl(p*.8+vec3(tt*.6))*1.6+curl(p*2.7)*.6;bv=n*(.5+2.2*r.x)+WIND.xyz*(.4+r.z*1.2)+c1;p+=bv*(1.-exp(-tt*1.4))/1.4+vec3(0,-WIND.w*tt*tt,0);if(p.y<0.)p.y=.01;}if(FLIP>.5&&p.y<0.){emit(p,p,0.,vec3(0));return;}vec3 v=normalize(cam-p);float up=smoothstep(-.35,.6,dot(n,-RD)),d=dry(p+n*.02-RD*.05,.10);float rim=pow(1.-abs(dot(n,v)),2.);float w=mix(1.,.22,d)*(.3+.7*up)*(.35+1.6*rim)*(1.-gap(p));int m=I[id].k.x;
 if(bl>0.)w=mix(w,.9,min(bl*3.,1.))*exp(-bl*.55);emit(p,p+g*SL*DTAU*(.4+r.z)*2.+bv*DTAU*step(1e-4,bl)*exp(-bl*1.4),RAD*(.5+r.w),BR*w*mix(sin(a*3.1416),.22,min(bl*3.,1.))*MT[m].rgb*lit(p+n*.01,1.,.8)*(.5+I[id].q.z));}'''
PTS = r'''
layout(std430,binding=3) readonly buffer BP{float Q[];}; uniform float LK; /* LK 0: own light, 1: lit by the scene */
void main(){int i=gl_InstanceID*10;vec3 a=vec3(Q[i],Q[i+1],Q[i+2]),b=vec3(Q[i+3],Q[i+4],Q[i+5]),c=vec3(Q[i+7],Q[i+8],Q[i+9]);if(FLIP>.5&&a.y<0.)c=vec3(0);emit(a,b,abs(Q[i+6]),c*(LK>0.?mix(vec3(1),lit(a,1.,1.),LK):vec3(1)));if(Q[i+6]<0.)vk.z=0.;}'''
FIRE = r'''
uniform vec3 FP,FS,FC; uniform float FI,RAD; uniform int FM;
void main(){uint id=uint(gl_InstanceID);vec4 r=rnd(id,901u),q=rnd(id,902u);float sk=FM==1?0.:FM==2?1.:step(.72,q.z);float life=mix(.55+.75*r.x,1.6+3.2*r.x,sk),ph=T/life+r.y,a=fract(ph);vec4 e=rnd(id,uint(int(floor(ph)))+40u);float an=e.x*6.283,R=sqrt(e.y)*FS.x;
 vec3 p;vec3 s;float t=a*life;if(sk<.5){float h=a*FS.y*(.45+.75*(1.-R/FS.x))*(.6+.8*e.z);float w=mix(1.,.12,pow(a,.8));p=FP+vec3(cos(an)*R*w,h,sin(an)*R*w);vec3 n=curl(vec3(p.x,p.y-T*2.4,p.z)*(1.5/FS.x))*FS.x*.20*a;p+=n;s=vec3(n.x*.8,FS.y*1.5,n.z*.8)*.02;}
 else{p=FP+vec3(cos(an)*R*.7,.2,sin(an)*R*.7);p.y+=t*FS.z*(.6+.8*e.z);vec3 n=curl(p*.33+vec3(0,-T*.5,0))*1.5+curl(p*.9+vec3(5,-T*1.1,0))*.5;p+=n*t*.55;s=(vec3(0,FS.z,0)+n)*.016;}
 float heat=1.-a;vec3 c=mix(FC*vec3(1.,.35,.2),mix(FC,vec3(1.,.8,.5),.35),heat)*FI;c*=sk>.5?3.2*heat*(.6+.4*sin(T*30.*q.x+q.y*9.)):heat*sin(min(a*9.,1.57));if(FLIP>.5&&p.y<0.)c=vec3(0);
 emit(p,p+s,RAD*(sk>.5?.62+.5*q.w:1.+1.4*q.w),c);}'''
FINAL = r'''
in vec2 uv; out vec3 o; uniform sampler2D t,b,ly; uniform float EXPO,BLOOM,T,FADE,SAT,CON; uniform vec3 LIFT; uniform vec2 RES;
float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
vec3 fil(vec3 x){x*=.6;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec2 d=uv-.5;float r2=dot(d,d);vec2 ca=d*r2*.0035;vec3 c=min(max(vec3(texture(t,uv+ca).r,texture(t,uv).g,texture(t,uv-ca).b),0.),vec3(4000.));c=mix(c,texture(b,uv).rgb,BLOOM);c*=EXPO*(1.-r2*.75);c=max(c,0.);float l=dot(c,vec3(.25,.65,.1));c=max(mix(vec3(l),c,SAT),0.);c=fil(c);c=pow(c,vec3(1./2.2));c=mix(vec3(.18),c,CON);c=max(c,0.)+LIFT;
 float g=h(gl_FragCoord.xy+fract(T*7.13)*311.)-.5;c+=g*.028*(1.-.5*c);c*=FADE;vec4 L=texture(ly,vec2(uv.x,1.-uv.y));c=mix(c,L.rgb,L.a);o=clamp(c+(h(gl_FragCoord.xy*1.7+T)-.5)/255.,0.,1.);}'''
