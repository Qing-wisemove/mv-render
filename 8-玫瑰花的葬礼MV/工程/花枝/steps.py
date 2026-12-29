"""97.031–119.400. One hand, two memories, one turn around the span."""
from bisect import bisect_right
from functools import lru_cache
from math import pi, tau, sin, cos
import numpy as np
from wind import Shot, V, S, mix, seeds
import track, flora, hands, corolla
from span import TOP, RUN, RISE, tread

START, BEAT = 97.031, 2.927/4
BEATS = (0,2,4,6,8,9,10,11,12,14,16,18,20,22,24,26,27,28,29)
CUTS = [round(START+i*BEAT,6) for i in BEATS]+[119.4]
X,Y,Z = np.eye(3)
SCALE = 1.68
WAIT = V(-.10,TOP+1.46,-19.033)


def direction(a):
    return a/np.linalg.norm(a)


def cross_section(b):
    # The middle fingertip lands on the centreline of each tread.
    if b<4:
        i = 4*b+16*max(0.,b-3.5)**2*(4-b)
        lift = .22+.09*sin(pi*b)**2+.08*sin(tau*b)**2
        lift += .104*(1-S(0,.48,b))
        lift *= 1-S(3.42,4,b)
    else:
        f = b%1
        i = 16+int(b-4)+S(.06,.92,f)
        lift = .22*sin(pi*f)**2
    y,z = tread(i)
    return V(.075+.65*sin(.95*b+.65)*(1-S(2.7,4,b)),y+.093+lift,z+.395)


def pose(b):
    # Keep the same metacarpal frame through the turn from pronation to grip.
    o = cross_section(min(b,11))
    if b>11:
        o = track.path(b,[(11,*o),(11.16,.078,TOP+.225,.598),
             (11.58,.11,TOP+.43,.44),(12,.19,TOP+.58,-.02),
             (12.6,.40,TOP+.85,-1.13),(13.5,.56,TOP+1.07,-3.57),
             (14.5,.05,TOP+.87,-6.29),(15.3,-.34,TOP+.84,-8.49),
             (16,-.38,TOP+.70,-10.42),(17,.06,TOP+.85,-13.29),
             (18,.36,TOP+.97,-16.08),(18.65,.27,TOP+1.06,-17.52),
             (19.25,.095,TOP+1.11,-18.00),(19.78,.056,TOP+1.14,-18.10),
             (20,.05,TOP+1.14,-18.11),(20.68,.125,TOP+1.03,-18.0),
             (21.8,.31,TOP+.85,-17.78),(22.85,.14,TOP+.76,-17.88),
             (24,-.08,TOP+.87,-17.72),(25.2,-.29,TOP+1.12,-17.55),
             (26.8,.018,TOP+1.03,-17.4),(28,.105,TOP+.96,-17.52),
             (29.6,-.015,TOP+.87,-17.64),(30.6,-.02,TOP+.86,-17.65)])
    grip = float(S(11.35,15,b))
    open_ = float(S(20,21.8,b)*S(24.6,23,b))
    pitch = .27*(1-S(2.8,4,b))-.33*grip+.11*sin(1.5*b)*grip+.15*open_
    roll = grip*(pi/2+.08*sin(b*1.3)-.47*open_)
    f = sin(pitch)*Y-cos(pitch)*Z
    up = cos(pitch)*Y+sin(pitch)*Z
    back = up*cos(roll)+X*sin(roll)
    u = np.cross(f,back)
    k = o+SCALE*(.128*f-.078*back)
    head = k-.386*u
    axis = direction(V(.76,.68,-.55)+V(.03,.17,.68)*S(21,26,b))
    return o,u,f,back,k,head,axis,grip,open_


@lru_cache(None)
def dye_order(counts):
    # Rank the entire hand, delaying the blue wake behind the wrist.
    values = []
    for i,n in enumerate(counts):
        a = seeds(n,3280+i)[0][0]
        values.append(.65*a+.35*(1.-np.arange(n)/n)+.14*max(0,i-4))
    order = np.argsort(np.argsort(np.concatenate(values)))
    return np.split((order+.5)/len(order),np.cumsum(counts)[:-1])


