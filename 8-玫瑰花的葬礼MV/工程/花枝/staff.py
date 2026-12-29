"""97.031–119.400. The five strings remember a duet."""
from bisect import bisect_right
from functools import lru_cache
from math import sin, cos, pi, tau
import numpy as np
from wind import Shot, V, S, seeds
import corolla, flora, flood, butterfly, bed

BAR = 2.927
BEAT = BAR / 4
CUTS = [97.031, 101.4215, 105.812, 108.739, 111.666, 114.593, 117.520, 119.4]
LENGTH = 216.
X, Y, Z = np.eye(3)
from local_motion import read_heights
PITCH = read_heights(__file__)
HITS = CUTS[1] + np.arange(6) * BEAT
MARK = 9. + 4. * np.arange(6)
LANES = (-1, 0, 1, -2, 2)
STARTS = dict(zip(LANES,(0.,.54,1.11,1.70,BAR)))
PLACES = np.r_[3.75,MARK,44.,70.,96.,123.,151.,180.,211.]
LINES = np.r_[-1,PITCH,1,2,-2,-1,0,1,-2]
PAIRS = np.arange(len(PLACES))
BEAM = (PAIRS % 3 != 2)


def ease(x):
    x = np.clip(x, 0., 1.)
    return x**3 * (10. + x * (6. * x - 15.))


def glide(x, ramp=.18):
    # Integral of a smoothstep speed, with a long constant-speed middle.
    x = float(np.clip(x, 0., 1.))
    d = min(x, 1.-x)
    p = d - ramp*.5 if d >= ramp else d**3/ramp**2 * (1. - .5*d/ramp)
    return p/(1.-ramp) if x <= .5 else 1. - p/(1.-ramp)


def unit(a):
    return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1.e-10)


def camera(s, shot, u):
    k = float(ease(u))
    start = -108.*X
    if shot == 0:
        eye = start - X*1.4 + Z*3.65 + Y*(5.37+3.25*k)
        aim = eye + X*15. - Z*8.35 - Y*(.48+3.12*k)
        fov = 46.
    elif shot == 1:
        x = 9.68 + 21.2*glide(u, .16)
        aim = start + X*x + Y*(5.48 + .027*x)
        eye = aim + Z*7.55 + Y*3.05 - X*.72
        fov = 39.
    s.look(eye, aim, fov, .001, .001, 0.)
    s.sun = unit(.88*X-.83*Z+.30*Y) if shot == 0 else unit(V(-.54,.26,-1.))


class Score:
    """Straight approach, unchanged through the second cut."""
    def __init__(self,t):
        self.t = t
        self.at,self.lanes = PLACES,LINES

    def path(self, x, lane, shake=True):
        x = np.atleast_1d(x).astype(float)
        dx = x-108.
        y = 5.1 + (.022*x + .00021*x*x)
        slope = .022+.00042*x
        T = unit(np.outer(np.ones_like(x),X)+np.outer(slope,Y))
        radial = np.cross(Z,T)
        B = radial*np.sin(.66)-np.outer(np.full_like(x,np.cos(.66)),Z)
        N = np.cross(T,B)
        p = np.outer(dx,X)+np.outer(y,Y)+B*np.asarray(1.1*lane)[...,None]
        if shake:
            wobble = .007*np.sin(1.57*x-6.*self.t+.86*lane)
            if self.t < CUTS[2]:
                for hit, at, pitch in zip(HITS, MARK, PITCH):
                    dt = self.t-hit
                    if 0. < dt < 1.28:
                        # Fixed nodes and alternating antinodes, plus a travelling front.
                        r = x-at
                        decay = S(0.,.067,dt)*S(1.28,.12,dt)
                        env = np.exp(-(r/6.8)**2)*S(-1.,.5,17.*dt-abs(r))
                        wobble += (lane==pitch)*.112*decay*env*np.cos(pi*r/2.6)*sin(19.*dt)
            p += N*wobble[:,None]
        return p, T, B, N

def strip(s, p, tangent, normal, radius, width, hue, light, key):
    # The narrow rolled leaf profile also writes into the lake's mirror pass.
    R = flood.rows(p, hue, radius, key, light, flora.face(normal, tangent))
    R[:,10] = flora.code_(width, 1.)
    R[:,11] = .26
    s.groups[0].append(R)
    return R


def front(score,lane):
    age = max(0.,score.t-CUTS[0]-STARTS[lane])
    return min(LENGTH,6.*age+108.*age**2)


