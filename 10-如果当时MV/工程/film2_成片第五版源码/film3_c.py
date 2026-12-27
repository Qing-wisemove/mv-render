"""06 · The rain arrives over the lotus.  07 · The boat leaves without the red umbrella."""
import sys
import math
from math import pi, sin, cos
import numpy as np
import kit
from pathlib import Path
if 'mat_c.glsl' not in kit.EXTRA:
    kit.EXTRA.append('mat_c.glsl')
import sets
import gong
import hero
from kit import (V3, nz, rot, place, mg, I4, box, grid, tube, beam, sm, key,
                 mixpal, lerp, run, PAL)

FIRST, CUT, END = 1543/24, 1848/24, 2141/24
HE = V3(0., .22, -8.52)
HUB = V3(0., 2.06, -8.40)
START = HE+[.55,0,0]
DIR = V3(sin(.15),0,cos(.15))
WINTER = dict(PAL['winter'], skyE=V3(.93,.97,1.06)*1.62)
DUSK = dict(WINTER, skA=V3(.45,.55,.64), skB=V3(.20,.29,.40),
    sun=nz(V3(.56,.165,-.8)), glow=V3(.54,.35,.18),
    upC=V3(.48,.56,.64), dnC=V3(.17,.22,.25), m1=V3(.24,.31,.36), m2=V3(.46,.535,.56),
    skyE=V3(.69,.865,1.03), sunE=V3(2.92,2.18,1.51), fr=.28, fogM=.64,
    fogK=.0061, snowy=0., moss=.45, expo=.94)

def curve(t, path):
    return key(t,*path)

def cached(s, name, gen):
    k=('film3_c',name)
    if k not in s.set_:
        s.set_[k]=gen()
    return s.set_[k]

def words(a, x=.06, y=.34, h=.43, light=0):
    return dict(a=a,x=x,y=y,h=h,light=light,bed=3.66 if a in (64.36,67.54,70.75) else 2.52,tone='winter')

def last_line(s):
    k=('c','last_line')
    if k not in s.txt_:
        tex,a,b,r=s.text(84.92)
        s.txt_[k]=(tex,a,90.5,r)          # hero.sung carries it on after the cut
    # Follow the clean patch of plaster between the moving bough and the crest.
    u=sm(86.77,87.53,s.t0)
    return words(k,x=.157+.093*u,y=.578-.095*u,h=.296,light=0)

def rig(t):
    """Use the locked roll, grip and yaw right back through the rain."""
    mat=hero.Hero.umat(None,hero.Hero.act(None,t)['A'])
    k=1.-sm(78.05,82.,t)
    mat[:3,:3]=rot(-.10*k,0,.255*k)@mat[:3,:3]
    mat[:3,3]=HUB+[0,.098*k,0]
    return mat

def bank(s):
    """Continue the masonry beyond the landing in the opening wide shot."""
    def build():
        stone=[box((0,.44,-23),(58,.98,19.2))]
        plaster,wood=[],[]
        for sign in (-1,1):
            x=sign*43.82
            stone.append(box((sign*44.,.419,-21.57),(30.,1.04,23.04)))
            stone.append(box((sign*44.,.40,-9.90),(31.9,1.3,.5)))
            plaster.append(box((x,2.475,-13.38),(33.7,3.15,.36)))
            wood.append(box((x,4.11,-13.2),(33.68,.16,.62)))
            for side in (-1,1):
                wood.append(beam((x-16.84,4.244,-13.2+side*.26),
                        (x+16.84,4.244,-13.2+side*.26),.57,.20))
            for u in np.arange(24.,48.,.17):
                wood.append(tube([(sign*u,4.50,-13.14),(sign*u,4.20,-12.72)],.038,6))
        return [(s.mesh(np.concatenate(P)),m,I4,True)
                for P,m in ((stone,3),(plaster,5),(wood,9))]
    return cached(s,'bank',build)

def landing(s,k,close=False):
    # Only the first five meshes and the orchard belong to this side of the canal.
    # Keep the wooded far bank out of the flight through the lotus.
    D,I=gong.du(s,'winter' if close else 'autumn')
    import lian
    out=list(D[:5])+bank(s)+lian.hang(s,'winter' if close else 'autumn')
    if close and k>0.:
        out.extend((v,m,place((0,-.17*(1-k),0)),b) for v,m,_,b in D[5:7])
    return out,([] if close else I[-1:])

def stream(t):
    """Stop at 70.7. Cross the channel first, then accelerate along +x."""
    dock=sm(67.65,70.72,t)
    u=max(0.,t-80.15)
    v=max(0.,u-1.9)
    travel=1.2*(v*v/3 if v<1.5 else v-.75)
    bend=sm(0.,2.97,u)
    q=V3(1.2-(1-dock)*5.5+travel,0.,-6.75+2.20*(1-dock+bend))
    q[1]=(.012*sin(3*t)+.007*cos(1.63*t))*(1-sm(70.,70.72,t)+sm(80.15,80.85,t))
    return q

def players(s,t,boat,close=False):
    lean=place(HE+[0,.013,0],rz=.058,rx=-.051,k=(1.,.958,1.))@place(-HE)
    a=[(v,m,lean@M,b) for v,m,M,b in gong.tiny(s,'he',HE,.0,t)]
    if close:
        return a
    # constant walking speed with eased start and stop, four 45 cm steps
    d=.65*max(0.,t-77.)
    h=.10
    if d<h:
        d=d*d/(2*h)
    elif d<1.8:
        d-=h*.5
    elif d<1.8+h:
        d=1.8-(1.8+h-d)**2/(2*h)
    else:
        d=1.8
    foot=START+DIR*d+(boat-[1.2,0,-6.75] if t>=80.15 else 0.)
    foot[1]+=(.013+.015*sm(.02,.13,d))*(1-sm(1.17,1.34,d))
    girl=gong.tiny(s,'she',foot,.15+1.18*sm(80.13,82.5,t),t,d)
    a.extend((v,73,M,b) for v,m,M,b in girl)
    return a

def beads(s):
    def build():
        # Share the actual scalloped edge, not an idealised circle.
        c=kit.F.umbrella(1.)[0].reshape(21,224,6,6)[-1,:,1,:3]
        out=[]
        rnd=np.random.default_rng(507)
        for j,p in enumerate(c):
            def f(u,v):
                rad=(.00084+.00127*rnd.random())*(1.38 if j%8==4 else 1.)
                a=2*pi*v
                return p+np.stack([np.cos(a)*np.sin(pi*u),
                        (.21-u)*(2.1+3*rnd.random()),np.sin(a)*np.sin(pi*u)],-1)*rad
            out.append(grid(f,7,9))
        return s.mesh(np.concatenate(out))
    return cached(s,'rim',build)

