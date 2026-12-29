"""借形 • 鲸背停蝶。Each petal flies all the way into its assigned place.
Local +X is the swimming direction. The butterfly carries its own moving frame.
"""
from wind import V,Shot,curve,S,mix,seeds,tau,pi,sin,cos,np,lru_cache
from track import path,signed
from vow import plume

CUTS=[0.,3.367,6.294,9.221,12.148,15.075]

def _unit(v):
    return v/np.maximum(1.e-9,np.linalg.norm(v,axis=-1,keepdims=True))

def _angles(n,T):
    az=np.arctan2(n[:,0],n[:,2])
    el=np.arcsin(np.clip(n[:,1],-1.,1.))
    x=np.stack([np.cos(az),az*0,-np.sin(az)],1)
    y=np.cross(n,x)
    rot=np.arctan2(-(T*x).sum(1),(T*y).sum(1))
    return az,el,rot

def _edge(*pts):
    return curve(np.arange(64)/64,*pts)
def _lattice(poly,dx):
    a,b=poly.min(0);c,d=poly.max(0)
    x,y=np.meshgrid(np.arange(a,c,dx),np.arange(b,d,dx*.864))
    x[::2]+=dx*.5
    x=x.ravel();y=y.ravel()
    keep=np.zeros(len(x),bool);dist=np.full(len(x),1.e5)
    for (u,v),(w,h) in zip(poly,np.roll(poly,-1,axis=0)):
        keep^=((v>y)!=(h>y)) & (x < u+(w-u)*(y-v)/(h-v+1e-11))
        t=np.clip(((x-u)*(w-u)+(y-v)*(h-v))/((w-u)**2+(h-v)**2+1.e-12),0,1)
        dist=np.minimum(dist,(x-u-(w-u)*t)**2+(y-v-(h-v)*t)**2)
    return x[keep],y[keep],np.sqrt(dist[keep])

@lru_cache(None)
def _papilio():
    # Separate upper sail and scalloped hindwing. The streamer springs from
    # the third scallop, narrowing almost to a single row at its far end.
    fore=np.vstack([_edge(*p) for p in [
        ((.012,.065),(.127,.296),(.436,.526),(.67,.531)),
        ((.67,.531),(.723,.523),(.639,.361),(.646,.302)),
        ((.646,.302),(.636,.189),(.568,.216),(.583,.111)),
        ((.583,.111),(.498,.116),(.556,.041),(.447,.023)),
        ((.447,.023),(.321,-.025),(.126,-.059),(.019,-.031)),
        ((.019,-.031),(.014,.022),(.012,.065))]])
    aft=np.vstack([_edge(*p) for p in [
        ((.011,-.031),(.163,-.072),(.418,.022),(.467,-.036)),
        ((.467,-.036),(.553,-.125),(.463,-.17),(.471,-.23)),
        ((.471,-.23),(.357,-.248),(.467,-.31),(.357,-.329)),
        ((.357,-.329),(.296,-.412),(.398,-.503),(.36,-.669)),
        ((.36,-.669),(.254,-.606),(.325,-.428),(.199,-.368)),
        ((.199,-.368),(.111,-.405),(.148,-.287),(.085,-.29)),
        ((.085,-.29),(.022,-.273),(.029,-.063),(.011,-.031))]])
    data=[]
    for j,p in enumerate((fore,aft)):
        x,y,d=_lattice(p,.0284)
        th=np.arctan2(y,x)
        rib=np.abs(np.sin(15*th+.727*np.sin(x*4.)+j*.33))
        spot=np.sqrt(((x-(.495 if not j else .287))/.078)**2+((y-(.282 if not j else -.223))/.069)**2)
        bead=(d>.025)&(d<.066)&(np.cos(38*th)>.17)
        dark=np.maximum((d<.021)*.74,(rib<.224)*.52)
        bright=(1.29+.24*np.sin(6*x+7*y))*(1.-dark)
        bright=np.where(spot<1.21,.193,bright)
        ring=((spot>.546)&(spot<.96))|bead
        bright=np.where(ring,2.34,bright)
        metal=np.where(ring,.96,.067)
        for side in (-1,1):
            data.append(np.stack([x*side,y,(.0215-.003*dark),bright,metal,x*0+j],1))
    # From an indigo-black abdomen to a ruby head and golden antenna tips
    for j in range(3):
        u=np.arange(29)/28
        v=tau*j/3.
        y=-.235+.397*u
        x=.021*cos(v)*np.sin(pi*u)**.67
        data.append(np.stack([x,y,.013+.012*np.sin(pi*u),.259+.21*(np.cos(u*35)>0),0*u+.24,0*u+2+.027*sin(v)],1))
    for side in (-1,1):
        u=np.linspace(0,1,14)
        data.append(np.stack([side*(.008+.115*u**1.63),.157+.18*u-.031*u**6,
          .008+.008*u**8,.43+2.1*u**10,.82+0*u,0*u+3],1))
    # Six short gold filaments, folded along the abdomen in flight.
    for side in (-1,1):
        for i in (-1,0,1):
            u=np.linspace(0,1,8)
            data.append(np.stack([side*(.016+.049*u),.074*i-.054*u,
                .010-.003*u,.547+.25*u,.56+.22*u,4.+u],1))
    return np.concatenate(data).T