def hand(s,b,p):
    o,u,f,back,k,head,axis,grip,open_ = p
    press = sin(pi*b)**2*(1-grip)
    flex = mix([(a+.09*press,.105+.12*press,.07) for a in (.085,.079,.09,.12)],
               hands.HOLD,grip)
    flex = mix(flex,[(.12,.18,.12),(.18,.23,.13),(.32,.54,.26),(.39,.60,.29)],open_)
    thumb = mix([(-.071,-.08,-.018),(-.113,.005,-.032),(-.13,.066,-.042)],
                hands.THUMB,grip)
    hands.hand(s,o,u,f,back,SCALE,flex,thumb,key=2000,t=s.t,
               wind=V(.14,.29,1.),bright=1.88,spread=1.-.41*grip+.57*open_)
    # A stain travels from the finger pads; each petal keeps its own threshold.
    phase = np.arange(4,12)
    amount = np.mean(S(phase-.02,phase+.48,b))
    s.palm = o-.062*f
    red = 0
    order = dye_order(tuple(map(len,s.groups[0])))
    for i,g in enumerate(s.groups[0]):
        stain = S(order[i]-.007,order[i]+.007,.5*amount)
        g[:,7] = stain
        red += np.sum(stain)
        g[:,9] *= .92-.12*stain
        if i<6:
            s.silk[i][3][:] *= 1.-.42*np.mean(stain)
        else:
            g[:,1] = np.maximum(g[:,1],TOP+.051-RISE*np.maximum(0,np.floor(g[:,2]/RUN)))
        # Oblique light through the row of pickets.
        cast = (g[:,2]-.48*(1.72-g[:,0]))/RUN
        g[:,9] *= 1.-.42*(1-S(3.7,4,b))*np.exp(-28*np.sin(pi*cast)**2)
    s.dye = red/sum(map(len,s.groups[0]))
    # The incoming stream from ripple.flight closes into the same hand.
    if b<1.34:
        for i,g in enumerate(s.groups[0]):
            (a,c,d,e,*_),_ = seeds(len(g),2780+i)
            t = S(.015+.09*i+.16*a,.61+.085*i+.19*a,b)
            phi = tau*c+5.4*b+2.1*d
            rad = .057+.37*d
            trail = o+np.stack([-.93-.68*a+.34*b+rad*np.cos(phi),
                               .04+.59*rad*np.sin(phi),.76+1.22*a+.1*i],1)
            g[:,:3] = mix(trail,g[:,:3],t[:,None])
            g[:,3] = mix(.023+.022*e,g[:,3],t)
            g[:,6] += (1-t)*2.2
        for i,part in enumerate(s.silk):
            part[3][:] *= S(.17+.065*i,.80+.065*i,b)


def marks(s,b):
    i = np.repeat(np.arange(24),2)
    col = np.tile([1.,0.],24)
    y,z = tread(i)
    a = 2*col-1
    start = np.stack([a*.121+.033*np.sin(i*3.8),y+.015,z+.038*a],1)
    age = b-(i-12)
    hit = S(0,.45,age)*(i>=16)
    P = start.copy()
    P[:,0] -= .073*a*hit
    P[:,1] += .134*hit
    P[:,2] += .092*hit
    g = s.petals(P,col,(.093+.014*col)*(1-hit),3221,spread=.09,close=True,
                 rpy=(0*i,pi*.5-.5*hit,.65*a+.14*np.sin(i)+1.2*hit),
                 bright=.78+.31*np.exp(-9*age**2))
    g[:,10] = .32
    return start


