"""lux.py : light by brute force. Every picture is the mean of many cheap ones; each has its own point on the lens, its own moment, its own piece of the sky with its own shadow map. Soft shade, translucency, focus and blur come out by themselves."""
import sys, math, time, os, pickle, numpy as np, moderngl as mg, cv2; sys.path.insert(0, 'film2')
import ferry3 as F, trees, shi, lian; from snow import box, rot, beam, tube, grid, lathe, persp, NOISE, VQ, nz
sm = F.sm; key = F.key; look2 = F.look2
def hal(i, b):
    f, x = 1., 0.
    while i: f /= b; x += f*(i % b); i //= b
    return x
SUN = nz(np.array([-.50, .46, -.73]))
def rays(n, spring):
    """directions and strengths of the light, the same set for every frame"""
    O = []; k = int(n*.42) if spring else 0; order = np.random.default_rng(5).permutation(n)
    for i in range(n):
        u, v = hal(i+1, 2), hal(i+1, 3)
        if i < k: a, r = 6.2832*v, .15*math.sqrt(u); t = nz(np.cross(SUN, [0, 1, 0])); b = np.cross(t, SUN); d = nz(SUN+t*r*math.cos(a)+b*r*math.sin(a)); O.append((d, np.array([3.05, 2.42, 1.95])*n/max(k, 1)*.30))
        else: s = .10+.90*u; c = math.sqrt(1-s*s); a = 6.2832*v; d = np.array([c*math.cos(a), s, c*math.sin(a)]); q = (.35+2.2*s*s)/1.35; O.append((d, (np.array([.98, .87, .84])*1.50 if spring else np.array([.93, .97, 1.06])*1.62)*q*1.8*n/(n-k)))
    return [O[i] for i in order]
