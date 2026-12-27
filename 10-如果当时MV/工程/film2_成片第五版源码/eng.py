"""engine.py : paper-theatre renderer (moderngl). Real folded geometry, two-sided paper that lets light through, shadow map with a jittered light,
accumulated samples for soft shadows, depth of field and motion blur, mirror pass for lacquer water, bloom, light shafts, grade."""
import os, math, numpy as np, moderngl as mg
from PIL import Image
D = os.environ.get('DATA', os.path.dirname(os.path.abspath(__file__))+'/../数据')+'/'
SMF = lambda a, b, x: (lambda u: u*u*(3-2*u))(min(max((x-a)/(b-a), 0.), 1.))
def V(*a): return np.array(a, 'f8')
def nz(v): return v/(np.linalg.norm(v)+1e-12)
def look(e, g, up=(0, 1, 0), roll=0.):
    f = nz(np.asarray(g, float)-e); r = np.cross(f, up); r = nz(r); u = np.cross(r, f)
    if roll: c, s = math.cos(roll), math.sin(roll); r, u = r*c+u*s, u*c-r*s
    m = np.eye(4); m[0, :3], m[1, :3], m[2, :3] = r, u, -f; m[:3, 3] = -m[:3, :3]@e; return m
def persp(fov, asp, n, f):
    k = 1/math.tan(fov/2); m = np.zeros((4, 4)); m[0, 0], m[1, 1], m[2, 2], m[2, 3], m[3, 2] = k/asp, k, (f+n)/(n-f), 2*f*n/(n-f), -1; return m
def ortho(r, n, f): m = np.eye(4); m[0, 0] = m[1, 1] = 1/r; m[2, 2] = -2/(f-n); m[2, 3] = -(f+n)/(f-n); return m
def TRS(t=(0, 0, 0), ry=0., rx=0., rz=0., s=1.):
    cy, sy, cx, sx, cz, sz = math.cos(ry), math.sin(ry), math.cos(rx), math.sin(rx), math.cos(rz), math.sin(rz)
    R = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])@np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])@np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    m = np.eye(4); m[:3, :3] = R*np.asarray(s); m[:3, 3] = t; return m
def frame_m(p, fwd, up=(0, 1, 0), s=1.):
    """object frame: x right, y up, -z forward"""
    f = nz(np.asarray(fwd, float)); r = nz(np.cross(f, up)); u = np.cross(r, f); m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = r*s, u*s, -f*s, p; return m
def hal(i, b):
    f, x = 1., 0.
    while i: f /= b; x += f*(i % b); i //= b
    return x

COMMON = '''#version 430
float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float vn(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(.8,.6,-.6,.8)*p*2.03+7.1;a*=.5;}return s;}
'''
VS = '''#version 430
in vec3 p; in vec3 n; in vec2 t; in vec4 x;
#ifdef INST
in vec4 i0; in vec4 i1; in vec4 i2; in vec4 ix;
#endif
uniform sampler2D ax,an; uniform int nvx,nfr; uniform float cyc;
uniform mat4 VP, M; uniform vec4 clip,fig; uniform float T; uniform vec4 bend;
out vec3 w; out vec3 nn; out vec2 uv; out vec4 xx; out vec4 iv;
vec3 tf(sampler2D s,int f){int k=(f%nfr)*nvx+gl_VertexID;return texelFetch(s,ivec2(k%4096,k/4096),0).xyz;}
void main(){vec3 q=p,m=n;
 if(fig.w>2.5){
#ifdef INST
  float f=fract(T/cyc+ix.w)*float(nfr);int a=int(f);float b=f-float(a);q=mix(tf(ax,a),tf(ax,a+1),b);m=mix(tf(an,a),tf(an,a+1),b);
#endif
 }else if(fig.w>1.5){float ph=0.,am=fig.y;
#ifdef INST
  ph=ix.w*6.2832;
#endif
  float s=clamp(p.z+.5,0.,1.6);float a=T*fig.x+ph-s*3.6;float dx=am*sin(a)*(.12+s*s);float sl=am*(-3.6*cos(a)*(.12+s*s)+2.*s*sin(a));q.x+=dx;m=normalize(vec3(n.x,n.y,n.z-n.x*sl));q.y+=am*.25*sin(a*.5+1.)*s;}
#ifdef INST
 q=vec3(dot(i0,vec4(p,1)),dot(i1,vec4(p,1)),dot(i2,vec4(p,1)));m=vec3(dot(i0.xyz,n),dot(i1.xyz,n),dot(i2.xyz,n));iv=ix;
#else
 iv=vec4(0);
#endif
 if(fig.w>.5&&fig.w<1.5){float y=p.y;q.x+=(sin(T*1.15+fig.x)*.007+sin(T*.53+fig.x*2.)*.005)*y*y;q.y+=sin(T*1.9+fig.x)*.0035*smoothstep(.25,.75,y);float b=smoothstep(.05,.20,p.x*fig.y)*smoothstep(.66,.76,y);q.y+=sin(T*5.2-p.x*24.*fig.y+fig.x)*.013*b*fig.z;q.x+=cos(T*4.1-p.x*17.*fig.y)*.006*b*fig.z;}
 vec4 a=M*vec4(q,1);w=a.xyz;nn=mat3(M)*m;uv=t;xx=x;gl_ClipDistance[0]=dot(clip,vec4(w,1));gl_Position=VP*a;}'''
