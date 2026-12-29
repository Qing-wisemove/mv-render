"""离散 / 尾声。No hero leaves. Every shutter sample is a function of
absolute song time and material coordinates in the two moving currents.
"""
from wind import V, S, mix, seeds, np, tau, pi, cos, sin
from track import path, ride

CUTS=[219.965,224.75,227.61,230.69,236.73,243.381,249.235,259.]
def unit(x):
    return x/np.maximum(1.e-9,np.linalg.norm(x,axis=-1,keepdims=True))
def xyz(x,y,z):
    return np.stack(np.broadcast_arrays(x,y,z),-1)
def pulse(t,a,b,c,d):
    return S(a,b,t)*S(d,c,t)
def turn(p,a):
    x,y,z=p.T
    return xyz(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)

# Distances are metres. Keys describe the current itself rather than its
# projection, including the rotation out of the sky plane at the second pass.
def _tide(t):
    # centre height, radius, winding, tilt, separating impulse, visibility
    return path(t,[
        (227.61,.52,1.78,4.01,1.26,.93,.34),
        (230.69,1.39,2.46,5.37,.947,.63,.68),
        (233.51,2.98,2.984,6.51,.344,.066,1.03),
        (235.77,4.17,3.35,6.99,.677,.16,1.04),
        (236.73,4.66,3.514,7.28,.873,.52,.79),
        (239.61,5.89,3.95,6.497,.371,1.24,.82),
        (241.36,6.61,4.29,7.66,.186,.84,1.08),
        (243.381,7.391,4.682,9.943,.294,.034,1.35),
        (245.131,8.012,4.886,10.674,.334,-.022,1.17),
        (247.494,8.685,5.156,11.13,.664,.042,1.076),
        (249.235,9.21,5.686,11.328,.427,.071,1.02),
        (252.66,10.06,6.581,9.41,.248,.19,.753),
        (256.51,10.78,7.257,6.68,.033,.66,.23),
        (259.,11.16,7.336,5.863,-.038,.717,.0)])

def _submerged(t,u,h):
    # t=221.23 the lowest sheets touch the silt and move sideways. The upper
    # ones are still falling; sinking and rising should overlap in projection.
    dt=t-CUTS[0]
    v=1.-u
    a=5.89*v+dt*.493+.283*np.sin(tau*u-.71*dt)
    spread=S(220.782,222.495,t-.626*v)
    lift=S(222.54,224.691,t-.687*v)
    fall=S(219.368,221.43,t-1.064*v)
    r=(.121+.448*v)*(1.+1.269*spread)+.109*fall
    r+=.174*np.sin(pi*u+dt*.43)*spread
    r=mix(r,.241+.89*v,lift)
    a+=.81*lift
    y=-.267-1.56*fall+.069*np.cos(2.72*a)*fall+.13*h*(1.-fall)
    y=mix(y,-.054-.907*v+.056*h*np.sin(a),lift)
    diverge=.522*pulse(t,220.413,221.993,222.808,224.527)
    z=.59*r*np.sin(a)+.15*np.sin(dt*.83)
    return xyz(h*(r*np.cos(a)+diverge),y+.082*h*np.cos(a),h*z)

def _surface(t,u,h):
    v=1.-u
    dt=t-224.75
    a=v*4.05+.811*dt+.137*np.sin(4.61*u+dt)
    r=.193+1.259*v**1.103+.141*sin(dt*.907)
    lift=S(225.351,228.794,t-.67*v)
    x=h*r*np.cos(a)
    y=.083+(.277+.291*u)*lift+.044*np.sin(a*3.+h)+.16*lift*h*np.sin(a)
    z=-.083+.61*h*r*np.sin(a)-.881*S(227.54,226.03,t)
    return xyz(x,y,z)

