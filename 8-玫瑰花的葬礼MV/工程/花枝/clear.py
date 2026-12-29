"""149.72–189.76. The rain, a second look at the opening, and a wing on water."""
from wind import Shot, V, S, mix, curve, seeds, np, pi, tau, sin, cos
from functools import lru_cache
from track import path
from verse import ride
from residue import night
import flora, hands, shards, bed, butterfly

CUTS = [149.72,152.645,155.57,158.50,161.425,164.352,167.28,170.206,
        173.13,176.06,178.99,181.915,184.84,189.76]
RED = V(0,-9.,0)
UP = V(0,1,0)
IMPACT = 155.49
DAWN_OUT = 0.
@lru_cache(None)
def _incoming():
    import wedding
    return wedding.scene(CUTS[0]-.002).groups[0][0].copy()


bed.table()


def _air(t):
    s = night(Shot(t),.88)
    s.sun = V(-.19,.31,-1.)
    s.light = V(-.36,.82,.40)
    s.gilt = 0.
    s.eclipse = .48
    s.city = .74
    s.key = (.68,.88,1.)
    s.silk = []
    s.fog = []
    return s


def _relative(s, p, t, *keys):
    ride(s,t,*keys)
    s.eye += p
    s.at += p


def _windfall(t):
    u = t-149.72
    dt = IMPACT-t
    return V(-.30*sin(1.32*dt),dt*(.56+.315*(u+5.77)),
             .17*sin(.96*dt)-1.765*S(0.,5.77,dt))


def _wash(s,u,bead):
    # Start with every petal of the incoming braid in its last world position.
    g = _incoming().copy()
    n = len(g)
    (a,b,c,d,e,f,h,j,l,m),(X,Y,Z,_) = seeds(n,6341)
    free = S(0.,2.55,u-.62*b)
    radius = 1.+free*(.07*u+.16*d)
    x,y,z = g[:,:3].T.astype(float)
    y -= 15.
    ang = -.48*u/(1.+.52*u)
    wobble = .51*free*np.sin(1.72*u+tau*f)
    g[:,0] = radius*(cos(ang)*x-sin(ang)*y)+free*(.72*X+wobble)
    height = 15.+sin(ang)*x+cos(ang)*y-(.56+.315*u)*u
    height += free*(.46*Y+.19*u*u*(.5-c)+.67*u*(.5-d))
    g[:,1] = np.maximum(.024+.02*h,height)
    g[:,2] = z+free*(.78*Z+.31*u+wobble)
    land = S(.54,.035,height)
    g[:,4] += u*(.33+.39*b)
    g[:,5] = mix(g[:,5]+free*np.sin(1.36*u+tau*j),1.48,land)
    g[:,6] += u*(.48+.37*e)
    g[:,3] *= S(1.20,1.59,np.linalg.norm(g[:,:3]-s.eye,axis=1))
    g[:,9] = mix(g[:,9],.65+.22*m,free)
    s.groups[0].append(g)
    # A thin stain runs off the blue carrier. Crossfade by area, never through
    # the unrelated material numbers between rose and faded rose.
    ix = np.arange(0,n,23)
    coat = g[ix].copy()
    age = u+.74*(a[ix]-.5)
    coat[:,3] *= 1.06*S(.42,1.18,age)*S(5.46,3.11,age)
    coat[:,7] = np.where(age<2.74,1.,7.)
    coat[:,9] = .73+.07*c[ix]
    coat[:,1] -= .34*S(1.79,4.12,age)
    coat[:,1] = np.maximum(.025,coat[:,1])
    coat[:,3] *= .18+.82*S(0.,.38,np.abs(age-2.74))
    s.groups[0].append(coat)
    a = 1.12*u
    pos = bead+V(.17*cos(a),.09*sin(a*1.62),.173*sin(a))
    pos[1] = max(.024,pos[1])
    angles = (a+.76,.38*sin(a),.6*u)
    s.hero(pos,7.,.077,angles,.64,5015,metal=0.)
    s.hero(pos+V(0,.002,-.006),1.,.081*S(3.87,1.32,u),angles,.79,5015,metal=0.)


