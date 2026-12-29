"""One event, two sight lines. Both shots evaluate this same choreography."""
from wind import *
from track import ride, path
from residue import night,assemble

def city(t):
    s=Shot(t)
    night(s,.63)
    s.bridge=True;s.water=0.;s.city=.16;s.metro=1.;s.gorge=1.;s.galaxy=.43
    s.crown=.39;s.fold=.143;s.pulse=.77;s.gilt=.47;s.rain=.45
    s.eclipse=.66;s.key=(1.,.771,.73);s.power=1.03;s.ex=.959
    s.sun=V(.016,.14,-1.)
    return s

def trace(s,p,col,width,energy):
    if energy>.007:
        s.trails.append((p,col,width,float(energy)))

def press(s,pts,col,r,idx,light=1.03):
    # Retain all identities so that the whole cloud moves in the same wind.
    s.composed=True
    s.petals(pts,col,r,idx,bright=light,spin=.504,spread=.098,metal=.436)
    s.composed=False

def cloud(s,spine,col,key,now,n=840,diam=.38,length=1.05,size=.061,light=1.133,glow=.5,fade=1.):
    (a,b,c,d,e,f,g,h,j,k),(R,H,L,W)=seeds(n,key)
    v=a**1.52
    u=now-length*v
    q=spine(u)
    r=diam*(.28+.72*b**.73)*(.91-.72*v)*np.minimum(1.,(.14+a)*4.6)
    theta=c*tau+u*1.19+v*4.02
    pos=q+np.stack([r*(np.cos(theta)+.24*R),r*(np.sin(theta)+.163*H),.596*r*L],axis=1)
    rad=size*(.51+.68*d)*(.954-.616*v)*fade
    if s.bridge and getattr(s,'open_span',False):
        on=np.abs(pos[:,2]+5.)>=2.
        pos[on,1]=np.maximum(.13,pos[on,1])
    press(s,pos,col,rad,key,light)
    line=spine(np.linspace(now-length*1.4,now-.018,121))
    trace(s,line,col,.075,glow*fade)
    return pos

def blue_fall(u):
    f=S(-.47,2.57,u)
    fall=S(1.243,2.919,u)
    up=S(2.953,4.63,u)
    depart=S(3.46,6.63,u)
    x=-.53-.83*S(.58,-.85,u)+.54*f+.18*np.sin(2.61*u)-.72*up+.87*depart
    y=.51+.481*np.sin(pi*f)-1.244*fall+2.331*up+.92*depart
    z=-.68-4.295*f-4.578*depart
    return np.stack([x,y,z],1)

def canopy(x,v,w,d,u):
    # Red comes back against its own direction of travel. Its petals extend
    # below the broken span in a cupped sheet which takes the falling weight.
    phase=v*tau+1.75*u
    p=S(-.91,.871,u-.59*x)
    h=S(.563,2.563,u-.69*x)
    rush=S(-.47,1.81,u-.926*x)
    z=-9.83+3.24*rush-1.69*x*(1-h)
    y=.56+.49*np.sin(p*pi)+.093*np.sin(u*3.1+x*tau)
    r=.12+.357*d
    start=np.stack([.58-.225*p+r*np.cos(phase),y+r*np.sin(phase),z+.36*w],1)
    # Cup seen in elevation. A travelling pleat opens into a rose.
    a=tau*v+.813*u
    span=np.sqrt(x)
    r=span*(.946+.076*np.cos(a*5+u))
    sag=S(1.95,2.906,u)*S(4.997,2.982,u)
    lift=S(2.988,4.763,u)
    lobe=.23*np.sin(a*4.-u*.62)*r*r+.061*w
    X=1.73*r*np.cos(a)-.39*lift
    Y=-.688-.581*sag+.478*lift+(.61+.189*lift)*r*r+lobe
    Z=-5.+1.817*r*np.sin(a)-.017*lift
    target=np.stack([X,Y,Z],1)
    q=mix(start,target,h[:,None])
    q[:,1]+=(.48+.16*x)*np.sin(h*pi)
    # A few petals rise with the blue cloud. The rest separate under gravity.
    tear=S(3.874,6.985,u-.72*x-.48*d)
    turn=1.047*tear+.06*u
    q[:,0]+=tear*(.77*np.cos(a+turn)+.48*w+.237*u)
    q[:,2]+=tear*.78*np.sin(a+turn)
    q[:,1]-=(2.13+1.52*d)*tear**2+.53*tear
    return q,tear

