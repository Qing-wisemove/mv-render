"""离散 · 第一次回应。A harp built from tapered ranks of ordinary petals.
The strings interpolate between real pins. Absolute time in, no retained state.
"""
from wind import V, S, mix, np, tau, pi, sin, cos, seeds, curve, lru_cache
from track import path,ride
CUTS=[38.491,41.418,44.345,47.272,49.18]
_COUNT=22
_X=np.linspace(.096,.897,_COUNT)
# Quantize in global picture time only. The contact and camera paths are
# evaluated continuously, including all fractional shutter samples.
_FPS=48
_onsets=np.array([41.431,41.620,41.765,41.982,42.162,42.332,42.536,42.715,
                  42.890,43.080,43.254,43.441,43.618,43.803,43.985,44.357,
                  44.731,44.903,45.090,45.250,45.472,45.818])
_beats=np.array([38.492,39.228,39.962,40.692,41.431,42.162,42.890,43.618,
                 44.357,45.090,45.818,46.552,47.282,48.008,48.751])
TOUCH_FRAMES=np.rint(_onsets*_FPS).astype(np.int64)
TOUCH_SECONDS=TOUCH_FRAMES/_FPS
_TOUCH=TOUCH_SECONDS-CUTS[0]
_BEAT=np.rint(_beats*_FPS)/_FPS-CUTS[0]
_WEIGHT=np.array([1.,.36,.54,.32,.84,.31,.52,.37,.91,.42,.61,.36,.85,
                  .39,.63,1.,.61,.35,.92,.38,.62,1.])
_ACCENT=np.array([.86,.52,.77,.64,1.,.84,.91,.85,1.,.92,1.,.88,.81,.96,.67])
_DEPTH=.038+.023*_WEIGHT
# Continue beyond the outer pins. The first/last tangent of the approach
# and retreat matches the tangent of the pluck at the frame boundary.
_KNOTS=np.r_[-1.,1.597,2.487,_TOUCH,_TOUCH[-1]+.213,_BEAT[11],_BEAT[12],11.]
_AT=np.r_[-.639,-.216,-.018,_X,.977,1.906,2.331,2.755]
_DT=np.diff(_KNOTS)
_V=np.diff(_AT)/_DT
_A=2.*_DT[1:]+_DT[:-1]
_B=_DT[1:]+2.*_DT[:-1]
_TAN=np.r_[_V[0],(_A+_B)/(_A/_V[:-1]+_B/_V[1:]),_V[-1]]
def _progress(t):
    i=np.clip(np.searchsorted(_KNOTS,t,side='right')-1,0,len(_DT)-1)
    h=_DT[i]
    v=(t-_KNOTS[i])/h
    return (_AT[i]+v*v*(3.-2.*v)*(_AT[i+1]-_AT[i])+
            v*(1.-v)*h*((1.-v)*_TAN[i]-v*_TAN[i+1]))

def _env(t,attack=.085,release=.23):
    return np.exp(-np.square(t/np.where(t<0.,attack,release)))

def _knock(u):
    return np.max(_ACCENT*_env(u-_BEAT))

# Mechanical return from right to left. It starts just after the red wake
# clears. Two stronger courses answer on the two following downbeats.
_RETURN=np.interp(_X,_X[[0,12,21]],[_BEAT[12],_BEAT[11],_TOUCH[-1]+.465])
_RESPONSE=.38+.62*np.exp(-np.square((np.arange(_COUNT)-12.)/2.14))
_RESPONSE+=.51*np.exp(-np.square(np.arange(_COUNT)/2.07))

def vec(x,y,z):return np.stack(np.broadcast_arrays(x,y,z),-1)
def unit(x):return x/np.maximum(1.e-10,np.linalg.norm(x,axis=-1,keepdims=True))
def high(v):
    return 2.358-.394*v+.179*np.cos(tau*(v+.019))+.052*np.sin(3*pi*v)