def rain(t):
    s = _air(t)
    u = t-149.72
    bead = _windfall(t)
    w = S(.0,2.86,u)
    s.rain = .52+.25*w-.42*S(4.3,5.8,u)
    s.dust = .12*w
    s.galaxy = .19+.65*w
    s.city = .42*w
    s.eclipse = .41*w
    s.chill = 1.
    s.cold = .69+.19*w
    s.power = 1.+.04*w
    s.velvet = .83+.084*w
    s.sun = mix(V(-.02,.36,-1.),s.sun,w)
    s.sky = mix((.0014,.0035,.009),s.sky,w)
    s.horizon = mix((.003,.008,.018),s.horizon,w)
    s.light = mix(V(.13,.86,.54),s.light,w)
    s.key = mix((.62,.82,1.),s.key,w)
    s.ex = .915-.055*w
    if t<CUTS[1]:
        # Inside the knot, bank around the fraying lower loop, then overtake it.
        s.water = 0.
        _relative(s,bead,u,
            (0.,.05,.16,5.9, .0,.1,-2.6,68.,.001,.001,0.),
            (.38,-.52,.26,2.45, .0,.04,-1.,60.,.001,.001,-2.),
            (.74,-.84,.16,1.38, .06,.08,-.2,47.,.002,.001,-3.5),
            (1.14,-1.01,-.38,.91, .11,.05,-.06,41.,.003,.002,-2.),
            (1.57,-.86,-.66,.33, .07,.035,.02,38.,.004,.002,0.),
            (2.18,-.52,-.35,-.25, .02,.01,.02,31.,.004,.001,2.),
            (2.60,-.225,-.079,-.224, 0.,0.,0.,29.,.004,.001,1.),
            (2.925,-.045,-.01,-.070, 0.,0.,0.,31.,.002,.0003,0.))
        s.eye = 2*bead-s.eye+2*(s.eye[1]-bead[1])*UP
        s.at = 2*bead-s.at+2*(s.at[1]-bead[1])*UP
    else:
        # The same bead opens onto a plunging, nearly vertical view of the lake.
        _relative(s,bead,u,
            (2.925,.28,5.32,1.28, 0.,-.47,0.,63.,.001,.001,0.),
            (3.33,.37,4.24,1.08, .0,-.23,0.,60.,.001,.001,1.5),
            (3.94,.97,2.39,1.07, -.14,-.14,.0,53.,.001,.001,3.),
            (4.39,1.27,.65,1.46, -.08,.03,-.1,49.,.002,.001,2.),
            (4.81,.67,-.10,1.28, -.03,.025,-.1,42.,.003,.001,.5),
            (5.25,.21,-.21,.92, .02,0.,-.08,37.,.003,.001,0.),
            (5.57,.04,-.18,.57, 0.,0.,-.03,39.,.002,.001,-1.),
            (5.75,-.045,.013,.35, 0.,0.,0.,49.,.002,.0006,-.5),
            (5.85,-.035,.389,.135, 0.,.33,0.,60.,.001,.0002,0.))
    _wash(s,u,bead)
    if t<IMPACT:
        s.drop = (bead,.043,1.23-.21*S(3.,5.65,u))
        s.dropglow = .72*S(4.33,.94,u)
    for j in range(5):
        s.ring(.45*cos(2.4*j),.45*sin(2.4*j),t-154.52-.19*j,.44)
    if t>IMPACT-.18:
        age = t-IMPACT
        s.sprays = [(V(0,0,0),.14,1.24,age,57.),
                    (V(.028,0,-.033),.061,.88,age-.031,58.)]
        s.ring(0,0,age,1.4)
    return s


@lru_cache(None)
def _silt():
    # Let the deep-water shader show through between pockets of sediment.
    s = Shot(0.)
    for count,lo,hi,size,key in ((57,.15,3.6,.082,5031),(29,.16,2.6,.068,5034)):
        (a,b,c,d,e,f,g,h,*_),_ = seeds(count,key)
        r = lo+(hi-lo)*a**.72
        x,z = r*np.cos(tau*b),r*np.sin(tau*b)
        old = key==5034
        y = -9.063+.014*np.sin(x*5+z*3)+.009*f
        g = s.petals(np.stack([x,y,z],1),7. if old else 6.,
                     size*(.56+.62*d),key,spread=.10,bright=.20+.10*e,
                     rpy=(tau*c,1.53-(.62 if old else .17)*f,tau*h),metal=0.,close=True)
        g[:,10] = (.65 if old else .14)+.21*e
    for i,pts in enumerate((((-2.,-9.05,-.9),(-1.4,-8.91,-.4),(-.42,-9.02,-.27),(.45,-9.05,-.49)),
                            ((-.91,-8.99,-.37),(-.73,-8.84,-.33),(-.77,-8.77,-.21),(-.63,-8.76,-.11)))):
        flora.stalk(s,pts,(.023,.011)[i],1.,(72,26)[i],5050+i,4.,.32)
    # A broken violin string springs off the mud at its two ends.
    for j,h in enumerate((-1,1)):
        p = curve(np.linspace(0,1,49),V(.32+h*.087,-8.99,-.18+h*.12),
                  V(.48+.15*h,-9.13,-.25+h*.32),V(.87,-9.03,.23*h),
                  V(1.75,-9.08,.86*h))
        g = flora.lay(s,(p[1:]+p[:-1])*.5,UP[None,:],np.diff(p,axis=0),2.,
                      .63*np.linalg.norm(np.diff(p,axis=0),axis=1),5060+j,.20)
        g[:,10] = flora.code_(.057,.65)
    return s.batches()[0]


def _surface_hands(s,t):
    # The absent finger petals have the same identities on both sides of the lake.
    for h in (-1,1):
        a = (t-164.35)*1.04+.38*h
        spread = .81+.53*cos(a)+.12*h*sin(a)
        pos = V(h*spread,.24+.095*cos(2*a),.58*sin(a)+.12*h)
        F = V(-h,.025+.18*sin(a),-.42+.38*cos(a))
        start,base = _hand(s,t,h,pos,F,V(.06,-1.,.18*h),2.76,.11+.13*(1.+sin(a)),1.08)
        for g in s.groups[0][start:]:
            g[:,9] *= .25+.31*S(.09,.31,np.abs(g[:,2]-pos[2]))
        for limb in s.silk[base:]:
            limb[4][:] *= .47
        # Ripples interrupt the silhouette in the bright surface window.
        for j in range(2):
            v = np.linspace(.35,5.9,84)
            r = .65+.31*j+.14*sin(2*a+j)
            q = np.stack([pos[0]+r*np.cos(v),-.038+.024*np.sin(v*7.+3*a),
                          pos[2]+r*np.sin(v)],1)
            s.trails.append((q,0,.014-.005*j,.14+.04*sin(a)))
    # A bud in the returning memory crosses the surface window into the palms.
    if t>=164.35:
        k = S(164.35,167.28,t)
        pos = V(3.18*(1.-k),.72-.29*k,.09+.34*sin(pi*k))
        s.rose(pos,1,.305,V(-.18,.38,.91),turn=.19*t,openness=.015,
               key=81,n=340,bright=.67)


