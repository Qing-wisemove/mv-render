"""73.62-97.031. A touch, a burial, and a counterfeit bloom."""
from bisect import bisect_right
from math import pi, sin, cos, exp, tan
import numpy as np
from wind import V, S, mix, seeds, tau
import bed, corolla, flora, flood, grasp, house, track, verse

CUTS = [73.62, 76.54, 79.47, 82.40, 84.39, 87.17, 90.20, 94.1, 97.031]
HEAD = V(.4, 1.9, -1.2)
TOUCH = V(-1.06549, 1.76222, -.90743)
FLOOR = -5.6
UP = V(0, 1, 0)

# Build the immutable bed mesh before any shutter sample needs it.
bed.table()


def xyz(x, y, z):
    return np.stack(np.broadcast_arrays(x, y, z), -1)


def norm(v):
    return v / max(1.e-9, np.linalg.norm(v))


def halo(s, p, r, strength, width, upright=0., phase=0., gold=False):
    a = np.linspace(phase, phase+tau*1.08, 150)
    q = r*(1+.013*np.sin(5*a+2*s.t))
    line = p + xyz(q*np.cos(a), q*np.sin(a)*sin(upright), q*np.sin(a)*cos(upright))
    s.trails.append((line, 2 if gold else 0, width, strength))


def lip(t):
    # The last red guard keeps its identity through both changes of lens.
    a = t-76.54
    p = V(-.83, .032, -.74)
    if a < 0:
        start = TOUCH+V(.163,.0,.012)
        return mix(start,p,S(74.38,76.54,t))+V(-.29,.0,.28)*sin(pi*S(74.38,76.54,t))
    w = S(0., 4.94, a)
    return p+V(.51, FLOOR+.055, -.64)*w + V(.23*sin(4.7*a), 0, .19*sin(2.8*a))*sin(pi*w) - UP*.129*S(81.39,82.34,t)


def guard(s,t):
    p = lip(t)
    w = S(73.85,76.51,t)
    k = S(81.65,80.15,t)
    a = t-76.54
    size = (.151+.038*(1-w))*S(73.95,74.32,t)
    s.hero(p,1.,size,(.26*sin(2*a),.1+1.32*w+.45*sin(4.7*a)*w*k,
           .94+1.07*w+.58*sin(2.5*a)*w*k),.79*S(82.33,81.49,t)+.035,1304,.78,0.)


def florets(s,g,age):
    # Reuse the material coordinates of the 55 sparks in the previous shot.
    (a,b,c,d,e,*_),_ = seeds(55,2670)
    idx = 12+np.arange(len(a))%31
    u,v = 1.06*(b-.5),.91+.074*c
    idx[0],u[0],v[0] = 32,.04,.966
    A = grasp.surface(g,idx,u,v)
    X = flora.unit(grasp.surface(g,idx,u+.003,v)-A)
    N = flora.unit(np.cross(X,grasp.surface(g,idx,u,v+.003)-A))
    N *= np.where(((A-HEAD)*N).sum(1)<0,-1.,1.)[:,None]
    Y = np.cross(N,X)
    z = age[idx]
    r = (.032+.031*d)*S(.56,.01,z)
    r[0] = .074*S(.56,.01,z[0])
    A += .008*N-UP*(1.46*np.maximum(0.,z)**2)[:,None]
    a = tau*(e[:,None]+np.arange(6)/6)
    tip = X[:,None]*np.cos(a)[:,:,None]+Y[:,None]*np.sin(a)[:,:,None]
    petal = A[:,None]+r[:,None,None]*(.48*tip+.14*N[:,None])
    f = flora.lay(s,petal.reshape(-1,3),(N[:,None]-.38*tip).reshape(-1,3),
                  (tip+.38*N[:,None]).reshape(-1,3),8.,np.repeat(.52*r,6),2673,.87)
    f[:,11] = 0.
    s.petals(A+.16*r[:,None]*N,8.,.20*r,2676,bright=.65,
             rpy=flora.face(N,X),metal=0.,close=True)


def wash(s,p,r,angles,phase,key,light):
    # Two coincident populations peel apart by a fraction of a millimetre.
    # Never interpolate through the ivory, wood or leaf material IDs.
    k = S(0.,1.,phase)
    a = s.petals(p,1.,r*(1.-k),key,bright=light*(1.-.53*k),
                 rpy=angles,spread=0.,close=True,metal=0.)
    b = s.petals(p-UP*.0024,7.,r*np.sqrt(k),key,bright=light*(.53+.33*k),
                 rpy=angles,spread=0.,close=True,metal=0.)
    a[:,10] = b[:,10] = .39