WIND = '''vec3 sway(vec3 o,float T){float k=clamp((o.y-1.2)/2.6,.0,1.)+.35*smoothstep(-9.5,-6.,o.z);return k*vec3(.050*sin(T*1.15+o.x*.55+o.y*.3)+.018*sin(T*2.7+o.x*1.9+o.z),.012*sin(T*2.1+o.x*2.2+o.z*1.3),.026*sin(T*1.4+o.z*.7+o.x*.4));}
vec3 cloth(vec3 p,float T){float gu=.55+.45*sin(T*.9+.6)*sin(T*.37+1.)+.35*sin(T*2.3);float k=clamp(1.-p.y/1.02,0.,1.);k*=sqrt(k);p.x+=k*(.070*gu+.026*sin(T*3.1+p.y*5.+p.z*7.)+.010*sin(T*6.3+p.x*22.+p.y*9.));p.z+=k*(.040*sin(T*2.2+p.x*8.)+.02*gu);return p;}
'''
VS = '#version 430\nin vec3 p;in vec3 n;\n#ifdef I\nin vec3 o;in vec3 X;in vec3 Y;in vec3 Z;in vec4 e;\n#endif\nuniform mat4 VP,M;uniform float T;uniform int mat;out vec3 w,N,L;out vec4 E;'+WIND+'''void main(){vec3 q=p,m=n;E=vec4(0);L=p;
#ifdef I
q=o+X*p.x+Y*p.y+Z*p.z+sway(o,T);m=X*n.x/length(X)+Y*n.y/length(Y)+Z*n.z/length(Z);m=dot(m,m)<1e-8?vec3(0,1,0):normalize(m);E=e;
#else
if(mat==7||mat==8||mat==24||mat==25)q=cloth(q,T);q=(M*vec4(q,1)).xyz;m=mat3(M)*n;if(mat==22||mat==26)q+=sway(q,T);
#endif
w=q;N=m;gl_ClipDistance[0]=w.y;gl_Position=VP*vec4(q,1);}'''
NZ = NOISE[:NOISE.index('vec3 fogc')]+'''uniform int spring;uniform vec3 sun;
vec3 sky(vec3 d){float h=smoothstep(-.06,.55,d.y);if(spring==1){vec3 c=mix(vec3(.86,.72,.69),vec3(.56,.57,.70),h);float s=max(dot(d,sun),0.);return c+vec3(1.5,.95,.62)*pow(s,14.)*.55+vec3(1.2,.95,.75)*pow(s,3.)*.30;}return mix(vec3(.40,.42,.46),vec3(.66,.69,.74),h);}
vec3 air(vec3 c,vec3 w,vec3 eye){float d=length(w-eye);vec3 v=(w-eye)/d;float lo=exp(-max(w.y,0.)*.42);float k=1.-exp(-pow(d*(spring==1?.0072:.0088)*(1.+1.1*lo),1.22));vec3 f=sky(normalize(vec3(v.x,max(v.y,.02)*.6+.03,v.z)));f*=spring==1?.74:.62;return mix(c,f,clamp(k,0.,.97));}
'''
FS = '''#version 450
in vec3 w,N,L;in vec4 E;uniform vec3 eye,Ls,Le;uniform int mat;uniform float T;uniform mat4 LV,Ui;uniform float Uo,wet;uniform sampler2DShadow SM;uniform sampler2D TX;uniform vec4 trc;uniform vec2 ttm;uniform int where;uniform sampler2D CPL;uniform float lian;uniform vec2 jit;out vec4 o;
'''+NZ+shi.GL+'''vec3 aged(vec3 al,vec3 an,float k){an=abs(an);float vt=1.-step(.6,an.y),sx=an.x>an.z?w.z:w.x,A=fbm(vec2(sx*.47+3.1,w.y*.62)+.21*w.xz),B=fbm(w.xz*1.3+w.y*1.9+17.);al*=mix(1.,mix(.62,1.30,smoothstep(.27,.73,A))*(.84+.34*B),k);al=mix(al,al*vec3(1.36,1.05,.70),smoothstep(.54,.74,fbm(w.xz*.8+w.y*.9+47.))*.5*k);float so=fbm(vec2(sx*2.3+9.,w.y*.20+1.))*.58+fbm(vec2(sx*8.7,w.y*.45+5.))*.42;al=mix(al,vec3(.034,.036,.037),smoothstep(.49,.67,so)*vt*.55*k);float li=smoothstep(.57,.72,fbm(vec2(sx*3.9+31.,w.y*.62+2.)))*smoothstep(.50,.64,fbm(vec2(sx*.9+11.,w.y*.9)))*vt;al=mix(al,vec3(.43,.42,.39),li*.45*k);al*=1.-.26*k*(1.-vt)*smoothstep(.50,.63,fbm(w.xz*1.9+3.));return al;}
'''+'''
float ink(vec2 p){vec2 q=(p-trc.xy)/trc.zw;if(any(lessThan(q,vec2(0)))||any(greaterThan(q,vec2(1))))return 0.;vec2 g=texture(TX,q).rg;return g.r*smoothstep(0.,.10,ttm.x-g.g*12.)*ttm.y;}
float shade(vec3 p,vec3 n,float b){vec4 q=LV*vec4(p+n*b+Ls*b*.6,1);vec3 s=q.xyz*.5+.5;if(any(lessThan(s.xy,vec2(.002)))||any(greaterThan(s.xy,vec2(.998)))||s.z>.999)return 1.;float r=0.;const float k=.00022;r+=texture(SM,vec3(s.xy+vec2(-k,-k*.4),s.z));r+=texture(SM,vec3(s.xy+vec2(k,-k),s.z));r+=texture(SM,vec3(s.xy+vec2(-k*.4,k),s.z));r+=texture(SM,vec3(s.xy+vec2(k*.6,k*.7),s.z));return r*.25;}
vec3 paper(vec3 p){if(Uo<.2)return vec3(1);vec3 a=(Ui*vec4(p,1)).xyz,d=mat3(Ui)*Ls;float y=-.2;float t=0.;vec2 h;for(int i=0;i<3;i++){t=(y-a.y)/(abs(d.y)<1e-3?1e-3:d.y);h=a.xz+d.xz*t;y=-.385*min(length(h),1.1);}if(t<.004)return vec3(1);float in_=smoothstep(.98,.80,length(h));if(in_<=0.)return vec3(1);float an=atan(h.y,h.x)*28./6.28318;float rib=smoothstep(.30,.46,abs(fract(an)-.5));return mix(vec3(1),vec3(.62,.052,.030)*(1.-.35*rib),in_);}
vec3 bump(vec3 n,float h,float k){vec3 a=dFdx(w),b=dFdy(w);float x=dFdxFine(h),y=dFdyFine(h);vec3 r1=cross(b,n),r2=cross(n,a);float d=dot(a,r1);vec3 g=sign(d)*(x*r1+y*r2)*k;float m=length(g)/max(abs(d),1e-9);g*=min(1.,1.2*abs(d)/max(length(g),1e-9));return normalize(max(abs(d),1e-9)*n-g);}
float n3(vec3 p,float k){p=mat3(.36,.48,-.8,-.8,.60,0.,.48,.64,.60)*p+p.yzx*.21;return .5+((vn(p.xy*k)+vn(p.yz*k+7.)+vn(p.zx*k+13.))/3.-.5)*1.7;}
float ridg(vec2 p){float s=0.,a=.5;for(int i=0;i<4;i++){s+=a*(1.-abs(2.*vn(p)-1.));p=mat2(.8,.6,-.6,.8)*p*2.1+3.7;a*=.5;}return s;}
void main(){vec3 n=dot(N,N)<1e-4?normalize(cross(dFdx(w),dFdy(w))+vec3(0,1e-6,0)):normalize(N),v=normalize(eye-w);bool bk=dot(n,v)<0.;if(bk)n=-n;vec3 g0=n;float sp=float(spring);vec3 al=vec3(.2),tr=vec3(0),glow_=vec3(0);float gl=.0,ro=.5,wr=0.;float d=length(eye-w);
 if(mat==1||mat==26){vec2 q=w.xz+w.y*vec2(.37,.61);float h=n3(w,8.)*.42+n3(w,23.)*.20+n3(w,70.)*.10+n3(w,190.)*.06;n=bump(n,h,mat==1?.050:.018);al=vec3(.70,.715,.745)*(.92+.10*n3(w,60.))*(.92+.14*n3(w,9.));wr=.42;float gr=hs(floor(q*900.)+floor(vec2(dot(v,vec3(31.,17.,23.)))*2.));gl=.02;if(gr>.9965)al+=vec3(1.1)*smoothstep(.2,.9,dot(reflect(-Ls,n),v));
  if(where==1&&ttm.y>.001&&N.y>.6&&w.y<1.3){float m=ink(vec2(w.x,w.z));n=bump(n,-m*.012,1.);al=mix(al,vec3(.030,.031,.036),m*.95);}}
 else if(mat==3){bool top=abs(N.y)>.6;vec2 q=top?w.xz:vec2(w.x+w.z*.7,w.y);vec2 r=mat2(.866,.5,-.5,.866)*q;float a=fbm(q*2.4+w.z),b=fbm(r*13.),c=vn(r*61.)*.6+vn(q*150.)*.4;float pit=smoothstep(.56,.86,fbm(r*17.+5.))*.8;float cr=ridg(q*1.6+9.);cr=smoothstep(.86,.90,cr)*step(.35,a);float jt=top?0.:smoothstep(.010,.002,abs(fract(w.x*.62+floor(w.y/.18)*.37)-.5)*1.6);float lod=smoothstep(9.,2.5,d);float h=a*.5+b*.30+c*.06*lod-pit*.22*lod-cr*.3*lod-jt*.8;n=bump(n,h,.016);al=mix(vec3(.105,.103,.102),vec3(.27,.262,.255),smoothstep(.25,.75,a*.5+b*.4+c*.18))*(1.-.45*pit)*(1.-.5*cr)*(1.-.6*jt);float mo=smoothstep(.52,.74,fbm(q*1.7+21.)+.22*smoothstep(.7,.1,w.y))*sp;al=mix(al,vec3(.075,.095,.045)*(.6+.8*c),mo*.75);al*=1.+.25*sp;float we=smoothstep(.34,.0,w.y)*.8+wet*.35;al*=1.-.52*we;al=aged(al,N,.85);gl=.03+.22*we;ro=.45;}
 else if(mat==5){vec2 q=w.xy;float st=fbm(vec2(q.x*1.2,q.y*.33))*.62+fbm(vec2(q.x*6.5,q.y*.9+4.))*.38;float low=smoothstep(1.9,.92,q.y),hi=smoothstep(3.35,4.05,q.y);float run=smoothstep(.50,.95,st*.74+.40*low+.46*hi);float pe=smoothstep(.62,.66,fbm(q*1.15+31.)+.20*low+.10*hi);float ck=smoothstep(.915,.945,ridg(q*.85+3.))*step(.42,fbm(q*.9+8.));float fi=fbm(q*24.)*.6+vn(q*110.)*.4;float h=fi*.25-pe*.55-ck*.9+fbm(q*3.)*.5;n=bump(n,h,.014);al=mix(vec3(.80,.785,.765),vec3(.36,.355,.345),run*.72)*(.93+.12*fi);al=mix(al,vec3(.42,.37,.32)*(.7+.5*fi),pe*.70);al*=1.-.55*ck;al=mix(al,vec3(.16,.19,.12),smoothstep(.55,.8,low*.8+fbm(q*3.3)*.4)*.55*(.4+.6*sp));'''+lian.WALL+'''if(where==0&&ttm.y>.001&&N.z>.5){float m=ink(q);al=mix(al,vec3(.022,.021,.023),clamp(m*(.72+.42*fi),0.,1.)*.96);}}
 else if(mat==6){float A=atan(L.z,L.x),a=A*28./6.28318,rr=length(L.xz)/.92;float rib=smoothstep(.395,.49,abs(fract(a)-.5));float fold=abs(fract(a)-.5);float fb=ridg(vec2(A*9.,rr*8.))*.5+fbm(vec2(A*40.,rr*46.))*.5;float fi=ridg(L.xz*70.)*.6+ridg(L.xz*31.+7.)*.4;float oil=fbm(L.xz*3.1+4.);float ring=smoothstep(.010,.002,abs(rr-.935))+.5*smoothstep(.006,.001,abs(rr-.33))+.35*smoothstep(.004,.001,abs(rr-.955));float h=fi*.18-rib*1.1-ring*.5+oil*.3-fold*.25;n=bump(n,h,.0075);vec3 red=mix(vec3(.245,.0095,.0075),vec3(.375,.021,.013),smoothstep(.25,.75,oil*.6+fb*.4))*(.86+.24*fi);al=mix(red,vec3(.105,.012,.010),rib*.60);al=mix(al,vec3(.085,.010,.009),clamp(ring,0.,1.)*.8);al*=1.-.25*smoothstep(.90,1.0,rr);tr=red*vec3(1.0,.62,.45)*(.85-.45*rib)*(.75+.5*fi);{float vm=verses(L.xz)*(1.-.12*float(where==2)*ttm.y);al=mix(al,vec3(.009,.007,.008),min(vm*1.08,.96));tr*=1.-.90*vm;}gl=.10;ro=.32;if(where==2&&ttm.y>.001){float m=ink(vec2(L.x,-L.z))*(.80+.30*fi);al=mix(al,vec3(.012,.009,.010),clamp(m,0.,1.)*.95);tr*=1.-.93*clamp(m,0.,1.);}}
 else if(mat==7||mat==8||mat==24||mat==25){float a=atan(L.z,L.x);vec2 q=vec2(a*70.,L.y*330.);float wv=sin(q.x*6.28)*sin(q.y*3.14);float tw=vn(q*.45)*.5+vn(q*.13)*.5;float sl=vn(vec2(a*220.,L.y*9.));n=bump(n,wv*.10+tw*.25,.0011);vec3 b=mat==7?vec3(.034,.036,.046):mat==24?vec3(.19,.185,.18):mat==8?vec3(.70,.655,.635):vec3(.62,.40,.41);al=b*(.80+.30*tw+.14*sl);float hem=mat==7?smoothstep(.030,.026,L.y-.105)*1.:0.;if(mat==7||mat==8){float e=smoothstep(.0035,.0,abs(L.y-.152))+smoothstep(.003,.0,abs(L.y-.168))*.6;float pat=smoothstep(.10,.0,abs(sin(a*34.)*.35+sin(L.y*260.)*.5))*smoothstep(.150,.146,L.y);al=mix(al,mat==7?vec3(.20,.16,.095):vec3(.64,.33,.36),clamp(e+pat*.55,0.,1.)*.8);}if(spring==0&&(mat==7||mat==24)){float sn_=smoothstep(.60,.86,n3(L,95.)*.45+n3(L,260.)*.55+.34*smoothstep(.26,.08,L.y)-.17);al=mix(al,vec3(.52,.54,.58),sn_*.62);}tr=al*(mat==8||mat==25?.30:.05);gl=.04;wr=.12;}
 else if(mat==9){float g=vn(L.xz*vec2(60.,14.)+L.y*30.);float r=ridg(vec2(L.x*22.+L.z*22.,L.y*4.));n=bump(n,r*.5+g*.2,.010);al=mix(vec3(.030,.027,.026),vec3(.105,.090,.080),r*.6+g*.35);al*=.74+.56*fbm(vec2((w.x+w.z)*1.7,w.y*.55)+3.);gl=.05;ro=.4;}
 else if(mat==30){float y=L.z*.5+.5;al=mix(vec3(.50,.16,.23),vec3(.68,.36,.42),y);tr=al*.35;wr=.1;}
'''+lian.GL+''' else if(mat==11){al=vec3(.86,.42,.50);tr=vec3(.50,.16,.22);wr=.2;}
 else if(mat==12){vec2 q=vec2(L.x*62.,atan(L.y-.16,L.z)*46.);float r_=floor(q.y);float a=abs(sin((q.x+r_)*1.5708)),st=abs(sin(q.y*3.1416));float h=sqrt(a)*sqrt(st);n=bump(n,h,.004);al=mix(vec3(.018,.016,.015),vec3(.100,.083,.066),h)*(.7+.5*hs(vec2(floor(q.x+r_),r_)));al*=1.-.6*smoothstep(.06,.02,abs(fract(L.x*2.9)-.5));gl=.05;}
 else if(mat==21){float r=length(L.xz);float A=atan(L.z,L.x);float vein=.5+.5*sin(A*60.+vn(vec2(A*9.,r*8.))*3.);vec3 pk=mix(vec3(.72,.20,.32),vec3(.90,.56,.63),smoothstep(.10,.80,r));pk=mix(pk,vec3(.95,.80,.81),smoothstep(.68,1.05,r)*.62);al=pk*(.92+.10*vein)*(.88+.20*E.x)*mix(.80,1.05,E.y);tr=pk*vec3(.62,.40,.42)*(.85+.2*vein);wr=.15;if(L.y>.42&&r<.42){al=mix(vec3(.55,.10,.16),vec3(.85,.58,.20),smoothstep(.44,.60,L.y));tr=al*.3;}if(r<.13)al*=vec3(.55,.30,.34);}
 else if(mat==22){vec2 q=vec2((w.x+w.z)*9.,w.y*5.);float r=ridg(q),f=fbm(vec2((w.x+w.z)*31.,w.y*17.)),c=vn(vec2((w.x-w.z)*120.,w.y*70.));n=bump(n,r*.8+f*.3+c*.06,.016);al=mix(vec3(.026,.021,.020),vec3(.135,.112,.098),smoothstep(.35,.85,r*.6+f*.4))*(.8+.4*c);al=mix(al,vec3(.13,.145,.105),smoothstep(.58,.75,fbm(vec2(w.x*5.,w.y*3.+w.z*4.)))*.45);gl=.04;}
 else if(mat==23){float a=atan(w.y-2.32,w.x);float jt=smoothstep(.030,.010,abs(fract(a*3.8197)-.5)*.52);float g=fbm(w.xy*13.)*.6+vn(w.xy*90.)*.4;n=bump(n,g*.4-jt,.012);al=vec3(.20,.198,.20)*(.55+.7*g)*(1.-.5*jt);gl=.04;}
 else if(mat==27){al=vec3(.045,.043,.047)*(.8+.4*vn(L.xz*160.));gl=.09;if(spring==0){float sn_=smoothstep(.45,.75,N.y*.55+n3(w,75.)*.55);al=mix(al,vec3(.66,.68,.72),sn_*.8);}}
 else if(mat==28){al=vec3(.78,.76,.72)*(.85+.2*vn(L.xy*140.));}
 else if(mat==29){float p=smoothstep(.25,.05,abs(length(fract(L.xz*21.)-.5)-.25));al=mix(vec3(.52,.13,.15),vec3(.80,.62,.40),p*.7);}
 float V=shade(w,g0,.010);vec3 P=mat==6?vec3(1):paper(w+g0*.004);float nl=dot(n,Ls);float df=wr>0.?max((nl+wr)/(1.+wr),0.)/(1.+wr*.35):max(nl,0.);vec3 c=al*Le*df*V*P;
 if(tr.x+tr.y>0.){float Vb=shade(w,-g0,mat==6?.0012:.006);c+=tr*Le*max(-dot(g0,Ls),0.)*Vb*(mat==6?vec3(1):P);}
 vec3 up=spring==1?vec3(.82,.68,.66):vec3(.62,.65,.70),dn=spring==1?vec3(.30,.235,.225):vec3(.46,.475,.50);c+=al*mix(dn,up,.5+.5*n.y)*.105*(.45+.55*V);if(mat==1||mat==26)c+=al*vec3(.045,.060,.090);if(tr.x>0.)c+=tr*up*.06;
 if(gl>0.){float f=gl+(1.-gl)*.55*pow(clamp(1.-dot(n,v),0.,1.),5.);vec3 R=reflect(-v,n);c+=sky(vec3(R.x,abs(R.y),R.z))*f*mix(.55,.30,ro)*(.35+.65*V);vec3 H=normalize(v+Ls+vec3(1e-5));c+=Le*V*P*pow(max(dot(n,H),0.),mix(180.,26.,ro))*gl*1.4;}
 c+=glow_;if(any(isnan(c))||any(isinf(c)))c=al*.5;c=clamp(c,0.,30.);o=vec4(air(c,w,eye),1);}'''