def _orbit(t,u,h,T):
    # Two armatures tilted through one another, one in front at an encounter,
    # the other behind at the next. The waist closes on the downbeat.
    y,scale,twist,tilt,apart,light=T
    v=1.-u
    dt=t-230.69
    phase=-1.282+.418*dt+.162*sin(.813*dt)
    phi=twist*v+.37*np.sin(3.471*v+dt*.316)
    a=phi+phase+.149*np.sin(dt*.79+u*5.2+h*.417)
    fusion=S(240.07,243.381,t)*S(253.33,249.235,t)
    flute=.5+.5*np.cos(3.027*phi+.341*np.sin(7.*u+.72*dt)+.422*dt)
    r=scale*((.073-.033*fusion)+(.94*v**.783)*(.976-(.159+.377*fusion)*(1.-flute)))
    # Retain the swept shape even when the two leading edges share a point.
    x=h*r*np.cos(a)+h*apart*(.915+.521*np.cos(phi*.727))
    g=h*r*np.sin(a)*(.818+.047*fusion)
    x*=1.+.147*fusion
    z=h*(.164+.437*v)*np.sin(1.714*a+.37*dt)*(.36+.24*scale)
    z+=h*(.371*apart-.217*np.cos(2.946*phi+dt*.462))
    z+=.167*np.cos(1.11*phi+.41*dt)
    g+=.329*h*apart*np.cos(a*.623)
    # At the two meetings the inner folds cross behind one another. A
    # finite gap between the sweeps in depth preserves the lace in front.
    close=pulse(t,231.295,233.518,234.061,236.15)+pulse(t,240.64,243.381,248.07,250.63)
    join=S(.129,0.,v)*close
    x=mix(x,-h*.123*np.cos(phase-v*12.),join)
    g=mix(g,h*.103*np.sin(phase-v*12.),join)
    z=mix(z,.103*h,join)
    arc=xyz(x,g*cos(tilt)-z*sin(tilt),g*sin(tilt)+z*cos(tilt))
    return turn(arc,.134*sin(dt*.639)-.123)+V(.0,y,.0)

def _spine(t,u,h,T):
    if t<CUTS[1]:return _submerged(t,u,h)
    if t<CUTS[2]:return _surface(t,u,h)
    p=_orbit(t,u,h,T)
    if t<230.69:
        # Rise out of the reflection from the inside out.
        weight=S(227.202,230.633,t-.371*(1-u))
        p=mix(_surface(t,u,h),p,weight[:,None])
    # The tail of the light rolls away before the last few petals leave it.
    if t>249.235:
        a=t-249.235
        v=1.-u
        d=np.clip((a-.981*u)/6.916,0.,1.)
        sweep=xyz(h*(.671+.877*v)*np.cos(4.7*v+a*.19),
             .571*np.sin(3.57*v+.49*a+h)-.37*v,h*.289*np.cos(4.271*v))
        p+=5.62*(d*d*(1.91-.91*d))[:,None]*sweep
    return p

def _tide_params(t):
    y,r,twist,tilt,apart,light=_tide(t)
    # span of the current, typical flower radius and the image-space energy
    if t<CUTS[1]:
        return .096+.061*S(220.,222.,t),.0181,.34+.342*S(221.09,224.41,t)
    if t<CUTS[2]:
        return .086+.038*S(225.49,227.6,t),.012+.012*S(226.012,227.603,t),.147+.387*S(225.821,227.6,t)
    f=S(227.61,230.69,t)
    return mix(.124,.086*r+.026,f),mix(.024,.019+.0071*r,f),light

def _bed(p,t):
    p[:,1]=.027+np.sqrt(.0014+np.maximum(-.017,p[:,1]-.027)**2)
    return p

def _bridge(points):
    # Parallel transport, preserving the orientation of a continuous fold
    # when the curvature vanishes. Same construction as the ribbon renderer.
    from ecliptic import _transport
    v=unit(np.gradient(points,axis=0))
    a,b=_transport(v)
    return v,a,b

def _sample(X,index):
    i=np.floor(index).astype(np.int32)
    f=(index-i)[:,None]
    return X[i]*(1.-f)+X[i+1]*f

