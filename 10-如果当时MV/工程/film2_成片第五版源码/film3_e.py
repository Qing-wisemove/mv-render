"""The squall and the return to the peach ferry. Song time, metres, 24 fps."""
import math
from math import sin, cos, radians
import floats
import os
from functools import lru_cache
import sys

import numpy as np
import moderngl as mg

import kit
if 'mat_e.glsl' not in kit.EXTRA:
    kit.EXTRA.append('mat_e.glsl')
from kit import (I4, PAL, V3, box, beam, tube, grid, key, lerp, nz, place,
                 sm, rot, umb, run)
import sets
import trees
import gong, jia
import zhen

HE = V3(0, .233, -8.52)
P12, P13, P14, P15 = 168.5, 4349/24, 4649/24, 206.5
DEG = math.pi/180

def palette(name, **kw):
    p = PAL[name].copy()
    p.update({k: np.asarray(v, float) if isinstance(v, tuple) else v for k, v in kw.items()})
    return p

STORM = palette('summer', skA=(.44,.565,.61), skB=(.063,.095,.16),
    sun=(.94,.24,-.25), upC=(.50,.62,.68), dnC=(.15,.22,.265), fr=.34,
    skyE=(.76,.99,1.14), sunE=(1.28,1.29,1.25), glow=(.75,.70,.64),
    m1=(.20,.29,.33), m2=(.34,.42,.47), fogK=.018, fogM=.89, expo=1.02)
SPRING = palette('spring', skA=(.98,.76,.66), skB=(.53,.58,.70),
    sun=(-.68,.37,-.72), glow=(.89,.52,.28), skyE=(1.19,1.18,1.29),
    sunE=(3.47,2.31,1.72), fogK=.0046, fogM=.64, sprd=.095)
DUSK=palette('spring',skA=(.39,.34,.40),skB=(.113,.159,.254),glow=(1.3,.59,.26),
    sun=(-.94,.20,-.27),sunE=(2.95,1.42,.72),skyE=(.54,.62,.89),fr=.38,
    m1=(.244,.248,.40),m2=(.319,.316,.455),fogK=.0102,fogM=.79,
    upC=(.49,.51,.69),dnC=(.183,.14,.17),sprd=.072)
POOL=palette('spring',skA=(.49,.51,.61),skB=(.195,.24,.37),sun=(-.28,.27,-.94),
    glow=(.96,.54,.25),sunE=(3.1,1.91,1.25),skyE=(1.04,.99,1.15),fogK=.0043,
    fogM=.56,upC=(.68,.64,.82),dnC=(.24,.21,.26),sprd=.088)
# The numbers here select entries in the supplied character timing track.
LINES = (168.64,171.76,174.96,181.36,184.16,187.76,193.88,200.20,206.60,212.52,215.72)
def words(start, stop):
    lines=[dict(a=a, x=.055, y=.276 if a==215.72 else .38, h=.40 if a not in (171.76,168.64,181.36,184.16) else .36,
                 light=int(a not in (171.76,184.16,193.88,200.2)), bed=2.03, tone='winter' if a<193 else 'spring')
            for a in LINES if start<=a<stop]
    for line in lines:
        if line['a']==212.52:
            # The last strokes remain on screen across the cut to the stern.
            line.update(light=1,col=(1.,.96,.87),edge=(.105,.055,.16),bed=2.55)
        if line['a']==215.72:
            line.update(light=1,col=(1.,.97,.89),edge=(.072,.048,.109),bed=2.55)
    return lines

def setpieces(s, name, build, M=I4, shadows=True):
    return [(v,m,M,shadows) for v,m in s.set('e_'+name, (lambda: gong._disk('e_'+name, build, 'film3_e.py')) if name in ('houses','bridge') else build)[0]]

def quay(s, spring=False):
    def build():
        _, _, _, _, _, wood, _, near, far = sets.ferry_arr()
        st, _, wl, wd, rg = jia.gatewall()
        wood, near, far = map(jia.sweep, map(jia.clear, (wood, near, far)))
        # The old orchard had two long boughs through the moored cabin.
        # Leave room above the berth and the whole run of the gangway.
        f = lambda a: (np.abs(a[:,0])>2.68) | (a[:,2]<-9.3) | (a[:,1]>3.2)
        W = wood.reshape(-1,3,6)[f(wood.reshape(-1,3,6).mean(1))].reshape(-1,6)
        M = [(st,3),(wl,5),(wd,9),(rg,23),(W,22)]
        if spring:
            return M, [(trees.flower(),jia.bloom(near[f(near)],1,1.3),21),(trees.flower_far(),jia.bloom(far[::3]),21)]
        return M, [(sets.LEAFM,near[f(near)][::2],34)]
    name = 'pier'+str(int(spring))
    I=list(s.set('e_'+name,build)[1])
    def green():
        deck=DECK
        q=[jia.creeper(deck,26+1.60*k,a,b,k,9+int(k*3+a),n,l) for k in (-1,1) for a,b,n,l in ((-8.6,-5.2,30,2.2),(-4.6,2.,56,1.2),(2.2,4.,20,2.))]
        return [(np.concatenate([V for B,_ in q for _,V in B]),22)],[(kit.Sn.LEAF,np.concatenate([o for _,o in q]),2)]
    def front():
        A,O=gong._disk('e_front',lambda:(lambda W:([(m,np.asarray(V,'f4')) for V,m in jia.merge(W[0]+walk())],W[1]))(jia.waterfront()),'film3_e.py')
        return [(V,m) for m,V in A],[(kit.Sn.LEAF,O,2)]
    def walk():
        A=[]
        gong._gallery(A)
        return A
    more=setpieces(s,'front',front)+list(gong.boat(s,(-9.2,.012,-7.95),.045,3.,lamp=.55))+list(gong.boat(s,(17.4,.010,-7.75),math.pi+.03,5.,lamp=.5))
    import lian
    more+=lian.hang(s,'spring' if spring else 'summer')
    W,L=zhen.willows(s,'spring' if spring else 'summer')
    L=L+list(s.set('e_beyond',lambda:beyond(1))[1])
    return setpieces(s,name,build)+setpieces(s,'vines',green)+more+W,I+L+list(s.set('e_vines',green)[1])+list(s.set('e_front',front)[1])

def landscape(s,t,spring):
    return gong.far(s,'spring' if spring else 'summer',t,lights=.48 if spring else .64)

def lamp(p,yaw=0):
    return np.asarray(gong.lamp_at(p,yaw),float)

def boat(s,p,t,yaw=0.,she=None):
    return gong.boat(s,p,yaw,t,lamp=.75 if t<P13 else 1.-.51*sm(198.11,198.60,t)*sm(199.09,198.68,t),she=she)

def figure(s,who,p,t,yaw=0.,walk=None):
    return gong.tiny(s,who,p,yaw,t,walk=walk)

def DECK(z):
    u=np.asarray(z)+4.55
    return 4.15-np.where(u<0,.078,.0103)*u*u

def bridge():
    """The one stone bridge of the film (gong): a great arch and a small one"""
    A=[]
    gong._bridge(A,False)
    return jia.merge(A),[]

def camera(t,path):
    if t>=215.5 and path is LOOK:
        return setup_camera(t)
    a=key(t,*[(r[0],r[1:]) for r in path])
    eye,at=a[:3],a[3:6]
    return dict(eye=eye,at=at,fov=a[6],roll=a[7]*DEG,focus=eye+nz(at-eye)*a[8],ap=a[9])

# t  camera xyz  subject xyz  vertical field  roll  focal distance  aperture
ARC = [
 (168.35, 10.07,1.633,-4.87, 11.54,2.72,-4.72, .87,-3,21.,.024),
 (168.5, 10.34,1.68,-4.85, 11.88,2.464,-4.77, .845,-3.2,18.,.020),
 (168.80,11.38,1.84,-4.71,12.99,1.66,-4.45, .704,-7,1.68,.007),
 (168.9, 11.8,1.885,-4.69, 13.3,1.54,-4.38, .68,-6,1.08,.005),
 (169.7, 13.82,1.98,-4.13, 17.,1.54,-4.24, .77,2,2.4,.006),
 (170.5, 16.94,1.65,-4.0, 23.,1.21,-3.27, .81,5,6.8,.008),
 (171.25,19.74,1.19,-3.97, 25.,.21,-2.51, .93,1,6.5,.012),
 (171.82,21.19,.53,-3.36, 25.,-.94,-2.57, .99,-5,4.5,.009),
 (172.64,22.58,.14,-3.05, 24.55,-.51,-3.67, .98,-13,2.25,.004),
 (173.4,23.57,.29,-2.75, 23.,.09,-4.66, .95,-19,3.3,.005),
 (174.2,24.78,.48,-2.55, 18.,.55,-4.94, .93,-6,8.3,.009),
 (174.95,25.8,.62,-2.40, 4.,1.14,-7.38, 1.02,1,23.,.018),
 (176.65,27.45,.43,-2.10, .55,1.37,-8.26, 1.06,4,29.,.025),
 (178.3,28.95,.31,-1.45, 2.,1.54,-8.4, 1.02,.5,29.,.017),
 (179.65,29.51,.55,-1.20, 4.,1.34,-8.3, 1.04,-4,25.,.020),
 (180.74,29.0,.72,-1.25, 8.,1.01,-6.69, .97,-6,13.,.012),
 (181.29,28.8,.80,-1.25, 16.,1.30,-5.6, .80,-8,3.8,.007)]
def s12(s,t):
    d=camera(t,ARC)
    ob=V3(13.0+1.27*(t-P12),0,-4.55+.35*sm(173,176,t))
    squall=sm(170.74,171.97,t)*(1-sm(172.28,174.6,t))
    pal=dict(STORM,fogK=.0062+.096*squall,fogM=.69+.51*squall)
    M,I=quay(s)
    M+=setpieces(s,'bridge',bridge)+landscape(s,t,False)+boat(s,ob,t,she=1.)
    M+=figure(s,'he',HE,t,1.05)
    M+=gong.birds(s,t,168.1,(31.,5.8,-10.),(30.,6.,10.),n=7)
    M+=setpieces(s,'houses',riverside,shadows=False)
    u=gong.held('he',HE,1.05,t,d['eye'],**ALONE)
    d.update(pal=pal,things=M,inst=I,umbs=[u],sc=(24,1,-3),sr=10.,
        sub=words(168,181),water=REFLECT,
        draw=[overcast,gong.water_light(lamp(ob),.86),surface(ob,lamp(ob),1.,.36+1.34*squall,1.5+squall*4.,zr=-5.3),weather(.22+.77*sm(168.6,171.85,t)-.79*sm(172.5,175.3,t),31.-7.3*(t-168.5))],
        expo=(.31+.67*sm(168.5,169.41,t)+.45*squall)*(1.-.912*sm(180.96,181.19,t)))
    return d

def beyond(part):
    """The rest of the one town (gong.du): the far bank and what goes on past the ends of the landing. part 0 stone and timber, 1 leaves"""
    A,I=gong._disk('outer',lambda:gong._du_items('outer'))
    if part: return [],I
    return jia.merge([(m,V) for m,V in A if m not in (1,26)]),[]

def riverside(): return beyond(0)

