"""Watercolour flow bake for c26. Run with a normal Python, not bpy.
Units inside the solver: one radius, one film frame. Rows run from -y to +y.
Each RGB PNG stores three optical masses, surface to bed. No beauty passes.
"""
from math import sin, cos, exp, pi
from pathlib import Path
import numpy as np

N = 96
ROOT = Path(__file__).resolve().parent
# centre in metres, radius at the outside of the lip, height scale
DISH = [(0.,0.,.059,1.), (.108,.029,.048,.89), (-.106,-.019,.041,.79),
        (-.078,.068,.040,.78), (.081,-.071,.041,.77)]
# A pinch breaks apart on the way down. Impact frame, x,y, lateral standard
# deviations, mass coefficient, angle. Grain paths in c26 use these too.
DROPS = [
    [(4.2,-.27,-.065,.086,.048,1.12,-.28),
     (6.3,-.214,-.116,.066,.038,.82,.51),
     (7.5,-.375,.046,.034,.024,.41,-.23),
     (9.8,-.143,-.040,.102,.045,1.06,.31),
     (11.1,-.113,.086,.053,.042,.76,-.76),
     (13.0,-.010,.034,.069,.038,.86,-.63),
     (14.6,.123,-.052,.097,.050,1.25,-.49),
     (16.8,.219,-.090,.061,.045,.93,.76),
     (18.4,.287,-.015,.045,.033,.67,1.39),
     (19.2,.383,.065,.033,.022,.44,-.35),
     (22.1,.260,-.147,.073,.041,.87,.65),
     (24.7,.117,-.214,.080,.040,.93,.34),
     (26.6,.008,-.255,.085,.036,.98,-.29),
     (29.3,-.114,-.22,.056,.041,.51,.52),
     (34.5,-.089,-.115,.083,.037,.64,.37),
     (38.0,.037,-.087,.059,.042,.55,.71)],
    [(16.6,-.396,.096,.073,.033,1.02,-.40),
     (18.5,-.308,.067,.093,.035,1.10,-.39),
     (20.2,-.196,-.023,.082,.045,1.23,-.65),
     (22.0,-.097,-.097,.073,.033,.90,-.13),
     (23.3,.035,-.101,.061,.036,.86,.24),
     (24.9,.139,-.05,.091,.036,1.17,.59),
     (27.7,.240,.052,.073,.044,.94,.36),
     (30.1,.382,.077,.093,.035,.95,-.19),
     (32.7,.414,.002,.056,.022,.49,-.29)],
    [(30.3,.113,.074,.063,.044,.88,.1),
     (32.5,.078,.028,.068,.047,1.,.86),
     (34.5,-.034,-.045,.064,.039,.75,.55),
     (37.2,-.171,-.079,.047,.025,.39,-.19)]]
PIG = ('shi_lv','shi_qing','teng_huang')

