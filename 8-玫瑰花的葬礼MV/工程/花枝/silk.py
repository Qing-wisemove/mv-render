"""Limbs of blue silk: smooth, without joints, dissolving at their edges.
s.silk holds (points m x 3, half widths m x 2, across m x 3, alpha m, light m)."""
import numpy as np, moderngl as mg
N=18
V='''#version 430
uniform mat4 vp;in vec3 p,n;in vec4 k;out vec3 P,Q;out vec4 K;void main(){P=p;Q=n;K=k;gl_Position=vp*vec4(p,1.);}'''
F='''#version 430
uniform vec3 eye,sun,key;in vec3 P,Q;in vec4 K;out vec4 col;
void main(){
    vec3 V=normalize(eye-P),n=normalize(Q);float f=dot(n,V);if(f<=0.)discard;
    // K: along the limb, round it, alpha, light
    float l=max(0.,dot(n,sun)),wrap=.5+.5*dot(n,sun);
    float vein=.5+.5*sin(K.y*37.699+1.6*sin(K.x*5.));
    vec3 deep=vec3(.006,.034,.170),lit=vec3(.085,.300,.860);
    vec3 c=mix(deep,lit,wrap*.62+.22*K.x);
    c*=.80+.30*vein*smoothstep(.05,.5,K.x);c=mix(c,c*vec3(1.25,1.15,1.05)+vec3(.02,.05,.10),smoothstep(.62,1.,K.x));
    c+=vec3(.20,.42,.95)*l*l*.34+key*pow(max(0.,dot(reflect(-sun,n),V)),9.)*.035;
    c+=vec3(.10,.30,.95)*pow(clamp(1.-f,0.,1.),2.)*.30;
    c*=K.w;
    float a=smoothstep(.0,.80,f);a*=.93+.07*vein;a*=1.-.35*smoothstep(.72,1.,K.x);
    col=vec4(c,a*K.z);
}'''
class Silk:
    def __init__(s,c):
        s.c=c;s.p=c.program(vertex_shader=V,fragment_shader=F);s.b=c.buffer(reserve=40*40000,dynamic=True);s.i=c.buffer(reserve=4*240000,dynamic=True)
        s.v=c.vertex_array(s.p,[(s.b,'3f 3f 4f','p','n','k')],s.i)
    def draw(s,vp,limbs,eye,sun,key):
        from camera import put
        th=np.arange(N+1)*2*np.pi/N;co,si=np.cos(th),np.sin(th);vs=[];ix=[];base=0
        for P,W,A,al,lu in sorted(limbs,key=lambda g:-float(((g[0].mean(0)-eye)**2).sum())):
            m=len(P);D=np.gradient(P,axis=0);D/=np.maximum(1e-9,np.linalg.norm(D,axis=1))[:,None]
            A=A-(A*D).sum(1)[:,None]*D;A/=np.maximum(1e-9,np.linalg.norm(A,axis=1))[:,None];B=np.cross(D,A)
            q=P[:,None]+W[:,None,0:1]*co[None,:,None]*A[:,None]+W[:,None,1:2]*si[None,:,None]*B[:,None]
            n=(co[None,:,None]/np.maximum(1e-5,W[:,None,0:1]))*A[:,None]+(si[None,:,None]/np.maximum(1e-5,W[:,None,1:2]))*B[:,None]
            n/=np.linalg.norm(n,axis=2,keepdims=True)
            slope=np.gradient(W.mean(1))/np.maximum(1e-6,np.linalg.norm(np.gradient(P,axis=0),axis=1));n=n-np.clip(slope,-3,3)[:,None,None]*D[:,None]
            k=np.stack(np.broadcast_arrays(np.linspace(0,1,m)[:,None],(th/(2*np.pi))[None],al[:,None],lu[:,None]),2)
            vs.append(np.concatenate([q,n,k],2).reshape(-1,10).astype('f4'))
            a=(np.arange(m-1)[:,None]*(N+1)+np.arange(N)[None]).ravel()+base
            ix.append(np.stack([a,a+1,a+N+2,a,a+N+2,a+N+1],1).ravel());base+=m*(N+1)
        if not vs:return
        vs=np.concatenate(vs);ix=np.concatenate(ix).astype('i4');s.b.write(vs.tobytes());s.i.write(ix.tobytes())
        put(s.p,vp=np.asarray(vp),eye=tuple(eye),sun=tuple(sun),key=tuple(key))
        s.c.enable(mg.BLEND|mg.DEPTH_TEST);s.c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA;s.v.render(mg.TRIANGLES,vertices=len(ix));s.c.disable(mg.BLEND)
