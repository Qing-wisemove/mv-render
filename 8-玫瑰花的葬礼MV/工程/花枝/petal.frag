#version 430
in vec2 st;
in vec3 world,N0;
flat in vec4 tint;
flat in float ordered;
flat in float shell_;
in float deep;
flat in float astray;
flat in float reveal;
out vec4 col;
uniform float time,lightness,gold;
uniform int refl;
uniform mat4 lightVP;
uniform sampler2DShadow shade;
uniform sampler2D noiseTex;
uniform vec3 eye,keyC,sun;
float n(vec2 x){return texture(noiseTex,x/512.).r;}
float lit(vec3 P,vec3 N){
    vec3 p=(lightVP*vec4(P+N*.0018,1.)).xyz*.5+.5;
    if(max(abs(p.x-.5),abs(p.y-.5))>.497||p.z>.998||p.z<.002)return 1.;
    p.z-=.00042;
    vec2 du=vec2(.00048,0.);
    return .25*(texture(shade,p+du.xyy)+texture(shade,p-du.xyy)+texture(shade,p+du.yxy)+texture(shade,p-du.yxy));
}
uniform float velour;
float sq2(float a){return a*a;}
void main(){
    vec3 w=world;
    vec3 V=normalize(eye-w);
    vec3 N=normalize(N0);
    bool behind=dot(V,N)<0.;
    if(behind)N=-N;
    vec3 L=sun;
    if(refl!=0){w.y=-w.y;V.y=-V.y;N.y=-N.y;}
    float q=length(st);
    float h=st.y*.5+.5;
    float side=st.x;
    float id=tint.y;
    float grain=n(st*123.+id*34.);
    float soft=n(st*7.+id*80.);
    float veins=atan(side,1.17+st.y)+.056*sin(side*6.+h*4.)+.018*(soft-.5);
    float strands=sin(veins*69.+id*17.+soft*1.62);
    float fan=pow(max(0.,strands),7.);
    float mid=exp(-abs(side+.023*sin(st.y*4.+id*17.))*23.)*(1.-smoothstep(-.8,1.,st.y));
    float silk=sin(245.*veins+.63*strands+7.*soft);
    vec3 wine=mix(vec3(.24,.0004,.005),vec3(.64,.006,.046),id);
    vec3 rose=mix(wine,vec3(.98,.054,.102),smoothstep(.05,.96,h)*.74);
    vec3 sky=mix(vec3(.003,.034,.242),vec3(.02,.198,.625),id);
    vec3 blue=mix(sky,vec3(.26,.53,1.),smoothstep(.05,1.,h)*.6);
    float hue=clamp(tint.x,0.,1.);
    vec3 base=mix(blue,rose,hue);
    vec3 cream=mix(vec3(.45,.84,1.),vec3(1.,.43,.20),tint.x);
    base*=.75+.24*soft+.13*grain+.09*fan+.04*silk+.09*mid;
    base=mix(base,cream,.14*(1.-smoothstep(.0,.33,h)));
    float l=dot(N,L);
    float rim=pow(1.-clamp(dot(V,N),0.,1.),2.6);
    float edge=smoothstep(.82,1.,q);
    float seen=lit(w,N*sign(l));
    vec3 key=mix(vec3(1.,.94,.9),min(vec3(1.35),keyC),.52);
    float scatter=1.-smoothstep(.085,.65,length(fwidth(world))*100.);
    seen=mix(.28+.56*seen,seen,.57+.43*scatter);
    float occ=.34+.66*seen;
    float turn=.58+.42*N.y;
    float trans=max(0.,-l);
    float through=max(dot(-V,L),0.);
    vec3 C=base*(.104+.29*turn+.25*max(0.,dot(N,normalize(vec3(-1.,1.,.25)))))*(.38+.62*occ);
    C+=key*base*(1.04*max(l,0.)+.72*trans+pow(through,4.)*(.43+trans*.68))*(.11+.89*seen);
    C+=cream*(.001+.11*rim+.025*mid+.020*edge)*occ;
    float spec=max(0.,dot(reflect(-L,N),V));
    C+=key*(.084*pow(spec,12.)+(.035+.125*scatter)*pow(spec,43.)+.061*rim)*occ;
    float velvet=rim*.44+edge*.27+.11*fan;
    C+=cream*seen*velvet*(.12+.75*through*through)*(.42+.58*h);
    float flash=max(.0,tint.w);
    C+=gold*vec3(1.,.48,.099)*flash*(.12+seen*(edge*.79+1.5*pow(spec,13.)+rim*.57));
    if(tint.w<-.5){
        // A visible crescent in each of the two original leaves.
        float curve=side+.27*(1.-st.y*st.y)+.011*sin(7.*st.y);
        float seam=exp(-abs(curve)*61.)*(1.-smoothstep(.10,.81,st.y));
        float arc=smoothstep(.86,.965,q)*(.36+.64*smoothstep(-.47,.94,-side));
        vec3 amber=vec3(1.,.60,.205);
        C+=amber*(.39+.83*rim+.37*seen+1.22*pow(spec,18.))*(arc+.58*seam);
    }
    vec3 core=mix(vec3(.033,.51,1.6),vec3(1.64,.13,.017),tint.x);
    float tip=smoothstep(.20,.95,h);
    C*=mix(vec3(1.),mix(vec3(.69,1.11,1.28),vec3(1.16,.80,.97),tint.x),velour);
    C+=core*velour*(.23*edge*tip*(.55+.45*rim)+.04*mid+.037*fan*tip)*(.29+.71*seen);
    C*=tint.z*lightness*mix(1.,.89,tint.x);
    if(ordered>.5){
        float lipT=smoothstep(.70,1.,h);
        // Light dies between the petals. The heart of the flower stays dark.
        float well=mix(.05,1.,pow(smoothstep(.22,1.,h),1.5))*mix(.50,1.,smoothstep(0.,.5,deep));
        well=mix(well,.62+.38*h,astray);
        if(shell_>.5&&behind)well=max(well,.46+.54*h)*1.8;
        C*=well*(.90+.12*soft+.05*grain+.05*strands)*mix(.42,1.25,smoothstep(-.25,.95,l));
        occ*=clamp(tint.z*1.5-.10,0.,1.);seen*=clamp(tint.z*1.5-.10,.0,1.);
        C+=mix(vec3(.02,.10,.27),vec3(.17,.004,.016),tint.x)*lipT*(.35+.65*rim)*occ;
        C+=mix(vec3(.10,.30,.70),vec3(.62,.035,.06),tint.x)*.30*edge*lipT*(.3+.7*seen);
        C+=mix(vec3(.10,.32,.85),vec3(.95,.05,.10),tint.x)*.34*pow(rim,1.6)*(.25+.75*seen);
        C*=mix(vec3(.40,.50,.66),vec3(.40,.20,.30),clamp(tint.x,0.,1.));
        C+=mix(vec3(.05,.26,.80),vec3(.92,.030,.050),tint.x)*trans*(.16+.84*seen)*smoothstep(.25,1.,h)*(.55+.30*fan+.25*soft)*mix(.12,.40,smoothstep(.62,1.,h))*mix(.55,1.,deep);
        C+=mix(vec3(.12,.40,1.),vec3(1.05,.10,.12),tint.x)*.42*smoothstep(.86,.985,q)*lipT*(1.-.5*astray)*(.35+.65*seen);
    }
    // velvet never burns out: strong light deepens the red instead of flattening it
    if(tint.x<1.5){float pk=max(C.r,max(C.g,C.b));C*=mix(1.,.44,smoothstep(.22,1.10,pk));C=mix(C,C*C/max(pk,1e-3)*1.18,.45*smoothstep(.22,.9,pk));
        float red=smoothstep(.5,1.,tint.x);C*=mix(1.,(.50+.50*smoothstep(.05,.95,l))*(.70+.34*h)*(.86+.22*fan),red*(1.-.5*astray));C+=red*vec3(.20,.018,.040)*pow(rim,2.)*(.2+.8*seen);}
    if(tint.x>1.5&&tint.x<3.5){
        // These are the same scalloped velvet petals. Pearly ivory for the broad
        // keys, indigo velvet for the suspended narrow ranks.
        vec3 pearl=mix(vec3(.93,.694,.465),vec3(.83,.92,1.),id*.44+h*.49)*.46;
        vec3 indigo=mix(vec3(.004,.0007,.016),vec3(.019,.0044,.066),id);
        bool ebony=tint.x>2.5;
        vec3 dye=ebony?indigo:pearl;
        float raise=max(0.,tint.z-1.18);
        C=dye*(.231+(.468+.5*abs(l))*(.19+.81*seen))*(.69+.29*soft+.078*fan+.061*silk+.136*mid);
        C+=vec3(.91,.64,.31)*(.046*edge+.044*mid+.126*rim+.093*pow(spec,15.))*(ebony?.49:1.);
        C+=raise*vec3(.037,.496,1.12)*(.39+.5*edge+mid*.29);
    }
    if(tint.x>6.5){
        // 7: a petal which has lost its red on the water.  8: a blossom burnt in gold by a falling spark.
        float vn=.5+.5*sin(atan(st.x,1.2+st.y)*58.+id*9.);bool gilt=tint.x>7.5;
        vec3 fd=mix(vec3(.120,.070,.070),vec3(.305,.215,.200),h)*(.78+.24*vn+.22*soft);
        vec3 gd=mix(vec3(.42,.15,.030),vec3(1.25,.66,.19),smoothstep(.0,.95,h))*(.80+.22*vn);
        C=(gilt?gd:fd)*(.20+.80*max(l,0.)*(.25+.75*seen)+.24*turn+.45*trans);
        C+=(gilt?vec3(1.3,.80,.34)*(.34*pow(spec,16.)+.20*rim+.16*edge):vec3(.60,.52,.50)*(.05*pow(spec,14.)+.05*rim))*(.3+.7*seen);
        if(gilt)C+=vec3(.55,.22,.045)*.35;
        C*=tint.z;
    }else if(tint.x>4.5){
        float dry=clamp(tint.x-5.,0.,1.),vn=.5+.5*sin(atan(st.x,1.2+st.y)*46.);
        vec3 lf=mix(mix(vec3(.010,.060,.020),vec3(.060,.200,.050),h),mix(vec3(.030,.017,.010),vec3(.115,.066,.032),h),dry)*(.80+.25*vn+.2*soft);
        C=lf*(.18+.95*max(l,0.)*(.2+.8*seen)+.30*turn+.55*trans)+vec3(.55,.62,.45)*(.05*pow(spec,16.)+.045*rim)*(1.-.5*dry);
        C*=tint.z;
    }else if(tint.x>3.5){
        // Rose wood: warm bark, darker furrows along the grain.
        float g=n(vec2(st.x*46.+id*90.,st.y*5.+id*31.)),k=n(vec2(st.x*130.,st.y*17.)+id*53.);
        vec3 bark=mix(vec3(.050,.017,.007),vec3(.33,.135,.050),smoothstep(.18,.85,g))*(.72+.5*k);
        C=bark*(.16+.95*max(l,0.)*(.2+.8*seen)+.34*turn)+vec3(1.,.62,.33)*(.16*pow(spec,18.)+.11*rim)*occ;
        C*=tint.z;
    }
    if(tint.x<-.003){
        // The wing of a butterfly: blue which changes with the angle, dark veins, a dark hem with a few pale spots.
        float bar=pow(.5+.5*sin(veins*30.+id*9.),12.),hem=smoothstep(.80,.94,q)*smoothstep(.10,.45,h),face=abs(dot(N,V));
        vec3 wing=mix(vec3(.010,.085,.60),vec3(.10,.50,1.12),clamp(smoothstep(.1,.95,h)*.50+.55*pow(face,1.6),0.,1.));
        wing*=.40+.42*abs(l)*(.35+.65*seen)+.40*pow(through,3.);wing+=vec3(.10,.30,.62)*rim*.35;
        wing*=1.-.50*bar*(.25+.75*h);wing=mix(wing,vec3(.004,.014,.060),hem*.80);
        wing+=vec3(.45,.75,1.)*.55*hem*smoothstep(.66,.84,n(st*24.+id*60.));
        C=wing*tint.z*lightness*.66;
    }
    if(ordered>1.5){
        // Varnish over figured wood. The colour burns from amber-red to wine at the edge.
        float th=st.y,r=ordered>2.5?0.:clamp(st.x/sqrt(max(1.e-4,1.-th*th)),-1.,1.);
        float y=.5+.5*th,side2=abs(r),fig=n(vec2(y*160.+9.*sin(r*3.+y*7.),r*7.+3.))*.6+n(vec2(y*330.,r*13.))*.4;
        float burst=(1.-smoothstep(.25,1.,side2))*smoothstep(0.,.20,y)*smoothstep(1.,.80,y);
        if(ordered>2.5)burst=.22;
        vec3 wood=mix(vec3(.050,.0012,.0045),vec3(.50,.016,.020),burst);
        wood+=vec3(.34,.050,.014)*burst*burst*(.35+.65*fig);
        wood*=.72+.42*fig;
        float grain2=n(vec2(r*190.,y*9.));wood*=.93+.12*grain2;
        float diff=max(l,0.)*(.18+.82*seen);
        C=wood*(.20+.34*turn+1.35*diff);
        float gl=pow(spec,26.),sh=pow(spec,220.);
        C+=vec3(1.,.80,.66)*(.17*gl+.95*sh)*(.25+.75*seen);
        // Cool sky and a warm horizon lie in the lacquer.
        vec3 R=reflect(-V,N);float fr=.035+.60*pow(1.-clamp(dot(V,N),0.,1.),4.2);
        C+=fr*(mix(vec3(.05,.10,.34),vec3(.46,.07,.20),smoothstep(-.7,.8,R.x))*(.55+.7*smoothstep(-.1,.8,R.y))+vec3(1.,.55,.2)*exp(-abs(R.y+.02)*22.)*.7);
        if(ordered<2.5){float line=exp(-sq2((side2-.915)*70.));C=mix(C,C*.22,line*.85);}
        C*=tint.z;
        float grow=n(st*31.)*.55+n(st*9.+4.)*.45;
        float cut=mix(-.12,1.12,reveal);
        if(grow>cut)discard;
        C+=vec3(1.4,.22,.10)*exp(-(cut-grow)*26.)*step(reveal,.995);
    }
    if(refl!=0)C*=.91;
    if(any(isnan(C))||any(isinf(C)))C=vec3(0.);
    col=vec4(C,1.);
}
