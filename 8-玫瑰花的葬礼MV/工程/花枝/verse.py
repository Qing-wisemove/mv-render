"""23.9 - 49.3 s. The house by the lake, the night blue leaves it and the night it comes back.
Times are bars of the recording: a bar is 2.927 s and the first one starts at .44 s."""
from wind import *
from math import exp
import track
def ride(s,t,*k):track.ride(s,t,*[tuple(q)+((float(np.linalg.norm(np.subtract(q[4:7],q[1:4]))),) if len(q)<12 else ()) for q in k])
from residue import night
from flora import unit
import flora,hands,prelude,violin,bed,house
LAND=37.758                          # the dewdrop meets the water
CORE=V(-.50,0.,.11)
NECK=((.42,0.,-.30),(.27,.55,-.26),(.00,1.10,-.17),(-.22,1.30,-.08))
def spline(P,w):
    P=np.array(P,float);x=np.clip(np.atleast_1d(w),0,1)*(len(P)-1);i=np.minimum(x.astype(int),len(P)-2);f=(x-i)[:,None]
    a,b=P[np.maximum(i-1,0)],P[i];c,d=P[i+1],P[np.minimum(i+2,len(P)-1)];return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def flock(s,path,head,span,n,key,size=.034,wide=.30,bright=1.1,fade=1.):
    (a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,key);w=head-span*a**1.15;ok=(w>0)&(w<1)
    P=spline(path,w);r=wide*(.25+.9*c)*(1+.6*a);th=tau*b+9.*w+.7*s.t
    P=P+np.stack([r*np.cos(th)+.10*X,.7*r*np.sin(th)+.08*Y,r*np.sin(th+1.)+.12*Z],1);P[:,1]=np.maximum(P[:,1],.06)
    s.petals(P,0,size*(.55+.9*d)*ok*S(0,.05,w)*S(1.,.90,w)*fade,key,spin=1.5,bright=bright,metal=.25,close=True)
    v=np.linspace(max(0,head-span*.75),min(1,head),140)
    if len(v) and head>0 and v[-1]-v[0]>.01:
        for q in range(2):
            l=spline(path,v);l[:,1]+=.12*np.sin(v*31+q*3+s.t);l[:,0]+=.12*np.cos(v*31+q*3+s.t);s.trails.append((l,0,.030,.42*bright*fade))
def base(t,cold):
    s=night(Shot(t));s.water=1.;s.velvet=.55;s.dust=.45;s.gilt=.10;s.sun=V(-.02,.36,-1.);s.galaxy=1.
    s.chill=cold;s.moonI=1.;s.house=0.;s.core=tuple(CORE);s.city=.55;s.eclipse=.42;s.fog=[];s.silk=[]
    s.key=tuple(mix((1.,.72,.46),(.62,.82,1.),cold));s.light=tuple(mix(V(-.30,.80,.42),V(.30,.88,.30),cold))
    s.horizon=tuple(mix((.035,.018,.018),(.008,.026,.042),cold));s.sky=tuple(mix((.010,.006,.012),(.002,.008,.015),cold));s.power=1.
    return s
def reached(s):
    P=bed.plants();d=np.linalg.norm((P[:,:3]-np.asarray(s.core))*[1,.9,.8],axis=1);return S(0.,2.4,s.house-d-.8)
CANE=(V(.42,-.02,-.30),V(-.49,1.12,.08),V(-1.,0.,.25))                 # root, empty calyx, side of the hook: the branch of the whole film (cane.py)
def last(s,sw=0.,drop=0.,turn=0.,alive=1.,at=None):
    """The one petal which is still red, hanging under the calyx."""
    H=CANE[1] if at is None else at;n=unit(V(.62+sw+turn,.16,.77))[0];g=flora.lay(s,(H+V(-.013+.3*sw,-.150,.075))[None],n[None],V(.05+sw,-1.,.16)[None],1.,np.full(1,.118),1304,.95*alive);g[0,3]=.118;g[0,10]=flora.code_(.66);g[0,11]=2.6;return g
