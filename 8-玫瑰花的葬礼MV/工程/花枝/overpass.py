"""The city overturns in the gap between the last two treads."""
from fault import *
import landing,promise,canopy,waltz,act2
def rails(s,t):
    if t<105.812:
        landing.stairs(s,t)
        k=S(97.031,105.812,t)
        s.metro=1.;s.crown=.34*k;s.galaxy=.48
        s.fold=.27+.17*k;s.pulse=.81
        for i in [0,1]:
            sign=2*i-1
            z=np.linspace(6.79,1.64,82)
            passed=S(97+i*.09,102.43,t)
            z=6.86+(z-6.86)*max(.05,passed)
            tr=np.stack([sign*(.481+.025*np.sin(6.*z+t*1.71)),.04-(z-1.5)*.469,z],1)
            s.trails.append((tr,i,.056,.79*(1.-S(100.,103.65,t))))
        return s
    promise.offer(s,t)
    s.metro=1.;s.city=.13;s.galaxy=.51;s.moon=.0
    s.crown=.34+.65*S(105.82,107.08,t)
    s.fold=.44+.54*S(105.89,107.43,t)
    s.dof*=.29;s.lens*=.41
    s.pulse=.58+.33*sin((t-105.65)*pi/1.463)
    s.sun=V(.01,.235,-1.);s.eclipse=.65
    if t<108.43:
        u=(t-105.812)/2.618
        # The optic axis stays over the centre of the handrail through the roll.
        ride(s,u,
          (.0,.19,.42,3.21,.0,.85,-6.,52.,.0015,.002,.0),
          (.27,.0,1.12,1.85,.0,2.89,-8.,69.,.001,.001,37.),
          (.63,-.24,1.38,.07,.0,1.85,-6.47,61.,.001,.001,161.),
          (1.,.337,.867,-1.463,-.146,.88,-3.581,37.,.0034,.002,180.))
    # The camera finishes its orbital move on the falling flower.
    elif t<119.4:
        s.roll+=180.+180.*S(109.52,114.98,t)
    run=S(110.11,115.67,t)
    if t<116.74:
        v=S(105.812,107.,t)*(1.-S(113.,116.74,t))
        p=V(-.21+.70*run,.413+.51*S(105.92,107.93,t),-3.55-4.49*run)
        w=S(107.,112.,t)
        ribbon(s,p+V(-.93,.38,3.27),p+V(.36,.84,2.59),p+V(-1.14,-.38,.56),p,0,.093,.92*v)
        ribbon(s,(.44,3.6,-9.08),(-1.45,1.94,-8.43),(1.08,.33,-7.98),(.49,.47+2.66*w,-8.05),1,.115,(1.-.78*w)*v)
    return s
def pelmet(s,t):
    canopy.reveal(s,t)
    s.metro=.91;s.galaxy=.56;s.city=.0
    s.crown=.88*(1.-S(127.,134.,t))
    s.fold=.88-.77*S(127.,134.,t)
    s.pulse=.59+.26*cos((t-120.)*2.14)
    s.dof*=.61;s.power*=.97
    if t<132.155:
        s.moon=.0;s.sun=V(.05,.36,-1.)
        s.roll+=12.9*sin(pi*S(119.4,131.9,t))
        a=S(120.06,124.24,t)*(1.-S(130.31,132.07,t))
        for i in range(3):
            phi=np.linspace(.0,4.39,139)+t*.447+i*2.094
            r=3.63+.51*np.sin(phi*3.-t*.41)
            c=np.stack([r*np.cos(phi),2.16+.64*np.sin(3.*phi+t*.334),r*np.sin(phi)],1)
            s.trails.append((c,1 if i!=1 else 2,.124,a*.69))
    else:
        s.flash*=.21
        s.crown=.1;s.pulse=.91;s.fold=.084
    return s
def dance(s,t):
    # The human outline lasts only for the almost-touch before the firework crosses it.
    u=(t-137.44)/(143.863-137.44)
    stage(s,t,.92,.0,.67)
    act1.fireworks(s,t,2)
    s.flash*=.16
    s.fold=.071+.33*u;s.pulse=.96;s.city=.04
    for i,d in enumerate((-1.,1.)):
        a=pi*i+.11+u*3.65
        p=V(-cos(a)*(.4+1.12*u),.94+.72*sin(a),.33+.46*sin(a))
        path0=(p+V(d*(1.74+2.4*u),2.79,-2.66),p+V(d*2.51,-1.18,-1.04),
              p+V(d*1.04,-d*cos(a)*1.27,.38),p)
        follow(s,path0,i,.135,.255,259+i,t,1.03,498)
    ride(s,u,(0.,.71,.88,3.42,.0,1.18,.0,36.,.002,.002,3.),
        (.41,.15,.21,4.68,.0,1.36,.0,43.,.002,.002,-7.),
        (1.,-.63,.48,4.03,.0,1.31,.0,43.,.002,.002,4.))
    return s
def lastorbit(s,t):
    u=(t-143.863)/5.854
    s.water=0.;s.galaxy=1.052;s.city=.0;s.dust=.21;s.moon=.0;s.eclipse=.0;s.horizon=(.003,.008,.019)
    s.key=(.43,.39,.52);s.ex=.82
    s.sun=V(-.048,.091,-1.)
    center=V(.0,2.,.0)
    ecliptic.nebula(s,center,2.41,1.49+u*2.32,1.49)
    s.trails=[(p,c,r*1.95,amp) for p,c,r,amp in s.trails]
    for i,(arc,col,r,amp) in enumerate(s.trails):
        pts=arc[::2]
        j=np.arange(len(pts))
        s.petals(pts,col,.051*(.27+.73*np.sin(j*pi/len(j))),262+i,
           rpy=(j*.14+.19*t,np.cos(j*.1+t*.42),j*.13+t*.41),bright=.87)
    for i,d in enumerate((-1.,1.)):
        a=2.*u+.28
        p=center+V(d*.31*cos(a),d*.268*sin(a),.16+.15*u*d)
        signed(s,p,i,.169,(.23,-.34,d*.38+u*1.6))
    ride(s,u,(0.,.03,2.31,3.5,.0,2.,0.,44.,.001,.001,-14.),
        (.42,-.46,2.1,6.66,.0,2.,.0,38.,.001,.001,1.),
        (.89,.43,2.02,3.58,.0,2.,.0,37.,.001,.002,9.),
        (1.,.18,2.16,1.48,.0,2.,.19,36.,.003,.003,9.))
    return s
def act(s,t):
    if t<119.4:return rails(s,t)
    if t<137.44:return pelmet(s,t)
    if t<143.863:return dance(s,t)
    if t<149.717:return lastorbit(s,t)
    act2.farewell(s,t)
    s.metro=.91;s.fold=.15;s.pulse=.39;s.galaxy=.57;s.dof*=.57
    if 155.571<=t<161.425:
        p,r,aspect=s.drop
        s.crystal=(p,r,.0,.89);s.drop=None
        s.iriBend=.57;s.iriGain=.86
    if t>=161.425:
        k=S(161.425,167.279,t)
        s.sun=V(.0,.246,-1.);s.eclipse=.77;s.crown=.45*k
        s.fold=.1+.66*k;s.fade=1.-.24*S(.92,1.,k)
        s.roll+=11.*k
    return s