def _sweep(s,t,h,T,profile):
    col=int(h>0)
    u=np.linspace(0.,1.,235)
    Q=_spine(t,u,h,T)
    if s.water:Q=_bed(Q,t)
    tangent,U,W=_bridge(Q)
    width,leaf,strength=profile
    # The folds and the light have a shared moving centreline. The last of
    # the strips extinguish before the clusters have wholly come apart.
    dissolve=S(249.235,256.261,t)
    taper=1.-S(249.351,254.785,t)
    phase=t-219.965
    theta=tau*u+.446*phase+.25*np.sin(9.413*u-.786*phase)
    helix=np.cos(theta)[:,None]*U+np.sin(theta)[:,None]*W
    def strip(pts,kind,rad,energy):
        if s.water:_bed(pts,t)
        if energy>.0005:s.trails.append((pts,kind,float(rad),float(energy)))
    strip(Q+.218*width*helix,col,width*1.124,strength*.882*taper)
    # A cold and a warm after-image split off at each crest.
    split=pulse(t,227.61,231.888,249.71,254.56)
    axis=Q-width*((1.15+.48*np.cos(theta))[:,None]*helix+.32*U)
    echo=width*.396
    strip(axis,col,echo,.387*split*strength)
    gold=pulse(t,229.75,233.951,248.865,255.57)
    strand=Q+width*(.722*W+.466*helix)
    strip(strand[::2],2,width*.349,.521*gold*strength)
    n=1260
    (a,b,c,d,e,f,g,j,k,l),(xx,yy,zz,w)=seeds(n,882+col)
    # Stratification keeps dark intervals in the foil. The inner spiral is
    # populated more sparsely to let the far sheet show through it.
    v=(np.arange(n)+a)/n
    v+=v*(1.-v)*(.26*np.sin(t*.73+4.1*v+h*.21)+.166*(e-.5))
    fz=np.minimum(233.9999,v*234.)
    A=_sample(U,fz);B=_sample(W,fz);F=_sample(tangent,fz)
    roll=2.411*np.floor(c*4.)+v*7.27-.596*phase+h*.263
    dr=(.191+.694*b**.662)*(.63+.26*np.sin(3.821*v+phase*.71)+.38*(1.-v))
    fuzz=.113+.445*g*g
    span=width*(.934+.226*np.sin(2.*roll+.134*phase))*(1.-.287*S(239.88,243.381,t)*S(253.423,249.235,t))
    point=_sample(Q,fz)
    x=dr*np.cos(roll)+xx*fuzz
    y=dr*np.sin(roll)+yy*fuzz
    delta=span[:,None]*(x[:,None]*A+y[:,None]*B+(.72*zz*fuzz)[:,None]*F)
    p=point+delta
    if t<CUTS[1]:
        # Gravity acts longer on the leading half of each broad sheet.
        p[:,1]-=(.128+.21*d)*pulse(t,219.965,220.91,221.527,223.881)
        p[:,1]=np.minimum(-.012,-1.901+np.sqrt((p[:,1]+1.901)**2+.00063))
    if s.water:p=_bed(p,t)
    # A continuous disparity in ballistic speed gives volume to the release.
    # The trajectories lose their centripetal acceleration and drift away.
    if t>=249.235:
        u0=np.clip((t-249.235-.714*(1.-v)-.891*b)/7.824,0.,1.)
        # Speed detaches from the rotation as soon as the outer arc is
        # released. No tangent-frame spin is transferred to this velocity.
        angle=(a+.548*col)*tau
        momentum=unit(xyz(np.cos(angle)+.36*xx+h*.13,np.sin(angle)+.31*yy,.694*zz))
        p+=(u0**1.397*(1.821+6.15*d))[:,None]*momentum
        p+=((1.26*u0+u0*u0)*h)[:,None]*xyz(.41*np.sin(6.9*v),.34*np.sin(9.*v),.251*np.cos(4.*v))
    # The leaf face leans into the current and twists slowly as it rises.
    az=1.01*np.sin(roll+.93*e)+.424*xx+.266*phase
    el=.92*np.sin(theta[0]*.28+j*tau+1.238*v)+.34*zz
    tilt=np.arctan2(F[:,0],F[:,1]+.04)
    rot=tilt+.882*v+.926*w-.281*phase
    # Ramp the material density down before the stars fade away.
    reveal=S(.0,.267,S(219.343,220.642,t)-.677*e)
    fade=1.-S(250.811+4.056*k,253.19+4.671*k,t)
    periphery=.21+.79*S(.041,.332,v)*S(1.087,.83,v)
    # Endpoints of the trajectories diffuse into empty space.
    size=leaf*(.61+.573*l)*periphery*reveal*fade*(1.-.311*dissolve)
    bright=(.671+.424*c+.416*g**4+.138*np.cos(2.21*roll))*(1.-.457*dissolve)
    # Avoid macro petals if a track happens to cross the near lens.
    eye=np.linalg.norm(p-s.eye,axis=1)
    size*=S(.316,1.023,eye)
    size*=1.-.51*pulse(t,224.74,224.75,226.109,227.51)*S(.14,.627,g)
    s.petals(p,col,size,882+col,bright,rpy=(az,el,rot),spread=.186,metal=.269,close=False)

