"""Hands made of long blue petals. No arm: the wrist loosens into petals carried back by the wind."""
from wind import *
import flora
from flora import unit
def limb(s,pts,across,w0,w1,flat,k,bright,root=.12,tip=5.):
    """One long petal, bent along a curve: widest below the middle, closing softly at its tip."""
    if k<=.001:return
    if getattr(s,'silk',None) is None:s.silk=[]
    u=np.linspace(0,1,30);P=curve(u,*pts);r=mix(w0,w1,u)*(1+.10*np.sin(pi*u))*np.sqrt(np.clip(1-u**tip,.00001,1))
    s.silk.append((P,np.stack([r,r*flat],1),np.tile(np.asarray(across,float),(30,1)),.66*k*S(0.,root,u),np.full(30,.62*bright/1.9)))
def stray(s,pts,r,k,key,flock,c=7,r1=None,wide=None):
    """Blue petals gathered along a limb. They lie roughly the way the limb runs and drift slowly towards its tip."""
    if k<=.001 or PLUME:return
    r1=r if r1 is None else r1;reach_=1. if wide is None else .74
    (a,b_,c_,d,e,f,g_,h,i,j),(A,B,C_,W)=seeds(c,key+400);v=((np.arange(c)+.5*a)/c+s.t*.020)%1.
    P,D,X,Y=flora.frame(pts,v*reach_);rr=mix(r,r1,v);th=np.arange(c)*2.39996+.35*np.sin(.7*s.t+tau*b_)
    co,si=np.cos(th)[:,None],np.sin(th)[:,None]
    if wide is None:R=co*X+si*Y;off=R*(rr*(.86+.30*d))[:,None]
    else:
        U=unit(wide-(D@wide)[:,None]*D);N=np.cross(D,U);ww=rr*S(.0,.45,v)**.5
        off=co*U*(ww*(.95+.12*d))[:,None]+si*N*(rr*.36*(1.+.25*d))[:,None];R=unit(co*U*.45+si*N)
    size=mix(r,r1,.35+.65*v)*(.74+.44*e) if wide is None else r*(.29+.15*e)
    s.petals(P+off,0,size*S(0.,.10,v)*S(1.,.90,v)*k*(1+.35*flock),key+400,
        rpy=face_(R+.30*D*A[:,None],D+.42*Y*B[:,None]+.10*R),bright=1.24,spread=.1,metal=.2,close=True)
face_=flora.face
PLUME=True
def bone(P,node_r,m,key,sharp=.16):
    """Even samples along a jointed chain. The joints stay joints: only the last bit of each bone is rounded."""
    P=np.asarray(P,float);l=np.linalg.norm(np.diff(P,axis=0),axis=1);C=np.r_[0.,np.cumsum(l)];h=sharp*l.min()
    at=lambda q:np.stack([np.interp(q,C,P[:,k]) for k in range(3)],1)
    (a,b,c,d,e,f,g,h_,i,j),(X,Y,Z,W)=seeds(m,key);q=(np.arange(m)+.8*a)/m*C[-1];K=np.linspace(-1,1,7);w=np.cos(K*pi*.45);w/=w.sum()
    Q=sum(k*at(np.clip(q+h*x,0,C[-1])) for k,x in zip(w,K));T=unit(sum(k*(at(np.clip(q+h*x+.004*C[-1],0,C[-1]))-at(np.clip(q+h*x-.004*C[-1],0,C[-1]))) for k,x in zip(w,K)))
    # a finger is narrow in the middle of a bone and wide at the joint
    r=np.interp(q,C,node_r);mid=np.zeros(m);
    for x0,x1 in zip(C,C[1:]):u=np.clip((q-x0)/(x1-x0),0,1);mid=np.where((q>=x0)&(q<=x1),np.sin(pi*u)**1.3,mid)
    near=np.min(np.abs(q[:,None]-C[None,1:-1]),1)/C[-1];return q,Q,T,r*(1-.13*mid),near,C,(a,b,c,d,e,f,g,h_,i,j),(X,Y,Z,W)
