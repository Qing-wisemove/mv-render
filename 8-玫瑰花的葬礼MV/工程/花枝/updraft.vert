#version 430
uniform mat4 vp;
uniform vec3 rt,up,eye;
uniform float age;
out vec2 uv;
flat out vec4 dye;
float f(float x){return fract(sin(x*37.71+2.03)*33897.651);}
void main(){
    float id=float(gl_InstanceID);
    float a=f(id+1.1),b=f(id+2.7),c=f(id+7.3),r=f(id+4.1),h=f(id+3.8);
    float th=6.283*a;
    float R=.58+3.54*sqrt(b);
    float t=age;
    float k=smoothstep(5.95,8.24,t-.35*b);
    float fall=max(0.,4.4-t);
    float lift=max(0.,t-6.2-.32*b);
    float val=4.36*c+.10+.23*min(fall*fall,29.)+max(0.,.12-t*.0)*lift*lift;
    float y=mod(val,4.80);
    float rise=(t-6.12-.58*b);
    if(h>.29) y=.03+max(.0,rise)*(.52+2.12*c)+.036*rise*rise;
    th+=k*.34;
    vec3 P=vec3(cos(th)*R,y,sin(th)*R-.16);
    float radius=(.004+.024*pow(r,6.))*(1.+.44*k);
    uv=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1))[gl_VertexID];
    float vis=smoothstep(.006,.14,y)*(1.-smoothstep(4.12,4.80,y))*smoothstep(.62,1.34,length(P-eye));
    vis*=smoothstep(.17,1.85,t)*(1.-smoothstep(10.25,14.,t));
    if(h>.29)vis*=smoothstep(.0,.61,rise);
    float stretch=1.+max(0.,fall*.38+min(1.,lift))*(1.42-r);
    gl_Position=vp*vec4(P+radius*(rt*uv.x+up*uv.y*stretch),1.);
    dye=vec4(mix(vec3(.21,.53,1.),vec3(1.,.49,.27),smoothstep(.58,.67,c)),vis);
}
