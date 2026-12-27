"""3:40.21–3:52. The lamp, nine increasingly short memories and the moon gate."""
import numpy as np
import kit
from kit import V3, lerp, nz, sm, mg
import film3_a as A
import film3_b as B
import film3_c as C
import film3_d as D
import film3_e as E
import ep_d

# Each boundary is also a shutter and camera-filter boundary. Times on the
# right are source seconds. Keep the song and the calligraphy on song time.
CUTS = (10570,10637,10699,10757,10811,10861,10907,10949,10987,11021,11100)
TAKES = (
    (D.s09,132.38,129.58),
    (D.s08,127.65,124.98),
    (C.s07,87.93,85.36),
    (C.s06,67.61,65.23),
    (B.s05,60.54,58.10),
    (B.s04,48.02,45.68),
    (A.s03,28.87,26.77),
    (A.s01,12.15,10.51),
    (A.s01,9.648,7.82),
    (A.s02,20.29,19.20),
)
GATE = CUTS[-1]/48


def source(i,t):
    a,b = CUTS[i:i+2]
    x = max(0.,min(1.,(t*48-a)/(b-a)))
    _,start,end = TAKES[i]
    if i==4:
        # Ease the fall's quadratic trajectory into a straight rise.
        return lerp(start,end,.27*x+.73*x*x),sm(0.,1.,x)
    return lerp(start,end,x),sm(0.,1.,x)


def clock_stage(s):
    E.scene_stage(s)
    if not isinstance(s,kit.Stage) or hasattr(s,'_memory_clock'):
        return
    # The same clock as the stern drives shadows and both sides of the
    # water. The flake and petal shaders also need the centre of the shutter.
    world,flakes = s.world,s.flakes
    def draw(fb,vp,eye,t,q,*args):
        now = s.t0
        try:
            s.t0 = q.get('memory_centre',now)
            return world(fb,vp,eye,t,q,*args)
        finally:
            s.t0 = now
    def snow(fb,cm,px,t,q):
        return flakes(fb,cm,px,q.get('memory_centre',t),q)
    s.world,s.flakes = draw,snow
    s._memory_clock = True


def camera(i,t,x,q):
    # Follow the subject, never the roll or orbit of the original shot.
    if i == 0:
        p = D.lamp_at(t)
        q.update(eye=p+V3(-1.64,.05,.29)*(1.-.56*x),at=p,
                 fov=.68,ap=.003,focus=p)
    elif i == 1:
        e = V3(16.2-8.9*x,.30+.12*x,-4.38)
        q.update(eye=e,at=e+V3(9.,.70,-.13),fov=.55,focus=D.lamp_at(t))
    elif i == 2:
        q.update(eye=V3(1.28+.14*x,2.476+.263*x,-7.79+.266*x),
                 at=V3(.76,2.259-.084*x,-8.265+.015*x),fov=.61)
        q['focus']=q['at']
    elif i == 3:
        # Rise over the lamps. The front of the hall stays on axis.
        e=C.SHUI+V3(-.79-1.8*x,1.65+5.52*x,13.75+7.7*x)
        q.update(eye=e,at=e+V3(.55,.15-1.97*x,-13.),fov=.81)
    elif i == 4:
        p=B._run(min(t,B.HIT))[0]
        target=V3(1.,43.+44.*x,97.6-6.3*x)
        q.update(eye=target+V3(6.,10.,38.),at=target,focus=p,fov=.76,ap=.16)
    elif i == 5:
        p=V3(-.12,1.57,0)
        q.update(eye=p+V3(.28,-.11,2.63+2.63*x),at=p,fov=.62,focus=p)
    elif i == 6:
        a,b=A.eddy(t)[:2]
        p=.5*(a+b)
        q.update(eye=p+V3(-.151,.052+.038*x,.218),at=p+V3(0,.013,0),
                 focus=p,fov=.69,ap=.0011)
    elif i == 7:
        q.update(eye=V3(.025,.53-.18*x,1.56-.63*x),at=V3(.02,0.,0.),fov=.76)
    elif i == 8:
        p=V3(0,A.EAVE-.016,0)
        z=.178-.060*x
        q.update(eye=p+V3(.018,-.015,z),at=p+V3(0,.003,0),
                 focus=q['drop']+V3(0,0,.003),fov=.30,ap=.00021)
    else:
        p=V3(.26,1.52,-8.6)
        q.update(eye=V3(1.2,3.29-.53*x,15.5-4.3*x),at=p,
                 focus=p,fov=.66-.035*x,ap=.017)
    q.update(roll=0.,up=(0.,1.,0.))
    return q


def unwrite(s,cm,vp,eye,t,q):
    # The original wall is carved, not time-dependent. Recede through
    # the actual brush mask, with the chips and grain breaking its edge.
    if not hasattr(s,'_f_stone'):
        fs=kit.rp(B._SLAB,'float d=length(w-eye);','''
            float front=3.33-(48.02-T)*1.41;
            float wet=smoothstep(-.06,.09,front-(2.78-p.y+.22*p.x+.12*veins+.042*fine));
            m*=wet; u*=wet; l*=wet;
            float d=length(w-eye);''')
        p=s.c.program(vertex_shader=B._V,fragment_shader=fs)
        plane=kit.grid(lambda u,v:np.stack([(u-.5)*5.9,.44+v*2.28,0*u],-1),2,2)
        va=s.c.vertex_array(p,[(s.c.buffer(plane[:,:3].astype('f4').tobytes()),'3f','p')])
        s._f_stone=p,va,B._tex(s,B._shadows())
    p,va,mask=s._f_stone
    mask.use(10)
    B._ink(s)
    s.put(p,**cm,calligraphy=9,shades=10)
    va.render()