# The last dolly move uses the locked shot's exact sampling (including the
# shutter, shadow depth, seed and lens jitter). Reuse this stage's context,
# framebuffers and accumulation. No disk reads of pictures or frame blending.
class SnowLens(hero.Hero):
    def __init__(self,s):
        self.c=s.c
        self.sh=s.sh
        self.p=[s.c.program(vertex_shader=hero.VSX,fragment_shader=hero.FSX)]
        self.d=[s.c.program(vertex_shader=hero.VSX,fragment_shader=hero.FDX)]
        self.pbg=s.c.program(vertex_shader=hero.VQ,fragment_shader=hero.FBG)
        self.sky=s.c.vertex_array(self.pbg,[])
        self.pf=s.c.program(vertex_shader=hero.VS2,fragment_shader=hero.FF)
        self.nf=420000
        self.vf=s.c.vertex_array(self.pf,[(snow_buffer(s),'3f 4f/i','o','e')])
        st,sn,wall,wood,ring,tr,ts,_,_=sets.ferry_arr()
        m=self.mesh
        self.both=[(m(v),k) for v,k in ((st,3),(wall,5),(wood,9),(ring,23),(tr,22))]
        self.win=[(m(sn),1),(m(ts),26)]
        self.he=[(m(v),k) for v,k in zip(kit.robe(False),(7,24))]
        self.ribs=m(hero.ribs())
        self.field=m(hero.snowfield())
        self.paper=m(kit.F.umbrella(1.)[0])
        self.white=s.white

    def expose(self,s,cm,VP,eye,t,q):
        # Near / far in the locked pass are 2 cm and 140 metres.
        VP=VP.copy()
        VP[2]=VP[3]*(140.02/139.98)
        VP[2,3]-=.04*140./139.98
        c=self.c
        c.disable_direct(0x3000)
        action=self.act(t)
        things,U=self.things(0,t,action)
        lv=self.cast(0,np.asarray(cm['Ls']),t,action,(things,U))
        s.main[1].use()
        c.enable_only(mg.NOTHING)
        self.put(self.pbg,iVP=np.linalg.inv(VP).T,eye=tuple(eye),spring=0,sun=tuple(hero.SUN))
        self.sky.render(vertices=3)
        c.enable_only(mg.DEPTH_TEST)
        c.enable_direct(0x3000)
        self.sh[0][0].use(3)
        self.white.use(5)
        self.white.use(6)
        s.cpl.use(15)
        p=self.p[0]
        info=dict(VP=VP.T,eye=tuple(eye),T=float(t),spring=0,sun=tuple(hero.SUN),
                  Ls=cm['Ls'],Le=cm['Le'],LV=lv.T,VSS=14,CPL=15,lian=3.,tk=hero.TK,laden=1.)
        self.put(p,**info,SM=3,TX=5,WH=6,where=0,ttm=(0.,0.),
                 Ui=np.linalg.inv(U).T,Uo=1.,wet=1.,phen=0.,dry_=0.)
        for v,m,M,_ in things+[(self.paper,6,U,False)]:
            self.put(p,mat=m,M=M.T)
            v[0].render()
        self.flakes(s.main,info,2.*math.tan(q['fov']*.5)/s.H,q['ct'])

def snow_buffer(s):
    def build():
        r=np.random.default_rng(2)
        n=420000
        a=np.column_stack([r.uniform(-13,13,n),r.uniform(0,12,n),9.-35*r.random(n),r.random((n,4))])
        return s.c.buffer(a.astype('f4').tobytes())
    return cached(s,'flakes',build)

def prepare(s):
    """Optional preload for a shared Stage. All meshes stay on its GL context."""
    # Bring in the matching lens when building this set, so switching at
    # frame 2136 incurs no extra geometry build in the middle of the push.
    return cached(s,'locked',lambda:SnowLens(s))

def locked(s,t):
    lens=prepare(s)
    ct=s.t0
    tau=ct+.90*(t-s.t0)
    h=hero.shot(tau)
    def draw(s,cm,VP,eye,t,q):
        lens.expose(s,cm,VP,eye,tau,q)
    axis=nz(h['at']-h['eye'])
    h['focus']=h['eye']+axis*(h['focus']/(axis@axis))
    return dict(h,things=[],inst=[],pal=WINTER,umbs=[],ct=ct,draw=[draw])

def flakes(s,cm,VP,eye,t,q):
    def build():
        return s.c.vertex_array(s.pf,[(snow_buffer(s),'3f 4f/i','o','e')])
    va=cached(s,'snow',build)
    c=s.c
    target=s.main if eye[1]>0 else s.rf
    target[1].depth_mask=False
    c.enable_only(mg.DEPTH_TEST|mg.BLEND)
    c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    s.put(s.pf,**dict(cm,T=float(s.t0)),px=2*math.tan(q['fov']*.5)/s.H,
          amt=float(sm(85.28,87.8,t)),fall=(.62,-2.3,0.),org=(0.,0.,0.),
          dry=(9000.,9000.,0.,0.),dryY=0.)
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=420000)
    target[1].depth_mask=True
    c.enable_only(mg.DEPTH_TEST)

NOISE=kit.NOISE[:kit.NOISE.index('vec3 fogc')]

# The defocused point of the lamp travels up one wet rib.
SPARK="""#version 430
in vec2 u;out vec4 o;uniform float T;
"""+NOISE+"""
void main(){
    vec2 p=(u-.5)*vec2(1.77778,1.);
    float dt=T-84.375;
    float def=exp(-abs(dt)*12.);
    vec3 g=vec3(0.);
    for(int i=0;i<22;i++){
        float j=float(i);
        vec2 off=vec2(hs(vec2(j,2.))-.5,hs(vec2(j,13.))-.5);
        float s=hs(off*27.);
        float r=(.006+.21*def)*(.42+.72*s);
        vec2 xy=p+(.6+1.52*dt)*off;
        float d=length(xy)/r;
        float shine=(1.-smoothstep(.51,1.06,d))*(.36+.67*s)*(1.-.52*exp(-d*d*2.));
        g+=vec3(1.,.52+.28*s,.22)*shine;
    }
    float r=length(p);
    float fire=exp(-3.3*r/(.045+def));
    g+=vec3(1.,.594,.243)*(1.15*fire+pow(def,2.)*(1.6+1.6*fire));
    float wet=smoothstep(.09,.8,def);
    o=vec4(g*.58*min(1.,def*6.),wet*.84);
}"""

def glow(s,cm,VP,eye,t,q):
    if eye[1]<0.:
        return
    c=s.c
    if q.get('water'):
        resolve(s,cm,VP,q)
    p,va=program(s,'flare',kit.VQ,SPARK)
    c.disable_direct(0x3000)
    c.enable_only(mg.BLEND)
    c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    s.put(p,T=float(t))
    va.render(vertices=3)
    c.enable_only(mg.DEPTH_TEST)
    c.enable_direct(0x3000)

# Broken silver line between the two surfaces as the water begins to run
# along the newly exposed side of the hull. Include the pressure wave off the bow.
RILLS_V="""#version 430
uniform mat4 VP;uniform vec3 boat;uniform float T;
out vec2 uv;out float intensity;
"""+NOISE+"""
void main(){
    float j=float(gl_InstanceID);
    vec2 r=vec2(hs(vec2(j*.819,.47)),hs(vec2(j*.17,1.94)));
    float a=hs(vec2(j*.29,77.1));
    float b=hs(vec2(j*.912,-12.1));
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float v=fract(T*1.36+r.y);
    vec2 p;
    float g=0.;
    vec2 longAxis;
    if(j<750.){
        float x=r.x*3.08-.91+.145*v;
        float z=-7.907+.023*sin(7.*x+T*3.)+.114*a*a;
        g=exp(-abs(x-.64)*.23);
        g*=smoothstep(80.11,80.26,T+.032*x)*(1.-smoothstep(80.42,81.59,T));
        p=vec2(x,z);
        longAxis=vec2(.045,.0);
    }else{
        float x=r.x*5.7-2.91;
        float z=.735*(1.-pow(abs(x)*.3125,4.))+.026+.304*a*v;
        float sig=(b>.5?1.:-1.);
        p=boat.xz+vec2(x-.12*v,z*sig);
        longAxis=vec2(.029,-.004*sig*x*x*x);
        g=(1.-v)*(.48+.55*b)*smoothstep(80.26,81.16,T);
        g*=.051+.54*smoothstep(1.3,2.94,x);
    }
    p+=uv.x*longAxis+uv.y*vec2(-longAxis.y,longAxis.x)*.361;
    intensity=g*sin(3.14159*v)*(.42+.6*b)*(1.-smoothstep(82.59,83.35,T));
    gl_Position=VP*vec4(p.x,.007,p.y,1.);
    gl_ClipDistance[0]=1.;
}"""
RILLS_F="""#version 430
in vec2 uv;in float intensity;out vec4 o;
void main(){
    float a=intensity*(1.-dot(uv,uv));
    if(a<.037)discard;
    o=vec4(.139+a*vec3(2.06,2.29,2.48),1.);
}"""

