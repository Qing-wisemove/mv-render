"""232–248. Dusk on the steps, one spring morning on the other side of the post."""
from functools import lru_cache
from math import sin, cos, atan2
import os
from pathlib import Path
import numpy as np
import kit
from kit import V3, nz, sm, lerp, place
import gong
import film3_e as E
import floats

CUT, HIDDEN = 233.875, 237.125
HALF = os.getenv('PETALS','half').strip().lower() != 'full'
DOCK = V3(1.2,0.,-6.75)
# Look along the gallery from upstream: the stair and bow are then at
# equal depth during the wipe. The original lamp stays at its own bay.
POST = V3(-13.60,0.,9.933)
AIM = V3(1.46,1.16,-7.32)
OUT = nz(POST-AIM*[1,0,1])
SIDE = V3(OUT[2],0.,-OUT[0])
ANGLE = atan2(OUT[0],OUT[2])
EVENING = E.palette('spring', skA=(.54,.59,.71), skB=(.21,.32,.51),
    sun=(-.31,.24,-.92), sunE=(1.18,1.10,1.25), skyE=(.78,.91,1.19),
    glow=(.50,.48,.52), upC=(.56,.65,.84), dnC=(.17,.19,.28),
    m1=(.27,.30,.44),m2=(.42,.46,.58),fogK=.007,fogM=.74,sprd=.13)
MORNING = E.palette('spring', skA=(1.30,.87,.50), skB=(.44,.62,.82),
    sun=(.82,.30,-.50), sunE=(7.8,4.55,2.03), skyE=(1.39,1.28,1.18),
    glow=(2.68,1.32,.48), upC=(.98,.79,.62), dnC=(.27,.19,.22),
    m1=(.39,.34,.44),m2=(.72,.57,.49),fogK=.0044,fogM=.72,sprd=.089)


def daylight(t):
    return sm(236.94,237.31,t)*(1.-sm(246.86,247.79,t))


def pier():
    box = kit.box
    wood = [box((0,4.785,-.163),(.372,9.57,.32)),
            box((0,8.18,-.085),(1.31,1.87,.12)),
            box((0,9.36,-.15),(2.68,.18,.42))]
    for j in (-1,1):
        wood += [box((.62*j,8.18,-.027),(.092,1.94,.104)),
                 kit.beam((0,6.73,-.165),(.64*j,7.50,-.165),.12,.16)]
    for y in (7.26,9.10):
        wood.append(box((0,y,-.024),(1.37,.09,.095)))
    cord = kit.rot(0.,-ANGLE,0.)@(V3(6.23,0.,9.933)-POST)
    wood += [kit.tube([cord+[0.,5.,0.],cord+[0.,9.34,0.]],.007,7),
             kit.tube([cord+[0.,4.64,0.],cord+[0.,4.41,0.]],[.009,.033],9)]
    return [(np.concatenate(wood),9), (box((0,.4,-.15),(.62,1.24,.59)),3)],[]


def gallery(s,t):
    import film3_f as F
    things = F.batch(s,'ed-pier',pier,place(POST,ANGLE),False)[0]
    # Original CAM17B silk lantern, same local coordinates for material 52.
    mount = place(V3(6.23,4.818,9.933)-gong.LAMP)
    for v,m,*_ in gong.boat(s,DOCK,0.,t):
        if m==52:
            things.append((v,m,mount,False,dict(burn=1.)))
    return things


def stair():
    # F.trace leaves the centre of the former walking route bare. Fill
    # a few sheltered pockets, keeping the risers and the foot mark dry.
    rng = np.random.default_rng(23914)
    base = kit.H0_petal(5,4)
    petals = []
    for j,x0,n in [(1,-.62,22),(2,.28,14),(3,-.39,35),(4,.71,18),(5,-.53,11)]:
        for _ in range(n):
            x = rng.normal(x0,.18)
            if abs(x)>.97 or (j==1 and abs(x)<.33):
                continue
            p = V3(x,.055+.18*j,-8.01-.34*j-.24*rng.random()**.45)
            r = kit.rot(0.,rng.uniform(0.,6.283),0.)
            v = base.copy()
            v[:,:3] = p+rng.uniform(.017,.029)*(v[:,:3]@r.T)
            v[:,3:6] = v[:,3:6]@r.T
            petals.append(v)
    return [(np.concatenate(petals),89)],[]


