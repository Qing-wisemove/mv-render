"""97.031–119.400. The five strings remember a duet."""
from bisect import bisect_right
from functools import lru_cache
from math import sin, cos, pi, tau
import numpy as np
from wind import Shot, V, S, seeds
import corolla, flora, flood

BAR = 2.927
BEAT = BAR / 4
CUTS = [97.031, 101.4215, 105.812, 108.739, 111.666, 114.593, 119.4]
LENGTH = 216.
X, Y, Z = np.eye(3)
from local_motion import read_heights
PITCH = read_heights(__file__)
HITS = CUTS[1] + np.arange(6) * BEAT
MARK = 9. + 4. * np.arange(6)
LANES = (-1, 0, 1, -2, 2)
# Five distinct attacks fit inside the one-bar wide shot.
SNAP = {lane: CUTS[4]+i*BAR/5 for i,lane in enumerate((-2,-1,2,0,1))}
STARTS = dict(zip(LANES,(0.,.54,1.11,1.70,BAR)))
PLACES = np.r_[3.75,MARK,44.,70.,96.,123.,151.,180.,211.]
LINES = np.r_[-1,PITCH,1,2,-2,-1,0,1,-2]
SPACING = LENGTH/len(PLACES)
PAIRS = np.arange(len(PLACES))
BEAM = (PAIRS % 3 != 2)
BREAK = {-2:8., -1:177., 2:23., 0:193., 1:39.}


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


def fall(t):
    return .53*ease((t-CUTS[5])/3.8) + .47*ease((t-117.28)/1.88)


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
    elif shot == 2:
        # Keep the entire arc and its reflection inside the 200 m far plane.
        eye, aim, fov = V(0., 7., 147.), V(0., 34.4, 0.), 32.9
    elif shot == 3:
        aim = V(.18, 7.56, .20)
        eye, fov = aim + V(.035, .09, 1.)*(10.1-5.35*k), 37.
    elif shot == 4:
        eye, aim, fov = V(0., 11.5-3.3*k, 61.), V(0., 13.-3.3*k, 0.), 38.
    else:
        # The flower descends too. Keep reducing subject distance all the way.
        d = float(fall(s.t))
        aim = V(0., 8.2*(1.-d), 0.)
        eye = V(0., 17.6-11.6*(.29*k+.71*d), 9.6-9.*k)
        fov = 29.
    s.look(eye, aim, fov, .001, .001, 0.)
    s.sun = unit(.88*X-.83*Z+.30*Y) if shot == 0 else unit(V(-.54,.26,-1.))