# materials: 0 leaf (front art / back art), 1 mountain card, 2 plain colour, 3 sprite, 4 squared exercise paper, 5 bamboo, 6 photo wood, 7 lacquer water, 8 speck, 9 sky dome
FS = COMMON+'''
in vec3 w; in vec3 nn; in vec2 uv; in vec4 xx; in vec4 iv; layout(location=0) out vec4 o; layout(location=1) out vec4 g;
uniform mat4 VW; uniform vec3 pal[16]; uniform vec3 pal2[16]; uniform vec4 PL[28]; uniform vec3 PC[28]; uniform int nPL; uniform vec3 spA,spT; uniform vec2 spC; uniform vec4 FG[4]; uniform vec3 FC[4]; uniform sampler2DArray FT; uniform sampler2D ZS; uniform mat4 VPf; uniform float lev; uniform vec3 ftint; uniform float pig; uniform float idn,wet; uniform vec4 pat; uniform int mat; uniform sampler2DArray A,B; uniform sampler2DArray K; uniform sampler2DShadow sh; uniform sampler2D img,mir;
uniform mat4 LV; uniform vec3 eye,Ld,Lc,Sk,Gd,col,Pl,Pc,FogA,FogB; uniform float fogd,fogh,trans,T,seaA,seaB,gold,alpha,emis,layer,artS,soft; uniform vec4 wave; uniform vec4 cook; uniform vec2 RES; uniform vec4 art0; uniform vec4 blot; uniform float mist;
vec3 lin(vec3 c){return c*c*(.7+.3*c);}
vec3 artA(vec2 q){float X=clamp(q.x,2.,37360.);vec3 c=texture(A,vec3(fract(X/4096.),clamp(q.y,2.,1598.)/1600.,floor(X/4096.))).rgb;float m=dot(c,vec3(.35,.5,.15)),y=clamp((min(c.r,c.g)-c.b)*2.2,0.,1.);c=mix(c,m*vec3(1.17,.965,.775),y*.90);float b=clamp((c.b-c.r)*3.,0.,1.);c=mix(c,c*vec3(.72,.92,1.16),b*.7);return lin(c);}
vec3 artB(vec2 q){float X=clamp(q.x,2.,37360.);return lin(texture(B,vec3(fract(X/4096.),clamp(q.y,2.,1598.)/1600.,floor(X/4096.))).rgb);}
float shadow(vec3 p,vec3 L){vec4 c=LV*vec4(p+L*.004*soft,1);vec3 s=c.xyz*.5+.5;if(any(lessThan(s,vec3(0)))||any(greaterThan(s,vec3(1))))return 1.;return texture(sh,vec3(s.xy,s.z-.0006*soft));}
float cookie(vec3 p){if(cook.w<.5)return 1.;vec2 q=p.xz-Ld.xz/Ld.y*p.y;q=mat2(.94,.34,-.34,.94)*q;vec2 f=abs(fract(q/vec2(.95,1.25))-.5);float s=.035;float g=smoothstep(.40+s,.40-s,f.x)*smoothstep(.43+s,.43-s,f.y);g*=smoothstep(cook.x+1.5,cook.x+.9,abs(q.x))*smoothstep(1.9,1.3,abs(q.y));
 vec2 z=p.xz-vec2(-.5,-.55);float a=atan(z.y,z.x)+cook.y,r=length(z);float b=abs(fract(a/6.2832*3.)-.5);float fan=smoothstep(.13,.07,b)*smoothstep(1.6,1.4,r)*smoothstep(.10,.16,r)+smoothstep(.15,.11,r);return g*(1.-.62*clamp(fan,0.,1.)*cook.z);}
float season(vec3 p){float k=seaA;if(wave.w>-90.){float d=length(p-wave.xyz)+.22*wave.w*.12*(fbm(p.xy*3.+p.z*2.)-.5)*4.;k=mix(seaB,seaA,smoothstep(wave.w-.10,wave.w+.02,d));}return k;}
vec3 fogc(vec3 d){float s=max(dot(d,Ld),0.);return mix(FogA,FogB,pow(s,3.)*.85)+FogB*pow(s,40.)*.8;}
float spot(vec3 p){if(spC.x<=0.)return 1.;return smoothstep(spC.x,spC.y,dot(normalize(p-spA),normalize(spT-spA)));}
float fishy(vec2 p,vec4 f){float d=sign(f.z),L=abs(f.z);vec2 q=(p-f.xy)/L;q.x*=d;float s=.5-q.x;q.y+=.05*sin(T*5.+f.w-s*4.)*s*s*2.;float b=length(vec2(q.x*2.0,q.y*(4.3+1.5*smoothstep(-.1,.5,-q.x))))-1.;float tu=clamp((-q.x-.40)/.55,0.,1.);float tl=max(abs(abs(q.y)-(.03+.36*tu))-(.035+.10*tu*(1.2-tu)),max(-q.x-.93+.10*abs(q.y)*4.,q.x+.42));float fn=length(vec2((q.x-.02)/.24,(q.y-.17)/.17))-1.;fn*=.25;float e=.055;float a=smoothstep(e*1.8,-e*3.,b)*(.72+.28*smoothstep(1.,.2,abs(q.x-.05)*2.))*(1.-.45*smoothstep(.10,.03,abs(fract(s*7.)-.5)))*(1.-.6*smoothstep(.035,.015,abs(s-.24-.10*q.y*q.y*9.)));return max(a,.62*max(smoothstep(e*.5,-e*.4,tl),smoothstep(e*.4,-e*.3,fn)))+.13*exp(-max(b,0.)*1.5);}
vec3 lamps(vec3 al,vec3 tc,vec3 N,float wr){vec3 c=vec3(0);for(int i=0;i<nPL;i++){vec3 z=PL[i].xyz-w;float d2=dot(z,z);float r=PL[i].w;if(d2>r*r*36.)continue;z*=inversesqrt(d2+1e-5);float q=dot(N,z);float a=1./(d2+.10*r*r)*smoothstep(36.*r*r,9.*r*r,d2);c+=(al*max((q+wr)/(1.+wr),0.)+tc*max(-q,0.))*PC[i]*a;}return c;}
float nl_(vec3 n){return 0.;}
float flower(vec2 q){q=fract(q)-.5;float r=length(q),a=atan(q.y,q.x);float f=smoothstep(.03,-.01,abs(r-.20-.09*abs(cos(a*2.)))-.012);f=max(f,smoothstep(.075,.055,r));f=max(f,smoothstep(.02,-.005,abs(r-.40)-.006));return f;}
void main(){g=vec4(0,0,0,1);gl_FragDepth=gl_FragCoord.z;
 vec3 V=normalize(eye-w);vec3 N=length(nn)>1e-6?normalize(nn):vec3(0,0,1);bool fr=dot(N,V)>0.;if(!fr)N=-N;vec3 al=vec3(.8),tc=vec3(0);float a=1.,sp=0.,gl=60.,em=0.;float se=0.;float tr=trans;
 if(mat==9){vec3 d=-V;vec3 c=fogc(d);float s=max(dot(d,Ld),0.);c+=Lc*(smoothstep(.9993,.9997,s)*2.5+pow(s,900.)*.5)*emis;c*=.93+.14*fbm(d.xy*vec2(3.,9.)+3.);o=vec4(c,1);return;}
 vec3 nv=mat3(VW)*N;g=vec4(nv.xy*.5+.5,idn,1);
 if(mat==14){float r=length(uv-.5)*2.;float k=pow(max(1.-r,0.),2.2);g=vec4(0);o=vec4(iv.rgb*k*iv.w*alpha,0.);return;}
 if(mat==15){float y=uv.y;float e=exp(-pow((uv.x*2.-1.)*1.7,2.))-.055;g=vec4(0);o=vec4(col*alpha*max(e,0.)*smoothstep(0.,.35,y)*(1.-.80*y)*(.75+.5*fbm(w.xy*1.5+vec2(T*.12,0))),0.);return;}
 if(mat==0){vec2 q=art0.xy+uv*art0.zw;se=max(season(w),xx.w);bool front=fr||xx.w>.5;vec3 f=artA(q),b=artB(q);vec3 mixd=mix(f,b,se);if(front){al=mixd;tc=mixd*mix(vec3(1.),b,.35)*vec3(1.05,.90,.72);}else{al=mix(b*vec3(.97,.98,1.0),b,.0);tc=mix(b,b*(.35+1.2*f),.75)*vec3(1.05,.90,.72);if(xx.x>.5)al=mixd;}
  float cr=xx.y;al*=1.-.16*smoothstep(.06,.0,cr)*(1.-se*.4);float wv=vn(uv*art0.zw*.55)*.5+vn(uv*art0.zw*vec2(.12,.9))*.5;N=normalize(N+(wv-.5)*.10*vec3(1,1,0));
  if(gold>0.){vec3 bb=artB(q);float ln=smoothstep(.62,.25,bb.g);vec2 c=floor(q/5.);float h=hs(c);sp+=(ln*.30+step(.993,h)*2.2)*gold*(1.-se);gl=30.;N=normalize(N+(vec3(hs(c+3.),hs(c+7.),hs(c+11.))-.5)*.5*(ln*.35+step(.993,h))*(1.-se));}
  if(blot.w>0.){float d=length((uv-blot.xy)*vec2(blot.z,1.));}
 }
 if(mat==1){vec4 k=texture(K,vec3(uv,layer));if(k.r<.5)discard;a=1.;vec2 q=art0.xy+uv*art0.zw;se=season(w);vec3 f=artA(q),b=artB(q);al=mix(f*1.12,b,se);tc=al*vec3(1.,.85,.6)*.6;vec2 g=(k.gb-.5)*2.;vec3 tx=normalize(vec3(1,0,0)*dot(N,vec3(0,0,1))-vec3(0,0,1)*N.x+1e-5);N=normalize(N+(tx*g.x+vec3(0,1,0)*g.y)*.75);
  float ln=smoothstep(.30,.08,b.g);sp+=ln*gold*(1.-se)*.45;gl=46.;float snow=se*smoothstep(.15,.7,N.y);al=mix(al,vec3(.90),snow*.22);
  if(mist>0.){float m=smoothstep(mist,0.,uv.y<0.?0.:(1.-uv.y)*artS)*.9;em=0.;al=mix(al,al,m);a*=1.;xx;}
 }
 if(mat==18){vec4 k=texture(img,uv);if(k.a<.02)discard;float zd=texture(ZS,uv).r;vec3 dr=normalize(w-eye);if(zd<1e5){vec4 cp=VPf*vec4(eye+dr*(zd+length(w-eye)-pat.x),1);gl_FragDepth=cp.z/cp.w*.5+.5;}vec3 c=lin(clamp(k.rgb/k.a,0.,1.))*lev*ftint;float d=length(eye-w);float fg=1.-exp(-d*fogd);c=mix(c,fogc(-V),clamp(fg,0.,1.));g=k.a>.5?vec4(.5,.5,.999,1):vec4(0);o=vec4(c*k.a*alpha,k.a*alpha);return;}
 if(mat==17){int id=int(xx.x+.5);bool face=id>=20;float f=xx.y;vec3 b=pal[min(id,15)],b2=pal2[min(id,15)];vec4 k=vec4(1);if(iv.r+iv.g+iv.b>.02&&id>=4&&!face){b*=iv.rgb;b2*=iv.rgb;}
  float hl=dot(N,Ld)*.5+.5;vec2 ru=id>=7&&id<=8?vec2(uv.x*3.,xx.w*3.):uv*2.;float wb=fbm(ru*2.3+float(id)*3.7)-.5;float tn=smoothstep(.44+.10*wb,.50+.10*wb,hl);bool inkl=false;float line=0.;
  if(face){int q=id-20;k=texture(FT,vec3(uv,float(q)));float lu=dot(k.rgb,vec3(.3,.6,.1));
   if(q==0){b=pal[1];b2=pal2[1];float d=clamp((.80-lu)*2.4,0.,1.);float bl=clamp((k.r-k.g-.17)*4.,0.,1.);tn=smoothstep(.10,.34,hl)*.85+.15;b=mix(b,b2,d*.75);b=mix(b,vec3(.86,.52,.42),bl*.30);}
   else if(q==1){if(k.a<.45)discard;b=mix(vec3(.22,.13,.12),mix(pal[1],vec3(.72,.36,.32),clamp((k.r-k.g)*1.6,0.,1.)*.8),smoothstep(.30,.66,lu));b2=b*.86;}
   else if(q==2){if(k.a<.4)discard;b=vec3(.955,.925,.865)*mix(.80,1.,smoothstep(.62,.95,lu));b2=b*.92;tn=1.;}
   else if(q==3){if(k.a<.45)discard;b=mix(vec3(.085,.055,.05),vec3(.62,.40,.26),smoothstep(.10,.70,lu));b2=b;tn=1.;}
   else if(q==4){if(k.a<.22)discard;b=vec3(1.0,.985,.94)*1.25;b2=b;tn=1.;}
   else if(q==5){if(k.a<.42)discard;b=vec3(.20,.16,.155);b2=b;tn=1.;}
   else if(q==6){if(k.a<.38)discard;b=vec3(.115,.10,.105);b2=b;tn=1.;}
   else if(q==7){if(k.a<.38)discard;b=vec3(.20,.17,.165);b2=b;tn=1.;}
   else{if(k.a<.5)discard;b=pal[2];b2=pal2[2];}
   g=vec4(.5,.5,idn+(q==8?2.:1.)*.013,1);}
  else{g.b=idn+xx.x*.013;}
  if(id==2){float st=vn(vec2(uv.x*(uv.x>1.?1.:34.)*2.,uv.y*1.3))*.6+vn(vec2(uv.x*(uv.x>1.?1.:34.)*5.,uv.y*2.+4.))*.4;b=mix(b,b2,smoothstep(.40,.75,st)*.75);tn=max(tn,.55);float sh=pow(max(dot(N,normalize(Ld+V)),0.),9.);b=mix(b,vec3(.44,.36,.30),smoothstep(.45,.75,sh*(.5+st))*.55);g.rg=mix(vec2(.5),g.rg,.35);}
  if(id==7||id==8){float e=uv.y;float fs=smoothstep(.55,.80,f*.62+.14*wb);tn*=1.-.70*fs;if(!fr){b=b2;b2*=.80;}else{float ed=smoothstep(.006,.003,abs(e-(id==7?.955:.93)));b=mix(b,b2,.0);b*=1.-.42*ed;if(id==8&&pat.z>0.&&(e-.74)/.26>abs(xx.z-.5)/.13){b=mix(b,vec3(.955,.935,.875),pat.z);b2=mix(b2,vec3(.78,.74,.66),pat.z);}}line=smoothstep(.70,.92,f*.62+.10*wb)*.5;}
  if(id==5||id==13)tn=mix(tn,1.,.15);
  if(id==5&&pat.w>.5&&uv.y>0.&&abs(uv.x)<.66*uv.y+.02){b=pal[12];b2=pal2[12];}
  if(id==6){b*=1.-.35*smoothstep(.80,.95,abs(uv.y));}
  vec3 c3=mix(b2,b,tn);float ru2=fbm(ru*1.1+11.);if(!face&&id!=1)c3*=1.+(ru2-.5)*.22*pig;float ee=1.-abs(dot(N,V));if(!face)c3=mix(c3,c3*.72,smoothstep(.70,.98,ee)*.55*pig);c3*=1.-line;
  float Sx=shadow(w,Ld)*spot(w);vec3 c=lin(c3)*lev*ftint*mix(face?.86:.55,1.,Sx);if(nPL>0)c+=lamps(lin(c3),lin(c3)*.25,N,.6)*.55;if(nl_(N)>2.)c*=1.;float d=length(eye-w);float fg=1.-exp(-d*fogd);c=mix(c,fogc(-V),clamp(fg,0.,1.));o=vec4(c,1);return;}
 float wrap=0.,glow=0.;vec3 mg_=vec3(0);
 if(mat==10){int id=int(xx.x+.5);vec3 b=pal[id],b2=pal2[id];g.b=idn+xx.x*.013;float f=xx.y;wrap=.35;float silk=1.;
  if(id==1){tc=b*vec3(.8,.3,.2);b=mix(b,b2,.35*smoothstep(.25,.0,abs(uv.y+.165)));f*=.25;silk=0.;if(uv.y>-.4)g.rg=mix(vec2(.5),g.rg,.35);}
  else if(id==2){float h=vn(vec2(uv.x*26.,uv.y*2.))*.6+vn(vec2(uv.x*70.,uv.y*3.+3.))*.4;b=mix(b,b2,smoothstep(.45,.85,h));f*=.3;silk=0.;sp=.22*h;gl=22.;}
  else if(id==3){b=mix(b2,b,smoothstep(.018,.024,uv.y));silk=0.;}
  else if(id==4){b*=1.;}
  else if(id==5){float fr=step(0.,xx.z);float y=uv.y,x=uv.x;float t=(1.50-y)/.46;float L1=.062-.135*t+.03*t*t;float L2=-.062+.135*t-.03*t*t;float over=step(0.,t)*step(t,1.05)*fr;float d1=abs(x-L1),d2=abs(x+L1);float wd=.024;float in1=smoothstep(.002,-.002,d1-wd);float in2=smoothstep(.002,-.002,d2-wd)*(1.-step(L1-wd,x)*step(.0,t-.46));float V_=step(abs(x),max(.062-.135*t,0.));if(over>.5){b=mix(b,pal[12],V_*step(t,.46));b=mix(b,b2,max(in2*step(t,.9),in1));float ed=max(smoothstep(.0035,.001,abs(d1-wd)),smoothstep(.0035,.001,abs(d2-wd))*step(t,.46));b*=1.-.75*ed;}float fl=flower(uv*pat.x+vec2(.5,floor(uv.x*pat.x+.5)*.5))*pat.y*(1.-over*max(in1,in2));b=mix(b,pal2[6],fl);}
  else if(id==6){b=mix(b,b2,smoothstep(.75,.80,abs(uv.y)));b=mix(b,b2,.6*flower(vec2(uv.x*7.,uv.y*.5+.5)));}
  else if(id==7||id==8){float e=uv.y;vec2 q=vec2(uv.x*pat.x,xx.w*pat.x);q.y+=.5*floor(q.x);float fl=flower(q)*pat.y;b=mix(b,pal2[6],fl);if(id==7)b=mix(b,pal[14],pat.z*smoothstep(.25,1.,e));float bd=smoothstep(.930,.934,e);b=mix(b,b2,bd);b*=1.-.55*smoothstep(.0045,.002,abs(e-.932));if(id==8&&!fr)b=mix(b*.62,pal[13],smoothstep(.55,.85,e)*.85);if(id==7&&!fr)b=mix(pal[13],b,.35);}
  else if(id==9){b=mix(b,b*1.25,vn(uv*vec2(6.,60.)));}
  else if(id==10){b=mix(b,b2,smoothstep(.80,.84,abs(uv.x*2.-1.)));a=.80;}
  if(iv.r+iv.g+iv.b>.02&&id>=4)b*=iv.rgb;
  al=lin(b);float shd=smoothstep(.05,.95,f);al*=mix(vec3(1.),vec3(.50,.47,.52),shd*.8);if(silk>.5){float wv=vn(gl_FragCoord.xy*.0+uv*vec2(900.,5.))*.5+vn(vec2(uv.x*7.,xx.w*900.))*.5;al*=.94+.12*wv;tc=al*.55;sp+=id==9?.015:.08;gl=18.;}
 }
 if(mat==12){vec2 q=art0.xy+uv*art0.zw;vec3 b=artB(q),k=artA(q);float wv=vn(uv*art0.zw*.55)*.5+vn(uv*art0.zw*vec2(.12,.9))*.5;if(fr){al=b;tc=mix(b,b*(.25+1.6*k),.85)*vec3(1.05,.88,.66);}else{al=k*1.15;tc=k*.9;}al*=1.-.35*smoothstep(.1,1.,xx.y);N=normalize(N+(wv-.5)*.10*vec3(1,1,0));g=vec4(nv.xy*.5+.5,0.,1);wrap=.2;for(int i=0;i<4;i++)if(FG[i].z!=0.)glow+=0.;if(fr){vec3 fsum=vec3(0);for(int i=0;i<4;i++)if(FG[i].z!=0.)fsum+=FC[i]*fishy(w.xy,FG[i]);em=2.;mg_=fsum*(b*(.35+1.5*k)+.10);}}
 if(mat==11){vec3 c1=lin(iv.rgb);float s=uv.x,v=uv.y;g.b=idn+xx.x*.05;float rib=0.;vec3 k=c1;
  if(xx.x<.5){vec2 q=vec2(s*22.,v*15.);float r=floor(q.x);q.y+=.5*mod(r,2.);vec2 z=vec2(fract(q.x),fract(q.y)-.5);float arc=length(vec2(z.x*.95,z.y*1.05));float ln=smoothstep(.10,.03,abs(arc-.62));float body=smoothstep(.20,.24,s);k=mix(c1,c1*c1*vec3(.55,.40,.32),ln*body*.9);k=mix(k,vec3(.92,.80,.52),smoothstep(.25,.0,z.x)*.35*body);float bl=smoothstep(.35,.95,abs(xx.z));k=mix(k,vec3(.95,.86,.62),smoothstep(.2,-.75,xx.w));k=mix(k,k*.55,smoothstep(.55,1.,xx.w)*.8);
   float gil=smoothstep(.012,.004,abs(s-.205-.03*cos(xx.w*2.)));k*=1.-.8*gil;vec2 ey=vec2((s-.095)*2.35,(xx.w-.22)*.42);float er=length(ey);k=mix(k,vec3(.95,.93,.85),smoothstep(.060,.054,er));k=mix(k,vec3(.02),smoothstep(.034,.029,er));k*=1.-.8*smoothstep(.008,.003,abs(er-.058));
   rib=smoothstep(.010,.004,abs(fract(s*7.)-.5)/7.);glow=(.42+.85*exp(-pow((s-.42)/.30,2.)))*(1.-.45*rib);}
  else{float ry=smoothstep(.25,.0,abs(fract(v*9.)-.5));k=mix(c1,vec3(.95,.84,.58),.30+.4*s);k*=1.-.55*ry;glow=.55*(1.-.55*s);a=1.;}
  al=k*.55;tc=k*.4;em=0.;al*=1.;glow*=emis;}
 if(mat==13){vec3 b=lin(col);g.b=idn+xx.x*.02;float k=xx.x;                                       // 0 plain timber, 1 lattice window with light behind, 2 roof tiles, 3 planks, 4 stone, 5 plaster, 6 flat glowing paper
  if(k<.5){b*=.8+.35*vn(vec2(uv.x*60.,uv.y*3.));}
  else if(k<1.5){vec2 q=uv*vec2(5.,6.);vec2 f=abs(fract(q)-.5);vec2 f2=abs(fract(q*vec2(1.,1.)+vec2(.5))-.5);float l=max(smoothstep(.44,.46,max(f.x,f.y)),smoothstep(.030,.018,abs(max(f.x,f.y)-.24))*1.);float fm=step(.97,max(abs(uv.x-.5),abs(uv.y-.5))*2.);l=max(l,fm);vec3 pp=vec3(1.0,.50,.17)*(.55+.45*fbm(uv*3.+iv.y*9.+w.xz));b=mix(pp*.35,b*.5,l);glow=(1.-l)*emis*(.7+.5*(1.-uv.y));al=b;}
  else if(k<2.5){float r=abs(fract(uv.x)-.5)*2.;float c=fract(uv.y);b*=.55+.65*sqrt(max(1.-r*r,0.));b*=1.-.5*smoothstep(.90,.98,c);N=normalize(N+normalize(cross(vec3(0,1,0),N)+1e-4)*(fract(uv.x)-.5)*1.1);sp=.2;gl=24.;}
  else if(k<3.5){float r=floor(uv.y);float j=smoothstep(.05,.015,min(fract(uv.y),1.-fract(uv.y)));float e=smoothstep(.006,.002,abs(fract(uv.x*.32+hs(vec2(r,3.)))-.5)*.5);b*=.86+.22*hs(vec2(r,floor(uv.x*.32+hs(vec2(r,3.))+.5)));b*=.90+.20*vn(vec2(uv.x*3.,uv.y*22.));b*=1.-.72*max(j,e);}
  else if(k<4.5){vec2 q=uv;float r=floor(q.y);q.x+=.5*mod(r,2.);vec2 f=min(fract(q),1.-fract(q));float j=smoothstep(.055,.02,min(f.x*1.4,f.y));b*=.78+.40*hs(floor(q))+.25*(fbm(uv*3.)-.5);b*=1.-.6*j;}
  else if(k<5.5){b*=.88+.22*fbm(uv*2.);}
  else{glow=emis;}
  al=b;wrap=.15;
  if(wet>0.&&N.y>.7){vec2 r=vec2(fbm(w.xz*vec2(2.3,2.3)+3.)-.5,fbm(w.xz*2.3+9.)-.5);float pud=k<3.5?.42:smoothstep(.42,.62,fbm(w.xz*.55+5.));vec2 s=gl_FragCoord.xy/RES+(k<3.5?vec2(r.x*.004,-abs(r.y)*.012):r*vec2(.010,.035));vec3 m=textureLod(mir,s,k<3.5?1.6:mix(4.2,1.2,pud)).rgb;float F=.05+.95*pow(1.-max(dot(vec3(0,1,0),V),0.),4.);se=0.;tc=m*(F*mix(.45,1.,pud)+.06)*wet;em=1.;}
 }
 if(mat==16){al=lin(texture(img,uv).rgb);if(!fr)al=lin(vec3(.93,.89,.78));tc=al*.6;wrap=.2;}
 if(mat==2){al=lin(col);}
 if(mat==3){vec4 k=texture(img,uv);a=smoothstep(.22,.70,k.a)*alpha;if(a<.12)discard;al=lin(k.rgb)*col;tc=al*.35;se=0.;}
 if(mat==4){vec2 g=abs(fract(uv*vec2(14.,14.))-.5);vec2 fw=fwidth(uv*14.);float l=max(smoothstep(.5-.045-fw.x,.5-.01,g.x)*min(1.,.09/max(fw.x,.02)),smoothstep(.5-.045-fw.y,.5-.01,g.y)*min(1.,.09/max(fw.y,.02)));al=mix(vec3(.93,.93,.90),vec3(.26,.46,.78),l*.92)*(1.-.0*iv.x);float red=smoothstep(.012,.0,abs(uv.x-.86));al=mix(al,vec3(.80,.30,.28),red*.0);tc=al*vec3(1.,.93,.80);a=1.-iv.y;if(a<.02)discard;}
 if(mat==5){float r=vn(uv*vec2(160.,4.))*.5+vn(uv*vec2(60.,1.3)+9.)*.5;al=lin(mix(vec3(.30,.15,.075),vec3(.52,.30,.15),r))*col;float nd=smoothstep(.012,.0,abs(fract(uv.y*3.+.31)-.5));al*=1.-.45*nd;sp=.55;gl=38.;N=normalize(N+vec3(vn(uv*vec2(160.,4.))-.5)*.12);}
 if(mat==6){vec3 k=texture(img,uv*vec2(1.,.8)).rgb;k=mix(vec3(dot(k,vec3(.4,.5,.1))),k,.42);al=lin(k)*col;sp=.35*smoothstep(.1,.5,k.r);gl=26.;N=normalize(N+(vec3(vn(uv*90.),0.,vn(uv*90.+9.))-.5)*vec3(.06,0,.06));}
 if(mat==7){vec2 q=w.xz;vec2 r=vec2(fbm(q*vec2(1.3,5.)+T*.05)-.5,fbm(q*vec2(1.6,6.)+9.-T*.06)-.5);float dz=length(eye-w);vec2 s=gl_FragCoord.xy/RES+r*vec2(.012,.05)*min(1.,1.2/dz+.25);vec3 m=textureLod(mir,s,1.2).rgb;m=m*.5+textureLod(mir,s+vec2(0,.006),2.6).rgb*.5;se=season(w);
  vec2 qa=vec2(17300.+mod(q.x*420.,1500.),1180.+mod(-q.y*300.,330.));vec3 base=mix(lin(vec3(.21,.265,.225)),vec3(.80,.80,.78),se);float wl=smoothstep(.46,.5,fract(q.y*22.+vn(q*vec2(9.,2.))*2.2+fbm(q*3.)*1.5))*.10*(1.-smoothstep(.35,.75,V.y));base*=(1.-wl*(1.-.5*se))*col;float F=.10+.90*pow(1.-max(V.y,0.),4.);F=mix(F,.05+.30*F,se);float S=shadow(w,Ld)*cookie(w);vec3 c=base*(Sk+Lc*max(Ld.y,0.)*S*.9);vec3 H=normalize(V+Ld);vec3 Nn=normalize(vec3(r.x*.5,1.,r.y*1.4));c+=Lc*S*pow(max(dot(Nn,H),0.),160.)*1.6*(1.-se*.8);c=mix(c,m,clamp(F,0.,.92));float d=length(eye-w);float f=1.-exp(-d*fogd);o=vec4(mix(c,fogc(-V),f),1);return;}
 if(mat==8){float r=length(uv-.5)*2.;a=smoothstep(1.,.5,r)*iv.w*alpha;if(a<.01)discard;al=iv.rgb;tc=al*.8;em=iv.x*0.;}
 float S=shadow(w,Ld)*cookie(w)*spot(w);float nl=dot(N,Ld);float dif=max((nl+wrap)/(1.+wrap),0.),bk=max(-nl,0.);vec3 mirc=vec3(0);if(em>1.5)mirc=mg_;else if(em>.5){mirc=tc;tc=vec3(0);}if(mat==10&&xx.x<9.5)dif=mix(dif,smoothstep(.10,.42,dif)*.82,.6);
 vec3 amb=mix(Gd,Sk,.5+.5*N.y);vec3 c=al*(amb+Lc*dif*S)+tc*tr*Lc*bk*S;
 if(Pc.r+Pc.g+Pc.b>0.){vec3 z=Pl-w;float d2=dot(z,z);z=normalize(z);float q=dot(N,z);c+=(al*max(q,0.)+tc*tr*max(-q,0.))*Pc/(d2+.02);}
 if(nPL>0&&mat!=11)c+=lamps(al,tc*(mat==12?1.6:.7),N,wrap);c+=mirc;if(glow>0.){vec3 gc=mat==11?al/.55:mix(al,vec3(1.,.55,.20),.5);c+=gc*glow;}
 vec3 H=normalize(V+Ld);if(sp>0.)c+=Lc*S*sp*pow(max(dot(N,H),0.),gl)*vec3(1.,.80,.42);
 c+=al*emis;
 if(wave.w>-90.&&mat<2){float d=abs(length(w-wave.xyz)-wave.w);c+=vec3(1.,.72,.34)*exp(-d*d*900.)*.35*step(.02,wave.w);}
 float d=length(eye-w);float f=1.-exp(-d*fogd-max(d-.0,0.)*fogh*exp(-max(w.y,0.)*3.2));c=mix(c,fogc(-V),clamp(f,0.,1.));g.b*=step(f,.75);if(mat==3||mat==8){g=vec4(0);}if(mat==10&&a<.99)g.b=g.b;
 if(any(isnan(c))||any(isinf(c)))c=vec3(0);o=vec4(clamp(c,0.,20.)*a,a);}'''
