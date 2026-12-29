"""A hundred weeks. A single empty frame, bright enamel, then the northern sky."""
from wind import *
from track import ride,path,signed,hearts
import winged,act1,returning,overpass,tide
from flight import bay

def glass(s,blue=1):
    s.vault=blue
    s.sky=V(.005,.013,.042);s.horizon=V(.046,.069,.129)
    s.city=0.;s.metro=0.;s.galaxy=.0;s.eclipse=.0
    s.sun=V(-.097,.4,-.9)
    s.key=(1.16,.72,.47) if blue==1 else (.76,.883,1.04)
    s.rain*=.24;s.moon=.21;s.cold=.51
    s.dust=.348;s.gilt=.36
    return s

def butterfly(s,t,center,size,yaw=.0,bank=0.,pitch=-.15,loose=.0,theta=1.):
    L=V(cos(yaw),0,sin(yaw));D=V(-sin(yaw)*sin(pitch),cos(pitch),cos(yaw)*sin(pitch))
    R=np.stack((L*cos(bank)+D*sin(bank),D*cos(bank)-L*sin(bank),np.cross(L,D)))
    _,_,r,b,m,_=winged._papilio()
    x,y,r0,b0,m0,l=winged._papilio();a=np.abs(x)
    phase=t*theta*7.3+a*1.71
    h=.25+.55*np.sin(phase)
    h*=l<1.5
    Q=np.stack([x*np.cos(h),y+.031*np.sin(4.2*t+4.9*y)*a,a*np.sin(h)+.055*np.sin(x*4.4)+.014*l],1)
    pt=Q@R
    (j,d,c,k,A,B,C,E,G,H),rnd=seeds(len(x),188)
    spread=S(.0,.59,loose-.401*d)
    if loose>0:
        pt+=np.stack([rnd[0]*.39+.16*np.cos(k*6+t),-.65-rnd[1]*.42,rnd[2]*.52],1)*spread[:,None]
    p=pt*size+center
    u=np.stack([-np.sign(x)*np.sin(h),-.18*np.cos(y*6.+3.*a),np.cos(h)],1)
    tang=Q.copy();tang[:,1]+=.24*(l>1.5)
    normals=winged._angles(winged._unit(u@R),tang@R)
    g=s.petals(p,1,size*r*(1.-spread)*1.07,101,bright=b*1.03,spread=.04,rpy=normals,close=True,metal=m)
    g[:,11]=m
def bead(s,p,r=.142):
    signed(s,p,1,r,(.12,.28,.48+.32*sin(1.43*s.t)))
def gallery(s,t):
    glass(s)
    u=t-26.783
    # Enter the building by the gap between two columns, travelling low enough
    # to catch the reflection. The last three metres are focused on the crack.
    a=path(u,[(0.,-.26,.51,-.33),(3.6,-.27,.41,.19),(6.26,.024,.588,.08),
                (9.23,.285,.84,.11),(11.708,.123,.92,.03)])
    radius=.44-.089*S(.0,6.71,u)
    s.crystal=(a,radius,.29*S(7.,11.7,u),.78)
    s.iriBend=.69;s.iriGain=.83
    bead(s,a,.155)
    # Blue is feeling for the seam in a closed sphere. Two grappling arcs never reach inside.
    for i in range(2):
        n=374
        (x,y,z,h,b,c,k,v,j,g),r=seeds(n,90+i)
        spiral=.23*u+.57*S(4.,8.1,u)+i*pi
        theta=spiral+x*(2.63+.37*sin(u))+.096*r[0]
        l=radius+.119+.18*y+.68*x**5+.069*np.sin(x*3.2+t)
        pp=np.stack((np.cos(theta)*l,.729*l*np.sin(theta),.13+.27*np.sin(theta*1.271)+.127*r[1]),1)
        dist=np.linalg.norm(pp,axis=1)
        pp*=np.maximum(1.,(radius+.134)/np.maximum(.03,dist))[:,None]
        # Clear the forward sightline when the camera leans out to one side.
        spin=1.046*S(4.01,7.13,u)*(1.-S(7.44,9.47,u))-.341*S(9.85,11.59,u)
        pp[:,0],pp[:,2]=cos(spin)*pp[:,0]+sin(spin)*pp[:,2],cos(spin)*pp[:,2]-sin(spin)*pp[:,0]
        p=a+pp
        # When the glass touches the lake the water constraint and the sphere
        # meet. Sweep the lower arc towards the lens before it reaches the
        # surface, leaving a continuous channel over the water for the leaves.
        ride_out=S(.364,.14,p[:,1])*S(6.64,5.86,u)
        depth=a[2]+radius+.112+.174*y+.033*np.cos(5.*x+t)
        p[:,2]+=ride_out*np.maximum(0.,depth-p[:,2])
        p[:,1]=np.maximum(.053,p[:,1])
        s.composed=True
        s.petals(p,0,.045*(.67+.5*z)*S(1.,.87,x),90+i,bright=.96,spin=.28,metal=.21)
        s.composed=False
    s.guards=[[*a,radius+.02]]
    for i in range(6):s.ring(a[0],a[2],u-1.07*i,.42)
    ride(s,u,(0.,-2.61,1.52,5.92,-.26,1.99,-2.92,44.,.006,.003,4.,12.7),
      (2.94,-.67,.413,5.74,-.26,1.26,-2.83,41.,.009,.004,.0,10.3),
      (5.3,1.83,.18,3.437,.0,.821,-.5,37.,.006,.003,-3.,3.85),
      (7.26,1.913,1.289,1.79,.0,.68,.0,35.,.012,.004,1.1,2.28),
      (9.29,.31,1.09,1.91,.29,.84,.09,34.,.014,.006,2.5,1.77),
      (11.708,-.168,.89,.856,.123,.92,.03,36.,.014,.005,-.3,.85))
    return s