def branch(s,t,alive=1.,drop=None):
    """A hundred weeks later: dry, its head hanging, one petal still red."""
    import cane
    cane.draw(s,*CANE,bright=.78);last(s,.05*sin(1.1*t),alive=alive)
def wave(s,r,k):
    if k<=.01 or r<.05:return
    CORE=s.core
    a=np.linspace(0,tau,200)
    for j,(q,w) in enumerate(((1.,.040),(.90,.022),(.78,.014))):
        x=CORE[0]+r*q*np.cos(a);z=CORE[2]+r*q*np.sin(a);x=np.clip(x,-3.9,3.9);s.trails.append((np.stack([x,.022+0*a,z],1),2,w,k*(1.3-.35*j)))
def adrift(s,t,k=1.):
    """What a hundred weeks have left on the water: dry petals turning slowly in rings, and the halo lying among them."""
    n=1500;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,1220);r=.55+8.5*a**.8;r=np.where(a<.45,.62+1.9*np.round(a*7)/3.15+.10*X,r);th=tau*b+.05*t/(.4+.25*r)
    P=np.stack([-.45+r*np.cos(th),.020+.008*c,.14+r*np.sin(th)],1);P=P[:,:];ok=np.abs(P[:,0])<3.85
    s.petals(P,6,(.030+.042*d)*ok*k,1220,rpy=(tau*e+.1*t,1.45+.10*Y,tau*f),bright=.62,spread=.1,metal=.15,close=True)
    q=np.linspace(0,tau,240)
    for m,(co,w,l) in enumerate(((0,.030,.95),(2,.030,.95))):
        v=q[:121]+(pi/2 if m==0 else -pi/2)
        for rr,z in ((1.30,1.),(1.345,.45),(1.24,.28)):s.trails.append((np.stack([-.45+rr*np.cos(v)*(1+.010*np.sin(9*v+t)),.012+0*v,.14+rr*np.sin(v)*(1+.010*np.cos(7*v-t))],1),co,w*z,l*z*k))
PAST=V(-.4,.3,14.2)
def front(t):
    x=t-LAND
    if x<=0:return 0.
    r=2.6*x+6.4*max(0.,x-.55)**1.7
    if t>43.20:r=min(r,30.)*max(0.,1-(t-43.20)/1.55)**1.45
    return min(r,30.)
# ---------------------------------------------------------------- 23.9 - 26.8   the title: one rose laid on black water, and nothing else
def leaving(t):
    """The fallen rose seen from above, lying in the reflection of the ring. The right half stays empty for the title."""
    s=base(t,1.);u=float(np.clip((t-23.875)/2.908,0,1));k=1.-(1.-u)**2;C=V(-1.22,0.,.10)
    s.city=0.;s.galaxy=.10;s.dust=0.;s.gilt=0.;del s.house;s.eclipse=.95;s.key=(1.,.86,.80);s.light=V(-.86,.42,-.30)
    s.horizon=(.003,.006,.014);s.sky=(.001,.003,.008)
    h=mix(4.15,4.75,k);e=V(-.02,h,.62);s.look(e,V(-.02,0.,.10),44,.001,.001,-5.+4.*k)
    s.sun=V((C[0]-e[0])/h,1.,(C[2]-e[2])/h)             # so that the ring lies on the water around the flower
    bob=.012*sin(1.5*t);head=C+V(-.10,.17+bob,-.06)
    s.rose(head,1,.50,unit(V(.16,.93,.36))[0],turn=.03*(t-23.9),key=81,n=340,openness=1.,bright=1.0)
    pts=(head+V(.05,-.12,.05),C+V(.30,.030,.33),C+V(.62,.022,.34),C+V(1.02,.018,.74));flora.stalk(s,pts,.017,1.,74,610,4,.75)
    for q,g in ((.42,1),(.63,-1)):
        a=(1-q)**3*pts[0]+3*(1-q)**2*q*pts[1]+3*(1-q)*q*q*pts[2]+q**3*pts[3];flora.leaflet(s,a+V(0,.012,0),V(.62,.05,-.72*g+.25),V(0,1.,.1),.25,640+g,1.,5,bright=.30)
    # a few fallen petals: most lie close together below the flower, two have drifted off
    F=np.array([(-.46,.52),(-.27,.66),(-.60,.72),(.02,.80),(-.16,.93),(.30,.70),(-.74,.10),(.62,-.42),(.86,-.78)]);n=len(F)
    (a,b,c,d,e_,f,g,h_,i,j),(X,Y,Z,W)=seeds(n,1231);w=1.+.030*(t-23.9)
    P=np.stack([C[0]+F[:,0]*w,.020+.006*c,C[2]+F[:,1]*w],1)
    s.petals(P,1,np.array([.115,.085,.070,.105,.060,.075,.090,.100,.060]),1231,rpy=(tau*f+.05*t,1.44+.10*Y,tau*g),bright=.66,spread=.05,metal=.12,close=True)
    for q in (22.4,23.875,25.34):s.ring(C[0],C[2],t-q,.38)
    return s