def _glide(t):
    # Travel along the face, focused on the two banks. No key or focus
    # jump at the instant the off-camera arrangement changes.
    dt = t-HIDDEN
    eye = POST+OUT*.588+SIDE*(1.82*dt+.005*dt**3)
    eye[1] = 8.61
    return np.r_[eye,AIM,.678,0.,.018]


@lru_cache(1)
def _push():
    import film3_f as F
    return F.rail(*[(u,*_glide(u)) for u in (237.5,238.,238.5)],
        # Pass below the end of the fixed overhanging peach bough.
        (239.6,-10.01,7.61,12.08,1.53,1.18,-7.30,.681,0.,.016),
        (241.3,-6.41,6.86,10.68,1.70,1.23,-7.19,.693,0.,.014),
        (243.1,-2.67,7.47,7.55,1.85,1.28,-7.02,.694,0.,.012),
        (244.8,.16,8.68,4.13,2.02,1.42,-6.88,.68,0.,.010),
        (246.,1.53,8.33,.04,2.16,1.68,-6.76,.65,0.,.008),
        (246.8,2.03,6.52,-3.06,2.19,2.04,-6.72,.594,0.,.006),
        (247.4,2.17,4.61,-5.26,2.19,2.27,-6.64,.49,0.,.003),
        (247.8,2.19,3.61,-5.99,2.19,2.29,-6.49,.414,0.,.002),
        (248.,2.19,3.24,-6.25,2.19,2.29,-6.47,.375,0.,.0012))


@lru_cache(1)
def _dip():
    import film3_f as F
    return F.rail(*[(u,*_glide(u)) for u in (237.4,237.8)],
        (238.7,-11.46,8.04,11.82,1.47,1.29,-7.29,.684,0.,.017),
        (239.9,-8.42,6.05,10.66,1.56,1.14,-7.18,.728,0.,.019),
        (241.,-5.26,3.69,9.02,1.73,.62,-7.04,.777,0.,.027),
        (241.82,-3.26,3.17,7.3,1.83,.31,-6.96,.82,0.,.014),
        (242.56,-2.00,4.10,6.03,1.87,.24,-6.92,.852,0.,.010),
        (243.24,-.96,4.96,5.54,1.94,.46,-6.91,.845,0.,.010),
        (244.24,-.29,6.37,5.07,2.01,1.09,-6.87,.792,0.,.010),
        (245.18,.66,8.62,3.00,2.07,1.48,-6.84,.676,0.,.0095),
        (246.,1.53,8.33,.04,2.16,1.68,-6.76,.65,0.,.008))


def _rail(t):
    if t <= 237.8:
        return _glide(t)
    # The five shutter smoothing taps reach back 0.8 s before 246.
    if t >= 245.18:
        return _push()(t)
    return lerp(_dip()(t),_push()(t),sm(244.72,245.18,t))


def camera(t):
    import film3_f as F
    if t < CUT:
        d = F.lens(F.CAM17,t)
        blur = 1.-sm(232.,232.45,t)+sm(233.42,CUT,t)
        d['focus'] = lerp(d['at'], d['eye'], .60*blur)
        d['ap'] = .003+.009*blur
        return d
    d = F.lens(_rail,t)
    if t > 246.:
        d['focus'] = lerp(d['at'],V3(2.18,2.39,-6.51),sm(246.,247.8,t))
    return d


def hull(t):
    # Same pitches, pivot and phase as the neighbouring live_cast at
    # scene second 206.5. There is no outbound surge in this shot.
    def roll(u):
        return .010*sin(1.71*u+.68)+.0045*sin(2.86*u-.4)
    def pitch(u):
        return .0028*sin(1.53*u+.2)+.0016*cos(2.35*u)
    heave = .009*sin(1.77*t)+.004*cos(3.08*t+.67)
    boat = place(DOCK+[0.,heave,0.],floats.yaw(t),pitch(t),roll(t))@place(-DOCK)
    pivot = DOCK+[gong.LAMP[0],1.60,gong.LAMP[2]]
    lamp = boat@place(pivot, rz=-2.6*pitch(t-.31)+.010*sin(2.36*t+.62),
                      rx=-1.35*roll(t-.38)+.007*sin(2.02*t))@place(-pivot)
    return boat,lamp