# Wind shears a dark band over the last ridge from shot 11. The
# depth test keeps the clouds behind the stonework and the passing birds.
CLOUDS="""#version 430
uniform mat4 IV;
uniform vec3 eye;
uniform float T;
in vec2 u;out vec4 o;
"""+kit.NZ2+"""
void main(){
    vec4 h=IV*vec4(2.*u-1.,1.,1.);
    vec3 d=normalize(h.xyz/h.w-eye);
    float y=d.y*(eye.y<0.?-1.:1.);
    if(y<.115)discard;
    gl_FragDepth=.999999;
    vec2 p=d.xz/max(.096,y)*vec2(1.23,.69)+eye.xz*.019;
    p+=vec2(2.38+.41*(T-168.5),1.73+.17*(T-168.5));
    float a=fbm(p*1.1+fbm(.71*p));
    float b=fbm(p*vec2(2.3,1.3)+2.26*a);
    float c=fbm(p*6.7+vec2(1.,3.)*b);
    float g=smoothstep(.15,.46,y+.65*a+.18*b+.09*c-.54);
    float k=smoothstep(.115,.42,y)*.94*smoothstep(171.02,169.14,T);
    vec3 rgb=mix(vec3(.33,.438,.50)*(.57+.62*b),vec3(.016,.034,.069)*(.8+c),g);
    o=vec4(rgb*k,k);
}"""
def overcast(s,cm,VP,eye,t,q):
    if t>=171.02: return
    if not hasattr(s,'e_cloud'):
        p=s.c.program(vertex_shader=kit.VQ,fragment_shader=CLOUDS)
        s.e_cloud=p,s.c.vertex_array(p,[])
    p,a=s.e_cloud
    s.put(p,IV=np.linalg.inv(VP).T,eye=tuple(eye),T=t)
    s.c.disable_direct(0x3000)
    s.c.enable(mg.BLEND)
    s.c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    fb=s.main[1] if eye[1]>0 else s.rf[1]
    fb.depth_mask=False
    a.render(vertices=3)
    fb.depth_mask=True
    s.c.disable(mg.BLEND)
    s.c.enable_direct(0x3000)

RAIN_VS = """#version 430
uniform mat4 VP; uniform vec3 eye; uniform float T, storm, drift, wind;
in vec4 rnd;
out vec2 uv;
out float alpha;
void main(){
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float t=T-168., b=fract(rnd.w*81.33), spd=6.7+b*3.2;
    float h=mod(rnd.z*11.-t*spd,11.);
    bool splash=gl_InstanceID%3==0;
    vec2 ground=vec2(20.+rnd.x*32.-16.,rnd.y*17.-11.);
    float mask=smoothstep(drift-3.,drift+2.,ground.x);
    float rain=.04+.96*storm;
    rain*=mix(.10,1.,mask);
    rain*=1.-.98*smoothstep(23.95,24.38,ground.x)*smoothstep(28.05,27.64,ground.x);
    vec3 w=vec3(ground.x,h,ground.y)+vec3(.185,0,.068)*h;
    vec3 R=normalize(cross(vec3(.185,1.,.068),eye-w));
    float len=.054+.06*rnd.w;
    if(splash) {
        float ph=fract(t*(2.65+b)+rnd.z);
        float a=343.*rnd.w;
        vec3 dir=vec3(cos(a),0,sin(a));
        w=vec3(ground.x,.007+(.046+.11*b)*4.*ph*(1.-ph),ground.y)+dir*ph*.096;
        float side=.0049+.0085*rnd.w;
        w+=side*uv.x*R+(vec3(.002,.010+.016*b,.002)+dir*.005)*uv.y;
        rain*=2.14*(1.-ph);
    }else{
        w+=R*(.0021+.0015*b)*uv.x+vec3(.185,1.,.068)*uv.y*len;
        if(T>181.)w.x-=wind;
    }
    float z=length(eye-w);
    alpha=(.19+.46*b)*rain*smoothstep(.4,1.45,z)*exp(-.062*z);
    gl_ClipDistance[0]=w.y;
    gl_Position=VP*vec4(w,1.);
}"""
RAIN_FS = """#version 430
in float alpha;in vec2 uv;out vec4 o;
void main(){ float a=alpha*smoothstep(1.,.08,dot(uv,uv));
o=vec4(vec3(.84,1.02,1.24)*a,a); }"""

def weather(strength,front):
    def draw(s,cm,VP,eye,t,q):
        if eye[1]<0 or strength<.001: return
        if not hasattr(s,'e_rain'):
            prog=s.c.program(vertex_shader=RAIN_VS,fragment_shader=RAIN_FS)
            data=np.random.default_rng(80).random((102000,4),dtype='f')
            vao=s.c.vertex_array(prog,[(s.c.buffer(data.tobytes()),'4f/i','rnd')])
            s.e_rain=prog,vao
        prog,vao=s.e_rain
        s.put(prog,VP=VP.T,eye=tuple(eye),T=t,drift=front,storm=float(strength),
              wind=15.*sm(181,187,t))
        s.c.enable(mg.BLEND)
        s.c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
        s.main[1].depth_mask=False
        vao.render(mg.TRIANGLE_STRIP,vertices=4,instances=102000)
        s.main[1].depth_mask=True
        s.c.disable(mg.BLEND)
    return draw