FSH = COMMON+'''in vec3 w; in vec3 nn; in vec2 uv; in vec4 xx; in vec4 iv; uniform int mat; uniform sampler2DArray K; uniform sampler2D img; uniform float layer,alpha;
void main(){if(mat==1&&texture(K,vec3(uv,layer)).r<.5)discard;if(mat==3&&texture(img,uv).a*alpha<.45)discard;if(mat==8&&(length(uv-.5)>.45||iv.w<.4))discard;if(mat==4&&iv.y>.5)discard;if(mat==11||mat==14||mat==15)discard;}'''
VQ = '#version 430\nout vec2 u;void main(){u=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(u*2.-1.,0,1);}'
P = {'ink': COMMON+'''in vec2 u;out vec4 o;uniform sampler2D a,gb,dp;uniform float k,nr,fr,lw,T;uniform vec2 RES;uniform vec4 inkc;
float Z(vec2 q){float d=texture(dp,q).r*2.-1.;return 2.*nr*fr/(fr+nr-d*(fr-nr));}
void main(){vec3 c=min(texture(a,u).rgb,vec3(24.));vec4 g=texture(gb,u);float z=Z(u);float n=vn(u*RES/RES.y*vec2(38.,38.)+7.);float w=lw*(.62+.85*n)*mix(1.25,.70,smoothstep(1.5,16.,z));vec2 e=w/RES;float O=0.,C=0.;vec2 D[8]=vec2[8](vec2(1,0),vec2(-1,0),vec2(0,1),vec2(0,-1),vec2(.7,.7),vec2(-.7,.7),vec2(.7,-.7),vec2(-.7,-.7));
 if(g.b>.98){o=vec4(c*k,1);return;}
 for(int i=0;i<8;i++){vec2 q=u+D[i]*e;vec4 h=texture(gb,q);float y=Z(q);float t=max(g.b,h.b);if(t<.004||h.b>.98)continue;float dz=(y-z);if(abs(h.b-g.b)>.006)O=max(O,z<y+.002*z?1.:0.);else{float y2=Z(u-D[i]*e);float cv=(2./z-1./y-1./y2)*z*z;if(dz>.030+.012*z&&cv>.030+.010*z)O=max(O,1.);if(abs(cv)<.03+.012*z){float m=length(h.rg-g.rg);C=max(C,smoothstep(.13,.34,m));}}}
 float I=max(O,C*.70)*inkc.a;I*=smoothstep(26.,7.,z)*.92+.08*step(z,26.);o=vec4(mix(c,c*.10+inkc.rgb*.35,I)*k,1);}''',
     'add': '#version 430\nin vec2 u;out vec4 o;uniform sampler2D a;uniform float k;void main(){o=vec4(min(texture(a,u).rgb,vec3(24.))*k,1);}',
     'blur': '#version 430\nin vec2 u;out vec4 o;uniform sampler2D a;uniform vec2 d;uniform float th;void main(){vec3 s=vec3(0);float w=0.;for(int i=-12;i<=12;i++){float g=exp(-float(i*i)/50.);vec3 c=min(textureLod(a,u+d*float(i),0.).rgb,vec3(8));c*=th>0.?smoothstep(th,th+.9,max(c.r,max(c.g,c.b))):1.;s+=c*g;w+=g;}o=vec4(s/w,1);}',
     'rays': '#version 430\nin vec2 u;out vec4 o;uniform sampler2D a;uniform vec2 sp;uniform float len;void main(){vec3 c=vec3(0);vec2 d=(sp-u)*len/48.;vec2 q=u;float w=1.,W=0.;float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);q+=d*j;for(int i=0;i<48;i++){c+=min(texture(a,q).rgb,vec3(6))*w;W+=w;w*=.968;q+=d;}o=vec4(c/W,1);}',
     'fin': COMMON+'''in vec2 u;out vec4 o;uniform sampler2D a,b,b2,r,tx;uniform vec2 RES;uniform float expo,fade,grain,T,ray,bloom,sat,tt,to,ton,vig;uniform vec3 fcol,tint,tcol,tbed;
void main(){vec2 q=u-.5;vec3 c=texture(a,u).rgb;c=mix(c,(texture(b,u).rgb+texture(b2,u).rgb)*.5,0.);c+=(texture(b,u).rgb*.6+texture(b2,u).rgb*.7)*bloom+texture(r,u).rgb*ray;c*=expo*(1.-vig*dot(q,q)*1.6)*tint;
 {float mx=max(c.r,max(c.g,c.b));float h=smoothstep(.75,3.2,mx);c=mix(c,vec3(mx)*vec3(1.,.93,.80),h*.60);}
 c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,sat);c=pow(clamp(c,0.,1.),vec3(1./2.2));
 if(ton>0.){vec2 v=vec2(u.x,1.-u.y);float dr=max(to,0.);vec4 k=texture(tx,v);float on=k.g;float n=fbm(u*RES/RES.y*26.);float wet=smoothstep(0.,.55,on*1.25-n*.55);float al=k.r*wet*(1.-smoothstep(.0,1.,dr*1.6-n*.6));float bd=k.b*(1.-smoothstep(0.,.9,dr));c=mix(c,tbed,bd*.50*ton);c=mix(c,tcol,al);}
 c=mix(c,fcol,fade);c+=(hs(u*RES+fract(T*7.13)*91.)-.5)*.018*grain;o=vec4(c,1);}'''}
