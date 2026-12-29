"""One gathering, repeated in memory. No tokens. The colour is exchanged by the currents."""
from wind import *
from track import ride,path
import ecliptic,overpass,relic,flight,corolla

def night(s,blue=.69):
    s.moon=0.;s.eclipse=0.;s.dust=.36;s.night=1.;s.galaxy=.84
    s.ex=.915;s.velvet=.914;s.gilt=.44;s.power=1.04
    s.horizon=(.011,.024,.065);s.sky=(.003,.009,.024)
    s.sun=V(-.18,.195,-1.)
    s.key=(.925,.79,.82)
    s.cold=blue
    return s

def coil(s,C,d,t,a=1.,r=.86,phase=0.,slant=.21,zoom=.0):
    # The two luminous spines of the currents have their own depth and arrive at different times.
    if a<.006:return
    u=np.linspace(0,1,242)
    for col in range(2):
        side=2*col-1
        th=u*(5.24+.49*cos(.51*t))+phase+pi*col+.512*t
        w=d*(.516+(1.24-.61*u)*(1.-u)**.95)
        w*=1.+.115*np.sin(th*3+.53*t)
        yr=np.sin(th)*w
        v=np.stack([w*np.cos(th),yr*slant+.166*side*d*np.sin(u*pi),yr*(1-slant*.57)-.13*d],1)
        ripple=zoom*(.25+.75*u)
        v[:,1]+=d*ripple*np.sin(3*th)
        q=C+v
        s.trails.append((q,col,.077*d*r,1.3*a))
def river(s,t,C,r,amp,phase,tilt=.52,n=431):
    # Airborne petals arranged along two joined helices, on distinct tangential planes.
    for col in range(2):
        (x,y,z,h,b,c,k,v,j,g),rnd=seeds(n,281+col)
        f=(x+.073*t)%1.
        a=f*5.75+phase+pi*col+.296*t
        rad=r*(1.75-1.13*f+.091*rnd[0])
        Z=rad*np.sin(a)
        p=C+np.stack([rad*np.cos(a),tilt*Z+.093*r*rnd[1]+.11*rad*np.cos(2.4*a),.71*Z+.14*r*rnd[2]],1)
        size=r*(.013+.053*c**2)*S(0.,.12,f)*S(1.,.73,f)*amp
        s.composed=True
        s.petals(p,col,size,281+col,spin=.415,bright=.973,metal=.42,spread=.12)
        s.composed=False

def assemble(s,p,scale,u,normal,turn,t,key=93,colour=1.,sleeves=0.,n=450,loft=.18,astray=False):
    """Translate the actual individual sheets of the corolla along staggered helices.
    The final mesh remains ordered in the last tenth of its flight."""
    if scale<.001:return
    g=s.rose(p,colour,scale,normal,turn=turn,key=key,bright=1.068,n=n,openness=.72+.28*S(.48,.95,u))
    row=corolla.rows(g);level=np.where(corolla.cap(g),15,0)
    alpha=g[:,6].astype('d')
    (x,y,z,w,b,c,k,v,j,h),rnd=seeds(len(g),key+408)
    loose=1.-S(.038+.323*row+.095*x,.584+.356*row+.049*x,u)
    # Bring the distant lips in from outside. The last part of the path is radial.
    theta=alpha+(1.08+2.23*y)*loose+.36*loose*np.sin(t*1.34+x*6)
    az,el=g[0,4:6]
    L=V(cos(az),0,-sin(az))
    D=V(-sin(el)*sin(az),cos(el),-sin(el)*cos(az))
    axis=np.cross(L,D)
    radius=scale*(.47+1.26*row+.91*x+.463*z)*loose
    point=p+np.outer(radius*np.cos(theta),L)+np.outer(radius*np.sin(theta),D)
    point+=np.outer(scale*loose*(rnd[0]*.51+.16*np.cos(theta*2+t)),axis)
    point[:,1]+=np.maximum(0.,.28*scale-point[:,1])*loose+loft*scale*loose
    g[:,:3]=point
    # Each incoming surface retains the curved lip of its settled mesh.
    g[:,3]*=1.-(.27+.28*z)*loose
    g[:,4]+=.92*loose*np.sin(3.1*alpha+t*.46)
    g[:,5]+=.73*loose*np.cos(t*.72+5.2*x)
    g[:,6]+=(1.31*y+.78)*loose
    g[:,7]=np.where(c<sleeves,1.-colour,colour)
    g[level==15,3]*=1.-loose[level==15]
    if astray:g[:,11]=2.+np.clip(loose*2.2,0.,1.)
    return g

