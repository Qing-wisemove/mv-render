"""The last glimpse at the steps, song seconds [206.5, 215.5)."""

import os
from pathlib import Path

from math import sin, cos, radians
import numpy as np

import gong
import kit
import floats
from kit import sm

HALF = os.getenv('PETALS', 'half').strip().lower() != 'full'
OPEN, CUT = 206.5, 215.5
# 3b join: eye, aim, vertical field in radians, roll, focus distance, aperture.
# ep_c.camera(206.5) and its derivative are the contract for the approach.
START = (206.50, -1.32, 8.75, 6.35, 1.97, .48, -6.72, .837, 0., 15.48, .005)
START_RATE = (1.42, .13, .17, .095, -.012, .035, .003, 0., -.01, 0.)
LOOK = [
    START,
    (208.0, 1.00, 8.71, 6.48, 2.28, .42, -6.55, .831, 0., 15.2, .005),
    (209.5, 3.44, 8.55, 6.52, 3.22, .28, -6.03, .790, 0., 14.9, .005),
    (211.2, 4.79, 8.37, 6.70, 4.65, .22, -5.87, .755, 0., 14.7, .005),
    (213.4, 6.94, 8.16, 6.82, 5.94, .20, -5.75, .760, 0., 14.6, .005),
    (215.8, 9.13, 7.97, 6.83, 7.04, .22, -5.66, .774, 0., 14.5, .005),
]
# One virtual key enforces the stated entrance tangent in kit.key.
_PRE = (OPEN-1., *(np.array(LOOK[1][1:])-(LOOK[1][0]-OPEN+1.)*np.array(START_RATE)))


# The shutter and the five samples of kit.steady belong to the same shot.
# Pick the lens from the frame centre, then evaluate its path at sample time.
GAP, DOT, GATE, SILK = 207.125, 209.125, 210.875, 213.125
HIT = 210.2
POINT = np.array([1.17, .005, -6.59])


def lens(eye, at, fov, ap, focus=None):
    return dict(eye=np.asarray(eye), at=np.asarray(at), fov=fov, roll=0.,
                ap=ap, focus=np.asarray(at if focus is None else focus))


def camera(t, frame=None):
    frame = t if frame is None else frame
    if frame < GAP:
        return E.camera(t, [_PRE, *LOOK])
    if frame < DOT:
        k = sm(GAP-.18, DOT+.15, t)
        eye = kit.lerp((-.91,.605,-7.63),(.39,.318,-6.76),k)
        return lens(eye,eye+kit.lerp((.93,-.446,.014),(.89,-.282,.046),k),
                    .738-.16*k,.0031)
    if frame < GATE:
        k = sm(DOT, HIT, t)
        rise = sm(HIT+.06,GATE+.11,t)
        # Follow the flutter down, then leave its centre still in the frame.
        eye = POINT+[-.264+.205*k,.552-.265*k+.59*rise,0.]
        at = POINT+[-.072*(1.-k),.274*(1.-k),-.032*(1.-k)]
        return lens(eye,at,.688+.03*rise,.0016)
    if frame < SILK:
        k = sm(GATE-.13,SILK+.19,t)
        return lens(kit.lerp((-.12,2.46,1.86),(.78,5.84,7.52),k),
                    kit.lerp((.12,2.25,-10.8),(4.62,.53,-6.44),k),
                    .656+.117*k,.005)
    # Begin on the pendant itself. As the boat moves forward, let the
    # distance open up to the exact stern camera, with no pan at the join.
    k = sm(SILK-.012,215.46,t)**1.17
    light = E.boat_pose(t,E.depart(t))[2]
    eye = kit.lerp(light+[-.317,.055,.545],E.LOCK[:3],k)
    field = 4.*k*(1.-k)
    eye[0] -= 1.16*field
    at = eye+kit.lerp((3.65,-1.09,-8.91),E.LOCK[3:6]-E.LOCK[:3],k**1.45)
    focus = kit.lerp(light,at,k)
    # Open the field over the deck before settling on the longer stern lens.
    at[1] -= .64*field
    return lens(eye,at,E.LOCK[6]+.192*field,.003+.005*k,focus)


SCULL = Path(__file__).with_name('wake.glsl').read_text(encoding='utf8')
RIPPLES = Path(__file__).with_name('mat_ec.glsl').read_text(encoding='utf8')


