"""Bake board data for c26. Red = early/late wood, green = microrelief,
blue = wear of the wax. Coordinates in the plane of the desk, in metres.
No lights, shadows or photographic images are baked into the map.
"""
from pathlib import Path
import numpy as np
from scipy.ndimage import map_coordinates
from PIL import Image

def board():
    rng=np.random.default_rng(35209)
    W,H=2560,1600
    y,x=np.mgrid[0:H,0:W].astype('f')
    x=(x+.5)*(.512/W)-.256
    y=(y+.5)*(.32/H)-.16
    def grain(px,py,X=x,Y=y):
        # A generator of continuous, aperiodic fields at a given scale.
        a,b=.001*px,.001*py
        lattice=rng.standard_normal((int(.38/b)+6,int(.56/a)+6),dtype='f')
        return map_coordinates(lattice,[Y/b+.19/b+2,X/a+.28/a+2],
                               order=1 if py<.75 else 3,mode='reflect')
    xx=x+np.where(y>.048,.087,np.where(y<-.104,-.09,.008))
    yy=y+np.where(y>.048,.032,np.where(y<-.104,-.065,0.))
    bend=.00156*grain(58,24,xx,yy)+.00033*grain(15,7,xx,yy)
    knots=np.zeros_like(x)
    for X,Y,A,B in [(-.169,.019,.021,.008),(.149,-.059,.031,.0065),(.004,.092,.027,.0092),(-.099,-.129,.012,.005)]:
        dx=(x-X)/A;dy=(y-Y)/B
        r2=dx*dx+dy*dy
        bend-=.61*B*dy*np.exp(-.71*r2)
        knots+=np.exp(-3*r2)*.25+np.exp(-1.55*r2)*(.5+.5*np.sin(23*np.sqrt(r2)))*.20
    v=yy+bend+.000082*grain(5.,2.8,xx,yy)
    slow=grain(79,14,xx,v)
    wax=grain(61,27)
    pores=grain(4.8,.30,xx,v)
    fibre=grain(24,.73,xx,v)
    brash=grain(27,2.7,xx,v)
    # Off-centre cut across a gently bending trunk, catching annual rings.
    phase=1170*(np.sqrt((v+.023)**2+(.017+.036*xx+.0021*slow)**2))+.73*brash
    late=(.5+.5*np.cos(phase))**6
    pits=np.clip((pores-.62)*1.32,0.,1.)*np.clip(fibre+.74,0,1)
    figure=.504+.056*slow+.035*brash+.05*fibre+.026*pores-.092*late-.143*pits-knots
    relief=.495+.053*fibre+.084*pores-.065*late-.21*pits-.5*knots
    rough=.486+.066*wax+.021*slow+.095*pits-.026*pores
    # Two broken tidelines from wet objects. The end grain drinks the water
    # more readily than the broad polished surfaces.
    roughen=grain(2,1.3)
    for X,Y,R in [(.031,.09,.030),(-.155,-.033,.0225),(.14,-.046,.027)]:
        d=np.hypot(x-X,y-Y)-R+.00028*roughen
        stain=np.exp(-(d/.00093)**2)*np.clip(.49+.52*brash+.18*roughen,0.,1.)
        figure-=.152*stain;rough+=.134*stain
    # Dry nicks left by the ferrule, long gouges, and the occasional
    # cross-grain cut. Vary width and exposure along their length.
    for i in range(780):
        X,Y=rng.uniform(-.25,.25),rng.uniform(-.15,.15)
        angle=rng.normal(0,.048) if rng.random()<.90 else rng.uniform(-1.4,1.4)
        length=.003+rng.exponential(.009)
        w=rng.uniform(.000065,.00023)
        k=rng.uniform(-.24,.26)
        c,s=np.cos(angle),np.sin(angle)
        rx=abs(length*c)*.53+.001;ry=abs(length*s)*.53+.001
        x0=max(0,int((X-rx+.256)*5000));x1=min(W,int((X+rx+.256)*5000))
        y0=max(0,int((Y-ry+.16)*5000));y1=min(H,int((Y+ry+.16)*5000))
        sl=np.s_[y0:y1,x0:x1]
        a=x[sl]-X;b=y[sl]-Y;u=2*(a*c+b*s)/length
        t=(b*c-a*s)/w+.16*roughen[sl]
        g=np.exp(-t*t)*np.clip(1-u*u,0,1)
        figure[sl]+=k*g;relief[sl]-=.3*g;rough[sl]+=.063*g
    data=np.stack([figure,relief,rough],axis=-1)
    path=Path(__file__).resolve().parent/'fen26'
    path.mkdir(exist_ok=True)
    Image.fromarray(np.round(np.clip(data[::-1],0.,1.)*255).astype('u1')).save(path/'old_elm.png',compress_level=3)

if __name__=='__main__': board()