DEF = dict(eye=(0, 0, 3.), at=(0, 0, 0), up=(0, 1, 0), roll=0., fov=.7, near=.02, far=60., focus=None, ap=0., Ld=(.4, .7, .5), Lc=(3.0, 2.7, 2.2), lsoft=.02, lrad=2., lat=None, Sk=(.35, .40, .48), Gd=(.22, .18, .13), FogA=(.55, .47, .33), FogB=(1.1, .8, .45), fogd=0., fogh=0.,
           Pl=(0, 0, 0), Pc=(0, 0, 0), seaA=0., seaB=0., wave=(0, 0, 0, -99.), cook=(0, 0, 0, 0), mirror=False, expo=1., bloom=.5, ray=0., raylen=.6, sat=1.04, vig=.55, tint=(1, 1, 1), fade=0., grain=1., fcol=(0, 0, 0), bg=None, gold=.5, lev=1., ftint=(1, 1, 1), pig=1., lamps=(), fglow=(), spA=(0, 0, 0), spT=(0, 0, 1), spC=(0, 0), lw=1.15, inkc=(.06, .045, .04, .92))
class Engine:
    def __init__(s, W, H, N, light=False):
        s.W, s.H, s.N = W, H, N; c = s.c = mg.create_standalone_context(require=430, **({'backend': 'egl'} if os.name != 'nt' else {})); print(c.info['GL_RENDERER'], flush=True)
        ins = lambda q: q.replace('#version 430\n', '#version 430\n#define INST\n', 1)
        s.pg = {(k, i): c.program(vertex_shader=ins(VS) if i else VS, fragment_shader=f) for k, f in (('m', FS), ('s', FSH)) for i in (0, 1)}; s.pq = {k: c.program(vertex_shader=VQ, fragment_shader=f) for k, f in P.items()}; s.vq = {k: c.vertex_array(p, []) for k, p in s.pq.items()}
        def tex(w, h, t='f2', dep=False, n=4): x = c.texture((w, h), n, dtype=t); x.repeat_x = x.repeat_y = False; return c.framebuffer([x], c.depth_renderbuffer((w, h)) if dep else None)
        ca, cb = c.texture((W, H), 4, dtype='f2'), c.texture((W, H), 4, dtype='f2'); s.gd = c.depth_texture((W, H)); s.gd.compare_func = ''; s.gd.repeat_x = s.gd.repeat_y = ca.repeat_x = ca.repeat_y = cb.repeat_x = cb.repeat_y = False; cb.filter = s.gd.filter = mg.NEAREST, mg.NEAREST; s.one = c.framebuffer([ca, cb], s.gd); s.acc = tex(W, H, 'f4'); s.mi = tex(W//2, H//2, 'f2', True); s.bl = [tex(W//4, H//4) for _ in range(4)]; s.ry = [tex(W//2, H//2) for _ in range(2)]; s.fin = c.framebuffer([c.texture((W, H), 3)]); SZ = 1024 if light else 3072
        d = c.depth_texture((SZ, SZ)); d.compare_func = '<='; d.repeat_x = d.repeat_y = False; d.filter = mg.LINEAR, mg.LINEAR; s.sm = c.framebuffer(depth_attachment=d); s.shd = d; s.txt = c.texture((W, H), 4); s.tk = None; s.im = {}; s.ms = {}; s.uc = {}; s.uk = {}; s.pk_ = {}; k = 4 if light else 1
        s.ar = {}; s.nvx, s.nfr, s.cyc = 1, 1, 1.
        for n in 'ab':
            t = c.texture_array((4096//k, 1600//k, 10), 3)
            for i in range(10):
                im = Image.open(f'{D}art/{n}{i}.jpg').convert('RGB'); t.write(np.asarray(im.resize((4096//k, 1600//k), Image.BOX) if k > 1 else im).tobytes(), viewport=(0, 0, i, 4096//k, 1600//k, 1))
            t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.anisotropy = 8.; s.ar[n] = t
        s.K = None
    def cards(s, arr):
        """arr n,h,w,3 uint8: mask, slope x, slope y"""
        n, h, w, _ = arr.shape; t = s.c.texture_array((w, h, n), 3, arr.tobytes()); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.anisotropy = 8.; s.K = t
    def image(s, name, im, rep=False):
        im = np.asarray(im); t = s.c.texture((im.shape[1], im.shape[0]), im.shape[2], im.tobytes()); t.repeat_x = t.repeat_y = rep; t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.anisotropy = 8.; s.im[name] = t
    def mesh(s, name, v, i=None, inst=None):
        """v: n x 12 floats (pos3 nrm3 uv2 x4). A second call with the same name rewrites it. inst: m x 16 (3x4 matrix rows, 4 extra)"""
        v = np.asarray(v, 'f4'); m = s.ms.get(name); ib = None if i is None else np.asarray(i, 'i4'); inn = None if inst is None else np.asarray(inst, 'f4')
        if m and m['cap'] >= v.nbytes and (ib is None or m['icap'] >= ib.nbytes) and (inn is None or m['ncap'] >= inn.nbytes):
            m['vb'].write(v.tobytes()); ib is not None and m['ib'].write(ib.tobytes()); inn is not None and len(inn) and m['nb'].write(inn.tobytes())
        else:
            if m: [q.release() for q in m['va'].values()]; m['vb'].release()
            m = s.ms[name] = dict(cap=v.nbytes, icap=0 if ib is None else ib.nbytes, ncap=0 if inn is None else max(inn.nbytes, 64)); m['vb'] = s.c.buffer(v.tobytes()); m['ib'] = s.c.buffer(ib.tobytes()) if ib is not None else None; m['nb'] = s.c.buffer(inn.tobytes() if inn.nbytes else reserve_zero(64)) if inn is not None else None; m['va'] = {}
            for k in 'ms':
                pr = s.pg[k, int(inn is not None)]; PAD = {'3f': '12x', '2f': '8x', '4f': '16x'}
                use = lambda f, names, b, ex='': (b, ' '.join(z if q in pr else PAD[z] for z, q in zip(f.split(), names))+ex, *[q for q in names if q in pr])
                L = [use('3f 3f 2f 4f', ('p', 'n', 't', 'x'), m['vb'])]
                if inn is not None: L.append(use('4f 4f 4f 4f', ('i0', 'i1', 'i2', 'ix'), m['nb'], ' /i'))
                m['va'][k] = s.c.vertex_array(pr, L, m['ib'], index_element_size=4)
        m['nv'] = len(v) if ib is None else ib.size; m['ni'] = 1 if inn is None else len(inn); return name
    def su(s, p, kw):
        for n, v in kw.items():
            if n in p:
                if n in ('PL', 'PC', 'FG', 'FC'): p[n].write(v.tobytes())
                elif isinstance(v, np.ndarray) and v.ndim == 2: p[n].write(v.T.astype('f4').tobytes())
                elif isinstance(v, (tuple, list, np.ndarray)): p[n].value = tuple(map(float, v))
                else: p[n].value = v
    painter = None
    def paint(s, n, fps, scene):
        """the drawing that is on the paper now: a new one every second frame"""
        k = n//2; tk = 2*k/fps+1e-4; X, items = scene(tk); S = {**DEF, **X}; O = {}
        for it in items:
            q = it.get('ink')
            if not q: continue
            e, g = np.asarray(S['eye'], float), np.asarray(S['at'], float); vm = look(e, g, S['up'], S['roll']); pm = persp(S['fov'], s.W/s.H, S['near'], S['far']); L = np.asarray(q.get('light', S['Ld']), float); L = L/np.linalg.norm(L); key = (q['name'], k, round(float(e.sum()), 5)); sh = s.painter.sheet(q['name'])
            if sh.get('key') != key:
                r = s.painter.paint(q['name'], q['v'], q['F'], q['M'], e, vm, pm, L, q['st'], k, take=q['take'], K=q['K'], fs=q['fs']); sh['key'] = key; sh['ok'] = r is not None
                if r is not None:
                    ce, side = sh['rect']; ip = np.linalg.inv(pm@vm); ct = q['root']; dist = float(np.linalg.norm(ct-e)); P = []
                    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                        x, y = (ce[0]+a*side/2)/(s.W/2), (ce[1]+b*side/2)/(s.H/2); h = ip@np.array([x, y, .5, 1.]); d = h[:3]/h[3]-e; P.append(e+d/np.linalg.norm(d)*dist)
                    v = np.zeros((4, 12), 'f4'); v[:, :3] = P; v[:, 3:6] = e-ct; v[:, 6:8] = [(0, 0), (1, 0), (1, 1), (0, 1)]; s.mesh('sheet_'+q['name'], v, np.array([0, 1, 2, 0, 2, 3])); sh['root'] = ct.copy(); sh['dist'] = dist
            O[q['name']] = sh
        return O
    def hang(s, it, sheets):
        q = it['ink']; sh = sheets.get(q['name'])
        if not sh or not sh.get('ok'): return []
        M = np.eye(4); M[:3, 3] = q['root']-sh['root']; return [dict(mesh='sheet_'+q['name'], mat=18, M=M, sheet=sh['t'], zs=sh['z'], pat=(sh['dist'], 0, 0, 0), alpha=1., img=None)]
    def draw(s, k, items, base, skip=(), cull=None):
        """cull(centre, radius) -> True when nothing of it can be seen. Uniforms are only written when they change."""
        for i in (0, 1): s.su(s.pg[k, i], base)
        for it in sorted(items, key=lambda z: z['mat'] in (8, 14, 15)):
            s.c.fbo.depth_mask = it['mat'] not in (14, 15)
            m = s.ms[it['mesh']]; mat = it['mat']
            if m['ni'] == 0 or (it.get('nomir') and skip) or (it.get('ink') and k == 'm' and not skip and s.painter) or (mat == 18 and (k == 's' or skip)) or (k == 's' and (it.get('noshadow') or mat in (7, 9, 14, 15))) or mat in skip: continue
            M = it.get('M', DM['M'])
            if mat == 1 and cull is not None:
                sy = abs(M[1, 1])+abs(M[2, 1]); sx = math.hypot(M[0, 0], M[2, 0]); h = it['art0'][3]/1600*sy; w = it['art0'][2]/1600*sx
                if cull(M[:3, 3]+(0, h/2, 0), .5*math.hypot(w, h)*1.1): continue
            pk = (k, int(m['nb'] is not None)); p = s.pg[pk]; C = s.uc.setdefault(pk, {}); K_ = s.uk.get(pk)
            if K_ is None: K_ = s.uk[pk] = [q for q in ('mat', 'col', 'trans', 'gold', 'alpha', 'emis', 'layer', 'art0', 'artS', 'mist', 'blot', 'fig', 'idn', 'wet', 'pat') if q in p]
            if it.get('img'): s.im[it['img']].use(6)
            if it.get('ft'): s.im[it['ft']].use(9)
            if it.get('zs') is not None: it['zs'].use(10); it['sheet'].use(6)
            p['M'].write(M.T.astype('f4').tobytes())
            if 'pal' in it and 'pal' in p and s.pk_.get(pk) != it['pal'][0]: s.pk_[pk] = it['pal'][0]; p['pal'].write(np.asarray(it['pal'][1], 'f4').tobytes()); p['pal2'].write(np.asarray(it['pal'][2], 'f4').tobytes())
            for q in K_:
                v = it[q] if q in it else DM[q]
                if q in C and C[q] == v: continue
                C[q] = v; p[q].value = tuple(map(float, v)) if isinstance(v, tuple) else v
            m['va'][k].render(vertices=m['nv'], instances=m['ni'])
    def run(s, n, dst, tx=(), **k): dst.use(); [x.use(i) for i, (_, x) in enumerate(tx)]; s.su(s.pq[n], {**{m: i for i, (m, _) in enumerate(tx)}, **k}); s.vq[n].render(vertices=3)
    def frame(s, n, fps, scene, words=None, shut=.5):
        """scene(t) -> (dict of settings, list of items). words: None or (key, image, appear, leave, colour, bed colour)"""
        c, W, H, N = s.c, s.W, s.H, s.N; sheets = s.paint(n, fps, scene) if s.painter else {}; s.acc.clear(0, 0, 0, 0); rr = np.random.default_rng(n+99).uniform(0, 1, 6); S = None
        for i in range(N):
            tt = n/fps+((i+rr[5])/N-.5)*shut/fps; X, items = scene(tt); S = {**DEF, **X}; items = items+[q for it in items if it.get('ink') for q in s.hang(it, sheets)]; j = [(hal(i+1, b)+x) % 1 for b, x in zip((2, 3, 5, 7, 11), rr)]
            e, g = np.asarray(S['eye'], float), np.asarray(S['at'], float); L = nz(np.asarray(S['Ld'], float)); a1 = nz(np.cross(L, (0.3, 1, .2))); a2 = np.cross(L, a1); q = math.sqrt(j[2])*S['lsoft']; L2 = nz(L+a1*q*math.cos(6.2832*j[3])+a2*q*math.sin(6.2832*j[3])); la = np.asarray(S['lat'] if S['lat'] is not None else g, float); R = S['lrad']
            LV = ortho(R, .1, 6*R)@look(la+L2*3*R, la, (0, 1, .01) if abs(L2[1]) < .98 else (0, 0, 1))
            s.sm.use(); s.sm.depth_mask = True; s.sm.clear(depth=1.); c.enable_only(mg.DEPTH_TEST); s.K is not None and s.K.use(2); [s.im[q].use(7+j) for j, q in enumerate(('_ax', '_an')) if q in s.im]; s.draw('s', items, dict(ax=7, an=8, nvx=s.nvx, nfr=s.nfr, cyc=s.cyc, VP=LV, K=2, img=6, clip=(0, 0, 0, 1), T=tt), cull=lambda c_, r: (lambda q: abs(q[0]) > 1+r/R or abs(q[1]) > 1+r/R)(LV[:2, :3]@c_+LV[:2, 3]))
            f = nz(g-e); vm = look(e, g, S['up'], S['roll']); F = S['focus'] or np.linalg.norm(g-e); pm = persp(S['fov'], W/H, S['near'], S['far']); r_, u_ = vm[0, :3], vm[1, :3]; ra = math.sqrt(j[4])*S['ap']; an = 6.2832*((i*.618+rr[0]) % 1); lx, ly = ra*math.cos(an), ra*math.sin(an); vm[0, 3] -= lx; vm[1, 3] -= ly; k = 1/math.tan(S['fov']/2); pm[0, 2] += -lx/F*k/(W/H)+(j[0]-.5)*2/W; pm[1, 2] += -ly/F*k+(j[1]-.5)*2/H
            s.ar['a'].use(0); s.ar['b'].use(1); s.shd.use(3); s.mi.color_attachments[0].use(4)
            pl = list(S['lamps'])[:28]; nP = len(pl); PLv = np.zeros((28, 4), 'f4'); PCv = np.zeros((28, 3), 'f4')
            for iq, (lp, lc, lr) in enumerate(pl): PLv[iq] = (*lp, lr); PCv[iq] = lc
            fg = list(S['fglow'])[:4]; FGv = np.zeros((4, 4), 'f4'); FCv = np.zeros((4, 3), 'f4')
            for iq, (gp, gc) in enumerate(fg): FGv[iq] = gp; FCv[iq] = gc
            base = dict(ZS=10, VPf=pm@vm, FT=9, lev=S['lev'], ftint=S['ftint'], pig=S['pig'], FG=FGv, FC=FCv, PL=PLv, PC=PCv, nPL=nP, spA=S['spA'], spT=S['spT'], spC=S['spC'], VW=vm, ax=7, an=8, nvx=s.nvx, nfr=s.nfr, cyc=s.cyc, VP=pm@vm, LV=LV, A=0, B=1, K=2, sh=3, mir=4, img=6, eye=e, Ld=L2, T=tt, clip=(0, 0, 0, 1), RES=(W, H), soft=R, **{z: S[z] for z in ('Lc', 'Sk', 'Gd', 'Pl', 'Pc', 'FogA', 'FogB', 'fogd', 'fogh', 'seaA', 'seaB', 'wave', 'cook')}); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; bg = S['bg'] or (0, 0, 0); ty = math.tan(S['fov']/2)*1.02; tx = ty*W/H; cx, cy = math.hypot(1, tx), math.hypot(1, ty)
            def cull(c_, r, V_=vm): q = V_[:3, :3]@c_+V_[:3, 3]; z = -q[2]; return z < -r or abs(q[0]) > z*tx+r*cx or abs(q[1]) > z*ty+r*cy
            if S['mirror']: m2 = np.diag([1., -1, 1, 1]); s.mi.use(); s.mi.depth_mask = True; s.mi.clear(*bg, 1, depth=1.); c.enable_only(mg.DEPTH_TEST | mg.BLEND); c.enable_direct(0x3000); e2 = e*V(1, -1, 1); s.draw('m', items, {**base, 'VP': pm@vm@m2, 'clip': (0, 1, 0, -.001), 'eye': e2}, skip=(7, 15)+tuple(S.get('nomir', ())), cull=lambda c_, r: cull(np.asarray(c_)*(1, -1, 1), r)); c.disable_direct(0x3000); t = s.mi.color_attachments[0]; t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR
            s.one.use(); s.one.depth_mask = True; s.one.clear(*bg, 1, depth=1.); c.enable_only(mg.DEPTH_TEST | mg.BLEND); s.draw('m', items, base, cull=cull); c.enable_only(mg.BLEND); c.blend_func = mg.ONE, mg.ONE; s.run('ink', s.acc, [('a', s.one.color_attachments[0]), ('gb', s.one.color_attachments[1]), ('dp', s.gd)], k=1/N, nr=S['near'], fr=S['far'], lw=S['lw']*H/720, T=tt, RES=(W, H), inkc=S['inkc'])
        c.enable_only(mg.NOTHING); t_ = lambda f: f.color_attachments[0]; w4, h4 = W//4, H//4
        s.run('blur', s.bl[0], [('a', t_(s.acc))], d=(1/w4, 0.), th=.9); s.run('blur', s.bl[1], [('a', t_(s.bl[0]))], d=(0., 1/h4), th=0.); s.run('blur', s.bl[2], [('a', t_(s.bl[1]))], d=(3.2/w4, 0.), th=0.); s.run('blur', s.bl[3], [('a', t_(s.bl[2]))], d=(0., 3.2/h4), th=0.)
        ray = S['ray']; L = nz(np.asarray(S['Ld'], float)); q = pm@np.append(vm[:3, :3]@L, 0.); sun = (.5+.5*q[0]/q[3], .5+.5*q[1]/q[3]) if q[3] > .05 else (.5, 2.); ray = ray if q[3] > .05 else 0.
        if ray > 0: s.run('blur', s.ry[0], [('a', t_(s.acc))], d=(.7/w4, 0.), th=.55); s.run('rays', s.ry[1], [('a', t_(s.ry[0]))], sp=sun, len=S['raylen'])
        else: s.ry[1].clear()
        kw = dict(ton=0.)
        if words:
            if words[0] != s.tk: s.txt.write(words[1].tobytes()); s.tk = words[0]
            kw = dict(ton=1., tt=words[2], to=words[3], tcol=words[4], tbed=words[5])
        s.run('fin', s.fin, [('a', t_(s.acc)), ('b', t_(s.bl[1])), ('b2', t_(s.bl[3])), ('r', t_(s.ry[1])), ('tx', s.txt)], RES=(W, H), T=n/fps, ray=ray, **{z: S[z] for z in ('expo', 'bloom', 'sat', 'vig', 'tint', 'fade', 'fcol', 'grain')}, **kw); return np.frombuffer(s.fin.read(components=3, alignment=1), 'u1').reshape(H, W, 3)[::-1]
def reserve_zero(n): return b'\0'*n
DM = dict(M=np.eye(4), col=(1, 1, 1), trans=.5, gold=.5, alpha=1., emis=0., layer=0., art0=(0, 0, 1600, 1600), artS=1., mist=0., fig=(0, 0, 0, 0), blot=(0, 0, 0, 0), mat=2, idn=0., wet=0., pat=(0, 0, 0, 0))
