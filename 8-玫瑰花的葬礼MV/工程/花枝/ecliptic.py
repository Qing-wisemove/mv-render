"""Suspended silk and flecks of light. All geometric quantities are in metres.
Paths are ordered tail to head, with no persistent particle history. Geometry
is deterministic for an arbitrary shutter sample, including a backwards seek.
"""
from functools import lru_cache
from math import pi
import numpy as np


def nebula(q,center,radius,phase,amp):
    """Two counterposed three-lobed spirals form a six-petal flower from +Z."""
    if getattr(q,'trails',None) is None:q.trails=[]
    if radius<=0 or amp<=0:return q
    center=np.asarray(center,float)
    u=np.linspace(0.,1.,247)
    for side in range(2):
        # The two sheets alternate in depth at the crossings. Their cores
        # pass by each other, leaving an opening for the principal petals.
        a=9.96*u+.32*np.sin(3.1*u)
        swing=.18*np.sin(phase*1.22+u*4.86+side*pi)
        flower=.5+.5*np.cos(3*a+.31*np.sin(phase*.83+u*4.))
        r=.045+(.40+.60*flower**.74)*(1.-u)**.83
        phi=a+phase+side*pi+swing
        z=(.18*np.sin(3*a-.42+side*pi)+.097*np.sin(1.52*a+phase*1.34))*(1.-.71*u)
        z+=.12*(u-.36)+.033*np.cos(phi*5.4)
        trail=np.stack([r*np.cos(phi),.945*r*np.sin(phi),z],axis=1)
        q.trails.append((center+radius*trail,side,radius*.064,float(amp)))
    return q


def _unit(p):
    return p/np.maximum(1.e-10,np.sqrt(np.sum(p*p,axis=-1,keepdims=True)))


def _smooth(x):
    x=np.clip(x,0.,1.)
    return x*x*(3.-2.*x)


def _path(p):
    """Cubic Hermite interpolation by chord distance. Remove stalled points."""
    p=np.asarray(p,dtype=float)
    if p.ndim!=2 or p.shape[1]!=3 or len(p)<2 or not np.isfinite(p).all():return None
    p=p[np.r_[True,np.linalg.norm(np.diff(p,axis=0),axis=1)>1.e-8]]
    if len(p)<2:return None
    dv=np.diff(p,axis=0)
    d=np.r_[0.,np.cumsum(np.linalg.norm(dv,axis=1))]
    vel=_unit(dv)
    m=np.vstack((vel[0],.5*(vel[:-1]+vel[1:]),vel[-1]))
    u=np.linspace(0.,1.,max(84,min(372,len(p)*2)))
    s=u*d[-1]
    i=np.clip(np.searchsorted(d,s)-1,0,len(p)-2)
    h=(d[i+1]-d[i])[:,None]
    t=(s-d[i])[:,None]/h
    c=p[i]+(p[i+1]-p[i])*(t*t*(3.-2.*t))+h*t*(1.-t)*((1.-t)*m[i]-t*m[i+1])
    tang=_unit(np.gradient(c,axis=0))
    bad=np.linalg.norm(tang,axis=1)<.1
    tang[bad]=vel[i[bad]]
    return u,c,tang,d[-1]


def _transport(tang):
    """Parallel transport with a parallel prefix product of small rotations.
    Unlike a Frenet frame this crosses inflections without flipping the silk.
    """
    t=tang
    prev=np.vstack([t[0],t[:-1]])
    v=np.cross(prev,t)
    x,y,z=v.T
    r=np.zeros((len(t),3,3))
    r[:,0,1]=-z;r[:,0,2]=y;r[:,1,0]=z
    r[:,1,2]=-x;r[:,2,0]=-y;r[:,2,1]=x
    k=1.+(prev*t).sum(1)
    rot=np.eye(3)+r+(r@r)/np.maximum(1.e-9,k[:,None,None])
    step=1
    while step<len(t):
        rot[step:]=rot[step:]@rot[:-step]
        step*=2
    # Swing a fixed frame onto the first tangent. This keeps depthwise
    # fly-bys continuous while the tangent goes through the camera axis.
    ref=_unit(np.array([.29,-.47,.83]))
    front=_unit(np.cross(ref,[0.,1.,0.]))
    den=1.+t[0]@ref
    if den>1.e-9:
        front=front-(front@t[0])*(t[0]+ref)/den
    x=rot@front
    z=_unit(np.cross(t,x))
    return _unit(np.cross(z,t)),z


@lru_cache(maxsize=4)
def _dust_seed(col):
    return np.random.default_rng(30017+col*113).random((9,264))