def _bed(s,t):
    s.groups[0].append(_silt().copy())
    s.hero(RED,1.,.078,(.22,1.19,.41),.78+.05*cos(4.29*(t-161.43)),1304,
           cupping=1.12,metal=0.)
    (p,q,r,d,*_),_ = seeds(72,5066)
    rad = .17+4.2*p**1.55
    s.fog.append(np.column_stack((rad*np.cos(tau*q),-9.12+.02*r,rad*np.sin(tau*q),
                                  .18+.23*d+.23*rad,.006*r,.13+.18*d)))
    # Bottom light catches suspended silt on the opposite diagonal to the dive.
    (a,b,c,d,e,*_),(X,Y,Z,_) = seeds(300,5068)
    y = -9.+8.91*a
    P = np.stack([.86-.32*(9+y)+.52*X,y,-.69+.64*Z],1)
    s.fog.append(np.column_stack((P,.13+.35*b,.11+.36*c,.013+.028*d)))
    rise = S(160.08,161.33,t)
    radius = .09+.36*rise
    q = tau*b+.48*t
    P = RED+np.stack([radius*np.cos(q)*c,-.064+rise*d*.31+.022*Y,
                      radius*np.sin(q)*c],1)
    s.fog.append(np.column_stack((P,.003+.009*e,.19+.23*b,.26*rise*c)))


def _water(t):
    s = _air(t)
    s.deep()
    s.sun = V(-.24,.32,-1.)
    s.light = V(-.64,.54,-.76)
    s.dust = .26
    s.ex = .83
    s.chill = .87
    s.city = 0.
    s.eclipse = .49
    s.key = (.49,.68,.83)
    _bed(s,t)
    _surface_hands(s,t)
    return s


def dive(t):
    s = _water(t)
    u = t-155.57
    y = path(u,[(0.,-.204),(.37,-1.53),(.96,-3.46),(1.47,-4.81),
                (2.22,-6.09),(2.93,-7.28),(3.62,-8.24),(4.39,-8.90),
                (4.71,-8.99),(5.86,-9.026)])[0]
    bead = V(.077*sin(1.4*u),y,.023+.068*sin(1.03*u))
    r = .045*S(4.87,4.30,u)
    if r>0.:
        s.drop = (bead,r,1.+.21*np.exp(-u)*cos(7*u))
        s.dropglow = .87*S(.88,3.91,u)
    # One continuous camera spline across the two bars. Flatten out at the bottom.
    _relative(s,bead,u,
        (0.,-.018,.183,.089, 0.,0.,0.,56.,.001,.0006,0.),
        (.37,-.21,.61,.38, 0.,-.09,-.02,59.,.002,.001,-1.),
        (.99,-.36,1.23,.36, .06,-.21,.0,63.,.001,.001,-3.),
        (1.46,-.15,1.34,.18, .02,-.28,0.,65.,.001,.001,-2.),
        (2.21,.136,1.03,.19, -.04,-.16,-.06,53.,.002,.001,.5),
        (2.93,.38,.62,.34, -.065,-.07,-.04,42.,.002,.001,2.5),
        (3.66,.55,.30,.58, -.03,-.072,-.04,38.,.003,.001,2.),
        (4.05,.42,.165,.69, .0,-.08,-.035,36.,.003,.001,.5),
        (4.39,.16,.127,.61, .014,-.049,-.015,34.,.003,.001,0.),
        (4.82,-.095,.114,.44, -.02,-.006,.034,32.,.003,.001,-.5),
        (5.27,-.184,.139,.316, -.05,.015,.045,33.,.003,.001,0.),
        (5.63,-.191,.147,.299, -.074,.024,.012,34.,.003,.001,0.),
        (5.86,-.19,.15,.296, -.072,.026,-.009,34.,.003,.001,0.))
    # Entrained bubbles slow down, turn and rise past the falling drop.
    (a,b,c,d,e,*_),_ = seeds(182,5071)
    age = u-3.29*a
    rad = .078+.39*b+.09*age
    th = tau*c+age*.55
    depth = -.18-10.17*a+3.43*a*a
    P = np.stack([rad*np.cos(th),depth-.76*age+.37*age**2,rad*np.sin(th)],1)
    k = S(0.,.25,age)*S(.0,-.15,P[:,1])*S(.25,.69,np.linalg.norm(P-s.eye,axis=1))
    s.fog.append(np.column_stack((P,.009+.019*e,.39+.49*d,.46*k)))
    shards.buried(s)
    return s


def _ease(a,b,t):
    # Quintic time. Both derivatives vanish at the ends of each camera arc.
    u = np.clip((t-a)/(b-a),0.,1.)
    return u*u*u*(10.+u*(-15.+6.*u))


