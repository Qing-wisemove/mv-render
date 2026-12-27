"""Offline shader renderer for the film.
Each scene is one fragment shader. A frame is the mean of N jittered sub-frames (anti-aliasing
and motion blur), then bloom, tone curve and grain. Two scenes can overlap in a dissolve."""
import os, numpy as np, moderngl

D = os.path.dirname(os.path.abspath(__file__))
FPS = 24
VS = '#version 430\nout vec2 uv; void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0,1);}'

FS_BRIGHT = '''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a; uniform vec2 px; uniform float first;
void main(){vec3 s=vec3(0);
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec3 c=texture(a,uv+vec2(x,y)*px).rgb; float w=(2.-abs(float(x)))*(2.-abs(float(y)));
  if(first>.5){float l=max(c.r,max(c.g,c.b)); c*=smoothstep(.55,1.6,l); c=min(c,vec3(24.));} s+=c*w;}
 o=vec4(s/16.,1);}'''
FS_UP = '''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a,b; uniform vec2 px; uniform float k;
void main(){vec3 s=vec3(0); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)s+=texture(a,uv+vec2(x,y)*px).rgb*(2.-abs(float(x)))*(2.-abs(float(y)));
 o=vec4(texture(b,uv).rgb+k*s/16.,1);}'''
FS_GRADE = '''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a,b; uniform float T,expo,bloom,vig,sat,asp; uniform vec3 lift,tint; uniform sampler2D br; uniform vec4 sun; uniform vec3 suc; // sun: x,y in half heights, shafts, flare
float hs(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
float hs3(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(vec3(i,1.)),hs(vec3(i+vec2(1,0),1.)),f.x),mix(hs(vec3(i+vec2(0,1),1.)),hs(vec3(i+vec2(1,1),1.)),f.x),f.y);}
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec3 c=texture(a,uv).rgb+bloom*texture(b,uv).rgb; vec2 q=(uv-.5)*vec2(asp,1.);
 if(sun.z+sun.w>.001){vec2 sp=sun.xy*.5/vec2(asp,1.)+.5; vec2 dv=(sp-uv)*.93/44.; float jt=hs(vec3(floor(gl_FragCoord.xy),T*24.+3.)); vec2 u=uv+dv*jt; vec3 ray=vec3(0); float w=1.,ws=0.; for(int i=0;i<44;i++){ray+=min(texture(br,clamp(u,.002,.998)).rgb,vec3(5.))*w; ws+=w; w*=.962; u+=dv;} ray/=ws; vec2 d=(uv-sp)*vec2(asp,1.); float an=atan(d.y,d.x),l=length(d); float fan=.62+.75*hs3(vec2(an*5.+T*.10,T*.20))*hs3(vec2(an*13.-T*.23,l*1.5-T*.35)); c+=ray*suc*sun.z*fan*2.6;
  float vis=dot(texture(br,clamp(sp,.004,.996)).rgb,vec3(.33)); vis=max(smoothstep(.02,.9,vis),step(1.005,sun.w)*smoothstep(1.02,1.5,sun.w)*1.3); float f=sun.w*vis; c+=suc*f*(exp(-d.y*d.y*9000.)*exp(-abs(d.x)*2.6)*.55*vec3(.62,.82,1.25)+.0011/(l*l+.0016)*(.6+.4*pow(abs(cos(an*3.+.3)),18.))+pow(abs(cos(an*3.+.3)),60.)*exp(-l*7.)*.55);
  for(int i=0;i<5;i++){float k=float(i); vec2 g=(uv-.5)*vec2(asp,1.)+(sp-.5)*vec2(asp,1.)*(.35+.42*k); float rr=.020+.022*k,z=length(g); vec3 gc=.5+.5*cos(vec3(0.,2.1,4.2)+k*1.7); c+=suc*gc*f*(smoothstep(rr,rr*.86,z)*.007+exp(-pow((z-rr)/(.10*rr),2.))*.011);}}
 c*=expo*(1.-vig*smoothstep(.35,1.15,length(q)));
 c=c*tint+lift; float l=dot(c,vec3(.2126,.7152,.0722)); c=max(mix(vec3(l),c,sat),0.);
 c=pow(aces(c),vec3(1./2.2)); vec2 g=floor(gl_FragCoord.xy); float n=hs(vec3(g,T*24.))+hs(vec3(g+91.,T*24.+7.))-1.;
 c+=n*(.009+.0105*(1.-clamp(l,0.,1.))); o=vec4(clamp(c,0.,1.),1);}'''
