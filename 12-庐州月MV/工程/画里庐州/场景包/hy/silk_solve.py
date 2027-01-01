"""A guided tearing membrane, in mm. Warp and weft use the same crossing
until a bond fails. The reduced model for the loose part is a bent/gathered
selvage: after slip it gives each strip a different curl, damping and weight.
All history is evaluated here and never in Blender."""
import numpy as np
from scipy.ndimage import gaussian_filter, gaussian_filter1d
from silk_motion import (PITCH,SIDE,TH,NANG,NORM,smooth,base,atang,lattice,
                         capsule,handle,cells)
pi=np.pi

def edges_of(tr):
    return np.concatenate([tr[:,[0,1]],tr[:,[1,2]],tr[:,[2,0]]])

def centres(tip,ax):
    return (tip-ax*(tip[:,1:2]/ax[:,1:2]))[:,[0,2]]

def contact(tip,ax):
    """The opening has memory. Only a new lateral bearing load can increase
    its support in any direction. Taut strands span consecutive points of
    contact. Their short lateral reach is set by the wet slip allowance."""
    mid=centres(tip,ax)
    hist=np.zeros(NANG)
    radii=[]
    co=np.maximum(NORM@NORM.T,.001)
    rng=np.random.default_rng(3)
    def band(k):
        d=gaussian_filter1d(rng.normal(size=NANG),k,mode='wrap')
        return d/d.std()
    err=.72*band(7)+.34*band(2)+.17*band(.73)
    # The split gives a little more easily along the warp.
    slip=1.79+3.32*NORM[:,1]**2+.17*np.cos(TH*4+.5)+.47*NORM[:,1]
    for f in range(80):
        if 27<=f<=57:
            for k in range(1,6):
                t=f-1+k/5
                centre=mid[f-1]+(mid[f]-mid[f-1])*k/5
                # the nose first crowds a narrow eye between two loose picks
                b=smooth(26.25,30.9,t)
                reach=np.sqrt((4.6*NORM[:,0])**2+(2.75*NORM[:,1])**2)
                p=(centre@NORM.T)*smooth(28,30.9,t)
                p+=reach*smooth(26.2,29.35,t)+b*(4.12+slip-reach)
                # wet fibres lift partly off the plane, the lateral offset at
                # the actual contact is smaller than at the flat silk
                hist=np.maximum(hist,p)
        r=(hist[None,:]/co).min(axis=1)
        # distribute the scattered failure thresholds over the stressed picks
        r+=err*smooth(3,19,r)
        radii.append(r.copy())
    return np.asarray(radii)

