#version 430
in vec3 pos,normal0;
in vec2 facade;
in vec4 meta;
uniform mat4 vp;
uniform float foldM,flipM,gorge;
uniform int inverted;
out vec3 wP,N,rest;
out vec2 uv;
flat out vec4 model;
void main(){
    float s=sign(pos.x);
    float r=abs(pos.x)-5.;
    float h=pos.y;
    float a=1.385*clamp(foldM,0.,1.);
    float ca=cos(a),sa=sin(a);
    vec3 p=pos;
    vec3 n=normal0;
    if(inverted!=0){
        // The ceiling is reversed along the water as well as vertically.
        // A displaced axis keeps the two pairs of landmark crowns apart.
        float dr=.92*r-h*(.087+.132*sa);
        p.x=s*(5.+dr);
        p.y=32.+.21*r+6.3*sa-.627*h;
        p.z=-34.-pos.z;
        n=vec3(.627*n.x+s*.21*n.y,-.92*n.y-s*(.087+.132*sa)*n.x,-.56*n.z);
        if(meta.x==9.)p.x=s*5.;
    }else if(meta.x==9.){
        float turn=a*r;
        p.x=s*(5.+10.48*sin(turn));
        p.y=10.5-10.48*cos(turn);
        n=vec3(-s*sin(turn),cos(turn),0.);
    }else{
        // Roll around elevated banks. Below the hinge the banks move away
        // from the river. Above it the tips curl inward without crossing.
        float dr=r*ca-(h-10.50)*sa;
        float lift=r*sa+(h-10.50)*ca;
        float pressure=1.+.243*max(-dr,0.);
        p.x=s*(5.+dr/pressure);
        p.y=10.50+lift;
        n=vec3((n.x*ca-s*n.y*sa)*pressure*pressure,n.y*ca+s*n.x*sa,n.z);
    }
    if(inverted==0)p.y+=gorge*(.715*pos.y-6.81);
    p.y*=flipM;
    n.y*=flipM;
    wP=p;N=n;rest=pos;uv=facade;model=meta;
    gl_Position=vp*vec4(p,1.);
}