def thread(s,p,width,gain,color=2):
    # Ribbon clamps each draw to 1.5. Split only excess light into a second pass.
    while gain>.001:
        s.trails.append((p,color,width,min(1.5,float(gain))))
        gain -= 1.5


def strings(s, score):
    t = s.t
    for i,lane in enumerate(LANES):
        end = front(score,lane)
        if end<.005:
            continue
        on = S(0.,.16,t-CUTS[0]-STARTS[lane])
        pulse = 0.
        marks = []
        for hit,at,key in zip(HITS,MARK,PITCH):
            age = t-hit
            if lane==key and 0.<=age<1.32:
                pulse = max(pulse,S(1.32,.12,age))
                for sign in (-1.,1.):
                    marks.append((at+sign*16.*age,S(1.32,.39,age)))
        if end<LENGTH:
            marks.append((max(0.,end-.26),on))
        spans = [(0.,end)]
        for lo,hi in spans:
            if hi-lo<.005:
                continue
            x = np.linspace(lo,hi,max(6,int((hi-lo)*3.18)+2))
            p = score.path(x,lane)[0]
            gain = on*(1.+2.*pulse)
            thread(s,p,.060+.010*pulse,gain*1.14)
            # A real gold core supplies a continuous silhouette in the lake pass.
            m = .5*(p[1:]+p[:-1])
            v = np.diff(p,axis=0)
            n = unit(np.cross(v,np.cross(Z,v)))
            light = np.full(len(v),gain*2.25)
            for at,strength in marks:
                if not lo<=at<=hi:
                    continue
                a = np.linspace(max(lo,at-1.),min(hi,at+1.),18)
                thread(s,score.path(a,lane)[0],.070,1.5*strength)
                glow = score.path(at,lane)[0][0]
                s.hero(glow+.044*Z,8,.083,bright=7.*strength,key=3290+i)
                light += 5.*strength*np.exp(-((x[:-1]-at)/.52)**2)
            strip(s,m,v,n,.505*np.linalg.norm(v,axis=1),.214,8,light,3200+i)


def pitch(x):
    i = np.clip((x-9.)/4., 0., 5.)
    j = np.minimum(4,i.astype(int))
    return PITCH[j]+(PITCH[j+1]-PITCH[j])*ease((i-j-.215)/.57)


def current(s, score):
    """What he has become goes along the lines beside them: a few butterflies, far apart, each in its own time."""
    t = s.t
    n = 26
    a,b,c,d,e,f,g,h = seeds(n,3240)[0][:8]
    u = (t-CUTS[0])/(CUTS[1]-CUTS[0])
    head = 1.9+7.1*(.71*u+.29*u**6) if t<CUTS[1] else 9.+4.*(t-CUTS[1])/BEAT
    x = head+2.6-9.5*a+.55*np.sin(.9*t+tau*b)
    p = score.path(x,0.)[0]
    w = 1.+.7*c
    p = p+np.outer(.95+1.9*d+.32*np.sin(1.5*w*t+tau*e),Y)+np.outer(-.9+2.6*f+.4*np.sin(1.1*w*t+tau*g),Z)
    F = np.stack([1.+0*a,.32*np.cos(1.5*w*t+tau*e),.38*np.cos(1.1*w*t+tau*g)],1)
    size = (.115+.075*h)*S(.0,.7,x)*S(.04,.6,t-CUTS[0])*S(1.,2.,np.linalg.norm(p-s.eye,axis=1))
    butterfly.flock(s,p,F,size,3241,bright=2.3)


def rose(s, *args, **kwargs):
    # The film and the checker install corolla.flower as Shot.rose.
    if getattr(type(s), 'rose', None) is corolla.flower:
        return s.rose(*args, **kwargs)
    return corolla.flower(s, *args, **kwargs)


def notation(score):
    # Sample both heads in one call.
    x = (score.at[:,None]+np.array([-.83,.83])).ravel()
    lanes = np.repeat(score.lanes,2)
    wrapped = (x<0.)|(x>=LENGTH)
    p,T,_,_ = score.path(x%LENGTH,np.where(wrapped,-lanes,lanes))
    p += .12*Z
    return p.reshape(-1,2,3)


def staff_line(s,a,b,width,brightness):
    # Extend the luminous silk past the join to compensate for its tapered ends.
    d = b-a
    thread(s,np.linspace(a-.16*d,b+.045*d,9),width,brightness)