FS_MIX = '''#version 430
in vec2 uv; out vec4 o; uniform sampler2D a; uniform float w; void main(){vec3 c=texture(a,uv).rgb; if(any(isnan(c))||any(isinf(c)))c=vec3(0); o=vec4(c*w,1);}'''

VS_GAL = """#version 430
in vec3 a; in vec3 b; in vec4 k; uniform mat3 V; uniform vec3 Eye; uniform vec2 J,R; uniform float m,F,gain; out vec3 col;
void main(){vec3 q=V*(mix(a,b,m)-Eye); if(q.z<.05){gl_Position=vec4(9);return;} vec2 p=q.xy/q.z*F; gl_Position=vec4(p.x*R.y/R.x+J.x*2./R.x,p.y+J.y*2./R.y,0,1);
 float px=R.y/1080.,w=smoothstep(.05,.72,k.x+.25*(k.z-.5)); bool soft=k.z<.085; float br=.0085+k.w*.42,s=(1.25+2.0*k.w)*px;
 // gold heart with azure and violet arms; rose heart with teal and magenta arms: whoever changes sides keeps its colour
 float u=fract(k.z*37.7); vec3 c0=mix(vec3(1.,.74,.40),mix(vec3(.26,.56,1.),vec3(.52,.36,1.),smoothstep(.35,.95,u)),w),c1=mix(vec3(1.,.50,.48),mix(vec3(.16,.86,.84),vec3(.95,.30,.78),smoothstep(.40,.95,u)),w); vec3 h=k.y<.5?c0:c1; if(k.z>.968&&k.x>.25)h=(k.y<.5?vec3(1.,.40,.55):vec3(1.,.62,.36))*2.2; h=pow(h,vec3(1.35)); h=mix(h,vec3(dot(h,vec3(.33)))*1.2,.45*smoothstep(.3,1.,k.w));
 if(soft){s=clamp((16.+30.*u)*px*3.2/q.z,4.,90.*px); br=.0030*smoothstep(1.7,.25,k.x)*(.35+.65*smoothstep(.02,.35,k.x));} gl_PointSize=max(s,1.); if(!soft)br*=min(s*s,1.); col=h*br*gain;}"""
