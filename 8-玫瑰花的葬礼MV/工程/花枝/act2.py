from wind import *
from act1 import home,air
from track import ride,signed
import landing,promise,waltz
def farewell(s,t):
    home(s,t)
    if t<149.717:
        v=(t-143.863)/5.854
        # She is now on the left. The blue half of the arc rises as hers falls.
        ride(s,v,(0.,.015,.97,3.85,0.,.591,0.,36.8,.003,.003,-.5),
             (.39,.711,1.61,3.452,0.,.641,.0,38.,.008,.004,-3.),
             (.72,1.08,2.811,2.39,-.23,.51,.0,36.,.01,.005,-1.),
             (1.,.29,3.31,.78,-.384,.23,.0,39.,.008,.005,1.))
        for c,d in [(0,1),(1,-1)]:
            n=1260;k=77+c
            (a,b,e,f,g,h,j,l,m,r),(xx,yy,zz,w)=seeds(n,k)
            phase=S(.026,.934,v-.17*e)
            angle=(b-.5)*2.43+d*.47*v+.071*xx
            radius=.988+.107*xx+.18*v
            X=d*radius*np.cos(angle);Z=d*radius*np.sin(angle)
            Y=(.93-.56*c)+.113*np.sin(angle)+.121*yy
            if c:
                Y=mix(Y,.042+.018*np.sin(w+t),phase)
                Z+=phase*.284*zz
            else:
                Y-=.36*phase
                X-=.25*phase
            s.petals(np.stack([X,Y,Z],1),c,.041,k,metal=.59)
        s.moon=.046;s.ring(-.74,.0,t-146.78)
    elif t<155.571:
        u=(t-149.717)/5.854
        s.look((.54-u*.14,.35+.12*sin(3*u),2.67-.91*u),(.0,.16,0.),34,.018,.007)
        s.rain=.7
        n=1120;(a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,32)
        th=b*tau+u*.72;rad=.13+1.21*a+.14*g
        P=np.stack((np.sin(th)*rad,.03+.011*np.sin(t+e*6.),np.cos(th)*rad),1)
        s.petals(P,1,.044*S(.0,.196,1.04-u-.81*f),32,rpy=(xx,.5*yy*.31+1.46,d*6.3+u*.77))
        s.cluster((-.46+.61*u,.47,-.6),0,.43,.87,n=610,speed=.36)
        signed(s,(.0,.052+.004*sin(t),.36),1,.13,(.08,1.36,.301*t))
        s.ring(0.,.04,t-150.28);s.ring(0.,.4,t-152.16);s.ring(.0,.0,t-153.67)
    elif t<161.425:
        u=(t-155.571)/5.854
        s.look((.21*sin(t*.56),.22+.42*u,1.41-.54*u),(.0,.24+.16*u,0.),33,.028,.004)
        s.hero((.0,.128+.11*u,.0),0,.26,(.19,1.31,.51*t),key=7)
        s.hero((.07,.596-.31*u,-.494),1,.095,(.04,.25,u*4.49),key=15)
        s.drop=((0.,.326+.12*u,.012),.121-.033*u,.89)
        s.dust=.39;s.rain=.18
    else:
        u=(t-161.425)/5.854
        s.look((.51*sin(t*.7),.27+.62*u,3.21+u*1.91),(.0,.62,0.),33,.007,.003)
        s.rain=.54;s.moon=.0
        s.cluster((-.41-.21*u,.68,-.31),0,.38,tail=.73,n=650,speed=.34)
        signed(s,(.0+.69*u,.68-u*.626,.015),0,.083,(.19,.11+1.24*S(.71,1.,u),u*5.44))
        s.ring(.62,0.,t-166.26,1.71)
        s.fade=1.-.53*S(.7,1.,u)
    return s

def story(s,t):
    if t<105.812:return landing.stairs(s,t)
    if t<119.4:return promise.offer(s,t)
    if t<126.301:return promise.circle(s,t)
    if t<132.155:return promise.part(s,t)
    if t<143.863:return waltz.dance(s,t)
    return farewell(s,t)