def breakwater(t):
    s=city(t);s.open_span=True
    rev=t>100.
    u=t-(169.633 if rev else 17.429)
    s.rain=.385+.27*S(.24,2.64,u)-.3*S(4.652,7.82,u)
    s.sun=V(-.043,.183,-1.)
    s.gilt=.473;s.crown=.36;s.pulse=.7+.2*S(1.5,3.487,u)
    s.dust=.179;s.keep=.251
    # Two copper-coloured edges mark the missing span.
    for z in [-2.87,-7.13]:
        xx=np.linspace(-2.15,2.15,65)
        trace(s,np.stack([xx,.006+xx*0,z+xx*0],1),2,.016,.623)
    cloud(s,blue_fall,0,781,u,1478,.512,1.011,.071,1.142,.619,1.-S(5.553,6.703,u))
    n=2579
    (x,v,d,j,y,b,c,att,g,k),(w,R,H,L)=seeds(n,782)
    red,tear=canopy(x,v,w,d,u)
    # The last red curls off the lip and unwinds beneath the deck.
    fade=S(8.817,6.36,u-.51*x)
    sheet=.68+.327*j
    rad=(.048+.026*y)*sheet*fade*(1.-.283*tear)
    press(s,red,1,rad,782,1.206)
    for i in range(3):
        a=np.linspace(.00,1.,141)
        pp,_=canopy(.041+.873*a,(.29*a+.34*i)%1.,a*0,a*.29,u)
        trace(s,pp,1,.042,.55*S(1.41,2.875,u)*S(5.88,3.95,u))
    # A warm caustic travels outward from the point of contact.
    ring=S(2.907,4.087,u)
    f=S(2.76,3.062,u)*S(4.357,3.23,u)
    if f>.0:
        a=np.linspace(0.,tau,211)
        q,_=canopy(a*0+.013+.827*ring,a/tau,a*0,a*0+.2,u)
        trace(s,q,2,.047,1.29*f)
    if u>=3.18:
        h=S(3.18,4.13,u)*S(6.451,5.39,u)
        cloud(s,blue_fall,1,785,u-.389,144,.217,.74,.05,.98,.25,h)
    if not rev:
        # Race along the deck. The lip masks what happens below the road.
        ride(s,u,(0.,.737,.398,2.231,-.419,.716,-2.978,52.,.0018,.001,-6.),
            (.99,.17,1.287,1.685,.051,.72,-4.589,45.,.002,.001,1.8),
            (1.817,.92,1.36,-.156,.08,.514,-5.26,43.,.002,.0017,5.),
            (2.49,.727,.206,-1.47,.064,.157,-4.683,43.,.001,.001,-1.),
            (2.947,.406,.056,-1.718,.1,.154,-4.631,42.,.001,.001,-3.),
            (3.461,.057,.074,-1.808,-.014,.291,-4.56,42.,.001,.001,2.),
            (4.061,-.21,.147,-2.003,-.222,1.089,-5.137,35.,.002,.002,7.),
            (4.622,-.864,.497,-2.265,.043,1.58,-5.968,32.,.002,.002,3.))
    else:
        # Sweep past the rail, descend through the actual opening, and keep
        # following the colour which never makes it back over the lip.
        ride(s,u,(0.,4.56,4.11,-7.57,-.15,.551,-5.16,60.,.002,.002,17.),
             (.89,4.26,2.34,-6.277,.16,.786,-5.33,55.,.002,.001,8.),
             (1.614,3.61,.24,-4.877,.03,.332,-5.46,59.,.002,.001,-6.),
             (2.371,3.327,-1.625,-4.375,.043,-.379,-5.361,54.,.001,.001,-13.),
             (2.976,2.956,-1.564,-4.057,.08,-.734,-5.26,48.,.001,.001,-7.),
             (3.78,3.38,-.343,-3.926,-.227,.011,-5.183,57.,.002,.002,5.),
             (4.709,3.957,.947,-5.87,-.167,.794,-5.747,55.,.003,.002,12.),
             (5.637,3.177,.39,-6.89,-.257,-.456,-5.16,55.,.002,.002,6.),
             (6.875,1.22,-.679,-6.727,.75,-2.48,-5.01,56.,.002,.002,-10.),
             (7.89,-.414,-2.481,-4.488,1.336,-4.136,-4.99,52.,.002,.002,-17.),
             (9.354,1.532,-4.142,-3.004,1.62,-4.646,-5.18,39.,.003,.002,1.))
        final=S(6.675,8.913,u)
        if final>.0:
            assemble(s,V(1.61,-4.654,-5.21),.502*final,final,(.143,.87,.551),.44*u,t,897,n=231,loft=0.)
    return s

