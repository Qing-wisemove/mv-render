"""Second red rain and the continuous handoff to shot 15. All positions in metres, time in song seconds."""
from functools import lru_cache
from pathlib import Path
import math
import os

import moderngl as mg
import numpy as np

import gong
import kit
import sets
import floats
from kit import V3, nz, sm, place

CANAL, ARCH, LIGHT, DROP, RIBS = CUTS = (
    194.875, 196.625, 197.875, 199.25, 200.25)
# Choose this cut by frame centre so the bank camera has its original
# full +/- .90 s smoothing window from the very first frame of the wide.
BOW = 202+14/48
if 'mat_eb.glsl' not in kit.EXTRA:
    kit.EXTRA.append('mat_eb.glsl')
HALF = os.getenv('PETALS', 'half').strip().lower() != 'full'
MAN = V3(1.44, .215, -.133)

# A real early landing from floats.seeds, west of the stern.
IMPACT = (-3.3415582, -6.5468521, 199.54388)
# At the splice the two tableaux change behind the turning cloud.
# The lens continues on exactly the same curve on either side.
VEIL = 203.65
BANK = [
    # Approach from upriver. At the gust the deck and the step lie on
    # the same focal plane, without a lens change or a scaled canopy.
    (197., -9.72, 6.42, 4.36, -.95, .64, -5.53, .891, 0., 15.1, .006),
    (197.5, -9.24, 6.49, 4.34, -.52, .61, -5.86, .885, 0., 15.2, .006),
    (198.9, -8.03, 6.71, 4.14, .64, .53, -6.52, .880, 0., 15.4, .006),
    (200.2, -7.16, 6.82, 4.00, 1.16, .41, -6.71, .879, 0., 15.4, .006),
    (202.4, -5.78, 7.05, 4.00, 1.42, .35, -6.80, .879, 0., 15.3, .007),
    (203.65, -4.96, 7.45, 4.50, 1.58, .40, -6.81, .863, 0., 15.36, .016),
    (205.48, -2.65, 8.40, 5.98, 1.92, .48, -6.75, .838, 0., 15.46, .006),
]


def bank_camera(t):
    return E.camera(t, BANK)


def camera(t,frame=None):
    frame = t if frame is None else frame
    def lens(eye, direction, fov, focus, aperture):
        return dict(eye=eye, at=eye+direction, roll=0., fov=fov,
                    focus=eye+nz(direction)*focus, ap=aperture)
    if t < CANAL:
        # Preserve the incoming ray, skim the crown towards its far edge.
        k = sm(E.P14,195.04,t)
        hub = E.approach(t)+V3(1.62,2.305,-.062)
        src = E.camera(t,E.FALL)
        eye = kit.lerp(src['eye'],hub+V3(.12,.09,.56),sm(E.P14,194.92,t))
        return lens(eye,kit.lerp(src['at']-src['eye'],V3(-.20,-.10,-1.),k),
                    .364+.26*k,1.29-.84*k,.0023)
    if t < ARCH:
        k = sm(194.72,196.99,t)
        return lens(V3(12.85-4.4*k,.69-.37*k,-1.48-.64*k),
                    V3(-11.,.55,-2.08),.95,12.-4.*k,.006)
    if t < LIGHT:
        # Independent axial view from east to west through gong._bridge.
        # The reflected centre stays at the waterline, z = -4.55.
        k = sm(196.57,198.28,t)
        return lens(V3(31.72-5.5*k,.24,-4.55),V3(-7.,-.24,0.),
                    1.06,7.4+5.*k,.005)
    if t < DROP:
        k = sm(197.48,199.22,t)
        return lens(V3(13.6-3.7*k,1.34+1.93*k,-2.34+.72*k),
                    V3(-11.,-.18-1.28*k,-1.66),1.05,12.-3.*k,.009)
    if t < RIBS:
        x,z,_ = IMPACT
        k = sm(DROP,RIBS,t)
        # Clear the dipping blade before the impact. Its tip is just
        # upstream of the top edge for the first five frames.
        settle = sm(DROP-.06,199.70,t)
        return lens(V3(x+.035*k,.404+.031*k,z+.057+.053*(1.-settle)),
                    V3(0.,-1.,-.132),.81,.41+.025*k,.0011)
    if frame < BOW:
        # Fixed upward bearing. Move through the runner's circle, then out
        # under the rim. The hub and bamboo are still on the held umbrella.
        k = sm(200.14,202.32,t)
        out = sm(201.50,202.58,t)
        return lens(V3(2.86,1.855-.075*out,-6.63+.21*k+1.02*out),
                    V3(-.022,.48,-.23),1.43,.37-.08*k,.0013)
    return bank_camera(t)


def actors(s,t,p,eye):
    # Both states use the neighbour's hull and pendulum. No movement
    # between the two marks: the edit happens under opaque petals.
    if t >= VEIL:
        things, papers, light = ep_c.live_cast(s,t,p)
        m = ep_c.boat_pose(t,p)[0]@place(p)
        return things, papers, m, light

    boat, lamp, light = ep_c.boat_pose(t,p)
    if t < CANAL:
        # Ease into the rocking hull over the opening paper close-up.
        k = sm(193.81,194.39,t)
        boat = kit.lerp(kit.I4,boat,k)
        # Remove the slight contraction of a blended rotation, including
        # on the passenger and bamboo handle that inherit this pose.
        left, _, right = np.linalg.svd(boat[:3,:3])
        boat[:3,:3] = left@right
        lamp = kit.lerp(kit.I4,lamp,k)
        light = kit.lerp(E.lamp(p),light,k)
    things = [(v,mat,(lamp if mat==52 else boat)@pose,*extra)
              for v,mat,pose,*extra in E.boat(s,p,t)]
    people = E.figure(s,'he',p+MAN,t,.95)+E.aboard(s,p,t,'she')
    things += [(v,mat,boat@pose,*extra) for v,mat,pose,*extra in people]
    red = E.sleeve_paper(t,people[0][2])
    red['M'] = boat@red['M']
    return things, [red], boat@place(p), light