def gleams(s,cm,VP,eye,t,q):
    if eye[1]<0:
        return
    p,va=program(s,'river slit',RILLS_V,RILLS_F)
    s.put(p,T=float(t),boat=tuple(stream(t)),VP=VP.T)
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=3200)

GROW="""
uniform float b_;
// How much has settled at a point of the paper: single grains first, then
// patches in the lee and along the folds, and at last one uneven quilt.
float settled(vec2 h){
    float r=length(h)/.94,A=atan(h.y,h.x)*28./6.28318;
    float fold=.5-abs(fract(A)-.5);
    float big=fbm(h*4.3+2.7),mid=fbm(h*15.+9.),fine=vn(h*88.)*.6+vn(h*210.)*.4;
    float early=.46*big+.30*mid+.24*fine;
    early+=.10*smoothstep(.10,.36,fold)-.07*smoothstep(.40,.50,fold);
    early+=.16*(1.-smoothstep(.0,.34,r))-.36*smoothstep(.76,1.,r);
    early+=.07*dot(normalize(h+1e-5),vec2(-.8,.6))*r;
    return early+1.22*b_-.98;
}
// The same without its grain, for the thickness: broad swells, no needles.
float swell(vec2 h){
    float r=length(h)/.94;
    float e=.46*fbm(h*2.1+2.7)+.20*fbm(h*4.6+9.)+.25;
    e+=.16*(1.-smoothstep(.0,.34,r))-.20*smoothstep(.70,1.,r)+.05*dot(normalize(h+1e-5),vec2(-.8,.6))*r;
    return e+1.22*b_-.98;
}
"""
def settle(M):
    def draw(s,cm,VP,eye,t,q):
        def build():
            nz_=kit.NOISE[:kit.NOISE.index('vec3 fogc')]
            vs=kit.VS.replace('void main(){',nz_+GROW+'void main(){')
            k='E=vec4(0);L=mat>=40?r:p;'
            assert vs.count(k)==1
            vs=vs.replace(k,"""E=vec4(0);L=p;{
                float R=length(p.xz),u=R/.94,an=1.02+.36*u;
                // the paper under this point, on the curve the quilt was built on
                float lo=0.,hi=1.;for(int i=0;i<14;i++){float c=(lo+hi)*.5;if(c*.92*sin(1.02+.36*c)*1.02<R)lo=c;else hi=c;}
                // the same place on the oiled paper itself
                float r1=.92*1.06*(cos(1.02)-cos(1.02+.36*lo))/.36*.985,y1=-.92*1.06*(sin(1.02+.36*lo)-sin(1.02))/.36;
                float f=settled(p.xz),k=smoothstep(.02,.66,swell(p.xz));
                float kk=max(k*k*(3.-2.*k),smoothstep(.93,1.,b_));
                q.xz=mix(p.xz*(r1/max(R,1e-4)),p.xz,kk);
                q.y=mix(y1+.0008+.0030*smoothstep(-.02,.16,f),p.y,kk);E=vec4(f,k,0.,0.);
                m=normalize(mix(vec3(p.x*.36,1.,p.z*.36),n,k));}""")
            fs=kit.FS.replace('void main(){',GROW+'void main(){if(b_<.995){float f_=settled(L.xz)+.05*(vn(L.xz*430.)-.5);if(f_<.0)discard;}',1)
            pr=s.c.program(vertex_shader=vs,fragment_shader=fs)
            V=hero.snowfield()
            return pr,s.c.vertex_array(pr,[(s.c.buffer(V.astype('f4').tobytes()),'3f 3f','p','n')])
        pr,va=cached(s,'settle',build)
        s.put(pr,**cm,SM=3,TX=5,CV=6,mat=1,M=M.T,nU=0,clp=(0.,0.,0.,1.),where=9,Uo=0.,wet=0.,npat=0,ttm=(0.,0.),b_=float(min(max((t-85.36)/3.26,0.),1.)**.92))
        va.render()
    return draw

def scene(s,t,cam,close=False):
    k=sm(85.22,88.,t)
    pal=mixpal(DUSK,WINTER,k)
    M=rig(t)
    boat=stream(t)
    lamp=gong.lamp_at(boat,0.)
    inst=[]
    if CUT<=t and not close:
        a,inst=gong.du(s,'autumn')
        a=list(a)
    else:
        a,inst=landing(s,k,close)
    # The camera leaves the landing completely before the dive. Exclude
    # that off-screen group from the lamp's reflection, too.
    lamp_only=82.61<t<84.375
    if close:
        # Change the coordinate origin under the amber flare, keeping the
        # lens and umbrella together. Snow noise is in hero's world space.
        shift=place((.62,0,0))
        M=shift@M
        for k0 in ('eye','at','focus'):
            cam[k0]=cam[k0]+shift[:3,3]
        a.extend((v,m,shift@A,b) for v,m,A,b in players(s,t,boat,True))
    elif not lamp_only:
        pair=players(s,t,boat)
        a+=pair
    draw=[pool,rain] if t<86.62 and not close and not lamp_only else [rain] if t<86.62 else []
    if t<76.: draw.append(spray('crown',CROWN_V,CROWN_F,5200,lambda t:1.-sm(74.5,76.,t)))
    if not close:
        draw.insert(0,clouds)
        a+=gong.far(s,'autumn',t,.67)
        if CUT<=t<80.:
            post=cached(s,'pier',lambda:s.mesh(tube([(9.097,-.2,8.125),(9.097,10.50,8.125)],.251,40)))
            a.append((post,9,I4,False))
        a+=gong.boat(s,boat,0.,t,lamp=1.02,plank=sm(70.8,72.2,t)*(1-sm(79.94,80.22,t)))
        if 80.03<t<83.35:
            draw.append(gleams)
        draw.append(gong.water_light(lamp,2.25))
        cam['water']=dict(wl=(-10.1,60.),zr=-8.5,rk=.87,per=1.42,deep=(.014,.027,.035))
        if t>82.99:
            # Resolve the private surface once, before the flare. Keep the
            # stage's mirror camera but leave no stock wake underneath it.
            cam['water'].update(wl=(500.,501.), crossing=(boat[0],boat[2],min(1.2,.8*(t-82.05))))
            if t<=83.85:
                draw.append(pool)
        if 74.22<t<CUT:
            # In the narrow gap under the plank only the pier, boat and
            # bank reflect cleanly. A cropped red spot would look like a
            # second, unheld umbrella after the real one leaves the frame.
            bank_view=dict(pal=pal,things=[obj for obj in a if all(obj is not x for x in pair)],
                           inst=inst,umbs=[],draw=[clouds,draw[-1]],water=cam['water'].copy(),
                           at=cam['at'],sc=(-.42,1.2,-8.9),sr=8.6,
                           lfA=(.028,.035,.025),lfB=(.136,.093,.037))
            cam['water']['mirror']=lambda stage,u: bank_view
    if 83.85<t<84.92:
        draw.append(glow)
    if t<88.62 and not lamp_only:
        a+=[(s.umbmesh(1.)[0],70,M@place((0,.0004,0)),False),
            (beads(s),71,M,False,dict(burn=1.))]
    if t>85.28:
        draw.append(flakes)
    if t>85.36:
        if t<88.62: draw.append(settle(M))
        else: a.append((s.field,1,M,True,dict(nU=0)))
    return dict(cam,pal=pal,things=a,inst=inst,lfA=(.028,.035,.025),lfB=(.136,.093,.037),umbs=[] if lamp_only else [dict(M=M)],draw=draw,
                sc=(.2 if close else -.42,1.2,-8.9),sr=8.6)