def music(s, score):
    t = s.t
    anchors = notation(score)
    for i,(x,lane) in enumerate(zip(score.at,score.lanes)):
        # Skip offscreen pairs in the close shots, with room for both stems.
        if CUTS[1]<=t<CUTS[2] and abs(x-108.-s.at[0])>14.:
            continue
        if front(score,lane)<x-.85:
            continue
        age = t-HITS[i-1] if 1<=i<=6 else 2.
        bloom = S(-.04,.25,age)
        sustain = S(-.05,.10,age)*S(.68,.13,age)
        tips = []
        for red,p in enumerate(anchors[i]):
            at = x+(.83 if red else -.83)
            lit = S(at-.08,at+.65,front(score,lane)) if t<CUTS[1] else 1.
            if lit<=0.:
                continue
            size = .465+.077*bloom
            strength = lit*(1.87+.85*bloom+1.68*sustain)
            face = unit(Z+Y*.55-X*1.5) if t<CUTS[1] else unit(Z+Y*.34)
            R = rose(s,p,red,size,normal=face,turn=.33*i+.42*red,
                     openness=.74+.25*bloom,bright=strength,n=85,key=3350+2*i+red)
            sign = 1. if BEAM[i] or red else -1.
            root = p+sign*.415*X+.16*Z
            tip = root+sign*1.7*Y
            tips.append(tip)
            lum = lit
            if lum>.001:
                staff_line(s,root,tip,.047,1.31*lum)
                strip(s,((root+tip)*.5)[None],Y[None],Z[None],.85,.032,8,
                      lum*(2.1),3540+2*i+red)
            if sustain>.03 or t<CUTS[1]:
                a = np.linspace(0.,tau,31)
                light = lit*(.51+.35*sustain)
                edge = unit(np.cross(Y,face))
                up = np.cross(face,edge)
                thread(s,p+.19*face+size*(np.outer(np.cos(a),edge)+np.outer(np.sin(a),up)),
                       .053,light,red)
        if BEAM[i] and len(tips)==2 and lum>.001:
            staff_line(s,*tips,.105,1.48*lum)
            v = tips[1]-tips[0]
            strip(s,((tips[0]+tips[1])*.5)[None],v[None],Z[None],
                  .50*np.linalg.norm(v),.069,8,2.9*lum,3500+i)


# The five treble lines bank inwards as they climb. One turn is one bar.
RISE = 5.65


def filament(s,P,idx,power=1.,width=.068):
    if len(P)<2 or power<.002:
        return
    thread(s,P,width,1.46*power)
    v = np.diff(P,axis=0)
    mid = P[:-1]+.5*v
    n = unit(np.cross(v,np.cross(s.eye-mid,v)))
    length = np.linalg.norm(v,axis=1)
    strip(s,mid,v,n,length*.51,.21,8,3.1*power,idx)


def stair(theta,lane):
    a = np.asarray(theta)
    r = 4.65-.92*lane
    return np.stack([-.50+r*np.sin(a),5.1+RISE*a/tau+.52*lane,
                     r*np.cos(a)-4.65],axis=-1)


def stem(s,p,r,sign,key,gain=1.):
    root = p+sign*.77*r*X+.26*r*Z
    tip = root+sign*3.05*r*Y
    staff_line(s,root,tip,.052,gain*1.32)
    strip(s,((root+tip)*.5)[None],Y[None],Z[None],1.525*r,.034,8,2.35*gain,key)
    return tip