def cast(s,t,together):
    boat,lamp = hull(t)
    people = []
    for v,m,M,*tail in gong.boat(s,DOCK,0.,t):
        people.append((v,m,(lamp if m==52 else boat)@M,*tail))
    a = V3(2.45,.225,-6.642) if together else E.HE
    b = V3(2.033,.225,-6.727) if together else V3(3.32,.225,-7.067)
    papers = []
    for who,p,yaw,onboard in [('he',a,-1.48 if together else .94,together),
                              ('she',b,-1.25 if together else -2.15,True)]:
        pose = boat if onboard else kit.I4
        actor = gong.tiny(s,who,p,yaw,t)
        for v,m,M,*tail in actor:
            people.append((v,50 if together else m,pose@M,*tail))
        if together and who=='she':
            continue
        u = E.sleeve_paper(t,actor[0][2],who=='she',together)
        u['M'] = pose@u['M']
        papers.append(u)
    return people,papers,(lamp@np.r_[DOCK+gong.LAMP,1.])[:3]


def swallows(s,t):
    if t < 237.1 or t > 245.:
        return []
    # Staggered takeoffs from the low eaves, banking downstream.
    out = []
    for i in range(7):
        age = t-238.91-.098*i
        if age < -.56:
            continue
        height = 2.12+.39*cos(5.*i)
        rise = height*(1.-np.exp(-1.36*age))
        p = V3(-2.61-.43*i+4.28*age,5.48+.23*sin(i*3.9)+rise+.38*age,
               -14.23+.18*cos(i*4.5)+1.21*age)
        lift = 1.36*height*np.exp(-1.36*age)+.38
        start = t-age-.27*i
        for v,m,mat,sh in gong.birds(s,t,start,(0.,0.,0.),(4.28,lift,1.21),n=1):
            mat[:3,3] = p
            mat[:3,:3] *= .57+.076*cos(i*7.95)
            out.append((v,m,mat,sh))
    return out


@lru_cache(None)
def moored(half=HALF):
    # Retain every seed. Only unreleased flowers can sit out this breeze.
    # Delay takeoff and landing together to preserve their original pose.
    a = floats.seeds().copy()
    hold = (a[:,7]>206.5) & (a[:,15]>(.16 if half else .32))
    a[hold,2] += 32.
    a[hold,7] += 32.
    a[a[:,8]>=206.5,8] = 500.
    a[a[:,10]>=206.5,10] = 500.
    a.setflags(write=False)
    return a


def pendant():
    # Continue the outer fork of F.close_blossom at its original world
    # anchor. Both wood and flowers use the same sway as that bough.
    rng = np.random.default_rng(282)
    pts = np.array([[-1.10,8.91,7.24],[-1.5,8.43,7.67],[-1.77,7.84,8.06],
                    [-1.94,7.40,8.45],[-2.01,6.64,8.45],[-2.40,5.86,8.65],
                    [-2.46,5.29,8.47],[-2.87,4.65,8.12],[-3.56,4.22,7.94],
                    [-4.04,4.10,7.83],[-4.48,3.89,7.75],[-4.64,3.81,7.66]])
    wood = [kit.tube(pts,np.linspace(.048,.003,len(pts)),8)]
    buds = []
    for j,p in enumerate(pts[3:]):
        for k in range(3):
            a = 2.37*j+2.8*k
            length = rng.uniform(.30,.72)*(1.-.055*j)
            d = V3(cos(a)-.34,-.54,sin(a)*.64)
            f = np.linspace(0.,1.,6)[:,None]
            twig = p+length*f*(d+f*V3(.21,.53,.12))
            twig[1:] += rng.normal(0.,.014,(5,3))
            wood.append(kit.tube(twig,np.linspace(.009,.001,6),6))
            for q in twig[2:]:
                buds.extend(q+rng.normal(0.,.027,(rng.integers(2,6),3)))
    buds = np.asarray(buds)
    r = rng.uniform(.019,.038,(len(buds),1))
    x = nz(rng.normal(size=buds.shape))
    y = nz(np.cross(x,rng.normal(size=buds.shape)))
    flowers = np.column_stack((buds,x*r,y*r,np.cross(x,y)*r,rng.random((len(buds),4))))
    return [(np.concatenate(wood),22)],[(kit.trees.flower(),flowers,21)]