# eye, point of aim, lens and roll
FLIGHT=[
    (76.,(13.1,5.72,6.46),(1.41,1.28,-7.36),.98,.052),
    (77.,(9.24,6.95,8.4),(1.65,1.57,-7.46),.956,.034),
    (78.55,(2.9,9.22,10.28),(1.86,1.21,-7.52),.946,-.008),
    (80.2,(-3.95,13.72,7.76),(1.78,.86,-7.12),.84,-.036),
    (81.55,(-11.3,11.65,6.6),(1.52,.6,-6.28),1.006,-.06),
    (82.06,(-12.83,9.6,5.88),(-1.62,-.61,-3.12),1.125,-.091),
    (82.48,(-12.51,8.19,5.03),(-8.86,-1.13,2.36),1.265,-.149),
    (82.82,(-10.14,5.16,2.9),(-6.84,-.78,.76),.92,-.132),
    (83.15,(-7.72,2.23,1.46),(-2.56,-2.02,-2.51),.476,-.085),
    (83.6,(-5.16,1.19,-.14),(1.84,-1.18,-4.23),.34,-.098),
    (84.05,(-2.11,.78,-1.79),(2.39,-1.15,-4.23),.24,-.15),
    (84.48,(.15,.54,-3.21),(2.89,-1.09,-4.23),.164,-.19)]
PAPER=[
    (84.25,(-.32,1.89,-7.42),(-.24,1.68,-7.73),.36,-.2),
    (84.41,(-.31,1.96,-7.35),(-.19,1.71,-7.78),.42,-.13),
    (84.91,(-.19,2.15,-7.09),(-.06,1.794,-7.93),.58,.033),
    (85.68,(.22,2.28,-7.03),(.07,1.931,-8.00),.61,.038),
    (86.68,(.48,2.10,-7.35),(.17,1.969,-8.08),.63,-.035),
    (87.67,(.45,2.01,-7.49),(.075,2.008,-8.24),.61,-.023),
    (88.66,(.286,1.937,-7.59),(-.02,2.03,-8.40),.60,.0),
    (89.4,(.265,1.94,-7.63),(-.02,2.03,-8.40),.60,.0)]
F_PATH,P_PATH=([(r[0],(*r[1],*r[2],*r[3:])) for r in path] for path in (FLIGHT,PAPER))

def s07(s,t):
    if s.t0>=88.97:
        return dict(locked(s,t),sub=[last_line(s)])
    prepare(s)
    h=hero.shot(t)
    offset=V3(-.62,0,0)
    f=sm(87.32,88.92,t)
    macro=t>=84.375
    line=curve(t,P_PATH if macro else F_PATH)
    eye=lerp(line[:3],h['eye']+offset,f)
    at=lerp(line[3:6],h['at']+offset,f)
    fe=h['eye']+offset+nz(h['at']-h['eye'])*h['focus']
    if 83.05<t<84.375:
        lamp=gong.lamp_at(stream(t),0.)*V3(1.,-1.,1.)
        at=lerp(at,lamp,sm(83.05,83.63,t))
    focus=lerp(at,fe,f)
    cam=dict(eye=eye,at=at,up=h['up'],fov=line[6]*(1-f)+f*h['fov'],
         roll=line[7]*(1-f)+f*h['roll'],focus=focus,
         ap=curve(t,[(77.,.026),(81.,.036),(83.,.014),(84.1,.018),(84.39,.0012),(84.82,.0019),
                     (85.5,.003),(87.6,.0028),(88.88,.0026)])[0],
         expo=1.-.184*sm(85.22,88.,t),
         sub=[words(77.03,x=.828,h=.32,light=0,y=.092),words(80.21,x=.836,h=.331,light=0,y=.145)] +
            ([last_line(s)] if t>84.7 else []))
    return dict(scene(s,t,cam,macro),plain=sm(85.6,88.2,t))

CLOUDS="""#version 430
in vec2 u;out vec4 o;uniform vec3 eye;uniform mat4 inv;uniform float T;
"""+NOISE+"""
float curl(vec2 p){
    vec2 a=vec2(fbm(p*.52+2.1),fbm(p*.57-4.7));
    return fbm(p+a*1.65)+.28*fbm(p*4.5+a*3.);
}
void main(){
    vec4 q=inv*vec4(u*2.-1.,1.,1.);
    vec3 rd=normalize(q.xyz/q.w-eye);
    float t=T-64.3;
    vec3 sun=normalize(vec3(-.29,.167,-.93));
    vec2 coord=rd.xz/(max(.0,rd.y)+.24)*(1.95-.026*eye.y)+eye.xz*.022;
    coord.x-=t*.30;
    float d=length(rd-sun);
    float n=curl(coord+9.1);
    float b=curl(coord*.84+vec2(-.215*t,.08*t));
    float mask=smoothstep(.41,.93,n*.78+b*.36);
    vec3 silver=vec3(.57,.72,.82)+vec3(1.18,.86,.49)*exp(-5.*d);
    vec3 storm=mix(vec3(.165,.235,.31),vec3(.024,.049,.08),smoothstep(.52,.97,b*.68+n*.5));
    vec3 c=mix(silver,storm,mask);
    c+=vec3(.84,.59,.31)*exp(-2.72*d)*(.64+.24*b)*(1.-mask*.65);
    c+=vec3(1.,.75,.54)*exp(-39.*d)*(1.-mask*.67)*2.7;
    float haze=exp(-max(rd.y,0.)*8.);
    c=mix(c,vec3(.42,.54,.61)+vec3(.8,.46,.21)*exp(-3.*d),.83*haze);
    o=vec4(c,1.);
}"""