FD = '#version 430\nvoid main(){}'
VPE = F.VPE.replace('float a=T*(2.2+4.*e.z)', 'float a=T*(1.6+3.*e.z)')
FPE = '''#version 430
in vec2 u;in vec3 w,N;in vec4 E;uniform vec3 eye,Ls,Le;uniform mat4 LV;uniform sampler2DShadow SM;out vec4 o;'''+NZ+'''
void main(){float y=u.y*.5+.5;float k=sqrt(max(y*(1.-y),0.))*2.*(.55+.55*y);if(abs(u.x)>k||(y>.93&&abs(u.x)<.12))discard;vec3 n=normalize(N+vec3(0,1e-5,0));vec4 q=LV*vec4(w,1);vec3 s=q.xyz*.5+.5;float V=any(lessThan(s.xy,vec2(0)))||any(greaterThan(s.xy,vec2(1)))?1.:texture(SM,vec3(s.xy,s.z-.0006));float ve=.94+.06*sin(u.x*38./(.3+y));vec3 pk=mix(vec3(.80,.32,.42),vec3(.95,.70,.74),smoothstep(0.,.9,y))*ve;float l=dot(n,Ls);vec3 c=pk*Le*(max(l,0.)+.62*max(-l,0.))*V+pk*vec3(.60,.52,.55)*.20;o=vec4(air(c,w,eye),1);}'''
FBG = '#version 430\nin vec2 u;out vec4 o;uniform mat4 iVP;uniform vec3 eye;'+NZ+'''
void main(){vec4 h=iVP*vec4(u*2.-1.,1.,1);vec3 d=normalize(h.xyz/h.w-eye);vec3 c=sky(d);if(d.z<0.){vec3 w=eye+d*(60./max(-d.z,.06));float r1=2.6+3.4*fbm(vec2(w.x*.050+3.,1.))+1.2*fbm(vec2(w.x*.21,5.)),r2=5.5+7.*fbm(vec2(w.x*.028+9.,2.))+1.5*fbm(vec2(w.x*.13,7.));vec3 m2=spring==1?vec3(.72,.66,.72):vec3(.60,.625,.665),m1=spring==1?vec3(.60,.53,.57):vec3(.50,.52,.555);c=mix(c,mix(m2,c,.30+.35*smoothstep(0.,r2,w.y)),smoothstep(r2+.35,r2-.35,w.y)*.75);c=mix(c,mix(m1,c,.22+.4*smoothstep(0.,r1,w.y)),smoothstep(r1+.22,r1-.22,w.y)*.8);}o=vec4(c,1);}'''
VF = F.VF.replace('*(.0115+.010*e.z)', '*(.0105+.009*e.z)').replace('mix(.0021,.0046,e.w*e.w)', 'mix(.0016,.0042,e.w*e.w*e.w)').replace('smoothstep(.35,.9,d)', 'smoothstep(.5,1.6,d)').replace('max(1.9-d,0.)*.006', 'max(1.6-d,0.)*.004')
FF = '#version 430\nin vec2 u;in float a;out vec4 o;void main(){float m=smoothstep(1.,.2,abs(u.x))*smoothstep(1.,.35,abs(u.y))*a*.80;o=vec4(vec3(.60,.625,.665)*m,m);}'
FWA = '''#version 430
in vec2 u;layout(location=0) out vec4 o;uniform mat4 iVP,VP;uniform vec3 eye,Le,Ls;uniform float T,mixk;uniform vec4 bt;uniform sampler2D RB,RA;out float gl_FragDepth;'''+NZ+F.FWA[F.FWA.index('vec2 calm('):F.FWA.index('void main()')]+'''
void main(){vec4 h=iVP*vec4(u*2.-1.,1.,1);vec3 d=normalize(h.xyz/h.w-eye);if(d.y>-.0004)discard;float t=-eye.y/d.y;vec3 w=eye+d*t;if(t>70.||w.z<-10.1)discard;vec4 cp=VP*vec4(w,1);gl_FragDepth=cp.z/cp.w*.5+.5;float amp;vec2 wk=wake(w.xz,amp);float lod=1./(1.+t*.13);vec2 s=calm(w.xz)*(.35+.65*lod)+rings(w.xz)*lod+wk;vec2 e_=vec2(vn(w.xz*9.+T*.8)-vn(w.xz*9.+vec2(.05,0.)+T*.8),vn(w.xz*9.+T*.8)-vn(w.xz*9.+vec2(0.,.05)+T*.8));s+=e_*.10*lod;
 vec3 nn=normalize(vec3(-s.x*.55,1.,-s.y*.55));vec3 rd=reflect(d,nn);rd.y=max(rd.y,.004);float D=rd.z<-.02?clamp((-9.2-w.z)/rd.z,.05,14.):9.;vec3 PP=w+rd*D;vec4 qc=VP*vec4(PP.x,-PP.y,PP.z,1);vec2 q=qc.xy/max(qc.w,1e-3)*.5+.5;q=mix(q,1.-abs(1.-q),step(1.,q));q=clamp(abs(q),0.,1.);vec3 B=texture(RB,q).rgb,A=texture(RA,q).rgb;
 float n=fbm(w.xz*vec2(2.2,3.4)+s*3.);float k=smoothstep(0.,.22,mixk*1.25-n);vec3 c=mix(B,A,k);float cs=clamp(dot(-d,nn),0.,1.);float fr=.035+.965*pow(1.-cs,5.);fr=mix(fr,1.,.50);vec3 deep=mix(vec3(.050,.052,.046),vec3(.026,.032,.038),k);deep+=.02*fbm(w.xz*1.4);c=mix(deep,c*vec3(.95,.97,.98),fr);vec3 H=normalize(Ls-d);c+=Le*pow(max(dot(nn,H),0.),420.)*.55;o=vec4(air(c,w,eye),1);}'''
