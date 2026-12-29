"""借形 / 一双。Scales in a hull, a tapering neck, and two independent
ranks of flight feathers. Everything, including eye and bill, is a rose petal.
"""
from wind import *
from track import path,ride,signed

CUTS=[132.155,135.082,138.009,140.936,143.863]

def unit(a):
    return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1.e-10)
def vec(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),axis=-1)
def orient(n,d):
    n=unit(n)
    az=np.arctan2(n[:,0],n[:,2]); el=np.arcsin(np.clip(n[:,1],-1,1))
    x=vec(np.cos(az),0.,-np.sin(az))
    return az,el,np.arctan2(-np.sum(x*d,axis=1),np.sum(np.cross(n,x)*d,axis=1))
def buf(P,N,T,r,b,g,phase=0.):
    a=np.empty((len(P),13),float)
    a[:,:3]=P;a[:,3:6]=N;a[:,6:9]=T
    a[:,9]=r;a[:,10]=b;a[:,11]=g;a[:,12]=phase
    return a
def _body(u,h):
    # The birds paddle through different arcs. Turn broadside only once their
    # heels of wake come together. Keep the red breast a touch farther back.
    approach=S(.35,4.24,u)
    space,k,z=path(u,[
        (0.,1.466,.69,-.831),(1.31,1.184,.517,-.472),
        (2.74,.884,.211,-.015),(3.728,.682,.073,.138),
        (4.41,.617,.016,.187),(5.383,.613,0.,.193),
        (6.406,.729,.063,.101),(7.239,.814,.145,-.092),
        (8.393,.768,.207,-.194),(9.433,.713,.243,-.082),
        (11.71,.754,.341,.029)])
    dip=S(5.408,6.891,u-h*.086)*S(8.431,7.106,u-h*.086)
    lift=S(7.077,9.24,u)*S(11.68,10.23,u)
    protect=lift if h<0 else 0.
    k+=protect*.183
    center=V(-h*space,.11*protect+.013*cos(u*3.482+h*.61),
             z+h*(.342*(1.-approach)+.063*lift))
    axis=vec(h*cos(k),0.,sin(k))
    cross=vec(-h*sin(k),0.,cos(k))
    rot=np.stack([axis,V(0.,1.,0.),cross])
    return center,rot,dip,lift

def _whorl(u,h):
    # Inclination of the bill sets its contact point. The two necks have
    # separate anticipations, a shared beat and a staggered withdrawal.
    O,R,dip,lift=_body(u,h)
    curl=S(2.414,4.311,u+h*.119)*S(6.36,5.488,u)
    pitch=-.26-.476*curl-.885*dip-(.528 if h>0 else -.011)*lift
    hl=.251
    tip=S(3.73,4.443,u)*S(5.895,5.324,u)
    endx=mix(.455+.104*cos(2.17*u+h*.689)*(1.-curl),abs(O[0])-hl*cos(pitch)-.014,tip)
    endx=mix(endx,.536,dip)
    endx=mix(endx,(.544 if h>0 else .455),lift)
    endy=1.181+.084*sin(2.04*u+h*.86)*(1.-curl)-.096*curl
    endy=mix(endy,.239,dip)
    endy=mix(endy,.688 if h>0 else 1.098,lift)
    # A folded neck and tucked chin on the sheltered bird.
    tuck=dip+(1.-dip)*lift*(.65 if h>0 else 0.)
    head=V(endx,endy-.013*cos(u*3.482+h*.61)*tip,.038*(1.-tip))
    root=V(.395,.209,.0)
    knee=V(.156-.079*curl,.824-.181*tuck,.0)
    low=V(.364,.344,-.051)
    mid=V(-.038-.053*curl,.963,.0)
    near=V(.154,.784,-.086)
    rod=V(.095+.014*curl,1.159+.065*curl,.01)
    rod=mix(rod,near,tuck)
    knee=mix(knee,low,tuck)
    mid=mix(mid,V(-.049,.577,-.077),tuck)
    # Join the lower bend to the arch before resampling in arc length.
    # The last segment leans over the forehead to follow a downward beak.
    hinge=mix(knee,mid,.538)
    p1=curve(np.arange(53)/53.,root,V(.565,.463-.167*tuck,.021),knee,hinge)
    p2=curve(np.linspace(0.,1.,67),hinge,mid,rod*2.-mix(rod,mid,.218),
             V(endx-.146,endy+.273+.041*dip,.016),head)
    P=np.concatenate([p1,p2])
    ar=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    distance=ar/ar[-1]
    j=np.linspace(0,1,31)
    spine=np.stack([np.interp(j,distance,col) for col in P.T],1)
    return O,R,dip,lift,spine,head,pitch