def _echo(s,t,T):
    # Minute-long memory compressed into two overlapping sweeps. Sixty
    # soft, unequal concentrations per turn, with no physical dial or hands.
    y,scale,*_=T
    f=pulse(t,230.69,232.273,241.674,244.67)
    if not 230.69<=t<249.235:return
    dt=t-230.69
    for h in (-1,1):
        # Only expose the bright edge of the near pass. The return stroke
        # is higher and recedes on a different plane.
        second=h>0
        phase=(t-(236.73 if second else 230.69))*.971
        v=pulse(phase,-1.475,.293,4.325,7.665)
        u=np.linspace(-1.,0.,159)
        def after(a):
            r=scale*(.854+.097*np.cos(a*2.-.33*dt))
            p=xyz(r*np.cos(a),.368*r*np.sin(a),.856*h*r*np.sin(a))
            p=turn(p,.451*h+.11*sin(.471*dt))
            return p+V(0,y,-.418)
        base=.714*phase+.813*h
        q=after(base+u*4.48)
        if f*v>.002:s.trails.append((q,2,.035*scale,.588*f*v))
        n=60*6
        (a,b,c,d,e,g,i,j,k,l),(xx,yy,zz,_)=seeds(n,762+h)
        rank=np.arange(n)//6
        phi=tau*(rank+.13*xx)/60.
        P=after(phi)+.015*scale*xyz(xx,yy,zz)
        w=np.exp(-3.6*(1.-np.cos(base-phi)))
        brightness=.711+1.45*w
        r=scale*(.0028+.0033*k)*f*(.21+.79*v)*(.479+.521*w)
        s.petals(P,.29+.296*e,r,762+h,brightness,rpy=(.218*xx,.281*yy,phi),spread=.4,metal=1.)

def _waterline(s,t):
    # The splash is small compared with the wave it sets in motion. A
    # low, long lens holds the horizon while focus travels to the far side.
    u=t-224.75
    rain=S(.27,.746,u)
    center=V(-.051+.107*u,.167-.127*u-.132*u*u,.021)
    if u<.832:
        s.crystal=(center,.0137,0.,.865*S(.806,.704,u))
        s.iriGain=.767;s.iriBend=1.024
    if .671<u<1.985:
        a=(u-.671)/1.314
        s.splash=((.024,.0,.017),.117,a,.623*S(0.,.178,a)*S(1.,.58,a))
    for age,x,z,w in ((u-.688,.024,.017,1.257),(u-.773,.013,.026,.729),
                       (u-1.121,.045,-.006,.36),(u-1.51,-.486,.241,.527),
                       (u-1.693,.751,-.41,.627)):
        s.ring(x,z,age,w)
    ride(s,u,(0.,-.171,.04,.472,-.038,.144,.008,33.32,.012,.003,-1.72),
        (.619,-.071,.047,.464,.014,.041,.014,30.51,.015,.003,-.613),
        (1.119,.059,.074,.629,.014,.045,.014,32.911,.012,.003,.37),
        (1.91,.424,.218,1.578,.063,.123,.025,35.328,.01,.004,.995),
        (2.86,.96,.593,2.941,.041,.242,.0,38.527,.006,.004,1.368))
    return mix(mix(center,V(.024,.023,.017),rain),s.at,S(1.101,2.6,u))