FP = '''#version 430
in vec2 u;out vec4 o;uniform sampler2D S,B,B2;uniform float T,dunk,expo;uniform vec2 px;'''+NOISE[:NOISE.index('vec3 fogc')]+'''
vec3 cv(vec3 x){vec3 x2=x*x,x4=x2*x2;return 15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232;}
vec3 agx(vec3 v){v=mat3(.842479062253094,.0423282422610123,.0423756549057051,.0784335999999992,.878468636469772,.0784336,.0792237451477643,.0791661274605434,.879142973793104)*v;v=clamp((log2(max(v,1e-6))+12.47393)/16.5,0.,1.);v=cv(v);float l=dot(v,vec3(.2126,.7152,.0722));v=pow(max(v,0.),vec3(1.62))*1.17;v=mix(vec3(dot(v,vec3(.2126,.7152,.0722))),v,1.16);v=mat3(1.19687900512017,-.0528968517574562,-.0529716355144438,-.0980208811401368,1.15190312990417,-.0980434501171241,-.0990297440797205,-.0989611768448433,1.15107367264116)*v;return clamp(v,0.,1.);}
void main(){vec2 p=u-.5;vec2 v=u;if(dunk>.002)v+=dunk*vec2(fbm(u*vec2(3.,5.)+T*2.)-.5,fbm(u*vec2(4.,3.)-T*2.4+7.)-.5)*.16;vec2 ca=p*dot(p,p)*.0014;vec3 sh_=textureLod(S,v,0.).rgb-textureLod(S,v,1.6).rgb;vec3 c=clamp(sh_*.55*(1.-dunk),-.12,.12)+vec3(textureLod(S,v+ca,dunk*3.5).r,textureLod(S,v,dunk*3.5).g,textureLod(S,v-ca,dunk*3.5).b);vec3 b=texture(B,v).rgb,b2=texture(B2,v).rgb;c+=(c-b)*.0;c=mix(c,b,.045)+max(b2-.55,0.)*vec3(.11,.085,.07);c=any(isnan(c))?vec3(.2):c;c*=1.80*expo*(1.-.62*dot(p,p));c=agx(c);float l=dot(c,vec3(.3,.55,.15));float g=(hs(u/px+fract(T)*61.)+hs(u/px*.5+fract(T*1.7)*37.)-1.);c+=g*.016*(1.-abs(l*2.-1.)*.6);o=vec4(c,1);}'''
def shoes():
    """closed cloth shoes with a stitched white sole, and the stocking that goes on up to the knee. The upper is a stack of level rings, so nothing can gape"""
    B, S, H = [], [], []; n = 72; a = np.linspace(0, 2*np.pi, n+1)
    foot = lambda a, k=1.: np.stack([(.040+.008*np.clip(np.cos(a), 0, 1)*(1-np.clip(np.cos(a), 0, 1)))*np.sin(a)*np.abs(np.sin(a))**-.0*k, np.where(np.cos(a) > 0, .150, .105)*np.cos(a)*k], -1)     # x, z round the sole, toe at +z
    for q in (-1, 1):
        o = np.array([q*.086, 0, .02]); rings = []
        for y, k in ((0, .985), (.004, 1.03), (.020, 1.035), (.024, 1.0)): f = foot(a, k); rings.append(np.stack([f[:, 0], 0*a+y, f[:, 1]], -1))
        R = np.array(rings); S.append(_ring(R+o)); L = []
        for u in np.linspace(0, 1, 26):       # from the welt to the ankle: the outline shrinks from the toe backwards
            f = foot(a); t = u**.62; back = .5-.5*np.cos(a); ank = np.stack([.039*np.sin(a), -.052+.047*np.cos(a)], -1); m = t[None] if 0 else np.clip(t*1.0, 0, 1); p = f*(1-m)+ank*m; rise = .024+.074*u**1.25*(.62+.38*back)+.018*u*back; bul = .006*np.sin(np.pi*min(u*1.4, 1)); d = p/np.maximum(np.linalg.norm(p, axis=-1, keepdims=True), 1e-6); p = p+d*bul; L.append(np.stack([p[:, 0], rise, p[:, 1]], -1))
        B.append(_ring(np.array(L)+o)); K = []
        for u in np.linspace(0, 1, 30): y = .075+.50*u; r = np.interp(u, [0, .08, .2, .5, 1], [.0385, .0375, .0390, .050, .056]); K.append(np.stack([r*np.sin(a), 0*a+y, -.052+.012*u+r*1.12*np.cos(a)], -1))
        H.append(_ring(np.array(K)+o))
    return np.concatenate(B), np.concatenate(H), np.concatenate(S)
