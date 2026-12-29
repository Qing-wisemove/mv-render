"""Hands which act. A pose is the dictionary the smooth hand is drawn from (palm.py); poses can be taken from any player, blended without collapsing the fingers, and drawn."""
from wind import *
import hands
from flora import unit
def take(f,*a,**k):
    """Run a hand function on an empty shot and keep only the pose."""
    t=k.get('t',0.);q=Shot(t);q.silk=[];f(q,*a,**k);h=dict(q.palms[-1]);h['ref']=None;return h
def pose(O,F,B,scale,flex,thumb,right=True,spread=1.,key=2000,bright=1.45,flexion=0.,arm=None):
    """O knuckles, F fingers, B back of the hand. right: a right hand; otherwise a left one."""
    F=unit(np.asarray(F,float))[0];B=np.asarray(B,float);B=unit(B-F*(B@F))[0];U=np.cross(F,B)*(1. if right else -1.)
    return take(hands.hand,np.asarray(O,float),U,F,B,scale,[tuple(q) for q in flex],thumb,spread=spread,key=key,k=1.,bright=bright,flexion=flexion,arm=arm)
def turn_(M0,M1,w):
    """Shortest rotation from one hand frame to another."""
    R=M1@M0.T;c=np.clip((np.trace(R)-1)/2,-1,1);a=np.arccos(c)
    if a<1e-5:return M0
    v=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
    if np.linalg.norm(v)<1e-5:
        q=np.linalg.eigh((R+R.T)/2)[1][:,-1]
    else:q=v/np.linalg.norm(v)
    a=a*w;K=np.array([[0,-q[2],q[1]],[q[2],0,-q[0]],[-q[1],q[0],0]]);return (np.eye(3)+sin(a)*K+(1-cos(a))*K@K)@M0
def blend(h0,h1,w,lift=0.):
    """From one pose to another. The hand turns as a whole, the fingers move inside it, the wrist travels on an arc of the given height."""
    w=float(np.clip(w,0,1))
    if w<=0:return dict(h0)
    if w>=1:return dict(h1)
    loc=lambda h,n:(np.asarray(h[n])-h['W'])@h['M']/h['scale'];M=turn_(h0['M'],h1['M'],w);sc=mix(h0['scale'],h1['scale'],w);W=mix(h0['W'],h1['W'],w)+V(0,lift*4*w*(1-w),0)
    g=dict(h1);g.update(M=M,scale=sc,W=W,A=unit(M@mix(h0['M'].T@h0['A'],h1['M'].T@h1['A'],w))[0],J=W+sc*mix(loc(h0,'J'),loc(h1,'J'),w)@M.T,T=W+sc*mix(loc(h0,'T'),loc(h1,'T'),w)@M.T,k=mix(h0['k'],h1['k'],w),bright=mix(h0['bright'],h1['bright'],w));return g
def move(h,d=(0,0,0),R=None,about=None):
    """Carry a pose along by d, or turn it by the matrix R around a point."""
    g=dict(h);c=h['W'] if about is None else np.asarray(about,float);R=np.eye(3) if R is None else R;d=np.asarray(d,float)
    for n in ('J','T','W'):g[n]=c+(np.asarray(h[n])-c)@R.T+d
    g['M']=R@h['M'];g['A']=R@h['A'];return g
def draw(s,h,t,key=2000,k=1.,wind=None,bright=None,down=True,**extra):
    """The hand itself, its down and the petals which leave the wrist."""
    U,F,B=h['M'].T;g=dict(h);g.update(extra);b=h['bright']/1.05 if bright is None else bright;bones=[*[list(j) for j in h['J']],list(h['T'])]
    hands.sleeve(s,bones,h['scale'],key,k,b,h['M'],0.,wind,None,t,h['A']);s.palms[-1].update(extra);return s.palms[-1]
def skin_points(h,n,key,palm=.25):
    """n points on the surface with their normals, and how far each is from the wrist (0) to the finger ends (1)."""
    (a,b,c,d,e,f,*_),(X,Y,Z,_)=seeds(n,key);R=np.array([.0205,.0228,.0184,.0157,.0118]);U,F,B=h['M'].T;P=np.empty((n,3));N=np.empty((n,3));L=np.empty(n);finger=(b*5).astype(int)%5
    for q in range(5):
        i=np.flatnonzero(finger==q)
        if not len(i):continue
        C=np.asarray(h['J'][q] if q<4 else h['T'],float);m=len(C)-1;x=a[i]*m if q==4 else np.where(c[i]<.45,a[i]*1.35,1+a[i]*3);x=np.minimum(m-1e-4,x);j=x.astype(int);w=(x-j)[:,None];p=C[j]*(1-w)+C[j+1]*w
        T=unit(C[j+1]-C[j]);th=((d[i]-.5)*pi*1.3)[:,None];s_=unit(U-T*(T@U)[:,None]);nn=np.cross(s_,T);nn=nn*np.sign(nn@B+1e-9)[:,None];r=np.interp(x,np.arange(len(C)),R if q<4 else R[1:])*h['scale'];v=nn*np.cos(th)+s_*np.sin(th);P[i]=p+v*r[:,None];N[i]=v;L[i]=(p-h['W'])@F/(.50*h['scale'])
    return P,N,L
