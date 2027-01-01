"""一掌故乡 | 小水头。Normal Python, outside Blender.
Two grids, two clocks. Disc values use c26's radial chart. Cloth is in mm,
x from the low point in the lip, y from 61 mm north of the dish centre.
No render, light, or picture of the lane enters the water computation.
"""
from pathlib import Path
import math, time, json, argparse
import numpy as np
from numba import njit
import cv2

ROOT = Path(__file__).resolve().parent
DATA = ROOT/'fen27'
cv2.setNumThreads(1)
FPS = 24
def sat(a,b,u):
    t=np.clip((u-a)/(b-a),0.,1.)
    return t*t*(3-2*t)

def grain(rng, X, nx, ny):
    h,w=X.shape
    m=rng.standard_normal((ny,nx),dtype='f')
    return cv2.resize(m,(w,h),interpolation=cv2.INTER_CUBIC)

def write(path,rgb):
    dat=np.rint(255*np.clip(rgb[::-1,:,::-1],0,1)).astype('uint8')
    cv2.imencode('.png',dat,[cv2.IMWRITE_PNG_COMPRESSION,2])[1].tofile(str(path))

def disc():
    out=DATA/'wan'
    out.mkdir(exist_ok=True,parents=True)
    old=ROOT/'fen26'/'shi_lv'/'f0095.png'
    src=cv2.imdecode(np.fromfile(str(old),'u1'),cv2.IMREAD_COLOR)[::-1,:,::-1]
    rho=-np.log(np.maximum(.001,1-src.astype('f')/255.))/1.4
    n=src.shape[0]
    j,i=np.indices((n,n),'f')
    x=(i+.5-n*.5)*(110.36/n)
    y=(j+.5-n*.5)*(110.36/n)
    r=np.hypot(x,y)
    # Continue the three settling strata. Transport in the interior is the
    # curl of a stream function, with a south-to-north pressure pulse added.
    rng=np.random.default_rng(2601)
    psi=grain(rng,x,10,10)*1.9+grain(rng,x,24,24)*.34+grain(rng,x,47,47)*.071
    psi*=sat(55.1,49,r)
    vy,vx=np.gradient(psi)
    ux,uy=-vy*n/110.36,vx*n/110.36
    # Old cells outside the meniscus cannot supply pigment on a backtrace.
    ratio=np.minimum(1.,54.99/(r+.0001))
    band=[cv2.remap(z,(i-n*.5)*ratio+n*.5,(j-n*.5)*ratio+n*.5,cv2.INTER_LINEAR)
          for z in np.moveaxis(rho,-1,0)]
    reach=(y-16)/38
    peak=np.exp(-((x-4.3)/(12+11*np.maximum(.0,1.-reach)))**2)
    taper=sat(4,35,y)
    inlet=np.exp(-((x-4.3)/6.7)**2)*sat(26,51,y)
    # Folded trajectories in the last couple of mm are retained by a
    # clamped MacCormack correction. The outlet is open after depinning.
    for frame in range(0,39):
        if frame:
            u=frame-.5
            q=float(.61*np.exp(-((u-8.8)/6.2)**2)+.17*sat(28,17,u))
            adv=q*peak*taper
            pull=1.08*sat(12,19,u)*sat(33,19,u)*inlet
            vx=ux*.28*math.exp(-u*.032)-(x-4.3)*(.023*adv+.071*pull)
            vy=uy*.32*math.exp(-u*.034)+adv+pull
            for k,mob in enumerate((1.22,1.,.70)):
                tx=(vx*(mob*n/110.36)).astype('f')
                ty=(vy*(mob*n/110.36)).astype('f')
                a=band[k]
                bx,by=i-tx,j-ty
                fwd=cv2.remap(a,bx,by,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                rev=cv2.remap(fwd,i+tx,j+ty,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                low=cv2.erode(fwd,None)
                high=cv2.dilate(fwd,None)
                band[k]=np.clip(fwd+.42*(a-rev),low,high)
            a,b,c=band
            band=[a*.961,b*.973+.039*a,c*.999+.027*b]
        write(out/f'f{frame:04d}.png',1-np.exp(-1.4*np.stack(band,-1)))
        if frame%10==0:print('disc',frame,flush=True)

# ---- Overdamped free film, flux in the two thread directions -----------------
# h in .08 mm units. Each cell accounts separately for clear water held by
# its pores, pigment snagged on a thread and wet mobile suspension. A ghost
# cell strip receives outflow beyond the picture. Each face is used once.
@njit(cache=True,fastmath=True)
def timestep(a,b,props,p,M,V,dt,ds,drain):
    h,w=a.shape[:2]
    for j in range(1,h-1):
        for i in range(1,w-1):
            d=a[j,i,0]
            if d<1.e-7:
                p[j,i]=0.
                M[j,i]=0.
                continue
            s=props[j,i,5]
            lap=a[j,i-1,0]+a[j,i+1,0]+a[j-1,i,0]+a[j+1,i,0]-4.*d
            p[j,i]=math.log1p(d)-.06*lap/(1.+d)-.18*(1.-s)*d/(.11+d)
            M[j,i]=ds*d/(d+.025)*(.55+.45*d/(d+.23))*(.91+.09*s)
    for j in range(1,h-1):
        for i in range(1,w-1):
            m=M[j,i]
            if m==0.:
                V[j,i,0]=V[j,i,1]=V[j,i,2]=V[j,i,3]=0.
                continue
            # Darcy gradient from the feed; the two mobilities remain tied to
            # fixed warp and weft bundles. Curvature smooths the swollen rim.
            x,y=props[j,i,0],props[j,i,1]
            u,v=props[j,i,2],props[j,i,3]
            d=p[j,i]
            L=max(0.,-x+u*(d-p[j,i-1]))
            R=max(0.,x+u*(d-p[j,i+1]))
            U=max(0.,y+v*(d-p[j+1,i]))
            B=max(0.,-y+v*(d-p[j-1,i]))
            m=min(m,.87/(L+R+U+B+1e-13))
            V[j,i,0],V[j,i,1],V[j,i,2],V[j,i,3]=L*m,R*m,U*m,B*m
            if i==1 or j==1 or j==h-2 or i==w-2:
                loss=m*((i==1)*L+(j==1)*B+(i==w-2)*R+(j==h-2)*U)
                drain[0]+=loss*a[j,i,0]
                drain[1]+=loss*a[j,i,1]
    for j in range(1,h-1):
        for i in range(1,w-1):
            if (not M[j,i] and not M[j,i+1] and not M[j,i-1]
                and not M[j+1,i] and not M[j-1,i]):
                b[j,i,0]=a[j,i,0]
                b[j,i,1]=a[j,i,1]
                continue
            f=1.-V[j,i,0]-V[j,i,1]-V[j,i,2]-V[j,i,3]
            l,r,t,z=V[j,i-1,1],V[j,i+1,0],V[j-1,i,2],V[j+1,i,3]
            for k in range(2):
                b[j,i,k]=f*a[j,i,k]+l*a[j,i-1,k]+r*a[j,i+1,k]+t*a[j-1,i,k]+z*a[j+1,i,k]
            d=b[j,i,0]
            s=props[j,i,5]
            pits=props[j,i,4]
            drink=min(d,(1.-s)*dt*(3.8+3.*pits)*d/(d+.037))
            s+=drink
            evap=min(d-drink,dt*.092*d/(d+.01))
            drain[2]+=evap
            d-=drink+evap
            b[j,i,0]=d
            props[j,i,5]=s
            # Wicking is slowest under the thick moving body. Thin margins
            # deposit fines first; subsequent flow scours only unbound silt.
            scour=min(.3,dt*.41*d/(.72+d))*props[j,i,6]
            catch=dt*(.38+1.35*pits)/(.16+d)+.65*drink/(d+drink+.0001)
            loose=b[j,i,1]+scour
            sink=loose*min(1.,catch)
            b[j,i,1]=loose-sink
            props[j,i,6]+=sink-scour
            props[j,i,7]+=dt*d/(.07+d)
            props[j,i,8]=max(props[j,i,8],d)
@njit(cache=True,fastmath=True)
def wick(P,tmp):
    h,w=tmp.shape
    for j in range(1,h-1):
        for i in range(1,w-1):
            s=P[j,i,5]
            dx=(i>1)*(P[j,i-1,5]-s)+(i<w-2)*(P[j,i+1,5]-s)
            dy=(j>1)*(P[j-1,i,5]-s)+(j<h-2)*(P[j+1,i,5]-s)
            tmp[j,i]=s+.076*dx+.147*dy
    P[1:-1,1:-1,5]=tmp[1:-1,1:-1]

def cloth():
    out=DATA/'si'
    out.mkdir(exist_ok=True,parents=True)
    # 6 cells/mm. The 0.06 mm sub-grid fibres are resolved by the material.
    dpm=6
    w,h=82*dpm,60*dpm
    j,i=np.indices((h,w),'f')
    x=(i+.5)/dpm-41
    y=(j+.5)/dpm-5
    rng=np.random.default_rng(27491)
    def n(a,b=None):return grain(rng,x,a,b or round(a*h/w))
    comb=n(254,12)
    cross=n(11,208)
    wrinkle=n(12,16)
    pocket=.63*n(24)+.41*n(68)+.34*n(121)+.26*n(273)
    pit=np.clip(.53+.22*pocket+.22*n(388)+.14*comb,.01,1.4)
    y0=2.05
    dist=np.hypot(x/.851,y-y0)
    feed=np.exp(-((x/2.20)**2+((y-y0)/1.04)**2)*1.14)
    feed*=1.+.13*comb
    feed/=feed.sum()
    wx=np.clip(1.+.109*wrinkle+.164*pocket+.179*cross+.076*n(20,36),.34,1.74)
    wy=np.clip(1.+.147*wrinkle+.170*pocket+.255*comb+.074*n(31,9),.32,1.87)
    path=1./np.sqrt(dist*dist+1.18)
    speed=52./(1.+dist*.022)
    head=speed*path
    vx=(x+.095*n(14)*dist+.9*n(34))*head*wx
    vy=(y-y0+.055*n(17)*dist+.78*n(26)+1.74)*head*wy
    vy=np.where(y<1.,np.maximum(vy,0.),vy)
    # As the source head falls, liquid retained in the sheet stalls. Keep
    # that history instead of rescaling the coverage for any output frame.
    props=np.zeros((h+2,w+2,9),'f')
    props[1:-1,1:-1,:5]=np.stack([vx,vy,19*wx,23*wy,pit],-1)
    props[1:-1,1:-1,5]=np.clip(.17+.056*wrinkle+.024*cross,.04,.32)
    before=props[:,:,5].sum(dtype='d')
    a=np.zeros((h+2,w+2,2),'f')
    b=np.zeros_like(a)
    P,M,T=np.zeros((3,h+2,w+2),'f')
    V=np.zeros((*M.shape,4),'f')
    sub=72
    dt=1/(24*sub)
    ledger=[]
    totals=np.zeros(2,'d')
    drain=np.zeros(3,'d')
    feed_slice=np.s_[1+int((y0+5-4)*dpm):1+int((y0+5+4)*dpm),1+w//2-54:1+w//2+54]
    nose=np.pad(feed,1)[feed_slice]
    for frame in range(100):
        if frame>=21:
            for idx in range(sub):
                f=frame-1+(idx+.5)/sub
                # The film falling from 16.7 mm takes about 1.4 frames.
                h0=sat(20.75,23.36,f)*sat(41.,26.5,f)
                q=(.635+.052*math.cos(.88*f))*h0
                # ml/s to volume units; two successive tongues of different load
                amount=1000*q*dpm*dpm*dt/.08
                fraction=.72+.25*math.sin(f*1.31)+.31*math.cos(f*.49)
                if amount:
                    a[feed_slice+(0,)]+=nose*amount
                    a[feed_slice+(1,)]+=nose*(amount*fraction)
                    totals+=np.array([amount,amount*fraction])*nose.sum()
                power=.022+.978*sat(63,38,f)
                timestep(a,b,props,P,M,V,dt,dt*dpm*power,drain)
                a,b=b,a
            wick(props,T)
        d=a[1:-1,1:-1,0]
        sus=a[1:-1,1:-1,1]
        wet,sed,exposure,peak=np.moveaxis(props[1:-1,1:-1,5:],-1,0)
        # Capillary halo, settled and suspended optical density, free surface.
        bound=np.maximum(0.,wet-.20)
        front=1.-np.exp(-(.76*bound+exposure*9.+2.4*d))
        color=1.-np.exp(-1.53*(sed+.59*sus))
        height=1.-np.exp(-.62*d)
        write(out/f'f{frame:04d}.png',np.stack([front,color,height],-1))
        err0=d.sum(dtype='d')+props[:,:,5].sum(dtype='d')-before+drain[0]+drain[2]-totals[0]
        err1=sus.sum(dtype='d')+sed.sum(dtype='d')+drain[1]-totals[1]
        wetmask=front>.56
        ledger.append([frame,round(float(totals[0]*.08/dpm**2),4),
                       round(float(err0/max(1,totals[0])),8),round(float(err1/max(1,totals[1])),8)])
        if frame in (22,25,28,32,36,40,45,50,55,60,65,75,99):
            print(frame,ledger[-1], 'extent', *(round(float(k),2) for k in
                 [x[wetmask].min(),x[wetmask].max(),y[wetmask].max()]),
                 'gate',round(float(front[207,269]),2),'bridge',round(float(front[125,170]),2),
                 'coverage',round(float(wetmask.mean()),3), flush=True)
    (DATA/'balance27.json').write_text(json.dumps(dict(
        units=['frame','supplied_mm3','water_relative_error','pigment_relative_error'],ledger=ledger),
        indent=1), encoding='utf8')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('bake',choices=['both','disc','cloth'],nargs='?',default='both')
    opt=p.parse_args()
    t=time.perf_counter()
    if opt.bake!='disc':cloth()
    if opt.bake!='cloth':disc()
    print('elapsed',round(time.perf_counter()-t,2))