def _whale_frame(t):
    # Follow-through propagates backwards along the whale. An actual change
    # in pitch carries the passenger up, before the head levels off.
    return path(t,[
        (0.,-1.42,.182,-.39,.04,-.23),
        (2.6,-1.09,.206,-.26,.123,-.23),
        (3.67,-.905,.302,-.183,.328,-.193),
        (4.42,-.63,.763,-.08,.493,-.154),
        (5.54,-.314,1.134,.018,.198,-.05),
        (6.39,-.172,1.025,.093,.058,.021),
        (7.39,.009,.804,.037,-.024,.131),
        (8.56,.219,1.008,-.113,.051,.216),
        (9.41,.36,.973,-.216,.034,.286),
        (10.81,.567,.841,-.328,-.057,.26),
        (12.1,.71,.879,-.339,.027,.103),
        (13.51,.739,.682,-.22,-.073,-.108),
        (15.075,.519,.544,-.17,-.132,-.173)])
def _rot(t):
    x,y,z,pitch,yaw=_whale_frame(t)
    ex=V(cos(yaw)*cos(pitch),sin(pitch),-sin(yaw)*cos(pitch))
    ey=V(-cos(yaw)*sin(pitch),cos(pitch),sin(yaw)*sin(pitch))
    ez=V(sin(yaw),0,cos(yaw))
    return V(x,y,z),np.stack([ex,ey,ez],0)

def _in(p,A):
    c,R=A
    return np.asarray(p)@R+c

def _profile(x):
    # Blue humpback. Broad rostrum, rounded lower jaw, narrow caudal peduncle.
    q=np.maximum(0,x-.433)/.861
    r=(.372-.296*S(.333,-1.397,x))*np.maximum(0,1-q**2)**.51
    y=.031-.038*S(.391,1.287,x)-.109*S(-.316,-1.356,x)
    w=r*(1.044+.083*S(.795,1.27,x))
    return y,r,w