def currents(s,b,p,marks):
    # Eight pairs lift off the prints. Their two wakes knot, burst, knot again.
    if b<4 or b>=16: return
    o,u,f,back,k,head,*_ = p
    pinch = np.exp(-((b-9.)/.13)**2)+np.exp(-((b-11.)/.13)**2)
    for col in (0,1):
        sign = 2*col-1
        n = 224
        (a,c,d,e,h,j,*_), (xx,yy,zz,_) = seeds(n,3288+col)
        ix = np.arange(n)%8
        start = marks[32+2*ix+(1-col)]
        age = b-(4+ix+.32*a)
        lift = S(0,.9,age)
        sweep = S(6.94,8.2,b)
        burst = S(8.97,9.49,b)*S(10.28,9.54,b)+S(10.97,11.60,b)*S(13.14,11.69,b)
        bind = S(12.12+.85*a,14.91+.8*a,b)
        def braid(v):
            th = 8.9*v-4.7*b
            r = (.158+.092*v)*(1.-.90*pinch)
            return np.stack([sign*r*np.cos(th),sign*r*np.sin(th)+.21*np.sin(pi*v),
                             1.29*(v-.5)*(1.-.81*pinch)],1)
        center = o+V(-.08,.43,-.35)
        knot = center+braid(a)
        wake = o+np.stack([sign*(.15+.091*np.sin(7*a+b)),.095+.23*np.sin(pi*a),
                           .04+.89*a],1)
        flow = mix(wake,knot,sweep)
        flow += np.stack([.038*xx,.038*yy,.048*zz],1)
        radius = (.43+1.13*c)*burst
        theta = tau*d+sign*.88*burst
        flow += np.stack([sign*(.47+.52*np.cos(theta)),.27+.49*np.sin(theta),
                          .88*(e-.5)],1)*radius[:,None]
        theta = 10*a+3*b
        spiral = k+np.stack([.14*np.cos(theta),.35*a,.14*np.sin(theta)],1)
        flow = mix(flow,mix(spiral,head,bind[:,None]),bind[:,None])
        P = mix(start,flow,lift[:,None])
        P[:,1] += .31*np.sin(pi*lift)
        floor = TOP-RISE*np.maximum(0,np.floor(P[:,2]/RUN))
        P[:,1] = np.maximum(P[:,1],floor+.037)
        size = (.021+.023*h)*S(0,.36,age)*(1-S(.64,1,bind))*(.54+.6*sweep)
        s.petals(P,col,size,3288+col,bright=.91+.21*pinch,metal=.22,spin=3.,close=True)
        strength = .48*sweep*(1-burst)*(1-S(11.2,12.25,b))
        if strength>.001:
            s.trails.append((center+braid(np.linspace(0,1,80)),col,.021,strength))


def bloom(s,b,p):
    o,u,f,back,k,head,axis,grip,open_ = p
    grow = float(S(12.6,15.7,b))
    s.flower = head if grow>.02 else WAIT
    if grow<.002:return
    # Rigid wood rotates with the grip. The open fingers let rain through.
    foot = k+.27*u
    stem = (foot,foot-.22*u+.023*f,head+.19*u-.032*f,head)
    flora.stalk(s,stem,.013,grow,44,3305,4.,1.17)
    for j,side in enumerate((-1,1)):
        flora.leaflet(s,k-(.16+.055*side)*u,side*back-.61*u+.32*f,
                      -f-.5*u,.21,3307+j,grow,5.,bright=.81)
    form = float(S(13.61,15.86,b))
    if form<.002:return
    opening = float(S(23.78,27.28,b))
    rad = (.218+.175*opening)*form
    turn = .36+.32*sin(.65*b)+.63*opening
    turn *= 1.-S(117.1,119.4,s.t)
    g = corolla.flower(s,head,1,rad,axis,turn,.28+.72*opening,key=741,n=360,
                       bright=.725+.065*opening)
    row = corolla.rows(g)
    # The inner whorl is short, tucked below the red lips until they part.
    blue = row<.38
    g[blue,7] = 0
    g[blue,3] *= .59+.41*S(117.06,118.71,s.t)
    g[blue,9] *= .45+1.19*S(116.96,119.36,s.t)
    g[~blue,9] = np.clip(g[~blue,9],.65,.85)
    if s.t<117.:return
    a,c,d = seeds(len(g),3311)[0][:3]
    # Delay the second guard, leaving one readable first fall.
    release = 117.+.26+1.45*(1-row)+.23*a
    release[-2] = 117.
    age = np.maximum(0,s.t-release)*(~blue)
    H = direction(np.cross(Y,axis))
    J = np.cross(axis,H)
    radial = np.outer(np.cos(g[:,6]),H)+np.outer(np.sin(g[:,6]),J)
    drift = S(0,.47,age)
    run = (1-np.exp(-2.1*age))*(.28+.34*c)
    g[:,:3] += radial*run[:,None]+np.outer(drift*(.21+.19*d),axis)
    g[:,0] += .19*age+.093*drift*np.sin(4*age+tau*c)
    g[:,1] -= (.56+.21*c)*age**2
    g[:,4] += (.85+1.4*c)*age
    g[:,5] += .72*drift*np.sin(age*3+tau*a)
    g[:,6] += (2*d-1)*age
    g[:,3] *= 1.-.35*drift
    g[:,1] = np.maximum(TOP+.045,g[:,1])


