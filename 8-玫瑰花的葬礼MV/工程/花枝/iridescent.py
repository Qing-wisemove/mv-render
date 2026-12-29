"""Suspended glass: a spherical fracture tessellation and a capillary splash.
Draw after opaque petals with a separate copy of their HDR buffer at unit 7.
No GL imports or rendering at module scope.
"""
import numpy as np
from functools import lru_cache

def _unit(z):
    return z/np.maximum(1e-14,np.linalg.norm(z,axis=-1,keepdims=True))

def _cells(n):
    # Spherical Voronoi cells: clip on the tangent plane, then lift back.
    # Adjacent cells have exactly the same great-circle arcs at the join.
    rng=np.random.default_rng(4179)
    i=np.arange(n)
    y=1-(2*i+1)/n
    a=i*2.399963229728653
    r=np.sqrt(1-y*y)
    sites=np.stack([r*np.cos(a),y,r*np.sin(a)],1)
    sites=_unit(sites+.068*rng.normal(size=sites.shape))
    for axis in sites:
        u=_unit(np.cross(axis,[1,0,0] if abs(axis[0])<.8 else [0,1,0]))
        v=np.cross(axis,u)
        points=axis+np.array([u+v,v-u,-u-v,u-v])
        for j in np.argsort(-sites@axis)[1:]:
            plane=axis-sites[j]
            dist=points@plane
            if np.min(dist)>=-1e-12:continue
            q=[]
            for k,d in enumerate(dist):
                b,c=points[k-1],points[k]
                if (d<0)!=(dist[k-1]<0):
                    q.append(b+(c-b)*(dist[k-1]/(dist[k-1]-d)))
                if d>=0:q.append(c)
            points=np.asarray(q)
        yield axis,_unit(points)

@lru_cache(None)
def _crystal():
    # The rounded outside uses welded normals until the impact. Every piece
    # also has a bevel, a flint-like broken edge and an inner optical face.
    sites=[];corners=[];ends=[];thick=[];ids=[]
    rng=np.random.default_rng(871)
    for idx,(c,poly) in enumerate(_cells(126)):
        sites.extend([c]*len(poly))
        corners.extend(poly);ends.extend(np.roll(poly,-1,axis=0))
        thick.extend([rng.uniform(.121,.287)]*len(poly))
        ids.extend([rng.random()]*len(poly))
    B,A,C=[np.asarray(x)[:,None,:] for x in (sites,corners,ends)]
    U=np.array([[i/7,j/7] for i in range(8) for j in range(8-i)])
    ix=[(i,j) for i in range(8) for j in range(8-i)]
    tri=[]
    for i,j in ix:
        if i+j>=7:continue
        tri.append([ix.index(z) for z in ((i,j),(i+1,j),(i,j+1))])
        if i+j<6:
            tri.append([ix.index(z) for z in ((i+1,j),(i+1,j+1),(i,j+1))])
    m=U[:,0,None];n=U[:,1,None]
    b=1-m-n
    top=_unit(B*b+A*m+C*n)
    tangent=_unit(np.cross(A,C))
    distance=(top*tangent).sum(-1,keepdims=True)
    depth=np.array(thick)[:,None,None]
    seed=np.array(ids)[:,None,None]
    def pack(p,normal,d,face):
        cols=[p,normal,np.broadcast_to(B,p.shape),d,seed+face]
        return np.concatenate([np.broadcast_to(a,(*p.shape[:2],a.shape[-1])) for a in cols],2)
    outside=pack(top,top,np.maximum(0,distance),0.)
    s=np.arange(8)[None,:,None]/7
    Q=_unit(A*(1-s)+C*s)
    inset=B-Q
    rows=[Q,Q*(1-depth*.075)+inset*.02,Q*(1-depth*.83)+inset*.091,Q*(1-depth)+inset*.133]
    # A small interior gap opens at each apex; facet planes catch the light.
    inside=B*(.674+.087*seed)
    cap=[]
    for a,z in zip(rows,rows[1:]):
        x=np.stack([a[:,:-1],a[:,1:],z[:,1:],a[:,:-1],z[:,1:],z[:,:-1]],2)
        cap.append(x.reshape(len(B),-1,3))
    cap.append(np.stack([rows[-1][:,:-1],rows[-1][:,1:],np.broadcast_to(inside,rows[-1][:,:-1].shape)],2).reshape(len(B),-1,3))
    f=np.concatenate(cap,axis=1)
    n=_unit(np.cross(f[:,1::3]-f[:,0::3],f[:,2::3]-f[:,0::3]))
    inside=pack(f,np.repeat(n,3,axis=1),np.zeros((1,1,1)),1.)
    vertices=np.concatenate((outside.reshape(-1,11),inside.reshape(-1,11)))
    base=np.arange(len(B))[:,None]*len(U)
    i=(base+np.asarray(tri).reshape(1,-1)).ravel()
    j=np.arange(len(B)*len(U),len(vertices))
    return vertices.astype('f'),np.concatenate((i,j)).astype('i')

