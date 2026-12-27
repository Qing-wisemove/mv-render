"""zhi.py : depth in the picture. Dark where two things meet, light thrown from one surface to its neighbour, and a print with body. ZHI=0 in the environment turns all of it off"""
import os, numpy as np, moderngl as mg
ON = float(os.environ.get('ZHI', 1.))
PASS = """#version 430
in vec2 u;out vec4 o;uniform sampler2D S,DZ;uniform float k,on,turn,foc;uniform mat4 iVP;uniform vec3 eye;uniform vec2 pix;uniform sampler2DShadow SM;uniform mat4 LV;uniform vec3 Ls,Le,upC;uniform float T,mist,mtop,mcap;
float hh(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float nn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(hh(i),hh(i+vec3(1,0,0)),f.x),mix(hh(i+vec3(0,1,0)),hh(i+vec3(1,1,0)),f.x),f.y),mix(mix(hh(i+vec3(0,0,1)),hh(i+vec3(1,0,1)),f.x),mix(hh(i+vec3(0,1,1)),hh(i+vec3(1,1,1)),f.x),f.y),f.z);}
vec3 at(vec2 q){vec4 h=iVP*vec4(vec3(q,textureLod(DZ,q,0.).r)*2.-1.,1.);return h.xyz/h.w;}
float lum(vec3 c){return dot(c,vec3(.3,.55,.15));}
void main(){vec3 c=texture(S,u).rgb;float z=texture(DZ,u).r;if(on>0.&&z<.99999){
 vec3 P=at(u),a=at(u+vec2(pix.x,0.))-P,a_=P-at(u-vec2(pix.x,0.)),b=at(u+vec2(0.,pix.y))-P,b_=P-at(u-vec2(0.,pix.y));
 vec3 N=cross(dot(a,a)<dot(a_,a_)?a:a_,dot(b,b)<dot(b_,b_)?b:b_);vec3 v=eye-P;float D=length(v);N=normalize(N);if(dot(N,v)<0.)N=-N;
 float g=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.2832+turn;float occ=0.,big=0.;vec3 ind=vec3(0.);
 for(int i=0;i<10;i++){float m=(float(i)+.5)/10.;bool wide=(i&1)==1;float R=wide?1.35:.30;float r=clamp(R*foc/D,3.*pix.y,wide?.20:.09)*(wide?m:sqrt(m));float an=g+float(i)*2.39996;vec2 q=u+vec2(cos(an)*pix.x/pix.y,sin(an))*r;
  if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)continue;vec3 d=at(q)-P;float dd=dot(d,d),l=sqrt(dd)+1e-5;float h=max(dot(d,N)/l-.10-.0008*D,0.)*max(1.-dd/(R*R),0.);if(wide){big+=h;ind+=min(textureLod(S,q,0.).rgb,vec3(2.))*h;}else occ+=h;}
 float far=1./(1.+D*D/1500.);float A=pow(clamp(1.-occ*.30,.0,1.),1.1)*pow(clamp(1.-big*.24,0.,1.),1.1);float dark=smoothstep(.10,.012,lum(c));A=max(A,mix(.42,.66,dark));A=mix(1.,A,.86*far*on*(1.-smoothstep(1.2,2.6,lum(c))));if(abs(P.y)<.02&&N.y>.96)A=mix(A,1.,.55);
 vec3 tone=c/(lum(c)+.12);c=c*mix(vec3(A),vec3(1.),vec3(.06,.045,.075)*(1.-A))+tone*ind*.060*far*on;}
 if(on*mist>0.&&eye.y>.02){vec3 e=at(u),r=e-eye;float L=length(r);r/=L;L=min(z<.99999?L:70.,70.);
  // low mist that drifts over the water: walked along the ray, lit through the shadow map so that light falls in shafts
  float t0=0.;if(eye.y>mtop){if(r.y>=-1e-4)L=0.;else t0=(eye.y-mtop)/-r.y;}else if(r.y>1e-4)L=min(L,(mtop-eye.y)/r.y);
  float j=fract(52.9829189*fract(dot(gl_FragCoord.xy+7.,vec2(.06711056,.00583715)))+turn*.38197),T_=1.;vec3 S_=vec3(0.);float hg=pow(max(dot(r,Ls),0.),6.);
  if(L>t0+.05)for(int i=0;i<9;i++){float a=(float(i)+j)/9.;float t=t0+(L-t0)*a*a,dt=(L-t0)*2.*a/9.;vec3 p=eye+r*t;float y=max(p.y,0.);vec3 w=p*vec3(.34,.9,.34)+vec3(-.10*T,.03*T,.045*T);float n=nn(w)*.62+nn(w*2.3+4.)*.38;
   float dn=mist*smoothstep(.30,.78,n)*exp(-y*1.05)*smoothstep(mtop,mtop*.6,y)*smoothstep(5.,19.,t);vec4 s=LV*vec4(p,1.);vec3 q=s.xyz*.5+.5;float V=all(greaterThan(q,vec3(0)))&&all(lessThan(q,vec3(1)))?texture(SM,vec3(q.xy,q.z-.002)):1.;
   float ab=1.-exp(-dn*dt);S_+=T_*ab*(upC*.62+Le*V*(.055+.34*hg));T_*=1.-ab;}
  float al=1.-T_,cap=mcap*(1.-exp(-al/mcap));if(al>1e-4)c=mix(c,S_/al,cap);}
 o=vec4(c*k,k);}"""
