"""One gesture, three outcomes. First tighten, then look up, finally let the flower go."""
from wind import *
from track import ride,signed
from act1 import home,fireworks
from vow import plume
def assemble(s,t):
    home(s,t)
    u=(t-49.18)/5.82
    s.moon=.049;s.dust=.085;s.gilt=.23
    ride(s,u,(0.,-.51,4.72,1.25,0.,.17,.0,37,.007,.003,1.),
        (.45,-1.93,2.64,1.54,0.,.24,.0,37,.007,.003,-3.),
        (.75,-1.45,.79,2.33,.0,.447,.0,35,.01,.003,-4.),
        (1.,-.37,.57,1.98,.0,.64,.0,34,.011,.004,0.))
    q=S(0.,.92,u)
    for i in (0,1):
        n=470 if not i else 182
        th=np.arange(n)*2.399963+.85*u
        d=(np.arange(n)+.5)/n
        r=(.57+1.57*d)*(1.-.36*q) if not i else (1.79-1.62*q)*np.sqrt(d)
        (a,b,c,e,f,g,h,j,k,l),_=seeds(n,49+i)
        angle=th+.81*q+.14*a
        y=.047+(.21+.28*(1.-d))*q+(.13+q*.14)*np.sin(4*angle+u*3)*np.sin(pi*u)+.17*b
        if i:y=.052+.33*q+.19*(1.-d)*q
        pts=np.stack((r*np.cos(angle),np.maximum(.072,y),r*np.sin(angle)),1)
        s.composed=True
        s.petals(pts,i,(.074 if not i else .061)*(1.-i*S(.47,.76,u-.09*b)),49+i,
              spin=.14,metal=.14,rpy=(angle,1.3-.83*q+.11*f,.33*g+angle))
    s.composed=False
    signed(s,(0.,.105+.69*q,0.),1,.148,(.0,1.36-.88*q,-.65+u))
    if u>.43:
        r=.41*S(.43,.89,u)
        h=.095+.241*S(.49,.92,u)
        s.rose((0.,h,0.),1,r,turn=.83*u,openness=.44+.56*S(.66,1.,u))
        s.guards=[[0.,h,0.,r*1.055]]
    s.ring(.0,.0,t-49.58);s.ring(.0,.0,t-51.49,1.3)
    return s
def promise(s,t):
    home(s,t);fireworks(s,t,1)
    s.groups=[[],[]];s.dust=.075
    u=(t-62.19)/11.425
    ride(s,u,(0.,-.67,.47,5.27,.0,1.43,-.13,36,.002,.001,1.),
        (.28,-.42,.25,5.48,.0,1.45,-.11,36,.002,.001,.0),
        (.7,1.16,1.69,3.67,.0,.86,.0,38,.005,.002,4.),
        (1.,.52,1.83,1.96,.0,.93,.0,34,.011,.003,-1.))
    k=S(.08,.78,u)
    for i,d in [(0,-1),(1,1)]:
        p=V(d*(1.24-.54*k),.66+.164*sin(u*pi+d)+.29*k,-.31+.23*k)
        plume(s,i,p,-d,.95*t,22+i,.82+.11*k,theta=-d*(.16+.67*k))
        signed(s,(d*(.721-.564*k),.76+.22*k+.057*d,.34),i,.124,(.21*d,.32,-.64*d+.11*t))
    s.ring(.0,.0,t-63.82);s.ring(-.75,.19,t-68.31)
    s.flash+=.08*S(.89,.995,u)
    return s