def refusal(s,t):
    bay(s,.18,.09)
    u=t-38.491
    f=S(.0,3.98,u)
    close=S(3.01,4.22,u)
    p=V(-.27-.39*S(3.,5.21,u),.052,.0)
    s.rose(p,0,.918-.422*close,turn=.53*u,n=420,openness=1.-close)
    ctr=V(.67-.95*f+.63*close,.981-.351*f+.76*close,.027)
    butterfly(s,t,ctr,.61,.46-.78*f,.17-.41*f,-.28,0.,.79)
    signed(s,ctr+V(.0,.0,.165),0,.052,(.31,.21,-.33))
    # As red descends the petals at the edge of the blue flower fold shut. A lost opportunity.
    s.ring(-.22,.0,u-3.)
    s.ring(-.22,.0,u-3.23)
    ride(s,u,(0.,.38,.76,1.45,.693,1.02,.0,36.,.011,.005,-3.),
       (2.,-.39,.66,2.53,.0,.62,.01,34.,.009,.004,2.8),
       (3.4,-.722,1.219,2.672,-.228,.454,.02,34.,.008,.005,3.6),
       (5.854,.87,1.07,2.37,.21,.69,.13,35.,.011,.006,2.6))
    return s

@lru_cache(None)
def crescent():
    rings=[]
    for j in range(13):
        v=j/12.;r=.746+.30*v
        u=np.linspace(-1.354,1.354,58+j*2)
        rings.append(np.stack([np.sin(u)*(.94+.14*v),-np.cos(u)*(.548+.408*v)+.119*(1.-v),
            .26*np.sin(v*pi)*np.cos(u),u,np.full(len(u),v)],1))
    return np.concatenate(rings).T
def promise(s,t):
    u=t-62.19
    bay(s,1.,.73)
    s.fw=1;s.ft=u;s.sky=V(.001,.004,.022);s.horizon=V(.034,.019,.043)
    s.moon=0.;s.sun=V(-1.,.17,.0);s.dust=.08
    s.gilt=.54;s.power=.91
    x,y,z,a,b=crescent()
    n=len(x)
    (g,h,j,k,r,p,d,e,c,w),rnd=seeds(n,24)
    # The cradle tips under the weight of its passenger and tips back on release.
    alpha=.17*sin(u*1.69)+.31*S(3.,4.1,u)-.67*S(5.,7.,u)+.36*S(7.2,9.38,u)
    R=np.array([[cos(alpha),sin(alpha),0],[-sin(alpha),cos(alpha),0],[0,0,1.]])
    center=V(.17*sin(.85*u),1.44+.294*sin(u*1.46),.0)
    do=S(.04,2.62,u-g*1.1)
    leave=S(7.48,10.89,u-g)
    ang=g*tau+u*.91
    target=np.stack([x,y,z],1)@R
    alt=np.stack([-1.71-.62*r+.33*np.cos(ang),-.73+.69*np.sin(ang),.22*rnd[1]],1)
    # Open outwards. Contracting chords would pass through the butterfly.
    length=np.linalg.norm(target[:,:2],axis=1)
    theta=np.arctan2(target[:,1],target[:,0])
    th=theta+leave*(1.05*theta+1.65*u-12.1)
    ring=mix(length,1.14+.23*r,leave)
    opening=np.stack([np.cos(th)*ring,np.sin(th)*ring,mix(target[:,2],-.83*r,leave)],1)
    q=mix(alt,opening,do[:,None])
    pos=q+center
    size=.042+.014*np.sin(pi*b)
    s.petals(pos,0,size*(1.-.243*leave),24,bright=1.17,metal=.36,close=True,spread=.09,
             rpy=((1.-do)*k*4.+leave*h,-.28+.87*b,a+alpha+leave*r))
    seat=center+V(.04,-.072,.12)@R
    D=V(.842,1.749,.18)
    ct=mix(D,seat,S(.18,3.41,u))
    rel=S(6.68,9.16,u)
    ct=mix(ct,center+V(.0,.01,-.18),rel)+V(.213*rel,.27*rel,0.)*sin(2.07*u)
    ct[1]+=.13*(1.-do.mean())*sin(u*5.)
    butterfly(s,t,ct,.396-.10*rel,.21*cos(u),.22*sin(1.25*u),-.16,.99*S(9.16,11.243,u),.71)
    bead(s,ct+V(.0,.0,.109),.057+.14*S(9.36,11.46,u))
    for j0 in [1.28,4.7,6.31,8.13]:s.ring(.0,.0,u-j0,.67)
    ride(s,u,(0.,.49,.31,2.43,.74,1.71,.13,34.,.009,.004,-4.5),
      (2.6,-.424,.643,4.13,.17,1.16,.0,39.,.003,.002,-1.66),
      (4.3,-1.707,.83,4.01,-.13,1.23,.0,42.,.002,.002,3.5),
      (6.22,.015,1.03,5.46,-.11,1.71,.0,39.,.002,.001,3.8),
      (8.67,1.08,1.38,3.9,.02,1.491,.0,38.,.003,.003,-4.),
      (10.173,.45,1.71,2.53,-.068,1.55,.0,37.,.005,.002,-6.),
      (11.425,-.343,1.26,1.135,-.173,1.185,-.12,42.,.004,.002,5.))
    s.at=mix(s.at,ct,S(8.3,11.44,u))
    return s