def words(t):
    sub = E.words(193., 206.)
    for line in sub:
        line.update(x=.046,y=.32,col=(1.,.966,.902),edge=(.084,.027,.062))
    if LIGHT <= t < DROP:
        sub[0].update(col=(.064,.012,.024),edge=(1.,.95,.85),light=0,bed=2.65)
    if t >= BOW:
        # Reserve the quiet left strip. No actor, deck or landing crosses it.
        for line in sub:
            line.update(x=.046,y=.32,col=(1.,.966,.902),edge=(.112,.038,.071))
        # Both silk lanterns cross the upper strokes in the upriver view.
        sub[0].update(x=.213,y=.28)
    return sub


def left_bank():
    """Return both peach terraces to the town quay at z=12. The outlines
    run from east to west so jia.revet's local +Z always faces the water."""
    import jia
    stone, leaves = [], []
    rng = np.random.default_rng(7125)
    for seed, edge, stair in [
            (310, [(-4.8,12.35),(-6.5,8.25),(-8.7,6.64),(-16.4,6.64),
                   (-18.5,7.45),(-21.3,12.35)], -13.6),
            (350, [(22.,12.35),(19.42,3.22),(17.95,1.87),(14.12,1.87),
                   (12.8,3.19),(10.7,12.35)], None)]:
        # A continuous slab backs the sloping courses and closes the joints
        # at the turns. Paving runs back to the existing street level.
        pts = np.array([(x,.946,z) for x,z in edge])
        centre = pts.mean(axis=0)
        stone.append((3,np.column_stack(([pts[-1],pts[0],centre],np.tile([0.,1.,0.],(3,1))))))
        front = min(pts[:,2])
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            vec = b-a
            span = np.linalg.norm(vec)
            angle = math.atan2(-vec[2],vec[0])
            R = kit.rot(0.,angle,0.)
            origin = V3(a[0],0.,a[2])
            blocks, plants = jia.revet(-.08,span+.08,0.,.52,seed+i)
            stone += jia.turned(blocks,angle,origin)
            for col in (0,3,6,9):
                plants[:,col:col+3] = plants[:,col:col+3]@R.T
            plants[:,:3] += origin
            if stair is not None and a[2]==b[2]==front:
                plants = plants[abs(plants[:,0]-stair)>1.44]
            leaves.append(plants)
            stone.append((3,np.column_stack(([a,b,centre],np.tile([0.,1.,0.],(3,1))))))
            stone += jia.turned([(99,kit.box((span/2,.33,-.14),
                                            (span+.08,1.22,.32)))],angle,origin)
            if i:
                # Through-stones and a broken apron round off the exposed toes.
                stone.append((99,kit.box(a-[0.,.48,0.],(.47,1.22,.47))))
                for j in range(5):
                    foot = origin+R@V3(rng.uniform(-.47,.32),.04,rng.uniform(.43,.84))
                    stone.append((99,jia._rock(foot,rng.uniform(.21,.46),rng)))
            # Narrow flagstones immediately behind the coping.
            n = max(2,round(span/1.17))
            stone += jia.turned([(99,kit.box(((j+.5)*span/n,.927,-.77),
                                             (span/n-.013,.07,1.14))) for j in range(n)],
                                angle,origin)
        if stair is not None:
            for j in range(6):
                stone.append((99,kit.box((stair,.97-.17*j-.28,front-.36-.32*j),
                                         (2.44+.046*j,.56,.41))))
        for x in ((-15.15,-12.06,-8.98) if stair else (17.46,)):
            stone.append((9,kit.tube([(x,-.21,front-.77),(x+.04,1.51,front-.77)],.103,12)))
            for h in (1.06,1.14,1.38):
                stone.append((9,kit.tube([(x+.032,h,front-.77),(x+.032,h+.044,front-.77)],.122,12)))
    return jia.merge(stone), [(kit.Sn.LEAF,np.concatenate(leaves).astype('f4'),2)]