@lru_cache(1)
def blossom_fall():
    import film3_f as F
    from types import SimpleNamespace
    # Pick actual flowering tips either side of the steps. The two trees
    # shed at different times, with the earlier flight clearing the bow.
    _,flowers,_,mask = F.grove_data(SimpleNamespace())
    x,y,z = flowers[:,:3].T
    rng = np.random.default_rng(2425)
    rows = []
    for right,n in [(True,186),(False,64)]:
        tips = mask & (z>-11.3) & (y>3.06)
        tips &= ((x>1.6)&(x<4.95)) if right else ((x>-3.6)&(x<-1.45))
        source = flowers[rng.choice(np.flatnonzero(tips),n),:3]
        b = rng.random((n,8))
        birth = (239.84 if right else 240.47)+1.47*b[:,0]+.12*np.sin(source[:,0]*4.)
        landing = birth+2.42+1.19*b[:,1]
        target = np.column_stack((source[:,0]+rng.normal(-1.45 if right else .96,1.1,n),
                                  np.full(n,.007),-4.60+2.82*b[:,2]))
        rows.append(np.column_stack((source,birth,target,landing,b)))
    pts = np.vstack(rows)
    # A few of the earliest arrivals land in open water beside the mirror.
    strikes = np.argsort(pts[:,7])[:8]
    pts[strikes,4] = [1.68,.58,2.7,3.89,-.64,1.57,2.31,.34]
    pts[strikes,6] = [-2.49,-2.86,-3.05,-3.68,-4.5,-2.8,-4.7,-3.15]
    pts[strikes,7] = 242.23+np.arange(8)*.255
    return pts,pts[strikes,4:8]


def petals(t):
    a = blossom_fall()[0]
    u = np.clip((t-a[:,3])/(a[:,7]-a[:,3]),0.,1.)
    dt = np.maximum(t-a[:,7],0.)
    f = u*(1.40-.40*u)
    p = a[:,:3]+(a[:,4:7]-a[:,:3])*f[:,None]
    ph = 6.283*a[:,11]
    w = np.sin(np.pi*u)
    p[:,0] += w*(.56*np.sin(ph+6.*u)+.27*np.cos(15.*u+ph))-.054*dt
    p[:,2] += w*.28*np.cos(ph+9.*u)+.019*dt
    # Flow over the deck, with no intersections when a curl doubles back.
    h = a[:,1]*(1.-u**2.46)+.007*u+w*(.48+.32*np.sin(ph+10.*u))
    exit_z = np.clip((-5.08-p[:,2])/.87,0.,1.)
    clear = 2.62*exit_z**2*(3.-2.*exit_z)
    p[:,1] = .5*(h+clear+np.sqrt((h-clear)**2+.064*w*w))
    yaw = ph+u*(8.+10.*a[:,12])+.12*dt
    pitch = (2.1*np.sin(ph+16.*u)+.4)*np.clip(7.*(1.-u),0.,1.)
    x = np.column_stack([np.cos(yaw),np.zeros(len(a)),np.sin(yaw)])
    z = np.column_stack([-x[:,2]*np.cos(pitch),np.sin(pitch),x[:,0]*np.cos(pitch)])
    r = ((.023+.026*a[:,13])*np.clip(u*10.,0.,1.))[:,None]
    return np.ascontiguousarray(np.column_stack([p,x*r*.79,z*r,a[:,12:16]]),dtype='f4')