def memory(s,b):
    # The far rose comes apart into a ballistic fan, then a veil through the palm.
    onset = (b-20)*BEAT
    hold = min(b,20.)
    head = WAIT+V(.018*sin(hold*1.7),.028*sin(hold*2.),.018*cos(hold))
    axis = direction(V(.36,.38,1.))
    g = corolla.flower(s,head,1,.323,axis,.14*sin(b),.88,key=3340,n=385,bright=.77)
    row = corolla.rows(g)
    age = np.maximum(0,onset+.037-(1-row)*.20)
    a,c,d = seeds(len(g),3341)[0][:3]
    q = tau*a
    g[:,0] += age*(c*2-1)*1.56
    g[:,1] += age*(.84+1.91*d)-1.57*age**2
    g[:,2] += age*(.38+.71*c)
    g[:,3] *= 1.-S(.02,.58,age)
    g[:,4] += age*np.sin(q)*2.8
    g[:,6] += age*3.
    if onset<-.04:return head
    (a,c,d,e,h,j,*_), (xx,yy,zz,_) = seeds(630,3342)
    age = np.maximum(0,onset+.037-.41*a)
    wide = c**1.8
    vx = .18+(.29+1.65*wide)*np.cos(tau*e)
    vz = .77+(.15+1.06*wide)*np.sin(tau*e)
    vy = 1.15+2.85*d
    gravity = 2.42
    # Fit a narrow core of the shower to the moving palm at different arrivals.
    core = slice(1,105)
    arrive = 1.22+.83*d[core]
    flight = arrive+.037-.41*a[core]
    beat = 20+arrive/BEAT
    palm = np.array([[.18,5.69,-17.9],[.31,5.51,-17.77],[.17,5.44,-17.84]])
    target = np.stack([np.interp(beat,[21.,21.8,22.9],v) for v in palm.T],1)
    vx[core] = (target[:,0]-head[0]+.11*xx[core])/flight
    vz[core] = (target[:,2]-head[2]+.15*zz[core])/flight
    vy[core] = (target[:,1]-head[1])/flight+gravity*flight
    land = (vy+np.sqrt(vy*vy+4*gravity*(head[1]-TOP-.028)))/(2*gravity)
    t = np.minimum(age,land)
    flutter = .087*np.sin(6*t+tau*h)*S(0,.48,t)
    P = head+np.stack([vx*t+flutter,vy*t-gravity*t*t,vz*t+.49*flutter],1)
    P += np.stack([.038*xx,.026*yy,.042*zz],1)*(1-S(.15,.85,t))[:,None]
    edge = np.maximum(abs(P[:,0])-1.75,0)
    P[:,1] -= np.minimum(TOP,.5*9.81*np.maximum(0,age-land)**2)*S(0,.13,edge)
    flat = S(land-.16,land,t)
    radius = (.028+.044*j)*S(0,.32,age)
    # Keep the central aisle of the ascending camera clear of stray guards.
    radius *= S(.65,1.25,np.linalg.norm(P-s.eye,axis=1))
    s.petals(P,1,radius,3342,rpy=(tau*e+2*t,mix(.77*np.sin(t*4+tau*a),1.56,flat),
                 tau*c+1.79*t),bright=.86-.35*flat,spread=.13,close=True)
    return head