def s14(s, t):
    frame = getattr(s,'t0',t)
    d = camera(t,frame)
    if abs(t-frame)>.02:
        return d  # kit.steady probe only
    p = E.approach(t)
    if t < DROP:
        things, inst = E.spring_pier(s,t)
        b, j = E.blossoms(s,t)
        # Keep every original trunk and blossom, replace just the two boxes.
        things += [item for item in b if item[1]!=80]
        inst += j
    else:
        import film3_f as F
        lamps = dict(west_lamp=.55) if 'west_lamp' in F.architecture.__code__.co_varnames else {}
        things = F.architecture(s,night=True,**lamps)+E.landscape(s,t,True)
        inst = F.woods(s,False)+F.batch(s,'orchard',lambda:F.orchard(s))[1]
        things += gong.birds(s,t,197.,(-12.,5.9,-14.),(7.,6.2,-18.),n=11)
        if hasattr(E,'lamp_post'):
            things += E.setpieces(s,'post',E.lamp_post)
    figures, u, ship, light = actors(s,t,p,d['eye'])
    things += figures
    pal, expo = E.SPRING, .86
    if t < CANAL or RIBS <= frame < BOW:
        # Same paper mesh and transform. Only its transmission is different
        # this close. Do not submit the normal opaque pass over it.
        paper = E.surface_mesh(s,'eb_paper',lambda:kit.F.umbrella(1.)[0])
        ribs = s.umbmesh(1.)[1]
        m = u[0]['M']
        things.extend([(paper,117,m,False),(ribs,9,m,True)])
        u = []
    elif t < ARCH:
        pal = kit.mixpal(E.SPRING,E.POOL,.50)
    elif t < LIGHT:
        things = [(*item[:4],dict(burn=.14)) if item[1]==99 else item for item in things]
        pal = dict(E.SPRING, sun=V3(-1.,.16,-.09), fogK=.0014,
                   glow=V3(1.86,.90,.39),skyE=V3(.62,.61,.78))
    elif t < DROP:
        pal = dict(E.SPRING, sun=V3(-1.,.24,-.31), sunE=V3(5.4,3.6,2.72),
                   glow=V3(2.05,1.1,.50),skA=V3(1.22,.9,.72))
        expo = 1.16
    elif t < RIBS:
        pal = E.POOL
    bank, reeds = s.set('eb_left_bank',left_bank)
    things += [(v,mat,kit.I4,True) for v,mat in bank]
    inst += list(reeds)
    speed = min(1., max(0., 200.-t)/1.64)
    settle = sm(200., 206.5, t)
    burn = 1.-.32*settle
    d.update(pal=pal, expo=expo, burn=burn, things=things, inst=inst, umbs=u,
             # The following line starts being laid out just before 206.5.
             sub=words(t)+E.words(206.,207.), water=E.REFLECT,
             sc=kit.lerp((0, 1, -7.7), (.672, 1., -6.), settle), sr=7.8+1.2*settle,
             ship_matrix=ship, lamp_pos=light,
             draw=[gong.water_light(light, 1.), flowers(p), cloud,
                   close_float if DROP <= t < RIBS else floats.draw, water(p, speed)]
                  if u else [floats.draw,water(p,speed)])
    return d


def s15(s,t):
    """Continue 3c with the same settled dry petals and trailing lyric."""
    q = ep_c.s15(s,t)
    p = q['ship']
    q['ship_matrix'] = ep_c.boat_pose(t,p)[0]@place(p)
    q['draw'].insert(1,flowers(p))
    if t < 207.65:
        q['sub'] = words(206.5)[-1:]+q['sub']
    return q


# Original branch tips for the sparse background flights in seeds().
@lru_cache(1)
def tips():
    import jia
    return np.concatenate([jia.sweep(jia.clear(v))[:, :3]
                           for v in sets.ferry_arr()[-2:]])


@lru_cache(1)
def stair_tips():
    # The very same mask and tree variants as the departure shot.
    import film3_f as F
    from types import SimpleNamespace
    _, flowers, _, keep = F.grove_data(SimpleNamespace())
    return flowers[keep,:3]