class Score:
    """A material coordinate along the score, in metres. Bend by curvature."""
    def __init__(self, t):
        self.t = t
        phase = (t-CUTS[2])/BAR
        self.fold = float(ease(phase/.54))
        self.travel = glide((phase-.54)/.46, .28)
        # Close the two ends exactly, then part them beneath the offered flower.
        opening = .076*ease((t-CUTS[3])/.90)
        self.curv = (tau-opening)*self.fold/LENGTH
        self.shift = 6.*SPACING*self.travel
        # Fan out the same fourteen pairs, then cross the closed seam in order.
        self.at = PLACES + ((PAIRS+.5)*SPACING-PLACES)*self.fold+self.shift
        self.lanes = np.where(self.at>=LENGTH,-LINES,LINES)
        self.at %= LENGTH
        self.compress = 1.-.155*sin(pi*self.fold)**1.25

    def path(self, x, lane, shake=True):
        x = np.atleast_1d(x).astype(float)
        h, k = self.fold, self.curv
        v = x-108.
        a = v*k
        # Stable even for an infinitely large radius of curvature.
        dx = v*np.sinc(a/pi)
        rise = .5*k*(108.**2-v*v)*np.sinc(.5*k*x/pi)*np.sinc(.5*k*(216.-x)/pi)
        y = 5.1 + self.compress*rise + (1.-h)*(.022*x+.00021*x*x)
        slope = (1.-h)*(.022+.00042*x)
        T = unit(np.outer(np.cos(a), X) + np.outer(slope-self.compress*np.sin(a), Y))
        radial = np.cross(Z, T)
        # The two lips of the ring present opposite faces of a half twist.
        phi = .66 + h*(pi*(x/216.-1.) + .24*np.sin(2.*a))
        B = radial*np.sin(phi[:,None]) - np.outer(np.cos(phi), Z)
        N = np.cross(T, B)
        p = np.outer(dx, X) + np.outer(y,Y) + B*np.asarray(1.1*lane)[...,None]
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
            wobble *= 1.-h*(1.-S(0.,2.,np.minimum(x,LENGTH-x)))
            p += N*wobble[:,None]
        return p, T, B, N

    def broken(self, x, lane):
        p,T,B,N = self.path(x,lane)
        dt = self.t-SNAP[lane]
        if dt <= 0.:
            return p
        # Recoil travels away from the two ends. Turn each tip into a hook.
        d = x-BREAK[lane]
        side = np.sign(d)
        r = abs(d)
        a = 4.55*S(0.,.46,dt)*np.exp(-r/6.)
        v = np.stack([np.sin(a)*side,np.cos(a)-1.,.34*side*np.sin(.6*a)],1)
        p += 2.38*v + T*(side*dt*(3.2+6.*np.exp(-r/14.)))[:,None]
        p[:,1] += 7.2*dt+24.*dt*dt + 2.6*sin(7.*dt)*np.exp(-((r-18.*dt)/10.)**2)
        p[:,2] += (lane*.48+.77*side)*dt
        return p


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
        dt = t-SNAP[lane]
        end = front(score,lane)
        if end<.005 or dt>1.38:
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
        if -.14<dt<.18:
            pulse = max(pulse,S(-.14,0.,dt)*S(.18,0.,dt))
        spans = [(0.,end)]
        if dt>0.:
            gap = 2.7*dt+5.*dt*dt
            spans = [(0.,BREAK[lane]-gap),(BREAK[lane]+gap,end)]
        for lo,hi in spans:
            if hi-lo<.005:
                continue
            x = np.linspace(lo,hi,max(6,int((hi-lo)*3.18)+2))
            p = score.broken(x,lane)
            gain = on*(1.+2.*pulse)
            thread(s,p,.060+.010*max(pulse,score.fold),gain*(1.14+1.0*score.fold))
            # A real gold core supplies a continuous silhouette in the lake pass.
            m = .5*(p[1:]+p[:-1])
            v = np.diff(p,axis=0)
            n = unit(np.cross(v,np.cross(Z,v)))
            light = np.full(len(v),gain*(2.25+5.5*score.fold))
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
    # A single tapering current. Three folds turn within its cross-section.
    t = s.t
    if t >= CUTS[4]+.95:
        return
    (a,b,c,d,e,f,g,h,i,j),_ = seeds(520, 3240)
    lag = (a + .25*(CUTS[2]-t)) % 1.
    w = .035 + .965*lag
    q = tau*(np.floor(3.*c)/3.+.093*(d-.5)) + 10.*w - 2.9*t
    width = (.075+.21*np.sin(pi*w)**.65)*np.sqrt(b)*(.74+.65*e)
    u = (t-CUTS[0])/(CUTS[1]-CUTS[0])
    if t < CUTS[1]:
        head = 1.9+7.1*(.71*u+.29*u**6)
    elif t < CUTS[2]:
        head = 9.+4.*(t-CUTS[1])/BEAT
    else:
        head = 33.+181.*glide((t-CUTS[2])/BAR,.22)
    close = S(CUTS[1]-.33,CUTS[1]+.25,t)
    x = head-(1.20+1.52*close+4.3*sin(pi*score.fold))*w
    lane = pitch(x)*(1.-score.fold)
    p = score.path(x,lane)[0]
    width *= .29+.27*close+.35*score.fold
    # Rise above each pair in projection, keeping a clear foreground lane.
    p += np.outer(.80+.55*close+.5*width*np.sin(q),Z)
    p += np.outer(.64+.78*close+width*np.cos(q),Y)
    for at,key in zip(score.at,score.lanes):
        if x.min()-3.6 < at < x.max()+3.6:
            centre = score.path(at,key)[0][0]
            room = (p-centre)@Z
            p += np.outer(S(3.5,2.35,abs(x-at))*np.maximum(0.,1.20-room),Z)
    # Dip into the gap at the bottom of the loop before the upward offer.
    p[:,1] -= S(CUTS[3]-.48,CUTS[3],t)*(1.02+.37*w)
    if t >= CUTS[3]:
        u = (t-CUTS[3])/BAR
        reach = ease((u-.10*w)/.77)
        tremor = S(.60,.85,u)*np.exp(-3.5*w)
        cup = np.stack([.015+3.15*w**1.48,6.99-.90*np.sin(2.04*w)**1.34,
                        .42+.47*np.sin(pi*w)],1)
        cup[:,0] += .046*tremor*sin(25.*t)+.30*width*np.cos(q)
        cup[:,1] += .034*tremor*sin(30.*t)+.36*width*np.sin(q)
        cup[:,2] += width*np.cos(q)
        p += (cup-p)*reach[:,None]
        retreat = max(0.,t-CUTS[4])
        p[:,0] += (2.+3.*e)*retreat**2
        p[:,1] = np.maximum(.16,p[:,1]-(8.+3.*f)*retreat**2)
        p[:,2] += retreat*(2.+g)
    br = 1.43*(1.-.66*w)*(.86+.28*np.sin(q))
    size = (.057+.043*f)*S(1.,.65,w)*S(0.,.036,lag)
    size *= (.42+.58*close)*(1.-.30*S(CUTS[3],CUTS[4],t)*S(.34,.045,w))
    size *= S(.16,.39,p[:,1])*S(.0,.55,x)*S(.04,.42,t-CUTS[0])
    R = flood.rows(p,0,np.maximum(size,.00012),3241,br,(q,.6*np.sin(q),tau*j+t))
    flood.cloud(s,R,kids=7,size=.016+.018*close,spread=.76,thick=.78,flutter=.009,
                full=.069,lie=.25,near=1.2,volume=.32)