FS_GAL = """#version 430
in vec3 col; out vec4 o; void main(){vec2 q=gl_PointCoord*2.-1.; float d=dot(q,q); o=vec4(col*exp(-d*1.6)*smoothstep(1.,.45,d),1);}"""
VS_FLOE = """#version 430
in vec4 v; in vec4 t; uniform vec2 R,J; uniform float zoom,turn,grow; out vec4 q; void main(){vec2 l=v.xy*(1.+grow*(v.z>0.?0.:1.)*(.045/max(length(v.xy),.05))); float s=sin(t.z),c=cos(t.z); vec2 p=vec2(l.x*c-l.y*s,l.x*s+l.y*c)+t.xy; float a=sin(turn),b=cos(turn); p=vec2(p.x*b+p.y*a,-p.x*a+p.y*b)/zoom; q=vec4(v.z,v.xy,v.w+1.); gl_Position=vec4(p.x*R.y/R.x+J.x*2./R.x,p.y+J.y*2./R.y,0,1);}"""
FS_FLOE = """#version 430
in vec4 q; out vec4 o; uniform float grow; void main(){o=grow>0.?vec4(-.0001,0.,0.,-1.):q;}"""
VS_WEB = """#version 430
in vec3 a; in vec3 b; in vec4 k; uniform vec3 Eye; uniform vec2 J,R,Bp; uniform float Dg,g,F,gain,S,tilt,spin,roll; out vec3 col;
mat2 rt(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
void main(){vec3 x=a+b*Dg; vec3 r=x-Eye; r.xy=mod(r.xy+1.,2.)-1.; r.z=mod(r.z,2.); r.xy=rt(roll)*r.xy; float e=clamp((g*1.75-.75*k.w)/1.,0.,1.); e=e*e*(3.-2.*e);
 vec2 s=rt(-spin)*k.xy; s.y*=cos(tilt); s=rt(-.35)*s*S+Bp; float vis=smoothstep(.10,.42,r.z)*(1.-smoothstep(.85,1.62,r.z)); vec2 p=r.xy/max(r.z,.03)*F; p=clamp(p,-4.,4.); p=rt((1.-e)*e*1.6)*p; p=mix(p,s,e); vis=mix(vis,1.,e*e);
 float d=k.z; float px=R.y/1080.; float sz=mix(clamp(.95/max(r.z,.05),1.,2.2),1.25,e)*px; gl_PointSize=max(sz,1.); float br=mix(.016+.62*smoothstep(.30,.46,d)*(1.-.72*smoothstep(.74,.86,d)),.055*(.45+.55*e),e)*min(sz*sz,1.)/max(1.,sz*.6); br*=1.+22.*step(.9965,k.w)*mix(d*.25,.35,e)+1.2*e*(1.-e)*4.;
 vec3 h=mix(vec3(.16,.34,.95),vec3(.62,.82,1.),smoothstep(.15,.75,d)); h=mix(h,vec3(1.,.86,.66),smoothstep(.74,.86,d)); h=mix(h,vec3(.62,.82,1.),e); col=h*br*vis*gain; gl_Position=vis*gain<=.0001?vec4(9):vec4(p.x*R.y/R.x+J.x*2./R.x,p.y+J.y*2./R.y,0,1);}"""