def _camera(s,t,T):
    y=T[0]
    if t<224.75:
        ride(s,t,(219.965,-.191,-.782,1.759,.014,-.401,.013,38.61,.011,.004,1.6),
            (220.672,-.61,-1.172,1.861,-.072,-1.058,.114,37.3,.009,.004,2.4),
            (221.23,-.814,-1.658,2.194,-.106,-1.483,.123,36.28,.008,.003,1.61),
            (222.71,.093,-1.791,2.837,.0,-1.627,-.042,35.71,.007,.003,-1.93),
            (223.794,.651,-1.764,1.944,.127,-1.271,-.053,40.82,.007,.003,-4.524),
            (224.75,.283,-1.231,1.213,.038,-.332,.069,44.183,.008,.003,-6.27))
        focus=s.at+V(-.112,.061,.225)*(1-S(221.739,222.811,t))
    elif t<227.61:
        focus=_waterline(s,t)
    elif t<230.69:
        ride(s,t,(227.61,1.461,.293,3.749,.0,.372,-.19,32.88,.005,.003,1.41),
            (228.73,.068,.257,4.818,-.17,.643,-.039,32.31,.006,.003,-1.06),
            (229.682,-1.12,.396,5.124,-.166,.973,-.049,34.13,.005,.003,-2.69),
            (230.69,-1.973,.679,5.234,.017,1.206,-.083,35.861,.006,.004,-4.31))
        focus=s.at
    else:
        if t<236.73:
            # Move up beyond the reflection, tracking the second sheet.
            ride(s,t,(230.69,-2.96,-.964,4.198,-.03,-.229,.094,40.336,.005,.003,-3.),
                (232.89,-1.461,-1.17,5.693,-.372,.104,.0,38.121,.006,.004,-1.84),
                (234.519,1.416,-.936,5.279,.289,.117,.066,39.119,.006,.003,1.6),
                (236.73,3.992,-.676,4.018,.38,-.041,.067,42.311,.005,.003,5.851))
        elif t<243.381:
            # The second invocation backs off, exposing the distance between
            # the two helices, then travels toward their crossing.
            ride(s,t,(236.73,4.732,1.836,4.774,.117,.023,.047,43.819,.004,.003,7.438),
                (238.47,2.163,1.334,7.021,.059,.099,-.094,42.768,.004,.003,3.649),
                (240.461,-1.82,-.081,8.391,-.129,.149,.0,39.918,.003,.003,-2.189),
                (242.011,-2.361,-1.051,6.411,-.209,.189,.116,38.226,.004,.003,-5.4),
                (243.381,-1.761,-.997,4.781,-.127,.094,.031,40.338,.006,.004,-7.39))
        elif t<249.235:
            # Cut along the same axis to read the whole confluence. A high
            # approach brings one spiral behind the other without a planar zoom.
            ride(s,t,(243.381,-1.96,-1.461,9.32,-.016,.0,.0,43.791,.003,.002,-6.32),
                (245.371,.113,-.318,8.783,-.173,-.122,.024,43.138,.003,.002,-1.91),
                (247.351,2.961,1.856,7.319,.061,-.049,.11,43.391,.004,.003,3.39),
                (249.235,4.491,2.211,6.211,.218,.019,.151,44.531,.004,.003,6.721))
        else:
            # One breath to the end. Leave the last blue dust behind and
            # continue through the bare sky for a beat after both colours go.
            ride(s,t,(249.235,1.583,1.16,8.97,.0,.038,.0,43.881,.004,.003,4.572),
                (251.041,.427,.426,10.427,.008,.008,.0,42.724,.003,.003,2.121),
                (253.716,-1.041,-.729,12.039,-.317,.243,.0,41.311,.003,.002,-.917),
                (256.292,-1.79,-1.483,13.401,-.178,.471,.017,40.017,.002,.002,-1.871),
                (259.,-1.917,-1.786,14.09,.0,.59,.062,39.881,.001,.001,-2.089))
        s.eye[1]+=y;s.at[1]+=y
        focus=s.at+V(.0,.0,.239)*S(238.,243.,t)*S(255.,248.,t)
    s.focus=float(np.dot(focus-s.eye,unit(s.at-s.eye)))

def _light(s,t):
    s.eclipse=0.;s.city=0.;s.metro=0.;s.vista=0.
    if t<224.75:
        s.deep()
        s.sun=unit(V(-.274,.711,-.652))
        s.key=V(.257,.659,.828)
        s.dust=.487+.264*S(222.71,224.75,t)
        s.ex=.873;s.power=.968;s.velvet=.649;s.gilt=.196
        return
    dawn=pulse(t,225.81,228.79,229.542,233.442)
    night=S(229.096,234.711,t)
    s.water=float(t<236.73)
    s.keep=.297
    s.sky=mix(V(.003,.006,.017),V(.066,.138,.286),dawn)
    s.horizon=mix(V(.021,.039,.071),V(1.186,.437,.219),dawn)
    s.key=mix(V(.777,.84,1.),V(1.,.627,.412),dawn)
    s.sun=unit(V(-.41+.162*night,.037+.113*dawn+.258*night,-1.))
    s.moon=.493*dawn+.057*(1.-night)
    s.rain=.228*S(227.739,225.031,t)
    s.ex=.928-.178*dawn-.091*night
    s.cold=.652-.37*dawn
    s.velvet=.607+.171*night
    s.night=1.-.623*dawn
    s.power=.911+.066*dawn-.136*S(250.41,256.42,t)
    s.gilt=.332+.174*dawn+.229*night+.19*S(249.235,253.39,t)
    s.galaxy=.04+.942*night if t<236.73 else 1.043
    s.dust=(.138+.164*night)*S(258.391,255.278,t)
    if t>=236.73:
        s.key=mix(V(.419,.403,.538),V(.083,.087,.134),S(251.712,257.984,t))
        s.horizon=V(.012,.019,.048)
        s.sky=V(.0017,.0038,.014)
        s.ex=.793+.049*S(243.381,247.51,t)
    # Leave a clear sky; no impact flash, no remaining emblem.
    s.fade=1.-S(257.42,258.948,t)

def scene(s,t):
    T=_tide(t)
    _light(s,t)
    _camera(s,t,T)
    composed=getattr(s,'composed',False)
    s.composed=True
    profile=_tide_params(t)
    for h in (-1,1):_sweep(s,t,h,T,profile)
    _echo(s,t,T)
    s.composed=composed
    return s