def window(s,age):
    # Project the inverted nave onto the disturbed lake, without erecting
    # a second building around the camera. The wave reveals the tracery.
    if age<=0:return
    def reflected(p,w,k):
        a = s.eye[1]/(s.eye[1]-p[:,1])
        hit = s.eye+(p-s.eye)*a[:,None]
        r = np.linalg.norm(hit[:,[0,2]]-TOUCH[[0,2]],axis=1)
        phase = 16*r-18*age
        hit[:,1] = .012+.003*np.sin(phase)
        hit[:,2] += .045*np.sin(phase)*np.exp(-.51*r)
        s.trails.append((hit,3,w,k*S(0,.42,age)*S(1.25,.75,age)))
    x,y = house.section(np.linspace(0.,1.,72))
    for j in range(3):
        reflected(xyz(np.r_[-x,x[::-1]],-np.r_[y,y[::-1]],-1.58-j*3.15),.037,.35-.076*j)
    a = np.linspace(0.,tau,241)
    for r in (2.35,.62+1.55*np.sin(4*a)**2):
        reflected(xyz(r*np.cos(a),-4.15-r*np.sin(a),-2.12),.027,.46)


def memory(t):
    u = t-73.62
    s = grasp.lake(t)
    s.eclipse *= S(2.57,.66,u)
    s.gilt *= S(1.88,.20,u)
    s.light = norm(V(-.86,.38,-.44))
    s.ft += .39*S(.55,2.,u)
    s.rings[:] = 0
    s.nr = 0
    # Begin on the incoming axis with a long macro lens, then reveal the mirror.
    verse.ride(s,u,
        (0,-.304,.602,4.208,-1.241,1.77,-.984, 9.8,.003,.002,0),
        (.20,-.32,.63,4.26,-1.17,1.76,-.93, 8.2,.003,.002,0),
        (.38,-.38,.69,4.42,-1.06,1.76,-.90, 6.8,.002,.001,-.3),
        (.51,-.49,.78,4.98,-.92,1.77,-.92, 11.,.002,.001,-1),
        (.74,-.79,.94,6.21, -.45,1.84,-1., 24,.002,.001,-2),
        (1.09,-1.30,1.34,9.55, .05,1.42,-1.27, 34,.001,.001,-2.7),
        (1.32,-1.37,1.48,10.40, .06,.75,-1.47, 36,.001,.001,-1),
        (1.57,-1.26,1.86,9.76, -.26,-.64,-1.60, 35,.001,.001,0),
        (2.04,-.36,2.91,5.72, -.69,-.94,-1.50, 42,.001,.001,2.8),
        (2.42,-.09,2.31,1.83, -.91,-.14,-.87, 51,.001,.001,2),
        (2.71,-.73,1.04,-.05, -.81,.03,-.72, 56,.002,.001,.5),
        (2.92,-.83,.43,-.65, -.83,.032,-.74, 62,.002,.001,0))
    grasp.returning(s,t)
    off = (TOUCH-s.silk[0][0][-1])*S(0.,.38,u)+V(-.53,-.77,.42)*S(.47,2.94,u)
    for part in s.silk:part[0][:] += off
    for group in s.groups[0]:group[:,:3] += off
    radius,axis,turn,opened = grasp.opening(t)
    g = corolla.flower(s,HEAD,1.,radius,axis,turn,opened,key=2681,n=424,bright=.77)
    idx = np.arange(len(g))
    idx[-1] = 0
    edge = grasp.surface(g,idx,np.zeros(len(g)),.965)
    age = u-.38-.39*np.linalg.norm(edge-TOUCH,axis=1)
    florets(s,g,age)
    k = S(0.,.54,age)
    g[:,:3] += (edge-HEAD)*k[:,None]
    g[:,2] += .099*np.sin(age*12)*np.sin(pi*k)
    g[:,1] -= 1.12*k*k
    g[:,3] *= 1.-k
    g[:,9] *= 1.-.86*k
    # The memory is seen in the wrinkled reflection, then below the surface.
    for i in range(3):
        x = u-.38-.117*i
        if x>0:
            halo(s,TOUCH,2.51*x,.78*S(1.87,.79,x),.012+.042*x,pi/2,1.8*i,i==0)
    a,b,c,d,e = seeds(174,2645)[0][:5]
    j = np.arange(len(a))%(len(g)-1)
    w = S(.1,1.04+.25*a,age[j])
    Q = edge[j]+w[:,None]*xyz(2.7*(b-.5),.0,2.5*(c-.5))
    Q[:,1] = mix(edge[j,1],.029+.014*d,w*w)
    size = (.032+.048*e)*S(.07,.41,age[j])*S(.37,.86,np.linalg.norm(Q-lip(t),axis=1))
    wash(s,Q,size,(tau*a,1.41*w+.17*b,tau*d),1.1*(age[j]-.46-.36*b),2645,.73)
    # One bead falls from the touch to the reflection as the lens tips down.
    fall = max(0.,u-.48)
    land = np.sqrt(TOUCH[1]/1.375)
    if .36<u<.48+land:
        pos = TOUCH+V(.19*fall,-1.375*fall*fall,.15*fall)
        s.drop = (pos,.042*S(.36,.51,u),1.+.17*S(0.,land,fall))
    point = TOUCH+V(.19*land,-TOUCH[1],.15*land)
    window(s,fall-land)
    s.ring(point[0],point[2],fall-land,2.1)
    for j in range(5):
        s.ring(-.83,-.74, u-.87-j*.34, 2.7-.26*j)
    s.sprays = [(p,.065,.39,u-1.13-.37*j,61+j) for j,p in
                enumerate((V(-.88,0,-.74),V(.18,0,-.40),V(1.11,0,-1.29)))]
    if fall>land:s.sprays.append((point,.13,.91,fall-land,65))
    for j in (39,31,28,33):
        if .31<age[j]<1.76:
            s.sprays.append((edge[j]-.42*UP,.039,.13,age[j]-.31,98+j))
    guard(s,t)
    if u>1.8:
        halo(s,V(-.83,.019,-.74),.95*(u-1.8),.47,.035)
    return s


