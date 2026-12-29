"""00:00-00:15. Red is the bloom, blue is the stem. Blue leaves and the flower cannot stand."""
from wind import *
from math import radians
from track import ride
from residue import night,assemble,river,coil
import flora,corolla
ROOT=V(0.,.0,0.);HEAD=V(.06,1.72,.05);R=.52
CITY=V(5.2,1.5,-15.)          # the lights which call blue away
FALL=12.148;HIT=13.61         # both on the bar grid of the recording
def unit3(v):return v/np.linalg.norm(v,axis=1)[:,None]
def gather(g,t,key):
    """Blue petals wind up out of the lake, root first."""
    n=len(g);(a,b,c,d,e,f,h,j,k,l),(X,Y,Z,W)=seeds(n,key)
    y=np.clip(g[:,1]/1.9,0,1);t0=1.5+3.5*y+.7*a
    k=1.-S(0.,1.75,t-t0)
    th=b*tau+2.6*k+.5*t;r=k*(.45+1.5*c)
    g[:,0]+=r*np.cos(th);g[:,2]+=r*np.sin(th)
    g[:,1]=np.maximum(.03,g[:,1]*(1-.55*k)+k*(.25*d+.12*Y))
    g[:,4]+=k*2.4*X;g[:,5]+=k*1.6*Y;g[:,6]+=k*2.*Z
    g[:,3]*=mix(1.,np.minimum(1.,.030/np.maximum(1.e-5,g[:,3])),k)*S(-1.,.2,t-t0)
PATHWAY=((.02,1.05,.12),(-1.25,1.15,.55),(-.75,2.25,-1.1),(1.7,2.0,-5.5),(3.6,1.0,-15.))
def lane(w):
    """Down past the lens, up over the flower, out to the lights."""
    P=np.array(PATHWAY,float);x=np.clip(np.atleast_1d(w),0,1)*(len(P)-1);i=np.minimum(x.astype(int),len(P)-2);f=(x-i)[:,None]
    a,b0=P[np.maximum(i-1,0)],P[i];c,d=P[i+1],P[np.minimum(i+2,len(P)-1)]
    return .5*((2*b0)+(-a+c)*f+(2*a-5*b0+4*c-d)*f**2+(-a+3*b0-3*c+d)*f**3)
def embrace(g,t,key):
    """The hand has opened. Its petals climb round the branch and gather under the bloom."""
    n=len(g);(a,b,c,d,e,f,h,j,k,l),(X,Y,Z,W)=seeds(n,key+9)
    v=(a+.030*(t-5.))%1.;P=curve(v*.97,ROOT,ROOT+V(-.20,.72,.05),HEAD+V(.14,-.52,0.),HEAD)
    th=tau*(b+1.7*v)+.75*t;r=(.075+.10*c+.17*S(.55,1.,v))*(1.+.12*np.sin(1.3*t+tau*d))
    q=P+np.stack([r*np.cos(th),.05*Y-.05*S(.7,1.,v),r*np.sin(th)],1)
    m=S(0.,1.25,t-4.35-.55*e)
    g[:,:3]=mix(g[:,:3],q,m[:,None])+np.stack([0*m,.22*np.sin(pi*m)*(.4+d),.10*np.sin(pi*m)],1)
    out=np.stack([np.cos(th),.35+0*th,np.sin(th)],1);up=np.stack([-.55*np.sin(th),.9+0*th,.55*np.cos(th)],1)
    az,el,ro=flora.face(out,up);g[:,4]=mix(g[:,4],az+.35*X,m);g[:,5]=mix(g[:,5],el+.25*Y,m);g[:,6]=mix(g[:,6],ro+.3*Z,m)
    g[:,3]=mix(g[:,3],(.024+.024*f)*S(0.,.08,v)*S(1.,.93,v),m)
