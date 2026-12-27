// A half-buried hut behind a snow ridge; its light only shows in the powder blown over the crest.
// A=(zoom, pan x, storm 0..1, lamp) B=(wind, sky clearing 0..1, -, -)
float crest(float x){return -.20+.17*sin(x*.95+.75)+.055*sin(x*2.3+1.9)+.020*(f2(vec2(x*5.,1.),4)-.5)+.006*(n2(vec2(x*40.,3.))-.5);}
void main(){vec2 p=scr()/A.x; p.x+=A.y; p.y+=(1.-1./A.x)*.10*0.; float r=crest(p.x),h=p.y-r; float L=A.w,W=B.x; vec2 lp=vec2(-.30,crest(-.30)+.036);
 vec3 cold=vec3(.020,.036,.066); vec3 c=mix(cold*1.25,vec3(.003,.006,.014),smoothstep(-.3,1.0,p.y)); vec3 warm=mix(vec3(1.,.58,.24),vec3(.40,.64,1.),B.z);
 c+=B.y*.9*skystars(normalize(vec3(p*.5*A.x,1.)),2./R.y*.5)*smoothstep(.0,.5,h);
 float b1=-.05+.20*ridge(vec2(p.x*.55+4.,2.),6)*1.0; c=mix(c,cold*.62,smoothstep(.006,-.006,p.y-b1)*(1.-.55*A.z)); 
 float sh=0.; for(int l=0;l<3;l++){float k=float(l); vec2 q=vec2(p.x*(.8+.5*k)-T*W*(.9+.5*k),p.y*(3.+2.4*k)-p.x*(.35+.2*k)+k*7.); sh+=.36*f2(q*1.4+1.5*f2(q*.8+T*.15,3),5);} c+=vec3(.045,.072,.110)*pow(smoothstep(.34,.80,sh),1.6)*A.z;
 vec2 d2=p-lp; float d=length(d2); float side=mix(.30,1.,smoothstep(-.10,.25,d2.x));
 // light in the air close to the window
 c+=L*warm*(1.-.85*B.z)*(.010/(d*d+.012)*.30+.050*exp(-d*5.0))*(.55+.9*sh);
 // powder torn off the crest: threads that follow the slope
 float along=p.x-T*W*1.35; float lift=h*(9.-3.*A.z)-.0; vec2 q=vec2(along*2.1-h*3.5,h*15.+.8*f2(vec2(along*1.6,h*4.),3)); float th=pow(smoothstep(.36,.82,f2(q*vec2(1.,1.)+vec2(0.,p.x*1.2),6)),1.5)*1.5+.55*pow(1.-abs(2.*n2(q*vec2(1.7,2.6)+5.)-1.),7.); float gust=.45+1.1*n2(vec2(p.x*.9-T*W*.8,T*.3)); float pow_=step(0.,h)*exp(-max(h,0.)*(7.5-4.6*A.z)*(1.3-.5*gust))*gust*(th+.22);
 c+=pow_*(L*warm*side*(.80/(.10+d*1.35))*.62*exp(-d*mix(2.5,.55,B.z))+vec3(.040,.065,.100)*(.5+A.z));
 // hut: roof, wall, window
 vec2 u=(p-vec2(-.30,crest(-.30)-.016))/.115; u=rot(.055)*u; float roof=max(abs(u.x)*.62+u.y-1.02,-(u.y-.52)); float wall=max(abs(u.x)-.70,u.y-.62); float hut=min(roof,wall); float hm=smoothstep(.02,-.02,hut)*(1.-B.z); c=mix(c,vec3(.0035,.005,.009)+vec3(.02,.03,.045)*smoothstep(-.09,.0,roof)*step(.5,u.y),hm); vec2 wq=abs(u-vec2(0.,.42))-vec2(.17,.15); float win=max(wq.x,wq.y); float bar=smoothstep(.012,.028,min(abs(u.x),abs(u.y-.42))); c+=L*vec3(1.,.66,.30)*smoothstep(.02,-.02,win)*(4.2*bar+.25)*(1.-B.z);
 c+=L*warm*.16*exp(-max(win,0.)*7.)*hm;
 // foreground ridge, black, with the crest catching light
 float hd=h-.012*exp(-pow((p.x+.30)/.12,2.))*(.6+.8*n2(vec2(p.x*60.,1.)))*(1.-B.z); float g=smoothstep(.0025/A.x,-.0025/A.x,hd); float dep=max(-h,0.); float tex=f2(vec2(p.x*7.+dep*9.,dep*46.-p.x*8.),5); vec3 gr=vec3(.0045,.008,.015)+cold*.75*exp(-dep*7.)*(.35+tex)+vec3(.020,.034,.055)*pow(tex,3.)*exp(-dep*2.5); gr+=L*warm*exp(-dep*85.)*side*.70/(.10+d*1.8)*exp(-d*mix(1.7,.0,B.z))*(.4+tex); gr+=L*warm*.10*pow(tex,2.5)*exp(-dep*9.)*side/(.25+d*1.7); c=mix(c,gr,g);
 // flakes, warm where the lamp finds them
 for(int l=0;l<8;l++){float k=float(l),s=(2.4+k*2.1); vec2 v=scr()*s; v.x-=T*W*(1.1+.14*k)*s*.62; v.y+=T*(.16+.03*k)*s*.6+scr().x*s*.16*W; vec2 i=floor(v); vec2 rr=h22(i+k*29.); if(h2(i+k*7.)>(l<2?.10:.20+.30*A.z))continue; float sk=1.+W*(l<2?2.2:5.); vec2 f=fract(v)-vec2(.5,.2+.6*rr.y); f.x/=sk; float R0=min((l<2?.06:.036)*(.6+.8*rr.x),.49/sk); float m=smoothstep(R0,R0*(l<2?.3:.1),length(f)); c+=m*(vec3(.075,.105,.150)+L*warm*side*.60*exp(-d*2.3))*(l<2?.35:.9)*(1.-.07*k);}
 o=vec4(max(c,0.),1);}