VS_TXT = """#version 430
in vec4 a; in vec4 b; in vec4 c; in vec4 d; uniform vec2 R; uniform float cells; out vec2 q; out vec2 cell; out vec4 k; flat out vec4 st; // a=x,y,size,rot b=cell,alpha,reveal,style c=seed,flip,sx,sy d=rgb,dark
flat out vec4 dd; void main(){vec2 g=vec2(gl_VertexID&1,gl_VertexID>>1)*2.-1.; q=g*1.5; vec2 p=q*a.z*c.zw; float s=sin(a.w),o=cos(a.w); p=vec2(p.x*o-p.y*s,p.x*s+p.y*o)+a.xy; gl_Position=vec4(p.x*R.y/R.x,p.y,0,1); cell=vec2(mod(b.x,cells),floor(b.x/cells)); st=vec4(b.yzw,c.x); k=vec4(p,c.y,a.z); dd=d;}"""
FS_TXT = """#version 430
in vec2 q; in vec2 cell; in vec4 k; flat in vec4 st; flat in vec4 dd; out vec4 o; uniform sampler2D at; uniform float cells,T; uniform int dark;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);} float n(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
vec2 S(vec2 u){vec2 v=u/1.5*.5+.5; if(any(lessThan(v,vec2(.004)))||any(greaterThan(v,vec2(.996))))return vec2(0); vec2 w=smoothstep(vec2(0.),vec2(.09),v)*smoothstep(vec2(1.),vec2(.91),v); vec2 r=textureLod(at,(cell+vec2(v.x,1.-v.y))/cells,clamp(log2(fwidth(u.x)*64.),0.,2.)).rg; return vec2(r.r,r.g*w.x*w.y);}
void main(){float al=st.x,rv=st.y,sd=st.w; int s=int(st.z+.5); vec2 u=q; if(k.z>.5)u.y=-u.y;
 if(dark==1&&dd.w>8.){o=vec4(0,0,0,S(u).r*al*(.30+.65*rv)); return;} if(dark==1){float m=S(u).g; o=vec4(0,0,0,min(m*dd.w,1.)*al*smoothstep(0.,.6,rv)); return;}
 float m=0.,g=S(u).g; vec3 c=dd.rgb;
 if(s==0){u.x+=(1.-rv)*.10*sin(u.y*9.+T*3.+sd); m=S(u).r*rv; }
 else if(s==1){ // a word in still water: slow wide waves, softer and more broken the deeper it lies
  float dep=clamp((u.y+1.)*.5,0.,1.); float y=k.y*1.; float w1=n(vec2(k.x*2.6+sd*.0,y*15.+T*.75))-.5,w2=n(vec2(k.x*6.+3.,y*38.-T*1.25))-.5; vec2 dx=vec2((w1*.30+w2*.13)*(.45+.75*dep),(w2*.10)*(.4+dep)); float bl=.030+.075*dep; float a0=S(u+dx).r,a1=S(u+dx+vec2(.012,bl)).r,a2=S(u+dx-vec2(.012,bl)).r,a3=S(u+dx+vec2(0.,bl*2.)).r,a4=S(u+dx-vec2(0.,bl*2.)).r; m=(a0*.36+(a1+a2)*.22+(a3+a4)*.10)*rv; m*=mix(1.05,.62,dep)*(.80+.42*smoothstep(.30,.72,n(vec2(k.x*4.,y*52.-T*1.6)))); }
 else if(s==2){float w=n(u*13.+sd*7.); vec2 v=u+(vec2(n(u*5.+sd),n(u*5.+sd+9.))-.5)*(1.-rv)*1.3; m=S(v).r*smoothstep(w-.12,w+.12,rv*1.25-.1); m*=.80+.55*step(.78,h(floor(u*46.)+floor(T*3.+h(floor(u*46.))*7.))); }
 else if(s==3){float w=n(u*7.+sd*3.)*.6+n(u*21.+sd)*.4; float e=rv*1.3-.12-w; m=S(u).r*smoothstep(-.05,.06,e); m*=.82+.30*n(u*30.+sd); c+=vec3(.5,.7,.9)*exp(-e*e*140.)*S(u).r*(1.-rv)*2.; }
 else if(s==4){m=S(u).r*(.50+.50*rv); c*=1.+1.6*exp(-pow((rv-.65)*4.,2.)); }
 else if(s==6){float wet=fract(sd),id=floor(sd); float base=S(u).r; float run=0.; for(int i=1;i<9;i++){float f=float(i)/8.; float col=floor(u.x*15.)+id*17.; float L=wet*(.15+.95*pow(h(vec2(col,3.)),3.)); vec2 v=u+vec2(.012*sin(u.y*9.+col),f*L); run=max(run,S(v).r*(1.-f*.75)*step(.35,h(vec2(col,7.)))); } float slide=fract(h(vec2(floor(u.x*15.)+id*17.,1.))+T*.55); m=max(base*(1.-.30*wet*n(u*vec2(16.,5.)+vec2(0.,T*1.5))),run*.85*wet*(.55+.45*sin(u.y*24.+T*7.+slide*6.))); m*=rv; c*=1.+.5*wet*pow(n(u*vec2(22.,9.)+vec2(0.,T*2.)),3.); }
 else if(s==7){float e1=S(u+vec2(-.035,.035)).r,e2=S(u+vec2(.035,-.035)).r,b0=S(u).r; m=b0*.62+max(e2-b0,0.)*1.0+max(b0-e1,0.)*.45; m*=rv; }
 else {float w=n(u*9.+sd*5.); float b=1.-rv; vec2 v=u; v.x+=b*b*(1.2+2.*w); v.y-=b*b*(w-.4)*.8; m=S(v).r*smoothstep(b*1.1-.1,b*1.1+.05,w+.05*step(b,.01)); }
 o=vec4((c*m+dd.rgb*g*.10*rv)*al,0);}"""