RAD=np.array([.0120,.0226,.0180,.0146,.0086])                    # half widths at the wrist, the knuckle, the two joints, the tip
def coat(s,limbs,bones,scale,key,k,bright,t,flock,wind,M,flexion=0.):
    """The hand itself. Every finger is one line from the wrist over the back of the hand to its tip, with real joints; the skin of the back is
    stretched between them. Petals lie like feathers, large on the back and smaller and smaller towards the tips, and ride on the bones: they never crawl."""
    L=unit(np.asarray(getattr(s,'light',V(-.5,.7,.4)),float))[0];eye=np.asarray(s.eye,float);U0,F0,B0=M.T
    def shade(Q,N,extra=0.):
        see=unit(eye-Q);lit=(N@L)*.5+.5;rim=(1-np.abs((N*see).sum(1)))**2.4;return bright*(.16+.66*lit**1.6+.44*rim*S(.35,.8,lit)+extra)
    for i,P in enumerate(bones):
        thumb=i==4;lod=.30 if 119.39<max(s.t,t)<150. else 1.;rr=scale*(np.array([.0225,.0236,.0176,.0100]) if thumb else RAD*np.array([1.,1.05,1.,.86])[i]);m=int((320 if thumb else 470)*lod)
        q,C,T,r,near,Cn,(a,b,c,d,e,f,g,h,_,j),(X,Y,Z,W)=bone(P,rr,m,key+600+i);u=q/Cn[-1];kn=Cn[1]/Cn[-1]
        S1=unit(U0-(T@U0)[:,None]*T);D=np.cross(S1,T);D=D*np.sign((D@B0)+1e-9)[:,None]                       # D is the back of the finger
        th=np.arange(m)*2.39996+.30*X;co,si=np.cos(th)[:,None],np.sin(th)[:,None]
        back=S(kn*1.02,kn*.72,u)[:,None]*(0. if thumb else 1.);si=np.where(back>.5,np.abs(si),si)                # along the back of the hand only the upper side is seen
        N=unit(S1*co+D*si);Q=C+(S1*co+D*si*.92)*(r*(1.+.022*Z))[:,None]
        dev=.36*Y;G=unit(T*np.cos(dev)[:,None]+np.cross(N,T)*np.sin(dev)[:,None]);N2=unit(N-(.045+.055*c)[:,None]*G)
        size=scale*(mix(.0182,.0078,S(0.,1.,u)**.85) if not thumb else mix(.0160,.0082,u))*(.82+.36*d)*S(0.,.10,u)*k/lod**.42
        dorsal=(N@B0 if thumb else (N*D).sum(1));joint=np.exp(-(near/.022)**2)*S(.1,.7,dorsal);crease=np.exp(-((near-.045)/.016)**2)*S(.0,.6,dorsal)
        side=1.-.55*np.abs(co[:,0])**2.4*(1-back[:,0]);br=shade(Q,N,.34*joint-.10*crease)*side*mix(.92,1.06,u)
        s.petals(Q,0,size,key+600+i,rpy=face_(N2,G),bright=br,spread=.06,metal=.16,close=True)[:,10]=.34
    # the skin between the metacarpals: a shallow vault, closing in curved webs just beyond the knuckles
    m=int(640*lod);(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(m,key+606);x=((np.arange(m)*.61803)%1.)*3.;v=((np.arange(m)+.5)/m)**.95;n0=np.minimum(x.astype(int),2);w=x-n0
    A=np.array([[P[0],P[1],P[1]+.26*(P[2]-P[1])] for P in bones[:4]]);at=lambda n_,v_:np.where((v_<.80)[:,None],A[n_,0]+(A[n_,1]-A[n_,0])*(v_/.80)[:,None],A[n_,1]+(A[n_,2]-A[n_,1])*((v_-.80)/.20)[:,None])
    v=np.minimum(v,1.-.17*np.sin(pi*w)**.8*1.);Q=at(n0,v)*(1-w)[:,None]+at(n0+1,v)*w[:,None];up=np.where(np.arange(m)%4==0,-1.,1.);vault=np.sin(pi*x/3.)**.7
    Q=Q+B0*(scale*(np.where(up>0,.0065+.0085*vault,-.020-.006*vault)))[:,None];N=unit(B0*up[:,None]+U0*((x/3.-.5)*1.1)[:,None]+.10*np.stack([X,Y,Z],1));dev=.40*Y;G0=unit(at(n0,np.minimum(v+.05,1.))-at(n0,np.maximum(v-.05,0.)));G=unit(G0*np.cos(dev)[:,None]+np.cross(N,G0)*np.sin(dev)[:,None])
    s.petals(Q,0,scale*(.0176-.0030*v)/lod**.42*(.82+.38*d)*S(0.,.12,v)*k,key+606,rpy=face_(unit(N-(.06+.06*c)[:,None]*G),G),bright=shade(Q,N,-.04-.10*np.sin(pi*w)**2)*np.where(up>0,1.,.7),spread=.06,metal=.16,close=True)[:,10]=.34
    # past the wrist it goes on for almost another half hand, thinner and thinner
    P=[.5*(np.asarray(bones[1][0])+np.asarray(bones[2][0]))-B0*scale*.010];B=-F0*cos(flexion)+B0*sin(flexion)*(1. if True else 0.);U=U0;Nn=np.cross(B,U);m=150;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(m,key+620);u=a**1.35;w_=np.zeros(3) if wind is None else unit(np.asarray(wind,float))[0]
    Q=P[0]+(-F0*(1-S(0.,.45,u))[:,None]+B*S(0.,.45,u)[:,None])*(scale*(-.035+.30*u))[:,None]+w_*(scale*.16*u*u)[:,None]+U*(scale*(.040+.018*u)*X.clip(-1.3,1.3))[:,None]+Nn*(scale*(.017+.020*u)*Y)[:,None];D=unit(-B+.30*np.stack([X,Y,Z],1))
    s.petals(Q,0,scale*(.021+.010*d)*(1-.62*u)*np.where(b>u**.8*.92,1.,0.)*k,key+620,rpy=face_(unit(Nn*np.sign(Y)[:,None]+.5*np.stack([X,Y,Z],1)),D),bright=bright*(.62-.25*u),spread=.1,metal=.2,close=True)
    # a dozen loose ones, falling away behind the movement
    m=14 if flock<.5 else 34;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(m,key+630);u=(a+t*(.11+.05*b))%1.;Q=P[0]+(.55*B+.75*w_)*(scale*(.12+1.05*u))[:,None]+scale*(.05+.22*u)[:,None]*np.stack([X,Y,Z],1);Q[:,1]-=scale*.55*u*u
    s.petals(Q,0,scale*(.018+.016*d)*S(0.,.12,u)*S(1.,.55,u)*k,key+630,spin=1.1,bright=.85*bright,metal=.25,close=True)
# half widths of a slender player's hand: knuckle, middle joint, end joint, tip
SLIM=np.array([.0225,.0188,.0158,.0128]);THUMBW=np.array([.0250,.0220,.0180])
def leaf(rows,c,half,N,G,r,tp,wrap,bright,seed,metal=2.55):
    """One wrapped petal: centre c on the bone axis, half its length, N its outer side, G where it points, r its radius at the base."""
    az,el,ro=(float(np.ravel(v)[0]) for v in face_(np.asarray(N,float)[None],np.asarray(G,float)[None]))
    code=57+64*(int(np.clip(round(tp/.2),0,7))+8*int(np.clip(round((wrap-.45)/.25),0,7)))+4096*int(np.clip(round(r/max(half,1e-6)*1024),1,4095))
    rows.append((*c,half,az,el,ro,0.,seed,bright,-code,metal))
def lily(s,bones,scale,key,k,bright,M,flexion=0.,wind=None):
    """The hand as a flower in bud: one long smooth petal for every bone, each slipping under the tip of the one before it. The joints are where they overlap."""
    U,F,B=M.T;sg=1. if np.dot(np.cross(U,F),B)>0 else -1.;rows=[];rnd=np.random.default_rng(key).random((8,8))
    un=lambda v:np.asarray(v,float)/max(1e-9,float(np.linalg.norm(v)))
    def dorsal(T,side):S1=un(side-T*np.dot(T,side));return un(sg*np.cross(S1,T))
    for i,P in enumerate(bones[:4]):
        P=np.asarray(P,float);w=scale*SLIM*(1.,1.04,1.,.86)[i];gr=k
        for j in range(3):
            a,b=P[j+1],P[j+2];L=float(np.linalg.norm(b-a));T=(b-a)/L;D=dorsal(T,U);last=j==2
            lo,hi=.30*w[j],(1.05*w[j+1] if not last else .55*w[3]);H=.5*(L+lo+hi);c=.5*(a-T*lo+b+T*hi)
            leaf(rows,c-D*w[j]*.05,H*gr,D,T,w[j]*gr,0. if last else w[j+1]/w[j],2.2,bright*(1.02+.07*j),.25+.5*rnd[i,j])
            leaf(rows,.5*(a-T*lo*.6+b+T*(.25*w[j+1] if not last else .40*w[3])),.5*(L+lo*.6+(.25*w[j+1] if not last else .40*w[3]))*gr,-D,T,w[j]*.90*gr,0. if last else w[j+1]/w[j],1.7,bright*.72,.25+.5*rnd[i,j+3])
        # the back of the hand: a long petal over each metacarpal, reaching past the knuckle on to the finger
        a,b=P[0],P[1];q=un(P[2]-P[1]);L=float(np.linalg.norm(b-a));T=un(b+q*w[0]*.35-a);D=dorsal(T,U);R=scale*(.0315,.0335,.0325,.0290)[i]
        c=.5*(a+b);H=.5*L+scale*.030;c=c+T*scale*.012
        lift=scale*(.0205,.0255,.0235,.0170)[i]
        leaf(rows,c+D*(lift-R*1.04),H*gr,D,T,R*.74*gr,1.4,1.2,bright*(1.02,1.08,1.05,.98)[i],.3+.4*rnd[i,6])
        leaf(rows,c-D*(scale*.018-R*.55),H*.96*gr,-D,T,R*.80*gr,1.2,1.2,bright*.66,.3+.4*rnd[i,7])
    P=np.asarray(bones[4],float);w=scale*THUMBW
    for j in range(len(P)-1):
        a,b=P[j],P[j+1];L=float(np.linalg.norm(b-a));T=(b-a)/L;S1=un(B-T*np.dot(T,B));D=un(-U-T*np.dot(T,-U)+.55*S1);last=j==len(P)-2;w0=w[min(j,2)];w1=w[min(j+1,2)]
        lo,hi=.35*w0,(1.0*w1 if not last else .5*w1);H=.5*(L+lo+hi);c=.5*(a-T*lo+b+T*hi)
        leaf(rows,c,H*k,D,T,w0*k,0. if last else w1/w0,2.2,bright*(1.+.05*j),.25+.5*rnd[5,j]);leaf(rows,c-T*.15*w1,H*.95*k,-D,T,w0*.90*k,0. if last else w1/w0,1.7,bright*.72,.25+.5*rnd[6,j])
    # the web between thumb and first finger, and the heel: two broad soft petals
    a=np.asarray(bones[0][0]);b=np.asarray(bones[4][1]);m=.5*(a+np.asarray(bones[0][1]))
    # the wrist is a calyx turned round: narrow petals run back from the hand and open into the wind
    W=.5*(np.asarray(bones[1][0])+np.asarray(bones[2][0]))-B*scale*.004;ax=un(-F*cos(flexion)+B*sin(flexion));Nn=un(np.cross(ax,U));w_=np.zeros(3) if wind is None else un(wind)
    for ring,(n,r,ln,op) in enumerate(((5,.030,.115,.10),(6,.036,.150,.22),(5,.040,.185,.36))):
        for j in range(n):
            th=tau*(j+.5*ring+.18*(rnd[7,j]-.5))/n;R=U*cos(th)*1.15+Nn*sin(th)*.72;sway=.05*sin(1.3*s.t+j*1.9+ring);G=un(ax+(op+sway)*R+.16*ring*w_);N=un(R-G*np.dot(R,G));l=ln*(.82+.36*rnd[ring,j%8])
            leaf(rows,W-ax*scale*.030+R*scale*r*.30+G*scale*l*(.42+.18*ring),scale*l*.5*k,N,G,scale*r*.72*k,.6,1.2-.12*ring,bright*(.98-.16*ring),.2+.6*rnd[ring,(j+3)%8])
    g=np.array(rows,'f4');s.groups[0].append(g);return g
def sleeve(s,bones,scale,key,k,bright,M,flexion,wind,limbs,t,arm=None):
    """The smooth hand of palm.py, and the petals which leave its wrist."""
    U,F,B=M.T;W=.5*(np.asarray(bones[1][0])+np.asarray(bones[2][0]))-B*scale*.006;ax=unit(-F*cos(flexion)+B*sin(flexion) if arm is None else np.asarray(arm,float))[0]
    if getattr(s,'palms',None) is None:s.palms=[]
    s.palms.append(dict(J=np.array([[np.asarray(v,float) for v in b] for b in bones[:4]]),T=np.array([np.asarray(v,float) for v in bones[4]]),M=M.copy(),W=W,A=ax,scale=scale,k=k,bright=bright*1.05,seed=(key%97)*.37,**(dict(ref=None,ids=[]) if limbs is None else dict(ref=list(limbs),a0=[float(l[3].max())+1e-9 for l in limbs],l0=[float(l[4].mean())+1e-9 for l in limbs],p0=np.concatenate([l[0][::6] for l in limbs]),ids=[id(l[0]) for l in limbs]))))
    m=70;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,_)=seeds(m,key+620);v=(a+.10*t)%1.;w_=np.zeros(3) if wind is None else unit(np.asarray(wind,float))[0];Nn=np.cross(ax,U);th=tau*b
    R=U*(np.cos(th)*1.25)[:,None]+Nn*(np.sin(th)*.85)[:,None];Q=W+ax*(scale*(.075+.30*v))[:,None]+R*(scale*(.030+.050*v*(.4+e)))[:,None]+w_*(scale*.20*v*v)[:,None]
    G=unit(ax+.35*R+.25*np.stack([X,Y,Z],1)*v[:,None]);s.petals(Q,0,scale*(.024+.014*d)*S(0.,.10,v)*S(1.,.35,v)*k,key+620,rpy=face_(unit(R+.35*np.stack([X,Y,Z],1)),G),bright=bright*1.15,spread=.1,metal=.2,close=True)
    # real petals lie on the hand like down: thick at the wrist, a few by the knuckles, hardly any on the fingers
    K=np.array([[np.asarray(b[0],float),np.asarray(b[1],float),np.asarray(b[2],float)] for b in bones[:4]]);n=96;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,_)=seeds(n,key+640);v=1.26*a**1.45-.10;x=(np.arange(n)*.61803%1.)*3.;i0=np.minimum(x.astype(int),2);fr=(x-i0)[:,None]
    on=lambda q,l:np.where((l<=1.)[:,None],K[q,0]+(K[q,1]-K[q,0])*l[:,None],K[q,1]+(K[q,2]-K[q,1])*((l-1.)*.8)[:,None])
    v=np.where(v>1.,np.where(np.abs(x-np.round(x))<.22,v,.9*c),v);x=np.where(v>1.,np.round(x),x);i0=np.minimum(x.astype(int),2);fr=(x-i0)[:,None]
    P=on(i0,v)*(1-fr)+on(i0+1,v)*fr;up=np.where(np.arange(n)%5==0,-1.,1.);vault=np.sin(pi*np.clip(x/3.,0,1))**.6;edge=(x/3.-.5)
    N=unit(B*up[:,None]*(1.05-1.1*np.abs(edge))[:,None]+U*(edge*1.5)[:,None]);P=P+N*(scale*np.where(up>0,.0215+.004*vault,.030))[:,None]
    G=-F+.42*U*X[:,None]*.6+N*(.10+.20*c)[:,None];G=unit(G-N*(G*N).sum(1)[:,None]*.75);br=.006*np.sin(1.7*t+tau*b)
    s.petals(P+N*(scale*(.0035+br))[:,None],0,scale*mix(.0300,.0150,np.clip(v,0,1))*(.80+.40*d)*S(0.,.12,k-.6*np.clip(v,0,1))*k,key+640,rpy=face_(unit(N+.16*G+.10*np.stack([X,Y,Z],1)),G),bright=bright*(.92+.20*e),spread=.08,metal=.2,close=True)[:,10]=.55