def wake_water(source, storm=False):
    """Keep the approved s12/s13 program and the original scull kernel."""
    fs = kit.rp(source, 'float bell(float x)', SCULL+'\nfloat bell(float x)')
    start = fs.index('float eddy=0.;')
    end = fs.index('vec3 N=normalize(vec3(-s.x,1.,-s.y));', start)
    incoming = 'float facet=0.;' in fs[start:end]
    if storm:
        wave = 'vec2 sw=scull(p,boat.xy,1.27*boat.z,T,1,wave.x,.5*fp);\ns+=sw;\n'
        if incoming:
            wave += 'float facet=0.;\n'
        return fs[:start]+wave+fs[end:]

    # Sheet ripples must also reach the wall's nearly uniform reflection.
    # At the far cut let the shared next-shot program supply the facet light.
    wave = """
    vec2 sw=scull(p,boat.xy,1.2*boat.z,T-206.5,2,wave.x,.5*fp);
    float relief=smoothstep(206.5,207.65,T)*(1.-smoothstep(213.55,215.5,T));
    s+=relief*waterEC(p,boat.xy,T,.5*fp);
    """
    if incoming:
        effects = fs[fs.index('float facet=0.;', start):fs.index('if(abs(wave.z)', start)]
        if 'vec2 wakeSlope=departureScull(' in effects:
            i = effects.index('vec2 wakeSlope=departureScull(')
            effects = effects[:i]+'vec2 wakeSlope=sw'+effects[effects.index(';', i):]
        wave += effects
    else:
        wave += """s+=sw;
        float aft=-b.x-3.12;
        cut=.91*boat.z*smoothstep(-3.4,-2.4,-b.x)*(1.-smoothstep(0.,3.74,aft))
            *(1.-smoothstep(.58,1.06,abs(b.y)));
        for(int j=0;j<8;j++){
            float age=T-impact[j].z;
            if(age<=0. || age>=1.32)continue;
            vec2 v=p-impact[j].xy;
            float r=length(v);
            float f=r-.56*age+.019*(vn(p*6.7)-.5);
            s+=.018*sin(61.*f)*bell(f*9.)*smoothstep(0.,.07,age)
                *(1.-smoothstep(.35,1.32,age))*v/max(.015,r);
        }
        """
    fs = fs[:start]+wave+fs[end:]
    if 'uniform vec3 impact[' not in fs:
        fs = kit.rp(fs,'uniform vec4 boat, wave;', 'uniform vec4 boat, wave;uniform vec3 impact[8];')
    fs = kit.rp(fs, 'float bell(float x)', RIPPLES+'\nfloat bell(float x)')
    fs = kit.rp(fs, 'q=soft(q,max(pp.y,0.));',
                'q=mix(q,mirrorEC(q,s,.5*fp),relief); q=soft(q,max(pp.y,0.));')
    fs = kit.rp(fs, 'col*=1.-.52*cut;', """
    col*=1.-.52*cut;
    col=mix(col,glintsEC(col,p,sw,s,rnd,fine),relief);
    """)
    if hasattr(getattr(E,'ep_b',None),'berth_shadow'):
        fs = E.ep_b.berth_shadow(fs)
    return fs


def water(s, cm, VP, eye, t, q):
    if eye[1] <= 0:
        return
    if not hasattr(s, 'ec_water'):
        detail = Path(__file__).with_name('channel_ec.glsl').read_text(encoding='utf8')
        fs = kit.rp(wake_water(E.WATER),'void main(){',detail+'\nvoid main(){')
        fs = kit.rp(fs,'col=mix(air(col,w,eye),col,.72*wave.w);',"""
        if(closeEC!=0)col=channelEC(col,p,s,smoothstep(.34,.78,.56*rnd+.44*fine));
        col=mix(air(col,w,eye),col,.72*wave.w);
        """)
        prog = s.c.program(vertex_shader=kit.VQ, fragment_shader=fs)
        s.ec_water = prog, s.c.vertex_array(prog, [])
    prog, vao = s.ec_water
    p = q['ship']
    speed = sm(OPEN, 208., t)
    s.c.disable_direct(0x3000)
    try:
        s.rf[0].use(0)
        s.put(prog, **cm, iVP=np.linalg.inv(VP).T, RB=0, lp=tuple(q['ec_lamp']),
              pointEC=(POINT[0],POINT[2],HIT),closeEC=q['ec_close'],
              boat=(p[0], p[2], speed, -8.5), impact=floats.impacts(),
              wave=(0., .13+.38*speed, 100., 0.))
        vao.render(vertices=3)
    finally:
        s.c.enable_direct(0x3000)