# Write the water into the depth buffer at the end of the main pass. The
# reflection pass is kit's, so shadows, lens jitter and the reflected view
# all refer to the same shutter instant. The wave field is in metres.
WATER = """#version 430
uniform mat4 VP,iVP;
uniform sampler2D RB;
uniform float T;
uniform vec3 eye,Ls,Le,lp;
uniform vec4 boat, wave;
uniform vec3 impact[8];
in vec2 u;out vec4 o;
""" + kit.NZ2 + kit.zhi.SOFT + kit.FW[kit.FW.index('vec2 calm('):kit.FW.index('uniform float per,rk;')] + """
// 3c wake.glsl, namespaced because ep_c also injects scull on merge.
// World metres, +x forward. Return surface slope only. Evaluate fwidth in
// the caller, outside divergent control flow. Routes: 0 straight, 1 storm,
// 2 departure (clock = seconds from first motion), 3 short autumn crossing.
vec2 departureScull(vec2 p, vec2 hull, float speed, float clockS, int route,
           float rain, vec2 footprint){
    vec2 q=p-hull;
    float aft=-q.x-3.12;
    float px=max(footprint.x,footprint.y);
    if(speed<=.001 || aft>=10. || q.x>=3.48 || abs(q.y)>6.5 || px>=.29)
        return vec2(0.);
    float fine=1.-smoothstep(.027,.116,px);
    float broad=1.-smoothstep(.068,.29,px);
    float drive=min(1.,speed/1.2);
    float wet=clamp(rain,0.,1.);
    float chop=vn(p*vec2(3.6,5.1)+vec2(-.52,.23)*clockS);
    // A small pressure wave around the stem. Nothing along the gunwales.
    if(q.x>2.22){
        float arc=q.x-3.14+1.62*q.y*q.y+.073*(chop-.5);
        float cap=smoothstep(2.22,2.86,q.x)*(1.-smoothstep(3.22,3.48,q.x));
        return .031*drive*fine*cap*(.26+.74*chop)*exp(-24.*arc*arc)
             *sin(14.*arc)*normalize(vec2(1.,3.24*q.y));
    }
    if(aft<=-.32) return vec2(0.);
    float a=max(0.,aft);
    float age=a/max(.01,speed);
    float z=hull.y;
    float launch=1.;
    if(route==1){
        float passTime=clockS-age;
        z=-4.55+.35*smoothstep(173.,176.,passTime)-.61*smoothstep(182.,185.,passTime);
    }else if(route==2 || route==3){
        // Recover passage time at this x from the integral used in
        // depart()/outbound() or stream(). No wake before leaving the berth.
        float run=max(0.,p.x+3.12-1.2);
        float h=run/1.2+.75;
        if(run<.9){
            if(route==3) h=sqrt(2.5*run);
            else{
                float u=pow(run/1.8,1./3.);
                for(int i=0;i<3;i++)
                    u=clamp(u-(u*u*u*(1.-.5*u)-run/1.8)/max(.0001,u*u*(3.-2.*u)),0.,1.);
                h=1.5*u;
            }
        }
        age=max(0.,clockS-h);
        z=-6.75+2.2*(route==3?smoothstep(0.,2.97,h+1.9):smoothstep(0.,3.9,h));
        launch=route==3?min(h/1.5,1.):smoothstep(0.,1.5,h);
    }
    float y=p.y-z, side=y<0.?-1.:1.;
    float fade=drive*launch*smoothstep(-.32,.31,aft)*exp(-.205*age)
              *(1.-smoothstep(4.7,10.,a))*(1.-smoothstep(5.,9.,age));
    float arm=.20+.23*a+.15*(1.-exp(-1.35*a))+.009*a*a;
    float width=.14+.035*a;
    float radius=abs(y);
    float gate=smoothstep(.09,.44,radius);
    float drift=a-.58*(route>=2?1.2:speed)*clockS;
    float gust=vn(vec2(.91*drift+.31*y,1.6*y+.19*clockS));
    float broken=mix(.11,1.,smoothstep(.19,.72,.66*gust+.34*chop));
    broken*=mix(1.,.14+.86*smoothstep(.26,.76,chop),wet);
    // Two overlapping trains of curled, finite feathers. The window and
    // its derivative go to zero before each local phase wraps.
    vec2 slope=vec2(0.);
    for(int j=0;j<2;j++){
        float k=float(j);
        float u=fract(drift*(.74+.13*k)+.48*k+.18*side+.19*gust)-.5;
        float env=1.-smoothstep(.12,.5,abs(u));
        float r=(radius-arm+.11*(chop-.5))/width+2.7*u*u+.94*k-.38*gust;
        float ridge=sin(3.15*r+.6*gust)*exp(-.64*r*r);
        slope+=vec2(.27+.02*a-.48*u,side)*ridge*env*(1.-.36*k);
    }
    float inner=1.-smoothstep(.33*arm,arm+.19,radius);
    float crossWave=sin(6.7*drift+1.9*y*y+.72*gust)*inner;
    return fade*(.047*fine*gate*broken*slope
           +.013*broad*(.38+.62*gust)*(1.-.54*wet)*crossWave*vec2(1.,-.35*y));
}

float bell(float x){return exp(-x*x);}
vec2 drops(vec2 p,float t){
    vec2 n=vec2(0.);
    for (int j=0;j<2;j++) {
        float f=3.4+float(j)*2.1;
        vec2 g=p*f+float(j)*13.;vec2 c=floor(g);
        for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++){
            vec2 z=c+vec2(x,y);float h=hs(z);
            float ph=fract(t*(1.+h*.85)+h*37.);
            if(ph>.81)continue;
            vec2 d=(g-z-vec2(hs(z+7.),hs(z+14.)))/f;
            float r=length(d),m=(r-.20*ph)*105.;
            n+=d/max(r,.004)*sin(m)*exp(-.19*m*m-4.1*ph)*.38;
        }
    }
    return n;
}
void main(){
    vec4 H=iVP*vec4(u*2.-1.,1.,1.);
    vec3 d=normalize(H.xyz/H.w-eye);
    const float memory=0.;
    if(d.y>=-.0002 && memory==0.) discard;
    float D=eye.y/max(-d.y,.00021);
    if(D>105. && memory==0.)discard;
    D=mix(min(D,104.),min(D,14.+6.*u.y),memory);
    vec3 w=eye+d*D;
    vec4 cp=VP*vec4(w,1.);
    gl_FragDepth=cp.z/cp.w*.5+.5;
    gl_FragDepth*=1.-.13*memory;
    vec2 p=w.xz;
    float lod=1./(1.+D*.12);
    vec2 s=calm(p)*(.7+.3*lod)*wave.y;
    if(wave.x>.01 && D<23.)s+=drops(p,T)*wave.x*lod*smoothstep(23.,16.,D);
    // bow crest, Kelvin train, and the sharp divide behind the stern
    vec2 b=p-boat.xy;
    float trail=-b.x-1.65;
    float froth=0., cut=0.;
    // fine chop is dropped where a pixel can no longer hold it, or it lines up like corduroy
    vec2 fp=fwidth(p)*2.;
    float rnd=mix(vn(p*vec2(9.,19.)+vec2(-2.*T,.5*T)),.5,smoothstep(.35,.95,max(fp.x*9.,fp.y*19.)));
    vec2 p2=mat2(.92,.39,-.39,.92)*p;
    float fine=mix(vn(p2*vec2(45.,72.)-T*2.3),.5,smoothstep(.30,.90,max(fp.x,fp.y)*72.));
    float eddy=0.;
    if(boat.z>.001 && T<206.5) {
        float ragged=fbm(vec2(b.x*.9+3.,sign(b.y)*4.+T*.12))-.5;
        float side=abs(b.y)-.16-.29*trail-.55*ragged*smoothstep(.5,4.,trail);
        float side2=abs(b.y)-.32-.32*(2.35-b.x);
        float fade=smoothstep(-.8,1.,trail)*exp(-.085*max(0.,trail));
        float crest=bell(side*3.)*fade;
        float bow=bell(side2*4.2)*smoothstep(2.9,2.0,b.x)*smoothstep(-6.,2.,b.x);
        float x=.35*crest*sin(side*29.+rnd)+bow*.39*sin(side2*33.+rnd);
        x+=.12*sin(side*14.+rnd)*bell((side+.38)*1.4)*fade;
        s+=boat.z*(x+.12*(rnd-.5)*(crest+bow))*vec2(.39,sign(b.y));
        // foam breaks up and is gone a few lengths behind the stern; it never runs on as a drawn line
        float torn=smoothstep(.50,.74,fbm(p*vec2(1.7,3.1)+vec2(-.4*T,0.))+.30*(rnd-.5))*exp(-.24*max(trail,0.));
        float spray=smoothstep(.46,.72,fbm(p*vec2(2.6,4.2)-vec2(.9*T,0.)))*exp(-.50*max(1.6-b.x,0.));
        froth=boat.z*(crest*torn+bow*spray)*smoothstep(.34,.84,.66*rnd+.53*fine);
        cut=boat.z*smoothstep(-.75,.1,trail)*smoothstep(.15,-.6,side)*exp(-.085*max(trail,0.));
        s=mix(s,s*.43,cut);
    }
    // The zero marker is also ep_c.wake_water's splice point on merge.
    float facet=0.;
    if(T>=206.5){
        vec2 wakeSlope=departureScull(p,boat.xy,1.2*boat.z,T-206.5,2,wave.x,.5*fp);
        s+=wakeSlope;
    }
    if(T>=193.70833){
        // Very short, intermittent wavelets at the rocking waterline.
        // No emission or foam. Only the direction of the reflected ray changes.
        if(abs(b.x)<3.5 && abs(b.y)<2.7){
            for(int i=0;i<2;i++){
                float j=float(i);
                float phase=fract(.32*T+.034*sin(1.53*T)+.49*j);
                vec2 v=b-vec2(mix(-1.47,1.68,j),mix(-.62,.62,j));
                float r=length(v), e=r-1.34*phase;
                float env=smoothstep(0.,.12,phase)*(1.-smoothstep(.40,1.,phase));
                float slope=sin(41.*e)*bell(e*10.)+.35*sin(38.*e)*bell((e+.16)*10.);
                s+=.006*env*slope*v/max(r,.015)*(1.-smoothstep(.06,.22,max(fp.x,fp.y)));
            }
        }
    }
    if(T>=206.5){
        for(int i=0;i<8;i++){
            float age=T-impact[i].z;
            if(age<=0. || age>=1.32)continue;
            vec2 delta=p-impact[i].xy;
            float range_=length(delta);
            // Damped capillary train. Use both signs of the slope so the
            // reflected buildings bend in opposite directions either side.
            float edge=range_-.56*age;
            if(edge<-.30 || edge>.12)continue;
            float ripple=vn(p*6.7+vec2(.21,-.37)*T);
            float radius=edge+.023*(ripple-.5)+age*.015*sin(9.*delta.x+4.*delta.y);
            float spread=.092+.028*age;
            float train=sin(6.28*radius/spread)*bell((radius+.035)/spread)
                       +.23*sin(11.*radius/spread+ripple)*bell((radius+.113)/spread);
            float ring=smoothstep(0.,.07,age)*(1.-smoothstep(.58,1.32,age))
                      *exp(-.85*age)*mix(.35,1.,smoothstep(.22,.67,ripple));
            s+=.024*train*ring*delta/max(range_,.012);
        }
    }
    if(abs(wave.z)<50.) {
        float r=p.y-wave.z+.055*p.x+.045*sin(p.x*2.+T);
        eddy=bell(r*3.);
        if(T>204.) eddy*=smoothstep(204.48,205.79,T);
        s+=vec2(.09,1.)*(.24*sin(r*25.)+.072*sin(r*55.))*eddy;
        froth+=eddy*.73*smoothstep(.54,.92,rnd*.6+fine*.45);
    }
    vec3 N=normalize(vec3(-s.x,1.,-s.y));
    vec3 rd=reflect(d,N);
    vec2 q=u;
    float range=clamp(abs((boat.w-w.z)/min(-.08,rd.z)),.48,14.);
    vec3 pp=w+rd*range;
    vec4 C=VP*vec4(pp.x,-pp.y,pp.z,1.);
    q=C.xy/max(C.w,.01)*.5+.5;
    q=mix(u,q,smoothstep(.0,.075,min(min(u.x,u.y),min(1.-u.x,1.-u.y))));
    q=1.-abs(1.-abs(q));
    if(memory>0.) {
        vec2 flow=vec2(s.x*.56,s.y+.32*s.x);
        vec2 mr=u+clamp(flow,vec2(-.10),vec2(.10))*mix(vec2(.51,.67),vec2(.135,.129),wave.w);
        mr+=vec2(.004,.003)*sin(vec2(31.,122.)*u.y+vec2(1.6,2.3)*T+4.*rnd)*(1.-smoothstep(.18,.01,abs(u.y-.50)));
        mr+=.002*vec2(sin((u.y+T*.09)*131.+.9*sin(u.x*48.+T)),sin(u.x*24.+T*2.+u.y*162.));
        float still=smoothstep(210.8,212.34,T)*smoothstep(216.55,215.58,T);
        still*=bell((u.y-.51)*14.)*bell((u.x-.456)*14.);
        mr=mix(mr,u,.70*still);
        q=mix(q,1.-abs(1.-abs(mr)),memory);
    }
    q=soft(q,max(pp.y,0.));
    vec3 col=textureLod(RB,q,0.).rgb;
    float f=pow(1.-clamp(-dot(d,N),0.,1.),5.);
    float fres=mix(.58+.41*f,.98,wave.w);
    vec3 deep=mix(vec3(.020,.037,.044),vec3(.061,.053,.064),step(193.6,T));
    col=mix(deep*(.55+.67*fbm(p*1.1)),col,fres);
    col*=1.-.52*cut;
    // At the stone lip the water is too steep and aerated to hold a
    // specular image. A moving crest scatters amber from the lamp instead.
    float lap=0.;
    float bank=0.;
    float rainwash=smoothstep(188.23,188.63,T)*smoothstep(189.36,189.02,T);
    if(lap+bank+rainwash>0.){
        vec2 x=p-vec2(-1.71,-7.91);
        float distance=length(x*vec2(.57,1.));
        float wv=.16*fbm(x*vec2(2.3,9.)+vec2(T*.94,.63*T))+.043*rnd;
        float ray=distance+wv;
        float edge=ray-.098-.65*abs(T-206.31);
        float arc=(bell(edge*7.1)+.44*bell((edge-.26)*16.))*smoothstep(210.04,209.13,T);
        float broad=smoothstep(.19,.85,fbm(x*vec2(1.2,4.6)+s*3.1+vec2(.12*T,T*.48)));
        float gleam=smoothstep(.43,.85,fine*.53+.42*rnd+.14*broad);
        vec3 wash=mix(vec3(.029,.042,.060),vec3(.133,.164,.192),broad);
        wash+=mix(vec3(.43,.31,.19),vec3(.83,.86,.82),broad)*gleam*(.33+1.47*arc);
        wash+=vec3(.82,.316,.065)*arc*(.14+.39*broad)*lap;
        float lift=smoothstep(210.08,211.13,T);
        // The lamp stays visible as a broken warm streak through the chop.
        float rim=lift*(fbm(x*vec2(.83,1.34)+T*.62)-.49);
        float shelf=smoothstep(-2.2,-4.1,p.y-5.4*lift-.44*wv+1.8*rim);
        float ship=smoothstep(209.08,210.01,T)*smoothstep(-.64,1.85,p.x-boat.x+1.81-3.2*lift+.43*wv+2.5*rim);
        if(T>209.25){
            vec3 dir=vec3(lp.x,-lp.y,lp.z)-eye;
            vec3 lay=d*length(dir)-dir;
            float across=dot(lay.xz,normalize(vec2(dir.z,-dir.x)))+.27*(broad-.45)+.5*rim;
            float flare=bell(across*2.45)*bell((lay.y-.08)*1.49);
            wash+=vec3(.085,.084,.095)*lift*(.71+.65*broad);
            wash+=vec3(1.85,.66,.115)*flare*(.065+1.55*gleam)*smoothstep(209.25,209.94,T);
        }
        float cover=max(lap*shelf*(1.-ship),bank*smoothstep(-3.15,-4.1,p.y));
        cover=max(cover,rainwash);
        col=mix(col,wash,cover);
    }
    vec3 h=normalize(Ls-d);
    col+=Le*pow(max(dot(h,N),0.),580.)*.72*(1.-memory);
    // The broad golden band breaks into specular flecks on the wake.
    vec3 l=lp-w;
    vec2 diag=normalize(eye.xz-lp.xz);
    vec2 axis=vec2(dot(l.xz,vec2(-diag.y,diag.x)),dot(l.xz,-diag));
    float dd=length(eye.xz-lp.xz)*lp.y/(eye.y+lp.y);
    float glint=bell((axis.x+.18*s.x+.20*(rnd-.5))/(.17+.024*abs(axis.y)))*
            bell((axis.y-dd)/(.57+.37*dd))*(.06+1.41*smoothstep(.52,.88,rnd*.48+fine*.62));
    col+=vec3(1.24,.418,.058)*glint*smoothstep(1.,.27,D/max(length(eye-lp),.25))*smoothstep(0.,.29,D)*smoothstep(21.,9.,length(eye-lp));
    if(T>198.8 && T<205.1){
        float phase=smoothstep(198.8,200.1,T)*smoothstep(205.1,201.6,T);
        // the lamp lies on the water as one soft warm patch
        vec3 bulb=vec3(lp.x,-lp.y,lp.z)-eye;
        float rl=length(cross(bulb,d));
        col+=phase*(.35+.9*smoothstep(.34,.84,.67*fine+.41*rnd))*bell(rl/1.05)*vec3(.34,.15,.035);
    }
    col+=vec3(.74,.83,.88)*froth*(1.-.63*memory);
    if(memory>0.){
        vec2 plane=vec2((u.x-.5)*1.778, u.y);
        plane*=2.35/(1.68-u.y);
        plane.x+=T*.212+.26*sin(T*1.63);
        plane.y+=T*.277;
        vec2 drift=calm(plane);
        float fine=fbm(plane*vec2(7.3,21.7)+drift*7.);
        float foam=vn(plane*vec2(42.,126.)+fine*5.);
        float b=fbm(plane*vec2(1.44,3.1)+3.*drift);
        float field=smoothstep(.12,.43,abs(u.y-.46)+.17*(b-.6));
        vec3 haze=vec3(.026,.056,.077)*(.4+1.65*b);
        haze+=vec3(.17,.13,.079)*smoothstep(.57,.94,.82*fine+.26*foam);
        float over=smoothstep(-.17,-.052,d.y+.048*(fine-.52));
        haze+=vec3(.21,.195,.19)*over*(.32+.72*b+.14*fine);
        col=mix(col,haze,max(over,field*.94)*memory);
        float burst=0.;
        float seam=.458+.11*smoothstep(215.51,217.74,T);
        seam+=.12*(u.y-.49);
        float tear=bell((u.x-seam+.028*(fine-.47))*100.)*bell((u.y-.535)*7.);
        col+=vec3(1.08,.72,.55)*tear*0.*foam;
        float jet=abs(u.x-.49+.15*(u.y-.45))-.27*(u.y-.48)*burst+.18*(b-.54)+.06*(fine-.5);
        float trail=bell(jet*31.)*smoothstep(.43,.74,u.y);
        col+=burst*vec3(.85,.63,.42)*trail*smoothstep(.43,.76,fine*.65+foam*.48);
        col*=1.-.76*burst*smoothstep(.10,-.07,jet)*smoothstep(.41,.66,u.y);
        col+=mix(vec3(.22,.26,.33),vec3(.91,.58,.29),b)*.16*field*fine;
    }
    col=mix(air(col,w,eye),col,.72*wave.w);
    o=vec4(col,1.);
}"""