LILY=True
def joint(p,b):
    """Bezier through soft knuckles."""
    return [p[0],p[1]+b*(p[1]-.5*(p[0]+p[2])),p[2]+b*(p[2]-.5*(p[1]+p[3])),p[3]]
def reach(l,q,a,pole):
    """Joints of a finger from knuckle a to fingertip q, solved exactly so that nothing steps between frames.
    The two outer joints bend together, arching towards pole."""
    e=q-a;d=float(np.linalg.norm(e));f=lambda t:(l[0]+l[1]*cos(t)+l[2]*cos(1.62*t),l[1]*sin(t)+l[2]*sin(1.62*t))
    lo,hi=.03,1.95
    for _ in range(26):
        m=.5*(lo+hi);x,y=f(m)
        if x*x+y*y>d*d:lo=m
        else:hi=m
    th=.5*(lo+hi);x,y=f(th);ch=float(np.arctan2(y,x));X=e/max(d,1e-6);Y=pole-X*(pole@X);Y/=max(np.linalg.norm(Y),1e-6)
    p=[a];g=ch
    for li,t in zip(l,(0.,th,1.62*th)):p.append(p[-1]+li*(cos(g-t)*X+sin(g-t)*Y))
    return p
PHALANGES=np.array([[.117,.074,.056],[.130,.084,.060],[.123,.080,.057],[.096,.061,.050]])
PAD_RADII=.0118*np.array([.98,1.03,1.,.87])  # palm.py, R[4] * FAT
def hand(s,O,U,F,B,scale,flex,thumb,spread=1.,key=2000,k=1.,bright=1.9,t=0.,wind=None,tips=None,flock=0.,flexion=0.,arm=None):
    """O knuckle centre, U index to little finger, F forward, B back of the hand.
    flex: per finger (first, second, third) bend in radians. thumb: three points in (U,F,B) hand units.
    spread can also give four individual splay angles. tips accepts world targets or
    solved world chains (MCP, PIP, DIP, tip), shared by the silk and the smooth skin."""
    U,F,B=(unit(v)[0] for v in (U,F,B));M=np.stack([U,F,B],1);z0=len(getattr(s,'silk',None) or [])
    w=lambda p:np.asarray(O)+scale*(M@np.asarray(p,float))
    W=V(.004,-.205,-.006)
    ln=PHALANGES
    if tips is not None:tips=np.asarray(tips,float)
    bones=[]
    for i in range(4):
        x=(i-1.5)*(.050 if PLUME else .047)
        a=V(x,.010-.010*abs(i-1.2),0.)
        if tips is not None:
            local=(tips[i]-np.asarray(O))@M/scale
            p=local if local.ndim==2 else reach(ln[i],local,a,V(0.,1.,.55))
        else:
            if np.ndim(spread):
                out=spread[i]
                if i==0:a=a+V(0.,.007,0.)  # reach the stick on the index crease
            else:
                out=(i-1.5)*(.15 if PLUME else .11)*spread
            p=[a]
            for l,q in zip(ln[i],np.cumsum(flex[i])):
                p.append(p[-1]+l*np.array([sin(out)*cos(q),cos(out)*cos(q),-sin(q)]))
        bones.append([w(V((i-1.5)*.027,-.168,.002)),*[w(v) for v in p]])
        q=joint(p,.40);q[0]=V(p[0][0]*.72,-.120,.002)
        q=[w(v) for v in q];limb(s,q,U,.0232*scale*(1.-.12*(i==3)),.0120*scale,.86,k,bright,root=.46)
        stray(s,q,.0215*scale*(1.-.12*(i==3)),k,key+i,flock,30 if i<3 else 25,.0125*scale)
    T=[np.asarray(v,float) for v in thumb]
    bones.append([w(W+V(-.022,.030,-.012)),*[w(v) for v in T]])
    q=[w(v) for v in joint([W+V(-.020,.040,-.010),*T],.40)];limb(s,q,U,.0285*scale,.0145*scale,.86,k,bright,root=.40);stray(s,q,.0265*scale,k,key+5,flock,24,.0145*scale)
    # the back of the hand is a single broad petal
    q=[w(v) for v in (W-V(0,.085,0),W+V(0,.045,.010),V(0,-.070,.016),V(0,.040,.002))]
    if getattr(s,'silk',None) is None:s.silk=[]
    u=np.linspace(0,1,34);P=curve(u,*q);wd=scale*(.036+.052*S(.05,.75,u))*np.sqrt(np.clip(1-np.clip((u-.70)/.30,0,1)**2.2,.00001,1))
    s.silk.append((P,np.stack([wd,wd*mix(.62,.34,u)],1),np.tile(U,(34,1)),.88*k*S(0.,.42,u)*(1.-.80*S(.66,.95,u)),np.full(34,.58*bright/1.9)));stray(s,q,.064*scale,k,key+9,flock,54,.070*scale,U)
    if PLUME:
        limbs=s.silk[z0:]
        if len(limbs)==6 and k>.001:
            if LILY:
                sleeve(s,bones,scale,key,k,bright*.62,M,flexion,wind,limbs,t,arm)
            if not LILY or getattr(s,'melt',False):          # also the many small petals it comes apart into
                coat(s,limbs,bones,scale,key,k,bright*.62,t,flock,wind,M,flexion)
                if not LILY:
                    for l in limbs:l[3][:]*=.20;l[1][:]*=.70
        return
    # the wrist opens like a calyx and lets petals go
    C=W+V(0,-.010,0)
    n=34;(a,b,c,d,e,f,g_,h,i,j),(X,Y,Z,_)=seeds(n,key+21);v=(a+t*.21)%1.
    back=-M[:,1] if wind is None else unit(unit(-F)[0]*.6+np.asarray(wind))[0]
    P=w(C)+back*(scale*(.05+1.05*v))[:,None]+scale*(.03+.22*v)[:,None]*np.stack([X,Y,Z],1)*.8+V(0,1,0)*(.10*scale*np.sin(4*v+t))[:,None]
    q=s.petals(P,0,scale*(.018+.030*d)*S(0,.12,v)*S(1.,.45,v)*k,key+21,spin=1.2,bright=1.25,metal=.25,close=True)