def boat_pose(t, p):
    """World-space corrections for hull/deck/passenger, hanging lamp, light."""
    p = np.asarray(p, float)
    def roll(u):
        return .010*sin(1.71*u+.68)+.0045*sin(2.86*u-.4)
    def pitch(u):
        return .0028*sin(1.53*u+.2)+.0016*cos(2.35*u)
    heave = .009*sin(1.77*t)+.004*cos(3.08*t+.67)
    origin = p+[floats.surge(t),heave,0.]
    boat = kit.place(origin, floats.yaw(t), pitch(t), roll(t))@kit.place(-p)
    # Bamboo crook ends 48 cm above the lantern. Leave a short delay
    # between the water motion and the pendulum, both on the same clock.
    pivot = p+[gong.LAMP[0],1.60,gong.LAMP[2]]
    pendulum = kit.place(pivot, rz=-2.6*pitch(t-.31)+.010*sin(2.36*t+.62),
                         rx=-1.35*roll(t-.38)+.007*sin(2.02*t))
    lamp = boat@pendulum@kit.place(-pivot)
    light = (lamp@np.r_[p+gong.LAMP,1.])[:3]
    return boat, lamp, light


def live_cast(s,t,p):
    return E.live_cast(s,t,p)


def stragglers(s,t):
    # One loose spray from the crown beside the steps. Each wet petal keeps
    # its own contact position, size, bob and the river's common current.
    if not hasattr(s,'ec_spray'):
        tips = E.crown_tips()
        nearest = np.argsort(np.linalg.norm(tips-[3.32,3.,-9.25],axis=1))
        targets = [(1.17,-6.59,HIT,.041),(.15,-7.54,207.38,.032),
                   (.52,-7.73,207.67,.025),(.61,-7.22,207.97,.027),
                   (1.27,-7.33,208.22,.030),(.34,-7.48,208.55,.023),
                   (1.86,-6.87,208.79,.034),(1.05,-7.52,209.01,.029)]
        s.ec_spray = list(zip(tips[nearest[:len(targets)]],targets))
    mesh = E.surface_mesh(s,'ec_curl',lambda:kit.grid(E.single_petal,43,31))
    out = []
    for i,(tip,(x,z,hit,r)) in enumerate(s.ec_spray):
        age,ph = t-hit,1.37*i
        span = min(hit-OPEN,3.58)
        if age < -span:
            continue
        wet = max(age,0.)
        fall = max(-age,0.)
        u = fall/span
        drift = wet*floats._current(z)
        pos = np.array([x+drift,.004+.001*sin(2.3*wet+ph),z])
        pos += (tip-pos)*sm(0.,1.,u)
        swing = 4.*u*(1.-u)
        pos += swing*np.array([-.21*cos(4.*fall+ph),.215+.055*sin(6.*fall+ph),
                               .14*sin(6.5*fall+ph)])
        if i==0 and fall:
            tail = POINT+[-.068*fall+.034*sin(5.9*fall),.272*fall+.021*sin(5.*fall)-.001,
                          -.028*fall+.043*sin(6.*fall)]
            pos = kit.lerp(tail,pos,sm(1.13,span,fall))
        pitch = .053*sin(2.3*wet+ph)+sm(0.,.33,fall)*(.62*sin(7.6*fall+ph)+.18)
        yaw = ph+.51+.093*wet+2.1*fall+.54*sin(fall*5.3)
        M = kit.place(pos,yaw,rz=.45*swing*cos(7.2*fall+ph),rx=pitch,k=(r,.52*r,r))
        out.append((mesh,82,M,True))
    return out