def _ring(R):
    du = np.gradient(R, axis=0); dv = np.gradient(R, axis=1); dv[:, 0] = dv[:, -1] = (R[:, 1]-R[:, -2])/2; N = nz(np.cross(dv, du)); c = R-R[:, :-1].mean(1, keepdims=True); N = np.where((N*c).sum(-1, keepdims=True) < 0, -N, N); W = np.concatenate([R, N], -1); return np.stack([W[:-1, :-1], W[1:, :-1], W[1:, 1:], W[:-1, :-1], W[1:, 1:], W[:-1, 1:]], 2).reshape(-1, 6)
def robe(she):
    """outer robe, the lining edge it shows, and the skirt under it that reaches the instep"""
    def skirt(y0, y1, r0, r1, pl, seed, k0=1.35):
        g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, 12); am = g.uniform(.6, 1.2, 12)
        def f(u, v):
            A = v*2*np.pi; k = np.clip(u, 0, 1)**k0; fold = sum(am[i]*np.sin(A*n+ph[i]+.55*np.sin(A*2+ph[(i+3) % 12])+.45*np.sin(u*3.2+ph[(i+5) % 12])) for i, n in enumerate((4, 7, 11, 17, 26, 41)))/np.array(2.9); sh = np.sign(fold)*np.abs(fold)**.72; R = (r0+(r1-r0)*u**1.12)*(1+pl*k*sh); return np.stack([R*np.cos(A), y0+(y1-y0)*u+.012*k*np.sin(A*5+ph[0])*np.clip((u-.8)*5, 0, 1)+.022*np.abs(np.sin(A))**2*np.clip((u-.7)/.3, 0, 1), R*np.sin(A)*.72], -1)
        return grid(f, 110, 541)
    a = 1. if she else 1.04; return skirt(1.12, .092 if she else .115, .165, (.300 if she else .275)*a, .120 if she else .095, 11+she), skirt(.60, .030 if she else .062, .178, (.262 if she else .232)*a, .105, 31+she)