# Bow hold. Coordinates are in units of scale. The fitted clearances include the
# tapered finger radii in palm.py and a .012 stick. Rows run index to little.
SEAT=(.078,-.105)
BOW_SPREAD=.31*np.array([-.30,-.035,.05,.12])
FROG=np.array([[.60435,.67211,.73127],[.60284,1.25135,.73946],
               [.54137,1.07812,.75562],[-.03350,1.28572,.91261]])
MID=np.array([[.57922,.75393,.69784],[.60196,1.26249,.73302],
              [.54827,1.06149,.75335],[.00308,1.25867,.89107]])
TIPP=np.array([[.55156,.86759,.63789],[.60173,1.27271,.72543],
               [.55556,1.04405,.75057],[.03999,1.23012,.86932]])
HOLD=[tuple(row) for row in MID]
# Relative to the stick in (-A, forward, normal), before hand pronation.
# The IP joint shows below the grip. The tip opposes the middle finger.
THUMB=np.array([[-.060,-.157,-.036],[-.032,-.077,-.059],[-.025,-.021,-.0136]])
def on_stick(s,P,A,N,scale,breath=0.,wrist=0.,beta=None,change=None,**kw):
    """P on the stick, A towards the bow tip, N towards the back of the hand.
    beta runs from frog to tip. change is signed time from the nearest reversal."""
    b=float(np.clip(.5-.9*breath if beta is None else beta,0.,1.))
    lead=follow=0.
    if change is not None:
        # Opposite reversals need opposite gestures. Both pulses finish before
        # turnover() can switch to the next note, even in the short strokes.
        x=float(change)
        direction=float(np.clip((b-.475)/.12,-1.,1.))
        lead=direction*float(S(-.155,-.045,x)*S(.095,-.045,x))
        follow=direction*float(S(-.045,.045,x)*S(.165,.045,x))

    # Travel along the same fitted poses during recoil: a common offset to
    # all MCP angles would drag the pads through the stick.
    h=2.*float(np.clip(b+.065*follow,0.,1.))-1.
    flex=MID+.5*h*((TIPP-FROG)+h*(TIPP+FROG-2.*MID))
    flex[:3,2]+=np.array([.050,.088,.065])*(follow-.36*lead)
    pron=np.radians(13.+3.*h)
    fl=np.radians(3.-12.*h+2.*h*h+4.*lead-1.5*follow)+.55*wrist
    roll=np.radians(-9.+3.*h+3.2*lead-1.4*follow)+.65*wrist

    A=unit(A)[0];N=unit(N-np.dot(N,A)*A)[0]
    D=np.cross(A,N)
    F=D*cos(roll)+N*sin(roll)
    up=N*cos(roll)-D*sin(roll)
    U=-A*cos(pron)+up*sin(pron)
    B=up*cos(pron)+A*sin(pron)
    O=P-scale*(SEAT[0]*F+SEAT[1]*B)
    # Rotate the thumb with the stick, not with the knuckles. Only the
    # supporting joint gives way, so the pad stays seated through a change.
    thumb=THUMB.copy()
    thumb[1,2]+=.003*follow
    thumb=thumb@np.stack([-A,F,up])@np.stack([U,F,B],1)+[0.,*SEAT]
    spread=kw.pop('spread',1.)
    return hand(s,O,U,F,B,scale,flex,thumb,spread=BOW_SPREAD*spread,flexion=fl,**kw)

