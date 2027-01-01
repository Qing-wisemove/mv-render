"""Individual bridging yarns, breaks at the loaded lip and loose filaments.
Each curve begins at an actual mesh point or a bilinear interpolation of
surviving cloth. Its entire state, including recoil, is baked in the NPZ."""
import numpy as np
from scipy.ndimage import map_coordinates
from silk_motion import *
P=17
tline=np.linspace(0,1,P)
def sample(q,x,z):
    c=np.stack([z/PITCH+SIDE/2,x/PITCH+SIDE/2],0)
    return np.stack([map_coordinates(q[...,k],c,order=1,mode='nearest') for k in range(3)],-1)
def project(u,tip,axis,r=4.26):
    n,p=capsule(u,tip,axis,r)
    return u+n*p
def monofilament_edges(fab,Q,alive):
    rng=np.random.default_rng(372)
    faces=fab.tr[alive[-1]]
    edges=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]],0)
    e,count=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    e=e[count==1]
    rad=fab.r.ravel()[e].mean(1)
    valid=e[(rad<30)&(rad>1)]
    roots=valid[rng.choice(len(valid),min(330,len(valid)),replace=False),0]
    return roots
def filaments(fab,Q,alive):
    rng=np.random.default_rng(3272)
    # threads released along the surviving sides of real open triangles
    ids=monofilament_edges(fab,Q,alive)
    nr=len(ids)
    # soft, irregular clumps run around the rim as the next picks come loose
    na=264
    a=np.arange(na)*2*pi/na+rng.normal(0,.018,na)
    a=np.r_[a,fab.an.ravel()[ids]]
    n=len(a)
    dr=np.stack([np.cos(a),a*0,np.sin(a)],-1)
    across=np.stack([-dr[:,2],a*0,dr[:,0]],-1)
    out=np.array([0.,1.,0.]);down=np.array([0.,0.,-1.])
    u=lambda a,b:rng.uniform(a,b,n)
    at=u(.15,.84)
    L=np.minimum(.45+rng.gamma(1.7,1.16,n),7.6)
    L[na:]*=.82
    lean=u(-.94,.94)
    curl=u(-1.2,1.2)
    loft=u(.07,.56)
    width=u(.042,.106)
    width[na:]*=.81
    width[::13]*=1.49
    pick=u(.30,1.)
    phase=u(0,6.28)
    ts=tline[None,:,None]
    # Early strands run over the cap. Later ones slide about its sides at
    # the advancing boundary. Pairs have a common break point until failure.
    types=np.array([0,1,0,1,0,0,1,0,1,0,1,0,1])
    cross_off=np.array([-2.95,-2.06,-2.21,-1.32,-1.53,-.61,-.65,.10,.14,.93,1.23,1.82,2.4])
    nb=len(types)
    deadlines=np.array([29.3,30.2,30.85,31.6,32.35,33.1,31.15,32.68,29.78,31.98,32.24,30.46,33.70])
    # stitches carried on around the circumference by the turning butt
    extra=np.array([32,33.7,36,36.55,38.3,40.5,41.6,43.05,45.6,47.,47.75,49.,51.1,52.65,54.35,55.0])
    release=np.array([58.65,59.15,60.1,60.65,61.08])
    total=nb+len(extra)+len(release)
    bp=np.r_[deadlines,extra+rng.uniform(1.,2.3,len(extra)),release]
    born=np.r_[np.full(nb,26.1),extra-.77,np.full(len(release),55.)]
    br=rng.uniform(.064,.127,total)
    br[:nb]*=1.02
    br[-len(release):]=rng.uniform(.104,.165,len(release))
    rng2=np.random.default_rng(103)
    swerve=rng2.uniform(-1,1,(total,2,1))
    ht=rng2.uniform(-1.2,1.7,(total,2,1))
    amp=rng2.uniform(1.5,5.0,(total,2,1))
    # true table of crossing positions, no state needed when scrubbing
    Y=[];widths=[];slipvel=np.zeros(n);follow=0.
    for f,q in enumerate(Q):
        tip,axis=fab.tip[f],fab.ax[f]
        rim=fab.rim[f]
        R=atang(rim,a)
        if f:
            rate=R-atang(fab.rim[f-1],a)
            slipvel=.43*slipvel+.57*rate
        roots=sample(q,(R+at)*dr[:,0],(R+at)*dr[:,2])
        # Every free end has a parent in the surviving triangulation.
        # The graded perimeter is partly gathered on wet cloth. Move any
        # unattached root to its nearest surviving crossing in 3-D.
        from scipy.spatial import cKDTree
        tree=cKDTree(q.reshape(-1,3)[np.unique(fab.tr[alive[f]])])
        def anchor(p):
            dd,ix=tree.query(p)
            return np.where((dd>.50)[...,None],tree.data[ix],p)
        roots=anchor(roots)
        roots[na:]=q.reshape(-1,3)[ids]
        roots[:na,1]+=.04
        h=R.copy()
        h[na:]-=fab.r.ravel()[ids]
        gate=smooth(2.3,6.,h)*smooth(0,1.0,R/24.-.74*pick+.62)
        gate[:na]*=smooth(.0,1.,R[:na]/24.-pick[:na]*.82+.77)
        gate[na:]=smooth(.35,2.6,h[na:])
        # each loose thread bends out, carries some water, then sags
        T=tline[None,:]
        swing=.53*np.sin(phase+f*.61)*slipvel
        l=L*gate
        pull=l[:,None]*(.82*T+.225*curl[:,None]*np.sin(3.7*T)*T)
        pull[na:]*=.34
        side=l[:,None]*(lean[:,None]*T*.55+curl[:,None]*T**2*.52+.24*T*np.sin(4.45*T+phase[:,None]))
        sag=l[:,None]*(.09+.28*pick[:,None])*T*T
        rise=l[:,None]*((loft[:,None]+.095*slipvel[:,None])*T+.29*np.sin(4*T)*T)
        side+=swing[:,None]*T*T*.38
        trail=roots[:,None,:]-pull[...,None]*dr[:,None,:]+side[...,None]*across[:,None,:]
        trail+=rise[...,None]*out+sag[...,None]*down
        if 26<=f<=61:trail=project(trail,tip,axis)
        # Fine forked filaments emerge from the last few turns of a wet bundle.
        forks=trail[::4].copy()
        forks+=np.maximum(0,ts-.32)**1.6*(across[::4,None,:]*curl[::4,None,None]+out*.38)
        forks+=.125*np.sin(9*ts)*np.maximum(0,ts-.45)*dr[::4,None,:]
        # Bridges over the nose. Ends are sampled on opposite sides of the
        # stress front. A narrow non-radial split shows before the whole end.
        B=np.zeros((total,2,P,3))
        sh=np.zeros((total,2,3))
        aa=np.zeros((total,2))
        offs=cross_off*smooth(26.,29.,f)
        for j in range(2):
            aa[:nb,j]=types*pi/2+pi*j
            for _ in range(4):
                rb=atang(rim,aa[:nb,j])
                aa[:nb,j]=types*pi/2+pi*j+(-1)**j*np.arcsin(np.clip(offs/(rb+1.),-.85,.85))
        ks=np.clip(np.rint(extra).astype(int),0,79)
        beta=np.arctan2(fab.tip[ks,2]-fab.ax[ks,2]*fab.tip[ks,1],fab.tip[ks,0]-fab.ax[ks,0]*fab.tip[ks,1])
        aa[nb:nb+len(extra)]=beta[:,None]+np.array([-.29,.29])
        aa[-len(release):]=np.linspace(1.41,1.95,len(release))[:,None]+np.array([-.112,.095])
        radial=np.stack([np.cos(aa),aa*0,np.sin(aa)],-1)
        Rb=atang(rim,aa)+.84
        rootsb=anchor(sample(q,Rb*np.cos(aa),Rb*np.sin(aa)))
        sh=rootsb.mean(axis=1)
        axisPt=tip-axis*4.12
        # Over the round cap or sliding against the side of the shaft.
        follow=np.clip((f-28)/4.,0,1)
        sh[:nb]=axisPt+np.array([.15,4.32,-.1])
        sh[:nb,0]-=offs*types
        sh[:nb,2]+=offs*(1-types)
        sh[:nb,2]-=2.3*follow
        sh[nb:nb+len(extra)]=tip-axis*max(4.6,tip[1]*.58)
        sh[nb:nb+len(extra),0]-=3.4*np.cos(beta)
        sh[nb:nb+len(extra),2]-=3.4*np.sin(beta)
        sh[-len(release):]=tip-axis*4.1
        sh[-len(release):,0]+=np.linspace(-2.9,2.6,len(release))
        sh[-len(release):,2]-=2.9
        sh=project(sh,tip,axis)
        t=ts[None]
        taut=rootsb[:,:,None,:]*(1-t)+sh[:,None,None,:]*t
        taut+=np.sin(pi*t)*out*(1.3+.27*ht[:,:,None,:])
        taut=project(taut,tip,axis,4.31)
        rt=(f-bp)[:,None,None,None]
        relax=smooth(-.1,1.63,rt)
        flick=np.sin(2.95*np.maximum(0.,rt))*np.exp(-np.maximum(0.,rt)*.78)
        tang=np.stack([-radial[...,2],radial[...,1],radial[...,0]],-1)
        loose=rootsb[:,:,None,:]+amp[:,:,None,:]*(
              -radial[:,:,None,:]*(.87+.26*np.sin(4.4*t))*t
              +tang[:,:,None,:]*swerve[:,:,None,:]*(1.23*t**1.8+.28*np.sin(4.5*t))
              +out*(.39*t+.34*np.sin(4.6*t)*t+.62*flick*t**1.37)
              +down*(.24*t*t+.25*flick*t))
        B=taut*(1-relax)+loose*relax
        B=project(B,tip,axis,4.28)
        vis=smooth(born,born+1.24,f)
        B=rootsb[:,:,None,:]+(B-rootsb[:,:,None,:])*vis[:,None,None,None]
        # Keep inactive curves finite at every index. They have zero radius.
        bis=br*vis
        w=width*gate
        # Resample after contact, so a segment wrapped around the shoulder
        # of the cap cannot take a straight chord through the wood.
        strands=B.reshape(-1,P,3)
        if 26<=f<=61:
            dense=np.linspace(0,P-1,129)
            i=np.minimum(dense.astype(int),P-2)
            grid=strands[:,i]+(dense-i)[None,:,None]*(strands[:,i+1]-strands[:,i])
            grid=project(grid,tip,axis,4.37)
            for j in np.flatnonzero(np.repeat(bis>0,2)):
                C=grid[j]
                arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]
                strands[j]=np.stack([np.interp(tline*arc[-1],arc,d) for d in C.T],axis=-1)
            strands=project(strands,tip,axis,4.39)
        curves=np.concatenate([trail,forks,strands],0)
        if 26<=f<=61:curves=project(curves,tip,axis,4.30)
        Y.append(curves)
        widths.append(np.r_[w,.34*w[::4],np.repeat(bis,2)])
    return np.array(Y),np.array(widths)