def _arc(s,shot,centre,keys,fov):
    # Three equally spaced controls in cylindrical coordinates. Angles are
    # unwrapped. Eye and target share the lift, so there is no corrective pan.
    k = _ease(CUTS[shot],CUTS[shot+1],s.t)
    yaw,rise,reach,height = curve(k,*keys)
    a = np.radians(yaw)
    eye = centre+V(reach*sin(a),rise,reach*cos(a))
    aim = centre+height*UP
    s.look(eye,aim,fov,.0012,.0007,0.)
    s.focus = np.linalg.norm(eye-aim)


def _deep_red(t):
    # Keep the original sinking shot. The petal drifts sideways
    # on the way down, then rides the current to the underside of the lake.
    u = t-158.50
    sink = _ease(158.50,161.425,t)
    lift = _ease(164.91,167.28,t)
    p = mix(V(.077*sin(1.4*2.93),-7.28,.023+.068*sin(1.03*2.93)),
            V(.06,-8.44,.05),sink)
    p += V(.115,0.,-.078)*sin(tau*sink)+UP*(8.26*lift)
    return p


def _depth(t):
    s = _air(t)
    s.deep()
    s.sun = V(-.24,.32,-1.)
    s.key = (.49,.68,.83)
    s.chill,s.eclipse,s.city = .87,.49 if t<161.425 else 0.,0.
    s.dust = .26-.15*_ease(158.5,161.425,t)
    s.ex = .83/(1.25+.35*S(161.,161.6,t))
    p = _deep_red(t)
    if t<161.425:
        # Keep the tilt and the dolly of the previous cut of this shot.
        origin = _deep_red(158.50)+V(-.065,-.07,-.04)
        _arc(s,3,origin,((49.50490686,.69,.585170915,0.),(59.,.735,.64,-.55),
                         (68.,.79,.70,-1.09)),42.)
        s.focus = np.linalg.norm(s.eye-p)
    elif t<164.352:
        # Leave enough black water all round the refracted sky window.
        _arc(s,4,V(.06,-8.34,.05),((-48.,0.,.51,6.1),(-42.,.08,.51,6.18),
                                    (-36.,.16,.51,6.26)),112.)
    else:
        _arc(s,5,p,((-36.,-.18,2.48,.30),(-27.,-.04,2.48,-.22),
                    (-18.,.05,2.48,-.33)),43.)
    u = t-158.5
    face = _ease(158.5,161.425,t)
    curl = _ease(166.42,167.28,t)
    angles = (.78-.97*face+.21*sin(2.35*u),1.04-.69*face+.24*sin(3.*u),
              .35+.63*sin(1.58*u)+.56*curl)
    # At the cut the single petal curls along the projected axis of the bud.
    petal = p.copy()
    if curl>0.:
        axis = _branch(167.28)[1]
        petal += .098*curl*axis
        normal = flora.unit(V(.67,.22,.69))[0]
        pose = [x[0] for x in flora.face(normal[None],axis[None])]
        angles = mix(angles,pose,curl)
    s.hero(petal,1.,.107+.018*face-.023*curl,
           angles,1.67+.16*cos(4.29*u),1304,
           cupping=1.02+.55*curl,metal=0.)
    if t>=161.425:
        _dream(s,p)
    return s


def _guard(row,opened=1.):
    # The centre of a guard's lip, corollaPt(0,1) in petal.vert.
    th,ph,turn = map(float,row[4:7])
    code = int(-row[10]+.5)
    q = (code & 63)/(((code>>6) & 63)-1.)
    phase = tau*float(row[8])
    rho = (.965+.07*row[8])*(1.045+.012*sin(phase)-.007*sin(1.7*phase))
    K = .90+1.45*opened
    phi = .07+(.18+.65*opened)*np.expm1(K*q)/np.expm1(K)
    psi = phi+opened*(sin(phi)*.86*q*q*S(.70,1.08,rho)+.17*q**1.5)+.018*q*sin(phase)
    normal = V(sin(th)*cos(ph),sin(ph),cos(th)*cos(ph))
    x = V(cos(th),0.,-sin(th))
    radial = cos(turn)*x+sin(turn)*np.cross(normal,x)
    return float(row[3]*rho)*(sin(psi)*radial+cos(psi)*normal)


def _hand(s,t,h,O,F,B,scale,curl,bright):
    F = flora.unit(F)[0]
    B = flora.unit(B-(F@B)*F)[0]
    U = h*np.cross(F,B)
    key = 5600+100*h
    start = len(s.groups[0])
    base = len(s.silk)
    flex = [(curl+.037*sin(t*1.2+j*.72),.13+curl*.69,.085+.37*curl)
            for j in range(4)]
    hands.hand(s,O,U,F,B,scale,flex,
               [(-.082,-.086,-.033),(-.119,-.012,-.063),(-.124,.058,-.090)],
               spread=1.19,key=key,bright=bright,t=t,wind=-.76*F-B*.14)
    # Remove alternate pieces of the fingertips, including their luminous backing.
    for j,g in enumerate(s.groups[0][start:]):
        if j<5:
            g[(np.arange(len(g))+j)%2==0,3] *= .055
            v = np.linspace(0,1,len(s.silk[base+j][3]))
            s.silk[base+j][3][:] *= 1.-.71*S(.32,.89,v)
        g[:,9] *= bright/1.24
        if bright<1.:g[:,3] *= .77
    if bright<1.:
        for limb in s.silk[base:]:limb[3][:] *= .55
    return start,base


