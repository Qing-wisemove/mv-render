 else if(mat==75){
    if(T>140.){
        // Limestone out of the lake: pale and washed where the rain runs, black in the hollows, moss where the wet stays, a dark tide line at the foot.
        float f=.55*n3(w,2.6)+.30*n3(w,7.)+.15*n3(w,19.),g_=n3(w,46.)*.6+n3(w,120.)*.4;
        float run=n3(w*vec3(1.,.16,1.),17.);
        al=mix(vec3(.175,.185,.180),vec3(.50,.51,.475),smoothstep(.28,.72,f+.22*(run-.5)))*(.80+.36*g_);
        al*=mix(.62,1.,smoothstep(.22,.42,run));
        float vein=smoothstep(.030,.006,abs(n3(w,3.7)-.5));al=mix(al,vec3(.62,.62,.57),vein*.35);
        float under=smoothstep(.15,-.65,N.y);al*=1.-.48*under;
        float mo=smoothstep(.52,.76,.46*f+.34*N.y+.20*g_+.18*smoothstep(1.3,.1,w.y));al=mix(al,mix(vec3(.050,.082,.026),vec3(.125,.160,.050),g_),mo*.86);
        float tide=smoothstep(.34,.10,w.y+.10*(f-.5));al*=1.-.60*tide;
        n=bump(n,.30*f+.20*g_+.10*run,.030);
        gl=.030+.075*tide+.02*under;ro=.46;wr=.05;
    }else{
    // Carry over only the impressions visible on the landing at the edit.
    vec2 q=w.xz+w.y*vec2(.37,.61);
    float h=n3(w,8.)*.42+n3(w,23.)*.20+n3(w,70.)*.10+n3(w,190.)*.06;
    n=bump(n,h,.05);
    al=vec3(.70,.715,.745)*(.92+.10*n3(w,60.))*(.92+.14*n3(w,9.));
    wr=.42; gl=.02;
    float front=(T-117.84)*3.35-13.45+.28*sin(w.x*4.+T)+.26*fbm(w.xz*7.);
    if(N.y>.6 && w.y<1.3){
        float z=-w.z;
        vec2 uv=(vec2(z,-w.x)-vec2(9.02,-.12))/vec2(.68,2.10);
        float m=texture(TX,clamp(uv,.0,1.)).r*step(.002,min(uv.x,uv.y))*step(max(uv.x,uv.y),.998)*smoothstep(1.1,-.9,front-w.z+.5*h);
        n=bump(n,-m*.010,1.);al=mix(al,vec3(.030,.031,.036),m*.95);
        al+=.22*exp(-6.*pow(abs(front-w.z),2.))*vn(q*vec2(65.,5.));
    }
    }
 }
 else if(mat==76){
    // Wet joints under the arch. The moving light breaks up on the soffit.
    vec2 q=vec2(w.x,atan(w.z+4.55,w.y)*3.2);
    float f=fbm(q*4.),gr=vn(q*215.),g=ridg(q*27.);
    vec2 uv=fract(q*vec2(1.55,2.7)+vec2(.5*floor(q.y*2.7),0.)+.026*g);
    float j=smoothstep(.0,.048,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)));
    n=bump(n,j*.8+g*.3+gr*.12,.012);
    al=vec3(.079,.080,.077)*(.3+.5*f+g)*(.35+.65*j);gl=.055;ro=.33;
    float ca=1.-abs(fbm(q*vec2(1.4,4.)+vec2(-T*.65,T*.7))-.53)*3.;
    float k=.65*exp(-.65*abs(w.x-24.47-(T-129.5)*1.2))*(.15+.45*pow(max(ca,.0),4.));
    al+=vec3(.8,.30,.065)*k*j;
 }
 else if(mat==77){
    // Fibre direction changes where the lantern turns. The window uses
    // boat-local metres so its shadow stays pinned to the rice paper.
    vec3 lampP=L-vec3(-2.6,1.12,.32);
    if(L.x < -2.24){
        float a=atan(lampP.z,lampP.x);
        vec2 q=vec2(a*.146,lampP.y);
        float rib=smoothstep(.44,.493,abs(fract(a*1.90986)-.5));
        float band=smoothstep(.30,.49,abs(fract(q.y*55.)-.5));
        float f=vn(q*vec2(80.,120.))*.47+vn(q*vec2(350.,850.))*.33+vn(q*1100.)*.20;
        float v=clamp(dot(n,normalize(eye-w)),0.,1.);
        float hot=exp(-.7*pow(abs(q.y-.025-.006*sin(T*9.))/.069,2.)-5.4*(1.-v));
        float light=(.36+1.08*v*v+3.4*hot)*(.97+.039*sin(T*13.)+.027*sin(T*9.5));
        vec3 col=mix(vec3(1.,.306,.034),vec3(1.,.635,.24),hot);
        col*=light*(.54+.86*f)*(1.-.17*band)*(1.-.64*rib);
        float edge=abs(q.y);
        col*=1.-.88*smoothstep(.154,.193,edge);
        col*=1.-.86*smoothstep(.0024,.0008,abs(edge-.145));
        col*=1.-.72*smoothstep(.0024,.0008,abs(edge-.139));
        o=vec4(air(col*burn,w,eye),1.);return;
    }
    vec2 uv=L.xy-vec2(-1.47,.82);
    float day=smoothstep(135.3,141.95,T);
    float f=fbm(uv*24.)*.48+vn(uv*490.)*.25+vn(uv*vec2(74.,926.))*.27;
    // The same sitter as on every other boat (mat_g, 53): one woman, one shadow.
    vec2 h=(uv-vec2(-.232,.098))*vec2(-1.,1.)*1.02;
    h.x+=.009*sin(1.17*T)+.085*h.y;
    h.y+=.004*cos(1.42*T);
    h.x-=.012*sin(T*.9)*smoothstep(-.12,.02,h.y);
    vec2 profile=h-vec2(.013,.0);
    profile.x+=.14*profile.y;
    profile.x-=.010*exp(-pow(abs(profile.y+.018)*75.,2.));
    float dd=length(profile*vec2(1.19,1.))-.082;
    dd=min(dd,length((h-vec2(-.024,.020))*vec2(1.03,1.))-.075);
    dd=min(dd,length((h-vec2(.046,-.043))*vec2(1.28,1.))-.038);
    dd=min(dd,length((h-vec2(-.011,-.093))*vec2(1.,.37))-.036);
    dd=min(dd,length((h-vec2(-.074,.090))*vec2(1.08,1.))-.041);
    dd=min(dd,length((h-vec2(-.019,.108))*vec2(1.,1.1))-.037);
    dd=min(dd,length((h-vec2(-.082,-.012))*vec2(1.,.66))-.054);
    dd=min(dd,max(abs(h.y-.070+.25*h.x)-.004,abs(h.x+.078)-.096));
    vec2 sd=vec2(abs(h.x+.017)-mix(.078,.116,smoothstep(.11,.44,-h.y)),h.y+.093+abs(h.x+.011)*.43+.026);
    dd=min(dd,min(max(sd.x,sd.y),0.)+length(max(sd,0.))-.040);
    dd=min(dd,length((h-vec2(-.087,-.24))*vec2(1.,.57))-.061);
    vec2 sleeve=h-vec2(.088,-.344);
    sleeve.x+=.19*sleeve.y;
    dd=min(dd,length(sleeve*vec2(1.,.48))-.098);
    dd=min(dd,length((h-vec2(.162,-.374))*vec2(1.,.64))-.056);
    float pen=.009+.023*max(-h.y,0.)+.030*day;
    float shade=(.80*(1.-smoothstep(-pen,pen,dd))+.20*(1.-smoothstep(-.06,.072,dd)))*step(.0,L.z);
    float rad=length(uv-vec2(.22,.10));
    float e=exp(-1.35*length(uv+vec2(.18,.009)));
    vec3 c=mix(vec3(1.,.478,.148)*(.39+.86*e),vec3(1.36,1.20,.66)*(1.20-.65*rad),day);
    c*=1.-.944*shade*(1.-smoothstep(136.8,139.3,T))*smoothstep(131.5,133.4,T);
    c*=.68+.66*f;
    c*=.65+.35*smoothstep(.31,.21,abs(uv.y));
    // A falling pool of light through the far mouth of the arch.
    float sunwash=smoothstep(-.28,.24,uv.x+.27*uv.y+(T-136.82)*.56);
    c*=(.61+.63*sunwash)*(.93+.07*sin(T*5.));
    c+=vec3(.59,.465,.22)*sunwash*exp(-1.55*rad)*(1.-shade);
    c*=1.-.36*exp(-175.*pow(abs(uv.x-.21+.031*sin(uv.y*6.)),2.))*(1.-day);
    o=vec4(air(c*burn,w,eye),1.);return;
 }
 else if(mat==78){
    vec2 q=L.xz;
    float r=length(q);
    if(L.y < -11.){
        vec3 p=L+vec3(.0,14.,.0);
        float vascular=vn(p.xy*520.+p.z*723.)*.48+vn(p.xz*2770.)*.28+vn(p.zy*112.)*.24;
        float rim=pow(1.-clamp(dot(n,v),.0,1.),1.85);
        float spine=.5+.5*sin(2411.*dot(p,vec3(.54,-.57,.34))+.81*vascular);
        vec3 olive=mix(vec3(.009,.018,.006),vec3(.054,.072,.016),vascular);
        olive*=.61+.27*spine+.26*vascular;
        olive+=rim*vec3(.129,.126,.042)*(.54+.46*spine);
        o=vec4(air(olive,w,eye),1.);return;
    }else if(L.y<-.045){
        float hair=vn(vec2(atan(q.y,q.x)*19.,L.y*3.));
        al=vec3(.04,.09,.027)*(.45+hair);tr=al*.55;gl=.08;
    }else{
        // Sixteen stiff ribs with branching, increasingly fine veins between.
        float a=atan(q.y,q.x)-.14+.055*sin(r*6.+.2)+.021*sin(r*11.+q.y*4.);
        float g=fract(a*2.546479+.5)-.5;
        float v=abs(g)*r*.3927;
        float vein=smoothstep(.010,.0005,v);
        float u=r-.64*v+.016*vn(37.*q);
        float b=abs(fract(u*13.+.5)-.5);
        float net=smoothstep(.066,.0,b)*smoothstep(.074,.014,v)*smoothstep(.006,.019,v);
        float gr=vn(q*900.)*.30+vn(q*168.)*.26+vn(q*41.)*.44;
        float spot=fbm(q*5.+w.xz*.7);
        float fold=.5+.5*cos(g*6.28318);
        float dirt=smoothstep(.50,.79,spot*.42+.45*gr+.32*r*r*r);
        vec3 jade=mix(vec3(.009,.037,.031),vec3(.061,.17,.112),.56*spot+.36*fold+.22*gr);
        jade*=.85+.44*E.x;
        jade=mix(jade,vec3(.196,.175,.059),.30*dirt);
        float web=vein*.44+net*.22;
        al=jade*(.81+.27*gr+.2*spot)+vec3(.124,.174,.067)*web;
        tr=jade*vec3(1.78,1.55,.98)*(.84+.5*gr)*(1.-.8*web);
        n=bump(n,vein*.86+net*.14+gr*.105+fold,.0024);gl=.048;ro=.24;
        if(L.y>2.){
            float k=1.-smoothstep(142.32,143.45,T);
            vec3 honey=mix(vec3(.46,.715,.145),vec3(1.22,.965,.435),k);
            float trans=(.25+.75*smoothstep(.0,1.,dot(normalize(w-eye),sun)))*(.41+.8*spot+.38*gr);
            vec3 emit=honey*trans*max(.048,1.-.87*vein-.19*net)*(.80+.26*fold);
            float rr=r+.0017*vn(215.*q);
            float ring=1.-smoothstep(.0014,.004,min(abs(rr-.042),abs(rr-.056)));
            emit*=1.-.89*smoothstep(.034,.021,rr);
            emit*=1.-.49*ring*k;
            emit*=.92+.14*gr+.032*vn(q*2200.);
            o=vec4(air(mix(al+tr,emit,k),w,eye),1.);return;
        }
    }
 }
 else if(mat==79){
    // Barn swallow: steel-blue back, slate flight feathers, rust throat, cream belly.
    float x=abs(L.x);
    bool trunk=x<.034&&L.z<.10;
    float barb=vn(vec2(L.x*900.,L.z*260.))*.5+vn(L.xz*1700.)*.5;
    float shaft=smoothstep(.40,.49,abs(fract(56.*x-12.*x*x)-.5))*smoothstep(.10,.13,x);
    float vane=smoothstep(.05,.13,x);
    float sheen=pow(1.-abs(dot(n,v)),2.);
    vec3 back=mix(vec3(.006,.010,.026),vec3(.030,.058,.125),sheen*.8+.25*barb);
    vec3 slate=mix(vec3(.013,.014,.018),vec3(.050,.052,.060),.35*barb+.45*sheen);
    al=mix(back,slate,vane)*(1.-.35*shaft);
    if(trunk){
        float under=smoothstep(.006,-.010,L.y);
        vec3 belly=mix(vec3(.62,.55,.45),vec3(.30,.085,.030),smoothstep(-.078,-.100,L.z));
        belly=mix(belly,vec3(.018,.024,.045),smoothstep(.010,.004,abs(L.z+.072))*.85);
        al=mix(al,belly*(.75+.35*barb),under);
    }
    if(L.z>.10&&x<.09) al=mix(al,vec3(.42,.40,.36),smoothstep(.007,.004,length(vec2(x-.026,L.z-.128)*vec2(1.,.6)))*.8);
    tr=vec3(.030,.030,.034)*vane*(1.-.5*shaft);
    n=bump(n,barb*.3+shaft*.4,.0004);
    gl=.055;ro=.30;
 }
