"""The shelter, first seen from the water and later from the sky."""
from wind import *
from track import ride,signed
from act1 import home,fireworks
@lru_cache(40)
def train(n,lanes):
    i=np.arange(n*lanes)
    u=(i//lanes+(i%2)*.42)/n
    z=((i%lanes)+.5)/lanes-.5
    return u,z
def plume(s,col,P,side,time,key=44,scale=1.,open_=0.,lift=0.,size=1.,fade=1.,theta=0.):
    # The same ranks turn together. The edges lag the spine; the front
    # folds like a cupped hand. Individual leaves are never re-seeded.
    u,z=train(43,10);n=len(z)
    (a,b,c,d,e,f,g,h,l,j),(xx,yy,zz,w)=seeds(n,key)
    ph=6.28318*(z+.14*u)+time*.39+.31*np.sin(u*4.4-time*.58)
    bulge=np.sin(u*pi)**.67
    width=.09+.266*bulge+.074*np.cos(pi*u*1.1)+.024*a
    X=side*(.338-1.76*u**1.68-.18*z*z)+.012*xx
    Y=width*np.sin(ph)+.35*u*np.sin(4.5*u-time*.96+col*2.)+.016*yy
    Z=width*np.cos(ph)+.39*u*np.cos(u*4.1-time*.54)+.013*zz
    tail=S(.41,.99,u)
    Y+=tail*(.38*np.sin(2.*ph+u*1.98+time*.53)+.23*np.cos(time*.84+u*5.6))
    Z+=tail*.36*np.cos(2.*ph+u*1.98+time*.53)
    X-=tail*side*(.58+.24*np.cos(ph))
    x=X*cos(theta)-Y*sin(theta)
    y=Y*cos(theta)+X*sin(theta)
    # A slow helical current opens into a broad transverse red canopy.
    ang=tau*(.97*z+.022*b+u*1.66)
    r=.096+1.79*np.sqrt(u+.015)+.022*xx
    x=mix(x,r*np.cos(ang),open_);y=mix(y,.34*(1.-u)+.067*np.sin(ang*3.+time+u*6.)+.013*yy,open_)
    Z=mix(Z,r*np.sin(ang),open_)
    grid=np.array([x,y,Z]).T*scale+P
    size=.064*scale*size*(.84+.13*a)*(1.+open_*.87)*S(.0,.22,fade-.78*d)
    s.composed=True
    s.petals(grid,col,size,key,1.08,spread=.06,metal=.23,rpy=(.3+.42*np.cos(ph)+.16*b,
       mix(.7*np.sin(ph+.67),1.38+.11*np.sin(ang*3+time),open_),ph*.27+side*.82+.26*a))
    s.composed=False

def approach(s,t):
    home(s,t)
    s.sunset(.24+.45*S(3.4,15.,t));s.dust=.083
    u=(t-3.367)/5.854
    if t<9.221:
        ride(s,u,(0.,-.76,.37,1.53,-.57,.45,-.21,35,.012,.004,-5.),
          (.32,-1.36,1.31,3.32,-.33,.77,-.1,34,.01,.004,1.),
          (.77,.14,2.27,4.,.0,.84,-.06,37,.007,.003,2.),
          (1.,.41,1.21,3.29,.0,.87,-.07,37,.007,.003,0.))
        r=1.44-.76*S(.03,.96,u)
        for col,d in [(0,-1),(1,1)]:
            plume(s,col,V(d*r,.79+d*.26*sin(pi*u),d*(1.-u)*.7),-d,t,22+col,theta=d*.16*sin(u*pi))
        s.ring(-.61,.1,t-4.17);s.ring(.73,-.1,t-5.14)
    elif t<15.075:
        u=(t-9.221)/5.854
        ride(s,u,(0.,.41,1.21,3.29,0.,.87,-.07,37,.007,.003,0.),
             (.38,-.09,.69,2.11,.01,.802,.35,34,.013,.005,1.),
             (.59,-.37,.87,2.08,-.016,.805,.34,35,.009,.004,-1.),
             (1.,-.07,1.09,3.14,-.16,.781,.0,34,.01,.004,-2.))
        for col,d in [(0,-1),(1,1)]:
            r=.68+.29*sin(pi*u)
            plume(s,col,V(d*r,.79,.0),-d,t,22+col)
            px=.563*d*(1.-2.*S(.08,.92,u))
            py=.805+d*(.044+.168*sin(u*pi))
            signed(s,(px,py,.36+.13*sin(u*pi)),col,.119,(.25*d,.31*sin(u*pi),-.34*d+u*d*1.87))
    return s
def rescue(s,t,above=False):
    # A single rain strike, filmed simultaneously from the two sides.
    home(s,t)
    local=15.075+(t-167.279) if above else t
    v=local-15.075
    strike=S(2.53,3.63,v)
    leap=S(4.53,8.04,v)
    wing=S(6.64,10.99,v)
    hidden=S(6.15,9.14,v)
    s.sunset(.67*(1.-S(.0,4.8,v)))
    s.moon=.07+.72*(1.-S(.0,3.7,v))
    s.rain=.86*S(2.49,7.4,v);s.shield=wing;s.ceiling=2.
    s.power=.91;s.gilt=.18;s.dust=.07
    blue=V(-.654+.42*S(1.,4.8,v)-.36*leap,.78-.28*leap,.05+.26*leap)
    red=V(.62-.48*S(2.89,5.81,v)-.49*leap,.79+1.32*leap+.15*sin(pi*leap),-.04-.35*leap)
    plume(s,0,blue,1,local,22,scale=.97-.13*leap,theta=-.36*leap)
    plume(s,1,red,-1,local,23,scale=1.-.18*strike+.15*wing,open_=wing,theta=-.85*sin(leap*pi))
    signed(s,blue+V(.04,.013,.413),1,.118,(.21,.23,.52+.43*leap))
    signed(s,red+V(-.12,.08,.39-.22*wing),0,.107,(.16,.21,-.9+.23*v))
    s.drop=([.67,1.98-.88*S(.47,2.63,v),.10],.095*S(0.,.45,v)*(1.-S(2.57,2.65,v)),1.03+.32*S(1.,2.5,v))
    if v>2.6:
        n=170;k=167;(a,b,c,d,e,f,g,h,l,j),_=seeds(n,k)
        age=np.maximum(0.,v-2.6-.41*b); theta=a*tau
        span=.068+(.28+.57*d)*age
        yy=1.05+(.22+.64*e)*age-.56*age**2
        P=np.stack([.67+np.cos(theta)*span,np.maximum(.035,yy),.11+.64*span*np.sin(theta)],1)
        s.composed=True
        s.petals(P,1,.042*S(.0,.4,age)*(1.-S(1.6,3.9,age)),k,rpy=(theta*.58,.5+age*.86,theta+.42*age),metal=.35)
        s.composed=False
        s.ring(.73,.13,v-4.19);s.ring(1.02,.13,v-4.42);s.ring(.14,-.09,v-4.47)
    if above:
        ride(s,v,(0.,1.98,1.38,-3.17,.06,.98,.0,36,.006,.004,3.),
          (2.52,1.18,1.97,-1.84,.41,.93,.0,37,.007,.004,2.),
          (4.23,.89,2.26,-2.85,.21,.79,.0,38,.008,.003,0.),
          (7.9,-2.44,3.32,-3.11,-.4,1.43,.0,40,.005,.003,-4.),
          (10.22,-.48,6.88,-1.11,-.41,2.,-.32,42,.005,.002,-5.),
          (11.708,.95,7.58,.45,-.41,2.,-.32,42,.005,.002,-3.))
    elif v<5.854:
        ride(s,v,(0.,-.07,1.09,3.14,-.16,.781,.0,34,.01,.004,-2.),
             (1.32,.64,1.32,2.51,.47,1.22,.06,35,.01,.004,.0),
             (2.61,.84,1.11,1.74,.53,1.,.19,37,.012,.004,1.),
             (3.88,.16,.93,3.31,.3,.85,.0,37,.008,.003,-3.),
             (5.854,-.13,.71,2.99,.01,.88,.0,38,.009,.004,.0))
    else:
        ride(s,v,(5.854,-.13,.71,2.99,.01,.88,.0,38,.009,.004,0.),
             (7.13,-1.02,.87,2.74,-.46,1.12,.17,37,.01,.004,1.),
             (8.04,-1.09,.57,2.38,-.52,.58,.4,35,.011,.004,-2.),
             (11.708,-.13,.37,1.79,-.55,.48,.53,36,.015,.0035,-3.))
    s.flash=.15*math.exp(-((v-2.61)/.093)**2)
    return s