def _current(u,h,v):
    # Coordinates imported by letgo. No wake geometry is drawn here.
    a = .72*u+4.7*v+.35*np.sin(3.7*v-u)
    r = .14+.34*v+.31*np.sin(.83*u-1.5*v)**2
    x = -1.02+.97*S(1.15,4.93,u)+h*r*np.cos(a)
    y = 16.97-.49*u-.569*u*u+(1.16+.75*u)*v
    z = .41-.42*S(.89,4.74,u)+h*r*np.sin(a)
    return np.stack([x,y,z],-1)


class _Reflections(list):
    """Only reflection layers are admitted here, even with the old tide cue."""
    def append(self, layer):
        if layer.get('under'):
            super().append(layer)


class _LakeShot(Shot):
    # The old CAM and cam.npz carry the glass sequence. Keep the local camera
    # used to project the water contact, without modifying either global table.
    _view = frozenset(('eye','at','focus','roll','fov','dof','lens'))
    framed = False

    def __setattr__(self, name, value):
        if self.framed and name in self._view:
            return
        super().__setattr__(name,value)


ROOT = V(1.56,0.,12.)
STRIKE = 187.768
POND = V(-.87,0.,5.85)
RIM = (39,38,37,36,35,34,33,32)
LAND = np.array([175.13,175.67,176.06,176.52,176.91,177.31,177.68,178.12])


def _branch(t):
    # Constant-length segments. A little more curvature for each new arrival.
    load = np.mean(_ease(LAND-.18,LAND+.68,t))
    load *= 1.-.24*_ease(179.18,181.65,t)
    angles = V(.14,-.12,-.13)+load*V(.18,.82,1.39)
    ds = np.stack([-np.sin(angles),np.cos(angles),.094+.18*load*np.sin(angles)],1)
    pts = np.vstack([ROOT, ROOT+np.cumsum(flora.unit(ds)*.588,axis=0)])
    axis = flora.unit(V(-.18-.52*load,.62-.55*load,.93))[0]
    return pts,axis


def _glide(s,a,b,eyes,targets,fov):
    k = _ease(a,b,s.t)
    s.look(curve(k,*eyes),curve(k,*targets),fov,.0015,.0008,0.)
    s.focus = np.linalg.norm(s.eye-s.at)


def _view(s):
    t = s.t
    if t<170.206:
        # The stem is on the right. The nave runs down the other two thirds.
        _glide(s,167.28,170.206,((-.85,2.22,18.45),(-.43,2.94,18.72),
                                (.02,3.66,18.99)),((-.11,.05,12.),(-.17,-.12,12.)),46.)
    elif t<173.13:
        _glide(s,170.206,173.13,((2.80,5.62,21.85),(1.46,5.62,21.85),
                                (.12,5.62,21.85)),((-.63,-.64,11.7),(-.79,-.64,11.7)),41.)
    elif t<176.06:
        _glide(s,173.13,176.06,((-.82,1.06,18.25),(-.55,1.17,17.05),
                               (-.28,1.28,15.85)),((.29,1.62,12.),(.67,1.61,12.)),40.)
    elif t<178.99:
        _glide(s,176.06,178.99,((-.39,2.72,14.59),(-.76,2.37,14.38),
                               (-1.08,2.02,14.18)),((1.65,1.57,12.26),(1.14,1.15,12.51)),34.)
    elif t<181.915:
        _glide(s,178.99,181.915,((-1.56,1.75,16.24),(-1.47,1.29,16.17),
                                (-1.38,.83,16.10)),((1.45,1.01,12.19),(1.2,.44,12.)),37.)
    else:
        _glide(s,181.915,184.84,((-.64,.56,14.91),(-.08,.46,14.86),
                                (.48,.36,14.81)),((.34,.11,12.15),(.63,.09,12.15)),30.)


def _garden(s):
    # Use the reflected frustum and keep the travelling front. The default
    # grow(s,0) would reset the six lamps and every rose to full at once.
    t = s.t
    dark = _ease(STRIKE+.07,189.34,t)
    s.solid = True  # we have populated under ourselves, skip dress's bed.grow
    s.mirage = 1.-dark
    s.under = []
    if dark>=1.:
        return  # no house attribute: never draw an upright house at mirage=0
    s.core = (0.,5.35,17.)
    s.moonI = .48*(1.-dark)
    s.house = 26.*_ease(167.28,173.13,t)*(1.-_ease(STRIKE,188.97,t))
    dist = np.linalg.norm((bed.plants()[:,:3]-s.core)*[1.,.9,.8],axis=1)
    life = S(0.,2.6,s.house-dist)
    q = Shot(t)
    flip = V(1,-1,1)
    q.look(s.eye*flip,s.at*flip,s.fov+14.)
    bed._grow(q,life)
    for g in q.groups[0]:
        if len(g):g[:,9] *= (1.-dark)*(.92 if g[0,7]==1. else .52)
        s.under.append(g)