def in_sun(s,cm,VP,eye,t,q):
    # The same flight is submitted to both lenses. Keep backlit petals
    # translucent against the dark gallery, and let their light soften
    # as they settle on the water.
    if not hasattr(s,'ed_flight'):
        vs = """#version 430
        uniform mat4 VP;
        in vec3 center,X,Z;
        in vec4 dye;
        out vec3 w,N;
        out vec2 uv;
        out vec4 E;
        void main(){
            uv=vec2((gl_VertexID&1)*2-1,(gl_VertexID>>1)*2-1);
            N=cross(Z,X);
            E=dye;
            w=center+(X*uv.x+Z*uv.y)*(1.+.22*smoothstep(.05,1.35,center.y));
            gl_Position=VP*vec4(w,1.);
            gl_ClipDistance[0]=w.y;
        }"""
        fs = kit.rp(E.PETF,'o=vec4(air(color,w,eye),1.);', '''
            float edge=smoothstep(.13,.94,abs(uv.x)+.42*abs(uv.y));
            color*=vec3(.91,.75,.84);
            color+=vec3(1.,.31,.22)*(.115+.35*edge+.20*E.w)*smoothstep(.01,1.,w.y);
            o=vec4(air(color,w,eye),1.);''')
        shader = s.c.program(vertex_shader=vs,fragment_shader=fs)
        buf = s.c.buffer(reserve=q['flying'].nbytes)
        va = s.c.vertex_array(shader,[(buf,'3f 3f 3f 4f/i','center','X','Z','dye')])
        s.ed_flight = shader,buf,va
    shader,buf,va = s.ed_flight
    buf.write(q['flying'].tobytes())
    s.put(shader,**cm,SM=3)
    va.render(kit.mg.TRIANGLE_STRIP,vertices=4,instances=len(q['flying']))


def river(s,cm,VP,eye,t,q):
    if not hasattr(s,'ed_still_water'):
        vs = Path(floats.__file__).with_name('floats.glsl').read_text(encoding='utf8')
        pr = s.c.program(vertex_shader=vs,fragment_shader=E.PETF)
        a = moored(HALF)
        buf = s.c.buffer(a.tobytes())
        va = s.c.vertex_array(pr,[(buf,'4f 4f 4f 4f/i','rest','source','eventData','pigment')])
        s.ed_still_water = pr,va,len(a)
    pr,va,count = s.ed_still_water
    s.put(pr,**cm,SM=3,sceneTime=float(q['ed_time']))
    va.render(kit.mg.TRIANGLE_STRIP,vertices=4,instances=count)


def rings(s,cm,VP,eye,t,q):
    import film3_f as F
    if eye[1]<0.:
        return
    if not hasattr(s,'ed_pool'):
        src = kit.rp(F.SURFACE,'vec2 U=proj(ship', '''
        // Wavelets spreading from two points on the rocking gunwale.
        for(int j=0;j<2;j++){
            float sideJ=float(j);
            vec2 a0=p-ship.xz-vec2(mix(-1.47,1.68,sideJ),.68);
            float r0=length(a0);
            float clock0=time*.32+.034*sin(1.53*time)+sideJ*.49;
            float age0=fract(clock0);
            float f0=r0-1.43*age0;
            float f1=f0+.14;
            float env0=smoothstep(0.,.12,age0)*(1.-smoothstep(.48,1.,age0));
            rip+=a0/max(.02,r0)*env0*(.94*exp(-125.*f0*f0)*sin(42.*f0)
                                  +.48*exp(-165.*f1*f1)*sin(45.*f1));
        }
        vec2 U=proj(ship''')
        src = kit.rp(src,'uniform vec2 lamp;', 'uniform vec2 lamp; uniform vec3 drops[8]; uniform float sunrise;')
        src = kit.rp(src,'vec2 U=proj(ship', '''
        // Small expanding circles bend the reflection, with no painted rim.
        float rippleLight=0.;
        for (int i=0;i<8;i++){
            float age=time+25.5-drops[i].z;
            if(age<=0. || age>=1.52) continue;
            vec2 a=p-drops[i].xy;
            float dist=length(a);
            float f=dist-.55*age;
            float fade=smoothstep(0.,.095,age)*(1.-smoothstep(.38,1.52,age));
            vec2 v=a/max(.018,dist);
            float crest=fade*sin(52.*f)*exp(-182.*f*f);
            rip+=v*crest*5.3;
            rippleLight+=crest*dot(v,sun.xz);
        }
        vec2 U=proj(ship''')
        src = kit.rp(src,'gold*strength;', 'gold*strength*(1.-.91*sunrise);')
        src = kit.rp(src,'o=vec4(c,1);','''
        c*=1.-.24*max(-rippleLight,0.);
        c+=vec3(1.,.62,.26)*max(rippleLight,0.)*(.115+.25*g);
        o=vec4(c,1);''')
        sh = s.c.program(vertex_shader=kit.VQ,fragment_shader=src)
        s.ed_pool = sh,s.c.vertex_array(sh,[])
    sh,va = s.ed_pool
    s.c.disable_direct(0x3000)
    s.rf[0].filter = kit.mg.LINEAR,kit.mg.LINEAR
    s.rf[0].use(4)
    s.put(sh,V=VP.T,IV=np.linalg.inv(VP).T,pool=4,**cm,**q['_surf'])
    va.render(vertices=3)
    s.c.enable_direct(0x3000)


