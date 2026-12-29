"""Water thrown by an impact: ballistic droplets in ragged jets, a torn film, mist. No outlines, no glow.
q.sprays = [(centre, radius, launch speed, age in seconds, seed), ...]"""
import numpy as np, moderngl as mg
G=2.75      # the film's falls run slow; the water shares their gravity
_H='''#version 430
uniform mat4 vp;uniform vec3 eye,origin;uniform float R,P,age,seed;
const float G=2.75;
float h(float x){return fract(sin(mod(x+seed*17.31,4093.)*12.9898)*43758.5453);}
float jet(float a){return .30+.70*pow(.5+.5*sin(a*3.+seed)*sin(a*7.+2.1*seed+1.3)*.8+.25*sin(a*17.+seed*3.),1.6);}
'''
DROP_V=_H+'''out vec2 uv;flat out vec4 info;flat out vec2 ax;out float viewz;
void main(){
    int id=gl_InstanceID;float f=float(id);
    float a0=h(f*.37+1.),b=h(f*.73+11.),c=h(f*1.13+23.),d=h(f*1.71+37.),e=h(f*2.31+53.);
    float kind=h(f*3.17+71.);
    uv=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1))[gl_VertexID];
    vec3 p0,v;float t0,r=R*(.0009+.0024*b*b+.0165*pow(e,9.));
    if(kind<.80){
        // ligaments: neighbours share a jet and differ mostly in speed along it
        float j=floor(a0*41.),ja=6.2831853*(j+.8*h(j+300.))/41.;
        float a=ja+(b-.5)*.10+(d-.5)*(d-.5)*(d-.5)*1.1;
        float s=.22+.78*pow(c,.8),st=jet(ja)*(.62+.38*h(j+500.));
        t0=.015+.24*h(j+700.)*(.4+.6*d);
        vec2 q=vec2(cos(a),sin(a));p0=vec3(q.x,0.,q.y)*R*(.30+.42*sqrt(t0/.25));
        v=vec3(q.x,0.,q.y)*R*(.42+.95*h(j+900.))*(.55+.6*s)+vec3(0.,P*st*s,0.);
        v+=(vec3(h(f+5.),h(f+6.),h(f+7.))-.5)*P*.10;
    }else if(kind<.90){
        // the cavity closes and throws a thin column
        t0=.40+.18*d;float a=a0*6.2831853;p0=vec3(cos(a),0.,sin(a))*R*.05*b;
        v=vec3((b-.5)*.16*P,P*(.15+.72*c),(e-.5)*.16*P);
    }else{
        t0=.02+.30*d;float a=a0*6.2831853;p0=vec3(cos(a),0.,sin(a))*R*(.3+.6*b);
        v=vec3(cos(a)*R*.7,P*.42*c,sin(a)*R*.7);r*=.55;
    }
    float T=age-t0,k=.30+.0011*R/max(r,1e-5);
    float q=(1.-exp(-k*T))/k;
    vec3 pos=origin+p0+v*q-vec3(0.,G*(T-q)/k,0.);
    vec3 vel=v*exp(-k*T)-vec3(0.,G*q,0.);
    if(T<=0.||pos.y<.002){gl_Position=vec4(2.,2.,2.,1.);return;}
    vec3 V=normalize(eye-pos),L=vel*.021;L-=V*dot(V,L);float len=length(L);
    vec3 y=len>1e-5?L/len:normalize(cross(V,vec3(1.,0.,0.)));vec3 x=normalize(cross(y,V));
    float el=1.+len/r;
    float far=distance(eye,pos),px=.00055*far;float rr=max(r,px);
    info=vec4(min(1.,(r*r)/(rr*rr)*1.35)/sqrt(el)*1.25,r/rr,e,T);
    pos+=rr*(uv.x*x+uv.y*y*el);ax=vec2(0.);
    gl_Position=vp*vec4(pos,1.);viewz=gl_Position.w;
}'''
_FH='''#version 430
uniform sampler2D sceneCopy;uniform vec3 key,air;uniform float soft;out vec4 col;
vec3 bg(vec2 q,float l){return textureLod(sceneCopy,clamp(q,.002,.998),l).rgb;}
'''
DROP_F=_FH+'''in vec2 uv;flat in vec4 info;flat in vec2 ax;in float viewz;
void main(){
    float d=dot(uv,uv);if(d>1.)discard;
    vec2 sc=gl_FragCoord.xy/vec2(textureSize(sceneCopy,0));
    float n=sqrt(1.-d);
    // A drop shows the world behind it upside down, squeezed into its middle.
    vec3 in_=bg(sc-uv*vec2(.055,.10)*(.6+d),3.)*(.45+.65*n);
    vec3 up=bg(vec2(sc.x+uv.x*.10,min(.97,sc.y+.30)),5.);
    vec3 c=mix(in_,up,.30+.35*(1.-n))*(1.02+.75*n*n)+air*.12;
    float g=exp(-dot(uv-vec2(-.22,.42),uv-vec2(-.22,.42))*13.);
    c+=(key*.35+up*1.6)*g*(.05+.75*pow(info.z,7.))*info.y*info.y;
    float a=info.x*(1.-smoothstep(.55,1.,d))*(.42+.40*(1.-n)+.22*g);
    col=vec4(c,clamp(a,0.,.93));
}'''
FILM_V=_H+'''in vec2 st;out vec3 P0,N;out vec2 q;
vec3 at(vec2 s){
    float a=s.x*6.2831853,u=s.y,T=max(0.,age-.02);
    float top=P*jet(a)*.62*T-.5*G*T*T*1.15;float H=max(0.,top)*(.75+.25*sin(a*29.+seed));
    float r=R*(.30+.62*sqrt(min(1.,T/.5))+.34*u*u*min(1.,T*3.))+R*.018*sin(a*31.+u*5.)*u;
    a+=.05*sin(a*9.+u*3.);
    return origin+vec3(cos(a)*r,H*u*(1.10-.10*u),sin(a)*r);
}
void main(){
    P0=at(st);N=normalize(cross(at(st+vec2(0.,.01))-at(st-vec2(0.,.01)),at(st+vec2(.0015,0.))-at(st-vec2(.0015,0.)))+1e-6);q=st;
    gl_Position=vp*vec4(P0,1.);
}'''
FILM_F=_FH+'''uniform vec3 eye,sun;uniform float age,seed;uniform sampler2D noiseTex;in vec3 P0,N;in vec2 q;
float n(vec2 p){return texture(noiseTex,p/512.).r;}
float fb(vec2 p){return .5*n(p)+.27*n(p*2.1+7.)+.15*n(p*4.3+3.)+.08*n(p*8.7);}
void main(){
    vec2 w=vec2(q.x*150.+seed*9.,q.y*7.-age*9.);
    float m=fb(w*vec2(1.,.8)),m2=fb(w*2.3+20.);
    // the sheet tears from the lip downwards while it thins
    float hole=smoothstep(.0,.16,m+.30*m2-(.22+.40*q.y+.60*age));
    float a=hole*smoothstep(0.,.08,q.y)*(1.-smoothstep(.62,1.,q.y))*smoothstep(.66,.24,age);
    if(a<.004)discard;
    vec3 V=normalize(eye-P0),K=normalize(N+.75*vec3(m-.5,m2-.5,fb(w*1.7+40.)-.5)*2.);if(dot(K,V)<0.)K=-K;
    vec2 sc=gl_FragCoord.xy/vec2(textureSize(sceneCopy,0));
    float fr=.03+.75*pow(1.-dot(K,V),4.);vec3 r=reflect(-V,K);
    vec3 thr=bg(sc+K.xy*.05,1.5),mir=bg(vec2(sc.x+r.x*.22,clamp(.62+r.y*.35,.4,.97)),4.);
    vec3 c=thr*.94+mir*fr*1.5+key*pow(max(0.,dot(r,sun)),60.)*.8+air*.10;
    col=vec4(c,a*(.50+.5*fr));
}'''
MIST_V=_H+'''out vec2 uv;flat out float w;
void main(){
    float f=float(gl_InstanceID),a=h(f+1.)*6.2831853,b=h(f+40.),c=h(f+90.),d=h(f+140.);
    uv=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1))[gl_VertexID];
    float T=age-.05-.25*d,g=1.-exp(-2.2*max(T,0.));
    vec3 p=origin+vec3(cos(a),0.,sin(a))*R*(.25+.95*b*g+.35*b)+vec3(0.,P*P*.05*c*g+.03*R,0.);
    vec3 V=normalize(eye-p),x=normalize(cross(vec3(0,1,0),V)),y=cross(V,x);float s=R*(.16+.42*g*(.5+c));
    w=smoothstep(0.,.12,T)*exp(-1.5*max(T,0.));
    gl_Position=T<0.?vec4(2.,2.,2.,1.):vp*vec4(p+s*(uv.x*x+uv.y*y*.62),1.);
}'''
MIST_F=_FH+'''in vec2 uv;flat in float w;
void main(){
    float d=dot(uv,uv);if(d>1.)discard;vec2 sc=gl_FragCoord.xy/vec2(textureSize(sceneCopy,0));
    vec3 c=bg(vec2(sc.x,min(.96,sc.y+.25)),6.)*.75+air*.55+key*.018;
    col=vec4(c,(1.-d)*(1.-d)*w*.16);
}'''
class Spray:
    def __init__(s,c):
        s.c=c
        s.drop=c.program(vertex_shader=DROP_V,fragment_shader=DROP_F);s.film=c.program(vertex_shader=FILM_V,fragment_shader=FILM_F);s.mist=c.program(vertex_shader=MIST_V,fragment_shader=MIST_F)
        n,m=420,22;uv=np.array([(i/n,j/m) for j in range(m+1) for i in range(n+1)],'f4');I=[]
        for j in range(m):
            for i in range(n):
                a=j*(n+1)+i;I+=[a,a+1,a+n+2,a,a+n+2,a+n+1]
        s.vf=c.vertex_array(s.film,[(c.buffer(uv.tobytes()),'2f','st')],c.buffer(np.array(I,'i4').tobytes()))
        s.vd=c.vertex_array(s.drop,[]);s.vm=c.vertex_array(s.mist,[])
    def draw(s,vp,eye,q,sun):
        from camera import put
        air=np.asarray(q.horizon,float)*.8+np.asarray(q.sky,float)*.4
        s.c.enable(mg.BLEND|mg.DEPTH_TEST);s.c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
        for pos,R,P,age,seed in q.sprays:
            if age<=0 or age>2.6:continue
            for p,va,n in ((s.mist,s.vm,70),(s.film,s.vf,0),(s.drop,s.vd,int(min(24000,6500+22000*R)))):
                if va is s.vf and age>.66:continue
                put(p,vp=np.asarray(vp),eye=tuple(eye),origin=tuple(pos),R=float(R),P=float(P),age=float(age),seed=float(seed),sceneCopy=7,noiseTex=4,key=tuple(q.key),air=tuple(air),sun=tuple(sun))
                va.render(mg.TRIANGLES) if n==0 else va.render(mg.TRIANGLES,vertices=6,instances=n)
        s.c.disable(mg.BLEND)
