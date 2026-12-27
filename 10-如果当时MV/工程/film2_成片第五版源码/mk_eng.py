"""builds eng.py from the first film's engine.py: second render target for normals and part numbers, ink lines, new materials, lamps, crowd"""
import sys; s = open(sys.argv[1], encoding='utf8').read()
def rep(a, b, n=1): global s; assert s.count(a) >= 1, a[:70]; s = s.replace(a, b) if n == 0 else s.replace(a, b, n)
# ---- vertex stage: fish that swim, crowd read from a texture
rep("in vec4 i0; in vec4 i1; in vec4 i2; in vec4 ix;\n#endif", "in vec4 i0; in vec4 i1; in vec4 i2; in vec4 ix;\n#endif\nuniform sampler2D ax,an; uniform int nvx,nfr; uniform float cyc;")
rep("void main(){vec3 q=p,m=n;\n", """vec3 tf(sampler2D s,int f){int k=(f%nfr)*nvx+gl_VertexID;return texelFetch(s,ivec2(k%4096,k/4096),0).xyz;}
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
""")
rep("if(fig.w>.5){float y=p.y;", "if(fig.w>.5&&fig.w<1.5){float y=p.y;")
rep("iv=ix;\n", "iv=ix;\n", 1)
# ---- fragment stage
rep("in vec4 xx; in vec4 iv; out vec4 o;\nuniform int mat;", "in vec4 xx; in vec4 iv; layout(location=0) out vec4 o; layout(location=1) out vec4 g;\nuniform mat4 VW; uniform vec3 pal[16]; uniform vec3 pal2[16]; uniform vec4 PL[28]; uniform vec3 PC[28]; uniform int nPL; uniform vec3 spA,spT; uniform vec2 spC; uniform vec4 FG[4]; uniform vec3 FC[4]; uniform sampler2DArray FT; uniform sampler2D ZS; uniform mat4 VPf; uniform float lev; uniform vec3 ftint; uniform float pig; uniform float idn,wet; uniform vec4 pat; uniform int mat;")
rep("void main(){\n vec3 V=normalize(eye-w);", """float spot(vec3 p){if(spC.x<=0.)return 1.;return smoothstep(spC.x,spC.y,dot(normalize(p-spA),normalize(spT-spA)));}
float fishy(vec2 p,vec4 f){float d=sign(f.z),L=abs(f.z);vec2 q=(p-f.xy)/L;q.x*=d;float s=.5-q.x;q.y+=.05*sin(T*5.+f.w-s*4.)*s*s*2.;float b=length(vec2(q.x*2.0,q.y*(4.3+1.5*smoothstep(-.1,.5,-q.x))))-1.;float tu=clamp((-q.x-.40)/.55,0.,1.);float tl=max(abs(abs(q.y)-(.03+.36*tu))-(.035+.10*tu*(1.2-tu)),max(-q.x-.93+.10*abs(q.y)*4.,q.x+.42));float fn=length(vec2((q.x-.02)/.24,(q.y-.17)/.17))-1.;fn*=.25;float e=.055;float a=smoothstep(e*1.8,-e*3.,b)*(.72+.28*smoothstep(1.,.2,abs(q.x-.05)*2.))*(1.-.45*smoothstep(.10,.03,abs(fract(s*7.)-.5)))*(1.-.6*smoothstep(.035,.015,abs(s-.24-.10*q.y*q.y*9.)));return max(a,.62*max(smoothstep(e*.5,-e*.4,tl),smoothstep(e*.4,-e*.3,fn)))+.13*exp(-max(b,0.)*1.5);}
vec3 lamps(vec3 al,vec3 tc,vec3 N,float wr){vec3 c=vec3(0);for(int i=0;i<nPL;i++){vec3 z=PL[i].xyz-w;float d2=dot(z,z);float r=PL[i].w;if(d2>r*r*36.)continue;z*=inversesqrt(d2+1e-5);float q=dot(N,z);float a=1./(d2+.10*r*r)*smoothstep(36.*r*r,9.*r*r,d2);c+=(al*max((q+wr)/(1.+wr),0.)+tc*max(-q,0.))*PC[i]*a;}return c;}
float nl_(vec3 n){return 0.;}
float flower(vec2 q){q=fract(q)-.5;float r=length(q),a=atan(q.y,q.x);float f=smoothstep(.03,-.01,abs(r-.20-.09*abs(cos(a*2.)))-.012);f=max(f,smoothstep(.075,.055,r));f=max(f,smoothstep(.02,-.005,abs(r-.40)-.006));return f;}
void main(){g=vec4(0,0,0,1);gl_FragDepth=gl_FragCoord.z;
 vec3 V=normalize(eye-w);""")