if __name__ == '__main__':
    import argparse, time, os
    from PIL import Image
    from numba import njit
    from scipy.ndimage import gaussian_filter, map_coordinates
    nj = njit(fastmath=True, cache=True, nogil=True)

    @nj
    def sample(a,x,y):
        x = min(max(0.,x),a.shape[1]-1.00001)
        y = min(max(0.,y),a.shape[0]-1.00001)
        i,j=int(x),int(y)
        l,b=x-i,y-j
        return (a[j,i]*(1-l)+a[j,i+1]*l)*(1-b)+(a[j+1,i]*(1-l)+a[j+1,i+1]*l)*b

    @nj
    def step(u,v,pr,fluid,rhs,omega,uv0,rho,imp,dt,which,age):
        """Staggered grid (u on west, v on south faces). Advect momentum,
        force it with the dense underflow, then project inside the wet disc.
        Slip at the wall, no through-flow. pr is warm-started across steps.
        """
        n=pr.shape[0]
        h=2./(n-4)
        iu,iv=uv0[0],uv0[1]
        for j in range(1,n-1):
            for i in range(1,n-1):
                omega[j,i]=.5*(v[j,i+1]-v[j,i-1]-u[j+1,i]+u[j-1,i])
        for j in range(2,n-2):
            y=(j+.5-n*.5)*h
            for i in range(2,n-2):
                if not fluid[j,i]: continue
                x=(i+.5-n*.5)*h
                a,b=u[j,i],v[j,i]
                vv=(b+v[j,i-1]+v[j+1,i]+v[j+1,i-1])*.25
                uu=(a+u[j-1,i]+u[j,i+1]+u[j-1,i+1])*.25
                au=sample(u,i-dt*a,j-dt*vv)
                av=sample(v,i-dt*uu,j-dt*b)
                # Confinement counters damping of small rolled-up eddies.
                wx=abs(omega[j,i+1])-abs(omega[j,i-1])
                wy=abs(omega[j+1,i])-abs(omega[j-1,i])
                cf=.235*omega[j,i]/(wx*wx+wy*wy+1e-7)**.5
                d=rho[j,i]
                g=(d/(.55+d))*(.0035 if which==0 else .0026)/h
                # Reduced gravity runs down the sides of a spreading mound.
                # The first pinch enters obliquely, the second nearly sideways.
                if which==0:
                    gx,gy=(x+.09)*1.18,(y+.15)*1.53+.085
                elif which==1:
                    gx,gy=(x+.16)*1.6+.28,(y-.025)*.72
                else:
                    gx,gy=x-.15,y-.09
                norm=1./(.06+gx*gx+gy*gy)**.5
                du=wy*cf+g*gx*norm+imp[0,j,i]
                dv=-wx*cf+g*gy*norm+imp[1,j,i]
                drag=.024+.025*max(0.,min(1.,(age-42)/48))
                if fluid[j,i-1]: iu[j,i]=(au+du*dt)/(1+dt*drag)
                if fluid[j-1,i]: iv[j,i]=(av+dv*dt)/(1+dt*drag)
        u[:,:]=iu
        v[:,:]=iv
        for j in range(1,n-1):
            for i in range(1,n-1):
                rhs[j,i]=u[j,i+1]-u[j,i]+v[j+1,i]-v[j,i]
        # Poisson solve with overrelaxation and a Neumann boundary at glass.
        for it in range(18):
            for j in range(2,n-2):
                for i in range(2,n-2):
                    k=fluid[j,i]
                    if k:
                        q=(pr[j,i-1]+pr[j,i+1]+pr[j-1,i]+pr[j+1,i]-rhs[j,i])/k
                        pr[j,i]+=1.76*(q-pr[j,i])
        for j in range(2,n-2):
            for i in range(2,n-2):
                if fluid[j,i]:
                    if fluid[j,i-1]: u[j,i]-=pr[j,i]-pr[j,i-1]
                    if fluid[j-1,i]: v[j,i]-=pr[j,i]-pr[j-1,i]

    @nj
    def carriers(u,v,vel,age,which,dt):
        # Depth-dependent divergent part. A vertical jet fans out under
        # the free surface, entraining clean water in the return current.
        # The zero at the wall also prevents loss of mass through the rim.
        n=u.shape[0]; h=2./(n-4)
        if which==0:
            q=.0102*(1-exp(-max(age,0)/4.))*exp(-max(0.,age-38)*.022)
        elif which==1:
            q=.0044*(1-exp(-max(age,0)/3.))*exp(-max(0.,age-20)*.047)
        else:
            q=.0033*(1-exp(-max(age,0)/4.))*exp(-max(0.,age-12)*.065)
        for j in range(1,n-1):
            y=(j+.5-n*.5)*h
            for i in range(1,n-1):
                x=(i+.5-n*.5)*h
                dr=max(0.,1.-x*x-y*y)
                # An oval footprint follows the moving source of the pinch.
                dx=x+.16*exp(-age*.056)-.038*sin(.094*age)
                dy=y+.084-.056*sin(.083*age+.6)
                if which==1:
                    dx=x+.19-.012*min(21.,age)
                    dy=y+.076*cos(6*x)
                elif which==2:
                    dx=x-.046;dy=y-.027
                w=q*min(1.,dr*4.2)/(.12+dx*dx+dy*dy)
                au=.5*(u[j,i]+u[j,i+1])*h
                av=.5*(v[j,i]+v[j+1,i])*h
                for z in range(3):
                    shear=(.44,.89,1.06)[z]
                    fan=(-.12,.68,1.24)[z]
                    twist=(.0031,-.0015,.0026)[z]*min(1.,dr*5)
                    vx=shear*au+w*fan*dx*(1.25 if which==1 else .97)-dy*twist
                    vy=shear*av+w*fan*dy*(.54 if which==1 else 1.07)+dx*twist
                    vel[z,0,j,i]=dt*vx
                    vel[z,1,j,i]=dt*vy

    @nj
    def warp(a,tmp,out,vel,mask,sgn):
        # Bounded MacCormack correction, with a midpoint backtrace.
        n=a.shape[0]; k=(vel.shape[1]-4)/n
        for j in range(n):
            y=(j+.5)*k+1.5
            for i in range(n):
                if mask[j,i]==0: continue
                x=(i+.5)*k+1.5
                u=sample(vel[0],x,y)
                v=sample(vel[1],x,y)
                xx=x-(vel.shape[1]-4)*.25*u
                yy=y-(vel.shape[1]-4)*.25*v
                tx=i-n*.5*sample(vel[0],xx,yy)
                ty=j-n*.5*sample(vel[1],xx,yy)
                tmp[j,i]=sample(a,tx,ty)
                if sgn>0:
                    a0=max(0,min(n-2,int(tx)))
                    b0=max(0,min(n-2,int(ty)))
                    p=a[b0,a0]; q=a[b0,a0+1]; r=a[b0+1,a0]; s=a[b0+1,a0+1]
                    out[0,j,i]=min(p,q,r,s)
                    out[1,j,i]=max(p,q,r,s)
        if sgn>0:
            for j in range(n):
                y=(j+.5)*k+1.5
                for i in range(n):
                    if mask[j,i]==0:continue
                    x=(i+.5)*k+1.5
                    bx=i+n*.5*sample(vel[0],x,y)
                    by=j+n*.5*sample(vel[1],x,y)
                    val=tmp[j,i]+.46*(a[j,i]-sample(tmp,bx,by))
                    a[j,i]=max(out[0,j,i],min(out[1,j,i],val))

    @nj
    def sink(mass,doses,mask,dt):
        # Rate equations for sinking flocs. A small coarse fraction is already
        # at mid depth when the finest dust is first caught by the surface.
        n=mask.shape[0]
        for j in range(n):
            for i in range(n):
                if mask[j,i]==0:continue
                dose=doses[j,i]*dt
                a,b,c=mass[0,j,i],mass[1,j,i],mass[2,j,i]
                ab=dt*.042*a;bc=dt*.029*b
                mass[0,j,i]=a+.77*dose-ab
                mass[1,j,i]=b+.23*dose+ab-bc
                mass[2,j,i]=c+bc-.002*dt*c

    def coords(n,pad=0):
        return np.meshgrid(((np.arange(n,dtype='f')+.5)-n/2)*(2/(n-2*pad)),
                           ((np.arange(n,dtype='f')+.5)-n/2)*(2/(n-2*pad)))
    def bake(which,res,folder,end,sub):
        start=time.perf_counter()
        path=folder/PIG[which];path.mkdir(exist_ok=True,parents=True)
        n=[212,148,108][which];h=2/(n-4)
        x,y=coords(n,2); X,Y=coords(res)
        mask=(X*X+Y*Y<=1).astype('i1')
        wet=(x*x+y*y<=1).astype('i1')
        fluid=wet*sum(np.roll(wet,i,axis=k) for i in [-1,1] for k in [0,1])
        zeros=lambda *s:np.zeros(s,dtype='f')
        u,v,pr,rhs,omega=zeros(5,n,n)
        vel=zeros(3,2,n,n);old=zeros(2,n,n);imp=zeros(2,n,n)
        mass=zeros(3,res,res);doses=zeros(res,res);tmp=zeros(res,res);limits=zeros(2,res,res)
        rng=np.random.default_rng(831+which)
        # A gentle residual stirring, divergence free after projection.
        for count in range(48):
            xx,yy=rng.uniform(-1.,1.,2)
            a,b=x-xx,y-yy
            w=rng.uniform(.04,.36)
            k=np.exp(-(a*a+b*b)/w**2)*(rng.normal()*.006/(h*w))
            u-=k*b;v+=k*a
        u*=wet*np.roll(wet,1,axis=1);v*=wet*np.roll(wet,1,axis=0)
        src=[]
        for t,px,py,sx,sy,q,ang in DROPS[which]:
            # Inhomogeneous little grains landing in a broken streak.
            i,j=round((px+1)*res*.5),round((py+1)*res*.5)
            rr=int(.20*res); sl=np.s_[j-rr:j+rr,i-rr:i+rr]
            a,b=X[sl]-px,Y[sl]-py
            dx=(a*cos(ang)+b*sin(ang))/sx;dy=(b*cos(ang)-a*sin(ang))/sy
            den=.18*np.exp(-.5*(dx*dx+dy*dy))
            for _ in range(46):
                da,db=rng.normal(0,1.10,2);sig=rng.uniform(.082,.40)
                den+=rng.uniform(.26,1.24)*np.exp(-((dx-da)**2+(dy-db)**2)/sig**2)
            a,b=x-px,y-py
            spin=rng.uniform(-.62,.62)
            f=np.exp(-(a*a+b*b)/(.10+sx)**2)*(.003/h)
            push=np.array([(cos(ang)*.4-spin*b*12)*f,(sin(ang)*.6+.73+spin*a*12)*f])
            # Small counter-rotating wakes below the separate agglomerates.
            for _ in range(22):
                da,db=rng.normal(0,.103,2)
                aa,bb=a-da,b-db
                wid=rng.uniform(.019,.11)
                k=(.015 if which==0 else .006)*rng.normal()/(h*wid)
                z=k*np.exp(-(aa*aa+bb*bb)/wid**2)
                push[0]-=bb*z;push[1]+=aa*z
            src.append((t,sl,den*q,push))
        lookup=np.stack([(y+1)*res*.5-.5,(x+1)*res*.5-.5])
        # Fine fraction spreads near the foot of the bowl by turbulent
        # diffusion. Normalize the kernel on the wet side of the boundary.
        silt=zeros(n,n)
        sigma=.049/h
        bnd=np.maximum(.01,gaussian_filter(wet.astype('f'),sigma))
        uv=np.stack([Y/h+(n-1)*.5,X/h+(n-1)*.5])
        first=int(src[0][0])-1
        for frame in range(end):
            if frame>=first:
                for substep in range(sub):
                    f=frame+(substep+.5)/sub-.5;dt=1./sub
                    age=max(0.,f-first)
                    imp.fill(0);doses.fill(0)
                    for t,sl,den,push in src:
                        if abs(t-f)<2.55:
                            amp=exp(-.5*((t-f)/.79)**2)*.50
                            doses[sl]+=amp*den
                            imp+=amp*push
                    rho=map_coordinates(mass[0]+mass[1]+.50*mass[2],lookup,order=1)
                    if which==0:
                        silt=wet*gaussian_filter(silt+.017*dt*rho,sigma)/bnd
                    step(u,v,pr,fluid,rhs,omega,old,rho,imp,dt,which,age)
                    carriers(u,v,vel,age,which,dt)
                    for z in range(3):
                        warp(mass[z],tmp,limits,vel[z],mask,1)
                    sink(mass,doses,mask,dt)
            rgb=np.stack([gaussian_filter(a,s*res/700) for a,s in zip(mass,[.33,.56,.98])],axis=-1)
            if which==0:
                rgb[:,:,2]+=map_coordinates(silt,uv,order=1)*mask
            # Exponential encoding gives very fine steps in clear water.
            img=np.round(255*(1-np.exp(-rgb*1.4))).astype('u1')
            Image.fromarray(img[::-1]).save(path/f'f{frame:04d}.png',compress_level=2)
            if frame%16==15 or frame==end-1:
                total=rgb.sum(axis=-1)[mask>0]
                print(PIG[which],frame,'%.2fs'%(time.perf_counter()-start),
                      'p01/25/50/95,max',np.round(np.percentile(total,[1,25,50,95,100]),3),
                      'v_max %.4f'%(np.hypot(u,v).max()*h),flush=True)

    args=argparse.ArgumentParser()
    args.add_argument('--out',type=Path,default=ROOT/'fen26')
    args.add_argument('--which',type=int,nargs='+',default=[0,1,2])
    args.add_argument('--res',type=int,nargs=3,default=[1024,512,384])
    args.add_argument('--end',type=int,default=N)
    args.add_argument('--sub',type=int,default=2)
    opt=args.parse_args()
    for channel in opt.which:
        bake(channel,opt.res[channel],opt.out,opt.end,opt.sub)