def surface(ob,light, speed=0., rain=.0, rough=1., front=100., deep=.0,zr=-8.5):
    def draw(s,cm,VP,eye,t,q):
        if eye[1]<=0: return
        storm = t < P14
        key = 'e_storm_water' if storm else 'e_water'
        if not hasattr(s,key):
            fs=ep_c.wake_water(WATER, storm=True) if storm else WATER
            p=s.c.program(vertex_shader=kit.VQ,fragment_shader=fs)
            setattr(s,key,(p,s.c.vertex_array(p,[])))
        p,a=getattr(s,key)
        if t>=P15:
            s.put(p,impact=floats.impacts())
        s.c.disable_direct(0x3000)
        s.rf[0].use(0)
        s.put(p,**cm,iVP=np.linalg.inv(VP).T,RB=0,
              lp=tuple(light),boat=(ob[0],ob[2],float(speed),float(zr)),
              wave=(float(rain),float(rough),float(front),float(deep)))
        a.render(vertices=3)
        s.c.enable_direct(0x3000)
    return draw
# Empty the stock water's drawing rectangle, retaining the mirror camera.
REFLECT=dict(wl=(110.,111.))

def gallery():
    wood,stone=[],[]
    for x in np.arange(9.,21.1,2.):
        wood.append(tube([(x,.45,3.12),(x,3.88,3.12)],.166,24))
        for y in (.72,3.58):
            wood.append(tube([(x,y-.065,3.12),(x,y,3.12),(x,y+.055,3.12)],[.173,.218,.172],16))
        stone.extend([box((x,.14,3.12),(.54,.54,.54)),box((x,.52,3.12),(.46,.27,.46))])
        for sign in (1,-1):
            wood.append(beam((x,3.19,3.12),(x+.68*sign,3.86,3.12),.09,.12))
    wood.append(box((15,3.89,3.12),(13.8,.27,.34)))
    wood.append(box((15,4.29,4.34),(14.,.15,4.8),-.16))
    wood.append(box((15,.70,4.65),(13.3,.24,3.28)))
    return [(np.concatenate(wood),81),(np.concatenate(stone),80)],[]

def surface_mesh(s,k,V):
    if k not in s.set_:
        data=V()
        b=s.c.buffer(np.column_stack((data,data[:,:3])).astype('f4').tobytes())
        s.set_[k]=(s.c.vertex_array(s.p[0],[(b,'3f 3f 3f','p','n','r')]),
                   s.c.vertex_array(s.d[0],[(b,'3f 24x','p')]))
    return s.set_[k]

def writing(s):
    if not hasattr(s,'e_ink'):
        s.e_ink=gong.ink(s,'人面桃花',rows=4,px=280)
    s.e_ink.use(8)

def near_paper(s,M):
    writing(s)
    v=surface_mesh(s,'e_lacquer',lambda:kit.F.umbrella(1.)[0])
    return [(s.umbmesh(1.)[1],9,M,True),(v,83,M,True,dict(CV=8))]

PAPER=umb((.13,2.28,-8.34),.29)['M']
# From inside the covered walk (gong._gallery, x 6 to 21): the boat goes away beyond the bridge, post after post passes the lens. Then a plain cut to the water at the landing.
WALK=[
 (181.1,20.3,2.42,-10.75, 28.0,.95,-4.6, .70,-2,9.6,.012),
 (181.65,19.5,2.41,-10.75, 28.2,1.0,-4.6, .66,-2,10.8,.014),
 (182.65,17.2,2.38,-10.72, 28.8,1.0,-4.7, .61,-1,13.2,.017),
 (183.6,14.4,2.35,-10.70, 29.8,.95,-4.8, .57,0,16.6,.019),
 (184.4,11.7,2.32,-10.68, 30.8,.92,-4.9, .55,0,20.,.018),
 (185.2,9.0,2.30,-10.66, 31.6,.90,-4.9, .54,0,23.3,.018)]
CUT13=185.
TRACK=[
 (185.0,4.9,.66,-2.5, -.5,-.45,-5.0, .74,1,6.0,.006),
 (186.3,4.2,.52,-3.3, -1.1,-.75,-5.4, .75,0,4.6,.005),
 (187.4,2.9,.48,-4.5, -2.1,-.95,-5.8, .74,-4,3.6,.0045),
 (188.34,1.24,.56,-5.5, -2.9,-1.0,-6.1, .72,-9,2.94,.004),
 (189.08,-.90,1.02,-6.76, -1.24,-.08,-7.91, .67,-8,1.5,.006),
 (189.54,-1.34,2.54,-7.03, -1.91,1.47,-8.18, .65,1,1.71,.007),
 (189.79,-1.12,2.89,-7.58, -1.02,2.304,-8.29,.535,6,1.26,.006),
 (189.99,-.75,2.74,-7.61, -.49,2.012,-8.12, .566,11,.97,.004),
 (190.72,-.106,2.55,-7.46, .10,2.09,-8.11, .62,8,.79,.004),
 (191.66,.214,2.52,-7.61, .118,1.97,-7.97, .60,-5,.65,.003),
 (192.69,.250,2.23,-7.57, .135,1.86,-7.87, .57,-7,.49,.0025),
 (193.42,.262,2.20,-7.58, .142,1.87,-7.88, .55,-5,.46,.0022),
 (193.84,.266,2.19,-7.585, .144,1.873,-7.883, .545,-4,.45,.0021)]

def s13(s,t):
    d=camera(t,WALK if t<CUT13 else TRACK)
    pal=kit.mixpal(STORM,SPRING,sm(187.,193.8,t)*.89)
    pal['fogK']=.010+.005*sm(185,189,t)
    ob=V3(29.14+1.27*(t-P13),0,-4.2-.61*sm(182,185,t))
    M,I=quay(s)
    if t<189.73:
        M+=setpieces(s,'bridge',bridge)+setpieces(s,'houses',riverside)
        M+=boat(s,ob,t,she=1.)+landscape(s,t,False)
    M+=near_paper(s,PAPER)+figure(s,'he',HE,t,.32)
    d.update(pal=pal,things=M,inst=I,umbs=[],sc=(max(0.,min(22.,(186.9-t)*5.)),1,-6),
             sr=10.-6.*sm(187,190,t),sub=words(181.,193.),water=REFLECT,
             draw=[gong.water_light(lamp(ob),1.),surface(ob,lamp(ob),1.,.36,.89),
                   weather(.22*sm(188.1,185,t),-20.)])
    return d