@lru_cache(None)
def shell():
    cells=[]
    for j,alpha in enumerate(np.linspace(-1.41,1.38,17)):
        x=.552*sin(alpha)-.018
        r=cos(alpha)
        n=max(6,int(22*r+.5))
        a=(np.arange(n)+.5*(j%2))*tau/n
        ct=np.cos(a);sn=np.sin(a)
        P=vec(x,.123+.253*r*ct+.094*S(-.169,-.56,x),.298*r*sn)
        normals=vec(.671*sin(alpha),ct*r,sn*r)
        b=.868+.285*(1.-ct)+.206*sin(alpha)+.106*np.sin(a*4.)
        cells.append(buf(P,normals,(-1.,.13,.0),.062-.005*r,b,.13))
    # A pair of raised scapular fans carried just above the water.
    for h in (-1,1):
        v=np.linspace(.0,1.,14)
        for k in range(3):
            cells.append(buf(vec(-.264-.449*v,.282+.136*v**2+.031*k,
                h*(.143-.073*v-.042*k)),(.09,.86,h*.53),(-1.,.342,.0),.057-.034*v,1.03+.35*v,.233))
    return np.concatenate(cells)

def _neck(spine):
    tangent=unit(np.gradient(spine,axis=0))
    b1=unit(np.cross(tangent,V(0,0,1)))
    b2=np.cross(tangent,b1)
    j=np.arange(len(spine))[:,None]
    a=(np.arange(8)+.5*(j%2))*tau/8.
    m=vec(np.cos(a),np.sin(a),0.)
    n=b1[:,None,:]*m[:,:,:1]+b2[:,None,:]*m[:,:,1:2]
    r=.061+.077*np.exp(-.229*j)+.014*np.exp(-.54*(j-29.)**2)
    P=spine[:,None,:]+n*r[:,:,None]
    T=np.broadcast_to(tangent[:,None,:],n.shape)
    brt=1.075+.254*np.cos(a+.067*j)+.092*np.cos(3.*a)
    return buf(P.reshape(-1,3),n.reshape(-1,3),T.reshape(-1,3),
       (.022+.265*r+0*a).ravel(),brt.ravel(),.18)

@lru_cache(None)
def face():
    parts=[]
    # Cheek, black mask, tapering gold bill and its dark nail.
    for i,a in enumerate(np.linspace(-1.241,1.322,7)):
        v=(np.arange(10)+.5*(i%2))*tau/10
        x=sin(a)*.112
        y=.095*np.cos(v)*cos(a);z=.094*np.sin(v)*cos(a)
        n=vec(sin(a),np.cos(v)*cos(a),np.sin(v)*cos(a))
        b=np.where((x>.04)&(y>-.014)&(y<.066),.133,1.467)
        parts.append(buf(vec(x,y,z),n,(.89,.4,.0),.0428,b,.091))
    for i,x in enumerate(np.linspace(.085,.248,8)):
        r=.052-.00398*i
        a=np.arange(6)*tau/6.
        n=vec(.275,np.cos(a),np.sin(a))
        P=vec(x,.74*r*np.cos(a)-.024+(.006 if i==7 else 0.),r*np.sin(a))
        parts.append(buf(P,n,(1.,0,0),.026-.00145*i,1.652 if 1<i<7 else .083,.98 if 1<i<7 else .01))
    for sign in (-1,1):
        a=np.arange(6)*tau/6.
        n=(.29,.26,sign)
        parts.append(buf(vec(.033+.016*np.cos(a),.023+.014*np.sin(a),sign*.093),n,(.93,.17,0.),.015,.042,.0))
        parts.append(buf(np.array([[.036,.028,sign*.107]]),n,(0,1,0),.009,2.617,.67))
    return np.concatenate(parts)