def _packet(points,col,width,amp,clock):
    path=_path(points)
    if path is None or width<=0. or amp<=0.:return None
    u,center,tan,length=path
    w=min(float(width),length*.31)
    amp=float(np.clip(amp,0.,1.5))
    col=int(col)%4
    A,B=_transport(tan)
    # Independent wisps run along a common spine, with two soft gauze folds
    # filling part of the negative space between the fine threads.
    j=np.arange(12)[:,None]
    a=u[None,:]
    clock=float(clock)
    theta=j*2.39996+col*1.27+clock*.29
    theta=theta+a*(3.24+.82*np.sin(1.75*j))+.51*np.sin(6.8*a-j*.48-clock*1.23)
    radius=(.13+.069*j)*(.80+.20*np.cos(6.21*a+.6*j-clock*.79))
    env=(.97-.88*_smooth((a-.61)/.39))*(.70+.30*np.sin(pi*a))
    dx=radius*np.cos(theta)+.078*np.sin(13.76*a-1.67*clock+j*1.55)
    dy=radius*np.sin(theta)+.043*np.cos(11.93*a-1.27*clock-j*1.27)
    curve=center+w*env[:,:,None]*(dx[:,:,None]*A+dy[:,:,None]*B)
    vel=_unit(np.gradient(curve,axis=1))
    fade=_smooth((a-.006*(j%5))/(.28+.08*np.sin(j)))*_smooth((1.-a)/.074)
    breath=.52+.48*np.sin(6.7*a-1.02*clock+j*1.42)**2
    brush=.18+.82*_smooth((np.sin(15.4*a-1.85*clock+j*2.53)+.84)*.69)
    lane=np.array([.72,.43,.12,.073,.046,.040,.032,.037,.041,.055,.06,.028])[:,None]
    alpha=np.array([.044,.071,.174,.262,.56,.41,.53,.365,.32,.219,.159,.28])[:,None]
    radii=w*lane*(.21+.79*np.sin(pi*(.07+.87*a))**.67)*(.72+.28*breath)
    gain=amp*alpha*fade*breath*brush
    # Each strip has its own degenerate first/last vertices so all paths can
    # share one draw call. No connector triangle spans unrelated trails.
    q=np.empty((12,len(u),2,12),np.float32)
    q[:,:,:,0:3]=curve[:,:,None,:]
    q[:,:,:,3:6]=vel[:,:,None,:]
    q[:,:,:,6]=radii[:,:,None]
    q[:,:,:,7]=gain[:,:,None]
    q[:,:,:,8]=col
    q[:,:,:,9]=(j>=2)[:,:,None]
    q[:,:,:,10]=a[:,:,None]
    q[:,:,:,11]=[-1.,1.]
    q=q.reshape(12,-1,12)
    q=np.concatenate([q[:,:1],q,q[:,-1:]],1).reshape(-1,12)

    # Dust drifts more slowly than the silk. No integer-time reseeding.
    a,b,c,_,e,f,g,h,k=_dust_seed(col)
    st=(a+clock*(.024+.044*c))%1.
    p=st*(len(u)-1)
    i=p.astype(int)
    lerp=(p-i)[:,None]
    ang=6.283*b+1.65*st+.319*clock
    rad=w*(.16+1.19*e**1.68)*(1.-.75*_smooth((st-.72)/.28))
    off=(np.cos(ang)[:,None]*A[i]+np.sin(ang)[:,None]*B[i])
    off2=np.cos(ang)[:,None]*A[i+1]+np.sin(ang)[:,None]*B[i+1]
    pos=center[i]+lerp*(center[i+1]-center[i])+rad[:,None]*(off+lerp*(off2-off))
    pearl=k>.973
    brightness=amp*(.127+1.49*f**4+1.72*pearl)*(.31+.69*np.sin(2.*clock+13*g)**4)
    brightness*=_smooth(st/.31)*_smooth((1.-st)/.092)
    sizes=w*(.019+.074*h**3+.092*pearl)
    stars=np.empty((len(i),6,12),'f4')
    stars[:,:,0:3]=pos[:,None,:]
    stars[:,:,3:6]=tan[i,None,:]
    stars[:,:,6]=sizes[:,None]
    stars[:,:,7]=brightness[:,None]
    stars[:,:,8]=col
    stars[:,:,9]=2.+pearl[:,None]
    stars[:,:,10:]=[[-1.,-1.],[-1.,-1.],[1.,-1.],[-1.,1.],[1.,1.],[1.,1.]]
    return np.concatenate([q,stars.reshape(-1,12)])