@lru_cache(None)
def _cetacean():
    rows=[]
    def add(x,y,z,r,b,m,key,nx,ny,nz):
        rows.append(np.stack(np.broadcast_arrays(x,y,z,r,b,m,key,nx,ny,nz),1))
    for j,x in enumerate(np.linspace(-1.482,1.291,59)):
        y,r,w=_profile(x)
        dy,dr,dw=(_profile(x+.001)[i]-_profile(x-.001)[i] for i in range(3))
        count=max(8,round(tau*r/.0555))
        a=tau*(np.arange(count)+.5*(j%2))/count
        c=np.cos(a);h=np.sin(a)
        nx=(-dy*c-dr*c*c-dw*h*h)/.002
        # Silver throat with pleated grooves. A dark smiling lip and the
        # patch above the pectoral carve the face out of the blue scales.
        throat=S(-.193,-.564,c)
        b=.716+.38*(1-c)+1.137*throat*(.67+.33*np.cos(a*23.)**4)
        lip=np.abs(c+.145+.131*S(.707,1.25,x))
        b*=1.-.852*S(.164,.038,lip)*S(.405,.581,x)
        b*=1.-.41*S(.45,.954,c)
        b+=.66*np.exp(-((x+.63)/.313)**2)*S(.552,.94,c)
        add(x,y+r*c,w*h,.0415+.0024*c,b,.076+.15*throat,0,nx,c,h)
    # Caudal flukes sculpted in plan view, with swept tips and a notch.
    x,z=_lattice(np.vstack([_edge(*p) for p in [
       ((-1.372,0),(-1.449,.294),(-1.817,.624),(-2.092,.716)),
       ((-2.092,.716),(-2.029,.412),(-1.853,.158),(-1.762,.083)),
       ((-1.762,.083),(-1.724,.026),(-1.76,0)),((-1.76,0),(-1.372,0))]]),.041)[:2]
    for k in (-1,1):
        add(x,-.075+.071*np.sin(6.51*z),k*z,.0322,.9+.92*z+.36*np.sin(z*23+6*x),.243,1,0,1,0)
    # Extended, tapering pectorals. The leading edge has large tubercles.
    for k in (-1,1):
        v,r,d=_lattice(np.vstack([_edge(*p) for p in [
            ((.0,-.104),(.223,-.21),(.887,-.131),(.996,-.034)),
            ((.996,-.034),(1.078,.067),(.222,.241),(.0,.109)),
            ((.0,.109),(.0,-.104))]]),.044)
        add(.361-.817*v+r,-.084-.456*v+.094*v*v-.146*r,
            k*(.339+.395*v+.102*np.sin(pi*v)+.346*r),.036,
            .946+1.296*v+.506*(d<.042),.181,k*2,-.266,.61,.75*k)
    x,y=_lattice(np.vstack([_edge(*p) for p in [
        ((-.777,.103),(-.567,.343),(-.723,.449),(-.733,.452)),
        ((-.733,.452),(-.421,.402),(-.339,.308),(-.132,.249)),
        ((-.132,.249),(-.777,.103))]]),.041)[:2]
    add(x,y,0,.034,.891,.176,3,0.,0.,1.)
    for k in (-1,1):
        for r,count,b,offset in ((.05,17,1.12,.023),(.029,11,.032,.033),(.011,5,.035,.042)):
            a=np.arange(count)*tau/count
            x=.672+r*np.cos(a)
            y=.05+.77*r*np.sin(a)
            y0,h,w=_profile(x)
            z=k*(w*np.sqrt(1-((y-y0)/h)**2)+offset)
            add(x,y,z,.0155,b,.012,4,.211,.06,k)
        add(np.array([.687]),.062,.423*k,.0099,4.11,.78,4,.198,.091,k)
    return np.concatenate(rows).T

def _swim(A,t):
    x,y,z,r,b,m,j,nx,ny,nz=_cetacean()
    # A travelling flexion: the tail rolls into a fan on the upstroke.
    st=S(-.11,-1.846,x)
    phase=2.328*t+2.616*x
    roll=st*(.809+.312*np.cos(phase-.42))
    c=np.cos(roll);h=np.sin(roll)
    pectoral=np.maximum(.0,np.minimum(1.,(np.abs(z)-.336)*2.281))*(np.abs(j)==2)
    flap=.242*pectoral*np.sin(t*2.28+.72*x+.416*np.sign(j))
    P=np.stack([x+.096*st*np.sin(phase),c*y+h*z+st*.281*np.sin(phase)+flap,
                c*z-h*y+.126*st*np.cos(phase)],1)
    N=np.stack([nx-.326*st*np.cos(phase)*ny,c*ny+h*nz,c*nz-h*ny],1)
    tangent=np.stack([-1+x*0,.281*st*np.cos(phase),.51*pectoral*np.sign(j)],1)
    R=A[1]
    return _in(P,A),r,b,m,_angles(_unit(N@R),tangent@R)

