"""The rose house: one long glass nave over still water, seen in two states.
s.house = warmth front (0 = tonight, moonlit and dead; grows in metres from s.core as the past lights up).
Iron is opaque. Glass, broken panes and shafts of light are blended afterwards."""
import numpy as np, moderngl as mg
from math import pi,cos,sin,tau
from functools import lru_cache
W,WALL,TOP=4.1,2.9,4.3
Z0,Z1,BAY=19.6,-10.8,1.9
LAMPS=[17.0,12.4,7.8,3.2,-1.4,-6.0]
def section(u):
    """Right half of the nave, u from the foot (0) to the ridge (1). Returns x, y."""
    u=np.asarray(u,float);k=np.clip(u/.36,0,1);a=np.clip((u-.36)/.64,0,1)*pi/2
    return W*np.cos(a)**.86,np.where(u<.36,WALL*k,WALL+TOP*np.sin(a)+.42*(a/(pi/2))**5)
_V='''#version 430
in vec3 pos,nor;in vec2 uv;in vec2 tag;uniform mat4 vp;uniform float flip;out vec3 P,N;out vec2 U;flat out vec2 T;
void main(){P=pos;N=nor;U=uv;T=tag;gl_Position=vp*vec4(pos*vec3(1.,flip,1.),1.);}'''
_C='''#version 430
in vec3 P,N;in vec2 U;flat in vec2 T;out vec4 col;
uniform vec3 eye,moonDir,core;uniform float flip,warm,t,moonI,flash,mirage,ghost;uniform sampler2D noiseTex;uniform float lamps[6];
float n(vec2 p){return texture(noiseTex,p/512.).r;}
float fb(vec2 p){return .52*n(p)+.27*n(p*2.03+7.)+.14*n(p*4.1+3.)+.07*n(p*8.3);}
float past(vec3 p){return smoothstep(0.,2.6,warm-length((p-core)*vec3(1.,.9,.8)));}
vec3 lampLight(vec3 p,vec3 v,float w){vec3 c=vec3(0.);for(int i=0;i<6;i++){vec3 d=vec3(0.,5.35,lamps[i])-p;float r=dot(d,d);c+=vec3(1.,.47,.17)*(.30+.70*max(0.,dot(v,normalize(d))))*1.35/(1.+.21*r);}return c*w;}
vec3 air(vec3 c,vec3 p,float w){
    float l=length(eye-p),f=1.-exp(-.034*l);vec3 cold=mix(vec3(.0040,.0125,.026),vec3(.013,.046,.078),smoothstep(0.,7.,p.y)),hot=mix(vec3(.034,.009,.010),vec3(.095,.036,.018),smoothstep(0.,6.,p.y));
    return mix(c,mix(cold,hot,w),f);
}
'''
IRON=_C+'''
void main(){
    if(ghost<.999&&fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))>=ghost)discard;   // it thins out; the water smooths the grain
    if(mirage>.01&&T.x>.5&&T.x<1.5)discard;          // the reflection has no foundations
    vec3 e=eye*vec3(1.,flip,1.),V=normalize(e-P),v=normalize(N);if(dot(V,v)<0.)v=-v;float w=past(P);
    float m=fb(P.zy*31.+P.x*17.),g=fb(P.xz*9.+P.y*23.);
    vec3 iron=mix(vec3(.016,.030,.030),vec3(.075,.034,.017),smoothstep(.46,.72,m)*.8);
    if(T.x>.5&&T.x<1.5)iron=mix(vec3(.05,.053,.055),vec3(.022,.036,.026),smoothstep(.35,.7,g));   // stone, moss
    if(T.x>1.5&&T.x<2.5)iron=mix(vec3(.17,.095,.030),vec3(.05,.036,.02),smoothstep(.4,.75,m)*(1.-w));  // brass
    float moon=max(0.,dot(v,moonDir)),rim=pow(clamp(1.-dot(V,v),0.,1.),3.5);
    vec3 cold=vec3(.42,.72,1.)*moonI;
    vec3 c=iron*(cold*(.13+1.5*moon)+vec3(.05,.10,.16));
    c+=cold*(.16*pow(max(0.,dot(v,normalize(V+moonDir))),26.)+.050*rim);
    vec3 L=lampLight(P,v,w);c+=iron*L*3.4+vec3(1.,.62,.28)*L*(.06*rim+.05*pow(max(0.,dot(reflect(-V,v),vec3(0.,1.,0.))),9.));
    if(T.x>2.5){float f=.5+.5*dot(V,v);c=mix(vec3(.010,.016,.020)+cold*.05*rim,vec3(4.2,2.0,.72)*(.35+.65*f),w);}   // lantern
    c+=vec3(1.,.55,.25)*flash*exp(-.5*length(P-core))*(.2+.8*max(0.,dot(v,normalize(core-P))))*.6;
    c*=mix(.55,1.,smoothstep(.0,.5,P.y));
    col=vec4(air(c,vec3(P.x,P.y,P.z),w)*(1.+.9*mirage),1.);
}'''
GLASS=_C+'''
void main(){
    vec3 e=eye*vec3(1.,flip,1.),V=normalize(e-P),v=normalize(N);if(dot(V,v)<0.)v=-v;float w=past(P);
    if(T.x>8.5){
        // a shaft of moonlight falling through a missing pane
        float s=fb(vec2(U.x*26.+T.y*90.,U.y*1.6-t*.05)),edge=smoothstep(0.,.22,U.x)*smoothstep(1.,.78,U.x)*smoothstep(0.,.10,U.y)*smoothstep(1.,.35,U.y);
        float dust=.75+.5*fb(P.xy*14.+vec2(t*.4,-t*.2));
        vec3 c=mix(vec3(.24,.52,.86)*moonI,vec3(1.,.58,.26)*.55,w);
        col=vec4(c*.55,edge*(.25+.9*s)*dust*mix(.30,.10,w)*smoothstep(1.2,4.5,length(e-P))*ghost);return;
    }
    // broken panes: a jagged hole which leaves teeth along the lead
    float broken=step(T.y,.34)*step(.13,T.y),cr=0.;
    if(broken>.5){
        vec2 h0=vec2(.35+.3*fract(T.y*91.),.35+.3*fract(T.y*57.)),d=U-h0;float a1=atan(d.y,d.x)/6.2831853*7.+T.y*40.+.35*n(vec2(length(d)*40.,T.y*300.)),id=floor(a1),f=min(fract(a1),1.-fract(a1))*length(d);
        float ring=length(d)*(2.6+1.2*n(vec2(id*37.,T.y*500.))),lost=step(n(vec2(id*61.+T.y*900.,floor(ring)*43.)),.62-.20*floor(ring));
        if(lost>.5&&w<.35)discard;
        cr=(1.-smoothstep(.0,.007,f))*(1.-w);
    }
    float dirt=fb(U*vec2(38.,46.)+T.y*300.),b=min(min(U.x,1.-U.x),min(U.y,1.-U.y));
    float grime=.55*smoothstep(.13,.0,b+.24*(dirt-.5))+.75*smoothstep(.47,.80,dirt)*smoothstep(1.1,.2,U.y+.4*(dirt-.5)),run=smoothstep(.58,.80,n(vec2(U.x*70.+T.y*50.,U.y*5.)));
    vec3 R=reflect(-V,v);float fr=.03+.8*pow(clamp(1.-dot(V,v),0.,1.),4.);
    vec3 cold=vec3(.30,.62,.92)*moonI;
    vec3 film=mix(vec3(.010,.030,.034),vec3(.006,.014,.024),dirt)+cold*(.018+.060*grime+.030*run);
    vec3 c=film+cold*fr*.35*(.4+.6*fb(R.xy*9.+T.y*20.));
    float a=.12+.46*grime*(1.-.55*w)+.10*run+.35*fr;
    // the past: clean, faintly coloured, full of lamps
    vec3 tint=mix(vec3(.95,.30,.16),mix(vec3(1.,.62,.22),vec3(.85,.14,.26),step(.66,fract(T.y*17.))),step(.33,fract(T.y*17.)));
    vec3 L=lampLight(P,v,w);
    c+=tint*L*(.16+.10*dirt)+vec3(1.,.66,.32)*L*fr*.5;a=mix(a,.30+.3*fr,w);
    c+=cold*cr*.16;a=max(a,cr*.45);
    c+=vec3(1.,.55,.25)*flash*exp(-.5*length(P-core))*.35;
    col=vec4(air(c,P,w),clamp(a,0.,.92)*ghost);
}'''
def _norm(a):return a/np.maximum(1e-9,np.linalg.norm(a,axis=-1,keepdims=True))
@lru_cache(None)
def geometry():
    rng=np.random.default_rng(77);iron=[];glass=[]
    def put(o,P,N,U,cat,seed=0.):
        h,w=P.shape[:2];A=np.concatenate([P,N,U,np.full((h,w,1),cat),np.full((h,w,1),seed)],2).astype('f4')
        o.append(np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[1:,1:],A[:-1,1:],A[:-1,:-1]],2).reshape(-1,10))
    def tube(p,r,cat=0.,n=8):
        p=np.asarray(p,float);D=_norm(np.gradient(p,axis=0));ref=np.array([.13,.07,1.]) if abs(D[:,2]).mean()<.8 else np.array([1.,.1,0.])
        X=_norm(np.cross(D,ref));Y=np.cross(D,X);a=np.linspace(0,tau,n+1);r=np.broadcast_to(r,(len(p),))
        No=np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None]
        U=np.stack(np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,len(p))),2);put(iron,p[:,None]+r[:,None,None]*No,No,U,cat)
    def ball(c,r,cat,n=14):
        a,b=np.meshgrid(np.linspace(0,tau,n+1),np.linspace(0,pi,n//2+1));No=np.stack([np.sin(b)*np.cos(a),np.cos(b),np.sin(b)*np.sin(a)],2);put(iron,np.asarray(c)+No*np.asarray(r),No,np.stack([a,b],2),cat)
    def slab(x0,x1,y0,y1,z0,z1,cat):
        for a,b,c,d,nn in (((x0,y0,z1),(x1,y0,z1),(x0,y1,z1),(x1,y1,z1),(0,0,1)),((x0,y0,z0),(x0,y0,z1),(x0,y1,z0),(x0,y1,z1),(-1,0,0)),((x1,y0,z1),(x1,y0,z0),(x1,y1,z1),(x1,y1,z0),(1,0,0)),((x0,y1,z1),(x1,y1,z1),(x0,y1,z0),(x1,y1,z0),(0,1,0))):
            P=np.array([[a,b],[c,d]],float);put(iron,P,np.tile(np.array(nn,float),(2,2,1)),np.zeros((2,2,2)),cat)
    zs=np.arange(Z0,Z1-.01,-BAY/2);u=np.linspace(0,1,40);x,y=section(u)
    for k,z in enumerate(zs):
        main=k%2==0
        for sd in (-1,1):
            p=np.stack([sd*x,y,0*x+z],1);tube(p,.085 if main else .036,0.,9 if main else 6)
            if main:
                tube(p*[.985,1,1]-[0,.0,0]+[0,0,.075],.017,2.,5)
                # scroll bracket under the springing, a leaf at its end
                q=np.linspace(0,1,34);a=q*5.2+.2;rr=.52*(1-q)**1.25+.03
                c=np.array([sd*(W-.62),WALL-.34]);tube(np.stack([c[0]+sd*rr*np.cos(a),c[1]+rr*np.sin(a)*1.05,0*q+z],1),.026*(1-.5*q)+.006,2.,6)
                a=q*4.6+2.6;rr=.34*(1-q)**1.2+.02;c=np.array([sd*(W-.50),WALL+.62]);tube(np.stack([c[0]+sd*rr*np.cos(a),c[1]+rr*np.sin(a),0*q+z],1),.021*(1-.5*q)+.005,2.,6)
                ball((sd*(W-.02),.52,z),(.15,.10,.15),2.,10)
    levels=[.17,.355,.47,.585,.70,.815,.92]
    for l in levels:
        a,b=section(l)
        for sd in (-1,1):tube([(sd*float(a),float(b),z) for z in np.linspace(Z0,Z1,24)],.040 if l==.355 else .022,2. if l==.355 else 0.,6)
    tube([(0,float(section(1.)[1]),z) for z in np.linspace(Z0,Z1,24)],.070,2.,8)
    for sd in (-1,1):slab(*(sorted((sd*(W-.16),sd*(W+.30)))),-.1,.46,Z1,Z0,1.)
    for z in LAMPS:
        yb=float(section(1.)[1]);tube([(0,yb,z),(0,5.9,z)],.012,2.,5);ball((0,5.35,z),(.20,.27,.20),3.)
        for a in np.arange(6)*tau/6:tube([(.21*cos(a)*f,5.35+g,z+.21*sin(a)*f) for g,f in ((.42,.10),(.28,.8),(0,1.06),(-.28,.8),(-.42,.12))],.010,2.,5)
        ball((0,5.80,z),(.10,.07,.10),2.,8);ball((0,4.92,z),(.05,.09,.05),2.,8)
    # the far wall: a great window, eight petals round an eye
    z=Z1;cy=4.15
    for r,w in ((2.35,.085),(2.22,.022),(.62,.050),(.18,.03)):
        a=np.linspace(0,tau,97);tube(np.stack([r*np.cos(a),cy+r*np.sin(a),0*a+z+.04],1),w,2. if w<.06 else 0.,8)
    for j in range(8):
        a=j*tau/8+pi/8;X=np.array([cos(a),sin(a),0]);Y=np.array([-sin(a),cos(a),0]);v=np.linspace(0,1,40)[:,None];tube(np.array([0,cy,z+.05])+X*(.62+1.60*v)+Y*(.50*np.sin(pi*v)**.8*(1+.2*np.sin(pi*v))),.026,0.,6);tube(np.array([0,cy,z+.05])+X*(.62+1.60*v)-Y*(.50*np.sin(pi*v)**.8*(1+.2*np.sin(pi*v))),.026,0.,6)
    for xx in (-3.2,-2.4,-1.2,0.,1.2,2.4,3.2):
        top=float(np.interp(-abs(xx),-section(u)[0][::1],section(u)[1]));lo=cy-np.sqrt(max(0,2.35**2-xx*xx)) if abs(xx)<2.35 else top;tube([(xx,0,z),(xx,min(lo,top),z)],.035,0.,6)
    # panes
    lv=[0.03]+levels+[1.]
    for k in range(len(zs)-1):
        for sd in (-1,1):
            for i in range(len(lv)-1):
                r=rng.random();r=r*.80 if i>4 else .10+.9*r
                if sd>0 and i==1 and zs[k+1]<6.25<zs[k]:continue
                a=np.linspace(lv[i],lv[i+1],5);x1,y1=section(a);P=np.stack([np.stack([sd*x1,y1,0*x1+zs[k]],1),np.stack([sd*x1,y1,0*x1+zs[k+1]],1)],1)
                if r<.13:
                    if i>=3:
                        L=np.array([-.36,-.86,.20]);p0=P[2,0];p1=P[2,1];ln=(p0[1])/(.86);Q=np.stack([np.stack([p0+L*ln*s_,p1+L*ln*s_]) for s_ in np.linspace(0,1,8)]);put(glass,Q,np.tile([1.,0,0],(8,2,1)),np.stack(np.meshgrid([0,1.],np.linspace(0,1,8)),2),9.,r*7)
                    continue
                d=np.gradient(P[:,0],axis=0);No=_norm(np.stack([d[:,1],-d[:,0],0*d[:,0]],1))[:,None].repeat(2,1);put(glass,P,No,np.stack(np.meshgrid([0,1.],np.linspace(0,1,5)),2),0.,r)
    X,Y=np.meshgrid(np.linspace(-W,W,15),np.linspace(.3,7.4,13))
    for i in range(12):
        for j in range(14):
            cx,cc=X[i:i+2,j:j+2].mean(),Y[i:i+2,j:j+2].mean()
            if cc>float(np.interp(-abs(cx),-section(u)[0],section(u)[1])):continue
            P=np.stack([X[i:i+2,j:j+2],Y[i:i+2,j:j+2],np.full((2,2),z)],2);put(glass,P,np.tile([0,0,1.],(2,2,1)),np.stack(np.meshgrid([0,1.],[0,1.]),2),0.,rng.uniform(.36,1))
    return np.vstack(iron),np.vstack(glass)
class House:
    def __init__(s,c):
        s.c=c;I,G=geometry();s.p=[c.program(vertex_shader=_V,fragment_shader=f) for f in (IRON,GLASS)]
        s.v=[c.vertex_array(p,[(c.buffer(g.tobytes()),'3f 3f 2f 2f','pos','nor','uv','tag')]) if p.get('nor',None) and p.get('uv',None) and p.get('tag',None) else None for p,g in zip(s.p,(I,G))]
        if s.v[0] is None:s.v[0]=c.vertex_array(s.p[0],[(c.buffer(I.tobytes()),'3f 3f 8x 2f','pos','nor','tag')])
    def draw(s,vp,eye,q,t,part,flip=1.):
        from camera import put
        L=np.array([.36,.86,-.20]);L/=np.linalg.norm(L)
        p=s.p[part];put(p,vp=np.asarray(vp),eye=tuple(eye),moonDir=tuple(L),core=tuple(getattr(q,'core',(0,1.5,0))),flip=flip,warm=float(q.house),t=float(t),moonI=float(getattr(q,'moonI',1.)),flash=float(getattr(q,'bang',0.)),noiseTex=4,lamps=LAMPS,mirage=float(getattr(q,"mirage",0.)) if flip<0 else 0.,ghost=float(getattr(q,"ghost",1.)) if flip<0 else 1.)
        if part:s.c.enable(mg.BLEND|mg.DEPTH_TEST);s.c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
        s.v[part].render(mg.TRIANGLES)
        if part:s.c.disable(mg.BLEND)
