"""kit.py : one stage for the whole film. A shot is a function of the song's time that says where the lens is, what stands there, what falls and in which season; this file lights and prints it.
Every frame is the mean of N cheap pictures, each with its own piece of sky, lens point and moment (see lux.py)."""
import sys, os, math, time, numpy as np, moderngl as mg, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import zhi, lux, trees, ferry3 as F, snow as Sn, hero as H0
from lux import hal, look2, persp, sm, key, NOISE, VQ, nz, rot, box, beam, tube, grid, lathe, shoes, robe
V3 = lambda *a: np.array(a, float); lerp = lambda a, b, k: np.asarray(a, float)*(1-k)+np.asarray(b, float)*k
# ---------------------------------------------------------------- seasons
P_ = lambda **k: {a: (np.array(b, float) if isinstance(b, (tuple, list)) else float(b)) for a, b in k.items()}
PAL = dict(
 winter=P_(skA=(.40, .42, .46), skB=(.66, .69, .74), glow=(0, 0, 0), sun=(-.50, .46, -.73), upC=(.62, .65, .70), dnC=(.46, .475, .50), fogK=.0088, fogM=.62, m2=(.60, .625, .665), m1=(.50, .52, .555), moss=0, snowy=1, fr=0, sunE=(0, 0, 0), skyE=(1.507, 1.571, 1.717), expo=1.0),
 spring=P_(skA=(.86, .72, .69), skB=(.56, .57, .70), glow=(1.5, .95, .62), sun=(-.50, .46, -.73), upC=(.82, .68, .66), dnC=(.30, .235, .225), fogK=.0072, fogM=.74, m2=(.72, .66, .72), m1=(.60, .53, .57), moss=1, snowy=0, fr=.42, sunE=(3.05, 2.42, 1.95), skyE=(1.47, 1.305, 1.26), expo=1.0),
 summer=P_(skA=(.60, .74, .66), skB=(.50, .63, .68), glow=(1.0, .95, .55), sun=(.42, .62, -.66), upC=(.60, .76, .62), dnC=(.20, .27, .18), fogK=.0085, fogM=.74, m2=(.55, .68, .66), m1=(.40, .53, .49), moss=1, snowy=0, fr=.46, sunE=(3.3, 3.0, 2.1), skyE=(1.02, 1.22, 1.12), expo=1.0),
 autumn=P_(skA=(.96, .75, .48), skB=(.66, .60, .58), glow=(1.7, .95, .38), sun=(-.72, .27, -.64), upC=(.80, .66, .50), dnC=(.32, .24, .17), fogK=.0125, fogM=.80, m2=(.80, .66, .50), m1=(.62, .48, .36), moss=.6, snowy=0, fr=.52, sunE=(3.6, 2.25, 1.10), skyE=(1.10, .93, .78), expo=1.0),
 pear=P_(skA=(.84, .86, .80), skB=(.58, .67, .76), glow=(1.3, 1.15, .85), sun=(.10, .34, -.93), upC=(.74, .80, .76), dnC=(.28, .31, .26), fogK=.0085, fogM=.80, m2=(.72, .78, .76), m1=(.55, .63, .60), moss=1, snowy=0, fr=.42, sunE=(3.0, 2.75, 2.25), skyE=(1.32, 1.38, 1.32), expo=1.0))
# two pigments a season washes its sky and hills with, as what the paper lets through: cool above and in the shade, warm at the horizon and in the light
for n_, a_, b_ in (('winter', (.60, .69, .80), (.97, .89, .84)), ('spring', (.58, .64, .82), (1., .70, .64)), ('summer', (.66, .77, .78), (1., .88, .66)), ('autumn', (.50, .56, .74), (1., .62, .30)), ('pear', (.40, .64, .74), (1., .90, .68))): PAL[n_]['hA'], PAL[n_]['hB'] = np.array(a_), np.array(b_)
def mixpal(a, b, k): a, b = [PAL[x] if isinstance(x, str) else x for x in (a, b)]; return {q: a[q]*(1-k)+b[q]*k for q in a}
MAN = {}
def _h(x): return tuple(int(x[i:i+2], 16)/255 for i in (0, 2, 4))
# colour of the sung words by season: 'dark' on light ground, 'light' on dark ground; (word, thin edge)
INK = dict(winter=dict(dark=(_h('1f3350'), _h('eef2f7')), light=(_h('dfe9f5'), _h('16202e'))), spring=dict(dark=(_h('5a1f3a'), _h('fdf1ee')), light=(_h('ffe3dc'), _h('3a1524'))), summer=dict(dark=(_h('123f33'), _h('eef8ef')), light=(_h('e6f6d8'), _h('0f2a22'))), autumn=dict(dark=(_h('5b2a10'), _h('fdf0da')), light=(_h('ffd98f'), _h('341807'))), pear=dict(dark=(_h('1d4650'), _h('f3faf4')), light=(_h('f2f7e6'), _h('17333a'))), night=dict(dark=(_h('2a2338'), _h('f3e9d6')), light=(_h('f6cf86'), _h('1c1420'))))
INKPICK = __import__('json').load(open(os.path.join(HERE, 'ink_pick.json'))) if os.path.exists(os.path.join(HERE, 'ink_pick.json')) else {}
def season_of(P):
    """which named palette a mixed one is nearest to"""
    f = lambda q: np.concatenate([np.atleast_1d(q[k]) for k in ('skA', 'skB', 'upC', 'dnC')]); a = f(P); return min(PAL, key=lambda n: float(np.abs(f(PAL[n])-a).sum()))
def rays(n, P):
    O = []; fr = float(P['fr']); k = int(round(n*fr)); sun = nz(P['sun']); order = np.random.default_rng(5).permutation(n)
    for i in range(n):
        u, v = hal(i+1, 2), hal(i+1, 3)
        if i < k: a, r = 6.2832*v, P.get('sprd', .13)*math.sqrt(u); t = nz(np.cross(sun, [0, 1, 0])); b = np.cross(t, sun); O.append((nz(sun+t*r*math.cos(a)+b*r*math.sin(a)), P['sunE']*.71*fr/.42*n/max(k, 1)*.42))
        else: s = .10+.90*u; c = math.sqrt(1-s*s); a = 6.2832*v; O.append((np.array([c*math.cos(a), s, c*math.sin(a)]), P['skyE']*(.35+2.2*s*s)/1.35*1.8*n/(n-k)))
    return [O[i] for i in order]