def leave(g,t,key,leafy):
    """Blue lets go, passes behind the flower and thins out over the lights of the city."""
    n=len(g);(a,b,c,d,e,f,h,j,k,l),(X,Y,Z,W)=seeds(n,key+5)
    t0=9.75+1.35*a;age=np.maximum(0.,t-t0)
    w=1.05*(1-np.cos(np.clip(age/4.6,0,1)*pi*.5))**1.0
    join=S(0.,1.25,age);ph=b*tau+3.2*w+.8*t;r=(.04+.15*c)*(1.+2.6*w)
    q=lane(np.minimum(w,1.))+np.stack([r*np.cos(ph)+.05*X,r*np.sin(ph)+.04*Y,.35*w*Z],1)
    g[:,:3]=mix(g[:,:3],q,join[:,None])
    g[:,4]+=join*(X+.55*age);g[:,5]+=join*(Y*.6+.5*np.sin(1.1*age+tau*d));g[:,6]+=join*.7*Z
    g[:,3]=mix(g[:,3],(.020+.022*d)*(1+.8*w),join)*S(.92,.55,w)
    g[:,9]*=1.+.10*join
LET=10.75                      # the last blue petals are leaving, nothing holds the branch
LIE=radians(83.);SIDE=V(-.955,0.,.297)
def fall(t):
    """Angle from upright. Slow to start, then quicker, as anything tall falls; it settles on the water with a small rocking."""
    x=float(np.clip((t-LET)/(HIT-LET),0,1));k=3.1;a=(np.exp(k*x)-1-k*x*(1-x)**2*.9)/(np.exp(k)-1)
    q=max(0.,t-HIT);return LIE*max(0.,a)-.055*np.exp(-1.5*q)*sin(4.3*q)*(q>0)+.012*sin(1.5*q)*S(0.,1.5,q)
def stem(t,sway=0.):
    h=HEAD+V(sway,0,0);H=np.linalg.norm(h-ROOT);A=(ROOT,ROOT+UP_*H*.42+V(-.12*H,0.,.03*H),h-UP_*H*.30+V(.084*H,0.,0.),h)
    th=fall(t)
    if abs(th)<1e-6:return A
    ax=np.cross(UP_,SIDE);c,z=cos(th),sin(th)
    return tuple(ROOT+c*v+z*np.cross(ax,v)+(1-c)*ax*(ax@v) for v in (np.asarray(q,float)-ROOT for q in A))
def bend(t):return float(np.clip(fall(t)/LIE,0,1.05))
UP_=V(0.,1.,0.)
PLAYED=3.37                    # 12.156 s of the song, the end of the last bow stroke
def unmake(s,head,axis,t):
    """Petals peel off the violin, grow as they rise and settle into the bloom, the heart first."""
    import prelude,violin
    g=s.rose(head,1,R,axis,turn=.05*t,key=81,n=340,openness=1.,bright=1.068)
    q=corolla.rows(g);n=len(g);(a,b,c,d,e,f,h,j,k,l),(X,Y,Z,W)=seeds(n,612)
    ts=PLAYED+.10+1.55*q+.35*a;k=S(0.,1.,(t-ts)/(2.55+.35*b))
    M,O=prelude.pose(min(t,PLAYED+.6)+prelude.SHIFT);y=.08+.84*c;x=(2*d-1)*.82*violin.width(y)
    P0=prelude.world(M,O,np.stack([x,y,.07+violin.arch(x,y)],1))
    th=tau*e+2.6*k;arc=np.sin(pi*k)
    P=mix(P0,head,k[:,None])+np.stack([arc*(.42*np.cos(th)+.10*X),arc*(.30+.22*Y),arc*(.42*np.sin(th)+.10)],1)
    g[:,:3]=P;out=1-k
    g[:,3]*=mix(.20,1.,S(.05+.38*q,.80+.20*q,k))*S(0.,.35,t-ts)
    tum=out**1.6;g[:,4]+=tum*(1.2*X+.9*arc);g[:,5]+=tum*(.9*Y);g[:,6]+=tum*(1.6*Z);g[:,11]=2.+np.clip(out*1.6,0,1)
    g[corolla.cap(g),3]*=S(.7,1.,k[corolla.cap(g)])
    return g