def low(v):return .211+1.581*v+.023*np.sin(2*pi*v)
def xpos(v):return -.817+1.782*v
def _block(P,N,T,size,bright,gilt):
    g=np.empty((len(P),10))
    g[:,:3]=P
    norm=unit(np.broadcast_to(N,P.shape))
    az=np.arctan2(norm[:,0],norm[:,2])
    el=np.arcsin(np.clip(norm[:,1],-1,1))
    ax=vec(np.cos(az),0.,-np.sin(az))
    ay=np.cross(norm,ax)
    rot=np.arctan2(-np.sum(T*ax,1),np.sum(T*ay,1))
    g[:,3]=size;g[:,4:7]=vec(az,el,rot)
    g[:,7]=bright;g[:,8]=gilt;g[:,9]=P[:,1]
    return g
def _grids(n,m):
    j=np.arange(n*m)
    u=(j//m+.26*(j%2))/(n-.74)
    a=(j%m+.47*((j//m)%2))*tau/m
    return u,a
def _ring(center,rx,rz,n,size,gilt=.96):
    a=np.arange(n)*tau/n
    c=np.cos(a);d=np.sin(a)
    return _block(center+vec(rx*c,0,rz*d),vec(c,.28,d),vec(-d,0,c),size,1.47,gilt)

@lru_cache(None)
def _instrument():
    blocks=[]
    # Concave mouldings, fluted shaft and two fillets just inside the capital.
    v,a=_grids(45,10)
    k=1.-.246*v+.049*np.sin(4*a+.77*v)+.13*np.sin(2.77*pi*v)
    p=vec(-.817+.018*np.sin(3*pi*v)+.094*k*np.cos(a),.159+2.404*v,.101*k*np.sin(a))
    blocks.append(_block(p,vec(np.cos(a),.22,np.sin(a)),(0,1,.16),
                  .046-.007*v,.79+.54*np.cos(3*a+v*5)**4,.213))
    for y,r in ((.243,.154),(.306,.122),(.374,.108),(2.283,.113),
                (2.339,.134),(2.416,.16),(2.527,.177),(2.593,.127)):
        blocks.append(_ring(V(-.817,y,0),r,r,16,.031))
    # Overlapping ranks along the soundbox, broader towards the heel.
    v,a=_grids(43,17)
    x=xpos(v);y=low(v)
    slope=(low(v+.001)-low(v-.001))/.003564
    T=unit(vec(1.,slope,0.))
    H=unit(vec(-slope,1.,0.))
    Z=V(0,0,1)
    n=np.cos(a)[:,None]*H+np.sin(a)[:,None]*Z
    p=vec(x,y,0.)+H*((.181-.108*v)*np.cos(a))[:,None]+Z*((.277-.201*v)*np.sin(a))[:,None]
    b=.763+.538*np.sin(3*a-.867*v)**4+.253*v
    blocks.append(_block(p,n+.198*T,T,.054-.017*v,b,.13+.316*np.cos(a+v)**4))
    # Gilded purfling is inset in the face, not drawn in screen space.
    for side in (-1.,1.):
        v=np.linspace(.016,.968,49)
        p=vec(xpos(v)-.113*side*(1-.616*v),low(v)+side*.103*(1-.616*v),(.277-.201*v)*.559)
        blocks.append(_block(p,(-side*.52,side*.561,.754),(.836,.787,0.),.027,1.586,.991))
    # The harmonic curve sits on the pillar at the left. Its return sweeps
    # around the shorter pins and blends into the tip of the soundbox.
    v,a=_grids(39,11)
    slope=(high(v+.001)-high(v-.001))/.003564
    H=unit(vec(-slope,1.,0.));T=unit(vec(1.,slope,0.))
    depth=.127-.032*v+.02*np.sin(8.*v)
    P=vec(xpos(v),high(v),0.)+H*(.10*np.cos(a))[:,None]+Z*(depth*np.sin(a))[:,None]
    blocks.append(_block(P,np.cos(a)[:,None]*H+np.sin(a)[:,None]*Z+.077*T,
                         T,.045,1.054+.283*np.cos(2*a)**2,.261))
    v,a=_grids(12,9)
    P=vec(.875+.158*np.sin(pi*v)+.061*np.cos(a),
          2.139-.39*v+.046*np.cos(a),.088*np.sin(a))
    blocks.append(_block(P,vec(np.cos(a),.143,np.sin(a)),(.43,-1.,.0),.042,1.083,.337))
    # The pedestal has a lacquer-like skirt of petals, with returning scrolls.
    v,a=_grids(6,33)
    w=.756+.246*np.sin(pi*v)
    p=vec(-.618+.507*w*np.cos(a),.037+.179*v,.342*w*np.sin(a))
    blocks.append(_block(p,vec(np.cos(a),1.664*v-.248,np.sin(a)),(0.,1.,.0),.054,.944+.164*v,.204))
    for y,r in ((.039,.488),(.136,.511),(.211,.414)):
        blocks.append(_ring(V(-.618,y,.0),r,r*.683,39,.0325))
    for k in (-1,1):
        q=np.linspace(0,1,43);a=q*6.912
        r=.179*(1.-.826*q)
        p=vec(-.817-r*np.cos(a),2.546+r*np.sin(a),k*(.143+.046*np.sin(q*4.)))
        blocks.append(_block(p,(0,.3,k),np.gradient(p,axis=0),.031-.018*q,1.472,.81))
    # Pin heads are small flowers with a dark centre.
    x=xpos(_X);y0=low(_X);y1=high(_X)
    for y,z in ((y0,(.277-.201*_X)),(y1,.127-.032*_X+.02*np.sin(8.*_X))):
        for j in range(6):
            a=tau*j/6
            p=vec(x+.024*sin(a),y+.024*cos(a),z+.012)
            blocks.append(_block(p,(.133,.163,1.),(sin(a),cos(a),.0),.0181,1.461,.953))
        blocks.append(_block(vec(x,y,z+.027),(.0,.0,1.),(0.,1.,0.),.0135,.44,.143))
    return np.concatenate(blocks)

def _frame(s,u):
    g=_instrument()
    n=len(g)
    (a,b,c,d,e,f,h,i,j,k),(xx,yy,zz,w)=seeds(n,7063)
    P=g[:,:3].copy()
    # The column gathers upwards. The crown is the last rank to settle.
    order=(g[:,9]+.213*P[:,0])/2.818
    grow=S(-.181+.511*order+.147*f,.781+.929*order+.327*f,u)
    th=6.31*order+u*1.081+2.7*i
    wind=vec(-1.466+.821*np.cos(th)+.227*xx,.423+.329*np.sin(th)+.113*yy,
             .484*np.sin(.93*th)+.276*zz)
    P=mix(wind,P,grow[:,None])
    P[:,1]+=.463*np.sin(pi*grow)
    # Tiny sympathetic pulses propagate through the wood, opposing the pluck.
    X=xpos(_X)
    dt=u-np.interp(P[:,0],X,_TOUCH)-.055
    pulse=_env(dt)*np.interp(P[:,0],X,_WEIGHT)
    echo=_env(u-np.interp(P[:,0],X,_RETURN),.079,.253)*np.interp(P[:,0],X,_RESPONSE)
    pulse+=.713*echo
    P[:,2]+=.011*pulse*np.sin(17.*dt)
    # The foot remains on the water while the first group of petals falls.
    age=1.24*np.maximum(0.,u-_BEAT[12]-.528*b-.144*(1.-order))
    q=S(.0,.46,age)
    fall=1.-S(.581,1.622,age)
    P[:,0]+=age*(.39*xx+.347*np.sin(4.12*order+u))
    P[:,1]+=age*(.162+.311*yy)-1.647*age**2
    P[:,2]+=age*(.273*zz+.163)
    P[:,1]=.024+np.logaddexp(.0,(P[:,1]-.024)*47.)/47.
    rot=g[:,4:7]+vec(2.1*c,3.*d-1.5,1.7*e)*((1.-grow)+age)[:,None]
    rot[:,1]=mix(rot[:,1],1.491+.06*yy,q*S(.181,.037,P[:,1]))
    size=g[:,3]*(.662+.338*grow)*(.523+.477*fall)
    # Let the last floating ranks drift to the water instead of blotting out
    # every part of the reflection. Nothing can grow into a macro close-up.
    size*=1.-S(.676+.47*d,1.468+.42*d,age)*S(.173,.081,k)
    size*=S(2.776,1.646,P[:,2])
    gain=1.+.387*pulse+.063*_knock(u)
    b=s.petals(P,0,size,7681,bright=g[:,7]*gain,rpy=rot.T,spread=.072,metal=.16,close=True)
    b[:,11]=g[:,8]

def _pins(v):
    y0=low(v);y1=high(v)
    x=xpos(v)
    P=vec(x,y0,.289-.201*v)
    Q=vec(x,y1,.139-.032*v+.02*np.sin(8.*v))
    h=.416+.163*np.sin(3.896*v)+.091*v
    return P,Q,h

def _contact(t):
    # A leading lip of the stream passes through every displaced midpoint.
    v=_progress(t)
    # Round the tangents into the open water on both sides of the frame.
    edge=np.maximum(0.,_X[0]-v)
    out=np.maximum(0.,v-_X[-1])
    a=np.clip(v,_X[0],_X[-1])-edge/(1.+12.*edge)+out/(1.+16.*out)
    P,Q,h=_pins(a)
    p=P+(Q-P)*h[...,None]
    p[...,0]=xpos(v)
    p[...,1]+=.23*np.sin(10.31*edge)*S(.0,.16,edge)-.43*edge*S(.0,.088,edge)
    p[...,1]+=.23*S(.0,.55,out)-.61*S(.43,1.48,out)
    # The frame-pin displacement is interpolated with zero slope at contact.
    i=np.clip(np.searchsorted(_X,v)-1,0,_COUNT-2)
    depth=mix(_DEPTH[i],_DEPTH[i+1],S(_X[i],_X[i+1],v))
    p[...,2]+=-depth+.423*S(.0,.124,edge)+.483*S(.0,.088,out)
    return p

def _strings(s,u):
    P,Q,h=_pins(_X)
    a=np.sort(np.r_[np.linspace(0.,1.,41),h])
    dt=u-_TOUCH
    age=np.maximum(dt,0.)
    take=S(-.111,0.,dt)
    decay=np.exp(-.967*age)
    phase=age*(12.19+6.36*_X)
    # A triangular pull at the actual strike point resolves into the lowest
    # two transverse standing modes. Both bridge and tuning pin stay fixed.
    shape=np.minimum(a[None,:]/h[:,None],(1.-a)[None,:]/(1.-h[:,None]))
    shape=mix(shape,np.sin(pi*a),S(.0,.197,age)[:,None])
    dz=(-_DEPTH*take*decay*np.cos(phase))[:,None]*shape
    swing=.013+.008*_WEIGHT
    dx=(swing*take*decay*np.sin(phase))[:,None]*shape
    dx+=(.0037*np.sin(2.187*phase)*take*decay**2)[:,None]*np.sin(2*pi*a)
    # A smaller answering vibration on the same wire, also pinned at both ends.
    echo=u-_RETURN
    back=_RESPONSE*_env(echo,.086,.374)
    dx+=(.012*back*np.sin(16.17*echo))[:,None]*np.sin(pi*a)
    dz+=(.016*back*np.cos(16.17*echo))[:,None]*np.sin(pi*a)
    points=P[:,None,:]+(Q-P)[:,None,:]*a[None,:,None]+vec(dx,0.,dz)
    gate=S(_BEAT[2]-.16+.219*_X,_BEAT[3]+.138*_X,u)*S(_BEAT[12]+.426-.161*_X,_BEAT[12]+.067-.169*_X,u)
    accent=_WEIGHT*_env(dt,.076,.186)
    amp=.852+.191*take*np.exp(-1.62*age)+.348*accent+.391*back
    for j,p in enumerate(points):
        if gate[j]<.0004:continue
        # A narrow group of gold fibres has thickness in depth. Its centre
        # line, the wire, is displaced independently of the neighbouring courses.
        s.trails.append((p,2,.0113-.0023*_X[j],float(gate[j]*amp[j])))
    # Small gold highlights ride the vibrating line, avoiding independent
    # point sprites or global exposure changes.
    for j in np.flatnonzero(accent>.014):
        k=np.searchsorted(a,h[j])
        glint=points[j,k-3:k+4].copy()
        glint[:,2]+=.009
        s.trails.append((glint,2,.026+.012*_WEIGHT[j],float(.87*accent[j])))
    return points

def _stream(s,u):
    n=249
    (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,7301)
    t=np.linspace(0.,1.,n)
    delay=.048*(1.-np.exp(-217*t))+.976*t
    tail=1.-.72*S(_TOUCH[-1],_BEAT[11]+.17,u)
    lead=_contact(u-delay*tail)
    phi=7.11*t+2.399963*np.arange(n)+.531*u
    width=S(.0,.039,t)*(.039+.114*t)*(.433+.667*c)
    lead+=width[:,None]*vec(.354*xx,.167*yy+np.sin(phi),.183*zz+.743*np.cos(phi))
    lead[:,2]+=.122*S(.0,.029,t)+.253*t
    lead[:,0]-=.106*S(.0,.088,t)+.281*t
    lead[:,1]-=.129*S(.0,.152,t)+.137*np.sin(4.3*t)
    # All but the leading petals lift away from the plane of the strings.
    lead[:,1]=np.maximum(.032,lead[:,1])
    away=S(_BEAT[11]-.092,_TOUCH[-1]+.189,u)
    size=.0311*(.787+.417*b)*(1.-.543*t)*S(1.621,2.331,u)*away
    accent=np.max(_WEIGHT*_env(u-_TOUCH,.061,.135))
    s.petals(lead,1,size,7301,bright=1.091+.27*accent*np.exp(-8.*t),spread=.095,metal=.205,
             rpy=(.63*np.cos(phi)+.079*xx,.234*np.sin(2.01*phi)+.16*zz,phi*.613+u*.32),close=True)
    gain=(.428+.109*accent)*S(1.917,2.78,u)*away
    if gain>1.e-4:
        w=np.linspace(1.,.0,93)
        p=_contact(u-w*1.024*tail)
        p[:,2]+=.122*S(.0,.031,w)+.24*w
        p[:,0]-=.106*S(.0,.088,w)+.281*w
        p[:,1]-=.129*S(.0,.152,w)+.137*np.sin(4.3*w)
        p[:,1]+=.033*np.sin(7.*w+u)*S(.0,.2,w)
        s.trails.append((p,1,.061,gain))
    return lead[0]

def _reply(s,u):
    # Blue returns from the attacked courses in small, overlapping runs.
    n=len(_X)*12
    (a,b,c,d,e,f,g,h,k,l),(xx,yy,zz,w)=seeds(n,1093)
    j=np.arange(n)//12
    v=_X[j]
    origin=_contact(_TOUCH[j])
    dt=u-_TOUCH[j]-.014-.109*a
    q=S(.0,.977,dt)
    weight=_WEIGHT[j]
    P=origin+vec(-q*(.31+.451*a)+.034*xx,.672*q-.327*q*q+.033*yy,.093+.287*q+.038*zz)
    P+=vec(.049*np.cos(v*15-3*q),.055*np.sin(v*17-5*q),.024*np.cos(8*v))
    size=(.011+.016*c)*(.667+.42*weight)*S(.0,.116,dt)*S(1.216,.502,dt)
    s.petals(P,0,size,1093,bright=1.197+.47*weight,spread=.136,metal=.371,spin=.827,close=True)
    # Blue travels down the rows alone after the last upward stroke. Each
    # fan climbs along its own string before peeling away into the water.
    age=u-_RETURN[j]
    root,top,hpos=_pins(v)
    arm=S(-.13,.419,age-.099*a)
    V0=root+(top-root)*(hpos+.251*arm)[:,None]
    spread=.017+.076*arm
    reply=V0+vec(xx*spread-.141*arm,yy*spread,.059+.226*arm+.037*zz)
    r=(.011+.017*c)*(.754+.447*_RESPONSE[j])*S(-.113,.023,age)*S(.642,.15,age)
    s.petals(reply,0,r,1094,bright=1.387+.49*_RESPONSE[j],spread=.11,metal=.29,spin=.643,close=True)
    gain=.613*S(_TOUCH[-1]+.316,_BEAT[11],u)*S(_BEAT[12]+.263,_BEAT[12]-.063,u)
    if gain>.0001:
        ages=np.linspace(.518,-.037,52)
        x=np.interp(u-ages,_RETURN[::-1],_X[::-1])
        bottom,top,hpos=_pins(x)
        lift=S(-.095,.578,ages)
        path_=bottom+(top-bottom)*(hpos+.19*lift)[:,None]
        path_+=vec(-.09*lift,.03*np.sin(ages*13.),.071+.215*lift)
        s.trails.append((path_,0,.059,gain))
    return P

def _camera(s,u,tip):
    if u<2.927:
        ride(s,u,(0.,-.714,.482,1.774,-.926,.373,.014,37.481,.009,.005,-4.4),
            (.761,-1.371,.511,2.123,-.612,.728,.117,39.02,.008,.004,-2.56),
            (1.719,-1.124,1.067,3.492,-.082,1.214,.126,43.111,.006,.004,-1.74),
            (2.927,.643,1.483,3.946,-.074,1.329,.078,42.234,.005,.003,1.27))
        focus=mix(s.at,tip,.57*S(2.21,2.927,u))
    elif u<5.854:
        # Follow just above the red lip. In the reflection the two ranks pass
        # at a different height, while the near and far pins shift in parallax.
        ride(s,u,(2.927,1.136,1.123,2.011,-.347,1.217,.113,33.427,.009,.004,3.442),
            (3.711,.561,1.247,1.662,-.233,1.317,.178,33.123,.011,.004,2.38),
            (4.629,-.423,1.623,1.517,-.046,1.445,.169,35.431,.009,.004,-1.441),
            (5.854,-1.23,1.97,1.814,.178,1.648,.092,32.846,.008,.005,-3.873))
        s.at=mix(s.at,tip,.557)
        focus=tip
    elif u<8.781:
        ride(s,u,(5.854,.804,2.176,1.878,.401,1.736,.11,32.184,.008,.004,-2.73),
            (6.854,1.437,2.092,2.671,.47,1.672,.073,33.38,.009,.004,-1.797),
            (7.769,1.728,1.704,3.416,.048,1.394,.039,39.16,.006,.004,.36),
            (8.781,1.353,1.036,3.914,.051,1.264,.011,42.07,.006,.003,1.163))
        focus=mix(tip,s.at,S(6.387,7.372,u))
    else:
        ride(s,u,(8.781,-1.218,.538,3.918,-.16,1.204,.027,43.313,.006,.004,-2.12),
            (9.54,-.413,.368,3.477,-.046,.689,.0,39.847,.008,.004,.06),
            (10.689,.413,.226,2.721,.027,.204,.126,35.21,.007,.004,2.468))
        focus=s.at
    s.focus=float((focus-s.eye)@unit(s.at-s.eye))

def scene(s,t):
    from relic import glass
    glass(s,2)
    s.power=1.043;s.gilt=.612;s.velvet=.732;s.ex=.924
    s.key=(.947,.891,.822);s.dust=.201
    u=t-CUTS[0]
    _frame(s,u)
    tip=_stream(s,u)
    _strings(s,u)
    _reply(s,u)
    _camera(s,u,tip)
    # Keep the leading leaf readable during the rake. Fold the remaining
    # stream just underneath it in the camera plane, preserving depth.
    if 2.521<u<7.632:
        axis=unit(tip-s.eye)
        across=unit(np.cross(axis,V(0.,1.,0.)))
        down=np.cross(axis,across)
        for j in (1,2):
            g=s.groups[0][j][1 if j==1 else 0:]
            v=g[:,:3]-tip
            dist=np.linalg.norm(np.cross(v,axis),axis=1)
            offset=.054*S(.081,.0,dist)*S(2.521,2.947,u)*S(7.632,7.074,u)
            g[:,:3]+=offset[:,None]*(down if j==1 else -down)
    # Retire the old wavefronts before reusing a slot in the six-ring buffer.
    for j,v in enumerate(_BEAT):
        if not 0.<=u-v<3.565:continue
        x=np.interp(v,_TOUCH,xpos(_X))
        if j==11:x=xpos(_X[12])
        if j>=12:x=(-.718,-.086,.573)[j-12]
        strength=(.27+.663*_ACCENT[j])*(1.22 if j>=12 else .862)
        s.ring(x,.152+.106*cos(2.913*j),u-v,strength*S(3.565,2.89,u-v))
    return s