def rose(s, *args, **kwargs):
    # The film and the checker install corolla.flower as Shot.rose.
    if getattr(type(s), 'rose', None) is corolla.flower:
        return s.rose(*args, **kwargs)
    return corolla.flower(s, *args, **kwargs)


def notation(score):
    # Sample both heads in one call. Flip lane indices through the half twist.
    x = (score.at[:,None]+np.array([-.83,.83])*(1.+.82*score.fold)).ravel()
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
        dt = t-SNAP[lane]
        # Skip offscreen pairs in the close shots, with room for both stems.
        if CUTS[1]<=t<CUTS[2] and abs(x-108.-s.at[0])>14.:
            continue
        if CUTS[3]<=t<CUTS[4] and min(x,LENGTH-x)>11.:
            continue
        if dt>.34 or front(score,lane)<x-.85:
            continue
        age = t-HITS[i-1] if 1<=i<=6 else 2.
        bloom = S(-.04,.25,age)
        sustain = S(-.05,.10,age)*S(.68,.13,age)
        opening = S(-.14,0.,dt)*S(.22,.0,dt)
        # Successive notes catch the light as the staff curls.
        sparkle = score.fold*(.5+.5*cos(.21*x-4.*t))**4
        tips = []
        for red,p in enumerate(anchors[i]):
            at = x+(.83 if red else -.83)
            lit = S(at-.08,at+.65,front(score,lane)) if t<CUTS[1] else 1.
            if lit<=0.:
                continue
            size = .465+.077*bloom+.008*score.fold
            strength = lit*(1.87+.85*bloom+1.68*sustain+1.4*score.fold+2.*sparkle+4.*opening)
            face = unit(Z+Y*.55-X*1.5) if t<CUTS[1] else unit(Z+Y*(.34-.32*score.fold))
            R = rose(s,p,red,size,normal=face,turn=.33*i+.42*red,
                     openness=.74+.25*bloom,bright=strength,n=85,key=3350+2*i+red)
            if dt>0.:
                peel = np.maximum(0.,dt-.065*(1.-corolla.rows(R)))
                phi = R[:,6]
                R[:,:3] += np.stack([np.cos(phi),.7+np.sin(phi),.46*np.sin(phi*3.)],1)*(6.2*peel[:,None])
                R[:,7] += (1.-red)*S(0.,.10,peel)
                R[:,3] *= 1.-S(.025,.26,peel)
            # The two stems are upright even when their supporting arc is vertical.
            sign = 1. if BEAM[i] or red else -1.
            root = p+sign*.415*X+.16*Z
            tip = root+sign*1.7*Y
            tips.append(tip)
            lum = lit*(1.-S(0.,.17,dt))
            if lum>.001:
                staff_line(s,root,tip,.047+.017*score.fold,1.31*lum)
                strip(s,((root+tip)*.5)[None],Y[None],Z[None],.85,.032,8,
                      lum*(2.1+2.5*score.fold),3540+2*i+red)
            if dt<=0. and (score.fold>.03 or sustain>.03 or t<CUTS[1]):
                a = np.linspace(0.,tau,31)
                light = lit*(.51+.57*score.fold+.35*sustain+.35*sparkle)
                edge = unit(np.cross(Y,face))
                up = np.cross(face,edge)
                thread(s,p+.19*face+size*(np.outer(np.cos(a),edge)+np.outer(np.sin(a),up)),
                       .053+.017*score.fold,light,red)
        if BEAM[i] and len(tips)==2 and lum>.001:
            staff_line(s,*tips,.105,1.48*lum)
            v = tips[1]-tips[0]
            strip(s,((tips[0]+tips[1])*.5)[None],v[None],Z[None],
                  .50*np.linalg.norm(v),.069,8,2.9*lum,3500+i)