def shed(s,g,t,sway):
    """The guards fall one after another while the flower bows; the heart opens on the water."""
    q=corolla.rows(g);n=len(g);(a,b,c,d,e,f,h,j,k,l),(X,Y,Z,W)=seeds(n,777)
    outer=q>.84;loose=(q>.62)&~outer
    tr=np.where(outer,12.15+1.30*(1.-(q-.84)/.16)+.15*a,np.where(loose,HIT+.06+.75*(1.-(q-.62)/.22)+.15*a,999.))
    age=t-tr;gone=age>0
    if not gone.any():return
    g[:,3]*=np.where(gone,S(.50,.0,age),1.)
    ix=np.flatnonzero(gone&~corolla.cap(g));ag=age[ix];m=len(ix)
    H=np.array([stem(x,sway)[3] for x in tr[ix]]);T=np.array([stem(x,sway)[2] for x in tr[ix]]);D=unit3(H-T)
    yaw=g[ix,6]+.4*X[ix];side=np.stack([np.cos(yaw),.25+0*yaw,np.sin(yaw)],1)
    p0=H+.22*side-.05*D;air=outer[ix]
    y=np.where(air,p0[:,1]-.22*ag-.34*ag**2,p0[:,1]*np.exp(-2.2*ag))
    land=np.where(air,(-.22+np.sqrt(.0484+1.36*np.maximum(.02,p0[:,1]-.03)))/.68,.5)
    on=S(-.15,.35,ag-land);fl=np.minimum(ag,land)
    run=np.where(air,.20*fl,.72*(1-np.exp(-1.15*ag))*(.45+.9*c[ix]))
    sw=.16*np.sin(2.3*fl+tau*b[ix])*S(0.,.6,fl)
    P=p0+np.stack([side[:,0]*run+sw+.035*np.maximum(0,ag-land)*X[ix],0*ag,side[:,2]*run+.6*sw*Z[ix].clip(-1,1)],1)
    P[:,1]=np.maximum(.028+.010*a[ix],y)
    az=yaw+.5*ag*(1-.7*on);el=mix(.35+.75*np.sin(1.9*fl+tau*d[ix]),1.42+.10*Y[ix],on);ro=tau*e[ix]+.35*fl
    s.petals(P,1,(.100+.046*d[ix])*S(0.,.45,ag),777,rpy=(az,el,ro),bright=.70,spread=.05,metal=.25,close=True)