def beneath(t):
    # The attempt to return the embrace comes too early. The water keeps the rest.
    s=night(Shot(t),.58)
    u=t-73.615
    early=S(4.24,5.93,u)
    s.water=1.;s.eclipse=.793*(1.-early);s.vista=1.;s.squall=.948-.59*early;s.latitude=.44
    s.sky=mix((.001,.002,.016),(.163,.036,.097),early)
    s.horizon=mix((.041,.033,.098),(.94,.373,.183),early)
    s.sun=V(-.268,.127,-1.)
    s.galaxy=.69*(1.-early);s.gilt=.565;s.ex=.893;s.power=1.046;s.velvet=.847
    s.key=(1.,.721,.601);s.moon=.075+early*.29;s.dust=.199
    s.fw=1;s.ft=11.425+u
    s.keep=.271
    up=S(.0,1.911,u);fall=S(1.896,4.904,u)
    h=1.185+.471*up-1.429*fall
    o=V(.084-.198*up+.072*fall,h,.012)
    opening=S(.15,1.875,u)
    core=S(4.181,1.766,u)
    s.rose(o,1,(.519+.153*opening)*core,(.043,.37+.61*opening,.951-.57*opening),.36*u,.711+.289*up,n=435,bright=1.012)
    # A delayed outer whorl unthreads and comes free of the bud in waves.
    n=1027
    (x,b,c,d,e,f,g,j,k,l),(R,H,L,W)=seeds(n,833)
    a=tau*b+2.196*x+.463*u
    v=S(.73,4.742,u-.974*x-.269*c)
    env=S(.657,2.011,u-.62*x)
    radius=(.321+.356*d)*core+.149+.977*np.sin(v*pi)**2
    rad=radius*(.55+.48*x)+.084*R
    # Each element settles onto a different point of the lake.
    rad=mix(rad,.085+.52*d+.253*np.sin(a*3.)**2,S(.39,1.,v))
    y=mix(h+.145*L+.19*np.cos(3.*a),.051+.009*np.sin(1.6*u+4.*x),v)
    y+=np.sin(v*pi)*(.252+.483*x+.213*R)-.234*np.sin(pi*b)**4
    z=.734*rad*np.sin(a)+.117*W*(1.-v)
    y=np.maximum(.049,y)
    q=np.stack([rad*np.cos(a)+o[0],y,z],1)
    press(s,q,1,(.032+.052*c)*env*(.97-.296*v)*S(5.906,4.76,u-.226*x),833,1.039)
    # Inverted colours repeat the bridge catch. This time the cup has a hole.
    n=2069
    (a,b,c,d,e,f,g,j,k,l),(R,H,L,W)=seeds(n,834)
    open_=S(.416,2.414,u)
    drained=S(3.395,5.483,u-.31*a)
    theta=tau*b+.525*u+3.45*a
    ring=.632+.883*open_+.192*np.sin(2.*theta+u*.318)
    radius=ring*(.82+.245*c+.058*R)
    # At full extension the two sides of the crescent curl above the horizon.
    lift=(.42+.673*np.cos(theta*2.23+.413*u))*.527
    bottom=.585+.24*lift+.096*L
    top=.845+.48*np.sin(theta)+.109*H+.154*np.sin(theta*3.+.48*u)
    y=mix(top,bottom,open_)+open_*np.maximum(0.,-.58*np.sin(theta)+.66*np.cos(2.*theta))*(.58+.58*d)
    y+=.325*(1.-open_)+.109*np.sin(12.6*a+.415*u)
    y=mix(y,.066+.14*d,drained)
    radius=radius+drained*(.63+.91*a)
    z=.726*radius*np.sin(theta)+.151*W
    q=np.stack([radius*np.cos(theta),np.maximum(.078,y),z],1)
    size=(.027+.061*d)*(.638+.343*b)*S(5.756,4.515,u-.3*c)
    # Leave an unobstructed approach on the side of the lens.
    size*=.09+.91*S(.47,-.05,z)*S(.49,.76,radius)
    press(s,q,0,size,834,.982)
    for i in (-1,1):
        v=np.linspace(0.,1.,137)
        theta=.65+(v*.838-.24)*pi
        r=1.36+.11*np.sin(theta*2.+u*.34)+.63*S(3.4,5.2,u)
        q=np.stack([i*r*np.sin(theta),.498+.34*np.sin(2.53*theta+.47*u)+.153*np.sin(theta),-r*np.cos(theta)*.89-.215],1)
        trace(s,q,0,.062,.742*S(.117,1.649,u)*S(4.897,3.244,u))
    for j in range(6):
        s.ring(.329*sin(2.4*j),.17*cos(j),u-3.47-.267*j,.947)
    ride(s,u,
         (0.,-.46,1.371,1.475,.0,1.236,.0,44.,.003,.003,-7.),
         (1.048,-1.067,1.821,2.664,.0,1.17,.0,39.,.003,.003,1.),
         (1.921,-.91,2.571,3.925,.0,1.185,.0,43.,.003,.002,8.),
         (2.733,.64,1.942,4.384,.0,1.088,-.05,46.,.002,.002,4.),
         (3.415,1.21,.859,3.17,.0,.88,.0,41.,.002,.002,-4.),
         (4.233,.624,.237,2.781,.0,.448,.0,39.,.001,.001,-6.),
         (5.007,-.14,.139,1.976,.0,.181,.0,33.,.001,.001,-1.),
         (5.854,-.65,.67,2.08,.0,.041,.0,34.,.0093,.004,0.))
    if u>4.493:
        dawn(s,u)
    return s