# One continuous path, in metres, through the stair, the open arch and the rain.
GUIDE = [
    (0,-1.683,1.407,11.646),(.42,-.47,1.78,10.13),(.91,.36,2.23,8.68),
    (1.48,.87,2.56,7.85),(2,.16,2.67,6.88),(2.58,-.69,3.11,5.99),
    (3.15,-.83,3.64,4.61),(3.66,-.39,3.85,3.55),(4,-.18,3.69,3.31),
    (4.49,.28,3.86,3.02),(5,.32,3.77,2.81),(5.5,-.013,4.06,2.59),
    (6,-.19,3.94,2.54),(6.52,-.22,4.19,2.26),(7,-.19,4.08,2.01),
    (7.48,-.16,4.36,1.77),(7.79,.02,4.47,1.65),
    (8,.21,4.73,1.79),(8.48,.31,5.07,1.57),(8.97,.23,4.97,1.03),
    (9.39,.05,5.67,.50),(9.94,-.39,5.31,.43),(10.23,-.29,5.40,.71),
    (10.67,-.18,5.53,.86),(11,.03,5.39,.55),(11.45,.56,6.31,-.04),
    (12,.46,6.03,-.93),(12.46,1.55,6.35,-2.18),(12.76,2.07,6.06,-2.76),
    (13,2.22,5.32,-3.54),(13.28,2.32,4.01,-4.59),
    (13.53,1.99,2.91,-5.69),(13.76,1.12,2.20,-6.93),
    (14,.29,2.24,-8.34),(14.24,-.68,2.49,-9.05),
    (14.46,-1.97,2.79,-9.46),(14.73,-2.46,4.10,-9.80),
    (15,-2.30,5.49,-10.25),(15.32,-1.83,6.21,-11.24),
    (15.6,-.87,6.38,-11.82),(16,.34,6.36,-12.39),
    (16.62,1.05,6.10,-13.69),(17.15,.01,6.70,-14.84),(17.42,-.60,6.55,-15.80),
    (17.71,-.33,6.55,-16.32),(18,.26,6.32,-17.31),
    (18.48,.49,6.14,-18.04),(18.92,.4,5.97,-18.45),
    (19.41,.32,6.29,-18.91),(19.92,.22,6.38,-19.014),
    (20.25,-.25,6.64,-18.62),(20.86,-.47,7.39,-18.12),
    (21.47,.16,7.59,-17.53),(22,.54,6.87,-17.96),
    (22.56,.39,5.89,-18.25),(23,.28,5.38,-17.85),
    (23.62,.26,5.14,-17.47),(23.89,.37,5.025,-17.18),
    (24,.412,TOP+.245,-17.048),(24.24,.11,5.36,-17.32),
    (24.74,-.46,5.82,-17.39),(25.27,-.68,6.35,-17.82),
    (25.77,-.27,6.51,-17.37),(26.2,-.11,6.42,-17.33)]
LIPS = [(25.55,-.32,.01,.32),(26,-.215,.08,.321),(26.5,-.133,.116,.342),
        (26.84,-.074,.093,.353),(27,-.068,.063,.37),(27.51,-.18,-.065,.408),
        (28,-.137,-.015,.384),(28.50,-.102,.022,.365),
        (29,-.071,.019,.341),(29.44,-.054,.012,.341),
        (29.92,-.046,.002,.342),(30.12,-.054,-.008,.342),(30.38,-.14,-.052,.32),
        (30.6,-.25,-.11,.25)]


def guide(s,b,p):
    point = track.path(b,GUIDE)
    if b>25.55:
        axis = p[6]
        right = direction(np.cross(Y,axis))
        frame = np.stack([right,np.cross(axis,right),axis])
        point = mix(point,p[5]+track.path(b,LIPS)@frame,S(25.55,26.2,b))
    # Rock the lip independently of the broad face as the petal banks.
    yaw,el = track.path(b,[(0,-.16,.20),(1.52,.21,.09),(2.17,-.59,.22),(3.6,-.98,.62),
        (4.45,-1.1,1.14),(5.55,-1.52,1.04),(6.32,-1.46,.22),(7.67,-1.73,.16),
        (8.31,-2.15,-.17),(8.82,-1.34,.24),(9.4,-1.88,-.51),
        (10.33,-1.41,.51),(11.34,-.18,1.13),(12.36,1.07,.84),
        (13.01,.72,.19),(13.78,-.18,-.39),(14.6,-.69,.32),
        (15.46,-.98,.88),(16.64,.1,.17),(18.13,.86,-.11),
        (19.16,1.38,.19),(20.43,2.46,.37),(21.45,3.49,-.67),
        (22.44,4.73,-1.18),(22.95,4.20,.54),(23.53,3.76,.59),(24,3.66,.53),
        (24.39,4.96,.42),(25,6.11,.45),(26,6.75,.83),(27,7.55,.47),
        (28,7.32,.29),(29.5,7.76,.84),(30.6,8.45,.09)])
    radius = track.path(b,[(0,.065),(1.27,.096),(2.85,.112),(4.12,.069),
        (6.79,.057),(8.42,.078),(9.6,.125),(10.37,.077),
        (11.6,.131),(13.3,.115),(14,.145),(15.14,.103),(16.26,.17),
        (17.27,.136),(18.76,.061),(19.96,.057),(21.69,.126),
        (23.99,.121),(25.26,.086),(26.3,.032),(28.4,.030),(29.52,.021)])[0]
    s.hero(point,1.,radius,(yaw,el,1.12*b+.47*sin(2.73*b)),bright=1.10,
           key=2661,cupping=.96,metal=.20)
    leaf = s.groups[0][-1]
    leaf[0,8] = .5
    s.guide,s.guideRadius = point,float(radius)


