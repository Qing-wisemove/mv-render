 else if(mat==60){
    // A miniature real image, upside down. TX is the snow garden seen from the eaves.
    if(wet<.5){
        if(wet<0.){
            float a=atan(L.z,L.x);
            float film=.5*n3(w+vec3(.0,-.1*T,.0),138.)+.33*sin(a*42.+L.y*6.+T*24.)
                     +.23*sin(a*18.-L.y*13.+T*17.);
            n=bump(n,film,.00039);
        }
        vec3 R=reflect(-v,n);
        float mu=clamp(abs(dot(v,n)),0.,1.);
        float edge=pow(1.-mu,2.2);
        vec3 dark=vec3(.024,.056,.092);
        vec3 env=mix(dark,vec3(.64,.8,1.02),smoothstep(-.24,.36,R.y));
        env*=.31+.69*smoothstep(-.28,.27,sin(R.x*12.+2.*R.z+R.y));
        vec3 c=env*.72;
        if(eye.y>0.){
            vec2 uv=gl_FragCoord.xy/vec2(textureSize(TX,0));
            vec3 ray=refract(-v,n,.752);
            vec2 bend=vec2(.095,.14)*(ray+v).xy;
            vec3 back=textureLod(TX,uv+bend,0.).rgb;
            float val=dot(back,vec3(.30,.51,.19));
            vec3 clear=vec3(.67,.82,1.)*(val*.98+.021);
            c=mix(clear,env,.21+edge*.65);
        }
        c+=vec3(.61,.80,1.)*(.56*edge+.55*exp(-pow(abs(mu-.31)*20.,2.)));
        c+=vec3(5.4,4.85,4.2)*pow(abs(dot(normalize(sun),R)),95.);
        o=vec4(c,1.);return;
    }
    vec2 p=L.xy;
    float r=length(p), mu=clamp(dot(n,v),0.,1.);
    float lens=1.+.20*r*r+.087/(.22+mu);
    float flex=.055*sin(T*.79)+.01*sin(T*2.56);
    vec2 l=vec2(-p.x-.18*n.x,-p.y-.12*n.y);
    vec2 uv=vec2(.5+flex,.48+.046*cos(T*.93))+l*vec2(.284,.39)*lens;
    float q=smoothstep(.12,.54,length(uv-.5));
    vec2 uv1=1.-abs(mod(uv,2.)-1.);
    vec2 ab=.00104*l*(1.+r);
    vec3 im=vec3(texture(TX,uv1+ab).r,texture(TX,uv1).g,texture(TX,uv1-ab).b);
    im*=mix(vec3(1.04,1.05,1.08),vec3(.39,.52,.61),q);
    for(int j=0;j<2;j++){
        vec2 cell=uv*vec2(28.,18.)*(1.+float(j)*.83)+vec2(-.46,1.38)*T+float(j)*2.34;
        vec2 g=floor(cell);
        vec2 flake=fract(cell)-vec2(.15+.70*hs(g),.15+.70*hs(g+4.3));
        float z=hs(g+37.);
        float s=(.04+.052*z);
        im+=vec3(.74,.88,1.)*exp(-dot(flake,flake)/(s*s))*z*z*1.2;
    }
    im*=1.-.62*smoothstep(.61,.95,r);
    im=mix(im,vec3(.046,.082,.12),smoothstep(.4,.56,p.y)*.93);
    vec3 R=reflect(-v,n);
    float hood=smoothstep(-.1,.24,R.x+R.y*.68+.1*sin(R.z*6.))*smoothstep(-.68,.32,R.y);
    vec3 side=mix(vec3(.46,.65,.81),vec3(.019,.033,.048),hood);
    side*=.38+.62*smoothstep(-.8,.1,R.y);
    float rim=1.-smoothstep(.0,.115,mu);
    float fres=.035+.91*pow(1.-mu,3.);
    vec3 c=mix(im,side,clamp(fres+.033+smoothstep(.68,1.34,L.y),0.,1.));
    c*=.30+.70*smoothstep(.08,.48,mu);
    c+=vec3(.84,.96,1.13)*rim*.64;
    float caustic=exp(-pow(abs(mu-.37-.082*R.x)*14.,2.));
    c+=vec3(1.28,1.62,2.)*caustic*(1.-smoothstep(-.74,.5,n.y))*(.6+.4*cos(n.x*6.+T));
    float h=dot(R,normalize(vec3(-.76,.56,-.4)));
    c+=vec3(1.,.93,.78)*(pow(max(h,0.),33.)*.82+pow(max(h,0.),398.)*10.);
    c+=vec3(.85,.91,1.)*smoothstep(.90,1.,-R.x)*smoothstep(-.18,.24,R.y)*.74;
    c+=vec3(1.8,2.2,2.8)*pow(max(0.,dot(R,normalize(vec3(.67,.09,-.62)))),145.);
    o=vec4(c,1.);return;
 }
 else if(mat==61){
    // Fired grey clay, a hundred winters old: cloud scroll in low relief, lichen, a wet lip.
    vec2 d=w.xy+vec2(.54,-.67)*w.z;
    float i0=floor(w.x/.079+.5);vec2 c=vec2(w.x-i0*.079,w.y-3.075)*2.;
    float a=fbm(d*95.),b=ridg(d*420.),g=vn(d*2600.),gr=vn(d*7000.);
    float face=smoothstep(.55,.9,N.z)*step(-.002,w.z)*step(w.y,3.1205);
    vec2 s1=vec2(abs(c.x)-.026,c.y-.058),s2=vec2(abs(c.x)-.013,c.y-.030),s3=vec2(c.x,c.y-.052);
    float t1=length(s1),t2=length(s2),t3=length(s3);
    float cu=sin(t1*620.-atan(s1.y,s1.x)*1.)*smoothstep(.022,.016,t1)+sin(t2*700.+atan(s2.y,s2.x))*smoothstep(.0135,.010,t2)*step(.016,t1)
            +sin(t3*560.)*smoothstep(.014,.011,t3)*step(.0,1.);
    float relief=face*smoothstep(-.25,.55,cu);
    float pit=smoothstep(.62,.80,.5*g+.5*a);
    float fine=1.-smoothstep(.15,.7,length(fwidth(d))*420.);n=bump(n,relief*1.1+.34*a+(.10*b+.04*g-.16*pit)*fine,.00095);g=mix(.5,g,fine);
    float old=smoothstep(.42,.70,.65*a+.35*b);
    al=mix(vec3(.085,.090,.096),vec3(.300,.305,.305),old*.7+.3*g)*(.72+.50*g);
    al*=mix(1.,.50+.85*relief,face);
    al=mix(al,vec3(.17,.185,.12)*(.7+.6*g),smoothstep(.60,.72,fbm(d*31.+4.))*.55);
    al=mix(al,vec3(.60,.64,.70),smoothstep(.70,.80,fbm(d*60.+9.)+.20*N.y)*.50);
    float wetl=smoothstep(.030,.004,c.y+.35*abs(c.x))+.45*smoothstep(.52,.70,fbm(vec2(c.x*70.,c.y*11.)));
    al*=1.-.50*clamp(wetl,0.,1.);
    gl=.05+.26*clamp(wetl,0.,1.);ro=mix(.50,.12,clamp(wetl,0.,1.));
 }
 else if(mat==62){
    vec2 d=w.xy+vec2(-.44,.39)*w.z;
    float a=fbm(d*164.), g=vn(d*3250.);
    n=bump(n,a+g*.22,.00038);
    al=vec3(.72,.75,.81)*(.80+.19*a+.19*g);gl=.15;wr=.6;ro=.23;
 }
 else if(mat==63){
    // Water-polished stone. An irregular band of mica picks up grazing sun.
    vec2 p=vec2(w.x+.65*w.y,w.z-.46*w.y);
    float a=n3(w,31.),b=n3(w,160.),g=n3(w,1430.);
    float cr=ridg(p*24.+.52*fbm(p*51.));
    float veins=smoothstep(.803,.93,cr);
    float pits=smoothstep(.64,.81,b*.58+g*.42);
    float salt=smoothstep(.56,.72,n3(w,8.)*.63+.37*b);
    float tooth=n3(w,3920.);
    n=bump(n,a*.56+b*.24+g*.068-.19*veins-.11*pits+.028*tooth,.0023);
    al=mix(vec3(.012,.014,.020),vec3(.092,.080,.078),.51*a+.28*b+.19*g);
    al=mix(al,vec3(.17,.16,.14),.26*veins+.11*salt);
    al*=.49+.7*smoothstep(.002,.05,w.y);
    al=mix(al,vec3(.053,.079,.026),smoothstep(.48,.7,fbm(p*61.)+.2*g)*smoothstep(.036,.07,w.y));
    float grain=.63+.47*tooth+.31*g;
    float waterline=1.-smoothstep(.002,.014,w.y+.009*a-.004);
    al*=grain*(1.-.72*pits)*(1.-.46*waterline);
    al+=vec3(.04,.036,.026)*veins*grain;
    float footprint=length((w.xz-vec2(-.001,4.626))/vec2(.012,.017));
    float stick=smoothstep(28.11,28.39,T)*(1.-smoothstep(.41,1.27,footprint));
    al*=1.-stick*.88;
    gl=(.064+.18*waterline+.052*grain*g)*(1.-stick*.91);
    ro=.34;
 }
 else if(mat==64){
    // L is in the petal's own axes. Sinuous capillaries fork out from the claw.
    float y=.5+.5*L.z;
    float x=L.x/(.08+.88*pow(max(y,.001),.73));
    vec2 uv=vec2(x,y);
    float fine=vn(uv*vec2(198.,138.)), stain=fbm(uv*vec2(4.2,6.));
    float arc=x*6.5+.32*stain+.085*sin(y*9.+x*4.);
    float rib=1.-smoothstep(.0,.115,abs(fract(arc)-.5));
    float net=1.-smoothstep(.0,.15,abs(fract(arc*2.11+sin(y*23.+x)*.16)-.5));
    float trace=(.16*rib+.074*net)*(.6+.4*stain);
    float inner=1.-smoothstep(.10,.92,y+.19*(stain-.5));
    vec3 tintA=mix(vec3(1.,.57,.60),vec3(.81,.074,.18),inner);
    vec3 tintB=mix(vec3(1.,.81,.73),vec3(.92,.21,.33),inner);
    vec3 flesh=mix(tintA,tintB,wet);
    float h=fine*.008+trace*.27+stain*.33;
    for(int j=0;j<5;j++){
        vec2 ctr=vec2(.28*sin(float(j)*4.28+.8+wet*2.7),.21+.14*float(j));
        float size=.013+.021*(.5+.5*cos(float(j)*5.76+wet));
        vec2 delta=vec2(L.x,y*2.)-ctr*vec2(1.,2.);
        float d=length(delta)/size;
        float drop=sqrt(max(0.,1.-d*d));
        h+=.58*drop;
        float sparkle=pow(clamp(dot(vec3(delta/size,drop),normalize(vec3(-.5,.63,.55))),0.,1.),24.);
        flesh=mix(flesh,flesh*(.52+.54*drop)+2.64*sparkle,step(d,1.));
    }
    n=bump(n,h,.00040);
    al=flesh*(.89+.12*fine+.09*stain)*(1.-trace);
    if(T<13.65){
        // The crossing petal is lit by the same diffuse sky on either side of the cut.
        vec3 scatter=al*vec3(1.41,1.30,1.42)*(.93+.2*stain+.12*L.y);
        o=vec4(scatter,1.);return;
    }

    tr=al*vec3(.95,.61,.63)*(1.-trace);
    gl=.065;ro=.28;wr=.24;
 }
