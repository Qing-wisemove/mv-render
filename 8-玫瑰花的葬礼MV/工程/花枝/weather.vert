#version 430
uniform mat4 vp;
uniform float t,rain,dust,below,focus,tf,glitter;
uniform float shield,ceiling,invert;
uniform vec3 rt,up,fw,center;
out vec2 uv;
flat out vec4 clr;
float h(float x){return fract(sin(mod(x,2517.)*17.413)*4517.0361);}
void main(){
    int i=gl_InstanceID;float f=float(i);
    float a=h(f+3.21),b=h(f+21.13),c=h(f+107.7);
    float d=h(f+180.3),e=h(f+230.59);
    bool wet=i<1700;
    uv=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1))[gl_VertexID];
    float k=wet?rain:dust;
    if(k<.01||d>k){gl_Position=vec4(-2.,-2.,0.,1.);return;}
    float z=focus*mix(.15,2.9,c);
    vec2 v=vec2(a,b);
    if(wet)v+=vec2(.019,-.55)*(t-invert)*(1.+e*.56);
    else v+=vec2(.008*t+.032*sin(.54*t+b*41.),(.023+.028*e)*t+.026*cos(t*.6+a*55.));
    vec2 xy=(fract(v)*2.-1.)*vec2(1.85,1.14);
    vec3 p=center+(fw+tf*(xy.x*rt+xy.y*up))*z;
    float rad=mix(.00034,.00122,pow(e,3.));
    if(!wet)rad=(.00061+(.0019+.004*below)*pow(e,11.))*(1.+.85*abs(1.-focus/z));
    p+=(rt*rad*uv.x+(wet?(up-.08*rt)*(.029+.042*a):up*rad)*uv.y)*z*tf;
    gl_Position=vp*vec4(p,1.);
    vec3 C=mix(vec3(.28,.59,.94),vec3(1.,.58,.18),smoothstep(.39,.98,e));
    float blink=.48+.52*sin(t*3.+b*37.);
    C*=.06+.48*pow(e,6.)*blink+.28*glitter;
    if(wet){
        float shade=1.-shield*(1.-smoothstep(ceiling-.14,ceiling,p.y))*(1.-smoothstep(.48,1.08,abs(xy.x)));
        C=mix(vec3(.074,.125,.167),vec3(.48,.58,.76),smoothstep(.72,.996,e))*(.48+e*.77)*shade;
    }
    if(below>.5)C=vec3(.074,.32,.44)*(.65+.55*e);
    clr=vec4(C,wet?1.:(below>.5?-1.:0.));
}