# The leading edge of the squall moves from the hills to the nearest leaves.
# Integrate a narrow sheet in front of the terrain, including the reflected view.
SQUALL="""#version 430
in vec2 u;out vec4 o;uniform float T;uniform mat4 inv;uniform vec3 eye;
"""+NOISE+"""
void main(){
    vec4 q=inv*vec4(u*2.-1.,1.,1.);
    vec3 v=normalize(q.xyz/q.w-eye);
    if(eye.y<0.)v.y=-v.y;
    float z=clamp((abs(eye.y)-.55)/max(.018,-v.y),2.,65.);
    vec2 p=eye.xz+v.xz*z;
    float time=T-65.45;
    vec2 uv=p*.047-vec2(.81,.34)*time;
    float h=fbm(uv);
    float front=time*38.-p.y-.36*p.x+16.*(h-.45);
    float shade=smoothstep(-8.,9.,front)*smoothstep(.29,-.08,v.y);
    float veil=exp(-.034*abs(front-13.));
    float x=(v.x-.23*v.y)/max(-v.z,.38);
    float n=fbm(vec2(x*2.1-time*.7,v.y*.8+time*.11));
    float sl=v.x/max(-v.z,.38)-.115*v.y/max(-v.z,.38);
    float line=vn(vec2(sl*260.,v.y*3.2+time*7.5))*.55+vn(vec2(sl*520.+9.,v.y*5.+time*11.))*.45;
    float a=(.030+.10*veil)*(.55+.9*n)*(.45+1.1*smoothstep(.45,.85,line));
    float k=smoothstep(64.5,65.6,T)*(1.-smoothstep(68.6,69.4,T));
    o=vec4(vec3(.44,.53,.60)*a+.014*shade,min(.6,.26*shade+a))*k;
}"""

def squall(s,cm,VP,eye,t,q):
    p,va=program(s,'squall',kit.VQ,SQUALL)
    s.put(p,T=float(t),inv=np.linalg.inv(VP).T,eye=tuple(eye))
    c=s.c
    c.disable_direct(0x3000)
    c.enable_only(mg.BLEND)
    c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    va.render(vertices=3)
    c.enable_only(mg.DEPTH_TEST)
    c.enable_direct(0x3000)

RAIN_V="""#version 430
uniform mat4 VP;uniform vec3 eye;uniform float T,pix,strength;out float a;out vec2 uv;
"""+NOISE+"""
float seed(uint n){
    n=n*747796405u+2891336453u;
    uint z=((n>>((n>>28u)+4u))^n)*277803737u;
    return float((z>>22u)^z)/4294967296.;
}
void main(){
    uint j=uint(gl_InstanceID)*4u;
    vec4 r=vec4(seed(j),seed(j+1u),seed(j+2u),seed(j+3u));
    vec3 D=vec3(.175+.052*sin(T*2.2)-r.z*.048,-1.,-.07);
    vec3 B=vec3(23.,17.,26.);
    vec3 C=vec3(eye.x,abs(eye.y)+.5,eye.z-4.);
    vec3 p=B*r.xyz+D*((T-66.)*(5.4+2.3*r.w));
    p=C+(fract((p-C)/B+.5)-.5)*B;
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float len=distance(eye,p), w=.00055+.0017*r.z*r.z;
    vec3 x=normalize(cross(D,eye-p));
    float sz=max(w,len*pix*.77);
    vec3 pt=p+D*uv.y*(.016+.087*r.x*r.x+(T<70.?.030+.05*r.y:0.))+x*uv.x*sz;
    float edge=max(abs((p.x-C.x)/B.x),max(abs((p.y-C.y)/B.y),abs((p.z-C.z)/B.z)));
    a=strength*(.22+1.22*r.w)*w/sz*smoothstep(.49,.33,edge)*smoothstep(.29,1.2,len);
    a*=1.-smoothstep(-1.,.1,-p.y);
    a*=.55+.95*smoothstep(.30,.70,vn(p.xz*.23+vec2(-1.7*T,.6*T)));      // gusts
    if(distance(p.xz,vec2(T<84.375?0.:.62,-8.4))<.90&&p.y<1.84) a=0.;
    gl_Position=VP*vec4(pt,1.);
    gl_ClipDistance[0]=pt.y;
}"""
RAIN_F="""#version 430
in float a;in vec2 uv;out vec4 o;
void main(){
    float v=a*(1.-smoothstep(.06,1.,abs(uv.x)))*(1.-smoothstep(.05,1.,abs(uv.y)));
    o=vec4(vec3(.77,.91,1.04)*v,v*.47);
}"""

def program(s,name,vs,fs):
    def build():
        p=s.c.program(vertex_shader=vs,fragment_shader=fs)
        return p,s.c.vertex_array(p,[])
    return cached(s,name,build)

def clouds(s,cm,VP,eye,t,q):
    c=s.c
    c.disable_direct(0x3000)
    p,va=program(s,'sky',kit.VQ,CLOUDS)
    s.put(p,inv=np.linalg.inv(VP).T,eye=tuple(eye),T=float(t))
    va.render(vertices=3)
    c.enable_direct(0x3000)

def rain(s,cm,VP,eye,t,q):
    if eye[1]<0:
        return
    c=s.c
    p,va=program(s,'rain',RAIN_V,RAIN_F)
    k=sm(64.76,66.82,t)*(1.-sm(84.95,86.62,t))
    s.put(p,VP=VP.T,eye=tuple(eye),T=float(t),pix=2*math.tan(.5*q['fov'])/s.H,strength=1.26*k)
    c.enable_only(mg.DEPTH_TEST|mg.BLEND)
    c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
    s.main[1].depth_mask=False
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=47500)
    s.main[1].depth_mask=True
    c.enable_only(mg.DEPTH_TEST)

# Drops let go by the tiles, one behind the other: they fall free, no strings of glass.
DRIP_V="""#version 430
uniform mat4 VP;uniform vec3 eye;uniform float T,pix,power;out vec2 uv;out float a;
float hq(float n){return fract(sin(n*127.1)*43758.5453);}
void main(){
    int j=gl_InstanceID;float i=float(j%109),k=float(j/109);
    float x=-7.88+.145*i,s=hq(i+1.7),per=.86+.42*hq(i*3.1+5.);
    float tt=fract(T/per+s+k/4.)*per;
    float y=3.045+.55*pow(abs(x/7.9),6.)-4.9*tt*tt;
    vec3 p=vec3(x-24.+.045*tt*tt+.012*(hq(i+k*31.)-.5),y,4.585+.05*tt);
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float w=.0034+.0022*hq(i*7.+k),len=distance(eye,p),sz=max(w,len*pix*.62);
    vec3 r=normalize(cross(vec3(0,1,0),eye-p));
    vec3 q=p+r*uv.x*sz+vec3(0,1,0)*uv.y*(sz+.0045*9.8*tt);
    a=power*min(w/sz,1.)*step(.01,y)*smoothstep(0.,.05,tt)*1.5;
    gl_Position=VP*vec4(q,1.);gl_ClipDistance[0]=q.y;
}"""
DRIP_F="""#version 430
in vec2 uv;in float a;out vec4 o;
void main(){float l=length(uv*vec2(1.,.92));float k=smoothstep(1.,.35,l)*a;float hot=smoothstep(.55,.0,length(uv-vec2(-.25,.3)));o=vec4((vec3(.52,.62,.68)+vec3(.9,.95,1.)*hot)*k,k*.62);}"""
# Where a drop strikes the pond: a crown the width of a thumb, gone in a fifth of a second.
CROWN_V="""#version 430
uniform mat4 VP;uniform vec3 eye;uniform float T,pix,power;out vec2 uv;out float a,age;
float hq(float n){return fract(sin(n*91.7)*47453.5453);}
void main(){
    float j=float(gl_InstanceID),per=.62+.5*hq(j+.3),n=T/per+hq(j*1.9+4.),c=floor(n),tt=fract(n)*per;
    vec2 B=vec2(17.,15.),C=vec2(eye.x,eye.z-6.6),g=B*vec2(hq(j*3.3+c*7.7),hq(j*5.9+c*3.1+2.));
    vec2 z=C+(fract((g-C)/B+.5)-.5)*B;
    age=tt/.21;float len=distance(eye,vec3(z.x,0.,z.y)),r=(.013+.020*hq(j+c))*(.35+1.1*sqrt(min(age,1.)));
    uv=vec2((gl_VertexID&1)*2-1,gl_VertexID>>1);
    vec3 x=normalize(vec3(eye.z-z.y,0.,z.x-eye.x));float sz=max(r,len*pix*1.1);
    vec3 q=vec3(z.x,.004,z.y)+x*uv.x*sz+vec3(0,1,0)*uv.y*sz*1.15*(4.2*age*(1.-age)+.12);
    a=power*(age<1.?1.:0.)*(1.-age)*pow(r/sz,1.4)*smoothstep(.6,1.6,len)*smoothstep(15.,8.,len);
    gl_Position=VP*vec4(q,1.);gl_ClipDistance[0]=1.;
}"""
CROWN_F="""#version 430
in vec2 uv;in float a,age;out vec4 o;
void main(){float x=uv.x,y=uv.y;float rim=exp(-pow((y-.18-.62*x*x)*6.5,2.))*smoothstep(1.,.8,abs(x));float jet=exp(-x*x*70.)*smoothstep(1.,.3,y)*smoothstep(.2,.6,age);float k=a*(.75*rim+.8*jet);o=vec4(vec3(.80,.90,.96)*k,k*.7);}"""