# ---------------------------------------------------------------- 26.8 - 38.5
BACK=((34.,3.4,-20.),(22.,3.0,-4.),(13.,2.5,4.5),(6.4,2.15,6.4),(3.0,2.05,6.9),(-.6,1.75,9.6),(-2.55,1.55,14.5),(-2.75,1.5,17.6))
def handz(t):
    """The hand runs the length of the nave along the wall, slow to start, fast, and stops when the light dies."""
    u=float(np.clip((t-29.75)/2.45,0,1));return 17.2-13.9*(u*u*(3-2*u))
def lit(s,t,k):
    """The memory wakes inside the petal: light climbs its veins."""
    v=np.linspace(0,1,60);sw=.05*sin(1.1*t);C=V(-.503+.3*sw,.868,.165);n=unit(V(.62+sw,.16,.77))[0];up=unit(V(-.05-sw,1.,-.16))[0];sd=np.cross(up,n)
    for i in range(9):
        a=(i-4)*.21;w=.062*np.sin(a*1.25)*np.sin(pi*np.clip(v*.86+.05,0,1))**.7;y=.098-.205*v;q=C+w[:,None]*sd+y[:,None]*up+(.006+.004*np.sin(6*v+i))[:,None]*n
        m=max(2,int(60*float(S(.05*abs(i-4),.55+.05*abs(i-4),k))));s.trails.append((q[::-1][:m],1,.0012,(.75+.3*sin(2.1*t+i))*k))
