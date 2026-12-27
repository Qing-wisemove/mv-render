// One pull-out seen from straight above: ring -> round lake -> storm eye -> planet -> aurora ring -> moon orbit.
// A=(log10 of metres per half screen height, ring age, aurora 0..1, tilt of the pole 0..1)
uniform mat3 Rm; uniform sampler2D eart; uniform vec4 Ng; // night 0..1, lamp, -, -
float land(vec2 w,int n){float r=length(w); {vec2 u=rot(.6)*w; w+=smoothstep(900.,3000.,r)*(2600.*(vec2(f2(u*.00031+3.,3),f2(u*.00031+19.,3))-.47)+500.*(vec2(n2(u*.0017),n2(u*.0017+7.))-.5));} float rim=exp(-pow((r-1250.-120.*n2(w*.004))/420.,2.))*.55; float h=ridge(rot(1.1)*w*.00022+3.,n)*.75+.20*f2(w*.0011,n-1); return h*smoothstep(700.,3200.,r)+rim*(.6+.5*ridge(w*.0016,n-1))-.30*smoothstep(1150.,800.,r+170.*(n2(w*.0035)-.5));}
vec3 ground(vec2 w,float S){
 float r=length(w),e=max(S*.004,.6); float h=land(w,7); vec2 g=vec2(land(w+vec2(e,0),7)-h,land(w+vec2(0,e),7)-h)/e*900.; 
 vec3 n=normalize(vec3(-g,1.4)); float l=max(dot(n,normalize(vec3(-.7,.45,.55))),0.);
 vec3 rock=mix(vec3(.018,.030,.045),vec3(.035,.055,.060),n2(w*.003)); float sn=smoothstep(.38,.55,h+.22*(f2(w*.004,4)-.5))*smoothstep(.45,.85,n.z); vec3 c=mix(rock,vec3(.34,.42,.52),sn)*(.16+1.5*l);
 float sh=smoothstep(1010.,985.,r+150.*(f2(w*.0035,4)-.5)); vec3 wat=mix(vec3(.004,.013,.026),vec3(.030,.075,.110),.35+.35*smoothstep(700.,1000.,r)); 
 float gl=exp(-dot(w-vec2(-300.,260.),w-vec2(-300.,260.))/(5.e5)); wat+=vec3(.06,.09,.12)*gl; {float Rg=A.y; vec2 dir=w/(r+1e-3); float ang=f2(dir*2.1+3.,3); float rr=r+46.*(ang-.5)*smoothstep(80.,700.,Rg); float wd=16.+.030*Rg; float e=(rr-Rg)/wd,e2=(rr-Rg*.90+10.)/(wd*.8); float sl=(cos(e*2.7)*exp(-e*e*.55)+.45*cos(e2*3.1)*exp(-e2*e2*.6))*step(1.,Rg); vec3 M=normalize(vec3(-.55,.50,.62)); vec3 nw=normalize(vec3(-dir*sl*.55-.05*(vec2(n2(w*.05+T*.4),n2(w*.05+31.-T*.4))-.5),1.)); vec2 qs=w/S; vec3 st=skystars(normalize(vec3(qs*.55+nw.xy*.35,1.)),2.2/R.y*.55); wat=wat*.55+st*.45; float hl=dot(normalize(M+vec3(0,0,1)),nw); wat+=vec3(.62,.74,.86)*pow(sat(hl),90.)*1.6*step(1.,Rg)*smoothstep(1.35,.2,abs(e)*.45); wat+=vec3(.20,.30,.42)*max(dot(nw.xy,-normalize(M.xy)),0.)*1.7;
  float fc=pow(sat(dot(dir,normalize(M.xy))*.62+.42),2.4); float sp=pow(n2(w*.19+vec2(T*1.7,-T*1.3))*n2(w*.061+9.)*1.5,8.)*exp(-e*e*.35); wat+=vec3(.95,.97,1.)*sp*3.*fc*step(1.,Rg); wat+=vec3(.42,.56,.70)*exp(-e*e*1.4)*fc*.55*step(1.,Rg); wat+=vec3(.40,.50,.60)*pow(sat(dot(normalize(qs+1e-4),normalize(vec2(-.55,.50)))),2.)*exp(-dot(qs-vec2(-.33,.30),qs-vec2(-.33,.30))*9.)*.22;}
 c=mix(c,wat,sh); c+=vec3(.20,.28,.34)*exp(-pow((r+150.*(f2(w*.0035,4)-.5)-1000.)/(8.+S*.004),2.))*.35;
 c+=vec3(.50,.66,.80)*exp(-pow((r+150.*(f2(w*.0035,4)-.5)-1000.)/(12.+S*.007),2.))*A.w; return c;}