def depth(c, size): d = c.depth_texture(size); d.compare_func = ''; d.filter = mg.NEAREST, mg.NEAREST; d.repeat_x = d.repeat_y = False; return d
def feed(s, prog, VP, eye, fov, i, N, on=1., cm=None, mist=None, top=2.6, sm=0):
    """uniforms of the gather pass for sample i"""
    s.zd.use(13); kw = dict(S=0, DZ=13, k=1./N, on=float(ON*on), turn=float(i*2.39996), foc=.5/float(np.tan(fov/2)), iVP=np.linalg.inv(VP).T, eye=tuple(map(float, eye)), pix=(1./s.W, 1./s.H))
    cm = dict(cm or {}); cm.setdefault('upC', (.82, .68, .66) if cm.get('spring') else (.62, .65, .70)); up_ = sum(cm['upC'])/3; cool = float(cm.get('snowy', 0. if cm.get('spring') else 1.)); dk_ = up_ < .40; mist = mist if mist is not None else .060+.015*cool+.030*dk_; cap = .11+.05*cool*(not dk_)+.08*dk_; s.sh[sm][0].use(3); s.put(prog, **{**(cm or {}), **kw}, SM=3, mist=float(mist), mtop=float(top), mcap=float(cap))
# the print: only lamps and lit windows bloom, a tight core and a wide red-gold skirt; a little body in the middle tones; ink-green in the shadows, less of it in spring
GRADE = "if(zhi>0.){float Lb=dot(b2,vec3(.3,.55,.15)),Lc=dot(c,vec3(.3,.55,.15));float mid=smoothstep(.02,.10,Lc)*smoothstep(1.1,.55,Lc);c*=mix(1.,clamp(pow((Lc+.03)/(Lb+.03),.11),.86,1.15),zhi*mid);vec3 q1=b/max(b.r,1e-3),q2=b2/max(b2.r,1e-3);float f1=smoothstep(.22,.32,q1.g)*smoothstep(.70,.60,q1.g)*smoothstep(.52,.36,q1.b)*smoothstep(.30,.75,b.r),f2=smoothstep(.22,.34,q2.g)*smoothstep(.70,.60,q2.g)*smoothstep(.62,.42,q2.b)*smoothstep(.12,.45,b2.r);c+=zhi*(b*f1*vec3(.10,.085,.060)+b2*f2*vec3(.26,.125,.052));}"
TONE = "if(zhi>0.){float L_=dot(c,vec3(.3,.55,.15));vec3 k3=c*c*(3.-2.*c);c=mix(c,k3,.27*zhi*smoothstep(.06,.30,L_));c=mix(vec3(L_),c,1.+.05*zhi);c+=(vec3(-.004,.004,.012)*mix(.4,1.,cool)+.006)*(1.-smoothstep(0.,.26,L_))*zhi;}"
WET = """if(ZH>0.&&wtr>.5&&!(mat==50||mat==51||mat==21||mat==35||mat==34||mat==6||mat==9||mat==11||mat==31||mat==92||mat==74)){float h_=w.y;float we=exp(-max(h_,0.)/.17)*smoothstep(-.4,-.02,h_)*(.72+.55*(fbm(w.xz*2.3+w.y*4.)-.45));we=clamp(we,0.,1.)*(1.-.85*smoothstep(.45,.6,al.g));al*=mix(1.,.54,we);gl=max(gl,.13*we);ro=mix(ro,.15,we);}
 """