def _patch(n,m):
    a,b=np.meshgrid(np.arange(n)*np.pi*2/n,np.linspace(0.,1.,m+1))
    p=np.zeros((a.size,11),'f');p[:,0]=a.ravel();p[:,1]=b.ravel()
    j=np.arange(n*m,dtype='i');k=j+1-(j%n==n-1)*n
    return p,np.stack([j,k,k+n,k+n,j+n,j],1).astype('i')

_VS="""#version 430
uniform mat4 vp;
uniform vec3 origin;
uniform float rad,phase,seconds;
uniform int form;
in vec3 coord,normal0,cell;
in vec2 seam;
out vec3 P,N;
out vec4 film;
const float PI=3.141592654;
float sat(float a){return clamp(a,0.,1.);}
float sq(float a){return a*a;}
vec3 turn(vec3 p,vec3 v,float a){
    float t=cos(a);
    return p*t+cross(v,p)*sin(a)+v*dot(v,p)*(1.-t);
}
float hash1(float v){
    vec3 q=fract(vec3(v)*vec3(.11369,.16791,.13987));
    q+=dot(q,q.yzx+19.19);
    return fract((q.x+q.y)*q.z);
}
// A corrugated sheet curling outwards and collecting into a rolled edge.
vec3 crown(float a,float h,float age){
    float l=.58+.42*cos(5.*a+.871*sin(3.*a)-.91*age);
    float f=.5+.5*cos(13.*a+1.426*sin(4.*a)+.719*age);
    float g=.5+.5*sin(31.*a+.932*sin(7.*a)-age);
    float peak=.32+.23*l+(.14+.34*l)*sq(f)+.107*sq(g)+.021*sin(55.*a);
    float H=.658*(1.-pow(abs((age-.617)/(age<.617?.617:.42)),2.16));
    float u=age*.521+.41+.087*h;
    float rib=sin(26.*a-4.3*h+age+2.24*sin(9.*a))+.48*sin(54.*a-4.*h);
    float wave=.025*rib+.008*sin(83.*a+3.*h-3.1*age);
    float r=u+.094*sq(1.-2.*h)-.263*exp(-14.*h)+.071*sin(a*5.+.54*h+age)
            +(wave+.052*peak)*(.134+.866*h)+.076*sq(h)*f;
    a+=.147*h*age+.052*sin(5.*a+3.*h)*h;
    float y=-.024+H*(.04*(1.-exp(-13.*h))+.334*h+(peak-.334)*h*h);
    return vec3(cos(a)*r,y,sin(a)*r);
}
void main(){
    float u=phase;
    vec3 p,n;
    if(form==0){
        float seed=fract(seam.y);
        float cut=step(1.,seam.y);
        vec3 axis=normalize(vec3(.236,.831,.429));
        vec3 split=normalize(cross(cell,vec3(.367,.819,-.482)));
        float open=smoothstep(.155,.29,u);
        float a=max(0.,(u-.147-.046*seed)/.835);
        float eject=a*(1.45-.48*a);
        float spin=sin(seed*39.)*eject*7.698;
        vec3 O=cell*.878;
        p=turn(coord-O,split,spin)+O;
        n=turn(normal0,split,spin);
        float fade=smoothstep(.635,.992,a);
        p=mix(p,O,fade);
        p+=(cell*(1.42+4.8*seed)+split*(1.3*seed-.606))*eject;
        // Only the intact surface carries the large, slow liquid mode.
        float wobble=(1.-open)*.027;
        vec3 mode=normalize(vec3(.752,.247,.638));
        float x=dot(coord,mode)*4.+1.447*seconds;
        p+=coord*wobble*sin(x);
        n-=wobble*4.*cos(x)*(mode-coord*dot(coord,mode));
        float ang=seconds*.414+1.43*eject;
        p=turn(p,axis,ang);
        n=turn(n,axis,ang);
        p.y-=eject*eject*1.612;
        float arrival=.036+.061*(1.-dot(coord,normalize(vec3(-.31,.58,.758))));
        film=vec4(seam.x,smoothstep(arrival,arrival+.06,u),cut,1.-fade);
    }else if(form==1 || form==2){
        float a=coord.x;
        float h=form==1?coord.y:1.;
        vec3 v=crown(a,h,u);
        vec3 du=normalize(crown(a+.001,h,u)-crown(a-.001,h,u));
        vec3 dh=normalize(crown(a,h+.001,u)-crown(a,h-.001,u));
        n=normalize(cross(dh,du));
        p=v;
        if(form==2){
            n=n*cos(2.*PI*coord.y)+cross(du,n)*sin(2.*PI*coord.y);
            p+=n*(.0075+.002*sin(41.*a)+.0024*sin(17.*a+u));
        }
        film=vec4(h,a,0.,smoothstep(0.,.091,u));
    }else{
        float id=float(gl_InstanceID)+5.;
        float a=6.28318531*hash1(id);
        float b=hash1(id+77.21),c=hash1(id+98.14),e=hash1(id+121.04);
        float launch=.101+.385*b;
        float dt=max(0.,u-launch);
        vec3 foot=crown(a,1.,launch);
        vec3 dir=normalize(vec3(foot.x,0.,foot.z));
        vec3 vel=(.178+.61*e)*dir+vec3(0.,.728+1.351*c,0.)+.29*(b-.5)*cross(dir,vec3(0.,1.,0.));
        vec3 point=foot+dt*vel-vec3(0.,2.965*dt*dt,0.);
        float r=.0028+.0246*pow(e,5.)+.002*c;
        float el=1.+(.55+1.41*b)*exp(-8.*dt)+.11*sin(id+32.*dt);
        vec3 orient=normalize(vel-vec3(0.,5.93*dt,0.));
        float ang=coord.x;
        float h=PI*(coord.y-.5);
        n=vec3(cos(ang)*cos(h),sin(h),sin(ang)*cos(h));
        p=point+r*(n+(el-1.)*orient*dot(orient,n));
        n+=(1./el-1.)*orient*dot(orient,n);
        film=vec4(r,.0,.0,smoothstep(.0,.036,dt)*smoothstep(-.014,.018,point.y));
    }
    N=n;
    P=origin+p*rad;
    gl_Position=vp*vec4(P,1.);
}
"""