rep("o=vec4(c,1);return;}\n if(mat==0)", """o=vec4(c,1);return;}
 vec3 nv=mat3(VW)*N;g=vec4(nv.xy*.5+.5,idn,1);
 if(mat==14){float r=length(uv-.5)*2.;float k=pow(max(1.-r,0.),2.2);g=vec4(0);o=vec4(iv.rgb*k*iv.w*alpha,0.);return;}
 if(mat==15){float y=uv.y;float e=exp(-pow((uv.x*2.-1.)*1.7,2.))-.055;g=vec4(0);o=vec4(col*alpha*max(e,0.)*smoothstep(0.,.35,y)*(1.-.80*y)*(.75+.5*fbm(w.xy*1.5+vec2(T*.12,0))),0.);return;}
 if(mat==0)""")
# people, silk backdrop, lanterns, wood and stone of the street
rep(" if(mat==2){al=lin(col);}", """ if(mat==18){vec4 k=texture(img,uv);if(k.a<.02)discard;float zd=texture(ZS,uv).r;vec3 dr=normalize(w-eye);if(zd<1e5){vec4 cp=VPf*vec4(eye+dr*(zd+length(w-eye)-pat.x),1);gl_FragDepth=cp.z/cp.w*.5+.5;}vec3 c=lin(clamp(k.rgb/k.a,0.,1.))*lev*ftint;float d=length(eye-w);float fg=1.-exp(-d*fogd);c=mix(c,fogc(-V),clamp(fg,0.,1.));g=k.a>.5?vec4(.5,.5,.999,1):vec4(0);o=vec4(c*k.a*alpha,k.a*alpha);return;}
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
 if(mat==2){al=lin(col);}""")
rep("float S=shadow(w,Ld)*cookie(w);float nl=dot(N,Ld);float dif=max(nl,0.),bk=max(-nl,0.);", "float S=shadow(w,Ld)*cookie(w)*spot(w);float nl=dot(N,Ld);float dif=max((nl+wrap)/(1.+wrap),0.),bk=max(-nl,0.);vec3 mirc=vec3(0);if(em>1.5)mirc=mg_;else if(em>.5){mirc=tc;tc=vec3(0);}if(mat==10&&xx.x<9.5)dif=mix(dif,smoothstep(.10,.42,dif)*.82,.6);")
rep(" vec3 H=normalize(V+Ld);if(sp>0.)c+=", " if(nPL>0&&mat!=11)c+=lamps(al,tc*(mat==12?1.6:.7),N,wrap);c+=mirc;if(glow>0.){vec3 gc=mat==11?al/.55:mix(al,vec3(1.,.55,.20),.5);c+=gc*glow;}\n vec3 H=normalize(V+Ld);if(sp>0.)c+=")
rep("c=mix(c,fogc(-V),clamp(f,0.,1.));\n", "c=mix(c,fogc(-V),clamp(f,0.,1.));g.b*=step(f,.75);if(mat==3||mat==8){g=vec4(0);}if(mat==10&&a<.99)g.b=g.b;\n")
rep("vec3 c=artA", "vec3 c=artA", 1) if "vec3 c=artA" in s else None
# shadow stage: lanterns do not block, thin things pass
rep("if(mat==4&&iv.y>.5)discard;}", "if(mat==4&&iv.y>.5)discard;if(mat==11||mat==14||mat==15)discard;}")
# ---- ink lines, drawn for every sample so they are as soft as everything else
rep("P = {'add':", """P = {'ink': COMMON+'''in vec2 u;out vec4 o;uniform sampler2D a,gb,dp;uniform float k,nr,fr,lw,T;uniform vec2 RES;uniform vec4 inkc;
float Z(vec2 q){float d=texture(dp,q).r*2.-1.;return 2.*nr*fr/(fr+nr-d*(fr-nr));}
void main(){vec3 c=min(texture(a,u).rgb,vec3(24.));vec4 g=texture(gb,u);float z=Z(u);float n=vn(u*RES/RES.y*vec2(38.,38.)+7.);float w=lw*(.62+.85*n)*mix(1.25,.70,smoothstep(1.5,16.,z));vec2 e=w/RES;float O=0.,C=0.;vec2 D[8]=vec2[8](vec2(1,0),vec2(-1,0),vec2(0,1),vec2(0,-1),vec2(.7,.7),vec2(-.7,.7),vec2(.7,-.7),vec2(-.7,-.7));
 if(g.b>.98){o=vec4(c*k,1);return;}
 for(int i=0;i<8;i++){vec2 q=u+D[i]*e;vec4 h=texture(gb,q);float y=Z(q);float t=max(g.b,h.b);if(t<.004||h.b>.98)continue;float dz=(y-z);if(abs(h.b-g.b)>.006)O=max(O,z<y+.002*z?1.:0.);else{float y2=Z(u-D[i]*e);float cv=(2./z-1./y-1./y2)*z*z;if(dz>.030+.012*z&&cv>.030+.010*z)O=max(O,1.);if(abs(cv)<.03+.012*z){float m=length(h.rg-g.rg);C=max(C,smoothstep(.13,.34,m));}}}
 float I=max(O,C*.70)*inkc.a;I*=smoothstep(26.,7.,z)*.92+.08*step(z,26.);o=vec4(mix(c,c*.10+inkc.rgb*.35,I)*k,1);}''',
     'add':""")