def stairs(s,u):
    k = glide(u,.245)
    eye = V(-1.62,7.52+RISE*k,6.25)
    s.look(eye,eye+V(1.04,-1.15,-8.7),53.,.001,.001)
    s.light = unit(V(-.65,.88,.26))
    lead = tau*k
    # Start below the camera and continue above it. No loop closes in space.
    for lane in range(-2,3):
        a = np.linspace(-1.55,2.48*tau,483)
        p = stair(a,lane)
        p[:,1] += .016*np.sin(11.*a-5.*s.t+lane)
        filament(s,p,4200+lane,1.10)
    # The same two flower varieties and same beam recur at the landing.
    for j in range(-1,14):
        a = tau*j/6.
        lane = (0,1,-1,0,1,-1)[j%6]
        accent = np.exp(-((a-lead)/.42)**2)
        r = .52 if j%6==0 else .395
        tips=[]
        for red in (0,1):
            theta = a+(2*red-1)*(.184 if j%6==0 else .151)
            p = stair(theta,lane)+.14*Z
            face = unit(s.eye-p)
            rose(s,p,red,r,normal=face,openness=.86+.12*accent,
                 bright=2.32+1.78*accent,n=108,key=4220+2*(j%6)+red)
            sign = 1 if red or j%6==0 else -1
            tips.append(stem(s,p,r,sign,4270+red,1.+.3*accent))
        if j%6==0:
            staff_line(s,*tips,.109,1.50)
            # A tiny grace note on the beam identifies the returning pair.
            s.hero(.5*(tips[0]+tips[1]),8,.085,bright=4.5,key=4275)
        if accent>.035:
            thread(s,stair(np.linspace(a-.62,a+.62,44),lane),.07,1.45*accent)
    # The loose blue petals open into independent wings, then climb one flight.
    t = s.t-CUTS[2]
    offsets = np.array([0.,-.17,-.32,.17,.29])
    a = lead+offsets
    q = stair(a,0)
    q[:,1] += 1.47+.14*np.sin(3.*a)+.64*np.sin(a)**2+np.array([0.,.25,-.27,.43,-.22])
    inset = 2.19*S(.92,-.32,np.cos(a))
    q[:,2] += 1.02+.12*np.sin(5.*a)-inset*np.cos(a)
    q[:,0] += .13*np.sin(4.*a)-inset*np.sin(a)
    z = np.clip((.92-np.cos(a))/1.24,0.,1.)
    dr = -2.19*6.*z*(1.-z)*np.sin(a)/1.24
    v = unit(np.column_stack([(4.65-inset)*np.cos(a)+dr*np.sin(a)+.52*np.cos(4.*a),
                             RISE/tau+.42*np.cos(3.*a)+.64*np.sin(2.*a),
                             -(4.65-inset)*np.sin(a)+dr*np.cos(a)+.60*np.cos(5.*a)]))
    start = stair(offsets,0)+V(0.,1.47,1.02)
    f = S(.02,.39,t-.055*np.arange(5))
    radii = np.array([.22,.125,.102,.138,.104])
    s.petals(start,0,radii*(1.-S(.05,.55,f)),4310,bright=2.,spread=0.,close=True)
    butterfly.turn_into(s,start,q,v,radii,4311,f,bright=2.65)


# Two banks of the same broken score. Distance d runs out from the gap.
ORDER = (2,-2,1,-1,0)
WAVE = {lane:.197*i for i,lane in enumerate(ORDER)}
LENGTH_OUT = 58.
END_HEIGHT = 6.12
GIFT = V(-2.59,6.72,.65)


def arm(d,side,lane):
    d = np.asarray(d)
    fan = S(0.,6.,d)
    x = 2.+2.52*(1.-np.exp(-.52*d))+.32*d+1.85*np.sin(.32*d)
    x += lane*(.13+.76*fan)
    z = -d+1.83*(1.-np.exp(-.76*d))+.38*lane
    y = END_HEIGHT+.74*lane+.039*d-.94*fan+.36*np.sin(.27*d)
    return np.stack([-2.+side*x,y,z],axis=-1)


def snap(d,lane):
    return CUTS[4]+WAVE[lane]+1.005*(1.-d/LENGTH_OUT)


def banks(s):
    for side in (-1,1):
        for lane in ORDER:
            age = s.t-CUTS[4]-WAVE[lane]
            end = LENGTH_OUT*(1.-max(0.,age)/1.005)
            if end<=.01:
                continue
            d = np.linspace(0.,end,max(4,int(end*5)+2))
            p = arm(d,side,lane)
            p[:,1] += .016*np.sin(2.3*d-7.*s.t+lane)
            if age>0.:
                # One live tip runs back towards us, leaving black water behind.
                r = end-d
                arc = np.exp(-r/1.7)*S(0.,.075,age)*S(0.,1.,end)
                p[:,1] += arc*(.88*np.cos(1.25*r)+.32)
                p[:,0] += side*arc*np.sin(1.25*r)
                thread(s,p[-17:],.07,1.45)
                s.hero(p[-1],8,.114,bright=5.1,key=4420+lane)
            filament(s,p,4430+side*5+lane,1.04 if lane else 1.26)


def cradle(p):
    a = np.arange(11)*2.39996
    r = np.linspace(.11,.38,len(a))
    return p+np.stack([r*np.cos(a)-.045,-.546+.112*(r/.38)**2,
                       r*np.sin(a)-.10],1)