def lakebed(s,t):
    # Low, broad sediment patches, then a sparse scatter of dead leaves.
    x,z = np.meshgrid(np.linspace(-6.,6.,14),np.linspace(-6.,9.,18))
    x,z = x.ravel(),z.ravel()
    (a,b,c,*_), (X,Y,Z,_) = seeds(len(x),2670)
    x,z = x+.079*X,z+.079*Z
    y = FLOOR-.041+.013*np.sin(3*x+z)+.009*Y
    g = s.petals(xyz(x,y,z),6.,1.18,2670,bright=.074+.067*a,
                 spread=.08,rpy=(tau*b,1.57+.009*X,tau*c),metal=0,close=True)
    g[:,10] = .005
    (a,b,c,d,e,f,*_), (X,Y,Z,_) = seeds(284,2671)
    x,z = 8*a-4,11*b-3.9
    y = FLOOR+.019+.012*np.sin(3*x+z)+.01*np.cos(3.5*z-x)
    r = np.hypot(x+.32,z+1.38)
    s.petals(xyz(x,y,z),np.where(c<.29,6.,7.),(.035+.078*e)*S(.18,.46,r),
             2671,bright=.16+.11*f,rpy=(tau*f,1.39+.22*X,tau*d),metal=0,close=True)
    a,b,c,d,f = seeds(535,2681)[0][:5]
    z = -4.7+11.7*a
    x = .99*np.sin(z*1.16+.31)+.86*(b-.5)+.14*np.sin(3*z)
    p = xyz(x,FLOOR+.052+.022*c,z)
    g = s.petals(p,7.,(.025+.059*d)*S(.32,.62,np.hypot(x+.32,z+1.38)),2681,
                 bright=.24+.14*c,rpy=(tau*f,1.45+.16*d,tau*a),metal=0,close=True)
    g[:,10] = .35
    # Snapped strings: one still coiled, another leading to the grave.
    q = np.linspace(0,1,122)
    a = q*13.6
    coil = xyz(-.64+.32*np.cos(a)+.44*q,FLOOR+.09+.036*np.sin(2*a),2.83+.58*np.sin(a)-.82*q)
    strand = xyz(.72*np.sin(5*q)-.62,FLOOR+.061+.21*np.sin(2*pi*q)**6,4.7-5.56*q)
    for line in (coil,strand):
        # Capillary highlights run down the metal.
        tangent = np.gradient(line,axis=0)
        z = np.linalg.norm(tangent,axis=1)
        g = flora.lay(s,line,np.tile(UP,(len(q),1)),tangent,3.,z,2673,.30)
        g[:,10] = [flora.code_(.0035/w,.003/w) for w in z]
        s.trails.append((line,0,.008,.26))
    # Cold facets wedged on either side of the dolly path.
    for x,z,h,w in ((.32,4.25,.62,.24),(-.95,2.52,.31,.16),(.18,.94,.32,.16),
                    (-.91,-.14,.18,.095),(.61,-1.87,.42,.17)):
        p = V(x,FLOOR+.01,z)
        B = V(.2*h,h,-.1)
        T = V(.94*w,.0,.36*w)
        q = np.array([p-T,p+B,p+.71*T+.18*B,p+T])
        s.trails.append((q,0,.012,.57))
        # Narrow overlapping slivers give the broken pane a solid silhouette.
        v = np.linspace(-.97,.97,26)
        top = 1.-abs(v)**1.25
        g = flora.lay(s,p+v[:,None]*T+.5*top[:,None]*B,
                      np.tile(norm(np.cross(T,B)),(len(v),1)),np.tile(B,(len(v),1)),
                      3.,.52*top*h,2684,.24)
        g[:,10] = [flora.code_(.096*w/(h*f),.25) for f in top]
    # A puff of silt slips over the guard instead of dissolving it.
    age = t-81.44
    if age>0:
        a,b,c,d = seeds(164,2676)[0][:4]
        l = S(0,1.6,age-.27*c)
        r = (.065+.36*b)*np.sqrt(l)
        p = V(-.32,FLOOR,-1.38)+xyz(r*np.cos(tau*a),(.05+.15*d)*l,r*np.sin(tau*a))
        s.fog.append(np.column_stack((p,.024+.076*l,0*a,.13*l*S(2.18,.74,age))))
        s.petals(p,6.,.006*l*S(2.15,.64,age),2676,bright=.21,close=True)


