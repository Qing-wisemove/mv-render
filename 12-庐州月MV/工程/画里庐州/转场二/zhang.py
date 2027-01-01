"""一笔四季: what the brush has not reached is bare silk; behind it first the drawn lines, then thin washes, then colour soaking in, then the living place.
grow(a, g, t, brush rgba); g = three planes: how far along the river a point lies, and two noises that belong to the ground itself, so nothing swims."""
import numpy as np
from mo import *
LEN=126.;tip=lambda t:-6.+LEN*(.10*min(t,15.)/15.+.90*(min(t,15.3)/15.3)**1.02)
def grow(a,g,t,br=None):
    H,W,_=a.shape;age=g[...,0];n1=(g[...,1]-.5)*5.;n2=(g[...,2]-.5)*5.;far=age>.985;d=np.where(far,-99.,tip(t)-(age*(LEN+60.)-20.));e_=.55*n1+.25*n2
    ln=ss(-.3,1.6,d+.25*n2);ws=ss(1.2,5.2,d+e_);col=ss(4.2,12.5,d+e_*1.6);s,m,f,gg=silk(H,W);li,wa=ink(a);li=G(li,.45*H/720)
    dd=1-(1-np.clip(wa*.50*ws,0,.9))*(1-np.clip(li*.92*ln*(1-.35*col),0,.95));p=s*(1-dd[...,None])+INK*dd[...,None];lum=(a@L_)[...,None];pig=s*np.clip(a/(lum+.10)*.66+.34,0,1.5)*np.clip(.36+.95*lum,0,1.12);h1=ss(0,.6,col)[...,None];h2=ss(.35,1.,col)[...,None];q=pig*(1-.42*dd[...,None])+INK*.42*dd[...,None];x=(p*(1-h1)+q*h1)*(1-h2)+a*h2
    edge=np.clip(col*(1-col)*4,0,1)**3*.07;x=x*(1-edge[...,None])
    if br is not None:al=br[...,3:];x=x*(1-al)+br[...,:3]*al
    return np.clip(x,0,1)