def light_bank(s,things,t):
    # Split only the existing panes of the three houses, keeping their UVs.
    # The reflection pass uses the same meshes and the same exposure.
    if not hasattr(s,'ec_panes'):
        source = gong._disk('f_front',lambda:(E.jia.merge(E.jia.waterfront()[0]),[]),'film3_f.py')[0]
        panes = next(V for V,m in source if m==58).reshape(-1,3,9)
        groups = np.searchsorted([6.,12.3,17.6],panes[:,:,0].mean(1))
        s.ec_panes = [(s.mesh(panes[groups==i].reshape(-1,9)),i)
                      for i in np.unique(groups)]
    front = next(v for v,m in s.set_['f:front'][0] if m==58)
    bank = [item for item in things if item[0] is not front]
    for v,i in s.ec_panes:
        start = (213.04,213.58,213.96,214.29)[i]
        gain = .025+1.72*sm(start,start+.25,t)
        gain += (.716-gain)*sm(214.57,215.47,t)
        bank.append((v,58,kit.I4,True,dict(burn=gain)))
    post = next(v for v,m in s.set_['e_post'][0] if m==98)
    flash = 1.3*sm(214.01,214.28,t)*(1.-sm(214.49,215.39,t))
    return [(v,m,M,False,dict(burn=.68+flash)) if v is post else (v,m,M,*rest)
            for v,m,M,*rest in bank]


def lyric_shadow(s,cm,VP,eye,t,q):
    # Feather the left margin like the shadow of the eaves. This is after
    # the water, before the lettering. Never put a scrim in the reflection.
    if eye[1] <= 0:
        return
    if not hasattr(s,'ec_margin'):
        prog = s.c.program(vertex_shader=kit.VQ,fragment_shader="""#version 430
        uniform float shade;
        in vec2 u; out vec4 o;
        void main(){
            float edge = 1.-smoothstep(.055,.205,u.x);
            float height = 1.-smoothstep(.22,.52,abs(u.y-.55));
            o = vec4(.006,.008,.014,shade*edge*height);
        }""")
        s.ec_margin = prog,s.c.vertex_array(prog,[])
    prog,vao = s.ec_margin
    mg = E.mg
    s.c.disable_direct(0x3000)
    s.c.enable_only(mg.BLEND)
    try:
        s.c.blend_func = mg.SRC_ALPHA,mg.ONE_MINUS_SRC_ALPHA
        s.put(prog,shade=q['ec_shade'])
        vao.render(vertices=3)
    finally:
        s.c.enable_only(mg.DEPTH_TEST)
        s.c.enable_direct(0x3000)


class SternPasses(list):
    """Keep the forward and reverse stern passes identical.

    ep_b.s15 adds its berth dressing after our shot has been assembled.
    Stop that extra layer at the lamp cut, while the deck is out of sight.
    """
    def insert(self, index, draw):
        if draw.__module__ == 'ep_b' and draw.__qualname__.startswith('flowers.'):
            return
        super().insert(index, draw)


def s15(s,t):
    frame = getattr(s,'t0',t)
    d = E.departure(s,t,camera(t,frame),E.words(206.,219.))
    p = d['ship']
    if GAP <= frame < SILK:
        d['sub'][0].update(edge=(.045,.021,.045),bed=3.9,col=(1.,.977,.91))
    if frame >= SILK:
        d['draw'] = SternPasses(d['draw'])
    if frame >= 215.46:
        return d
    d['things'] += stragglers(s,t)
    if GAP <= frame < GATE:
        d.update(pal=kit.mixpal(E.SPRING,E.POOL,.44),expo=.79,
                 sc=(1.,.4,-7.),sr=4.3)
    if GATE <= frame < SILK:
        morning = dict(E.SPRING,skyE=np.array([1.38,1.37,1.46]),
                       sunE=np.array([3.75,2.64,2.15]),sun=np.array([-.56,.37,.76]))
        d.update(pal=morning,expo=.99)
    if frame >= SILK:
        blue = sm(SILK,214.57,t)
        pal = kit.mixpal(E.SPRING,E.NIGHT,.81*blue)
        back = sm(214.52,215.46,t)
        d.update(pal=kit.mixpal(pal,d['pal'],back),
                 things=light_bank(s,d['things'],t))
    light = E.boat_pose(t,p)[2]
    d['ec_lamp'] = light
    d['ec_close'] = 1 if GAP <= frame < DOT else 2 if DOT <= frame < GATE else 0
    d['draw'][0] = gong.water_light(light,1.-.32*sm(OPEN,208.,t),t)
    d['draw'][-1] = water
    if frame >= DOT:
        d['ec_shade'] = (.42 if frame < GATE else .78 if frame < SILK else
                         .67*(1.-sm(214.71,215.43,t)))
        d['draw'].append(lyric_shadow)
    return d


# Keep the circular shot registry import safe in either entry order.
import film3_e as E