def spray(name,vs,fs,count,power):
    def draw(s,cm,VP,eye,t,q):
        if eye[1]<0: return
        c=s.c
        p,va=program(s,name,vs,fs)
        s.put(p,VP=VP.T,eye=tuple(map(float,eye)),T=float(t),pix=2*math.tan(.5*q['fov'])/s.H,power=float(power(t)))
        c.enable_only(mg.DEPTH_TEST|mg.BLEND)
        c.blend_func=mg.ONE,mg.ONE_MINUS_SRC_ALPHA
        s.main[1].depth_mask=False
        va.render(mg.TRIANGLE_STRIP,vertices=4,instances=count)
        s.main[1].depth_mask=True
        c.enable_only(mg.DEPTH_TEST)
    return draw

def pool(s,cm,VP,eye,t,q):
    """The lake first, then the rain in front of it: the stage would lay the water over the rain."""
    if eye[1]<0 or not q.get('water'): return
    resolve(s,cm,VP,q)
    s.c.enable_only(mg.DEPTH_TEST)
    s.c.enable_direct(0x3000)

# 第33句. The lens itself is rained on: the view goes soft, a few clear drops sit in front of it,
# each with the whole scene upside down inside, some let go and run.
GLASS="""#version 430
in vec2 u;out vec4 o;uniform sampler2D image0;uniform float T,blur,damp,veil,asp,mk;uniform vec2 jit;
vec4 hh(vec2 p){vec4 q=fract(vec4(p.xyx,p.y)*vec4(.1031,.1030,.0973,.1099));q+=dot(q,q.wzxy+33.33);return fract((q.xxyz+q.yzzw)*q.zywx);}
vec3 look(vec2 q){return texture(image0,abs(1.-abs(1.-clamp(q,-.98,1.98)))).rgb;}
void bead(vec2 p,vec2 c,float r,inout vec4 best){vec2 d=(p-c)/r;d.y*=d.y>0.?.74:1.06;float l=length(d);if(l<1.&&l<best.w)best=vec4(c,r,l);}
void main(){
    vec2 p=vec2((u.x-.5)*asp,u.y);vec4 B=vec4(0,0,0,2.);float wiped=0.;
    for(int k=0;k<2;k++){
        float s=k==0?.108:.047;vec2 g=p/s+float(k)*17.3,i0=floor(g);
        for(int x=-1;x<2;x++)for(int y=-1;y<2;y++){
            vec2 id=i0+vec2(x,y);vec4 h=hh(id+float(k)*51.);
            float on=smoothstep(h.x*(k==0?3.4:2.7),h.x*(k==0?3.4:2.7)+.16,damp);if(on<=0.)continue;
            vec2 c=(id+.5+.62*(h.yz-.5)-float(k)*17.3)*s;c.y-=.004*sin(T*1.3+h.y*20.)*h.z;
            bead(p,c,s*(.13+.25*h.w*h.w)*on,B);
        }}
    for(int k=0;k<9;k++){
        vec4 h=hh(vec2(float(k)*3.7,11.));float tt=T-67.85-.36*float(k);if(tt<0.||damp<=0.)continue;
        float y=1.05-(.20+.22*h.z)*tt-.030*sin(tt*3.7+h.y*9.);float x0=(h.x-.5)*asp*.96,r=(.015+.010*h.w)*min(1.,damp*2.);
        #define PATH(Y) (x0+.014*sin((Y)*13.+h.y*30.)+.006*sin((Y)*31.+h.z*12.))
        bead(p,vec2(PATH(y),y),r,B);
        float up=(p.y-y)/.42;if(up>0.&&up<1.)wiped=max(wiped,(1.-up)*smoothstep(r*.62,r*.25,abs(p.x-PATH(p.y))));
    }
    float R=.034*blur*(1.-.7*wiped),an=6.2832*(fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))+jit.x);
    vec3 c=vec3(0);float W=0.;
    if(R>.0006){for(int i=0;i<44;i++){float f=(float(i)+.5)/44.,b=an+float(i)*2.39996;vec3 t=look(u+vec2(cos(b)/asp,sin(b))*R*sqrt(f));float w=1.+2.4*smoothstep(.7,1.8,max(t.r,t.g));c+=t*w;W+=w;}c/=W;}else c=texture(image0,u).rgb;
    c=mix(c,mk*vec3(.43,.53,.585)*(.80+.30*u.y),veil);
    if(B.w<1.){
        vec2 d=p-B.xy;float z=sqrt(max(1.-B.w*B.w,0.));vec2 q=vec2(B.x/asp+.5,B.y)-d*vec2(1./asp,1.)*min(.30/B.z,15.)*(.72+.5*B.w*B.w);
        vec3 t=vec3(0);for(int i=0;i<6;i++){float b=an+float(i)*2.39996;t+=look(q+vec2(cos(b)/asp,sin(b))*.012*sqrt(float(i)));}t/=6.;t=mix(t,mk*vec3(.43,.53,.585)*(1.15-.5*q.y),veil*.75);
        t*=mix(.34,1.12,smoothstep(.05,.75,z));vec2 e=d/B.z;t+=vec3(.95,1.,1.05)*(.62*smoothstep(.20,.06,length(e-vec2(-.36,.42)))+.16*smoothstep(.55,.95,B.w)*smoothstep(.1,-.9,e.y));
        c=mix(c,t,smoothstep(1.,.88,B.w));
    }
    o=vec4(c,1.);
}"""

CROSSING = kit.rp(kit.FW,'void main(){',
    Path(__file__).with_name('wake.glsl').read_text(encoding='utf8')+'\nvoid main(){')
CROSSING = kit.rp(CROSSING,'vec2 wk=wake(w.xz,amp);',
    'vec2 wk=scull(w.xz,bt.xy,bt.z,T-82.05,3,.87,fwidth(w.xz))/.55;')

