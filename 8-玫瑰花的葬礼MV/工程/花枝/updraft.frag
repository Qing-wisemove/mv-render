#version 430
in vec2 uv;flat in vec4 dye;out vec4 col;
void main(){
    float r=length(uv);
    if(r>=1.)discard;
    float edge=smoothstep(.31,1.,r)*(1.-smoothstep(.73,1.,r));
    float p=length(uv-vec2(-.31,.53));
    float q=length(uv-vec2(.23,-.38));
    col=vec4(dye.rgb*dye.a*(.51*edge+1.83*exp(-19.*p*p)+.32*exp(-5.*q*q)),0.);
}