def rail(t,keys):
    """A camera path through keys (t, ex,ey,ez, ax,ay,az, fov): one natural cubic, no corner anywhere."""
    K=np.array(keys,float);x,Y=K[:,0],K[:,1:];n=len(x);h=np.diff(x);A=np.eye(n);R=np.zeros_like(Y)
    for i in range(1,n-1):A[i,i-1:i+2]=h[i-1],2*(h[i-1]+h[i]),h[i];R[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
    A[0,:2]=2*h[0],h[0];R[0]=6*(Y[1]-Y[0])/h[0];A[-1,-2:]=h[-1],2*h[-1];R[-1]=-6*(Y[-1]-Y[-2])/h[-1]          # at rest at both ends
    m=np.linalg.solve(A,R);t=float(np.clip(t,x[0],x[-1]));i=int(np.clip(np.searchsorted(x,t,'right')-1,0,n-2));a,b=x[i+1]-t,t-x[i]
    return (m[i]*a**3+m[i+1]*b**3)/(6*h[i])+(Y[i]/h[i]-m[i]*h[i]/6)*a+(Y[i+1]/h[i]-m[i+1]*h[i]/6)*b
def film(s,t,keys,dof=.003,lens=.002,focus=None):
    q=rail(t,keys);s.look(q[:3],q[3:6],float(q[6]),dof,lens,0.);s.focus=focus or float(np.linalg.norm(q[3:6]-q[:3]))
# ------------------------------------------------------------------------------------------ hands are made of petals which were there before, and go back to being petals
def _lying(n,key,t,c,r,flat=1.):
    """Blue petals which have been floating on the lake all along, round the point c."""
    (a,b,d,e,f,g,*_),(X,Y,Z,_)=seeds(n,key);q=r*(.08+1.05*a**.72);th=tau*b+.55*np.sin(3*tau*b);return np.stack([c[0]+q*np.cos(th)*1.25+.05*np.sin(.4*t+tau*e),.010+.006*d+0*a,c[1]+q*np.sin(th)*.85+.05*np.cos(.37*t+tau*f)],1)
def _wings(n,key,c,side,far=5.5):
    """Places outside the picture, to one side (-1, 1) or both (0)."""
    (a,b,d,e,*_),(X,Y,Z,_)=seeds(n,key);sd=np.where(a<.5,-1.,1.) if side==0 else np.full(n,float(side));return np.stack([c[0]+sd*(far+2.5*b),c[1]+.2+2.6*d,c[2]+.8+1.8*Z],1)
def weave(s,t,key,born=None,dies=None,n=620,h=None,bright=1.45,rows=2,size=1.,quick=1.):
    """Turn the hand which was just drawn (or h) into petals in time.
    born=(t0,t1,src): the petals leave src and settle from the wrist to the finger ends; where they have settled, the hand is whole.
    dies=(t0,t1,dst): it goes the other way round, finger ends first. src/dst: ('water',(x,z),r) or ('wind',side) or ('up',velocity)."""
    P0=s.palms[-1] if h is None else h;live=True;grow=1.
    if born and t<born[1]+.6:
        t0,t1,src=born;f=mix(-.35,1.40,S(0.,1.,(t-t0)/(t1-t0)));P0['gone']=0. if f>1.33 else (.90-f)/1.55;grow=float(S(-.25,.10,f));P,N,L=skin_points(P0,n,key);(a,b,c,d,e,g,*_),(X,Y,Z,_)=seeds(n,key+1)
        S0=_lying(n,key+2,t,src[1],src[2]) if src[0]=='water' else src[1](n,key+2,t) if src[0]=='sky' else None if src[0]=='trail' else _wings(n,key+2,P0['W'],src[1])
        x=np.interp(np.clip(L,-.2,1.2),[-.35,1.40],[0,1]);ta=t0+(t1-t0)*(.5-np.arcsin(np.clip(1-2*x,-1,1))/pi*1.)+.04*a;fly=(1.15+.75*b)*quick;S0=src[1](n,key+2,np.round(ta-fly,4)) if S0 is None else S0;k=np.clip((t-ta+fly)/fly,0,1);e_=k*k*(3-2*k)
        up=.35+.55*c;mid=.5*(S0+P)+np.stack([.45*X,up,.40*Z],1)+np.stack([.35*np.sin(tau*d+5*k),0*a,.35*np.cos(tau*d+5*k)],1)
        Q=((1-e_)**2)[:,None]*S0+(2*e_*(1-e_))[:,None]*mid+(e_*e_)[:,None]*P;melt=S(.30,.02,t-ta)*(1. if src[0]!='trail' else 1.*(k>0));free=(1-S(.75,1.,k));water=(src[0]=='water')*S(.10,.0,k)
        NM=unit(N+(1.1*free)[:,None]*np.stack([X,Y,Z],1));NM=unit(mix(NM,np.stack([.05*X,1+0*X,.05*Z],1),water[:,None]));T=unit(np.stack([Z,X,Y],1)+.01);T=np.where((free>.02)[:,None],T,unit(P0['M'][:,1]+.3*np.stack([X,Y,Z],1)))
        z=size*P0['scale']*(.021+.017*e)*melt*(1+.10*free)*S(.55,1.7,np.linalg.norm(Q-np.asarray(s.eye,float),axis=1))
        if z.max()>1e-4:s.petals(Q,0,z,key+3,rpy=flora_face(NM,T),bright=bright*mix(1.,.72,water),spread=.08,metal=.22,close=True)[:,10]=.55
        if t<t0-.05:live=False
    if dies and t>dies[0]:
        t0,t1,dst=dies;f=mix(1.40,-.45,S(0.,1.,(t-t0)/(t1-t0)));P0['gone']=0. if f>1.33 else (.90-f)/1.55;grow*=float(S(-.40,-.05,f));P,N,L=skin_points(P0,n,key);(a,b,c,d,e,g,*_),(X,Y,Z,_)=seeds(n,key+11);x=np.interp(np.clip(L,-.3,1.2),[-.45,1.40],[1,0]);ts=t0+(t1-t0)*(.5-np.arcsin(np.clip(1-2*x,-1,1))/pi)+.05*a;w=np.maximum(0.,t-ts);on=w>0;q=1-np.exp(-1.6*w)
        if dst[0]=='sink':                                                    # slowly, each on its own way, and through the surface: nothing blue stays on the lake
            v=dst[1] if len(dst)>1 else 1.;soft=1-np.exp(-.8*w);fall=v*(.10*w+.115*w*w);R=P+N*(.05*soft)[:,None]+np.stack([.34*X*soft+.085*np.sin(2.3*w+tau*b)*soft,-fall,.30*Z*soft+.05*np.cos(1.9*w+tau*c)*soft],1);wet=0*w;on=on*S(-.05,.03,R[:,1]);R[:,1]=np.maximum(R[:,1],-.05)
        elif dst[0]=='water':
            fall=.35*w+.32*w*w;R=P+N*(.06*q)[:,None]+np.stack([.55*X*q+.10*np.sin(2.1*w+tau*b)*q,.16*q*(.4+c)-fall,.45*Z*q],1);wet=S(.12,.015,R[:,1]);R[:,1]=np.maximum(R[:,1],.010+.006*d)
        else:
            v=np.asarray(dst[1],float) if dst[0]=='up' else np.array([dst[1]*1.3,.25,-.35]);R=P+N*(.05*q)[:,None]+v*(w*(.55+.9*c)+.30*w*w)[:,None]+np.stack([.45*X*q+.18*np.sin(1.9*w+tau*b)*q,.30*Y*q+.16*np.sin(2.3*w+tau*d)*q,.40*Z*q],1);wet=0*w;R[:,1]=np.maximum(R[:,1],.012)
        NM=unit(N+(1.1*q)[:,None]*np.stack([X,Y,Z],1));NM=unit(mix(NM,np.stack([.05*X,1+0*X,.05*Z],1),wet[:,None]));s.petals(R,0,size*P0['scale']*(.022+.018*e)*S(0.,.10,w)*on*S(.55,1.7,np.linalg.norm(R-np.asarray(s.eye,float),axis=1)),key+13,rpy=flora_face(NM,np.stack([Z,X,Y],1)+.01),bright=bright*mix(1.,.72,wet),spread=.08,metal=.22,close=True)[:,10]=.55
        if t>t1+.1:live=False
    if h is None and rows:
        idx=[i for i,g in enumerate(s.groups[0]) if g is not None and len(g) in (70,96) and (g[:,7]==0).all()][-2:]
        for i in idx:s.groups[0][i][:,3]*=grow*(1. if live else 0.)
    if not live and h is None:P0['k']=0.
    return live
def flora_face(N,T):
    import flora
    return flora.face(N,T)
def lying(s,t,key,c,r,n=620,scale=1.,bright=1.45,k=1.):
    """The petals before anything happens to them: the same ones which weave() will use."""
    (a,b,d,e,*_),(X,Y,Z,_)=seeds(n,key+1);s.petals(_lying(n,key+2,t,c,r),0,scale*(.021+.017*e)*1.10*k,key+3,rpy=flora_face(np.stack([.05*X,1+0*X,.05*Z],1),np.stack([Z,X,Y],1)+.01),bright=bright*.72,spread=.08,metal=.22,close=True)[:,10]=.55
def resize(h,k,c0,c1):
    """The same pose at another size: c0 goes to c1."""
    g=dict(h);c0,c1=np.asarray(c0,float),np.asarray(c1,float)
    for n in ('J','T','W'):g[n]=c1+k*(np.asarray(h[n])-c0)
    g['scale']=h['scale']*k;return g