def offering(s,u):
    # The two end notes have room to breathe on opposite sides of the frame.
    k = ease(u)
    aim = V(-1.91,6.0,.0)
    eye = aim+V(.02,.74,1.)*(7.9-2.7*k)
    s.look(eye,aim,36.,.001,.001)
    bed.grow(s,0.)
    banks(s)
    water_notes(s,background=True)
    reach = ease((u-.06)/.78)
    p = V(-4.17+1.58*reach,6.52+.20*reach+.13*sin(pi*reach),.65)
    p[1] += .027*sin(23.*s.t)*S(.62,.88,u)*S(1.,.94,u)
    rose(s,p,1,.333,normal=unit(V(.32,.45,1.)),openness=.94,n=135,bright=2.32,key=4444)
    # The folded wings of the courier cup the smaller rose from below.
    courier = p+V(-.25,-.676,.20)
    butterfly.flock(s,courier[None],V(.91,.12,-.28)[None],.22,4311,bright=2.72,
                    open_=.33+.36*(.5+.5*cos(14.*s.t)))
    pts = cradle(p)
    s.petals(pts,0,.067,4445,bright=1.95,spread=.22,close=True)
    rose(s,arm(0.,1,0),1,.60,normal=unit(V(-.32,.38,1.)),turn=.48,
         openness=.94,n=207,bright=2.32,key=3820)
    stem(s,arm(0.,1,0),.60,1,4446)


# A suspended note, its splash and the lamp going out all share a single record.
@lru_cache(1)
def lamps():
    notes = []
    rng = np.random.default_rng(4517)
    for row in range(8):
        for side in (-1,1):
            for j in range(5):
                lane = j-2
                d = 4.52+7.20*row-.992*lane+(.35 if side<0 else 0.)+rng.uniform(-.086,.086)
                source = arm(d,side,lane)
                # A crosswind opens the two banks into a field of floating lights.
                span = 1.94+.76*row
                x = -.45+side*span*(j+.57+rng.uniform(-.21,.21))
                z = source[2]+rng.uniform(-.10,.10)
                r = rng.uniform(.36,.52)
                key = 4700+len(notes)
                notes.append((source,V(x,0.,z),snap(d,lane),r,key,lane))
    notes += [(GIFT,V(-2.8,0.,.39),CUTS[4]+.24,.333,4444,0),
              (arm(0.,1,0),V(0.,0.,0.),snap(0.,0),.60,3820,0)]
    order = np.argsort([np.linalg.norm(a[1]-V(1.30,0.,5.8)) for a in notes[:-1]])
    rank = np.argsort(order)
    return [(src,dst,start,r,key,lane,
             start+np.sqrt(2.*src[1]/13.65),
             CUTS[5]+.08+1.97*rank[i]/len(rank) if key!=3820 else np.inf)
            for i,(src,dst,start,r,key,lane) in enumerate(notes)]


CIRCLE = np.stack([np.cos(np.linspace(0,tau,64)),np.zeros(64),
                   np.sin(np.linspace(0,tau,64))],1)


def ring(s,p,r,age):
    if not 0.<=age<1.42:
        return
    radius = .12*r+(.92+1.75*r)*age**.74
    gain = S(0.,.052,age)*S(1.42,.26,age)
    thread(s,p+.024*Y+radius*CIRCLE,.036+.014*age,1.44*gain)
    if .145<age<.89:
        echo = .68*gain*S(.145,.21,age)*S(.89,.71,age)
        thread(s,p+.018*Y+radius*.71*CIRCLE,.026,echo,1)


