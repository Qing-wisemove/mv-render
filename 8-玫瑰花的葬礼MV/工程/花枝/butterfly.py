"""What blue becomes when it lets go. A butterfly is four petals on one hinge."""
from wind import *
from flora import face,unit,code_
def flock(s,P,F,size,key,hue=-.01,bright=1.55,t=None,rate=1.,under=False,open_=None):
    """P places (n,3), F headings (n,3), size (n) or number: half the span in metres."""
    P=np.asarray(P,float);n=len(P);t=s.t if t is None else t;(a,b,c,d,e,f,g,h,i,j),(X,Y,Z,W)=seeds(n,key);size=np.broadcast_to(np.asarray(size,float),(n,))
    F=unit(np.asarray(F,float)+.10*np.stack([X,Y,Z],1));see=unit((np.asarray(s.eye,float)*(1,-1 if under else 1,1))-P);U=unit(V(0.,1.,0.)+.95*see+.25*np.stack([Y,0*Y,X],1));U=unit(U-(U*F).sum(1)[:,None]*F);S0=np.cross(F,U)          # they bank a little towards us, so that the wings are seen
    ph=tau*a+rate*(7.5+3.5*b)*t;q=.5+.5*np.sin(ph);glidez=S(.35,.75,np.sin(.9*t*rate+tau*c));w=mix(.10+1.22*q,.34+.10*np.sin(ph*.3),glidez) if open_ is None else np.broadcast_to(open_,(n,))      # wings beat, then rest and glide
    P=P+U*(size*.16*np.cos(ph)*(1-glidez))[:,None];R=[]
    for sd in (-1,1):
        side=S0*sd*np.cos(w)[:,None]+U*np.sin(w)[:,None];N=np.cross(F,side)*sd
        for fore,back,l,wd in ((.62,.0,.62,.74),(-.60,-.10,.46,.86)):
            T=unit(side*.84+F*fore);C=P+T*(size*l*.94)[:,None]+F*(size*back)[:,None];az,el,ro=face(N,T);g=np.empty((n,12),'f');g[:,:3]=C;g[:,3]=size*l;g[:,4]=az;g[:,5]=el;g[:,6]=ro;g[:,7]=hue;g[:,8]=e;g[:,9]=bright*(.80+.35*j)*(1. if fore>0 else .82);g[:,10]=code_(wd);g[:,11]=2.6;R.append(g)
    az,el,ro=face(U,F);g=np.empty((n,12),'f');g[:,:3]=P;g[:,3]=size*.34;g[:,4]=az;g[:,5]=el;g[:,6]=ro;g[:,7]=hue;g[:,8]=e;g[:,9]=.30*bright;g[:,10]=code_(.16);g[:,11]=2.6;R.append(g)
    R=np.concatenate(R);R=R[R[:,3]>1e-4]
    if under:
        if getattr(s,'under',None) is None:s.under=[]
        s.under.append(R)
    else:s.groups[0].append(R)
    return R
def turn_into(s,A,P,F,size,key,k,hue=-.01,bright=1.55,t=None):
    """k 0..1 per creature: a loose petal at A folds in the middle, becomes two wings, then four, and flies to P."""
    k=np.broadcast_to(np.asarray(k,float),(len(P),));m=S(0.,1.,k);Q=mix(np.asarray(A,float),np.asarray(P,float),m[:,None]);return flock(s,Q,F,np.asarray(size)*S(.05,.45,k),key,hue,bright,t,rate=1.)