def back(t):
    s=base(t,1.);s.dust=.75;cam=_cam2(t);s.look(cam[0],cam[1],cam[2])
    P=bed.plants();z=house.Z0-P[:,2]
    tt=np.linspace(29.75,32.2,99);zz=np.array([handz(x) for x in tt]);ti=np.interp(-(P[:,2]+5.0),-zz,tt,left=29.72,right=32.05)+np.where(P[:,0]>0,.10,0.)+.07*np.sin(P[:,1]*9.);beyond=P[:,2]<-1.;ti=np.where(beyond,31.42+.045*(-1.-P[:,2]),ti)
    x=t-ti;glow=np.where(x<0,np.exp(-(x/.09)**2),np.exp(-np.maximum(0,x-.35)/.95))*float(S(32.24,32.02,t))*float(S(29.5,29.8,t))*(P[:,2]<18.6)
    if t>LAND:s.house=0.
    bed.grow(s,0.,glow)
    if t<30.6:
        n=300;(a,b,c,d,e_,f_,g,h,i,j),(X,Y,Z,W)=seeds(n,1202);head=.10+.98*float(S(26.3,30.4,t));w=head-.26*a**1.15;ok=(w>0)&(w<1);Q=spline(BACK,w);r=.42*(.25+.9*c);th=tau*b+9*w+.7*t;Q=Q+np.stack([.5*r*np.cos(th),r*np.sin(th),r*np.sin(th+1.)],1)
        s.petals(Q,0,(.026+.034*d)*ok*S(0,.05,w)*S(1.,.90,w)*S(.9,1.7,np.linalg.norm(Q-_cam2(t)[0],axis=1))*(1-.8*float(S(29.7,30.5,t))),1202,spin=1.4,bright=.85,metal=.25,close=True)
    k=float(S(29.35,29.95,t)*S(32.95,32.3,t))
    if k>0:
        zh=handz(t);sp=float(S(30.2,31.,t)*S(32.2,31.6,t));O=V(-2.72+.10*sin(1.9*t),1.55+.16*sin(2.3*t),zh);F=unit(V(-.50+.16*sp,.12*sin(2.1*t),-.86))[0];B=unit(V(.86,.34,-.28))[0];B=unit(B-F*(B@F))[0]
        q=.10*np.sin(2.3*t+np.arange(4)*.8);hands.hand(s,O,np.cross(F,B),F,B,1.30,[(.20+q[i],.32+.6*q[i],.22) for i in range(4)],[(-.060,-.070,-.030),(-.075,-.010,-.060),(-.075,.050,-.080)],key=2300,k=k,bright=1.55,t=t,wind=V(.25,.12,1.6))
    branch(s,t);adrift(s,t,float(S(31.9,32.6,t)))
    fallt=max(0.,t-36.93);g0=2*.715/(LAND-36.93)**2;wob=.004*sin(9*t)*S(35.6,36.8,t);dy=.5*g0*fallt**2;dp=V(-.500+wob,.738-dy,.186)
    glow=float(S(34.6,37.5,t))
    if glow>0:lit(s,t,glow)
    kh=float(S(33.9,35.2,t)*S(37.7,37.2,t))
    if kh>0:
        rise=S(33.9,36.3,t);O=V(-1.10+.14*rise,.26+.16*rise-.07*S(36.9,37.4,t),.10);F=unit(V(.93,.34-.18*S(36.9,37.5,t),.05))[0];B=unit(V(.30,-.93,.10))[0];B=unit(B-F*(B@F))[0]
        cl=.10*S(36.95,37.25,t);hands.hand(s,O,np.cross(F,B),F,B,.78,[(.16+cl+.03*sin(1.7*t+i),.34+cl,.22) for i in range(4)],[(-.070,-.070,-.040),(-.080,.000,-.085),(-.060,.060,-.105)],key=2400,k=kh,bright=1.5,t=t,wind=V(-.9,-.1,.2))
    e,at,fov,dof,roll,foc=_cam2(t);s.look(e,at,fov,dof,.002 if t>34.4 else .001,roll);s.focus=foc
    return s
def _cam2(t):
    if t<29.710:                       # back across the lake and in through the missing pane
        k=((26.783,25.,3.6,-6.5,2.,3.0,6.0,56.,.001,.001,-4.,20.),(27.55,16.,3.1,1.8,1.,2.6,6.5,56.,.001,.001,-3.,14.),(28.25,8.6,2.45,5.2,-2.,2.2,6.9,60.,.001,.001,0.,9.),(28.75,4.7,2.12,6.28,-4.,2.0,8.2,66.,.001,.001,3.,7.),(29.15,1.9,1.95,8.0,-4.4,1.75,13.2,66.,.001,.001,2.,7.),(29.71,.2,1.65,13.4,-3.3,1.5,18.4,60.,.001,.001,0.,6.))
    elif t<32.640:                     # race the red light down the nave
        z=handz(t);d=2.55+.5*sin(pi*float(np.clip((t-29.75)/2.4,0,1)));y=1.42+.18*sin(1.7*t);x=-.70-.25*float(S(30.,31.,t));e=V(x,y,z+d);l=mix(V(-2.35,1.5,z-.6),V(-1.10,1.62,z-6.),S(30.1,30.9,t));l=mix(l,V(-.55,1.05,.1),S(31.8,32.6,t));return e,l,mix(56.,68.,S(30.2,31.,t)*S(32.3,31.7,t)),.001,3.5*sin(2.1*(t-30.)),3.4
    elif t<35.560:                     # straight down from the ridge, turning, to the one petal
        k=((32.640,-.35,6.9,.42,-.45,.9,.20,52.,.001,.001,96.,6.),(33.25,-.40,6.6,.45,-.47,.9,.18,52.,.001,.001,80.,5.7),(34.1,-.30,3.9,.85,-.49,.85,.16,46.,.002,.002,34.,3.1),(34.8,-.22,1.55,1.12,-.50,.80,.16,38.,.003,.002,8.,1.25),(35.56,-.30,.86,.86,-.50,.775,.17,31.,.005,.002,0.,.70))
    else:                              # into the red
        u=float(np.clip((t-35.56)/2.198,0,1));u=.35*u+.65*u*u;e=(1-u)**2*V(-.34,.88,.92)+2*u*(1-u)*V(-.40,.86,.62)+u*u*V(-.470,.835,.318);l=mix(V(-.50,.835,.165),V(-.497,.812,.160),u);return e,l,mix(38.,42.,u),mix(.004,.002,u),0.,float(np.linalg.norm(e-V(-.5,.84,.17)))
    q=track.path(t,k);return q[:3],q[3:6],float(q[6]),float(q[7]),float(q[9]),float(q[10])