def garden(s,t):
    tide.drift(s,t)
    s.trails=[];bay(s,.37,.21)
    s.horizon=V(.94,.373,.183);s.sky=V(.163,.036,.097)
    s.sun=V(-.214,.116,-1.);s.vista=1.;s.gilt=.52;s.dust=.39
    s.key=(1.,.73,.43);s.cold=.22
    for i in range(49):
        v=i*2.399963
        r=1.26+.44*sqrt(i)
        x,z=r*cos(v),r*sin(v)
        if z>0. and abs(x)<1.14:continue
        s.rose((x,.032+.012*sin(i+.6*t),z),i%2,.231+.099*cos(2.14*i),(.13*sin(v),1.,-.12*cos(v)),turn=i+.039*t,
               openness=.722+.242*sin(.39*t+i),n=14,bright=.63)
    return hearts(s)

def reel(s,t,old):
    if t<38.491:return gallery(s,t)
    if t<44.345:return refusal(s,t)
    if t<58.98:
        s=old(t)
        s.trails=[]
        return glass(s)
    if t<62.19:return old(t)
    if t<73.615:return promise(s,t)
    if t<79.469:return old(t)
    if t<91.177:return garden(s,t)
    if t<123.374:return old(t)
    if t<132.155:
        s=old(t);s.trails=[]
        return glass(s,2)
    if t<143.863:
        import lakebirds
        lakebirds.birds(s,t)
        bay(s,1.,.84);s.sky=V(.002,.003,.017);s.horizon=V(.032,.061,.106)
        s.moon=.02;s.dust=.17
        s.sun=V(-.48,.205,-1.)
        if t>142.02:
            h=S(142.02,143.862,t)
            s.vista=1.-h;s.galaxy=.462+.59*h;s.dust=.21
            s.moon*=1.-h
        return s
    if 196.549<=t<219.965:return migration(old(t),t)
    return old(t)

def migration(s,t):
    # Stay in the same take. The flower opens and the memory passes once
    # across the distant water, travelling on the opposite side of the focus.
    e=s.ex
    bay(s,.984-.238*S(210.,218.,t),.64)
    s.moon=.0;s.sun=V(-.621,.21,-1.);s.trails=[];s.ex=e
    s.key=V(.979,.772,.614)
    s.dust*=.54
    s.crown=.0
    if 202.08<t<210.98:
        s.groups[1]=[]
        u=t-206.533
        x=1.87*u+.054*u**3
        y=1.038+1.496*np.exp(-.121*u*u)
        bank=-.195*u*np.exp(-.14*u*u)
        eye=V(x,y,-2.84+.153*cos(u))
        rot=np.array([[cos(bank),sin(bank),0.],[-sin(bank),cos(bank),0.],[0.,0.,1.]])
        k=1.192
        P,r,b,m,ang=winged._swim((V(.0,.0,.0),rot),u+6.61)
        q=s.petals(eye+k*P,0,k*r,362,bright=1.32*b,rpy=ang,spread=.031,metal=m,close=True)
        q[:,11]=m
        # Here the passenger takes the lead. The whale follows her out of frame.
        go=S(-.58,1.54,u)
        approach=1.-S(-2.32,-.52,u)
        loc=V(.37+1.26*go+.76*approach,.858+.25*go+.364*approach+.075*cos(u*5.)*(go+approach),.06)
        butterfly(s,t,eye+k*loc@rot,.623,.266*sin(2.03*u),bank+.18*sin(u*2),-.23,.0,.723)
    return s