_VS="""#version 430
uniform mat4 vp;
uniform vec3 eye;
uniform vec2 screen;
in vec3 center;
in vec3 tangent;
in vec4 params;
in vec2 loc;
out vec2 uv;
out float intensity;
flat out int kind;
flat out int colorId;
void main(){
    kind=int(params.w+.5);
    colorId=int(params.z+.5);
    vec4 p=vp*vec4(center,1.);
    vec4 d=vp*vec4(tangent,0.);
    vec2 t=(d.xy*p.w-d.w*p.xy)*screen;
    t=t*inversesqrt(max(dot(t,t),1e-13));
    vec2 side=vec2(-t.y,t.x);
    float focal=.5*screen.y*length(vec3(vp[0].y,vp[1].y,vp[2].y));
    float w=params.x*focal/max(p.w,.001);
    float px=clamp(w,kind>=2?1.64:1.28,screen.y*.159);
    float amount=min(1.,w/px);
    vec3 toCamera=eye-center;
    vec3 view=toCamera*inversesqrt(max(dot(toCamera,toCamera),1e-10));
    float grazing=1.-abs(dot(view,tangent));
    if(kind<2)amount*=mix(.14,1.,smoothstep(.001,.085,grazing));
    float nearFade=smoothstep(.018,.14,p.w)*(1.-smoothstep(.095,.27,w/screen.y));
    intensity=params.y*amount*nearFade;
    vec2 offset=loc.y*side;
    if(kind>=2)offset+=loc.x*t*(kind==2?1.35:1.);
    p.xy+=offset*px*p.w*2./screen;
    gl_Position=p;
    uv=loc;
}
"""
_FS="""#version 430
uniform float clockE;
in vec2 uv;
in float intensity;
flat in int kind;
flat in int colorId;
out vec4 outColor;
const vec3 silk[4]=vec3[4](vec3(.038,.255,1.),vec3(1.,.038,.103),
                            vec3(1.,.519,.125),vec3(.523,.698,1.));
const vec3 tip[4]=vec3[4](vec3(.41,.792,1.),vec3(1.,.382,.259),
                           vec3(1.,.853,.512),vec3(.896,.968,1.));
void main(){
    vec3 tint=silk[colorId];
    float w;
    if(kind<2){
        float r=abs(uv.y);
        float fold=.5+.5*sin(uv.x*23.-clockE*2.1+uv.y*.72);
        if(kind==0){
            float ridge=uv.y-.37*sin(uv.x*16.-clockE*.67);
            w=(.59*exp(-3.5*r*r)+.31*exp(-32.*ridge*ridge))
              *(1.-smoothstep(.72,1.,r));
        }else{
            float thread=exp(-11.*r*r);
            float glint=pow(fold,7.);
            w=(.42*exp(-3.9*r*r)+.71*thread)*(1.-smoothstep(.79,1.,r));
            w*=.69+.64*glint;
            tint=mix(tint,tip[colorId],thread*(.20+.39*glint));
        }
    }else{
        float rr=dot(uv,uv);
        float rim=1.-smoothstep(.50,1.,rr);
        w=(exp(-12.*rr)+.19*exp(-3.7*rr))*rim;
        tint=mix(tint,tip[colorId],.47+.51*exp(-8.*rr));
        if(kind==3){
            vec2 q=uv-vec2(.08,-.085);
            w+=1.63*exp(-38.*dot(q,q));
            tint=mix(tint,vec3(1.,.89,.76),.45*exp(-11.*rr));
        }
    }
    outColor=vec4(tint*(w*intensity)*3.35,0.);
}
"""


class Ribbon:
    def __init__(self,ctx):
        import moderngl as gl
        self.ctx,self.gl=ctx,gl
        self.program=ctx.program(vertex_shader=_VS,fragment_shader=_FS)
        self.buffer=ctx.buffer(reserve=1048576,dynamic=True)
        self.vao=ctx.vertex_array(self.program,[(self.buffer,'3f 3f 4f 2f',
                                  'center','tangent','params','loc')])

    def draw(self,vp,eye,q,t):
        trails=getattr(q,'trails',None)
        if not trails:return
        ctx,gl=self.ctx,self.gl
        _,_,w,h=ctx.viewport
        if w<=0 or h<=0:return
        key=getattr(self,'key',None);fresh=key is None or key!=getattr(self,'last',0)          # built twice per frame, not once per shutter sample
        if fresh:
            pieces=[]
            for points,col,width,amp in trails:
                if width<=0 or amp<=0.:continue
                p=_packet(points,col,width,amp,t)
                if p is not None:pieces.append(p)
            self.last=key;self.size=0
            if not pieces:return
            data=np.concatenate(pieces) if len(pieces)>1 else pieces[0];self.size=len(data)
        if not self.size:return
        prog=self.program
        prog['vp'].write(np.asarray(vp,dtype='f4').T.copy().tobytes())
        prog['eye'].value=tuple(map(float,eye))
        prog['clockE'].value=float(t)
        prog['screen'].value=(float(w),float(h))
        if fresh:
            self.buffer.orphan(max(self.buffer.size,data.nbytes))
            self.buffer.write(data)
        target=ctx.fbo
        old_depth=target.depth_mask
        try:
            blend=ctx.blend_func
        except (NotImplementedError,AttributeError):
            # Some ModernGL releases implement only the setter on Context.
            blend=getattr(getattr(ctx,'mglo',None),'blend_func',None)
        if not isinstance(blend,(tuple,list)) or len(blend) not in (2,4):
            blend=(gl.ONE,gl.ZERO)
        try:
            target.depth_mask=False
            ctx.enable(gl.BLEND)
            ctx.blend_func=(gl.ONE,gl.ONE,gl.ZERO,gl.ONE)
            self.vao.render(mode=gl.TRIANGLE_STRIP,vertices=self.size)
        finally:
            ctx.disable(gl.BLEND)
            target.depth_mask=old_depth
            ctx.blend_func=tuple(blend)

    def release(self):
        self.vao.release()
        self.buffer.release()
        self.program.release()