def storm(s,t):
    home(s,t);s.nightcity();s.power=.9;s.moon=.05;s.gilt=.24;s.dust=.035
    v=t-178.987
    stop=S(3.46,5.02,v)
    launch=S(6.21,9.89,v)
    s.invert=0. if v<3.46 else min(v-3.46,1.56)**2/3.12+max(0.,v-5.02)+max(.0,v-6.21)*1.62
    s.rain=.72*(1.-.9*S(13.,16.3,v))
    s.storm=v
    # The red canopy falls apart. Blue lets the gift go, opens and rises.
    hold=1.-S(4.31,6.11,v)
    bloom=.468*hold
    if bloom>.00001:
        p=V(-.51,.371+.11*hold,.24)
        s.rose(p,1,bloom,(.26,.54,.71),turn=.111*v,openness=.96,n=144)
        s.guards=[[*p,bloom*1.08]]
    if v<5.854:
        ride(s,v,(0.,.36,1.07,4.64,.0,1.33,.0,39,.005,.002,3.),
          (3.38,.92,.69,3.49,-.14,.98,.0,39,.006,.002,.0),
          (5.854,.56,.51,2.53,-.02,.723,.0,36,.011,.004,-1.))
    elif v<10.663:
        ride(s,v,(5.854,-2.14,.17,4.02,.0,1.14,.0,39,.006,.003,-5.),
          (7.34,-.12,.34,5.04,.0,1.56,.0,43,.004,.002,0.),
          (9.12,1.66,1.09,5.72,.0,1.84,.0,44,.005,.002,4.),
          (10.663,2.77,2.97,4.71,.0,1.98,.0,41,.006,.002,2.))
    else:
        ride(s,v,(10.663,2.77,2.97,4.71,.0,1.98,.0,41,.006,.002,2.),
           (13.8,.46,5.45,3.17,.0,1.44,.0,41,.006,.002,-3.),
           (17.562,-.78,2.66,1.75,.0,.37,.0,41,.009,.003,-4.))
    s.composed=True
    for i in range(2):
        n=(1280,730)[i]
        (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,178+i)
        v0=v-.36*k
        if i:
            u=S(.0,5.1,v0)
            lift=S(6.51,10.3,v0)
            bank=S(10.11,17.34,v0)
            th=tau*b+.083*v+.85*lift
            radius=(.43+1.73*np.sqrt(a))*(1.-.67*u)+1.04*lift+.50*bank
            y=(2.17+.36*(1.-a)+.117*yy)*(1.-u)+u*(.48+.75*d)+lift*(1.26+.82*(1.-a))+bank*(-1.36-1.17*d)
            y=np.maximum(.081,y)
            fade=1.-S(10.68,16.56,v0-1.12*a)
        else:
            lift=S(5.7,9.38,v0)
            bank=S(10.,17.47,v0)
            th=tau*b-.117*v-1.17*lift+.35*bank
            radius=.67+.83*a-.21*stop+lift*(1.31*np.sqrt(a))+.14*np.sin(th*4.+.43*v)-.28*bank
            y=.09+.34*d+.12*np.sin(th*3.)+lift*(.11+1.69*(a**.8)+.10*yy)
            y=np.maximum(.072,mix(y,.062+.041*d,bank))
            fade=1.-S(14.11,17.71,v0-1.03*a)
        z=radius*np.sin(th)-.16
        x=radius*np.cos(th)
        if not i:
            x+=-.36*(1.-lift);z-=.14*(1.-lift)
        s.petals(np.stack((x,y,z),1),i,.057*fade,178+i,bright=1.16,
                 rpy=(th+.36*c,1.32-.91*d+.24*np.sin(th+v*.32),th+.41*e),spread=.19,metal=.33)
    s.composed=False
    z=.63-.55*S(11.44,17.562,v)
    signed(s,(.26-.22*launch,.99+1.47*launch-1.65*S(11.51,17.56,v),z),1,.168,(.24,.34+.16*sin(v*.32),.57+v*.19))
    signed(s,(-.22+.07*launch,.78+1.31*launch-2.02*S(10.93,17.51,v),z+.07),0,.134*(1.-S(13.2,17.42,v)),(-.24,.28,-.37+.28*v))
    if v>14.6:
        r=1.27*S(14.6,17.562,v)
        if r>.002:
            s.rose((.0,.021,.0),0,r,turn=(t-196.55)*.263,key=57,n=415,openness=1.,hole=.12,bright=.91)
            s.groups[0][-1][:,11]+=1.
            s.guards=[[.0,.021,.0,r*1.017]]
    s.ring(.0,.0,v-5.81,1.86);s.ring(.0,.0,v-6.12,1.57);s.ring(.0,.0,v-6.56,1.28)
    s.flash=.21*math.exp(-((v-6.62)/.216)**2)
    return s
def field(s,t):
    u=(t-249.235)/9.765
    s.sunset(.64+.32*u);s.moon=.31;s.dust=.18;s.gilt=.25
    ride(s,u,(0.,.063,.28,1.41,0.,.064,0.,33,.014,.004,-1.),
           (.29,.41,1.49,2.63,.0,.09,.0,34,.008,.002,1.),
           (.76,1.12,3.08,7.84,.0,.48,-1.68,38,.004,.002,.0),
           (1.,1.21,3.96,10.42,.0,.81,-2.73,39,.003,.002,.0))
    k=S(.17,.57,u)
    for col,d in [(0,-1),(1,1)]:
        signed(s,(d*(.149+.086*k),.054+.009*sin(t*1.5)+.193*k,-.081*u),col,.137*(1.-S(.32,.53,u)),(.13,1.37-.48*k,.74+.22*d))
    def flower(x,z,r,tw,rows):
        if r<.006:return
        s.rose((x,.012,z),0,r,(.0,1.,.14),turn=tw,n=rows,openness=.75+.25*k,bright=1.11)
        p=s.groups[0][-1]
        m=np.cos(p[:,6]+.18)
        p[:,7]=S(-.25,.25,m)
    flower(0.,0.,.877*k,.14*t,214)
    # A wave triggered by the two keepsakes travels into the distance.
    for j in range(44):
        d=1.48+1.97*(j/44.)+4.22*(j/44.)**.71
        a=j*2.399963+.23
        r=(.259+.157*sin(a*3)**2)*S(.24+.041*d,.51+.058*d,u)
        flower(d*cos(a),d*sin(a)-.07,r,a+t*.064,25)
    n=2720
    (a,b,c,d,e,f,g,h,j,k0),_=seeds(n,57)
    th=tau*a+.12*u
    r=1.27+12.*np.sqrt(b)
    P=np.stack([r*np.cos(th),.032+.037*c,r*np.sin(th)],1)
    s.composed=True
    s.petals(P,(np.sin(th*3.+1.3*r)>.0)*1.,.081*S(.17,.51,u-.039*r),57,rpy=(d,1.36+.1*e,f*6.+.47*u),spread=.24,metal=.21)
    s.guards=[[*g[0,:3],g[0,3]*1.025] for g in s.groups[0] if len(g)>1]
    for j in range(5):s.ring(0.,.0,t-251.2-.38*j,1.23)
    return s
