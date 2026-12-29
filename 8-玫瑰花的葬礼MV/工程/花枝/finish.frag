#version 430
in vec2 v;
out vec4 col;
uniform sampler2D tex;
uniform float weight,ex,fade,tm,cold,flash;
uniform vec2 dims;
vec3 grade(vec3 x){
    return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);
}
vec3 s(vec2 x,float l){return textureLod(tex,x,l).rgb*weight;}
float h(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yxz+33.33);
    return fract((p3.x+p3.y)*p3.z);
}
void main(){
    vec2 x=v*.5+.5;
    vec2 ca=v*dot(v,v)*.00029;
    vec3 c=vec3(s(x+ca,0.).r,s(x,0.).g,s(x-ca,.0).b);
    vec3 glow=vec3(0.);
    for(int j=1;j<8;j++){
        float lvl=float(j);
        vec2 e=exp2(lvl)*.54/dims;
        vec3 a=.25*(s(x+vec2(e.x,0.),lvl)+s(x-vec2(e.x,0.),lvl)+s(x+vec2(0.,e.y),lvl)+s(x-vec2(0.,e.y),lvl));
        glow+=max(vec3(0.),a-vec3(.066,.075,.085))*.042+a*.010;
    }
    c=mix(c,c*.93+glow*vec3(1.2,.93,1.08),.79);
    c+=flash*vec3(1.,.68,.39);
    c*=ex*(1.-.295*dot(v*vec2(.81,.66),v*vec2(.81,.66)));
    c=grade(c);
    float yy=dot(c,vec3(.235,.68,.085));
    c=mix(vec3(yy),c,.965);
    c*=mix(vec3(1.034,1.,.943),vec3(.947,.995,1.026),cold);
    c+=vec3(.0019,.00245,.0042)*(1.-smoothstep(.0,.15,yy));
    c=pow(max(c,0.),vec3(.455));
    float grain=h(gl_FragCoord.xy+fract(tm*.94)*152.)+h(gl_FragCoord.yx*.57+fract(tm*.74)*51.)-1.;
    c+=grain*.008*(1.-yy*.4);
    col=vec4(clamp(c,0.,1.)*fade,1.);
}