def water_notes(s,background=False):
    impacts = []
    for src,dst,start,r,key,lane,hit,out in lamps():
        if background and (key in (4444,3820) or src[2]<-21.):
            continue
        if s.t>=out+.82:
            continue
        age = s.t-hit
        dying = s.t-out
        hero = key==3820
        flight = np.clip((s.t-start)/(hit-start),0.,1.)
        p = src+(dst-src)*ease(flight)
        p[1] = src[1]*(1.-flight**2)
        if age>=0.:
            impacts.append((age,dst))
            ring(s,dst,r,age)
            # A short dip and one damped rebound after the first contact.
            p[1] -= r*.23*sin(12.*age)*np.exp(-3.7*age)
            p[1] += .023*sin(2.7*age+key)*S(0.,.5,age)
        if background and abs(src[0]-s.eye[0])>13.:
            continue
        if s.t<start and key!=4444:
            stem(s,p,r,1 if lane<=0 else -1,key+123,.96)
        lit = S(-.17,0.,s.t-start)*S(.22,0.,s.t-start)
        closing = S(.035,.61,dying)
        sink = ease((dying-.26)/.56)
        p[1] -= sink*r*1.24
        slope = .36+.89*flight+.17*sin(key+age*1.5)*flight
        face = unit(V(.26*sin(key),slope,1.))
        brightness = (2.32+1.35*lit+.64*S(.48,0.,abs(age)))*(1.-.93*S(0.,.58,dying))
        opened = .94-.90*closing
        if key==4444:
            face = unit(V(.32,.45+.88*flight,1.))
        if hero:
            # Hand the exact same whorl and pose to the overhead camera.
            rest = ease((s.t-CUTS[5])/BAR)
            # It keeps its face to us; only the overhead shot sees it lying open.
            tilt = rest if s.t>=CUTS[6] else .42*rest
            face = unit((1.-tilt)*unit(V(-.32,.38+.47*flight,1.))+tilt*Y)
            p[1] *= 1.-rest
            brightness = brightness*(1.-rest)+.9*rest
            opened = .74 if s.t<CUTS[6] else .86
            p[1] += r*.17*S(0.,.5,age) if s.t<CUTS[6] else 0.          # it floats, no petal hangs below the water line
        turn = .48 if hero else (0. if key==4444 else .31*key)
        count = 207 if hero else (135 if key==4444 else 85)
        rose(s,p,1,r,normal=face,turn=turn,openness=opened,
             bright=brightness,n=count,key=key)
    for age,dst in sorted(impacts,key=lambda q:q[0])[:6]:
        if age<1.36:
            s.ring(dst[0],dst[2],age,.91)


def release(s):
    # Keep the courier and the small blue cup until the blossom falls.
    t = s.t-CUTS[4]
    if t>1.96:
        return
    p = GIFT
    base = cradle(p)
    a = np.arange(len(base))*2.39996
    age = np.maximum(0.,t-.012-.067*np.arange(11)/10)
    fold = S(0.,.18,age)
    run = np.stack([-3.36-.72*np.cos(a),-.86+.72*np.sin(a),2.53+.62*np.cos(a)],1)
    fly = base+run*age[:,None]-np.outer(3.1*age**2,X)
    s.petals(base,0,.067*(1.-S(.05,.48,fold)),4445,bright=1.95,spread=.22,close=True)
    butterfly.turn_into(s,base,fly,run,.094,4449,fold,bright=2.2)
    q = p+V(-.25,-.676,.20)+V(-2.8*t-2.6*t*t,-.46*t,1.36*t)
    butterfly.flock(s,q[None],V(-1.,.17,.05)[None],.22,4311,bright=2.6)


def lake(s,shot,u):
    k = ease(u)
    if shot==4:
        eye = V(-.74,.83,9.48-1.74*k)
        s.look(eye,eye+V(0.,1.42,-10.),54.,.001,.001)
        banks(s)
        release(s)
    elif shot==5:
        eye = V(1.30,1.04,5.8-2.50*k)
        s.look(eye,eye+V(0.,-1.14,-9.),39.,.001,.001)
    else:
        eye = V(0.,6.85-.85*k,.685-.085*k)
        s.look(eye,V(0.,0.,0.),29.,.001,.001)
        # Only the last small wake remains after the other lights have gone.
        s.ring(0.,0.,s.t-CUTS[6]+.15,.60)
    water_notes(s)


def scene(t):
    t = float(t)
    shot = max(0,min(len(CUTS)-2,bisect_right(CUTS,t)-1))
    u = (t-CUTS[shot])/(CUTS[shot+1]-CUTS[shot])
    s = Shot(t)
    s.sky, s.horizon = (.0008,.0017,.006), (.004,.010,.023)
    s.light, s.key = unit(V(-.56,.74,.60)), (.94,.87,.82)
    s.mood = (.32,.64,1.54,.68)
    s.murk = (28.,215.,.47)
    s.galaxy, s.moon, s.gilt, s.dust = .33, .0, .027, .034
    s.velvet, s.ex, s.power = .65, 1.04, 1.09
    if shot<2:
        s.eclipse = (.34,.16)[shot]
        camera(s,shot,u)
        score = Score(t)
        strings(s,score)
        music(s,score)
        current(s,score)
        return s
    # No solar disc behind the flowers. Let the gold staff light the teal lake.
    s.eclipse = 0.
    s.mood = (.17,.80,1.18,.75)
    s.horizon = (.003,.017,.025)
    s.murk = (16.,84.,.48)
    s.sun = unit(V(-.86,.20,-1.))
    if shot==2:
        stairs(s,u)
    elif shot==3:
        offering(s,u)
    else:
        lake(s,shot,u)
    return s

