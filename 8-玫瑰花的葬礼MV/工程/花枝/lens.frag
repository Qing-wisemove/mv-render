#version 430
in vec2 v;
out vec4 col;
uniform sampler2D raw,dep;
uniform vec2 resolution;
uniform float focus,fstop,seed,droplight,dropwarm;
uniform vec4 drop0;
uniform vec3 murk,murkC;
float zbuf(vec2 x){
    return .0100005/(1.00005-textureLod(dep,x,.0).r);
}
vec3 bokeh(vec2 x,float z){
    float scale=fstop*resolution.y;
    float coc=min(.051*resolution.y,scale*abs(1.-focus/z));
    vec3 ori=textureLod(raw,x,0.).rgb;
    if(coc<.66)return ori;
    vec3 sum=ori;float w=1.;
    float angle=seed+fract(dot(x*resolution,vec2(.06711056,.00583715)))*2.;
    vec2 d=vec2(cos(angle),sin(angle));
    float rad=sqrt(.5);
    const mat2 turn=mat2(-.7373689,.67549,-.67549,-.7373689);
    float csz=clamp(coc*.142,.35,4.);
    float level=max(.0,log2(csz));
    for(int i=0;i<28;i++){
        float r=sqrt((float(i)+.55)/28.);
        d=turn*d;
        vec2 p=x+d*(coc*r)/resolution;
        float zi=zbuf(p);
        float b=scale*abs(1.-focus/zi);
        float k=zi>z*1.18?.84:mix(.016,1.,smoothstep(-.72,.7,b-r*coc));
        vec3 c=textureLod(raw,p,level).rgb;
        k*=1.+.19*min(5.,max(c.x,max(c.z,c.y)));
        sum+=c*k;w+=k;
    }
    return mix(ori,sum/w,smoothstep(.05,1.35,coc));
}
vec3 sphere(vec3 C,vec2 x,vec4 D){
    if(D.z<.00001)return C;
    vec2 aspect=vec2(1.77777778,1.);
    vec2 q=(x-D.xy)*aspect/D.z;
    q.y/=D.w;
    float l=length(q);
    if(l>1.18)return C;
    float nz=sqrt(max(.0,1.-l*l));
    vec3 N=vec3(q,nz);
    vec3 d=refract(vec3(0.,0.,-1.),N,.7501875);
    vec2 lens=D.xy+d.xy*(.21+.48*D.z)/max(.25,-d.z)/aspect;
    vec3 behind=textureLod(raw,lens,1.2).rgb;
    // the drop still holds the house as it was: lamps lit, everything in flower
    float lw=dot(behind,vec3(.3,.5,.4));behind=mix(behind,vec3(1.5,.52,.17)*lw*2.3+vec3(.62,.05,.045)*smoothstep(.03,.30,lw)*(1.-smoothstep(.5,1.2,lw))+vec3(.055,.014,.008),dropwarm);
    vec3 spec=textureLod(raw,D.xy+.24*reflect(vec3(0.,0.,-1.),N).xy/aspect,1.5).rgb;
    float f=.041+.94*pow(max(0.,1.-nz),3.);
    vec3 c=mix(behind*vec3(.8,.94,1.2),spec,f);
    c+=vec3(.16,.26,.38)*pow(max(0.,1.-nz),2.6)*.22;c*=1.-.45*pow(max(0.,1.-nz),1.5);
    vec3 lig=normalize(vec3(-.39,.58,.8));
    c+=vec3(1.,.87,.74)*pow(max(0.,dot(N,lig)),174.)*5.;
    c+=vec3(.45,.75,1.)*pow(max(0.,dot(N,normalize(vec3(.42,-.78,.54)))),26.)*.54;
    c+=vec3(.25,.51,.73)*(.012+.10*pow(max(0.,1.-nz),7.));
    // In the close-up a tiny reflected petal is caught on the rear surface.
    if(droplight>.0){
        vec2 r=mat2(.84,-.54,.54,.84)*(q+vec2(.02,.03))*(1.+.34*l*l);
        float a=atan(r.x,r.y);
        float petal=.363+.103*r.y+.064*cos(2.*a)-.098*exp(-17.*a*a)+.029*sin(5.*a+.3);
        float ink=1.-smoothstep(petal-.04,petal+.046,length(r));
        vec3 ruby=mix(vec3(.23,.001,.011),vec3(1.,.047,.061),.51+.54*r.y+.18*sin(9.*r.y+4.*r.x));
        ruby+=vec3(1.,.27,.08)*smoothstep(.19,.38,length(r))*.39;
        c=mix(c,ruby,droplight*ink*.97);
        c+=droplight*vec3(1.,.067,.022)*.11*exp(-l*l*5.);
    }
    float aa=.001/D.z;
    return mix(C,c,1.-smoothstep(1.-aa,1.+aa,l));
}
void main(){
    vec2 x=v*.5+.5;
    float z=zbuf(x);
    vec3 c=bokeh(x,z);
    c=mix(c,murkC,murk.z*smoothstep(murk.x,murk.y,z)*step(z,600.));      // what is not the subject sinks into the dark
    c=sphere(c,x,drop0);
    col=vec4(c,1.);
}
