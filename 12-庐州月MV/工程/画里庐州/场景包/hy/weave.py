"""Pre-filtered over/under weave for the intact triangles. Linear RGB stores
local albedo, height and the fraction through which the lamp can be seen.
One texture period covers the entire patch, aligned with its physical grid."""
import os
from pathlib import Path
import numpy as np
from PIL import Image
import cv2
from silk_motion import SIDE,SPAN,smooth
cv2.setNumThreads(1)

def weave(folder,res=2016):
    rng=np.random.default_rng(96693)
    def noise(i,j):
        return cv2.resize(rng.standard_normal((i,j),dtype=np.float32),(res,res),interpolation=cv2.INTER_CUBIC)
    i=(np.arange(res,dtype='f')+.5)*SIDE/res-SIDE/2
    X=i[None,:]; Z=-i[:,None]
    rad=np.hypot(X,Z)
    wear=smooth(65,36,rad)*np.clip(.68+.22*noise(11,11)+.12*noise(27,27),0,1.)
    def bundle(a,warp):
        def n(i,j):return noise(j,i) if warp else noise(i,j)
        # uneven slubs, occasional paired or missing filaments, flat wet threads
        x=a+.041*n(65,8)+.025*n(150,28)+.010*n(236,170)
        ix=np.floor(x+.5)
        d=x-ix
        wid=.44-.086*wear+.048*n(145,8)+.047*n(124,32)+.014*n(146,100)
        wid=np.clip(wid-.10*smooth(.88,1.8,n(144,10))*wear,.205,.515)
        q=np.abs(d)/wid
        alpha=smooth(1.14,.83,q)
        fiber=.025*n(680,30)+.028*n(660,160)+.018*np.cos(2*np.pi*(x*5.2+.19*n(105,43)))
        return ix,alpha,np.sqrt(np.maximum(1.001-q*q,0.0)),fiber+.052*n(145,8)+.025*n(110,28)
    ix,ax,hx,fx=bundle(X,True)
    iz,az,hz,fz=bundle(Z,False)
    over=((ix+iz)%2).astype('f')
    gaps=(1-ax)*(1-az)
    # At each crossing the top bundle carries the specular ribbon.
    tx=ax*(1-az*(1-over)); tz=az*(1-ax*over)
    height=tx*(.25+hx*.39+over*az*.19+.9*fx)+tz*(.23+hz*.37+(1-over)*ax*.2+.9*fz)
    wet=.42*noise(16,8)+.26*noise(38,14)+.18*noise(78,22)+.13*noise(165,60)
    tone=tx*(.40+.32*hx+fx)+tz*(.39+.30*hz+fz)+.08*gaps
    tone+=.028*wet+.033*noise(520,490)+.017*noise(res,res)
    height+=.067*wet+.031*noise(520,520)
    # Directional light around the small hollows. The lamp is modulated
    # independently, on the reverse face, during the shot.
    gleam=gaps*np.clip(.54+.41*noise(16,19)+.30*noise(145,144),.03,1.04)+.017*(1-ax*az)
    field=np.stack([tone,height,gleam],-1)
    Image.fromarray(np.uint8(np.clip(field*255+.5,0,255))).save(Path(folder)/'weave.png',compress_level=3)
if __name__=='__main__':
    weave(Path(__file__).resolve().parent)