def frame(s,u,base,keys,aperture=.002):
    # Offsets are in metres. Do not interpolate across a cut.
    a = track.path(u,keys)
    eye,at = base+a[:3],base+a[3:6]
    s.look(eye,at,a[6],aperture,aperture*.52,a[7])
    s.focus = float(np.linalg.norm(eye-at))


def orbit(s,b):
    # Two halves meet under the crown of the arch, inverted.
    a = (b-12)*.25
    v = .68*a+.32*a*a*(3-2*a)
    angle = tau*v
    r = 3.21+.24*sin(pi*a)**2
    eye = V(r*sin(angle),TOP+.12+r*cos(angle),.54-11.96*a+.32*sin(pi*a*2.))
    under = float(S(12.98,13.84,b)*S(15.08,14.15,b))
    lead = 1.86+2.3*under
    at = V(.24*sin(angle),TOP+.79-3.10*under,eye[2]-lead)
    if b<14:
        fov = 47+20*S(12,13.48,b)-9*S(13.48,14,b)
    else:
        fov = 78-31*S(14.1,15.85,b)
        at += V(-.1,-.32,-1.35)*(1-S(14,15.38,b))
    # Let the lens lead the turn by a fraction of a beat.
    follow = .28*S(12.36,12.78,b)*S(13.38,13.02,b)
    at = mix(at,track.path(b,GUIDE),follow)
    portal = S(13.44,13.83,b)*S(14.49,14.03,b)
    at += portal*V(1.27,.53,0.)
    s.look(eye,at,fov,.001,.0006,360*v)
    s.focus = float(np.linalg.norm(at-eye))