# ---- buffers
rep("s.one = tex(W, H, 'f2', True)", "ca, cb = c.texture((W, H), 4, dtype='f2'), c.texture((W, H), 4, dtype='f2'); s.gd = c.depth_texture((W, H)); s.gd.compare_func = ''; s.gd.repeat_x = s.gd.repeat_y = ca.repeat_x = ca.repeat_y = cb.repeat_x = cb.repeat_y = False; cb.filter = s.gd.filter = mg.NEAREST, mg.NEAREST; s.one = c.framebuffer([ca, cb], s.gd)")
rep("s.K is not None and s.K.use(2); s.draw('s', items, dict(VP=LV,", "s.K is not None and s.K.use(2); [s.im[q].use(7+j) for j, q in enumerate(('_ax', '_an')) if q in s.im]; s.draw('s', items, dict(ax=7, an=8, nvx=s.nvx, nfr=s.nfr, cyc=s.cyc, VP=LV,")
rep("base = dict(VP=pm@vm, LV=LV,", "pl = list(S['lamps'])[:28]; nP = len(pl); PLv = np.zeros((28, 4), 'f4'); PCv = np.zeros((28, 3), 'f4')\n            for iq, (lp, lc, lr) in enumerate(pl): PLv[iq] = (*lp, lr); PCv[iq] = lc\n            fg = list(S['fglow'])[:4]; FGv = np.zeros((4, 4), 'f4'); FCv = np.zeros((4, 3), 'f4')\n            for iq, (gp, gc) in enumerate(fg): FGv[iq] = gp; FCv[iq] = gc\n            base = dict(ZS=10, VPf=pm@vm, FT=9, lev=S['lev'], ftint=S['ftint'], pig=S['pig'], FG=FGv, FC=FCv, PL=PLv, PC=PCv, nPL=nP, spA=S['spA'], spT=S['spT'], spC=S['spC'], VW=vm, ax=7, an=8, nvx=s.nvx, nfr=s.nfr, cyc=s.cyc, VP=pm@vm, LV=LV,")
rep("if isinstance(v, np.ndarray) and v.ndim == 2: p[n].write(v.T.astype('f4').tobytes())", "if n in ('PL', 'PC', 'FG', 'FC'): p[n].write(v.tobytes())\n                elif isinstance(v, np.ndarray) and v.ndim == 2: p[n].write(v.T.astype('f4').tobytes())")
rep("s.run('add', s.acc, [('a', s.one.color_attachments[0])], k=1/N)", "s.run('ink', s.acc, [('a', s.one.color_attachments[0]), ('gb', s.one.color_attachments[1]), ('dp', s.gd)], k=1/N, nr=S['near'], fr=S['far'], lw=S['lw']*H/720, T=tt, RES=(W, H), inkc=S['inkc'])")
rep("s.ar = {}\n", "s.ar = {}; s.nvx, s.nfr, s.cyc = 1, 1, 1.\n")
rep("'artS', 'mist', 'blot', 'fig')", "'artS', 'mist', 'blot', 'fig', 'idn', 'wet', 'pat')")
rep("            for q in K_:\n", "            if 'pal' in it and 'pal' in p and s.pk_.get(pk) != it['pal'][0]: s.pk_[pk] = it['pal'][0]; p['pal'].write(np.asarray(it['pal'][1], 'f4').tobytes()); p['pal2'].write(np.asarray(it['pal'][2], 'f4').tobytes())\n            for q in K_:\n")
rep("s.uc = {}; s.uk = {};", "s.uc = {}; s.uk = {}; s.pk_ = {};")
rep("fcol=(0, 0, 0), bg=None, gold=.5)", "fcol=(0, 0, 0), bg=None, gold=.5, lev=1., ftint=(1, 1, 1), pig=1., lamps=(), fglow=(), spA=(0, 0, 0), spT=(0, 0, 1), spC=(0, 0), lw=1.15, inkc=(.06, .045, .04, .92))")
rep("blot=(0, 0, 0, 0), mat=2)", "blot=(0, 0, 0, 0), mat=2, idn=0., wet=0., pat=(0, 0, 0, 0))")
rep("mat in (7, 9))", "mat in (7, 9, 14, 15))")
rep("            if it.get('img'): s.im[it['img']].use(6)", "            if it.get('img'): s.im[it['img']].use(6)\n            if it.get('ft'): s.im[it['ft']].use(9)\n            if it.get('zs') is not None: it['zs'].use(10); it['sheet'].use(6)"); rep("skip=(7,), cull", "skip=(7, 15)+tuple(S.get('nomir', ())), cull"); rep("if m['ni'] == 0 or", "if m['ni'] == 0 or (it.get('nomir') and skip) or")
rep("        for it in items:\n", "        for it in sorted(items, key=lambda z: z['mat'] in (8, 14, 15)):\n            s.c.fbo.depth_mask = it['mat'] not in (14, 15)\n"); rep("s.one.use(); s.one.clear(", "s.one.use(); s.one.depth_mask = True; s.one.clear("); rep("s.mi.use(); s.mi.clear(", "s.mi.use(); s.mi.depth_mask = True; s.mi.clear("); rep("s.sm.use(); s.sm.clear(", "s.sm.use(); s.sm.depth_mask = True; s.sm.clear(")
rep("if m['ni'] == 0 or (it.get('nomir') and skip) or", "if m['ni'] == 0 or (it.get('nomir') and skip) or (it.get('ink') and k == 'm' and not skip and s.painter) or (mat == 18 and (k == 's' or skip)) or")
rep("        c, W, H, N = s.c, s.W, s.H, s.N; s.acc.clear(0, 0, 0, 0);", "        c, W, H, N = s.c, s.W, s.H, s.N; sheets = s.paint(n, fps, scene) if s.painter else {}; s.acc.clear(0, 0, 0, 0);")
rep("X, items = scene(tt); S = {**DEF, **X};", "X, items = scene(tt); S = {**DEF, **X}; items = items+[q for it in items if it.get('ink') for q in s.hang(it, sheets)];")
rep("    def draw(s, k, items, base,", """    painter = None
    def paint(s, n, fps, scene):
        \"\"\"the drawing that is on the paper now: a new one every second frame\"\"\"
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
    def draw(s, k, items, base,""")
open('eng.py', 'w', encoding='utf8', newline='\n').write(s); print('eng.py', len(s))