vec3 near(vec2 w,float S){ // water close by: one expanding ring packet over star reflections
 float r=length(w),R0=A.y; float w0=.10*R0+.05; float ph=(r-R0)/(.085*R0+.03); float e=(r-R0)/w0; float k=exp(-e*e)*cos(ph*2.6); float e2=(r-R0*.62)/(w0*.8); k+=.45*exp(-e2*e2)*cos((r-R0*.62)/(.075*R0+.03)*2.6); float e3=(r-R0*.33)/(w0*.6); k+=.25*exp(-e3*e3)*cos((r-R0*.33)/(.06*R0+.03)*2.6);
 vec2 dir=w/(r+1e-3); vec2 q=w/S*1.0+dir*k*.17*(.7+.6*f2(w/(length(w)+1e-3)*1.7+5.,3)); vec3 d=normalize(vec3(q*.55,1.)); vec3 c=mix(vec3(.004,.012,.025),vec3(.012,.030,.055),f2(q*1.6+2.,4)); 
 c+=1.1*skystars(d,2.2/R.y*.55); c+=k*dot(dir,normalize(vec2(-.6,.8)))*vec3(.030,.052,.078)*(.5+f2(w/S*7.,4))+max(k,0.)*vec3(.020,.036,.054)*(.3+1.4*f2(w/S*9.+4.,4)); return max(c,0.);}