# ---------------------------------------------------------------- what falls: tint of base and tip, size
KIND = dict(peach=((.80, .32, .42), (.95, .70, .74), 1.), haitang=((.86, .42, .52), (.97, .82, .84), .92), lotus=((.90, .46, .58), (.97, .84, .84), 2.5), osman=((.82, .46, .07), (.95, .66, .20), .40), pear=((.80, .84, .74), (.95, .96, .92), .95), ash=((.60, .60, .62), (.80, .82, .85), .9))
LF = (.034, .066, .024), (.100, .150, .050); GOLD = (.16, .085, .022), (.50, .27, .050)
# ---------------------------------------------------------------- shaders: the ones of lux, with the season taken out into numbers
NZ2 = NOISE[:NOISE.index('vec3 fogc')]+'''uniform vec3 sun,skA,skB,glow,upC,dnC,m1,m2;uniform float fogK,fogM;uniform vec3 hA,hB;uniform float hT,hM;
vec3 sky(vec3 d){float h=smoothstep(-.06,.55,d.y);vec3 c=mix(skA,skB,h);float s=max(dot(d,sun),0.);return c+glow*(pow(s,14.)*.55+pow(s,3.)*.24);}
/* colour laid into wet paper: broad washes that run into one another, a darker line where a wash has dried, bare paper left for the clouds */
vec3 heaven(vec3 d){float y=max(d.y,0.),on=smoothstep(-.005,.07,d.y);vec2 p=d.xz/(y+.34)*1.15+vec2(.011*hT,.003*hT);float a=fbm(p*.85+3.1),b=fbm(p*vec2(1.5,2.1)+a*1.9-7.3),c=fbm(p*vec2(3.1,4.4)+b*2.6+11.7),g=fbm(p*vec2(9.,13.)+c*3.);float m=b*.62+c*.34+a*.16+g*.10;
 float up=smoothstep(.0,.42,y);float w1=smoothstep(.50,.78,m+.13*up)*on,w2=smoothstep(.60,.86,m*.8+a*.42)*on,dry=on*exp(-pow((m+.13*up-.545)*30.,2.))*.5+on*exp(-pow((m+.13*up-.70)*38.,2.))*.35;
 float s=max(dot(d,sun),0.);float low=exp(-y*6.5);vec3 q=sky(d)*mix(1.10,1.,up);vec3 cool=hA*hA;q*=mix(vec3(1),hA,up*.40);q*=mix(vec3(1),cool,w1*(.46+.12*up));q*=mix(vec3(1),hA*.80,w2*.55);q*=1.-dry*.07;
 q*=mix(vec3(1),hB,clamp(low*(.62+.5*(a-.5)*on)+.55*pow(s,5.),0.,1.)*(1.-.35*w1));float bare=smoothstep(.47,.33,m+.10*up)*smoothstep(.02,.16,y);q+=(mix(vec3(1.02,.99,.95),hB,.30)*max(q.g,.62)-q)*bare*.42;return mix(q*(1.+on*(.03*vn(p*160.)-.015)),sky(d),hM);}
vec3 air(vec3 c,vec3 w,vec3 eye){float d=length(w-eye);vec3 v=(w-eye)/d;float lo=exp(-max(w.y,0.)*.42);float k=1.-exp(-pow(d*fogK*(1.+1.1*lo),1.22));vec3 f=sky(normalize(vec3(v.x,max(v.y,.02)*.6+.03,v.z)))*fogM;return mix(c,f,clamp(k,0.,.97));}
'''
def rp(s, a, b, n=1): assert s.count(a) == n, (s.count(a), a[:140]); return s.replace(a, b)
FS = rp(lux.FS, lux.NZ, NZ2)
FS = rp(FS, 'uniform int where;', 'uniform vec4 clp;uniform int where,nU,npat;uniform mat4 Us[2];uniform vec2 Gy;uniform vec4 pt[8];uniform float moss,snowy,grey,tk_,burn;uniform vec3 tint,pA,pB,lfA,lfB;uniform sampler2D CV;')
FS = rp(FS, 'float sp=float(spring);', 'float sp=moss;')
i = FS.index('vec3 paper(vec3 p){'); j = FS.index('vec3 bump('); FS = FS[:i]+'''float patchm(vec2 h,out float ed){ed=0.;float m=0.;for(int i=0;i<npat;i++){vec2 d=h-pt[i].xy;float a=pt[i].z;d=vec2(d.x*cos(a)+d.y*sin(a),-d.x*sin(a)+d.y*cos(a));float s=pt[i].w;float e=max(abs(d.x),abs(d.y)*.82)+.004*sin(d.x*190.)*sin(d.y*170.);float in_=smoothstep(s,s-.004,e);m=max(m,in_);ed=max(ed,in_*smoothstep(s-.018,s-.010,e)*(.35+.65*step(.0,sin((abs(d.x)>abs(d.y)*.82?d.y:d.x)*420.))));}return m;}
vec3 paper(vec3 p){vec3 T_=vec3(1);for(int j=0;j<nU;j++){vec3 a=(Us[j]*vec4(p,1)).xyz,d=mat3(Us[j])*Ls;float y=-.2;float t=0.;vec2 h;for(int i=0;i<3;i++){t=(y-a.y)/(abs(d.y)<1e-3?1e-3:d.y);h=a.xz+d.xz*t;y=-.385*min(length(h),1.1);}if(t<.004)continue;float in_=smoothstep(.98,.80,length(h));if(in_<=0.)continue;float an=atan(h.y,h.x)*28./6.28318;float rib=smoothstep(.30,.46,abs(fract(an)-.5));float ed;float pm=j==0?patchm(h,ed):0.;vec3 q=mix(vec3(.62,.052,.030),vec3(.12,.125,.14),Gy[j]);q=mix(q,vec3(1.,.74,.52),pm*.92);T_*=mix(vec3(1),q*(1.-.35*rib),in_);}return T_;}
'''+FS[j:]
FS = rp(FS, 'if(where==0&&ttm.y>.001&&N.z>.5)', 'if(where==0&&ttm.y>.001&&abs(N.z)>.5)')
FS = FS.replace('spring==0&&', 'snowy>.5&&').replace('if(spring==0)', 'if(snowy>.5)')
FS = rp(FS, 'vec3 up=spring==1?vec3(.82,.68,.66):vec3(.62,.65,.70),dn=spring==1?vec3(.30,.235,.225):vec3(.46,.475,.50);', 'vec3 up=upC,dn=dnC;')
FS = rp(FS, 'wr=.15;if(L.y>.42', 'wr=.15;{float g_=dot(al,vec3(.33));al=mix(al,tint*(.38+g_*1.02),tk_);tr=al*vec3(.62,.54,.52);}if(L.y>.42')
FS = rp(FS, 'al=mix(red,vec3(.105,.012,.010),rib*.60);', '{vec2 X_=L.xz;float wisp=0.;for(int i=0;i<5;i++){float k_=float(i);vec2 p_=mat2(cos(k_*1.3),sin(k_*1.3),-sin(k_*1.3),cos(k_*1.3))*X_*(13.+3.*k_)+k_*7.3;p_+=.55*vec2(vn(p_*.7),vn(p_*.7+9.));vec2 c_=floor(p_*vec2(.55,2.2)),f_=fract(p_*vec2(.55,2.2))-.5;float on_=step(.62,hs(c_+k_));wisp+=on_*smoothstep(.055,.0,abs(f_.y+.22*sin(f_.x*5.+hs(c_)*6.)))*smoothstep(.5,.2,abs(f_.x));}float cl_=fbm(X_*6.3+3.)*.6+fbm(X_*17.)*.4,sp_=smoothstep(.80,.90,vn(X_*210.)*.6+vn(X_*95.)*.4);vec3 zhu=mix(vec3(.205,.0085,.0070),vec3(.415,.024,.0145),smoothstep(.20,.80,cl_))*(.84+.26*fi);zhu=mix(zhu,vec3(.520,.085,.050),clamp(wisp,0.,1.)*.26);zhu*=1.-.22*sp_;vec3 su=mix(vec3(.56,.51,.42),vec3(.80,.76,.67),smoothstep(.22,.78,cl_))*(.90+.14*fi);su=mix(su,vec3(.60,.52,.38),clamp(wisp,0.,1.)*.40);su=mix(su,vec3(.45,.36,.22),sp_*.5);red=grey<.5?zhu:grey>1.5?su:mix(red,vec3(.150,.146,.142)*(.72+.5*fb),grey);}al=mix(red,red*.30,rib*.60);')
FS = rp(FS, 'float vm=verses(L.xz)*', 'float vm=(grey>1.5?0.:1.)*verses(L.xz)*')      # her plain umbrella carries no writing
FS = rp(FS, 'al*=1.-.25*smoothstep(.90,1.0,rr);', 'al*=1.-.25*smoothstep(.90,1.0,rr);float pe_;float pm_=grey<.5?patchm(L.xz,pe_):0.;')
FS = rp(FS, "gl=.10;ro=.32;if(where==2", "if(pm_>0.){vec3 pc=vec3(.50,.27,.19)*(.80+.35*fi);al=mix(al,pc,pm_*.88);al=mix(al,vec3(.09,.03,.02),pe_*.75);tr=mix(tr,vec3(.95,.66,.44)*(.8+.4*fi)*(1.-.8*pe_),pm_);}gl=.10;ro=.32;if(where==2")
MORE = ''' else if(mat==2){float s=smoothstep(.34,.60,E.x)*snowy;vec3 lf=mix(vec3(.040,.050,.032),vec3(.12,.145,.085),E.z)*(.45+1.1*E.y);al=mix(lf,vec3(.70,.715,.745)*(.55+.45*E.y),s);tr=lf*.4*(1.-s);wr=.2;}
 else if(mat==31){vec2 q=L.xz;float r=length(q),A=atan(q.y,q.x);float v=smoothstep(.055,.0,abs(fract(A*3.3423)-.5)*r*.62)*smoothstep(1.02,.2,r);float v2=ridg(q*7.)*.5;n=bump(n,v*.8+v2*.3,.004);al=mix(vec3(.040,.082,.046),vec3(.085,.140,.074),v2+.25*E.x)*(.8+.4*E.z);al=mix(al,vec3(.20,.30,.14),v*.55);al=mix(al,vec3(.24,.17,.07),smoothstep(.90,1.01,r+.05*vn(q*9.))*.6*E.y);tr=al*vec3(1.05,1.18,.62)*(1.-.35*v);gl=.07;ro=.25;}
 else if(mat==32){vec2 q=vec2(w.x*cos(0.)+w.z*0.,w.y);float a=fbm(w.xy*3.+w.z*5.),b=n3(w,40.),c=n3(w,130.);float ch=0.;vec2 uv=L.xy;if(abs(normalize(N).z)>.6&&uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.){ch=texture(CV,vec2(uv.x,uv.y)).r;}n=bump(n,a*.4+b*.12+c*.05-ch*1.3,.010);al=mix(vec3(.045,.046,.050),vec3(.115,.113,.112),a*.6+b*.4);al=mix(al,vec3(.30,.285,.26),ch*.62);al=mix(al,vec3(.10,.13,.07),smoothstep(.50,.72,fbm(w.xy*2.3+9.)+.35*smoothstep(.9,.1,w.y))*moss*.7);gl=.10;ro=.30;}
 else if(mat==33){vec2 q=vec2(L.x,L.z);float g=ridg(vec2(q.x*1.6,q.y*26.+E.x))*.6+vn(vec2(q.x*9.,q.y*140.))*.4;n=bump(n,g,.006);al=mix(vec3(.090,.080,.072),vec3(.23,.205,.185),g)*(.75+.5*hs(floor(vec2(w.x*3.7,w.z*3.7))));gl=.06;ro=.4;}
 else if(mat==34){float s=E.x;vec3 lf=mix(lfA,lfB,s);al=lf*(.45+.75*E.y);tr=lf*vec3(1.4,1.2,.5);wr=.25;}
 else if(mat==35){float y=L.z*.5+.5;al=mix(pA,pB,y)*(.55+.25*y);{float q_=abs(L.x)/(.10+.42*sqrt(max(y*(1.-y),0.))*2.);al*=1.-.22*smoothstep(.09,.0,abs(fract(q_*4.2)-.5)*.5)*smoothstep(1.02,.2,y);}tr=al*.35;wr=.1;}
 else if(mat==37){al=vec3(.215,.205,.195)*(.8+.4*vn(L.xz*120.));}
 else if(mat==36){al=vec3(.055,.045,.040)*(.7+.6*vn(L.xz*90.+L.y*40.));gl=.06;}
'''
MORE += r''' else if(mat>=40&&mat<50){float wv=sin(L.x*2600.)*sin(L.y*2600.),tw=vn(L.xy*310.)*.5+vn(L.xy*90.)*.5,sl=vn(vec2(L.x*700.,L.y*26.));
  if(mat==40||mat==44||mat==45||mat==41||mat==46||mat==47||mat==49){n=bump(n,wv*.05+tw*.22,.0010);vec3 b=mat==40?vec3(.036,.042,.058):mat==44?vec3(.66,.615,.60):mat==45?mix(vec3(.60,.36,.38),vec3(.72,.66,.64),smoothstep(-.02,.42,L.z)):mat==41?vec3(.60,.59,.57):mat==46?(grey>.5?vec3(.020,.022,.030):vec3(.50,.33,.34)):mat==47?vec3(.72,.70,.68):vec3(.15,.148,.15);al=b*(.80+.30*tw+.14*sl);if(mat==40||mat==45){float e=smoothstep(.004,.0,abs(L.z-.030))+.6*smoothstep(.003,.0,abs(L.z-.044));al=mix(al,mat==40?vec3(.21,.165,.095):vec3(.60,.30,.33),clamp(e,0.,1.)*.75);}if(snowy>.5&&w.y<9.){float sn_=smoothstep(.62,.88,n3(L*1.3,95.)*.45+n3(L*1.3,260.)*.55+.26*smoothstep(.35,.95,N.y)-.08+.22*smoothstep(.16,.0,L.z)*step(mat==40?0.:9.,0.)-.14);al=mix(al,vec3(.55,.57,.61),sn_*.6);}tr=al*(mat==40||mat==46?.05:.30);gl=.035;wr=.14;}
  else if(mat==42){al=vec3(.56,.40,.335)*(.94+.10*tw);tr=vec3(.10,.025,.018);wr=.28;gl=.05;ro=.42;}
  else if(mat==43){float st=vn(vec2(L.x*900.+L.z*700.,L.y*22.));n=bump(n,st*.5,.0012);al=mix(vec3(.010,.0095,.011),vec3(.040,.034,.034),st*st);gl=.16;ro=.34;wr=.10;}
  else {al=vec3(.026,.025,.028)*(.7+.6*tw);gl=.10;ro=.35;}}
'''
FS = rp(FS, ' else if(mat==11){', MORE+' else if(mat==11){')
FS = rp(FS, 'void main(){vec3 n=dot(N,N)', 'void main(){if(dot(w,clp.xyz)>clp.w)discard;vec3 n=dot(N,N)')
FS = rp(FS, 'if(any(isnan(c))||any(isinf(c)))', 'c*=burn;if(any(isnan(c))||any(isinf(c)))')
VS = rp(rp(lux.VS, 'in vec3 p;in vec3 n;', 'in vec3 p;in vec3 n;in vec3 r;'), 'E=vec4(0);L=p;', 'E=vec4(0);L=mat>=40?r:p;')
FPE = rp(rp(lux.FPE, lux.NZ, NZ2), 'uniform sampler2DShadow SM;', 'uniform sampler2DShadow SM;uniform vec3 pA,pB;')
FPE = rp(rp(FPE, 'mix(vec3(.80,.32,.42),vec3(.95,.70,.74),smoothstep(0.,.9,y))', 'mix(pA,pB,smoothstep(0.,.9,y))'), 'pk*vec3(.60,.52,.55)*.20', 'pk*upC*.21')
FBG = rp(lux.FBG, lux.NZ, NZ2); FBG = FBG.replace('vec3 m2=spring==1?vec3(.72,.66,.72):vec3(.60,.625,.665),m1=spring==1?vec3(.60,.53,.57):vec3(.50,.52,.555);', ''); assert 'spring' not in FBG
i = FBG.index('vec3 c=sky(d);'); FBG = FBG[:i]+'o=vec4(heaven(d),1);}'
FW = rp(H0.FW, lux.NZ, NZ2); FW = rp(FW, 'if(t>70.||w.z<-10.1)discard;', 'if(t>90.||w.z<wl.x||w.z>wl.y||w.x<wl2.x||w.x>wl2.y)discard;'); FW = rp(FW, 'rd.z<-.02?clamp((-9.2-w.z)/rd.z,.05,14.):9.', 'abs(rd.z)>.02?clamp((zr-w.z)/rd.z,.05,30.):12.'); FW = rp(FW, 'uniform vec4 bt;', 'uniform vec4 bt;uniform vec2 wl,wl2;uniform float zr;uniform vec3 dpA;')
FW = rp(FW, 'deep+=.02*fbm(w.xz*1.4);', 'deep=dpA*(.8+.6*fbm(w.xz*1.4));'); FW = zhi.water(FW); assert 'spring' not in FW and 'spring' not in FS, [FS[m-60:m+40] for m in [FS.find('spring')]]
VR = rp(H0.VR, 'float s=mix(.0105,.0185,e.y)', 'float s=pS*mix(.0105,.0185,e.y)').replace('uniform float T,amt,pour;', 'uniform float T,amt,pour,pS;uniform vec3 org;').replace('in vec3 o;', 'in vec3 o;', 1)
i = VR.index('vec3 q=o;'); VR = VR[:i]+'vec3 q=o;'+VR[i+9:]
VR = VR.replace('gl_Position=VP*vec4(w,1);', 'w+=org;gl_Position=VP*vec4(w,1);').replace('distance(q,eye)', 'distance(q+org,eye)').replace('gl_ClipDistance[0]=w.y;', 'gl_ClipDistance[0]=w.y+org.y;')
VS2 = H0.VS2.replace('uniform float T,px,amt;', 'uniform float T,px,amt;uniform vec3 org;').replace('vec4 c0=VP*vec4(q,1);', 'q+=org;vec4 c0=VP*vec4(q,1);'); assert 'q+=org' in VS2
DRY = '{vec3 dq=q+ORG;if(dq.x>dry.x&&dq.x<dry.y&&dq.z>dry.z&&dq.z<dry.w&&dq.y<dryY)w=vec3(0,-50,0);}'
VR = VR.replace('w+=org;gl_', 'w+=org;'+DRY.replace('ORG', 'org')+'gl_').replace('uniform vec3 org;', 'uniform vec3 org;uniform vec4 dry;uniform float dryY;')
VS2 = VS2.replace('gl_ClipDistance[0]=w.y;', DRY.replace('ORG', 'vec3(0)')+'gl_ClipDistance[0]=w.y;').replace('uniform vec3 org;', 'uniform vec3 org;uniform vec4 dry;uniform float dryY;'); assert 'dq=' in VR and 'dq=' in VS2
VSB = rp(H0.VSB, 'float s=mix(.0105,.0185,e.y)', 'float s=pS*mix(.0105,.0185,e.y)').replace('uniform float T;', 'uniform float T,pS,sink;').replace('float vt=.75+.75*e.y;', 'float vt=(.75+.75*e.y)*sink;'); assert 'T,pS,sink' in VSB and '*sink' in VSB
VL = rp(H0.VL, 'float s=kind==0?mix(.0120,.0185,h3)', 'float s=kind==0?pS*mix(.0120,.0185,h3)').replace('uniform float T,per,amt,px;', 'uniform float T,per,amt,px,pS;')
FP = lux.FP.replace('uniform vec2 px;', 'uniform vec2 px;uniform sampler2D WD;uniform vec4 wr_;uniform vec4 wt;uniform vec3 wcol,wedge;uniform sampler2D WD2;uniform vec4 wr_2;uniform vec4 wt2;uniform vec3 wcol2,wedge2;uniform float fade;', 1)
FP = rp(FP, 'float l=dot(c,vec3(.3,.55,.15));float g=(hs(', 'if(wt2.y>.001){vec2 q=(u-wr_2.xy)/wr_2.zw;if(all(greaterThan(q,vec2(0)))&&all(lessThan(q,vec2(1)))){vec2 g=texture(WD2,q).rg;float m=g.r*smoothstep(0.,.16,wt2.x-g.g*12.)*wt2.y*(.84+.22*vn(u*vec2(900.,500.)));float bed=textureLod(WD2,q,4.5).r*smoothstep(0.,.5,wt2.x-textureLod(WD2,q,4.5).g/max(textureLod(WD2,q,4.5).r,.02)*12.)*wt2.y;float ed=max(textureLod(WD2,q,1.6).r,textureLod(WD2,q,2.4).r*1.25)*smoothstep(0.,.16,wt2.x-g.g*12.+.02)*wt2.y;bool li=wt2.z>.5;c=mix(c,li?mix(c,vec3(.03),.66):mix(c,vec3(.95),.50),clamp(bed*.9,0.,1.)*wt2.w);c=mix(c,wedge2,clamp(ed*1.6,0.,1.)*.80);c=mix(c,wcol2*(.90+.20*vn(u*vec2(700.,420.))),clamp(m,0.,1.)*.97);}}if(wt.y>.001){vec2 q=(u-wr_.xy)/wr_.zw;if(all(greaterThan(q,vec2(0)))&&all(lessThan(q,vec2(1)))){vec2 g=texture(WD,q).rg;float m=g.r*smoothstep(0.,.16,wt.x-g.g*12.)*wt.y*(.84+.22*vn(u*vec2(900.,500.)));float bed=textureLod(WD,q,4.5).r*smoothstep(0.,.5,wt.x-textureLod(WD,q,4.5).g/max(textureLod(WD,q,4.5).r,.02)*12.)*wt.y;float ed=max(textureLod(WD,q,1.6).r,textureLod(WD,q,2.4).r*1.25)*smoothstep(0.,.16,wt.x-g.g*12.+.02)*wt.y;bool li=wt.z>.5;c=mix(c,li?mix(c,vec3(.03),.66):mix(c,vec3(.95),.50),clamp(bed*.9,0.,1.)*wt.w);c=mix(c,wedge,clamp(ed*1.6,0.,1.)*.80);c=mix(c,wcol*(.90+.20*vn(u*vec2(700.,420.))),clamp(m,0.,1.)*.97);}}c*=fade;float l=dot(c,vec3(.3,.55,.15));float g=(hs(')
# ---------------------------------------------------------------- the stage
FPS = int(os.environ.get('FPS', 24))
# stretches where the hand that holds the lens is calmed: from, to, seconds of smoothing. Cuts and close follows are left alone
STEADY = [(14., 23., .35), (26., 36.6, .3), (39., 50., .35), (64.6, 69.5, .3), (69.5, 76.6, .3), (77.2, 82.4, .35), (117.9, 141.2, .28), (143., 154.6, .35), (155.3, 160., .35), (169.2, 174.7, .28), (175., 181., .3), (181.4, 184.9, .3), (185.1, 193.2, .3), (193.8, 205.9, .45), (207.7, 217.9, .35), (219.2, 231.9, .5), (232.1, 233.7, .3), (234.6, 247.4, .4), (248.6, 258.2, .3), (259., 269.2, .3), (270.2, 281.5, .35), (282.5, 294., .35), (301.2, 316., .4)]
def level(r):
    """less banking: small tilts are cut to a third, a full turn stays a full turn"""
    a = abs(r); return r*(.34+.66*sm(.30, 1.0, a))