@lru_cache(1)
def sources():
    # Release from the actual heads and gold stems on the five separate beats.
    score = Score(CUTS[4])
    anchors = notation(score)
    P,when = [],[]
    for i,pair in enumerate(anchors):
        for red,p in enumerate(pair):
            (a,b,c,d,*_),_ = seeds(440,3520+2*i+red)
            theta = tau*a
            petals = p+.52*np.sqrt(b[:,None])*(np.outer(np.sin(theta),Y)+np.outer(np.cos(theta),X))
            petals += np.outer(.38*c,Z)
            sign = 1. if BEAM[i] or red else -1.
            stem = p+sign*(.415*X+np.outer(1.7*b,Y))+.16*Z
            P.append(np.where((d<.12)[:,None],stem,petals))
            when.append(SNAP[score.lanes[i]]+.10*c)
    return np.concatenate(P),np.concatenate(when)


def shower(s):
    t = s.t
    P, birth = sources()
    (a,b,c,d,e,f,g,h,i,j),_ = seeds(len(P),3601)
    u = np.maximum(0.,t-birth)
    # Multiple fans are caught by one crosswind. Their crests arrive in sequence.
    side = np.sign(P[:,0])
    theta = tau*a
    spray = (1.-np.exp(-1.75*u))*(.5+1.5*b)
    x = P[:,0]+side*((11.*np.sin(theta)-1.8)*spray+1.7*np.sin(2.3*u+theta)*u)
    z = P[:,2]+(5.5*np.cos(theta)-1.8)*spray+1.25*u*np.cos(2.2*u+tau*f)
    speed = (9.+14.*c)*(.65+.35*np.cos(theta))
    # High notes rain down sooner, leaving the last shot clear for the heart.
    g0 = 8.6+5.8*g+.19*P[:,1]
    y = P[:,1]+speed*u-g0*u*u
    land = (speed+np.sqrt(speed*speed+4.*g0*(P[:,1]-.34)))/(2.*g0)
    after = np.maximum(0.,u-land)
    # Let fragments settle into small red reflections, then slide away on the lake.
    reach = S(0.,.64,u)
    x += side*after*(2.+3.*e)
    z -= after*(2.+4.*j)
    y = np.maximum(y,.34)+.16*np.sin(6.*after)*np.exp(-2.*after)
    # Keep a clear central column for the solitary bloom and the descending lens.
    z -= S(5.6,2.1,abs(x))*np.maximum(0., z+2.36+3.9*e)
    r = np.minimum(.042+.33*reach,(y-.207)/1.40)*S(0.,.19,u)*(1.-S(.0,.73,after))
    # A non-zero floor preserves the parent's index (the GPU seeds by row number).
    lit = (.75+.68*h+1.80*S(.34,.0,u))*(1.-.48*S(0.,.65,after))
    R = flood.rows(np.stack([x,y,z],1),1,np.maximum(.00012,r),3602,lit,
                   (theta+u,np.sin(2.*u+tau*d),tau*f+u*(2.*j-1.)))
    flood.cloud(s,R,kids=22,size=.065,spread=1.06,thick=.77,flutter=.021,
                lie=.17,full=.105,near=1.4,volume=.38)