class Fabric:
    def __init__(self):
        x,z=lattice()
        self.x,self.z=x,z
        self.shape=x.shape
        self.tr=np.concatenate(cells())
        self.tip,self.ax=handle()
        self.rim=contact(self.tip,self.ax)
        rng=np.random.default_rng(471)
        def gr(s):
            a=gaussian_filter(rng.standard_normal(x.shape),s)
            return a/a.std()
        self.live=np.ones(len(self.tr),bool)
        # independent yarn waviness and small differences in crimp
        edge=smooth(0,6,np.minimum(abs(x.min())-abs(x),abs(z.min())-abs(z)))
        self.X=x+edge*(.092*gr((7,.8))+.070*gr((14,3)))
        self.Z=z+edge*(.083*gr((.85,8))+.065*gr((3,16)))
        self.r=np.hypot(self.X,self.Z)
        self.an=a=np.arctan2(self.Z,self.X)
        self.A=np.stack([np.cos(a),np.sin(a)],-1)
        self.bg=base(self.X,self.Z)-base(0,0)
        self.quiet=edge*(.025*gr((1.6,6))+.031*gr((13,2))+.077*gr((7,9)))
        self.edge=edge
        self.vel=np.zeros((*self.shape,3))
        self.q=np.stack([self.X,self.bg+self.quiet,self.Z],-1)
        self.bend=np.zeros_like(x)
        # A split meanders to the next less strongly sized crossing. No
        # pre-cut hole. Group ID only governs compliance and break strength.
        a2=a+.105*np.sin(.275*self.r+.4*np.cos(5*a))+.045*gr((3.6,3.6))+.014*gr((1,1))
        edges=np.r_[-pi,np.array([-2.88,-2.38,-2.09,-1.84,-1.39,-.99,-.69,
            -.22,.03,.485,.77,1.19,1.49,1.92,2.13,2.60,2.86]),pi]
        gi=np.clip(np.searchsorted(edges,a2%(2*pi)-2*pi*(a2%(2*pi)>pi))-1,0,len(edges)-2)
        self.gi=gi
        self.gw=rng.uniform(.28,1.02,len(edges))[gi]
        self.phase=rng.uniform(0,6.28,len(edges))[gi]
        self.lean=rng.uniform(-1,1,len(edges))[gi]
        self.ripple=.46*gr(2.3)+.28*gr((1.1,4.4))+.11*gr(1.03)
        # Gather wet strips towards their own centre line.
        self.center=edges[gi]+np.diff(edges)[gi]*.5
        self.da=np.arctan2(np.sin(self.center-a2),np.cos(self.center-a2))
        # Scattered breaking strain, weaker along washed-out runs.
        v=self.tr
        g=gi.ravel()[v]
        self.weak=np.ptp(g,axis=1)>0
        self.threshold=np.clip(rng.normal(1.62,.205,len(v)),1.2,2.4)
        self.threshold=np.where(self.weak,self.threshold,2.43+.38*self.threshold)
        self.shear=gr((3,3))
        self.age=np.zeros_like(x)
        self.slip=np.zeros((*x.shape,2))
        self.frac=np.zeros_like(self.live)
        self.tension=0.
        self.stepno=-1

    def shape_target(self,f):
        """Tension field of a loaded membrane with short radial creases.
        Plastic slip and buckling are local to strands reached by the rod."""
        X,Z,r,a,A=self.X,self.Z,self.r,self.an,self.A
        tip=self.tip[f];ax=self.ax[f]
        b=tip-4.12*ax
        spread=smooth(26.4,32.0,f)
        # transient loading and wet rebound of the unsupported part
        P=max(0.,b[1]+4.24)*(1-spread)
        P+=.43*np.exp(-((f-18.5)/1.6)**2)
        dx=X-b[0];dz=Z-b[2]
        rho=np.hypot(dx,dz);phi=np.arctan2(dz,dx)
        n=np.maximum(0.,rho-1.3)
        profile=.66*np.exp(-(n/13.7)**1.27)+.34*np.exp(-(n/29.)**1.8)
        profile*=smooth(49,32,self.r)
        # fine ridges travel outwards and are pulled smooth again on release
        wav=(.54*np.sin(9*phi+.93+.9*np.sin(4*phi)+.036*rho)
           +.37*np.sin(14*phi+.050*rho+.45*np.cos(3*phi))
           +.21*np.sin(23*phi-.06*rho+.3)+.20*self.shear)
        crest=smooth(2.,8.,rho)*np.exp(-(rho/24)**1.55)
        pre=P*profile+wav*crest*P*.092
        pos=np.stack([X,self.bg+self.quiet+pre,Z],-1)
        # limited static friction, yarns draw in from farther away along
        # their own axis as they are lifted. Slight slip at the eye.
        u=-.125*P*np.exp(-(rho/20)**2)*smooth(0.,7.,rho)
        u+=.50*smooth(21,27,f)*(1-spread)*np.exp(-(rho/5.)**2)*smooth(.0,1.8,rho)
        want=u[...,None]*np.stack([np.cos(phi),np.sin(phi)],-1)
        self.slip+=.73*np.sign(want-self.slip)*np.maximum(np.abs(want-self.slip)-.012,0)
        pos[...,0]+=self.slip[...,0];pos[...,2]+=self.slip[...,1]
        RR=atang(self.rim[f],a)
        s=RR-r
        if f>=27:
            old=atang(self.rim[f-1],a)
            load=np.maximum(0.,RR-old)
            self.bend=.61*self.bend+.39*load
            self.age=np.where(s>.2,self.age+1,0.)
            # curled wet hems. The upper mass cannot fold upwards flat, it
            # settles forward and down. The lower strips wet-stick to the back.
            h=np.maximum(0.,s)
            active=smooth(0,2.2,h)
            lift=smooth(3.,10.,RR)*smooth(27.,31.5,f)
            contact=np.exp(-((X-tip[0])**2+(Z-tip[2])**2)/138.)
            above=smooth(.30,.94,np.sin(a))
            low=smooth(.04,-.77,np.sin(a))
            g=self.gw
            age=smooth(.0,6.,self.age)
            loose=active*age
            fl=.50+.50*np.sin(self.phase+h*.45+.3*self.ripple)
            # rolling over the loaded shaft and losing curl as water adheres
            arc=1.6+g*.85
            t=h/arc
            ro=-arc*.59*np.sin(np.minimum(t,pi))*np.exp(-.20*t)
            ro+=np.maximum(0.,h-2.1)*(.16+.38*g+.18*low-.41*above)*(.75+.25*age)
            ro+=active*(.60*self.ripple+.88*fl+.49*np.sin(h*.89+a*4))
            outward=arc*(1-np.cos(np.minimum(t,pi)))*(.94-.35*age)
            outward+=active*((.20+.21*g+.20*above)*h*(1-.71*low*age)
                +.83*self.ripple+fl*1.42)*(.95-.27*age)
            outward+=active*(1.2+.52*self.bend)*(1-age)
            # water pins the hanging bottom to the surrounding silk
            outward=outward*(1-low*loose*.82)+low*loose*(.43+.36*fl)
            D=RR+ro
            # tangential compression, slip and separation along the weak runs
            ta=active*(self.da*np.minimum(1,h/(RR+.05))*RR*.79+
                       self.lean*h*.16+.54*np.sin(h*.7+self.phase)+.37*self.ripple)
            apex=np.maximum(0,h-4)*loose
            droop=apex*(.095+.12*g+.092*(1-low))
            # avoid a curtain masking the light through the upper part
            droop*=1-.70*above
            dx_=A[...,0]*(D-r)-A[...,1]*ta
            dz_=A[...,1]*(D-r)+A[...,0]*ta-droop
            use=(h>0)*smooth(26.5,29.2,f)
            pos[...,0]+=dx_*use
            pos[...,2]+=dz_*use
            pos[...,1]+=np.maximum(.0,outward)*use
            dr=np.maximum(0,r-RR)
            stress=np.exp(-dr/7.)*smooth(1.,5.,RR)*smooth(47,33,r)
            rimnoise=np.sin(17*a+.21*dr)+.53*np.sin(33*a-.13*dr)+.4*self.ripple
            pos[...,1]+=stress*(.76+.33*rimnoise+1.17*self.bend+.65*contact)*lift
            pos[...,1]+=stress*wav*.39*self.bend
            pos[...,1]+=np.exp(-r/20.)*.40*np.sin((f-28)*1.48)*np.exp(-max(f-28,0)*.34)
        return pos,s

    def solve(self,f):
        assert self.stepno+1==f
        self.stepno=f
        target,s=self.shape_target(f)
        loose=smooth(.25,6,s)[...,None]
        if f==0:self.q=target.copy()
        q=self.q
        # Integrate damped motion between samples. Compliant pins follow
        # the large-scale tension field. Projection only resists elongation.
        v=self.vel
        g=self.gi
        def collide(p,tip,ax):
            if f<9 or f>61:return
            unit,dep=capsule(p,tip,ax,r=4.24)
            p+=unit*dep
        active=(s>0)
        for sub in range(3):
            k=(sub+1)/3
            tip=self.tip[f-1]*(1-k)+self.tip[f]*k
            axis=self.ax[f-1]*(1-k)+self.ax[f]*k
            prev=q.copy()
            v*=.49-.13*loose
            v[...,2]-=.084*loose[...,0]
            q+=v+(target-q)*(.56-.16*loose)
            for _ in range(2):
                for i in (0,1):
                    sl0,sl1=(np.s_[:-1,:],np.s_[1:,:]) if i==0 else (np.s_[:,:-1],np.s_[:,1:])
                    d=q[sl1]-q[sl0]
                    length=np.sqrt((d*d).sum(-1)+1e-9)
                    stretched=np.maximum(0.,1.-(PITCH*1.055)/length)
                    stitched=((g[sl0]==g[sl1])|(~active[sl0])|(~active[sl1]))
                    corr=d*(.34*stretched*stitched)[...,None]
                    q[sl0]+=corr;q[sl1]-=corr
                collide(q,tip,axis)
            # edge pinned to c43. Wet adhesion prevents backward flutter.
            q[...,1]=np.maximum(q[...,1],self.bg-.17)
            q[0]=target[0];q[-1]=target[-1];q[:,0]=target[:,0];q[:,-1]=target[:,-1]
            v[:]=q-prev
        self.q=q;self.vel=v
        if f>=27:
            tr=self.tr
            p=q.reshape(-1,3)[tr]
            u=p-np.roll(p,1,axis=1)
            rst=np.stack([self.x,self.z],-1).reshape(-1,2)[tr]
            ell=((rst-np.roll(rst,1,axis=1))**2).sum(-1)
            strain=np.sqrt(((u*u).sum(-1)/ell).max(-1))
            # no isolated damage ahead of contact. An opened edge stays open.
            depth=s.ravel()[tr].mean(-1)
            cut=(depth>-.24)&(strain>self.threshold)&(self.weak|(depth>.86))
            cut|=(self.r.ravel()[tr].min(-1)<.42)&(depth>.05)
            self.live&=~cut
            # Wet pulp from the small broken links has no independent
            # rigid flakes. Retain only the part connected to the selvage.
            from scipy.sparse import coo_matrix
            from scipy.sparse.csgraph import connected_components
            f0=tr[self.live]
            A=coo_matrix((np.ones(f0.size,dtype='i1'),(f0.ravel(),np.roll(f0,1,1).ravel())),
                         shape=(q.size//3,)*2)
            _,lab=connected_components(A,directed=False)
            self.live&=(lab[tr[:,0]]==lab[0])
        # Enforce finite thickness along triangle edges as well as nodes.
        # Keep the contact correction out of the inertial predictor.
        draw=q.copy()
        if 9<=f<=61:
            points=draw.reshape(-1,3)
            near=self.tr[self.live]
            near=near[np.sum((points[near[:,0]]-self.tip[f])**2,axis=-1)<42**2]
            for _ in range(5):
                samples=np.array([[.5,.5,0],[0,.5,.5],[.5,0,.5],[1/3]*3])
                flat=points[near]
                p=samples@flat
                norm,depth=capsule(p,self.tip[f],self.ax[f],4.20)
                if depth.max()<.003:break
                hit=np.where(depth[...,0]>.002)
                tri=near[hit[0]]
                weights=samples[hit[1]]
                dp=norm[hit]*depth[hit]
                correction=np.zeros_like(points)
                total=np.zeros(len(points))
                for k in range(3):
                    np.add.at(correction,tri[:,k],dp*weights[:,k,None])
                    np.add.at(total,tri[:,k],weights[:,k])
                points+=1.26*correction/np.maximum(total[:,None],.1)
                norm,depth=capsule(points,self.tip[f],self.ax[f],4.22)
                points+=norm*depth
        return draw,self.live.copy()