CUTS=[23.875,26.783,29.710,32.640,35.560,LAND,41.418,42.800,44.345,49.28]
# ---------------------------------------------------------------- 37.8 - 44.3
def tp(t):return 1.898+2*(t-LAND) if t<38.490 else 3.361+(t-38.490)
def adrift(s,t,k=1.):
    """What a hundred weeks have left on the water: dry petals turning slowly in rings, and the halo lying among them."""
    n=1500;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,1220);r=.55+8.5*a**.8;r=np.where(a<.45,.62+1.9*np.round(a*7)/3.15+.10*X,r);th=tau*b+.05*t/(.4+.25*r)
    P=np.stack([-.45+r*np.cos(th),.020+.008*c,.14+r*np.sin(th)],1);P=P[:,:];ok=np.abs(P[:,0])<3.85
    ok=ok*(g<.24);dst=s.petals(P,np.where(h<.85,6.,1.),(.034+.046*d)*ok*k,1220,rpy=(tau*e+.1*t,1.50+.06*Y,tau*f),bright=np.where(h<.85,.52,.34),spread=.1,metal=.15,close=True);dst[:,10]*=.40          # few and flat: dry petals, not pebbles
    q=np.linspace(0,tau,240)
    for m,(co,w,l) in enumerate(((0,.030,.95),(2,.030,.95))):
        v=q[:121]+(pi/2 if m==0 else -pi/2)
        for rr,z in ((1.30,1.),(1.345,.45),(1.24,.28)):s.trails.append((np.stack([-.45+rr*np.cos(v)*(1+.010*np.sin(9*v+t)),.012+0*v,.14+rr*np.sin(v)*(1+.010*np.cos(7*v-t))],1),co,w*z,l*z*k))
PAST=V(-.4,.3,14.2)
def front(t):
    x=t-LAND
    if x<=0:return 0.
    r=5.5+13.*x+7.0*x*x
    if t>42.95:r=min(r,30.)*max(0.,1-(t-42.95)/1.62)**1.25
    return min(r,30.)