def _face(origin,pitch):
    m=face().copy()
    R=np.array([[cos(pitch),sin(pitch),0.],[-sin(pitch),cos(pitch),0.],[0.,0.,1.]])
    for j in (0,3,6):m[:,j:j+3]=m[:,j:j+3]@R
    m[:,:3]+=origin
    return m

@lru_cache(None)
def _feather_grid(count,bands):
    # Fifteen primaries and shorter graduated coverts. The interior stays
    # dense when folded but the distal ends are free to separate.
    j,i=np.meshgrid(np.arange(count),np.arange(bands))
    u=(i.ravel()+.38*(j.ravel()%2))/(bands-.62)
    v=j.ravel()/(count-1)
    return u,v

def _fan(time,h,side,lift,dip):
    count,bands=(22,26) if h<0 and side<0 else (15,16)
    u,v=_feather_grid(count,bands)
    v1=v*2.-1.
    # From a folded ovoid, narrow points rake upward along the back.
    x=.244-.154*v-(.886-.201*v1**2)*u
    z=.167+.128*np.sin(pi*u)-.042*u+.057*v1
    y=.161+.206*v+(.146+.153*v)*u-.101*u*u
    y+=.051*np.sin(pi*u)+.013*np.sin(4.91*time-3*u+side)*u
    folded=vec(x,y,z*side)
    wingphase=.062*np.sin(u*4.31+side+.75*time)
    if h<0 and side<0:
        # Reach up behind both necks. The tips overlap in projection like a
        # half-open fan while the inside of the wing is clear of both heads.
        # Primary lengths rise from the elbow to the leading edge.
        start=vec(-.273+.296*v,.33-.07*v,-.143-.084*v)
        elbow=vec(-.658+.612*v,1.29-.498*v,-.409-.31*v)
        wrist=vec(.246+1.013*v,1.767-.331*v,-.515-.561*v)
        tip=vec(.652+1.419*v+.137*np.sin(pi*v)+.047*np.sin(56*v),
                1.893-.849*v+.187*np.sin(pi*v)+.051*np.cos(v*31),
                -.655-.231*v+.223*np.sin(3.4*v))
        f=u[:,None]
        opened=(1-f)**3*start+3*(1-f)**2*f*elbow+3*(1-f)*f*f*wrist+f**3*tip
        opened[:,1]+=wingphase*u
        reach=S(.018+.368*u,1.,lift)
        fan=mix(folded,opened,reach[:,None])
        phase=.73+.268*u
        size=mix(.039-.019*u,.062+.013*u,reach)
    else:
        # The near wing lifts to counterbalance the long one, the smaller
        # bird remains sheltered under it with its own wings tucked.
        arch=(.296+.126*sin(time*2.3-.71*side)+.351*dip)*(1.-lift) if h>0 else .34+.201*sin(time*1.62)
        f=.272*arch+(.987*lift if h<0 else .057*lift)
        p=vec(.051-.841*u-.229*v+.093*np.sin(v*23)*u,.289+.377*u+.685*v*u+.165*v,
              side*(.198+.438*np.sin(pi*.68*u)+.083*v))
        fan=mix(folded,p,f)
        phase=.29+.343*u
        size=.056-.024*u+(.036*u+.011)*f
    field=fan.reshape(bands,count,3)
    t=np.gradient(field,axis=0).reshape(-1,3)
    s=np.gradient(field,axis=1).reshape(-1,3)
    n=unit(np.cross(t,s))
    # Each primary rolls on its long axis, catching a narrower streak.
    n+=.25*np.cos(v*34.31+u*.86)[:,None]*unit(s)
    brightness=(.911+.19*np.sin(v*31)+.751*u**1.84)*(.918+.16*v)
    if h<0 and side<0:
        # Shadow under the long primaries separates the cheek from the canopy.
        dark=S(-.29,.086,fan[:,0])*S(1.37,.93,fan[:,0])*S(1.831,1.223,fan[:,1])
        brightness*=1.-.571*dark*lift
        brightness+=.61*S(.834,1.,u)
    return buf(fan,n,t,size,brightness,.103+.53*u**2,phase)