@lru_cache(1)
def pool():
    import story
    return story.shot(79.469)

def dawn(s,u):
    # Match the next set at the waterline. The flowers that appeared to sink
    # slowly reappear below the moving surface as the lens climbs away.
    q=pool()
    a=S(4.493,5.854,u)
    for key in ('latitude','moon','galaxy','key','power','sun','dust','ex','gilt','cold','velvet','rain','night','horizon','sky','squall','eclipse'):
        setattr(s,key,mix(getattr(s,key),getattr(q,key),a))
    for j,batch in enumerate(q.groups[0]):
        k=S(4.56+.373*(j%11)/11,5.85-.106*(j%7)/7,u)
        if k<.0005:continue
        b=batch.copy()
        b[:,3]*=k
        b[:,1]-=.079*(1.-k)
        b[:,6]+=.313*(1.-k)
        s.groups[0].append(b)
    s.rings[:,:]*=(1.-a)
    s.rings+=q.rings*a


def ascent(u,col):
    # Both colours take the same flight. The delayed return is offset in depth.
    side=2*col-1
    w=u-.181*col
    z=7.382-.876*w+.136*np.sin(1.273*w)-2.673*S(6.08,8.98,w)
    grade=-np.clip((z-1.5)*.4697,0,2.79)
    swing=S(.61,2.781,u)*S(4.78,3.166,u)
    reach=S(5.043,6.412,u)*S(7.823,6.461,u)
    angle=w*1.431+.29
    x=side*(.515+.171*np.cos(angle*1.429)-.369*reach)+.349*np.sin(1.305*w)*swing
    height=.454+.17*np.cos(w*2.7+col*1.35)+swing*(1.24+.514*np.cos(angle+pi*col))+.7*S(6.,8.037,w)
    return np.stack([x,grade+height,z],1)

