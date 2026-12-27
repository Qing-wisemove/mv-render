// The lake. Mirror water under mist and mountains; every drop leaves one ring.
// A=(dusk 0 night..1 blue hour, mist, rain 0..1, snow in the reflection 0..1)
// cam: eye, look-at, focal   drops: (x,z,birth time,strength)
uniform vec3 Eye,Look; uniform float Foc,Roll; uniform vec4 Dr[24]; uniform int Nd; uniform float StarK,MtnK,Flash;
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
 float b=dot(d,normalize(vec3(.62,-.42,.66))); float mw=exp(-b*b*16.); c+=StarK*(1.-du)*mw*vec3(.030,.034,.050)*(.35+1.5*f3(d*5.+3.,4))*(1.-.75*smoothstep(.45,.62,f3(d*7.+9.,4)))*smoothstep(0.,.2,y);
 // cloud veil
 float cl=f3(vec3(d.xz/(y+.18)*.8,T*.012),4); c=mix(c,hor*1.15+vec3(.01),A.y*.55*smoothstep(.42,.75,cl)*smoothstep(.02,.3,y));
 c+=Flash*vec3(.5,.6,.9)*smoothstep(.4,.8,cl)*exp(-pow((az+.3)*1.5,2.));
 // mountains, far to near, fog between
 for(int i=0;i<4;i++){float k=float(i),h=mtn(az,k)*MtnK; float e=1.6/R.y/Foc; float m=smoothstep(h+e,h-e,d.y);
  float rel=sat(d.y/max(h,.001)); vec3 rock=mix(hor*.55,vec3(.002,.005,.010)+zen*mix(.15,.55,du),(k+1.)/4.2);
  float sl=n2(vec2(az*46.+d.y*30.,d.y*90.+k*5.)); rock*=.82+.36*sl;
  float sn=refl*smoothstep(.30,.62,rel+.35*(f2(vec2(az*30.,d.y*70.+k*9.),4)-.5)); rock=mix(rock,hor*1.5+vec3(.05,.07,.10),sn*(.9-.12*k));
  float fog=A.y*exp(-d.y*(34.-k*3.))*(.55+.75*f2(vec2(az*3.+T*.02*(k+1.),d.y*14.+k*3.),4)); rock=mix(rock,hor*(1.05-.12*k),sat(fog)); c=mix(c,rock,m);}
 float low=A.y*exp(-y*46.); c=mix(c,hor*.95,sat(low)*.75);
 return c;}

// One drop in slow motion: the lake hangs upside down inside it, its mirror image rises to meet it.
// C=(drop height, drop radius, age after touch, wobble)  D=(second drop height, its radius, age of second touch, lens)
uniform vec3 Dc;
float pk(float r,float a,float c,float k,float amp){if(a<=0.)return 0.; float R0=c*a,w=.045+.085*a,e=(r-R0)/w; return amp*cos((r-R0)*k/(1.+.35*a))*exp(-e*e)*(1.-exp(-a*9.))*exp(-a*.20)/(1.+1.3*r);}
float hgt(vec2 p){float r=length(p-Dc.xz); if(r>4.)return 0.; float a=C.z,h=0.; if(a>0.){h-=.150*exp(-r*r/.030)*sin(PI*sat(a/.62))*step(a,.62); h+=.060*exp(-pow((r-.17-.10*a)/.045,2.))*sin(PI*sat(a/.62))*step(a,.62);
  float j=sat((a-.50)/1.25); h+=.42*exp(-r*r/(.0011+.006*r))*pow(sin(PI*j),1.3); h+=pk(r,a,.36,44.,.034)+pk(r,a-.55,.34,50.,.022);} h+=pk(r,D.z,.34,60.,.016); return h;}