def overture(s,t):
    night(s)
    s.water=.0;s.metro=.0;s.galaxy=.976
    s.sun=V(-.096,.115,-1.);s.cold=.53;s.key=(1.,.69,.62)
    # One sweep. Start alongside a column of fragments, arc to a head-on
    # view of the completed rose, then pass under the two spiral wakes.
    assemble_u=S(.48,9.34,t)*(1.-S(11.44,15.075,t))
    p=V(.055*cos(t*.51),3.21+.071*sin(t*.85),-.19)
    normal=V(.26*cos(t*.41),.645+.19*cos(t*.54),1.)
    g=assemble(s,p,1.39,assemble_u,normal,.21*t+.27*sin(.39*t),t,key=81,sleeves=.0,loft=.11)
    q=S(.5,8.4,t)
    # The outer three whorls are lit by the blue half of the same current.
    g[:,7]=1.
    g[:,11]=2.459
    g[:,9]*=.936
    s.power=.941;s.gilt=.146
    rush=1.-.682*S(3.6,8.73,t)+.66*S(11.58,15.07,t)
    river(s,t,p,1.823,rush,.75,.74,613)
    coil(s,p,2.593,t,.875-.26*q+.31*S(10.,13.,t),1.31,.54,.775,.149)
    f=.24+.7*S(.06,4.27,t)
    s.eclipse=.21*f;s.dust=.38
    ride(s,t,
       (.0,-1.89,3.69,2.34,.033,3.31,-.13,55.,.005,.002,-20.,2.45),
       (1.77,-1.16,4.75,5.64,.14,3.29,-.26,48.,.003,.002,-13.,5.84),
       (3.367,.59,4.03,8.64,.02,3.2,-.22,41.,.002,.001,3.,8.48),
       (5.45,2.971,3.28,6.449,.13,3.18,.0,41.,.003,.002,13.,6.89),
       (7.68,1.08,3.53,5.49,.0,3.17,-.11,37.,.005,.003,8.,5.21),
       (9.54,-.44,4.267,4.39,-.01,3.20,-.068,37.,.004,.002,-1.,4.27),
       (11.59,-1.044,3.141,2.07,-.23,3.13,.014,36.,.009,.004,-7.,2.03),
       (12.63,-1.371,2.244,2.72,.085,3.15,.0,40.,.006,.002,-11.,3.05),
       (14.139,.036,2.865,5.42,.19,3.28,-.22,45.,.002,.002,6.,5.33),
       (15.075,.88,3.522,7.585,.07,3.15,-.19,44.,.002,.001,14.,7.71))
    return s

def plain(s):
    """Shed the old display pieces. A slipstream takes their place if a shot tracks them."""
    original=s.groups[0]
    s.groups[0]=[]
    for i,g in enumerate(original):
        if len(g)!=1 or g[0,10]<0:
            s.groups[0].append(g)
            continue
        x=g[0]
        if x[3]<.0001:continue
        t=s.t
        if (15.075<=t<26.783 or 167.279<=t<178.987 or 143.863<=t<149.717 or 178.987<=t<196.549):continue
        # Ordinary petals, no outline, no additional light. Follow the same path in depth.
        n=17
        a=np.arange(n);th=2.39996*a+.48*t+i
        r=.29*np.sqrt(a)
        size=min(x[3],.215)
        pts=x[:3]+size*np.stack([.83*r*np.cos(th),.828*r*np.sin(th),.524*np.sin(th*2.44+t*.44)+.21*r],1)
        s.petals(pts,x[7],size*(.25+.12*np.cos(a*.87)),352+i,spread=.13,bright=1.01,spin=.46,metal=.285,close=True)
    return s