def _cam3(t):
    if t<41.418:                       # up through the surface into the past; the world rights itself, the bloom comes to meet us
        k=((LAND,-.40,.10,14.6,-.2,.42,6.,70.,.001,.001,180.,8.),(38.05,-.40,.22,14.0,-.2,.70,5.,70.,.001,.001,172.,8.),(38.49,-.35,.75,12.9,-.1,1.6,3.,68.,.001,.001,92.,8.),(38.95,-.2,1.45,11.4,.0,2.3,0.,66.,.001,.001,18.,8.),(39.4,.35,1.85,9.6,.0,2.5,-3.,64.,.001,.001,-2.,8.),(40.1,.95,2.2,6.9,-.1,2.1,-4.,60.,.001,.001,-3.,6.),(40.8,.55,1.75,4.4,-.15,1.7,-1.,54.,.001,.001,0.,4.3),(41.418,-.55,1.32,2.75,-.2,1.5,0.,48.,.002,.001,2.,2.8))
    elif t<42.800:                     # under the bow, along the strings, round the scroll
        k=((41.418,-1.55,1.02,1.60,-.45,1.42,.15,50.,.003,.002,-5.,1.6),(41.80,-.80,1.02,1.62,-.25,1.50,.05,48.,.003,.002,-3.,1.6),(42.20,.10,1.45,1.48,.10,1.56,.05,46.,.003,.002,1.,1.45),(42.55,1.05,1.98,1.30,.05,1.58,.10,46.,.003,.002,4.,1.55),(42.80,1.42,2.10,1.18,-.05,1.55,.10,46.,.003,.002,4.,1.75))
    else:                              # the bow leaves; we are pulled backwards down the nave while the lamps go out around us
        k=((42.80,-.30,1.55,2.35,-.28,1.50,.0,46.,.002,.001,0.,2.4),(43.05,-.28,1.58,2.45,-.30,1.52,.0,46.,.002,.001,0.,2.5),(43.45,-.05,1.80,4.2,-.35,1.70,.0,52.,.001,.001,-2.,4.2),(43.95,.35,2.35,8.6,-.3,1.9,.0,60.,.001,.001,-2.,8.6),(44.345,.45,2.75,12.6,-.25,2.0,.0,62.,.001,.001,0.,12.6))
    q=track.path(t,k);return q[:3],q[3:6],float(q[6]),float(q[7]),float(q[9]),float(q[10])
def play(t):
    s=base(t,0.);w=front(t);s.house=w;s.city=.6+.4*float(S(42.6,43.4,t));s.eclipse=.45;s.dust=.9;s.gilt=.30;cold=float(S(43.4,44.3,t));s.chill=max(1-float(S(38.2,39.6,t)),cold);x=t-LAND
    s.bang=1.8*exp(-2.6*x)
    s.key=tuple(mix((1.,.72,.46),(.62,.82,1.),cold));s.core=tuple(PAST if t<41.418 else CORE);s.chill=cold if t>41 else 1-float(S(37.7,38.5,t));e,at,fov,dof,roll,foc=_cam3(t);s.look(e,at,fov);bed.grow(s,reached(s))
    if t<41.0:wave(s,min(w,24.),float(S(39.9,38.7,t)))
    s.ring(CORE[0],CORE[2],x,1.);hold=42.80;q=tp(t);act={}
    if t>hold:
        act=dict(beta=prelude.bowing(tp(hold)),lift=float(S(43.00,43.36,t)),away=float(S(43.18,44.4,t)),on=float(S(43.12,42.98,t)))
        def lf(d):return 1-float(S(0,.36,t-43.34-.55*max(0.,1-d/.55)))
        act.update(life=lf,lean=V(-.55,.12,.35)*float(S(43.05,43.5,t)))
    prelude.ACT=act
    try:prelude.perform(s,q if t<hold else min(q,tp(hold)+.35*(1-np.exp(-(t-hold)/.35))))
    finally:prelude.ACT={}
    s.sprays=[]
    n=620;(a,b,c,d,e_,f,g,h,i,j),(X,Y,Z,W)=seeds(n,1210);fallv=.30+.25*d;yy=6.0-((t*fallv+a*6.)%6.4);P=np.stack([(2*b-1)*3.6+.35*np.sin(1.3*t+tau*c),yy,18.-27.*e_],1)
    k=S(0.,2.,w-np.linalg.norm(P-np.asarray(s.core),axis=1))*S(1.2,2.2,np.linalg.norm(P-e,axis=1));P[:,1]=np.maximum(P[:,1],.03);s.petals(P,1,(.026+.028*f)*k,1210,spin=1.2,bright=.95,metal=.25,close=True)
    s.look(e,at,fov,dof,.001,roll);s.focus=foc
    return s
