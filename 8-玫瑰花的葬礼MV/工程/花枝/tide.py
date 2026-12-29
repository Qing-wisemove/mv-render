"""Act I. Ripples / a memory on the horizon / falling through the rose."""
from fault import *
def chase(s,t):
    act1.search(s,t)
    if t<32.637:
        u=(t-26.783)/5.854
        s.metro=1.;s.crown=.83-.6*u;s.fold=.83-.4*u;s.pulse=.27
        s.sun=V(.0,.26,-1);s.eclipse=.66;s.galaxy=.24
        s.roll=-9.*(1.-u);s.dof=.0027
        ribbon(s,(-5.1,3.65,-10.),(.36,.21,-5.),(-2.34,.18,-.13),(-.97+.72*u,.74-.26*u,.47),0,.173,.84)
        if t>=30.32:s.splash=(V(.76,.008,.33),.34,S(31.,32.98,t),S(31.,31.31,t))
    elif t<38.491:
        v=(t-32.637)/5.854
        s.metro=1.;s.fold=.41-.21*v;s.sun=V(-.03,.19,-1.);s.galaxy=.3;s.pulse=.61
        s.dof=.011;s.lens=.006
        x=V(.18-.23*v,.105+.342*S(.1,.91,v),.02)
        s.crystal=(x,.25,.24*S(.45,1.,v),.84*S(.19,.69,v))
        s.iriBend=.39;s.iriGain=.76
    elif t<44.345:
        u=(t-38.491)/5.854
        s.power=.94
        s.fold=.06;s.metro=.79;s.pulse=.77;s.galaxy=.30;s.dof=.006
        for g in s.groups[0]:
            p=g[0,:3];i=g[0,7];d=i*2.-1.
            ribbon(s,p+V(d*2.41,.82,-.94),p+V(d*.81,.71,-1.2),p+V(d*.88,-.24,.28),p,i,.076,.82)
    else:
        u=(t-44.345)/4.835
        s.metro=.89;s.fold=.23+.58*u;s.crown=.71*u;s.eclipse=.88;s.galaxy=.39;s.dof=.004
        s.sun=V(-.07,.32,-1)
        s.roll=2.6+5*u-39*u*u
    return s
def basin(s,t):
    returning.assemble(s,t)
    u=(t-49.18)/5.82
    s.metro=.94;s.crown=.55;s.fold=.43;s.pulse=.36+.63*S(.61,.93,u)
    s.sun=V(.0,.22,-1.);s.galaxy=.41;s.dof=.0023;s.lens=.002
    s.eclipse=.48;s.gilt=.49;s.power=1.09
    s.splash=(V(.0,.0,.0),1.44+.12*u,.07+.92*S(.0,.88,u),.89*(1.-S(.6,.92,u)))
    s.eye[1]+=1.54*S(.47,.95,u)
    s.eye[2]+=1.07*S(.47,.95,u)
    s.roll-=11.*S(.49,.96,u)
    s.iriGain=1.04
    # Water jets rise on the strong beats and a complete rose appears between them.
    for j in range(2):
        v=np.linspace(.0,1.,127)
        a=1.38*pi*v+u*5.+pi*j
        r=1.67-.87*u+.34*(1.-v)
        tr=np.stack([np.cos(a)*r,.16+(.11+.47*u)*v+.06*np.cos(a),np.sin(a)*r],1)
        s.trails.append((tr,j,.112,.87*(1.-S(.46,.97,u))))
    return s
def vortex(s,t):
    # Flight in the axis of a spinning corolla. The centre is clear.
    u=(t-73.615)/5.854
    stage(s,t,0.,1.,.87)
    s.city=0.;s.water=0.;s.moon=0.;s.sun=V(.05,.176,-1.)
    s.horizon=(.009,.013,.044);s.dust=.19
    fly=1.87*u+6.7*S(.08,.96,u)
    wag=sin(u*pi)
    e=V(.095*cos(6.*u),2.6+.083*sin(6.*u),5.32-fly)
    a=V(.0,2.6,-6.73)
    s.look(e,a,48.-8.*wag,.0012,.0013,6.-53.*S(.0,1.,u))
    s.focus=3.37-1.93*u;s.gilt=.64
    for j in range(4):
        z=2.1-2.05*j
        if z>e[2]+1.56:continue
        center=V(.0,2.60,z)
        col=j%2
        s.rose(center,col,2.06-.136*j,(.0,.0,1.),turn=u*.97+j,openness=.89,n=104,hole=.54)
    c=e+V(-.09+.13*sin(u*6.4),-.08+.125*cos(4.*u),-2.32+.92*u)
    signed(s,c,1,.158,(-.22,.25,-.18+2.92*u))
    for j in [0,1]:
        d=np.linspace(.0,1.,145);ang=9.*d+u*1.42+j*pi
        p=e+np.stack([np.sin(ang)*(.74-.45*d),np.cos(ang)*(.74-.45*d),-1.-d*8.],1)
        s.trails.append((p,j,.052,.79))
    s.power=.98
    return s
def drift(s,t):
    if t<49.18:return chase(s,t)
    if t<55.:return basin(s,t)
    if t<62.19:
        act1.refrain(s,t)
        if t>=58.98:
            v=(t-58.98)/3.21
            p=V(.08*sin(t*2.1),.27-v*1.62,.06)
            ribbon(s,(2.,1.,-.7),(-.48,.0,.1),(.31,p[1]+.41,.0),p,1,.06,.87)
            s.flash*=.25
        else:
            s.metro=.77;s.fold=.4;s.crown=.28;s.dof=.013
    elif t<73.615:
        returning.promise(s,t)
        u=(t-62.19)/11.425
        s.metro=.94;s.fold=.07+.13*sin(pi*u);s.crown=.11;s.galaxy=.51;s.pulse=.83
        s.city=.17;s.sun=V(.09,.24,-1.);s.moon=.0;s.dof=.002
        s.flash*=.12
        for i,d in enumerate((-1,1)):
            p=s.groups[0][i][0,:3]
            ribbon(s,(d*4.,5.,-8.),(d*3.7,.21,-2.),(d*1.86,2.12+.53*sin(t*.91+d),-.52),p,i,.116,.94)
    elif t<79.469:return vortex(s,t)
    else:
        act1.refrain(s,t)
        if not s.below:
            s.metro=.88;s.crown=.22;s.fold=.12;s.dof*=.62;s.galaxy=.61
        if s.drop is not None:
            pos,r,ar=s.drop
            s.drop=None
            s.crystal=(V(*pos),r,.0,.926)
            s.iriBend=.67
            s.iriGain=.83
        if t>91.177:
            u=(t-91.177)/5.854
            s.fold=.13+.37*u;s.crown=.19+.68*u
            s.crystal=(V(*pos),r,.92*S(.72,1.,u),.92)
            s.fade=1.
            s.roll-=12.*S(.55,.97,u)
    return s