def _flight(t,A):
    # Once perched the insect is carried in the whale's frame. The central
    # keel touches first, followed by a small balancing beat of the sails.
    stationary=S(6.24,7.541,t)-S(10.916,11.968,t)
    dock=_in((.359,.479,.024),A)
    B=path(t,[
       (0.,.173,.61,.19),(.761,.335,.915,.095),(1.666,.667,1.156,.111),
       (2.721,.798,1.232,-.208),(3.591,.729,1.349,-.283),
       (4.461,.858,1.827,-.163),(5.583,.499,2.004,.127),
       (6.113,.191,1.954,.196),(7.413,.246,1.254,.124),
       (10.937,1.046,1.416,-.162),(11.94,1.223,1.567,.039),
       (12.878,1.263,1.481,.313),(14.341,.717,.871,.096),(15.075,.62,.79,-.04)])
    pitch=-.263+.157*cos(t*4.289)
    yaw=.313*sin(1.868*t)-.167
    pitch=mix(pitch,-1.461,stationary)
    yaw=mix(yaw,-1.187,stationary)
    L=V(cos(yaw),0.,sin(yaw))
    D=V(-sin(yaw)*sin(pitch),cos(pitch),cos(yaw)*sin(pitch))
    N=np.cross(L,D)
    bank=(-.157+.284*sin(t*2.051))*(1.-stationary)
    R=np.stack((L*cos(bank)+D*sin(bank),D*cos(bank)-L*sin(bank),N))
    loft=.217*S(3.91,4.669,t)*S(7.424,6.471,t)
    return mix(B,dock,stationary)+V(0.,loft,0.),R,stationary

def _flutter(t,B):
    O,R,rest=B
    x,y,r,b,m,j=_papilio()
    a=np.abs(x)
    h=np.sign(x)
    u=8.75*t-1.61*a+.828*y-.36*(j==1)
    theta=.245+.562*np.sin(u)
    theta=mix(theta,1.124+.094*sin(t*5.381)-.369*S(8.2,8.88,t)*S(9.721,9.08,t),rest)
    theta*=j<1.5
    iy=(j==1)
    depth=.046*np.sin(5*a+y*3)-.046*iy+.029*(j>1.5)
    depth+=np.where((j>1.5)&(j<2.5),j-2.,0.)
    scale=.977-.307*S(3.11,5.346,t)+.102*S(10.913,12.142,t)
    P=np.stack([x*np.cos(theta),y+.023*np.sin(4.8*t+5.*y)*a,
                a*np.sin(theta)+depth+.011*np.sin(9*x+13*y+t)*a],1)
    N=np.stack([-h*np.sin(theta),-.128*np.cos(y*7.+3*a),np.cos(theta)],1)
    T=np.stack([x*np.cos(theta),y+.26*(j>1.5),a*np.sin(theta)],1)
    world=O+P@R*scale
    if rest>0:
        A=_rot(t)
        f=j>=4
        d=(j[f]-4.)[:,None]
        toe=world[f]+np.sign(x[f])[:,None]*R[0]*.037
        toe=(toe-A[0])@A[1].T
        base,height,width=_profile(toe[:,0])
        toe[:,1]=base+height*np.sqrt(np.maximum(0.,1.-(toe[:,2]/np.maximum(width,.01))**2))+.017
        reach=world[f]+.46*(np.sign(x[f])*d[:,0])[:,None]*R[0]*.084
        reach=mix(reach,_in(toe,A),d*d)
        world[f]=mix(world[f],reach,S(.643,1.,rest))
    return world,r*scale,b,m,_angles(_unit(N@R),T@R)