def quay(t):
    end=ep_d.camera(t)
    u=sm(231.12,232.,t)
    for k,v in dict(eye=V3(-.49,2.48,-9.08),at=V3(.0,2.32,-13.2),
                    fov=.81,ap=.004,focus=V3(0,2.32,-13.2)).items():
        end[k]=lerp(v,end[k],u)
    return end


IRIS="""#version 430
in vec2 u;out vec4 o;
uniform sampler2D plaster;
uniform mat4 inverseView;
uniform vec3 origin;
uniform float radius,lid;
void main(){
    vec4 h=inverseView*vec4(2.*u-1.,1.,1.);
    vec3 d=h.xyz/h.w-origin;
    vec2 p=origin.xy+d.xy*((-13.19-origin.z)/d.z)-vec2(0.,2.32);
    float edge=smoothstep(radius-.036,radius+.036,length(p*vec2(1.,lid)));
    o=vec4(texture(plaster,u).rgb,edge);
}"""


def close_gate(s,cm,vp,eye,t,q):
    # The lake reflection is already resolved. Reuse its framebuffer
    # to photograph the real wall, with its own light and shadow map.
    song=q['song']
    if eye[1]<0 or song<230.30:
        return
    wall=ep_d.s17(s,song)
    wall.update(quay(song),draw=[])
    cam=kit.persp(wall['fov'],s.W/s.H,.03,320.)@kit.look2(
        wall['eye'],wall['at'],V3(0,1,0))
    light,energy=np.array(cm['Ls']),np.array(cm['Le'])
    lv=s.cast(1,wall,light,song)
    s.world(s.rf,cam,wall['eye'],song,wall,wall['pal'],light,energy,lv,1)
    if not hasattr(s,'_f_iris'):
        p=s.c.program(vertex_shader=kit.VQ,fragment_shader=IRIS)
        s._f_iris=p,s.c.vertex_array(p,[])
    p,va=s._f_iris
    r=1.31+5.*(1-sm(230.30,230.91,song)) - 1.38*sm(230.94,GATE,song)
    s.main[1].use()
    s.c.enable_only(mg.BLEND)
    s.c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
    s.rf[0].filter=mg.LINEAR,mg.LINEAR
    s.rf[0].use(4)
    s.put(p,plaster=4,inverseView=np.linalg.inv(cam).T,
          origin=tuple(wall['eye']),radius=float(r),lid=1.+1.4*sm(230.95,GATE,song))
    va.render(vertices=3)
    s.c.enable_only(mg.DEPTH_TEST)


def shade(s,cm,vp,eye,t,q):
    if eye[1]<0:
        return
    if not hasattr(s,'_f_shade'):
        p=s.c.program(vertex_shader=kit.VQ,fragment_shader="""#version 430
        in vec2 u; out vec4 o; uniform vec2 sides;
        void main(){
            float rim=dot(sides,1.-smoothstep(vec2(.065),vec2(.29),vec2(u.x,1.-u.x)));
            float w=1.-smoothstep(.18,.53,abs(u.y-.52));
            o=vec4(.009,.012,.021,rim*w);
        }""")
        s._f_shade=p,s.c.vertex_array(p,[])
    p,va=s._f_shade
    s.c.disable_direct(0x3000)
    s.c.enable_only(mg.BLEND)
    s.c.blend_func=mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
    s.put(p,sides=q['sides'])
    va.render(vertices=3)
    s.c.enable_only(mg.DEPTH_TEST)
    s.c.enable_direct(0x3000)


def snow_paper(q,t):
    # Carry the skin of snow, beads and ribs together about the cuff.
    torso=next(h[2] for h in q['things'] if h[1]==50)
    paper=E.sleeve_paper(t,torso)
    m=paper['M']
    delta=m@np.linalg.inv(q['umbs'][0]['M'])
    q['things']=[(v,k,delta@r,*etc) if k in (70,71) else (v,k,r,*etc)
                 for v,k,r,*etc in q['things']]
    q['umbs']=[paper]
    if t>85.36:
        q['draw'][-1]=C.settle(m)


def remember(i):
    def shot(s,song):
        clock_stage(s)
        t,x=source(i,song)
        now=s.t0
        centre=source(i,now)[0]
        try:
            s.t0=centre
            q=TAKES[i][0](s,t)
        finally:
            s.t0=now
        camera(i,t,x,q)
        q.update(departure_time=t,memory_centre=centre,sub=ep_d.lyrics(),song=song)
        q.pop('write',None)
        if i==2:
            snow_paper(q,t)
        if i==3:
            q['umbs']=[]
        if i==5:
            q['draw']=[unwrite]
        if i==9:
            # Both have reached their marks. Use the sleeve of the
            # stationary woman; keep the original canopy red.
            torso=next(h[2] for h in q['things'] if h[1]==51)
            paper=E.sleeve_paper(t,torso,True)
            paper['grey']=0.
            q['umbs']=[paper]
            q['draw'].append(close_gate)
            q.update(pal=E.SPRING,expo=1.-.14*sm(230.65,GATE,song))
        for w in q['sub']:
            if 219.<w['a']<231.:
                w.update(col=(1.,.97,.91),edge=(.063,.036,.067))
        q['sides']=[(0.,.72),(0.,.28),(0.,.78),(0.,.38),(.35,.28),
                    (.67,0.),(.23,0.),(.46,0.),(.83,0.),(.49,0.)][i]
        if i==9:
            q['sides']=(.49*(1.-sm(230.68,231.25,song)),0.)
        q['draw'].append(shade)
        return q
    return shot


def wall(s,t):
    q=ep_d.s17(s,t)
    q.update(quay(t))
    return q


SHOTS=[(n/48,remember(i)) for i,n in enumerate(CUTS[:-1])]+[(GATE,wall)]

