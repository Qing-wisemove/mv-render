 else if(mat==70){
    vec3 p=(Us[0]*vec4(w,1)).xyz;
    float r=length(p.xz), az=atan(p.z,p.x), a=az*4.4563384;
    float rib=1.-smoothstep(.01,.061,abs(fract(a+.5)-.5));
    float cord=(1.-smoothstep(.002,.006,abs(r-.861)))+.46*(1.-smoothstep(.0006,.002,abs(r-.873)))
             +.46*(1.-smoothstep(.0005,.002,abs(r-.307)));
    float fibre=ridg(p.xz*79.), cloud=fbm(p.xz*5.9+7.);
    float lam=ridg(vec2(a*12.,r*10.));
    float pleat=.67+abs(fract(a)-.5)*.5;
    vec3 col=mix(vec3(.21,.006,.002),vec3(.53,.022,.008),cloud)*(.56+.47*fibre+.33*lam);
    col*=pleat*(1.-.54*rib)*(1.-.64*cord);
    col=mix(col,vec3(.010,.006,.006),verses(p.xz)*.90);
    float glint=0., halo=0., wetEdge=0.;
    float arc=(T<80.?smoothstep(69.8,70.7,T):1.-smoothstep(84.6,85.4,T));
    float wave=T-84.98;
    float band=p.x+.64*p.z-wave*1.64;
    float aa=clamp(.0008/length(fwidth(p.xz)),.03,1.);
    // The grooves between adjoining ribs feed the edge with wandering rivulets.
    float id0=floor(a);
    float h0=hs(vec2(id0,5.5));
    float h1=hs(vec2(id0+6.,7.1));
    float along=fract(T*(.69+.45*h1)+h0)*1.4-.18;
    float across=(fract(a)-.50)*max(r,.01)*.2244+.0027*sin(r*51.+a)+.003*sin(r*31.+T+h1*43.);
    float thread=(1.-smoothstep(.0002,.0016,abs(across)))*smoothstep(.05,.29,r);
    thread*=smoothstep(-.009,.003,along-r)*smoothstep(.39,.016,along-r);
    float trace=length(vec2(across,(r-along)*.44));
    float bead=(1.-smoothstep(.0018,.0033,trace))*smoothstep(.15,.31,r);
    for(int j=0;j<2;j++){
        float sc=j==0?24.:53.;
        vec2 f=(j==0?p.xz:mat2(.80,-.60,.60,.80)*p.xz)*sc+float(j)*56., id=floor(f);
        float h=hs(id), sz=(.00053+.00147*h*h*h)*sc;
        vec2 b=(fract(f)-.145-.71*vec2(hs(id+31.),hs(id-9.)))/sz;
        float l=length(b);
        float mask=(1.-smoothstep(.69,1.17,l))*smoothstep(.33,.52,hs(id+83.));
        vec2 q=b-vec2(-.21,.35);
        float silver=1.96*exp(-8.*dot(q,q))+.57*smoothstep(.41,.93,l);
        float fire=exp(-abs(band+.062*h-.03)*24.);
        col*=1.-mask*.51;
        glint+=mask*silver;
        halo+=mask*fire*(1.+silver*2.);
        wetEdge+=mask*(1.-smoothstep(.0,.9,l));
    }
    // Grazing highlights reveal the paper fibres between the beads.
    n=bump(n,.39*fibre-1.4*rib-.65*cord+.55*lam+wetEdge+.7*thread,.0033);
    float lighting=.38+.65*max(dot(n,Ls),0.)*Le.r;
    vec3 res=col*lighting;
    res+=vec3(.39,.59,.72)*(glint*(.15+.85*aa)+.23*thread+.78*bead);
    res+=.075*pow(max(0.,dot(reflect(-v,n),normalize(vec3(-.47,.46,-.64)))),17.);
    res+=vec3(1.,.41,.066)*(halo*2.6+(.54*thread+1.5*bead+.14*lam)*exp(-abs(band)*9.));
    float drops=vn(vec2(az*214.+.22*sin(T*4.),T*1.36))*.72+.28*vn(vec2(az*62.,T*3.));
    // Pin lights on the meniscus, with a thinner connecting film. In
    // close-up each drop has its own centre a few mm inside the edge.
    float d=az*180.;
    float cur=hs(vec2(floor(d),2.1));
    float r0=.899+.0031*cur;
    vec2 q=vec2((fract(d)-.5)*.005,(r-r0)*.69);
    float pearl=1.-smoothstep(.0002,.0019+.0005*cur,length(q));
    float silver=smoothstep(.896-.002*drops,.904,r)*arc;
    res+=vec3(.74,.94,1.12)*silver*(.094+.19*h1+.61*pow(drops,3.));
    res+=vec3(.86,1.17,1.28)*arc*pearl*(.21+5.1*pow(drops,2.4));
    // Windward crystals bind to the seams before the thick drift overtakes them.
    if(T>85.46){
        float x=p.x-.31*p.z;
        float grow=(T-85.46)*.47+.23*x;
        vec2 st=mat2(.8,.6,-.6,.8)*p.xz;
        vec2 offset=vec2(vn(st*279.),vn(st*311.+4.))-.5;
        vec2 iceUV=st+.00134*offset;
        float flakes=fbm(p.xz*21.)*.56+.105*vn(iceUV*167.)+
                     .221*vn(iceUV*528.)+.114*vn(p.xz*1256.+offset);
        float edge=smoothstep(.97,1.075,grow+flakes*.76+.058*rib);
        vec3 ice=vec3(.71,.75,.82)*(.39+flakes*.76)*(.59+.46*max(0.,dot(n,Ls))*Le.r);
        res=mix(res,ice,edge);
    }
    o=vec4(air(res,w,eye),1.);return;
 }
 else if(mat==71){
    float f=pow(1.-abs(dot(n,v)),2.);
    float h=vn(w.xz*127.+T*2.);
    vec3 col=mix(vec3(.17,.065,.039),vec3(.82,1.,1.26),.16+f*.48);
    col+=pow(max(0.,dot(reflect(-v,n),normalize(vec3(.3,.91,-.22)))),5.)*4.;
    col+=vec3(1.,.45,.16)*18.*exp(-pow(6.*(w.x-.62+.6*(w.z+8.4)-1.4*(T-85.01)),2.));
    o=vec4(air(col*(.28+2.88*h*h)*burn,w,eye),1.);return;
 }
 else if(mat==72){
    float h=vn(w.xz*152.+vec2(0.,w.y*14.+T*54.));
    float edge=pow(1.-abs(dot(n,v)),3.);
    float throb=vn(vec2(w.x*51.7,T*7.2+w.y*1.75));
    float drop=vn(vec2(w.x*183.1,T*53.+w.y*15.));
    if(throb*.57+drop*.43<.34*smoothstep(2.83,.24,w.y))discard;
    vec3 c=mix(vec3(.048,.11,.13),vec3(.75,.89,.96),h*h*throb);
    c+=vec3(1.8,1.75,1.45)*pow(max(drop,0.),9.);
    c+=vec3(1.45,1.48,1.53)*edge;
    o=vec4(air(c,w,eye),1.);return;
 }
 else if(mat==73){
    float edging=pow(1.-abs(dot(n,v)),2.);
    al=L.y>1.39?vec3(.014,.010,.014):vec3(.295,.069,.078)*(.72+.87*edging+1.1*smoothstep(.15,.034,L.y));
    wr=.3;tr=al*.26;gl=.026;
 }
 else if(mat==74){
    vec2 q=L.xz;
    float a=atan(q.y,q.x);
    float r=length(q);
    float v=abs(fract(a*3.1831+.02*vn(q*7.)+.5)-.5)*r;
    float u=abs(fract(r*22.-v*3.+vn(q*9.))-.5);
    float vein=(1.-smoothstep(.0,.028,v))+.53*(1.-smoothstep(.0,.084,u))*smoothstep(.24,.04,v);
    float f=fbm(q*12.)*.62+.38*vn(q*59.);
    float speck=vn(q*101.);
    vec3 green=mix(vec3(.012,.035,.033),vec3(.073,.146,.07),.53*E.x+.57*f);
    al=mix(green,vec3(.18,.212,.089),vein*.37);
    al=mix(al,vec3(.32,.206,.085),smoothstep(.9,1.05,r+.11*f)*E.z);
    vec2 cell=q*14.;
    vec2 id=floor(cell);
    vec2 pt=fract(cell)-.21-.58*vec2(hs(id),hs(id*3.+6.));
    float bead=smoothstep(.20,.035,length(pt))*smoothstep(.42,.9,hs(id+1.));
    n=bump(n,.39*vein+.55*f+.13*speck+.81*bead,.0021);
    al+=vec3(.18,.21,.24)*bead;
    tr=green*vec3(1.32,1.51,.91)*(.89-.34*vein);
    gl=.088+.35*bead;
    ro=.25;
 }