float cloud(vec2 q,int n){float r=length(q); float a=1.9*log(r+.10)-T*.05; vec2 s=rot(a)*q; float f=f2(s*vec2(3.4,3.4)+f2(s*2.3+4.,4)*1.6,n); return f;}
vec3 planet(vec3 n,vec2 p,float S,float px){ // n: surface normal facing the camera (z)
 vec3 m=Rm*n; float lat=-m.y; // +1 = south pole
 float lon=atan(m.z,m.x),la=asin(clamp(m.y,-1.,1.)); vec2 tu=vec2(.5-lon/(2.*PI),la/PI+.5); vec2 du=vec2(1./2048.,1./1024.); vec3 td=textureLod(eart,tu,0.).rgb; td=td*td; float ice=smoothstep(.45,.75,td.r)*smoothstep(-.80,-.90,m.y); float land=smoothstep(.0,.05,td.r-td.b*.55+.012);
 vec3 L=normalize(mix(vec3(-.86,.50,.06),vec3(-.62,.46,-.72),Ng.x)); float nl=dot(n,L); float day=smoothstep(-.12,.35,nl);
 float det=f3(m*46.,5)-.47; float hx=dot(textureLod(eart,tu+du*vec2(1.2,0.),0.).rgb-textureLod(eart,tu-du*vec2(1.2,0.),0.).rgb,vec3(.33)); vec3 c=td*(1.+.55*det)*(1.-hx*.9)*1.05; c=mix(c,vec3(dot(c,vec3(.33))),.12)*vec3(.92,.98,1.08);
 vec3 mw=m+.085*vec3(f3(m*3.+1.,6),f3(m*3.+7.,6),f3(m*3.+13.,6)); float band=.055*cos(la*6.)+.05*smoothstep(.75,1.05,abs(la)); vec3 cq=mw*vec3(3.6,7.5,3.6)+vec3(T*.006); float lo=1.-smoothstep(5.6,6.7,A.x); float fine=lo>0.?lo*((f3(m*64.+vec3(T*.01),7)-.47)*.62+(f3(m*820.,6)-.47)*.34*(1.-smoothstep(4.75,5.45,A.x))+.075*(1.-smoothstep(5.0,6.1,A.x))):0.; float cr0=f3(cq,9)+fine; float cl=smoothstep(.47,.76,cr0+band),cs=smoothstep(.47,.76,f3(cq+vec3(-.05,.05,.02)*mix(1.,.25,lo),6)+fine+band); c*=1.-.5*cs;
 float sp=0.; vec3 cd=n-vec3(0,0,1); float cr=length(n.xy); float cy=cloud(n.xy*16.,6); float eye=smoothstep(.004,.012,cr)*smoothstep(.16,.02,cr); cl=mix(cl,smoothstep(.36,.66,cy),0.); 
 vec3 hl=normalize(L+vec3(0,0,1)); c+=(1.-land)*(1.-ice)*pow(max(dot(n,hl),0.),60.)*vec3(.5,.55,.5)*.7*(1.-cl);
 c=mix(c,vec3(.86,.91,.96)*(.80+.35*(cl-cs)+lo*1.5*fine),cl*.92); c*=day*1.35+vec3(.010,.016,.030)+Ng.x*vec3(.030,.052,.095)*(.35+.9*max(dot(n,normalize(vec3(-.45,.35,.8))),0.)); c+=vec3(.30,.12,.04)*exp(-pow((nl-.02)/.09,2.))*.16*(.3+cl);
 // aurora oval round the magnetic pole
 vec3 mp=normalize(vec3(.16,-1.,.10)); float th=acos(clamp(dot(m,mp),-1.,1.)); float az=atan(m.z,m.x); float wob=.030*(f2(vec2(az*3.,T*.10),4)-.5)+.012*sin(az*5.+T*.3); float d=(th-.36-wob); float ray=.15+1.7*pow(f2(vec2(az*70.+T*.5,T*.25+d*20.),4),1.4); float au=(exp(-pow(d/.0075,2.))+.30*step(0.,d)*exp(-d*26.)+.10*exp(-pow((d+.045+.03*sin(az*2.))/.016,2.)))*ray*(.02+3.4*pow(smoothstep(.34,.78,f2(vec2(cos(az-T*.05),sin(az-T*.05))*1.35+vec2(4.,T*.07),4)),1.6)); c+=A.z*au*mix(vec3(.26,.88,.86),vec3(.28,.38,1.),smoothstep(.0,.07,d))*(2.1-1.4*day);
 float rim=pow(1.-n.z,3.); c+=vec3(.16,.40,.85)*rim*(.05+.75*smoothstep(-.25,.5,nl)); return c;}