def camera(s,b,p):
    o,_,_,_,_,head,axis,*_ = p
    n = min(len(BEATS)-1,max(0,bisect_right(BEATS,b)-1))
    u = b-BEATS[n]
    if b<2:
        # Race the shadow of the balustrade, low enough to see the wet end grain.
        frame(s,b,o,[
            (0,1.06,-.27,3.7, 0,.05,-.77,57,-3),
            (.56,.64,-.46,2.27, -.13,0,-.53,48,-2),
            (1.1,.37,-.33,1.45, -.10,-.01,-.25,43,1),
            (1.54,-.29,-.28,1.32, .08,.03,-.19,39,3),
            (2,-1.04,-.26,1.06, .13,.03,-.34,43,0)])
    elif b<4:
        frame(s,u,o,[
            (0,-6.8,1.52,3.68, .48,.3,-1.0,42,2),
            (.57,-5.2,2.53,1.52, .33,.1,-.65,37,1),
            (1.17,-3.29,2.39,-.54, .05,.09,-.29,31,-2),
            (1.68,-2.40,2.07,-1.10, -.04,.05,-.13,28,-3),
            (1.78,-1.88,2.00,-1.04, -.02,.02,-.14,29,-2),
            (1.87,-1.54,1.71,-.80, 0,-.02,-.15,30,-1),
            (1.94,-1.41,1.535,-.67, 0,-.02,-.15,30,0),
            (2,-1.37,1.48,-.63, 0,-.02,-.15,30,0)])
        # Refraction replaces the distant stair with its scarlet print.
        if u>1.45:
            dt = (2.-u)*BEAT
            bead = V(-1.284-.086*dt,4.981+.24*dt+1.2*dt**2,3.219)
            s.drop = (bead,.017*S(1.45,1.56,u),1.09)
            s.dropglow = .79*S(1.65,1.94,u)
    elif b<6:
        frame(s,u,o,[
            (0,-.035,2.12,-.31, -.035,0,-.4,38,0),
            (.44,0,1.47,-.40, 0,0,-.48,34,0),
            (1,.055,1.27,-.33, .055,0,-.39,33,0),
            (1.52,-.08,1.54,-.38, -.08,0,-.46,36,0),
            (2,-.05,1.05,-.33, -.05,0,-.38,35,0)],.003)
    elif b<8:
        frame(s,u,o,[
            (0,-1.19,.085,-.09, .02,-.045,-.27,26,-1),
            (.47,-.87,.02,-.32, .04,-.03,-.34,25,-2),
            (1,-.72,-.02,-.42, .055,-.049,-.36,24,0),
            (1.53,-.91,.04,-.55, .01,-.022,-.29,26,2),
            (2,-1.22,.20,-.57, -.04,.23,-.29,32,1)],.004)
    elif b<9:
        frame(s,u,o+V(-.08,.52,-.35),[
            (0,.68,.16,1.08, -.12,.01,.08,32,2),
            (.34,.92,.06,.58, -.05,.016,0,34,1),
            (.68,.92,-.13,.05, .02,0,-.03,35,-1),
            (1,.57,-.16,-.53, .02,.03,-.12,38,-3)],.004)
    elif b<10:
        frame(s,u,o,[
            (0,1.16,1.69,1.9, 0,.47,-.27,46,-2),
            (.38,2.73,2.48,2.04, 0,.63,-.32,49,0),
            (.76,4.04,3.10,1.25, .08,.69,-.45,47,2),
            (1,4.46,3.24,.15, .15,.66,-.48,43,2)])
    elif b<11:
        frame(s,u,o+V(-.08,.50,-.35),[
            (0,-1.12,.44,-.36, -.02,.0,-.06,36,-2),
            (.37,-.87,.55,.07, .01,.04,0,34,0),
            (.72,-.72,.34,.58, .09,.01,.10,31,1),
            (1,-.28,.06,.94, .03,.05,.19,35,3)],.003)
    elif b<12:
        frame(s,u,o,[
            (0,-.57,2.58,-.34, -.04,.58,-.53,48,0),
            (.34,-.81,4.27,.54, -.08,.73,-.49,51,-1),
            (.73,-.42,5.34,1.6, -.08,.74,-.63,49,-2),
            (1,0,5.29,2.67, 0,.62,-1.,46,0)])
    elif b<16:
        orbit(s,b)
    elif b<18:
        frame(s,u,V(0,TOP,0),[
            (0,-1.22,.18,-.87, -.22,.81,-12.7,62,3),
            (.50,-.73,.115,-4.17, -.17,.91,-13.79,57,1),
            (1,.35,.23,-8.15, .02,1.10,-14.48,52,-2),
            (1.52,.8,.58,-12.04, .25,1.23,-15.7,46,-3),
            (2,.53,.97,-14.62, .12,1.32,-16.86,39,0)])
    elif b<20:
        # Strong lateral parallax leaves a sliver of city light between the two lips.
        frame(s,u,(head+WAIT)*.5,[
            (0,1.29,.49,.99, .02,-.04,.08,51,2),
            (.54,1.36,.17,.41, .06,.01,-.009,43,1),
            (1,1.18,-.019,.045, .075,.055,-.06,34,0),
            (1.36,1.15,-.044,-.066, .068,.112,.032,33,-1),
            (1.72,1.13,-.039,-.059, .068,.104,.026,32,0),
            (2,1.12,-.021,-.042, .068,.106,.018,32,0)],.004)
    elif b<22:
        frame(s,u,WAIT,[
            (0,-1.16,-1.28,1.63, 0,0,.32,48,2),
            (.46,-1.28,-.44,2.05, .03,.52,.39,54,3),
            (.98,-1.04,1.51,2.67, .14,.89,.71,58,1),
            (1.52,.03,3.56,2.29, .16,.35,.96,53,-1),
            (2,1.22,4.66,1.19, .18,-.28,1.05,46,-2)])
    elif b<24:
        frame(s,u,WAIT,[
            (0,.08,3.32,1.29, .08,-.35,1.04,34,0),
            (.48,.74,2.10,1.58, .15,-.73,1.10,38,2),
            (.91,1.22,.51,1.74, .18,-.98,1.05,41,3),
            (1.34,1.22,-.95,1.68, .08,-1.20,1.07,43,1),
            (1.70,.84,-1.31,1.76, .02,-.87,1.14,42,-1),
            (2,.55,-1.26,2.05, -.14,-.41,.93,36,0)],.003)
    elif b<26:
        frame(s,u,head,[
            (0,-1.26,-.34,1.22, .07,-.21,.12,37,-2),
            (.5,-1.11,.09,1.57, .03,-.12,.11,36,0),
            (1,-.45,.64,1.57, .05,.0,.09,35,2),
            (1.58,.42,.97,1.15, .05,.05,.07,34,1),
            (2,.92,.83,.66, .09,.09,0,31,0)],.004)
    else:
        # Dollies in the flower's own frame. Keep the last axis fixed for the cut.
        right = direction(np.cross(Y,axis))
        up = np.cross(axis,right)
        if b<27:
            keys = [(0,-.46,.06,.52, -.11,.085,.17,37,-2),
                    (.38,-.29,.20,.51, -.07,.09,.20,35,0),
                    (.72,-.09,.21,.52, -.05,.064,.23,33,2),
                    (1,.01,.13,.53, 0,.035,.24,32,2)]
        elif b<28:
            keys = [(0,.62,-.45,1.34, .055,-.02,.13,38,2),
                    (.29,.65,-.26,1.17, .05,-.04,.17,38,0),
                    (.66,.52,-.06,.94, .06,0,.20,41,-2),
                    (1,.29,.074,.85, .02,.01,.22,42,-2)]
        elif b<29:
            u *= 1.5
            keys = [(0,-.23,.177,.78, -.061,.05,.235,49,-2),
                    (.4,-.13,.16,.63, -.04,.023,.24,52,0),
                    (.84,.018,.115,.55, .01,.023,.27,55,2),
                    (1.22,.072,.054,.492, .018,.005,.295,53,2),
                    (1.5,.055,.015,.462, .01,0,.304,49,0)]
        else:
            u *= 1.07/((119.4-START)/BEAT-29)
            keys = [(0,.012,-.032,.466, .004,-.01,.305,43,0),
                    (.35,-.014,-.015,.428, -.003,-.004,.32,47,-1),
                    (.73,-.005,.003,.397, -.001,0,.326,49,0),
                    (.96,0,0,.392, 0,0,.326,49,0),
                    (1.08,0,0,.392, 0,0,.326,49,0)]
        a = track.path(u,keys)
        basis = np.stack([right,up,axis])
        eye,at = head+a[:3]@basis,head+a[3:6]@basis
        s.look(eye,at,a[6],.004,.0012,a[7])
        s.focus = float(np.linalg.norm(eye-at))


