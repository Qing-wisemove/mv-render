#version 430
in vec2 uv;
flat in vec4 clr;
out vec4 col;
void main(){
    float a=length(uv);
    float b=clr.w>.5?(1.-abs(uv.x))*(1.-uv.y*uv.y):clr.w<-.5?smoothstep(.52,.85,a)*(1.-smoothstep(.85,1.,a))*(.48+.47*uv.y):1.-smoothstep(.23,1.,a);
    col=vec4(clr.xyz*b,0.);
}