@lru_cache(1)
def heart():
    # Keep the receiving shot's exact inner whorl while adding ten real guards.
    return corolla.flower(Shot(0.),(0.,0.,0.),1,.60,turn=.48,
                          openness=.86,bright=.9,n=207,key=3820)


def lip(q,o):
    # Match the polar angle of the rolled edge when a shell changes index.
    k = .9+1.45*o
    phi = .07+(.18+.65*o)*np.expm1(k*q)/np.expm1(k)
    return phi+.84*o*q*q*np.sin(phi)+.17*o*q**1.5


def shed(R,t,tip):
    # Re-index the remaining petals continuously as the outer spiral unwinds.
    i = np.arange(len(R)-1)
    elapsed = max(0.,t-CUTS[5])
    count = len(i)-len(heart())+1
    step = .308
    progress = np.clip((elapsed-.22)/step,0.,count)
    remaining = len(i)-int(np.ceil(progress))
    attached = i<remaining
    q = i[attached]/(remaining-1)
    o = .94-.08*fall(t)
    target = lip(i[attached]/(len(i)-1.-progress),o)
    if 0.<progress<count:
        lo,hi = np.zeros_like(q),np.ones_like(q)
        for _ in range(12):
            mid = (lo+hi)*.5
            lo,hi = np.where(lip(q,mid)<target,mid,lo),np.where(lip(q,mid)<target,hi,mid)
        R[:remaining,11] = .39+.16*(lo+hi)*.5
    R[:remaining,10] = -(64*remaining+i[attached])
    for j in range(count):
        age = elapsed-step*j
        if age<=0.:
            break
        row = R[-2-j]
        loose = S(0.,.31,age)
        free = max(0.,age-.22)
        # The petal first hinges about its own base, then leaves along its radius.
        moment = t-free
        turn = .19*ease((moment-CUTS[5])/3.42)
        theta = float(row[6])-.19*tip+turn
        tilt = .19+(pi/2-.19)*turn/.19
        normal = V(0.,sin(tilt),cos(tilt))
        radial = V(cos(theta),cos(tilt)*sin(theta),-sin(tilt)*sin(theta))
        horiz = unit(radial*V(1.,0.,1.))
        a = .30*loose+(.35+.24*sin(4.*free+j))*S(.03,.69,free)
        n = normal*cos(a)+radial*sin(a)
        e = radial*cos(a)-normal*sin(a)
        if free>0.:
            row[10] = -(64*(len(i)-j)+len(i)-1-j)
            row[11] = .39+.16*(.94-.08*fall(moment))
        r = (.91-.31*fall(moment))*(1.-.56*ease(free/.82))
        run = free*free/(.15+free)
        pos = Y*(8.06*(1.-fall(moment))) + radial*(.055*loose+.57*run)
        pos += horiz*(1.96*run)+Y*(.24*run-3.48*free**2)
        land = S(1.22,.46,pos[1])
        # Rest the curved petal on the lake and let it drift out of view.
        n = unit((1.-land)*n+land*Y)
        e = unit((1.-land)*e+land*horiz)
        pos[1] = max(pos[1],r*(1.13-.74*land))
        row[:3] = pos
        row[3] = r
        # In the shader the edge is local +X, not local +Y.
        ax = np.arctan2(n[0],n[2])
        basis = V(cos(ax),0.,-sin(ax))
        row[4:7] = ax,np.arcsin(np.clip(n[1],-1.,1.)),np.arctan2(e@np.cross(n,basis),e@basis)
        row[9] *= 1.-.50*S(.14,.47,free)
        if free>.47:
            row[7] = 7
            row[9] = .53+.24*S(.47,.94,free)