def scene(t):
    b = round((t-START)/BEAT,10)
    s = Shot(t)
    s.nightcity()
    s.span = True
    s.water,s.gilt,s.dust,s.rain = 1.,0.,0.,0.
    s.sky,s.horizon = (.002,.008,.023),(.014,.045,.086)
    s.turnLight = float(S(11.25,12.7,b)*S(16.95,15.46,b))
    city = S(0,2.8,b)
    coda = S(27,30.54,b)
    s.sun = mix(mix(V(.32,.24,-1.),V(.53,.365,-1.),S(3.,9.,b)),
                V(-.02,.36,-1.),coda)
    s.eclipse = .65-.23*coda+.19*s.turnLight
    s.moon = 0.
    s.key = mix((.78,.87,1.),(.62,.82,1.),coda)
    s.chill,s.city,s.galaxy = .94,.83-.32*city,1.-.52*city*(1-coda)
    s.cold = .79-.17*s.turnLight
    s.ex,s.velvet,s.power = .95,.83,1.
    s.storminess = 1.-.74*S(24.,28.,b)
    p = pose(b)
    camera(s,b,p)
    forward = direction(s.at-s.eye)
    across = direction(np.cross(forward,Y))
    s.light = direction(-.84*across+.56*np.cross(across,forward)+.29*forward)
    hand(s,b,p)
    prints = marks(s,b)
    currents(s,b,p,prints)
    bloom(s,b,p)
    memory(s,b)
    guide(s,b,p)
    wake = s.groups[0][6]
    wake[:,3] *= S(.68,1.22,np.linalg.norm(wake[:,:3]-s.eye,axis=1))
    for i in range(6):
        s.ring((-1)**i*(2.4+.51*i),-4.3-.73*i,(t+.313*i)%1.94,.45)
    return s
