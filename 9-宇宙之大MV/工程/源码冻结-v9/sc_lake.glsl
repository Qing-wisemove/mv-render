// The lake. Mirror water under mist and mountains; every drop leaves one ring.
// A=(dusk 0 night..1 blue hour, mist, rain 0..1, snow in the reflection 0..1)
// cam: eye, look-at, focal   drops: (x,z,birth time,strength)
uniform vec3 Eye,Look; uniform float Foc,Roll; uniform vec4 Dr[24]; uniform int Nd; uniform float StarK,MtnK,Flash;
uniform vec4 Mo; uniform vec4 Me; uniform float Dsp; // moon: azimuth, height, strength, beams; meteor: azimuth, height, progress, strength
vec3 mdir(){return normalize(vec3(sin(Mo.x)*cos(Mo.y),sin(Mo.y),cos(Mo.x)*cos(Mo.y)));}
uniform float Tw; uniform sampler2D flk; uniform vec4 Fl; uniform vec3 Fm; // two close stars; snow crystal: screen x,y,size,squash; Fm=(melt, spin, mirror y)

float mtn(float a,float k){ // skyline height (as elevation slope) for layer k
 float s=a*(2.2+k*1.3)+k*13.7; return (.035+.05*(3.-k))*(.35+1.1*ridge(vec2(s,k*7.),6))*smoothstep(-1.7,.2,sin(a*1.3+k*2.1)+.35);}
vec3 sky(vec3 d,float refl){
 float y=max(d.y,0.),az=atan(d.x,d.z); float du=A.x;
 vec3 zen=mix(vec3(.0025,.005,.014),vec3(.030,.075,.17),du),hor=mix(vec3(.026,.048,.088),vec3(.30,.40,.50),du);
 vec3 c=mix(hor,zen,pow(smoothstep(0.,.75,y),.55));
 c+=du*vec3(.42,.24,.14)*exp(-y*9.)*exp(-pow((az-.35)*1.1,2.))*.8;
 c+=StarK*skystars(d,2.2/R.y/Foc*1.15)*smoothstep(.0,.12,y)*(1.-.75*du);
 if(Tw>0.)for(int i=0;i<2;i++){vec3 sd=normalize(vec3(.262+.026*float(i),.250+.010*float(i),1.)); float e=length(d-sd)/(2./R.y/Foc); c+=Tw*(i==0?vec3(1.,.90,.74):vec3(.74,.87,1.))*(exp(-e*e*.42)*2.6+.16/(1.+e*e*.20));}
 // milky band
 {float mk=StarK*(1.-.88*du); if(mk>.02)c+=mk*milky(d,2.2/R.y/Foc*1.15)*smoothstep(-.02,.16,y);}
 // cloud veil
 float cl=f3(vec3(d.xz/(y+.18)*.8,T*.012),4); c=mix(c,hor*1.15+vec3(.01),A.y*.55*smoothstep(.42,.75,cl)*smoothstep(.02,.3,y));
 c+=Flash*vec3(.55,.66,.95)*(.12+1.5*smoothstep(.35,.75,cl))*exp(-pow((az+.25)*1.1,2.));
 if(Mo.z>0.){float an=acos(clamp(dot(d,mdir()),-1.,1.)); c+=Mo.z*(vec3(.62,.76,.98)*(exp(-an*9.)*.85+exp(-an*2.4)*.16)+vec3(1.,.95,.86)*smoothstep(.030,.0275,an)*(smoothstep(.0265,.0305,acos(clamp(dot(d,normalize(vec3(sin(Mo.x-.013)*cos(Mo.y+.009),sin(Mo.y+.009),cos(Mo.x-.013)*cos(Mo.y+.009)))),-1.,1.)))*9.+.10)); c+=Mo.z*vec3(.30,.38,.50)*smoothstep(.46,.72,cl)*exp(-an*3.2)*.8;}
 if(Me.w>0.){vec2 h=vec2(Me.x-.62*Me.z,Me.y-.30*Me.z),v=vec2(az,d.y)-h; vec2 t=normalize(vec2(.62,.30)); float a=dot(v,t),e=dot(v,vec2(-t.y,t.x)); float w=.0016+.0012*exp(-a*30.); c+=Me.w*vec3(.75,.88,1.)*(exp(-e*e/(w*w))*exp(-max(a,0.)*7.)*step(0.,a)*3.+.00006/(dot(v,v)+.00001)); c+=Me.w*vec3(.10,.15,.24)*exp(-length(v)*3.);}
 // mountains, far to near, fog between
 for(int i=0;i<4;i++){float k=float(i),h=mtn(az,k)*MtnK; float e=1.6/R.y/Foc; float m=smoothstep(h+e,h-e,d.y);
  float rel=sat(d.y/max(h,.001)); vec3 rock=mix(hor*.55,vec3(.002,.005,.010)+zen*mix(.15,.55,du),(k+1.)/4.2);
  float sl=n2(vec2(az*46.+d.y*30.,d.y*90.+k*5.)); rock*=.82+.36*sl; {float mk=min(StarK,3.)*(1.-.95*du)*(1.-min(A.z*2.,1.))*(1.-min(A.w,1.)); float da=abs(az-.54); rock+=mk*mix(vec3(.030,.040,.075),vec3(.115,.082,.058),exp(-da*3.))*exp(-da*1.5)*(smoothstep(h-.020,h,d.y)*.42*(.25+1.3*sl)+.20*sl)*(1.-.17*k);} if(Mo.z>0.){float da=abs(az-Mo.x); rock+=Mo.z*vec3(.20,.27,.38)*exp(-da*2.6)*smoothstep(h-.016,h,d.y)*(1.-.18*k)*1.5; rock+=Mo.z*vec3(.05,.07,.10)*exp(-da*2.2)*sl;}
  float sn=refl*smoothstep(.30,.62,rel+.35*(f2(vec2(az*30.,d.y*70.+k*9.),4)-.5)); rock=mix(rock,hor*1.5+vec3(.05,.07,.10),sn*(.9-.12*k));
  float fog=A.y*exp(-d.y*(34.-k*3.))*(.55+.75*f2(vec2(az*3.+T*.02*(k+1.),d.y*14.+k*3.),4)); rock=mix(rock,hor*(1.05-.12*k),sat(fog)); c=mix(c,rock,m);}
 float low=A.y*exp(-y*46.); c=mix(c,hor*.95,sat(low)*.75);
 return c;}
