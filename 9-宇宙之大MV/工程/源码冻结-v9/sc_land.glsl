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
// The snow crystal, close: flat water, its image rises to meet it, nothing answers.
uniform vec4 Fc; uniform vec3 Fu,Fv; // centre + radius, two axes
vec3 world(vec3 rd){vec3 d=rd; float k=1.; if(d.y<0.){d.y=-d.y;k=.55;} d.y+=.0004; return sky(normalize(d),0.)*k;}
vec4 crys(vec3 ro,vec3 rd,float px){vec3 n=normalize(cross(Fu,Fv)); float dn=dot(rd,n); if(abs(dn)<1e-3)return vec4(0); float t=dot(Fc.xyz-ro,n)/dn; if(t<0.)return vec4(0); vec3 q=ro+rd*t-Fc.xyz; vec2 u=vec2(dot(q,Fu),dot(q,Fv))/Fc.w; if(max(abs(u.x),abs(u.y))>1.)return vec4(0); float lod=max(log2(1024.*t*px/Fc.w/max(abs(dn),.15)),0.); vec2 v=u*.5+.5; vec3 m=textureLod(flk,v,lod).rgb; float e=1.6/2048.*exp2(lod);
 vec2 g=vec2(textureLod(flk,v+vec2(e,0),lod).g-textureLod(flk,v-vec2(e,0),lod).g,textureLod(flk,v+vec2(0,e),lod).g-textureLod(flk,v-vec2(0,e),lod).g)+.8*vec2(textureLod(flk,v+vec2(e,0),lod).r-textureLod(flk,v-vec2(e,0),lod).r,textureLod(flk,v+vec2(0,e),lod).r-textureLod(flk,v-vec2(0,e),lod).r);
 float melt=smoothstep(1.03-Fm.x*1.12,.90-Fm.x*1.12,length(u)*.95+.05*m.b); float a=smoothstep(.14,.6,m.r)*melt; vec3 N=normalize(n*sign(-dn)+Fu*g.x*-2.6+Fv*g.y*-2.6); vec3 L=normalize(vec3(-.55,.62,-.45)); vec3 through=world(refract(rd,N,1./1.31)); vec3 c=through*.75+vec3(.40,.58,.88)*(.10+.50*m.g*m.g)+vec3(.75,.88,1.)*pow(sat(dot(reflect(rd,N),L)),18.)*1.8+vec3(.34,.52,.82)*length(g)*1.3; c+=world(reflect(rd,N))*.35; return vec4(c,a*.93);}
void main(){vec2 p=scr(); float px=2./R.y/Foc; vec3 rd0=ray(p,Eye,Look,Foc,0.); vec3 fw=normalize(Look-Eye),ri=normalize(cross(fw,vec3(0,1,0))),up=cross(ri,fw); float fd=max(length(Fc.xyz-Eye),.05); vec3 fp=Eye+rd0*(fd/dot(rd0,fw)); float a=dith()*6.283+SI*2.399,rr=sqrt(fract(SI*.618+.31))*D.w; vec3 ro=Eye+(ri*cos(a)+up*sin(a))*rr,rd=normalize(fp-ro); vec3 c;
 if(rd.y<0.){float t=-ro.y/rd.y; vec3 q=ro+rd*t; vec3 m=normalize(vec3((n2(q.xz*vec2(2.1,5.)+T*.25)-.5)*.0022,1.,(n2(q.xz*vec2(1.7,6.)-T*.2)-.5)*.0022)); vec3 rf=reflect(rd,m); rf.y=abs(rf.y)+.0004; float f=.02+.98*pow(1.-sat(dot(-rd,m)),5.); vec3 r=sky(normalize(rf),0.); vec4 k=crys(q,rf,px); r=mix(r,k.rgb*1.35,k.a); float fk=k.a; c=mix(vec3(.0012,.004,.009),vec3(.006,.026,.040),A.x)+r*max(f,.62*mix(.42,1.,smoothstep(.02,.5,f))); c=mix(c,k.rgb*.80,fk*.55); float dk=length(q.xz-Fc.xz)/Fc.w; c*=1.-.35*exp(-dk*dk*1.1)*smoothstep(.5,.0,Fc.y/Fc.w)*(1.-Fm.x);}
 else c=world(rd); vec4 k=crys(ro,rd,px); c=mix(c,k.rgb,k.a); o=vec4(max(c,0.),1);}