vec3 world(vec3 rd){vec3 d=rd; float k=1.; if(d.y<0.){d.y=-d.y;k=.55;} d.y+=.0004; return sky(normalize(d),0.)*k;}
float ball(vec3 ro,vec3 rd,vec3 c,float r,out vec3 n){vec3 q=vec3(1.,1./(1.+C.w),1.); vec2 s=sph((ro-c)*q,normalize(rd*q),r); if(s.y<0.||s.x<0.)return -1.; vec3 P=(ro-c)*q+normalize(rd*q)*s.x; n=normalize(P*q); return s.x/length(rd*q);}
vec3 glass(vec3 rd,vec3 n,float r){vec3 c; for(int k=0;k<3;k++){float eta=1./(1.326+.004*float(k)); vec3 d=refract(rd,n,eta); vec3 n2=normalize(n+d*2.*dot(-d,n)); vec3 e=refract(d,-n2,1./eta); if(dot(e,e)<.01)e=reflect(d,-n2); vec3 w=world(e); c[k]=k==0?w.r:k==1?w.g:w.b;}
 float f=.02+.98*pow(1.-sat(dot(-rd,n)),5.); c=(c*1.7+c*c*2.2)*(1.-f)+world(reflect(rd,n))*f*1.5; float rim=pow(1.-sat(dot(-rd,n)),3.); c+=vec3(.10,.17,.28)*rim*(.35+.65*sat(n.y+.4)); vec3 L=normalize(vec3(-.55,.62,-.45)); c+=vec3(.9,.96,1.)*smoothstep(.985,.998,dot(reflect(rd,n),L))*1.6; return c;}
void main(){vec2 p=scr(); vec3 rd0=ray(p,Eye,Look,Foc,0.); vec3 fw=normalize(Look-Eye),ri=normalize(cross(fw,vec3(0,1,0))),up=cross(ri,fw); float fd=length(Dc-Eye); vec3 fp=Eye+rd0*(fd/dot(rd0,fw)); float a=dith()*6.283+SI*2.399,rr=sqrt(fract(SI*.618+.31))*D.w; vec3 ro=Eye+(ri*cos(a)+up*sin(a))*rr,rd=normalize(fp-ro);
 vec3 c=world(rd),n; float tb=ball(ro,rd,vec3(Dc.x,C.x,Dc.z),C.y,n); vec3 nb; float t2=D.y>0.?ball(ro,rd,vec3(Dc.x,D.x,Dc.z),D.y,nb):-1.; float tw=1e9; vec3 q;
 if(rd.y<0.||ro.y<.5){float t=ro.y>.5?(ro.y-.5)/max(-rd.y,1e-4):.02; bool ok=false; if(rd.y<.0||C.z>0.)for(int i=0;i<90;i++){q=ro+rd*t; float h=q.y-hgt(q.xz); if(h<.0006*(1.+t)){ok=true;break;} if(t>6.||q.y>.62)break; t+=max(h*.55,.002);} if(!ok&&rd.y<0.){t=-ro.y/rd.y;ok=true;} if(ok)tw=t;}
 if(tw<1e8){q=ro+rd*tw; float e=.0035+.002*tw; vec3 m=normalize(vec3(hgt(q.xz-vec2(e,0))-hgt(q.xz+vec2(e,0)),2.*e,hgt(q.xz-vec2(0,e))-hgt(q.xz+vec2(0,e)))); m=normalize(m+.004*vec3((-.5+n2(q.xz*9.+T*.2)),0.,(-.5+n2(q.xz*9.-T*.2+7.)))); vec3 rf=reflect(rd,m); rf.y=abs(rf.y)+.0005; float f=.02+.98*pow(1.-sat(dot(-rd,m)),5.); vec3 r=sky(normalize(rf),0.); vec3 k; float tr=ball(q+m*.002,rf,vec3(Dc.x,C.x,Dc.z),C.y,k); if(tr>0.)r=glass(rf,k,C.y); if(D.y>0.){tr=ball(q+m*.002,rf,vec3(Dc.x,D.x,Dc.z),D.y,k); if(tr>0.)r=glass(rf,k,D.y);}
  vec3 deep=mix(vec3(.0012,.004,.009),vec3(.006,.026,.040),A.x); c=deep+r*max(f,.62*mix(.42,1.,smoothstep(.02,.5,f))); float sl=length(m.xz); c+=vec3(.08,.13,.20)*pow(sat(dot(m.xz,normalize(vec2(-.6,-.5)))),1.)*.8*mix(.6,1.,A.x); c+=vec3(.05,.12,.18)*smoothstep(.04,.36,q.y)*.22;}
 if(tb>0.&&tb<tw)c=glass(rd,n,C.y); if(t2>0.&&t2<tw)c=glass(rd,nb,D.y); o=vec4(max(c,0.),1);}