def _shoal(P,col,t):
    n=len(P)
    (a,b,c,d,e,f,g,h,j,l),(xx,yy,zz,v)=seeds(n,328+col)
    if col:
        # The two rolls open from a red crescent on the water. Corresponding
        # ranks on left and right carry over into the two forewings.
        px,py,_,_,_,kind=_papilio()
        side=np.where(px>=0,1,-1)
        u=np.clip(.13+.989*np.abs(px)+.16*a+.12*py,0.,1.)
        q=u*5.74+1.961*t+2.411*py+.34*xx
        width=.142+.43*u
        x=.142+side*(.411*u+width*.397*np.sin(q))+.041*zz
        y=.517+.246*u+.525*width*np.cos(q)+.067*yy
        z=.181+width*.61*np.sin(q)+.054*zz
        m=S(.107+.632*u+.193*b,1.05+.907*u+.223*b,t)
        startR=.011+.011*e
    else:
        px=_cetacean()[0]
        u=(px+2.1)/3.4
        q=9.161*u+.886*t+np.floor(a*3)*2.0944+xx*.291
        x=-2.851+2.813*u+.153*yy+.103*t
        y=.211+(.105+.177*u)*np.sin(q)+.086*xx
        z=-.399+(.146+.368*u)*np.cos(q)+.161*zz
        y=.024+np.sqrt(y*y+.0015)
        m=S(3.286-1.562*u+.277*a,5.062-1.359*u+.301*a,t)
        startR=.019+.015*g
    Q=np.stack([x,y,z],1)
    sweep=np.stack([np.sin(q),np.sin(q*.61+1.4),np.cos(q)],1)
    return mix(Q,P,m[:,None])+.336*(m*(1.-m))[:,None]*sweep,m,startR

@lru_cache(None)
def _ranks(n,col):
    # Preserve exactly 430 leaves as the ranks of the rain shot. The other
    # scales peel away into thin, widely spaced ribbons.
    ids=np.random.default_rng(819+col).permutation(n)
    x=(_papilio() if col else _cetacean())[0]
    keep=ids[:430]
    return keep[np.argsort((2*col-1)*x[keep])],ids[430:]

def _unwind(t,g,col):
    # Reuse the very same ranks and angular velocities as the next setup.
    p=Shot(t)
    side=1-2*col
    center=(V(.62,.79,-.04) if col else V(-.654,.78,.05))
    plume(p,col,center,side,t,22+col,scale=1. if col else .97)
    target=p.groups[1][0]
    stay,leave=_ranks(len(g),col)
    (a,b,c,d,e,f,h,j,k,l),(xx,yy,zz,v)=seeds(len(g),214+col)
    # A travelling break, from the fluke to the rostrum and down each
    # forewing. Adjacent ranks share a streamline before separating.
    x,y=(_papilio() if col else _cetacean())[:2]
    v=(x+.706)/1.414 if col else (x+2.12)/3.436
    delay=.753*(1.-np.abs(v*2.-1.) if col else v)+.247*b
    u=S(12.132+.847*delay,14.46+.518*delay,t)
    q=7.31*v+2.554*y+1.783*t+.536*xx
    halo=V(.682,.616,.522)
    direction=np.stack([np.cos(q),np.sin(q),np.cos(3.274*v+1.12*xx+.967*t)],1)*halo
    # The sweep lifts at the spine and rolls outwards before the rain comes.
    aim=center+direction+V(-1.*side,.23,0)*(.7*h+.3*np.abs(v*2.-1.))[:,None]
    aim[stay]=target[:,:3]
    h1=u[:,None]
    g[:,:3]=mix(g[:,:3],aim,h1)+2.84*h1*(1.-h1)*direction
    g[:,1]=np.maximum(g[:,1],.035)
    f2=S(12.477+.638*delay,14.388+.608*delay,t)
    g[leave,3]*=1.-f2[leave]
    g[leave,4:7]+=u[leave,None]*np.stack([2.51*c,3.112*a-1.3,5*b],1)[leave]
    g[stay,3:]=mix(g[stay,3:],target[:,3:],u[stay,None])
    g[stay,:3]=mix(g[stay,:3],target[:,:3],S(14.86,15.033,t))