class Engine:
    def __init__(s, W, H, backend=None):
        s.c = c = moderngl.create_standalone_context(require=430, **({'backend': backend} if backend else {}))
        s.gpu, s.W, s.H = c.info['GL_RENDERER'], W, H
        s.common = open(D + '/common.glsl', encoding='utf8').read()
        s.prog, s.tex = {}, {}
        s.vao = {}
        s.acc = s._rt(W, H); s.sum = s._rt(W, H)
        s.out = c.framebuffer([c.texture((W, H), 4)])
        s.mips = []; w, h = W, H
        for _ in range(7):
            w, h = max(w // 2, 2), max(h // 2, 2); s.mips.append((s._rt(w, h), s._rt(w, h), w, h))
        for n, f in dict(bright=FS_BRIGHT, up=FS_UP, grade=FS_GRADE, mix=FS_MIX).items(): s._make(n, f)

    def _rt(s, w, h):
        t = s.c.texture((w, h), 4, dtype='f4'); t.repeat_x = t.repeat_y = False; return s.c.framebuffer([t])

    def _make(s, name, src):
        p = s.c.program(vertex_shader=VS, fragment_shader=src); s.prog[name] = p; s.vao[name] = s.c.vertex_array(p, []); return p

    def scene(s, name):
        if name not in s.prog:
            src = open(f'{D}/sc_{name}.glsl', encoding='utf8').read()
            s._make(name, s.common + '\n#line 1\n' + src.replace('//#peng', open(D + '/peng.glsl', encoding='utf8').read()))
        return s.prog[name]

    def texture(s, name, arr, repeat=False, mip=True):
        """arr: HxW or HxWxC uint8/float32, first row = bottom of the picture."""
        arr = np.ascontiguousarray(arr); h, w = arr.shape[:2]; n = 1 if arr.ndim == 2 else arr.shape[2]
        t = s.c.texture((w, h), n, arr.tobytes(), alignment=1, dtype='f1' if arr.dtype == np.uint8 else 'f4')
        t.repeat_x = t.repeat_y = repeat
        if mip: t.build_mipmaps(); t.filter = (moderngl.LINEAR_MIPMAP_LINEAR, moderngl.LINEAR)
        if name in s.tex: s.tex[name].release()
        s.tex[name] = t; return t

    def load_gal(s, f):
        z = np.load(f); s.gS, s.gC = z['S'], z['C']; n = s.gS.shape[1]; s.gp = s.c.program(vertex_shader=VS_GAL, fragment_shader=FS_GAL)
        s.ga, s.gb = s.c.buffer(reserve=n * 12), s.c.buffer(reserve=n * 12); s.gi = -1
        s.gv = s.c.vertex_array(s.gp, [(s.ga, '3f', 'a'), (s.gb, '3f', 'b'), (s.c.buffer(z['k'].tobytes()), '4f', 'k')])

    def load_floe(s, f):
        z = np.load(f); s.fP, s.fvb, s.fh = z['P'], z['v'], z['hits']; s.fid = s.fvb[:, 3].astype(int); s.fp = s.c.program(vertex_shader=VS_FLOE, fragment_shader=FS_FLOE)
        s.ft = s.c.buffer(reserve=len(s.fvb) * 16); s.fv = s.c.vertex_array(s.fp, [(s.c.buffer(s.fvb.tobytes()), '4f', 'v'), (s.ft, '4f', 't')]); s.fr = s._rt(s.W, s.H); s.fr.color_attachments[0].filter = (moderngl.NEAREST, moderngl.NEAREST)

    def draw_floe(s, t, zoom, turn, J):
        f = min(max((t - 153.5) * 24, 0), len(s.fP) - 1.001); i = int(f); P = s.fP[i] + (s.fP[i + 1] - s.fP[i]) * (f - i); T = np.zeros((len(s.fid), 4), 'f4'); T[:, :3] = P[s.fid]; s.ft.write(T.tobytes())
        s.fr.use(); s.c.clear(0, 0, 0, 0); s.c.disable(moderngl.BLEND)
        for g in (1., 0.): s._set(s.fp, dict(R=(s.W, s.H), J=J, zoom=zoom, turn=turn, grow=g)); s.fv.render(moderngl.TRIANGLES)
        return P[0], P[1]

    def load_web(s, f):
        z = np.load(f); s.wp = s.c.program(vertex_shader=VS_WEB, fragment_shader=FS_GAL); s.wv = s.c.vertex_array(s.wp, [(s.c.buffer(z['base'].tobytes()), '3f', 'a'), (s.c.buffer(z['disp'].tobytes()), '3f', 'b'), (s.c.buffer(z['seat'].tobytes()), '4f', 'k')])

    def draw_web(s, u, J):
        s._set(s.wp, dict(u, J=J, R=(s.W, s.H))); s.c.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE); s.c.blend_func = moderngl.ONE, moderngl.ONE; s.wv.render(moderngl.POINTS); s.c.disable(moderngl.BLEND)

    def draw_gal(s, f, eye, V, F, gain, J):
        f = min(max(f, 0), len(s.gS) - 1.001); i = int(f)
        if i != s.gi: s.ga.write(s.gS[i].astype('f4').tobytes()); s.gb.write(s.gS[i + 1].astype('f4').tobytes()); s.gi = i
        p = s.gp; p['V'].write(V.T.astype('f4').tobytes()); s._set(p, dict(Eye=eye, J=J, R=(s.W, s.H), m=f - i, F=F, gain=gain))
        s.c.enable(moderngl.BLEND | moderngl.PROGRAM_POINT_SIZE); s.c.blend_func = moderngl.ONE, moderngl.ONE; s.gv.render(moderngl.POINTS); s.c.disable(moderngl.BLEND)

    def load_text(s, atlas, cells):
        s.at = s.texture('atlas', atlas); s.cells = cells; s.tp = s.c.program(vertex_shader=VS_TXT, fragment_shader=FS_TXT); s.tb = s.c.buffer(reserve=600 * 64)
        s.tv = s.c.vertex_array(s.tp, [(s.tb, '4f 4f 4f 4f/i', 'a', 'b', 'c', 'd')])

    def draw_text(s, Q, t):
        if not len(Q): return
        Q = np.asarray(Q, 'f4')[:600]; s.tb.write(Q.tobytes()); s.sum.use(); s.c.enable(moderngl.BLEND)
        for d in (1, 0):
            s.c.blend_func = (moderngl.ZERO, moderngl.ONE_MINUS_SRC_ALPHA) if d else (moderngl.ONE, moderngl.ONE)
            s._set(s.tp, dict(at=s.at, cells=float(s.cells), T=t, R=(s.W, s.H), dark=d)); s.tv.render(moderngl.TRIANGLE_STRIP, 4, instances=len(Q))
        s.c.disable(moderngl.BLEND)

    def bake(s, name, scene, u, t, w=1536, h=864, n=12):
        """Draw one still of a shot into a texture (the photograph)."""
        f = s._rt(w, h); g = s._rt(w, h); g.clear(); p = s.scene(scene)
        for i in range(n):
            f.use(); s.c.disable(moderngl.BLEND); s._set(p, dict(u, T=t, R=(w, h), J=(((i + .5) / n) - .5, (i * .618 + .5) % 1. - .5), SI=float(i), FR=0., Zq=0.)); s.vao[scene].render(moderngl.TRIANGLES, 3)
            g.use(); s.c.enable(moderngl.BLEND); s.c.blend_func = moderngl.ONE, moderngl.ONE; s._set(s.prog['mix'], dict(a=f.color_attachments[0], w=1. / n)); s.vao['mix'].render(moderngl.TRIANGLES, 3)
        s.c.disable(moderngl.BLEND); s.tex[name] = g.color_attachments[0]

    def _set(s, p, u):
        unit = 0
        for k, v in u.items():
            if k not in p: continue
            if isinstance(v, (moderngl.Texture, moderngl.TextureCube)): v.use(unit); p[k] = unit; unit += 1
            elif isinstance(v, np.ndarray) and v.ndim == 2 and v.shape == (3, 3): p[k].write(v.T.astype('f4').tobytes())
            else: p[k] = tuple(v) if isinstance(v, (list, np.ndarray)) else v

    def frame(s, layers, t, N, grade, jseed=0, text=()):
        """layers: list of (scene name, uniforms(t) -> dict, weight)."""
        c = s.c; s.sum.clear(); c.disable(moderngl.BLEND)
        for i in range(N):
            j = ((i + .5) / N + .37) % 1., (i * .61803399 + .5) % 1.
            tt = t + (i + .5) / N * .5 / FPS                       # 180 degree shutter
            for name, fu, w in layers:
                if w <= 0: continue
                p = s.scene(name); u = fu(tt)
                if 'FLOE' in u: s.draw_floe(*u['FLOE'], (-(j[0] - .5 + u.get('PAN', (0., 0.))[0] * s.H / 2), -(j[1] - .5 + u.get('PAN', (0., 0.))[1] * s.H / 2))); u['icem'] = s.fr.color_attachments[0]
                s.acc.use()
                ox, oy = u.get('PAN', (0., 0.)); jj = (j[0] - .5 + ox * s.H / 2, j[1] - .5 + oy * s.H / 2); u.setdefault('Zq', 0.); u.setdefault('Wp', (0., 0., 0., 1.))
                s._set(p, dict(u, T=tt, R=(s.W, s.H), J=jj, SI=float(i), FR=float(round(t * FPS) + jseed)))
                s.vao[name].render(moderngl.TRIANGLES, 3)
                if 'GAL' in u: s.draw_gal(*u['GAL'], (-jj[0], -jj[1]))
                if 'WEB' in u: s.draw_web(u['WEB'], (-jj[0], -jj[1]))
                s.sum.use(); c.enable(moderngl.BLEND); c.blend_func = moderngl.ONE, moderngl.ONE
                s._set(s.prog['mix'], dict(a=s.acc.color_attachments[0], w=w / N)); s.vao['mix'].render(moderngl.TRIANGLES, 3); c.disable(moderngl.BLEND)
        s.draw_text(text, t)
        src, pw, ph = s.sum.color_attachments[0], s.W, s.H
        for k, (a, b, w, h) in enumerate(s.mips):
            a.use(); s._set(s.prog['bright'], dict(a=src, px=(1 / pw, 1 / ph), first=1. if k == 0 else 0.)); s.vao['bright'].render(moderngl.TRIANGLES, 3)
            src, pw, ph = a.color_attachments[0], w, h
        low = s.mips[-1][0].color_attachments[0]; lw, lh = s.mips[-1][2:]
        for k in range(len(s.mips) - 2, -1, -1):
            a, b, w, h = s.mips[k]; b.use()
            s._set(s.prog['up'], dict(a=low, b=a.color_attachments[0], px=(1 / lw, 1 / lh), k=.85)); s.vao['up'].render(moderngl.TRIANGLES, 3)
            low, lw, lh = b.color_attachments[0], w, h
        s.out.use(); g = dict(expo=1., bloom=.12, vig=.35, sat=1., lift=(0., 0., 0.), tint=(1., 1., 1.), sun=(0., 0., 0., 0.), suc=(1., 1., 1.)); g.update(grade)
        s._set(s.prog['grade'], dict(g, a=s.sum.color_attachments[0], b=low, br=s.mips[1][0].color_attachments[0], T=t, asp=s.W / s.H)); s.vao['grade'].render(moderngl.TRIANGLES, 3)
        im = np.frombuffer(s.out.read(components=3, alignment=1), np.uint8).reshape(s.H, s.W, 3)
        return im[::-1]