@lru_cache(1)
def gust():
    """Long separate flights. The river, mirror and main lens share world positions."""
    rng = np.random.default_rng(10491)
    rows = []
    def flight(t,n,depth,level,drift,phase,span,spread,near=False):
        # Wind is laid out in the wide camera even while looking up at bamboo.
        cam = bank_camera(t)
        smooth = kit.steady(None,lambda s,u:bank_camera(u),t,197.5,206.5,cam)
        eye, aim, fov, _ = smooth or (cam['eye'],cam['at'],cam['fov'],0.)
        forward = nz(aim-eye)
        right = nz(np.cross(forward,V3(0.,1.,0.)))
        up = nz(np.cross(right,forward))
        # Each long, rippled line has an uneven leading edge, gaps, and
        # individual strays. There is no shared point of convergence.
        a = rng.random((n,20))
        x = rng.uniform(-span,span,n)
        if near:
            # Long tails continue to flow through and beyond the brief wipe.
            x[:n//2] *= 3.2
        else:
            x += .031*np.sin(43*x+phase)
        d = depth*(1.+.19*np.sin(x*9.+phase)+.21*(a[:,5]-.5))
        h = level+.085*np.sin(8.*x+phase)+.19*x+.033*np.cos(18.*x-phase)
        h += rng.normal(0.,spread,n)*np.where(a[:,4]<.15,2.4,1.)
        if near:
            # The streams curl apart at the ends. Only their short
            # middle sections cross in front of the two silhouettes.
            center = .015+.025*np.sin(10.*x)+.095*x
            h = center+level+.40*np.sin(phase+6.*x)*np.minimum(.43,np.abs(x))**1.6
            h += rng.normal(0.,.019,n)*np.where(a[:,4]<.15,2.4,1.)
        sy = 2.*math.tan(fov*.5)*d
        sx = sy*16./9.
        a[:,:3] = eye+np.outer(d,forward)+np.outer(sx*x,right)+np.outer(sy*h,up)
        a[:,3] = t
        # Different speeds and vertical currents split the strands again.
        breeze = drift*(.82+.36*a[:,7]+.08*np.cos(10.*x+phase))
        fall = -.16+.19*math.sin(phase)+.22*(a[:,8]-.5)
        a[:,4:7] = (-np.outer(sx*breeze,right)+np.outer(sy*fall,up)
                    +np.outer(d*(.28*a[:,9]-.14),forward))
        a[:,7] = rng.uniform(.039,.060,n) if near else rng.uniform(.022,.041,n)
        if near:
            a[:n//2,7] *= .79
            a[:,7] *= 1.-.38*np.clip((np.abs(x)-.13)/.12,0.,1.)
            # Lift from below the frame and descend from the roofs
            # around the continuing horizontal flight along the river.
            lift = .12+1.25*np.sign(.08-level)*(abs(level-.08)>.042)
            a[:,4:7] += np.outer(sy*lift,up)
            a[:,7] *= .84
            a[:,4:7] += np.outer(sy*(.34*np.sin(15.*x+phase)+.39*(a[:,10]-.5)),up)
        elif t<202.6:
            a[:,7] *= 1.+.37*np.clip((202.6-t)/1.25,0.,1.)
        a[:,8:11] = (np.outer(sy*.012,right)+np.outer(sy*.022,up)
                    +np.outer(d*.031,forward))
        a[:,11] *= 6.283185
        a[:,16:19] = np.outer(sy,up)
        a[:,19] = 1. if near else 0.
        rows.append(a)

    # Crossing time, population, depth, height, speed, phase. All flows
    # travel from the houses at frame right towards the near left bank.
    for args in [(200.9,154,7.5,.115,.46,.3),
                 (201.47,116,6.8,-.102,.49,2.6),
                 (201.96,201,6.35,.22,.48,4.1),
                 (202.32,154,5.95,.014,.51,1.7),
                 (202.70,234,5.4,.11,.57,4.8),
                 (202.97,153,4.4,-.126,.69,.5),
                 (203.19,237,3.9,.19,.79,2.9),
                 (203.42,176,3.4,-.03,.85,1.7),
                 (203.84,168,4.8,.12,.78,5.9),
                 (204.26,124,6.5,.23,.56,4.2)]:
        flight(*args,.45,.021)
    for j,(h,phase) in enumerate([(-.021,4.2),(.044,5.1),(.085,2.1),
                                   (.126,1.4),(.158,3.3),(.185,.13)]):
        flight(VEIL,365,1.49+.11*(j%3),h,1.57+.24*(j%4),phase,.186,.033,True)
    return np.ascontiguousarray(np.concatenate(rows),dtype='f4')


@lru_cache(1)
def crosswind():
    """Two low eddies off the south trees and a higher answering flight
    from the steps. Each row is a point and velocity at the wave crest."""
    rng = np.random.default_rng(8934)
    flights = []
    for i,(t,n,x,y,z,vz) in enumerate([
            (195.57,176,8.6,1.45,-1.4,-3.3),
            (196.32,295,8.3,.97,-2.3,-4.2),
            (197.98,360,8.4,2.4,-1.26,-3.9),
            (198.43,540,8.2,2.25,-.36,-5.03),
            (198.58,430,5.1,2.84,-4.7,3.7),
            (198.92,190,8.5,2.15,-1.53,-4.3)]):
        a = rng.random((n,20))
        u = rng.normal(0.,1.85,n)
        a[:,0] = x+.61*np.sin(u+i)+rng.normal(0.,.95,n)
        a[:,1] = y+.50*np.sin(u*1.52+i)+.17*u+rng.normal(0.,.45,n)
        a[:,2] = z+u
        a[:,3] = t
        a[:,4] = -1.78+.94*a[:,4]
        a[:,5] = .65*np.cos(2.*u+i)+1.5*(a[:,5]-.5)-.25
        a[:,6] = vz*(.77+.46*a[:,6])
        a[:,7] = .022+.022*a[:,7]
        a[:,8:11] = .09+.14*a[:,8:11]
        a[:,11] *= 2.*math.pi
        a[:,16:19] = [0.,3.,0.]
        flights.append(a)
    return np.ascontiguousarray(np.concatenate(flights),dtype='f4')


GUST_VS = """#version 430
uniform mat4 VP;
uniform float T;
in vec4 twig, curl, wind, dye, stream;
out vec3 w,N;
out vec2 uv;
out vec4 E;
void main(){
    float dt=T-twig.w;
    float ph=wind.w+dt*(3.2+2.7*dye.z);
    vec3 p=twig.xyz+dt*curl.xyz;
    p+=wind.xyz*(sin(ph)-sin(wind.w));
    p+=stream.xyz*(.034*(cos(ph)-cos(wind.w))-.23*dt*dt);
    float spin=6.283185*dye.x+dt*(3.7+3.*dye.y)+.49*sin(ph);
    float pitch=wind.w+dt*(3.6+3.9*dye.w)+.68*cos(ph);
    vec3 X=vec3(cos(spin),0.,sin(spin));
    vec3 Z=vec3(-X.z,0.,X.x)*cos(pitch)+vec3(0.,sin(pitch),0.);
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    N=cross(Z,X);
    E=dye;
    float lift=smoothstep(200.28,200.58,T)*(1.-smoothstep(205.05,205.52,T));
    float r=curl.w*lift;
    w=p+r*(X*.76*uv.x+Z*uv.y);
    gl_Position=VP*vec4(w,1.);
    gl_ClipDistance[0]=w.y;
}
"""


def cloud(s, cm, VP, eye, t, q):
    if CANAL <= t < DROP:
        if not hasattr(s,'eb_wind'):
            vs = kit.rp(GUST_VS,'uniform mat4 VP;', 'uniform mat4 VP; uniform vec3 eye;')
            vs = kit.rp(vs,'float r=curl.w*lift;', '''
                float r=curl.w*smoothstep(.28,.62,distance(p,eye))
                        *(1.-smoothstep(1.35,1.75,abs(dt)));
            ''')
            # Translucent blush on the windward edge, even in silhouette.
            fs = kit.rp(E.PETF,'color*=Le*','color+=vec3(.25,.026,.056);color*=Le*')
            prog = s.c.program(vertex_shader=vs,fragment_shader=fs)
            buf = s.c.buffer(crosswind().tobytes())
            va = s.c.vertex_array(prog, [(buf,'4f 4f 4f 4f 4f/i','twig','curl','wind','dye','stream')])
            s.eb_wind = prog, va
        prog, va = s.eb_wind
        s.put(prog,**cm,SM=3)
        va.render(mg.TRIANGLE_STRIP,vertices=4,instances=len(crosswind()))
        return
    if t < 200.28 or t > 205.55:
        return
    if not hasattr(s, 'eb_cloud'):
        # Keep the left column low-contrast as the close spray crosses it.
        fs = kit.rp(E.PETF, 'o=vec4(air(color,w,eye),1.);', """
        vec2 st=gl_FragCoord.xy/sizeEB;
        float quiet=step(0.,eye.y)*(1.-smoothstep(.05,.15,abs(st.x-.088)))
                   *(1.-smoothstep(.20,.34,abs(st.y-.53)));
        color=mix(color,vec3(.19,.086,.112),.64*quiet);
        o=vec4(air(color,w,eye),1.);
        """)
        fs = kit.rp(fs, 'void main(){', 'uniform vec2 sizeEB;\nvoid main(){')
        prog = s.c.program(vertex_shader=GUST_VS,fragment_shader=fs)
        buf = s.c.buffer(gust().tobytes())
        va = s.c.vertex_array(prog, [(buf,'4f 4f 4f 4f 4f/i','twig','curl','wind','dye','stream')])
        s.eb_cloud = prog, va
    prog, va = s.eb_cloud
    s.put(prog, **cm, SM=3, sizeEB=(float(s.W),float(s.H)))
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=len(gust()))


@lru_cache(maxsize=1)
def seeds(half):
    """Air and dry land only. Every water contact belongs to floats."""
    rng = np.random.default_rng(314159)
    rand = rng.random
    groups = []

    def rows(n, kind):
        a = np.zeros((n, 16), 'f4')
        a[:, 12:] = rand((n, 4))
        a[:, 3] = kind
        groups.append(a)
        return a

    # Advance past the old carpet, treads and deck so the approved gust
    # keeps the exact same random draws. No wet instances in this buffer.
    rng.bit_generator.advance(143000*6+36000*2+3800*4)
    rng.integers(0,6,3800)
    rng.bit_generator.advance(3800*3+260*7)
    north = tips()
    islands = [(-12.15, .65, 10.4, 1.74, 8, 1.25), (-9.45, .4, 7.85, 1.28, 5, .28),
               (14.43, .38, 2.83, 1.49, 13, 2.3), (15.89, .5, 5.60, 1.91, 8, -.6)]
    south = sets.grove(islands, near=True)[2][:, :3]

    def spray(src, x, z, start, n):
        pool = src[(abs(src[:, 0]-x)<2.8) & (abs(src[:, 2]-z)<2.8)]
        a = rows(n, 0)
        a[:, :3] = pool[rng.integers(len(pool), size=n)]
        a[:, 3] = start+.32*rand(n)+.045*(x-a[:, 0])
        a[:, 8] = a[:, 0]-1.6-5.4*rand(n)
        if x < -9.:
            a[:, 8] = -14.91+abs(a[:, 8]+14.91)
        a[:, 9] = .002
        reach = 6.1 if z > 0 else 5.1
        a[:, 10] = (7.4-reach*rand(n)) if z > 0 else (-7.7+reach*rand(n))
        a[:, 11] = a[:, 3]+1.24+.26*a[:, 1]+1.21*rand(n)
        a[:, 4:7] = .46*a[:, :3]+.54*a[:, 8:11]
        a[:, 5] = a[:, 1]*(.68+.28*rand(n))
        a[:, 7] = .54*a[:, 3]+.46*a[:, 11]
        return a

    for i, (x, z) in enumerate([(4.3,-10.95), (-9.45,7.85), (-4.35,-10.75),
                                (-9.45,7.85), (-9.6,-11.2), (-12.15,10.4),
                                (-15.4,-11.4), (-12.15,10.4)]):
        a = spray(south if z>0 else north, x, z, 194.76+.172*i, 4900 if i < 6 else 2400)
        # Two curling sheets released by each crown. Close to the bank
        # the leading clump rises, then pulls a looser tail downriver.
        crest = np.sin(1.51*a[:,0]+.83*a[:,2]+i)
        tail = a[:,13]**2
        a[:,3] += .17*crest+.21*tail+.41*(a[:,15]-.5)
        a[:,7] = a[:,3]+.66+.30*tail+.15*a[:,12]
        a[:,4] = a[:,0]-1.8-2.1*tail-.54*crest
        a[:,5] = .79*a[:,1]+.68+.63*crest-.87*tail+.74*(a[:,14]-.5)
        side = np.sign(z)
        a[:,6] = .32*a[:,2]+side*(3.80+.84*crest-1.68*tail+1.08*(a[:,14]-.5))
        if z > 0:
            a[:,6] -= .89+.43*tail  # lift the far spray clear of the lyric
        a[:,10] = side*(7.69-(2.72 if z<0 else 3.48)*a[:,15]**1.35)
        a[:,11] = a[:,7]+.73+.255*a[:,5]+.58*a[:,14]

    # A coil blows down from the unseen overhanging crown. Its knots are
    # world positions in a sloping, metre-thick sheet, never screen sprites.
    n = 32000
    a = spray(south, 14.43, 2.83, 194.89, n)
    a[:, 7] = 195.72+1.22*(1.-(1.-rand(n))**.65)
    h = a[:, 7]-196.36
    a[:, 4] = 8.24-1.13*h+1.28*(rand(n)-.5)
    a[:, 5] = 2.77-.27*h+3.42*(rand(n)-.5)
    a[:, 6] = -.87-.68*h+5.93*(rand(n)-.5)
    a[:, 8] = a[:, 4]-2.6-5.2*rand(n)
    a[:, 10] = a[:, 6]-2.3*rand(n)
    a[:, 11] = a[:, 7]+1.14+.27*a[:, 5]+.42*rand(n)

    if half:
        # Leave gaps between the curling sprays on either bank.
        for i in range(8):
            groups[i] = groups[i][::3]
        groups[-1] = groups[-1][::60]
    # Store the dry landing separately so it cannot change the approved
    # launch, the tangent at the crest or the near-lens trajectories.
    landings = []
    for i, a in enumerate(groups):
        south = i%2==1 or i==8
        bank = np.empty((len(a),4),'f4')
        if south:
            bank[:,0] = -12.15+2.88*np.sin(a[:,0]*1.74+a[:,12])+a[:,14]-.5
            bank[:,1] = .604
            bank[:,2] = 9.7+1.77*np.cos(a[:,2]+a[:,15])+.56*a[:,13]
        else:
            bank[:,0] = .39*a[:,0]+.61*a[:,8]
            bank[:,1] = .956
            bank[:,2] = -10.26-1.3*a[:,13]-.29*np.cos(a[:,0]*2.3)
        bank[:,3] = a[:,11]+(2.62 if i==8 else .75)
        landings.append(bank)
    # A few hundred loose falls to the steps, not a uniform layer per tread.
    r = np.random.default_rng(9671)
    n = 1040
    a = rows(n,0)
    j = r.integers(0,23,n)
    step = r.choice([0,1,2,3,4,5],23,p=[.08,.12,.23,.09,.21,.27])[j]
    corner = r.choice([-1.,1.],23)*r.uniform(1.57,2.14,23)
    corner[::3] = r.uniform(-1.72,1.72,len(corner[::3]))
    a[:,8] = np.clip(corner[j]+r.normal(0,.22,n),-2.13,2.13)
    a[:,9] = .054+.18*step+.0015*a[:,12]
    a[:,10] = -8.277-.34*step+.245*r.random(n)**2.5
    a[:,11] = 191.
    # A scattered tail from the same crown as the passing cloud.
    tail = a[-285:]
    north = stair_tips()
    pool = north[(north[:,0]>2.6)&(north[:,0]<5.7)&(north[:,1]>2.5)&(north[:,2]>-12.)]
    tail[:,:3] = pool[r.integers(len(pool),size=len(tail))]
    tail[:,3] = 200.85+2.67*tail[:,12]
    tail[:,11] = tail[:,3]+1.92+.81*tail[:,14]
    tail[:,4:7] = .55*tail[:,:3]+.45*tail[:,8:11]
    tail[:,5] += .38+.41*tail[:,15]
    tail[:,6] += .85
    tail[:,7] = .53*tail[:,3]+.47*tail[:,11]
    a = rows(135,-3)
    a[:,8] = -.44+1.56*rand(len(a))
    a[:,9] = .229
    a[:,10] = -.49+.98*rand(len(a))
    a[:,11] = 191.
    landings.extend(groups[i][:,8:12] for i in (-2,-1))
    return np.ascontiguousarray(np.column_stack((np.concatenate(groups),
                                                  np.concatenate(landings))))


# The curved track is used only for the water normal behind the stern.
LANE = """
// Invert approach(): x of the hull centre when its stern crossed here.
float zEB(float x){
    float d=max(0.,(1.2-x)/.94);
    float f=d>.82 ? d+.82 : sqrt(3.28*d);
    return -6.75+2.20*smoothstep(0.,4.60,f);
}
"""

PETAL_VS = """#version 430
uniform mat4 VP;
uniform vec3 eye, ob, hub;
uniform float T, sparse;
uniform mat4 ship;
in vec4 src, knot, dst, a, land;
out vec3 w, N;
out vec2 uv;
out vec4 E;
void main(){
    E=a;
    uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
    float ph=6.283185*a.x;
    float dt=T-land.w;
    float flight=dt;
    if(src.w>0. && src.w<197.)
        flight=mix(T-dst.w,dt,smoothstep(knot.w+.21*(dst.w-knot.w),dst.w,T));
    float fly=1.-smoothstep(-.36,0.,flight);
    float size=.022+.016*a.y;
    if(src.x>10. && src.w>0.)size*=1.+.36*fly;
    if(src.x<=10. && src.w>0. && src.w<197.)
        size*=1.-.24*fly*(1.-smoothstep(196.86,197.60,T));
    vec3 c=land.xyz;
    float spin=ph+fly*flight*(3.+4.*a.y);
    float pitch=fly*(1.35+.85*sin(flight*4.1+ph));
    if(src.w<0.){
        c=(ship*vec4(c,1.)).xyz;
        size*=.62;
    }else if(src.w>0.){
        float age=T-src.w;
        size*=smoothstep(0.,.095,age);
        if(dt<0.){
            vec3 v=(dst.xyz-src.xyz)/(dst.w-src.w);
            if(T<knot.w){
                float h=knot.w-src.w;
                float k=clamp(age/h,0.,1.);
                c=mix(src.xyz,knot.xyz,k*k*(3.-2.*k))+h*v*k*k*(k-1.);
            }else{
                float h=land.w-knot.w;
                float k=clamp((T-knot.w)/h,0.,1.);
                c=mix(knot.xyz,land.xyz,k*k*(3.-2.*k))
                   +h*k*(1.-k)*((1.-k)*v-k*vec3(-.22,-.84,0.));
                // Coast through the original crest before curling back to
                // the stone. The lee spray stays on its own bank.
                if(src.w<197.){
                    float span=dst.w-knot.w;
                    float f=clamp((T-knot.w)/span,0.,1.);
                    vec3 coast=mix(knot.xyz,dst.xyz,f*f*(3.-2.*f))
                              +span*f*(1.-f)*((1.-f)*v-f*vec3(-.22,-.84,0.));
                    c=mix(coast,c,smoothstep(.21,.96,f));
                }
            }
            float sway=fly*smoothstep(0.,.48,age);
            c+=sway*vec3(.17*sin(4.1*flight+ph),.085*sin(5.2*flight+ph),
                         .19*cos(3.*flight+ph));
        }
    }else size*=.63;
    // Gentle thinning across the lettering and in the sightline to the boat.
    // In the mirror the same particles keep their world coordinates.
    float lens=distance(c,eye);
    // The left bank recedes behind the lyric. Give its distant petals
    // a little more silhouette without increasing any near-camera size.
    if(src.z>5. && src.w>0. && src.w<197.)
        size*=1.+.35*fly*smoothstep(6.,12.,lens)*(1.-smoothstep(196.86,197.60,T));
    size*=smoothstep(.60,mix(.93,1.34,smoothstep(198.,200.,T)),lens);
    vec4 h=VP*vec4(c,1.);
    vec2 st=.5+.5*h.xy/max(.01,h.w);
    if(eye.y>0.){
        float lyric=1.-smoothstep(.052,.108,abs(st.x-.094));
        lyric*=1.-smoothstep(.225,.34,abs(st.y-.54));
        size*=1.-lyric*(.45+.48*fly);
    }
    if(fly>0. && eye.y>0.){
        vec4 b=VP*vec4(ob+vec3(.62,1.06,0.),1.);
        vec4 r=VP*vec4(hub,1.);
        vec2 offset=(st-.5-.5*b.xy/max(b.w,.01))*vec2(1.778,1.);
        float keep=1.-smoothstep(.038,.135,length(offset));
        vec2 red=(st-.5-.5*r.xy/max(r.w,.01))*vec2(1.778,1.);
        keep=max(keep,1.-smoothstep(.034,.086,length(red)));
        keep*=smoothstep(194.62,195.35,T)*(1.-smoothstep(197.5,197.88,T));
        size*=1.-fly*.86*keep;
        size*=1.-fly*sparse*(1.-smoothstep(3.,6.,lens))*.89;
    }
    vec3 X=vec3(cos(spin),0.,sin(spin));
    vec3 Z=vec3(-X.z,0.,X.x)*cos(pitch)+vec3(0.,sin(pitch),0.);
    N=cross(Z,X);
    w=c+size*(X*.76*uv.x+Z*uv.y);
    gl_Position=VP*vec4(w,1.);
    gl_ClipDistance[0]=w.y;
}
"""


def flowers(p):
    def draw(s, cm, VP, eye, t, q):
        if not hasattr(s, 'eb_flowers'):
            prog = s.c.program(vertex_shader=PETAL_VS, fragment_shader=E.PETF)
            data = seeds(HALF)
            buf = s.c.buffer(data.tobytes())
            va = s.c.vertex_array(prog, [(buf, '4f 4f 4f 4f 4f/i', 'src', 'knot', 'dst', 'a', 'land')])
            s.eb_flowers = prog, va, len(data)
        prog, va, n = s.eb_flowers
        s.put(prog, **cm, SM=3, ob=tuple(p), ship=q['ship_matrix'].T, sparse=float(HALF),
              hub=tuple(q['umbs'][0]['M'][:3, 3]))
        va.render(mg.TRIANGLE_STRIP, vertices=4, instances=n)
    return draw


def close_float(s,cm,VP,eye,t,q):
    # Reuse the exact river population, motion and silhouette. Resolve
    # the colour at the base and the fine veins visible at this scale.
    if not hasattr(s,'eb_macro'):
        vs = Path(__file__).with_name('floats.glsl').read_text(encoding='utf8')
        fs = kit.rp(E.PETF,'y>.93+.59*abs(uv.x)',
                    'y>.993-.064*exp(-48.*uv.x*uv.x)+.007*sin(uv.x*22.)')
        fs = kit.rp(fs, 'o=vec4(air(color,w,eye),1.);', '''
            float a=atan(uv.x,1.19+uv.y);
            float fleck=vn(uv*98.);
            float vein=pow(.5+.5*cos(65.*a+.69*sin(3.*uv.y)+.53*fleck),5.);
            float rim=smoothstep(.77,1.,length(vec2(uv.x/(.62+.39*y),uv.y)));
            vec3 dye=mix(vec3(.28,.003,.024),vec3(.96,.24,.34),smoothstep(.13,.97,y));
            dye*=.80+.17*fleck+.27*vein-.22*uv.x;
            dye*=1.-.23*exp(-95.*pow(abs(uv.x+.07*sin(y*4.)),2.));
            o=vec4(.10*color+dye+vec3(.27,.16,.12)*rim,1.);
        ''')
        prog = s.c.program(vertex_shader=vs,fragment_shader=fs)
        buf = s.c.buffer(floats.seeds().tobytes())
        va = s.c.vertex_array(prog,[(buf,'4f 4f 4f 4f/i','rest','source','eventData','pigment')])
        s.eb_macro = prog, va
    prog, va = s.eb_macro
    s.put(prog,**cm,SM=3,sceneTime=float(t))
    va.render(mg.TRIANGLE_STRIP,vertices=4,instances=len(floats.seeds()))


def berth_shadow(source):
    # Ambient occlusion where the two dark vertical faces nearly meet.
    # It falls away with their separation, leaving the reflected highlights.
    return kit.rp(source, 'col*=1.-.52*cut;', """
    col*=1.-.52*cut;
    float lipEB=(1.-smoothstep(.0,.54,abs(p.y+7.98)))
               *(1.-smoothstep(1.75,2.29,abs(p.x)));
    float hullEB=(1.-smoothstep(.65,1.62,abs(p.y-boat.y)))
                *(1.-smoothstep(1.85,3.18,abs(p.x-boat.x)));
    col*=1.-.79*lipEB*hullEB*smoothstep(197.5,199.9,T);
    """)


def water_source(source):
    """Use the shared slope kernel on the curved approach, with the
    original reflected scene, lantern, depth, glints and colour grade."""
    wake = Path(__file__).with_name('wake.glsl').read_text(encoding='utf8')
    fs = kit.rp(source, 'float bell(float x)', LANE+wake+'\nfloat bell(float x)')
    start = fs.index('float eddy=0.;')
    end = fs.index('vec3 N=normalize(vec3(-s.x,1.,-s.y));', start)
    slope = """
    float zTrail=zEB(min(boat.x,p.x+3.12));
    s+=scull(p,vec2(boat.x,zTrail),.94*boat.z,T-193.7,0,0.,.5*fp);
    // Small pressure rings from successive rises at either waterline.
    for(int i=0;i<4;i++){
        float side=(i&1)==0 ? -1. : 1.;
        float h=fract(.42*T+.273*float(i));
        vec2 off=p-boat.xy-vec2((i<2 ? -1.45 : 1.79),side*.612);
        float r=length(off);
        float arc=r-.93*h;
        float pulse=sin(3.14159*h)*exp(-54.*arc*arc-1.2*h);
        s+=.027*(1.-smoothstep(205.54,206.5,T))*pulse*sin(29.*arc)*off/max(.01,r)*smoothstep(0.,.22,side*off.y);
    }
    """
    if 'float facet=0.;' in fs[start:end]:  # merged departure shader
        slope += 'float facet=0.;\n'
    fs = berth_shadow(fs[:start]+slope+fs[end:])
    # The calm patch is only seen at macro distance. A short gravity wave
    # and a trailing ripple reflect the bright western sky at grazing angles.
    x,z,hit = IMPACT
    return kit.rp(fs, 'col=mix(air(col,w,eye),col,.72*wave.w);', """
    if(T>=199.25 && T<200.25){
        vec2 delta=p-vec2(%f,%f);
        float age=max(0.,T-%f);
        float dist=length(delta);
        float chop=fbm(32.*delta+vec2(-age,.7*age));
        float edge=dist-.022-.28*age+.004*(chop-.5)+.0015*(fine-.5);
        float width=.004+.006*age;
        float slopeEB=(bell((edge-.004)/width)-bell((edge+.009)/width)
                     +.52*bell((edge+.038)/width)-.45*bell((edge+.053)/width));
        slopeEB*=smoothstep(0.,.06,age)*exp(-1.55*age)*smoothstep(.023,.05,dist);
        slopeEB*=.56+.51*chop;
        vec2 grad=delta/max(.001,dist)*slopeEB+.56*s;
        vec3 dir=reflect(d,normalize(vec3(-grad.x,1.,-grad.y)));
        float sheen=smoothstep(.32,.94,dot(dir,normalize(vec3(-.59,.51,-.48))));
        vec3 pool=vec3(.003,.007,.016)+.015*col;
        pool+=vec3(.48,.28,.20)*pow(sheen,4.)+vec3(.066,.11,.17)*slopeEB*slopeEB;
        pool+=vec3(.60,.47,.48)*pow(max(0.,dot(dir,normalize(vec3(.14,.63,-.76)))),35.);
        // Glancing amber light breaks up on the two wave fronts.
        vec3 glint=normalize(vec3(-.29,.89,.32));
        pool+=vec3(1.4,.63,.31)*pow(max(0.,dot(dir,glint)),84.);
        vec2 wet=delta-vec2(.050*age,0.);
        float lip=length(vec2(dot(wet,vec2(-.88,-.47))*1.60,dot(wet,vec2(.47,-.88))));
        pool+=vec3(.29,.112,.08)*smoothstep(.0,.1,age)*bell((lip-.041)*286.)
             *smoothstep(-.035,.031,wet.y);
        col=pool*(.73+.36*chop+.18*fine);
    }
    col=mix(air(col,w,eye),col,.72*wave.w);
    """ % (x,z,hit))


def water(p, speed):
    def draw(s, cm, VP, eye, t, q):
        if eye[1] <= 0:
            return
        if not hasattr(s, 'eb_water'):
            fs = water_source(E.WATER)
            prog = s.c.program(vertex_shader=kit.VQ, fragment_shader=fs)
            s.eb_water = prog, s.c.vertex_array(prog, [])
        prog, va = s.eb_water
        s.c.disable_direct(0x3000)
        s.rf[0].use(0)
        s.put(prog, **cm, iVP=np.linalg.inv(VP).T, RB=0, lp=tuple(q['lamp_pos']),
              boat=(p[0],p[2],float(speed),-8.5),
              wave=(0.,.42-.29*sm(200.,206.48,t),100.,0.))
        va.render(vertices=3)
        s.c.enable_direct(0x3000)
    return draw


# The parent also imports this module when it assembles SHOTS.
import film3_e as E
import ep_c

# The virtual key makes the tangent at the join equal to 3c's entrance.
BANK.append(ep_c.START)
BANK.append((207.5, *(np.array(BANK[-2][1:])+(207.5-BANK[-2][0])*np.array(ep_c.START_RATE))))
