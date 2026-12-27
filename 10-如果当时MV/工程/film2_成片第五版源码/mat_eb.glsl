 else if(mat==117){
    // Transmitted sunlight and the soft silhouettes of flying blossom.
    // Work in the moving canopy's coordinates, never on the lens.
    vec2 p=L.xz;
    float t=T<195.?T-193.708333:T-200.25;
    float a=atan(p.y,p.x)*4.4563384, r=length(p)/.902;
    float rib=smoothstep(.412,.49,abs(fract(a)-.5));
    float band=1.-smoothstep(.002,.008,abs(r-.945));
    band+=.55*(1.-smoothstep(.001,.005,abs(r-.963)));
    float oil=fbm(p*4.8)+.24*ridg(p*29.)+.14*vn(p*342.);
    float ink=verses(p);
    float fold=abs(fract(a)-.5);
    float light=exp(-6.*dot(p-vec2(.27,.20),p-vec2(.27,.20)));
    vec3 paper=mix(vec3(.41,.006,.012),vec3(1.52,.055,.019),oil*.86);
    paper=paper*.77+vec3(1.9,.19,.04)*light*(.55+.60*oil);
    paper*=1.-.32*fold-.41*rib-.34*band;
    paper*=1.-(T>200.?.27:.75)*ink;
    float shadow=0.;
    for(int i=0;i<4;i++){
        float j=float(i);
        vec2 v_=p*(3.5+.62*j)+vec2(.84+.67*j,-1.31+.43*j)*t+7.35*j;
        vec2 cell=floor(v_), q=fract(v_)-.5;
        float seed=hs(cell+13.7*j);
        float ph=seed*46.+(2.1+2.4*seed)*t;
        q+=.16*vec2(cos(ph*.57),sin(ph*.86));
        q=mat2(cos(ph),sin(ph),-sin(ph),cos(ph))*q;
        q.x*=1.28+.93*abs(sin(ph*.77));
        float tip=length(q*vec2(1.-.96*q.y,1.))+.031*exp(-1200.*q.x*q.x)*step(0.,q.y);
        shadow+=step(.52,seed)*(1.-smoothstep(.085,.16+.019*j,tip))*(.73-.13*j);
    }
    paper*=1.-min(.86,shadow)*smoothstep(.02,.34,t);
    if(T<195.)paper*=mix(vec3(.62,.34,.46),vec3(1.),smoothstep(.0,.56,t));
    o=vec4(paper,1.);return;
 }