// surface slope from drop rings: dispersive packet, fades with age
vec2 rings(vec2 p,float dist){vec2 g=vec2(0);
 for(int i=0;i<Nd;i++){float a=T-Dr[i].z; if(a<0.||a>16.)continue; vec2 d=p-Dr[i].xy; float r=length(d)+1e-4,R0=a*.62; float w=.10+.075*a; float e=(r-R0)/w; if(abs(e)>3.2)continue;
  float k=17./(1.+a*.22); float am=Dr[i].w*exp(-a*.24)*(1.-exp(-a*5.))/(1.+.55*r); g+=d/r*cos((r-R0)*k)*exp(-e*e)*am;}
 return g;}
vec2 rainrings(vec2 p,float k){vec2 g=vec2(0); vec2 qp=p-vec2(-1.15,72.6); k*=smoothstep(.62,1.10,length(qp*vec2(.8,1.))+.45*(f2(qp*1.7+4.,4)-.5)); if(k<.004)return g; // cells of three sizes; density follows k
 for(int l=0;l<3;l++){float s=(l==0?.55:l==1?1.1:2.3); vec2 q=p/s+float(l)*7.3; vec2 i0=floor(q);
  for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 i=i0+vec2(x,y); float h=h2(i+float(l)*91.); float per=.9+1.5*h2(i+5.); float ph=T/per+h*9.; float n=floor(ph),f=fract(ph)*per; vec2 r=h22(i+n*13.7+float(l)*3.); if(h2(i*1.7+n*3.1)>k*(l==2?.75:1.))continue;
   vec2 d=q-(i+.15+.7*r); float rr=length(d)*s+1e-4,R0=f*.42*(.6+.5*s); float w=.030+.045*f; float e=(rr-R0)/w; if(abs(e)>3.)continue; g+=d/length(d)*cos((rr-R0)*62./(1.+f))*exp(-e*e)*exp(-f*2.6)*.16*(1.-exp(-f*20.));}}
 return g;}
