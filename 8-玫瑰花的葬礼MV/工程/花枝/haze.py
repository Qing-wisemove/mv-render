"""Soft blue light with no edge. s.fog holds rows of x y z radius light alpha."""
import numpy as np, moderngl as mg
V='''#version 430
uniform mat4 vp;uniform float flip;uniform vec3 rt,up,eye;in vec4 ps;in vec2 la;out vec2 uv;out vec2 q;
void main(){uv=vec2[6](vec2(-1,-1),vec2(1,-1),vec2(1,1),vec2(-1,-1),vec2(1,1),vec2(-1,1))[gl_VertexID];q=la;gl_Position=vp*vec4(ps.xyz*vec3(1.,flip,1.)+ps.w*(uv.x*rt+uv.y*up),1.);
// a lamp's glow is not cut off where it meets the water
if(la.x>1.5&&uv.y<0.){vec3 c=ps.xyz*vec3(1.,flip,1.),e=eye-c;float l=length(e);vec4 z=vp*vec4(c+e*min(.6,ps.w*2.6/l*(1.+l*.12)),1.);if(z.w>.01)gl_Position.z=z.z/z.w*gl_Position.w;}}'''
F='''#version 430
in vec2 uv;in vec2 q;out vec4 col;
void main(){float d=dot(uv,uv);if(d>1.)discard;float a=(exp(-d*3.4)-.0334)*1.035*q.y;
vec3 c=mix(vec3(.004,.020,.105),vec3(.070,.235,.70),min(q.x,1.));if(q.x>1.5){c=mix(vec3(.95,.20,.035),vec3(2.1,1.05,.42),exp(-d*9.));a=(.26*exp(-d*10.)+.30*exp(-d*3.2)-.0122)*q.y;}col=vec4(c,a);}'''
class Haze:
    def __init__(s,c):
        s.c=c;s.p=c.program(vertex_shader=V,fragment_shader=F);s.b=c.buffer(reserve=24*4000,dynamic=True)
        s.v=c.vertex_array(s.p,[(s.b,'4f 2f /i','ps','la')])
    def draw(s,vp,rt,up,rows,eye,flip=1.):
        from camera import put
        g=np.concatenate(rows).astype('f4');g=g[g[:,5]>.002]
        if flip<0:g=g[g[:,4]>1.5]
        if not len(g):return
        g=g[np.argsort(-((g[:,:3]-np.asarray(eye))**2).sum(1))][:4000]
        s.b.write(np.ascontiguousarray(g).tobytes());put(s.p,flip=float(flip),vp=np.asarray(vp),rt=tuple(rt),up=tuple(up),eye=tuple(eye))
        s.c.enable(mg.BLEND|mg.DEPTH_TEST);s.c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
        s.v.render(mg.TRIANGLES,vertices=6,instances=len(g));s.c.disable(mg.BLEND)
