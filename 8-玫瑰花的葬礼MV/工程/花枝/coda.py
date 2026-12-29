"""Act III: a city holds its breath. The gift becomes a place to land."""
from fault import *
import act3,bow
def geyser(s,t):
    if 182.81<t<184.841:
        t=182.81+2.031*float(path((t-182.81)/2.031,((0.,0.),(.29,.36),(.55,.535),(.74,.558),(1.,1.)))[0])
    returning.storm(s,t)
    v=t-178.987
    wake=S(5.22,8.73,v)
    recede=S(9.04,16.58,v)
    s.metro=1.;s.crown=.97*(1.-recede);s.fold=.45+.55*wake-.89*recede
    s.galaxy=.47;s.pulse=.14+.54*S(5.14,6.74,v)*(1.-S(8.46,13.41,v))
    s.ex=.93;s.city=.1;s.gilt=.27
    s.sun=V(.04,.27,-1.);s.eclipse=.84;s.moon=0.
    s.flash*=.19
    s.dof*=.4;s.lens*=.54
    # Hold the horizon fixed as the rain stops. A nearly horizontal arc clears the two keepsakes.
    if v<5.854:
        s.roll+=-7.3*(1.-S(.0,5.1,v))
        vanish=S(4.28,5.84,v)
        cage=V(-.51,.48-.11*vanish,.24)
        s.crystal=(cage,.56,vanish,.62*S(.51,2.41,v)*(1.-S(5.01,5.84,v)))
        s.iriBend=.34
    elif v<10.663:
        a=(v-5.854)/4.809
        u=S(.0,.88,a)
        s.splash=(V(.0,.0,-.08),1.94+.44*u,.03+.96*u,S(.0,.19,a)*(1.-S(.59,.95,a)))
        s.iriGain=.78
        s.eye[2]+=.72*sin(pi*a)
        s.roll+=-8.17*sin(pi*a)
        s.fov+=9.73*sin(pi*a)
    if 5.5<v<15.8:
        e=S(5.6,7.47,v)*(1.-S(10.3,15.69,v))
        for j in range(4):
            a=j*pi*.5+v*.44
            l=np.linspace(.0,1.,124)
            th=a+4.6*l
            r=(2.45-1.5*l+.56*sin(a))* (.93+.29*np.sin(2.84*l))
            p=np.stack([np.cos(th)*r, .017+(.2+4.7*wake)*l**1.91, np.sin(th)*r],1)
            s.trails.append((p,j%2,.134,e*.79))
    return s
def reverie(s,t):
    bow.opening(s,t)
    s.metro=.98;s.fold=.106+.23*S(199.,204.,t)-.22*S(206.,214.,t)
    s.crown=.17*S(200.,205.,t)*(1.-S(206.,214.,t))
    s.galaxy=.29;s.pulse=.55+.44*sin(pi*(t-195.)/2.927)
    s.sun=V(.02,.29,-1.);s.eclipse=.28
    # When the second flower opens the banks peel away to reveal the sky.
    u=S(200.84,205.81,t)*(1.-S(207.,212.5,t))
    s.eye[1]+=.49*u;s.eye[2]+=1.57*u
    s.at[1]+=.63*u;s.focus+=1.56*u;s.fov+=5.4*u
    s.dof*=.67
    s.roll+=3.3*sin(t*.74)*u
    if 197.78<t<214.16:
        q=S(197.8,201.36,t)*(1.-S(211.48,214.13,t))
        for side in range(2):
            a=np.linspace(.0,1.,153);ang=a*6.43+t*.51+pi*side
            r=1.49+.33*a+2.21*u*(1.-a)
            p=np.stack([np.cos(ang)*r,.06+(.15+.69*u)*(1.-a)+u*.63*np.sin(ang+.1*t)**2,np.sin(ang)*r],1)
            s.trails.append((p,side,.081,.61*q))
    if t>215.16:
        # The dark ring passes across the red heart. What was an enclosed drop at
        # the beginning now breaks open outwards to send the two leaves home.
        p=S(215.16,219.913,t)
        s.crystal=(V(.0,.084+.14*p,.0),.71-.38*p,.97*S(216.14,219.67,t),.59*sin(p*pi))
        s.iriBend=.36
    return s