# Every free blossom has a landing site, speed, phase and axis. Advance on
# the GPU from the time of contact, backwards while falling, then advect
# with the surface. The boat parts an existing raft, it never erases a strip.
PETV="""#version 430
uniform mat4 VP;
uniform vec3 eye;
uniform vec3 stern;
uniform float T;
in vec4 r;in vec4 a;
out vec3 w,N;out vec2 uv;out vec4 E;
void main(){
    E=a;
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float t=T-193.68;
    int id=gl_InstanceID;
    bool stone=id<6300;
    bool newfall=id>=79000;
    float age=t-(newfall? .79+4.8*r.w+1.5*a.x:-3.);
    bool late=id>=99000;
    if(late)age=t-5.41-10.88*a.y;
    float pre=max(0.,-age);
    float life=clamp(pre*2.,0.,1.);
    float k=r.x*6.28318;
    float yaw=k*5.+pre*(2.6+4.*a.x);
    float pitch=life*(a.z*2.+1.94*sin(3.*pre+k));
    vec2 p=vec2((r.y-.5)*24.-.35,-7.93+r.z*16.);
    if(late)p=vec2((r.y-.5)*21.,-7.13+r.z*18.);
    float h=.002;
    float v=.015+.010*a.y;
    if(stone) {
        float i=floor(a.w*6.);
        p=vec2((r.y-.5)*4.39,-8.014-.34*i-.276*r.z);
        h=.055+.18*i;
        if(i<.5 && p.x<-.42 && p.x>-2.04 && p.y>-8.26)v=0.;
    }else{
        vec2 flow=vec2(.13*sin(p.y*3.+t*.71+k*.06)+.042*t,.02*sin(p.x*5.+t*.56)+.003*t);
        p+=flow*min(max(age,0.),1.);
        if(!newfall) {
            // Netlike drifts with open channels in between
            float z=.45*sin(p.x*.78+sin(p.y*1.7))+.33*sin(3.*p.y+p.x*.75)+.24*cos(p.x*3.+p.y*.88);
            v*=mix(.02,1.,smoothstep(.15,.49,a.x*.53+z+.2))*smoothstep(11.8,8.,abs(p.x));
            v*=smoothstep(8.,6.,p.y);
        }
        if(!newfall && id>=51000){
            p=vec2(r.y*12.4-6.4,-7.72+4.21*r.z)+flow;
            p+=vec2(.41*sin(p.y*3.1+p.x*.2),.68*sin(.75*p.x+1.05*p.y)+.38*cos(1.15*p.x));
            float crest=smoothstep(6.9,2.6,abs(p.x+.24+.8*sin(p.y*1.1)+.5*sin(p.y*2.7+1.)))*smoothstep(-2.76,-4.64,p.y);
            v=(.013+.012*a.y)*crest;
        }
        h+=.0008*a.y;
        if(newfall) {
            p+=vec2(-.71*pre+.37*sin(2.8*pre+k)+.41*sin(k+2.1*pre+p.y*1.25),.29*cos(pre*2.+k))*life;
            h+=pre*(1.21+1.33*a.w)+.15*(1.-cos(pre*3.));
            v*=late?1.25:1.14;
            if(late)v*=smoothstep(10.55,7.6,abs(p.x))*smoothstep(11.,7.,p.y);
        }
        vec2 d=p-stern.xz;
        float left=-d.x;
        float off=abs(d.y);
        float last=1.-smoothstep(2.,3.6,d.x);
        float reach=.95+.34*max(0.,left-1.9);
        float open=last*smoothstep(reach+1.1,.0,off)*smoothstep(1.5,0.,pre);
        float curl=sin(p.x*3.4+T*1.6+2.*d.y);
            p.y+=open*sign(d.y)*(.86+.16*curl+.18*a.w)*smoothstep(3.3,1.,d.x);
        p.x+=open*.15*cos(T*2.+p.y*4.);
        float fly=stern.y*exp(-3.*(d.x-2.56)*(d.x-2.56))*smoothstep(1.,.1,off);
        p.y+=sign(d.y)*fly*(.27+.39*a.z);
        h+=fly*(.10+.53*r.w*r.w);
        pitch+=fly*6.;
        v*=smoothstep(-7.979,-7.93,p.y);
        float keep=length((p-vec2(-1.72,-7.953))*vec2(1.,1.47));
        v*=smoothstep(.205,.51,keep);
        {float wx=p.x+1.+.95*sin(p.y*.83+.6)+.55*sin(p.y*1.9+p.x*.5+2.)+.8*(a.z-.5);v*=mix(.31,1.,smoothstep(1.2,4.6,abs(wx))+.15);}
        v*=smoothstep(.15,.71,distance(eye,vec3(p.x,h,p.y)));
        if(T>=206.45){
            float rim=abs(p.y+4.55)-.28*max(0.,left-1.65)-.14;
            float bore=smoothstep(.0,1.,left-1.42)*smoothstep(206.55,209.64,T);
            p.y+=sign(p.y+4.55)*bore*.52*exp(-rim*rim);
            v*=1.-.93*smoothstep(.42,-.14,rim)*bore;
        }
    }
    if(T>207.3 && !stone && !(id>=79000 && id<79310)){
        // Out on the open water the blossom is strewn by the current: long
        // broken streamers that thin away, with no edge anywhere.
        if(a.z>.45){p.x+=(p.x+2.)*1.55*a.x;p.y=mix(p.y,-7.6+(p.y+7.6)*1.35,a.x);}
        vec2 g=p+vec2(-.10*(T-207.3),0.);
        float warp=1.7*sin(g.x*.17+.9)+1.1*sin(g.x*.41-g.y*.23);
        float band=.5+.5*sin(g.y*.92+warp);
        float knot=.5+.5*sin(g.x*.63+1.4*sin(g.y*.8+.4*warp)+2.);
        float far_=max(abs(p.x-2.)/25.,(p.y+7.9)/19.);
        float dens=clamp(.16+1.25*band*(.45+.55*knot)-.80*far_*far_-.12,0.,1.);
        dens=max(dens,.85*smoothstep(-7.1,-7.75,p.y)*(1.-smoothstep(9.,18.,abs(p.x))));
        v*=smoothstep(-.06,.06,dens-fract(a.y*7.31+a.w*3.17))*mix(1.,.82,a.w);
    }
    // Carried by the deck after contact. Keep to flat boards forward of
    // the window, inside the gunwale and short of the mooring coil.
    if(id>=79000 && id<79310){
        vec2 local=vec2(-.69+r.y*2.59,(r.z-.5)*1.04);
        float htime=max(T-206.5,0.);
        float base=.222+.013*sin(2.5*htime)*smoothstep(0.,2.,htime);
        p=stern.xz+local+vec2(-.26,.042)*pre;
        h=base+.0005*a.y+pre*(1.21+1.33*a.w);
        v=(.014+.010*a.y)*smoothstep(.06,.38,length(vec3(p.x,h,p.y)-eye));
        v*=smoothstep(.05,.20,abs(local.y+.12))*.71+.29;
    }
    vec3 X=vec3(cos(yaw),0.,sin(yaw));
    vec3 Z=vec3(-X.z,0.,X.x)*cos(pitch)+vec3(0.,sin(pitch),0.);
    N=cross(Z,X);
    w=vec3(p.x,h,p.y)+v*(X*.76*uv.x+Z*uv.y+N*(.24*uv.x*uv.x+.07*uv.y*uv.y));
    gl_Position=VP*vec4(w,1.);
    gl_ClipDistance[0]=w.y;
}"""
PETF="""#version 430
uniform mat4 LV;uniform sampler2DShadow SM;
uniform vec3 eye,Ls,Le;
in vec3 w,N;in vec2 uv;in vec4 E;out vec4 o;
"""+kit.NZ2+"""
void main(){
    float y=.5+.5*uv.y;
    float width=sqrt(max(.0,1.-uv.y*uv.y))*(.62+.39*y);
    if(abs(uv.x)>width || y>.93+.59*abs(uv.x))discard;
    vec3 n=normalize(N);
    vec3 sh=(LV*vec4(w,1.)).xyz*.5+.5;
    float vis=texture(SM,vec3(sh.xy,sh.z-.00059));
    vec3 color=mix(vec3(.64,.103,.186),vec3(.975,.64,.71),smoothstep(-.14,.93,y));
    color=mix(color,vec3(.98,.82,.78),E.z*E.z*.75)*(.73+.29*E.w);
    float l=dot(Ls,n);
    color*=Le*(max(l,0.)+.54*max(-l,0.))*vis+upC*.22;
    color*=.95+.05*sin(uv.x*43./(.32+y));
    o=vec4(air(color,w,eye),1.);
}"""
def flowers(pos,speed,air=True):
    def draw(s,cm,VP,eye,t,q):
        if not hasattr(s,'e_raft'):
            p=s.c.program(vertex_shader=PETV,fragment_shader=PETF)
            a=np.random.default_rng(82).random((115000,8),dtype='f')
            s.e_raft=p,s.c.vertex_array(p,[(s.c.buffer(a.tobytes()),'4f 4f/i','r','a')])
        p,v=s.e_raft
        s.put(p,**cm,SM=3,stern=(pos[0],float(speed),pos[2]))
        v.render(mg.TRIANGLE_STRIP,vertices=4,instances=115000 if air else 79000)
    return draw

OFFSET=V3(-2.98,2.45,3.5)
def tip(x,z):
    a=np.arccos(np.clip(np.cos(1.02)-math.hypot(x,z)*.36/.9752,-1,1))
    y=-.9752*(math.sin(a)-math.sin(1.02))/.36-.014*abs(math.sin(14.*math.atan2(z,x)))**.8*((a-1.02)/.36)**1.5
    return PAPER[:3,:3]@V3(x,y,z)+PAPER[:3,3]+OFFSET
def twig_point(k):
    return tip(-.175+.355*k,.769+.057*math.sin(4.6*k)-.115*k)
def flower_head():
    # A macro flower is only a few millimetres from the plane of focus.
    # Each petal cups independently, with a nick in its edge and fine veins.
    V=[]
    for i in range(5):
        def leaf(u,v):
            a=i*math.tau/5+.035*math.sin(5*i)
            c,b=math.cos(a),math.sin(a)
            p=2*v-1.
            x=.06+u*(.946+.043*math.sin(8*i))-.096*u**6*np.exp(-p*p*24)
            z=.54*p*np.sin(.062+3.05*u)**.58
            y=.026+.30*u**1.54+.096*p*p*u+.077*np.sin(5*i+u*4.8)*u+.025*np.sin(8*p)*u*u
            return np.stack([x*c-z*b,y,z*c+x*b],-1)
        V.append(grid(leaf,19,15))
    for i in range(17):
        angle=2.4*i
        d=V3(math.sin(angle),0.,math.cos(angle))*(.09+.16*((i*7)%17)/17)
        y=V3(0,.50+.21*(i%7)/7,0)
        q=d+y
        V.append(tube([d*.17,q*.52,q,q+.023*nz(y),q+.05*nz(y),q+.074*nz(y)],
                      [.013,.012,.010,.032,.033,.007],7))
    return np.concatenate(V)

def close_bloom(s,swing):
    v=surface_mesh(s,'e_macro',flower_head)
    if not hasattr(s,'e_buds'):
        s.e_buds=[]
        for base in (twig_point(1.),tip(.095,.798),twig_point(.275)):
            for i,d in enumerate([(.19,.74,.72),(-.87,.64,-.10),(.14,.71,-.61)]):
                d=nz(V3(*d))
                u=nz(np.cross(d,[.1,.3,1.]))
                A=place(base+d*.001)
                A[:3,:3]=np.stack([u,d,np.cross(u,d)],1)*(.023-.0046*i)
                s.e_buds.append(A)
    return [(v,82,swing@a,True) for a in s.e_buds]

def twig():
    W,F=[],[]
    r=np.random.default_rng(873)
    trunk=np.stack([twig_point(k) for k in np.linspace(0.,1.,37)])
    W.append(tube(trunk,np.linspace(.011,.002,37),12))
    W.append(tube([tip(.035,.721),tip(.058,.75),tip(.095,.798)],[.004,.003,.0015],8))
    base=trunk[0]
    main=np.array([base,base+[-.18,.086,-.16],base+[-.44,.15,-.31],
        base+[-.76,.23,-.32],base+[-1.11,.34,-.72],base+[-1.39,.37,-1.17],
        base+[-1.7,.59,-1.75],base+[-1.74,.52,-2.53],[-4.47,3.64,-9.92],[-4.38,1.18,-11.94]])

    # Avoid the straight, jointed silhouette of a low resolution limb.
    # Interpolate the centre line, then split off successively finer spurs.
    main=np.vstack([main,[-4.42,.38,-11.98],[-4.59,-.18,-12.02]])
    def interpolate(J):
        v=np.linspace(0,len(J)-1,len(J)*6,endpoint=False)
        i=v.astype(int)
        f=(v-i)[:,None]
        p,q=J[i],J[i+1]
        a=.5*(q-J[np.maximum(0,i-1)])
        b=.5*(J[np.minimum(i+2,len(J)-1)]-p)
        return np.vstack([p+f*(a+f*(3*(q-p)-2*a-b+f*(2*(p-q)+a+b))),J[-1]])
    path=interpolate(main)
    z=np.linspace(0.,1.,len(path))
    rad=.011+.137*z**1.44
    path+=np.stack([np.sin(z*37.)*rad,np.sin(z*73.)*rad*.38,np.sin(z*46.)*rad*.63],1)
    W.append(tube(path,rad*(1.+.076*np.sin(z*86)+.03*np.sin(z*32)),15))
    side=[]
    for j in range(14,65,2):
        h=path[j]
        heading=nz(path[j-2]-h+r.normal(0.,.24,3))
        if heading[2]<-.2: heading[1]+=.56
        if j>37: heading[1]+=.42
        d=heading*r.uniform(.44,1.45)
        arm=interpolate(np.array([h,h+.34*d+r.normal(0,.055,3),
                                  h+.76*d+r.normal(0,.075,3),h+d+[0,.14,.07]]))
        W.append(tube(arm,np.geomspace(rad[j]*.66,.004,len(arm)),9))
        for k in (10,15,21,len(arm)-1):
            start=arm[k]
            end=start+.28*d+r.normal(0,.16,3)+[.01,.12,.025]
            mid=(start+end)*.5+r.normal(0.,.043,3)
            W.append(tube([start,mid,end],[.0071,.004,.0015],6))
            side.append(end)
            side.append(mid)
    flower_model,small=trees.flower(),trees.flower_far()
    for j in range(2,39+len(side)):
        if j>=39:
            b=side[j-39]
        else:
            b=path[r.integers(5,55)]
            d=r.normal(0,.19,3)
            d[1]+=.08
            c=np.array([b,b+d*.4+r.normal(0,.026,3),b+d*.81,b+d])
            W.append(tube(c,[.007,.006,.004,.0018],7))
            b=c[-1]
        for i in range(9 if j<39 else 6):
            a=b+r.normal(0,.034,3)
            W.append(tube([b,a],[.0014,.0008],5))
            d=nz(r.normal(0,.64,3)+[0,.64,.61])
            u=nz(np.cross(d,[.1,.3,1.]))
            M=np.stack([u,d,np.cross(u,d)],1)*r.uniform(.014,.024)
            v=flower_model.copy() if j<39 else small.copy()
            v[:,:3]=v[:,:3]@M.T+a
            v[:,3:]=nz(v[:,3:]@M.T)
            F.append(v)
    return [(np.concatenate(W),81),(np.concatenate(F),11)],[]

def approach(t):
    f=max(0.,200.-t)
    d=f-.82 if f>1.64 else f*f/3.28
    return V3(1.2-.94*d,0.,-6.75+2.20*sm(0.,4.6,f))

