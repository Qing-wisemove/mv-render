"""A flooded rose house. Brass mullions, ribs and geometric tracery are actual geometry."""
import numpy as np
from math import pi,cos,sin,sqrt,tau
from functools import lru_cache
VERT="""#version 430
in vec3 pos,normal0;
in float category;
out vec3 Q,N;
flat out float cat;
uniform float reflectY;
uniform mat4 vp;
void main(){Q=pos;N=normal0;cat=category;gl_Position=vp*vec4(pos*vec3(1,reflectY,1),1.);}
"""
FRAG="""#version 430
in vec3 Q,N;
flat in float cat;
out vec4 col;
uniform vec3 eye;
uniform float clockM,reflectY,returning;
float h(vec2 p){vec3 a=fract(p.xyx*vec3(.103,.113,.121));a+=dot(a,a.yxz+31.12);return fract((a.x+a.y)*a.z);}
float map0(vec2 p){vec2 u=fract(p);u=u*u*(3.-2.*u);vec2 j=floor(p);
return mix(mix(h(j),h(j+vec2(1,0)),u.x),mix(h(j+vec2(0,1)),h(j+1.),u.x),u.y);}
float edge(float r,float a,float w){return 1.-smoothstep(w,w+max(fwidth(r),.0021),abs(r-a));}
vec3 glass(vec2 uv){
   float l=length(uv);
   float a=atan(uv.y,uv.x)+3.14159265;
   float k=6./3.14159265;
   float turn=fract(a*k)-.5;
   vec2 p=l*vec2(cos(turn/k),sin(turn/k));
   float d1=length((p-vec2(.593,.0))*vec2(.56,1.16));
   float d2=length((p-vec2(.61,.0))*vec2(.75,1.43));
   float d3=length(p-vec2(.872,.0));
   float d4=length(p-vec2(.297,.0));
   float d5=length(p-vec2(.103,.0));
   float pane=step(.153,d1)+step(.182,d2)+step(.066,d3)+step(.057,d4);
   vec2 xy=uv*18.+2.*vec2(map0(uv*31.),map0(uv*23.+6.));
   float m=map0(xy)*.6+.4*map0(uv*79.);
   float broad=mod(floor(a*k),3.);
   vec3 c=mix(vec3(.039,.114,.57),vec3(.014,.62,.87),m*.69+.14*broad);
   if(mod(pane,2.)<.5)c=mix(vec3(.29,.029,.118),vec3(1.,.207,.133),m);
   if(d3<.05||d4<.051||d5<.049||l<.067||abs(d1-.154)<.011||abs(l-.978)<.014)c=vec3(1.69,.83,.19);
   if(l<.208)c+=vec3(.73,.28,.052);
   float stone=max(max(edge(d1,.154,.003),edge(d2,.182,.004)),max(edge(d3,.065,.005),edge(d4,.057,.004)));
   stone=max(stone,max(edge(l,.193,.006),edge(l,.807,.005)));
   float line=edge(min(turn+.5,.5-turn)*l,0.,.003);
   float cut=length(fract(uv*9.+map0(uv*1.61))-.5);
   float diamond=abs(dot(abs(fract(uv*13.1)-.5),vec2(1.))-.5);
   c*=.66+.28*m+.09*sin(uv.x*31.+uv.y*11.);
   c*=mix(1.,.43,1.-smoothstep(.012,.032,diamond));
   c=mix(c,vec3(.048,.026,.019),max(stone,line));
   c*=.44+.63*exp(-1.91*l);
   return c;
}
void main(){
    vec3 e=eye*vec3(1,reflectY,1);
    vec3 V=normalize(e-Q);
    vec3 v=normalize(N); if(dot(V,v)<0.)v=-v;
    vec3 L=normalize(vec3(.07,3.83,-8.)-Q);
    float l=length(e-Q);
    float q=map0(Q.xy*22.+Q.z*4.);
    float sky=.5+.5*v.y;
    vec3 c;
    if(cat>3.5) {
       vec2 coord=cat>4.5?vec2(mod(Q.z+8.,3.)-1.5,Q.y-2.1)*vec2(.8,.46):(Q.xy-vec2(0.,3.48))/3.14;
       c=glass(coord)*vec3(1.,.76,.79)*(cat>4.5?.23:.93);
       c+=vec3(.32,.13,.062)*exp(-dot(coord,coord)*4.);
    }else{
       float wall=dot(v,L);
       float rim=pow(1.-max(0.,dot(v,V)),3.);
       float lm=clamp(.76*wall+.21*sky+.22,.0,1.);
       vec3 C=cat>2.5?vec3(.81,.387,.131):cat>1.5?vec3(.23,.066,.032):vec3(.035,.055,.093);
       vec3 bounce=mix(vec3(.08,.27,.47),vec3(.47,.085,.04),smoothstep(-.4,.7,sin(2.17*Q.z+3.*Q.x-.86*Q.y)));
       vec3 B=normalize(vec3(sin(Q.z*2.1),-.3,-.52));
       float gleam=pow(max(.0,dot(v,normalize(V+L))),23.);
       float f=pow(max(.0,dot(v,normalize(V+B))),28.);
       float m=map0(Q.xy*3.41+Q.z);
       c=C*(.36+.68*m+.18*q)*(lm*vec3(.50,.35,.28)+vec3(.034,.063,.122));
       c+=(cat>2.5?1.:.17)*(gleam*vec3(1.66,.87,.31)+f*bounce*1.2+rim*vec3(.081,.134,.24));
       c+=bounce*(.25+.73*sky)*(.1+.071*m)*(.5+.5*cos(Q.z*3.24-Q.y*1.41+sin(Q.x*3.+clockM*.51)));
    }
    vec3 mist=mix(vec3(.028,.044,.089),vec3(.146,.074,.065),.54+.35*cos(Q.x*.74));
    float glow=exp(-.14*length(Q-vec3(0.,1.62,-6.)));
    c=mix(c,mist,clamp(.044*l,.0,.51))+.054*glow*vec3(.5,.28,.087);
    c=mix(c,c.bgr,returning*.54);
    col=vec4(c,1.);
}
"""
def norm(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-10)
@lru_cache(None)
def geometry():
    out=[]
    def sheet(P,N,material):
        A=np.concatenate([P,N,np.ones((*P.shape[:2],1))*material],2)
        out.append(np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[1:,1:],A[:-1,1:],A[:-1,:-1]],2).reshape(-1,7))
    def tube(path,r,m=3,n=7,normal=(0.,0.,1.)):
        path=np.asarray(path,'f')
        f=norm(np.gradient(path,axis=0));u=norm(np.cross(f,normal));v=np.cross(f,u)
        a=np.arange(n+1)[None,:,None]*tau/n
        no=u[:,None]*np.cos(a)+v[:,None]*np.sin(a)
        sheet(path[:,None]+r*no,no,m)
    def column(c,r,h,m=1,n=24):
        a=tau*np.arange(n+1)/n
        N=np.stack([np.sin(a),a*0,np.cos(a)],1)
        offs=np.array([0,h])[:,None,None]*np.array([0,1,0])
        sheet(np.asarray(c)+r*N[None]+offs,np.repeat(N[None],2,0),m)
    def rect(a,b,c,d,m):
        p=np.array([[a,b],[c,d]],float)
        n=norm(np.cross(p[0,1]-p[0,0],p[1,0]-p[0,0]))
        sheet(p,0*p+n,m)
    cx,cy,cz=0.,3.48,-8.1
    rect((-6,0,-8.45),(6,0,-8.45),(-6,9,-8.45),(6,9,-8.45),1.)
    t=np.linspace(.0,tau,193)
    p=np.stack([np.cos(t),np.sin(t),t*0],1)
    P=np.array([.001*p,3.14*p])+[cx,cy,cz-.02]
    sheet(P,0*P+[0,0,1],4.)
    for a,r,m in [(3.49,.227,1),(3.311,.049,3),(3.17,.091,1),(3.126,.024,3),(.22,.028,3),(.589,.052,1),(.643,.012,3),(2.87,.036,3),(2.46,.03,2),(3.597,.028,3)]:
        tube(p*a+[cx,cy,cz+.04],r,m)
    for j in range(12):
        a=j*tau/12.;X=np.array([cos(a),sin(a),0.]);Y=np.array([-sin(a),cos(a),0.])
        c=np.array([0.,cy,cz+.074])
        tube([c+.63*X,c+3.17*X],.034,1)
        tube([c+.63*X+[0,0,.035],c+3.17*X+[0,0,.035]],.009,3)
        a+=pi/12;X=np.array([cos(a),sin(a),0.]);Y=np.array([-sin(a),cos(a),0.])
        tube(c+X*1.84+1.06*np.cos(t[:,None])*X+.416*np.sin(t[:,None])*Y,.023,1,7)
        for c1,r in [(2.73,.194),(.899,.152),(.42,.104)]:
            tube(c+c1*X+p[::4]*r,.018,3,6)
    for z in (-6.64,-3.64,-.64,2.36,5.36,8.36):
        for d in (-1,1):
            x=3.61*d
            column((x,0,z),.272,4.2)
            for j in range(12):
                a=tau*j/12.
                column((x+cos(a)*.286,.0,z+sin(a)*.286),.074,4.14,1 if j%2 else 2,9)
            for h,r,b,m in ((0.,.482,.39,1),(.39,.424,.06,3),(.56,.396,.03,3),(3.74,.38,.083,3),(3.823,.454,.24,1),(4.07,.544,.074,3),(4.14,.49,.09,1)):
                column((x,h,z),r,b,m,24)
            if z<8.:
                x0=d*3.97
                rect((x0,0,z),(x0,0,z+3),(x0,6.6,z),(x0,6.6,z+3),5)
                for k in (.42,1.5,2.58):
                    column((d*3.92,0,z+k),.052,6.48,2,10)
                for y in (.47,.59,4.03,4.16):
                    tube([(x,y,z),(x,y,z+3)],.037,3,7,(0.,1.,0.))
            for r,sh,m in ((.228,.0,1),(.041,-.205,3),(.05,.246,3)):
                u=np.linspace(0.,1.,32)[:,None]
                X=x*(1.-u*u);Y=4.21+4.48*u-.69*u*u+sh
                tube(np.concatenate([X,Y,u*0+z],1),r,m)
    return np.ascontiguousarray(np.vstack(out),'f4')
class Vault:
    def __init__(self,c):
        self.prog=c.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.vao=c.vertex_array(self.prog,[(c.buffer(geometry().tobytes()),'3f 3f 1f','pos','normal0','category')])
    def draw(self,vp,eye,s,reflection=False):
        p=self.prog
        p['vp'].write(np.ascontiguousarray(vp.T,'f4').tobytes())
        p['eye'].value=tuple(eye);p['reflectY'].value=-1. if reflection else 1.
        p['returning'].value=float(s.vault>1)
        p['clockM'].value=s.t
        self.vao.render()

