 else if(mat==86){
    float g=vn(w.xy*vec2(126.,17.)+w.z*82.);
    float b=abs(sin(w.y*91.));
    vec3 c=vec3(1.29,.336,.056)*(.66+.32*g)*(.24+.76*pow(abs(dot(n,v)),.54))*(.69+.31*smoothstep(.0,.4,b));
    o=vec4(air(c,w,eye),1);return;
 }
 else if(mat==87){
    bool side=abs(N.x)>.85;
    vec2 q=side?w.zy:vec2(w.x,atan(w.y,w.z+4.55)*3.62);
    float j=floor(q.y/.346);
    vec2 p=fract(q*vec2(.97,2.89)+vec2(hs(vec2(j,3.2)),0.));
    vec2 h=min(p,1.-p)*vec2(1.03,.346);
    float g=fbm(q*5.7)*.75+vn(q*69.)*.25;
    float mortar=1.-smoothstep(.002,.017,min(h.x,h.y)+.004*(g-.5));
    float f=ridg(q*2.2);
    n=bump(n,g*.4+f*.22-mortar,.016);
    al=mix(vec3(.052,.053,.061),vec3(.187,.173,.161),g*.85+f*.27);
    al*=.78+.35*hs(vec2(floor(q.x*.97+hs(vec2(j,3.2))),j));
    al*=1.-.62*mortar;
    float moss0=smoothstep(.48,.7,fbm(w.zy*2.2)+.25*smoothstep(.9,.12,w.y));
    al=mix(al,vec3(.06,.081,.05),.62*moss0*moss);
    gl=.06;ro=.42;
 }
 else if(mat==85){
    vec2 a=vec2(w.x+w.z,w.y);
    vec2 g=abs(fract(a*vec2(5.65,3.1))-.5);
    float c=smoothstep(.037,.075,min(g.x,g.y));
    float lit=hs(floor(w.xz*.28))*.49+.01;
    vec3 p=vec3(.62,.243,.058)*lit*(.72+.33*vn(a*11.));
    o=vec4(air(mix(vec3(.023,.016,.013),p,c),w,eye),1.);return;
 }
 else if(mat==88){
    vec2 p=vec2(w.x*6.18,w.z*3.66);
    float a=abs(fract(p.x)-.5);
    float b=smoothstep(.36,.48,a);
    float j=smoothstep(.414,.498,abs(fract(p.y)-.5));
    float g=vn(vec2(w.x*11.,w.z*.83));
    al=vec3(.062,.063,.072)*(.59+.54*g+.41*b-.42*j);
    n=bump(n,a*a-j*.13,.053);
    gl=.11;ro=.38;
 }
 else if(mat==89){
    if(clp.w>1.5){
        float a=fbm(w.xz*13.);
        float g=ridg(w.xz*57.+3.);
        float k=vn(w.xz*350.);
        float pore=smoothstep(.63,.76,.51*a+.49*k);
        float v=vn(w.xz*875.);
        float crack=smoothstep(.85,.92,ridg(w.xz*8.5+.28*g)+.045*k);
        vec2 b=vec2((w.x+1.659)/.155,(-w.z-8.032)/.169);
        float i=floor(b.x);
        vec2 p=vec2(fract(b.x),b.y)+vec2(.016*sin(i*2.3),.03*sin(i*7.43))+.012*(g-.5);
        float write=texture(CV,vec2(p.x,(i+p.y)*.25)).r;
        if(i<0.||i>3.||min(p.x,p.y)<0.||max(p.x,p.y)>1.) write=0.;
        float inked=clamp(write*(.68+.71*g-.44*pore),0.,1.);
        n=bump(n,(.37*a+.21*g+.1*k+.03*v-.36*crack-.23*pore)*.0064-.0013*inked,1.);
        al=mix(vec3(.056,.054,.055),vec3(.16,.138,.14),a*.54+g*.46)*(.69+.49*v);
        al=mix(al,vec3(.005,.005,.007),max(inked,.64*crack));
        al=mix(al,vec3(.044,.061,.027),.52*smoothstep(.54,.81,fbm(w.xz*14.+4.)+.19*pore));
        vec2 base=w.xz-vec2(-1.717,-8.071);
        vec2 shadow=mat2(.454,.891,-.891,.454)*base;
        float occ=(1.-smoothstep(.45,1.43,length(shadow/vec2(.015,.028))))*
                  (1.-smoothstep(232.,232.11,T));
        al*=1.-.54*occ;
        gl=.142-.10*inked;ro=.31;
    } else if(clp.w>1.12){
        float tint0=vn(w.xz*19.);
        al=mix(vec3(.43,.092,.165),vec3(.89,.423,.48),tint0);
        tr=al*.44;gl=.040;ro=.35;
    } else {
        // Fibres fan from the calyx. Local coordinates keep the veins
        // attached as the petal curls up and makes its half turn.
        vec2 p=L.xz;
        float t=smoothstep(-.021,.020,p.y);
        float cell=vn(p*vec2(4840.,2360.));
        float cloud=fbm(p*210.);
        float u=atan(p.x-.00068*sin(114.*p.y+.4),.028+p.y);
        u+=.035*(vn(p*157.)-.5)+.040*sin(147.*p.y+u*3.);
        float primary=pow(.5+.5*cos(u*42.),18.);
        float hair=pow(.5+.5*cos(u*194.+cell*.46+cloud*4.),5.);
        float vein=.29*primary+.085*hair;
        float rim=length(p/vec2(.0128+.0029*p.y/.022,.022));
        float edge=smoothstep(.92,1.03,rim);
        al=mix(vec3(.94,.29,.43),vec3(.376,.017,.051),t);
        al*=.65+.27*cell+.43*cloud-vein*(1.-.43*t);
        al+=vec3(.095,.038,.038)*(edge+.7*hair);
        n=bump(n,.000038*vein+.000005*cell,.78);
        tr=al*.35;gl=.025;ro=.34;wr=.16;
    }
 }