def surface(s,t):
    act3.reply(s,t)
    if s.below:
        u=S(219.965,225.819,t)
        if t<225.819:
            for j in range(2):
                a=np.linspace(.0,1.,113)
                th=a*6.11+j*pi+t*.58
                r=.84-.37*a
                p=np.stack([r*np.cos(th),-.06-(1.+u*2.89)*a,r*np.sin(th)],1)
                s.trails.append((p,j,.073,.66*(1.-S(.72,1.,u))))
        elif t<237.527:
            s.flash*=.43
            u=(t-231.673)/5.854
            target=V(.21-.31*u,-.61+.31*u,.04)
            ribbon(s,(-.86,-2.63,.0),(1.,-1.36,-.14),(-.16,-.84,.0),target,0,.059,.64)
    else:
        s.metro=.83;s.fold=.11*(1.-S(230.,245.,t))
        s.pulse=.25+.47*S(237.526,249.235,t);s.galaxy=.18
        if 225.819<=t<231.673:
            p,r,ar=s.drop
            s.crystal=(p,r,.0,.97);s.drop=None
            s.sun=V(.15,.17,-1.);s.eclipse=.76;s.dof*=.83
        if t>=237.527:s.dof*=.81
    return s
def unroll(s,t):
    returning.field(s,t)
    u=(t-249.235)/9.765
    s.metro=.87;s.city=.0;s.pulse=.36+.64*S(.26,.65,u);s.sun=V(-.039,.19,-1.)
    s.galaxy=.13;s.fold=.0
    # A fast crane follows the successive rings out of the basin. Each tower
    # inherits the opposite colour, just as in the exchange in the prologue.
    ride(s,u,(0.,.063,.28,1.41,0.,.064,0.,33.,.014,.004,-1.),
        (.31,.41,1.47,2.63,.0,.09,.0,34.,.008,.0022,1.),
        (.51,1.13,2.84,7.71,.0,.81,-1.68,42.,.002,.001,5.),
        (.67,.67,6.15,11.46,.0,5.12,-6.75,55.,.001,.001,1.7),
        (.83,-.39,11.22,16.73,.0,10.61,-9.67,64.,.0007,.001,-.1),
        (1.,-.41,13.63,18.73,.0,12.11,-9.78,60.,.0007,.001,-.1))
    for i,side in enumerate((-1,1)):
        for j,(x,y,z,sz,onset) in enumerate(((9.68,24.12,-21.,5.89,.578),(9.12,7.99,-3.2,2.35,.452),
                    (9.46,6.96,-12.3,2.11,.51),(8.41,10.86,-32.01,3.15,.55),(9.83,13.23,-45.23,4.23,.608),
                    (7.17,3.64,1.02,1.12,.414),(19.12,19.94,-19.24,3.11,.598))):
            f=S(onset,onset+.193,u-.012*i)
            if f<.004:continue
            p=V(side*x,y+.54*f,z)
            s.rose(p,i,sz*f,(-side*(.41+.36*cos(j*5)),.39+.39*sin(4.73*j),1.),turn=side*(.158*t+j),n=138 if j==0 else 42,
                  bright=1.08,openness=f)
            leaf=s.groups[0][-1]
            jx=(-leaf[:,10]).astype('i4')
            leaf[:,7]=mix(1.-i,i,S(.16,.62,(jx&63)/(((jx>>6)&63)-1.)))
            if j in (1,2,3,5):
                ribbon(s,(side*3.9,.0,z+.7),(side*6.08,.36,z-1.03),(side*5.09,y*.71,z+.2),p,i,.29,1.24*f)
            if j==0:
                # A pair of starry arcs sprout from the lamp towers.
                a=np.linspace(.0,1.,111)
                d=(1.64-a)*a
                arc=p+np.stack([side*sz*np.sin(5.72*a),-.52*sz*np.cos(5.72*a)-10.*(1.-a),2.13*d],1)
                s.trails.append((arc,2,.37,f))
        for j in range(6):
            k=S(.34+j*.033,.5+j*.033,u)
            if k<.005:continue
            o=V(side*(3.1+.73*sin(3.*j)),.017,2.81-j*3.71)
            s.rose(o,1-i,1.07*k,(side*-.31,.83,.33),turn=j+.066*t,n=35,bright=1.27,openness=k)
        if u>.32:
            d=np.linspace(0.,1.,116)*S(.32,.89,u)
            x=side*(.1+9.51*d+1.8*np.sin(d*2.9*pi))
            c=np.stack([x,.08+23.7*d**3.2,-21.*d],1)
            s.trails.append((c,i,.12,.97*S(.32,.55,u)))
    s.cold=.31
    s.gilt+=.24*u
    s.dust=.24+.29*u
    return s
def final(s,t):
    if t<196.549:return geyser(s,t)
    if t<219.965:return reverie(s,t)
    if t<249.235:return surface(s,t)
    return unroll(s,t)

