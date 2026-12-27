 // The original west peach brushes the upper edge on the approach to
 // the inscription. Feather just the near fragments over the lens taps.
 // World geometry, blossom sites, mirror and shadow pass remain intact.
 else if((mat==21 || mat==22) && T>=206.5 && T<208. && eye.x<0. &&
         d<.94 && (d<=.52 || fract(hs(gl_FragCoord.xy)+jit.x)>smoothstep(.52,.94,d))){
   discard;
 }
 else if(mat==80){
   // Cut voussoirs. Salt crust, calcite runs and green tide line.
   vec2 g=vec2(w.x+w.z*1.1,w.y);
   float a=n3(w,2.4),b=n3(w,19.),p=n3(w,107.);
   float r=ridg(g*vec2(3.,.8)),c=fbm(g*vec2(3.6,.38));
   float cracks=smoothstep(.80,.91,r+.09*p);
   n=bump(n,.43*a+.19*b+.045*p-.25*cracks,.024);
   al=mix(vec3(.045,.058,.067),vec3(.235,.238,.217),.58*a+.3*b+.12*p);
   al*=.69+.56*c-.42*cracks;
   al=mix(al,vec3(.034,.056,.031)*(.5+b),smoothstep(.53,.72,a*.32+.72*c+.4*exp(-w.y*2.)));
   float line=.09+.035*vn(g.xx*4.)+.018*p;
   al*=.48+.52*smoothstep(line,line+.09,w.y);
   al=aged(al,N,.9);
   gl=.08+.15*exp(-w.y*2.);ro=.28;
   // Caustic reflection under the arch.
   float u=w.z*.78+w.x*.42;
   float wv=vn(vec2(u*3.1+T*.75,w.y*6.2+T*2.))+vn(vec2(u*2.-T*.68,w.y*4.+T*.89));
   al+=vec3(.09,.14,.18)*smoothstep(1.14,1.6,wv)*exp(-.85*w.y);
 }
 else if(mat==81){
   if(w.x<0.){
     float a=fbm(w.xz*138.+w.y*54.);
     float b=ridg(w.xy*vec2(76.,193.)+w.z*88.);
     float s=vn(w.xz*523.+w.y*170.);
     n=bump(n,.45*b+.21*a+.13*s,.0018);
     al=mix(vec3(.019,.006,.005),vec3(.143,.068,.045),.64*a+.24*s+.12*b);
     al*=.18+.34*smoothstep(.3,.66,b);
     gl=.033;ro=.31;
   }else{
   vec2 q=vec2((w.x+w.z)*13.,w.y);
   float r=ridg(q+2.1*fbm(q*.4)),a=fbm(q*vec2(3.5,2.)),b=vn(q*vec2(21.,9.));
   n=bump(n,.12*r+.14*a+.045*b,.004);
   al=mix(vec3(.012,.009,.009),vec3(.093,.048,.025),.5*r+.4*a+.1*b);
   al*=.29+.71*smoothstep(.2,1.,w.y);gl=.065;ro=.24;
   }
 }
 else if(mat==82) {
   if(burn>20.5){
     // Rose silk, seen only in the image below the waterline.
     if(eye.y>0. || hs(floor(gl_FragCoord.xy)+fract(T*173.))>burn-21.)discard;
     vec3 cloth=mix(vec3(.18,.031,.048),vec3(.007,.004,.009),smoothstep(1.35,1.42,L.y));
     cloth*=.73+.42*abs(dot(n,v))+.19*vn(L.xy*70.);
     o=vec4(air(cloth,w,eye),1.);return;
   }
   if(w.y>1.){
     float r=length(L.xz);
     float ang=atan(L.z,L.x);
     float f=vn(L.xz*97.);
     float veins=pow(max(0.,cos(ang*71.+.68*sin(r*14.)+f)),5.)*.8+.2*f;
     float k=smoothstep(.08,.85,r+.029*f);
     al=mix(vec3(.425,.046,.082),vec3(.892,.522,.54),k)*(.85+.21*f-.14*veins);
     al+=vec3(.066,.031,.044)*cos(ang*5.+r*4.);
     if(r<.29 && L.y>.156)
       al=L.y>.57?vec3(.95,.491,.071):vec3(.87,.409,.176);
     n=bump(n,.002*veins+.0008*f,.0024);
     tr=.30*al;gl=.041;ro=.39;
   }else{
   float a=L.z*.5+.5;
   float k=atan(L.x,.31+L.z);
   float v=cos(k*62.+.9*vn(L.xz*12.))*.5+.5;
   float k2=sin(L.x*137.+a*23.);
   float b=vn(L.xz*57.);
   float r=length(vec2(L.x,L.z*.73));
   float ed=smoothstep(.55,.7,r);
   n=bump(n,(v+.26*k2+.31*b)*.0018+.017*ed,.0018);
   vec3 dye=mix(vec3(.33,.006,.034),vec3(.91,.123,.223),smoothstep(-.12,.77,a));
   al=mix(dye,vec3(1.,.36,.40),ed*.77)*(.80+.12*v+.10*b);
   gl=.067;ro=.20;tr=al*.38;wr=.08;
   }
 }
 else if(mat==84) {
   vec2 p=w.xz;
   float a=fbm(p*3.8), b=ridg(p*23.+4.), g=vn(p*227.);
   float fine=vn(p*602.);
   float pit=smoothstep(.58,.83,g*.53+b*.39+fine*.18);
   float cr=smoothstep(.83,.91,ridg(p*14.)+.048*g);
   vec2 q=vec2((p.x+1.659)/.155,(-p.y-8.032)/.169);
   float i=floor(q.x);
   vec2 z=vec2(fract(q.x),q.y);
   z.x+=.026*sin(2.36*i)+.008*(b-.5);
   z.y+=.031*sin(7.5*i)+.008*(g-.5);
   float mark=texture(CV,vec2(z.x,(i+z.y)*.25)).r;
   if(i<0.||i>=4.||min(z.y,z.x)<0.||max(z.y,z.x)>1.)mark=0.;
   float ch=clamp(mark*(.78+.44*b-.24*pit),0.,1.);
   float e=smoothstep(.007,.0,abs(p.y+7.982));
   n=bump(n,.21*a+.14*b+.024*g+.009*fine-.072*pit-.14*cr-.40*ch-.43*e,.006);
   al=mix(vec3(.054,.058,.065),vec3(.144,.146,.138),.43*a+.37*b+.21*g);
   al*=1.-.32*pit-.27*cr;
   al=mix(al,vec3(.011,.015,.017),ch);
   al=mix(al,vec3(.094,.112,.058)*(.74+.52*g),smoothstep(.64,.85,a+.13*b+.24*e)*.62);
   gl=(.13+.12*vn(p*18.))*(1.-ch*.85);ro=.24;
   // The 2 mm gap under the petal is smaller than a shadow-map texel.
   vec2 b0=p-vec2(-1.7168,-8.071);
   vec2 local=vec2(dot(b0,vec2(.4536,-.8912)),dot(b0,vec2(.8912,.4536)));
   float dist=length(local/vec2(.0152,.0274));
   float settle=smoothstep(206.34,206.52,T);
   float shade=exp(-.86*dist*dist)*settle;
   al*=1.-.74*shade;
   gl*=1.-.89*shade;
   float lip=exp(-20.*(dist-1.13)*(dist-1.13))*settle;
   gl+=.06*lip;al+=vec3(.029,.004,.008)*lip*(.70+g);
 }
 else if(mat==83){
   vec2 p=L.xz;
   float r=length(p);
   float a=fract(atan(p.y,p.x)*4.4563384);
   float rib=smoothstep(.36,.49,abs(a-.5));
   float f=ridg(p*63.)*.67+vn(p*227.)*.33;
   float dye=fbm(p*4.2)+.17*f;
   float bands=smoothstep(.008,.002,abs(r-.852))+smoothstep(.004,.001,abs(r-.865))+.5*smoothstep(.004,.002,abs(r-.306));
   vec2 st=vec2(.5+p.x/.165,(.747-p.y)/.68);
   float character=texture(CV,clamp(st,.001,.999)).r;
   if(min(min(st.x,st.y),min(1.-st.x,1.-st.y))<0.) character=0.;
   // the poem and nothing else: no stroke that the other umbrellas do not have
   float wrt=verses(p*1.32)*.94;
   float pulse=w.z+.73*w.x+1.3*w.y+4.89+.63*(T-190.1);
   float caustic=exp(-4.*pulse*pulse)*(.2+.8*smoothstep(.34,.90,vn(vec2(pulse*8.,p.x*9.))+vn(vec2(pulse*3.,p.x*7.))*.5));
   vec2 d=p*68.,c=floor(d);
   vec2 e=fract(d)-vec2(.5,.52)+.28*(vec2(hs(c),hs(c+7.))-.5);
   float dr=.043+.09*hs(c*.83);
   float wetspot=smoothstep(dr,dr-.025,length(e*vec2(1.21,.85)))*step(.89,hs(c*1.8));
   vec2 run=vec2((a-.28)*r*.224,fract(2.7*r-.45*T+hs(vec2(floor(atan(p.y,p.x)*4.4563384),3.7)))-.5);
   float lineDrop=smoothstep(.0021,.0015,length(run*vec2(1.,.23)));
   wetspot=max(wetspot,lineDrop);
   n=bump(n,.24*f-.8*rib-.44*bands+wetspot*(.60-3.*length(e)),.0041);
   al=mix(vec3(.24,.006,.005),vec3(.53,.024,.012),dye)*(.81+.25*f);
   al*=1.-.46*rib-.24*bands;
   al=mix(al,vec3(.011,.006,.009),min(1.,wrt*(.91+.18*f)));
   tr=al*vec3(1.,.53,.32);
   al+=vec3(.43,.27,.14)*caustic*(1.-.8*wrt);
   al+=vec3(.42,.38,.31)*wetspot*smoothstep(.043,.098,e.y);
   gl=.052+.38*wetspot;ro=.16;
 }
