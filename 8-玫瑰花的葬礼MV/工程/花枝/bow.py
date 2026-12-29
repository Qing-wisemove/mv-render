"""The third refrain is a single camera move. The old present is finally let go."""
from wind import *
from track import ride,signed
from act1 import home,fireworks

def opening(s,t):
    home(s,t)
    # Keep the upper sky in shadow. Celestial fireworks start when the eye drops to the water.
    v=t-202.555
    s.night=.45;s.moon=.043*(1.-S(198.,202.43,t))
    s.horizon=(.011,.022,.055);s.sky=(.0004,.0018,.009);s.cold=.49
    s.key=(1.,.66,.35);s.dust=.22;s.power=.78;s.gilt=.24
    if 202.555<=t<219.965:
        s.fw=3;s.ft=v
    s.gilt=.18+.44*S(203.55,205.06,t)+.13*S(208.6,211.62,t)-.62*S(214.,218.15,t)
    s.power=.78+.09*S(205.,209.,t)-.036*cos(v*2.4)
    s.ex=.846-.39*S(215.84,219.95,t)
    s.dust=.23+.30*S(207.,212.33,t)
    # Camera starts above the left shoulder. It drifts through the waterline
    # reflection, turns toward the rain of sparks, then lifts to look down.
    ride(s,t,
       (196.549,-.78,2.66,1.75,.0,.37,.0,41.,.011,.004,-4.,2.93),
       (198.538,-.87,2.213,1.11,.0,.351,.0,39.,.009,.004,-5.,2.16),
       (200.26,-.33,1.89,1.24,.0,.294,.0,36.,.008,.004,-4.,1.93),
       (201.67,.53,1.68,1.79,.0,.32,.0,34.,.009,.004,-2.,2.35),
       (202.94,.91,1.27,2.78,.0,.51,.0,38.,.006,.003,1.,3.0),
       (204.27,.44,.749,4.65,.0,1.02,.0,39.,.002,.0016,2.,4.71),
       (206.2,-.57,.683,5.37,.0,1.03,.0,39.,.0015,.0014,1.,5.42),
       (207.97,-.9,.831,4.95,.0,.953,.0,38.,.0016,.0014,.5,4.91),
       (209.72,-.58,.77,3.643,.0,.774,.0,37.,.002,.002,-1.,3.421),
       (211.54,.193,1.056,2.62,.0,.657,.0,35.,.003,.0026,-2.8,2.42),
       (213.48,.71,1.57,1.95,.0,.61,.0,37.,.0045,.003,-1.,2.15),
       (215.32,1.52,2.066,1.71,.0,.37,.0,37.5,.008,.003,.5,2.82),
       (217.9,1.52,3.62,.488,.0,.129,.0,39.,.007,.004,5.,3.85),
       (219.965,.413,3.41,-.95,.0,.041,.0,40.,.008,.003,7.,3.48))
    growth=S(199.41,203.56,t)
    surrender=S(214.73,219.90,t)
    scale=1.-.81*surrender
    # One continuous receptacle. The red leaf opens from the heart of
    # the blue flower. A second, intersecting flower is never superposed.
    basin=(1.27+.16*growth)*scale
    hole=.117*(1.-S(199.12,202.54,t))+.003
    base=.021
    yaw=(t-196.55)*.263
    s.rose((.0,base,.0),0,basin,turn=yaw,key=57,n=415,openness=1.,hole=hole,bright=.91)
    petals=s.groups[0][-1]
    ids=(-petals[:,10]).astype(np.int32)
    ring=(ids&63).astype(float)/(((ids>>6)&63)-1.)
    # Fireworks release the red inner whorls one row at a time.
    delay=202.14+5.4*ring+5.1*ring**3+.25*petals[:,8]
    scarlet=S(delay,delay+.65,t)*(1.-S(.664,.724,ring))
    petals[:,7]=scarlet
    petals[:,9]*=1.+.11*scarlet
    petals[:,11]+=1.+S(202.,208.35,t)
    if t<202.79:
        u=S(196.549,202.56,t)
        a=.184*(1.-S(201.96,202.79,t))
        signed(s,(.041*cos(t),.821-.23*u,.035*sin(t)),1,a,(.13,.514+.91*u,-.82-.75*u),1.26)
        s.ring(.0,.0,t-200.27)
    for x,z,q,f in [(0.,0.,202.8,1.37),(.0,.0,204.59,1.22),(.0,.0,205.75,.75),(.0,.0,209.24,1.),(.0,.0,211.7,1.5),(.0,.0,216.25,1.45)]:
        if -.1<t-q<4.:s.ring(x,z,t-q,f)
    if 203.4<t<210.79:
        f=S(203.44,205.7,t)*(1.-S(207.06,210.61,t))
        for c,d in ((0,-1),(1,1)):
            s.stream([(d*1.61,.27,-.67),(d*2.31,1.77,-1.91),(d*.934,2.63,-2.7),(d*4.4,1.89,-3.21)],
                     c,n=386,wd=.137,key=146+c,size=.04,fade=f,metal=.86)
        s.guards=[[.0,.0,.0,1.472]]
    if t>214.61:
        q=S(214.61,219.965,t)
        # Rings of loose petals trail outside the receding rim. Their angles
        # are continuous with the crown. They do not shrink through one another.
        for c in (0,1):
            n=1210 if not c else 529;k=214+c
            (a,b,d,e,j,l,f,g,m,h),(xx,yy,zz,w)=seeds(n,k)
            ang=tau*a+yaw+.37*q*b
            if not c:
                radius=basin*1.035+.084+.76*b*q+.031*np.sin(ang*9.)
            else:
                radius=basin*1.033+.085+.28*b*q
            y=.079+.061*d+.054*np.cos(ang+t)
            x=radius*np.cos(ang);z=radius*np.sin(ang)
            fade=S(.0,.42,q-.2*f-.31*c)*(1.-S(.62,1.1,q-.31*d))
            s.petals(np.stack([x,y,z],1),c,.056*fade,k,spin=.58)
        s.guards=[[0.,0.,0.,basin*1.017]]
    return s