def _model(time,h,state):
    O,R,dip,lift,neck,head,tilt=state
    g=np.vstack([shell(),_neck(neck),_face(head,tilt),
                  _fan(time,h,-1,lift,dip),_fan(time,h,1,lift,dip)])
    g[:,:3]=g[:,:3]@R+O
    g[:,3:6]=g[:,3:6]@R
    g[:,6:9]=g[:,6:9]@R
    return g

def _gift(u,h,state):
    # Blue keeps the red petal; red keeps blue. An ascending double spiral
    # trades their screen positions and becomes the orbit above the clouds.
    O,R=state[:2]
    g=V(.291,.222,.287)@R+O
    exit_=S(8.931-.23*h,11.55,u)
    dest=V(.31*h*cos(.28),2.+.268*h*sin(.28),.16)
    anchor=V(.241*h,1.798+.363*h,.859)
    p=curve(exit_,g,g+V(-.513*h,.732,.65),anchor,dest)
    angle=mix(V(-.127*h,.135,.488*h+.15*sin(u*.853)),V(.23,-.34,.38*h),exit_)
    return p,angle,mix(.092,.169,exit_)

def _flock(s,u,h,state):
    g=_model(u,h,state)
    n=len(g)
    (a,b,c,d,e,f,j,k,l,m),(x,y,z,v)=seeds(n,716+h)
    size=g[:,9]
    bright=g[:,10]
    P=g[:,:3]
    opening=1.-S(.015+.413*a,1.173+.622*a,u)
    if u<1.81:
        # A rolling wake. Particles that will become the neck rise first.
        O=state[0]
        th=7.32*d+1.773*u+x*.25
        r=.123+.264*b
        cloud=vec(-h*(1.46*c*c-.137)+.16*z,.296+r*np.cos(th)+.084*y,
                  -.814*c+r*np.sin(th)+.073*v)+O
        cloud[:,1]=np.sqrt(cloud[:,1]**2+.006)
        P=mix(P,cloud,opening[:,None])
        size=mix(size,.022+.024*b,opening)
        bright=mix(bright,.983,opening)
    diss=np.zeros(n)
    if u>9.121:
        # Air catches the red primaries first. Their tips split into the same
        # two families of spirals as the sparks in the distance.
        release=10.121+.669*a-g[:,12]*.954
        life=np.clip((u-release)/np.maximum(.71,11.706-release),0,1)
        diss=S(0.,1.,life)
        th=(diss*3.2-.615*a)+g[:,12]*2.34+.14*x
        rise=vec(-h*(.144+1.87*np.sin(th)+.251*z),2.431+1.643*b,
                 -.722-.926*c+.713*np.cos(th))
        P+=diss[:,None]*rise
        size=size*(1.-.553*diss)*S(1.,.62,life)
    angles=orient(g[:,3:6],g[:,6:9])
    angles=tuple(t+opening*(a*5.+u*k)+diss*(e*3.17+w) for t,k,w in zip(angles,(1.,.746,-.571),(0.,-.83,1.23)))
    petals=s.petals(P,int(h<0),size,379+h,bright=bright,rpy=angles,spread=.036,
                    metal=.28,close=True)
    petals[:,11]=g[:,11]
    return petals