def depart(t):
    h=max(t-206.5,0.)
    # The bow always faces +x, including when clock(t) decreases.
    u=min(h/1.5,1.)
    d=1.2*(max(h-1.5,0.)+1.5*(u**3-.5*u**4))-2.54*sm(10.4,16.12,h)
    return V3(1.2+d,.013*math.sin(2.5*h)*sm(0,2,h),-6.75+2.2*sm(0,3.9,h))

def aboard(s,p,t,who='both'):
    """Side by side on the open foredeck, small, seen as two strokes of ink. Nobody climbs into the cabin."""
    p=np.asarray(p,float)
    if who=='she': return figure(s,'she',p+(2.02,.215,.08),t,-2.15)      # looking back at the landing
    return figure(s,'he',p+(1.50,.215,-.06),t,.95)+figure(s,'she',p+(2.02,.215,.08),t,.80)
ALONE=dict(lean=(0.,.08),reach=1.04)

def aloft(t,p,eye):
    p=np.asarray(p,float)
    return gong.held('he',p+(1.50,.215,-.06),.95,t,eye,lean=(.04,.26),reach=1.09,spin=.31+.05*math.sin(t*.84))

def spring_pier(s,t):
    M,I=quay(s,True)
    M+=landscape(s,t,True)+setpieces(s,'houses',riverside)
    M+=setpieces(s,'bridge',bridge)
    M+=gong.birds(s,t,197.,(-12.,5.9,-14.),(7.,6.2,-18.),n=11)
    return M,I

def held(t,eye):
    return gong.held('he',HE,.94,t,eye,spin=.31+.05*math.sin(t*.84),**ALONE)

# Red to red: from the paper of the umbrella to the same umbrella on the boat, and then one slow, level way back. No swing, no roll.
FALL=[
 (193.6,-2.42,3.22,-3.62, -2.44,2.30,-4.42, .50,0,1.20,.004),
 (193.9,-2.10,3.27,-3.42, -2.18,2.25,-4.42, .52,0,1.35,.005),
 (194.8,-.90,3.52,-2.30, -1.36,1.95,-4.50, .60,0,2.85,.008),
 (196.0,1.00,3.86,-.05, -.40,1.40,-4.80, .72,0,5.6,.011),
 (197.4,3.20,4.14,2.75, .45,1.05,-5.95, .82,0,9.6,.013),
 (199.2,5.60,4.40,5.60, .95,.95,-7.1, .90,0,13.8,.014),
 (201.0,7.10,4.75,7.30, .90,1.00,-7.3, .90,0,16.1,.015),
 (202.6,6.90,4.25,5.20, 1.30,1.15,-7.6, .86,0,14.0,.014),
 (203.9,5.60,3.95,1.60, 1.80,1.50,-8.6, .80,0,10.6,.011),
 (204.9,4.20,3.80,-1.90, 2.10,2.00,-10.6, .72,0,9.0,.008),
 (205.7,3.12,3.40,-5.20, 2.20,2.35,-12.4, .62,0,7.4,.005),
 (206.5,2.24,2.75,-8.70, 1.72,2.46,-13.15, .54,0,4.45,.003),
 (207.2,1.95,2.56,-9.10, 1.62,2.47,-13.15, .54,0,4.0,.003)]

def s14(s,t):
    d=camera(t,FALL)
    p=approach(t)
    M,I=spring_pier(s,t)
    b,j=blossoms(s,t)
    M+=b
    I+=j
    company,U,light=live_cast(s,t,p)
    M+=company
    speed=1.-sm(198.43,200.,t)
    d.update(pal=SPRING,expo=.86,things=M,inst=I,umbs=U,sub=words(193.,206.),water=REFLECT,
             sc=(0,1,-7.7),sr=7.8,draw=[gong.water_light(light,1.),
             floats.draw,surface(p,light,speed,.021,
             .42-.29*sm(205.1,206.48,t),100.)])
    return d

# The last character is sunk into the real tread. Its edge at z=-7.98
# and the y=.053 capping course come from ferry3.place().
def single_petal(u,v):
    # Sample with cosine spacing to keep the wet curled lip smooth at 1:1.
    a=.5-.499999*np.cos(u*math.pi)
    b=2.*v-1.
    r=np.sqrt(4.*a*(1.-a))*(.55+.55*a)
    x=.81*b*r+.09*np.sin(a*3.)
    y=r*(.28*b*b+.038*np.sin(8.*b)*b*b+.03*np.cos(5.*a))+.22*(a-.5)**2+.03
    z=(a-.5)*2.-.115*a**12*np.exp(-b*b*r*r*63.)
    return np.stack([x,y,z],-1)

def punctuation(s,t):
    writing(s)
    k=sm(205.96,206.53,t)
    lift=max(0.,math.sin(k*math.pi))
    center=V3(-1.710+.009*math.sin(k*4.),.004+.051*k+.057*lift,-7.881-.19*k)
    M=place(center,.47+.63*k,rz=.21*lift,rx=.31*lift,k=(.022,.009,.028))
    pet=surface_mesh(s,'e_dot',lambda:grid(single_petal,79,55))
    step=surface_mesh(s,'e_tread',lambda:grid(lambda u,v:
        np.stack([4.539*u-2.2695,.05323+u*0.,-7.98-.34*v],-1),2,2))
    return [(pet,82,M,True),(step,84,I4,False,dict(CV=8))]

LOOK=[
 (205.7,3.12,3.40,-5.20, 2.20,2.35,-12.4, .62,0,7.4,.005),
 (206.5,2.24,2.75,-8.70, 1.72,2.46,-13.15, .54,0,4.45,.003),
 (207.2,1.95,2.56,-9.10, 1.62,2.47,-13.15, .54,0,4.0,.003),
 (207.95,.95,2.70,-8.10, .35,2.42,-13.15, .63,0,5.1,.004),
 (208.65,.20,3.20,-5.90, -.55,2.15,-13.0, .70,0,7.2,.005),
 (209.4,.50,3.55,-3.20, .05,1.70,-10.2, .75,0,7.0,.006),
 (210.2,1.70,3.62,-.20, 2.60,1.00,-7.2, .80,0,7.6,.007),
 (211.1,4.8,3.75,4.0, 7.4,.90,-5.5, .87,-2,10.2,.008),
 (212.4,12.2,4.75,8.6, 6.2,1.35,-5.7, .88,-2,16.,.010),
 (213.8,18.4,5.30,10.6, 7.6,1.60,-5.9, .89,-1,21.2,.011),
 (215.2,21.5,4.85,10.5, 10.0,1.40,-5.8, .93,1,22.,.012),
 (216.4,20.5,4.05,9.7, 11.0,.70,-5.3, 1.00,3,19.,.013),
 (217.35,16.9,3.10,8.1, 9.9,-.30,-4.75, 1.08,3,15.,.013),
]

# One scene for both sides of the cut between the two render jobs.
FREEZE, RED, WIDEN = 218.70, 219.19, 220.70
LOCK = np.array([5.,3.85,2.6, 11.85,.85,-4.55, .65,0.,.008])
POST = (12.65, 2.48, -7.40)

def clock(t):
    """Song seconds -> departure seconds. Integrate a smooth speed change."""
    if t <= FREEZE:
        return t
    if t <= RED:
        return FREEZE
    if t >= 232.:
        return P15
    # 1 s at 2x, then 1 s easing to cruise. The ramp averages the two speeds.
    cruise = (FREEZE-P15-3.)/(232.-RED-1.5)
    x = t-RED
    u = min(1.,max(0.,x-1.))
    return FREEZE-2.*x+(2.-cruise)*(u**3-.5*u**4+max(0.,x-2.))

def scene_stage(s):
    # Stage.frame normally passes shutter time to shadows, both world passes
    # and hence every material (sway, lamp flicker, paper, sky, water).
    # Adapt just this Stage instance. Other shots have no departure_time.
    if not isinstance(s,kit.Stage) or hasattr(s,'_departure_clock'):
        return
    cast,world,put = s.cast,s.world,s.put
    def shadow(k,q,L,t):
        return cast(k,q,L,q.get('departure_time',t))
    def view(fb,VP,eye,t,q,*args):
        return world(fb,VP,eye,q.get('departure_time',t),q,*args)
    def uniforms(program,**kw):
        # Final-pass grain only. Leave wt/wt2 (the sung words) on song time.
        if program is s.pp and 'T' in kw and FREEZE <= kw['T'] < 232.:
            kw['T'] = clock(kw['T'])
        put(program,**kw)
    s.cast,s.world,s.put = shadow,view,uniforms
    s._departure_clock = True

def lamp_post():
    x,y,z=POST
    oak=[tube([(x,-.6,z),(x,2.96,z)],[.107,.074],14),
         beam((x-.12,2.95,z),(x+.66,2.95,z),.092,.09),
         beam((x,2.58,z),(x+.36,2.94,z),.059,.06),
         tube([(x+.43,y+.22,z),(x+.43,2.96,z)],.012,8)]
    for h in (.48,.56,2.88):
        oak.append(tube([(x,h,z),(x,h+.045,z)],.116,14))
    shade=kit.lathe([(.082,-.25),(.16,-.20),(.194,-.08),(.194,.08),
                     (.16,.20),(.082,.25)],1,1,24)
    shade[:,:3]+=(x+.43,y,z)
    for h in (y-.25,y+.25):
        oak.append(tube([(x+.43,h-.023,z),(x+.43,h+.023,z)],.105,12))
    return jia.merge([(9,np.concatenate(oak)),(98,shade)]),[]

def crown_tips():
    # Keep F's historic 9000 indices for other shots. For the departure
    # intersect that sample with the same live-tree mask as F.orchard.
    from types import SimpleNamespace
    import film3_f as F
    _,flowers,ends,mask=F.grove_data(SimpleNamespace())
    ids=np.random.default_rng(7).permutation(len(flowers))[:len(ends)]
    return ends[mask[ids]]

# Shared floats already own the eight impacts. Never duplicate their rows.
HITS=floats.HITS

# A render job has one population. Use the same environment for e and f.
PETALS=os.environ.get('PETALS','half').strip().lower()
if PETALS not in ('full','half'):
    raise ValueError('PETALS must be full or half')

def channel(r,n):
    # Vary both ends along the current. The two overlapping populations
    # must not disclose their rectangular sampling bounds in perspective.
    x=r.uniform(-8.,22.,n)
    shoal=r.random(n)<.59
    x[shoal]=r.uniform(-3.,19.,shoal.sum())
    z0=-8.06+.35*np.sin(.79*x)+.21*np.sin(2.34*x)+r.normal(0.,.19,n)
    z1=np.where(shoal,1.85+1.25*np.sin(.65*x),10.4+.62*np.sin(.94*x))
    z=z0+(z1-z0)*r.random(n)
    z+=r.normal(0.,.45,n)*ease((z+2.)/3.)
    x+=r.normal(0.,.92,n)+1.08*np.sin(1.77*z)+.54*np.cos(3.71*z+.12*x)
    hit=r.uniform(209.9,220.35,n)
    hit[::2]=r.uniform(212.5,216.95,len(hit[::2]))
    return x,z,hit,r.uniform(2.7,4.35,n)