def deep(t):
    s = verse.base(t,1.)
    del s.house
    s.deep()
    s.gilt = 0.
    s.dust = .41
    s.dawn = float(S(81.8,82.95,t))
    s.sun = V(.30,.10,-1.)
    s.key = mix((.48,.78,.91),(1.,.80,.62),s.dawn)
    s.eclipse = .68*(1.-s.dawn)
    s.city = 0.
    s.light = norm(V(-.89,.40,-.22))
    s.ex = .94-.35*S(81.53,82.40,t)+.32*S(82.40,82.95,t)
    lakebed(s,t)
    guard(s,t)
    # Bubbles rise against the falling petal, with a clear central shaft.
    a,b,c,d,e = seeds(306,2692)[0][:5]
    th = tau*b+.15*t
    r = .84+2.4*c
    p = V(-.57,FLOOR,-1.03)+xyz(r*np.cos(th),(.38*t+5.7*a)%5.7,r*np.sin(th))
    s.fog.append(np.column_stack((p,.009+.047*d,.51+.48*c,.11+.17*e)))
    return s


def descend(t):
    s = deep(t)
    u = t-76.54
    p = lip(t)
    h,fov,yaw,shift = track.path(u,[
        (0,.485,56.,0.,0),(.35,.74,52.,.08,.02),(.76,1.47,48.,.36,.09),
        (1.28,2.21,44.,.91,.16),(1.67,2.27,40.,1.36,.10),
        (2.18,1.69,42.,1.92,-.11),(2.65,1.08,49.,2.23,-.075),(2.93,.93,56.,2.32,-.035)])
    side = V(cos(yaw),0,-sin(yaw))
    aim = p+shift*side
    s.look(aim+h*V(.037*sin(yaw),1.,.037*cos(yaw)),aim,fov,.002,.0008)
    s.focus = h
    # Lagging flakes circle the shaft as the remaining red drains away.
    a,b,c,d,f = seeds(166,2693)[0][:5]
    th = tau*a+.52*u
    rad = .51+.37*b+.16*np.cos(3*th)
    q = p+xyz(rad*np.cos(th),-.22-.36*c,rad*np.sin(th))
    wash(s,q,(.018+.029*d)*S(2.85,1.91,u),(tau*b,1.21+.34*d,tau*f+.74*u),
         (u-.08-.95*c)/1.05,2693,.53)
    r = (.31+1.42*S(0.,1.49,u))*(1.-.88*S(1.02,2.98,u))
    for j in range(3):
        halo(s,p-UP*(.092+.027*j),r*(1.-.094*j),(.85-.21*j)*S(3.25,2.09,u),
             .015+.027*r,phase=t+j*1.91)
    return s


def burial(t):
    s = deep(t)
    verse.ride(s,t,
        (79.47,1.37,-5.19,7.72, -.36,-3.28,1.75, 66,.001,.001,2),
        (79.81,.52,-5.37,5.49, -.55,-4.38,2.4, 69,.001,.001,3.5),
        (80.20,-.37,-5.39,2.74, -.24,-5.15,-.27, 61,.002,.001,1.5),
        (80.52,-.22,-5.31,1.26, -.38,-5.20,-1.28, 54,.002,.001,-2),
        (80.94,.28,-5.39,-.14, -.31,-5.35,-1.38, 44,.002,.001,-3),
        (81.33,.28,-5.37,-.98, -.32,-5.51,-1.38, 38,.003,.001,-1),
        (81.64,.13,-5.38,-1.31, -.32,-5.53,-1.38, 43,.003,.001,0),
        (82.02,-.02,-5.41,-1.54, -.32,-5.56,-1.38, 46,.003,.001,1),
        (82.40,-.17,-5.43,-1.55, -.32,-5.59,-1.38, 41,.003,.001,0))
    return s


# Three equally spaced poses on a single eased move. No horizon rotation.
def ease(k):
    k = np.clip(k, 0., 1.)
    return k**3*(10.+k*(6.*k-15.))


def glide(s, start, end, fov, *poses):
    k = ease((s.t-start)/(end-start))
    a, mid, b = np.asarray(poses, float)
    p = mix(a,b,k)+4.*k*(1.-k)*(mid-.5*(a+b))
    s.look(p[:3],p[3:],fov,.001,.0007)
    s.focus = float(np.linalg.norm(s.at-s.eye))


