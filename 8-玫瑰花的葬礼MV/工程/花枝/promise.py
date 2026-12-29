"""A handover filmed from opposite ends of one footbridge.
The meeting place is the yellow lamp at z=-8.05. No time reset in each take.
"""
from wind import *
from track import ride,signed
from act1 import home,fireworks

LAMP=V(.49,.0,-8.05)
def scene(s,t,other=False):
    # Same blocking, direction of rain, bridge and distance in both takes.
    s.bridge=True;s.nightcity();s.water=0.
    s.moon=.035;s.gilt=.13;s.power=.91;s.ex=1.05
    s.citywarm=.67*(1.-S(109.72,112.77,t))
    s.rain=.25+.62*S(108.89,111.65,t)
    s.dust=.13
    hand=S(105.92,107.93,t)
    run=S(110.11,115.67,t)
    grow=S(106.17,109.23,t)
    lose=S(114.4,119.47,t)
    P=V(-.21+.70*run,.413+.51*hand-.65*lose,-3.55-4.49*run)
    rad=(.048+.46*grow)*(1.-.32*lose)
    # A balanced rosette, turning to face down the length of the bridge.
    th=-.27+1.37*S(106.57,111.12,t)-.94*S(113.,118.95,t)
    El=.21+.78*lose
    normal=V(sin(th)*cos(El),sin(El),cos(th)*cos(El))
    s.rose(P,1,rad,normal,turn=-.98+.126*(t-106.),openness=.24+.76*S(107.66,109.82,t),n=147,bright=1.09)
    s.guards=[[*P,rad*1.045+.025]]
    centre=V(-.91+.54*run,.62+.12*sin(2.*hand)+.105*sin(t*1.93)-lose*.39,-3.07-3.97*run)
    s.cluster(centre,0,.349-.054*run,.67,ang=1.25,n=704,key=72,speed=.46,size=.046)
    # One petal holds back until the bloom is finished.
    arc=S(105.821,109.84,t)
    size=S(106.01,106.69,t)*(1.-S(108.84,109.82,t))
    if size>.0:
        v=V(.644-.11*arc,.687+.413*sin(arc*pi),-3.24+.27*sin(arc*4.))
        signed(s,v,1,.134*size,(.29,.21+.71*arc,2.13*arc-.31),1.27)
    # Red waits under the third light. She bends down to shelter the blue
    # leaf. The camera in the first take cannot see what she is sheltering.
    n=964; k=741
    (a,b,c,d,e,f,g,h,j,l),(xx,yy,zz,w)=seeds(n,k)
    shelter=S(106.36,108.64,t)
    gone=S(109.15,111.52,t-.58*b)
    th=a*tau+t*(.14+.045*b)
    rad=.046+.39*np.sqrt(b)
    y=.81+.19*yy+.06*np.sin(2.*th+t)
    z=(.423-.075*b-.215*b**2)+.028*yy
    y=mix(y,z,shelter)
    spread=.36*np.cos(th)*gone
    P2=np.stack([rad*np.cos(th)+.048*xx+spread,mix(y,3.1+.32*e,gone),rad*np.sin(th)+.038*zz+.55*gone*np.sin(th)],axis=1)+LAMP
    if other:
        # Reveal what was just beyond the lamp.
        signed(s,LAMP+V(.02,.048+.008*sin(4.*t),-.074),0,.133,(-.08,1.376,.23*sin(t)),.88)
    fade=1.-S(110.44,111.38,t-.34*c)
    if t<111.77:
        s.petals(P2,1,.046*fade,k,spin=.39,bright=1.06,metal=.51)
    return P

def offer(s,t):
    p=scene(s,t)
    # Stay on the same side of the rail, pause on the rose, then pick up the lamp beyond it.
    ride(s,t,
      (105.812, .86,.24,1.23, -.24,.42,-3.43,32.,.012,.005,1.,4.74),
      (107.09, .72,.55,-.39, -.24,.64,-3.49,37.,.012,.007,2.6,3.23),
      (108.43,.337,.867,-1.463, -.146,.88,-3.581,37.,.012,.006,0.,2.05),
      (109.18,.738,1.041,-1.357, .342,.866,-3.986,37.5,.012,.006,-1.,2.245),
      (110.12,1.146,1.31,-.776,.081,.646,-4.681,37.,.014,.006,-1.4,3.16),
      (110.93,1.201,1.06,-.6,.076,.495,-5.523,34.,.013,.004,-.5,6.34),
      (111.81,1.13,.73,-1.04, .149,.417,-6.131,35.,.01,.004,.5,6.97),
      (113.08,1.126,.473,-2.96,.239,.669,-6.81,38.,.009,.004,1.5,3.81),
      (114.69,.854,.57,-5.05, .297,.72,-8.05,37.,.01,.005,1.8,3.20),
      (115.94, .49,.82,-5.84, .352,.81,-8.04,34.,.012,.004,0.,2.34),
      (117.03, .83,1.074,-6.37,.498,.624,-8.06,34.,.015,.005,-3.,1.81),
      (118.54,1.161,1.86,-7.31,.49,.337,-8.05,33.,.011,.004,-6.,1.765),
      (119.4, .852,2.32,-7.833,.49,.271,-8.05,32.,.01,.002,-9.,2.01))
    # A slight push on the last beat. Eye and centre never cross.
    return s