def lyrics():
    import film3_f as F
    sub = F.subs()
    for line in sub:
        # Keep the brush strokes distinct over pink reflections as well
        # as the dark timber. The matching underlay is in ink_pick.json.
        if 231.7 < line['a'] < 241.:
            line.update(light=1,col=(1.,.97,.91),edge=(.085,.034,.058))
    return sub


def wall(q):
    # The people are wholly behind both the direct and reflected wall
    # camera. Keep the outgoing cast's exact poses, but do not submit
    # its old sleeve/grip intersections to the colour or shadow passes.
    q['off_camera'] = [h for h in q['things'] if h[1] in (50,51)]
    q['things'] = [h for h in q['things'] if h[1] not in (50,51)]
    return q


def s17(s,t):
    import film3_f as F
    if t>=248.:
        return F.s17(s,t)
    clock = 206.5+(t-232.)
    d = camera(t)
    if t<CUT and hasattr(E,'departure'):
        # The joined film has the actual rewind set behind the inscription.
        q = E.departure(s,clock,d,lyrics(),berth=True)
        q.update(draw=[river if f is floats.draw else f for f in q['draw']],ed_time=clock)
        return wall(q)
    q = F.base(s,False,t)
    q.update(d)
    if t>=CUT:
        F.branch(s,q)
        wood,bloom = F.batch(s,'pendant',pendant,shadows=False)
        q['things'] += wood
        q['inst'] = q['inst']+bloom
        q['things'] += gallery(s,clock)
    things,U,light = cast(s,clock,t>=HIDDEN)
    q['things'] += things
    q.update(umbs=U,sub=lyrics(),ed_time=clock)
    day = daylight(t)
    pal = kit.mixpal(EVENING,MORNING,day) if t<240. else kit.mixpal(F.BLOOM,MORNING,day)
    q.update(pal=pal,expo=.9+.16*day+.1*sm(246.86,247.79,t),burn=1.-.67*day)
    q['things'] += swallows(s,t)
    if t>=239.65:
        q['flying'] = petals(t)
        q['draw'].append(in_sun)
    if day:
        for j,h in enumerate(q['things']):
            if len(h)>4 and 'burn' in h[4]:
                q['things'][j] = (*h[:4],dict(h[4],burn=h[4]['burn']*(1.-.79*day)))
    F.trace(s,q,t)
    for v,m in s.set('ed-stair',stair)[0]:
        q['things'].append((v,m,kit.I4,False,dict(clp=(0.,0.,0.,1.25))))
    q['draw'] += [F.mist(cold=t<HIDDEN),river]
    F.water(q,clock,DOCK,fan=0.,yaw=floats.yaw(clock))
    q['_surf']['lamp'] = tuple(light[[0,2]])
    q['_surf'].update(haze=.35+.36*day,sunrise=day,
                      drops=np.ascontiguousarray(blossom_fall()[1][:,[0,2,3]],dtype='f4'))
    q['draw'][-1] = rings
    q['draw'].append(F.skin)
    return wall(q) if t<CUT else q