# ---------------------------------------------------------------- 44.3 - 49.3
def alone(t):
    s=base(t,1.);s.dust=.75;s.house=1.1*float(S(45.3,44.345,t))
    ride(s,t,(44.345,-2.75,.26,1.75,-.25,1.35,.0,50.,.002,.001,-3.,3.1),(45.1,-1.95,.24,2.85,-.18,1.34,.0,48.,.002,.001,-2.,3.3),(45.9,-.35,.26,3.45,-.12,1.30,.0,46.,.002,.001,0.,3.5),(46.7,1.45,.42,3.0,-.10,1.24,.0,46.,.002,.001,2.,3.3),(47.4,2.25,1.35,1.85,-.10,1.18,.0,48.,.002,.001,2.,2.9),(48.1,1.55,3.30,1.05,-.10,1.12,.0,48.,.001,.001,0.,2.9),(48.75,.42,4.45,.60,-.10,1.10,.0,47.,.001,.001,-2.,3.4),(49.28,.02,4.62,.42,-.10,1.10,.0,46.,.001,.001,0.,3.6))
    bed.grow(s,0.);branch(s,t);adrift(s,t)
    x=float(np.clip((t-44.345)/3.7,0,1));q=6.30+.92*3.7*(x-x**3+.5*x**4)
    M,O=prelude.pose(q);L=violin.L;b=prelude.bowing(q);tl=prelude.arm(q);xd=np.array([-cos(tl),.03,sin(tl)]);xd/=np.linalg.norm(xd);zd=np.array([sin(tl),0.,cos(tl)]);yd=np.cross(zd,xd)
    p0=np.array([0.,violin.CONTACT,.182]);end=prelude.world(M,O,p0-1.18*b*xd+.013*zd)
    # the violin is gone; for a breath its gold drawing stays, then only the hands go on
    k=float(S(46.5,44.6,t));flick=.85+.15*sin(17*t)
    if k>.01:
        for q_,wd,st in violin.lines():s.trails.append((prelude.world(M,O,q_),2,wd*1.9,st*1.25*k*flick))
        for j in range(4):
            y=np.linspace(.29,1.42,60);x_=(j-1.5)*np.interp(y,[.29,.40,1.42],[.014,.022,.011]);s.trails.append((prelude.world(M,O,np.stack([x_,y,violin.stringz(y)],1)),2,.0130,.95*k*flick))
        f=np.linspace(0,1,40);s.trails.append((end+np.outer(f*1.18*L,M@xd),2,.020,1.1*k*flick))
    let=float(S(47.7,49.0,t));sink=V(0,-.16,.03)*let
    P=end+L*.115*(M@xd)+sink;v=float(np.clip((prelude.bowing(q+.05)-prelude.bowing(q-.05))*2.6,-1,1))*(1-x)
    hands.on_stick(s,P,M@xd,M@zd,.80*L,breath=sin(pi*b)-.5-.6*let,wrist=.30*v-.25*let,key=2000,k=1.,bright=1.45,t=t,wind=V(-.7,.25,-.3))
    tips=[]
    for i,(dn,st,se) in enumerate(prelude.stops(q)):
        y=1.42-1.02*(1-2**(-se/12.));l=1-dn*(1-let);tips.append(prelude.world(M,O,(((st-1.5)*.0125+.004)+.012*l,y+.005*l,violin.board(y)+.010+.047*l+.03*let))+sink*.7)
    hands.on_neck(s,prelude.world(M,O,(0.,1.205,violin.board(1.205)+.012))+sink*.7,M@V(0,1,0),M@V(0,0,1),.80*L,0.,tips=tips,rock=.018*sin(.9*t)*(1-x),key=2100,k=1.,bright=1.45,t=t,wind=V(.5,-.2,-.6))
    return s
def scene(t):
    return leaving(t) if t<26.783 else back(t) if t<LAND else play(t) if t<44.345 else alone(t)