void main(){
 vec2 p=scr(); float lg=A.x,S=pow(10.,lg); vec2 w=rot(.030*(T-72.)*(1.-smoothstep(4.2,5.2,lg)))*p*S; vec3 c=vec3(0); float px=2./R.y;
 if(lg<6.35){
  if(lg<2.6)c=near(w,S); if(lg>1.9){vec3 g=lg<4.75?ground(w,S):vec3(0); g=mix(g,vec3(.050,.075,.095),smoothstep(4.0,4.7,lg)); c=lg<2.6?mix(c,g,smoothstep(1.9,2.6,lg)):g;}
  // passing through cloud layers
  for(int i=0;i<6;i++){float at=3.75+.45*float(i); float k=(lg-at); float v=smoothstep(-.35,.05,k)*(1.-smoothstep(5.5,6.3,lg)*0.); if(v<=0.)continue; float s=pow(10.,at); vec2 q=w/s*.9+float(i)*7.; q=rot(.7+float(i))*q; vec2 wq=vec2(f2(q*1.7+T*.03,5),f2(q*1.7+vec2(9.2,3.1),5))-.5; float f=smoothstep(.40,.74,f2(q*1.5+wq*1.9,8)); f*=smoothstep(.15,.9,length(p)+.5*k); c=mix(c,vec3(.20,.27,.36)*(.75+1.2*f2(q*1.5+wq*1.9+vec2(.10,-.08),6))+.05,f*v*(i<3?.55+.1*float(i):.86-.10*float(i-3))*(1.-smoothstep(.55,1.15,k)));}
  if(lg>1.9&&lg<2.9){float x=length(w)/S,e=(x-.60)/.030; float e2=(x-.372)/.022; float br=smoothstep(.30,.70,f2(w/(length(w)+1e-3)*(2.4+x*3.)+9.,5))*(.35+.65*f2(w/S*26.,3)); e/=.62; e2/=.62; c+=vec3(.16,.26,.36)*(exp(-e*e)*.62+exp(-e2*e2)*.24)*br*smoothstep(1.9,2.5,lg)*(1.-smoothstep(3.0,3.3,lg));}
  if(false){vec2 q=w/4.0e5; float f=smoothstep(.34,.70,cloud(q*1.,7)); float rr=length(q); f*=smoothstep(.045,.10,rr); float li=cloud(q+vec2(.012,-.010)*(1.+rr),7)-cloud(q,7); vec3 cc=vec3(.42,.52,.64)*(.55+3.2*li+.45*f); c=mix(c,cc,f*smoothstep(4.85,5.3,lg)); c*=1.-.35*smoothstep(4.85,5.4,lg)*smoothstep(.10,.03,rr);}
 }
 if(Ng.x>0.){float lu=dot(c,vec3(.33)); vec3 nc=pow(max(c,0.),vec3(1.9))*vec3(.42,.62,1.05)*1.25; float dl=length(p); nc+=Ng.y*vec3(1.,.58,.24)*lu*(exp(-dl*dl*7.)*1.5+exp(-dl*2.6)*.35); c=mix(c,nc,Ng.x);} float pa=5.25,pb=6.10; if(lg>pa){vec2 q=p*S/6.371e6; float r=length(q); vec3 e=1.1*skystars(normalize(vec3(p*.45,1.)),px*.5); if(r<1.){vec3 n=vec3(q,sqrt(1.-r*r)); e=planet(n,p,S,px);}
  float lim=dot(q/max(r,1e-3),normalize(vec2(-.86,.50))); float h=max(r-1.,0.); e+=vec3(.20,.48,1.)*exp(-h*42.)*step(1.,r)*(.05+.95*smoothstep(-.35,.8,lim)); 
  e+=A.z*vec3(.1,.8,.45)*exp(-h*60.)*step(1.,r)*.05; float aa=smoothstep(1.+px*S/6.371e6,1.,r); 
  // moon and its orbit
  float mo=3.0e7*1.0; vec2 mw=w/1.; float R1=1.05e8; float dl=abs(length(w)-R1)/S; float ma=1.15+.10*(lg-7.); float a=atan(w.y,w.x); float tr=mod(ma-a,2.*PI)/(2.*PI); float show=smoothstep(7.35,7.8,lg)*(1.-Ng.x); e+=show*vec3(.35,.45,.62)*smoothstep(px*1.3,0.,dl)*pow(1.-tr,1.6)*.9;
  vec2 mc=R1*vec2(cos(ma),sin(ma)); vec2 mq=(w-mc)/max(3.6e6,S*.010); float mr=length(mq); if(mr<1.){vec3 n=vec3(mq,sqrt(1.-mr*mr)); e=mix(e,vec3(.55,.54,.50)*(.02+max(dot(n,normalize(vec3(-.75,.42,.35))),0.))*(.65+.7*f3(n*3.,4))*1.5,show);}
  c=mix(c,e,smoothstep(pa,pb,lg));}
 if(Ng.x>0.){float d=length(p); c+=Ng.y*vec3(1.,.60,.26)*(exp(-d*d*9000.)*5.+.00035/(d*d+.00012)+.05*exp(-d*9.));}
 o=vec4(max(c,0.),1);}