def _camera(s,u,actors,gifts):
    tips=[O+(head+V(.229*cos(p),.229*sin(p),0.))@R
           for O,R,_,_,neck,head,p in actors]
    mean=(tips[0]+tips[1])*.5
    if u<2.927:
        # Sweep through a side wake and turn with the pair. The foreground
        # crest yields focus to the black masks as they become discernible.
        ride(s,u,(0.,-2.292,.157,1.154,-1.007,.364,-.257,43.,.011,.0048,-4.8),
                (.881,-1.686,.294,2.244,-.782,.42,-.173,41.23,.009,.005,-3.),
                (1.83,-.544,.712,3.233,-.192,.688,-.097,37.87,.006,.0031,-.92),
                (2.927,.513,.889,3.46,.061,.719,.041,34.269,.006,.0031,.5))
        focus=mix(gifts[0][0],mean,S(.5,2.165,u))
    elif u<5.854:
        # The arch closes against dark water in a neutral lens, while both
        # screens of fireworks stay at the two edges of the frame.
        ride(s,u,(2.927,.549,.381,3.133,.043,.688,.122,34.77,.004,.0032,1.31),
                (4.124,.162,.568,3.041,0.,.652,.173,32.988,.005,.003,.321),
                (4.987,-.087,.713,2.88,0.,.651,.172,32.31,.006,.003,-.277),
                (5.854,-.381,.457,2.662,-.014,.624,.157,34.371,.005,.003,-1.71))
        focus=mean
    elif u<8.781:
        ride(s,u,(5.854,-1.06,.86,2.487,-.095,.606,.118,34.04,.008,.005,-1.4),
                (6.921,-.303,.218,2.11,-.026,.357,.094,33.11,.01,.006,-.74),
                (7.298,.071,.127,2.368,.011,.421,.061,34.352,.009,.005,-.21),
                (8.02,.727,.243,3.011,.026,.719,-.026,36.372,.007,.0033,.61),
                (8.781,1.03,.322,3.619,.014,.932,-.151,38.141,.005,.003,1.52))
        focus=mix(mean,V(-.203,1.465,-.563),S(7.617,8.963,u))
    else:
        ride(s,u,(8.781,-.529,.236,3.958,.019,.966,-.161,35.709,.005,.003,-.74),
                (9.528,-.318,.533,3.596,-.026,1.007,-.105,36.359,.006,.004,-1.),
                (10.269,.491,1.066,3.071,.024,1.222,.189,39.114,.007,.004,-5.31),
                (10.987,.319,1.777,3.248,.008,1.836,.151,42.31,.004,.003,-10.783),
                (11.708,.03,2.31,3.5,.0,2.,.0,44.,.001,.001,-14.))
        focus=mix(V(.0,.877,-.154),(gifts[0][0]+gifts[1][0])*.5,S(9.012,10.17,u))
        focus=mix(focus,s.at,S(10.89,11.708,u))
    s.focus=float(np.dot(unit(s.at-s.eye),focus-s.eye))
def _keep(s,u):
    # Keep the near breast to the rear of both gilded keepsakes.
    for leaf in s.groups[0][-2:]:
        c=leaf[0]
        z=unit(c[:3]-s.eye)
        for group in s.groups[0][:2]:
            d=group[:,:3]-c[:3]
            w=d@z
            rho=np.linalg.norm(d-w[:,None]*z,axis=1)
            rad=c[3]+group[:,3]
            m=S(rad+.041,rad*.55,rho)*S(-.366,-.181,w)
            group[:,:3]+=z*(m*np.maximum(0.,group[:,3]+.029-w))[:,None]
def birds(s,t):
    u=t-CUTS[0]
    s.fw=2;s.ft=u
    s.power=.962-.121*S(8.553,11.708,u)
    s.gilt=.574+.21*S(7.621,9.348,u)
    s.velvet=.687
    actors=[];gifts=[]
    for h in (1,-1):
        state=_whorl(u,h)
        actors.append(state)
        _flock(s,u,h,state)
        gifts.append(_gift(u,h,state))
        for dt in (.343,1.821):
            O=_body(dt,h)[0]
            s.ring(O[0],O[2],u-dt,.617)
        s.ring(-h*.145,.017,u-6.82-h*.094,1.013)
    for i,(p,angle,r) in enumerate(gifts):
        signed(s,p,1-i,r,angle)
    _camera(s,u,actors,gifts)
    _keep(s,u)
    return s