LAMP = """if(ZH>0.)for(int i=0;i<nlp;i++){vec3 l_=lp4[i].xyz-w;float r2=dot(l_,l_);c+=al*vec3(2.3,.98,.27)*lp4[i].w*.052/(r2+.035)*max(dot(n,l_)/sqrt(r2+1e-4)*.75+.25,0.);}
 """
def surface(fs):
    """wet foot of everything that stands in the water, and the lamp's light on the wood round it"""
    a = 'float V=shade(w,g0,.010);'; b = 'if(any(isnan(c))||any(isinf(c)))c=al*.5;'
    b = b if fs.count(b) == 1 else 'c*=burn;if(any(isnan(c))'
    if fs.count(a) != 1 or fs.count(b) != 1: raise SystemExit('the surface shader has changed')
    fs = fs.replace(a, WET+a).replace(b, LAMP+b).replace('+oil*.3-fold*.25;', '+oil*.3-fold*.25+ZH*3.6*fold*fold;')     # the paper sags a little between two ribs
    k = fs.index('\n')+1
    return fs[:k]+'#define ZH %.1f\nuniform float wtr;uniform int nlp;uniform vec4 lp4[4];\n' % ON+fs[k:]
def lamps(things, at=(-2.60, 1.12, .32)):
    """the paper lamps of the boats in this shot"""
    L = [(*(np.asarray(h[2])@np.array([*at, 1.]))[:3], float(h[4].get('burn', 1.)) if len(h) > 4 else 1.) for h in things if h[1] == 52][:4]
    return len(L), np.array(L+[(0, 0, 0, 0)]*(4-len(L)), 'f4')
def grade(fp):
    a = 'c*=1.80*expo*'; b = 'float l=dot(c,vec3(.3,.55,.15));float g=(hs('
    if fp.count(a) != 1 or fp.count('c=agx(c);') != 1: raise SystemExit('the print has changed')
    return fp.replace('uniform vec2 px;', 'uniform vec2 px;uniform float zhi,cool;', 1).replace(a, GRADE+a).replace('c=agx(c);', 'c=agx(c);'+TONE).replace('clamp(sh_*.55*', 'clamp(sh_*(.55-.33*zhi)*').replace('dot(p,p)*.0014;', 'dot(p,p)*.0014*(1.-zhi);')
# water: what stands near its own reflection stays sharp, what is high or far runs out along the water. One jittered look per sample, the mean of the samples does the rest
SOFT = """uniform vec2 jit;uniform float softk=%.2f;
vec2 soft(vec2 q,float h){vec2 r=fract(vec2(hs(gl_FragCoord.xy*.73+3.1),hs(gl_FragCoord.yx*.57+17.3))+jit);float a=r.x*6.28318,m=sqrt(r.y)*.00125*softk*clamp(h-.35,0.,8.);return clamp(q+vec2(cos(a)*.5,sin(a)*2.1)*m,.0008,.9992);}
""" % ON
def jit(s): i = getattr(s, 'si', 0); return dict(jit=((i*.6180340)%1, (i*.7548777+.31)%1))
def water(fw):
    a = 'vec3 B=texture(RB,q).rgb,A=texture(RA,q).rgb;'
    if fw.count(a) != 1: raise SystemExit('the water has changed')
    return fw.replace(a, 'q=soft(q,PP.y);'+a).replace('void main(){', SOFT+'void main(){', 1)
