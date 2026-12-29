"""Suspended city. The flood, the river running into the clouds, the single drop."""
from wind import *
import ecliptic
from track import signed,ride,path
import vow,act1,returning
def stage(s,t,m=1.,e=.0,st=.33):
    s.nightcity();s.metro=m;s.moon=.017;s.rain=.0
    s.city=.18;s.galaxy=st;s.eclipse=e
    s.key=(1.,.89,.81);s.sun=V(.0,.32,-1.)
    s.horizon=(.016,.044,.122);s.sky=(.0017,.0024,.011)
    s.cold=.69;s.ex=.91;s.power=.99;s.gilt=.13;s.dust=.099
    return s
def ribbon(s,A,B,C,D,col,r=.11,power=1.):
    if power>.001:s.trails.append((curve(np.linspace(0.,1.,76),A,B,C,D),col,r,power))
def halo(s,o,r,phase,amp=1.,pitch=.28):
    c=cos(pitch);b=sin(pitch)
    for i in range(2):
        a=np.linspace(-2.86,.0,91)+pi*i+phase
        p=V(*o)+r*np.stack([np.cos(a),c*np.sin(a),b*np.sin(a)+.028*np.sin(a*4.)],1)
        s.trails.append((p,i,r*.062,amp))
def follow(s,P,col,n,w,key,time,amp=1.,count=147):
    # A continuous small comet with a larger characteristic leaf at its head.
    a,b,c,d=P
    ribbon(s,a,b,c,d,col,w,amp)
    (x,y,z,u,j,e,f,g,h,m),_=seeds(count,key)
    q=.004+.99*x**.69
    lane=curve(q,*P)
    ang=y*tau+time*.61+q*5.
    size=w*(.13+z)*(.64+.36*np.sin(q*pi))
    lane+=np.stack([.43*.62*size*np.sin(ang),size*np.cos(ang),size*np.sin(ang)],1)
    r=w*(.084+.257*q)*(.23+.77*np.sin(q*pi*.81))*S(.03,.22,q)
    s.composed=True
    s.petals(lane,col,r,key,rpy=(ang*.17+time*.24,.19+.76*np.sin(2*q+time*.69),ang+q*1.25),bright=.99,metal=.56)
    s.composed=False
    if n:signed(s,d,col,n,(.14*cos(time),.29*cos(time*.8),-.5+time*.77))
def coldopen(s,t):
    # Three seconds: behind a red rose the whole city folds inwards.
    stage(s,t,1.,.84,.52)
    q=S(.05,2.04,t);f=S(1.63,3.32,t)
    s.crown=.53+.47*q;s.fold=.26+.67*q;s.pulse=.87*S(.66,1.24,t)*(1.-S(1.2,2.74,t))
    s.sun=V(-.081,.22,-1.)
    o=V(.0,3.08-.34*f,.0)
    s.rose(o,1,.59+.1*q,(.024,.14,1.),turn=-.34+.49*t,openness=.71+.29*q,n=137)
    s.crystal=(o,.969,.033+.967*S(.83,3.29,t),.92)
    s.iriBend=.71
    s.gilt=.51;s.power=1.13
    halo(s,o,1.43+.54*q+.67*f,-1.04+1.46*t,1.15,1.16-.57*f)
    for i,side in enumerate([-1.,1.]):
        d=V(side*(1.21+.43*q),o[1]+side*(.91-.84*q),.21)
        P=(V(-side*7.,o[1]-1.45*side,-6.),V(-side*4.6,o[1]+2.81*side,-.71),
           V(side*1.46,o[1]+2.12*side,1.83),d)
        follow(s,P,i,.0,.222,200+i,t,.92)
    ride(s,t,(0.,-.67,2.7,3.37,.0,3.1,.0,43.,.002,.004,-15.),
          (1.,.33,3.54,4.67,0.,3.1,.0,44.,.002,.002,4.),
          (2.23,1.37,2.22,8.3,0.,3.81,-.26,57.,.001,.0018,17.),
          (2.79,.65,2.86,6.15,.0,3.46,.0,49.,.001,.0012,7.),
          (3.367,-.05,2.81,1.28,.0,2.735,.0,39.,.003,.003,-2.))
    s.flash=.023*math.exp(-((t-1.11)/.15)**2)
    return s
def meeting(s,t):
    stage(s,t,.95,.54,.42)
    s.fold=.48*(1.-S(3.36,8.,t));s.crown=.48*(1.-S(4.,9.,t));s.pulse=.42
    u=(t-3.367)/5.854
    o=V(-.26,1.33,0.)
    s.sun=V(-.061,.19,-1.)
    # The direction of both tails is picked up by the title.
    k=S(.32,.97,u)
    for i,d in enumerate((-1,1)):
        a=t*.9+.53+(i-1)*pi
        end=o+V(cos(a)*(1.16-.15*k),sin(a)*(.32+.32*k),sin(a)*.65)
        bend=V(sin(a),-cos(a),-cos(a)*.4)
        pts=(o+V(-3.41*d,1.83+.47*d,-6.65),o+V(2.1*d,-.65*d,-3.31),end+bend*1.91,end)
        follow(s,pts,i,.151,.22,210+i,t,1.1,305)
    ride(s,u,(0.,-1.53,1.08,3.2,-.31,1.43,.0,40.,.003,.004,-7.),
           (.24,-1.14,.45,4.42,.91,1.69,-.4,41.,.001,.002,-3.),
           (.65,-.85,.31,4.74,1.21,1.72,-.42,41.,.001,.002,.0),
           (1.,-.21,1.09,3.06,-.17,.88,.0,36.,.003,.003,.0))
    return s
def twin(s,t):
    a=t-9.221
    if t<15.075:
        vow.approach(s,t);s.metro=.97;s.crown=.13;s.fold=.18
        s.horizon=(.126,.09,.136);s.moon=.22;s.dof=.004
    else:
        high=t>=167.279
        vow.rescue(s,t,high)
        a=6.+(t-(167.279 if high else 15.075))
        s.metro=.98;s.crown=.67*S(7.,16.,a);s.fold=.24+.58*S(10.,16.,a)
        s.pulse=S(8.36,8.67,a)*(1.-S(8.62,10.23,a))
        s.horizon=mix(V(.153,.094,.142),V(.01,.03,.083),S(6.,10.,a))
        s.moon*=.36;s.dof*=.49;s.galaxy=.27
        if 8.03<=a<=12.43:
            s.splash=(V(.72,.006,.09),.88,S(8.45,11.71,a),.81*S(8.57,9.18,a)*(1.-S(10.01,11.97,a)))
        if high:
            # Let the true height of the barrier cut across the frame.
            s.roll-=13.*sin((a-6.)*pi/11.708)
    for g in s.groups[0]:
        if len(g)!=1:continue
        leaf=g[0];p=leaf[:3].astype(float);i=int(leaf[7]);d=2*i-1
        if a<6.:
            ribbon(s,p+V(d*3.41,1.72,-2.31),p+V(d*.74,-.63,-.49),p+V(d*.83,d*.41,-.36),p,i,.062,.65)
        else:
            ribbon(s,p+V(d*2.7,.37+sin(a*.42)*.63,-1.75),p+V(d*1.86,.96,-1.04),p+V(d*.55,.07,-.41),p,i,.056,.56)
    return s