def _place(s,t,col,shape):
    P,r,b,metal,rot=shape
    n=len(P)
    forming=t<(2.524 if col else 5.485)
    if forming:
        P,f,r0=_shoal(P,col,t)
        (a,c,d,e,h,j,k,l,m,o),_=seeds(n,42+col)
        rot=tuple(angle+(1-f)*(2.681*(v-.5)+t*w) for angle,v,w in zip(rot,(c,h,o),(.68,.387,-.918)))
        r=mix(r0,r,f)
        b=mix(.985,b,f)
    g=s.petals(P,col,r,362+col,bright=b,rpy=rot,spread=.035,metal=metal,close=True)
    g[:,11]=metal
    if t>=12.132:_unwind(t,g,col)
    return g

def _presents(s,t,A,B):
    perch=B[0]
    red=perch+V(-.056,.012,.092+.124*S(1.0,.0,t))
    blue=_in((.839,.033,.454),A)
    dstR=_in((-.083,.104,.498),A)
    r=S(8.054,9.786,t)
    b=S(9.39,11.423,t)
    R=mix(red,dstR,r)+4*r*(1-r)*V(-.173,.062,.133)
    D=mix(blue,perch+V(.086,.026,.212),b)+4*b*(1-b)*V(.061,.195,.219)
    R=mix(R,V(-.614,.793,.463),S(12.226,14.99,t))
    send=S(12.189,14.916,t)
    D=mix(D,V(.5,.87,.35),send)+V(0.,.019,.418)*sin(pi*send)
    # The two objects have the distinctive crescent of every later close-up.
    rs=.036+.058*(1.-S(.116,1.22,t))+.071*S(8.011,9.367,t)+.011*S(12.01,14.7,t)
    ds=.046+.061*S(9.405,10.378,t)
    a=S(12.628,14.967,t)
    signed(s,R,1,rs,mix(V(-.187+.421*r,.117+.392*sin(pi*r),-.374+2.192*r),V(.21,.23,.52),a))
    signed(s,D,0,ds,mix(V(.198-.566*b,-.273+.382*b,.151-2.084*b),V(.16,.21,-.9),a))
    return R,D