# First-position coordinates in the instrument frame, relative to P / scale.
# The fourth knuckle comes farther round the neck to keep the short finger arched.
NECK_MCP=np.array([[.150,.066,.022],[.150,.016,.024],
                   [.137,-.033,.022],[.110,-.078,.012]])
NECK_THUMB=np.array([[.048,.028,-.119],[-.046,.043,-.094],[-.053,.046,-.032]])
STOP_Y=1.42-1.02*(1.-2.**(-np.array([2.,4.,6.,7.])/12.))
HOVER=np.array([.019,.022,.020,.024])
def on_neck(s,P,Y,Zf,scale,press,rock=0.,**kw):
    """First position. Y points to the scroll, Zf out of the board.
    Solve in the instrument frame so that rocking the wrist never tilts the stop."""
    Y=unit(Y)[0];Zf=unit(Zf-Y*np.dot(Y,Zf))[0];X=np.cross(Y,Zf)
    frame=np.stack([X,Y,Zf],1)
    P=np.asarray(P,float)
    r=-float(np.clip(rock,-.16,.16))  # positive vibrato rolls towards the scroll
    # Keep an orthonormal palm frame during vibrato. Let the wrist swing
    # along the neck with a smaller movement at the knuckles.
    up=.28*X+.96*Zf
    U=-Y*cos(r)+up*sin(r)
    F=up*cos(r)+Y*sin(r)
    B=.96*X-.28*Zf
    M=np.stack([U,F,B],1)
    centre=np.array([.137,-.007-.054*r,.017])
    O=P+scale*(frame@centre)
    a=NECK_MCP.copy()
    a[:,1]-=.054*r
    a[:,2]+=r*(a[:,1]-centre[1])*.35
    thumb=NECK_THUMB.copy()
    thumb[:,1]-=r*np.array([.085,.035,.008])
    thumb=(thumb-centre)@frame.T@M

    tips=kw.pop('tips',None)
    spread=kw.pop('spread',.62)
    if tips is None:
        # Standalone pose tests: press controls the second finger.
        free=np.ones(4);free[1]=1.-float(np.clip(press,0.,1.))
        q=np.stack([.006*free,(STOP_Y-1.205)/1.02*(spread/.62),
                    PAD_RADII+HOVER*free],1)
    else:
        q=(np.asarray(tips,float)-P)@frame/scale
        free=np.zeros(4)
        # overture.perform encodes lift in its world targets and passes press=0.
        # Decode that particular layout only. Other callers retain exact targets.
        if 't' in kw and np.max(np.abs(1.205+1.02*q[:,1]-STOP_Y))<.010:
            import sys
            violin=sys.modules.get('violin')
            t=kw['t']
            if violin is None:
                # Flat test rig, with P .002 above the nominal stop plane.
                board=lambda y:0.
                stringz=lambda y:.010
            else:
                board=violin.board
                stringz=violin.stringz
            board0=board(1.205)
            lift=1.02*q[:,2]+board0+.002-np.array([board(y) for y in STOP_Y])
            lift=np.clip(lift/(.027*(1.+.12*np.sin(1.7*t+.8*np.arange(4)))),0.,1.)
            # Tendon follow in stops() reaches .46 without a real stop.
            # Let neighbours dip slightly but keep them clear of the string.
            free=S(.025,.54,lift)
            height=free*(.014+(HOVER-.014)*S(.54,1.,lift))
            # Retain the planned string and the timing of the 6 Hz rock.
            # Reduce the sliding component to a small roll of the fingertip.
            dy=1.205+1.02*q[:,1]-STOP_Y-.004*lift
            lane=(1.02*q[:,0]-.004-.012*lift)/.0125
            y=STOP_Y+.34*dy+.003*free
            drift=.005*free
            # stops() blends string numbers well before a crossing. Where
            # the same finger plays both notes that average can sit between
            # strings for several frames. Use the loaded score, without
            # importing the scene (it imports hands and loads render assets).
            score=sys.modules.get('overture')
            if score is not None and hasattr(score,'FINGER'):
                last=[None]*4
                for j,(start,note) in enumerate(score.NOTES):
                    finger,string,_=score.FINGER[int(note)]
                    prev=last[finger]
                    dest=string-1.5
                    if prev is None:
                        lane[finger]=dest
                    elif prev[1]!=dest:
                        if j==prev[0]+1:
                            # Lift, cross and reseat by the attack, even if
                            # the upstream pressure envelope never releases.
                            dt=t-start
                            arc=S(-.088,-.044,dt)*S(0.,-.044,dt)
                            height[finger]+=.014*arc
                            free[finger]=max(free[finger],arc)
                            u=S(-.069,-.019,dt)
                        else:
                            # Move laterally only while this finger is up.
                            u=S(score.NOTES[prev[0]+1,0]+.08,start-.12,t)
                        lane[finger]=mix(lane[finger],dest,u)
                    last[finger]=(j,dest)
            spacing=np.interp(y,[.29,.40,1.42],[.014,.022,.011])
            q[:,0]=lane*spacing/1.02+drift
            q[:,1]=(y-1.205)/1.02
            q[:,2]=(stringz(y)-board0-.012)/1.02+PAD_RADII+height

    # Fix the last phalanx first, then intersect two circles for the PIP.
    # Choose the upper solution. A free finger opens slightly at the DIP.
    chains=[]
    for i,(l1,l2,l3) in enumerate(PHALANGES):
        angle=.16*free[i]
        dip=q[i]+l3*V(sin(angle),0.,cos(angle))
        v=dip-a[i];d=float(np.linalg.norm(v))
        if not abs(l1-l2)<d<l1+l2:
            # A custom target outside the vertical workspace can still be
            # reached with an oblique last joint. Never stretch a phalanx.
            p=reach(PHALANGES[i],q[i],a[i],V(0.,0.,1.))
        else:
            e=v/d
            pole=unit(V(0.,0.,1.)-e[2]*e)[0]
            along=(l1*l1-l2*l2+d*d)/(2.*d)
            pip=a[i]+along*e+np.sqrt(max(0.,l1*l1-along*along))*pole
            p=[a[i],pip,dip,q[i]]
        chains.append(P+scale*(np.asarray(p)@frame.T))
    # the forearm hangs: down, and back towards the player
    arm=.62*-F+V(0.,-.62,0.)-.26*Y
    return hand(s,O,U,F,B,scale,None,thumb,tips=chains,arm=arm,**kw)