def patches(r,n):
    # Loose groups of eddies, each with its own aspect, heading and mass.
    # No clipping to bands: thin out probabilistically at the sailing lane.
    m=72
    bx=r.uniform(-7.,22.8,m)
    bank=r.choice(4,m,p=(.39,.24,.23,.14))
    bz=np.choose(bank,[-7.64,-1.56,9.90,3.6])+r.normal(0.,.42,m)
    bz+=r.normal(0.,np.choose(bank,[.15,.80,.74,1.94]))
    # Some eddies linger in the shelter of the landing and moored craft.
    bx[:6]=[.5,5.8,9.5,16.,12.7,8.]
    bz[:6]=[-7.5,-7.2,-7.9,-7.55,-1.37,-.83]
    wide=r.uniform(.27,1.27,m)
    deep=wide*r.uniform(.26,.82,m)
    weight=wide*deep*np.choose(bank,[2.4,1.2,1.3,.34])*r.uniform(.28,1.4,m)
    theta=r.normal(0.,.45,m)
    # Tiny attached knots, gaps and outliers break up the large pools.
    parent=np.repeat(np.arange(m),r.integers(6,23,m))
    j=len(parent)
    dx,dz=r.normal(0.,.77,(2,j))
    scatter=r.uniform(.13,.62,j)
    mass=weight[parent]*scatter*r.uniform(.15,1.4,j)
    groups=[]
    left=n
    while left:
        count=2*left+256
        knot=r.choice(j,count,p=mass/mass.sum())
        g=parent[knot]
        u=(dx[knot]+scatter[knot]*r.normal(size=count))*wide[g]
        v=(dz[knot]+scatter[knot]*r.normal(size=count))*deep[g]
        cs,sn=np.cos(theta[g]),np.sin(theta[g])
        x=bx[g]+u*cs-v*sn
        z=bz[g]+v*cs+u*sn
        z+=.18*np.sin(3.4*x+.9*z)+.09*np.cos(6.8*x-2.2*z)
        x+=.20*np.sin(4.9*z+.8*x)
        lone=r.random(count)<.017
        x[lone]=r.uniform(-7.,23.,lone.sum())
        z[lone]=r.uniform(-8.7,11.6,lone.sum())
        holes=np.sin(4.4*x+1.6*z)+np.cos(5.7*z-1.9*x)+.57*np.sin(9.5*x+7.1*z)
        prob=ease((abs(z+4.55)-1.48)/1.08)*ease((z+8.95)/.65)*ease((11.97-z)/.82)
        prob*=np.where(lone,1.,ease((holes+1.12)/1.48))
        keep=np.flatnonzero(r.random(count)<prob)[:left]
        groups.append((x[keep],z[keep],g[keep]))
        left-=len(keep)
    x,z,g=map(np.concatenate,zip(*groups))
    time=np.linspace(P15,FREEZE,245)
    passed=np.interp(x,[depart(t)[0]-3.24 for t in time],time)
    # Broad overlapping releases, with a few late clouds in mid-turn at lock.
    hit=211.75+.47*(passed-P15)+r.normal(0.,.73,m)[g]+r.normal(0.,1.24,n)
    late=r.random(n)<.21
    hit[late]=r.uniform(216.1,221.2,late.sum())
    return x,z,np.maximum(hit,r.uniform(210.4,211.5,n)),r.uniform(3.1,5.9,n)

@lru_cache(maxsize=1)
def seeds():
    tips=crown_tips()
    # Canal-facing shoots. The bridge is crossed only after touching water.
    tips=tips[(tips[:,0]<24.)&(tips[:,1]>2.36)&(tips[:,2]>-13.2)]
    r=np.random.default_rng(21550)
    half=PETALS=='half'
    n=68000 if half else 148000
    x,z,hit,span=(patches if half else channel)(r,n)
    x-=1.4*np.logaddexp(0.,(x-23.8)/1.4)
    # Only the shared river owns the through-bridge drift and the eight ring-producing petals.
    # Jitter the upwind search independently for each flight. Draw from
    # many neighbouring flowers so a clump never traces a single filament.
    src=np.empty((n,3))
    ix=np.floor(x+r.normal(-1.18,1.86,n)).astype(int)
    iz=np.floor(z+r.normal(.0,2.3,n)).astype(int)
    cell=ix*128+iz
    order=np.argsort(cell)
    for group in np.split(order,np.flatnonzero(np.diff(cell[order]))+1):
        i=group[0]
        dist=(tips[:,0]-ix[i]-.5)**2+(tips[:,2]-iz[i]-.5)**2
        near=np.argpartition(dist,104)[:104]
        src[group]=tips[r.choice(near,len(group))]
    reach=np.hypot(x-src[:,0],z-src[:,2])
    span=np.minimum(span+.146*reach,hit-P15-r.uniform(.08,.72,n))
    size=r.uniform(.018,.037,n)
    # A second, permanent set of later arrivals. Use 3c's own layout,
    # footprint and one-time contact bake. No recirculation at the stern.
    valid,events=floats._passage(x,z,hit)
    valid &= (z>=-7.72)&(z<=11.44)&(x>=-16.)&(hit>P15)
    pigment=r.random((n,4))
    if half:
        # Break up the dense fall in front of the stair. Choose once at
        # release, keeping the same flights through impact and rewind.
        stair=ease((6.-x)/3.)*ease((x+6.)/3.)*ease((215.5-hit)/2.)
        valid &= np.random.default_rng(3701).random(n) >= .58*stair
    out=np.column_stack((x,z,hit,size,src,hit-span,events,pigment))[valid].astype('f4')
    out.setflags(write=False)
    return out

def ease(u):
    u=np.clip(u,0.,1.)
    return u*u*(3.-2.*u)

def petal_state(t,p,rows):
    """Exact instance payload (xyz, radius, azimuth, pitch, two pigments)."""
    t=np.float32(t)
    x,z,hit,size,sx,sy,sz,release=rows[:,:8].T
    span=hit-release
    phase=6.283185*rows[:,12]
    c,d=rows[:,14:16].T
    age=t-hit
    u=np.clip(-age/span,0.,1.)
    # u=1 at the exact branch tip, u=0 on contact. A variable glide
    # speed, eddies and short stalls are evaluated from age, never advanced.
    flight=(1.-u)*span
    swing=phase+flight*(2.2+2.8*c)
    spin=phase*2.3+flight*(3.5+3.8*d)
    env=4.*u*(1.-u)
    k=ease(u+env*(.125*(d-.74)+.032*np.sin(swing)))
    gust=np.sin(.61*x+.29*z+.83*(t-206.5))
    slip=.38*gust+.23*(c-.35)+(.19+.28*d)*np.sin(swing)+.17*np.cos(spin)
    X=x+(sx-x)*k
    X+=env*slip*ease((24.4-X)/1.28)
    Z=z+(sz-z)*k+env*((.23+.24*c)*np.cos(swing)+.18*np.sin(spin))
    level=.005+.001*np.sin(phase)
    # A soft lift away from the twig, with small, uneven pauses on descent.
    Y=level+(sy-level)*u+env*(.18*np.sin(swing+.6)+.09*np.cos(spin)+u*(.48+.44*d))
    # The last swing flattens onto the same bob and tilt as the water.
    angle=phase+(1.18+2.63*d)*flight+.84*np.sin(swing)+.44*np.sin(spin)
    pitch=ease(-age*2.8)*(.65*np.cos(phase)+(1.3+2.8*c)*(flight-span)+1.16*np.sin(spin))
    wet=age>=0.
    if wet.any():
        settled=rows[wet]
        X[wet],Y[wet],Z[wet]=floats.water_state(float(t),settled)[:,:3].T
        stern,gain=settled[:,10:12].T
        arc=np.sin(np.pi*np.clip((t-stern)/17.,0.,1.))**2
        angle[wet]+=(.047+.082*settled[:,13])*age[wet]+.16*gain*arc
    wake=rows[:,11]*np.exp(-.67*abs(t-rows[:,10]))
    wake*=ease((t-rows[:,10])/.24)
    pitch+=(.028+.046*wake)*np.sin(2.3*np.maximum(age,0.)+phase)
    X,Y,Z=(np.where(u==1.,a,b) for a,b in ((sx,X),(sy,Y),(sz,Z)))
    return np.column_stack((X,Y,Z,size,angle,pitch,c,d)).astype('f4',copy=False)

RAIN_PETALS="""#version 430
uniform mat4 VP;
uniform vec3 eye,ship;
uniform float T;
uniform bool sparseRain;
""" + kit.VS[kit.VS.index('vec3 sway('):kit.VS.index('vec3 cloth(')] + """
in vec4 centre,turn;
out vec3 w,N;out vec2 uv;out vec4 E;
vec2 projectPoint(vec3 p){
    vec4 v=VP*vec4(p,1.);
    return .5+.5*v.xy/max(v.w,.001);
}
void main(){
    vec3 pos=centre.xyz;
    pos+=sway(pos,T)*smoothstep(.05,1.7,pos.y);
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    E=turn;
    float yaw=turn.x, pitch=turn.y;
    vec3 X=vec3(cos(yaw),0.,sin(yaw));
    vec3 Z=vec3(-X.z,0.,X.x)*cos(pitch)+vec3(0.,sin(pitch),0.);
    N=cross(Z,X);
    float size=centre.w;
    // Soft margins for both lyric placements. Protect the silhouette only
    // for airborne petals between the boat and lens, never mask the wake.
    float airOnly=smoothstep(.01,.38,pos.y);
    if(airOnly>0.){
        vec2 screen=projectPoint(pos);
        float edge=min(abs(screen.x-.094),abs(screen.x-.900));
        float column=(1.-smoothstep(.023,.132,edge))*(1.-smoothstep(.22,.40,abs(screen.y-.51)));
        size*=1.-.81*column*airOnly;
        vec2 a=projectPoint(ship+vec3(-2.85,.73,0.));
        vec2 b=projectPoint(ship+vec3(2.06,1.39,.08));
        vec2 D=(b-a)*vec2(1.778,1.);
        vec2 v=(screen-a)*vec2(1.778,1.);
        float along=clamp(dot(v,D)/max(dot(D,D),.0001),0.,1.);
        float gap=length(v-along*D);
        float r=length(D)*(.20+.06*along);
        float mask=1.-smoothstep(r*.65,r*1.54+.001,gap);
        size*=1.-.94*mask*airOnly;
        if(sparseRain){
            float keep=smoothstep(.94,.99,turn.z);
            size*=1.-airOnly*(1.-keep)*(1.-smoothstep(2.2,6.4,distance(pos,eye)));
        }
        size*=mix(1.,smoothstep(.54,1.48,distance(pos,eye)),airOnly);
        size*=1.-smoothstep(4.2,6.6,pos.y)*.48;
    }
    w=pos+size*(X*.76*uv.x+Z*uv.y+airOnly*N*(.24*uv.x*uv.x+.07*uv.y*uv.y));
    gl_Position=VP*vec4(w,1.);
    gl_ClipDistance[0]=w.y;
}"""

def rain_petals(s,cm,VP,eye,t,q):
    if not hasattr(s,'e_rain_petals'):
        program=s.c.program(vertex_shader=RAIN_PETALS,fragment_shader=PETF)
        buf=s.c.buffer(reserve=len(seeds())*32,dynamic=True)
        vao=s.c.vertex_array(program,[(buf,'4f 4f/i','centre','turn')])
        s.e_rain_petals=program,buf,vao
        s.e_rain_stamp=None
    program,buf,vao=s.e_rain_petals
    p=q['ship']
    stamp=(t,*p)
    if s.e_rain_stamp!=stamp:
        # Keep unreleased rows on their actual tree. Once released a row
        # stays in the draw through impact and for its entire wet lifetime.
        rows=seeds()
        moving=rows[rows[:,7]<np.float32(t)]
        if len(moving): buf.write(petal_state(t,p,moving).tobytes())
        s.e_air_count=len(moving)
        s.e_rain_stamp=stamp
    s.put(program,**cm,SM=3,ship=tuple(p),sparseRain=PETALS=='half')
    if s.e_air_count: vao.render(mg.TRIANGLE_STRIP,vertices=4,instances=s.e_air_count)