def steps(t):
    s=city(t);u=t-97.031
    s.gorge=.721*S(7.92,5.79,u)+.29
    s.crown=.383+.35*S(.62,2.1,u)*S(4.961,3.12,u)
    s.fold=.118+.485*S(.18,2.18,u)*S(4.871,2.91,u)+.27*S(6.1,8.781,u)
    s.citywarm=.255*S(.634,2.164,u)*S(6.9,3.98,u);s.dust=.115
    s.rain=.315;s.keep=.168;s.eclipse=.47;s.ex=.981
    # Two drifting flocks draw each other away from the empty part of the bridge.
    for col in (0,1):
        k=(1.-S(7.75,8.823,u)) if not col else S(.18,1.94,u)*S(7.441,6.293,u)
        cloud(s,lambda v:ascent(v,col),col,935+col,u,866,.306+.046*cos(1.79*u),1.793,.047,1.13,.807,k)
        # Old marks lift off individual stone treads just before Blue reaches them.
        n=739
        (a,b,c,d,j,e,f,g,h,i),(R,H,W,L)=seeds(n,921+col)
        level=np.floor(a*18.)
        z=1.665+.33*level+.082*W
        y=.048-.155*(level+1.)
        x=(.441+.089*np.sin(3.*z)+.067*R)*(2.*col-1.)
        base=np.stack([x,y,z],1)
        age=u-(7.43-z)*1.06-.26*d+.194
        rise=S(-.18,.74,age)
        scatter=S(.41,2.112,age)
        direction=(2*col-1)
        drift=rise*(.378+.346*b)
        p=base+np.stack([direction*drift*np.sin(2.87*age)+.11*rise*R,
          drift+.217*rise*H+.458*scatter, -.358*rise+.177*rise*W-.799*scatter],1)
        press(s,p,col,(.024+.019*d)*(1.-scatter)*(.71+.28*rise),921+col,1.204)
        # Long, tapering deposit of light on each side of the stair.
        z=np.linspace(1.54,7.411,121)
        line=np.stack([direction*(.446+.087*np.sin(3.*z)),.082-.47*(z-1.5),z],1)
        trace(s,line,col,.024,.537*S(6.32,3.997,u))
    # The camera clears the right rail as it rises into the high sweep, then
    # descends between the handrails. Finish on the axis of the next roll.
    ride(s,u,
       (0.,-.934,-2.249,8.331,-.463,-2.316,7.176,41.,.0018,.002,-7.),
       (.829,.621,-1.134,8.984,.0,-1.738,6.345,43.,.002,.002,3.),
       (1.416,2.87,.68,8.377,.134,-.455,5.845,53.,.002,.002,12.),
       (2.047,4.318,1.639,5.883,-.024,-.068,5.493,58.,.001,.001,21.),
       (2.821,3.072,3.21,4.943,.02,-.051,4.933,55.,.001,.001,12.),
       (3.531,.291,3.364,6.016,.0,-.412,4.244,54.,.002,.001,-14.),
       (4.274,-1.056,.828,5.722,-.014,-.64,3.775,45.,.002,.001,-10.),
       (5.192,-.062,-.523,4.82,.086,-.266,2.734,43.,.0016,.001,-3.),
       (6.116,.828,-.189,3.869,.017,.131,2.234,43.,.0014,.001,3.),
       (6.924,.562,.673,3.124,.041,.621,1.13,39.,.002,.002,7.),
       (7.86,-.482,.873,3.462,.0,1.108,-.796,45.,.002,.002,2.),
       (8.781,.19,.42,3.21,.0,.85,-6.,52.,.0015,.002,0.))
    return s