def steady(s, shot, t, lo, hi, q):
    k = next((x for x in STEADY if x[0] < t < x[1]), None)
    if not k: return None
    w = min(k[2], (t-max(k[0], lo))*.45, (min(k[1], hi)-t)*.45)
    if w < .02: return None
    O = []
    for d, g in ((-2, .054), (-1, .244), (0, .404), (1, .244), (2, .054)):
        c = q if d == 0 else shot(s, min(max(t+d*w, lo+1e-4), hi-1e-4)); O.append((g, np.asarray(c['eye'], float), np.asarray(c['at'], float), float(c.get('fov', .6)), float(c.get('roll', 0.)), np.asarray(c.get('focus', c['at']), float)-np.asarray(c['eye'], float)))
    return [sum(o[0]*o[j] for o in O)/sum(o[0] for o in O) for j in (1, 2, 3, 4)]
EXTRA = []   # names of .glsl files beside this one, each holding more branches ' else if(mat==60){..}' for the solid shader
OLD = '''昔人生若只如初见何事秋风悲画扇等闲变却故人心却道故人心易变骊山语罢清宵半泪雨霖铃终不怨何如薄幸锦衣郎比翼连枝当日愿'''[1:]
class Stage:
    def __init__(s, W, H):
        s.W, s.H = W, H; c = s.c = mg.create_standalone_context(require=430, **({'backend': 'egl'} if os.name != 'nt' else {})); P = lambda v, f: c.program(vertex_shader=v, fragment_shader=f); ins = lambda v: v.replace('#version 430\n', '#version 430\n#define I\n'); FD = lux.FD
        fs = FS
        for n_ in EXTRA: fs = rp(fs, ' else if(mat==11){', open(os.path.join(HERE, n_), encoding='utf8').read()+' else if(mat==11){')
        fs = zhi.surface(fs); s.p = [P(VS, fs), P(ins(VS), fs)]; s.d = [P(VS, FD), P(ins(VS), FD)]; s.ppe, s.pf, s.pbg, s.pwa, s.pp, s.pl0, s.pl1, s.pbu = P(VR, FPE), P(VS2, lux.FF), P(VQ, FBG), P(VQ, FW), P(VQ, zhi.grade(FP)), P(VL, FPE), P(VL, F.FX), P(VSB, FPE); s.pcp = P(VQ, zhi.PASS)
        def tex(a, b, dt='f2', dep=True): t = c.texture((a, b), 4, dtype=dt); t.repeat_x = t.repeat_y = False; return t, c.framebuffer([t], c.depth_renderbuffer((a, b)) if dep else None)
        s.main, s.rf, s.acc = tex(W, H), tex(W, H), tex(W, H, 'f4', False); s.zd = zhi.depth(c, (W, H)); s.main = s.main[0], c.framebuffer([s.main[0]], s.zd); s.out = c.framebuffer([c.texture((W, H), 3)]); s.lo = [c.texture((W//4, H//4), 4, dtype='f2'), c.texture((W//8, H//8), 4, dtype='f2')]
        for t in s.lo: t.repeat_x = t.repeat_y = False
        s.sh = []
        for _ in range(2): d = c.depth_texture((4096, 4096)); d.compare_func = '<='; d.filter = mg.LINEAR, mg.LINEAR; d.repeat_x = d.repeat_y = False; s.sh.append((d, c.framebuffer(depth_attachment=d)))
        s.vq = {k: c.vertex_array(getattr(s, k), []) for k in ('pbg', 'pwa', 'pp', 'pcp')}; s.set_, s.umb_, s.txt_, s.car_ = {}, {}, {}, {}
        r = np.random.default_rng(2); n = 300000; Q = np.column_stack([r.uniform(-13, 13, n), r.uniform(0, 12, n), 9.-35*r.random(n), r.random((n, 4))]).astype('f4'); s.nf = n; s.vf = c.vertex_array(s.pf, [(c.buffer(Q.tobytes()), '3f 4f/i', 'o', 'e')]); n = 130000; Q = np.column_stack([r.uniform(-13, 13, n), r.uniform(0, 9.5, n), 5.-24*r.random(n), r.random((n, 4))]).astype('f4'); s.np = n; s.vp = c.vertex_array(s.ppe, [(c.buffer(Q.tobytes()), '3f 4f/i', 'o', 'e')])
        G_ = np.array([(x, y, j, k) for j in range(3) for x in range(math.floor(-7*(1.9+1.3*j)+j*17.3), math.ceil(7*(1.9+1.3*j)+j*17.3)) for y in range(math.floor(-9*(1.9+1.3*j)+j*17.3), math.ceil(6*(1.9+1.3*j)+j*17.3)) for k in (0, 1)], 'f4'); s.nl = len(G_); b = c.buffer(G_.tobytes()); s.vl0, s.vl1 = [c.vertex_array(p, [(b, '4f/i', 'g')]) for p in (s.pl0, s.pl1)]
        B, Hs, So = shoes(); lr = lambda V: [V.reshape(-1, 18)[(V.reshape(-1, 3, 6)[:, :, 0].mean(1) > 0) == q].reshape(-1, 6) for q in (False, True)]; m = s.mesh
        s.body = {w: ([(m(q), k) for q, k in zip(robe(w), (8, 25) if w else (7, 24))], [[(m(lr(V)[q]), k) for V, k in zip((B, Hs, So), (29, 28, 28) if w else (27, 27, 37))] for q in (0, 1)]) for w in (0, 1)}
        tor = lambda w: m(lathe([(.166, 1.10), (.170, 1.20), (.196, 1.32), (.170, 1.375), (.100, 1.40), (.0, 1.405)], .93 if w else 1.04, .70, 48, .0))
        for w in (0, 1): s.body[w][0].append((tor(w), 8 if w else 7))
        s.boat = [m(q) for q in F.boat2()]; s.petal = H0_petal(); s.cap = m(F.patch(3)); s.field = m(H0.snowfield()); s.verse = __import__('shi').tex(c); s.cpl = __import__('lian').tex(c); s.white = c.texture((2, 2), 2, np.zeros((2, 2, 2), 'f2').tobytes(), dtype='f2'); s.cv = s.carve()
    # ---- people baked by ren.py
    def ren(s, name, t, hold=True):
        """a person of a take at time t -> things, umbrella matrix (or None)"""
        if name not in MAN: MAN[name] = Man(s, name)
        return MAN[name].at(t)
    def snowcap(s, k):
        """snow on the paper: k = 0 the heap of the hero shot, 1 lying close along the paper down to the rim"""
        k = round(k*40)/40
        if not hasattr(s, 'cap_'): s.cap_ = {}; s.capv = H0.snowfield()
        if k not in s.cap_:
            V = s.capv.copy(); q = np.linspace(0, 1, 60); rf = q*.92*np.sin(1.02+.36*q)*1.02; yf = -q*.92*np.cos(1.02+.36*q)*1.02; an = 1.02+.36*q; c = lambda f: np.concatenate([[0], np.cumsum((f[1:]+f[:-1])/2)])/59*.92*1.06; ru, yu = c(np.sin(an)), c(-np.cos(an)); r_ = np.hypot(V[:, 0], V[:, 2]); u = np.clip(r_/rf[-1], 0, 1); y0 = np.interp(r_, rf, yf); y1 = np.interp(u*ru[-1]*.985, ru, yu); sc = 1+(ru[-1]*.985/rf[-1]-1)*k; V[:, 1] += (y1-y0)*k; V[:, 0] *= sc; V[:, 2] *= sc; T = V[:, :3].reshape(-1, 3, 3)
            sl = np.interp(u, np.linspace(0, 1, 60), np.gradient(yu, ru)-np.gradient(yf, rf)); n = V[:, 3:6].copy(); d = V[:, [0, 2]]/np.maximum(np.hypot(V[:, 0], V[:, 2]), 1e-6)[:, None]; n[:, 0] -= n[:, 1]*sl*d[:, 0]*k; n[:, 2] -= n[:, 1]*sl*d[:, 1]*k; V[:, 3:6] = nz(n); s.cap_[k] = s.mesh(V)
        return s.cap_[k]
    def carve(s):
        """an old poem cut in stone, twelve columns"""
        from PIL import Image, ImageDraw, ImageFont; import words as Wd; f = ImageFont.truetype(Wd.D+'font/kai.ttf', 118); im = Image.new('L', (1024, 1536), 0); d = ImageDraw.Draw(im)
        for i, ch in enumerate(OLD[:56]): c_, r_ = i//8, i % 8; d.text((1024-95-c_*139, 130+r_*182), ch, font=f, fill=255, anchor='mm', stroke_width=2, stroke_fill=255)
        t = s.c.texture((1024, 1536), 1, cv2.GaussianBlur(np.asarray(im)[::-1], (0, 0), 1.6).copy().tobytes()); t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.anisotropy = 8.; t.repeat_x = t.repeat_y = False; return t
    def mesh(s, V):
        V = np.asarray(V)
        if V.shape[1] == 9: b = s.c.buffer(V.astype('f4').tobytes()); return s.c.vertex_array(s.p[0], [(b, '3f 3f 3f', 'p', 'n', 'r')]), s.c.vertex_array(s.d[0], [(b, '3f 24x', 'p')])
        b = s.c.buffer(np.asarray(V).astype('f4').tobytes()); return s.c.vertex_array(s.p[0], [(b, '3f 3f', 'p', 'n')]), s.c.vertex_array(s.d[0], [(b, '3f 12x', 'p')])
    def inst(s, V, O): b, o = s.c.buffer(V.astype('f4').tobytes()), s.c.buffer(O.astype('f4').tobytes()); u = lambda p: [(b, '3f 3f', 'p', 'n') if 'n' in p else (b, '3f 12x', 'p'), (o, '3f 3f 3f 3f 4f/i', 'o', 'X', 'Y', 'Z', 'e') if 'e' in p else (o, '3f 3f 3f 3f 16x/i', 'o', 'X', 'Y', 'Z')]; return s.c.vertex_array(s.p[1], u(s.p[1])), s.c.vertex_array(s.d[1], u(s.d[1])), len(O)
    def put(s, p, **k):
        for n, v in k.items():
            if n in p: p[n].write(v.astype('f4').tobytes()) if isinstance(v, np.ndarray) else setattr(p[n], 'value', v)
    def umbmesh(s, a):
        k = round(a, 3)
        if k not in s.umb_: cn, rb = F.umbrella(max(a, .02)); s.umb_[k] = s.mesh(cn), s.mesh(H0.ribs() if a > .97 else rb)
        return s.umb_[k]
    def set(s, name, build):
        """a place: list of (mesh rows, material), list of (leaf mesh, rows, material)"""
        if name not in s.set_: t = time.time(); M, I = build(); s.set_[name] = [(s.mesh(V), m) for V, m in M if len(V)], [(s.inst(V, O), m) for V, O, m in I if len(O)]; print('set', name, round(time.time()-t, 1), flush=True)
        return s.set_[name]
    def carpet(s, name, make):
        """petals that have come to rest. rows from make(): x y z, tilt normal; more of them show as the amount grows"""
        if name not in s.car_:
            P, N, k = make(); r = np.random.default_rng(len(name)); n = len(P); X = nz(np.cross(N, r.normal(0, 1, (n, 3)))); Z = np.cross(X, N); q = (r.uniform(.011, .019, n)*k)[:, None]; e = r.random((n, 4)); o = np.argsort(e[:, 0]); O = np.concatenate([P, X*q, N*q, Z*q*1.25, e], 1)[o]; s.car_[name] = s.inst(s.petal if n < 30000 else H0_petal(5, 4), O)
        return s.car_[name]
    def person(s, she, p, yaw=0., ph=None, stride=.17, lean=0., lift=0., top=True):
        """complete from the waist down: coat, underskirt, stockings, shoes; ph = walking phase in steps, None = standing"""
        p = np.asarray(p, float); R = rot(0, yaw, 0); O = []; a = 0. if ph is None else ph*math.pi; sw = 0 if ph is None else math.sin(a); M = np.eye(4); S_ = np.eye(3); S_[2, 1] = -.05*(ph is not None)+lean; S_[0, 1] = .020*math.cos(a)*(ph is not None); M[:3, :3] = R@S_; M[:3, 3] = p+[0, (.012*abs(math.cos(a)) if ph is not None else 0), 0]; O += [(v, m, M, True) for v, m in s.body[she][0][:None if top else 2]]
        for q, sg in ((0, 1), (1, -1)):
            f = sw*sg; z = stride*f; up = max(math.cos(a)*sg, 0)*.055 if ph is not None else (lift if q == 1 else 0); F_ = np.eye(4); pit = (-.35*max(-f, 0)*(up > 0)+.10*max(f, 0)) if ph is not None else 0; F_[:3, :3] = R@rot(-pit, 0, 0); F_[:3, 3] = p+R@np.array([0, up, z]); O += [(v, m, F_, True) for v, m in s.body[she][1][q]]
        return O
    def text(s, a, px=150):
        """one sung line as writing: single column or row. a = time near its first character"""
        if a in s.txt_: return s.txt_[a]
        from words import Words; import words as Wd; from PIL import Image, ImageDraw, ImageFont
        if not hasattr(s, 'lines'): s.lines = [q for q in Words(1920, 1080).L if q[0] > 5]
        i = min(range(len(s.lines)), key=lambda z: abs(s.lines[z][0]-a)); q = s.lines[i]; f = ImageFont.truetype(Wd.D+'font/'+('chill_qh.ttf' if q[0] < 12 else 'chill_lc.otf'), int(px*(.94 if q[0] < 12 else 1.0))); parts = [[]]; k = 0
        nx = s.lines[i+1][0] if i+1 < len(s.lines) else 1e9; la = max(q[3]); sq = min(1., (nx-.30-q[0])/max(la-q[0], .1)); T_ = [q[0]+(y-q[0])*sq for y in q[3]]
        for x, y in zip(q[2], T_):
            if x == ' ': parts.append([])
            else: parts[-1].append((x, y))
        n = sum(map(len, parts))
        if len(parts) == 1 and n > 7: c_ = {8: 4, 9: 5, 10: 5, 11: 6, 12: 7, 13: 7, 14: 7}.get(n, (n+1)//2); parts = [parts[0][:c_], parts[0][c_:]]
        rows_ = max(len(p)+(1.0 if j else 0) for j, p in enumerate(parts)); im = np.zeros((int((rows_+.2)*px*1.02), int(px*1.12*len(parts)), 2), 'f4')
        for j, p in enumerate(parts):
            for r_, (x, tm) in enumerate(p):
                g = Image.new('L', (px, px), 0); ImageDraw.Draw(g).text((px/2, px/2), x, font=f, fill=255, anchor='mm', stroke_width=0 if q[0] < 12 else 1, stroke_fill=255); g = np.asarray(g, 'f4')/255; yy, xx = np.mgrid[0:px, 0:px]/px; X = int((len(parts)-1-j)*px*1.12); Y = int((r_+(1.0 if j else 0))*px*1.02); im[Y:Y+px, X:X+px, 0] = np.maximum(im[Y:Y+px, X:X+px, 0], g); im[Y:Y+px, X:X+px, 1] = np.clip((tm-q[0]+.32*(yy+.35*xx))/12, 0, 1)*np.maximum(g, .0)+np.clip((tm-q[0])/12, 0, 1)*(g <= 0)
        t = s.c.texture((im.shape[1], im.shape[0]), 2, im[::-1].astype('f2').tobytes(), dtype='f2'); t.repeat_x = t.repeat_y = False; t.build_mipmaps(); t.filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; t.anisotropy = 8.; nx = s.lines[i+1][0] if i+1 < len(s.lines) else 1e9; last = max(y for z_, y in zip(q[2], T_) if z_ != ' '); s.nxt_ = getattr(s, 'nxt_', {}); s.nxt_[a] = nx; s.txt_[a] = (t, q[0], max(min(q[1], nx), last+1.45), im.shape[1]/im.shape[0]); return s.txt_[a]
    # ---- one picture
    def pal(s, P, L, E): return dict(sun=tuple(nz(P['sun'])), Ls=tuple(map(float, L)), Le=tuple(map(float, E)), **{k: tuple(map(float, P[k])) for k in ('skA', 'skB', 'glow', 'upC', 'dnC', 'm1', 'm2')}, hA=tuple(map(float, P.get('hA', PAL['winter']['hA']))), hB=tuple(map(float, P.get('hB', PAL['winter']['hB']))), **{k: float(P[k]) for k in ('fogK', 'fogM', 'moss', 'snowy')})
    def cast(s, k, q, L, t):
        c = s.c; C = np.asarray(q.get('sc', q['at']), float); R = q.get('sr', 8.6); up = np.array([0, 1., .01]) if abs(L[1]) < .97 else np.array([0, 0, 1.]); V = look2(C+L*26, C, up); P = np.eye(4); P[0, 0] = P[1, 1] = 1/R; P[2, 2] = -2/50.; P[2, 3] = -(51.+1.)/50.; LV = P@V; d, f = s.sh[k]; f.use(); f.clear(depth=1.); c.enable_only(mg.DEPTH_TEST); s.put(s.d[0], VP=LV.T, T=float(t)); s.put(s.d[1], VP=LV.T, T=float(t))
        for h in q['things']:
            v, m, M, on = h[:4]
            if on: s.put(s.d[0], mat=m, M=M.T); v[1].render()
        for v, m in q['inst']:
            if m != 35: s.put(s.d[1], mat=21 if m in (34, 31) else m); v[1].render(instances=v[2])
        return LV
    def world(s, fb, VP, eye, t, q, P, L, E, LV, k):
        c = s.c; e3 = tuple(map(float, eye)); f = fb[1]; f.use(); f.clear(0, 0, 0, 1, depth=1.); c.enable_only(mg.NOTHING); s.verse.use(14); s.cpl.use(15); cm = dict(VP=VP.T, eye=e3, T=float(t), **zhi.jit(s), VSS=14, CPL=15, hT=float(t), hM=float(q.get('plain', 0.)), LV=LV.T, burn=float(q.get('burn', 1.)), **s.pal(P, L, E)); s.put(s.pbg, iVP=np.linalg.inv(VP).T, **cm); s.vq['pbg'].render(vertices=3); c.enable_only(mg.DEPTH_TEST); c.enable_direct(0x3000); s.sh[k][0].use(3); s.cv.use(6); U = q['umbs']; Us = [np.linalg.inv(u['M']) for u in U[:2]]+[np.eye(4)]*2; op = [u for u in U[:2] if u.get('a', 1.) > .5]
        w_ = q.get('write'); wh, tr, tm = 9, (0., 0., 1., 1.), (0., 0.); s.white.use(5)
        if w_ and t < s.text(w_['a'])[2]+.3: tx, a, b, asp = s.text(w_['a']); tx.use(5); wh, tr, tm = w_['where'], w_['rect'] if len(w_['rect']) == 4 else (w_['rect'][0], w_['rect'][1], w_['rect'][2]*asp, w_['rect'][2]), (float(t-a), float(1-sm(b-.3, b+.2, t)))
        pt = (q.get('pt') or [])[:8]; kw = dict(**cm, SM=3, TX=5, CV=6, where=wh, trc=tr, ttm=tm, nU=len(op), clp=(0., 0., 0., 1.), npat=len(pt), Uo=1., wet=float(q.get('wet', 1.)), tint=tuple(q.get('tint', (1., 1., 1.))), tk_=float(q.get('tintk', 0.)), Gy=tuple((float(u.get('grey', 0.)) for u in (op+[{}, {}])[:2])))
        for p in s.p:
            s.put(p, lfA=tuple(q.get('lfA', LF[0])), lfB=tuple(q.get('lfB', LF[1])), **kw)
            if 'Us' in p: p['Us'].write(np.stack([np.linalg.inv(u['M']) for u in op]+[np.eye(4)]*(2-len(op))).transpose(0, 2, 1).astype('f4').tobytes())
            if 'pt' in p: p['pt'].write(np.array(pt+[(0, 0, 0, 0)]*(8-len(pt)), 'f4').tobytes())
        nl_, lp_ = zhi.lamps(q['things'])
        for p in s.p:
            s.put(p, wtr=float(bool(q.get('water'))), nlp=nl_)
            if 'lp4' in p: p['lp4'].write(lp_.tobytes())
        for h in q['things']:
            v, m, M = h[:3]; s.put(s.p[0], mat=m, M=M.T); len(h) > 4 and s.put(s.p[0], **h[4]); v[0].render(); len(h) > 4 and s.put(s.p[0], clp=(0., 0., 0., 1.), burn=float(q.get('burn', 1.)), nU=len(op))
        for u in U: cn, rb = s.umbmesh(u.get('a', 1.)); s.put(s.p[0], mat=6, M=u['M'].T, grey=float(u.get('grey', 0.))); cn[0].render(); s.put(s.p[0], mat=9); rb[0].render()
        A, B = q.get('pab', KIND['lotus'][:2]); s.put(s.p[1], pA=A, pB=B)
        for v, m in q['inst']: s.put(s.p[1], mat=m); v[0].render(instances=v[2])
        for h in q.get('carpets', []): name, make, kind, am = h[:4]; v = s.carpet(name, make); A, B, _ = KIND[kind]; s.put(s.p[1], mat=35, pA=A, pB=B, clp=h[4] if len(h) > 4 else (0., 0., 0., 1.)); (am > 0) and v[0].render(instances=max(int(v[2]*min(am, 1)), 1))
        s.put(s.p[1], clp=(0., 0., 0., 1.))
        org = tuple(map(float, q.get('org', (0, 0, 0))))
        for kind, am, pour in q.get('falls', []):
            if am <= 0: continue
            A, B, sz = KIND[kind]; s.put(s.ppe, **{**cm, 'T': float(s.t0+(t-s.t0)*.35+hash_(kind))}, SM=3, amt=float(am), pour=float(pour), pS=sz, pA=A, pB=B, org=org, dry=tuple(map(float, q.get('dry', (9e3, 9e3, 0, 0)))), dryY=float(q.get('dryY', 4.))); s.vp.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.np)
            if q.get('water'): s.put(s.pl0, **cm, SM=3, per=q['water'].get('per', 2.4), amt=float(min(am*1.6, 1)), px=.001, kind=0, pS=sz, pA=A, pB=B); s.vl0.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nl)
        for O, kind in q.get('cloud', []):
            if not len(O): continue
            O = np.asarray(O, 'f4'); A, B, sz = KIND[kind]; k = (kind, len(O)); 
            if not hasattr(s, 'cl_'): s.cl_ = {}
            if k not in s.cl_: b = s.c.buffer(reserve=len(O)*64); g_ = s.c.buffer((s.petal if len(O) < 20000 else H0_petal(5, 4)).astype('f4').tobytes()); s.cl_[k] = b, s.c.vertex_array(s.p[1], [(g_, '3f 3f', 'p', 'n'), (b, '3f 3f 3f 3f 4f/i', 'o', 'X', 'Y', 'Z', 'e')])
            s.cl_[k][0].write(O.tobytes()); s.put(s.p[1], mat=35, pA=A, pB=B); s.cl_[k][1].render(instances=len(O))
        for name, make, kind, sink in q.get('bursts', []):
            if name not in s.car_: s.car_[name] = (lambda A: (s.c.vertex_array(s.pbu, [(s.c.buffer(A.astype('f4').tobytes()), '3f 3f 4f 1f/i', 'o', 'd', 'e', 'b')]), len(A)))(make())
            A, B, sz = KIND[kind]; va, n = s.car_[name]; s.put(s.pbu, **cm, SM=3, pS=sz, pA=A, pB=B, sink=float(sink)); va.render(mg.TRIANGLE_STRIP, vertices=4, instances=n)
        for fn in q.get('draw', []): fn(s, cm, VP, eye, t, q)
        c.disable_direct(0x3000); return cm
    def flakes(s, fb, cm, px, tf, q):
        c = s.c; am = q.get('snow', 0.)
        if am <= 0: return
        org = tuple(map(float, q.get('org', (0, 0, 0)))); fb[1].use(); fb[1].depth_mask = False; c.enable_only(mg.DEPTH_TEST | mg.BLEND); c.enable_direct(0x3000); c.blend_func = mg.ONE, mg.ONE_MINUS_SRC_ALPHA; s.put(s.pf, **{**cm, 'T': float(tf)}, px=px, amt=float(am), fall=tuple(q.get('wind', (.62, -2.3, 0.))), org=org, dry=tuple(map(float, q.get('sdry', q.get('dry', (9e3, 9e3, 0, 0))))), dryY=float(q.get('dryY', 4.))); s.vf.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nf)
        if q.get('water'): s.put(s.pl1, **cm, per=1.3, amt=float(am), px=px, kind=1, pS=1., tone=(.60, .625, .665)); s.vl1.render(mg.TRIANGLE_STRIP, vertices=4, instances=s.nl)
        c.disable_direct(0x3000); fb[1].depth_mask = True
    def frame(s, t, shot, lo, hi, N=32):
        """shot(s, t) -> dict; [lo, hi) = the time this shot is on screen"""
        c = s.c; s.acc[1].use(); s.acc[1].clear(0, 0, 0, 0); r = np.random.default_rng(9).random(4); s.t0 = t; q0 = shot(s, t); P0 = q0['pal'] if isinstance(q0['pal'], dict) else PAL[q0['pal']]; R0 = rays(N, P0); mr = (q0.get('water') or {}).get('mirror'); Pm = (lambda x: x if isinstance(x, dict) else PAL[x])(mr(s, t)['pal']) if mr else None; Rm = rays(N, Pm) if mr else None
        ca_ = .012; cal = [steady(s, shot, t+d, lo, hi, q0) if d == 0 else steady(s, shot, t+d, lo, hi, shot(s, min(max(t+d, lo+1e-4), hi-1e-4))) for d in (-ca_, 0, ca_)] if any(x[0] < t < x[1] for x in STEADY) else None
        if cal and any(c is None for c in cal): cal = None
        for i in range(N):
            s.si = i; j = [(hal(i+1, b)+x) % 1 for b, x in zip((5, 7, 11, 13), r)]; tt = min(max(t+(j[0]-.5)*.40/24, lo+1e-4), hi-1e-4); q = shot(s, tt);
            if cal: u_ = (tt-t)/ca_; q = dict(q, eye=cal[1][0]+(cal[2][0]-cal[0][0])*u_*.5, at=cal[1][1]+(cal[2][1]-cal[0][1])*u_*.5, fov=cal[1][2]+(cal[2][2]-cal[0][2])*u_*.5, roll=cal[1][3]+(cal[2][3]-cal[0][3])*u_*.5)
            q['roll'] = level(q.get('roll', 0.)); eye = np.asarray(q['eye'], float).copy(); at = np.asarray(q['at'], float); fov = q.get('fov', .6); V = look2(eye, at, np.asarray(q.get('up', (0, 1, 0)), float)); f = nz(at-eye); fo = max(float((np.asarray(q.get('focus', at), float)-eye)@f), .06); ra, an = math.sqrt((i+.5)/N)*q.get('ap', .006), 2.39996*i; Pj = persp(fov, s.W/s.H, .03, 320.); lx, ly = ra*math.cos(an), ra*math.sin(an); k = 1/math.tan(fov/2); V[0, 3] -= lx; V[1, 3] -= ly; Pj[0, 2] = -lx/fo*k/(s.W/s.H)+(j[1]-.5)*2/s.W; Pj[1, 2] = -ly/fo*k+(j[2]-.5)*2/s.H; ro = q.get('roll', 0.); Rl = np.eye(4); Rl[0, 0] = Rl[1, 1] = math.cos(ro); Rl[0, 1] = -math.sin(ro); Rl[1, 0] = math.sin(ro); VP = Pj@Rl@V; px = 2*math.tan(fov/2)/s.H; L, E = R0[i]; LV = s.cast(0, q, L, tt); wa = q.get('water'); P = q['pal'] if isinstance(q['pal'], dict) else PAL[q['pal']]
            if wa:
                VM = VP@np.diag([1., -1, 1, 1]); em = eye*[1, -1, 1]
                if mr: qm = mr(s, tt); Lm, Em = Rm[i]; LM = s.cast(1, qm, Lm, tt); cm = s.world(s.rf, VM, em, tt, qm, Pm, Lm, Em, LM, 1); s.flakes(s.rf, cm, px, t, qm)
                else: cm = s.world(s.rf, VM, em, tt, q, P, L, E, LV, 0); s.flakes(s.rf, cm, px, t, q)
            cm = s.world(s.main, VP, eye, tt, q, P, L, E, LV, 0)
            if wa:
                s.main[1].use(); c.enable_only(mg.DEPTH_TEST); s.rf[0].build_mipmaps(); s.rf[0].filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; s.rf[0].use(0); s.put(s.pwa, **{**cm, 'iVP': np.linalg.inv(VP).T}, RB=0, RA=0, mixk=0., softk=float(zhi.ON*wa.get('soft', .35 if mr else 1.)), per=wa.get('per', 2.4) if q.get('snow', 0) <= .3 else 1.3, rk=float(wa.get('rk', .7)), bt=tuple(map(float, wa.get('bt', (0, 0, 1e6, 1)))), wl=wa.get('wl', (-80., 80.)), wl2=wa.get('wl2', (-80., 80.)), zr=float(wa.get('zr', -9.2)), dpA=tuple(wa.get('deep', (.030, .034, .036)))); s.vq['pwa'].render(vertices=3)
            s.flakes(s.main, cm, px, t, q); c.enable_only(mg.BLEND); c.blend_func = mg.ONE, mg.ONE; s.acc[1].use(); s.main[0].use(0); zhi.feed(s, s.pcp, VP, eye, fov, i, N, q.get('zhi', 1.), cm, q.get('mist'), q.get('mtop', 2.6)); s.vq['pcp'].render(vertices=3); c.enable_only(mg.NOTHING)
        a = np.frombuffer(s.acc[0].read(), 'f4').reshape(s.H, s.W, 4)[..., :3]; l4 = cv2.resize(a, (s.W//4, s.H//4), interpolation=cv2.INTER_AREA); l8 = cv2.resize(l4, (s.W//8, s.H//8), interpolation=cv2.INTER_AREA); p4 = lambda x, g: np.dstack([cv2.GaussianBlur(x, (0, 0), g), np.ones(x.shape[:2], 'f4')]).astype('f2').tobytes(); s.lo[0].write(p4(l4, s.H/260)); s.lo[1].write(p4(l8, s.H/130)); s.acc[0].build_mipmaps(); s.acc[0].filter = mg.LINEAR_MIPMAP_LINEAR, mg.LINEAR; s.out.use(); s.acc[0].use(0); s.lo[0].use(1); s.lo[1].use(2); wd = q0.get('sub'); wt, wr = (0., 0., 0., 0.), (0., 0., 1., 1.); wc = INK['winter']['dark']; s.white.use(7); s.white.use(8); kw2 = dict(WD2=8, wt2=(0., 0., 0., 0.))
        if wd:
            act = []
            for w in wd:
                tx, a_, b_, asp = s.text(w['a'])
                if a_-.05 <= t < b_+.55: act.append((a_, b_, tx, asp, w))
            act = sorted(act, key=lambda q: q[0])[-2:]; put_ = []
            for a_, b_, tx, asp, w in act:
                h0 = w.get('h', .42); h = h0*1.15; wd_ = h*asp*s.H/s.W; pk = next((v for q, v in INKPICK.items() if abs(float(q)-a_) < .12), None); w = dict(w, light=pk[0], bed=pk[1]) if pk else w
                sn = w.get('tone') or (q0['pal'] if isinstance(q0['pal'], str) else season_of(q0['pal'])); d_ = INK.get(sn, INK['winter'])['light' if w.get('light', 0) > .5 else 'dark']
                put_.append([float(np.clip(w['x']-.0652*wd_, .025, .975-wd_)), max(w['y']-(h-h0)*.7, .03), wd_, h, float(t-a_), float(1-sm(b_-.25, b_+.5, t)), float(w.get('light', 0)), float(w.get('bed', .5)), w.get('col', d_[0]), w.get('edge', d_[1]), tx, a_])
            if len(put_) == 2:
                o, n_ = put_; go = float(sm(n_[11]-.40, n_[11]+.25, t))
                if abs(o[0]-n_[0]) < .16 and o[1] < n_[1]+n_[3] and n_[1] < o[1]+o[3]: o[0] += (1 if n_[0] < .5 else -1)*go*(max(n_[2], o[2])*.86+.012); o[0] = float(np.clip(o[0], .015, .985-o[2]))
                o[5] *= 1-.25*go; o[10].use(8); kw2 = dict(WD2=8, wr_2=tuple(o[:4]), wt2=tuple(o[4:8]), wcol2=tuple(map(float, o[8])), wedge2=tuple(map(float, o[9])))
            if put_: n_ = put_[-1]; n_[10].use(7); wr, wt, wc = tuple(n_[:4]), tuple(n_[4:8]), (n_[8], n_[9])
        s.put(s.pp, **kw2, zhi=zhi.ON, cool=float(P0['snowy']), S=0, B=1, B2=2, WD=7, wr_=wr, wt=wt, wcol=tuple(map(float, wc[0])), wedge=tuple(map(float, wc[1])), T=float(t), px=(1/s.W, 1/s.H), dunk=0., expo=float(q0.get('expo', 1.)*P0['expo']), fade=float(q0.get('fade', 1.))); s.vq['pp'].render(vertices=3); return np.frombuffer(s.out.read(components=3, alignment=1), 'u1').reshape(s.H, s.W, 3)[::-1]
class Sub:
    def __init__(s, va, first, n): s.va, s.a, s.n = va, first, n
    def render(s): s.va.render(mg.TRIANGLES, vertices=s.n, first=s.a)
class Man:
    """vertices of one take, silk made finer, normals smooth, sorted by material"""
    KEY = {1: 42, 2: 43, 3: 48, 4: 49, 5: (40, 44), 6: 46, 7: (40, 45), 8: (40, 44), 9: 47, 12: 41, 13: 46, 20: 42, 21: 42, 25: 43, 26: 43, 27: 43, 28: 43}
    def __init__(m, s, name):
        import scipy.sparse as sp; D_ = os.path.join(HERE, '..', '数据', 'ren', name+'.npz'); z = np.load(D_, allow_pickle=True); m.s, m.z = s, {k: z[k] for k in z.files}; z = m.z; g = int(bool(z['girl'])); m.girl = g; ny = z['Y'].shape[1]; nx = z['X'].shape[1]; m.t0 = float(z['t0']); m.N = len(z['X']); pick = lambda k: (lambda q: q[g] if isinstance(q, tuple) else q)(m.KEY[k]); rid = z['rid'].astype(int); F, K, R = [], [], [z['rv']]; rows, cols, vals = [np.arange(ny)], [np.arange(ny)], [np.ones(ny)]; o = ny; rf = z['rf']; ok = np.isin(rid[rf[:, 0]], list(m.KEY)); rf = rf[ok]; F.append(rf); K.append(np.array([pick(k) for k in rid[rf[:, 0]]])); yb = z['rv'][:, 1].min()
        R[0] = np.stack([z['rv'][:, 0]+z['rv'][:, 2]*.7, z['rv'][:, 1], z['rv'][:, 1]*0+1], 1)
        for nm, a, r, c, wr, lk in z['parts']:
            a, r, c = int(a)+ny, int(r), int(c); H = int(lk) == 2 or nm.startswith('red'); fu, fv = (2, 2); X0 = z['X'][0][a-ny:a-ny+r*c].reshape(r, c, 3)
            def op(n, f, wrap):
                q = np.arange(n*f if wrap else (n-1)*f+1)/f; i = np.floor(q).astype(int); u = q-i; W = np.stack([-.5*u+u*u-.5*u**3, 1-2.5*u*u+1.5*u**3, .5*u+2*u*u-1.5*u**3, -.5*u*u+.5*u**3], 1); J = np.stack([i-1, i, i+1, i+2], 1); J = J % n if wrap else np.clip(J, 0, n-1); A = sp.csr_matrix((W.ravel(), (np.repeat(np.arange(len(q)), 4), J.ravel())), (len(q), n)); return A
            A, B = op(r, fu, False), op(c, fv, bool(wr)); Q = sp.kron(A, B).tocoo(); rows.append(Q.row+o); cols.append(Q.col+a); vals.append(Q.data); r2, c2 = A.shape[0], B.shape[0]; I = np.arange(r2*c2).reshape(r2, c2)+o; n1 = np.roll(I, -1, 1) if wr else I[:, 1:]; I0 = I if wr else I[:, :-1]; f = np.concatenate([np.stack([I0[:-1], n1[:-1], n1[1:]], -1).reshape(-1, 3), np.stack([I0[:-1], n1[1:], I0[1:]], -1).reshape(-1, 3)]); F.append(f); K.append(np.full(len(f), pick(int(lk)))); o += r2*c2; wd = np.linalg.norm(np.diff(X0, axis=1), axis=2).mean()*c; ht = np.linalg.norm(np.diff(X0, axis=0), axis=2).mean()*r; uu, vv = np.meshgrid(np.linspace(0, wd, c2), np.linspace(ht, 0, r2)); R.append(np.stack([uu.ravel(), vv.ravel(), (vv if nm == 'skirt' else vv*0+1).ravel()], 1))
        m.S = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), (o, ny+nx)).astype('f4'); F = np.concatenate(F); K = np.concatenate(K); q = np.argsort(K, kind='stable'); F, K = F[q], K[q]; m.F = F; n = len(F); m.A = sp.csr_matrix((np.ones(3*n, 'f4'), (F.T.ravel(), np.tile(np.arange(n), 3))), (o, n)); m.idx = F.reshape(-1); m.rng = [(int(k), int(np.searchsorted(K, k))*3, int((K == k).sum())*3) for k in np.unique(K)]; R = np.concatenate(R).astype('f4'); c = s.c; m.rb = c.buffer(R[m.idx].tobytes()); m.buf = []; m.key = {}
        for _ in range(6): b = c.buffer(reserve=len(m.idx)*24); m.buf.append((b, c.vertex_array(s.p[0], [(b, '3f 3f', 'p', 'n'), (m.rb, '3f', 'r')]), c.vertex_array(s.d[0], [(b, '3f 12x', 'p')])))
        m.n = 0; print('person', name, len(F), 'faces', flush=True)
    def at(m, t):
        z = m.z; f = min(max((t-m.t0)*24, 0), m.N-1.001); f = round(f*4)/4; i = int(f); a = f-i
        if f not in m.key:
            V = np.concatenate([z['Y'][i]*(1-a)+z['Y'][min(i+1, m.N-1)]*a, z['X'][i]*(1-a)+z['X'][min(i+1, m.N-1)]*a]); P = m.S@V; e = P[m.F]; N = m.A@np.cross(e[:, 1]-e[:, 0], e[:, 2]-e[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-9; k = m.n % 6; m.n += 1; m.key = {q: v for q, v in m.key.items() if v != k}; m.key[f] = k; m.buf[k][0].write(np.concatenate([P, N], 1)[m.idx].astype('f4').tobytes())
        b, v, d = m.buf[m.key[f]]; T = [((Sub(v, o, n), Sub(d, o, n)), k, np.eye(4), True) for k, o, n in m.rng]; u = z['U'][i]*(1-a)+z['U'][min(i+1, m.N-1)]*a; return T, (axis_umb(u[:3], u[3:]) if abs(u[3:]).sum() > .1 else None)
def axis_umb(ap, ax, spin=0., a=1., grey=0.):
    ax = nz(ax); x = nz(np.cross(ax, [0, 0, 1.]) if abs(ax[2]) < .95 else np.cross(ax, [1., 0, 0])); z_ = np.cross(x, ax); M = np.eye(4); M[:3, :3] = np.stack([x, ax, z_], 1)@rot(0, spin, 0); M[:3, 3] = ap; return dict(M=M, a=a, grey=grey)
def petals_at(P, seed=0, size=1., a=None, N=None):
    """rows for q['cloud']: petals at places P (n x 3) (n and order fixed over time), turning with a (n angles), N = normals if they lie on something"""
    P = np.asarray(P, float); n = len(P); r = np.random.default_rng(seed); ax = nz(r.normal(0, 1, (n, 3))); u = nz(np.cross(ax, [.3, 1, .1])); w = np.cross(ax, u); e = r.random((n, 4)); a = (np.zeros(n) if a is None else np.asarray(a, float))+e[:, 3]*6.28; X = u*np.cos(a)[:, None]+w*np.sin(a)[:, None]; Y = np.cross(X, ax)*-1 if N is None else np.asarray(N, float)
    if N is not None: X = nz(np.cross(Y, ax))
    Z = np.cross(X, Y); k = (r.uniform(.011, .019, n)*size)[:, None]; return np.concatenate([P, X*k, Y*k, Z*k*1.25, e], 1)
def hash_(k): return {'peach': 0., 'haitang': 11., 'lotus': 23., 'osman': 37., 'pear': 51., 'ash': 67.}[k]
def H0_petal(a=9, b=7): return grid(lambda u, v: (lambda y, w: np.stack([(v*2-1)*w*.8, .30*(v*2-1)**2*w+.22*(u-.5)**2, (y-.5)*2], -1))(u, np.sqrt(np.clip(u*(1-u), 0, 1))*2*(.55+.55*u)), a, b)
def umb(hub, tilt=0., yaw=0., roll=0., spin=0., a=1., grey=0.):
    """tilt leans the top towards the direction yaw (0 = +z, towards the usual lens)"""
    M = np.eye(4); M[:3, :3] = rot(0, yaw, 0)@rot(0, 0, roll)@rot(tilt, 0, 0)@rot(0, spin, 0); M[:3, 3] = hub; return dict(M=M, a=a, grey=grey)
def place(p, ry=0., rz=0., rx=0., k=1.): M = np.eye(4); M[:3, :3] = rot(rx, ry, rz)*k; M[:3, 3] = p; return M
I4 = np.eye(4)
def run(SHOTS, argv):
    """OUT.jpg t t .. W H N   |   OUT.mkv T0 T1 W H N"""
    a = argv; t0 = time.time(); find = lambda t: next((f, lo, hi) for (lo, f), hi in reversed(list(zip(SHOTS, [x[0] for x in SHOTS[1:]]+[1e9]))) if t >= lo-1e-6)
    if a[0].endswith('.jpg'):
        V = [float(x) for x in a[1:]]; W, H, N = map(int, V[-3:]); g = Stage(W, H); print('built', round(time.time()-t0, 1), flush=True)
        for i, t in enumerate(V[:-3]): t1 = time.time(); f, lo, hi = find(t); im = g.frame(t, f, lo, hi, N); cv2.imwrite(a[0].replace('.jpg', f'{i}.jpg'), im[..., ::-1], [1, 94]); print(t, f.__name__, round(time.time()-t1, 2), flush=True)
    else:
        import subprocess; T0, T1, W, H, N = float(a[1]), float(a[2]), int(a[3]), int(a[4]), int(a[5]); g = Stage(W, H); n0, n1 = round(T0*FPS), round(T1*FPS); t0 = time.time(); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', *(['-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr', '-cq', '19', '-b:v', '0', '-maxrate', '45M' if W >= 1920 else '24M', '-bufsize', '60M', '-spatial-aq', '1', '-g', '48'] if W >= 1280 else ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14']), '-pix_fmt', 'yuv420p', a[0]], stdin=subprocess.PIPE)
        for i in range(n0, n1): f, lo, hi = find(i/FPS); p.stdin.write(g.frame(i/FPS, f, lo, hi, N).tobytes()); (i % 12 == 0) and print(i-n0, n1-n0, round(time.time()-t0, 1), flush=True)
        p.stdin.close(); p.wait(); print('done', flush=True)
