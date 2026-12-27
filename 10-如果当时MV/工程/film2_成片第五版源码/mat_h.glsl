 else if(mat==90){
    vec2 q=w.xy;
    vec2 s=abs(fract(q*vec2(5.,4.))-.5);
    float g=1.-smoothstep(.425,.482,max(s.x,s.y));
    float paper=vn(q*38.)*.16+vn(q*4.)*.26+.73;
    vec3 c=mix(vec3(.067,.043,.03),vec3(1.86,.74,.19)*paper,g);
    o=vec4(air(c*burn,w,eye),1.); return;
 }
 else if(mat==91){
    vec2 q=L.xz;
    float a=atan(q.x,q.y+.86);
    float u=abs(fract(a*13.)-.5);
    float rib=smoothstep(.38,.49,u);
    float speck=vn(q*88.);
    n=bump(n,.12*rib+.05*speck,.0018);
    al=mix(vec3(.39,.105,.014),vec3(.91,.52,.068),.4+.33*q.y+.30*vn(q*3.6));
    al*=.78+.14*rib+.25*speck;
    tr=al*vec3(1.15,1.24,.75);
    gl=.04;wr=.31;
 }
 else if(mat==92){
    vec2 q=L.xz;
    float r=length(q);
    float an=atan(q.y,q.x);
    float b=abs(fract(3.1831*an+.012*vn(q*16.)+.5)-.5)*r;
    float vein=1.-smoothstep(.004,.022,b);
    float edge=smoothstep(.86,1.,r+vn(q*18.)*.10);
    float net=ridg(q*14.);
    float water=length(fract(q*7.4)-vec2(.3,.6));
    float bead=(1.-smoothstep(.041,.057,water))*step(.55,vn(floor(q*7.4)*4.));
    n=bump(n,.12*net+.32*vein+.23*bead,.002);
    al=mix(vec3(.016,.066,.046),vec3(.088,.20,.077),E.y*.6+.42*net);
    al=mix(al,vec3(.26,.32,.11),vein*.65+edge*.29);
    tr=al*vec3(.87,1.17,.61)*(.91-.41*vein);
    gl=.075+.48*bead;ro=.27;wr=.22;
 }
 else if(mat==93){
    vec2 q=w.xz;
    float grain=vn(q*54.);
    float moss_=fbm(q*1.9);
    float tile=abs(fract(q.x*5.2)-.5);
    float join_=smoothstep(.40,.49,abs(fract(q.y*3.1)-.5));
    float h=tile*.51-.14*join_+.07*grain;
    float ice=smoothstep(.37,.62,snowy*.99+.40*(moss_-.55)+.17*(grain-.5))*smoothstep(.1,.68,n.y);
    n=bump(n,mix(h,.10*grain+.08*tile,ice),.019);
    al=mix(vec3(.022,.027,.034),vec3(.094,.091,.084),moss_)*(.70+.47*grain-.27*join_);
    al=mix(al,vec3(.755,.795,.86)*(.88+.12*grain),ice);
    gl=.075;wr=.26;
 }
 else if(mat==94){
    vec2 q=L.xz;
    float a=q.x/(1.3+q.y);
    float b=fbm(q*7.);
    float nerves=ridg(vec2(a*54.,q.y*1.5+b));
    float thin=vn(vec2(a*361.,q.y*11.));
    float vein=smoothstep(.48,.84,nerves);
    float dust=vn(q*483.);
    n=bump(n,vein*.18+thin*.069+dust*.052,.0023);
    al=mix(vec3(.63,.106,.154),vec3(.96,.68,.71),.42+.4*q.y+.24*b);
    al*=.86+.19*vein+.09*thin;
    tr=al*vec3(.77,.6,.52)*(.95+.2*nerves);
    wr=.26; gl=.04;
 }
