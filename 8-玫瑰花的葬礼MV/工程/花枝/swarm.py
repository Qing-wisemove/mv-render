"""Petals by the hundred thousand. Every row is an ordinary petal; the graphics card replaces it by a cloud of small ones,
so that whatever can be built of petals (a hand, a rose, a wave) can also be built at the size of a mountain."""
import numpy as np, moderngl as mg
HEAD='''struct Row{vec4 a,b,c;};
layout(std430,binding=6) readonly buffer Rows{Row rows[];};
vec4 ps,spin,seed;
uniform int kids,first;
uniform vec4 brood;     // size of a small petal, spread, thickness, flutter
uniform vec4 habit;     // lie along the parent 0..1, full size of a parent, clear space before the lens, volume shading
uniform vec4 gust;      // seconds since the wind came, its speed, how long the shape takes to go, swirl
uniform vec3 eye,sun,wind;
'''
KID='''
uint hs(uint x){x^=x>>16;x*=0x7feb352dU;x^=x>>15;x*=0x846ca68bU;x^=x>>16;return x;}
float rnd(uint a,uint b){return float(hs(a*747796405U+hs(b*2891336453U+17U))&0xffffffU)/16777216.;}
float astrayKid=0.;
void hatch(){
    int i=gl_InstanceID/kids;uint k=uint(gl_InstanceID-i*kids),id=uint(i+first*7919);
    Row r=rows[first+i];ps=r.a;spin=r.b;seed=r.c;
    float a=rnd(id,k*8U),b=rnd(id,k*8U+1U),c=rnd(id,k*8U+2U),d=rnd(id,k*8U+3U),e=rnd(id,k*8U+4U),f=rnd(id,k*8U+5U),g=rnd(id,k*8U+6U);
    float th=spin.x,ph=spin.y,ro=spin.z;
    vec3 A=vec3(cos(th),0.,-sin(th)),B=vec3(-sin(ph)*sin(th),cos(ph),-sin(ph)*cos(th));
    vec3 X=A*cos(ro)+B*sin(ro),Y=B*cos(ro)-A*sin(ro);mat3 M=mat3(X,Y,cross(A,B));
    float rr=sqrt(a),an=6.2831853*b;vec2 disc=vec2(cos(an),sin(an))*rr;
    vec3 off,nn=M[2];int code=int(-seed.z+.5)&63;
    if(seed.z<0.&&code<58){
        vec3 p=corollaPt(disc),du=corollaPt(disc*.99+vec2(.01,0.))-corollaPt(disc*.99-vec2(.01,0.)),dv=corollaPt(disc*.99+vec2(0.,.01))-corollaPt(disc*.99-vec2(0.,.01));
        vec3 q=cross(dv,du);q/=max(length(q),1e-9);nn=M*q;off=M*(p+q*brood.z*(c-.5));
    }else off=M*vec3(disc,brood.z*(c+d-1.));
    vec3 j=vec3(sin(time*(.7+a)+6.28*c+ps.x*.7),sin(time*(.9+b)+6.28*d),sin(time*(.8+c)+6.28*e+ps.z*.6));
    vec3 P=ps.xyz+ps.w*brood.y*off+brood.w*j;
    if(gust.x>0.){
        float key=.35*f+.65*clamp(.5-.5*dot(off,wind)/1.1,0.,1.),q=max(0.,gust.x-gust.z*key),run=gust.y*(q*.35+.55*q*q)*(.65+.7*g);
        P+=wind*run+gust.w*min(1.,q)*(vec3(sin(1.9*q+9.*a),sin(1.5*q+9.*b)*.8,cos(1.7*q+9.*c))*(.35+.5*q));P.y=max(P.y,.04+.05*c);
    }
    float big=brood.x*(.55+1.0*d*d+.25*e)*smoothstep(0.,1.,ps.w/habit.y)*smoothstep(habit.z*.35,habit.z,distance(eye,P));
    vec3 w=normalize(vec3(e*2.-1.,f*2.-1.,g*2.-1.)+1e-3);
    w=normalize(mix(w+.5*j,nn*(dot(nn,eye-P)<0.?-1.:1.)+.55*w,habit.x));
    float face=dot(normalize(off+1e-5),sun);
    float sh=mix(1.,mix(.22,1.12,smoothstep(-1.,1.,face)),habit.w)*(.72+.5*g);
    ps=vec4(P,big);
    spin=vec4(atan(w.x,w.z)+time*(.5*g-.25)*(1.-habit.x),asin(clamp(w.y,-1.,1.)),6.2831853*f+time*(c-.5)*(1.-habit.x),spin.w);
    seed=vec4(fract(seed.x+c*.45),seed.y*sh,.62,min(seed.w,.30));
}
'''
class Swarm:
    def __init__(s,c,txt,mesh):
        v=txt('petal.vert');a='in vec4 ps;\nin vec4 spin;\nin vec4 seed;\n'
        assert a in v and v.count('void main(){')==1
        v=v.replace(a,HEAD).replace('void main(){',KID+'void main(){\n    hatch();')
        s.look=c.program(vertex_shader=v,fragment_shader=txt('petal.frag'))
        s.dry=c.program(vertex_shader=v,fragment_shader='#version 430\nvoid main(){}')
        s.rows=c.buffer(reserve=48*48000,dynamic=True)
        vbo,ibo=mesh(c,12,2);s.va=[c.vertex_array(p,[(vbo,'2f','param')],ibo) for p in (s.dry,s.look)]
        s.jobs=[]
    def load(s,clouds):
        s.jobs=[];n=0;R=[]
        for q in clouds:
            r=np.asarray(q['rows'],'f4');r=r[r[:,3]>1e-5]
            if not len(r):continue
            s.jobs.append((n,len(r),int(q.get('kids',40)),(q.get('size',.05),q.get('spread',1.),q.get('thick',.5),q.get('flutter',.02)),(q.get('lie',.3),q.get('full',.05),q.get('near',1.2),q.get('volume',1.)),q.get('gust',(0.,0.,1.,0.)),q.get('wind',(1.,0.,0.)),bool(q.get('under'))))
            R.append(r);n+=len(r)
        assert n<=48000,n
        if R:s.rows.write(np.ascontiguousarray(np.concatenate(R)).tobytes())
    def draw(s,put,shadow,**u):
        if not s.jobs:return
        p=s.dry if shadow else s.look;s.rows.bind_to_storage_buffer(6);put(p,**u)
        for first,n,kids,brood,habit,gust,wind,under in s.jobs:
            if under and (shadow or not u.get('refl')):continue
            put(p,first=first,kids=kids,brood=brood,habit=habit,gust=gust,wind=wind);s.va[0 if shadow else 1].render(mg.TRIANGLES,instances=n*kids)
