// Orbits as rings. A=(log10 AU per half height, tilt, follow earth 0..1, fade of orbits)
const float OR[8]=float[8](.387,.723,1.,1.524,5.203,9.537,19.19,30.07); const float PH[8]=float[8](1.1,4.0,2.2,5.6,.7,3.6,2.8,5.0);
void main(){vec2 p=scr(); float S=pow(10.,A.x),ti=A.y,px=2./R.y; vec3 c=1.2*skystars(normalize(vec3(p*.45+.0,1.+0.*S)),px*.5);
 float ea=PH[2]+T*.03; vec2 ctr=vec2(cos(ea),sin(ea)); ctr.y*=ti; vec2 w=p*S+ctr*A.z; vec2 q=vec2(w.x,w.y/ti); float r=length(q);
 // zodiacal dust and belt
 float b=exp(-pow((r-2.7)/.45,2.)); c+=b*vec3(.10,.085,.07)*(.02+1.1*pow(n2(q*38.)*n2(q*61.+4.),1.2))*A.w; c+=vec3(.12,.095,.075)*exp(-r*1.6)*.16*A.w;
 float kb=exp(-pow((r-42.)/7.,2.)); c+=kb*vec3(.05,.07,.10)*(.2+n2(q*5.)*n2(q*9.))*A.w;
 for(int i=0;i<8;i++){float a0=PH[i]+T*.03/pow(OR[i],1.5); float a=atan(q.y,q.x); float tr=mod(a0-a,2.*PI)/(2.*PI); vec2 g=vec2(q.x,q.y/ti)/max(r,1e-4); float d=abs(r-OR[i])/length(g)/S;
  float vis=smoothstep(.02,.10,OR[i]/S)*smoothstep(6.,2.2,OR[i]/S); vec3 oc=i>3?vec3(.36,.52,.72):vec3(.50,.55,.60); float wr=pow(10.,-1.0+(T-88.6)*.52); float lit=smoothstep(OR[i]*.75,OR[i]*1.0,wr); float fl=exp(-pow(log(wr/OR[i])*1.6,2.)); c+=oc*(smoothstep(px*1.5,0.,d)*1.7+.12*exp(-d*80.))*(.022+(exp(-tr*11.)+.25*exp(-tr*3.5))*lit*(1.+1.6*fl))*vis*A.w;
  vec2 pc=OR[i]*vec2(cos(a0),sin(a0)*ti); float dd=length(w-pc)/S; float sz=(i==4||i==5)?.0085:.0052; vec3 k=i==0?vec3(.7,.66,.6):i==1?vec3(1.,.9,.7):i==2?vec3(.35,.62,1.):i==3?vec3(1.,.55,.35):i==4?vec3(1.,.82,.62):i==5?vec3(1.,.88,.6):i==6?vec3(.55,.9,.95):vec3(.35,.5,1.);
  c+=k*vis*(smoothstep(sz,sz*.55,dd)*1.6+.010*sz/(dd*dd+sz*sz*.4)*.5)*max(A.w,.0);
  if(i==5){vec2 u=(w-pc)/S/sz; u.y*=2.6; float rr=length(u); c+=vis*vec3(.7,.62,.45)*smoothstep(1.4,1.55,rr)*smoothstep(2.5,2.3,rr)*A.w;}}
 float ds=length(w)/S; {float wr=pow(10.,-1.0+(T-88.6)*.52); float x=(r-wr)/wr; float en=exp(-pow((x+.10)/.13,2.)); float cr=pow(.5+.5*cos(x*62.),5.); c+=vec3(.30,.50,.80)*(cr*en*.42+en*.018)*(.55+.45*cos(atan(q.y,q.x)-2.2))*smoothstep(3.2,1.2,wr/S)*A.w;} c+=vec3(.86,.93,1.)*(smoothstep(.010,.005,ds)*8.+.0007/(ds*ds+.0003)+.0022/(ds+.05)); o=vec4(c,1);}