def resolve(s,cm,VP,q):
    c=s.c
    # Resolve the reflection before the droplet refractions. The foreground
    # film of water must cover the lake as well as the objects above it.
    wa=q['water']
    c.disable_direct(0x3000)
    c.enable_only(mg.DEPTH_TEST)
    s.rf[0].build_mipmaps()
    s.rf[0].filter=mg.LINEAR_MIPMAP_LINEAR,mg.LINEAR
    s.rf[0].use(0)
    if 'crossing' in wa:
        pr,va=program(s,'crossing',kit.VQ,CROSSING)
        bt,wl=(*wa['crossing'],0.),(-10.1,60.)
    else:
        pr,va=s.pwa,s.vq['pwa']
        bt,wl=wa.get('bt',(0.,0.,1e6,1.)),wa['wl']
    s.put(pr,**cm,softk=float(kit.zhi.ON),iVP=np.linalg.inv(VP).T,RB=0,RA=0,mixk=0.,
          per=wa['per'],rk=wa['rk'],bt=bt,wl=wl,wl2=(-80.,80.),zr=wa['zr'],dpA=wa['deep'])
    va.render(vertices=3)

def glass(s,cm,VP,eye,t,q):
    if eye[1]<0:
        return
    c=s.c
    def build():
        im=c.texture((s.W,s.H),4,dtype='f2')
        im.repeat_x=im.repeat_y=False
        im.filter=mg.LINEAR,mg.LINEAR
        return im,c.framebuffer([im])
    im,buf=cached(s,'wet_lens',build)
    p,va=program(s,'glass',kit.VQ,GLASS)
    c.copy_framebuffer(buf,s.main[1])
    s.main[1].use()
    c.disable_direct(0x3000)
    c.enable_only(mg.NOTHING)
    im.use(0)
    s.put(p,image0=0,T=float(t),blur=float(softness(t)),damp=float(sm(67.45,69.1,t)*(1-sm(70.5,72.2,t))),
          veil=float(.93*sm(68.9,69.47,t)*(1-sm(69.53,70.55,t))),asp=s.W/s.H,mk=1. if t<69.5 else .67,jit=cm.get('jit',(0.,0.)))
    va.render(vertices=3)
    c.enable_only(mg.DEPTH_TEST)
    c.enable_direct(0x3000)

def softness(t): return sm(67.1,69.0,t)*(1-sm(70.0,71.7,t))

def pond():
    """A winding channel, left open along the lens path including the flower buds."""
    rnd=np.random.default_rng(6231)
    leaf,fl,stem=[],[],[]
    def pad(u,v):
        a=v*pi*2
        r=u*(1.+.042*np.sin(7*a)*u+.022*np.cos(13*a))
        y=.13*u**2-.05+.085*np.sin(4*a+1)*u**3+.04*np.sin(a*9)*u**5
        return np.stack([r*np.cos(a),y,r*np.sin(a)],-1)
    for i in range(1350):
        x,z=rnd.uniform(-14.,16.),rnd.uniform(4.9,21.)
        path=np.interp(z,[5,8.8,13,17],[.78,.24,-.51,-1.2])
        if abs(x-path)<.72+.38*rnd.random():
            continue
        r=rnd.uniform(.18,.44)
        tall=.083+1.27*rnd.random()
        a=rnd.uniform(0,2*pi)
        up=nz(V3(.35*cos(a),1.,.32*sin(a)))
        X=nz(np.cross(up,[.22,.08,1]))
        Z=np.cross(X,up)
        p=V3(x,tall,z)
        stem.append(tube([(x-.09,-.09,z),(x-.012,.48*tall,z+.065),p],.009,5))
        if i%13:
            leaf.append(np.r_[p,X*r,up*r,Z*r,rnd.random(4)])
        else:
            for j in range(15):
                a=j*2.39996
                t=.21+.9*j/15
                d=V3(cos(a)*sin(t),cos(t),sin(a)*sin(t))
                b=V3(-sin(a),0,cos(a))
                fl.append(np.r_[p+d*.098,b*.061,np.cross(b,d)*.087,d*.112,rnd.random(4)])
    disc=grid(pad,12,57)
    disc[:,3:]*=-1
    return np.concatenate(stem),disc,np.array(leaf),np.array(fl)