def _dream(s,p):
    # A dispersed fall through the window. Each insect has its own delay,
    # bearing and depth. Six of them turn in underneath before the ascent.
    t = s.t
    n = 52
    (a,b,c,d,e,f,g,h,i,j),_ = seeds(n,8411)
    near = np.arange(n)<6
    phase = tau*a
    k = _ease(161.05+.97*b,164.60+.72*c,t)
    join = _ease(164.35,165.36+.35*b,t)
    start = 1.35+4.6*d
    radius = mix(start,.58+1.50*e,k)
    radius = mix(radius,np.where(near,.21+.10*b,.65+1.27*e),join)
    th = phase+(t-161.425)*(.21+.48*f)+.41*np.sin(1.62*t+tau*c)
    th[:6] = mix(th[:6],np.arange(6)*tau/6+.47*(t-165.)
                 +tau*np.round((phase[:6]+1.65-np.arange(6)*tau/6)/tau),join[:6])
    height = mix(8.8+1.32*f,.35+1.10*d,k)
    height = mix(height,np.where(near,-.29-.07*c,-.54+1.62*h),join)
    height += (.055+.11*g)*np.sin(t*(1.4+i)+phase)*(1.-near*join)
    P = p+np.stack([radius*np.cos(th),height,radius*np.sin(th)],1)
    F = np.stack([-np.sin(th),-.66*(1.-k)+.38*np.cos(t+phase),np.cos(th)],1)
    butterfly.flock(s,P,F,np.where(near,.121,.12+.082*g),8412,bright=1.85,rate=.88)


def _wind(s,head):
    # Many independent flights in a broad volume, not synchronized paths.
    t = s.t
    n = 284
    (a,b,c,d,e,f,g,h,i,j),_ = seeds(n,8483)
    dt = t-173.13
    small = np.arange(n)<52
    arrive = _ease(171.92+1.37*a,175.68+1.75*b,t)
    escape = np.maximum(0.,t-178.99-.67*d)
    run = escape**2/(.48+escape)
    orbit = dt-escape+.38*(1.-np.exp(-escape/.38))
    phi = tau*c+(.27+.39*f)*orbit+.21*np.sin(1.19*orbit+tau*h)
    # The furthest insects come in from the left, from beyond the frame.
    # Front flights bank out of the lens corridor, leaving the bloom readable.
    x = np.cos(phi)
    z = np.sin(phi)
    r = mix(2.5+6.4*e,1.44+3.8*e**1.6,arrive)
    r = np.where(small,mix(1.12+1.8*e,1.52+3.4*e,arrive),r)
    high = .4+3.8*b+1.6*g
    y = mix(high,1.02+2.66*b+.42*np.cos(phi*2.+tau*h),arrive)
    y = np.where(small,1.69+.91*(2.*b-1.)+.32*np.sin(1.5*dt+tau*c),y)
    dx = x*r-np.where(small,0.,(1.-arrive)*(15.+10.*g))
    dz = np.where(z>0.,z*(1.12+.34*h),z*r)
    dz -= np.where(small,0.,(1.-arrive)*(2.8+4.1*i))
    # When entering from the far shore cross behind the flower, never
    # through it. A few scouts pass above it on the near side.
    bank = S(2.90,.39,np.abs(dx))*S(2.14,.54,np.abs(dz))
    y += bank*(2.92+.37*d-y)
    y += S(2.28,.75,np.abs(dx))*S(.15,1.,dz)*(.86+.50*f)
    y += .21*np.sin((1.2+.82*a)*dt+tau*j)
    # Each insect veers away before it reaches the single planted stem.
    side = np.tanh(2.1*np.cos(tau*c+(.27+.39*f)*(5.86+.67*d)))
    y += run*(1.12+2.48*i)
    dx += run*(side*(.80+1.65*h)-.50)
    dz += run*(1.8*z-.85)
    P = head+np.stack([dx,y-head[1],dz],1)
    P[:,1] = np.maximum(.43,P[:,1])
    F = np.stack([.33*(1.-arrive)-z+run*side,.37*np.cos(phi+tau*g)+run,x-.4*run],1)
    # Independent room in front of the flower and along the stalk.
    _clearance(P,head,s.eye)
    size = np.where(small,.12+.033*j,.060+.041*d)
    butterfly.flock(s,P,F,size,8484,bright=1.25+.39*e,rate=.91)


def _clearance(P,head,eye):
    for centre,limit in ((head,1.04),(eye,1.05)):
        D = P-centre
        r = np.linalg.norm(D,axis=1)
        P += flora.unit(D)*np.maximum(0.,limit-r)[:,None]
    P[:,1] = np.maximum(.32,P[:,1])
    # Lift a close flight continuously above the curved wood.
    cross = S(1.06,.29,np.abs(P[:,2]-12.17))*S(1.32,.40,np.abs(P[:,0]-1.2))
    P[:,1] += cross*np.maximum(0.,2.78-P[:,1])


def _axes(G):
    a,b,c = G[:,4:7].astype(float).T
    A = np.stack([np.cos(a),a*0.,-np.sin(a)],1)
    U = np.stack([np.sin(a)*np.cos(b),np.sin(b),np.cos(a)*np.cos(b)],1)
    F = np.cross(U,A)*np.cos(c)[:,None]-A*np.sin(c)[:,None]
    return np.stack([np.cross(F,U),F,U],1)