def flower(s):
    t = s.t
    down = float(fall(t))
    tip = float(ease((t-CUTS[5])/3.42))
    tilt = .19+(pi*.5-.19)*tip
    root = V(0.,8.06*(1.-down),0.)
    # Side light from behind follows the rim until the rose faces the lake camera.
    s.light = unit(V(-.86,.44,-.43)*(1.-tip)+V(-.56,.74,.60)*tip)
    R = rose(s,root,1,.91-.31*down,normal=V(0.,sin(tilt),cos(tilt)),
             turn=.29+.19*tip,openness=.94-.08*down,bright=1.65-.75*down,n=456,key=3820)
    core = heart()[:-1]
    R[:len(core),6] = core[:,6]-.19*(1.-tip)
    R[:len(core),8] = core[:,8]
    R[:len(core),9] = core[:,9]*(1.65-.75*down)/.9
    if t>=CUTS[5]:
        shed(R,t,tip)
        if t>=119.16:
            # The detached petals are now outside the frame.
            s.groups[0][-1] = heart().copy()
    else:
        # The last note hangs by a short gold stem. It recoils on the first break.
        k = S(0.,.35,t-CUTS[4])
        if k<1.:
            a = root+V(-.57,-.45,.29)
            b = a-Y*(.98*(1.-k))
            staff_line(s,a,b,.062,1.45)
    if t>=119.02:
        s.ring(0.,0.,t-119.02,1.)
    if t>=119.16:
        s.ring(0.,0.,t-119.16,.70)


def scene(t):
    t = float(t)
    shot = max(0,min(5,bisect_right(CUTS,t)-1))
    u = (t-CUTS[shot])/(CUTS[shot+1]-CUTS[shot])
    s = Shot(t)
    s.sky, s.horizon = (.0008,.0017,.006), (.004,.010,.023)
    s.light, s.key = unit(V(-.56,.74,.60)), (.94,.87,.82)
    s.mood = (.32,.64,1.54,.68)
    s.murk = (135.,198.,.19) if shot==2 else (28.,215.,.47)
    s.eclipse = (.34,.16,.22,.15,.21,0.)[shot]
    s.galaxy, s.moon, s.gilt, s.dust = .33, .0, .027, .034
    s.velvet, s.ex, s.power = .65, 1.04, 1.09
    camera(s,shot,u)
    # Submit the rain first: its GPU seed offset must survive the blue retreat.
    if shot >= 4 and t < 117.24:
        shower(s)
    if shot < 5:
        score = Score(t)
        strings(s,score)
        music(s,score)
        current(s,score)
    if shot >= 3:
        flower(s)
    return s