def open_lake(t, dawn=0., rain=0., ruin=False):
    s = verse.base(t,1.)
    if not ruin:del s.house
    s.dawn, s.rain = float(dawn), float(rain)
    s.city = s.eclipse = s.gilt = s.galaxy = s.dust = 0.
    s.moon, s.moonI = .073*(1.-dawn), .94
    s.mood = (.58,.87,1.25,.88)
    s.sky, s.horizon = (.004,.007,.013), (.062,.085,.12)
    s.murk, s.murkC = (10.,52.,.48), (.006,.012,.022)
    s.sun = norm(V(-.31,.115,-1.))
    s.light = norm(V(-.54,.77,.35))
    s.key = mix((.74,.88,1.),(1.,.87,.75),dawn)
    s.ex = .91-.13*dawn
    return s


def bank(s, strength):
    # Mist stays on the far shore, well below the skyline.
    a,b,c,d,e = seeds(94,2801)[0][:5]
    x = 106.*(a-.5)+.42*(s.t-86.)
    p = xyz(x,.12+.57*c,-18.-28.*b)
    s.fog.append(np.column_stack((p,1.1+2.3*d,.12+.23*e,strength*(.035+.103*a))))


def rise(t):
    s = open_lake(t)
    glide(s,82.40,84.39,57.,
          (-.17,-5.19,-1.55, -.17,-2.25,-10.55),
          (-.17,-1.96,-1.55, -.17,-.93,-10.55),
          (-.17, 1.27,-1.55, -.17, .39,-10.55))
    h = s.eye[1]
    if h<0.:
        s.below, s.water, s.dust = 1., 0., .29
        # Side-lit silt streams mark the ascent without filling the lens.
        a,b,c,d,e = seeds(340,2802)[0][:5]
        z = -3.35-9.*b
        x = (1.05+4.8*a)*np.sign(d-.5)+.26*np.sin(z+1.4*t)
        y = -5.55+5.53*((c+.032*t)%1.)
        s.fog.append(np.column_stack((xyz(x,y,z),.012+.043*e,.47+.52*b,
                                      .36*S(-.02,-.45,y)*S(-5.55,-5.,y))))
    else:
        bank(s,S(0.,.55,h))
        s.rain = .067*S(.06,.96,h)
    # One broken reflection, visible from both sides of the surface.
    seam = np.exp(-((h+.05)/.55)**2)
    s.moon += .21*seam
    s.ex += .21*seam
    x = np.linspace(-1.,1.,64)
    for j in range(9):
        d = .68+.24*j+.092*j*j
        y = .018+.009*np.sin(12*x+3*t+j)
        p = xyz(-.17+d*(1.35*x-.16),y,-1.55-d+.084*np.sin(10*x+2*t+j))
        s.trails.append((p,3,d*(.006+.013*seam),(.072+.29*seam)*(.61+.39*cos(2.4*j+t))))
    if h>0.:
        for j in range(6):
            s.ring(-2.6+1.03*j,-4.5-(j*7%5),t-83.64-.101*j,.86)
    return s


# A ring is a strip of narrow tangent facets. One batched mesh for the lake,
# leaving the heavier woven ribbons for the few crests on the downbeat.
def silver(s, x, z, radius, light, segments=28):
    n = len(x)
    if not n:return
    theta = np.arange(segments)*tau/segments
    a = np.tile(theta,n)
    r = np.repeat(radius,segments)
    length = r*(1.24*tan(pi/segments))
    p = xyz(np.repeat(x,segments)+r*np.cos(a),.012,np.repeat(z,segments)+r*np.sin(a))
    # Avoid a separate cached seed table for every possible visible count.
    g = np.zeros((len(a),12),'f4')
    g[:,:3],g[:,3],g[:,5],g[:,6] = p,length,pi/2,-a
    # Stay below 2**23 so GLSL int(-seed.z+.5) preserves kind 61.
    g[:,7],g[:,8],g[:,10] = 2.,.98,flora.code_(.161,1.5)
    s.groups[0].append(g)
    g[:,9] = np.repeat(light,segments)*(.93+.07*np.cos(2.*a))


def circle(s, x, z, r, width, amp, color=3):
    if amp<=.0005 or r<=.005:return
    a = np.linspace(.2,tau*1.23,47)
    s.trails.append((xyz(x+r*np.cos(a),.016,z+r*np.sin(a)),color,width,float(amp)))