def _bank(s,P,F,U,size,angle,key,bright):
    # Use the public four wings. Orient the hinge precisely for perching or
    # banking instead of billboard banking; remove the free-flight body bob.
    n = len(P)
    G = butterfly.flock(s,P,F,size,key,open_=angle,bright=bright)
    old = _axes(G[-n:])
    F = flora.unit(F)
    X = flora.unit(np.cross(F,U))
    new = np.stack([X,F,np.cross(X,F)],1)
    rot = np.tile(old.transpose(0,2,1)@new,(5,1,1))
    centres = G[:,:3]-np.tile(G[-n:,:3],(5,1))
    G[:,:3] = np.tile(P,(5,1))+np.einsum('ij,ijk->ik',centres,rot)
    axes = _axes(G)@rot
    G[:,4:7] = np.stack(flora.face(axes[:,2],axes[:,1]),1)
    return G


def _visitors(s,g):
    # Eight distinct seats move with the actual outer lips as the stem bows.
    t = s.t
    lip = np.stack([_guard(g[i]) for i in RIM])
    n = len(lip)
    a,b,c,d,e,*_ = seeds(n,8473)[0]
    k = _ease(LAND-2.35,LAND,t)
    age = np.maximum(0.,t-178.99-.016*np.arange(n))
    fly = age**2/(.21+age)
    normal = flora.unit(lip+.02*UP)
    tangent = flora.unit(np.cross(normal,V(.10,.66,.82)))
    radius = (.94+1.86*a)*(1.-k)+(1.40+1.32*b)*fly
    P = g[0,:3]+lip+normal*(.017+radius)[:,None]
    P += tangent*((1.-k)*.61*np.sin(1.62*t+tau*c)+fly*(2.*d-1.))[:,None]
    # Low perches turn out sideways before climbing above the guards.
    low = S(.01,-.33,normal[:,1])
    P += flora.unit(normal*[1.,0.,1.])*(low*fly*2.65)[:,None]
    P[:,1] += (1.-k)*(.12+.28*e)+fly*(2.8+1.4*c-.92*low)
    P[:,1] = np.maximum(.32,P[:,1])
    travel = 1.-k+S(.0,.29,age)
    F = flora.unit(tangent+travel[:,None]*(.55*UP+.64*normal))
    U = flora.unit(normal+travel[:,None]*(UP*.61))
    w = mix(.90+.13*np.sin(t*2.3+tau*e),.69+.53*np.sin(t*(8.+3.*a)+tau*b),travel)
    size = .121+.029*a
    _bank(s,P,F,U,size,w,8497,1.86)


def _release_time(j):
    return 178.99+.249*j+.062*sin(3.7*j)


@lru_cache(None)
def _launch(j):
    pts,axis = _branch(_release_time(j))
    rows = Shot(0.).rose(pts[-1],1,.52,axis,turn=.631,key=81,n=340)
    return pts[-1],_guard(rows[39-j])


# Per-petal wind displacement. The upper guards sail further before
# flattening, leaving separate landing places for the next falling petals.
_SAIL = np.array([(0.,0.),(.10,-.12),(-.78,.35),(.0,.0),(-.14,.0),
                  (.04,.06),(.19,.00),(-.08,-.02),(.0,.22),(-.12,-.42),
                  (-.31,.08),(-.05,.19)])


def _fall(s,g):
    # A guard first peels away with its original shape. Its rim becomes the
    # free petal and drifts independently after hitting the water.
    t = s.t
    for j in range(12):
        start = _release_time(j)
        age = t-start
        if age<=0.:continue
        row = g[39-j]
        origin,lip = _launch(j)
        h = flora.unit(lip*V(1.,0.,1.))[0]
        across = np.cross(h,UP)
        size = .112+.033*cos(4.65*j)
        duration = 1.49+.25*cos(4.8*j)+.26*lip[1]+.26*(j==10)
        peel = _ease(0.,.56,age)
        v = min(1.,age/duration)
        drift = max(0.,age-duration)
        p = origin+lip+h*(.24*peel+(.24+.19*cos(j*1.55))*v)
        p[[0,2]] += _SAIL[j]*peel
        p += UP*(.15*sin(pi*peel)*max(0.,lip[1]/.52))
        p += across*(.126*sin(6.*v+.87*j)*peel)
        p[0] -= .22*v*v
        if 0.<=age-duration<1.15:
            s.ring(p[0],p[2],drift,.68)
        p += drift*(.041*h+.024*across-V(.067,0.,0.))
        level = S(.58,1.,v)
        p[1] = mix(p[1],.016+.058*size,v**1.77)+.013*sin(5.*drift)*np.exp(-3.*drift)
        row[:3] = p-lip*(1.-peel)
        row[3] *= 1.-peel
        tilt = mix(.35+.69*sin(5.23*v+j),1.54,level)
        s.hero(p,1,size*_ease(.22,.51,age),(.52*j+1.3*v,tilt,1.72*j+2.8*v+.13*drift),
               1.28,8550+j,cupping=.82-.65*level,metal=.12)


def _bloom(s):
    t = s.t
    _view(s)
    pts,axis = _branch(t)
    head = pts[-1]
    flora.stalk(s,pts,.01456,col=4.,bright=1.05)
    stem = s.groups[0][-1]
    for end in (head,ROOT):
        stem[:,3] = np.minimum(stem[:,3],np.linalg.norm(stem[:,:3]-end,axis=1)*.89)
    b = .44*_ease(167.28,170.89,t)+.56*_ease(169.64,173.13,t)
    g = s.rose(head,1,.213+.307*b,axis,turn=.631,key=81,n=340,
               openness=.1+.9*b,bright=1.35-.46*_ease(179.,183.,t))
    _garden(s)
    _wind(s,head)
    if t>=173.13:
        _visitors(s,g)
    if t>=178.99:
        _fall(s,g)
    if t>=181.915:
        _lone(s)