def _camera(s,t,B,A,red,blue):
    if t<3.367:
        # Start close enough to see the gold seam. Leave the two rolls of
        # dispersing petals in front of the lens as the camera finds the wings.
        e=path(t,[(0.,-.114,.484,1.023,33.1,3.),(.644,-.161,.87,1.719,34.4,2.),
            (1.466,.51,1.489,2.539,35.564,.71),(2.283,1.203,1.522,2.433,35.677,-.77),
            (3.367,1.261,1.064,2.462,35.393,-2.21)])
        at=mix(red,B[0],S(0.,.72,t))+V(-.372,-.18,0.)*S(2.428,3.462,t)
        at[1]-=.033*S(.876,1.447,t)*S(2.614,1.837,t)
        at[1]+=.057*S(1.889,2.355,t)*S(2.873,2.411,t)
        focus=mix(red,B[0],S(.16,1.12,t))
        s.look(e[:3],at,e[3],.011,.0051,e[4])
    elif t<6.294:
        e=path(t,[(3.367,-1.136,.212,3.447,-.347,.756,-.112,35.2,-2.214),
            (4.404,-.341,.43,4.279,-.502,1.268,-.11,35.51,-1.02),
            (5.615,.881,.86,5.115,-.681,1.337,.095,34.226,.316),
            (6.294,1.303,1.273,4.779,-.59,1.304,.07,33.844,1.476)])
        s.look(e[:3],e[3:6],e[6],.007,.0056,e[7])
        focus=_in((.44,.128,.243),A)
    elif t<9.221:
        e=path(t,[(6.294,1.737,2.617,3.892,.06,32.564,2.78),
            (7.449,1.113,2.109,3.147,.423,31.339,.91),
            (8.214,.218,1.736,2.359,.671,30.33,-.37),
            (9.221,-.411,1.679,1.986,.673,31.,-1.414)])
        at=mix(A[0]+V(-.063,.14,0),B[0],e[3])
        at=mix(at,red,.347*S(8.12,9.221,t))
        focus=mix(B[0],red,S(8.09,9.14,t))
        s.look(e[:3],at,e[4],.009,.0057,e[5])
    elif t<12.148:
        e=path(t,[(9.221,.17,1.459,1.739,33.54,-1.38),
            (10.111,.779,1.281,1.769,33.28,-.29),
            (11.45,1.747,1.64,1.981,34.61,1.51),
            (12.148,2.063,1.789,2.241,35.731,2.32)])
        v=S(9.317,10.622,t)
        at=mix((red+blue)*.5,B[0],.279+.232*v)+V(0.,.099+.034*S(9.975,9.58,t),0.)
        focus=mix(red,blue,S(9.447,10.284,t))
        s.look(e[:3],at,e[3],.014,.0058,e[4])
    else:
        e=path(t,[(12.148,1.623,1.097,3.758,.351,1.071,-.109,33.91,1.674),
            (13.493,.81,1.716,4.168,.093,.906,.0,36.113,.24),
            (14.319,.311,1.404,3.681,-.083,.829,.02,35.147,-1.),
            (15.075,-.07,1.09,3.14,-.16,.781,.0,34.,-2.)])
        s.look(e[:3],e[3:6],e[6],.01,.004,e[7])
        focus=mix((red+blue)*.5,s.at,S(14.07,15.075,t))
    s.focus=float((focus-s.eye)@_unit(s.at-s.eye))

def _clear(s,t):
    # Carve a little breathing room for the two signed leaves. The body,
    # sails and landing legs retain their original spacing away from the gifts.
    weight=1.-S(14.478,15.056,t)
    if weight<=0:return
    for mark in s.groups[0][-2:]:
        x=mark[0]
        axis=_unit(x[:3]-s.eye)
        for group in s.groups[0][:2]:
            d=group[:,:3]-x[:3]
            z=d@axis
            tangent=d-z[:,None]*axis
            rho=np.linalg.norm(tangent,axis=1)
            extent=x[3]+group[:,3]+.008
            gap=weight*S(extent+.031,extent*.61,rho)*S(-.205,-.112,z)
            depth=group[:,3]+.007+.24*x[3]
            shift=np.maximum(.0,depth-z)*gap
            group[:,:3]+=axis*shift[:,None]
def opening(s,t):
    A=_rot(t);B=_flight(t,A)
    _place(s,t,0,_swim(A,t))
    _place(s,t,1,_flutter(t,B))
    R,D=_presents(s,t,A,B)
    _camera(s,t,B,A,R,D)
    _clear(s,t)
    s.power=1.041-.131*S(13.,15.075,t)
    s.gilt=.34-.16*S(13.,15.075,t)
    s.velvet=.798-.218*S(13.,15.075,t)
    for x,z,h,j in ((.28,.179,-.083,.54),(-.776,-.204,1.68,.58),(-.213,.03,3.16,1.207),
                    (-1.188,.186,4.26,.878),(-1.83,.16,5.046,1.43),(.236,-.12,7.324,.581)):
        s.ring(x,z,t-h,j)
    if 3.22<t<5.886:
        u=(t-3.22)/2.666
        s.splash=((-1.07,0.,-.183),1.13,u,.813*S(0.,.143,u)*S(1.,.685,u))
        s.iriGain=.948
    return s