def rain(t):
    s = open_lake(t,rain=.14,ruin=True)
    s.murk = (150.,400.,.25)
    s.ex *= 1.75
    s.moonI = 1.25
    glide(s,84.39,87.17,45.,
          (64.,96.,96., 64.,0.,21.),
          (64.,84.,96., 64.,-12.,21.),
          (64.,72.,96., 64.,-24.,21.))
    # Scatter once on the ground. Clip by the actual moving frustum.
    a,b,c,d,e,f,h = seeds(864,2811)[0][:7]
    ix = np.arange(len(a))
    sx = ((ix%36+a)/36.-.5)*2.40
    sy = ((ix//36+b)/24.-.5)*2.52
    slope = tan(pi/8)
    dep = 84.*np.hypot(96.,75.)/(96.-75.*slope*sy)
    x = 64.+dep*slope*sx*16./9.
    z = 96.-dep*(75.+96.*slope*sy)/np.hypot(96.,75.)
    y = s.eye[1]
    depth = (96.*y+75.*(96.-z))/np.hypot(96.,75.)
    nx = (x-64.)*.5625/(slope*depth)
    ny = (96.*(96.-z)-75.*y)/(np.hypot(96.,75.)*slope*depth)
    gap = np.hypot(np.maximum(abs(x)-house.W,0.),np.maximum(abs(z-4.4)-15.2,0.))
    ok = (abs(nx)<1.045)&(abs(ny)<1.075)&(gap>2.0)
    # The gust hits the middle first, then spreads to both sides.
    wave = t-85.323-.33*np.hypot(sx,sy)
    age = ((t-84.39)/(.91+.61*d)+c)%1.
    age = np.where(h<.31, (wave/(1.18+.21*d))%1.,age)
    r = (.062+1.13*age**.80)*(.83+.26*e)
    strength = S(0.,.095,age)*S(1.,.46,age)
    light = 2.1*(.66+.63*f)*strength*(1.+.76*np.exp(-((wave-.20)/.23)**2))
    mask = ok & (strength>.028)
    silver(s,x[mask],z[mask],r[mask],light[mask])
    for j in range(6):
        x0,z0 = 64.+14.*cos(j*2.4),30.+11.*sin(j*2.4)
        u = t-85.323-.041*j
        s.ring(x0,z0,u,1.35)
        circle(s,x0,z0,.09+2.42*u,.091,.46*S(0.,.1,u)*S(1.37,.39,u),0)
    return s


HORIZONTAL = V(.8,0.,.6)
ROOT = V(-1.45,0.,.38)


def pose(t):
    nod = ease((t-92.06)/1.93)
    a = .63-1.11*nod
    head = V(-.18,1.50,.0)+.30*nod*HORIZONTAL-.26*nod*UP
    axis = cos(a)*HORIZONTAL+sin(a)*UP
    stem = (ROOT,head-1.53*HORIZONTAL-.33*UP,head-.76*axis,head)
    return head,axis,stem


def rose(s):
    t = s.t
    head,axis,stem = pose(t)
    flora.stalk(s,stem,.021,1.,66,2821,0.,.79)
    # Identical material coordinates. Hand off each row once, with a
    # continuous hue at the join, so the two skins never fight for depth.
    opts = dict(turn=.24,key=2820,n=410,openness=.97)
    blue = s.rose(head,0.,.94,axis,bright=1.08,**opts)
    red = s.rose(head,1.,.94,axis,bright=1.32,**opts)
    layer = corolla.rows(blue)
    delay = 1.86*layer**1.43+.09*blue[:,8]
    dye = S(87.68+delay,88.22+delay,t)
    # The high petals clear first. The last drain is the lowest guard.
    lip = grasp.surface(blue,np.arange(len(blue)-1),np.zeros(len(blue)-1),1.)
    level = np.r_[lip[:,1]-head[1],.48]
    clear = 90.49+1.36*(.97-level)/1.96+.31*layer
    dye *= 1.-S(clear,clear+.86,t)
    # A trace of cobalt at the heel of the lowest guard.
    dye[-2] *= .84
    blue[:,7] = mix(blue[:,7],red[:,7],dye)
    blue[:,9] = mix(blue[:,9],red[:,9],dye)*(1.+.22*4.*dye*(1.-dye))
    red[:,[7,9]] = blue[:,[7,9]]
    s.groups[0][-2:] = [blue[dye<.5],red[dye>=.5]]
    return blue


def shower(s, strength):
    # Rain is legible on the dark lake even in the reverse angle.
    a,b,c,d,e = seeds(57,2825)[0][:5]
    x,z = 8.*(a-.5),-5.5+8.1*b
    age = (c+(s.t-87.17)/(.84+.67*d))%1.
    k = S(0.,.11,age)*S(1.,.36,age)*strength
    ok = (np.hypot(x-ROOT[0],z-ROOT[2])>.43)&(k>.018)
    silver(s,x[ok],z[ok],(.008+(.16+.17*e)*age)[ok],.51*k[ok],24)
    for j in range(6):s.ring(x[j],z[j],age[j],.70*strength)


def stain(t):
    s = open_lake(t,rain=.165)
    bank(s,.58)
    aim = V(.015,1.54,.16)
    k = ease((t-87.17)/3.03)
    # A shallow arc on the same push; both radius and azimuth are monotone.
    yaw = .54+.157*k
    eye = aim+(5.43-2.19*k)*V(cos(.255)*sin(yaw),sin(.255),cos(.255)*cos(yaw))
    s.look(eye,aim,42.,.002,.001)
    s.focus = np.linalg.norm(eye-aim)-.24
    rose(s)
    shower(s,1.)
    return s


# Each running thread follows the ordered surface to its actual scalloped lip.
DRAINS = ((41,.21),(41,-.48),(39,-.56),(38,.29),(41,.57),(41,-.13))


def runoff(s, g):
    t = s.t
    u = np.linspace(0.,1.,41)
    for j,(row,d) in enumerate(DRAINS):
        age = t-90.38-.146*j
        if not 0.<age<2.01:continue
        tip = .5+.5*(1.-abs(d)**2.9)**(1./2.9)
        v = .49+(tip-.49)*u
        idx = np.full(len(v),row)
        p = grasp.surface(g,idx,d+.058*(1.-u)*np.sin(4.*u+j),v)
        p += .003*flora.unit(p-g[0,:3])
        end = p[-1]
        # The wind carries a little dye outward before gravity takes over.
        out = norm((end-g[0,:3])*V(1.,0.,1.))
        run = end+(.08+.037*j)*u[:,None]*out
        run[:,1] = mix(end[1],.018,u*u)
        line = np.vstack((p,run[1:]))
        time = np.r_[.35*u,.35+.447*u[1:]]
        # Clip the moving head and tail, including both fractional endpoints.
        lo = max(0.,age-1.17)
        hi = min(.797,age)
        if hi<=lo:continue
        q = np.linspace(lo,hi,57)
        wet = np.stack([np.interp(q,time,col) for col in line.T],1)
        w = (.012+.005*cos(1.67*j))*(.8+.2*sin(7.*age+j))
        s.trails.append((wet,1,w,.86*S(0.,.16,age)*S(1.967,1.79,age)))
        # Silver moves down the same crease, just behind the pigment.
        s.trails.append((wet[:21],3,.005,.33*S(.19,.37,age)*S(1.32,.75,age)))
        k = age-.797
        circle(s,run[-1,0],run[-1,2],.008+.55*k,.016,.57*S(0.,.1,k)*S(1.10,.29,k),1)


def red_pool(s):
    age = s.t-91.177
    if age<=0.:return
    # Haze sprites are blue only. Soft, overlapping red silk is confined
    # to the lake, so the expanding stain flattens with the perspective.
    a = np.linspace(0.,1.,85)
    for i in range(11):
        v = age-.052*i
        if v<=0.:continue
        theta = i*2.40+a*(1.98+.23*(i%4))+.16*v
        r = (.13+.79*v**.91)*(.78+.21*sin(i*1.92)+.14*a)
        r += .046*np.sin(5.*theta+.47*v)+.027*np.sin(9.*theta-.68*v)
        amp = S(0.,.43,v)*S(3.48,1.27,v)
        p = xyz(.16+r*np.cos(theta),.026+.012*np.sin(theta*5),.47+r*np.sin(theta))
        s.trails.append((p,1,.071+.093*v,.087*amp))
        if i%3==0:s.trails.append((p,1,.012,.22*amp))


def decision(t):
    dawn = .60*ease((t-90.20)/3.90)
    s = open_lake(t,dawn,.19-.124*S(92.03,94.10,t))
    glide(s,90.20,94.10,36.,
          (-1.22,2.18,5.33, .04,1.065,.09),
          (-1.21,2.17,5.28, .04,1.065,.09),
          (-1.20,2.16,5.23, .04,1.065,.09))
    s.sun = norm(V(.49,.135,-1.))
    bank(s,.49)
    g = rose(s)
    runoff(s,g)
    red_pool(s)
    shower(s,1.-.72*S(92.03,94.10,t))
    return s


def unbind(s,age):
    # Fixed material samples, including the curved stem. No random reseeding
    # when a whorl leaves the flower or the wind separates the two banks.
    g = rose(s)
    stem,blue = s.groups[0][:2]
    count = len(g)-1
    n = count*64
    (a,b,c,d,e,f,h,j,i,k),_ = seeds(n,2840)
    idx = np.arange(n)%count
    lateral = (a-.5)*1.93
    upper = .5+.5*(1.-abs(lateral)**2.9)**(1./2.9)
    height = 1.-upper+(2.*upper-1.)*np.sqrt(b)
    start = grasp.surface(g,idx,lateral,height)
    # Peel the outer lips first. The receding edge feeds the wake.
    lag = .045+.38*(1.-idx/(count-1))+.083*c
    peel = .045+.38*(1.-corolla.rows(blue))
    blue[:,3] *= 1.-S(peel+.045,peel+.26,age)
    # Stagger the stem slots so all 42 petals contribute to the stream.
    jstem = np.arange(0,n,21)+np.arange(n//21)%21
    link = (np.arange(len(jstem))+.5)/len(jstem)
    start[jstem] = flora.frame(pose(94.10)[2],link)[0]
    lag[jstem] = .22+.30*(1.-link)
    loose = S(lag,lag+.19,age)
    stem[:,3] *= 1.-S(.27+.30*(1.-np.arange(len(stem))/len(stem)),
                       .46+.30*(1.-np.arange(len(stem))/len(stem)),age)
    if age>.77:s.groups[0].clear()
    # The petals leave in every direction and thin out in the air. No stream, no body.
    travel = np.maximum(0.,age-.62-.95*lag-.45*f)
    (X,Y,Z,_) = seeds(n,2843)[1]
    wind = flora.unit(start-g[0,:3])
    wind[jstem] = UP
    go = 1.-np.exp(-1.1*travel)
    p = start+wind*(.18*loose+(.9+1.7*e)*go)[:,None]
    p += np.stack([1.5*X*go+.22*np.sin(2.1*travel+tau*a),(.35+.55*b)*travel-.16*travel**2*(.4+j)+.35*Y*go,-(.9+1.6*d)*travel+.8*Z*go],1)
    p[:,1] = np.maximum(.145,p[:,1])
    theta = tau*i+1.9*travel
    gather = go
    # Keep even the broadest fringe above the water, outside the lens.
    radius = (.021+.031*d)*loose*(1.+.78*gather)*(1.-S(.75,2.0,travel+.5*k))
    # Swarm.load compacts zero rows. Keep its IDs stable during release.
    radius = np.clip(radius,.000011,(p[:,1]-.105)*.72)
    R = flood.rows(p,0.,radius,2841,.80+.36*k,
                   (theta,.64*np.sin(theta+.7),tau*a+.79*travel))
    R = flood.form(R,s.light,.44,1.30)
    flood.cloud(s,R,kids=11,size=.017+.009*S(.45,1.54,age),spread=.95,
                thick=.48,flutter=.008,lie=.52,full=.031,near=2.9,volume=.32)
    # One in a while folds in the middle, finds that it has wings, and goes.
    m = 130
    (a,b,c,d,e,f,h,j,i,k),(X,Y,Z,_) = seeds(m,2847)
    A = start[(np.arange(m)*n)//m]
    w = np.maximum(0.,age-.52-1.05*c)
    far = 1.-np.exp(-.75*w)
    P = A+np.stack([5.6*X*far+.45*np.sin(1.5*w+tau*f),(.10+.82*e)*w+.28*np.sin(2.3*w+tau*j),-(3.0+2.6*d)*w+1.1*Z*far],1)
    F = np.stack([.9*X*np.exp(-.75*w)+.35*np.cos(1.5*w+tau*f),.35+.25*np.cos(2.3*w+tau*j),-1.+0.*w],1)
    q = w>0
    if q.any():
        import butterfly
        butterfly.turn_into(s,A[q],P[q],F[q],((.105+.075*b)*S(1.1,2.4,np.linalg.norm(P-s.eye,axis=1)))[q],2849,np.clip(w[q]/.55,.02,1.),bright=2.1)


def flight(t):
    age = t-94.10
    night = ease(age/2.34)
    s = open_lake(t,.60*(1.-night),.066*(1.-S(0.,.95,age)))
    s.sun = norm(V(.49,.135,-1.))
    s.mood = (*mix((.58,.87,1.25),flood.TEAL,night),.85)
    s.murk = (8.,29.,.55)
    # Start with a small creep; accelerate only once the loose stem clears.
    run = .26*ease(age/2.931)+7.50*ease((age-.72)/2.211)
    eye = V(.05,1.15,5.22-run)
    s.look(eye,eye+V(0.,-.44,-6.8),40.,.001,.0006)
    s.focus = 4.7+4.9*night
    bank(s,.53*(1.-night))
    red_pool(s)
    unbind(s,age)
    # The leading petals pull one hairline of gold taut across their path.
    k = ease((age-1.68)/1.12)
    if k>0.:
        x = np.linspace(-19.,19.,89)*k
        y = .96+.024*np.cos(.72*x)*sin(9.*age)*(1.-k)
        s.trails.append((xyz(x,y,-22.),2,.021,.87*k))
    return s


_SHOTS = (memory,descend,burial,rise,rain,stain,decision,flight)


def scene(t):
    i = max(0,min(len(_SHOTS)-1,bisect_right(CUTS,t)-1))
    s = _SHOTS[i](t)
    # Keep the light grazing the velvet even on the reverse side of the orbit.
    axis = norm(s.at-s.eye)
    light = norm(s.light)
    dot = float(light@axis)
    if abs(dot)>.46:
        rim = norm(light-dot*axis)
        s.light = rim*np.sqrt(1.-.46**2)+axis*np.copysign(.46,dot)
    return s