# Sample the same wing mesh used by camera.py for a solitary butterfly.
@lru_cache(None)
def _wing_grid():
    a = np.arange(240)*tau/240.
    r = np.maximum(.003,np.arange(37)/36.)
    return (np.outer(r,np.cos(a)).ravel(),np.outer(r,np.sin(a)).ravel())


def _tip(G):
    # id 61, unwrapped wing in petal.vert. Include the bowed interior.
    u,v = _wing_grid()
    axes = _axes(G)
    low = V(0,10,0)
    for j,row in enumerate(G[:4]):
        width = ((int(-row[10]+.5)>>6)&63)/63.
        phase = 6.283*row[8]
        x = u*width*(1.-.42*S(-.1,1.,v))*(1.+.05*np.sin(5.*v+phase))
        z = .11*(1.-v*v)-.05*v**3+.018*np.sin(3.*v+phase)
        z += -.55*x*x/width+.03*np.exp(-np.abs(x)*26.)
        R = np.stack([x,v,z],1)
        k = np.argmin(R@axes[j,:,1])
        p = row[:3]+row[3]*(R[k]@axes[j])
        if p[1]<low[1]:low = p
    return low


def _last_view(s):
    _glide(s,184.84,189.76,((.19,2.84,8.74),(-.11,2.07,8.10),(-.41,1.30,7.46)),
           ((-.91,-.19,5.64),(-.76,-.02,5.82)),37.)


def _lone(s):
    t = s.t
    u = t-STRIKE
    approach = _ease(184.84,STRIKE,t)
    back = _ease(STRIKE,189.76,t)
    bank = np.exp(-(u/.43)**2)
    drift = V(-.69,0.,.59)*(1.-approach)+V(.22,0.,-.085)*back
    # One straggler skims over the last landings before the overhead cut.
    skim = 1.-_ease(181.915,184.84,t)
    P = POND+drift+V(1.41,0.,4.95)*skim
    F = flora.unit(V(.88-.43*back-1.16*skim,-.09,-.49-.36*back-.46*skim))[0]
    U = UP+np.cross(UP,F)*(2.1*bank+.17*sin(2.5*u))
    angle = mix(.58+.35*sin(8.2*u),.14,bank)
    G = _bank(s,P[None],F[None],U[None],.21,angle,8521,2.36)
    point = _tip(G)
    y = .17+.027*cos(u*5.)+.12*(1.-approach)-.067*back-.16*skim
    # Rest the low wing on the water only at the beat; keep the body clear.
    gap = y*(1.-bank)
    G[:,1] += gap-point[1]
    point[1] = gap
    return point


@lru_cache(None)
def _contact():
    q = Shot(STRIKE)
    _last_view(q)
    p = _lone(q)
    direction = flora.unit(p-q.eye)[0]
    # Place the face of the remembered rose directly along the contact ray.
    rose = (p+direction*1.12)*V(1.,-1.,1.)
    return p,rose,-direction*V(1.,-1.,1.)


def _last(s):
    t = s.t
    _last_view(s)
    _lone(s)
    _garden(s)
    point,rose,normal = _contact()
    if s.mirage>0.:
        q = Shot(t)
        q.rose(rose,1,.49,normal,key=81,n=340,turn=.631,bright=1.69*s.mirage)
        s.under.extend(q.groups[0])
    for delay,strength in ((0.,5.8),(.108,4.6),(.25,3.6),(.44,2.9),(.69,2.2),(.98,1.45)):
        s.ring(point[0],point[2],t-STRIKE-delay,strength*(1.-_ease(189.25,189.76,t)))
    k = _ease(STRIKE,189.45,t)
    s.sky = mix(s.sky,(.0004,.0007,.0014),k)
    s.horizon = mix(s.horizon,(.001,.002,.003),k)
    s.galaxy *= 1.-k
    s.dust *= 1.-k
    s.mood = (.21,.56,1.32,.74)


def _lake(t):
    s = night(_LakeShot(t),.70)
    s.clouds = _Reflections()
    s.gilt,s.dust,s.city,s.eclipse,s.moon = 0.,.055,0.,0.,0.
    s.ex,s.power,s.velvet = .98,1.05,.64
    s.key = (.98,.87,.92)
    s.sky,s.horizon = (.002,.006,.017),(.012,.025,.057)
    s.galaxy = .46
    s.mood = (.39,.76,1.42,.66)
    s.murk,s.murkC = (9.,36.,.56),(.002,.005,.012)
    s.light = flora.unit(V(-.64,.64,.42))[0]
    if t<184.84:_bloom(s)
    else:_last(s)
    s.framed = True
    return s


def scene(t):
    if t>=167.28:
        return _lake(t)
    if t<155.57:s = rain(t)
    elif t<158.50:s = dive(t)
    else:s = _depth(t)
    F = flora.unit(s.at-s.eye)[0]
    R = flora.unit(np.cross(F,UP))[0]
    side = .79*R+.56*np.cross(R,F)+.32*np.tanh(4.*F[1]+.6)*F
    if t<150.65:side = mix(s.light,side,S(149.72,150.65,t))
    s.light = flora.unit(side)[0]
    s.dawn = DAWN_OUT*S(155.57,189.76,t)
    return s
