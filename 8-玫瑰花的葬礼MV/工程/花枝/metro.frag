#version 430
in vec3 wP,N,rest;
in vec2 uv;
flat in vec4 model;
out vec4 col;
uniform vec3 eye;
uniform float clockM,pulseM,opacityM,foldM;
uniform int inverted;
float rnd(vec2 p){
    vec3 a=fract(p.xyx*vec3(.1031,.1030,.0973));
    a+=dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float sq(float x){return x*x;}
float pane(float x,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(x));}
vec3 accent(float f){
    if(f>.5)return vec3(.032,.77,.629);
    if(f>.05)return vec3(.98,.071,.257);
    return vec3(1.,.473,.137);
}
float wavefront(){
    float cycle=fract(.168*clockM+.0117*rest.z-.0082*abs(rest.x)-.006*rest.y);
    return pulseM*(.31+1.77*exp(-91.*sq(cycle-.47)));
}
vec3 flow(float lane,float z,float seed,float speed,float centre){
    float w=max(.008,fwidth(lane));
    float k=abs(lane-centre);
    float h= (z+speed*clockM)*.142+seed;
    float tick=floor(h);
    float id=rnd(vec2(tick,seed));
    float d=fract(h)-.46-.21*(id-.5);
    float lengthM=.027+.18*id;
    float streak=pane(d,lengthM,.022+min(.022,fwidth(h)));
    float tip=exp(-4600.*sq(d+sign(speed)*lengthM));
    float strip=pane(k,.046,.018+min(w,.088));
    float glint=exp(-16.*k)*exp(-8.*abs(d));
    vec3 fire=speed>0.?vec3(1.,.656,.299):vec3(1.,.123,.042);
    return fire*(.51+id)*((.91*streak+3.31*tip)*strip+.18*glint);
}
void main(){
    int mode=int(model.x+.5);
    float seed=model.y;
    vec3 tone=accent(model.z);
    vec3 n=normalize(N);
    vec3 e=eye-wP;
    float dist=length(e);
    vec3 v=e/max(.001,dist);
    if(dot(v,n)<0.)n=-n;
    float grazing=pow(1.-clamp(dot(v,n),0.,1.),3.);
    vec3 ref=reflect(-v,n);
    float axis=dot(ref,vec3(.565,.323,-.748));
    float sky=smoothstep(-.13,.77,ref.y);
    float wave=wavefront();
    vec3 cool=vec3(.0031,.0055,.0126);
    vec3 C=cool;
    float h=max(0.,rest.y);
    if(mode==0){
        // Room coordinates and mullions are attached to the folding facade.
        // Suites share switches while individual blinds and warm interiors vary.
        float invW=2.23+.85*fract(seed*7.135);
        float invH=1.68+.42*fract(seed*9.087);
        vec2 room=uv*vec2(invW,invH);
        vec2 id=floor(room);
        vec2 f=fract(room)-.5;
        vec2 blur=min(vec2(.36),max(vec2(.007),fwidth(room)*.49));
        vec2 key=id+vec2(917.6,212.4)*seed;
        float office=rnd(floor(id/vec2(4.,2.))+seed*123.);
        float individual=rnd(key);
        float floorID=rnd(vec2(id.y,seed*109.));
        float blind=rnd(key+17.);
        float apartment=fract(seed*112.41);
        float fx=pane(f.x,.382+.041*apartment,blur.x);
        float fy=pane(f.y,.282+.122*apartment,blur.y);
        float mask=fx*fy;
        float lit=smoothstep(.631,.711,.45*office+.40*individual+.15*floorID+.056*wave);
        float val=.17+1.15*pow(rnd(key.yx+39.),2.4);
        float glass=(.53+.47*sky)*(.5+.5*apartment);
        C=vec3(.0039,.0069,.0134)*(.52+.70*floorID);
        vec3 env=mix(vec3(.0011,.003,.008),vec3(.014,.032,.070),glass);
        float glimmer=pow(max(0.,axis),20.);
        env+=vec3(.023,.042,.069)*(grazing+glimmer);
        // Distorted reflections of opposing windows, with long warm slivers.
        vec2 opposite=vec2(5.9*ref.x+7.*ref.z+.36*rest.z,1.11*rest.y+3.3*ref.y);
        float mirrored=rnd(floor(opposite)+seed*121.7);
        env+=vec3(.150,.066,.026)*pow(mirrored,11.)*(.28+.85*grazing);
        C=mix(C,env,mask);
        vec3 light=mix(vec3(1.,.44,.154),vec3(1.,.773,.492),blind);
        if(individual<.31 || floorID>.928)light=vec3(.47,.664,.833);
        if(office>.928 && model.z>.08)light=mix(light,tone,.62);
        float shade=mix(.30,1.,1.-smoothstep(.37-.57*blind,.38-.57*blind,f.y));
        shade=mix(shade,1.,.61*smoothstep(.62,.90,individual));
        float divider=1.-.33*pane(f.x,.019,blur.x);
        float glow=mask*lit*val*shade*divider*(.48+.76*wave);
        C+=glow*light;
        // Warm entrance halls, mechanical transfer levels and brushed reveals.
        C+=vec3(.073,.034,.014)*fx*fy*(1.-smoothstep(1.,2.19,h));
        C+=vec3(.043,.063,.088)*grazing*pane(abs(f.x)-.436,.022,blur.x);
        C+=vec3(.066,.040,.015)*pane(f.y-.377,.023,blur.y)*step(.89,floorID);
        float band=fract(.55*h-.144*clockM-seed);
        C+=pulseM*mask*tone*.151*exp(-105.*sq(band-.5));
        C*=.75+.25*smoothstep(0.,.82,h/max(1.,model.w));
    }else if(mode==1 || mode==6){
        float key=.61+.27*sky+.13*sin(seed*12.17);
        C=vec3(.007,.010,.016)*key;
        C+=vec3(.058,.071,.090)*grazing*sky;
        C+=vec3(.014,.023,.04)*max(0.,n.y);
        if(mode==6) C+=tone*(.109+.117*wave)*(.59+.41*sky);
    }else if(mode==2){
        float chaser=fract(.11*h+.020*rest.z-.28*clockM+.46*seed);
        float bright=1.+wave+1.95*pulseM*exp(-87.*sq(chaser-.53));
        C=tone*model.w*bright*(.83+.13*cos(11.*seed));
    }else if(mode==4){
        float flash=pow(.50+.50*cos(clockM*4.39+seed*67.),12.);
        C=vec3(1.,.047,.019)*(.37+5.1*flash);
    }else if(mode==3 || mode==9){
        float side=sign(rest.x);
        float lane;
        if(mode==3){
            float index=model.z;
            float cx=index<.5?6.18:index<1.5?12.18:index<2.5?23.21:36.57;
            float width=index<.5?.92:.44;
            lane=(abs(rest.x)-cx-.12*sin(.26*rest.z+side))/width;
        }else{
            lane=(abs(rest.x)-5.)*2.-1.;
        }
        C=vec3(.004,.008,.012)+vec3(.014,.022,.040)*grazing;
        C+=vec3(.116,.059,.021)*(.51+.49*cos(.52*rest.z))*exp(-4.*abs(lane));
        float id=side*7.071+model.z*12.;
        vec3 traffic=flow(lane,rest.z,id,5.23*side,.365)
                    +flow(lane,rest.z,id+71.,-4.51*side,-.321);
        if(mode==9){
            float edges=pane(abs(lane)-.848,.012,.007);
            C+=vec3(.215,.119,.045)*edges*foldM;
            traffic*=.35;
        }
        C+=traffic*(1.+.66*wave);
    }else if(mode==7){
        C=vec3(1.,.489,.205)*(.71+.12*sin(.573*rest.z))*model.w*(1.+wave);
    }else{
        C=vec3(.006,.009,.016);
        float reflected=pow(max(0.,cos(.74*rest.z+.34*rest.x)),8.);
        C+=vec3(.047,.024,.011)*reflected;
    }
    float fog=1.-exp(-.0072*dist-.000134*dist*dist);
    vec3 mist=mix(vec3(.013,.020,.042),vec3(.026,.037,.072),sky);
    if(inverted!=0){
        C*=vec3(.52,.65,.82);
        mist*=vec3(.86,1.03,1.36);
    }
    C=mix(C,mist,min(.968,fog));
    col=vec4(C,opacityM);
}