_FS="""#version 430
uniform sampler2D sceneCopy;
uniform mat4 vp;
uniform vec3 eye,sun,keyC,skyC,horizonC;
uniform float rad,phase,alpha,bend,gain;
uniform int form;
in vec3 P,N;
in vec4 film;
out vec4 color;
vec3 readScene(vec2 uv){
    return textureLod(sceneCopy,clamp(uv,vec2(.0003),vec2(.9997)),0.).rgb;
}
float gauss(float k){return exp(-k*k);}
float sat(float x){return clamp(x,0.,1.);}
vec3 softbox(vec3 r,vec3 c,vec3 up,float x,float y,vec3 hue){
    vec3 side=normalize(cross(up,c));
    vec2 q=vec2(dot(r,side)/x,dot(r,cross(c,side))/y);
    float a=1.-smoothstep(.69,1.13,abs(q.x));
    return hue*(a*gauss(q.y)+.187*gauss(q.x*.91)*gauss(q.y*.239))*smoothstep(.18,.55,dot(c,r));
}
void main(){
    float coverage=film.w*alpha;
    if(coverage<=.0003)discard;
    vec3 V=normalize(eye-P);
    vec3 n=N*inversesqrt(max(dot(N,N),1.e-11));
    if(dot(n,V)<0.)n=-n;
    float nd=sat(dot(V,n));
    float graze=1.-nd;
    float fres=.026+.974*pow(graze,4.39);
    vec3 reflection=reflect(-V,n);
    vec3 transmission=refract(-V,n,.749);
    vec2 screen=gl_FragCoord.xy/vec2(textureSize(sceneCopy,0));
    float fractured=smoothstep(.141,.275,phase);
    float thickness=form==0?mix(.967,.179,fractured):
                    (form==3?film.x*1.02:(form==1?.057:.018));
    vec4 refr=vp*vec4(P+transmission*(rad*thickness),1.);
    vec2 delta=(.5*refr.xy/max(.001,refr.w)+.5-screen)*bend;
    delta/=max(1.,length(delta)*4.1);
    float disp=form==0?.027:.049;
    vec3 T=vec3(readScene(screen+delta*(1.-disp)).r,
                readScene(screen+delta).g,
                readScene(screen+delta*(1.+disp)).b);
    vec3 bg=readScene(screen);
    T=mix(T,bg,form==0?.089:.139);
    vec3 blue=vec3(.196,.679,1.167);
    vec3 apricot=vec3(1.16,.495,.203);
    vec3 pearl=vec3(.886,.967,1.146);
    vec3 card=reflection;
    float z=card.y+.12*card.x-.043*card.z;
    vec3 world=mix(skyC,horizonC,gauss(z*3.3))+.053*blue;
    world+=gauss(32.*z)*(.455*pearl+.61*blue);
    world+=gauss(5.*(z+.23))*vec3(.006,.023,.053);
    vec3 box=softbox(card,normalize(vec3(-.66,.53,.52)),vec3(.4,1.,.2),.596,.077,pearl*5.);
    box+=softbox(card,normalize(vec3(.622,.468,-.64)),vec3(-.48,1.,.08),.703,.047,apricot*7.);
    box+=softbox(card,normalize(vec3(-.28,-.687,-.34)),vec3(-.316,1.,.387),.813,.067,blue*2.72);
    float sunlit=sat(dot(card,sun));
    box+=keyC*(pow(sunlit,148.)*10.+pow(sunlit,1760.)*37.);
    float tw=gauss((nd-.248)*8.67);
    vec3 pearlfilm=.71+.29*cos(13.*nd+vec3(0.,2.06,4.137)+.91*card.x);
    vec3 E=box*(.133+.844*fres)+world*fres+pearlfilm*blue*(.164*tw+.38*fres);
    T*=mix(vec3(1.),vec3(.777,.963,1.087),.34+.66*graze);
    if(form==0){
        float aa=max(.0006,.64*fwidth(film.x));
        float split=1.-smoothstep(.001,.004+aa,film.x);
        float veins=film.y*split*(1.-film.z);
        vec3 caustic=mix(blue,apricot,smoothstep(-.583,.651,card.y+.693*card.x));
        E+=caustic*(1.361*veins*(1.-.493*fractured)+.127*film.z);
        E+=caustic*(.919*gauss((nd-.411)*23.)+.212*gauss((nd-.363)*9.))
            *(.27+.73*abs(card.x))*(1.-fractured);
        E+=pearlfilm*.056*pow(graze,1.3);
    }else{
        // Dark, transparent membranes and jewel-bright, round capillary rims.
        float rim=form==1?smoothstep(.862,1.,film.x):1.;
        E+=mix(blue,pearl,smoothstep(-.45,.54,card.y))*(.047+.134*rim+.16*tw);
        E*=form==1?.764:1.31;
        if(form==1)coverage*=smoothstep(.0,.096,film.x);
    }
    vec3 shaded=T*(1.-.831*fres)+gain*E;
    color=vec4(mix(bg,shaded,coverage),1.);
}
"""