def take(t,old):
    s=Shot(t)
    if 123.374<=t<143.863:
        import nocturne
        return nocturne.stage(s,t)
    if t<15.075:return overture(s,t)
    if t<26.783 or 167.279<=t<178.987:
        x=plain(flight.make(t,old))
        x.vista=.0;x.galaxy=.79;x.metro=.52;x.fold=.24;x.eclipse=.69
        x.sky=V(.001,.002,.016);x.horizon=V(.026,.036,.08)
        x.moon=0.;x.dust=.27;x.sun=V(.09,.22,-1. if t<100. else 1.)
        x.cold=.69;x.ex=.898;x.power=.95
        # Two motions, the same place. The second view comes from above the storm.
        beat=t-15.075 if t<50. else t-167.279
        coil(x,V(0.,.94,.0),1.18,beat,.75*S(-.1,2.,beat)*S(11.6,4.16,beat),.842,.1,.348)
        return x
    if t<38.491:
        relic.gallery(s,t);s.groups[0]=[]
        p,r,*_=s.crystal
        u=t-26.783
        f=.88*S(.57,7.34,u)*(1.-S(8.31,11.69,u))
        assemble(s,p,.097+.087*f,f,(.0,.42,1.),.27*u,u,79,n=61,loft=.0)
        return s
    if t>=219.965:
        import breath
        return breath.scene(s,t)
    if t<49.18:
        import harp
        return harp.scene(s,t)
    if t<62.19:
        s=plain(old(t))
        if t<55.:
            # We recognise the same rose by the way it comes together.
            s.groups[0]=[]
            u=S(49.24,53.28,t)
            s.guards=[]
            p=V(.0,.44-.162*u,.0)
            assemble(s,p,.428+.055*u,.995*u,(.0,1.,.12),.91*u,t,key=81,n=134)
            s.guards=[[*p,.47*u+.06]]
        return s
    if t<73.615:return vow(s,t,False)
    if t<79.469:return plain(old(t))
    if t<91.177:
        s=plain(relic.garden(s,t))
        s.gilt=.186
        return s
    if t<132.155:
        s=plain(old(t))
        if 123.374<=t<132.155:
            relic.glass(s,2);s.trails=[]
        return s
    if t<143.863:return vow(s,t,True)
    if t<149.717:
        s=plain(old(t))
        u=(t-143.863)/5.854
        # The centre is the space which has opened between them.
        f=S(.63,1.,u)
        for side in [0,1]:
            a=np.linspace(0.,1.,133)
            th=a*6.28+side*pi+u*3.51
            r=.49*(1.-a)+.144*a+.33*f
            points=V(0.,2.,0.)+np.stack([np.cos(th)*r,np.sin(th)*r,.095*a+.23*f],1)
            s.trails.append((points,side,.043,.87*(1.-f)))
        return s
    if t<196.549:return plain(old(t))
    if t<219.965:return farewell(plain(old(t)),t)
    return plain(old(t))