NIGHT=palette('spring',skA=(.19,.205,.32),skB=(.038,.067,.156),
    glow=(.59,.35,.24),sun=(-.94,.14,-.27),sunE=(1.26,.84,.64),
    skyE=(.31,.43,.74),fr=.32,m1=(.12,.145,.26),m2=(.15,.17,.30),
    fogK=.0092,fogM=.80,upC=(.29,.37,.61),dnC=(.081,.091,.16),sprd=.072)

def setup_camera(t):
    if t<215.5:
        return camera(t,LOOK)
    return dict(eye=LOCK[:3],at=LOCK[3:6],fov=LOCK[6],roll=0.,ap=LOCK[8])

# Same grip phases, damped hull and hanging-lamp pivot as 3c's live_cast.
def boat_pose(t, p, berth=False):
    """World-space corrections for hull/deck/passenger, hanging lamp, light."""
    p = np.asarray(p, float)
    def roll(u):
        return .010*sin(1.71*u+.68)+.0045*sin(2.86*u-.4)
    def pitch(u):
        return .0028*sin(1.53*u+.2)+.0016*cos(2.35*u)
    heave = .009*sin(1.77*t)+.004*cos(3.08*t+.67)
    origin = p+[0. if berth else floats.surge(t),heave,0.]
    boat = kit.place(origin, floats.yaw(t), pitch(t), roll(t))@kit.place(-p)
    # Bamboo crook ends 48 cm above the lantern. Leave a short delay
    # between the water motion and the pendulum, both on the same clock.
    pivot = p+[gong.LAMP[0],1.60,gong.LAMP[2]]
    pendulum = kit.place(pivot, rz=-2.6*pitch(t-.31)+.010*sin(2.36*t+.62),
                         rx=-1.35*roll(t-.38)+.007*sin(2.02*t))
    lamp = boat@pendulum@kit.place(-pivot)
    light = (lamp@np.r_[p+gong.LAMP,1.])[:3]
    return boat, lamp, light


def sleeve_paper(t, torso, white=False, paired=False):
    """Use the actual folded cuff of gong.tiny, in deck or quay space.
    The bamboo handle spans 0.98..1.13 m below the hub. With two
    passengers he holds near its heel, she holds near the top."""
    if paired:
        cuff, reach = ((.063,.995,.18),.985) if white else ((-.027,1.064,.18),1.108)
    else:
        cuff, reach = ((.029,1.05,.18),1.10) if white else ((-.025,1.05,.18),1.04)
    grip = (torso@np.array([*cuff,1.]))[:3]
    phase = 1.76 if white else .18
    u = t-P15
    gust = .56*sin(1.15*u+phase)+.32*sin(1.87*u+.43+phase)+.12*cos(3.9*u-phase)
    lean = radians(4.46+.68*gust+.21*sin(2.72*u+phase))
    bearing = -.64+.29*sin(.85*u+phase)+.13*cos(1.92*u-.8*phase)
    if paired:
        bearing = (-1.78 if white else 2.46)+.14*sin(.85*u+phase)+.05*cos(1.92*u)
    elif not white:
        bearing -= .42
    axis = V3(sin(lean)*cos(bearing),cos(lean),sin(lean)*sin(bearing))
    hand = .045*sin(1.25*u+phase)+.022*cos(2.44*u+.57*phase)
    lag = .033*sin(1.15*(u-.24)+phase)+.016*sin(1.87*(u-.24)+.43+phase)
    spin = (.4 if white else (-.105 if paired else .31))+hand+lag
    return kit.axis_umb(grip+axis*reach,axis,spin,1.,2. if white else 0.)


def umbrellas(t,p,boat,poses=None):
    # Standalone callers without a Stage need only the standing poses.
    if poses is None:
        poses = []
        for g,feet,yaw in [(0,HE,.94),(1,p+[2.02,.215,.08],-2.15)]:
            sway = .003*sin(t*1.73)
            rest = place(feet,yaw,k=(.945,.947,1.) if g else 1.)
            poses.append(rest@place((sway,.004*sin(t*1.95+g),0),.014*sin(1.45*t),
                                    -.55*sway,.008*sin(t+.5)))
    red = sleeve_paper(t,poses[0])
    white = sleeve_paper(t,poses[1],True)
    white['M'] = boat@white['M']
    return [red,white]


def live_cast(s,t,p,berth=False):
    hull, lamp, light = boat_pose(t,p,berth)
    he = figure(s,'he',HE,t,.94)
    she = aboard(s,p,t,'she')
    things = [(v,m,(lamp if m==52 else hull)@M,*tail)
              for v,m,M,*tail in boat(s,p,t)+she]
    papers = umbrellas(t,p,hull,(he[0][2],she[0][2]))
    return things+he,papers,light


def departure(s,t,d,sub,berth=False):
    """t is already mapped. d and sub are the only song-time inputs."""
    scene_stage(s)
    p=depart(P15 if berth else t)
    dark=sm(214.8,218.75,t)
    # Use the exact spring set of the original s16, including the outer
    # canal, willows and the orchard's own instance masks. No second quay.
    import film3_f as F
    M=F.architecture(s,night=True,west_lamp=.55)+landscape(s,t,True)
    I=F.woods(s,False)+F.batch(s,'orchard',lambda:F.orchard(s))[1]
    M+=gong.birds(s,t,197.,(-12.,5.9,-14.),(7.,6.2,-18.),n=11)
    M+=setpieces(s,'post',lamp_post)
    company,U,light=live_cast(s,t,p,berth)
    M+=company
    speed=0. if berth else sm(206.5,208.,t)
    pal=kit.mixpal(kit.mixpal(SPRING,POOL,sm(207.8,210.73,t)),NIGHT,dark)
    d.update(departure_time=t,ship=p,pal=pal,expo=.86+.14*sm(206.58,208.58,t),
        things=M,inst=I,umbs=U,sub=sub,water=REFLECT,
        sc=(p[0]*.56,1,-6.),sr=9.,burn=.68+.43*dark,
        draw=[gong.water_light(light,.68,t)]+([] if berth else [rain_petals])+
             [floats.draw,surface(p,light,speed,0.,.13+.38*speed)])
    return d

def with_rain(q):
    """Add the same later flights to an ep_c.s15 scene before the cut."""
    if rain_petals not in q['draw']:
        q['draw'].insert(q['draw'].index(floats.draw),rain_petals)
    return q

def s15(s,t):
    return departure(s,clock(t),setup_camera(t),words(206.,219.))

def alignment(t,d):
    # Find a gap through the bow, keeping the moon gate in the mirror.
    x=t-212.4
    theta=1.075-.067*x
    f=V3(math.cos(theta),0.,math.sin(theta))
    E=HE+f*(12.4-.62*x)
    E[1]=1.30+.10*math.cos(t*.9)+.05*x
    k=sm(210.10,212.21,t)*sm(217.06,215.54,t)
    d['eye']=lerp(d['eye'],E,k)
    d['at']=lerp(d['at'],HE+V3(1.35+.10*x,-.12+.02*x,.05),k)
    d['fov']+=(.66-d['fov'])*k
    d['focus']=lerp(d['focus'],HE+V3(.25,.6,0.),k)

def canopy():
    # Hanging peach over the far bank, with loose sprays close to the lens.
    W,S,F=sets.grove([(-12.15,.65,10.4,1.74,8,1.25),
            (-9.45,.4,7.85,1.28,5,.28),(14.43,.38,2.83,1.49,13,2.3),
            (15.89,.5,5.60,1.91,8,-.6)],near=True)
    return [(W,22),(box((16.4,.15,5.7),(4.8,.90,7.84)),80),(box((-12.5,.15,10.14),(8.,.92,6.1)),80)],[(trees.flower_far(),F,21)]

def blossoms(s,t):
    M,I=s.set('e_peaches',canopy)
    return [(v,m,I4,True) for v,m in M],list(I)

# A handful of eddies very close to the water lens. They go out of focus
# on either side of the reflected figures. The parting wake pushes them to
# its margins. The near surface and the reflected city have different depths.
RAFT_VS="""#version 430
uniform float T;uniform vec2 lens;
in vec4 r;in vec4 a;
out vec2 uv;
out vec4 tint;
out float blur;
void main(){
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float t=T-212.5;
    float k=smoothstep(209.05,210.75,T)*smoothstep(219.,218.27,T);
    float flow=.23*t+.041*t*t;
    float x=mod(r.x*9.+flow,9.)-4.5;
    float z=.73+r.y*5.2;
    float side=.26*sin(z*2.65+x*2.52+T*.34)+.13*cos(x*6.-T*.79);
    float mass=smoothstep(.0,.24,side+.44*(a.w-.67));
    z+=side+.043*sin(T*1.76+r.w*6.);
    float depth=z+1.14;
    float h=1.30-2.34/depth;
    float away=smoothstep(215.46,216.84,T);
    float slice=.64*away*(.89+.21*side)*smoothstep(.94,.3,h);
    x+=sign(x)*slice*smoothstep(2.2,.0,abs(x));
    vec2 center=vec2(x*.86/depth+.5,h);
    float size=mix(.003,.028,a.y*a.y)*k*(.35+.65*mass);
    size*=smoothstep(.06,.23,abs(h-.51)+.3*abs(center.x-.5));
    size*=smoothstep(.11,.25,abs(h-.51)+.25*abs(center.x-.5))*.85+.15;
    size*=smoothstep(.04,.82,z-.55)*smoothstep(6.1,4.95,z);
    float an=r.z*31.+.34*T+.42*sin(1.71*T+a.z*4.);
    vec2 off=mat2(cos(an),sin(an),-sin(an),cos(an))*vec2(uv.x*.65,uv.y);
    blur=.06+.36*smoothstep(2.4,1.,z);
    off.y*=.45+.19*sin(T*2.83+17.*a.z);
    vec2 jitter=lens*(1./depth-.23);
    vec2 v=center+off*vec2(.93,1.77)*size/depth+jitter;
    gl_ClipDistance[0]=1.;
    gl_Position=vec4(v*2.-1.,0.,1.);
    tint=vec4(mix(vec3(.32,.046,.114),vec3(.96,.63,.70),a.x)*(.67+.4*r.w),.75*k);
}"""
RAFT_FS="""#version 430
in vec2 uv;in vec4 tint;in float blur;out vec4 o;
void main(){
    float d=length(uv*vec2(1.-.12*uv.y,1.));
    float k=smoothstep(.97,.81-blur,d)*tint.a;
    o=vec4(tint.rgb*k*mix(.5,1.3,.5+.5*uv.y),k);
}"""
def flotilla(s,cm,VP,eye,t,q):
    if t<216.9 or eye[1]<=0: return
    if not hasattr(s,'e_float'):
        p=s.c.program(vertex_shader=RAFT_VS,fragment_shader=RAFT_FS)
        o=np.random.default_rng(914).random((2680,8),dtype='f')
        s.e_float=p,s.c.vertex_array(p,[(s.c.buffer(o.tobytes()),'4f 4f/i','r','a')])
    p,v=s.e_float
    offset=VP@np.r_[q['eye'],1.]
    s.put(p,T=float(t),lens=(float(offset[0]),float(offset[1])))
    s.c.enable(mg.BLEND)
    s.c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    s.main[1].depth_mask=False
    v.render(mg.TRIANGLE_STRIP,vertices=4,instances=2680)
    s.main[1].depth_mask=True
    s.c.disable(mg.BLEND)

import ep_b, ep_c
# The merged departure's lazy seeds() reads this module variable. Keep
# the same density on both sides of 215.5, even with no environment flag.
PETALS = 'half' if ep_c.HALF else 'full'
SHOTS = [(P12, s12),(P13, s13),*[(a, ep_b.s14) for a in (P14, *ep_b.CUTS)],(P15, ep_b.s15 if hasattr(ep_b,'s15') else ep_c.s15),(215.5, s15)]
if __name__ == '__main__':
    run(SHOTS, sys.argv[1:])