class Iris:
    """q.crystal / q.splash = (world centre, radius, progress, opacity).
    Optional q.iriGain changes reflected HDR intensity and q.iriBend the
    refraction displacement. Neither GL state nor framebuffer is switched.
    """
    def __init__(self,ctx):
        self.ctx=ctx
        self.prog=ctx.program(vertex_shader=_VS,fragment_shader=_FS)
        self.prog['sceneCopy'].value=7
        self.mesh={}
    def _get(self,k):
        if k not in self.mesh:
            if k==0:p,i=_crystal()
            elif k==1:p,i=_patch(561,32)
            elif k==2:p,i=_patch(561,9)
            else:p,i=_patch(13,9)
            vbo=self.ctx.buffer(p.tobytes())
            ibo=self.ctx.buffer(i.tobytes())
            self.mesh[k]=self.ctx.vertex_array(self.prog,[(vbo,'3f 3f 3f 2f','coord','normal0','cell','seam')],ibo)
        return self.mesh[k]
    def draw(self,vp,eye,q,t):
        crystal=getattr(q,'crystal',None)
        splash=getattr(q,'splash',None)
        if crystal is None and splash is None:return
        p=self.prog
        p['vp'].write(np.ascontiguousarray(np.asarray(vp).T,'f4').tobytes())
        p['eye'].value=tuple(eye)
        p['sun'].value=tuple(_unit(np.asarray(getattr(q,'sun',(.23,.41,-1.)),float)))
        p['keyC'].value=tuple(getattr(q,'key',(1.,.83,.64)))
        p['skyC'].value=tuple(getattr(q,'sky',(.004,.012,.022)))
        p['horizonC'].value=tuple(getattr(q,'horizon',(.05,.09,.16)))
        p['seconds'].value=float(t)
        p['gain'].value=float(getattr(q,'iriGain',1.))
        p['bend'].value=float(getattr(q,'iriBend',1.))
        for obj,forms in ((crystal,(0,)),):      # water is thrown by spray.py
            if obj is None:continue
            pos,r,age,opacity=obj
            if r<=1.e-7 or opacity<=.0003:continue
            p['origin'].value=tuple(pos)
            p['rad'].value=float(r)
            p['phase'].value=max(0.,min(1.,float(age)))
            p['alpha'].value=min(1.,float(opacity))
            for k in forms:
                p['form'].value=k
                self._get(k).render(instances=415 if k==3 else 1)