vec3 snowlayer(vec3 d,float dir){vec3 c=vec3(0); float az=atan(d.x,d.z); // flakes seen only in the mirror
 for(int l=0;l<5;l++){float s=9.+float(l)*8.; vec2 q=vec2(az*s,d.y*s+dir*T*(.34+.10*float(l))*2.2)+vec2(sin(T*.4+float(l)+d.y*3.)*.35,0.); vec2 i=floor(q); vec2 r=h22(i+float(l)*19.); if(r.x>.42)continue; vec2 f=fract(q)-.25-.5*h22(i+3.); float rr=.05+.06*r.y; c+=smoothstep(rr,rr*.25,length(f))*vec3(.55,.66,.80)*(.35+.65*r.y)*(1.-.12*float(l));}
 return c;}
void main(){
 vec2 p=scr(); vec3 rd=ray(rot(Roll)*p,Eye,Look,Foc,0.); vec3 c;
 if(rd.y>-.0008){c=sky(rd,0.); }
 else{
  float t=-Eye.y/rd.y; vec2 w=Eye.xz+rd.xz*t; float far=exp(-t*.035);
  vec2 g=rings(w,t)*1.; if(A.z>.01)g+=rainrings(w,A.z)*exp(-t*.10)*1.6;
  float calm=.0022+.010*A.z; g+=calm*vec2(n2(w*vec2(2.1,5.)+T*.5)-.5,n2(w*vec2(1.7,6.)-T*.43+9.)-.5)*2.*(.4+.6*far);
  // distant ripples blur into a rough mirror
  float ro=(.0015+.03*A.z)*(1.-far); g+=ro*(vec2(h2(gl_FragCoord.xy+SI*17.+FR),h2(gl_FragCoord.yx+SI*31.+FR))-.5);
  vec3 n=normalize(vec3(-g.x,1.,-g.y)); vec3 rf=reflect(rd,n); rf.y=abs(rf.y)+.0004; rf=normalize(rf);
  float fr=.02+.98*pow(1.-max(dot(-rd,n),0.),5.); vec3 r=sky(rf,A.w); if(Dsp>0.&&dot(g,g)>1e-5){vec3 u=vec3(g.x,0.,g.y)*Dsp; r.r=sky(normalize(rf+u),A.w).r; r.b=sky(normalize(rf-u),A.w).b; r*=1.+min(length(g)*2.2,1.1);} if(A.w>.01)r=mix(r,r*.8,A.w*.2)+A.w*snowlayer(rf,1.)*.55;
  vec3 deep=mix(vec3(.0012,.004,.009),vec3(.006,.026,.040),A.x); float mir=mix(.42,1.,smoothstep(.02,.5,fr));
  c=deep+r*max(fr,mir*.62);
  // ring crests catch the sky light
  float cr=max(-dot(g,normalize(rd.xz)),0.); c+=mix(vec3(.10,.15,.24),vec3(.50,.58,.66),A.x)*cr*.55;
  if(Mo.z>0.){vec3 M=mdir(); vec2 mg=(vec2(n2(w*vec2(9.,23.)+T*1.6),n2(w*vec2(11.,19.)-T*1.4))-.5)*.10+(vec2(n2(w*vec2(41.,83.)-T*3.),n2(w*vec2(37.,71.)+T*2.7))-.5)*.075; vec3 nn=normalize(vec3(-g.x*1.6-mg.x,1.,-g.y*1.6-mg.y)); float sp=pow(max(dot(reflect(rd,nn),M),0.),420.); float vis=smoothstep(.0,.05,Mo.y); c+=Mo.z*vis*vec3(.80,.90,1.)*(sp*5.5+pow(max(dot(rf,M),0.),36.)*.14); c+=Mo.z*vis*vec3(.35,.46,.60)*pow(max(dot(normalize(vec3(-g.x*3.,1.,-g.y*3.)),normalize(M-rd)),0.),60.)*min(length(g)*5.,1.)*1.3;}
  float mist=A.y*(1.-exp(-t*.012))*(.5+.6*f2(w*.03+T*.02,3)); c=mix(c,mix(vec3(.010,.018,.038),vec3(.30,.40,.50),A.x)*.95,sat(mist*.8));}
 if(Mo.w>0.){vec3 M=mdir(); vec3 W=normalize(Look-Eye),U=normalize(cross(W,vec3(0,1,0))),V=cross(U,W); vec2 mp=vec2(dot(M,U),dot(M,V))/max(dot(M,W),.05)*Foc; vec2 q=rot(Roll)*p-mp; float a=atan(q.y,q.x),l=length(q); vec2 u=vec2(cos(a+T*.045),sin(a+T*.045)); float bm=f2(u*3.2+vec2(T*.13,-T*.09),4)*.62+f2(vec2(cos(a-T*.08),sin(a-T*.08))*7.+vec2(-T*.21,T*.16)+l*.6,3)*.38; float gate=.45+1.1*smoothstep(.30,.68,f2(vec2(T*.55,a*.6+3.),3)); bm=pow(smoothstep(.36,.68,bm),1.7)*exp(-l*(.95+.35*sin(T*.7+a*2.)))*smoothstep(.02,.22,l)*gate*(.75+.5*f2(vec2(l*3.-T*.55,a*2.),3)); bm*=mix(1.,.55,smoothstep(.0,-.05,q.y)); c+=Mo.w*vec3(.42,.56,.78)*bm*.62; c+=Mo.w*vec3(.55,.70,.95)*exp(-l*5.)*.18; float fl=exp(-q.y*q.y*5200.)*exp(-abs(q.x)*1.9); c+=Mo.w*Mo.z*vec3(.22,.42,.85)*fl*.55; for(int i=1;i<5;i++){float k=float(i); vec2 z=rot(Roll)*p+mp*(k*.42-.3); c+=Mo.w*Mo.z*mix(vec3(.10,.26,.50),vec3(.30,.20,.42),h1(k))*smoothstep(.07+.03*k,.05+.03*k,length(z))*.035;}}
 // falling rain in air
 if(A.z>.01){for(int l=0;l<4;l++){float s=16.+float(l)*13.; float cx=p.x*s+p.y*s*.045; float id=floor(cx); float sp=3.4-.45*float(l); float yy=p.y*(1.1+.5*float(l))+T*sp+h1(id+float(l)*13.)*37.; float r=h2(vec2(id,floor(yy))+float(l)*23.); if(r<A.z*.34){float x=abs(fract(cx)-.5); float y=fract(yy); c+=smoothstep(.10,.0,x)*smoothstep(.0,.06,y)*smoothstep(.34,.06,y)*(mix(vec3(.07,.09,.13),vec3(.16,.19,.23),A.x)+Flash*vec3(.45,.55,.75)+Mo.z*vec3(.22,.28,.36)*exp(-abs(p.x)*.9))*(.8-.17*float(l));}}}
 if(Fl.z>0.){for(int k=0;k<2;k++){vec2 q=p-Fl.xy; if(k==1){q.y=p.y-(2.*Fm.z-Fl.y); q.y=-q.y; if(Fl.w<.5)continue;} q/=Fl.z; q.y/=Fl.w; q=rot(Fm.y)*q; vec2 u=q*.5+.5; if(any(lessThan(u,vec2(0)))||any(greaterThan(u,vec2(1))))continue; float lod=max(log2(1024.*2./(R.y*Fl.z)),0.); vec3 m=textureLod(flk,u,lod).rgb; float a=smoothstep(.12,.6,m.r)*smoothstep(1.02-Fm.x*1.1,.92-Fm.x*1.1,length(q)*.95+.04*m.b); c=mix(c,vec3(.42,.62,.92)*(.10+.85*pow(m.g,1.5)+1.1*smoothstep(.95,.25,m.r)*m.r)+c*.55,a*(k==0?.92:.16)); }
}
 o=vec4(max(c,0.),1);}
