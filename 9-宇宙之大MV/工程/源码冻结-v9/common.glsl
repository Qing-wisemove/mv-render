#version 430
#define PI 3.14159265
in vec2 uv; out vec4 o;
uniform float T,SI,FR; uniform vec2 R,J; uniform vec4 A,B,C,D;
float h1(float n){return fract(sin(n*12.9898)*43758.5453);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec2 h22(vec2 p){vec3 q=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));q+=dot(q,q.yzx+33.33);return fract((q.xx+q.yz)*q.zy);}
float h3(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.x+p.y)*p.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float dith(){return h3(vec3(gl_FragCoord.xy,SI*7.+FR));}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);
 return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
const mat2 M2=mat2(.8,.6,-.6,.8);
float f2(vec2 p,int n){float a=.5,s=0.;for(int i=0;i<n;i++){s+=a*n2(p);p=M2*p*2.03+17.3;a*=.5;}return s;}
float f3(vec3 p,int n){float a=.5,s=0.;for(int i=0;i<n;i++){s+=a*n3(p);p=p*2.03+vec3(5.1,1.7,9.2);p.xz=M2*p.xz;a*=.5;}return s;}
float ridge(vec2 p,int n){float a=.5,s=0.,w=1.;for(int i=0;i<n;i++){float v=1.-abs(2.*n2(p)-1.);v*=v;s+=a*v*w;w=clamp(v*1.6,0.,1.);p=M2*p*2.07+31.7;a*=.5;}return s;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,s,-s,c);}
float sat(float x){return clamp(x,0.,1.);}
uniform float Zq; vec2 scr(){return ((gl_FragCoord.xy+J)*2.-R)/R.y*(1.+Zq);}
// look-at ray: ro -> ta, f = focal length (2 = about 53 degrees high)
vec3 ray(vec2 p,vec3 ro,vec3 ta,float f,float roll){vec3 w=normalize(ta-ro),u=normalize(cross(w,vec3(sin(roll),cos(roll),0.))),v=cross(u,w);return normalize(p.x*u+p.y*v+f*w);}
vec2 sph(vec3 ro,vec3 rd,float r){float b=dot(ro,rd),c=dot(ro,ro)-r*r,h=b*b-c;if(h<0.)return vec2(-1.);h=sqrt(h);return vec2(-b-h,-b+h);}
// star colour by temperature-like number 0..1
vec3 starc(float k){return mix(mix(vec3(1.,.72,.48),vec3(1.,.95,.88),smoothstep(0.,.45,k)),vec3(.66,.80,1.),smoothstep(.45,1.,k));}
// stars on the sky sphere, size kept near one pixel; dens 0..1, sc = cells
vec3 stars(vec3 d,float sc,float dens,float px){ px*=max(R.y/720.,1.);
 vec3 a=abs(d); vec2 q; float f; if(a.x>a.y&&a.x>a.z){q=d.yz/a.x;f=d.x>0.?0.:1.;}else if(a.y>a.z){q=d.xz/a.y;f=d.y>0.?2.:3.;}else{q=d.xy/a.z;f=d.z>0.?4.:5.;}
 q*=sc; vec2 i=floor(q); vec3 c=vec3(0);
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=i+vec2(x,y);vec3 r=h33(vec3(g,f*17.+3.)); if(r.z>dens)continue;
  vec2 r2=h22(g+f*31.+7.); vec2 s=g+.15+.7*r.xy; float m=pow(r2.x,18.)*10.+.07*r2.x*r2.x; float e=length(q-s)/(sc*px*.62);
  c+=starc(r2.y)*m*exp(-e*e*.9);} return c;}
vec3 skystars(vec3 d,float px){return .9*stars(d,15.,.15,px)+.36*stars(d.yzx,44.,.17,px)+.26*stars(d.zxy,115.,.20,px*.9);}
// aurora colour: green low, violet high
vec3 aurc(float h){return mix(vec3(.16,.78,.88),vec3(.20,.30,.95),smoothstep(.06,.6,h));}

// the Milky Way: a warm heart low in the sky, blue star clouds along the band, a dark rift, a few pink nebulae
vec3 milky(vec3 d,float px){vec3 N=normalize(vec3(.83,.40,-.52)),X=normalize(vec3(.545,.20,.80)-N*dot(vec3(.545,.20,.80),N)),Y=cross(N,X); float b=dot(d,N)+.045*(f3(d*3.1+5.,4)-.47); float l=atan(dot(d,Y),dot(d,X)); if(abs(b)>.62)return vec3(0);
 float w=.105+.075*exp(-l*l*1.6),band=exp(-b*b/(w*w)),wide=exp(-b*b/(w*w*5.)),core=exp(-l*l*2.6)*exp(-b*b/.016); float cl=f3(d*6.5+2.,6),fi=f3(d*24.+8.,5),gr=f3(d*88.+3.,5);
 float rift=f3(d*vec3(8.5)+11.,6)+.20*exp(-pow((b+.010+.020*sin(l*5.))/.034,2.)); rift+=.16*(f3(d*30.+21.,5)-.47)+.10*(gr-.47); float dust=smoothstep(.47,.66,rift)*exp(-b*b/(w*w*.55));
 vec3 k=mix(vec3(.17,.25,.50),vec3(.74,.55,.42),clamp(core*1.1+.12+.25*(cl-.45),0.,1.))*band*(.20+2.1*smoothstep(.30,.72,cl))*(.45+1.15*fi)*(.50+1.05*gr); k+=vec3(1.,.70,.40)*core*(.10+.62*cl*cl*1.6); k+=vec3(.07,.10,.20)*wide*.45; k*=1.-.95*dust; k+=vec3(.42,.20,.10)*dust*core*.22;
 k+=vec3(1.,.24,.42)*pow(smoothstep(.60,.80,f3(d*10.5+40.,5)),1.6)*band*.75+vec3(.22,.55,.95)*pow(smoothstep(.63,.82,f3(d*12.+70.,5)),1.6)*band*.45;
 vec3 st=stars(d,230.,.50*band+.03,px*.72)*.62+stars(d.zxy,120.,.22*band,px*.9)*.55; k=k/(1.+.55*dot(k,vec3(.33))); k=mix(vec3(dot(k,vec3(.33))),k,1.35); st+=stars(d.yzx,390.,.55*band,px*.60)*.42; return max(k,0.)*.30+st*band*(1.-.8*dust)*.55;}
