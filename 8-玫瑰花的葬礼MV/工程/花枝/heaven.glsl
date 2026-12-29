// Night over the lake, written for 花枝. Cool on the left, rose on the right.
// Everything that shines has a source: the ring, the stars, the city.
uniform float chill,dawn,aurora;uniform vec3 aurA,aurB;
uniform vec4 mood,halo;      // one colour for the whole night of a section, and one for its ring
vec3 pal(float side,float u){
    side*=1.-.72*chill;
    vec3 zen=mix(vec3(.0012,.0040,.018),vec3(.0062,.0020,.0145),side);
    vec3 mid=mix(vec3(.0040,.018,.070),vec3(.042,.0058,.036),side);
    vec3 hor=mix(vec3(.020,.066,.185),vec3(.285,.056,.105),side);
    vec3 teal=mix(vec3(1.),vec3(.62,1.10,1.02),chill);zen*=teal;mid*=teal*mix(1.,.72,chill);hor*=teal*mix(1.,.78,chill);
    vec3 plum=mix(vec3(1.),vec3(.52,1.02,1.30),side*eclipse);zen*=plum;mid*=plum;hor*=plum;
    vec3 dz=mix(vec3(.030,.082,.200),vec3(.058,.080,.190),side),dm=mix(vec3(.105,.165,.300),vec3(.250,.165,.260),side),dh=mix(vec3(.300,.255,.340),vec3(.780,.360,.225),side);
    zen=mix(zen,dz,dawn);mid=mix(mid,dm,dawn);hor=mix(hor,dh,dawn);
    vec3 c=mix(mix(mid,zen,smoothstep(.06,.62,u)),hor,exp(-u*6.2));
    return mix(c,dot(c,vec3(.30,.45,.25))*mood.rgb,mood.a*(1.-dawn));
}
float fbs(vec2 p){float a=0.,k=.5;mat2 m=mat2(1.62,1.18,-1.18,1.62);for(int i=0;i<6;i++){a+=k*n(p*2.7);p=m*p+3.7;k*=.5;}return a;}
vec3 starsky(vec3 q){
    vec3 c=vec3(0.);
    float el=asin(clamp(q.y,-1.,1.)),az=atan(q.x,-q.z);
    for(int j=0;j<3;j++){
        float f=j==0?70.:(j==1?150.:290.);
        vec2 p=vec2(az*cos(el)*f+float(j)*37.,el*f),i=floor(p);
        float r=h(i+float(j)*19.);
        if(r<(j==0?.945:(j==1?.955:.93)))continue;
        vec2 o=.2+.6*vec2(h(i+7.3),h(i+31.7));
        float mag=pow(h(i+91.),j==0?7.:13.),d=length(p-i-o)/f;
        float tw=.72+.28*sin(t*(1.5+3.*h(i+3.))+40.*r);
        vec3 tint=mix(vec3(1.,.74,.52),vec3(.62,.80,1.),h(i+57.));
        c+=tint*(.022+3.0*mag)*tw*exp(-d*d/(j==0?1.1e-6:6.e-7));
    }
    // a faint river of unresolved stars with dust in it
    vec3 nr=normalize(vec3(.62,.50,.42));float b=dot(q,nr);
    vec2 g=vec2(dot(q,normalize(cross(nr,vec3(0,1,0))))*3.,b*5.);
    g+=.55*(vec2(fbs(q.xz*1.7+q.y*2.),fbs(q.zy*1.9+5.))-.5);float dust=fbs(g*1.3+4.),mw=exp(-b*b*13.)*smoothstep(.16,.98,fbs(g*.8)+.25*exp(-b*b*60.));
    c+=mix(vec3(.030,.055,.125),vec3(.105,.045,.095),smoothstep(-.6,.8,q.x))*mw*(.72-.62*smoothstep(.34,.92,dust));
    return max(c,0.);
}
vec4 clouds(vec3 q,float side,vec3 lightC,float power){
    float u=q.y;vec2 p=q.xz/(u+.16)*1.05+vec2(t*.010,-t*.004);
    vec2 w=vec2(fbs(p*.75+1.3),fbs(p*.75+9.1))-.5;
    vec2 s=p*vec2(.50,1.25)+1.15*w;
    float den=fbs(s);
    vec2 sp=sun.xz/(max(sun.y,.02)+.16)*1.05,dir=normalize(sp-p+1e-4);
    float a=smoothstep(.44,.86,den+.05*(fbs(s*3.1)-.5));a*=mix(1.,.34,smoothstep(.31,.20,length(q-sun))*step(.02,eclipse));
    if(a<.003)return vec4(0.);
    float occ=0.;
    for(int i=1;i<4;i++)occ+=max(0.,fbs(s+dir*vec2(.62,1.18)*.13*float(i))-.46);
    float lit=exp(-occ*7.5),near=exp(-2.3*length(q-sun)),edge=a*(1.-a)*4.;
    vec3 amb=pal(side,.10)*.42+pal(side,.5)*.6;
    vec3 c=amb*(.55+.75*lit)+lightC*power*(near*lit*.50+edge*near*near*.95);
    c+=pal(side,0.)*city*exp(-u*6.)*.55*(1.-lit*.4);
    return vec4(c,a*(.88-.30*lit)*smoothstep(.0,.09,u));
}
vec3 skyline(vec3 base,float az,float y,float side){
    vec3 fog=pal(side,.0);
    float glow=exp(-max(y,0.)*13.)*(.55+.45*exp(-pow(az-.42,2.)*3.));
    base+=fog*glow*.85*city;
    for(int L=0;L<4;L++){
        float l=float(L),den=mix(58.,27.,l/3.),x=az*den+l*13.7-eye.x*.010*den;
        float id=floor(x),r=h(vec2(id,l+71.)),r2=h(vec2(id,l+13.)),r3=h(vec2(id,l+37.));
        float mass=.26+1.05*exp(-pow(az-.42,2.)*7.)+.72*exp(-pow(az+.78,2.)*10.)+.30*exp(-pow(az-1.25,2.)*9.);
        float H=(.018+.150*pow(r,2.2)*mass+.026*mass)*(1.-.17*l);
        float f=abs(fract(x)-.5-(r2-.5)*.10),hw=mix(.30,.47,r3);
        // most towers step in towards the top, a few taper
        float yy=y/H;hw*=yy>.86&&r2>.35?.52:1.;hw*=yy>.68&&r3>.55?.78:1.;hw*=r2>.9?mix(1.,.45,clamp(yy,0.,1.)):1.;
        float px=.0009*den;float in_=smoothstep(hw+px,hw-px,f)*smoothstep(H+.0010,H-.0004,y);
        float haze=clamp(.78-.22*l,0.,1.)*(.55+.45*exp(-y*22.))+.25*exp(-y*60.);
        if(in_>.002){
            vec3 wall=mix(vec3(.0030,.0050,.012),fog*.55,haze*.62);
            float wx=(fract(x)-.5)/den,cols=mix(.0021,.0032,r2),rows=mix(.0026,.0040,r3);
            vec2 g=vec2(wx/cols,y/rows),gi=floor(g),gf=fract(g);
            float k=h(gi+vec2(id*7.,l*31.)),fl=h(vec2(gi.y,id+l*57.));
            float on=step(k,.20+.40*step(.72,fl)+.16*r)*smoothstep(h(gi*1.7+id)*.75,h(gi*1.7+id)*.75+.12,city*.95);
            float win=smoothstep(.10,.24,gf.x)*smoothstep(.92,.78,gf.x)*smoothstep(.16,.34,gf.y)*smoothstep(.90,.72,gf.y);
            vec3 warm=mix(vec3(1.,.50,.17),vec3(1.,.80,.54),h(gi+5.)),cool=vec3(.42,.72,1.);
            vec3 lamp=mix(warm,cool,step(.70,r3)*.85);
            float gain=(.17+2.2*pow(h(gi+vec2(id,77.)),6.))*(1.-.50*haze);
            wall+=lamp*on*win*gain;
            // a few lit crowns and one soft vertical line, diffused by the damp air
            float crown=step(.80,r2)*exp(-abs(y-H*.985)*900.);
            wall+=mix(vec3(.22,.55,1.3),vec3(1.25,.22,.50),step(.5,r3))*crown*.75*city*(1.-haze*.6);
            float strip=step(.93,r3)*exp(-abs(f-hw*.72)/den*4200.)*smoothstep(0.,H*.3,y);
            wall+=mix(vec3(.12,.42,1.1),vec3(1.1,.16,.42),step(.5,r2))*strip*.42*city*(1.-haze*.6);
            base=mix(base,wall,in_*smoothstep(0.,.42,city));
        }
        // mast lights breathe slowly
        float mast=step(.88,r)*exp(-(pow((fract(x)-.5)/den,2.)+pow(y-H-.004,2.))/1.6e-6);
        base+=vec3(1.5,.10,.05)*mast*(.35+.65*smoothstep(.1,.9,.5+.5*sin(t*1.9+r3*20.)))*city;
    }
    return base;
}
// Two lights in the sky, one blue and one red, which hang beside each other in folds and never quite mix.
vec3 polar(vec3 q){
    float y=q.y,az=atan(q.x,-q.z);vec3 c=vec3(0.);if(y<.0)return c;
    for(int i=0;i<4;i++){
        float l=float(i),w=t*(.020+.006*l),a=az*(1.15+.28*l)+l*1.9;
        float fold=fbs(vec2(a*1.1+w,l*3.7+t*.013))*1.5-.45,y0=.075+.085*l*.55+.13*fold+.035*sin(a*3.1-t*.17+l*2.);
        float h0=y-y0,ray=fbs(vec2(a*7.5+fold*3.+w*2.,l*5.+t*.05)),fine=fbs(vec2(a*26.+fold*8.,l*9.+t*.11));
        float hang=smoothstep(-.012,.012,h0)*exp(-max(h0,0.)*mix(9.5,3.0,ray));
        float seen=smoothstep(.30,.62,fbs(vec2(a*.75-w*.7,l*2.3+4.+t*.009)));
        float m=smoothstep(.36,.64,fbs(vec2(a*.55+l*1.7,t*.012+l))+.10*(l-1.5));
        vec3 low=mix(aurA,aurB,m),high=mix(mix(aurA,vec3(.16,.05,.66),.60),mix(aurB,vec3(.34,.02,.52),.50),m);
        c+=mix(low,high,smoothstep(.0,.26,h0))*hang*seen*(.30+1.05*ray*ray+.55*fine*ray)*(1.+.9*exp(-abs(h0)*70.));
    }
    return c*smoothstep(.0,.05,y)*smoothstep(1.02,.55,y);
}
vec3 heaven(vec3 d){
    vec3 q=normalize(d);float y=q.y,u=max(y,0.),az=atan(q.x,-q.z);
    float side=smoothstep(-.75,.85,q.x+.18*q.y);
    vec3 base=pal(side,u);
    vec4 none=vec4(0.);
    float I=.95*eclipse+moon,turn=atan(q.y-sun.y,q.x-sun.x);
    float hue=smoothstep(-.30,.30,(q.x-sun.x)*.97+(q.y-sun.y)*.22);
    vec3 lightC=mix(vec3(.16,.42,1.25),vec3(1.55,.60,.17),hue);
    lightC=mix(lightC,halo.rgb,halo.a);
    base+=starsky(q)*smoothstep(.03,.30,u)*clamp(galaxy,0.,1.)*(1.-smoothstep(0.,.55,dawn))*(1.-.9*eclipse*smoothstep(.275,.255,length(q-sun)));
    if(aurora>.001)base+=aurora*polar(q)*(1.-.94*eclipse*smoothstep(.275,.255,length(q-sun)));
    float ds=length(q-sun);
    if(eclipse>.001){
        float r=ds/.262,h0=abs(1.-r);vec2 rad=vec2(sin(turn),cos(turn));
        float fil=fbs(rad*3.1+vec2(t*.021,3.))*.6+fbs(rad*11.+t*.04)*.4;
        base=mix(base,base*.30+vec3(.0006,.0018,.006),eclipse*(1.-smoothstep(.985,1.012,r)));
        float out_=smoothstep(.97,1.03,r);
        base+=eclipse*lightC*(1.15*exp(-h0*95.)+.55*exp(-h0*24.)+out_*(.42*pow(fil,2.2)*exp(-h0*3.4)*2.2+.10*exp(-h0*1.5))+.05*exp(-h0*9.));
        base+=eclipse*vec3(1.,.96,.90)*exp(-h0*260.)*.9;
    }
    if(dawn>.001){lightC=mix(lightC,vec3(1.25,.74,.46),dawn);I=max(I,.85*dawn);base+=dawn*vec3(1.35,.86,.55)*(.26*exp(-ds*3.4)+.85*exp(-ds*13.)+5.*smoothstep(.30,.55,dawn)*(1.-smoothstep(.026,.030,ds)));}
    if(moon>.02&&eclipse<.5&&dawn<.5)base+=keyC*moon*(1.6*exp(-14.*ds)+.35*exp(-3.2*ds));
    vec4 c=clouds(q,side,lightC,I);
    if(y>0.)base=mix(base,c.rgb,c.a);
    // three ranges, each paler and further, with mist lying between them
    for(int i=0;i<3;i++){
        float l=float(i),a=az*(2.1+1.5*l)+l*7.3-eye.x*.004*(l+1.);
        float m=1.-abs(2.*fbs(vec2(a*1.25,l*5.+2.))-1.);float fine=fbs(vec2(a*7.,l*3.+8.));
        float H=(.018+.088*pow(m,2.2)*(1.-.24*l)+.010*fine)*(1.-.10*l);
        float in_=smoothstep(H+.0016,H-.0010,y);
        float mist=exp(-max(y,0.)*(26.+16.*l));
        vec3 rock=pal(side,.12)*(.50-.14*l)*(.72+.5*fine);
        rock=mix(rock,pal(side,0.)*(.62-.12*l),.80*mist);
        base=mix(base,rock,in_);
    }
    if(city>.004)base=skyline(base,az,y,side);
    // villages along the shore: small lamps, gathered, not a string of beads
    if(abs(y)<.03){
        for(int j=0;j<2;j++){
            float f=j==0?150.:260.;vec2 p=vec2((az-eye.x*.012)*f+float(j)*17.,(y-.0025)*f*1.0),i=vec2(floor(p.x),0.);
            float k=h(i+float(j)*91.+3.),grp=smoothstep(.40,.62,n(vec2(az*21.+float(j)*4.,9.)));
            if(k<.62*grp){
                vec2 o=vec2(.25+.5*h(i+21.),.12+.7*h(i+45.)*h(i+46.));float e=length((p-i-o)*vec2(1.,1.));
                float s=.075+.10*h(i+66.)*envFocus;
                base+=mix(vec3(1.,.47,.15),vec3(.62,.80,1.),step(.80,h(i+9.)))*(.16+1.5*pow(h(i+12.),4.))*(exp(-e*e/(s*s))+.10*exp(-e*5.))*night;
            }
        }
    }
    base+=pal(side,0.)*exp(-abs(y-.004)*70.)*.42;
    return base;
}
