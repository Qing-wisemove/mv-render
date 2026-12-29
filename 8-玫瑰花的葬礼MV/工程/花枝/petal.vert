#version 430
in vec2 param;
in vec4 ps;
in vec4 spin;
in vec4 seed;
out vec2 st;
out vec3 world,N0;
flat out vec4 tint;
flat out float ordered;
flat out float shell_;      // a flower whose outside is seen: light reaches the backs of its petals
uniform mat4 vp;
uniform int refl,shadow;
uniform float time;
vec3 pt(vec2 xy){
    float a=xy.x,r=xy.y;
    float f=sin(a),g=cos(a);
    // The lip is much wider than the attachment. A tiny notch divides its rounded lobes.
    float x=g*r*(.90+.27*f);
    float y=f*r*(1.01+.10*f)-.122*exp(-30.*g*g)*pow(max(f,.0),8.)*r;
    float scallop=.033*sin(a*6.+seed.x*65.25)+.018*sin(a*13.+seed.x*22.);
    x+=x*scallop*r*r;
    y+=y*scallop*r*r;
    float z=seed.z*(.39*x*x+.14*y*y-.21*r*r*r*r*r*smoothstep(-.18,.9,y));
    z+=.049*r*r*sin(a*5.+seed.x*70.)+.055*y*sin(x*4.+seed.x*38.)+(seed.x-.5)*x*y*.40;
    return vec3(x*(.91+seed.x*.18),y,z);
}
// A garden rose. About thirty broad petals follow one golden-angle spiral.
// Shell coordinate e grows monotonically with petal index at every azimuth, and
// the profile angle psi grows with e at every distance from the base, so two
// petals never change order. The high centre stays rolled, the guards reflex.
out float deep;
flat out float astray;
flat out float reveal;
const float VW[49]=float[49](0.0000,0.0179,0.0424,0.0743,0.1091,0.1422,0.1719,0.1968,0.2186,0.2373,0.2531,0.2646,0.2724,0.2765,0.2766,0.2725,0.2641,0.2529,0.2392,0.2221,0.2020,0.1810,0.1658,0.1572,0.1552,0.1572,0.1638,0.1742,0.1865,0.1967,0.2044,0.2102,0.2154,0.2188,0.2187,0.2145,0.2076,0.1981,0.1858,0.1697,0.1514,0.1316,0.1114,0.0901,0.0680,0.0458,0.0260,0.0109,0.0000);
float vwidth(float th){
    float x=clamp(th/3.14159265,0.,1.)*48.;int i=int(min(47.,floor(x)));float f=x-float(i);
    float a=VW[max(0,i-1)],b=VW[i],c=VW[i+1],d=VW[min(48,i+2)];
    return max(0.,.5*(2.*b+(c-a)*f+(2.*a-5.*b+4.*c-d)*f*f+(3.*b-a-3.*c+d)*f*f*f));
}
vec3 corollaPt(vec2 xy){
    int code=int(-seed.z+.5);
    int id=code&63;
    if(id==63)return vec3(xy*.05,.01);
    if(id==60||id==59){
        // One plate of the violin, x and z about the centre line, y along the neck.
        float Y=clamp(xy.y,-.99999,.99999),th=acos(-Y),r=clamp(xy.x/sqrt(1.-Y*Y),-1.,1.);
        float w=vwidth(th),z=.062*(1.-r*r)*(1.-.35*r*r)*pow(sin(th),.55)-.006*smoothstep(.80,.95,abs(r))+.007*smoothstep(.95,1.,abs(r));
        z+=.052;
        return vec3(r*(w+.006),.5+.5*Y,id==60?z:-z);
    }
    if(id==58){
        float a=atan(xy.x,-xy.y),w=vwidth(abs(a));
        return vec3(sign(a)*w,.5-.5*cos(a),mix(-.056,.056,length(xy)));
    }
    if(id==57){
        // One long petal wrapped round a finger bone. y runs along the bone, the bone itself is the axis.
        int b=(code>>6)&63;float tp=.2*float(b&7),A=.45+.25*float(b>>3),rho=float(code>>12)/1024.;
        float y=clamp(xy.y,-.9999,.9999),v=.5+.5*y,e=clamp(xy.x/sqrt(1.-y*y),-1.,1.);
        bool tipp=(b&7)==0;
        float o=clamp((v-.58)/.42,0.,1.);
        float a=e*A*mix(.62,1.,smoothstep(0.,.30,v))*(tipp?1.:sqrt(max(0.,1.-o*o*o)));
        float R=rho*(tipp?(1.-.20*v)*sqrt(max(0.,1.-pow(v,6.))):mix(1.,tp,v)*(1.-.075*sin(3.14159*v)));
        R*=1.+.05*e*e*e*e+(tipp?0.:.10*smoothstep(.80,1.,v))+.014*sin(4.*e+6.283*seed.x)*v;
        R*=1.-.030*exp(-e*e*60.)*smoothstep(.1,.5,v);
        return vec3(R*sin(a),y,R*cos(a));
    }
    if(id==61){
        float w=float((code>>6)&63)/63.,rho=float(code>>12)/1024.,y=xy.y;
        float x=xy.x*w*(1.-.42*smoothstep(-.1,1.,y))*(1.+.05*sin(5.*y+6.283*seed.x));
        float z=.11*(1.-y*y)-.05*y*y*y+.018*sin(3.*y+6.283*seed.x);
        if(rho>.0005){float a=x/rho;return vec3(rho*sin(a),y,rho*cos(a)-rho);}
        return vec3(x,y,z-.55*x*x/max(w,.05)+.03*exp(-abs(x)*26.));
    }
    float N=float((code>>6)&63);
    float hole=float(code>>12)/2048.;
    float o=seed.w>1.?1.:clamp((seed.w-(seed.w>.595?.21:0.)-.39)/.16,0.,1.);
    float q=float(id)/(N-1.),ph=6.2831853*seed.x;
    // Disc to broad-shouldered petal outline.
    float l=length(xy);
    vec2 c=xy/max(l,1.e-5);
    float m=pow(pow(abs(c.x),2.9)+pow(abs(c.y),2.9),-1./2.9);
    vec2 g=xy*m;
    float d=g.x,v=.5+.5*g.y;
    float W=mix(2.25,1.10,smoothstep(0.,.42,q));
    float a=d*W*mix(.66,1.,v);
    float e=max(0.,(float(id)+mix(.86,.52,q)*a/2.39996)/(N-1.));
    float K=mix(.9,2.35,o);
    float phi=mix(.07,mix(.25,.90,o),(exp(K*e)-1.)/(exp(K)-1.));
    float top=smoothstep(.55,1.,v);
    float len=mix(.83,1.,smoothstep(0.,.7,q))*(.965+.07*seed.x);
    float lip=1.+top*(.045*exp(-d*d*38.)+.012*sin(4.6*d+ph)+.007*sin(9.3*d-1.7*ph));
    float rho=v*len*lip;
    float s=sin(min(phi,1.5707));
    float belly=min(0.,1.27689*rho-1.);
    float psi=phi+s*((2.2+2.0*o)*1.95653*rho*belly*belly+.86*o*min(1.,e*e)*smoothstep(.70,1.08,rho));
    psi-=.045*(1.-min(1.,e*3.))*smoothstep(.45,.85,rho);
    float roll=smoothstep(.76,1.,v);
    psi+=o*q*sqrt(q)*(.17*roll*roll+.075*d*d*d*d*top);
    psi+=.018*q*top*sin(5.1*d+ph);
    float r=hole+(1.-hole)*rho*sin(psi);
    return vec3(r*cos(a),r*sin(a),rho*cos(psi));
}
void main(){
    float th=spin.x,ph=spin.y,roll=spin.z;
    vec3 a=vec3(cos(th),0.,-sin(th));
    vec3 b=vec3(-sin(ph)*sin(th),cos(ph),-sin(ph)*cos(th));
    vec3 ex=a*cos(roll)+b*sin(roll);
    vec3 ey=b*cos(roll)-a*sin(roll);
    mat3 M=mat3(ex,ey,cross(a,b));
    st=vec2(cos(param.x),sin(param.x))*param.y;
    deep=1.;astray=0.;reveal=1.;
    if(seed.z<0.){
        deep=float(int(-seed.z+.5)&63)/max(1.,float((int(-seed.z+.5)>>6)&63)-1.);
        if((int(-seed.z+.5)&63)==61)deep=1.;if((int(-seed.z+.5)&63)==57)deep=1.;
        if(seed.w>=2.)astray=clamp(seed.w-2.,0.,1.);
        vec3 pos=corollaPt(st);
        world=ps.xyz+ps.w*(M*pos);
        vec2 dx=vec2(.003,0.);
        vec3 du=corollaPt(st+dx)-corollaPt(st-dx);
        vec3 dv=corollaPt(st+dx.yx)-corollaPt(st-dx.yx);
        vec3 nn=cross(dv,du);N0=M*(nn/max(length(nn),1.e-12)+vec3(0.,0.,1.e-5));
    }else{
        vec3 pos=pt(param);
        world=ps.xyz+ps.w*(M*pos);
        vec3 du=pt(param+vec2(.01,.0))-pt(param-vec2(.01,.0));
        vec3 dv=pt(param+vec2(.0,.01))-pt(param-vec2(.0,.01));
        N0=M*normalize(cross(dv,du));
    }
    ordered=seed.z<0.?1.:0.;
    if(seed.z<0.){int kind=int(-seed.z+.5)&63;if(kind>=58&&kind<=60){ordered=kind==58?3.:2.;reveal=clamp(seed.w-3.,0.,1.);}}
    shell_=(seed.z<0.&&seed.w>.595&&seed.w<1.)?1.:0.;
    tint=vec4(spin.w,seed.x,seed.y,seed.w>1.?.30:seed.w-.21*shell_);
    if(refl!=0){world.y=-world.y;N0.y=-N0.y;}
    gl_Position=vp*vec4(world,1.);
}