def lotus(s):
    def build():
        import zhen
        stems,disc,pads,blooms=pond()
        T=np.array(stems)
        T=T[:len(T)//3*3].reshape(-1,3,T.shape[1])
        stems=T[T[:,:,2].max(1)<11.2].reshape(-1,T.shape[2])          # the far bank begins at z 12
        pads,blooms=(np.array(q)[np.asarray(q)[:,2]<11.1] for q in (pads,blooms))
        for q in (stems,pads,blooms): q[:,:3]+=zhen.SHUI
        buf=s.c.buffer(np.column_stack((disc,disc[:,:3])).astype('f4').tobytes())
        attr=s.c.buffer(pads.astype('f4').tobytes())
        shade=s.c.vertex_array(s.p[1],[(buf,'3f 3f 3f','p','n','r'),
              (attr,'3f 3f 3f 3f 4f/i','o','X','Y','Z','e')])
        depth=s.c.vertex_array(s.d[1],[(buf,'3f 24x','p'),
              (attr,'3f 3f 3f 3f 16x/i','o','X','Y','Z')])
        return [(s.mesh(stems),36)],[((shade,depth,len(pads)),74),(s.inst(kit.H0_petal(),blooms),35)]
    return cached(s,'lotus',build)

def eaves(body=False):
    # Spot for the camera to travel under the last tile before it breaks through.
    O,L=[],[]
    # A lakeside gallery with clay end caps, upturned saddles and fretwork.
    for side in (-1.,1.):
        O.append(box((side*4.91,.10,3.14),(5.98,.38,2.03)))
        for j in range(38):
            x=side*(1.986+j*.158)
            O.append(box((x,.303,3.14),(.155,.045,2.04)))
        for x in (side*2.27,side*4.8,side*6.7):
            O.append(tube([(x,-.4,3.44),(x,3.46,3.44)],[.104,.094],16))
            O.append(tube([(x,.27,3.44),(x,.56,3.44),(x,.62,3.44)],[.18,.18,.117],18))
            O.append(box((x,2.78,3.44),(.32,.18,.34)))
            for sgn in (-1.,1.):
                O.append(beam((x,2.22,3.44),(x+sgn*.63,2.91,3.44),.093,.13))
                for k in range(2):
                    v=np.linspace(0.,1.,26)
                    r=(.156-.044*k)*(1.-.66*v)
                    a=1.38+7.*v
                    O.append(tube(np.stack([x+sgn*(.29+.20*k+np.cos(a)*r),2.69-r*np.sin(a),0*v+3.44],1),.018,6))
        for h in (.5,1.01):
            O.append(box((side*4.84,h,4.07),(5.72,.082,.073)))
        for i in range(35):
            x=side*(2.06+i*.161)
            O.append(box((x,.756,4.07),(.034,.562,.048)))
        for x in (2.1,3.74,5.52):
            O.append(tube([(side*x,2.19,3.92),(side*x,3.19,3.92)],.015,7))
    # The centre bay masks the figures at the waterline. Save the first
    # full sight of the two robes for the overhead view beyond the rain.
    O.append(box((0.,.1,3.14),(3.84,.38,2.03)))
    O.append(box((0.,.646,3.23),(4.44,.72,.11)))
    O.append(box((0.,1.0,3.25),(4.58,.087,.17)))
    O.append(box((0.,2.88,3.25),(4.61,.18,.47)))
    for j in range(24):
        O.append(box(((j-11.5)*.16,.306,3.14),(.156,.042,2.03)))
        O.append(box(((j-11.5)*.18,.64,3.3),(.022,.71,.03)))
    O.append(sets.blind((-2.26,0,3.25),(2.26,0,3.25),2.16,2.85))
    O.append(tube([(-2.24,2.14,3.25),(2.24,2.14,3.25)],.052,10))
    for x in np.arange(-7.6,7.6,.32):
        O.append(beam((x,3.70,1.96),(x,2.823,4.32),.082,.124))
    O.append(box((0,2.927,4.11),(13.69,.205,.22)))
    O.append(box((0,2.91,3.44),(13.69,.185,.24)))
    for side in (-1.,1.):
        O.append(beam((side*6.62,2.92,4.11),(side*7.88,3.49,4.11),.21,.18))
        O.append(beam((side*6.7,2.77,3.44),(side*6.7,3.23,4.21),.14,.15))
    if body: return np.concatenate(O)          # deck, posts, rail and beams of the front half, without the roof (zhen.gallery builds the other half from it)
    for side in (-1,1):
        def tile(u,v):
            x=(u-.5)*15.80
            return np.stack([x,4.20-1.14*np.sqrt(v)+.55*(x/7.90)**6,2.02+side*2.46*v],-1)
        O.append(grid(tile,65,21))
        a=np.linspace(0,1,12)
        for x in np.arange(-7.88,7.91,.145):
            P=tile(0*a+x/15.80+.5,a)+[0,.026,0]
            O.append(tube(P,.044,8))
            O.append(tube([P[-1],P[-1]+[0.,0.,.094*side]],.061,12))
    w=np.linspace(-8.,8.,104)
    O.append(tube(np.stack([w,4.26+.73*(w/8)**6,w*0.+2.02],1),.098,14))
    return [(np.concatenate(O),9)],[]

from zhen import SHUI
# measured from the gallery: eye, pitch, azimuth, bank, lens, focused distance
DIVE=[
  (64.,(-7.8,15.8,38.,.84,.26,.10,.79,40.)),
  (FIRST,(-6.9,14.5,35.4,.55,.25,.075,.84,36.)),
  (65.03,(-4.9,10.6,28.6,-.03,.18,.030,.86,28.)),
  (65.85,(-3.0,6.2,21.6,-.150,.12,-.020,.86,18.)),
  (66.7,(-1.55,2.95,16.6,-.085,.065,-.015,.84,12.5)),
  (67.6,(-.75,1.62,13.7,.030,.035,.0,.80,9.6)),
  (68.6,(-.35,1.44,12.0,.070,.015,.008,.76,8.0)),
  (69.6,(-.10,1.42,10.9,.080,.0,.010,.73,7.0))]
def approach(s,t):
    v=curve(t,DIVE)
    eye=v[:3]+SHUI
    a,h=v[3],v[4]
    at=eye+V3(cos(a)*sin(h),sin(a),-cos(a)*cos(h))*v[7]
    dusk=dict(DUSK,skyE=V3(1.,1.25,1.4),sun=nz(V3(-.29,.21,-.91)),
              sunE=V3(4.4,3.45,2.4),fogK=.0082,fr=.32)
    shade=sm(65.02,66.51,t)
    pal=mixpal(dusk,DUSK,shade)
    pal['expo']=.91-.28*shade
    a,leaves=gong.du(s,'autumn')
    a=list(a)+gong.far(s,'autumn',t,.92,(1,2))
    def hanging():
        return [(v,m) for v,m,*_ in gong.boat(s,[0.,0.,0.],0.,t) if m==52]
    for lamp,m in cached(s,'eave_lamp',hanging):
        for x in (-5.52,-3.74,-2.1,2.1,3.74,5.52):
            a.append((lamp,m,place((x+SHUI[0],2.24,3.92))@place(-np.array(gong.LAMP)),False,dict(burn=.86)))
    a+=gong.birds(s,t,64.21,(-12.,9.1,-3.),(23.,6.,-8.),n=8)
    ferry=V3(-28.6+1.15*(t-64.),.012*sin(3*t),-4.4)                        # the ferry on its way to the landing, bow first
    a+=gong.boat(s,ferry,0.,t,lamp=1.04)
    a+=gong.boat(s,(-37.,0.,-1.6),.22,t,lamp=.71)
    a+=gong.boat(s,(-9.,0.,-3.7),-.12,t,lamp=.68)
    m,inst=lotus(s)
    a+=[(v_,mat,I4,True) for v_,mat in m]
    return dict(eye=eye,at=at,roll=v[5],fov=v[6],ap=min(.026,v[7]*.0047),
        pal=pal,things=a,inst=inst+leaves,umbs=[dict(M=rig(t))],
        lfA=(.028,.035,.025),lfB=(.136,.093,.037),
        water=dict(wl=(-10.,60.),rk=.88,per=1.42,zr=-8.,deep=(.018,.032,.041)),
        sc=(SHUI[0],1.,9.),sr=12.,zhi=1.-softness(t),draw=[clouds,gong.water_light(gong.lamp_at(ferry,0.),1.55),pool,squall,rain,
              spray('drip',DRIP_V,DRIP_F,436,lambda t:sm(64.9,66.,t)),spray('crown',CROWN_V,CROWN_F,5200,lambda t:sm(65.3,66.8,t))]+([glass] if t>67.1 else []))

# Roll up out of the downpour, then let the edge of the stair lead to the bollard.
TOP=[
    (69.41,(-2.3,9.4,-12.25,.49,1.4,-8.6,.94,.78)),
    (70.42,(-.93,7.7,-12.17,.27,1.21,-7.81,.88,.36)),
    (71.18,(-.55,6.02,-11.41,.19,1.69,-8.27,.84,.20)),
    (72.47,(.29,5.13,-10.48,.03,1.87,-8.29,.85,-.03)),
    (73.49,(.65,5.91,-8.48,.33,1.62,-8.14,.89,-.3)),
    (74.52,(.62,5.1,-7.6,.58,1.13,-7.98,.91,-.34)),
    (75.28,(.44,3.9,-7.47,.87,.74,-7.72,.88,-.43)),
    (75.91,(.69,2.65,-7.56,1.22,.39,-7.65,.83,-.32)),
    (76.42,(1.05,1.45,-7.72,1.49,.41,-7.68,.8,-.14)),
    (76.78,(1.323,.84,-7.64,1.49,.49,-7.70,.713,-.028)),
    (77.04,(1.402,.64,-7.76,1.506,.65,-7.72,.58,.015)),
    (77.29,(1.38,.56,-7.92,1.51,.73,-7.72,.8,.032))]
def s06(s,t):
    prepare(s)
    if t<69.5:
        out=approach(s,t)
    else:
        v=curve(t,TOP)
        cam=dict(eye=v[:3],at=v[3:6],up=(0,sm(75.88,76.97,t),-1+sm(75.88,76.97,t)),fov=v[6],roll=v[7],
                 ap=.011-.010*sm(74.6,76.98,t))
        out=scene(s,t,cam)
        if t<72.2:
            out['draw'].append(glass)
            out['zhi']=1.-softness(t)
    out['sub']=[words(64.36,h=.36,light=0,y=.435),words(67.54,h=.355,light=0),words(70.75,x=.046,y=.371,h=.318)]
    return out

SHOTS = [(FIRST,s06),(CUT,s07)]
if __name__ == '__main__':
    run(SHOTS, sys.argv[1:])
