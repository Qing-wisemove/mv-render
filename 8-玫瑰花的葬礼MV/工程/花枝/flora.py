"""Blue is the stem and the leaves, red is the bloom. Built from ordinary petals."""
from wind import *
import corolla
UP=V(0.,1.,0.)
def unit(a):
    a=np.atleast_2d(a);return a/np.maximum(1.e-9,np.linalg.norm(a,axis=1))[:,None]
def face(N,T):
    """Euler angles which put the petal normal on N and its lip towards T."""
    N=unit(N);T=unit(T-(T*N).sum(1)[:,None]*N)
    az=np.arctan2(N[:,0],N[:,2]);el=np.arcsin(np.clip(N[:,1],-1.,1.))
    ax=np.stack((np.cos(az),np.zeros(len(N)),-np.sin(az)),1);ay=np.cross(N,ax)
    return az,el,np.arctan2(-(T*ax).sum(1),(T*ay).sum(1))
def frame(pts,u):
    P=curve(u,*pts);D=unit(curve(np.minimum(1.,u+.004),*pts)-curve(np.maximum(0.,u-.004),*pts))
    X=unit(np.cross(D,V(.13,.05,1.)));return P,D,X,np.cross(D,X)
def topple(g,k,yaw):
    """Swing ordered petals from their place in the flower until each lies flat, lip pointing to yaw."""
    q=corolla.rows(g);psi=.35+1.05*q;k=np.asarray(k)[:,None]
    th,ph,ro=g[:,4],g[:,5],g[:,6]
    a=np.stack([np.cos(th),0*th,-np.sin(th)],1);bb=np.stack([-np.sin(ph)*np.sin(th),np.cos(ph),-np.sin(ph)*np.cos(th)],1)
    N0=np.cross(a,bb);E0=a*np.cos(ro)[:,None]+bb*np.sin(ro)[:,None]
    H=np.stack([np.cos(yaw),0*yaw,np.sin(yaw)],1)
    N1=H*np.cos(psi)[:,None]+UP*np.sin(psi)[:,None];E1=H*np.sin(psi)[:,None]-UP*np.cos(psi)[:,None]
    N=unit(mix(N0,N1,k));E=mix(E0,E1,k);E=unit(E-(E*N).sum(1)[:,None]*N)
    az=np.arctan2(N[:,0],N[:,2]);el=np.arcsin(np.clip(N[:,1],-1,1))
    a=np.stack([np.cos(az),0*az,-np.sin(az)],1);bb=np.cross(N,a)
    g[:,4],g[:,5],g[:,6]=az,el,np.arctan2((E*bb).sum(1),(E*a).sum(1))
def lay(s,P,N,T,col,size,key,bright=1.):
    g=s.petals(P,col,size,key,rpy=face(N,T),bright=bright,spread=.12,metal=.34,close=True)
    return g
def code_(w,wrap=0.):return -(61.+64*round(min(1.,max(0.,w))*63)+4096*round(wrap*1024))
def stalk(s,pts,r=.03,grow=1.,n=74,key=610,col=0,bright=.60):
    """Long petals wrap a curve and overlap upwards. grow sends the tip up from the root."""
    if grow<=.001:return
    n=min(n,74);u=(np.arange(n)+.5)/n
    P,D,X,Y=frame(pts,u);th=np.arange(n)*2.39996
    R=np.cos(th)[:,None]*X+np.sin(th)[:,None]*Y
    H=np.linalg.norm(np.diff(curve(np.linspace(0,1,30),*pts),axis=0),axis=1).sum()
    w=r*(1.12-.34*u);k=S(0.,.07,grow*1.07-u);l=max(2.6*H/n,r*3.2)
    g=lay(s,P+R*(w*(1.+1.6*(1.-k)))[:,None],R,D+.02*R,col,l*k,key,bright)
    g[:,3]=l*k;g[:,10]=code_(min(1.,1.55*r/l),max(.02,.92*r/l));g[:,11]=3.
def leaflet(s,root,along,up,length,key,k=1.,col=0,n=0,bright=.95):
    """A smooth leaf: two long petals meet at the midrib, a third closes the tip."""
    if k<=.001:return
    along=unit(along)[0];up=unit(up-np.dot(up,along)*along)[0];side=np.cross(up,along)
    P=[];T=[];N=[];Z=[]
    for g,a,l,o in ((-1,.47,.50,.115),(1,.47,.50,.115),(0,.62,.42,0.)):
        P.append(root+along*length*a*k+side*g*o*length*k+up*(.012*length*(g==0)));T.append(along-side*g*.16);N.append(up+side*g*.42);Z.append(l*length*k)
    q=lay(s,np.array(P),np.array(N),np.array(T),col,np.array(Z),key,bright*1.35)
    q[:,3]=Z;q[:,10]=code_(.50);q[:,11]=3.
def spray(s,root,out,length,key,k=1.,col=0):
    """A compound rose leaf: three leaflets on a short petiole."""
    out=unit(out)[0];side=unit(np.cross(UP,out))[0]
    end=root+out*length*.55+UP*.07*length
    stalk(s,(root,mix(root,end,.5)+UP*.05*length,end),.0105*length/.30,S(0.,.35,k),40,key+7,col)
    K=S(.25,1.,k)
    leaflet(s,end,out+UP*.10,UP*.75+V(0.,0.,.75),length*.72,key,K,col)
    for j,g in enumerate((-1,1)):
        leaflet(s,root+out*length*.33+UP*.05*length,out*.45+side*g*.8+UP*(.12-.28*g),UP*.75+V(0.,0.,.75),length*.56,key+2+2*j,K,col)
def stand(s,root,head,r=1.,grow=1.,leaves=1.,wood=4.,bloom=1.,opened=1.,turn=0.,lean=None,key=81,red=1,blue=0,n=340,bow=.12,pts=None):
    """The whole flower. Returns the seat and axis of the bloom, so loose petals can find it."""
    root=np.asarray(root,float);head=np.asarray(head,float);H=np.linalg.norm(head-root)
    c1=root+UP*H*.42+V(-bow*H,0.,.03*H);c2=head-UP*H*.30+V(bow*.7*H,0.,0.)
    if pts is None:pts=(root,c1,c2,head)
    else:root,c1,c2,head=(np.asarray(v,float) for v in pts)
    axis=unit(head-c2)[0]
    if lean is not None:axis=unit(axis+np.asarray(lean))[0]
    stalk(s,pts,.028*r,grow,col=wood,bright=1.15)
    for j,(u,a) in enumerate(((.30,2.75),(.66,2.95))):
        P=curve(u,*pts)
        spray(s,P,V(cos(a),.30,sin(a)),(1.42-.2*j)*r,640+20*j,S(u,u+.28,grow*1.28)*leaves)
    k=S(.86,1.,grow)
    if k>0:
        a=np.arange(5)*tau/5+turn;X=unit(np.cross(axis,V(.13,.05,1.)))[0];Y=np.cross(axis,X)
        R=np.cos(a)[:,None]*X+np.sin(a)[:,None]*Y
        lay(s,head+R*.15*r-axis*.03*r,-R*.5-axis,R-.55*axis,blue,np.full(5,.20*r*k),690,.95)
    if bloom>0:s.rose(head,red,r*bloom,axis,turn=turn,openness=opened,key=key,n=n)
    return head,axis