def opening(t):
    s=night(Shot(t),.60)
    s.water=1.;s.galaxy=1.;s.dust=.3;s.gilt=.12;s.keep=.2
    s.sun=V(-.02,.36,-1.);s.eclipse=.95*S(5.6,8.8,t)*(1.-.30*S(10.8,13.6,t));s.key=(1.,.80,.74);s.velvet=.6;s.power=1.0
    s.horizon=(.016,.03,.075)
    # the flower
    sway=.035*sin(1.07*t)*S(6.,8.,t)
    x=bend(t);pts=stem(t,sway);head=pts[3]
    lean=V(.10,-.32,.55)+V(0.,-.42,.75)*S(7.9,9.0,t)*S(12.2,10.4,t)*(1-.6*x)+V(.34,.50,.62)*S(.12,1.,x)
    n0=len(s.groups[0])
    full=head
    _,axis=flora.stand(s,ROOT,full,R,bloom=0.,lean=lean,pts=pts)
    for i,g in enumerate(s.groups[0][n0:]):
        leafy=i>0 and i<len(s.groups[0])-n0-1
        if i==0:g[:,3]*=S(5.13,5.26,t)      # the bow has already become this stem
        elif t<8.2:gather(g,t,700+i);g[:,3]*=S(PLAYED+.5,PLAYED+2.2,t)
        if t>9.7 and i>0:leave(g,t,700+i,leafy)
        if i==0:g[:,3]*=S(-.02,.03,g[:,1])
    if t<8.7:g=unmake(s,head,axis,t)
    else:g=s.rose(head,1,R,axis,turn=.05*t,key=81,n=340,openness=1.,bright=1.068)
    if t>11.4:shed(s,g,t,sway)
    age=t-HIT
    if age>0:
        n=70;(a,b,c,d,e,f,h,j,kk,l),(X,Y,Z,W)=seeds(n,778)
        th=tau*b;y=.05+(.35+.55*a)*age-1.2*age**2;r=.10+(.25+.75*c)*(1-np.exp(-1.3*age));fl=(y<.04)
        s.petals(np.stack([head[0]+r*np.cos(th),np.maximum(.032,y),head[2]+.8*r*np.sin(th)],1),1,(.020+.022*d)*S(0.,.2,age),778,rpy=(th+.6*X,np.where(fl,1.42,.6*Y),tau*e),bright=.72,metal=.25,close=True)
        for j in range(3):s.ring(head[0],head[2],age-.30*j,.9)
    # one thin thread climbs the branch with the blue petals
    if 4.6<t<10.6:
        v=np.linspace(0.,float(S(4.6,7.6,t)),170);P=curve(v*.97,*stem(t,sway));th=tau*2.6*v+.75*t;rr=.13+.12*S(.55,1.,v)
        s.trails.append((P+np.stack([rr*np.cos(th),0*th,rr*np.sin(th)],1),0,.020,.55*S(4.6,5.6,t)*S(10.6,9.7,t)))
    # a thread of light marks blue's way to the city
    lead=S(9.9,14.4,t)
    if lead>0:
        for i in range(3):
            v=np.linspace(max(0.,lead-.42),lead,190);line=lane(v)
            ph=v*21.+i*tau/3+t;line+=np.stack([.10*np.cos(ph),.10*np.sin(ph),0*ph],1)
            s.trails.append((line,0,.026-.005*i,.60*S(9.9,10.8,t)*S(14.6,13.2,t)))
    s.city=S(8.9,10.4,t)
    # It is whole for one bar. Gold runs round it and out across the lake.
    b=t-9.227
    if -.9<b<2.6:
        for i in range(3):
            a=np.linspace(0.,1.,170)
            grow=S(-.9,1.6,b);th=a*tau*.82+i*tau/5+1.7*b
            rr=.74+(.30+.34*i)*grow+.10*np.sin(3*th)
            line=np.stack([HEAD[0]+rr*np.cos(th),HEAD[1]+.12-.16*i-(.50+.10*i)*np.sin(th)+.05*np.sin(2*th+i),rr*np.sin(th)],1)
            s.trails.append((line,2,.040,1.5*S(-.9,-.1,b)*S(1.9,.5,b)))
        n=190;(a,q,c,d,e,f,h,j,kk,l),(X,Y,Z,W)=seeds(n,790)
        o=S(-.35,2.6,b);d3=unit3(np.stack([X,.8*Y+.25,Z],1));dist=(.45+3.1*c)*o
        s.composed=True
        s.petals(HEAD+V(0,.25,0)+d3*dist[:,None],np.where(j>.72,0,1),(.010+.026*d)*S(-.35,.0,b)*S(2.6,1.2,b),790,spin=1.3,bright=1.5,metal=1.6)
        s.composed=False
        s.gilt+=.62*S(-.6,.1,b)*S(2.4,.6,b);s.flash=.012*S(-.12,.0,b)*S(.7,.02,b)
    if 0<t-HIT<2.5:
        s.sprays=[(V(head[0]-.10,0.,head[2]+.16),.56,1.65,t-HIT,7.)]
        s.flash=0.
    for a in (3.367,6.294,9.0):s.ring(0.,0.,t-a,.6) if 0<t-a<2.4 else None
    ride(s,t,
        (0.,-1.7,.30,2.6,.1,.95,-.4,56.,.004,.002,-10.,2.6),
        (2.0,-1.15,.26,3.1,.0,.80,0.,50.,.003,.002,-6.,3.2),
        (4.1,.55,.40,3.5,.02,1.05,0.,46.,.003,.002,2.,3.5),
        (6.294,1.75,1.35,2.9,.04,1.50,0.,40.,.004,.003,5.,3.3),
        (7.9,.62,2.05,1.35,.05,1.93,.12,40.,.009,.005,3.,1.40),
        (9.0,.10,.92,2.75,.05,1.62,.0,46.,.005,.003,0.,2.75),
        (10.3,-.50,.80,3.9,.12,1.45,-.2,47.,.003,.002,-2.,3.9),
        (11.9,-.75,.62,4.3,.45,1.42,-1.,48.,.002,.002,-5.,4.3),
        (13.1,-.70,.36,3.3,.12,.92,-.4,47.,.003,.002,-2.,3.3),
        (13.7,-.55,.26,2.7,.02,.46,.1,46.,.003,.002,0.,2.4),
        (15.1,-.30,.40,3.5,.35,.75,-.6,45.,.003,.002,1.,3.2))
    return s
def air_only(t):
    s=night(Shot(t),.60);s.water=1.;s.galaxy=1.;s.dust=.3;s.gilt=.12;s.keep=.2;s.eclipse=0.
    s.sun=V(-.02,.36,-1.);s.key=(1.,.80,.74);s.velvet=.6;s.power=1.;s.horizon=(.016,.03,.075)
    return s