def vow(s,t,second):
    # The red and blue halves of the vow: first horizontal wakes rising side
    # by side. When remembered, a skein of silk unwinding into empty air.
    u=t-(132.155 if second else 62.19)
    width=11.708 if second else 11.425
    v=u/width
    night(s)
    s.galaxy=.58;s.power=.954;s.dust=.186;s.gilt=.34;s.fw=2 if second else 1;s.ft=u
    s.metro=.39 if second else .0
    s.fold=.12+.192*v;s.crown=.27*v;s.pulse=.67
    s.sun=V(-.35,.339,-1.)
    s.sky=V(.001,.003,.013);s.horizon=V(.044,.022,.063)
    s.vista=.0 if second else 1.;s.squall=1.;s.latitude=.61
    # Curves are continuous in world time. Every petal retains its own seed.
    def braid(a,i):
        d=2*i-1;th=a*6.2831853
        if second:
            k=S(.34,.95,v)
            angle=th*(1.18+.57*k)+u*.49+i*pi
            r=.261+(1.-a)**.59*(1.03+.38*np.cos(angle*3.))
            length=1.84*(1.-k)+.31
            rise=(a-.477)*length
            base=np.stack([np.cos(angle)*r,rise+.211*np.sin(2.*angle),np.sin(angle)*r],1)
            turn=k*1.28
            base[:,1],base[:,2]=base[:,1]*cos(turn)+base[:,2]*sin(turn),base[:,2]*cos(turn)-base[:,1]*sin(turn)
            return base+V(.0,1.39+.59*k,.0)
        q=S(.058,.509,v)
        shift=1.52*(1.-q)+.47-.25*S(.66,.856,v)
        angle=th*(1.08+v*.39)+.58*u+i*pi
        r=.846+.206*np.cos(2.0*angle+.28*u)+.18*(1.-a)
        h=.88+.24*q+.21*sin(1.06*u+i*.58)
        return np.stack([d*shift+np.cos(angle)*r+.148*np.cos(th*2.),
                         h+r*(.27+.63*q)*np.sin(angle)+.21*np.cos(angle*2.3+u*.6)*q+.32*S(.67,.97,v),
                         d*.847*(1.-q)+r*np.sin(angle)*(.91-.48*q)+.38*np.sin(angle*2.+1.7*i)],1)
    for i in [0,1]:
        n=825
        (x,y,z,w,b,c,k,g,j,h),rnd=seeds(n,801+i)
        u0=(x+.051*u)%1.
        fac=np.sin(pi*u0)**.775
        q=braid(u0,i)
        drift=S(8.47,11.4,u)
        size=(.021+.042*y)*fac*(1.-.2*drift)
        d=.055+.105*fac+.18*drift
        pts=q+np.stack([rnd[0]*d,rnd[1]*d*np.sin(pi*u0),rnd[2]*d],1)
        pts[:,1]=np.maximum(.05,pts[:,1])
        s.composed=True
        s.petals(pts,i,size,801+i,bright=1.069,spread=.183,metal=.32,spin=.397)
        s.composed=False
        points=braid(np.linspace(0,1.,201),i)
        s.trails.append((points,i,.13,1.2))
        # Gilt thread travels along the wake, never a floating medallion.
        if not second:
            s.trails.append((points[72:]+V(0.,.044,.084),2,.027,.85*qglow(u)))
        for at in [1.,4.5,6.85,9.78]:
            if 0<u-at<2.:s.ring(.59*(2*i-1),.2,u-at,.725)
    if not second:
        ride(s,u,(0.,-1.27,.414,3.42,-1.56,1.06,.12,35.,.007,.004,-9.,3.18),
        (2.39,-1.41,.83,5.74,-.45,1.23,.14,39.,.003,.002,-4.,5.3),
        (4.23,-.136,.54,5.93,.0,1.48,-.13,39.,.001,.001,2.,5.7),
        (6.48,1.09,1.62,4.41,.03,1.26,.0,41.,.002,.001,6.,4.22),
        (8.85,.91,2.03,3.36,.145,1.53,.16,40.,.002,.001,8.,3.29),
        (10.42,.0,1.46,2.58,.0,1.36,.0,41.,.001,.002,1.,2.36),
        (width,-.21,1.283,1.548,.0,1.39,-.14,46.,.002,.002,-8.,1.43))
    else:
        ride(s,u,(0.,.335,.42,4.12,.15,1.395,.0,38.,.003,.002,1.,4.),
        (2.37,1.72,.22,5.18,.0,1.53,.0,38.,.002,.002,-5.,4.84),
        (4.44,2.348,2.26,3.09,.0,1.43,.0,43.,.003,.002,-11.,3.83),
        (6.63,1.34,3.43,3.98,.0,1.7,.0,40.,.002,.001,-21.,4.45),
        (9.6,-.27,2.91,5.66,.0,1.78,.0,39.,.002,.001,-18.,5.62),
        (width,.03,2.31,3.5,.0,2.,0.,44.,.001,.001,-14.,3.42))
        s.galaxy+=.41*S(8.9,11.3,u)
        s.metro*=S(10.86,8.3,u)
        s.water=1.
    return s
def qglow(u):
    return .41+.43*S(.5,5.6,u)

def farewell(s,t):
    # One unbroken shot. Two orbital lines leave the old flower, pass
    # through the fireworks together and slip over the far horizon.
    s.trails=[];s.metro=0.;s.galaxy=.63;s.crown=0.;s.fold=0.
    s.sky=(.001,.004,.019);s.horizon=(.029,.035,.068);s.moon=.016
    s.night=1.;s.vista=1.;s.squall=.98;s.latitude=.45;s.sun=V(-.56,.21,-1.)
    s.gilt*=.69
    if 203.4<t<210.79:s.groups[1]=[]
    fade=S(201.21,204.01,t)*S(213.44,209.04,t)
    if fade>0:
        center=V(0.,1.91,-2.51)
        for i in range(2):
            a=np.linspace(0.,1.,213)
            th=6.12*a+pi*i+.39*(t-204.)
            r=2.561+.26*np.cos(4*th)
            Z=.43*np.cos(th*.5+i*3.14)*np.sin(pi*a)
            knots=center+np.stack([np.cos(th)*r,np.sin(th*2.)*1.045+.38*np.sin(th),Z],1)
            knots[:,0]+=.34*(t-206.)
            s.trails.append((knots,i,.118,1.27*fade))
            s.petals(knots,i,.038*fade*(np.sin(a*pi)**.68),981+i,spin=.59,bright=1.01)
    return s
