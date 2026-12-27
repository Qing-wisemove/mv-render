// Spiral galaxy, raymarched disc. Eye/Look camera, A=(spin, brightness, start inside 0..1, unused)
uniform vec3 Eye,Look; uniform float Foc,Roll;
vec4 dens(vec3 p){float r=length(p.xz),a=atan(p.z,p.x)+A.x; float zz=abs(p.y); if(r>1.7||zz>.35)return vec4(0);
 float hz=.018+.020*r; float disc=exp(-zz/hz)*exp(-r*2.7)*smoothstep(1.55,.75,r);
 float lr=log(r+.02)*3.4; float arm=pow(.5+.5*cos(2.*(a-lr)),3.)+.45*pow(.5+.5*cos(4.*(a-lr)+1.3),5.); vec3 q=vec3(rot(-A.x)*p.xz,p.y).xzy; q=p; q.xz=rot(-A.x)*q.xz; 
 float n=f3(q*9.,4),n1=f3(q*27.+3.,3); float cl=smoothstep(.30,.72,n)*(.45+1.1*n1); arm=mix(1.,arm,smoothstep(.08,.28,r)); float st=disc*(.18+2.3*arm*cl);
 float da=pow(.5+.5*cos(2.*(a-lr)+.95),7.); float dust=exp(-zz/(hz*.55))*exp(-r*1.8)*smoothstep(.07,.2,r)*(da*.9+.25)*smoothstep(.38,.70,f3(q*13.+9.,4))*smoothstep(1.5,.9,r);
 vec3 col=mix(vec3(1.,.70,.42),vec3(.38,.60,1.),smoothstep(.10,.55,r+.15*(n-.5))); float h2=pow(smoothstep(.60,.82,n1*.5+n*.6),2.)*arm*disc*smoothstep(.15,.3,r); vec3 e=col*st*3.2+vec3(1.,.32,.42)*h2*7.;
 float b=length(p*vec3(1.,1.55,1.)); e+=vec3(1.,.78,.52)*(exp(-b*15.)*9.+exp(-b*6.)*.35); return vec4(e,dust*38.);}
void main(){vec2 p=scr(); vec3 rd=ray(p,Eye,Look,Foc,Roll),ro=Eye; float px=2./R.y/Foc; vec3 bg=.8*skystars(rd,px); 
 for(int i=0;i<26;i++){float k=float(i); vec3 d=normalize(h33(vec3(k,k*1.7,4.))*2.-1.); if(dot(d,rd)<.99)continue; vec3 u=normalize(cross(d,vec3(.3,1,.2))),v=cross(d,u); vec2 q=vec2(dot(rd,u),dot(rd,v)); q=rot(k*2.1)*q; q.y*=1.5+3.*h1(k); float s=.004+.010*h1(k+3.); bg+=mix(vec3(1.,.8,.6),vec3(.7,.8,1.),h1(k+9.))*exp(-length(q)/s*1.6)*.55;}
 float t0=1e9,t1=-1e9; float h=.34; float ta=(-h-ro.y)/rd.y,tb=(h-ro.y)/rd.y; t0=max(min(ta,tb),0.); t1=max(ta,tb); vec2 s=sph(ro,rd,1.72); t0=max(t0,s.x); t1=min(t1,s.y); vec3 c=vec3(0); float tr=1.;
 if(s.y>0.&&t1>t0){const int N=72; float dt=(t1-t0)/float(N); dt=min(dt,.06); float t=t0+dt*dith(); for(int i=0;i<N;i++){if(t>t1||tr<.02)break; vec4 d=dens(ro+rd*t); float a=exp(-d.w*dt); c+=tr*d.rgb*dt*A.y*(.5+.5*a); tr*=a; t+=dt;}}
 // resolved stars in the disc plane
 float tp=-ro.y/rd.y; if(tp>0.){vec3 q=ro+rd*tp; float r=length(q.xz); if(r<1.5){vec2 g=rot(-A.x)*q.xz; float sc=90.; for(int l=0;l<3;l++){vec2 u=g*sc,i=floor(u); vec2 hh=h22(i+float(l)*41.); float e=length(fract(u)-.2-.6*hh)/(sc*max(px*tp,.00002)); float a=atan(q.z,q.x)+A.x,lr=log(r+.02)*3.4; float arm=.2+pow(.5+.5*cos(2.*(a-lr)),3.); c+=tr*starc(h2(i+7.))*exp(-e*e*1.4)*pow(h2(i+3.+float(l)),9.)*.55*exp(-r*2.6)*smoothstep(1.45,.8,r)*arm*A.y; sc*=2.1;}}}
 o=vec4(c+bg*tr,1);}