def reverse(s,t):
    # Return in her direction. Rain begins at the same point in the action.
    local=105.812+(t-167.279)*.615
    p=scene(s,local,True)
    ride(s,t,
      (167.279,-.75,.28,-13.31,.49,.49,-8.05,35.,.01,.005,1.,5.39),
      (169.187,-.29,.77,-11.95,.47,.7,-8.,35.,.014,.005,1.2,4.0),
      (171.04,1.03,.91,-10.73,.26,.53,-6.98,36.,.016,.006,-.6,5.6),
      (172.22,1.16,.637,-10.2,.29,.436,-7.41,34.,.017,.006,-.8,2.16),
      (173.68,1.02,.226,-9.47,.504,.218,-8.048,34.,.014,.004,-1.3,1.53),
      (174.93,.698,.128,-8.965,.51,.106,-8.092,34.,.016,.003,-1.,.892),
      (176.06,.368,.235,-8.812,.51,.06,-8.119,31.,.019,.003,.0,.74),
      (177.7,.246,.527,-8.61,.509,.082,-8.151,31.,.018,.003,1.,.70),
      (178.987,.391,.592,-8.372,.513,.07,-8.1,30.,.015,.002,4.,.57))
    s.fade=.52+.48*S(167.279,167.94,t)
    s.flash=.135*S(178.49,178.987,t)
    if t>176.16:
        k=S(176.16,177.76,t)
        s.drop=(LAMP+V(.002,.49-.369*k,-.103),.052*S(176.16,176.65,t),1.23-.32*k)
        s.dropglow=.93*k
    return s

def circle(s,t):
    # Match the diameter, lens angle and screen position of the fallen rose.
    s.nightcity();s.moon=.022;s.sky=(.002,.004,.011);s.horizon=(.018,.041,.074)
    s.gilt=.3;s.dust=.37
    u=(t-119.4)/6.901
    s.rain=.69*(1.-u)
    ride(s,t,
      (119.4,.54,2.891,.34,.0,.174,.0,32.,.012,.003,-9.),
      (120.66,.12,2.69,1.18,.0,.199,.0,36.,.012,.004,-6.),
      (122.,-1.34,1.22,2.51,.0,.196,.0,38.,.01,.004,-2.),
      (123.37,-2.77,1.244,1.769,.0,.20,.0,34.,.007,.003,2.),
      (124.84,-2.54,2.9,-1.89,.0,.197,.0,38.,.009,.004,5.),
      (126.301,-.335,5.19,-.475,.0,.162,.0,39.,.007,.003,7.))
    # Leave a generous socket. The current wraps around the rose, not through it.
    no=V(.05,1.,.18-.115*u)
    s.rose((.0,.106,0.),1,.507+.186*u,no,turn=t*.31,key=53,bright=1.19)
    n=2050;(a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,89)
    th=6.283*np.floor(6.*a)/6+u*2.15+4.12*b+.17*xx
    r=.802+2.07*b+.091*xx+.24*(1-u)
    y=.052+.193*d+.077*b*np.cos(4.*b+8*u)
    P=np.stack([r*np.cos(th),np.maximum(.054,y),r*np.sin(th)],1)
    s.petals(P,0,.049,89,spin=.42)
    s.guards=[[0.,.107,0.,.746]]
    s.ring(0.,0.,t-121.32);s.ring(0.,0.,t-122.4)
    return s
def part(s,t):
    u=(t-126.301)/5.854
    s.deep();s.sun=V(.17,.53,-1.)
    ride(s,u,(0.,.36,-2.93,.65,0.,-.025,0.,39.,.007,.004,-4.),
             (.44,.85,-1.928,1.91,.0,-.51,.0,38.,.009,.005,2.),
             (.76,.11,-1.78,2.68,.0,-.65,.0,40.,.009,.006,4.),
             (1.,-.52,-1.231,3.71,.0,-.322,.0,40.,.004,.003,6.))
    p=V(.08*cos(t),.047-1.23*u,.0)
    r=.71*(1.-S(.23,.898,u))
    if r>.002:
        s.rose(p,1,r,(.16,-.57,.72),turn=-2.6*u,bright=1.12,n=140)
        s.guards=[[*p,1.044*r]]
    n=938
    (a,b,c,d,e,f,g,h,j,k),(xx,yy,zz,w)=seeds(n,814)
    progress=S(.12,.93,u-.22*a)
    th=a*tau+progress*2.74
    width=.54+.86*progress+.135*xx
    P=np.stack((width*np.cos(th),p[1]+progress*(1.69+1.15*b)+.174*yy,width*np.sin(th)),1)
    s.petals(P,1,.053*S(.0,.31,progress)*(1.-S(.76,1.,u)),814,spin=.36)
    for c in (-1,1):
        s.stream([(c*2.,.31,-.31),(c*.93,.74,-.38),(c*.69,.0+.63*u,.24),(c*.45,-1.53,.52)],0,
                 wd=.118,n=546,speed=.13,key=64+c,size=.046,fade=1.-S(.46,.94,u))
    s.flash=.21*S(.88,1.,u)
    return s
