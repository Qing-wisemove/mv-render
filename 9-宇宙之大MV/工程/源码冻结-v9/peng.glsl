// a standing penguin in its own space: feet at y=0, about 1 high; f = facing (-1 left, 1 right), l = lean, w = wing lift. returns distance; bel = belly mask
float el(vec2 p,vec2 r){float k=length(p/r);return (k-1.)*min(r.x,r.y);}
float sm(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
float seg(vec2 p,vec2 a,vec2 b,float r0,float r1){vec2 d=b-a;float h=clamp(dot(p-a,d)/dot(d,d),0.,1.);return length(p-a-d*h)-mix(r0,r1,h);}
float peng(vec2 p,float f,float l,float w,out float bel){p.x*=f; float yy=clamp(p.y,0.,1.); p.x-=l*yy*yy; vec2 q=p; q.x-=.025*sin(yy*3.);
 float b=el(q-vec2(0.,.40),vec2(.185,.375)); b=sm(b,el(q-vec2(.015,.66),vec2(.115,.20)),.10); float hd=el(q-vec2(.035,.865),vec2(.092,.085)); b=sm(b,hd,.07);
 float bk=seg(q,vec2(.10,.872),vec2(.205,.850),.024,.004); b=sm(b,bk,.018); float tl=seg(q,vec2(-.10,.10),vec2(-.205,.015),.045,.008); b=sm(b,tl,.04);
 float wg=seg(q,vec2(-.045,.64),vec2(-.075-.16*w,.27+.10*w),.050,.014); float ft=min(el(q-vec2(.055,.018),vec2(.075,.022)),el(q-vec2(-.045,.016),vec2(.065,.020))); b=min(b,ft);
 float d=min(b,wg); bel=smoothstep(.012,-.012,el(q-vec2(.085,.42),vec2(.125,.315)))*smoothstep(-.012,.012,wg); bel=max(bel,.8*smoothstep(.01,-.01,el(q-vec2(.085,.825),vec2(.035,.045)))); return d;}

// from behind: ph = walking phase (one turn = two steps), k = how much it walks. The standing foot is the pivot, the other one lifts.
float pengb(vec2 p,float ph,float k){float s=sin(ph)*k; float piv=.070*clamp(s*3.,-1.,1.); float ft=min(el(p-vec2(-.072,.018+.040*max(s,0.)),vec2(.062,.022)),el(p-vec2(.072,.018+.040*max(-s,0.)),vec2(.062,.022)));
 float a=.135*s; vec2 q=p-vec2(piv,0.); float c=cos(a),z=sin(a); q=vec2(q.x*c-q.y*z,q.x*z+q.y*c)+vec2(piv,0.); q.y-=.012*abs(s);
 float b=el(q-vec2(0.,.395),vec2(.188,.365)); b=sm(b,el(q-vec2(0.,.655),vec2(.145,.185)),.09); float hx=.030*sin(ph-.6)*k; b=sm(b,el(q-vec2(-hx,.865),vec2(.083,.084)),.065); b=sm(b,seg(q,vec2(0.,.12),vec2(.018*s,.015),.050,.016),.04);
 float o=.030+.045*k; float f1=seg(q,vec2(-.135,.635),vec2(-.185-o-.030*s,.300),.046,.013),f2_=seg(q,vec2(.135,.635),vec2(.185+o-.030*s,.300),.046,.013); return min(min(b,ft),min(f1,f2_));}
