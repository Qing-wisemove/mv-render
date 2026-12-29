#version 430
in vec2 v;
out vec4 col;
uniform vec3 eye,fw,rt,up,sun,keyC,horizon,zenith;
uniform float tf,t,city,below,night,rain,moon,floorOn,envFocus;
uniform sampler2D mirrorMap,noiseTex;
uniform int reflected;
uniform float eclipse,galaxy,mirage;       // mirage: the lake keeps what is no longer above it
uniform vec4 rings[6];
#define pi 3.14159265
float h(vec2 s){return fract(52.982*fract(dot(s,vec2(.06711056,.00583715)))+sin(s.x*.2+s.y)*2.723);}
float n(vec2 s){return textureLod(noiseTex,s/512.,0.).r;}
float fb(vec2 s){
    mat2 m=mat2(1.66,1.32,-1.32,1.66);
    float a=n(s)*.51;s=m*s;
    a+=.25*n(s);s=m*s;
    a+=.14*n(s);s=m*s;
    a+=.07*n(s);s=m*s;
    return a+.03*n(s);
}
float sq(float a){return a*a;}
vec3 dots(vec2 q,float f,float levels,float r,float dens){
    q.x*=f;q.y*=f;
    vec2 i=floor(q);
    vec3 color=vec3(0);
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){
        vec2 c=i+vec2(x,y);
        float b=h(c+5.7);
        if(c.y<0.||c.y>levels||b>dens*(.72+.44*sin(c.x*.28)))continue;
        vec2 d=q-c-.14-.72*vec2(h(c+178.),h(c+42.));
        float l=length(d);
        float k=h(c+33.39),m=h(c-17.);
        float rad=r*(.48+1.35*m);
        float fall=(1.-smoothstep(.6*rad,rad+.05,l))*(.54+.53*smoothstep(.48*rad,rad,l))+.13*exp(-5.*l);
        color+=mix(vec3(1.,.46,.135),vec3(.35,.75,1.),step(.72,k))*(.14+2.7*pow(m,5.))*fall*min(1.,.09/(r*r));
    }
    return color;
}
// LAND
// HEAVEN
vec3 sky(vec3 d,bool mirrored){
    if((night>.5||dawn>.001)&&(vista<.001||dawn>.001)){vec3 k=heaven(d);if(floorOn<.5&&d.y<0.)k=mix(k,zenith*.26,smoothstep(0.,.11,-normalize(d).y));return k;}
    vec3 q=normalize(d);
    float hgt=q.y;
    float x=atan(q.x,-q.z);
    float u=max(.001,hgt);
    float ds=length(q-sun);
    float shadow=exp(-3.9*ds);
    float sunpath=exp(-abs(q.y-sun.y)*8.);
    float haze=exp(-u*6.8);
    vec3 base=mix(zenith,horizon,haze*.91+.065);
    float breeze=.049*t;
    vec2 p=(q.xz/(u+.17)+vec2(.026*t,0.))*2.29;
    float wisps=fb(p*vec2(1.15,1.42)+vec2(breeze,0.)+d.xy*.83);
    float soft=fb(p*.95+vec2(.0,-1.));
    float cl=smoothstep(.39,.78,.65*soft+.35*wisps);
    base*=1.-cl*.68;
    base+=keyC*(.12+.58*shadow)*cl*(1.-cl)*(.44+wisps);
    base+=keyC*moon*(.9*exp(-7.4*ds)+.17*exp(-2.8*ds)+.1*sunpath*shadow);
    float disc=1.-smoothstep(.023,.0255,ds);
    base+=keyC*moon*(disc*(5.4-2.*cl)+2.1*exp(-43.*ds));
    if(galaxy>.001){
        vec2 st=d.xy/(abs(d.z)+.46);
        vec2 k=st*3.1;
        k.y+=.36*sin(k.x*2.+t*.09)-.22*k.x+.14;
        float m=fb(k*vec2(.95,3.)+vec2(.022*t,0.));
        float of=fb(1.3*k+vec2(3.1,m)*2.1);
        float veil=exp(-abs(k.y+.5*(of-.47))*1.8)*(.28+.72*of);
        vec3 neb=mix(vec3(.032,.245,.67),vec3(.74,.105,.235),smoothstep(-1.,1.,k.x+m-.53));
        base+=galaxy*neb*veil*(.19+pow(m,3.)*2.76)*smoothstep(.08,.59,m+of-.55)*(galaxy>1.01?.52:1.);
        for(int j=0;j<2;j++){
            vec2 p0=st*(j==0?91.:237.);
            vec2 cell=floor(p0);
            float lum=h(cell);
            if(lum>.916){
                vec2 r=fract(p0)-.17-.66*vec2(h(cell+1.81),h(cell+17.));
                float rad=(j==0?.041:.092)*(.58+.42*h(cell-62.));
                float spec=exp(-dot(r,r)/sq(rad));
                base+=galaxy*mix(vec3(.36,.74,1.),vec3(1.,.62,.36),h(cell-3.13))*spec*pow(lum,37.)*1.68;
            }
        }
    }
    if(eclipse>.001){
        float r=ds/.262;
        float turn=atan(q.y-sun.y,q.x-sun.x);
        vec2 radial=vec2(sin(turn),cos(turn));
        float flare=fb(radial*24.+t*.193)*.67+fb(radial*6.+t*.12)*.33;
        float h0=abs(1.-r);
        float arc=pow(.5+.5*cos(turn-.43-t*.086),7.);
        vec3 hazeC=mix(vec3(.071,.235,.90),vec3(1.8,.41,.066),smoothstep(-.8,.68,cos(turn-.23)));
        vec3 fr=vec3(.003,.021,.058)*(.14+.89*fb(q.xy*21.+vec2(.062*t,0.)));
        base=mix(base,fr,eclipse*(1.-smoothstep(.995,1.015,r)));
        base+=eclipse*hazeC*(1.32*exp(-46.*h0)+exp(-h0*7.5)*.48+.39*pow(flare,2.)*exp(-h0*(2.1+13.*(1.-flare)))+
                exp(-h0*1.6)*.059+4.*exp(-h0*92.)*arc);
    }
    if(vista>.001)return mix(base,lagoon(q,base),vista);
    // Successive headlands, small lights strung along the opposite bank.
    if(galaxy>1.01)return base;
    float farH=.018+.075*fb(vec2(x*7.1,3.45))+.018*n(vec2(x*42.,8.3));
    float nextH=.009+.056*fb(vec2(x*10.+52.,23.35));
    vec3 edge=mix(horizon*.29,zenith,.3)+keyC*.11*shadow*moon;
    vec3 cloudcol=base;
    base=mix(base,edge*1.8,.84*(1.-smoothstep(farH-.002,farH+.002,hgt)));
    base=mix(base,edge,.96*(1.-smoothstep(nextH-.0015,nextH+.0015,hgt)));
    base+=horizon*exp(-abs(hgt-.012)*55.)*.42;
    if(city>.01){
        for(int i=0;i<3;i++){
            float scale=30.-float(i)*6.;
            float a=x*scale+float(i)*10.-eye.x*.011*scale;
            float b=floor(a),w=h(vec2(b,i+73)),ht=(.04+.29*pow(w,2.1))*(1.-float(i)*.21);
            float rid=h(vec2(b,i+11.));
            float roof=ht-.015*step(.31,abs(fract(a)-.5))*step(.57,rid);
            float y=hgt+.036;
            if(y<roof && fract(a)>.05){
                vec3 tower=mix(edge*.36,horizon*.43,float(3-i)*.31)*(.55+.45*rid);
                vec2 qr=vec2(a*8.,(y-ht)*176.);
                float row=h(floor(qr)+float(i)*154.);
                float floorLamp=h(vec2(floor(qr.y),b+float(i)*209.));
                float window=step(.71,row)*smoothstep(.48,.23,abs(fract(qr.x)-.5))*smoothstep(.42,.23,abs(fract(qr.y)-.5));
                tower+=mix(vec3(.064,.135,.25),vec3(.62,.31,.097),smoothstep(.37,.75,rid))*window*(.12+.49*row)*(.2+.74*floorLamp);
                tower+=mix(vec3(.10,.42,1.25),mix(vec3(1.35,.10,.55),vec3(1.4,.62,.16),step(.7,rid)),step(.42,rid))*(1.0*exp(-abs(fract(a)-.08-.8*step(.5,rid))*90.)*step(.62,w)*smoothstep(0.,ht,y)+.55*exp(-abs(y-ht+.004)*700.)*step(.45,w));
                tower*=1.+.9*window;
                tower+=vec3(.005,.011,.018)*pow(abs(fract(a)-.56)*1.78,6.);
                tower+=vec3(2.,.08,.015)*exp(-length(vec2(fract(a)-.5,(y-ht)*scale))*38.)*step(.82,w);
                base=mix(base,tower,city);
            }
        }
    }
    // Warm points remain legible in defocus, even in a long lens.
    if(abs(hgt)<.1){
        float hide=night*.45+.08;
        base+=hide*dots(vec2(x-eye.x*.014,hgt+.003),104.,2.,.19+.12*envFocus,.36);
        base+=hide*.43*dots(vec2(x-eye.x*.016+.63,hgt-.006),212.,3.,.16+.16*envFocus,.32);
    }
    if(floorOn<.5&&hgt<0.)base=mix(base,zenith*.26,smoothstep(0.,.11,-hgt));
    return base;
}
vec2 wave(vec2 p,float tm) {
    vec2 g=vec2(0);
    for(int i=0;i<7;i++){
        float a=2.39*float(i);
        vec2 d=vec2(cos(a),sin(a));
        float k=3.2*exp2(float(i)*.82);
        g+=d*cos(dot(p,d)*k-tm*sqrt(3.4*k)+3.*n(p*1.37+d))*(.32-.027*float(i));
    }
    g+=.15*(vec2(n(p*80.),n(p*70.+vec2(3.,5.)))-.5);
    return g;
}
vec2 ripple(vec2 p){
    vec2 dn=vec2(0);
    for(int j=0;j<6;j++){
        vec4 d=rings[j];
        if(d.w==0.||d.z<0.)continue;
        vec2 dp=p-d.xy;
        float l=length(dp)+.001;
        float x=l-d.z*.95;
        // dispersive packet: long waves lead, short ones trail, uneven round the circle
        float ang=atan(dp.y,dp.x),front=l/(d.z*.62+.05);
        float un=.55+.45*n(vec2(ang*7.+d.x*31.,d.y*17.)*3.)+.25*sin(ang*5.+d.x*9.);
        float ph=.62*.62*0.+3.4*d.z*d.z/(l+.06);
        float env2=smoothstep(1.5,.75,front)*smoothstep(.10,.45,front)*exp(-1.05*d.z)/(.55+1.6*l);
        dn+=dp/l*d.w*un*.95*sin(ph*2.6+1.7*n(p*9.))*env2*smoothstep(.0,.10,d.z);
    }
    return dn;
}
vec3 deep(vec3 d) {
    // Under the lake. The night (or the morning) is seen through a trembling window overhead; the rest is dark, clear water.
    float up=d.y,dep=clamp(-eye.y/9.,0.,1.);
    vec3 cold=mix(vec3(.0012,.0060,.0145),vec3(.0055,.0400,.0660),smoothstep(-.75,.75,up));
    cold=mix(cold,cold*vec3(2.2,1.75,1.45)+vec3(.012,.016,.018),dawn);
    vec3 C=cold*(1.15-.55*dep);
    if(up>.02){
        vec2 p=eye.xz+d.xz/up*max(.12,-eye.y);float far=length(d.xz/up);
        vec2 g=vec2(fb(p*.62+vec2(t*.11,-t*.07))-fb(p*.62+vec2(.35,0.)+vec2(t*.11,-t*.07)),fb(p*.62+vec2(-t*.05,t*.09)+9.)-fb(p*.62+vec2(-t*.05,t*.09)+vec2(9.,9.35)));
        vec3 r=normalize(vec3(d.x*1.33+g.x*1.1,max(.03,sqrt(max(0.,1.-1.77*dot(d.xz,d.xz)))),d.z*1.33+g.y*1.1));
        float win=smoothstep(.60,.76,up+.35*g.x);
        vec3 above=heaven(r);
        float glint=smoothstep(.20,.62,abs(g.x)+abs(g.y))*exp(-far*.35);
        vec3 sheen=mix(vec3(.030,.120,.185),vec3(.42,.36,.33),dawn)*(.55+2.2*glint)*exp(-far*.16);
        float veil=exp(-dep*1.05);C=mix(C+sheen*veil*smoothstep(.04,.40,up)*.55,(above*1.25+sheen*.55)*veil,win);
    }
    // light falls in soft columns which lean with the source
    vec3 L=normalize(vec3(sun.x*.4,1.,sun.z*.25));vec3 a=normalize(cross(L,vec3(0.,0.,1.))),b2=cross(L,a);
    vec2 q=vec2(dot(d,a),dot(d,b2));float off=length(q);q/=max(off,1e-3);      // shafts fan out from the light overhead
    float ray=.62*fb(q*4.3+vec2(t*.050,-t*.037))+.38*fb(q*11.+vec2(-t*.060,t*.045)+5.);
    ray=smoothstep(.44,.72,ray)*smoothstep(.10,.55,off)*smoothstep(-.75,.75,up);ray*=ray*1.5;
    C+=mix(vec3(.018,.070,.110),vec3(.20,.17,.14),dawn)*ray*(1.-.62*dep);
    return C;
}
void main(){
    vec3 d0=fw+tf*(v.x*1.77777778*rt+v.y*up);
    vec3 d=normalize(d0);
    gl_FragDepth=.999996;
    if(below>.5){col=vec4(deep(d),1.);return;}
    if(reflected==1){col=vec4(sky(vec3(d.x,-d.y,d.z),true),1.);return;}
    if(floorOn<.5 || d.y>=-.0002 || eye.y<0.){
        col=vec4(sky(d,false),1.);return;
    }
    float dist=eye.y/-d.y;
    vec3 world=eye+d*dist;vec2 p=world.xz;
    vec2 w=wave(p,t);vec2 ring=ripple(p);
    vec2 fine=vec2(n(p*41.+t*2.1),n(p*37.-t*1.8+9.))-.5;
    vec2 persp=(w*(.0135+.013*rain)+.0055*fine+.052*ring)/(1.+dist*.05);
    vec2 offset=vec2(dot(persp,rt.xz),dot(persp,fw.xz))*.58;
    vec2 at=clamp(v*.5+.5+offset*min(1.,-d.y*40.),.002,.998);
    vec3 refl=textureLod(mirrorMap,at,clamp((.64+rain*.83+.74*length(w)+.37*log2(1.+dist*.28))*(1.-.62*mirage),0.,3.1)).rgb;
    // a night lake smears lights towards the viewer
    vec3 sm=refl;float ws=1.;float rough=(.010+.55*length(persp))*(1.-.45*abs(d.y));
    for(int k=1;k<5;k++){
        float f=float(k),j=n(gl_FragCoord.xy*.73+f*31.+fract(t*7.)*97.)-.5;
        vec2 o=vec2(j*.004,rough*(f+j)*.95);float g=exp(-f*f*.13);
        sm+=g*(textureLod(mirrorMap,clamp(at+o,.002,.998),1.2+.35*f).rgb+textureLod(mirrorMap,clamp(at-o,.002,.998),1.2+.35*f).rgb);ws+=2.*g;
    }
    refl=mix(refl,sm/ws,.72-.40*mirage);
    float slope=clamp(dot(normalize(vec3(-persp.x*9.,1.,-persp.y*9.)),-d),0.,1.);
    float fres=.10+.86*pow(1.-slope,2.6);fres=mix(fres,max(fres,.90),mirage);
    vec3 norm=normalize(vec3(persp.x*2.,1.,persp.y*2.));
    vec3 water=zenith*.38+horizon*.042+vec3(.0011,.0033,.0053);
    water=mix(water,vec3(.030,.060,.092),dawn);
    vec3 cc=mix(water,refl*vec3(.88,.947,1.),fres);
    if(vista>.01&&dawn<.001){
        vec3 shallows=mix(vec3(.011,.214,.259),vec3(.002,.016,.046),max(squall,latitude));
        vec2 s0=p*1.21+vec2(t*.16,.0);
        float fx=pow(max(0.,1.-abs(fb(s0)-fb(s0*1.26+t*.03))),13.);
        vec3 ocean=shallows*(.64+.29*fx+.14*length(w))+refl*vec3(.29,.33,.33);
        cc=mix(cc,mix(ocean,refl,.23+.68*pow(1.-abs(d.y),2.)),vista);
    }
    float br=max(dot(reflect(d,norm),sun),0.);
    cc+=keyC*moon*(.38*pow(br,82.)+3.8*pow(br,1000.))*(.32+.8*length(w));
    cc+=mix(vec3(.35,.61,.78),keyC,.32)*(.004*length(w)+.020*length(ring));
    float haze=smoothstep(5.,80.,dist);
    cc+=horizon*.14*haze;
    float z=dist*dot(d,fw);
    gl_FragDepth=min(.999995,1.00005-.0100005/max(z,.01));
    col=vec4(cc,1.);
}
